#!/usr/bin/env node
// Builds social/preview.html: every post that is not yet sent, with its image and text, for review.
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
const dir = new URL("../social/", import.meta.url);
const ledger = JSON.parse(readFileSync(new URL("published.json", dir), "utf8"));
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");
const cards = readdirSync(new URL("posts/", dir)).filter((f) => f.endsWith(".md")).sort().map((f) => {
  const [, head, body] = readFileSync(new URL("posts/" + f, dir), "utf8").replace(/\r/g, "").match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  const m = Object.fromEntries(head.split("\n").map((l) => l.split(/:\s*(.*)/).slice(0, 2)));
  const channels = m.channels.split(",").map((c) => c.trim());
  const sent = channels.filter((c) => ledger[f]?.[c]);
  const state = sent.length === channels.length ? (new Date(`${m.date}T${m.time}:00+05:30`) > new Date() ? "Scheduled" : "Published") : m.approved === "true" ? "Approved" : "Waiting for approval";
  return `<article><img src="images/${m.image}" alt=""><div><p class="when">${m.date} at ${m.time} · ${channels.join(", ")}</p><p class="state s-${state[0]}">${state}</p><pre>${esc(body.trim())}</pre><p class="file">${f}</p></div></article>`;
});
writeFileSync(new URL("preview.html", dir), `<!doctype html><meta charset="utf-8"><title>Vintract posts</title><meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{font:16px/1.5 system-ui,sans-serif;margin:0;padding:24px;background:#f1f5f9;color:#0f172a}h1{font-size:24px}
article{display:grid;grid-template-columns:minmax(0,420px) minmax(0,1fr);gap:24px;background:#fff;border-radius:14px;padding:20px;margin:0 auto 20px;max-width:1100px;box-shadow:0 1px 3px rgba(0,0,0,.1)}
img{width:100%;border-radius:10px}pre{white-space:pre-wrap;font:inherit;margin:12px 0}.when{font-weight:700;margin:0}.file{color:#64748b;font-size:13px;margin:0}
.state{display:inline-block;margin:6px 0 0;padding:2px 12px;border-radius:99px;font-size:13px;font-weight:700;background:#fef3c7;color:#92400e}.s-P,.s-S{background:#dcfce7;color:#166534}.s-A{background:#dbeafe;color:#1e40af}
@media(max-width:760px){article{grid-template-columns:1fr}}</style><h1 style="max-width:1100px;margin:0 auto 16px">Vintract social posts</h1>${cards.join("\n")}`);
console.log("wrote social/preview.html");
