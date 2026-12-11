"""Original planning guides for PhotoStudiosTexas.com. Stdlib only.

Advice is general. Every count, name, rating, hour, and price is filled from
the directory at build time. Guides are not a paid ranking.
"""

from __future__ import annotations

import html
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
]
GUIDE_BY_SLUG = {guide["slug"]: guide for guide in GUIDE_DEFS}
CROSS_LINK_CITIES = {
    "headshots": {"houston", "dallas", "san-antonio", "fort-worth", "austin", "carrollton", "denton"},
    "boudoir": {"houston"},
}
PUBLISHED = "2026-12-01"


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
        if spec_id is None:
            if guide.get("city_slug") == city_slug or guide["kind"] == "explainer":
                chosen.append(guide)
            continue
        exact = guide.get("city_slug") == city_slug and guide.get("spec_id") == spec_id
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
        exact = guide.get("city_slug") == city_slug and guide.get("spec_id") == spec_id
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
                "Do Houston boudoir pages include prices?",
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
            "publisher": {"@type": "Organization", "name": "PhotoStudiosTexas.com",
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
  <p class="muted">How to choose, headshots in the cities people search, Houston boudoir, and self photo studios versus a traditional session.</p>
  <div class="chips">{chips}</div>
</div></section>"""

    def guide_sitemap_entries(self) -> list[tuple[str, str]]:
        return [(self.guide_path(guide), guide["title"]) for guide in GUIDE_DEFS]

    def guide_hub_cards(self) -> str:
        cards = []
        for guide in GUIDE_DEFS:
            image = "/og-image.png"
            alt = guide["title"]
            if guide.get("city_slug") and guide["city_slug"] in self.city_by_slug:
                image = self.city_image(self.city_by_slug[guide["city_slug"]])["src"]
                alt = f'{guide["short"]} — {self.city_by_slug[guide["city_slug"]].name}, Texas'
            elif guide.get("category_id") == "self-photo":
                image = self.category_image("self-photo-studios")["src"]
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
