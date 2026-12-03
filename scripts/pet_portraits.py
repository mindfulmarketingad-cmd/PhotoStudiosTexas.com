"""Custom Pet Portraits tool page. Mixed into build.Site."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from directory_pages import esc

ROOT = Path(__file__).resolve().parents[1]
STYLES_PATH = ROOT / "data" / "pet-styles.json"
PET_SRC = ROOT / "assets" / "pet-portraits"
THUMB_SRC = ROOT / "assets" / "pet-styles"

FAQ = [
    (
        "How does the custom pet portrait tool work?",
        "Upload a photo of your pet, enter your email, pick a style, and the tool makes a new portrait from that photo. The pet in the picture stays the subject.",
    ),
    (
        "Are the first portraits free?",
        "Yes. The first three portraits for an email address are free. The count is kept on our server, so refreshing the page does not reset it.",
    ),
    (
        "Why do free portraits have a watermark?",
        "Free portraits include a visible Photo Studios Texas watermark. After the three free ones, a credit pack removes the watermark and the portrait downloads at the full size the model made.",
    ),
    (
        "Do credits expire, and is this a subscription?",
        "No. Packs are a one-time payment. Credits never expire, and one credit makes one portrait. There is no subscription.",
    ),
    (
        "What photo should I upload?",
        "A clear JPG, PNG, or WebP of your pet, up to 8 MB, works best. Face the pet toward the camera when you can. iPhone HEIC photos need to be saved as JPG first.",
    ),
    (
        "Can I download the portrait?",
        "Yes. Free portraits download with the watermark. Paid portraits download without it, at the full size that was generated.",
    ),
    (
        "Do you keep my pet's photo?",
        "The photo is used to make the portrait and is not stored afterward. We keep the finished portrait so you can download it, tied to the email you entered. Ask us to delete it any time.",
    ),
    (
        "What styles can I choose?",
        "Popular, cartoon, illustration, line, sketch, watercolor, painting, cultural, caricature, sculpture, and craft. Names include Bold Line Illustration, Watercolor, Oil Painting, Anime Storybook, Marble Sculpture, and Amigurumi Doll.",
    ),
]


# Real outputs of the tool, all made from assets/pet-styles/original.jpg.
EXAMPLE_IDS = [
    "bold-line", "cartoon", "watercolor", "warm-illustration",
    "oil-painting", "ink-sketch", "marble", "amigurumi",
]


class PetMixin:
    def _pet_examples(self, data: dict) -> str:
        by_id = {style["id"]: style for style in data["styles"]}
        figures = [
            '<figure class="pet-example pet-example-original">'
            '<img src="/images/pet-styles/original.jpg" alt="Original photo of a golden puppy with a red collar" '
            'width="512" height="512" loading="lazy" decoding="async">'
            '<figcaption>Original photo</figcaption></figure>'
        ]
        for style_id in EXAMPLE_IDS:
            style = by_id[style_id]
            figures.append(
                f'<figure class="pet-example">'
                f'<img src="/images/pet-styles/{style_id}.jpg" '
                f'alt="{esc(style["name"] + " style portrait of the same puppy")}" '
                f'width="512" height="512" loading="lazy" decoding="async">'
                f'<figcaption>{esc(style["name"])}</figcaption></figure>'
            )
        return "".join(figures)

    def _pet_data(self) -> dict:
        return json.loads(STYLES_PATH.read_text(encoding="utf-8"))

    def _pet_cards(self, data: dict) -> str:
        cards = []
        for style in data["styles"]:
            cats = " ".join(style["categories"])
            hidden = "" if "popular" in style["categories"] else " hidden"
            src = f"/images/pet-styles/{style['id']}.jpg"
            loading = "eager" if "popular" in style["categories"] else "lazy"
            cards.append(
                f'<button type="button" class="pet-style" data-style="{esc(style["id"])}" '
                f'data-cats="{esc(cats)}" aria-pressed="false"{hidden}>'
                f'<img src="{src}" alt="{esc("Sample " + style["name"] + " pet portrait")}" '
                f'width="160" height="160" loading="{loading}">'
                f'<span>{esc(style["name"])}</span></button>'
            )
        return "".join(cards)

    def _pet_cats(self, data: dict) -> str:
        buttons = []
        for category in data["categories"]:
            pressed = "true" if category["id"] == "popular" else "false"
            buttons.append(
                f'<li><button type="button" class="pet-cat" data-cat="{esc(category["id"])}" '
                f'aria-pressed="{pressed}">{esc(category["name"])}</button></li>'
            )
        return "".join(buttons)

    def build_pet_portraits(self) -> None:
        data = self._pet_data()
        thumb_dir = self._dist() / "images" / "pet-styles"
        thumb_dir.mkdir(parents=True, exist_ok=True)
        for style in data["styles"]:
            source = THUMB_SRC / f"{style['id']}.jpg"
            if not source.is_file():
                raise SystemExit(f"Missing pet style thumbnail {source}")
            shutil.copyfile(source, thumb_dir / source.name)
        original = THUMB_SRC / "original.jpg"
        if not original.is_file():
            raise SystemExit(f"Missing pet example original {original}")
        shutil.copyfile(original, thumb_dir / original.name)
        asset_dir = self._dist() / "assets" / "pet-portraits"
        asset_dir.mkdir(parents=True, exist_ok=True)
        for name in ("pet.css", "pet.js"):
            shutil.copyfile(PET_SRC / name, asset_dir / name)

        path = "/custom-pet-portraits/"
        crumbs = [("Home", "/"), ("Custom Pet Portraits", None)]
        faq_html = "".join(f"<dt>{esc(q)}</dt><dd>{esc(a)}</dd>" for q, a in FAQ)
        steps = (
            "<li>Upload a photo of your pet. That button is the whole point of the page.</li>"
            "<li>Enter your email so the three free portraits, and any credits you buy, stay with you.</li>"
            "<li>Pick a style, from a bold line illustration to a marble sculpture or an amigurumi doll.</li>"
            "<li>Generate. The first three are free and watermarked. After that, a credit pack removes the watermark.</li>"
        )
        body = f"""<div class="wrap pet-hero">
  {self.crumbs(crumbs)}
  <p class="eyebrow">Pet portraits</p>
  <h1>Custom Pet Portraits</h1>
  <hr class="rule">
  <p class="lede">Upload a photo of your pet and turn it into a portrait in a style you choose. The first three are free.</p>
  <div class="pet-paid" id="pet-paid" hidden>
    <h2>Payment received</h2>
    <p id="pet-paid-copy">Your payment was received. Credits will be applied to your email shortly. This page does not add them automatically.</p>
  </div>
  <div class="pet-tool" id="pet-app">
    <div class="pet-step pet-drop" id="pet-step-upload">
      <label class="btn btn-orange pet-upload" for="pet-file">Upload photo</label>
      <input class="pet-file" id="pet-file" type="file" accept="image/jpeg,image/png,image/webp,.jpg,.jpeg,.png,.webp">
      <p class="pet-note">JPG, PNG, or WebP, up to 8 MB. The first 3 portraits are free and include a watermark.</p>
      <ul class="pet-tips" aria-label="Photo tips">
        <li>One pet, with the face clearly visible</li>
        <li>Good light, no heavy blur</li>
        <li>A straight-on or slightly angled shot works best</li>
      </ul>
    </div>
    <div class="pet-step" id="pet-step-email" hidden>
      <div class="pet-preview-row"><img id="pet-preview" alt="Your uploaded pet photo" width="120" height="120"></div>
      <h2>Enter your email to continue</h2>
      <p>We save the email before generating so your free portraits and credits stay on this address. No password. We do not email the finished portrait. You download it on this page.</p>
      <form id="pet-email-form">
        <label class="pet-field" for="pet-email">Email
          <input id="pet-email" name="email" type="email" autocomplete="email" required maxlength="200" placeholder="you@email.com">
        </label>
        <div class="hp" aria-hidden="true"><label for="pet-website">Leave this empty</label><input id="pet-website" name="website_url" type="text" tabindex="-1" autocomplete="off"></div>
        <button class="btn btn-orange" type="submit">Continue</button>
      </form>
      <p class="pet-note">By continuing you agree to the <a href="/terms/">Terms</a> and <a href="/privacy/">Privacy Policy</a>.</p>
    </div>
    <div class="pet-step" id="pet-step-style" hidden>
      <div class="pet-preview-row">
        <img id="pet-preview-style" alt="" width="120" height="120">
        <div>
          <p class="pet-email-line" id="pet-who"></p>
          <p class="pet-balance" data-pet-balance>The first 3 portraits are free.</p>
          <button type="button" class="btn" id="pet-change-photo">Change photo</button>
          <button type="button" class="btn" id="pet-change-email">Change email</button>
        </div>
      </div>
      <h2>Choose a style</h2>
      <div class="pet-picker">
        <ul class="pet-cats" aria-label="Style categories">{self._pet_cats(data)}</ul>
        <div class="pet-grid">{self._pet_cards(data)}</div>
      </div>
      <div class="pet-actions pet-actions-sticky">
        <button type="button" class="btn btn-orange" id="pet-generate" disabled>Generate portrait</button>
      </div>
      <div class="pet-progress" id="pet-progress" hidden aria-hidden="true"><span class="pet-progress-bar"></span></div>
    </div>
    <div class="pet-step" id="pet-step-result" hidden>
      <h2>Your portrait</h2>
      <div class="pet-compare">
        <figure class="pet-result pet-before"><img id="pet-result-before" alt="Your original photo" width="512" height="512"><figcaption>Your photo</figcaption></figure>
        <figure class="pet-result"><img id="pet-result-img" alt="Your pet portrait" width="512" height="512"><figcaption id="pet-result-caption">Portrait</figcaption></figure>
      </div>
      <p class="pet-result-note" id="pet-watermark-note">This free portrait includes a Photo Studios Texas watermark. Credits remove it.</p>
      <p class="pet-balance" data-pet-balance></p>
      <div class="pet-actions">
        <a class="btn btn-orange" id="pet-download" href="/custom-pet-portraits/" download>Download</a>
        <button type="button" class="btn" id="pet-another">Make another style</button>
        <button type="button" class="btn" id="pet-start-over">Upload a different photo</button>
      </div>
    </div>
    <div class="pet-gallery" id="pet-gallery-wrap" hidden>
      <h3>Your portraits this visit</h3>
      <ul class="pet-gallery-list" id="pet-gallery"></ul>
    </div>
    <div class="pet-step pet-paywall" id="pet-step-paywall" hidden>
      <h2>You've used the 3 free portraits</h2>
      <p>Buy a one-time credit pack to keep going. Paid portraits have no watermark and download at full size. Credits never expire, and this is not a subscription. Payment opens Stripe, and credits are applied to your email after the payment is confirmed.</p>
      <div class="pet-prices">
        <article class="pet-price"><p class="pet-kicker">Starter</p><p class="price">$12</p><p>150 credits · 8¢ a portrait</p><a class="btn btn-orange" data-pack="starter" href="https://buy.stripe.com/aFa8wR9m46S7gqoa5i5kk04">Buy Starter</a></article>
        <article class="pet-price is-best"><p class="pet-kicker">Standard · best value</p><p class="price">$25</p><p>350 credits · about 7¢ a portrait</p><a class="btn btn-orange" data-pack="standard" href="https://buy.stripe.com/bJebJ37dW4JZ8XW1yM5kk05">Buy Standard</a></article>
      </div>
      <p class="pet-actions"><button type="button" class="btn" id="pet-back">Back to styles</button></p>
    </div>
    <p class="pet-status" id="pet-status" role="status" aria-live="polite"></p>
    <noscript><p>This tool needs JavaScript to upload a photo and generate a portrait.</p></noscript>
  </div>
