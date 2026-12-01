const { normalizeEmail } = require("./http");

const SUPABASE_URL = (process.env.LEADS_SUPABASE_URL || "https://tbqigevoksabizjogvtm.supabase.co").replace(/\/+$/, "");
const SERVICE_KEY = process.env.LEADS_SUPABASE_SERVICE_ROLE_KEY || "";
const TO = process.env.FORM_TO_EMAIL || "mindfulmarketingad@gmail.com";
const FROM = process.env.FORM_FROM_EMAIL || "Photo Studios Texas <forms@accessbell.co>";

function esc(value) {
  return String(value == null ? "" : value)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

async function saveToSupabase(email) {
  if (!SERVICE_KEY) return false;
  const row = {
    name: "Pet portrait",
    email,
    phone: null,
    city: null,
    description: "Custom Pet Portraits signup\nPage: https://photostudiostexas.com/custom-pet-portraits/",
    timeline: null,
    status: "new",
    page_url: "photostudiostexas.com",
  };
  try {
    const response = await fetch(`${SUPABASE_URL}/rest/v1/leads`, {
      method: "POST",
      headers: {
        apikey: SERVICE_KEY,
        Authorization: `Bearer ${SERVICE_KEY}`,
        "Content-Type": "application/json",
        Prefer: "return=minimal",
      },
      body: JSON.stringify(row),
    });
    if (!response.ok) {
      console.error("pet lead supabase", response.status, await response.text());
      return false;
    }
    return true;
  } catch (error) {
    console.error("pet lead supabase", error);
    return false;
  }
}

async function sendEmail(email) {
  const key = process.env.RESEND_API_KEY;
  if (!key) return false;
  const test = /test|example\.com$/i.test(email) ? " (test)" : "";
  const subject = `[PhotoStudiosTexas] Pet portrait lead${test}`;
  const text = `Email: ${email}\nTool: Custom Pet Portraits\nPage: https://photostudiostexas.com/custom-pet-portraits/`;
  const html = `<div style="font:15px/1.5 -apple-system,Segoe UI,Arial,sans-serif;color:#111">`
    + `<h2 style="margin:0 0 12px;color:#e8590c">Custom Pet Portraits lead</h2>`
    + `<p><strong>${esc(email)}</strong> asked for a pet portrait.</p></div>`;
  try {
    const response = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
      body: JSON.stringify({ from: FROM, to: [TO], reply_to: email, subject, text, html }),
    });
    if (!response.ok) console.error("pet lead resend", response.status, await response.text());
    return response.ok;
  } catch (error) {
    console.error("pet lead resend", error);
    return false;
  }
}

async function storeLead(email) {
  const normalized = normalizeEmail(email);
  const [stored, emailed] = await Promise.all([saveToSupabase(normalized), sendEmail(normalized)]);
  return { stored, emailed };
}

module.exports = { storeLead };
