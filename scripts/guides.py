"""Original planning guides for PhotoStudiosTexas.com. Stdlib only.

Advice is general. Every count, name, rating, hour, and price is filled from
the directory at build time. Guides are not a paid ranking.
"""

from __future__ import annotations

import html
from collections import Counter
import re

import categories as cat
import page_copy as copy
import studio_info as si

GUIDE_DEFS = [
    {
        "slug": "houston-headshot-studios",
        "title": "Houston Headshot Studios: How to Choose and What to Prepare",
        "short": "Houston headshot guide",
        "description": "How to choose a Houston headshot studio, what to prepare, and which listed studios have headshot evidence and the strongest review-weighted scores.",
        "kind": "specialty",
        "city_slug": "houston",
        "spec_id": "headshots",
        "category_id": "headshots",
    },
    {
        "slug": "dallas-headshot-studios",
        "title": "Dallas Headshot Studios: How to Compare Listings Before You Book",
        "short": "Dallas headshot guide",
        "description": "A practical guide to Dallas headshot studios: how to read star ratings, where the listings cluster, and what to line up before a corporate or personal session.",
        "kind": "specialty",
        "city_slug": "dallas",
        "spec_id": "headshots",
        "category_id": "headshots",
    },
    {
        "slug": "san-antonio-headshot-studios",
        "title": "San Antonio Headshot Studios: What to Check Before You Book",
        "short": "San Antonio headshot guide",
        "description": "San Antonio has a shorter headshot list than Houston or Dallas. Here is how to compare those studios, including review counts, hours, and booking links.",
        "kind": "specialty",
        "city_slug": "san-antonio",
        "spec_id": "headshots",
        "category_id": "headshots",
    },
    {
        "slug": "fort-worth-headshot-studios",
        "title": "Fort Worth Headshot Studios: A Checklist for Choosing One",
        "short": "Fort Worth headshot guide",
        "description": "Fort Worth headshot studios, separate from Dallas. A checklist for hours, booking, and review counts, plus the strongest review-weighted listings.",
        "kind": "specialty",
        "city_slug": "fort-worth",
        "spec_id": "headshots",
        "category_id": "headshots",
    },
    {
        "slug": "austin-headshot-studios",
        "title": "Austin Headshot Studios: How to Pick One and Prepare",
        "short": "Austin headshot guide",
        "description": "How to choose an Austin headshot studio: separating photographer-led sessions from room rentals, reading review counts, hours, and booking links, plus a shortlist.",
        "kind": "specialty",
        "city_slug": "austin",
        "spec_id": "headshots",
        "category_id": "headshots",
        "published": "2026-12-11",
    },
    {
        "slug": "houston-boudoir-studios",
        "title": "Houston Boudoir Studios: How to Choose and What to Ask",
        "short": "Houston boudoir guide",
        "description": "How to choose a Houston boudoir studio using published ratings, hours, and booking links, plus the questions worth asking before you book.",
        "kind": "specialty",
        "city_slug": "houston",
        "spec_id": "boudoir",
        "category_id": "boudoir",
    },
    {
        "slug": "self-photo-studio-vs-traditional-photo-studio",
        "title": "Self Photo Studio vs Traditional Photo Studio",
        "short": "Self photo vs traditional studio",
        "description": "The difference between a self photo studio and a traditional photographer-led studio, and the Texas self photo studios with evidence on their listing or website.",
        "kind": "explainer",
        "spec_id": "self-photo",
        "category_id": "self-photo",
        "also_specs": ["headshots"],
    },
    {
        "slug": "how-to-choose-a-photo-studio-near-you",
        "title": "How to Choose a Photo Studio Near You",
        "short": "How to choose a photo studio",
        "description": "A practical way to choose a photo studio near you in Texas: session type, review counts, hours, booking, and neighborhood, using the directory's own data.",
        "kind": "explainer",
        "spec_id": None,
        "category_id": None,
        "also_specs": [],
    },
    {
        "slug": "photo-studio-rental-texas",
        "title": "Photo Studio Rental in Texas: How to Rent a Studio by the Hour",
        "short": "How to rent a photo studio",
        "description": "Where Texas photo studios rent space by the hour, the hourly rates studios publish, content creation studios, and the questions to ask before you book a rental.",
        "kind": "explainer",
        "spec_id": "rental",
        "category_id": "rental",
        "also_specs": ["video", "natural-light"],
        "published": "2026-12-12",
    },
    {
        "slug": "texas-photo-studio-report",
        "title": "Texas Photo Studio Report 2026: Prices, Ratings, Hours and Online Booking",
        "short": "Texas photo studio report 2026",
        "description": "An original study of every photo studio in this Texas directory: how few publish a price, how ratings and review counts compare, weekend hours, online booking, and city-by-city figures.",
        "kind": "explainer",
        "spec_id": None,
        "category_id": None,
        "also_specs": [],
        "published": "2026-12-12",
    },
    {
        "slug": "dallas-fort-worth-boudoir-studios",
        "title": "Dallas-Fort Worth Boudoir Studios: How to Choose One and What to Ask",
        "short": "Dallas-Fort Worth boudoir guide",
        "description": "Boudoir studios across Dallas, Fort Worth, and the suburbs, compared by review count, hours, and online booking, plus the questions to ask before a private session.",
        "kind": "specialty",
        "city_slug": "dallas",
        "city_slugs": ["argyle", "bedford", "celina", "dallas", "euless", "forney", "fort-worth", "frisco",
                       "lewisville", "mansfield", "mckinney", "mesquite", "weatherford"],
        "spec_id": "boudoir",
        "category_id": "boudoir",
        "published": "2026-12-13",
    },
    {
        "slug": "highest-rated-photo-studio-in-each-texas-city",
        "title": "The Highest-Rated Photo Studio in 30 Texas Cities, Ranked by Reviews (2026)",
        "short": "Top-rated studio in 30 Texas cities",
        "description": "The best-reviewed photo studio in each of the 30 Texas cities with the most studios in this directory, using a review-weighted score that does not let a few five-star reviews win.",
        "kind": "explainer",
        "spec_id": None,
        "category_id": None,
        "also_specs": [],
        "published": "2026-12-13",
    },
]
GUIDE_BY_SLUG = {guide["slug"]: guide for guide in GUIDE_DEFS}
CROSS_LINK_CITIES = {
    "headshots": {"houston", "dallas", "san-antonio", "fort-worth", "austin", "carrollton", "denton"},
    "boudoir": {"houston"},
}
PUBLISHED = "2026-12-01"
PRIOR_REVIEWS = 10  # same prior as extra_pages.rank_score
DFW_CITY_SLUGS = frozenset(GUIDE_BY_SLUG["dallas-fort-worth-boudoir-studios"]["city_slugs"]) | frozenset(
    "arlington plano irving garland mckinney grand-prairie denton mesquite carrollton richardson allen flower-mound "
    "north-richland-hills rowlett desoto grapevine cedar-hill keller wylie haltom-city coppell rockwall hurst burleson "
    "the-colony southlake little-elm colleyville farmers-branch addison prosper glenn-heights duncanville lancaster "
    "midlothian waxahachie crowley saginaw trophy-club roanoke azle benbrook white-settlement sachse murphy anna "
    "princeton highland-village corinth aubrey krum sanger keene cleburne granbury watauga richland-hills "
    "dalworthington-gardens willow-park joshua alvarado godley ennis ferris oak-point cross-roads krugerville decatur".split()
)


def guide_published(guide: dict) -> str:
    return guide.get("published") or PUBLISHED


def guide_updated(guide: dict) -> str:
    return guide.get("updated") or guide_published(guide)


def fmt_day(iso: str) -> str:
    year, month, day = (int(part) for part in iso.split("-"))
    months = ["January", "February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November", "December"]
    return f"{months[month - 1]} {day}, {year}"


def esc(value) -> str:
    return "" if value is None else html.escape(str(value), quote=True)


def http_url(value):
    if value and str(value).strip().lower().startswith(("https://", "http://")):
        return str(value).strip()
    return None


def guides_for_page(city_slug: str | None, spec_id: str | None) -> list[dict]:
    chosen: list[dict] = []
    for guide in GUIDE_DEFS:
        in_city = guide.get("city_slug") == city_slug or city_slug in (guide.get("city_slugs") or [])
        if spec_id is None:
            if in_city or guide["kind"] == "explainer":
                chosen.append(guide)
            continue
        exact = in_city and guide.get("spec_id") == spec_id
        same_spec = (
            guide.get("kind") == "specialty"
            and guide.get("spec_id") == spec_id
            and city_slug in CROSS_LINK_CITIES.get(spec_id, set())
        )
        explainer = guide["kind"] == "explainer" and (
            guide.get("spec_id") in {None, spec_id} or spec_id in (guide.get("also_specs") or [])
        )
        if exact or same_spec or explainer:
            chosen.append(guide)

    def rank(guide: dict) -> tuple:
        in_city = guide.get("city_slug") == city_slug or city_slug in (guide.get("city_slugs") or [])
        exact = in_city and guide.get("spec_id") == spec_id
        return (0 if exact else 1 if guide["kind"] == "specialty" else 2, GUIDE_DEFS.index(guide))

    seen: set[str] = set()
    ordered = []
    for guide in sorted(chosen, key=rank):
        if guide["slug"] in seen:
            continue
        seen.add(guide["slug"])
        ordered.append(guide)
    return ordered


def extra_faq_for(spec_id: str | None) -> list[tuple[str, str]]:
    """General questions that match the guides. No invented local stats."""
    if spec_id == "headshots":
        return [
            (
                "What should I prepare for a headshot session?",
                "Bring two solid-color tops, wear your hair the way you wear it to work, and keep glasses on if you wear them every day. "
                "Ask the studio whether retouching is included and whether the background is a paper sweep, a set, or a blank wall. "
                "This directory does not list a standard package, because most studios do not publish one.",
            ),
            (
                "Is a self photo studio a good idea for headshots?",
                "A self photo studio is a room where you take the photo yourself. It can work for a casual portrait. "
                "For a LinkedIn or company headshot, a photographer-led session is the usual choice because someone else handles posing and light. "
                "The self photo guide linked on this site explains the difference, and a studio is labeled self photo only when its own listing or website says so.",
            ),
        ]
    if spec_id == "boudoir":
        return [
            (
                "What should I ask a boudoir studio before I book?",
                "Ask who will be in the room, whether a friend can come, what wardrobe the studio provides, how long the session is, and how the images are delivered. "
                "Also ask who else can see the gallery. This directory does not publish those policies, because they are not in the listing data.",
            ),
            (
                "Do boudoir pages include prices?",
                "Only when a studio states a rate on its own website. Most do not, and this site does not guess a typical price.",
            ),
        ]
    if spec_id == "family":
        return [
            (
                "What should we prepare for a family studio session?",
                "Agree on clothing before you arrive, bring a backup outfit for kids, and tell the studio the ages of the children. "
                "Ask whether the session is in a studio, outdoors, or both, and how many images you will receive. Those details are not standardized in this directory.",
            ),
        ]
    if spec_id == "self-photo":
        return [
            (
                "How is a self photo studio different from a traditional photo studio?",
                "In a self photo studio you take the photos, usually with a remote shutter, a timer, or a mirror camera. "
                "In a traditional session a photographer directs and shoots. Some businesses do both. "
                "A listing is marked self photo only when the name, Google categories, or the studio's website says so.",
            ),
        ]
    return []


