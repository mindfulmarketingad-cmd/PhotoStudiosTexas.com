const { json, rawBody } = require("../lib/pet/http");
const { grantPack, packFromSession } = require("../lib/pet/credits");

async function fulfill(session) {
  if (!session || session.payment_status === "unpaid") return { ok: true, skipped: true };
  const parsed = packFromSession(session);
  if (!parsed) return { ok: true, skipped: true };
  const result = await grantPack(parsed.email, session.id, parsed.pack.id);
  return { ok: true, granted: result.granted, credits: result.account.credits };
}

async function handler(req, res) {
  if (req.method !== "POST") return json(res, 405, { ok: false, error: "Method not allowed" });
  const secret = process.env.STRIPE_WEBHOOK_SECRET;
  const key = process.env.STRIPE_SECRET_KEY;
  if (!secret || !key) return json(res, 503, { ok: false, error: "Stripe webhook is not configured." });
  const Stripe = require("stripe");
  const stripe = new Stripe(key);
  const payload = await rawBody(req);
  let event;
  try {
    event = stripe.webhooks.constructEvent(payload, req.headers["stripe-signature"] || "", secret);
  } catch (error) {
    console.error("pet webhook signature", error.message);
    return json(res, 400, { ok: false, error: "Invalid signature." });
  }
  try {
    if (event.type === "checkout.session.completed" || event.type === "checkout.session.async_payment_succeeded") {
      const result = await fulfill(event.data.object);
      return json(res, 200, result);
    }
    if (event.type === "checkout.session.async_payment_failed") {
      return json(res, 200, { ok: true, skipped: true });
    }
    return json(res, 200, { ok: true, ignored: event.type });
  } catch (error) {
    console.error("pet webhook", error);
    return json(res, 500, { ok: false, error: "Could not add credits." });
  }
}

module.exports = handler;
module.exports.fulfill = fulfill;
module.exports.config = { api: { bodyParser: false } };
