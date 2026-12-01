#!/usr/bin/env node
// Build style-picker thumbnails with the same free image provider the site uses.
const fs = require("fs");
const path = require("path");
const sharp = require("sharp");
const catalog = require("../data/pet-styles.json");
const { editImage } = require("../lib/pet/providers");

const outDir = path.join(__dirname, "../assets/pet-styles");
const force = process.argv.includes("--force");

async function one(style, source) {
  const dest = path.join(outDir, `${style.id}.jpg`);
  if (!force && fs.existsSync(dest) && fs.statSync(dest).size > 1000) {
    console.log("skip", style.id);
    return;
  }
  let last;
  for (let attempt = 1; attempt <= 6; attempt++) {
    try {
      const result = await editImage({ imageBuffer: source, style, provider: "hf-space" });
      const jpeg = await sharp(result.buffer, { failOn: "none" }).jpeg({ quality: 82 }).toBuffer();
      fs.writeFileSync(dest, jpeg);
      console.log("ok", style.id, jpeg.length);
      await new Promise((resolve) => setTimeout(resolve, 2500));
      return;
    } catch (error) {
      last = error;
      console.error("fail", style.id, attempt, error.message);
      await new Promise((resolve) => setTimeout(resolve, 12000 * attempt));
    }
  }
  throw last;
}

async function main() {
  const source = await sharp(path.join(outDir, "source.jpg"))
    .rotate()
    .resize({ width: 768, height: 768, fit: "inside", withoutEnlargement: true })
    .jpeg({ quality: 86 })
    .toBuffer();
  const queue = catalog.styles.slice();
  async function worker() {
    while (queue.length) {
      const style = queue.shift();
      await one(style, source);
    }
  }
  await worker();
  console.log("thumbnails ready", catalog.styles.length);
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
