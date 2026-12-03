const { PROVIDERS } = require("../pet/providers");

// Headshots must keep the person's face. Only these models edit a photo while preserving identity.
const IDENTITY_SAFE = ["pollinations", "gateway"];

function notReady() {
  const error = new Error("The headshot generator is not switched on yet. Please check back soon.");
  error.status = 503;
  error.code = "config";
  return error;
}

function pick(env) {
  const explicit = String(env.HEADSHOT_IMAGE_PROVIDER || "").trim().toLowerCase();
  if (explicit) return explicit;
  if (env.AI_GATEWAY_API_KEY || env.VERCEL_OIDC_TOKEN) return "gateway";
  const shared = String(env.IMAGE_PROVIDER || "").trim().toLowerCase();
  if (shared) return shared;
  if (env.POLLINATIONS_API_KEY) return "pollinations";
  if (env.HF_TOKEN) return "huggingface";
  if (env.CLOUDFLARE_API_TOKEN && env.CLOUDFLARE_ACCOUNT_ID) return "cloudflare";
  return "hf-space";
}

function resolveHeadshotProvider(env = process.env) {
  const provider = pick(env);
  if (!PROVIDERS.includes(provider)) throw notReady();
  if (!IDENTITY_SAFE.includes(provider) && env.HEADSHOT_ALLOW_FREE_MODEL !== "1") throw notReady();
  return provider;
}

module.exports = { resolveHeadshotProvider, IDENTITY_SAFE };