</div>
<div class="wrap">
  <section class="section-block" id="examples"><h2>Example portraits</h2>
    <p>Every portrait below was made by this tool from the one puppy photo shown first. Your results depend on your photo, and the pet stays the subject.</p>
    <div class="pet-examples">{self._pet_examples(data)}</div>
  </section>
  <section class="section-block" id="reviews"><h2>What Customers Say</h2>
    <div class="pet-reviews">
      <figure class="pet-review">
        <blockquote><p>My daughter loved the cartoon portrait of our Rottweiler, Peanut.</p></blockquote>
        <figcaption>Customer review</figcaption>
      </figure>
    </div>
  </section>
  <section class="section-block"><h2>How it works</h2><ol class="pet-steps">{steps}</ol></section>
  <section class="section-block" id="pricing"><h2>Pricing</h2>
    <p>One-time packs. One credit makes one portrait. Credits never expire. There is no subscription. The first three portraits on an email are free and watermarked. Each button opens Stripe. After you pay, you return here and the credits are applied to your email shortly.</p>
    <div class="pet-prices">
      <article class="pet-price"><p class="pet-kicker">Starter</p><p class="price">$12 <span>one time</span></p><p>150 portraits. Eight cents each.</p><a class="btn btn-orange" data-pack="starter" href="https://buy.stripe.com/aFa8wR9m46S7gqoa5i5kk04">Buy Starter — $12</a></article>
      <article class="pet-price is-best"><p class="pet-kicker">Standard</p><p class="price">$25 <span>one time</span></p><p>350 portraits. About seven cents each. Best value.</p><a class="btn btn-orange" data-pack="standard" href="https://buy.stripe.com/bJebJ37dW4JZ8XW1yM5kk05">Buy Standard — $25</a></article>
    </div>
  </section>
  <section class="section-block" id="faq"><h2>Frequently asked questions</h2><dl class="faq">{faq_html}</dl></section>
  <section class="section-block"><h2>More from Photo Studios Texas</h2>
    <ul class="plain-list">
      <li><a href="/services/photo-editing/">Photo editing and retouching</a> when you want a person to finish the picture.</li>
      <li><a href="/services/photo-enhancement/">Photo enhancement</a> for blurry or small photos.</li>
      <li><a href="/tools/">Free photo tools</a> that run in your browser and do not upload the file.</li>
      <li><a href="/cities/">Find a photo studio in Texas</a> or read a <a href="/blog/">city guide</a>.</li>
    </ul>
  </section>
