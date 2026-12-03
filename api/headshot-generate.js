const sharp = require("sharp");
const { json, allowedOrigin, readBody, clientIp, randomId } = require("../lib/pet/http");
const { readToken } = require("../lib/pet/token");
const { rateLimit, savePortrait } = require("../lib/pet/store");
const { decodeUpload, prepareForModel, toJpeg, watermark } = require("../lib/pet/image");
const { editImage } = require("../lib/pet/providers");
const { lookById, headshotPrompt, modelSettings, PREVIEW_MAX_PX } = require("../lib/headshot/catalog");
const { reserve, release, getHeadshotAccount } = require("../lib/headshot/credits");
const { resolveHeadshotProvider } = require("../lib/headshot/provider");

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
  const look = lookById(String(body.look || ""));
  if (!look) return json(res, 400, { ok: false, error: "Choose a look." });

  let provider;
  try {
    provider = resolveHeadshotProvider();
  } catch (error) {
    return json(res, error.status || 503, { ok: false, error: error.message });
  }

  try {
    const ipLimit = await rateLimit(`hs-gen-ip:${clientIp(req)}`, 20, 60 * 60 * 1000);
    const emailLimit = await rateLimit(`hs-gen-email:${session.email}`, 15, 60 * 60 * 1000);
    if (!ipLimit.ok || !emailLimit.ok) {
      return json(res, 429, { ok: false, error: "Too many headshots in a short time. Wait and try again." });
    }
  } catch (error) {
    console.error("headshot rate limit", error);
    return json(res, 503, { ok: false, error: "Headshots are not available right now. Try again in a moment." });
  }

  let prepared;
  try {
    prepared = await prepareForModel(decodeUpload(body.image).buffer);
  } catch (error) {
    return json(res, error.status || 400, { ok: false, error: error.message || "That photo could not be used." });
  }

  let reservation;
  try {
    reservation = await reserve(session.email);
  } catch (error) {
    console.error("headshot reserve", error);
    return json(res, 503, { ok: false, error: "Headshots are not available right now. Try again in a moment." });
  }
  if (reservation.mode === "pay") {
    return json(res, 402, {
      ok: false,
      code: "payment_required",
      error: "Your free previews are used. Unlock headshots to continue.",
      account: reservation.account,
    });
  }

  try {
    const edited = await editImage({
      imageBuffer: prepared,
      style: modelSettings(),
      prompt: headshotPrompt(look),
      provider,
    });
    let output = await toJpeg(edited.buffer, 92);
    if (reservation.mode === "free") {
      const small = await sharp(output).resize({ width: PREVIEW_MAX_PX, height: PREVIEW_MAX_PX, fit: "inside", withoutEnlargement: true }).jpeg({ quality: 82 }).toBuffer();
      output = await watermark(small);
    }
    const id = randomId(16);
    await savePortrait(id, output, {
      product: "headshot",
      email: session.email,
      style: look.id,
      paid: reservation.mode === "paid",
      provider: edited.provider,
      createdAt: new Date().toISOString(),
    });
    return json(res, 200, {
      ok: true,
      id,
      look: look.id,
      watermarked: reservation.mode === "free",
      account: reservation.account,
    });
  } catch (error) {
    console.error("headshot generate", error);
    let account = reservation.account;
    try {
      account = await release(session.email, reservation.mode);
    } catch (releaseError) {
      console.error("headshot release", releaseError);
    }
    const safe = error.message && error.message.length < 200 && !/[<>]/.test(error.message)
      ? error.message
      : "The headshot did not finish. Your preview or credit was not used. Try again.";
    return json(res, error.status || 502, { ok: false, error: safe, account });
  }
}

module.exports = handler;
