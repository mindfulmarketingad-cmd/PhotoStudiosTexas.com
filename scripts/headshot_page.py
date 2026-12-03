"""Professional Headshot Generator tool page. Mixed into build.Site."""

from __future__ import annotations

import json
import re
from pathlib import Path

from directory_pages import esc

ROOT = Path(__file__).resolve().parents[1]
STYLES_PATH = ROOT / "data" / "headshot-styles.json"
SRC = ROOT / "assets" / "headshot"
PATH = "/professional-headshot-generator/"
LINK_KEY = "STRIPE_PAYMENT_LINK_HEADSHOT"
STRIPE_LINK = re.compile(r"^https://buy\.stripe\.com/[A-Za-z0-9_]+$")


class HeadshotMixin:
    def _headshot_data(self) -> dict:
        return json.loads(STYLES_PATH.read_text(encoding="utf-8"))

    def _headshot_link(self) -> str:
        link = str(self.config.get(LINK_KEY) or "").strip()
        if link and not STRIPE_LINK.match(link):
            raise SystemExit(f"{LINK_KEY} in config/site.json must look like https://buy.stripe.com/...")
        return link

    def _headshot_buy(self, label: str, link: str) -> str:
        if link:
            return f'<a class="btn btn-orange" data-buy href="{esc(link)}">{esc(label)}</a>'
        return '<p class="pet-note"><strong>Checkout is opening soon.</strong> Previews are available now.</p>'

    def _headshot_looks(self, data: dict) -> str:
        cards = []
        for look in data["looks"]:
            cards.append(
                f'<button type="button" class="pet-style hs-look" data-look="{esc(look["id"])}" aria-pressed="false">'
                f'<span class="hs-swatch" style="background:{esc(look["swatch"])}" aria-hidden="true"></span>'
                f'<span class="hs-look-text"><strong>{esc(look["name"])}</strong><small>{esc(look["blurb"])}</small></span></button>'
            )
        return "".join(cards)

    def build_headshot_generator(self) -> None:
        data = self._headshot_data()
        free = int(data["freeLimit"])
        pack = data["pack"]
        price = pack["price"]
        credits = int(pack["credits"])
        link = self._headshot_link()
        asset_dir = self._dist() / "assets" / "headshot"
        asset_dir.mkdir(parents=True, exist_ok=True)
        import shutil
        for name in ("headshot.js", "headshot.css"):
            shutil.copyfile(SRC / name, asset_dir / name)

        faq = [
            ("How does the headshot generator work?",
             f"Upload a clear photo of your face, enter your email, and pick a look. The tool makes a professional headshot from your photo. You get {free} free watermarked previews. For {price} you unlock {credits} full-resolution headshots with no watermark."),
            ("What does the $9.99 include?",
             f"A one-time payment of {price} adds {credits} headshots to your email. Each one is full resolution and has no watermark. Use them on any look and on any photo. There is no subscription."),
            ("Will it still look like me?",
             "The tool is told to keep your face, hair, skin tone, and expression and to change only the background, clothing, and lighting. AI can still miss. Check the preview before you unlock, and try another look or photo if it does not look right."),
            ("What photo works best?",
             "A clear, well-lit photo where your face is large, looks at the camera, and is not blocked by sunglasses or a hat. One person per photo. JPG, PNG, or WebP up to 8 MB. iPhone HEIC photos need to be saved as JPG first."),
            ("How do I get my headshots after paying?",
             "Stripe takes you back to this page and your headshots are added to the email you used here, usually within a minute. Then pick a look and generate. If they do not show up within 14 days, contact us and we will add them or refund you."),
            ("What happens if a headshot fails?",
             "If a headshot does not finish, your free preview or credit is returned automatically."),
            ("Do you keep my photo?",
             "The photo is sent to the image model that makes the headshot and is not stored by us afterward. We keep the finished headshots so you can download them, tied to your email."),
            ("Can I use the headshots commercially or on LinkedIn?",
             "Yes, for your own profile, resume, and business use. Only upload photos of yourself or of someone who agreed. Rules from sites such as LinkedIn about AI-edited photos are yours to check."),
        ]
        faq_html = "".join(f"<dt>{esc(q)}</dt><dd>{esc(a)}</dd>" for q, a in faq)
        crumbs = [("Home", "/"), ("Professional Headshot Generator", None)]
        steps = (
            "<li>Upload a clear photo of your face.</li>"
            "<li>Enter your email so previews and purchases stay with you.</li>"
            "<li>Pick a look, such as Corporate Gray, Clean White, or Modern Office.</li>"
            f"<li>Generate. Your first {free} previews are free and watermarked. Unlock for {price} to get {credits} clean, full-resolution headshots.</li>"
        )
        body = f"""<div class="wrap pet-hero">
  {self.crumbs(crumbs)}
  <p class="eyebrow">Headshots</p>
  <h1>Professional Headshot Generator</h1>
  <hr class="rule">
  <p class="lede">Turn a selfie into a polished professional headshot for LinkedIn, your resume, or your website. Try {free} free previews. Unlock {credits} full-resolution headshots for {price}.</p>
  <div class="pet-paid" id="hs-paid" hidden>
    <h2>Payment received</h2>
    <p id="hs-paid-copy">Thanks. We are adding your headshots to your email now.</p>
  </div>
  <div class="pet-tool" id="hs-app">
    <div class="pet-step pet-drop" id="hs-step-upload">
      <label class="btn btn-orange pet-upload" for="hs-file">Upload your photo</label>
      <input class="pet-file" id="hs-file" type="file" accept="image/jpeg,image/png,image/webp,.jpg,.jpeg,.png,.webp">
      <p class="pet-note">JPG, PNG, or WebP, up to 8 MB. Your first {free} previews are free and watermarked.</p>
      <ul class="pet-tips" aria-label="Photo tips">
        <li>Your face large and facing the camera</li>
        <li>Good light, no sunglasses or hat</li>
        <li>Just you in the photo</li>
      </ul>
    </div>
    <div class="pet-step" id="hs-step-email" hidden>
      <div class="pet-preview-row"><img id="hs-preview" alt="Your uploaded photo" width="120" height="120"></div>
      <h2>Enter your email to continue</h2>
      <p>We save the email before generating so your previews and purchase stay on this address. No password. We do not email the finished headshot. You download it on this page.</p>
      <form id="hs-email-form">
        <label class="pet-field" for="hs-email">Email
          <input id="hs-email" name="email" type="email" autocomplete="email" required maxlength="200" placeholder="you@email.com">
        </label>
        <div class="hp" aria-hidden="true"><label for="hs-website">Leave this empty</label><input id="hs-website" name="website_url" type="text" tabindex="-1" autocomplete="off"></div>
        <button class="btn btn-orange" type="submit">Continue</button>
      </form>
      <p class="pet-note">By continuing you agree to the <a href="/terms/">Terms</a> and <a href="/privacy/">Privacy Policy</a>.</p>
    </div>
    <div class="pet-step" id="hs-step-look" hidden>
      <div class="pet-preview-row">
        <img id="hs-preview-look" alt="" width="120" height="120">
        <div>
          <p class="pet-email-line" id="hs-who"></p>
          <p class="pet-balance" data-hs-balance>Your first {free} previews are free.</p>
          <button type="button" class="btn" id="hs-change-photo">Change photo</button>
          <button type="button" class="btn" id="hs-change-email">Change email</button>
        </div>
      </div>
      <h2>Choose a look</h2>
      <div class="hs-looks">{self._headshot_looks(data)}</div>
      <div class="pet-actions pet-actions-sticky">
        <button type="button" class="btn btn-orange" id="hs-generate" disabled>Generate headshot</button>
      </div>
      <div class="pet-progress" id="hs-progress" hidden aria-hidden="true"><span class="pet-progress-bar"></span></div>
    </div>
    <div class="pet-step" id="hs-step-result" hidden>
      <h2>Your headshot</h2>
      <div class="pet-compare">
        <figure class="pet-result pet-before"><img id="hs-result-before" alt="Your original photo" width="512" height="512"><figcaption>Your photo</figcaption></figure>
        <figure class="pet-result"><img id="hs-result-img" alt="Your professional headshot" width="512" height="512"><figcaption id="hs-result-caption">Headshot</figcaption></figure>
      </div>
      <p class="pet-result-note" id="hs-preview-note">This is a free low-resolution preview with a Photo Studios Texas watermark. Unlock {credits} clean full-resolution headshots for {price}.</p>
      <p class="pet-balance" data-hs-balance></p>
      <div class="pet-actions">
        <a class="btn btn-orange" id="hs-download" href="{PATH}" download>Download</a>
        <button type="button" class="btn" id="hs-another">Try another look</button>
        <button type="button" class="btn" id="hs-start-over">Upload a different photo</button>
      </div>
      <div class="hs-unlock" id="hs-unlock-inline" hidden>
        <p><strong>Like it? Get the clean version.</strong> {price} one time for {credits} full-resolution headshots.</p>
        {self._headshot_buy(f"Unlock {credits} headshots for {price}", link)}
      </div>
    </div>
    <div class="pet-gallery" id="hs-gallery-wrap" hidden>
      <h3>Your headshots this visit</h3>
      <ul class="pet-gallery-list" id="hs-gallery"></ul>
    </div>
    <div class="pet-step pet-paywall" id="hs-step-paywall" hidden>
      <h2>You have used your {free} free previews</h2>
      <p>Unlock {credits} full-resolution headshots with no watermark for a one-time {price}. This is not a subscription. Payment opens Stripe, and your headshots are added to your email after the payment is confirmed.</p>
      <div class="pet-prices">
        <article class="pet-price is-best"><p class="pet-kicker">Professional Headshot Pack</p><p class="price">{esc(price)} <span>one time</span></p><p>{credits} full-resolution headshots. No watermark.</p>{self._headshot_buy(f"Unlock for {price}", link)}</article>
      </div>
      <p class="pet-actions"><button type="button" class="btn" id="hs-back">Back to looks</button></p>
    </div>
    <p class="pet-status" id="hs-status" role="status" aria-live="polite"></p>
    <noscript><p>This tool needs JavaScript to upload a photo and generate a headshot.</p></noscript>
  </div>
</div>
<div class="wrap">
  <section class="section-block" id="looks"><h2>Looks You Can Choose</h2>
    <ul class="plain-list">{"".join(f'<li><strong>{esc(l["name"])}</strong>: {esc(l["blurb"])}</li>' for l in data["looks"])}</ul>
  </section>
  <section class="section-block"><h2>How It Works</h2><ol class="pet-steps">{steps}</ol></section>
  <section class="section-block" id="pricing"><h2>Pricing</h2>
    <p>Previews are free: {free} per email, low resolution, with a watermark. The {price} pack is a one-time payment for {credits} full-resolution headshots with no watermark. There is no subscription. Payment opens Stripe. After you pay, you return here and your headshots are added to your email.</p>
    <div class="pet-prices">
      <article class="pet-price is-best"><p class="pet-kicker">Professional Headshot Pack</p><p class="price">{esc(price)} <span>one time</span></p><p>{credits} full-resolution headshots. No watermark. Any look.</p>{self._headshot_buy(f"Unlock for {price}", link)}</article>
    </div>
  </section>
  <section class="section-block" id="faq"><h2>Frequently Asked Questions</h2><dl class="faq">{faq_html}</dl></section>
  <section class="section-block"><h2>More From Photo Studios Texas</h2>
    <ul class="plain-list">
      <li><a href="/cities/">Book a real headshot photographer in Texas</a> when you want a session with a person.</li>
      <li><a href="/services/photo-editing/">Photo editing and retouching</a> for a hand-finished result.</li>
      <li><a href="/custom-pet-portraits/">Custom Pet Portraits</a> for your pet.</li>
      <li><a href="/tools/">Free photo tools</a> that run in your browser.</li>
    </ul>
  </section>
</div>"""
        faq_schema = {
            "@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq],
        }
        app_schema = {
            "@context": "https://schema.org", "@type": "WebApplication",
            "name": "Professional Headshot Generator", "url": self.abs_url(PATH),
            "applicationCategory": "MultimediaApplication", "operatingSystem": "Web",
            "description": f"Turn a photo into a professional headshot. {free} free watermarked previews. {price} one time for {credits} full-resolution headshots.",
            "offers": [
                {"@type": "Offer", "price": "0", "priceCurrency": "USD", "description": f"{free} free watermarked previews"},
                {"@type": "Offer", "price": "9.99", "priceCurrency": "USD", "description": f"{credits} full-resolution headshots, one time"},
            ],
        }
        extra = (
            '<link rel="stylesheet" href="/assets/pet-portraits/pet.css">\n'
            '<link rel="stylesheet" href="/assets/headshot/headshot.css">\n'
            '<script src="/assets/headshot/headshot.js" defer></script>\n'
        )
        self.write_page(PATH, self.layout(
            "Professional Headshot Generator: AI Headshots from Your Photo | PhotoStudiosTexas",
            f"Make a professional headshot from your own photo. {free} free previews, then {price} one time for {credits} full-resolution headshots. No subscription.",
            PATH, body, "headshots",
            [self.breadcrumb_schema(crumbs, PATH), app_schema, faq_schema], extra_head=extra,
        ))
