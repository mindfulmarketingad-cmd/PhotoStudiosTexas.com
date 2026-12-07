// Paid listing claims: storage, edit-link tokens and profile validation.
// Everything lives in the project's existing Vercel Blob store (public store, so private records use
// unguessable HMAC pathnames and never contain the raw edit token, only its SHA-256 hash).
const crypto = require("crypto");
const fs = require("fs");
const path = require("path");

const SITE = "https://photostudiostexas.com";

// Previews and local runs write to their own namespace so tests never touch production listings.
function namespace() {
  if (process.env.CLAIMS_NAMESPACE) return process.env.CLAIMS_NAMESPACE.replace(/[^a-z0-9-]/gi, "");
  const env = process.env.VERCEL_ENV;
  return !env || env === "production" ? "claims" : "claims-" + env;
}

function secret() {
  const s = process.env.CLAIMS_SECRET || process.env.PET_TOKEN_SECRET || process.env.BLOB_READ_WRITE_TOKEN || "";
  if (!s) throw new Error("No signing secret is configured.");
  return s;
}

function hmac(value) {
  return crypto.createHmac("sha256", secret()).update(String(value)).digest("hex").slice(0, 40);
}

function sha256(value) {
  return crypto.createHash("sha256").update(String(value)).digest("hex");
}

function safeEqual(a, b) {
  const x = Buffer.from(String(a)), y = Buffer.from(String(b));
  return x.length === y.length && crypto.timingSafeEqual(x, y);
}

// "/tx/richardson/sol-and-sage-studios/" -> "richardson--sol-and-sage-studios"
function studioKeyFromPath(p) {
  const m = /^\/tx\/([a-z0-9-]{1,80})\/([a-z0-9-]{1,120})\/?$/.exec(String(p || "").trim());
  return m ? `${m[1]}--${m[2]}` : "";
}

function pathFromKey(key) {
  const [city, slug] = String(key).split("--");
  return `/tx/${city}/${slug}/`;
}

const validKey = (k) => /^[a-z0-9-]{1,80}--[a-z0-9-]{1,120}$/.test(String(k || ""));

const recordPath = (key) => `${namespace()}/private/${hmac("rec:" + key)}.json`;
const indexPath = () => `${namespace()}/private/${hmac("index")}.json`;
const publicPath = (key) => `${namespace()}/public/${key}.json`;
const uploadPrefix = (key) => `listings/${namespace()}/${key}/`;

// ---------- storage ----------
function fileDir() {
  return process.env.CLAIMS_STORE_DIR || "";
}

async function readJson(pathname) {
  const dir = fileDir();
  if (dir) {
    const f = path.join(dir, pathname);
    return fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, "utf8")) : null;
  }
  // Blob overwrites are not read-your-writes consistent (readers can see the old copy for 10-60 s), so every
  // write goes to a new, unique "<pathname minus .json>/<timestamp>-<rand>.json" and reads list the folder
  // (strongly consistent) and open the newest version. Old versions are deleted after each write.
  const { list } = require("@vercel/blob");
  const base = pathname.replace(/\.json$/, "") + "/";
  const { blobs } = await list({ prefix: base, limit: 100 });
  if (!blobs.length) return null;
  const newest = blobs.reduce((x, y) => (y.pathname > x.pathname ? y : x));
  const r = await fetch(newest.url, { cache: "no-store" });
  if (r.status === 404) return null;
  if (!r.ok) throw new Error(`Could not read stored data (${r.status})`);
  return JSON.parse(await r.text());
}

