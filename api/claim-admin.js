// Admin API for paid listing claims. Auth: "Authorization: Bearer <CLAIMS_ADMIN_TOKEN>".
// Actions (POST JSON): list, get, issue, approve, reject, revoke.
const core = require("../lib/claims/core");
const rq = require("../lib/claims/requests");

function siteBase(req) {
  const env = process.env.VERCEL_ENV;
  if (!env || env === "production") return core.SITE;
  return `https://${req.headers["x-forwarded-host"] || req.headers.host}`;
}

function view(rec) {
  const { tokenHash, ...rest } = rec;
  return rest;
}

async function pageExists(p) {
  try {
    const r = await fetch(core.SITE + p, { method: "HEAD", redirect: "follow" });
    return r.ok;
  } catch (e) {
    return false;
  }
}

module.exports = async function handler(req, res) {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return core.send(res, 405, { ok: false, error: "Method not allowed" });
  }
  if (!core.isAdmin(req)) return core.send(res, 401, { ok: false, error: "Unauthorized" });
  try {
    const b = await core.readBody(req);
    const action = String(b.action || "");

    if (action === "list") return core.send(res, 200, { ok: true, items: await core.listIndex(), namespace: core.namespace() });

    if (action === "requests") return core.send(res, 200, { ok: true, items: await rq.listRequests(), namespace: core.namespace() });
    if (action === "delete-request") {
      const rk = core.validKey(b.studioKey) ? b.studioKey : "";
      if (!rk) return core.send(res, 400, { ok: false, error: "Bad studioKey." });
      await rq.deleteRequest(rk);
      rq.forgetWatched();
      return core.send(res, 200, { ok: true });
    }

    if (action === "issue") {
      const key = core.studioKeyFromPath(b.path);
      if (!key) return core.send(res, 400, { ok: false, error: "Path must look like /tx/<city>/<studio>/" });
      const ownerName = core.text(b.ownerName, 120);
      const ownerEmail = core.text(b.ownerEmail, 200);
      const studioName = core.text(b.studioName, 200);
      if (!ownerName || !studioName || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(ownerEmail)) {
        return core.send(res, 400, { ok: false, error: "studioName, ownerName and a valid ownerEmail are required." });
      }
      // On production the listing page must exist (paths under /tx/zz-test/ are allowed for end-to-end tests; no page exists there).
      if (core.namespace() === "claims" && !key.startsWith("zz-test--") && !(await pageExists(core.pathFromKey(key)))) {
        return core.send(res, 400, { ok: false, error: "No listing page exists at that path." });
      }
      const now = new Date().toISOString();
      const rec = (await core.getRecord(key)) || { v: 1, studioKey: key, createdAt: now, claimedAt: now, draft: null, approved: null };
      const token = core.newToken(key);
      Object.assign(rec, {
        path: core.pathFromKey(key), studioName, ownerName, ownerEmail, status: "active",
        tokenHash: core.sha256(token), tokenIssuedAt: now, pending: !!rec.pending,
      });
      await core.saveRecord(rec);
      await core.savePublic(rec);
      return core.send(res, 200, { ok: true, studioKey: key, editUrl: `${siteBase(req)}/edit-listing/#k=${token}` });
    }

    const key = core.validKey(b.studioKey) ? b.studioKey : "";
    const rec = key ? await core.getRecord(key) : null;
    if (!rec) return core.send(res, 404, { ok: false, error: "Unknown listing." });

    if (action === "get") return core.send(res, 200, { ok: true, record: view(rec) });

    if (action === "approve") {
      if (!rec.draft) return core.send(res, 400, { ok: false, error: "Nothing to approve." });
      rec.approved = rec.draft; rec.approvedAt = new Date().toISOString(); rec.pending = false; rec.rejectedNote = "";
      await core.saveRecord(rec);
      await core.savePublic(rec);
      return core.send(res, 200, { ok: true });
    }
    if (action === "reject") {
      rec.pending = false; rec.rejectedNote = core.text(b.note, 500) || "Please review and resubmit.";
      await core.saveRecord(rec);
      return core.send(res, 200, { ok: true });
    }
    if (action === "revoke") {
      rec.status = "revoked"; rec.pending = false; rec.tokenHash = "";
      await core.saveRecord(rec);
      await core.savePublic(rec);
      return core.send(res, 200, { ok: true });
    }
    return core.send(res, 400, { ok: false, error: "Unknown action." });
  } catch (e) {
    console.error("claim-admin failed", e);
    return core.send(res, 500, { ok: false, error: "Server error" });
  }
};
