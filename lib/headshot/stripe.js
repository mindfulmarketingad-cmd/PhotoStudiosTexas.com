const crypto = require("crypto");
const { normalizeEmail, validEmail } = require("../pet/http");
const { PACK } = require("./catalog");

const TOLERANCE_SECONDS = 300;
const REF_PREFIX = "hs_";

// Verifies Stripe's `Stripe-Signature` header against the raw request body.
function verifySignature(rawBody, header, secret, now = Date.now()) {
  if (!secret || !header) return false;
  const parts = String(header).split(",").map((part) => part.trim().split("="));
  const timestamp = (parts.find(([k]) => k === "t") || [])[1];
  const signatures = parts.filter(([k]) => k === "v1").map(([, v]) => v);
  if (!timestamp || !signatures.length) return false;
  if (Math.abs(now / 1000 - Number(timestamp)) > TOLERANCE_SECONDS) return false;
  const expected = crypto.createHmac("sha256", secret).update(`${timestamp}.`).update(rawBody).digest("hex");
  const expectedBuffer = Buffer.from(expected);
  return signatures.some((sig) => {
    const given = Buffer.from(sig);
    return given.length === expectedBuffer.length && crypto.timingSafeEqual(given, expectedBuffer);
  });
}

// The page adds client_reference_id=hs_<base64url email> to the payment link, so credits
// land on the email the visitor used here, even if they type another one at checkout.
function referenceFor(email) {
  const encoded = Buffer.from(normalizeEmail(email)).toString("base64url");
  const value = REF_PREFIX + encoded;
  return value.length <= 200 ? value : "";
}

function emailFromReference(ref) {
  if (typeof ref !== "string" || !ref.startsWith(REF_PREFIX)) return "";
  try {
    const email = normalizeEmail(Buffer.from(ref.slice(REF_PREFIX.length), "base64url").toString("utf8"));
    return validEmail(email) ? email : "";
  } catch (e) {
    return "";
  }
}

// Returns { email } when a completed checkout session is a paid headshot purchase.
function headshotPurchase(session, env = process.env) {
  if (!session || session.payment_status !== "paid") return null;
  if (session.amount_total !== PACK.amount || String(session.currency || "").toLowerCase() !== "usd") return null;
  const fromRef = emailFromReference(session.client_reference_id);
  if (fromRef) return { email: fromRef };
  const linkId = String(env.HEADSHOT_PAYMENT_LINK_ID || "").trim();
  if (linkId && session.payment_link === linkId) {
    const email = normalizeEmail((session.customer_details && session.customer_details.email) || session.customer_email || "");
    if (validEmail(email)) return { email };
  }
  return null;
}

module.exports = { verifySignature, referenceFor, emailFromReference, headshotPurchase, REF_PREFIX };
