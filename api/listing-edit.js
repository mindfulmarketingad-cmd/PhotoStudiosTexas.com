// Owner edit API. Auth: "Authorization: Bearer <edit token>" (the token from the owner's edit link).
// GET returns the listing's current draft/approved profile. POST saves a new draft and queues it for approval.
const core = require("../lib/claims/core");

async function notifyAdmin(rec) {
  // Production only, best effort: tell the site owner a profile is waiting for approval.
  if (process.env.VERCEL_ENV !== "production" || !process.env.RESEND_API_KEY) return;
  const to = process.env.FORM_TO_EMAIL || "mindfulmarketingad@gmail.com";
  const from = process.env.FORM_FROM_EMAIL || "Photo Studios Texas <forms@accessbell.co>";
  const body = `${rec.studioName} (${rec.ownerName}, ${rec.ownerEmail}) submitted listing changes.\nReview and approve: ${core.SITE}/admin-claims/`;
  try {
    await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: `Bearer ${process.env.RESEND_API_KEY}`, "Content-Type": "application/json" },
      body: JSON.stringify({ from, to: [to], subject: `[PhotoStudiosTexas] Listing edit to review: ${rec.studioName}`, text: body }),
    });
  } catch (e) { console.error("admin notify failed", e); }
}

module.exports = async function handler(req, res) {
  try {
    if (req.method !== "GET" && req.method !== "POST") {
      res.setHeader("Allow", "GET, POST");
      return core.send(res, 405, { ok: false, error: "Method not allowed" });
    }
    if (req.method === "POST" && !core.allowedOrigin(req)) return core.send(res, 403, { ok: false, error: "Forbidden" });
    const rec = await core.recordForToken(core.bearer(req));
    if (!rec) return core.send(res, 401, { ok: false, error: "This edit link is not valid. Ask for a new one." });

    if (req.method === "GET") {
      return core.send(res, 200, {
        ok: true, studioKey: rec.studioKey, studioName: rec.studioName, path: rec.path, ownerName: rec.ownerName,
        pending: !!rec.pending, submittedAt: rec.submittedAt || null, approvedAt: rec.approvedAt || null,
        rejectedNote: rec.rejectedNote || "", uploadPrefix: core.uploadPrefix(rec.studioKey),
        draft: rec.draft || null, approved: rec.approved || null,
      });
    }

    let body;
    try { body = await core.readBody(req); } catch (e) { return core.send(res, 400, { ok: false, error: "Could not read the form." }); }
    const profile = core.sanitizeProfile(body.profile, rec.studioKey);
    rec.draft = profile;
    rec.submittedAt = new Date().toISOString();
    rec.rejectedNote = "";
    if (process.env.CLAIMS_AUTO_APPROVE === "1") {
      rec.approved = profile; rec.approvedAt = rec.submittedAt; rec.pending = false;
      await core.saveRecord(rec);
      await core.savePublic(rec);
      return core.send(res, 200, { ok: true, live: true });
    }
    rec.pending = true;
    await core.saveRecord(rec);
    await notifyAdmin(rec);
    return core.send(res, 200, { ok: true, live: false, pending: true });
  } catch (e) {
    console.error("listing-edit failed", e);
    return core.send(res, 500, { ok: false, error: "Something went wrong saving. Please try again." });
  }
};
