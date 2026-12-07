// Activate / deactivate a paid claim. Shared by the admin "issue" action and the Stripe webhook.
const core = require("./core");

// Creates (or rotates) the owner's private edit link, marks the listing active/Claimed, returns { rec, editUrl }.
async function issueClaim({ key, studioName, ownerName, ownerEmail, stripe }) {
  const now = new Date().toISOString();
  const rec = (await core.getRecord(key)) || { v: 1, studioKey: key, createdAt: now, claimedAt: now, draft: null, approved: null };
  const token = core.newToken(key);
  Object.assign(rec, {
    path: core.pathFromKey(key), studioName, ownerName, ownerEmail, status: "active",
    tokenHash: core.sha256(token), tokenIssuedAt: now, pending: !!rec.pending,
  });
  if (!rec.claimedAt) rec.claimedAt = now;
  if (stripe) rec.stripe = Object.assign(rec.stripe || {}, stripe, { activatedAt: now, canceledAt: null });
  await core.saveRecord(rec);
  await core.savePublic(rec);
  return { rec, editUrl: `${core.SITE}/edit-listing/#k=${token}` };
}

// Removes Featured/Claimed status and kills the edit link. Profile data is kept in case the owner resubscribes.
async function deactivateClaim(rec, reason) {
  rec.status = "canceled"; rec.pending = false; rec.tokenHash = "";
  rec.stripe = Object.assign(rec.stripe || {}, { canceledAt: new Date().toISOString(), cancelReason: reason || "" });
  await core.saveRecord(rec);
  await core.savePublic(rec);
  return rec;
}

module.exports = { issueClaim, deactivateClaim };
