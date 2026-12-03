const { FREE_LIMIT, PACK } = require("./catalog");
const { getAccount, updateAccount, claimPayment, releasePayment } = require("../pet/store");
const { normalizeEmail } = require("../pet/http");

// Headshot accounts live beside pet accounts under a prefixed key, so counts never mix.
const key = (email) => `headshot:${normalizeEmail(email)}`;

function publicAccount(account) {
  const freeUsed = Number(account.freeUsed) || 0;
  return {
    freeLimit: FREE_LIMIT,
    freeUsed,
    freeRemaining: Math.max(0, FREE_LIMIT - freeUsed),
    credits: Number(account.credits) || 0,
  };
}

async function getHeadshotAccount(email) {
  return publicAccount(await getAccount(key(email)));
}

// Paid credits are spent first, so a buyer never burns a free preview by accident.
async function reserve(email) {
  let mode = "pay";
  const account = await updateAccount(key(email), (current) => {
    const credits = Number(current.credits) || 0;
    const freeUsed = Number(current.freeUsed) || 0;
    if (credits > 0) {
      current.credits = credits - 1;
      mode = "paid";
    } else if (freeUsed < FREE_LIMIT) {
      current.freeUsed = freeUsed + 1;
      mode = "free";
    } else {
      mode = "pay";
    }
    return current;
  });
  return { mode, account: publicAccount(account) };
}

async function release(email, mode) {
  if (mode !== "free" && mode !== "paid") return getHeadshotAccount(email);
  const account = await updateAccount(key(email), (current) => {
    if (mode === "free") current.freeUsed = Math.max(0, (Number(current.freeUsed) || 0) - 1);
    if (mode === "paid") current.credits = (Number(current.credits) || 0) + 1;
    return current;
  });
  return publicAccount(account);
}

// Idempotent per Stripe checkout session id, so webhook retries never double-credit.
async function grant(email, sessionId) {
  const normalized = normalizeEmail(email);
  if (!normalized || !sessionId) {
    const error = new Error("Missing email or session.");
    error.status = 400;
    throw error;
  }
  const claimed = await claimPayment(`hs_${sessionId}`, {
    product: "headshot",
    email: normalized,
    credits: PACK.credits,
    at: new Date().toISOString(),
  });
  if (!claimed) return { granted: false, account: await getHeadshotAccount(normalized) };
  try {
    const account = await updateAccount(key(normalized), (current) => {
      current.credits = (Number(current.credits) || 0) + PACK.credits;
      return current;
    });
    return { granted: true, account: publicAccount(account) };
  } catch (error) {
    await releasePayment(`hs_${sessionId}`);
    throw error;
  }
}

module.exports = { publicAccount, getHeadshotAccount, reserve, release, grant };
