/**
 * Sends approved posts in social/posts/ to Buffer, which publishes them to the
 * company's LinkedIn page, Facebook page and Instagram account.
 *
 *   node scripts/social-publish.mjs --dry-run   show what would be sent, send nothing
 *   node scripts/social-publish.mjs             send (needs BUFFER_API_KEY)
 *
 * A post is sent once per channel, and only when its file says `approved: true`.
 * What has been sent is recorded in social/published.json, so a rerun never repeats a post.
 * Buffer API: https://developers.buffer.com
 */
import { readFileSync, writeFileSync, readdirSync, existsSync } from "node:fs";
import { basename, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const POSTS = resolve(ROOT, "social", "posts");
const IMAGES = resolve(ROOT, "social", "images");
const LEDGER = resolve(ROOT, "social", "published.json");
const API = "https://api.buffer.com";
const UPLOADS = "https://uploads.buffer.com/uploads";
const SERVICES = ["linkedin", "facebook", "instagram"];
const IST_OFFSET = "+05:30";

const dryRun = process.argv.includes("--dry-run");
const key = process.env.BUFFER_API_KEY ?? "";

/** `---` front matter (key: value lines) followed by the post text. */
export function parsePost(raw, file) {
  const m = /^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$/.exec(raw);
  if (!m) throw new Error(`${file}: missing the --- header block`);
  const meta = {};
  for (const line of m[1].split(/\r?\n/)) {
    if (!line.trim() || line.trim().startsWith("#")) continue;
    const i = line.indexOf(":");
    if (i < 0) throw new Error(`${file}: bad header line "${line}"`);
    meta[line.slice(0, i).trim()] = line.slice(i + 1).split(" #")[0].trim().replace(/^"|"$/g, "");
  }
  const channels = (meta.channels ?? SERVICES.join(","))
    .replace(/[[\]]/g, "").split(",").map((c) => c.trim().toLowerCase()).filter(Boolean);
  for (const c of channels) if (!SERVICES.includes(c)) throw new Error(`${file}: unknown channel "${c}"`);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(meta.date ?? "")) throw new Error(`${file}: date must be YYYY-MM-DD`);
  const time = meta.time ?? "10:00";
  if (!/^\d{2}:\d{2}$/.test(time)) throw new Error(`${file}: time must be HH:MM (India time)`);
  const text = m[2].trim();
  if (!text) throw new Error(`${file}: the post has no text`);
  if (text.length > 2200) throw new Error(`${file}: ${text.length} characters, Instagram allows 2200`);
  if (channels.includes("instagram") && !meta.image) throw new Error(`${file}: Instagram needs an image`);
  if (meta.image && !existsSync(resolve(IMAGES, meta.image))) throw new Error(`${file}: image ${meta.image} not found in social/images`);
  return {
    file, text, channels, image: meta.image || null,
    approved: meta.approved === "true",
    dueAt: new Date(`${meta.date}T${time}:00${IST_OFFSET}`),
  };
}

async function gql(query, variables = {}) {
  const res = await fetch(API, {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify({ query, variables }),
  });
  const body = await res.json().catch(() => ({}));
  if (!res.ok || body.errors?.length) {
    throw new Error(`Buffer API ${res.status}: ${body.errors?.map((e) => e.message).join("; ") ?? "request failed"}`);
  }
  return body.data;
}

async function findChannels() {
  const { account } = await gql(`query { account { organizations { id name } } }`);
  const org = account.organizations[0];
  if (!org) throw new Error("No Buffer organization on this account");
  const { channels } = await gql(
    `query($organizationId: OrganizationId!) { channels(input: { organizationId: $organizationId }) { id name service isDisconnected } }`,
    { organizationId: org.id },
  );
  const byService = {};
  for (const c of channels) {
    const s = String(c.service).toLowerCase();
    if (SERVICES.includes(s) && !byService[s]) byService[s] = c;
  }
  return { organizationId: org.id, byService };
}

