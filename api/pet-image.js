const { json } = require("../lib/pet/http");
const { readToken } = require("../lib/pet/token");
const { readPortrait } = require("../lib/pet/store");

module.exports = async function handler(req, res) {
  if (req.method !== "GET" && req.method !== "HEAD") {
    return json(res, 405, { ok: false, error: "Method not allowed" });
  }
  const url = new URL(req.url || "/", "https://photostudiostexas.com");
  const id = url.searchParams.get("id") || "";
  const session = readToken(url.searchParams.get("token") || "");
  if (!session) return json(res, 401, { ok: false, error: "Enter your email again." });
  let portrait;
  try {
    portrait = await readPortrait(id);
  } catch (error) {
    console.error("pet image", error);
    return json(res, 502, { ok: false, error: "The portrait could not be loaded." });
  }
  if (!portrait || portrait.meta.email !== session.email) {
    return json(res, 404, { ok: false, error: "That portrait is not available." });
  }
  const download = url.searchParams.get("download") === "1";
  const name = `pet-portrait-${portrait.meta.style || "custom"}.jpg`;
  res.statusCode = 200;
  res.setHeader("Content-Type", "image/jpeg");
  res.setHeader("Cache-Control", "private, max-age=3600");
  res.setHeader("Content-Length", String(portrait.buffer.length));
  res.setHeader("Content-Disposition", `${download ? "attachment" : "inline"}; filename="${name}"`);
  if (req.method === "HEAD") return res.end();
  res.end(portrait.buffer);
};
