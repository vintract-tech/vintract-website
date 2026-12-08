"""Website enquiry form -> email to the sales inbox.

Called by the "Send enquiry" form on vintract.com/contact.html through the HTTP API.
Sends one plain-text email with the visitor as reply-to. Guards: field validation,
a hidden trap field that only bots fill, and a cap on emails per day.
"""

import json
import os
import re
import time
from datetime import datetime, timezone

import boto3

TO = os.environ["TO_ADDRESS"]
SENDER = os.environ["FROM_ADDRESS"]
TABLE = os.environ["COUNTER_TABLE"]
DAILY_CAP = int(os.environ.get("DAILY_CAP", "40"))

ses = boto3.client("sesv2")
ddb = boto3.client("dynamodb")

EMAIL = re.compile(r"^[^@\s]{1,64}@[^@\s]{1,190}\.[A-Za-z]{2,}$")
LIMITS = {"name": 120, "email": 254, "company": 160, "phone": 40, "industry": 80, "size": 80, "message": 3000}
REQUIRED = ("name", "email", "company", "phone", "industry")


def _reply(status: int, body: dict) -> dict:
    return {"statusCode": status, "headers": {"Content-Type": "application/json"}, "body": json.dumps(body)}


def _one_line(value: str) -> str:
    return re.sub(r"[\r\n\t]+", " ", value).strip()


def _under_daily_cap() -> bool:
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    out = ddb.update_item(
        TableName=TABLE,
        Key={"day": {"S": day}},
        UpdateExpression="ADD sent :one SET expires_at = :ttl",
        ExpressionAttributeValues={":one": {"N": "1"}, ":ttl": {"N": str(int(time.time()) + 14 * 86400)}},
        ReturnValues="UPDATED_NEW",
    )
    return int(out["Attributes"]["sent"]["N"]) <= DAILY_CAP


def handler(event, _context):
    try:
        data = json.loads(event.get("body") or "{}")
    except (ValueError, TypeError):
        return _reply(400, {"error": "invalid"})
    if not isinstance(data, dict):
        return _reply(400, {"error": "invalid"})

    # the trap field is hidden from people; a bot that fills it gets a quiet "ok"
    if str(data.get("website") or "").strip():
        return _reply(200, {"ok": True})

    fields = {}
    for key, limit in LIMITS.items():
        value = data.get(key) or ""
        if not isinstance(value, str) or len(value) > limit:
            return _reply(400, {"error": "invalid", "field": key})
        fields[key] = value.strip() if key == "message" else _one_line(value)
    for key in REQUIRED:
        if not fields[key]:
            return _reply(400, {"error": "missing", "field": key})
    if not EMAIL.match(fields["email"]):
        return _reply(400, {"error": "invalid", "field": "email"})
    if data.get("consent") is not True:
        return _reply(400, {"error": "missing", "field": "consent"})

    if not _under_daily_cap():
        print("daily cap reached")
        return _reply(429, {"error": "busy"})

    text = (
        "Demo request from the Vintract website.\n\n"
        f"Name:     {fields['name']}\n"
        f"Email:    {fields['email']}\n"
        f"Phone:    {fields['phone']}\n"
        f"Company:  {fields['company']}\n"
        f"Industry: {fields['industry']}\n"
        f"Size:     {fields['size'] or '-'}\n\n"
        f"Message:\n{fields['message'] or '-'}\n\n"
        "Reply to this email to answer the visitor directly.\n"
    )
    ses.send_email(
        FromEmailAddress=SENDER,
        Destination={"ToAddresses": [TO]},
        ReplyToAddresses=[fields["email"]],
        Content={
            "Simple": {
                "Subject": {"Data": f"Demo request from {fields['company']}"[:160], "Charset": "UTF-8"},
                "Body": {"Text": {"Data": text, "Charset": "UTF-8"}},
            }
        },
    )
    print("enquiry sent")
    return _reply(200, {"ok": True})
