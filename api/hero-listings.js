// Public list of paid/claimed listings for the homepage featured slider.
// Returns no owner contact details. Does not change the claims store.
const core = require("../lib/claims/core");

function cityFromPath(p) {
  const m = /^\/tx\/([a-z0-9-]+)\//.exec(String(p || ""));
  if (!m) return "";
  return m[1].split("-").filter(Boolean).map((w) => w.charAt(0).toUpperCase() + w.slice(1)).join(" ");
}

function isFlagged(item, pub) {
  const profile = pub && pub.profile && typeof pub.profile === "object" ? pub.profile : {};
  return !!(item && (item.featured || item.placement === "featured"))
    || !!(pub && (pub.featured || pub.placement === "featured"))
    || !!(profile.featured || profile.placement === "featured");
}

module.exports = async function handler(req, res) {
  res.setHeader("Content-Type", "application/json; charset=utf-8");
  res.setHeader("Cache-Control", "public, s-maxage=60, stale-while-revalidate=300");
  if (req.method === "OPTIONS") {
    res.statusCode = 204;
    return res.end();
  }
  if (req.method !== "GET") {
    res.statusCode = 405;
    return res.end(JSON.stringify({ claimed: [] }));
  }
  try {
    const index = await core.listIndex();
    const claimed = [];
    for (const item of index) {
      if (!item || item.status !== "active") continue;
      const key = item.studioKey;
      if (!core.validKey(key)) continue;
      let pub = null;
      try {
        pub = await core.getPublic(key);
      } catch (err) {
        continue;
      }
      if (!pub || !pub.claimed) continue;
      const photos = pub.profile && Array.isArray(pub.profile.photos) ? pub.profile.photos : [];
      const photo = photos[0] && photos[0].url ? String(photos[0].url) : "";
      const path = item.path || core.pathFromKey(key);
      claimed.push({
        path,
        name: item.studioName || "",
        city: cityFromPath(path),
        photo,
        featured: true,
        priority: isFlagged(item, pub),
      });
    }
    claimed.sort((a, b) => Number(!!b.priority) - Number(!!a.priority));
    res.statusCode = 200;
    res.end(JSON.stringify({ claimed }));
  } catch (err) {
    res.statusCode = 200;
    res.end(JSON.stringify({ claimed: [] }));
  }
};
