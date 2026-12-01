const sharp = require("sharp");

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

function escapeXml(value) {
  return String(value).replace(/[<>&'"]/g, (ch) => ({
    "<": "&lt;", ">": "&gt;", "&": "&amp;", "'": "&apos;", '"': "&quot;",
  }[ch]));
}

async function watermark(buffer) {
  const base = sharp(buffer, { failOn: "none", pages: 1 }).rotate();
  const meta = await base.metadata();
  const width = meta.width || 512;
  const height = meta.height || 512;
  const label = "Photo Studios Texas";
  const size = Math.max(22, Math.round(Math.min(width, height) / 16));
  const lines = [];
  const stepY = Math.round(size * 3.2);
  const stepX = Math.round(size * 13);
  for (let y = -height; y < height * 2; y += stepY) {
    for (let x = -width; x < width * 2; x += stepX) {
      lines.push(
        `<text x="${x}" y="${y}" class="shade">${escapeXml(label)}</text>` +
        `<text x="${x}" y="${y}" class="ink">${escapeXml(label)}</text>`
      );
    }
  }
  const bar = Math.max(36, Math.round(height * 0.09));
  const svg = `<?xml version="1.0" encoding="UTF-8"?>
<svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg">
  <style>
    .ink { fill: rgba(255,255,255,0.72); font-family: Arial, Helvetica, sans-serif; font-size: ${size}px; font-weight: 700; }
    .shade { fill: rgba(0,0,0,0.45); font-family: Arial, Helvetica, sans-serif; font-size: ${size}px; font-weight: 700; }
    .bar { fill: #ffffff; font-family: Arial, Helvetica, sans-serif; font-size: ${Math.round(size * 0.72)}px; font-weight: 700; }
  </style>
  <g transform="rotate(-24 ${Math.round(width / 2)} ${Math.round(height / 2)})">${lines.join("")}</g>
  <rect x="0" y="${height - bar}" width="${width}" height="${bar}" fill="rgba(17,17,17,0.78)"/>
  <text x="${Math.round(width / 2)}" y="${height - Math.round(bar * 0.32)}" text-anchor="middle" class="bar">${escapeXml(label)}</text>
</svg>`;
  return base.composite([{ input: Buffer.from(svg), top: 0, left: 0 }]).jpeg({ quality: 84 }).toBuffer();
}

module.exports = { decodeUpload, prepareForModel, toJpeg, watermark, MAX_BYTES };
