const { json, rawBody } = require("../lib/pet/http");
const { verifySignature, headshotPurchase } = require("../lib/headshot/stripe");
const { grant } = require("../lib/headshot/credits");
const claims = require("../lib/claims/stripe-events");

const CHECKOUT = new Set(["checkout.session.completed", "checkout.session.async_payment_succeeded"]);

// Stripe sends the signed event here (hub account acct_1MOoSILlgxXvIOfe). One endpoint and one secret
// (STRIPE_WEBHOOK_SECRET) serve both products:
//  - headshot credit packs ($9.99): checkout.session.completed / async_payment_succeeded
//  - Featured listing claims ($49.99/mo): checkout.session.completed, customer.subscription.updated / deleted
// This handler verifies signatures only; it does not call the Stripe API, so STRIPE_SECRET_KEY is unused.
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
  const session = event.data && event.data.object;
  try {
    if (CHECKOUT.has(event.type)) {
      const purchase = headshotPurchase(session);
      if (purchase) {
        const result = await grant(purchase.email, session.id);
        return json(res, 200, { ok: true, granted: result.granted });
      }
    }
    const result = await claims.handle(event);
    if (result) return json(res, 200, result);
    return json(res, 200, { ok: true, ignored: true });
  } catch (error) {
    console.error("stripe webhook", event.type, error);
    return json(res, 500, { ok: false, error: "Could not process the event." });
  }
};
