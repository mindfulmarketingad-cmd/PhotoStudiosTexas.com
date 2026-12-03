const { json, allowedOrigin, readBody } = require("../lib/pet/http");
const { readToken } = require("../lib/pet/token");
const { getAccount } = require("../lib/pet/store");
const { publicAccount } = require("../lib/pet/credits");

module.exports = async function handler(req, res) {
  if (req.method !== "POST") return json(res, 405, { ok: false, error: "Method not allowed" });
  if (!allowedOrigin(req)) return json(res, 403, { ok: false, error: "Forbidden" });
  let body;
  try {
    body = await readBody(req);
  } catch (e) {
    return json(res, 400, { ok: false, error: "Could not read that request." });
  }
  const header = String(req.headers.authorization || "");
  const token = header.startsWith("Bearer ") ? header.slice(7) : body.token;
  const session = readToken(token);
  if (!session) return json(res, 401, { ok: false, error: "Enter your email again." });
  const account = publicAccount(await getAccount(session.email));
  return json(res, 200, { ok: true, account });
};
