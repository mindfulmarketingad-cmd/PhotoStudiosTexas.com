const { FREE_LIMIT, PACKS } = require("./catalog");
const { getAccount, updateAccount, claimPayment, releasePayment } = require("./store");
const { normalizeEmail } = require("./http");

function publicAccount(account) {
  const freeUsed = Number(account.freeUsed) || 0;
  const credits = Number(account.credits) || 0;
  return {
    email: account.email,
    freeLimit: FREE_LIMIT,
    freeUsed,
    freeRemaining: Math.max(0, FREE_LIMIT - freeUsed),
    credits,
  };
}

async function reserveGeneration(email) {
  let mode = "pay";
  const account = await updateAccount(email, (current) => {
    const freeUsed = Number(current.freeUsed) || 0;
    const credits = Number(current.credits) || 0;
    if (freeUsed < FREE_LIMIT) {
      current.freeUsed = freeUsed + 1;
      mode = "free";
    } else if (credits > 0) {
      current.credits = credits - 1;
      mode = "paid";
    } else {
      mode = "pay";
    }
    return current;
  });
  return { mode, account: publicAccount(account) };
}

async function releaseGeneration(email, mode) {
  if (mode !== "free" && mode !== "paid") return getAccount(email);
  return updateAccount(email, (current) => {
    if (mode === "free") current.freeUsed = Math.max(0, (Number(current.freeUsed) || 0) - 1);
    if (mode === "paid") current.credits = (Number(current.credits) || 0) + 1;
    return current;
  });
}

async function grantPack(email, sessionId, packId) {
  const pack = PACKS[packId];
  const normalized = normalizeEmail(email);
  if (!pack || !normalized || !sessionId) {
    const error = new Error("Unknown credit pack.");
    error.status = 400;
    throw error;
  }
  const claimed = await claimPayment(sessionId, {
    email: normalized,
    pack: pack.id,
    credits: pack.credits,
    at: new Date().toISOString(),
  });
  if (!claimed) {
    return { granted: false, account: publicAccount(await getAccount(normalized)) };
  }
  try {
    const account = await updateAccount(normalized, (current) => {
      current.credits = (Number(current.credits) || 0) + pack.credits;
      return current;
    });
    return { granted: true, account: publicAccount(account) };
  } catch (error) {
    await releasePayment(sessionId);
    throw error;
  }
}

function packFromSession(session) {
  const meta = session.metadata || {};
  if (meta.product !== "pet-portraits") return null;
  const pack = PACKS[meta.pack];
  const email = normalizeEmail(meta.email);
  if (!pack || !email) return null;
  const paidEmail = normalizeEmail(
    (session.customer_details && session.customer_details.email) || session.customer_email || ""
  );
  if (paidEmail && paidEmail !== email) return null;
  return { pack, email };
}

module.exports = {
  publicAccount, reserveGeneration, releaseGeneration, grantPack, packFromSession,
};
