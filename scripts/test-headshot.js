#!/usr/bin/env node
// Local checks for the headshot payment path. No Stripe, Blob, or image-model credentials needed.
const fs = require("fs");
const os = require("os");
const path = require("path");
const assert = require("assert");
const crypto = require("crypto");
const { Readable } = require("stream");

const dir = fs.mkdtempSync(path.join(os.tmpdir(), "headshot-store-"));
process.env.PET_STORE_DIR = dir;
process.env.PET_TOKEN_SECRET = "test-secret";
process.env.STRIPE_WEBHOOK_SECRET = "whsec_test";

const { verifySignature, referenceFor, emailFromReference, headshotPurchase } = require("../lib/headshot/stripe");
const { reserve, release, grant, getHeadshotAccount } = require("../lib/headshot/credits");
const { resolveHeadshotProvider } = require("../lib/headshot/provider");
const { lookById, headshotPrompt, PACK, FREE_LIMIT } = require("../lib/headshot/catalog");
const webhook = require("../api/stripe-webhook");

function sign(body, secret = "whsec_test", t = Math.floor(Date.now() / 1000)) {
  const v1 = crypto.createHmac("sha256", secret).update(`${t}.${body}`).digest("hex");
  return `t=${t},v1=${v1}`;
}

function call(body, header) {
  const req = Readable.from([Buffer.from(body)]);
  req.method = "POST";
  req.headers = header ? { "stripe-signature": header } : {};
  const res = { headers: {}, setHeader(k, v) { this.headers[k] = v; }, end(text) { this.body = text; } };
  return webhook(req, res).then(() => ({ status: res.statusCode, body: JSON.parse(res.body) }));
}

function event(type, over = {}) {
  const email = over.email || "buyer@example.com";
  return JSON.stringify({
    type,
    data: { object: {
      id: over.id || "cs_test_1",
      payment_status: over.status || "paid",
      amount_total: over.amount === undefined ? 999 : over.amount,
      currency: "usd",
      client_reference_id: over.ref === undefined ? referenceFor(email) : over.ref,
      customer_details: { email: over.stripeEmail || email },
      payment_link: over.link,
    } },
  });
}

async function main() {
  assert.strictEqual(PACK.amount, 999);
  assert.ok(lookById("clean-white"));
  assert.ok(/same person/.test(headshotPrompt(lookById("clean-white"))));

  // signature checks
  const body = '{"a":1}';
  assert.ok(verifySignature(Buffer.from(body), sign(body), "whsec_test"));
  assert.ok(!verifySignature(Buffer.from(body), sign(body, "other"), "whsec_test"), "wrong secret");
  assert.ok(!verifySignature(Buffer.from(body + " "), sign(body), "whsec_test"), "tampered body");
  assert.ok(!verifySignature(Buffer.from(body), sign(body, "whsec_test", 1000), "whsec_test"), "stale timestamp");
  assert.ok(!verifySignature(Buffer.from(body), "", "whsec_test"));

  // email reference round trip
  assert.strictEqual(emailFromReference(referenceFor("A.B+c@Example.com")), "a.b+c@example.com");
  assert.strictEqual(emailFromReference("hs_!!!"), "");
  assert.strictEqual(emailFromReference("pet_abc"), "");

  // purchase detection
  const base = JSON.parse(event("checkout.session.completed")).data.object;
  assert.deepStrictEqual(headshotPurchase(base), { email: "buyer@example.com" });
  assert.strictEqual(headshotPurchase({ ...base, amount_total: 1200 }), null, "pet pack amount is not a headshot");
  assert.strictEqual(headshotPurchase({ ...base, payment_status: "unpaid" }), null);
  assert.strictEqual(headshotPurchase({ ...base, client_reference_id: null }), null, "no reference and no link id");
  assert.deepStrictEqual(
    headshotPurchase({ ...base, client_reference_id: null, payment_link: "plink_1" }, { HEADSHOT_PAYMENT_LINK_ID: "plink_1" }),
    { email: "buyer@example.com" });

  // webhook end to end
  assert.strictEqual((await call(event("checkout.session.completed"), undefined)).status, 400, "missing signature");
  const good = event("checkout.session.completed");
  let r = await call(good, sign(good));
  assert.deepStrictEqual(r.body, { ok: true, granted: true });
  assert.strictEqual((await getHeadshotAccount("buyer@example.com")).credits, PACK.credits);
  r = await call(good, sign(good));
  assert.strictEqual(r.body.granted, false, "retry must not double credit");
  assert.strictEqual((await getHeadshotAccount("buyer@example.com")).credits, PACK.credits);
  const other = event("checkout.session.completed", { id: "cs_test_2", amount: 1200, email: "x@example.com" });
  r = await call(other, sign(other));
  assert.ok(r.body.ignored, "other products ignored");
  const refunded = event("charge.refunded");
  assert.ok((await call(refunded, sign(refunded))).body.ignored);
  const unpaid = event("checkout.session.completed", { id: "cs_test_3", status: "unpaid", email: "late@example.com" });
  assert.ok((await call(unpaid, sign(unpaid))).body.ignored);
  const later = event("checkout.session.async_payment_succeeded", { id: "cs_test_3", email: "late@example.com" });
  assert.strictEqual((await call(later, sign(later))).body.granted, true, "async payment grants");

  // free previews, credits, and refunds on failure
  const email = "preview@example.com";
  for (let i = 0; i < FREE_LIMIT; i++) {
    const got = await reserve(email);
    assert.strictEqual(got.mode, "free");
    assert.strictEqual(got.account.freeRemaining, FREE_LIMIT - 1 - i);
  }
  assert.strictEqual((await reserve(email)).mode, "pay");
  await release(email, "free");
  assert.strictEqual((await reserve(email)).mode, "free", "failed preview is returned");
  await grant(email, "cs_test_9");
  const paid = await reserve(email);
  assert.strictEqual(paid.mode, "paid");
  assert.strictEqual(paid.account.credits, PACK.credits - 1);
  const back = await release(email, "paid");
  assert.strictEqual(back.credits, PACK.credits);
  // headshot and pet accounts stay separate
  const { getAccount } = require("../lib/pet/store");
  assert.strictEqual((await getAccount(email)).credits || 0, 0, "pet account untouched");

  // provider guard: the weak free model must not be sold as a headshot generator
  assert.throws(() => resolveHeadshotProvider({}), /not switched on/);
  assert.throws(() => resolveHeadshotProvider({ IMAGE_PROVIDER: "hf-space" }), /not switched on/);
  assert.strictEqual(resolveHeadshotProvider({ AI_GATEWAY_API_KEY: "k" }), "gateway");
  assert.strictEqual(resolveHeadshotProvider({ POLLINATIONS_API_KEY: "k" }), "pollinations");
  assert.strictEqual(resolveHeadshotProvider({ HEADSHOT_IMAGE_PROVIDER: "gateway" }), "gateway");
  assert.strictEqual(resolveHeadshotProvider({ HEADSHOT_ALLOW_FREE_MODEL: "1" }), "hf-space");

  console.log("headshot logic ok");
}

main().catch((error) => { console.error(error); process.exit(1); });
