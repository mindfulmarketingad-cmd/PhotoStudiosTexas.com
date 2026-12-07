// Public: a studio owner asks to claim their listing (free request). Stores the request, emails the site owner,
// and emails the claimant a thank-you that includes the optional Featured upgrade offer.
const core = require("../lib/claims/core");
const rq = require("../lib/claims/requests");

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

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
  if (!core.allowedOrigin(req)) return core.send(res, 403, { ok: false, error: "Not allowed." });
  let b;
  try { b = await core.readBody(req); } catch (e) { return core.send(res, 400, { ok: false, error: "Could not read the form." }); }
  if (core.text(b.website_url, 200)) return core.send(res, 200, { ok: true }); // honeypot: pretend success to bots

  const path = core.text(b.path, 200);
  const key = core.studioKeyFromPath(path);
  const studioName = core.text(b.studioName, 200);
  const ownerName = core.text(b.ownerName, 120);
  const email = core.text(b.email, 200).toLowerCase();
  const phone = core.text(b.phone, 40);
  const role = ["Owner", "Manager"].includes(b.role) ? b.role : "Owner";
  if (!key) return core.send(res, 400, { ok: false, error: "We couldn't tell which listing this is. Open your studio's page and use its 'Claim this listing' button." });
  if (!studioName || !ownerName) return core.send(res, 400, { ok: false, error: "Please fill in the studio name and your name." });
  if (!EMAIL_RE.test(email)) return core.send(res, 400, { ok: false, error: "Please enter a valid email address." });
  if (b.confirm !== true && b.confirm !== "true" && b.confirm !== "on") return core.send(res, 400, { ok: false, error: "Please confirm that you own or manage this business." });
  if (rq.isTestKey(key) && email !== rq.TEST_INBOX) return core.send(res, 400, { ok: false, error: "Test listings can only use the test inbox." });

  try {
    if (core.namespace() === "claims" && !rq.isTestKey(key) && !(await pageExists(core.pathFromKey(key)))) {
      return core.send(res, 400, { ok: false, error: "We couldn't find that listing page." });
    }
    const now = new Date().toISOString();
    const prev = await rq.getRequest(key);
    if (prev && Date.now() - Date.parse(prev.updatedAt || prev.createdAt) < 60000 && prev.email === email) {
      return core.send(res, 200, { ok: true, duplicate: true, upgradeUrl: rq.upgradeUrl(key, email) });
    }
    const rec = Object.assign(prev || { v: 1, createdAt: now, emails: {} }, {
      studioKey: key, path: core.pathFromKey(key), studioName, ownerName, email, phone, role,
      ownershipConfirmed: true, plan: "free", optOut: prev && prev.email === email ? !!prev.optOut : false,
    });
    const paid = await rq.isPaid(key);
    await rq.saveRequest(rec);
    rq.forgetWatched();

    let thanksOk = true, noticeOk = true;
    try { rec.emails.thanks = { at: new Date().toISOString(), id: await rq.sendThanks(rec, paid) }; } catch (e) { thanksOk = false; console.error("thanks email failed", e); }
    try { rec.emails.ownerNotice = { at: new Date().toISOString(), id: await rq.sendOwnerNotice(rec) }; } catch (e) { noticeOk = false; console.error("owner notice failed", e); }
    await rq.saveRequest(rec);
    if (!thanksOk && !noticeOk) return core.send(res, 502, { ok: false, error: "We saved your request but couldn't send emails. Please email us or try again in a few minutes." });
    return core.send(res, 200, { ok: true, paid, upgradeUrl: rq.upgradeUrl(key, email), confirmationEmailSent: thanksOk });
  } catch (e) {
    console.error("claim-request failed", e);
    return core.send(res, 500, { ok: false, error: "Something went wrong. Please try again in a minute." });
  }
};