async function writeJson(pathname, data) {
  const body = JSON.stringify(data);
  const dir = fileDir();
  if (dir) {
    const f = path.join(dir, pathname);
    fs.mkdirSync(path.dirname(f), { recursive: true });
    fs.writeFileSync(f, body);
    return;
  }
  const { put, list, del } = require("@vercel/blob");
  const base = pathname.replace(/\.json$/, "") + "/";
  const version = `${base}${String(Date.now()).padStart(15, "0")}-${crypto.randomBytes(4).toString("hex")}.json`;
  await put(version, body, {
    access: "public", addRandomSuffix: false, allowOverwrite: false,
    contentType: "application/json", cacheControlMaxAge: 60,
  });
  try {
    const { blobs } = await list({ prefix: base, limit: 100 });
    const old = blobs.filter((b) => b.pathname < version).map((b) => b.url);
    if (old.length) await del(old);
  } catch (e) { /* cleanup is best effort */ }
}

async function removeJson(pathname) {
  const dir = fileDir();
  if (dir) {
    const f = path.join(dir, pathname);
    if (fs.existsSync(f)) fs.unlinkSync(f);
    return;
  }
  const { list, del } = require("@vercel/blob");
  try {
    const { blobs } = await list({ prefix: pathname.replace(/\.json$/, "") + "/", limit: 100 });
    if (blobs.length) await del(blobs.map((b) => b.url));
  } catch (e) { /* already gone */ }
}

const getRecord = (key) => readJson(recordPath(key));
const getPublic = (key) => readJson(publicPath(key));

async function updateIndex(key, entry) {
  const idx = (await readJson(indexPath())) || { items: {} };
  if (entry) idx.items[key] = entry; else delete idx.items[key];
  await writeJson(indexPath(), idx);
}

async function saveRecord(rec) {
  rec.updatedAt = new Date().toISOString();
  await writeJson(recordPath(rec.studioKey), rec);
  await updateIndex(rec.studioKey, {
    studioKey: rec.studioKey, path: rec.path, studioName: rec.studioName, ownerName: rec.ownerName,
    ownerEmail: rec.ownerEmail, status: rec.status, pending: !!rec.pending,
    submittedAt: rec.submittedAt || null, updatedAt: rec.updatedAt,
  });
}

async function savePublic(rec) {
  await writeJson(publicPath(rec.studioKey), {
    claimed: rec.status === "active",
    path: rec.path,
    claimedAt: rec.claimedAt,
    approvedAt: rec.approvedAt || null,
    profile: rec.approved || null,
  });
}

// Test cleanup only (zz-test-- listings): removes the private record, public record and index entry.
async function purgeTest(key) {
  if (!String(key).startsWith("zz-test--")) throw new Error("Only test listings can be purged.");
  await removeJson(recordPath(key));
  await removeJson(publicPath(key));
  await updateIndex(key, null);
}

async function listIndex() {
  const idx = (await readJson(indexPath())) || { items: {} };
  return Object.values(idx.items).sort((a, b) => String(b.updatedAt).localeCompare(String(a.updatedAt)));
}

// ---------- tokens ----------
function newToken(key) {
  return `${key}.${crypto.randomBytes(24).toString("base64url")}`;
}

async function recordForToken(token) {
  const t = String(token || "");
  const i = t.indexOf(".");
  if (i < 3 || t.length > 200) return null;
  const key = t.slice(0, i);
  if (!validKey(key)) return null;
  const rec = await getRecord(key);
  if (!rec || rec.status !== "active" || !rec.tokenHash) return null;
  if (!safeEqual(sha256(t), rec.tokenHash)) return null;
  if (rec.expiresAt && Date.now() > Date.parse(rec.expiresAt)) return null;
  return rec;
}

function bearer(req) {
  const h = req.headers.authorization || "";
  return /^Bearer /i.test(h) ? h.slice(7).trim() : "";
}

function isAdmin(req) {
  const want = process.env.CLAIMS_ADMIN_TOKEN || "";
  const got = bearer(req);
  if (want.length < 20 || !got) return false;
  return safeEqual(sha256(got), sha256(want));
}

// ---------- profile validation ----------
const DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
const SOCIAL = ["instagram", "facebook", "tiktok", "youtube", "pinterest", "x", "linkedin"];

