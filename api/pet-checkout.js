const { json, allowedOrigin, readBody, siteOrigin, randomId } = require("../lib/pet/http");
const { readToken } = require("../lib/pet/token");
const { PACKS } = require("../lib/pet/catalog");

module.exports = async function handler(req, res) {
  if (req.method !== "POST") return json(res, 405, { ok: false, error: "Method not allowed" });
  if (!allowedOrigin(req)) return json(res, 403, { ok: false, error: "Forbidden" });
  const key = process.env.STRIPE_SECRET_KEY;
  if (!key) {
    return json(res, 503, {
      ok: false,
      code: "stripe_not_configured",
      error: "Card checkout is not turned on yet. STRIPE_SECRET_KEY still needs to be added.",
    });
  }
  let body;
  try {
    body = await readBody(req);
  } catch (e) {
    return json(res, 400, { ok: false, error: "Could not read that request." });
  }
  const session = readToken(body.token);
  if (!session) return json(res, 401, { ok: false, error: "Enter your email before buying credits." });
  const pack = PACKS[String(body.pack || "")];
  if (!pack) return json(res, 400, { ok: false, error: "Choose a credit pack." });
  const origin = siteOrigin(req);
  if (!origin) return json(res, 400, { ok: false, error: "Open checkout from the site." });
  const Stripe = require("stripe");
  const stripe = new Stripe(key);
  const suffix = randomId(4).slice(0, 8);
  try {
    const checkout = await stripe.checkout.sessions.create({
      mode: "payment",
      customer_email: session.email,
      client_reference_id: session.email,
      metadata: {
        product: "pet-portraits",
        pack: pack.id,
        credits: String(pack.credits),
        email: session.email,
      },
      line_items: [{
        quantity: 1,
        price_data: {
          currency: "usd",
          unit_amount: pack.amount,
          product_data: {
            name: `Pet portrait credits — ${pack.name}`,
            description: `${pack.credits} credits. 1 credit = 1 portrait. Credits never expire. No subscription.`,
          },
        },
      }],
      success_url: `${origin}/custom-pet-portraits/?checkout=success&session_id={CHECKOUT_SESSION_ID}`,
      cancel_url: `${origin}/custom-pet-portraits/?checkout=cancel`,
      integration_identifier: `pet_portraits_${suffix}`,
    });
    return json(res, 200, { ok: true, url: checkout.url });
  } catch (error) {
    console.error("pet checkout", error);
    return json(res, 502, { ok: false, error: "Checkout could not be started. Try again." });
  }
};
