const { json, allowedOrigin, readBody, clientIp, normalizeEmail, validEmail } = require("../lib/pet/http");
const { signToken } = require("../lib/pet/token");
const { rateLimit } = require("../lib/pet/store");
const { storeLead } = require("../lib/pet/lead");
const { getHeadshotAccount } = require("../lib/headshot/credits");

const TOOL = {
  name: "Headshot",
  label: "Professional Headshot Generator",
  page: "https://photostudiostexas.com/professional-headshot-generator/",
};

module.exports = async function handler(req, res) {
  if (req.method !== "POST") return json(res, 405, { ok: false, error: "Method not allowed" });
  if (!allowedOrigin(req)) return json(res, 403, { ok: false, error: "Forbidden" });
  let body;
  try {
    body = await readBody(req);
  } catch (e) {
    return json(res, 400, { ok: false, error: "Could not read that request." });
  }
  if (String(body.website_url || "").trim()) return json(res, 200, { ok: true });
  const email = normalizeEmail(body.email);
  if (!validEmail(email)) return json(res, 400, { ok: false, error: "Enter a valid email address." });
  try {
    const ipLimit = await rateLimit(`hs-lead-ip:${clientIp(req)}`, 12, 60 * 60 * 1000);
    const emailLimit = await rateLimit(`hs-lead-email:${email}`, 8, 60 * 60 * 1000);
    if (!ipLimit.ok || !emailLimit.ok) return json(res, 429, { ok: false, error: "Too many tries. Wait a bit and try again." });
  } catch (error) {
    console.error("headshot lead store", error);
    return json(res, 503, { ok: false, error: "We could not save that email yet. Try again in a moment." });
  }
  let token;
  try {
    token = signToken(email);
  } catch (error) {
    console.error("headshot token", error);
    return json(res, 503, { ok: false, error: "Email signup is not available yet." });
  }
  const lead = await storeLead(email, TOOL);
  if (!lead.stored && !lead.emailed) console.error("headshot lead was not emailed or stored", email);
  const account = await getHeadshotAccount(email);
  return json(res, 200, { ok: true, token, account });
};
