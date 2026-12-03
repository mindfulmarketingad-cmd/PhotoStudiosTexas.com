const catalog = require("../../data/pet-styles.json");

const PACKS = {
  starter: {
    id: "starter",
    name: "Starter",
    credits: 150,
    amount: 1200,
    price: "$12",
    detail: "150 portraits",
  },
  standard: {
    id: "standard",
    name: "Standard",
    credits: 350,
    amount: 2500,
    price: "$25",
    detail: "350 portraits",
    best: true,
  },
};

const FREE_LIMIT = Number(catalog.freeLimit) || 3;

function styleById(id) {
  return catalog.styles.find((style) => style.id === id) || null;
}

function fullPrompt(style) {
  return (
    style.prompt +
    " Keep the same pet: same species, breed, markings, and pose. Do not turn the pet into a person or a different animal. No text, no letters, no watermark, no frame."
  );
}

module.exports = { catalog, PACKS, FREE_LIMIT, styleById, fullPrompt };
