# Daily growth log

## 2026-12-11

Search Console (sc-domain:photostudiostexas.com, Nov 11 to Dec 9, 2026) behind today's picks:

- `/tx/san-antonio/cady/`: 332 impressions, 2 clicks, average position 8.5. Queries include "cady san antonio" (91 impressions, position 7.7), "cady san antonio reviews" (35, position 10.1) and "cady photography" (24, position 7.7).
- `/blog/best-photo-studios-in-plano-tx/`: 151 impressions, 1 click, position 32. Queries include "best local photo studio(s)" (positions 12 to 17) and "headshots plano" (position 94).
- `/blog/best-photo-studios-in-austin-tx/`: 137 impressions at position 35. Headshot queries show up for other cities (for example "headshots fort worth", 42 impressions), and Austin had no headshot guide.

Changes:

1. New page: `/blog/austin-headshot-studios/`, a headshot guide built from the directory's own Austin data (29 studios with headshot evidence), covering session vs studio rental, how to read the numbers, questions to ask, and a review-weighted shortlist. Austin added to headshot cross-links.
2. Page update: `/blog/best-photo-studios-in-plano-tx/` gets a "Best local Plano photo studios by what you need" section (headshots, portraits, weddings, family, commercial, each with its count and top review-weighted studio) and a description aimed at "best local photo studios".
3. Site improvement: guides now carry their own published and updated dates (byline and Article schema), and sitemap.xml gives a lastmod for guide pages.
4. Listing enriched: Cady, San Antonio (`/tx/san-antonio/cady/`). New "Checked details" section from Cady's own location, locations, and session-prep pages, checked Dec 11: sessions, hours on the studio site (Wed to Sun 9 AM to 8 PM; Google shows Thursday closed, flagged), holiday closures, check-in, sets, stylists, guests, parking in front of the studio, and nearby food from a Places lookup. Not published by Cady and left blank: prices, square footage, lighting and equipment, cyc wall. New title targets "Cady San Antonio" searches. Data lives in `data/listing-details.json`; sources are named, not linked, to keep studio homepages unlinked.

Checks: `python3 scripts/build.py` built 3,303 pages. `scripts/check_links.py` reports only the external Amazon links that were already failing before today (6,614 before, 6,616 after; the 2 new ones are the standard Amazon links on the new guide page).

## 2026-12-12

Search Console (sc-domain:photostudiostexas.com, Nov 12 to Dec 10, 2026: 213 clicks, 32,026 impressions) behind today's picks:

- Studio rental gap: no page targeted rental searches. "photo studio rental" (18 impressions, position 11.7), "photography studio rental" (12, 12.3), "content creation studio near me" (20, 15.6), "content creator studios near me" (42, 42.6), "studio pod houston" (40, 40.0). `/tx/houston/studio-rental/` averaged position 29.6 on these queries and the Dallas rental pages 60 to 70.
- `/tx/montgomery/`: 281 impressions, 0 clicks, position 16.9. Queries include "event photo studio" (78, position 4.6), "boudoir studio near me" (60, 8.3), "content creation studio near me" (17, 10.6), "photo studio rental" and "boudoir studio rental". The hub was a thin small-city page with no intro, table, or FAQ.
- `/tx/spring/cady/`: 296 impressions, position 12.1. Queries "cady woodlands" (58, 10.1), "cady spring reviews" (46, 7.3), "cady houston" (14, 16.1), "cady the woodlands" (14, 8.1).

Changes:

1. New page: `/blog/photo-studio-rental-texas/`, "Photo Studio Rental in Texas: How to Rent a Studio by the Hour". Built from the directory's 127 studios with rental evidence: rental vs session vs self photo, content creation (video and natural light overlap), rental listings by city with online booking counts, the 6 hourly rates rental studios publish ($30 to $100) plus 12 other stated hourly rates flagged as possibly photographer rates, a pre-booking checklist, and review-weighted shortlists for Houston, Dallas, Austin, and San Antonio. Linked from every city hub, rental specialty and category pages, the blog hub, and the home guide chips.
2. Page update: `/tx/montgomery/` (position 16.9). Added to the data-driven hubs (intro, comparison table, FAQ with schema), plus a hand-written "Montgomery studios by what you need" section splitting the 4 rental spaces from the 2 photographer-led studios, an updated date, a rental-focused title and description, CollectionPage dateModified, and a sitemap lastmod. Notes live in `scripts/city_notes.py`.
3. Site improvement: `scripts/check_links.py` failed on every page (6,614 problems) because of the sitewide Amazon camera-gear banner and popup links, which hid any real broken link, orphan, or sitemap mismatch. Amazon links that carry the site's Associates tag are now allowed; any other Amazon link still fails. The checker passes clean.
4. Listing enriched: Cady, Spring (`/tx/spring/cady/`), which Cady calls its Woodlands studio. Checked details from Cady's Woodlands location page, Cady's help center article on Woodlands destination scenes, and the senior session prep page, checked Dec 12: sessions, outdoor and destination scenes at The Woodlands Mall, hours on the studio site (Tuesday to Sunday 9 AM to 8 PM; Google shows Thursday closed, flagged), holiday closures, booking, check-in, stylists, guests, parking, and six nearby restaurants and coffee shops from a Places lookup. Not published by Cady: prices, square footage, lighting and equipment, cyc wall. Title now targets "Cady The Woodlands" searches.
5. Linkable content: `/blog/texas-photo-studio-report/`, "Texas Photo Studio Report 2026", an original study of all 1,860 listings: 141 studios (8%, about 1 in 13) state a price; 70% of rated studios show a perfect 5.0 and the median has 13 reviews; 27% have online booking; 80% of studios with hours open on a weekend; specialty shares; ownership labels; a 15-city comparison table; methodology and a suggested citation. Linked from every city hub and specialty page through the guide chips.

