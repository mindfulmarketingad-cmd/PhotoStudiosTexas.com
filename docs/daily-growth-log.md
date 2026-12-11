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