function text(v, max) {
  return String(v == null ? "" : v).replace(/\r\n/g, "\n").replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "").trim().slice(0, max);
}

function url(v, max = 300) {
  const s = text(v, max);
  if (!s) return "";
  try {
    const u = new URL(/^https?:\/\//i.test(s) ? s : "https://" + s);
    return /^https?:$/.test(u.protocol) && u.hostname.includes(".") ? u.toString() : "";
  } catch (e) {
    return "";
  }
}

function isBlobUrl(u) {
  try {
    const x = new URL(u);
    return x.protocol === "https:" && /\.blob\.vercel-storage\.com$/.test(x.hostname);
  } catch (e) {
    return false;
  }
}

function sanitizeProfile(input, key) {
  const p = input && typeof input === "object" ? input : {};
  const out = {
    description: text(p.description, 2500),
    phone: text(p.phone, 40),
    email: /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(text(p.email, 200)) ? text(p.email, 200) : "",
    website: url(p.website),
    bookingUrl: url(p.bookingUrl),
    address: text(p.address, 250),
    rates: text(p.rates, 1500),
    amenities: [],
    hours: {},
    social: {},
    photos: [],
  };
  let am = p.amenities;
  if (typeof am === "string") am = am.split(/[\n,]/);
  if (Array.isArray(am)) {
    out.amenities = [...new Set(am.map((a) => text(a, 60)).filter(Boolean))].slice(0, 25);
  }
  const hours = p.hours && typeof p.hours === "object" ? p.hours : {};
  for (const d of DAYS) {
    const v = text(hours[d], 60);
    if (v) out.hours[d] = v;
  }
  const social = p.social && typeof p.social === "object" ? p.social : {};
  for (const s of SOCIAL) {
    const v = url(social[s]);
    if (v) out.social[s] = v;
  }
  const prefix = "/" + uploadPrefix(key);
  const photos = Array.isArray(p.photos) ? p.photos : [];
  for (const ph of photos.slice(0, 12)) {
    const u = text(ph && ph.url, 600);
    if (!isBlobUrl(u)) continue;
    let pn = "";
    try { pn = decodeURIComponent(new URL(u).pathname); } catch (e) { continue; }
    if (!pn.startsWith(prefix)) continue; // only this listing's own uploads
    out.photos.push({ url: u, alt: text(ph.alt, 160) });
  }
  return out;
}

// ---------- http helpers ----------
function send(res, status, payload) {
  res.statusCode = status;
  res.setHeader("Content-Type", "application/json; charset=utf-8");
  res.setHeader("Cache-Control", "no-store");
  res.end(JSON.stringify(payload));
}

function allowedOrigin(req) {
  const origin = req.headers.origin || "";
  if (!origin) return false;
  try {
    const host = new URL(origin).hostname;
    return host === "photostudiostexas.com" || host.endsWith(".photostudiostexas.com")
      || host === "photostudiostexas.vercel.app" || host === "localhost" || host === "127.0.0.1"
      || (host.startsWith("photostudiostexas-") && host.endsWith(".vercel.app"));
  } catch (e) {
    return false;
  }
}

async function readBody(req) {
  if (req.body && typeof req.body === "object" && !Buffer.isBuffer(req.body)) return req.body;
  const chunks = [];
  for await (const c of req) chunks.push(Buffer.isBuffer(c) ? c : Buffer.from(c));
  const raw = Buffer.concat(chunks).toString("utf8");
  return raw ? JSON.parse(raw) : {};
}

module.exports = {
  SITE, DAYS, SOCIAL, namespace, hmac, sha256, studioKeyFromPath, pathFromKey, validKey, uploadPrefix,
  readJson, writeJson, purgeTest, getRecord, getPublic, saveRecord, savePublic, listIndex, removeJson, publicPath, recordPath,
  newToken, recordForToken, isAdmin, bearer, sanitizeProfile, send, allowedOrigin, readBody, text,
};
