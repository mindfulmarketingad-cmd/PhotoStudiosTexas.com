# PhotoStudiosTexas.com

Static directory of photo studios in Texas, plus photo editing and photo enhancement services. Pages are plain HTML generated from a cleaned Outscraper export. [Vercel](https://vercel.com) builds the site with `python3 scripts/build.py` and serves `dist/`. The canonical base URL is `https://photostudiostexas.com`.

## Page counts from this export

| | |
| --- | --- |
| Source rows | 2,006 |
| Studios published | 1,860 |
| City hubs | 324 |
| Cities with a single studio | 147 |
| Indexable HTML pages | 2,192 |
| Temporarily closed (kept and labeled) | 88 |

The link checker reaches every indexable page within 2 clicks of the home page.

### Largest cities

Houston 284, Dallas 152, Austin 123, San Antonio 93, Fort Worth 64, El Paso 45, McKinney 29, Arlington 26, Katy 26, McAllen 24, Spring 24, Plano 22.

## URLs

| Path | Page |
| --- | --- |
| `/` | Texas home: full-width studio hero, city search, featured studios, every city |
| `/tx/` | Texas hub used in breadcrumbs |
| `/tx/<city>/` | City hub: every studio, nearby cities, editing CTA |
| `/tx/<city>/<studio>/` | Studio details, other studios in the city, nearby cities |
| `/cities/` | A–Z city index |
| `/categories/` | Statewide category hub (only categories with at least one qualifying studio) |
| `/categories/<slug>/` | Statewide category page: `portrait-studios`, `family-photo-studios`, `headshot-studios`, `wedding-photo-studios`, `prom-photo-studios`, `maternity-photo-studios`, `christmas-photo-studios`, `graduation-photo-studios`, `natural-light-photo-studios`, `photo-prop-rentals`, `couples-photo-studios`, `self-photo-studios`. Same cards, filter chips, ratings, schema as city hubs, plus a city filter |
| `/services/` | Service hub listing photo editing and photo enhancement |
| `/services/photo-editing/` | Professional Photo Editing & Retouching, $49.99, with a before-and-after gallery |
| `/services/photo-enhancement/` | Photo Enhancement & Upscaling, $49.99 per photo |
| `/blog/` | Blog hub: ranked city guides |
| `/blog/best-photo-studios-in-<city>-tx/` | "The 10 Best Photo Studios in <City> Texas" for every city with 10+ studios (34 today). Ranking: `(reviews × rating + 10 × Texas mean) ÷ (reviews + 10)`, open and reviewed studios only. Article, ItemList, FAQPage schema |
| `/blog/photo-studio-rental-texas/` | Statewide studio rental guide: rental listings by city, published hourly rates, checklist |
| `/blog/texas-photo-studio-report/` | Texas Photo Studio Report 2026: original statewide figures from the directory data, with methodology and citation |
| `/blog/dallas-fort-worth-boudoir-studios/` | Dallas-Fort Worth boudoir guide: DFW studios with boudoir evidence by city and review-weighted score (city list in `DFW_CITY_SLUGS`) |
| `/blog/highest-rated-photo-studio-in-each-texas-city/` | Ranking: top review-weighted studio (10+ reviews) in the 30 cities with the most listings, with methodology and citation |
| `/tools/` | Free tools hub |
| `/tools/<tool>/` | Image Background Remover, Image Resizer, Image Compressor, Image Cropper, Image Format Converter. All run in the browser (`assets/tools/`); nothing is uploaded |
| `/about/` | About and contact |
| `/llms.txt` | Site summary for AI crawlers |
| `/api/geo` | Vercel function (`api/geo.js`) that returns the visitor's approximate city and coordinates from Vercel IP-geolocation headers. `assets/home-geo.js` uses it to show "Top studios near <City>" on the homepage. `/?near=<city-slug>` forces a city for testing |
| `/sitemap/` | HTML sitemap |
| `/sitemap.xml` | XML sitemap |
| `/robots.txt` | Robots file |

The homepage hero photograph is *Photographic studio* by [Alexander Dummer](https://unsplash.com/photos/aS4Duj2j7r4), published on Unsplash on 16 August 2016 and released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Source files and the credit live in `assets/hero/`.

City hubs link to every studio in that city, to nearby cities (by the average coordinates of listings in each city), back to `/` and `/tx/`, and to both services. Studio pages use the breadcrumb Home → Texas → City → Studio, with `BreadcrumbList` schema. Studio pages include `LocalBusiness` schema. Titles, descriptions, and canonical tags are unique.

## Set the payment link

Edit **`config/site.json`**. This is the only place the payment URL is defined:

```json
"STRIPE_PAYMENT_LINK": "https://buy.stripe.com/your-editing-link",
"STRIPE_PAYMENT_LINK_ENHANCE": "https://buy.stripe.com/your-enhancement-link"
```

Leave a key as `""` until that Stripe Payment Link exists. A value that starts with `https://` becomes the Order Now button on that service page. Anything else keeps the button on the order form, which includes a service selector.

Also in that file:

- `ORDER_FORM_ENDPOINT` — optional `https://` URL that receives the order form as a normal POST (`name`, `email`, `instructions`, and `service`). Leave empty to open a `mailto:` to `CONTACT_EMAIL`.
- `CONTACT_EMAIL` — address used for the mailto fallback. The form does not upload files; the page asks the customer to paste a share link or attach images in their email app.

Rebuild after changing the file:

```bash
python3 scripts/build.py
```

That regenerates `dist/assets/site-config.js` from the same keys. To add another service later, append an object to `config/services.json` and rebuild. The main nav links to `/services/`, which lists every entry.

## Rebuild from a new Outscraper export

The cleaner needs `openpyxl` (`pip install -r requirements.txt`). The site build itself is Python standard library only, which is what Vercel runs.

```bash
python3 scripts/clean_data.py path/to/new-export.xlsx
python3 scripts/build.py
python3 scripts/check_links.py
python3 -m http.server 4173 --directory dist
```

With no path, `clean_data.py` reads `data/source/outscraper-photography-studio-tx.xlsx`. Cleaning writes `data/studios.json` and `data/cleaning-report.json`. Do not hand-edit studio fields; the generator prints only what is in that file.

`scripts/check_links.py` fails on broken internal links, orphan HTML pages, a sitemap that does not match the pages, duplicate titles, missing favicon or logo tags, or the word “Fiverr”.

## How the export was cleaned

Nothing was filled in when the export left a field blank. Decisions recorded in `data/cleaning-report.json`:

- Kept `state_code` TX only. Dropped 60 rows in other states (the query also returned places such as Dallas, Georgia, and New York).
- Dropped 84 Texas rows with `business_status` `CLOSED_PERMANENTLY`. Kept 88 `CLOSED_TEMPORARILY` rows and labeled them.
- Did not fold small cities into a neighbor. Every studio stays on the city named in the listing, including the 147 cities with one studio. Nearby-city links are the grouping.
- City strings are kept as published, except whitespace cleanup and a short alias list: `St Jo` → Saint Jo, `Mt Pleasant` → Mount Pleasant (plus Fort Worth, DeSoto, McKinney, and McAllen variants for later exports).
- Removed 2 duplicate listings that share a normalized name, city, and street address: a second The Evergreen Studios row in Houston (kept the one with 11 reviews) and a Willow Haus row in Mineral Wells whose address was garbled. Same-name studios at different addresses stay, including chains.
- Category on the page is the export’s `type` field. `subtypes` are kept separately. The export’s `category` column was empty for almost every row. Descriptions, ratings, hours, phones, websites, and photo URLs are copied only when present.

## Logo and icons

`assets/brand/` holds the mark (aperture plus a Texas star) and the PhotoStudios / Texas wordmark:

- `logo-light.svg` — white wordmark for the black header
- `logo-dark.svg` — black wordmark for the white footer
- `favicon.svg`, `favicon.ico` (16 and 32), `apple-touch-icon.png` (180), `icon-192.png`, `icon-512.png`
- `og-image.png` (1200×630) and `site.webmanifest`

Every page links these from `<head>`. Regenerate them locally (not on Vercel) with Pillow, fontTools, and CairoSVG:

```bash
pip install pillow fonttools cairosvg
python3 scripts/render_brand.py
```

## Layout

```
config/site.json          payment link, contact email, feature counts
config/services.json      service packages
data/studios.json         cleaned listings
data/cleaning-report.json what was dropped and why
data/source/              original xlsx
assets/site.css
assets/site.js            search, city jump, order button, mailto form
assets/directory.css      studio card chips, filter bar, studio page sections
assets/directory.js       open-now status, hours highlight, city filter bar
assets/city-images/       generated 1200x630 featured image per city
assets/category-images/   generated 1200x630 image per category page and the hub
data/website-evidence.json    homepage plus up to 10 service subpages per studio (headings, menu links, offering sentences)
data/category-evidence.json   GENERATED: which studios qualify for each category and the evidence text
data/category-overrides.json  manual exclusions from spot-checking, with reasons
data/website-enrichment.json  public homepage info per studio (title, description, socials)
assets/brand/             logo, favicons, manifest, social image
scripts/clean_data.py
scripts/enrich_websites.py reads each studio's own homepage (aiohttp, bs4; local only)
scripts/studio_info.py     hours parsing, specialties, features, summaries
scripts/directory_pages.py studio, city hub, and specialty pages
scripts/render_city_images.py  Pillow city images (local only)
scripts/enrich_categories.py   crawls homepages and service subpages for category evidence (aiohttp, bs4; local only)
scripts/categories.py          strict, word-bounded rules for the six categories
scripts/generate_category_evidence.py  applies the rules and overrides, writes data/category-evidence.json
scripts/category_pages.py      /categories/ pages and category links on city, studio, home, sitemap, llms.txt
scripts/render_category_images.py  Pillow category images (local only)
scripts/city_notes.py          hand-written "by what you need" notes for a few city hubs (title, description, updated date)
scripts/build.py
scripts/check_links.py
scripts/render_brand.py
vercel.json               build command and dist output
```

## Listing data on each page

- Hours, rating breakdown, amenities (Google "about" attributes), the booking link when the listing has one, photos count, verified flag, neighborhood, and time zone come straight from the export. Phone numbers, email addresses, and website homepages are not published.
- Specialties are inferred from Google listing categories, the business name, topics customers mention, the booking link, and the studio's own homepage text. Pages label them "based on listing details". Nothing is added when no field supports it.
- The export has no review text, only the rating, count, per-star counts, and a few review topics. Pages link to Google for the actual reviews.
- Specialty pages (`/tx/<city>/<specialty>/`) exist only where 3 or more studios in a city share the specialty and the specialty is not every studio in the city.
- Refresh website info with `python3 scripts/enrich_websites.py` (use `--refresh` to refetch all), then `python3 scripts/clean_data.py`, `python3 scripts/render_city_images.py` if cities changed, and `python3 scripts/build.py`.

## Statewide category pages

Every specialty the directory uses (the named categories (including natural light, photo prop rental, couples, pets, and self photo studios) plus newborn, seniors, quinceañera, boudoir, commercial, real estate, events, passport, studio rental, video, drone, photo booths, restoration, classes, and model portfolios) gets a statewide page **only if at least one studio truly offers the service**. No page and no link is created for an empty category, and `check_links.py` fails if one appears.

- A studio qualifies only with evidence: its Google listing category (Portrait studio, Wedding photographer), its business name, its listing description, its booking page, or its own website (title, meta description, headings, menu links, service pages, and sentences that describe an offering). A generic "photographer" does not count.
- Rules are word-bounded and exclude look-alikes: `family-owned`, wedding venues, planners and boutiques, maternity clothing and pregnancy centers, testimonials, restoration, workshops for photographers, painted portraits, bridal boudoir, space-rental and self-service studios, event venues, makeup artists.
- The evidence for every studio and category is stored in `data/category-evidence.json` (source type, matched text, page). The build reads only that file, so builds are deterministic. The card chips and city specialty pages for these six categories use the same evidence.
- Manual spot-check exclusions live in `data/category-overrides.json` with reasons.
- The named categories (portraits, family, headshots, weddings, prom, maternity, Christmas, graduation, natural light, photo prop rental, couples, pets, and self photo studios) also get a city-level page whenever a city has at least one qualifying studio, at the same URL as any existing city specialty page (for example `/tx/austin/headshots/`, `/tx/houston/pet-photography/`, or `/tx/houston/self-photo-studios/`).
- Refresh: `python3 scripts/enrich_categories.py` (add `--refresh` to refetch), then `python3 scripts/generate_category_evidence.py`, then `python3 scripts/build.py` and `python3 scripts/check_links.py`.

`dist/` is gitignored. Vercel creates it on deploy.

## Forms, uploads and analytics

- Order, contact and claim/removal forms post to `api/submit.js`, which emails the owner through Resend. Vercel env vars: `RESEND_API_KEY` (sending-only key), `FORM_TO_EMAIL`, `FORM_FROM_EMAIL` (must be on a Resend-verified domain).
- Customer photos upload straight to Vercel Blob through `api/upload.js` (25 MB each, up to 12 files). Env var: `BLOB_READ_WRITE_TOKEN`. The browser uploader is bundled with `npm run bundle:upload` into `assets/blob-upload.js`.
- Vercel Web Analytics is enabled for the project; the script is `/_vercel/insights/script.js`.

## Book Now lead form

Studio phone numbers, emails, website homepages, and social links are not published. A booking link is shown when the Google listing has one. Every studio page, the homepage, and every listing card also use a **Book Now** form that posts to `api/lead.js`. It inserts a row into the shared general `leads` table in Supabase (the same table lakelandconcretecontractors.org uses; this site's rows have `page_url = photostudiostexas.com`) and emails the owner through Resend. Vercel env: `LEADS_SUPABASE_SERVICE_ROLE_KEY` (service role key of that Supabase project, server only), optional `LEADS_SUPABASE_URL`. Never commit keys.

## Professional Headshot Generator ($9.99)

Page: `/professional-headshot-generator/`. Built by `scripts/headshot_page.py`; looks, free-preview count, and pack size/price live in `data/headshot-styles.json`. API: `api/headshot-lead.js`, `headshot-generate.js`, `headshot-account.js`, `headshot-image.js`, and `api/stripe-webhook.js`. Headshot accounts are stored beside pet accounts under a `headshot:` key, so counts never mix.

Flow: upload photo, enter email, pick a look. The first 2 previews per email are free, 640 px, and watermarked. Paying $9.99 adds 10 full-resolution, unwatermarked headshots to the email. Paid credits are spent before free previews. A failed generation returns the preview or credit.

To turn payments on:

1. In Stripe, create a **$9.99 one-time Payment Link** (USD). Set its after-payment redirect to `https://photostudiostexas.com/professional-headshot-generator/?paid=1`.
2. Paste the link into `config/site.json` as `STRIPE_PAYMENT_LINK_HEADSHOT` and redeploy. Until it is set, the page shows "Checkout is opening soon" instead of a buy button.
3. In Stripe, add a webhook endpoint `https://photostudiostexas.com/api/stripe-webhook/` for `checkout.session.completed` and `checkout.session.async_payment_succeeded`. Set Vercel env `STRIPE_WEBHOOK_SECRET` to its signing secret. Without this nothing is credited after payment. The same endpoint also handles Featured listing subscription events (`customer.subscription.updated` and `customer.subscription.deleted`). This site does not use `STRIPE_SECRET_KEY`.
4. Optional: `HEADSHOT_PAYMENT_LINK_ID` (the `plink_...` id) lets the webhook credit a purchase made without the page's email reference, using the email typed at checkout.

The page adds `client_reference_id=hs_<base64url email>` and `prefilled_email` to the link, so credits land on the email used on the page even if another is typed at Stripe. The webhook verifies Stripe's signature, only credits paid sessions of exactly $9.99 USD with that reference, and is idempotent per Stripe session id.

Image model: headshots must keep the person's face, so generation only runs on `pollinations` or `gateway` (Vercel AI Gateway, used automatically when `AI_GATEWAY_API_KEY` or `VERCEL_OIDC_TOKEN` exists). Override with `HEADSHOT_IMAGE_PROVIDER`. The free pix2pix model used for pet portraits is refused unless `HEADSHOT_ALLOW_FREE_MODEL=1`. Also needed, same as pet portraits: `PET_TOKEN_SECRET` (or `BLOB_READ_WRITE_TOKEN`) and Blob storage.

Checks: `node scripts/test-headshot.js` (signature, idempotent credits, refunds, provider guard).


## Paid listing claims ($49.99/month)

Owners pay through the Stripe Payment Link in `config/site.json` (`STRIPE_CLAIM_PAYMENT_LINK`, or the build env var of the same name). The claim page `/claim-listing/` shows the price and button; the Stripe success redirect `/?claim=success` shows a thank-you banner. The page adds `client_reference_id=<city>--<studio>` to the link when it was opened from a studio page. Featured listing, photo editing, and photo enhancement Payment Links are on hub Stripe account `acct_1MOoSILlgxXvIOfe`. After a Featured payment, `/api/stripe-webhook/` activates the listing. That requires a webhook on the hub account pointed at `https://photostudiostexas.com/api/stripe-webhook/` and Vercel env `STRIPE_WEBHOOK_SECRET` set to the hub endpoint signing secret. The handler accepts `checkout.session.completed`, `checkout.session.async_payment_succeeded`, `customer.subscription.updated`, and `customer.subscription.deleted`.

After payment, open `/admin-claims/` (noindex), sign in with `CLAIMS_ADMIN_TOKEN` (Vercel env, production + preview), and create an edit link for the listing path, studio name, owner name and owner email. Send that link to the owner. Creating a new link for the same listing replaces the old one. The owner edits at `/edit-listing/#k=<token>`: description, phone, public email, website, booking link, address, rates, amenities, hours, social links and up to 12 photos (Vercel Blob client upload via `api/listing-upload.js`, restricted to that listing's folder). Saves are queued; approve or reject them in `/admin-claims/` (set `CLAIMS_AUTO_APPROVE=1` to skip review). Approved data is served by `api/listing.js` and rendered on the studio page by `assets/claimed.js`, with a "Claimed listing" badge.

Storage is the existing Blob store (`BLOB_READ_WRITE_TOKEN`). Records live under unguessable HMAC pathnames (secret: `CLAIMS_SECRET`, else `PET_TOKEN_SECRET`, else the Blob token) and hold only a SHA-256 hash of the edit token. Preview deployments use the separate namespace `claims-preview`, so tests never touch production listings. Production sends the site owner an email through Resend (`FORM_TO_EMAIL`, `FORM_FROM_EMAIL`) when a profile is submitted for review.
