// Free claim requests, profile-view counting and the claim-flow emails (thank-you, owner notice, first-10-views).
// Storage: the same Vercel Blob store and versioned-write helpers the paid claims use (lib/claims/core.js).
const core = require("./core");

const SITE = core.SITE;
const PAY_LINK = "https://buy.stripe.com/cNi8wR0PygsHgqoely5kk07";
const OWNER_EMAIL = process.env.FORM_TO_EMAIL || "mindfulmarketingad@gmail.com";
const TEST_INBOX = "qzttj5yb@mail.grokbot.com"; // the only address test listings (/tx/zz-test/...) may email
const MILESTONE = 10;

const isTestKey = (key) => String(key).startsWith("zz-test--");
const reqPath = (key) => `${core.namespace()}/private/${core.hmac("claimreq:" + key)}.json`;
const reqIndexPath = () => `${core.namespace()}/private/${core.hmac("claimreq-index")}.json`;
const viewsPath = (key) => `${core.namespace()}/private/${core.hmac("views:" + key)}.json`;

const getRequest = (key) => core.readJson(reqPath(key));
const getViews = (key) => core.readJson(viewsPath(key));
const putViews = (key, v) => core.writeJson(viewsPath(key), v);

async function saveRequest(rec) {
  rec.updatedAt = new Date().toISOString();
  await core.writeJson(reqPath(rec.studioKey), rec);
  const idx = (await core.readJson(reqIndexPath())) || { items: {} };
  idx.items[rec.studioKey] = { studioKey: rec.studioKey, path: rec.path, studioName: rec.studioName, ownerName: rec.ownerName, email: rec.email, createdAt: rec.createdAt };
  await core.writeJson(reqIndexPath(), idx);
}

async function deleteRequest(key) {
  await core.removeJson(reqPath(key));
  await core.removeJson(viewsPath(key));
  const idx = (await core.readJson(reqIndexPath())) || { items: {} };
  delete idx.items[key];
  await core.writeJson(reqIndexPath(), idx);
}

async function listRequests() {
  const idx = (await core.readJson(reqIndexPath())) || { items: {} };
  const out = [];
  for (const it of Object.values(idx.items)) {
    const rec = await getRequest(it.studioKey);
    const views = await getViews(it.studioKey);
    out.push({ ...it, optOut: !!(rec && rec.optOut), emails: rec && rec.emails, views: views ? views.total : 0, milestone: views && views.milestone });
  }
  return out;
}

async function requestsByEmail(email) {
  const idx = (await core.readJson(reqIndexPath())) || { items: {} };
  const e = String(email || "").toLowerCase();
  return Object.values(idx.items).filter((it) => String(it.email).toLowerCase() === e)
    .sort((a, b) => String(b.createdAt).localeCompare(String(a.createdAt)));
}

// Watched set (listings with a claim request), cached per function instance for 60 s so ordinary page views stay cheap.
let watched = { at: 0, keys: new Set() };
async function isWatched(key) {
  if (Date.now() - watched.at > 60000) {
    const idx = (await core.readJson(reqIndexPath())) || { items: {} };
    watched = { at: Date.now(), keys: new Set(Object.keys(idx.items)) };
  }
  return watched.keys.has(key);
}
const forgetWatched = () => { watched = { at: 0, keys: new Set() }; };

// ---------- urls ----------
function upgradeUrl(key, email) {
  const u = new URL(PAY_LINK);
  if (email) u.searchParams.set("prefilled_email", email);
  u.searchParams.set("client_reference_id", key.slice(0, 190));
  return u.toString();
}
const unsubToken = (key, email) => core.hmac("unsub:" + key + ":" + String(email).toLowerCase()).slice(0, 32);
const unsubUrl = (key, email) => `${SITE}/api/claim-unsubscribe/?k=${encodeURIComponent(key)}&t=${unsubToken(key, email)}`;

// ---------- email ----------
const esc = (v) => String(v == null ? "" : v).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

