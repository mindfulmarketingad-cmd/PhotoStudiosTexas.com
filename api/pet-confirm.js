const { json, allowedOrigin, readBody } = require("../lib/pet/http");
const { readToken } = require("../lib/pet/token");
const { grantPack, packFromSession, publicAccount } = require("../lib/pet/credits");
const { getAccount } = require("../lib/pet/store");

module.exports = async function handler(req, res) {
  if (req.method !== "POST") return json(res, 405, { ok: false, error: "Method not allowed" });
  if (!allowedOrigin(req)) return json(res, 403, { ok: false, error: "Forbidden" });
  const key = process.env.STRIPE_SECRET_KEY;
  if (!key) return json(res, 503, { ok: false, code: "stripe_not_configured", error: "Stripe is not configured." });
  let body;
  try {
    body = await readBody(req);
  } catch (e) {
    return json(res, 400, { ok: false, error: "Could not read that request." });
  }
  const sessionToken = readToken(body.token);
  if (!sessionToken) return json(res, 401, { ok: false, error: "Enter your email again." });
  const sessionId = String(body.sessionId || "");
  if (!/^cs_[A-Za-z0-9_]+$/.test(sessionId)) return json(res, 400, { ok: false, error: "Missing checkout session." });
  const Stripe = require("stripe");
  const stripe = new Stripe(key);
  let checkout;
  try {
    checkout = await stripe.checkout.sessions.retrieve(sessionId);
  } catch (error) {
    console.error("pet confirm", error.message);
    return json(res, 400, { ok: false, error: "That checkout could not be verified." });
  }
  const parsed = packFromSession(checkout);
  if (!parsed || parsed.email !== sessionToken.email) {
    return json(res, 403, { ok: false, error: "That payment does not match this email." });
  }
  if (checkout.payment_status !== "paid") {
    return json(res, 200, { ok: true, pending: true, account: publicAccount(await getAccount(sessionToken.email)) });
  }
  const result = await grantPack(parsed.email, checkout.id, parsed.pack.id);
  return json(res, 200, { ok: true, granted: result.granted, account: result.account });
};
