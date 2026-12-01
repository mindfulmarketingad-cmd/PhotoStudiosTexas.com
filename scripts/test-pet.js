#!/usr/bin/env node
// Local checks that do not need Stripe or Blob credentials.
const fs = require("fs");
const os = require("os");
const path = require("path");
const assert = require("assert");

const dir = fs.mkdtempSync(path.join(os.tmpdir(), "pet-store-"));
process.env.PET_STORE_DIR = dir;
process.env.PET_TOKEN_SECRET = "test-secret";
process.env.STRIPE_SECRET_KEY = "sk_test_123";
process.env.STRIPE_WEBHOOK_SECRET = "whsec_test_secret_value_1234567890";

const { signToken, readToken } = require("../lib/pet/token");
const { reserveGeneration, releaseGeneration, grantPack, publicAccount } = require("../lib/pet/credits");
const { decodeUpload, watermark } = require("../lib/pet/image");
const { fulfill } = require("../api/pet-webhook");
const Stripe = require("stripe");

async function main() {
  const email = "pet-test@example.com";
  const token = signToken(email);
  assert.strictEqual(readToken(token).email, email);
  assert.strictEqual(readToken(token + "x"), null);

  for (let i = 0; i < 3; i++) {
    const reserved = await reserveGeneration(email);
    assert.strictEqual(reserved.mode, "free");
    assert.strictEqual(reserved.account.freeRemaining, 2 - i);
  }
  const blocked = await reserveGeneration(email);
  assert.strictEqual(blocked.mode, "pay");
  assert.strictEqual(blocked.account.freeRemaining, 0);
  await releaseGeneration(email, "free");
  const again = await reserveGeneration(email);
  assert.strictEqual(again.mode, "free");
  const paid = await grantPack(email, "cs_test_1", "starter");
  assert.strictEqual(paid.granted, true);
  assert.strictEqual(paid.account.credits, 150);
  const replay = await grantPack(email, "cs_test_1", "starter");
  assert.strictEqual(replay.granted, false);
  assert.strictEqual(replay.account.credits, 150);
  const early = "early-credits@example.com";
  await grantPack(early, "cs_early", "starter");
  const freeFirst = await reserveGeneration(early);
  assert.strictEqual(freeFirst.mode, "free", "free portraits are used before credits");
  assert.strictEqual(freeFirst.account.credits, 150);
  const spent = await reserveGeneration(email);
  assert.strictEqual(spent.mode, "paid");
  assert.strictEqual(spent.account.credits, 149);

  assert.throws(() => decodeUpload("hello"), /JPG, PNG, or WebP/);
  assert.throws(() => decodeUpload(Buffer.from("not-an-image").toString("base64")), /JPG, PNG, or WebP/);

  const source = fs.readFileSync(path.join(__dirname, "../assets/pet-styles/source.jpg"));
  const marked = await watermark(source);
  assert.ok(marked.length > 1000);
  assert.ok(marked[0] === 0xff && marked[1] === 0xd8);
  const out = path.join(dir, "watermarked.jpg");
  fs.writeFileSync(out, marked);
  console.log("watermark", out, marked.length);

  const stripe = new Stripe("sk_test_123");
  const session = {
    id: "cs_test_webhook_1",
    payment_status: "paid",
    customer_email: email,
    metadata: { product: "pet-portraits", pack: "standard", email, credits: "350" },
  };
  const payload = JSON.stringify({
    id: "evt_test_1",
    object: "event",
    type: "checkout.session.completed",
    data: { object: session },
  });
  const header = stripe.webhooks.generateTestHeaderString({
    payload,
    secret: process.env.STRIPE_WEBHOOK_SECRET,
  });
  const event = stripe.webhooks.constructEvent(payload, header, process.env.STRIPE_WEBHOOK_SECRET);
  assert.strictEqual(event.type, "checkout.session.completed");
  assert.throws(() => stripe.webhooks.constructEvent(payload, header + "nope", process.env.STRIPE_WEBHOOK_SECRET));
  const result = await fulfill(event.data.object);
  assert.strictEqual(result.granted, true);
  const account = publicAccount(await require("../lib/pet/store").getAccount(email));
  assert.strictEqual(account.credits, 149 + 350);
  const second = await fulfill(event.data.object);
  assert.strictEqual(second.granted, false);

  console.log("pet logic ok", { credits: account.credits, freeUsed: account.freeUsed });
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
