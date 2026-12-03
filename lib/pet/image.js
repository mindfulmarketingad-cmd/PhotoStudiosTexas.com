const fs = require("fs");
const path = require("path");
const sharp = require("sharp");

const TEXT_MARK = fs.readFileSync(path.join(__dirname, "../../assets/pet-portraits/watermark-text.png"));
const BAR_MARK = fs.readFileSync(path.join(__dirname, "../../assets/pet-portraits/watermark-bar.png"));

const MAX_BYTES = 8 * 1024 * 1024;
const TYPES = {
  "image/jpeg": "jpeg",
  "image/png": "png",
  "image/webp": "webp",
  "image/gif": "gif",
};

function sniff(buffer) {
  if (buffer.length >= 3 && buffer[0] === 0xff && buffer[1] === 0xd8 && buffer[2] === 0xff) return "image/jpeg";
  if (buffer.length >= 8 && buffer[0] === 0x89 && buffer[1] === 0x50 && buffer[2] === 0x4e && buffer[3] === 0x47) return "image/png";
  if (buffer.length >= 12 && buffer.toString("ascii", 0, 4) === "RIFF" && buffer.toString("ascii", 8, 12) === "WEBP") return "image/webp";
  if (buffer.length >= 6 && (buffer.toString("ascii", 0, 6) === "GIF87a" || buffer.toString("ascii", 0, 6) === "GIF89a")) return "image/gif";
  return "";
}

function decodeUpload(input) {
  if (!input || typeof input !== "string") {
    const error = new Error("Upload a JPG, PNG, or WebP photo.");
    error.status = 400;
    throw error;
  }
  const match = /^data:(image\/[a-z0-9.+-]+);base64,([a-z0-9+/=\s]+)$/i.exec(input.trim());
  const b64 = match ? match[2] : input.trim();
  let buffer;
  try {
    buffer = Buffer.from(b64.replace(/\s/g, ""), "base64");
  } catch (e) {
    buffer = Buffer.alloc(0);
  }
  if (!buffer.length || buffer.length > MAX_BYTES) {
    const error = new Error(buffer.length > MAX_BYTES ? "That photo is larger than 8 MB." : "Upload a JPG, PNG, or WebP photo.");
    error.status = 400;
    throw error;
  }
  const mime = sniff(buffer);
  if (!TYPES[mime]) {
    const error = new Error("Use a JPG, PNG, or WebP photo. iPhone HEIC photos need to be saved as JPG first.");
    error.status = 400;
    throw error;
  }
  return { buffer, mime };
}

async function prepareForModel(buffer) {
  const jpeg = await sharp(buffer, { failOn: "none", pages: 1 })
    .rotate()
    .resize({ width: 768, height: 768, fit: "inside", withoutEnlargement: true })
    .jpeg({ quality: 86 })
    .toBuffer();
  return jpeg;
}

async function toJpeg(buffer, quality) {
  return sharp(buffer, { failOn: "none", pages: 1 }).rotate().jpeg({ quality }).toBuffer();
}

async function watermark(buffer) {
  const base = sharp(buffer, { failOn: "none", pages: 1 }).rotate();
  const meta = await base.metadata();
  const width = meta.width || 512;
  const height = meta.height || 512;
  const span = Math.ceil(Math.hypot(width, height)) + 40;
  const tile = await sharp(TEXT_MARK).resize({ width: Math.max(220, Math.round(width * 0.72)) }).png().toBuffer();
  const tileMeta = await sharp(tile).metadata();
  const stepX = tileMeta.width + 24;
  const stepY = Math.round(tileMeta.height * 2.4);
  const stamps = [];
  for (let y = 0; y < span; y += stepY) {
    for (let x = 0; x < span; x += stepX) stamps.push({ input: tile, left: x, top: y });
  }
  const grid = await sharp({
    create: { width: span, height: span, channels: 4, background: { r: 0, g: 0, b: 0, alpha: 0 } },
  }).composite(stamps).png().toBuffer();
  const rotated = await sharp(grid).rotate(-24, { background: { r: 0, g: 0, b: 0, alpha: 0 } }).png().toBuffer();
  const rotatedMeta = await sharp(rotated).metadata();
  const overlay = await sharp(rotated).extract({
    left: Math.max(0, Math.round((rotatedMeta.width - width) / 2)),
    top: Math.max(0, Math.round((rotatedMeta.height - height) / 2)),
    width,
    height,
  }).png().toBuffer();
  const barHeight = Math.max(36, Math.round(height * 0.09));
  const bar = await sharp(BAR_MARK).resize({ width, height: barHeight, fit: "fill" }).png().toBuffer();
  return base.composite([
    { input: overlay, top: 0, left: 0 },
    { input: bar, top: height - barHeight, left: 0 },
  ]).jpeg({ quality: 84 }).toBuffer();
}

module.exports = { decodeUpload, prepareForModel, toJpeg, watermark, MAX_BYTES };
