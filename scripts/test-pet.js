#!/usr/bin/env node
// Local checks that do not need Stripe or Blob credentials.
const fs = require("fs");
const os = require("os");
const path = require("path");
const assert = require("assert");

const dir = fs.mkdtempSync(path.join(os.tmpdir(), "pet-store-"));
process.env.PET_STORE_DIR = dir;
process.env.PET_TOKEN_SECRET = "test-secret";

const { signToken, readToken } = require("../lib/pet/token");
const { reserveGeneration, releaseGeneration, grantPack, publicAccount } = require("../lib/pet/credits");
const { decodeUpload, watermark } = require("../lib/pet/image");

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

  console.log("pet logic ok", { credits: spent.account.credits, freeUsed: spent.account.freeUsed });
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
