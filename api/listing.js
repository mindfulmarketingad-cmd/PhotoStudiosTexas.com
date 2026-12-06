// Public: the owner-approved profile for one claimed listing (used by assets/claimed.js).
const core = require("../lib/claims/core");

module.exports = async function handler(req, res) {
  if (req.method !== "GET") {
    res.statusCode = 405;
    res.setHeader("Allow", "GET");
    return res.end("Method not allowed");
  }
  const url = new URL(req.url, "http://x");
  const key = core.studioKeyFromPath(url.searchParams.get("path"));
  res.setHeader("Content-Type", "application/json; charset=utf-8");
  // Browsers always revalidate; the Vercel CDN keeps a copy for 60 s so the function is not hit on every page view.
  res.setHeader("Cache-Control", "public, max-age=0, must-revalidate");
  res.setHeader("Vercel-CDN-Cache-Control", "s-maxage=60, stale-while-revalidate=300");
  if (!key) { res.statusCode = 200; return res.end('{"claimed":false}'); }
  try {
    const pub = await core.getPublic(key);
    res.statusCode = 200;
    if (!pub || !pub.claimed) return res.end('{"claimed":false}');
    return res.end(JSON.stringify({ claimed: true, claimedAt: pub.claimedAt, approvedAt: pub.approvedAt, profile: pub.profile }));
  } catch (e) {
    console.error("listing read failed", e);
    res.statusCode = 200;
    res.setHeader("Cache-Control", "no-store");
    return res.end('{"claimed":false}');
  }
};
