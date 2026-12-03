const fs = require("fs");
const path = require("path");
const { sha256 } = require("./http");

const ROOT = "pet-portraits";
// The project's current Blob store is public. A private store can be selected with PET_BLOB_ACCESS=private.
const BLOB_ACCESS = process.env.PET_BLOB_ACCESS === "private" ? "private" : "public";

function fileMode() {
  return process.env.PET_STORE_DIR || "";
}

function blobLib() {
  return require("@vercel/blob");
}

function pathnameFor(kind, id) {
  return `${ROOT}/${kind}/${id}`;
}

function missingBlob(error) {
  if (!error) return false;
  let NotFound;
  try {
    NotFound = blobLib().BlobNotFoundError;
  } catch (e) {
    NotFound = null;
  }
  if (NotFound && error instanceof NotFound) return true;
  const text = `${error.name || ""} ${error.constructor && error.constructor.name || ""} ${error.message || ""}`;
  return /BlobNotFound|does not exist|not found/i.test(text);
}

async function readBlob(pathname) {
  const { get, head } = blobLib();
  let meta;
  try {
    meta = await head(pathname);
  } catch (error) {
    if (missingBlob(error)) return null;
    throw error;
  }
  // Public blobs are cached for at least a minute. A unique query skips that cache
  // so credit counts are read from the latest write.
  const url = new URL(meta.url);
  url.searchParams.set("t", String(Date.now()));
  const response = await fetch(url, { cache: "no-store" });
  if (response.status === 404) return null;
  if (!response.ok) throw new Error(`Could not read stored data (${response.status})`);
  return Buffer.from(await response.arrayBuffer());
}

async function readJson(pathname) {
  const dir = fileMode();
  if (dir) {
    const file = path.join(dir, pathname);
    if (!fs.existsSync(file)) return null;
    return JSON.parse(fs.readFileSync(file, "utf8"));
  }
  const bytes = await readBlob(pathname);
  if (!bytes) return null;
  return JSON.parse(bytes.toString("utf8"));
}

async function writeJson(pathname, data, { overwrite = true } = {}) {
  const body = JSON.stringify(data);
  const dir = fileMode();
  if (dir) {
    const file = path.join(dir, pathname);
    fs.mkdirSync(path.dirname(file), { recursive: true });
    if (!overwrite && fs.existsSync(file)) {
      const error = new Error("already exists");
      error.code = "exists";
      throw error;
    }
    fs.writeFileSync(file, body);
    return;
  }
  const { put } = blobLib();
  await put(pathname, body, {
    access: BLOB_ACCESS,
    addRandomSuffix: false,
    allowOverwrite: overwrite,
    contentType: "application/json",
    cacheControlMaxAge: 60,
  });
}

async function writeBytes(pathname, buffer, contentType) {
  const dir = fileMode();
  if (dir) {
    const file = path.join(dir, pathname);
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, buffer);
    return;
  }
  const { put } = blobLib();
  await put(pathname, buffer, {
    access: BLOB_ACCESS,
    addRandomSuffix: false,
    allowOverwrite: true,
    contentType,
    cacheControlMaxAge: 60,
  });
}

async function readBytes(pathname) {
  const dir = fileMode();
  if (dir) {
    const file = path.join(dir, pathname);
    if (!fs.existsSync(file)) return null;
    return fs.readFileSync(file);
  }
  return readBlob(pathname);
}

async function remove(pathname) {
  const dir = fileMode();
  if (dir) {
    const file = path.join(dir, pathname);
    if (fs.existsSync(file)) fs.unlinkSync(file);
    return;
  }
  const { del } = blobLib();
  await del(pathname);
}

function emptyAccount(email) {
  return { email, freeUsed: 0, credits: 0, createdAt: new Date().toISOString() };
}

function accountPath(email) {
  return pathnameFor("accounts", `${sha256(email)}.json`);
}

async function getAccount(email) {
  const data = await readJson(accountPath(email));
  if (!data) return emptyAccount(email);
  data.email = email;
  return data;
}

async function saveAccount(email, account) {
  account.email = email;
  account.updatedAt = new Date().toISOString();
  const stored = { ...account };
  delete stored.email;
  const dir = fileMode();
  if (dir) {
    await writeJson(accountPath(email), stored);
    return account;
  }
  // Optimistic concurrency: read etag, write ifMatch, retry.
  const { head, put } = blobLib();
  const pathname = accountPath(email);
  let etag;
  try {
    const meta = await head(pathname);
    etag = meta.etag;
  } catch (e) {
    etag = undefined;
  }
  const options = {
    access: BLOB_ACCESS,
    addRandomSuffix: false,
    allowOverwrite: true,
    contentType: "application/json",
    cacheControlMaxAge: 60,
  };
  if (etag) options.ifMatch = etag;
  await put(pathname, JSON.stringify(stored), options);
  return account;
}

function isConflict(error) {
  const name = error && (error.name || "");
  return name === "BlobPreconditionFailedError" || error.code === "exists"
    || /precondition|already exists|exist|conflict/i.test(String(error && error.message));
}

async function updateAccount(email, mutator) {
  let last;
  for (let attempt = 0; attempt < 6; attempt++) {
    const current = await getAccount(email);
    const next = await mutator({ ...current, fulfilled: undefined });
    try {
      return await saveAccount(email, next);
    } catch (error) {
      last = error;
      if (!isConflict(error)) throw error;
    }
  }
  throw last || new Error("Could not update the account.");
}

async function rateLimit(bucket, limit, windowMs) {
  const pathname = pathnameFor("ratelimit", `${sha256(bucket)}.json`);
  const now = Date.now();
  let limited = false;
  let retryAfter = 1;
  for (let attempt = 0; attempt < 5; attempt++) {
    const current = (await readJson(pathname)) || { hits: [] };
    const hits = (current.hits || []).filter((ts) => now - ts < windowMs);
    if (hits.length >= limit) {
      limited = true;
      retryAfter = Math.max(1, Math.ceil((hits[0] + windowMs - now) / 1000));
      break;
    }
    hits.push(now);
    try {
      await writeJson(pathname, { hits });
      return { ok: true };
    } catch (error) {
      if (!isConflict(error) && fileMode()) throw error;
      if (!isConflict(error) && attempt === 4) throw error;
    }
  }
  if (limited) return { ok: false, retryAfter };
  return { ok: true };
}

async function claimPayment(sessionId, record) {
  const pathname = pathnameFor("payments", `${sessionId.replace(/[^a-zA-Z0-9_-]/g, "")}.json`);
  try {
    await writeJson(pathname, record, { overwrite: false });
    return true;
  } catch (error) {
    if (error.code === "exists" || isConflict(error)) return false;
    throw error;
  }
}

async function releasePayment(sessionId) {
  const pathname = pathnameFor("payments", `${sessionId.replace(/[^a-zA-Z0-9_-]/g, "")}.json`);
  await remove(pathname);
}

async function savePortrait(id, buffer, meta) {
  await writeBytes(pathnameFor("results", `${id}.jpg`), buffer, "image/jpeg");
  await writeJson(pathnameFor("results", `${id}.json`), meta);
}

async function readPortrait(id) {
  if (!/^[a-f0-9]{32}$/.test(id)) return null;
  const meta = await readJson(pathnameFor("results", `${id}.json`));
  if (!meta) return null;
  const buffer = await readBytes(pathnameFor("results", `${id}.jpg`));
  if (!buffer) return null;
  return { meta, buffer };
}

module.exports = {
  getAccount, updateAccount, rateLimit, claimPayment, releasePayment, savePortrait, readPortrait,
};
