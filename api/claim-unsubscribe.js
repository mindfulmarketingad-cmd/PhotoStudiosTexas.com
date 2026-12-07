// One-click unsubscribe from claim-flow profile emails (the link is signed per listing and email).
const core = require("../lib/claims/core");
const rq = require("../lib/claims/requests");

function page(res, status, msg) {
  res.statusCode = status;
  res.setHeader("Content-Type", "text/html; charset=utf-8");
  res.setHeader("Cache-Control", "no-store");
  res.setHeader("X-Robots-Tag", "noindex");
  res.end(`<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Unsubscribe | PhotoStudiosTexas.com</title><body style="font:16px/1.5 -apple-system,Segoe UI,Arial,sans-serif;max-width:520px;margin:12vh auto;padding:0 20px"><h1 style="font-size:22px">${rq.esc(msg)}</h1><p><a href="https://photostudiostexas.com/">Back to PhotoStudiosTexas.com</a></p></body>`);
}

module.exports = async function handler(req, res) {
  if (req.method !== "GET" && req.method !== "POST") { res.setHeader("Allow", "GET, POST"); res.statusCode = 405; return res.end(); }
  const url = new URL(req.url, "http://x");
  const key = url.searchParams.get("k") || "";
  const t = url.searchParams.get("t") || "";
  try {
    const rec = core.validKey(key) ? await rq.getRequest(key) : null;
    if (!rec || t.length < 16 || t !== rq.unsubToken(key, rec.email)) return page(res, 400, "This unsubscribe link isn't valid.");
    if (!rec.optOut) { rec.optOut = true; rec.optOutAt = new Date().toISOString(); await rq.saveRequest(rec); }
    return page(res, 200, "You're unsubscribed. We won't send you more profile emails.");
  } catch (e) {
    console.error("unsubscribe failed", e);
    return page(res, 500, "Something went wrong. Please reply to any of our emails and we'll remove you by hand.");
  }
};
