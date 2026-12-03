const crypto = require("crypto");

function json(res, status, payload) {
  res.statusCode = status;
  res.setHeader("Content-Type", "application/json; charset=utf-8");
  res.setHeader("Cache-Control", "no-store");
  res.end(JSON.stringify(payload));
}

function allowedOrigin(req) {
  const origin = req.headers.origin || "";
  if (!origin) return false;
  try {
    const host = new URL(origin).hostname;
    return host === "photostudiostexas.com" || host.endsWith(".photostudiostexas.com")
      || host === "photostudiostexas.vercel.app" || host === "localhost" || host === "127.0.0.1"
      || (host.startsWith("photostudiostexas-") && host.endsWith(".vercel.app"));
  } catch (e) {
    return false;
  }
}

function siteOrigin(req) {
  const origin = req.headers.origin;
  if (origin && allowedOrigin(req)) return origin.replace(/\/$/, "");
  const proto = String(req.headers["x-forwarded-proto"] || "https").split(",")[0].trim();
  const host = String(req.headers["x-forwarded-host"] || req.headers.host || "").split(",")[0].trim();
  const built = `${proto}://${host}`;
  if (!allowedOrigin({ headers: { origin: built } })) return "";
  return built;
}

async function readBody(req) {
  if (req.body && typeof req.body === "object" && !Buffer.isBuffer(req.body)) return req.body;
  const raw = await rawBody(req);
  if (!raw.length) return {};
  return JSON.parse(raw.toString("utf8"));
}

async function rawBody(req) {
  if (Buffer.isBuffer(req.rawBody)) return req.rawBody;
  if (typeof req.rawBody === "string") return Buffer.from(req.rawBody);
  const chunks = [];
  for await (const chunk of req) chunks.push(Buffer.isBuffer(chunk) ? chunk : Buffer.from(chunk));
  if (chunks.length) return Buffer.concat(chunks);
  if (Buffer.isBuffer(req.body)) return req.body;
  if (typeof req.body === "string") return Buffer.from(req.body);
  return Buffer.alloc(0);
}

function clientIp(req) {
  const forwarded = String(req.headers["x-forwarded-for"] || "").split(",")[0].trim();
  return forwarded || req.socket?.remoteAddress || "unknown";
}

function normalizeEmail(value) {
  return String(value || "").trim().toLowerCase();
}

function validEmail(value) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(value) && value.length <= 200;
}

function sha256(value) {
  return crypto.createHash("sha256").update(String(value)).digest("hex");
}

function randomId(bytes = 16) {
  return crypto.randomBytes(bytes).toString("hex");
}

module.exports = {
  json, allowedOrigin, siteOrigin, readBody, rawBody, clientIp, normalizeEmail, validEmail, sha256, randomId,
};