const b64 = (s) => Buffer.from(s).toString("base64");

async function uploadImage(name, organizationId) {
  const bytes = readFileSync(resolve(IMAGES, name));
  const res = await fetch(UPLOADS, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${key}`,
      "Tus-Resumable": "1.0.0",
      "Content-Type": "application/offset+octet-stream",
      "Upload-Length": String(bytes.length),
      "Upload-Metadata": `filename ${b64(name)},organizationId ${b64(organizationId)}`,
    },
    body: bytes,
  });
  const body = await res.json().catch(() => ({}));
  if (!res.ok || !body.id) throw new Error(`Image upload failed (${res.status}) for ${name}`);
  return body.id;
}

const METADATA = {
  instagram: { instagram: { type: "post", shouldShareToFeed: true } },
  facebook: { facebook: { type: "post" } },
  linkedin: undefined,
};

async function createPost(post, service, channelId, assetId) {
  const future = post.dueAt.getTime() > Date.now() + 5 * 60 * 1000;
  const input = {
    text: post.text,
    channelId,
    schedulingType: "automatic",
    mode: future ? "customScheduled" : "shareNow",
    ...(future ? { dueAt: post.dueAt.toISOString() } : {}),
    assets: assetId ? [{ image: { id: assetId } }] : [],
    ...(METADATA[service] ? { metadata: METADATA[service] } : {}),
  };
  const data = await gql(
    `mutation($input: CreatePostInput!) { createPost(input: $input) {
       ... on PostActionSuccess { post { id dueAt } }
       ... on MutationError { message }
     } }`,
    { input },
  );
  if (!data.createPost?.post) throw new Error(data.createPost?.message ?? "Buffer did not accept the post");
  return data.createPost.post.id;
}

async function main() {
  const ledger = existsSync(LEDGER) ? JSON.parse(readFileSync(LEDGER, "utf8")) : {};
  const posts = readdirSync(POSTS).filter((f) => f.endsWith(".md")).sort()
    .map((f) => parsePost(readFileSync(resolve(POSTS, f), "utf8"), basename(f)));

  const todo = [];
  for (const p of posts) {
    const pending = p.channels.filter((c) => !ledger[p.file]?.[c]);
    const state = !p.approved ? "waiting for approval" : pending.length ? `to send: ${pending.join(", ")}` : "already sent";
    console.log(`${p.file}  ${p.dueAt.toISOString()}  ${state}`);
    if (p.approved && pending.length) todo.push({ post: p, pending });
  }
  if (dryRun || !todo.length) return 0;
  if (!key) throw new Error("BUFFER_API_KEY is not set");

  const { organizationId, byService } = await findChannels();
  let failed = 0;
  for (const { post, pending } of todo) {
    let assetId = null;
    for (const service of pending) {
      try {
        const channel = byService[service];
        if (!channel) throw new Error(`no ${service} channel is connected in Buffer`);
        if (channel.isDisconnected) throw new Error(`the ${service} channel needs reconnecting in Buffer`);
        if (post.image && !assetId) assetId = await uploadImage(post.image, organizationId);
        const id = await createPost(post, service, channel.id, assetId);
        ledger[post.file] = { ...ledger[post.file], [service]: id };
        writeFileSync(LEDGER, JSON.stringify(ledger, null, 2) + "\n");
        console.log(`  sent to ${service}: ${id}`);
      } catch (e) {
        // Buffer's queue is full: not a failure, the daily run tries again once a slot is free
        if (/limit reached/i.test(e.message)) {
          console.log(`  waiting ${post.file} -> ${service}: ${e.message}`);
          continue;
        }
        failed += 1;
        console.error(`  FAILED ${post.file} -> ${service}: ${e.message}`);
      }
    }
  }
  return failed ? 1 : 0;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().then((code) => process.exit(code), (e) => { console.error(e.message); process.exit(1); });
}
