// Unsubscribe from claim-flow profile emails. The link in the email (GET) only shows a confirmation page;
// the unsubscribe happens on POST (the button), so link pre-fetchers and scanners can't trigger it.
// RFC 8058 one-click clients also POST to the same URL.
const core = require("../lib/claims/core");
const rq = require("../lib/claims/requests");

function page(res, status, msg, formHtml) {
  res.statusCode = status;
  res.setHeader("Content-Type", "text/html; charset=utf-8");
  res.setHeader("Cache-Control", "no-store");
  res.setHeader("X-Robots-Tag", "noindex");
  res.end(`<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Unsubscribe | PhotoStudiosTexas.com</title><body style="font:16px/1.5 -apple-system,Segoe UI,Arial,sans-serif;max-width:520px;margin:12vh auto;padding:0 20px"><h1 style="font-size:22px">${rq.esc(msg)}</h1>${formHtml || ""}<p><a href="https://photostudiostexas.com/">Back to PhotoStudiosTexas.com</a></p></body>`);
}

module.exports = async function handler(req, res) {
  if (req.method !== "GET" && req.method !== "POST" && req.method !== "HEAD") { res.setHeader("Allow", "GET, POST"); res.statusCode = 405; return res.end(); }
  const url = new URL(req.url, "http://x");
  const key = url.searchParams.get("k") || "";
  const t = url.searchParams.get("t") || "";
  try {
    const rec = core.validKey(key) ? await rq.getRequest(key) : null;
    if (!rec || t.length < 16 || t !== rq.unsubToken(key, rec.email)) return page(res, 400, "This unsubscribe link isn't valid.");
    if (req.method === "POST") {
      if (!rec.optOut) { rec.optOut = true; rec.optOutAt = new Date().toISOString(); await rq.saveRequest(rec); }
      return page(res, 200, "You're unsubscribed. We won't send you more profile emails.");
    }
    if (rec.optOut) return page(res, 200, "You're already unsubscribed.");
    const action = `/api/claim-unsubscribe/?k=${encodeURIComponent(key)}&t=${encodeURIComponent(t)}`;
    return page(res, 200, `Unsubscribe ${rec.studioName} from profile emails?`,
      `<p>You'll stop getting profile-view notes from Photo Studios Texas. Emails about payments and your listing, if any, are not affected.</p><form method="post" action="${rq.esc(action)}"><button type="submit" style="font:inherit;font-weight:700;padding:10px 18px;background:#e8590c;color:#fff;border:0;border-radius:4px;cursor:pointer">Yes, unsubscribe me</button></form>`);
  } catch (e) {
    console.error("unsubscribe failed", e);
    return page(res, 500, "Something went wrong. Please reply to any of our emails and we'll remove you by hand.");
  }
};
