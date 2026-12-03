const { json, rawBody } = require("../lib/pet/http");
const { verifySignature, headshotPurchase } = require("../lib/headshot/stripe");
const { grant } = require("../lib/headshot/credits");

const HANDLED = new Set(["checkout.session.completed", "checkout.session.async_payment_succeeded"]);

// Stripe sends the signed event here after a payment. Add this URL as a webhook endpoint
// in the Stripe dashboard and set STRIPE_WEBHOOK_SECRET to its signing secret.
module.exports = async function handler(req, res) {
  if (req.method !== "POST") return json(res, 405, { ok: false, error: "Method not allowed" });
  const secret = process.env.STRIPE_WEBHOOK_SECRET || "";
  if (!secret) return json(res, 503, { ok: false, error: "Webhook is not configured." });
  const raw = await rawBody(req);
  if (!verifySignature(raw, req.headers["stripe-signature"], secret)) {
    return json(res, 400, { ok: false, error: "Bad signature." });
  }
  let event;
  try {
    event = JSON.parse(raw.toString("utf8"));
  } catch (e) {
    return json(res, 400, { ok: false, error: "Bad payload." });
  }
  if (!HANDLED.has(event.type)) return json(res, 200, { ok: true, ignored: true });
  const session = event.data && event.data.object;
  const purchase = headshotPurchase(session);
  if (!purchase) return json(res, 200, { ok: true, ignored: true });
  try {
    const result = await grant(purchase.email, session.id);
    return json(res, 200, { ok: true, granted: result.granted });
  } catch (error) {
    console.error("stripe webhook grant", error);
    return json(res, 500, { ok: false, error: "Could not apply credits." });
  }
};
