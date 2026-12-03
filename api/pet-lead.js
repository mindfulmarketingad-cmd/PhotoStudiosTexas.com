const { json, allowedOrigin, readBody, clientIp, normalizeEmail, validEmail } = require("../lib/pet/http");
const { signToken } = require("../lib/pet/token");
const { getAccount, rateLimit } = require("../lib/pet/store");
const { publicAccount } = require("../lib/pet/credits");
const { storeLead } = require("../lib/pet/lead");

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
  let ipLimit;
  let emailLimit;
  try {
    ipLimit = await rateLimit(`lead-ip:${clientIp(req)}`, 12, 60 * 60 * 1000);
    emailLimit = await rateLimit(`lead-email:${email}`, 8, 60 * 60 * 1000);
  } catch (error) {
    console.error("pet lead store", error);
    return json(res, 503, { ok: false, error: "We could not save that email yet. Try again in a moment." });
  }
  if (!ipLimit.ok || !emailLimit.ok) {
    return json(res, 429, { ok: false, error: "Too many tries. Wait a bit and try again." });
  }
  let token;
  try {
    token = signToken(email);
  } catch (error) {
    console.error("pet token", error);
    return json(res, 503, { ok: false, error: "Email signup is not available yet." });
  }
  const lead = await storeLead(email);
  const account = publicAccount(await getAccount(email));
  if (!lead.stored && !lead.emailed) {
    console.error("pet lead was not emailed or stored", email);
  }
  return json(res, 200, { ok: true, token, account, leadStored: Boolean(lead.stored || lead.emailed) });
};
