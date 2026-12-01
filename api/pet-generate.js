const { json, allowedOrigin, readBody, clientIp, randomId } = require("../lib/pet/http");
const { readToken } = require("../lib/pet/token");
const { rateLimit, savePortrait, getAccount } = require("../lib/pet/store");
const { styleById } = require("../lib/pet/catalog");
const { reserveGeneration, releaseGeneration, publicAccount } = require("../lib/pet/credits");
const { decodeUpload, prepareForModel, toJpeg, watermark } = require("../lib/pet/image");
const { editImage, resolveProvider } = require("../lib/pet/providers");

async function handler(req, res) {
  if (req.method !== "POST") return json(res, 405, { ok: false, error: "Method not allowed" });
  if (!allowedOrigin(req)) return json(res, 403, { ok: false, error: "Forbidden" });
  let body;
  try {
    body = await readBody(req);
  } catch (e) {
    return json(res, 400, { ok: false, error: "Could not read that request." });
  }
  const session = readToken(body.token);
  if (!session) return json(res, 401, { ok: false, error: "Enter your email before generating." });
  const style = styleById(String(body.style || ""));
  if (!style) return json(res, 400, { ok: false, error: "Choose a style." });

  const ipLimit = await rateLimit(`gen-ip:${clientIp(req)}`, 20, 60 * 60 * 1000);
  const emailLimit = await rateLimit(`gen-email:${session.email}`, 12, 60 * 60 * 1000);
  if (!ipLimit.ok || !emailLimit.ok) {
    return json(res, 429, { ok: false, error: "Too many portraits in a short time. Wait and try again." });
  }

  let prepared;
  try {
    const upload = decodeUpload(body.image);
    prepared = await prepareForModel(upload.buffer);
  } catch (error) {
    return json(res, error.status || 400, { ok: false, error: error.message || "That photo could not be used." });
  }

  let reservation;
  try {
    reservation = await reserveGeneration(session.email);
  } catch (error) {
    console.error("pet reserve", error);
    return json(res, 503, { ok: false, error: "Portrait credits are not available yet." });
  }
  if (reservation.mode === "pay") {
    return json(res, 402, {
      ok: false,
      code: "payment_required",
      error: "The 3 free portraits are used. Buy a credit pack to continue.",
      account: reservation.account,
    });
  }

  try {
    const provider = resolveProvider();
    const edited = await editImage({ imageBuffer: prepared, style, provider });
    const clean = await toJpeg(edited.buffer, 92);
    const output = reservation.mode === "free" ? await watermark(clean) : clean;
    const id = randomId(16);
    await savePortrait(id, output, {
      email: session.email,
      style: style.id,
      paid: reservation.mode === "paid",
      provider: edited.provider,
      createdAt: new Date().toISOString(),
    });
    return json(res, 200, {
      ok: true,
      id,
      style: style.id,
      watermarked: reservation.mode === "free",
      provider: edited.provider,
      account: publicAccount(await getAccount(session.email)),
    });
  } catch (error) {
    console.error("pet generate", error);
    try {
      await releaseGeneration(session.email, reservation.mode);
    } catch (releaseError) {
      console.error("pet release", releaseError);
    }
    const account = publicAccount(await getAccount(session.email));
    const safe = error.message && error.message.length < 200 && !/[<>]/.test(error.message)
      ? error.message
      : "The portrait did not finish. Your free portrait or credit was not used. Try again.";
    return json(res, error.status || 502, { ok: false, error: safe, account });
  }
}

module.exports = handler;
