// Stripe webhook handling for Featured claims: activate on payment, deactivate on cancellation.
const core = require("./core");
const rq = require("./requests");
const { issueClaim, deactivateClaim } = require("./issue");

const AMOUNT = 4999; // $49.99/mo

function sessionEmail(s) {
  return String((s.customer_details && s.customer_details.email) || s.customer_email || "").trim().toLowerCase();
}

function isClaimSession(s) {
  if (!s || s.payment_status !== "paid") return false;
  if (String(s.currency || "").toLowerCase() !== "usd" || s.amount_total !== AMOUNT) return false;
  return core.validKey(s.client_reference_id) || !!s.subscription;
}

async function findKeyForSession(s) {
  if (core.validKey(s.client_reference_id)) return s.client_reference_id;
  const email = sessionEmail(s);
  if (!email) return "";
  const hit = (await rq.requestsByEmail(email))[0];
  if (hit) return hit.studioKey;
  const active = (await core.listIndex()).find((it) => String(it.ownerEmail).toLowerCase() === email);
  return active ? active.studioKey : "";
}

async function findBySubscription(sub) {
  for (const it of await core.listIndex()) {
    if (it.status !== "active" && it.status !== "canceled") continue;
    const rec = await core.getRecord(it.studioKey);
    if (!rec || !rec.stripe) continue;
    if ((sub.id && rec.stripe.subscriptionId === sub.id) || (sub.customer && rec.stripe.customerId === sub.customer && !rec.stripe.subscriptionId)) return rec;
  }
  return null;
}

async function activate(session, eventId) {
  const key = await findKeyForSession(session);
  const email = sessionEmail(session);
  if (!key) {
    await rq.sendOwnerAlert("", "Featured payment could not be matched to a listing", [
      "A $49.99 Featured payment arrived but no claim request matched it.",
      `Customer email: ${email || "(none)"}`, `Checkout session: ${session.id}`, "Match it by hand in the Stripe dashboard, then run issue-edit-link.",
    ]);
    return { ok: true, matched: false };
  }
  const existing = await core.getRecord(key);
  if (existing && existing.status === "active" && existing.stripe && existing.stripe.subscriptionId && existing.stripe.subscriptionId === session.subscription) {
    return { ok: true, duplicate: true, studioKey: key };
  }
  const req = await rq.getRequest(key);
  const slugName = key.split("--")[1].split("-").map((w) => w.charAt(0).toUpperCase() + w.slice(1)).join(" ");
  const studioName = (req && req.studioName) || (existing && existing.studioName) || slugName;
  const ownerName = (req && req.ownerName) || (existing && existing.ownerName) || (session.customer_details && session.customer_details.name) || "Studio owner";
  const ownerEmail = (req && req.email) || (existing && existing.ownerEmail) || email;
  if (!ownerEmail) return { ok: true, matched: false };
  const { rec, editUrl } = await issueClaim({
    key, studioName, ownerName, ownerEmail,
    stripe: { customerId: session.customer || "", subscriptionId: session.subscription || "", sessionId: session.id, paidEmail: email, lastEvent: eventId },
  });
  let mailed = true;
  try { await rq.sendActivated(rec, editUrl); } catch (e) { mailed = false; console.error("activation email failed", e); }
  try {
    await rq.sendOwnerAlert(key, `Featured listing activated: ${studioName}`, [
      `Payment received and ${studioName} is now Featured and Claimed.`, `Listing: ${core.SITE}${rec.path}`, `Owner: ${ownerName} <${ownerEmail}>`,
      mailed ? "The owner was emailed their edit link." : "The email with the owner's edit link FAILED. Send it by hand with issue-edit-link.",
    ]);
  } catch (e) { console.error("owner alert failed", e); }
  if (!mailed) throw new Error("activation email failed"); // non-2xx so Stripe retries; activation is idempotent
  return { ok: true, activated: key };
}

async function deactivate(sub, why) {
  const rec = await findBySubscription(sub);
  if (!rec) return { ok: true, matched: false };
  if (rec.status !== "active") return { ok: true, already: true };
  await deactivateClaim(rec, why);
  try {
    await rq.sendOwnerAlert(rec.studioKey, `Featured listing canceled: ${rec.studioName}`, [`The subscription ended (${why}). ${rec.studioName} is no longer Featured and its edit link was disabled.`, `Listing: ${core.SITE}${rec.path}`]);
  } catch (e) { console.error("owner alert failed", e); }
  return { ok: true, deactivated: rec.studioKey };
}

async function reactivate(sub) {
  const rec = await findBySubscription(sub);
  if (!rec || rec.status !== "canceled" || !rec.ownerEmail) return { ok: true, noop: true };
  const { rec: fresh, editUrl } = await issueClaim({ key: rec.studioKey, studioName: rec.studioName, ownerName: rec.ownerName, ownerEmail: rec.ownerEmail, stripe: {} });
  try { await rq.sendActivated(fresh, editUrl); } catch (e) { console.error("reactivation email failed", e); }
  return { ok: true, reactivated: rec.studioKey };
}

// Returns a result object, or null when the event is not a Featured-claim event.
async function handle(event) {
  const obj = event.data && event.data.object;
  if (!obj) return null;
  if (event.type === "checkout.session.completed" || event.type === "checkout.session.async_payment_succeeded") {
    return isClaimSession(obj) ? activate(obj, event.id) : null;
  }
  if (event.type === "customer.subscription.deleted") return deactivate(obj, "subscription deleted");
  if (event.type === "customer.subscription.updated") {
    if (["canceled", "unpaid", "incomplete_expired"].includes(obj.status)) return deactivate(obj, "subscription " + obj.status);
    if (obj.status === "active") return reactivate(obj);
    return { ok: true, noop: true };
  }
  return null;
}

module.exports = { handle, isClaimSession, AMOUNT };
