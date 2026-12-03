const crypto = require("crypto");
const { normalizeEmail } = require("./http");

const MAX_AGE_MS = 30 * 24 * 60 * 60 * 1000;

function secret() {
  return process.env.PET_TOKEN_SECRET || process.env.BLOB_READ_WRITE_TOKEN || "";
}

function signToken(email) {
  const key = secret();
  if (!key) {
    const error = new Error("Server cannot sign a session yet.");
    error.code = "config";
    throw error;
  }
  const payload = Buffer.from(JSON.stringify({
    email: normalizeEmail(email),
    exp: Date.now() + MAX_AGE_MS,
  })).toString("base64url");
  const sig = crypto.createHmac("sha256", key).update(payload).digest("base64url");
  return `${payload}.${sig}`;
}

function readToken(token) {
  const key = secret();
  if (!key || !token || !String(token).includes(".")) return null;
  const [payload, sig] = String(token).split(".");
  const expected = crypto.createHmac("sha256", key).update(payload).digest("base64url");
  const a = Buffer.from(sig);
  const b = Buffer.from(expected);
  if (a.length !== b.length || !crypto.timingSafeEqual(a, b)) return null;
  try {
    const data = JSON.parse(Buffer.from(payload, "base64url").toString("utf8"));
    if (!data.email || !data.exp || data.exp < Date.now()) return null;
    return { email: normalizeEmail(data.email) };
  } catch (e) {
    return null;
  }
}

module.exports = { signToken, readToken };
