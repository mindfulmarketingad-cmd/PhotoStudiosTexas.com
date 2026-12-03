const { json } = require("../lib/pet/http");
const { readToken } = require("../lib/pet/token");
const { readPortrait } = require("../lib/pet/store");

module.exports = async function handler(req, res) {
  if (req.method !== "GET" && req.method !== "HEAD") return json(res, 405, { ok: false, error: "Method not allowed" });
  const url = new URL(req.url || "/", "https://photostudiostexas.com");
  const session = readToken(url.searchParams.get("token") || "");
  if (!session) return json(res, 401, { ok: false, error: "Enter your email again." });
  let result;
  try {
    result = await readPortrait(url.searchParams.get("id") || "");
  } catch (error) {
    console.error("headshot image", error);
    return json(res, 502, { ok: false, error: "The headshot could not be loaded." });
  }
  if (!result || result.meta.product !== "headshot" || result.meta.email !== session.email) {
    return json(res, 404, { ok: false, error: "That headshot is not available." });
  }
  const download = url.searchParams.get("download") === "1";
  res.statusCode = 200;
  res.setHeader("Content-Type", "image/jpeg");
  res.setHeader("Cache-Control", "private, max-age=3600");
  res.setHeader("Content-Length", String(result.buffer.length));
  res.setHeader("Content-Disposition", `${download ? "attachment" : "inline"}; filename="professional-headshot-${result.meta.style || "look"}.jpg"`);
  if (req.method === "HEAD") return res.end();
  res.end(result.buffer);
};