class GuidesMixin:
    """Needs DirectoryMixin, ExtrasMixin, and CategoryMixin on the same Site."""

    def guide_path(self, guide: dict) -> str:
        return f"/blog/{guide['slug']}/"

    def _members(self, city, spec_id: str) -> list[dict]:
        self.prepare_directory()
        return [studio for studio in city.studios if spec_id in self.info[studio["place_id"]]["specs"]]

    def _feature_html(self, studio: dict, city) -> str:
        info = self.info[studio["place_id"]]
        rating = float(studio["rating"])
        reviews = int(studio["review_count"])
        hours = si.hours_summary(info["week"]) if info["week"] else ""
        labels = [si.SPEC_BY_ID[key][1] for key in list(info["specs"])[:6]]
        facts = []
        if labels:
            facts.append(f"<dt>Listing evidence</dt><dd>{esc(', '.join(labels))}</dd>")
        if hours:
            facts.append(f"<dt>Hours</dt><dd>{esc(hours)}</dd>")
        area = studio.get("neighborhood")
        if area and area.lower() != city.name.lower():
            facts.append(f"<dt>Area</dt><dd>{esc(area)}</dd>")
        if studio.get("postal_code"):
            facts.append(f"<dt>ZIP</dt><dd>{esc(studio['postal_code'])}</dd>")
        booking = http_url(studio.get("booking_link"))
        actions = [f'<a class="btn btn-orange" href="{esc(studio["url_path"])}">View listing</a>']
        if booking:
            actions.append(
                f'<a class="btn" href="{esc(booking)}" rel="nofollow noopener noreferrer" target="_blank">Book on their site</a>'
            )
        flags = copy.hours_flags(info["week"])
        note = []
        if flags["weekend"]:
            note.append("lists a weekend day")
        if flags["evening"]:
            note.append("lists a weekday close at 6 PM or later")
        note_html = f'<p class="muted">Hours: {esc(", ".join(note))}.</p>' if note else ""
        return f"""<article class="blog-item blog-item-text">
  <div class="blog-item-body">
    <h3><a href="{esc(studio["url_path"])}">{esc(studio["name"])}</a></h3>
    <p class="rating"><span class="stars" style="--r:{rating:.2f}" aria-hidden="true"></span> <b>{rating:.1f}</b> <span class="muted">({copy.comma(reviews)} Google reviews · score {self.rank_score(studio):.2f})</span></p>
    {note_html}
    <dl class="facts blog-facts">{"".join(facts)}</dl>
    <div class="blog-item-actions">{"".join(actions)}</div>
  </div>
</article>"""

    def _shortlist_html(self, studios: list[dict], city, limit: int = 8) -> str:
        top = self.ranked(studios)[:limit]
        if not top:
            return "<p>None of these listings have both a Google rating and reviews, so there is no shortlist to sort.</p>"
        return "".join(self._feature_html(studio, city) for studio in top)

    def _guide_links(self, current: str) -> str:
        items = []
        for guide in GUIDE_DEFS:
            if guide["slug"] == current:
                continue
            items.append(f'<li><a href="{self.guide_path(guide)}">{esc(guide["title"])}</a></li>')
        return f'<ul class="plain-list">{"".join(items)}</ul>'

    def _publish(self, guide: dict, body_html: str, faq: list[tuple[str, str]], image: dict, about: str) -> None:
        path = self.guide_path(guide)
        crumbs = [("Home", "/"), ("Blog", "/blog/"), (guide["short"], None)]
        faq_html = "".join(f"<dt>{esc(q)}</dt><dd>{esc(a)}</dd>" for q, a in faq)
        published, updated = guide_published(guide), guide_updated(guide)
        byline = f'Published <time datetime="{published}">{fmt_day(published)}</time>'
        if updated != published:
            byline += f' · Updated <time datetime="{updated}">{fmt_day(updated)}</time>'
        body = f"""<div class="wrap page-head head-split">
  <div class="head-copy">
    {self.crumbs(crumbs)}
    <p class="eyebrow"><a href="/blog/">Blog</a></p>
    <h1>{esc(guide["title"])}</h1>
    <hr class="rule">
    <p class="muted">{byline} · Written from the public listings in this directory</p>
  </div>
  <figure class="featured"><img src="{esc(image["src"])}" alt="{esc(image["alt"])}" width="{image["width"]}" height="{image["height"]}" fetchpriority="high" decoding="async"></figure>
</div>
<div class="wrap blog-post">
  {body_html}
  <section class="section-block" id="faq">
    <h2>Questions people ask</h2>
    <dl class="faq">{faq_html}</dl>
  </section>
  <section class="section-block" id="more">
    <h2>Keep going</h2>
    <h3>Other guides</h3>
    {self._guide_links(guide["slug"])}
    <p><a href="/blog/">All guides</a> · <a href="/categories/">Browse by category</a> · <a href="/cities/">All cities</a></p>
  </section>
  {self.cta()}
</div>"""
        article = {
            "@context": "https://schema.org", "@type": "Article",
            "headline": guide["title"], "description": guide["description"],
            "image": [image["abs"]], "datePublished": published, "dateModified": updated,
            "author": {"@type": "Organization", "name": "PhotoStudiosTexas.com", "url": self.abs_url("/")},
            "publisher": {"@type": "Organization", "@id": self.abs_url("/") + "#organization", "name": "PhotoStudiosTexas.com",
                          "logo": {"@type": "ImageObject", "url": self.abs_url("/icon-512.png")}},
            "mainEntityOfPage": self.abs_url(path),
            "about": about,
        }
        self.write_page(path, self.layout(
            guide["title"], guide["description"], path, body, "blog",
            [self.breadcrumb_schema(crumbs, path), article, copy.faq_schema(faq)],
            image=image, directory=True))
        self.content_stats["guides"] += 1
        self.page_lastmod[path] = updated

    def _category_href(self, spec_id: str) -> str:
        return f"/categories/{cat.CAT_BY_ID[spec_id][1]}/"

    # ----------------------------------------------------------- individual guides
    def _guide_houston_headshots(self, guide: dict) -> None:
        city = self.city_by_slug["houston"]
        members = self._members(city, "headshots")
        profile = self.group_profile(city, members, "headshots")
        path = f"{city.path}headshots/"
        weekend_share = _pct(profile["weekend"], profile["with_hours"])
        body = f"""
  <div class="blog-intro">
    <p>A Houston headshot search turns up a large, spread-out list, not a single downtown block of studios. {copy.comma(profile["count"])} of the {copy.comma(profile["city_count"])} Houston studios in this directory have evidence they offer headshots: the word shows up in the business name, the Google categories, or the studio's own website. The other studios may still take a portrait, but they are not presented here as headshot studios.</p>
    <p>Use this page to decide what kind of session you need, then use the <a href="{path}">Houston headshots comparison</a> to sort ratings, hours, and booking links. The shortlist further down is the eight operational studios in that set with the strongest review-weighted scores. Nobody paid to be on it.</p>
  </div>
  <section class="section-block" id="which-kind">
    <h2>Decide which kind of headshot you need</h2>
    <p>LinkedIn, law-firm, and hospital staff photos are a different job from a creative portrait. For a corporate headshot, ask for a neutral background and a file you can crop square. For an actor or personal-brand photo, ask whether the studio shoots more than one look. The listing evidence on each studio page is a clue, not a menu: "headshots" on this site means we found the service mentioned, not that every package includes hair, makeup, or retouching.</p>
    <p>A self photo studio, where you fire the shutter yourself, is a poor default for a company headshot. It can be fine for a casual portrait if you already know how you want to stand. The difference is covered in <a href="/blog/self-photo-studio-vs-traditional-photo-studio/">self photo studio vs traditional photo studio</a>. Houston's self photo studios are labeled only when the studio's own text says so.</p>
  </section>
  <section class="section-block" id="how-to-read">
    <h2>How to read the Houston numbers</h2>
    <p>{_review_sentence(profile)} A 5.0 from a handful of reviews can sort below a 4.8 with a long record, because the score we use pulls small samples toward the Texas average. The formula is written out on every <a href="/blog/best-photo-studios-in-houston-tx/">ranked Houston studio guide</a>.</p>
    <p>{_hours_sentence(profile)} {weekend_share} The comparison table on the <a href="{path}">headshots page</a> shows the schedule we have for each studio. Treat it as a lead, then confirm, because Google hours go stale.</p>
    <p>{_booking_sentence(profile)} Where the table says "Book", that link is the scheduling URL from the studio's Google listing. Where it says nothing, use the request form on the studio page. We do not publish phone numbers or email addresses.</p>
    {_geo_paragraph(profile, "Houston headshot studios")}
    {_price_paragraph(profile)}
  </section>
  <section class="section-block" id="prepare">
    <h2>What to prepare</h2>
    <p>Bring two solid-color tops. Tiny patterns and bright white shirts both fight the face in a tight crop. Wear your hair the way you wear it to work, and keep everyday glasses on unless you also want a version without them. If you have a logo or a name badge you must not wear, leave it at home and mention any dress code in the booking note.</p>
    <p>Before you pay, ask three things the directory cannot answer: whether retouching of blemishes and flyaways is included, how many final images you receive, and whether the background is paper, a set, or a plain wall. Also ask how long the appointment is. A team of ten people needs a different slot than one person.</p>
    <p>Arrive with the collar straight and a tissue for shine. Look at the camera, not at yourself in a monitor, unless the photographer asks for a specific angle. If the studio is a rental you operate yourself, none of that direction is included, which is another reason to read the listing before you book a work photo.</p>
  </section>
  <section class="section-block" id="shortlist">
    <h2>Houston headshot shortlist</h2>
    <p>These are the operational Houston studios with headshot evidence and the highest review-weighted scores. A studio you already like may sit lower because it has fewer reviews. The full set, including studios with no reviews, is on the <a href="{path}">Houston headshots page</a>.</p>
    {self._shortlist_html(members, city)}
  </section>
  <p>Statewide context, including studios outside Houston: <a href="{self._category_href("headshots")}">headshot studios in Texas</a>. For the wider city, see <a href="{city.path}">all Houston photo studios</a>.</p>
"""
        faq = _data_faq(profile, "headshots in Houston", path) + [
            (
                "What should I wear for Houston headshots?",
                "A solid-color top in a color you actually wear to work, with your usual hair and everyday glasses. Bring a second option. Avoid tiny patterns if the photo will be cropped tight for LinkedIn.",
            ),
            (
                "Can I get Houston headshots at a self photo studio?",
                "Only if you are comfortable posing and firing the shutter yourself. For a company or LinkedIn photo, book a photographer-led session. Self photo studios in this directory are labeled only when the studio says it offers that format.",
            ),
            (
                "How far ahead should I book?",
                "This directory does not track appointment availability. Studios that publish a booking link can show open times on their own scheduler. The others need a request through the form on their page.",
            ),
        ]
        image = self.city_image(city)
        image = {**image, "alt": "Houston, Texas photo studio directory"}
        self._publish(guide, body, faq, image, "Headshot studios in Houston, Texas")

    def _guide_dallas_headshots(self, guide: dict) -> None:
        city = self.city_by_slug["dallas"]
        members = self._members(city, "headshots")
        profile = self.group_profile(city, members, "headshots")
        path = f"{city.path}headshots/"
        body = f"""
  <div class="blog-intro">
    <p>Dallas headshot listings are easy to misread if you sort by stars alone. A new studio with eight perfect reviews and a long-running studio with a 4.7 from several hundred reviews are not the same kind of evidence. This guide uses the review counts, hours, and booking links we actually have for the {copy.comma(profile["count"])} Dallas studios with headshot evidence, out of {copy.comma(profile["city_count"])} Dallas studios in the directory.</p>
    <p>Start with the <a href="{path}">Dallas headshots page</a> when you want the full comparison table. The shortlist below is only the strongest review-weighted slice of that table.</p>
  </div>
  <section class="section-block" id="stars">
    <h2>Read the rating and the review count together</h2>
    <p>{_review_sentence(profile)} Our city guides blend the two with a published formula so a tiny 5.0 does not automatically outrank a deeper record. You can see every Dallas studio, not just headshots, in <a href="/blog/best-photo-studios-in-dallas-tx/">the ranked Dallas guide</a>.</p>
    <p>On a studio page, open the rating breakdown when it is present. A 4.6 that is almost all 5s and 4s is a different pattern from a 4.6 with a pile of 1s. We do not copy individual review text. Use the Google profile linked from the facts on the studio page if you want the words people wrote.</p>
  </section>
  <section class="section-block" id="where">
    <h2>Where the Dallas listings actually are</h2>
    {_geo_paragraph(profile, "These Dallas headshot listings")}
    <p>Dallas is not one neighborhood, and a studio in the directory is filed under the city on its Google listing. If you work in Uptown, downtown, or farther out, filter by the ZIP and neighborhood on the studio page instead of assuming the city name means a short drive. Fort Worth studios are a separate list: <a href="/blog/fort-worth-headshot-studios/">Fort Worth headshot studios</a>.</p>
  </section>
  <section class="section-block" id="corporate">
    <h2>Corporate, team, and personal headshots</h2>
    <p>For a company roster, ask whether the studio can shoot several people in one visit and keep the crop and background consistent. For one LinkedIn photo, a single slot is enough. Ask what file you get back: a retouched square, a wider frame you can crop, or both. We do not have a standard turnaround time in the data, so ask for that too.</p>
    <p>{_hours_sentence(profile)} If you can only come after work, the weekday-evening count is the relevant one, not the star rating. {_booking_sentence(profile)}</p>
    {_price_paragraph(profile)}
  </section>
  <section class="section-block" id="prepare">
    <h2>A short preparation list</h2>
    <ul class="plain-list">
      <li>Match the photo to the job. A real-estate or creative portrait is not automatically a corporate headshot, even if the studio lists both.</li>
      <li>Bring a second shirt. Steam the first one. Solid colors are easier to crop.</li>
      <li>Wear the glasses, jewelry, and facial hair you wear on a normal workday.</li>
      <li>Tell the studio about a deadline, such as a speaking page or a staff directory going live.</li>
      <li>If you want a self-serve room instead, read <a href="/blog/self-photo-studio-vs-traditional-photo-studio/">self photo studio vs a traditional studio</a> first. The skill of posing will be yours.</li>
    </ul>
  </section>
  <section class="section-block" id="shortlist">
    <h2>Dallas headshot shortlist</h2>
    <p>Operational studios with headshot evidence, sorted by review-weighted score. Studios with no Google reviews are omitted here and still listed on the <a href="{path}">full Dallas headshots page</a>.</p>
    {self._shortlist_html(members, city)}
  </section>
  <p>More Dallas studios, including ones that do not mention headshots: <a href="{city.path}">photo studios in Dallas</a>. Statewide: <a href="{self._category_href("headshots")}">Texas headshot studios</a>.</p>
"""
        faq = _data_faq(profile, "headshots in Dallas", path) + [
            (
                "How do I choose between a 5.0 and a 4.8 in Dallas?",
                "Look at the number of reviews behind the stars. Our review-weighted score pulls studios with very few reviews toward the Texas average so a new 5.0 does not automatically rank first. Then check hours and whether you can actually get to the studio.",
            ),
            (
                "Are Dallas and Fort Worth headshot studios the same list?",
                "No. Each studio stays in the city on its Google listing. Use the Dallas headshots page and the Fort Worth headshot guide separately, then compare drive time yourself.",
            ),
            (
                "What should a corporate headshot include?",
                "Ask for a consistent background, a crop that works as a square, and clarity on retouching and how many finals you receive. Those terms are not published consistently in this directory.",
            ),
        ]
        image = {**self.city_image(city), "alt": "Dallas, Texas photo studio directory"}
        self._publish(guide, body, faq, image, "Headshot studios in Dallas, Texas")

    def _guide_san_antonio_headshots(self, guide: dict) -> None:
        city = self.city_by_slug["san-antonio"]
        members = self._members(city, "headshots")
        profile = self.group_profile(city, members, "headshots")
        path = f"{city.path}headshots/"
        reviewed = profile["rated_count"]
        body = f"""
  <div class="blog-intro">
    <p>San Antonio's headshot list is short enough to read all the way through. {copy.comma(profile["count"])} studios, out of {copy.comma(profile["city_count"])} in the city, have evidence they offer headshots. That is a different problem from Houston, where the useful move is filtering a huge list. Here, the useful move is noticing which of a smaller group actually have reviews, posted hours, and a way to book.</p>
    <p>{reviewed} of those {copy.comma(profile["count"])} have a Google rating and at least one review. The rest may be fine studios with a thin public record. Do not treat a missing rating as a bad rating, and do not treat a brand-new 5.0 as a settled reputation.</p>
  </div>
  <section class="section-block" id="read-one">
    <h2>How to read one San Antonio listing</h2>
    <p>Open the studio page and check four things, in this order. First, the review count next to the stars. Second, the hours table, including whether Saturday or Sunday has any open span. Third, the specialties line, which is inferred from the listing and the website and should mention headshots if the studio is on this list. Fourth, the "from the studio's website" quote when we were able to keep one. That quote is the studio's wording, trimmed, with phone numbers and links removed.</p>
    <p>{_hours_sentence(profile)} {_booking_sentence(profile)}</p>
    {_geo_paragraph(profile, "The San Antonio headshot listings")}
    {_price_paragraph(profile)}
    <p>{_review_sentence(profile)} The same weighting is explained on <a href="/blog/best-photo-studios-in-san-antonio-tx/">the ranked San Antonio guide</a>, which covers every specialty, not only headshots.</p>
  </section>
  <section class="section-block" id="expect">
    <h2>What to expect from the session</h2>
    <p>Plan on being directed. A headshot photographer will usually set a light, suggest a chin position, and shoot several frames of a few expressions: a closed-mouth smile, a slight smile, and a more serious frame if you need one for a formal bio. You should be able to see a few frames during the session so you can fix a collar or a hair gap.</p>
    <p>Ask what happens after you leave. Some studios send a gallery and retouch the images you pick. Some include a set number of finished files. Some rent you the room and hand you the camera files. The directory's headshot label does not tell you which of those you are buying. The website quote on the studio page sometimes does. If it does not, ask before you book.</p>
    <p>Clothing advice is ordinary and not specific to San Antonio: solid colors, a neckline you like in a tight crop, and the hair and glasses you use in daily life. Bring a backup top in the car.</p>
  </section>
  <section class="section-block" id="shortlist">
    <h2>San Antonio headshot shortlist</h2>
    <p>Highest review-weighted scores among operational studios with headshot evidence. Compare them with the rest on the <a href="{path}">San Antonio headshots page</a>.</p>
    {self._shortlist_html(members, city)}
  </section>
  <p><a href="{city.path}">All San Antonio photo studios</a> · <a href="{self._category_href("headshots")}">Headshot studios across Texas</a> · <a href="/blog/how-to-choose-a-photo-studio-near-you/">How to choose a photo studio</a></p>
"""
        faq = _data_faq(profile, "headshots in San Antonio", path) + [
            (
                "Is the San Antonio headshot list smaller than Houston or Dallas?",
                f"Yes. This directory shows {copy.comma(profile['count'])} San Antonio studios with headshot evidence. Houston and Dallas have larger lists, which you can open from their own guides. A shorter list is easier to compare one by one.",
            ),
            (
                "What if the studio I want has no reviews?",
                "Use the website quote, the hours, and the booking link, and ask to see recent headshot examples directly. Absence of Google reviews is not a score. It does mean you have less public evidence.",
            ),
            (
                "How long does a headshot appointment take?",
                "The listings do not state a standard length. Ask when you book. A single person is a different appointment from a team.",
            ),
        ]
        image = {**self.city_image(city), "alt": "San Antonio, Texas photo studio directory"}
        self._publish(guide, body, faq, image, "Headshot studios in San Antonio, Texas")

    def _guide_fort_worth_headshots(self, guide: dict) -> None:
        city = self.city_by_slug["fort-worth"]
        members = self._members(city, "headshots")
        profile = self.group_profile(city, members, "headshots")
        dallas = self.group_profile(self.city_by_slug["dallas"], self._members(self.city_by_slug["dallas"], "headshots"), "headshots")
        path = f"{city.path}headshots/"
        body = f"""
  <div class="blog-intro">
    <p>Fort Worth is not a footnote on the Dallas list. The directory keeps each studio in the city named on its Google listing, and {copy.comma(profile["count"])} Fort Worth studios have headshot evidence, compared with {copy.comma(dallas["count"])} in Dallas. If you live or work on the west side of the metro, start here and only cross over if none of the local options fit your hours or the style you want.</p>
    <p>This guide is a checklist, then the local numbers, then a shortlist. The full table is the <a href="{path}">Fort Worth headshots page</a>.</p>
  </div>
  <section class="section-block" id="checklist">
    <h2>Checklist before you book in Fort Worth</h2>
    <ol class="plain-list">
      <li>Confirm the studio is in Fort Worth, not just "DFW", if drive time matters. City names on this site follow the listing.</li>
      <li>Read the review count, not only the star number. {_review_sentence(profile)}</li>
      <li>Match the hours to your week. {_hours_sentence(profile)}</li>
      <li>Prefer a listing with a booking link if you want to see times without waiting on email. {_booking_sentence(profile)}</li>
      <li>Ask what the session includes. Headshot evidence means the studio mentions headshots. It does not mean makeup, wardrobe, or a set number of retouched files.</li>
      <li>If you want a room you operate yourself, check the self photo label and read <a href="/blog/self-photo-studio-vs-traditional-photo-studio/">self photo vs traditional studio</a>. Do not assume a rental studio will direct you.</li>
    </ol>
  </section>
  <section class="section-block" id="local">
    <h2>What the Fort Worth listings show</h2>
    {_geo_paragraph(profile, "Fort Worth headshot listings")}
    {_price_paragraph(profile)}
    <p>Dallas is the larger headshot market and has its own guide: <a href="/blog/dallas-headshot-studios/">Dallas headshot studios</a>. Use it when Fort Worth's hours or locations do not work, not as a default. The ranked list of Fort Worth studios in every specialty is <a href="/blog/best-photo-studios-in-fort-worth-tx/">the Fort Worth city guide</a>.</p>
  </section>
  <section class="section-block" id="prepare">
    <h2>What to bring</h2>
    <p>Bring the version of yourself that the photo is for. A campaign headshot, a LinkedIn crop, and a creative portrait can all be "headshots" in a listing, and they do not want the same shirt. Solid colors, a pressed collar or a neckline you like, and your everyday glasses are the safe start. Mention a hard deadline in the booking note so the studio can tell you whether the turnaround fits. We do not have turnaround times in the listing data.</p>
  </section>
  <section class="section-block" id="shortlist">
    <h2>Fort Worth headshot shortlist</h2>
    <p>Operational studios with headshot evidence and the highest review-weighted scores. Everyone else with evidence is on the <a href="{path}">Fort Worth headshots page</a>, including listings that do not have reviews yet.</p>
    {self._shortlist_html(members, city)}
  </section>
  <p><a href="{city.path}">All Fort Worth photo studios</a> · <a href="{self._category_href("headshots")}">Texas headshot studios</a></p>
"""
        faq = _data_faq(profile, "headshots in Fort Worth", path) + [
            (
                "Should I look at Dallas instead of Fort Worth?",
                f"Start with Fort Worth if that is where you want to shoot. This directory lists {copy.comma(profile['count'])} Fort Worth studios with headshot evidence and {copy.comma(dallas['count'])} in Dallas. They are separate pages. Pick on hours, location, and reviews, not on which city is bigger.",
            ),
            (
                "How do I tell a photographer-led headshot from a room rental?",
                "Read the specialties and the website quote. Studio rental and self photo are labeled only with evidence. If the page does not say someone will direct the session, ask before you book a work photo.",
            ),
            (
                "Do you rank Fort Worth headshot studios by payment?",
                "No. The shortlist uses the public review-weighted score. Studios do not pay for a place on it.",
            ),
        ]
        image = {**self.city_image(city), "alt": "Fort Worth, Texas photo studio directory"}
        self._publish(guide, body, faq, image, "Headshot studios in Fort Worth, Texas")

    def _guide_austin_headshots(self, guide: dict) -> None:
        city = self.city_by_slug["austin"]
        members = self._members(city, "headshots")
        profile = self.group_profile(city, members, "headshots")
        path = f"{city.path}headshots/"
        member_ids = {studio["place_id"] for studio in members}
        rental_ids = {studio["place_id"] for studio in city.studios if "rental" in self.info[studio["place_id"]]["specs"]}
        both = len(member_ids & rental_ids)
        spec_pages = self.spec_pages.get(city.slug) or {}
        rental_link = (
            f'<a href="{city.path}{si.SPEC_BY_ID["rental"][2]}/">Austin studio rental listings</a>'
            if "rental" in spec_pages else "the studio rental listings"
        )
        overlap = (
            f"{copy.comma(both)} of the Austin headshot listings also show evidence of studio rental, so read those pages closely before you book a work photo."
            if both else "None of the Austin headshot listings also show studio rental evidence, which makes the two lists easier to keep apart."
        )
        body = f"""
  <div class="blog-intro">
    <p>{copy.comma(profile["count"])} of the {copy.comma(profile["city_count"])} Austin studios in this directory have evidence they offer headshots: the word appears in the business name, the Google categories, or the studio's own website. A studio left off this list may still take portraits. We just did not find headshots named in its public listing.</p>
    <p>This guide covers how to tell a directed headshot session from a room you rent, how to read the Austin numbers, and what to bring. The full comparison table is the <a href="{path}">Austin headshots page</a>. The shortlist at the end is the eight operational studios with the strongest review-weighted scores. No studio paid for a place on it.</p>
  </div>
  <section class="section-block" id="session-or-rental">
    <h2>A headshot session or a studio rental</h2>
    <p>Austin has a lot of studios that rent space to photographers and video crews. A rental can be the right call if you are bringing your own photographer. It is the wrong call if you expected someone to set the light and pose you. {overlap} The rental side is listed separately on {rental_link}.</p>
    <p>If you want to shoot yourself with a remote, that is a third product. It is covered in <a href="/blog/self-photo-studio-vs-traditional-photo-studio/">self photo studio vs traditional photo studio</a>. For a LinkedIn, company, or speaker photo, a photographer-led session is the usual choice.</p>
  </section>
  <section class="section-block" id="numbers">
    <h2>How to read the Austin numbers</h2>
    <p>{_review_sentence(profile)} A perfect score from a handful of reviews can sort below a 4.8 with hundreds, because the score pulls small samples toward the Texas average. The same formula ranks every Austin studio in <a href="/blog/best-photo-studios-in-austin-tx/">the Austin city guide</a>.</p>
    <p>{_hours_sentence(profile)} {_booking_sentence(profile)}</p>
    {_geo_paragraph(profile, "The Austin headshot listings")}
    {_price_paragraph(profile)}
  </section>
  <section class="section-block" id="ask">
    <h2>Questions to ask before you pay</h2>
    <ul class="plain-list">
      <li>How many retouched images are included, and what does an extra one cost?</li>
      <li>Is the background a paper sweep, a painted wall, or a set, and can you choose the color?</li>
      <li>How long is the appointment, and how many outfit changes fit in it?</li>
      <li>When will you see the gallery, and when will the finished files arrive?</li>
      <li>For a team, can the studio keep the crop, light, and background the same across everyone?</li>
    </ul>
    <p>None of these answers are fields in the listing data, so the studio pages do not guess them.</p>
  </section>
  <section class="section-block" id="prepare">
    <h2>What to bring</h2>
    <p>Bring two solid-color tops and wear your hair and glasses the way you do on a normal workday. Small patterns and bright white fabric are harder to crop tightly. If the photo is for a deadline, such as a conference speaker page or a new staff directory, put the date in the booking note so the studio can tell you whether its turnaround works.</p>
  </section>
  <section class="section-block" id="shortlist">
    <h2>Austin headshot shortlist</h2>
    <p>Operational studios with headshot evidence, sorted by review-weighted score. Studios with no Google reviews are left out here and still appear on the <a href="{path}">Austin headshots page</a>.</p>
    {self._shortlist_html(members, city)}
  </section>
  <p><a href="{city.path}">All Austin photo studios</a> · <a href="{self._category_href("headshots")}">Headshot studios across Texas</a> · <a href="/blog/how-to-choose-a-photo-studio-near-you/">How to choose a photo studio</a></p>
"""
        faq = _data_faq(profile, "headshots in Austin", path) + [
            (
                "Is a studio rental the same as a headshot session?",
                "No. A rental gives you the room and sometimes the lights. A headshot session includes a photographer who sets the light and directs you. Some Austin studios offer both, so check the listing and ask which one you are booking.",
            ),
            (
                "What should I wear for Austin headshots?",
                "Solid colors you would wear to work, with your usual hair and glasses, plus a second top. Avoid tiny patterns if the photo will be cropped tight.",
            ),
            (
                "Do you rank Austin headshot studios by payment?",
                "No. The shortlist uses a published review-weighted score. Studios do not pay to be listed or ranked.",
            ),
        ]
        image = {**self.city_image(city), "alt": "Austin, Texas photo studio directory"}
        self._publish(guide, body, faq, image, "Headshot studios in Austin, Texas")

    def _guide_houston_boudoir(self, guide: dict) -> None:
        city = self.city_by_slug["houston"]
        members = self._members(city, "boudoir")
        profile = self.group_profile(city, members, "boudoir")
        path = f"{city.path}boudoir/"
        body = f"""
  <div class="blog-intro">
    <p>Houston boudoir studios in this directory are a defined set, not every photographer who might say yes if you asked. {copy.comma(profile["count"])} of {copy.comma(profile["city_count"])} Houston studios have evidence for boudoir in the business name, the Google categories, or the studio's website. If a studio is missing, we did not find that evidence. That is a filter, not a review of their work.</p>
    <p>The practical question is whether you trust the studio with a private session. Ratings and hours help you build a short list. They do not tell you who will be in the room or how the photos are stored. Those are questions to ask the studio.</p>
  </div>
  <section class="section-block" id="ask">
    <h2>What to ask before you book</h2>
    <p>Ask who else will be present. Some sessions are the photographer only. Some include a makeup artist or an assistant. Ask whether a friend can come, and whether that person can stay for the whole session or only the prep. Ask what wardrobe, if any, is at the studio, and what you are expected to bring.</p>
    <p>Then ask about the photos themselves. How are proofs delivered, who can open the gallery, how long the gallery stays online, and whether you can decline images rather than buying a preset bundle. Ask what retouching is included. None of those policies are fields in our listing data, so the studio page will not pretend to know them.</p>
    <p>If you want a session where you take the photos alone, that is a different product. Read <a href="/blog/self-photo-studio-vs-traditional-photo-studio/">self photo studio vs traditional photo studio</a> and confirm the room is private. A self photo label is not the same thing as a boudoir session with a photographer.</p>
  </section>
  <section class="section-block" id="numbers">
    <h2>What the Houston listings show</h2>
    <p>{_review_sentence(profile)} With a smaller set than Houston headshots, one busy studio can hold a large share of the reviews. Read the count next to any star rating before you treat the order as a quality ranking. The score is explained on <a href="/blog/best-photo-studios-in-houston-tx/">the ranked Houston guide</a>.</p>
    <p>{_hours_sentence(profile)} {_booking_sentence(profile)}</p>
    {_geo_paragraph(profile, "These boudoir listings")}
    {_price_paragraph(profile)}
    <p>The comparison table, with every studio that has evidence, is on the <a href="{path}">Houston boudoir page</a>. Statewide listings are on <a href="{self._category_href("boudoir")}">boudoir studios in Texas</a>.</p>
  </section>
  <section class="section-block" id="day-of">
    <h2>What to plan for the day</h2>
    <p>Schedule more time than the shooting itself. Hair, makeup, and outfit changes are the long part when a studio offers them, and you should confirm that they do. Eat before you arrive. Bring any specific pieces you want to wear, plus a robe or an easy layer for breaks. Tell the studio about mobility limits, tattoos you want featured or left out of frame, and any poses you do not want to do.</p>
    <p>You can stop a pose. A competent session expects that. If a studio's listing is marked temporarily closed, do not rely on the old hours. The page will say so when Google does.</p>
  </section>
  <section class="section-block" id="shortlist">
    <h2>Houston boudoir shortlist</h2>
    <p>Operational studios with boudoir evidence and the highest review-weighted scores. This is a sorting aid. Read each listing, then ask the questions above.</p>
    {self._shortlist_html(members, city, limit=8)}
  </section>
  <p><a href="{city.path}">All Houston photo studios</a> · <a href="/blog/houston-headshot-studios/">Houston headshot guide</a> · <a href="/blog/how-to-choose-a-photo-studio-near-you/">How to choose a photo studio</a></p>
"""
        faq = _data_faq(profile, "boudoir studios in Houston", path) + [
            (
                "How do I choose a Houston boudoir studio?",
                "Start with studios whose own name or website mentions boudoir, then compare review counts, hours, and whether you can book online. Before you pay, ask who is in the room, whether a guest can attend, what wardrobe is provided, and how the gallery is shared.",
            ),
            (
                "Are boudoir prices listed?",
                "Only for studios that state a rate on their own website. Most Houston listings do not, and this guide does not invent a typical price.",
            ),
            (
                "Can I bring someone with me?",
                "Ask the studio. Policies are not part of the Google listing data we publish. Some sessions are private by design.",
            ),
        ]
        image = {**self.city_image(city), "alt": "Houston, Texas photo studio directory"}
        self._publish(guide, body, faq, image, "Boudoir studios in Houston, Texas")

    def _guide_self_vs_traditional(self, guide: dict) -> None:
        self.prepare_directory()
        studios = [studio for studio in self.studios if "self-photo" in self.info[studio["place_id"]]["specs"]]
        studios.sort(key=lambda studio: (studio["city"].lower(), -(studio.get("review_count") or 0), studio["name"].lower()))
        by_city: dict[str, list[dict]] = {}
        for studio in studios:
            by_city.setdefault(studio["city"], []).append(studio)
        city_blocks = []
        for city_name, group in by_city.items():
            slug = group[0]["city_slug"]
            city = self.city_by_slug[slug]
            page = ""
            if "self-photo" in (self.spec_pages.get(slug) or {}):
                page = f' · <a href="{city.path}self-photo-studios/">Self photo studios in {esc(city_name)}</a>'
            items = []
            for studio in group:
                rating = ""
                if studio.get("rating") is not None and studio.get("review_count"):
                    rating = f' <span class="muted">{float(studio["rating"]):.1f} from {copy.comma(int(studio["review_count"]))} reviews</span>'
                closed = " (temporarily closed)" if studio.get("business_status") == "CLOSED_TEMPORARILY" else ""
                items.append(
                    f'<li><a href="{esc(studio["url_path"])}">{esc(studio["name"])}</a>{rating}{closed}</li>'
                )
            city_blocks.append(
                f"<h3>{esc(city_name)}</h3><ul class=\"plain-list\">{''.join(items)}</ul><p><a href=\"{city.path}\">All {esc(city_name)} studios</a>{page}</p>"
            )
        rated = [studio for studio in studios if studio.get("rating") is not None and studio.get("review_count")]
        review_total = sum(int(studio["review_count"]) for studio in rated)
        body = f"""
  <div class="blog-intro">
    <p>People searching "self photo studio" and "photo studio near me" are often picturing two different businesses. A self photo studio is a set where you take the pictures. A traditional photo studio session is one where a photographer directs and shoots. Both exist in Texas. They are not interchangeable, and this directory does not treat a rented room for working photographers as a self photo studio.</p>
    <p>We mark a studio as self photo only with explicit evidence: the business name, the Google categories, or the studio's own website says self photo, self portrait, selfie studio, self-serve, or a remote shutter. A school picture day does not count. A photographer who mentions the word selfie once does not count. The full evidence rules are on <a href="/categories/self-photo-studios/">self photo studios in Texas</a>.</p>
  </div>
  <section class="section-block" id="compare">
    <h2>What actually changes</h2>
    <div class="table-wrap"><table class="rank-table compare-table">
      <thead><tr><th scope="col"></th><th scope="col">Self photo studio</th><th scope="col">Traditional session</th></tr></thead>
      <tbody>
        <tr><th scope="row">Who takes the photo</th><td>You do, with a remote, a timer, or a mirror camera.</td><td>A photographer shoots and usually directs posing.</td></tr>
        <tr><th scope="row">What you control</th><td>Expressions, timing, and which frames you keep, within the set that is installed.</td><td>You approve a direction. The photographer handles light and angles.</td></tr>
        <tr><th scope="row">A good fit when</th><td>You want a fast portrait, content for yourself, or a session with friends and you are comfortable in front of a camera alone.</td><td>You want headshots for work, a family group that needs direction, boudoir with a photographer, or anything you do not want to light yourself.</td></tr>
        <tr><th scope="row">What to confirm</th><td>Whether anyone is on site, which backdrops are actually in the room, how long the slot is, and how you get the files.</td><td>How many finals, whether retouching is included, and how long the appointment is.</td></tr>
      </tbody>
    </table></div>
    <p>Price is not in that table on purpose. Most studios in this directory never state a rate on the pages we reviewed. When one does, it is quoted on that studio's city page and attributed to the studio. Do not assume a self photo room is cheaper. Ask.</p>
  </section>
  <section class="section-block" id="mixups">
    <h2>Three mixups that waste a booking</h2>
    <p><strong>Studio rental is not a self portrait session.</strong> A rental is often a room a photographer books for their own clients. You may get a key and a strobe, and no one to pose you. If you needed a headshot photographer, a rental will not become one when you arrive.</p>
    <p><strong>A photographer who "also does selfies" is not a self photo studio.</strong> We require the studio to describe a self-serve setup. The category page explains the exclusions.</p>
    <p><strong>Headshots and self photo solve different problems.</strong> If the photo is for a job, a law firm site, or a medical profile, book someone who will direct you. The city guides for <a href="/blog/houston-headshot-studios/">Houston</a>, <a href="/blog/dallas-headshot-studios/">Dallas</a>, <a href="/blog/san-antonio-headshot-studios/">San Antonio</a>, and <a href="/blog/fort-worth-headshot-studios/">Fort Worth</a> headshots are the photographer-led lists.</p>
  </section>
  <section class="section-block" id="expect-self">
    <h2>What to expect in a self photo room</h2>
    <p>Plan on a timed slot. The lights and a backdrop are usually already set, which is the point. You still have to find your angle. Take more frames than you think you need, including a few without a smile. If an attendant is part of the booking, ask what they will and will not do. Some will start the camera and leave. Some will adjust a light. The listing rarely says which.</p>
    <p>Wear one main outfit and bring one alternate if the rules allow a change. Solid colors still photograph more cleanly than small patterns. Look at the lens, not at the screen, for at least half the frames, or every image will have the same downward glance.</p>
  </section>
  <section class="section-block" id="listed">
    <h2>Self photo studios listed in Texas</h2>
    <p>There are {copy.comma(len(studios))} studios with self photo evidence in this directory, in {copy.comma(len(by_city))} cities. {copy.comma(len(rated))} of them have Google reviews ({copy.comma(review_total)} reviews combined). Temporarily closed listings are labeled. This is the evidence list, not a ranking, though review counts are shown when Google has them.</p>
    {"".join(city_blocks)}
  </section>
  <p>Choosing any studio, self-serve or not: <a href="/blog/how-to-choose-a-photo-studio-near-you/">how to choose a photo studio near you</a>.</p>
"""
        faq = [
            (
                "What is a self photo studio?",
                "A studio set up for you to take your own photos, typically with a remote shutter, a timer, or a mirror camera, and with lighting and backdrops already in place. This directory includes one only when the studio's name, Google listing, or website says so.",
            ),
            (
                "What is a selfie photo studio?",
                "On this site, selfie studio, self portrait studio, self photo studio, and self-serve studio are the same category when the studio uses those words about its own service. A passing mention of selfies is not enough.",
            ),
            (
                "How is that different from a traditional photo studio?",
                "A traditional session is photographer-led. Someone else poses you and takes the picture. A self photo studio leaves the shutter, and usually the posing, to you. Some businesses offer both and say so.",
            ),
            (
                "Is a self photo studio cheaper?",
                "We do not know. Most studios do not publish a price in the text we reviewed, and this page does not estimate one. Compare the actual offer, including how many images you keep and whether anyone is there to help.",
            ),
            (
                "Where are self photo studios in Texas?",
                f"This directory currently lists {copy.comma(len(studios))} with explicit evidence, across {copy.comma(len(by_city))} cities. The list on this page links to each studio and to the city page.",
            ),
            (
                "Can I use a self photo studio for professional headshots?",
                "You can take a portrait there. For a job, a company roster, or a profile where posing and lighting matter, a photographer-led headshot is the usual choice. Confirm which product you are booking.",
            ),
        ]
        image = self.category_image("self-photo-studios")
        image = {**image, "alt": "Self photo studios in Texas"}
        self._publish(guide, body, faq, image, "Self photo studios and traditional photo studios in Texas")

    def _guide_how_to_choose(self, guide: dict) -> None:
        houston_city = self.city_by_slug["houston"]
        southlake_city = self.city_by_slug["southlake"]
        houston = self.group_profile(houston_city, houston_city.studios, None)
        southlake = self.group_profile(southlake_city, southlake_city.studios, None)
        mean = self._state_mean()
        body = f"""
  <div class="blog-intro">
    <p>"Photography studios near me" and "photo studio near me" are the same task: pick a studio you can get to, that actually does the session you need, on a day you can go. Star ratings are one input. They are a bad first input, because a new 5.0 and a 4.8 from hundreds of reviews are not the same fact.</p>
    <p>This directory lists {copy.comma(len(self.studios))} Texas studios. The homepage can show featured studios near an approximate city from your IP address, or from precise location if you allow it. After that, the city page is the working list. Here is how to use it without getting lost.</p>
  </div>
  <section class="section-block" id="steps">
    <h2>Seven steps that stay honest</h2>
    <h3>1. Name the session before you name the studio</h3>
    <p>Headshots, family, boudoir, a self photo room, and a space you rent for your own clients are different searches. Open <a href="/categories/">categories</a> or the specialty links on a city page. A studio appears in a category only when its name, Google categories, or website mentions that service. "Photographer" alone is not enough, which is why some well-known studios are missing from a specialty page.</p>
    <h3>2. Read the review count with the stars</h3>
    <p>The score behind our city guides is (reviews × rating + 10 × {mean:.2f}) ÷ (reviews + 10). {mean:.2f} is the review-weighted average of every rated studio in the Texas directory. A studio with three reviews stays close to that average. A studio with 300 reviews is mostly its own record. Sort by that, then read the breakdown on the studio page when Google provides one.</p>
    <h3>3. Check hours against your real week</h3>
    <p>A beautiful portfolio does not help if the studio is closed when you are off work. On city pages we count Saturday or Sunday hours, and weekday closes at 6 PM or later, only for studios that publish a schedule. If hours are missing, that is a gap in the listing, not proof the studio is closed. Call is not an option from this site. We do not publish phone numbers. Use the booking link or the request form.</p>
    <h3>4. Use a booking link when it exists</h3>
    <p>The comparison table's Book link is the scheduling URL from the studio's Google listing. It might be the studio's own calendar or a rental marketplace. Read which one you are opening. If the cell is empty, the studio page has a request form. That form is not an instant confirmation.</p>
    <h3>5. Check the neighborhood, especially in big cities</h3>
    <p>Houston listings cover {copy.comma(houston["zip_count"])} ZIP codes. A "Houston studio" can be a long drive from the neighborhood you typed into a map. Studio pages show neighborhood and ZIP when Google has them. Southlake, by contrast, has {copy.comma(southlake["count"])} studios in the directory{f", across {copy.comma(southlake['zip_count'])} ZIP codes" if southlake["zip_count"] else ""}. Small lists are easier to exhaust. Large lists need a location filter you apply yourself.</p>
    <h3>6. Read the studio's own description when we have one</h3>
    <p>Hundreds of studio pages quote a cleaned passage from the studio's website and label it as such. Phone numbers, email addresses, and links are stripped. If the quote is missing, the site did not give us a usable description, or the text was boilerplate, a cookie banner, or a domain listing. Do not treat a missing quote as a judgment.</p>
    <h3>7. Confirm before you go</h3>
    <p>Listings are copied from public sources and go stale. Temporarily closed studios stay in the directory with a label. Hours, prices, and whether a specialty is still offered can change. The page is a way to choose who to contact. It is not a reservation.</p>
  </section>
  <section class="section-block" id="example">
    <h2>The same steps in two real cities</h2>
    <p>Houston has {copy.studio_noun(houston["count"])}. {copy.comma(houston["rated_count"])} have Google reviews, {copy.comma(houston["review_total"])} reviews in total, with a review-weighted average of {houston["weighted_avg"]:.2f}. Of the {copy.comma(houston["with_hours"])} with published hours, {copy.comma(houston["weekend"])} list a weekend day and {copy.comma(houston["evening"])} list a weekday evening close. {copy.comma(houston["booking"])} include an online booking link. The highest review-weighted listing right now is <a href="{esc(houston["top"][0]["url"])}">{esc(houston["top"][0]["name"])}</a> at {float(houston["top"][0]["rating"]):.1f} from {copy.comma(int(houston["top"][0]["reviews"]))} reviews. That is a sort, not a prize. Start at <a href="{houston_city.path}">photo studios in Houston</a> and narrow with the specialty links if you already know the session.</p>
    <p>Southlake has {copy.studio_noun(southlake["count"])}. {"It has " + copy.comma(southlake["rated_count"]) + " reviewed listings and " + copy.comma(southlake["review_total"]) + " Google reviews, with a review-weighted average of " + f"{southlake['weighted_avg']:.2f}." if southlake["review_total"] else "Reviewed listings are thin, so a star rating there is a small sample."} {"Published hours exist for " + copy.comma(southlake["with_hours"]) + " studios, and " + copy.comma(southlake["weekend"]) + " of those list a weekend day." if southlake["with_hours"] else "Published hours are missing for this small set."} You can read every listing on <a href="{southlake_city.path}">the Southlake page</a> in one sitting. Do not compare a Southlake 5.0 from a few reviews with a Houston studio that has hundreds and expect the stars to mean the same thing. The weighting exists for that reason.</p>
  </section>
  <section class="section-block" id="next">
    <h2>Where to go next</h2>
    <ul class="plain-list">
      <li><a href="/blog/houston-headshot-studios/">Houston headshot studios</a></li>
      <li><a href="/blog/dallas-headshot-studios/">Dallas headshot studios</a></li>
      <li><a href="/blog/san-antonio-headshot-studios/">San Antonio headshot studios</a></li>
      <li><a href="/blog/fort-worth-headshot-studios/">Fort Worth headshot studios</a></li>
      <li><a href="/blog/houston-boudoir-studios/">Houston boudoir studios</a></li>
      <li><a href="/blog/self-photo-studio-vs-traditional-photo-studio/">Self photo studio vs traditional photo studio</a></li>
      <li><a href="/blog/">Ranked guides for every larger Texas city</a></li>
    </ul>
  </section>
"""
        faq = [
            (
                "How do I find photography studios near me?",
                "Use the homepage near-you section, which starts from an approximate city, or open your city from the city index. Then filter by the session you need. The directory is Texas only.",
            ),
            (
                "How do I find a photo studio near me for a specific session?",
                "Open the city page and use the specialty links, or start from Categories and filter to your city. A studio is listed for a service only when its name, Google categories, or website mentions it.",
            ),
            (
                "What is a self photo studio vs a regular studio?",
                "A self photo studio is set up for you to take the photos. A traditional studio session is photographer-led. The longer explanation, and the Texas studios with self photo evidence, are on the self photo guide.",
            ),
            (
                "Should I trust a 5-star rating?",
                f"Only together with the review count. The published score blends the studio's rating with the Texas average of {mean:.2f}, weighted by how many reviews it has. A 5.0 from three reviews stays close to average. A 4.8 from 300 reviews does not.",
            ),
            (
                "Why don't you list prices?",
                "Most studios do not publish a session price on the pages we reviewed. When a studio does, the city page quotes that studio's figure and names the studio. We do not fill in the rest with an estimate.",
            ),
            (
                "How do I contact a studio?",
                "Use the booking link when the listing has one, or the request form on the studio page. Phone numbers, email addresses, and website homepages are not published on this site.",
            ),
        ]
        image = {
            "src": "/og-image.png",
            "abs": self.abs_url("/og-image.png"),
            "width": 1200,
            "height": 630,
            "alt": "PhotoStudiosTexas.com directory of Texas photo studios",
        }
        # Guard if a top studio is missing, which would throw before publish.
        if not houston["top"] or not southlake["count"]:
            raise RuntimeError("how-to guide is missing Houston or Southlake data")
        self._publish(guide, body, faq, image, "Choosing a photo studio in Texas")

    def _guide_studio_rental(self, guide: dict) -> None:
        self.prepare_directory()
        rentals = [studio for studio in self.studios if "rental" in self.info[studio["place_id"]]["specs"]]
        by_city = Counter(studio["city_slug"] for studio in rentals)
        city_rows = []
        for slug, count in by_city.most_common():
            if count < 2:
                continue
            city = self.city_by_slug[slug]
            members = [studio for studio in rentals if studio["city_slug"] == slug]
            booking = sum(1 for studio in members if http_url(studio.get("booking_link")))
            page = (
                f'<a href="{city.path}{si.SPEC_BY_ID["rental"][2]}/">{esc(city.name)} rentals</a>'
                if "rental" in (self.spec_pages.get(slug) or {}) else f'<a href="{city.path}">{esc(city.name)}</a>'
            )
            city_rows.append(f"<tr><td>{page}</td><td>{copy.comma(count)}</td><td>{copy.comma(booking)}</td></tr>")
        singles = sum(1 for count in by_city.values() if count == 1)
        video = sum(1 for studio in rentals if "video" in self.info[studio["place_id"]]["specs"])
        natural = sum(1 for studio in rentals if "natural-light" in self.info[studio["place_id"]]["specs"])
        selfp = sum(1 for studio in rentals if "self-photo" in self.info[studio["place_id"]]["specs"])
        booking_all = sum(1 for studio in rentals if http_url(studio.get("booking_link")))
        hourly = []
        for studio in self.studios:
            amount = (self.info[studio["place_id"]].get("prices") or {}).get("hourly")
            if amount:
                hourly.append((amount, studio))
        hourly.sort(key=lambda row: (row[0], row[1]["name"].lower()))
        def hourly_table(rows: list) -> str:
            body_rows = "".join(
                f'<tr><td><a href="{esc(studio["url_path"])}">{esc(studio["name"])}</a></td><td>{esc(studio["city"])}</td><td>${amount:,}/hr</td></tr>'
                for amount, studio in rows
            )
            return (
                '<div class="table-wrap"><table class="rank-table"><thead><tr><th scope="col">Studio</th>'
                f'<th scope="col">City</th><th scope="col">Stated hourly rate</th></tr></thead><tbody>{body_rows}</tbody></table></div>'
            )

        rental_hourly = [row for row in hourly if "rental" in self.info[row[1]["place_id"]]["specs"]]
        other_hourly = [row for row in hourly if "rental" not in self.info[row[1]["place_id"]]["specs"]]
        if rental_hourly:
            low, high = rental_hourly[0][0], rental_hourly[-1][0]
            hourly_intro = (
                f"{copy.comma(len(rental_hourly))} of the {copy.comma(len(rentals))} rental studios state an hourly rate in the website text we reviewed, "
                f"from ${low:,} to ${high:,} an hour. These are the studios' own figures, often a starting rate, and they may have changed. "
                "We do not average them, because a bare room, a styled set, and a room with lights included are different products."
            )
        else:
            hourly_intro = "None of the rental studios state an hourly rate in the website text we reviewed."
        hourly_html = hourly_table(rental_hourly) if rental_hourly else ""
        if other_hourly:
            hourly_html += (
                f"<p>{copy.comma(len(other_hourly))} more studios state an hourly rate but show no rental evidence. "
                "Some of these are a photographer's hourly session rate rather than room time, so read the listing before you compare them.</p>"
                + hourly_table(other_hourly)
            )
        shortlists = []
        for slug in ("houston", "dallas", "austin", "san-antonio"):
            if slug not in self.city_by_slug:
                continue
            city = self.city_by_slug[slug]
            members = [studio for studio in rentals if studio["city_slug"] == slug and studio.get("business_status") == "OPERATIONAL"]
            top = self.ranked(members)[:4]
            if not top:
                continue
            shortlists.append(f"<h3>{esc(city.name)}</h3>" + "".join(self._feature_html(studio, city) for studio in top))
        houston = by_city.get("houston", 0)
        dallas = by_city.get("dallas", 0)
        body = f"""
  <div class="blog-intro">
    <p>{copy.comma(len(rentals))} studios in this Texas directory show evidence that they rent their space: the studio's name, Google listing, or own website mentions studio rental, hourly booking, or renting the room. They are spread across {copy.comma(len(by_city))} cities. Houston has the most with {copy.comma(houston)}, then Dallas with {copy.comma(dallas)}.</p>
    <p>Renting a studio means you book the room, and sometimes the lights and backdrops, for your own shoot. Nobody is hired to photograph you. That suits photographers with their own clients, brands making product or social content, podcasters, and anyone who already has a camera person. This guide covers what a rental includes, the rates studios publish, and what to ask before you pay.</p>
  </div>
  <section class="section-block" id="what-you-get">
    <h2>Rental, session, or self photo studio</h2>
    <p>Three different products show up in a search for "photo studio rental." A <strong>rental</strong> is time in the room. A <strong>session</strong> is a photographer's time, with the studio as the venue. A <strong>self photo studio</strong> is a set where you take the pictures yourself with a remote. {copy.comma(selfp)} of the rental listings here also show self photo evidence, so read the listing before you book. The difference is explained in <a href="/blog/self-photo-studio-vs-traditional-photo-studio/">self photo studio vs traditional photo studio</a>.</p>
    <p>{copy.comma(natural)} rental listings also mention natural light, and {copy.comma(video)} show video production evidence. Those are the closest matches for a "content creation studio," a room set up for video, reels, and podcasts as well as stills.</p>
  </section>
  <section class="section-block" id="where">
    <h2>Where Texas studio rentals are</h2>
    <p>Cities with two or more rental listings. {copy.comma(singles)} more cities have one each, listed on <a href="{self._category_href("rental")}">photo studios for rent in Texas</a>. {copy.comma(booking_all)} of the {copy.comma(len(rentals))} rental listings have an online booking link from Google.</p>
    <div class="table-wrap"><table class="rank-table">
      <thead><tr><th scope="col">City</th><th scope="col">Rental listings</th><th scope="col">With online booking</th></tr></thead>
      <tbody>{"".join(city_rows)}</tbody>
    </table></div>
  </section>
  <section class="section-block" id="rates">
    <h2>Hourly rates Texas rental studios publish</h2>
    <p>{hourly_intro}</p>
    {hourly_html}
    <p>Most rental studios do not publish a rate where we looked, and many show it only inside their booking calendar. Open the booking link on the listing to see the live price.</p>
  </section>
  <section class="section-block" id="ask">
    <h2>What to ask before you rent</h2>
    <ul class="plain-list">
      <li><strong>Minimum booking:</strong> many rooms sell blocks of one or two hours. Ask whether setup and teardown count toward your time.</li>
      <li><strong>What is included:</strong> lights and modifiers, stands, paper backdrops, a cyclorama (cyc) wall, props, a steamer, a changing area.</li>
      <li><strong>Paper and paint:</strong> whether seamless paper you use is charged, and whether a painted cyc needs a touch-up fee if shoes go on it.</li>
      <li><strong>People and gear:</strong> the largest crew or group allowed, and whether video, smoke, or water effects are allowed.</li>
      <li><strong>Light and sound:</strong> for natural light, which way the windows face and the best hours. For video and podcasts, how quiet the room is.</li>
      <li><strong>Overtime and cancellation:</strong> the rate if you run long and the window for moving a booking.</li>
      <li><strong>Insurance and deposit:</strong> some studios ask commercial clients for a certificate of insurance or hold a damage deposit.</li>
      <li><strong>Parking and load-in:</strong> where the car goes and how far it is to carry gear.</li>
    </ul>
    <p>None of these answers are fields in the listing data, so studio pages do not guess them.</p>
  </section>
  <section class="section-block" id="shortlist">
    <h2>Rental studios with the strongest reviews</h2>
    <p>Operational studios with rental evidence in the four largest cities, sorted by the same review-weighted score used in the city guides. No studio paid for a place here.</p>
    {"".join(shortlists)}
  </section>
  <p><a href="{self._category_href("rental")}">All photo studios for rent in Texas</a> · <a href="/blog/how-to-choose-a-photo-studio-near-you/">How to choose a photo studio</a> · <a href="/blog/texas-photo-studio-report/">Texas photo studio report 2026</a></p>
"""
        faq = [
            (
                "How do I rent a photo studio?",
                "Find a studio whose listing or website says it rents its space, open its booking link or send a request, and pick a block of hours. "
                "Before you pay, confirm the minimum booking, what equipment is included, and whether setup time counts.",
            ),
            (
                "How much does it cost to rent a photo studio in Texas?",
                (f"{copy.comma(len(rental_hourly))} rental studios in this directory state an hourly rate on their own websites, from ${rental_hourly[0][0]:,} to ${rental_hourly[-1][0]:,} an hour. "
                 "Most do not publish a rate, and the published figures are often starting prices. This site does not calculate an average.")
                if rental_hourly else "Most studios do not publish a rate on their websites. Open the booking link to see the live price.",
            ),
            (
                "Where can I rent a content creation studio?",
                f"{copy.comma(video)} rental listings in this directory also show video production evidence, and {copy.comma(natural)} mention natural light. "
                "The city rental pages linked above list them with hours and booking links.",
            ),
            (
                "Is a studio rental the same as a photo session?",
                "No. A rental is time in the room. A session includes a photographer. Some studios offer both, so ask which one you are booking.",
            ),
        ]
        image = {**self.category_image(cat.CAT_BY_ID["rental"][1]), "alt": "Photo studios for rent in Texas"}
        self._publish(guide, body, faq, image, "Renting a photo studio in Texas")

    def _guide_state_report(self, guide: dict) -> None:
        self.prepare_directory()
        self.prepare_categories()
        studios = self.studios
        total = len(studios)

        def pct(part: int, whole: int) -> int:
            return round(100 * part / whole) if whole else 0

        def one_in(part: int, whole: int) -> int:
            return int(whole // part) if part else 0

        rated = [studio for studio in studios if studio.get("rating") is not None and studio.get("review_count")]
        review_total = sum(int(studio["review_count"]) for studio in rated)
        weighted = sum(float(studio["rating"]) * int(studio["review_count"]) for studio in rated) / review_total if review_total else 0
        ratings = sorted(float(studio["rating"]) for studio in rated)
        counts = sorted(int(studio["review_count"]) for studio in rated)
        median_rating = ratings[len(ratings) // 2] if ratings else 0
        median_reviews = counts[len(counts) // 2] if counts else 0
        perfect = sum(1 for value in ratings if value >= 5.0)
        thin = sum(1 for value in counts if value < 10)
        websites = sum(1 for studio in studios if studio.get("website"))
        priced = [studio for studio in studios if self.info[studio["place_id"]].get("prices")]
        session_n = sum(1 for studio in priced if "session" in self.info[studio["place_id"]]["prices"])
        hourly_n = sum(1 for studio in priced if "hourly" in self.info[studio["place_id"]]["prices"])
        booking = sum(1 for studio in studios if http_url(studio.get("booking_link")))
        with_hours = [studio for studio in studios if self.info[studio["place_id"]]["hours_attr"]]
        weekend = sum(1 for studio in with_hours if copy.hours_flags(self.info[studio["place_id"]]["week"])["weekend"])
        evening = sum(1 for studio in with_hours if copy.hours_flags(self.info[studio["place_id"]]["week"])["evening"])
        temporary = sum(1 for studio in studios if studio.get("business_status") == "CLOSED_TEMPORARILY")
        attrs = Counter(value for studio in studios for values in (studio.get("about") or {}).values() for value in values)
        women = attrs.get("Identifies as women-owned", 0)
        owner_bits = [
            (attrs.get("Identifies as Latino-owned", 0), "Latino-owned"),
            (attrs.get("Identifies as Black-owned", 0), "Black-owned"),
            (attrs.get("Identifies as veteran-owned", 0), "veteran-owned"),
        ]
        owner_list = copy.join_list(f"{label} ({copy.comma(n)})" for n, label in owner_bits if n)
        owner_text = f"Smaller numbers identify as {owner_list}." if owner_list else ""
        spec_counts = Counter(spec for studio in studios for spec in self.info[studio["place_id"]]["specs"])
        spec_rows = []
        for spec_id, count in spec_counts.most_common(12):
            label = copy._cap(copy.focus_phrase(spec_id))
            if spec_id in cat.CAT_BY_ID:
                label_html = f'<a href="{self._category_href(spec_id)}">{esc(label)}</a>'
            else:
                label_html = esc(label)
            spec_rows.append(f"<tr><td>{label_html}</td><td>{copy.comma(count)}</td><td>{pct(count, total)}%</td></tr>")
        most_reviewed = sorted(rated, key=lambda studio: (-int(studio["review_count"]), studio["name"].lower()))[:5]
        most_html = "".join(
            f'<li><a href="{esc(studio["url_path"])}">{esc(studio["name"])}</a>, {esc(studio["city"])}: '
            f'{copy.comma(int(studio["review_count"]))} reviews, {float(studio["rating"]):.1f} stars</li>'
            for studio in most_reviewed
        )
        city_rows = []
        for city in sorted(self.cities, key=lambda c: (-c.count, c.name))[:15]:
            members = city.studios
            c_rated = [studio for studio in members if studio.get("rating") is not None and studio.get("review_count")]
            c_reviews = sum(int(studio["review_count"]) for studio in c_rated)
            c_avg = sum(float(studio["rating"]) * int(studio["review_count"]) for studio in c_rated) / c_reviews if c_reviews else 0
            c_hours = [studio for studio in members if self.info[studio["place_id"]]["hours_attr"]]
            c_weekend = sum(1 for studio in c_hours if copy.hours_flags(self.info[studio["place_id"]]["week"])["weekend"])
            c_booking = sum(1 for studio in members if http_url(studio.get("booking_link")))
            c_priced = sum(1 for studio in members if self.info[studio["place_id"]].get("prices"))
            city_rows.append(
                f'<tr><td><a href="{city.path}">{esc(city.name)}</a></td><td>{copy.comma(city.count)}</td>'
                f'<td>{c_avg:.2f}</td><td>{pct(c_booking, city.count)}%</td><td>{pct(c_weekend, len(c_hours))}%</td>'
                f'<td>{copy.comma(c_priced)}</td></tr>'
            )
        path = self.guide_path(guide)
        published = guide_published(guide)
        citation = (
            f"PhotoStudiosTexas.com, \"{guide['title']},\" {fmt_day(published)}, {self.abs_url(path)}"
        )
        price_ratio = one_in(len(priced), total)
        findings = [
            f"<li><strong>Prices are rare.</strong> {copy.comma(len(priced))} of {copy.comma(total)} studios ({pct(len(priced), total)}%) state a session or hourly price in the website text we reviewed, about 1 in {price_ratio}. Even among the {copy.comma(websites)} studios with a website, it is {pct(len(priced), websites)}%.</li>",
            f"<li><strong>Stars are bunched at the top.</strong> {copy.comma(perfect)} of {copy.comma(len(rated))} rated studios ({pct(perfect, len(rated))}%) show a perfect 5.0, and the median studio has {copy.comma(median_reviews)} Google reviews. {copy.comma(thin)} rated studios ({pct(thin, len(rated))}%) have fewer than 10.</li>",
            f"<li><strong>Online booking is the exception.</strong> {copy.comma(booking)} studios ({pct(booking, total)}%) have an online booking link on their Google listing.</li>",
            f"<li><strong>Weekends are normal.</strong> {copy.comma(weekend)} of the {copy.comma(len(with_hours))} studios with published hours ({pct(weekend, len(with_hours))}%) list Saturday or Sunday, and {copy.comma(evening)} ({pct(evening, len(with_hours))}%) list a weekday close at 6 PM or later.</li>",
            f"<li><strong>Portraits lead.</strong> {copy.comma(spec_counts.get('portraits', 0))} studios show portrait evidence, followed by family ({copy.comma(spec_counts.get('family', 0))}) and headshots ({copy.comma(spec_counts.get('headshots', 0))}).</li>",
        ]
        body = f"""
  <div class="blog-intro">
    <p>This report counts what {copy.comma(total)} Texas photo studios in this directory publish about themselves: prices, ratings, hours, booking, and the sessions they offer. They are in {copy.comma(len(self.cities))} cities. Every figure below is calculated from the directory's own data, which comes from public Google Maps listings and the studios' own websites. Nothing is estimated or filled in.</p>
  </div>
  <section class="section-block" id="key-findings">
    <h2>Key findings</h2>
    <ul class="plain-list">{"".join(findings)}</ul>
  </section>
  <section class="section-block" id="prices">
    <h2>Fewer than 1 in {price_ratio} studios publish a price</h2>
    <p>We read each studio's homepage and up to ten service pages, such as pricing, packages, and booking pages, and kept a price only when the studio clearly states a session or hourly rate in its own words. Wedding packages and prices for other products were left out. {copy.comma(session_n)} studios state a session rate and {copy.comma(hourly_n)} state an hourly rate.</p>
    <p>That leaves {copy.comma(total - len(priced))} studios where a customer cannot see a price without contacting them or opening a booking calendar. For a shopper, the practical step is to ask for the rate and what it includes in the first message. For a studio, a clear starting price is one of the few details that sets a listing apart. Published hourly rates are listed in <a href="/blog/photo-studio-rental-texas/">how to rent a photo studio in Texas</a>.</p>
  </section>
  <section class="section-block" id="ratings">
    <h2>Ratings: why the star average says little</h2>
    <p>{copy.comma(len(rated))} studios have a Google rating with reviews, {copy.comma(review_total)} reviews in total. The review-weighted average is {weighted:.2f} stars and the median rating is {median_rating:.1f}. When most studios sit between 4.8 and 5.0, the number of reviews tells you more than the stars. That is why this directory's city guides sort by a review-weighted score that pulls small samples toward the Texas average.</p>
    <p>The most-reviewed studios in the directory:</p>
    <ul class="plain-list">{most_html}</ul>
  </section>
  <section class="section-block" id="hours-booking">
    <h2>Hours and booking</h2>
    <p>{copy.comma(len(with_hours))} studios publish a weekly schedule on Google. Of those, {copy.comma(weekend)} list a weekend day and {copy.comma(evening)} list a weekday close at 6 PM or later. {copy.comma(booking)} studios link a scheduling page from their Google listing. {copy.comma(temporary)} listings ({pct(temporary, total)}%) are marked temporarily closed on Google and stay in the directory with a label.</p>
  </section>
  <section class="section-block" id="specialties">
    <h2>What Texas studios offer</h2>
    <p>A studio counts for a specialty only when its name, Google categories, or website mentions it. A studio can count in several.</p>
    <div class="table-wrap"><table class="rank-table">
      <thead><tr><th scope="col">Specialty</th><th scope="col">Studios</th><th scope="col">Share of all studios</th></tr></thead>
      <tbody>{"".join(spec_rows)}</tbody>
    </table></div>
  </section>
  <section class="section-block" id="owners">
    <h2>Ownership labels</h2>
    <p>{copy.comma(women)} studios ({pct(women, total)}%) identify as women-owned on their Google listing. {owner_text} These are labels the business chose on Google, not something this site verified.</p>
  </section>
  <section class="section-block" id="cities">
    <h2>The 15 largest cities compared</h2>
    <p>Average is review-weighted. Weekend share counts only studios with published hours. The last column counts studios that state a price on their own website.</p>
    <div class="table-wrap"><table class="rank-table">
      <thead><tr><th scope="col">City</th><th scope="col">Studios</th><th scope="col">Avg rating</th><th scope="col">Online booking</th><th scope="col">Open weekends</th><th scope="col">Publish a price</th></tr></thead>
      <tbody>{"".join(city_rows)}</tbody>
    </table></div>
  </section>
  <section class="section-block" id="method">
    <h2>Methodology and sources</h2>
    <p>Listings come from a Google Maps export of photography studios in Texas, loaded into this directory in November 2026 and cleaned before publishing: rows outside Texas and permanently closed businesses were dropped, and duplicates removed. Specialties and prices come from the studios' own websites, read when the directory was built that month. Ratings and review counts are as Google showed them at collection. Percentages are rounded to the nearest whole number. This is a directory of studios, not a census of every photographer in Texas.</p>
    <h3>Cite this report</h3>
    <p>You are welcome to quote these figures with a link to this page. Suggested citation: {esc(citation)}</p>
  </section>
  <p><a href="/blog/how-to-choose-a-photo-studio-near-you/">How to choose a photo studio</a> · <a href="/categories/">Browse by category</a> · <a href="/cities/">All cities</a></p>
"""
        faq = [
            (
                "How many photo studios are there in Texas?",
                f"This directory lists {copy.comma(total)} photo studios in {copy.comma(len(self.cities))} Texas cities, from a Google Maps export loaded in November 2026. It is a directory, not a full count of every photographer.",
            ),
            (
                "How many Texas photo studios publish their prices?",
                f"{copy.comma(len(priced))} of {copy.comma(total)}, or {pct(len(priced), total)}%, state a session or hourly price in the website text we reviewed.",
            ),
            (
                "What is the average rating of a Texas photo studio?",
                f"The review-weighted average across {copy.comma(review_total)} Google reviews is {weighted:.2f} stars. {pct(perfect, len(rated))}% of rated studios show a perfect 5.0, so the review count is the more useful number.",
            ),
            (
                "Can I use these numbers in an article?",
                "Yes. Please link to this page as the source. The methodology section explains how each figure was counted.",
            ),
        ]
        image = {
            "src": "/og-image.png", "abs": self.abs_url("/og-image.png"), "width": 1200, "height": 630,
            "alt": "Texas photo studio report from PhotoStudiosTexas.com",
        }
        self._publish(guide, body, faq, image, "Texas photo studio data: prices, ratings, hours and booking")

    # ------------------------------------------------------------ Dec 13 guides
    def _dfw_cities(self) -> list:
        guide = GUIDE_BY_SLUG["dallas-fort-worth-boudoir-studios"]
        return [city for city in self.cities if city.slug in DFW_CITY_SLUGS] if guide else []

    def _guide_dfw_boudoir(self, guide: dict) -> None:
        from types import SimpleNamespace
        self.prepare_directory()
        cities = self._dfw_cities()
        all_studios = [studio for city in cities for studio in city.studios]
        members = [studio for studio in all_studios if "boudoir" in self.info[studio["place_id"]]["specs"]]
        metro = SimpleNamespace(name="Dallas-Fort Worth", slug="dallas-fort-worth", path="/tx/",
                                studios=all_studios, count=len(all_studios))
        profile = self.group_profile(metro, members, "boudoir")
        by_city: dict = {}
        for studio in members:
            by_city.setdefault(studio["city_slug"], []).append(studio)
        city_names = {city.slug: city.name for city in cities}
        member_cities = sorted(by_city, key=lambda slug: (-len(by_city[slug]), city_names[slug]))
        core = sum(len(by_city.get(slug, [])) for slug in ("dallas", "fort-worth"))
        suburbs = len(members) - core
        name_hits = sum(1 for studio in members if "boudoir" in studio["name"].lower())
        spec_pages = {slug: self.spec_pages.get(slug) or {} for slug in member_cities}
        boudoir_seg = si.SPEC_BY_ID["boudoir"][2]

        def city_link(slug: str) -> str:
            if "boudoir" in spec_pages.get(slug, {}):
                return f'<a href="/tx/{slug}/{boudoir_seg}/">{esc(city_names[slug])}</a>'
            return f'<a href="/tx/{slug}/">{esc(city_names[slug])}</a>'

        city_items = "".join(
            f"<li>{city_link(slug)}: {copy.studio_noun(len(by_city[slug]), 'studio', 'studios')}</li>"
            for slug in member_cities
        )
        ranked = self.ranked(members)
        rows = []
        for studio in ranked:
            booking = "Yes" if http_url(studio.get("booking_link")) else "No"
            rows.append(
                f'<tr><td><a href="{esc(studio["url_path"])}">{esc(studio["name"])}</a></td>'
                f'<td>{esc(city_names[studio["city_slug"]])}</td>'
                f'<td>{float(studio["rating"]):.1f}</td><td>{copy.comma(int(studio["review_count"]))}</td>'
                f'<td>{booking}</td></tr>'
            )
        unrated = len(members) - len(ranked)
        unrated_note = (
            f" {copy.studio_noun(unrated, 'studio has', 'studios have')} no Google reviews yet and {'is' if unrated == 1 else 'are'} left out of the table."
            if unrated else ""
        )
        list_cities = copy.join_list([esc(city.name) for city in sorted(cities, key=lambda c: c.name)])
        body = f"""
  <div class="blog-intro">
    <p>{copy.comma(len(members))} photo studios in the Dallas-Fort Worth area have evidence for boudoir in their business name, their Google categories, or their own website. {copy.comma(core)} are in Dallas or Fort Worth and {copy.comma(suburbs)} are in the suburbs, from Celina and McKinney in the north to Mansfield in the south and Weatherford in the west. Only {copy.comma(name_hits)} put the word boudoir in the business name, so many DFW boudoir photographers also shoot portraits, maternity, or weddings under a general studio name.</p>
    <p>A studio missing from this list may still offer boudoir. We did not find it named in the public listing or website. This guide is a filter and a set of questions, not a review of anyone's work. The Houston list is in the <a href="/blog/houston-boudoir-studios/">Houston boudoir guide</a>.</p>
  </div>
  <section class="section-block" id="by-city">
    <h2>Where DFW boudoir studios are</h2>
    <p>With studios spread across {copy.comma(len(member_cities))} cities, a search for a boudoir studio near you in DFW often turns up someone in the next suburb over. Drive time matters more than the city name on the listing.</p>
    <ul class="plain-list">{city_items}</ul>
  </section>
  <section class="section-block" id="ask">
    <h2>What to ask before you book</h2>
    <ul class="plain-list">
      <li><strong>Who is in the room:</strong> the photographer only, or also a stylist or assistant, and whether a friend can stay for the whole session.</li>
      <li><strong>Where the session happens:</strong> a dedicated studio, a home studio, or a rented space.</li>
      <li><strong>Wardrobe:</strong> what the studio has on hand and what you should bring.</li>
      <li><strong>Hair and makeup:</strong> whether it is included, optional, or not offered.</li>
      <li><strong>The gallery:</strong> how proofs are delivered, who can open them, how long the gallery stays online, and whether any image can be used for the studio's marketing.</li>
      <li><strong>What you are paying for:</strong> the session fee, the images included, and whether albums or prints are sold separately.</li>
    </ul>
    <p>None of those answers are fields in the listing data, so the studio pages here do not guess them.</p>
  </section>
  <section class="section-block" id="numbers">
    <h2>What the DFW listings show</h2>
    <p>{_review_sentence(profile)} A perfect rating from five reviews tells you less than a 4.8 from 80, which is why the table below sorts by a review-weighted score.</p>
    <p>{_hours_sentence(profile)} {_booking_sentence(profile)}</p>
    {_price_paragraph(profile)}
  </section>
  <section class="section-block" id="shortlist">
    <h2>Dallas-Fort Worth boudoir studios by review-weighted score</h2>
    <p>Operational studios with Google reviews, highest score first.{unrated_note} This is a sorting aid, not a paid ranking.</p>
    <div class="table-wrap"><table class="rank-table">
      <thead><tr><th scope="col">Studio</th><th scope="col">City</th><th scope="col">Rating</th><th scope="col">Reviews</th><th scope="col">Online booking</th></tr></thead>
      <tbody>{"".join(rows)}</tbody>
    </table></div>
    <p class="muted">The area in this guide covers these directory cities: {list_cities}.</p>
  </section>
  <p><a href="/tx/dallas/{boudoir_seg}/">Dallas boudoir listings</a> · <a href="/tx/fort-worth/{boudoir_seg}/">Fort Worth boudoir listings</a> · <a href="{self._category_href("boudoir")}">Boudoir studios across Texas</a> · <a href="/blog/how-to-choose-a-photo-studio-near-you/">How to choose a photo studio</a></p>
"""
        faq = [
            (
                "How many boudoir studios are there in Dallas-Fort Worth?",
                f"This directory has {copy.comma(len(members))} studios in the Dallas-Fort Worth area with boudoir evidence on their listing or website: "
                f"{copy.comma(core)} in Dallas and Fort Worth and {copy.comma(suburbs)} in the suburbs.",
            ),
            (
                "How do I find a boudoir studio near me in DFW?",
                "Start with the city list in this guide, then compare review counts, hours, and online booking in the table. "
                "Because the studios are spread across the suburbs, check the drive time from home before you book.",
            ),
            (
                "Do DFW boudoir studios list prices?",
                "Only when a studio states a rate on its own website. Most do not, and this guide does not estimate a typical price.",
            ),
            (
                "Can I bring a friend to a boudoir session?",
                "Ask the studio. Guest policies are not part of the listing data, and some sessions are private by design.",
            ),
        ]
        image = {**self.category_image(cat.CAT_BY_ID["boudoir"][1]), "alt": "Dallas-Fort Worth boudoir studios guide"}
        image.setdefault("width", 1200)
        image.setdefault("height", 630)
        self._publish(guide, body, faq, image, "Boudoir studios in the Dallas-Fort Worth area")

    def _guide_top_by_city(self, guide: dict) -> None:
        self.prepare_directory()
        min_reviews = 10
        cities = sorted(self.cities, key=lambda c: (-c.count, c.name))[:30]
        rows, winners = [], []
        for city in cities:
            eligible = [st for st in self.ranked(city.studios) if int(st["review_count"]) >= min_reviews]
            if not eligible:
                continue
            top = eligible[0]
            runner = eligible[1] if len(eligible) > 1 else None
            winners.append((city, top, runner, len(eligible)))
        perfect = sum(1 for _, top, _, _ in winners if float(top["rating"]) >= 5.0)
        counts = sorted(int(top["review_count"]) for _, top, _, _ in winners)
        median = counts[len(counts) // 2] if counts else 0
        over_100 = sum(1 for value in counts if value >= 100)
        runner_perfect = sum(1 for _, _, runner, _ in winners if runner and float(runner["rating"]) >= 5.0)
        five_pool = sum(
            sum(1 for st in self.ranked(city.studios) if int(st["review_count"]) >= min_reviews and float(st["rating"]) >= 5.0)
            for city, _, _, _ in winners
        )
        spec_counter: Counter = Counter()
        for _, top, _, _ in winners:
            for spec_id in self.info[top["place_id"]]["specs"]:
                spec_counter[spec_id] += 1
        top_specs = [(si.SPEC_BY_ID[key][1], n) for key, n in spec_counter.most_common(3)]
        spec_text = copy.join_list([f"{label.lower()} ({n})" for label, n in top_specs])
        biggest = max(winners, key=lambda item: int(item[1]["review_count"]))
        for city, top, runner, pool in winners:
            runner_html = (
                f'<a href="{esc(runner["url_path"])}">{esc(runner["name"])}</a> ({float(runner["rating"]):.1f}, {copy.comma(int(runner["review_count"]))})'
                if runner else "None with 10+ reviews"
            )
            rows.append(
                f'<tr><td><a href="{city.path}">{esc(city.name)}</a></td><td>{copy.comma(city.count)}</td>'
                f'<td><a href="{esc(top["url_path"])}">{esc(top["name"])}</a></td>'
                f'<td>{float(top["rating"]):.1f}</td><td>{copy.comma(int(top["review_count"]))}</td>'
                f'<td>{runner_html}</td></tr>'
            )
        mean = self._state_mean()
        body = f"""
  <div class="blog-intro">
    <p>This is the best-reviewed photo studio in each of the {copy.comma(len(winners))} Texas cities with the most studios in this directory. It does not simply pick the highest star rating, because a studio with three five-star reviews would beat one with hundreds of 4.9s. Instead every studio gets a review-weighted score, and only studios with at least {min_reviews} Google reviews are eligible.</p>
  </div>
  <section class="section-block" id="key-findings">
    <h2>Key findings</h2>
    <ul class="plain-list">
      <li><strong>Volume wins.</strong> The median winner has {copy.comma(median)} Google reviews, and {copy.comma(over_100)} of the {copy.comma(len(winners))} winners have 100 or more.</li>
      <li><strong>Five stars is not enough.</strong> {copy.comma(perfect)} of the {copy.comma(len(winners))} winners show a 5.0, and so do {copy.comma(runner_perfect)} runners-up. Across these cities, {copy.comma(five_pool)} studios with 10 or more reviews show a 5.0, so the number of reviews, not the stars, usually decides first place.</li>
      <li><strong>The biggest review count</strong> among the winners belongs to <a href="{esc(biggest[1]["url_path"])}">{esc(biggest[1]["name"])}</a> in {esc(biggest[0].name)}, with {copy.comma(int(biggest[1]["review_count"]))} reviews.</li>
      <li><strong>What the winners offer.</strong> The specialties most often found on the winners' listings or websites are {spec_text}.</li>
    </ul>
  </section>
  <section class="section-block" id="table">
    <h2>Top-rated photo studio by city</h2>
    <p>Cities are ordered by how many studios this directory lists there. Ratings and review counts are as Google showed them when the directory was built.</p>
    <div class="table-wrap"><table class="rank-table">
      <thead><tr><th scope="col">City</th><th scope="col">Studios listed</th><th scope="col">Top-rated studio</th><th scope="col">Rating</th><th scope="col">Reviews</th><th scope="col">Runner-up</th></tr></thead>
      <tbody>{"".join(rows)}</tbody>
    </table></div>
  </section>
  <section class="section-block" id="method">
    <h2>Methodology</h2>
    <p>The 30 cities are the ones with the most photo studios in this directory, not the most residents. Within each city, operational studios with at least {min_reviews} Google reviews are ranked by a review-weighted score: (reviews &times; rating + {PRIOR_REVIEWS} &times; {mean:.2f}) / (reviews + {PRIOR_REVIEWS}), where {mean:.2f} is the review-weighted average rating of every rated studio in the directory. The formula pulls small samples toward the Texas average, so a studio needs both a high rating and a real number of reviews to finish first. Ties go to the studio with more reviews.</p>
    <p>Listings come from a Google Maps export of Texas photography studios loaded into this directory in November 2026. A city winner reflects public Google reviews, not an inspection or a paid placement. No studio paid to be listed or ranked.</p>
    <h3>Cite this ranking</h3>
    <p>You are welcome to use this table with a link to this page. Suggested citation: PhotoStudiosTexas.com, &quot;{esc(guide["title"])},&quot; {fmt_day(guide_published(guide))}, {self.abs_url(self.guide_path(guide))}</p>
  </section>
  <p><a href="/blog/texas-photo-studio-report/">Texas photo studio report 2026</a> · <a href="/cities/">All cities</a> · <a href="/blog/how-to-choose-a-photo-studio-near-you/">How to choose a photo studio</a></p>
"""
        faq = [
            (
                "How is the top-rated photo studio in each city chosen?",
                f"Studios with at least {min_reviews} Google reviews are ranked by a review-weighted score that pulls small samples toward the Texas average. "
                "A studio needs both a high rating and enough reviews to finish first.",
            ),
            (
                "Why is a studio with a 5.0 rating not first?",
                "Because it has fewer reviews than the winner. A 4.9 from hundreds of reviews is stronger evidence than a 5.0 from a dozen.",
            ),
            (
                "Did any studio pay to be ranked?",
                "No. The ranking uses public Google ratings and review counts only.",
            ),
            (
                "Can I use this ranking in an article?",
                "Yes. Please link to this page as the source. The methodology section explains the formula.",
            ),
        ]
        image = {
            "src": "/og-image.png", "abs": self.abs_url("/og-image.png"),
            "alt": "Highest-rated photo studio in 30 Texas cities, from PhotoStudiosTexas.com",
            "width": 1200, "height": 630,
        }
        self._publish(guide, body, faq, image, "Highest-rated photo studios by Texas city")

    def build_guides(self) -> None:
        self.prepare_directory()
        self.prepare_categories()
        builders = {
            "houston-headshot-studios": self._guide_houston_headshots,
            "dallas-headshot-studios": self._guide_dallas_headshots,
            "san-antonio-headshot-studios": self._guide_san_antonio_headshots,
            "fort-worth-headshot-studios": self._guide_fort_worth_headshots,
            "austin-headshot-studios": self._guide_austin_headshots,
            "houston-boudoir-studios": self._guide_houston_boudoir,
            "self-photo-studio-vs-traditional-photo-studio": self._guide_self_vs_traditional,
            "how-to-choose-a-photo-studio-near-you": self._guide_how_to_choose,
            "photo-studio-rental-texas": self._guide_studio_rental,
            "texas-photo-studio-report": self._guide_state_report,
            "dallas-fort-worth-boudoir-studios": self._guide_dfw_boudoir,
            "highest-rated-photo-studio-in-each-texas-city": self._guide_top_by_city,
        }
        for guide in GUIDE_DEFS:
            builders[guide["slug"]](guide)

    def guide_callout(self, city, spec_id: str | None = None) -> str:
        guides = guides_for_page(city.slug, spec_id)
        if not guides:
            return ""
        chips = "".join(
            f'<a class="chip" href="{self.guide_path(guide)}">{esc(guide["short"])}</a>' for guide in guides
        )
        return f'<div class="blog-callout"><span class="eyebrow">Guides</span> <span class="chips">{chips}</span></div>'

    def category_guide_html(self, category_id: str) -> str:
        links = []
        for guide in GUIDE_DEFS:
            if guide.get("category_id") == category_id or category_id in (guide.get("also_specs") or []):
                links.append(f'<a href="{self.guide_path(guide)}">{esc(guide["short"])}</a>')
        if category_id in {None, ""}:
            return ""
        # How-to is useful on every category page, once.
        how = GUIDE_BY_SLUG["how-to-choose-a-photo-studio-near-you"]
        how_link = f'<a href="{self.guide_path(how)}">{esc(how["short"])}</a>'
        if how_link not in links:
            links.append(how_link)
        if not links:
            return ""
        return f'<p class="blog-callout"><span class="eyebrow">Guides</span> {" · ".join(links)}</p>'

    def home_guide_section(self) -> str:
        chips = "".join(
            f'<a class="chip" href="{self.guide_path(guide)}">{esc(guide["short"])}</a>' for guide in GUIDE_DEFS
        )
        return f"""<section class="section"><div class="wrap">
  <div class="section-head"><h2>Practical studio guides</h2><a href="/blog/">All guides</a></div>
  <p class="muted">How to choose, headshots in the cities people search, Houston and Dallas-Fort Worth boudoir, studio rental, and original Texas studio data.</p>
  <div class="chips">{chips}</div>
</div></section>"""

    def guide_sitemap_entries(self) -> list[tuple[str, str]]:
        return [(self.guide_path(guide), guide["title"]) for guide in GUIDE_DEFS]

    def guide_hub_cards(self) -> str:
        cards = []
        for guide in GUIDE_DEFS:
            image = "/og-image.png"
            alt = guide["title"]
            if guide.get("city_slugs"):
                image = self.category_image(cat.CAT_BY_ID[guide["spec_id"]][1])["src"]
                alt = f'{guide["short"]}: Texas photo studio directory'
            elif guide.get("city_slug") and guide["city_slug"] in self.city_by_slug:
                image = self.city_image(self.city_by_slug[guide["city_slug"]])["src"]
                alt = f'{guide["short"]} — {self.city_by_slug[guide["city_slug"]].name}, Texas'
            elif guide.get("category_id") == "self-photo":
                image = self.category_image("self-photo-studios")["src"]
            elif guide.get("category_id") == "rental":
                image = self.category_image(cat.CAT_BY_ID["rental"][1])["src"]
            cards.append(
                f'<a class="studio-card blog-card" href="{self.guide_path(guide)}">'
                f'<div class="photo"><img src="{esc(image)}" alt="{esc(alt)}" width="1200" height="630" loading="lazy" decoding="async"></div>'
                f'<div class="card-body"><p class="eyebrow">Guide</p><h3>{esc(guide["title"])}</h3>'
                f'<p class="muted">{esc(guide["description"])}</p></div></a>'
            )
        return "".join(cards)


def _pct(part: int, whole: int) -> str:
    if not whole:
        return ""
    return f"That is {round(100 * part / whole)}% of the studios with hours."


def _review_sentence(profile: dict) -> str:
    if not profile["rated_count"] or not profile["review_total"]:
        return "None of these listings have a Google review count yet."
    return (
        f"{copy.comma(profile['rated_count'])} of them have Google reviews, {copy.comma(profile['review_total'])} in total, "
        f"with a review-weighted average of {profile['weighted_avg']:.2f} stars."
    )


def _hours_sentence(profile: dict) -> str:
    if not profile["with_hours"]:
        return "None of these listings have a usable hours schedule."
    weekend, evening = profile["weekend"], profile["evening"]
    weekend_verb = "lists" if weekend == 1 else "list"
    evening_verb = "lists" if evening == 1 else "list"
    return (
        f"Of the {copy.studio_noun(profile['with_hours'], 'studio with published hours', 'studios with published hours')}, "
        f"{copy.comma(weekend)} {weekend_verb} Saturday or Sunday "
        f"and {copy.comma(evening)} {evening_verb} a weekday close at 6 PM or later."
    )


def _booking_sentence(profile: dict) -> str:
    if not profile["booking"]:
        return "None of these listings include an online booking link, so the request form on the studio page is the path we offer."
    verb = "includes" if profile["booking"] == 1 else "include"
    return (
        f"{copy.comma(profile['booking'])} of these listings {verb} an online booking link from Google. "
        "The others are request-form only on this site."
    )


def _geo_paragraph(profile: dict, label: str) -> str:
    bits = []
    if profile["zip_count"] >= 2:
        bits.append(f"{label} are spread across {copy.comma(profile['zip_count'])} ZIP codes")
    neighborhoods = profile["neighborhoods"]
    if neighborhoods:
        names = copy.join_list(esc(item[0]) for item in neighborhoods[:3])
        if bits:
            bits.append(f"the neighborhoods named most often are {names}")
        else:
            bits.append(f"The neighborhoods named most often are {names}")
    if not bits:
        return ""
    sentence = bits[0]
    if len(bits) == 2:
        sentence = f"{bits[0]}, and {bits[1]}"
    if not sentence.endswith("."):
        sentence += "."
    return f"<p>{sentence}</p>"


def _price_paragraph(profile: dict) -> str:
    sentence = copy._price_sentence(profile)
    if not sentence:
        return (
            "<p>Most of these studios do not publish a session price on the website text we reviewed. "
            "This guide does not fill that gap with an estimate. Ask the studio.</p>"
        )
    return f"<p>{sentence} We do not turn those figures into an average.</p>"


def _data_faq(profile: dict, subject: str, path: str) -> list[tuple[str, str]]:
    name = profile["name"]
    pairs = [
        (
            f"How many studios offer {subject}?",
            f"{copy.comma(profile['count'])} of {copy.comma(profile['city_count'])} {name} photo studios in this directory have evidence for it. "
            f"The full comparison is at photostudiostexas.com{path}",
        ),
    ]
    if profile["with_hours"]:
        pairs.append((
            f"Are studios for {subject} open on weekends?",
            f"{copy.comma(profile['weekend'])} of the {copy.comma(profile['with_hours'])} listings with published hours "
            f"{'includes' if profile['weekend'] == 1 else 'include'} Saturday or Sunday. "
            f"{copy.comma(profile['evening'])} {'lists' if profile['evening'] == 1 else 'list'} a weekday close at 6 PM or later. Confirm before you go.",
        ))
    if profile["booking"]:
        pairs.append((
            f"Can I book online?",
            f"{copy.comma(profile['booking'])} listings include an online booking link. The comparison table links to those URLs. "
            "Other studios have a request form on their page.",
        ))
    price = profile.get("price")
    if price:
        noun, listed, tight = copy._price_bits(price, html_links=False)
        unit = "/hr" if price["kind"] == "hourly" else ""
        if price["n"] >= 2 and price["low_amount"] != price["high_amount"] and tight:
            answer = (
                f"Most studios do not publish a price. {copy.comma(price['n'])} state a {noun} on their own site, from "
                f"${price['low_amount']:,}{unit} ({price['low_name']}) to ${price['high_amount']:,}{unit} ({price['high_name']}). "
                "Those numbers are theirs, not a market average."
            )
        elif price["n"] == 1:
            answer = f"Most studios do not publish a price. {listed}. We do not estimate a price for the others."
        else:
            answer = (
                f"Most studios do not publish a price. {copy.comma(price['n'])} state a {noun} on their own site, "
                f"for different kinds of sessions: {listed}. That is not an average."
            )
    else:
        answer = "The studios in this set do not publish a session price in the website text we reviewed. We do not estimate one."
    pairs.append((f"How much do {subject} cost?", answer))
    return pairs