async function sendMail({ to, subject, text, html, replyTo, headers }) {
  const key = process.env.CLAIMS_RESEND_API_KEY || process.env.RESEND_API_KEY;
  if (!key) throw new Error("No Resend key configured");
  const from = process.env.CLAIMS_FROM_EMAIL || "Photo Studios Texas <hello@photostudiostexas.com>";
  const body = { from, to: [to], subject, text, html };
  if (replyTo) body.reply_to = replyTo;
  if (headers) body.headers = headers;
  const r = await fetch("https://api.resend.com/emails", {
    method: "POST", headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  const t = await r.text();
  if (!r.ok) throw new Error(`Resend ${r.status}: ${t.slice(0, 200)}`);
  try { return JSON.parse(t).id || ""; } catch (e) { return ""; }
}

const BENEFITS = [
  "Featured placement: top spots in your city's listings, which can bring up to 3x more views",
  "A Featured and Claimed badge on your listing page",
  "Your own photos, description, hours, rates and booking link, edited by you (changes go live after a quick review)",
  "A fuller, more trusted profile, which is more likely to turn a visitor into a new customer",
];
const PRICE_LINE = "$49.99 per month, billed monthly through Stripe";

function pitchText(url) {
  return `OPTIONAL: UPGRADE TO A FEATURED LISTING\n${BENEFITS.map((b) => "- " + b).join("\n")}\n${PRICE_LINE}.\nUpgrade here: ${url}\n(Results vary. "Up to 3x" is the most views we expect from top placement, not a guarantee. You don't need to upgrade to claim your listing.)`;
}
function pitchHtml(url) {
  return `<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:20px 0;border:2px solid #111;background:#faf6ee"><tr><td style="padding:16px 18px">`
    + `<p style="margin:0 0 4px;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:#a0430a;font-weight:700">Optional upgrade</p>`
    + `<p style="margin:0 0 8px;font-size:18px;font-weight:800">Featured listing: ${esc(PRICE_LINE.split(",")[0])}</p>`
    + `<ul style="margin:0 0 14px;padding-left:20px">${BENEFITS.map((b) => `<li style="margin:3px 0">${esc(b)}</li>`).join("")}</ul>`
    + `<p style="margin:0 0 10px"><a href="${esc(url)}" style="display:inline-block;background:#e8590c;color:#fff;text-decoration:none;font-weight:700;padding:11px 20px;border-radius:4px">Upgrade for $49.99/mo</a></p>`
    + `<p style="margin:0;font-size:12px;color:#666">Billed monthly through Stripe. "Up to 3x" is the most views we expect from top placement, not a guarantee. You don't need to upgrade to claim your listing.</p>`
    + `</td></tr></table>`;
}

function footer(rec, why) {
  const un = unsubUrl(rec.studioKey, rec.email);
  return {
    text: `\n--\n${why}\nQuestions? Just reply to this email. Don't want profile updates from us? Unsubscribe: ${un}\nPhoto Studios Texas, ${SITE}`,
    html: `<p style="margin:24px 0 0;font-size:12px;color:#777;border-top:1px solid #ddd;padding-top:10px">${esc(why)}<br>Questions? Just reply to this email. Don't want profile updates from us? <a href="${esc(un)}">Unsubscribe</a>.<br>Photo Studios Texas, <a href="${SITE}">photostudiostexas.com</a></p>`,
    un,
  };
}
const wrap = (inner) => `<div style="font:15px/1.55 -apple-system,Segoe UI,Arial,sans-serif;color:#111;max-width:560px">${inner}</div>`;
const listHeaders = (un, rec) => ({ "List-Unsubscribe": `<${un}>`, "List-Unsubscribe-Post": "List-Unsubscribe=One-Click", "X-Entity-Ref-ID": `${rec.studioKey}-${Date.now()}` });
const prefix = (rec) => (isTestKey(rec.studioKey) ? "[TEST] " : "");

async function sendThanks(rec, paid) {
  const listing = SITE + rec.path;
  const url = upgradeUrl(rec.studioKey, rec.email);
  const why = `You received this because a claim request for ${rec.studioName} was submitted on photostudiostexas.com with this email address.`;
  const f = footer(rec, why);
  const first = String(rec.ownerName).split(" ")[0] || "there";
  const text = `Hi ${first},\n\nThanks. We received your request to claim ${rec.studioName} on Photo Studios Texas:\n${listing}\n\nWhat happens next: we check that you represent the studio, then email you the next steps, usually within 2 business days. We won't change your listing until we've confirmed it's you.\n\n`
    + (paid ? "" : pitchText(url) + "\n") + f.text;
  const html = wrap(`<p>Hi ${esc(first)},</p><p>Thanks. We received your request to claim <strong>${esc(rec.studioName)}</strong> on Photo Studios Texas:<br><a href="${esc(listing)}">${esc(listing)}</a></p>`
    + `<p><strong>What happens next:</strong> we check that you represent the studio, then email you the next steps, usually within 2 business days. We won't change your listing until we've confirmed it's you.</p>`
    + (paid ? "" : pitchHtml(url)) + f.html);
  return sendMail({ to: rec.email, subject: `${prefix(rec)}We got your request to claim ${rec.studioName}`, text, html, replyTo: OWNER_EMAIL, headers: listHeaders(f.un, rec) });
}

async function sendOwnerNotice(rec) {
  const to = isTestKey(rec.studioKey) ? TEST_INBOX : OWNER_EMAIL;
  // The test inbox drops mail that quotes its own address in the body, so test listings show it masked.
  const shownEmail = isTestKey(rec.studioKey) ? rec.email.replace("@", " (at) ") : rec.email;
  const rows = [["Studio", rec.studioName], ["Listing", SITE + rec.path], ["Name", rec.ownerName], ["Role", rec.role], ["Email", shownEmail], ["Phone", rec.phone || "(none)"], ["Ownership box ticked", "yes"], ["Submitted", rec.createdAt]];
  const text = `New free claim request\n\n${rows.map(([k, v]) => `${k}: ${v}`).join("\n")}\n\nNext step: confirm they really run the studio (for example by replying to them). They were sent the thank-you email with the optional Featured upgrade. If they pay, the listing is upgraded automatically and you get another note.`;
  const html = wrap(`<h2 style="margin:0 0 10px;color:#e8590c">New free claim request</h2><table cellpadding="4">${rows.map(([k, v]) => `<tr><td style="color:#666">${esc(k)}</td><td><strong>${esc(v)}</strong></td></tr>`).join("")}</table><p style="color:#666;font-size:13px">Next step: confirm they really run the studio (for example by replying to them). They were sent the thank-you email with the optional Featured upgrade. If they pay, the listing is upgraded automatically and you get another note.</p>`);
  return sendMail({ to, subject: `${prefix(rec)}Claim request: ${rec.studioName}`, text, html, replyTo: rec.email });
}

async function sendMilestone(rec, views, paid) {
  const listing = SITE + rec.path;
  const url = upgradeUrl(rec.studioKey, rec.email);
  const since = (rec.createdAt || "").slice(0, 10);
  const why = `You received this because you requested to claim ${rec.studioName} on photostudiostexas.com. It is a one-time note, sent when a listing reaches its first ${MILESTONE} views.`;
  const f = footer(rec, why);
  const first = String(rec.ownerName).split(" ")[0] || "there";
  const text = `Hi ${first},\n\nGood news: your listing for ${rec.studioName} on Photo Studios Texas just reached its first ${MILESTONE} views (${views} so far since ${since}).\n${listing}\n\nWe count one view per visitor per day and leave out bots.\n\n`
    + (paid ? "Thanks for being a Featured member.\n" : pitchText(url) + "\n") + f.text;
  const html = wrap(`<p>Hi ${esc(first)},</p><p>Good news: your listing for <strong>${esc(rec.studioName)}</strong> on Photo Studios Texas just reached its <strong>first ${MILESTONE} views</strong> (${views} so far since ${esc(since)}).<br><a href="${esc(listing)}">${esc(listing)}</a></p>`
    + `<p style="color:#555;font-size:13px">We count one view per visitor per day and leave out bots.</p>`
    + (paid ? "<p>Thanks for being a Featured member.</p>" : pitchHtml(url)) + f.html);
  return sendMail({ to: rec.email, subject: `${prefix(rec)}Your profile just got its first ${MILESTONE} views`, text, html, replyTo: OWNER_EMAIL, headers: listHeaders(f.un, rec) });
}

// Sent when a Stripe payment activates the Featured listing. Includes the owner's private edit link.
async function sendActivated(rec, editUrl) {
  const listing = SITE + rec.path;
  const test = isTestKey(rec.studioKey);
  const first = String(rec.ownerName).split(" ")[0] || "there";
  const why = `You received this because a Featured listing payment for ${rec.studioName} was completed with this email address.`;
  const f = footer({ studioKey: rec.studioKey, email: rec.ownerEmail }, why);
  const perks = ["A Featured and Claimed badge on your listing page", "Featured placement: your listing is shown first in your city's listings", "Your private edit link below: add photos, description, hours, rates and links (changes go live after a quick review)"];
  const text = `Hi ${first},\n\nThanks. Your Featured listing for ${rec.studioName} is now active:\n${listing}\n\n${perks.map((x) => "- " + x).join("\n")}\n\nYour private edit link (keep it to yourself, anyone with it can edit your listing):\n${editUrl}\n\nBilled $49.99 per month through Stripe. You can cancel from the receipt emails Stripe sends you or by replying to this email; Featured ends when the subscription ends.${f.text}`;
  const html = wrap(`<p>Hi ${esc(first)},</p><p>Thanks. Your Featured listing for <strong>${esc(rec.studioName)}</strong> is now active:<br><a href="${esc(listing)}">${esc(listing)}</a></p><ul>${perks.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>`
    + `<p style="margin:16px 0"><a href="${esc(editUrl)}" style="display:inline-block;background:#e8590c;color:#fff;text-decoration:none;font-weight:700;padding:11px 20px;border-radius:4px">Edit your listing</a></p>`
    + `<p style="font-size:13px;color:#555">This link is private: anyone who has it can edit your listing, so please don't share it.</p><p style="font-size:13px;color:#555">Billed $49.99 per month through Stripe. You can cancel from the receipt emails Stripe sends you or by replying to this email; Featured ends when the subscription ends.</p>` + f.html);
  return sendMail({ to: test ? TEST_INBOX : rec.ownerEmail, subject: `${prefix(rec)}Your Featured listing for ${rec.studioName} is active`, text, html, replyTo: OWNER_EMAIL, headers: listHeaders(f.un, { studioKey: rec.studioKey }) });
}

// Plain notices to the site owner about payment events (activation, cancellation, unmatched payments).
async function sendOwnerAlert(key, subject, lines) {
  const to = key && isTestKey(key) ? TEST_INBOX : OWNER_EMAIL;
  const mask = (l) => (key && isTestKey(key) ? String(l).replace(/@/g, " (at) ") : String(l));
  const body = lines.map(mask);
  return sendMail({ to, subject: `${key && isTestKey(key) ? "[TEST] " : ""}${subject}`, text: body.join("\n"), html: wrap(body.map((l) => `<p style="margin:4px 0">${esc(l)}</p>`).join("")) });
}

// ---------- view counting ----------
const BOT = /bot|crawl|spider|slurp|facebookexternalhit|embedly|preview|fetch|headless|lighthouse|pingdom|uptime|monitor|curl|wget|python|java\/|go-http|okhttp|axios|scrapy|httpclient|libwww|phantom|puppeteer|playwright|selenium|vercel|google-|bingpreview|yandex|baidu|duckduck|ahrefs|semrush|mj12|dotbot|petalbot|applebot|GPT|claude|perplexity/i;
const isBot = (ua) => !ua || ua.length < 20 || BOT.test(ua);

async function isPaid(key) {
  const rec = await core.getRecord(key);
  return !!(rec && rec.status === "active");
}

// Counts one view (deduplicated per visitor per UTC day) and fires the first-10-views email once.
async function recordView(key, ip, ua) {
  const day = new Date().toISOString().slice(0, 10);
  const visitor = core.hmac(`v:${key}:${day}:${ip}:${ua}`).slice(0, 20);
  let v = (await getViews(key)) || { v: 1, total: 0, day, seen: [], byDay: {}, milestone: {} };
  if (v.day !== day) { v.day = day; v.seen = []; }
  if (v.seen.includes(visitor)) return { counted: false, total: v.total };
  v.seen.push(visitor);
  if (v.seen.length > 3000) v.seen = v.seen.slice(-3000);
  v.total += 1;
  v.byDay[day] = (v.byDay[day] || 0) + 1;
  const days = Object.keys(v.byDay).sort();
  while (days.length > 60) delete v.byDay[days.shift()];
  v.lastViewAt = new Date().toISOString();
  if (!v.firstViewAt) v.firstViewAt = v.lastViewAt;
  const due = v.total >= MILESTONE && !v.milestone.sentAt && !v.milestone.claimedAt && !v.milestone.skipped;
  if (due) v.milestone.claimedAt = v.lastViewAt; // claim first so two quick views don't both send
  await putViews(key, v);
  if (!due) return { counted: true, total: v.total };
  try {
    const rec = await getRequest(key);
    if (!rec || rec.optOut) {
      v.milestone = { skipped: rec ? "unsubscribed" : "no-request", at: new Date().toISOString() };
    } else {
      const id = await sendMilestone(rec, v.total, await isPaid(key));
      v.milestone = { sentAt: new Date().toISOString(), views: v.total, emailId: id };
    }
  } catch (e) {
    console.error("milestone email failed", e);
    delete v.milestone.claimedAt; // retry on a later view
  }
  await putViews(key, v);
  return { counted: true, total: v.total, milestone: v.milestone };
}

module.exports = {
  SITE, PAY_LINK, OWNER_EMAIL, TEST_INBOX, MILESTONE, isTestKey, getRequest, saveRequest, deleteRequest, listRequests, getViews,
  isWatched, forgetWatched, upgradeUrl, unsubToken, sendThanks, sendOwnerNotice, sendActivated, sendOwnerAlert, requestsByEmail, sendMilestone, recordView, isBot, isPaid, esc,
};