</div>"""
        faq_schema = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in FAQ
            ],
        }
        app_schema = {
            "@context": "https://schema.org",
            "@type": "WebApplication",
            "name": "Custom Pet Portraits",
            "url": self.abs_url(path),
            "applicationCategory": "MultimediaApplication",
            "operatingSystem": "Web",
            "description": "Turn a pet photo into a custom portrait. The first three are free. Credit packs are one-time and never expire.",
            "offers": [
                {"@type": "Offer", "price": "0", "priceCurrency": "USD", "description": "First 3 portraits free, with a watermark"},
                {"@type": "Offer", "price": "12", "priceCurrency": "USD", "description": "Starter pack: 150 portrait credits"},
                {"@type": "Offer", "price": "25", "priceCurrency": "USD", "description": "Standard pack: 350 portrait credits"},
            ],
        }
        image = {
            "src": "/images/pet-styles/oil-painting.jpg",
            "width": 512,
            "height": 512,
            "alt": "Sample oil painting pet portrait",
            "abs": self.abs_url("/images/pet-styles/oil-painting.jpg"),
        }
        extra = (
            '<link rel="stylesheet" href="/assets/pet-portraits/pet.css">\n'
            '<script src="/assets/pet-portraits/pet.js" defer></script>\n'
        )
        self.write_page(path, self.layout(
            "Custom Pet Portraits from Your Photo | PhotoStudiosTexas",
            "Turn a photo of your pet into a custom portrait. Pick a style. The first three are free and watermarked. One-time credit packs, no subscription.",
            path,
            body,
            "pets",
            [self.breadcrumb_schema(crumbs, path), app_schema, faq_schema],
            extra_head=extra,
            image=image,
        ))
