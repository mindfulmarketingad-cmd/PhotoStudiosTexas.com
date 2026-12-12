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
