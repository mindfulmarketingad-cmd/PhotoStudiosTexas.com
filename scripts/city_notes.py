"""Hand-written notes for a few city hubs. Stdlib only.

Each note groups that city's studios by what people search for, using only
facts from the listing data or the studio's own website text. Studio links are
resolved by slug at build time, so a removed studio drops out instead of
leaving a dead link.
"""

from __future__ import annotations

import html

CITY_NOTES = {
    "montgomery": {
        "updated": "2026-12-12",
        "title": "Photo Studios in Montgomery, TX: Studio Rentals and Portrait Sessions",
        "description": (
            "6 photo studios in Montgomery, TX: natural light and content creation studios you can rent, "
            "plus photographer-led family, headshot, boudoir, maternity and event sessions. Ratings, hours, booking."
        ),
        "heading": "Montgomery studios by what you need",
        "intro": (
            "Montgomery is a small list, but it splits cleanly. Four studios are spaces you book for your own shoot, "
            "and two are photographers who run the session for you. Pick the side first, then compare ratings and hours below."
        ),
        "groups": [
            {
                "title": "Rent a studio for your own shoot or content",
                "items": [
                    ("lago-farm", "Its own site describes a naturally lit studio with hourly bookings and seasonal sets, aimed at photographers and creatives. Online booking is on the listing."),
                    ("the-light-room-studio-llc", "A natural light studio in Historic Downtown Montgomery, by its own description. Online booking is on the listing."),
                    ("lakeside-studios", "Describes itself as a waterfront studio on Lake Conroe with indoor and outdoor spaces for portraits, branding, headshots and family sessions."),
                    ("the-creators-lounge-photo-studio", "A photo, video and podcast studio, by its own description, with rotating styled sets and natural light. Its site gives a rate from $70 an hour, the only published price in Montgomery."),
                ],
            },
            {
                "title": "Book a photographer for the session",
                "items": [
                    ("heart-lens-photography", "Family, senior and headshot photography in Montgomery, The Woodlands and Conroe, by its own description. Listing evidence also covers events, weddings, commercial and drone work."),
                    ("photography-by-niki", "Portrait and headshot photography since 2005, by its own description. Listing evidence also covers maternity, newborn, couples, boudoir and pet sessions."),
                ],
            },
        ],
        "ask": (
            "For a rental, ask what the hourly rate includes (lights, backdrops, props), the minimum booking, "
            "and whether video or a larger group costs more. For a boudoir, maternity or event session, ask who will be "
            "in the room, how many edited images are included, and when the gallery arrives. None of those answers are "
            "fields in the listing data."
        ),
    },
}


def fmt_day(iso: str) -> str:
    year, month, day = (int(part) for part in iso.split("-"))
    months = ["January", "February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November", "December"]
    return f"{months[month - 1]} {day}, {year}"


def city_note(city) -> dict | None:
    return CITY_NOTES.get(city.slug)


def city_note_html(city, guide_link: str = "") -> str:
    note = CITY_NOTES.get(city.slug)
    if not note:
        return ""
    by_slug = {studio["slug"]: studio for studio in city.studios}
    groups = []
    for group in note["groups"]:
        rows = []
        for slug, text in group["items"]:
            studio = by_slug.get(slug)
            if not studio:
                continue
            rows.append(
                f'<li><a href="{html.escape(studio["url_path"], quote=True)}">{html.escape(studio["name"])}</a>: '
                f"{html.escape(text)}</li>"
            )
        if rows:
            groups.append(f'<h3>{html.escape(group["title"])}</h3><ul class="plain-list">{"".join(rows)}</ul>')
    if not groups:
        return ""
    updated = note["updated"]
    extra = f"<p>{guide_link}</p>" if guide_link else ""
    return f"""<section class="section-block" id="by-need">
  <h2>{html.escape(note["heading"])}</h2>
  <p class="muted">Updated <time datetime="{updated}">{fmt_day(updated)}</time></p>
  <p>{html.escape(note["intro"])}</p>
  {"".join(groups)}
  <p>{html.escape(note["ask"])}</p>
  {extra}
</section>"""
