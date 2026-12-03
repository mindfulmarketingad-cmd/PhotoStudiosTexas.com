const { json, allowedOrigin, readBody } = require("../lib/pet/http");
const { readToken } = require("../lib/pet/token");
const { getHeadshotAccount } = require("../lib/headshot/credits");

module.exports = async function handler(req, res) {
  if (req.method !== "POST") return json(res, 405, { ok: false, error: "Method not allowed" });
  if (!allowedOrigin(req)) return json(res, 403, { ok: false, error: "Forbidden" });
  let body;
  try {
    body = await readBody(req);
  } catch (e) {
    return json(res, 400, { ok: false, error: "Could not read that request." });
  }
  const session = readToken(body.token);
  if (!session) return json(res, 401, { ok: false, error: "Enter your email again." });
  try {
    return json(res, 200, { ok: true, account: await getHeadshotAccount(session.email) });
  } catch (error) {
    console.error("headshot account", error);
    return json(res, 503, { ok: false, error: "Your account could not be loaded. Try again." });
  }
};
