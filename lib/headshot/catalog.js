const catalog = require("../../data/headshot-styles.json");

const FREE_LIMIT = Number(catalog.freeLimit) || 2;
const PACK = {
  credits: Number(catalog.pack.credits) || 10,
  amount: Number(catalog.pack.amount) || 999,
  price: catalog.pack.price || "$9.99",
};
const PREVIEW_MAX_PX = 640;

function lookById(id) {
  return catalog.looks.find((look) => look.id === id) || null;
}

function headshotPrompt(look) {
  return (
    "Edit this photo into a professional headshot of the same person. Keep the exact same face, facial features, " +
    "skin tone, hair, age, and expression so the person is clearly recognizable. Do not change who they are. " +
    "Head and shoulders, centered, eye level, soft flattering light, sharp focus on the eyes, natural skin texture. " +
    look.prompt +
    " No text, no logos, no watermark, no frame."
  );
}

// instruct-pix2pix style settings, used only by the hf-space provider.
function modelSettings() {
  return { steps: 24, textCfg: 8, imageCfg: 1.4 };
}

module.exports = { catalog, FREE_LIMIT, PACK, PREVIEW_MAX_PX, lookById, headshotPrompt, modelSettings };
