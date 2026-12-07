// Public beacon: counts a profile view for listings that have a claim request. One view per visitor per day, bots excluded.
const core = require("../lib/claims/core");
const rq = require("../lib/claims/requests");

module.exports = async function handler(req, res) {
  res.setHeader("Cache-Control", "no-store");
  const done = () => { res.statusCode = 204; res.end(); };
  if (req.method !== "POST") { res.setHeader("Allow", "POST"); res.statusCode = 405; return res.end(); }
  try {
    const ua = String(req.headers["user-agent"] || "");
    if (rq.isBot(ua) || !core.allowedOrigin(req)) return done();
    if (/prefetch|prerender/i.test(String(req.headers["sec-purpose"] || req.headers.purpose || ""))) return done();
    const b = await core.readBody(req).catch(() => ({}));
    const key = core.studioKeyFromPath(b && b.path);
    if (!key || !(await rq.isWatched(key))) return done();
    const ip = String(req.headers["x-forwarded-for"] || "").split(",")[0].trim() || (req.socket && req.socket.remoteAddress) || "";
    await rq.recordView(key, ip, ua);
  } catch (e) {
    console.error("listing-view failed", e);
  }
  return done();
};