Checks: `python3 scripts/build.py` built 3,305 pages. `python3 scripts/check_links.py` passes with no problems.

## 2026-12-13

Search Console (sc-domain:photostudiostexas.com, Nov 13 to Dec 11, 2026: 210 clicks, 28,670 impressions) behind today's picks:

- Boudoir gap outside Houston: "boudoir studio near me" (60 impressions, position 8.3), "boudoir portraits near me" (44, 15.4), "boudoir near me" (40, 17.4), "boudoir photography studio near me" (26, 16.9). `/tx/fort-worth/boudoir/` had 115 impressions at position 39.4, with "boudoir photography fort worth" (17, 63.9) and "boudoir portraits fort worth" (8, 57.4) far down. Only Houston had a boudoir guide.
- `/categories/self-photo-studios/`: 131 impressions, 2 clicks, position 18.0. Queries "selfie studio near me" (7.4), "selfie studio" (9.8), "self portrait studio" (9.0), "self serve photo studio" (21.3), "take your own pictures studio" (10.0). The title led with "self photo studio" rather than the selfie terms people search.
- `/tx/humble/scott-tate-photography/`: 159 impressions, position 10.4, mostly "scott tate" (53, 4.4) and "scott tate photography" (29, 4.7). The page had no checked details.

Changes:

1. New page: `/blog/dallas-fort-worth-boudoir-studios/`, "Dallas-Fort Worth Boudoir Studios: How to Choose One and What to Ask". 19 DFW studios with boudoir evidence across 13 cities (7 in Dallas and Fort Worth, 12 in the suburbs), a city list, questions to ask, review, hours, booking, and stated-price figures, and a review-weighted table with city and online booking. The DFW city set lives in `DFW_CITY_SLUGS` in `scripts/guides.py`. Guides can now list extra cities in `city_slugs`, so this one shows on the boudoir pages and hubs of every DFW city with a boudoir studio, plus the boudoir category, the blog hub, and the home guide chips.
2. Page update: `/categories/self-photo-studios/` (position 18.0). New title and description aimed at "selfie studio near me" and "take your own pictures", a "Texas selfie studios by what you need" section (headshots, graduation and senior, photo booth, studio rental, each with its count and top review-weighted studio with 10+ reviews, plus online booking, accessibility, and how many publish a price), two new FAQs with schema, an updated date, CollectionPage dateModified, and a sitemap lastmod. Notes live in `CATEGORY_NOTES` in `scripts/category_pages.py`.
3. Site improvement: Organization structured data. The homepage now has an Organization node (`#organization`, name, alternate name, logo, image, area served) and the WebSite node has an `@id`, `inLanguage`, and a publisher reference to it. Guide, blog, and About page schema point to the same organization id, so search engines can tie the site name and logo together.
4. Listing enriched: Scott Tate Photography, Humble (`/tx/humble/scott-tate-photography/`). Checked details from the company's homepage, checked Dec 13: it is a school, sports, and commencement portrait company; how parents pre-order with the flyer's event name or order with an access code; office vs mailing address; hours on the website (Monday to Friday 9 AM to 5 PM; Google shows Tuesday to Thursday only, flagged); no individual studio booking; the Google rating spread (3.4 from 63 reviews: 32 five-star, 20 one-star); parking; and six nearby places to eat from a Places lookup. Its section pages returned errors when checked, so season details were left out. Not published: prices, walk-in sessions, retake dates, delivery times.
5. Linkable content: `/blog/highest-rated-photo-studio-in-each-texas-city/`, "The Highest-Rated Photo Studio in 30 Texas Cities, Ranked by Reviews (2026)". For the 30 cities with the most listings, the top operational studio with 10+ Google reviews by review-weighted score, with runner-up. Findings: the median winner has 128 reviews and 20 of 30 have 100+; 29 winners and 26 runners-up show 5.0, and 304 studios with 10+ reviews in these cities show 5.0, so review count usually decides first place. Includes the formula, methodology, and a suggested citation.

Checks: `python3 scripts/build.py` built 3,307 pages. `python3 scripts/check_links.py` passes with no problems. JSON-LD on the changed pages parses.
