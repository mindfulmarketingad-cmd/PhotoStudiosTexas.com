"""Studio, city-hub, and specialty pages for PhotoStudiosTexas.com.

Mixed into build.Site. Stdlib only. Everything shown comes from the listing
data and each studio's own public website info; see scripts/studio_info.py.
"""

from __future__ import annotations

import html
import json
import math
import re
from collections import Counter, defaultdict
from datetime import date as dt_date
from pathlib import Path

import categories as cat
import page_copy as copy
import studio_info as si
from guides import extra_faq_for, guides_for_page
import city_notes
from lead_form import CTA_LABEL, scrub_contact

ROOT = Path(__file__).resolve().parents[1]
ENRICH_PATH = ROOT / "data" / "website-enrichment.json"
CITY_IMG_DIR = ROOT / "assets" / "city-images"
MIN_SPECIALTY_PAGE = 3
TZ_LABEL = {
    "America/Chicago": "Central Time", "America/Denver": "Mountain Time",
    "America/New_York": "Eastern Time", "America/Detroit": "Eastern Time",
    "America/Phoenix": "Mountain Time (no DST)",
}
SOCIAL_LABEL = {"instagram": "Instagram", "facebook": "Facebook", "tiktok": "TikTok",
                "youtube": "YouTube", "pinterest": "Pinterest", "x": "X", "linkedin": "LinkedIn"}
SOURCE_LABEL = {"manual review": "a manual review", "listing categories": "its Google listing categories", "business name": "its name",
                "listing description": "its listing description", "customer review topics": "topics customers mention in reviews",
                "booking page": "its booking page link", "website": "its website"}


def esc(value) -> str:
    return "" if value is None else html.escape(str(value), quote=True)


def comma(value: int) -> str:
    return f"{value:,}"


def http_url(value):
    if value and str(value).strip().lower().startswith(("https://", "http://")):
        return str(value).strip()
    return None


def tel_href(phone: str) -> str:
    digits = re.sub(r"\D", "", phone)
    return ("tel:+" if phone.strip().startswith("+") else "tel:") + digits


def initials(name: str) -> str:
    parts = re.findall(r"[A-Za-z0-9]+", name)
    if not parts:
        return "PS"
    return parts[0][:2].upper() if len(parts) == 1 else (parts[0][0] + parts[1][0]).upper()


def host_label(url: str) -> str:
    return re.sub(r"^www\.", "", re.sub(r"^https?://", "", url).split("/")[0])


def haversine(lat1, lon1, lat2, lon2) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * 3958.7613 * math.asin(math.sqrt(min(1, a)))


def stars(rating: float) -> str:
    return f'<span class="stars" style="--r:{float(rating):.2f}" aria-hidden="true"></span>'


class DirectoryMixin:
    """Needs Site attributes: studios, cities, city_by_slug, nearby, config, services."""

    # ------------------------------------------------------------ preparation
    def prepare_directory(self) -> None:
        if getattr(self, "_prepared", False):
            return
        enrich = json.loads(ENRICH_PATH.read_text(encoding="utf-8")) if ENRICH_PATH.is_file() else {}
        evidence_path = ROOT / "data" / "website-evidence.json"
        evidence = json.loads(evidence_path.read_text(encoding="utf-8")) if evidence_path.is_file() else {}
        cat_path = ROOT / "data" / "category-evidence.json"
        cat_ev = json.loads(cat_path.read_text(encoding="utf-8")).get("studios", {}) if cat_path.is_file() else {}
        self.cat_ev: dict[str, dict] = {pid: v["categories"] for pid, v in cat_ev.items()}
        details_path = ROOT / "data" / "listing-details.json"
        self.details: dict[str, dict] = (
            json.loads(details_path.read_text(encoding="utf-8")).get("studios", {}) if details_path.is_file() else {}
        )
        self.info: dict[str, dict] = {}
        raw_blurbs: dict[str, str] = {}
        for studio in self.studios:
            site = si.clean_site_info(enrich.get(studio["place_id"]))
            week = si.parse_week(studio.get("hours"))
            specs = si.detect_specialties(studio, site, self.cat_ev.get(studio["place_id"], {}))
            feats = si.detect_features(studio)
            blurb = copy.clean_website_description(site.get("description") or "", title=site.get("title") or "")
            raw_blurbs[studio["place_id"]] = blurb
            texts = [site.get("description") or ""]
            texts.extend(copy.evidence_texts(evidence.get(studio["place_id"])))
            self.info[studio["place_id"]] = {
                "site": site, "week": week, "specs": specs, "feats": feats,
                "hours_attr": si.hours_attr(week),
                "summary": si.summary(studio, specs, week, feats),
                "prices": copy.extract_stated_prices(texts),
            }
        blurb_counts: dict[str, int] = {}
        for blurb in raw_blurbs.values():
            if blurb:
                blurb_counts[blurb] = blurb_counts.get(blurb, 0) + 1
        for pid, blurb in raw_blurbs.items():
            # Identical blurbs on three or more studios are franchise or template text.
            if blurb and blurb_counts[blurb] >= 3:
                blurb = ""
            self.info[pid]["blurb"] = blurb
        # specialty sub-pages: 3+ studios in the city and not every studio in it
        self.city_specs: dict[str, dict[str, list[dict]]] = {}
        self.spec_pages: dict[str, dict[str, list[dict]]] = {}
        for city in self.cities:
            by_spec: dict[str, list[dict]] = defaultdict(list)
            for studio in city.studios:
                for spec_id in self.info[studio["place_id"]]["specs"]:
                    by_spec[spec_id].append(studio)
            self.city_specs[city.slug] = by_spec
            slugs = {studio["slug"] for studio in city.studios}
            pages = {}
            for spec_id, members in by_spec.items():
                spec_slug = si.SPEC_BY_ID[spec_id][2]
                if spec_slug in slugs:
                    continue
                if spec_id in cat.NAMED_CITY_IDS:
                    if members:
                        pages[spec_id] = members
                elif MIN_SPECIALTY_PAGE <= len(members) < city.count:
                    pages[spec_id] = members
            self.spec_pages[city.slug] = pages
        self._prepared = True

    # ------------------------------------------------------------ images
    def city_image(self, city) -> dict:
        slug = city.slug
        return {
            "src": f"/images/city/{slug}.png", "abs": self.abs_url(f"/images/city/{slug}.png"),
            "width": 1200, "height": 630,
            "alt": f"Photo studios in {city.name}, Texas: PhotoStudiosTexas.com directory",
            "generated": True,
        }

    def studio_image(self, studio: dict, city) -> dict:
        photo = http_url(studio.get("photo"))
        generated = self.city_image(city)
        if not photo:
            return {**generated, "fallback": generated["src"], "og": generated, "own": False}
        is_street = "streetview" in photo
        alt = (f"Street view of {studio['name']} in {studio['city']}, Texas" if is_street
               else f"{studio['name']}, photo studio in {studio['city']}, Texas")
        og = generated
        if not is_street:
            og = {"abs": photo.replace("=w800-h500-k-no", "=w1200-h630-k-no"), "width": 1200, "height": 630,
                  "alt": alt}
        return {"src": photo, "width": 800, "height": 500, "alt": alt, "fallback": generated["src"],
                "og": og, "own": True, "abs": photo}

    # ------------------------------------------------------------ chips
    def tag_ids(self, studio: dict) -> list[str]:
        info = self.info[studio["place_id"]]
        return list(info["specs"]) + [f"f-{key}" for key in info["feats"]]

    @staticmethod
    def tag_label(tag: str) -> str:
        if tag.startswith("f-"):
            return si.FEATURE_LABEL[tag[2:]]
        return si.SPEC_BY_ID[tag][1]

    def chips_html(self, studio: dict, limit: int = 6) -> str:
        tags = self.tag_ids(studio)
        if not tags:
            return ""
        shown = tags[:limit]
        parts = []
        for tag in shown:
            kind = "tag-feat" if tag.startswith("f-") else "tag-spec"
            parts.append(f'<span class="tag {kind}">{esc(self.tag_label(tag))}</span>')
        if len(tags) > limit:
            parts.append(f'<span class="tag tag-more">+{len(tags) - limit} more</span>')
        return f'<div class="tags">{"".join(parts)}</div>'

    # ------------------------------------------------------------ cards
    def studio_card(self, studio: dict, show_city: bool = True, index: int = 0, why: str = "") -> str:
        self.prepare_directory()
        info = self.info[studio["place_id"]]
        city_line = f'<p class="muted card-city">{esc(studio["city"])}, TX</p>' if show_city else ""
        category = f'<p class="muted card-cat">{esc(studio["category"])}</p>' if studio.get("category") else ""
        rating = studio.get("rating")
        count = studio.get("review_count") or 0
        if rating is not None:
            noun = "review" if count == 1 else "reviews"
            review_line = (f'<p class="rating">{stars(rating)} <b>{float(rating):.1f}</b> '
                           f'<span class="muted">({comma(int(count))} {noun})</span></p>') if count else \
                          f'<p class="rating">{stars(rating)} <b>{float(rating):.1f}</b></p>'
        else:
            review_line = '<p class="rating muted">No reviews yet</p>'
        attrs = {
            "data-name": studio["name"].lower(),
            "data-rating": f'{float(rating):.1f}' if rating is not None else "0",
            "data-reviews": str(int(count)),
            "data-tags": " ".join(self.tag_ids(studio)),
            "data-has-hours": "1" if info["hours_attr"] else "0",
            "data-index": str(index),
        }
        if show_city:
            attrs["data-city"] = studio["city_slug"]
        if info["hours_attr"]:
            attrs["data-hours"] = info["hours_attr"]
            attrs["data-tz"] = studio.get("time_zone") or "America/Chicago"
        attr_html = " ".join(f'{key}="{esc(value)}"' for key, value in attrs.items())
        photo = self.photo_block_v2(studio)
        why_line = f'<p class="muted card-why">Evidence: {esc(why)}</p>' if why else ""
        return f"""<a class="studio-card" href="{esc(studio["url_path"])}" {attr_html}>
  {photo}
  <div class="card-body">
    {self.badge(studio)}
    <h3>{esc(studio["name"])}</h3>
    {review_line}
    {city_line}
    {category}
    {why_line}
    {self.chips_html(studio)}
    <p class="open-status" hidden></p>
    {self.card_cta()}
  </div>
</a>"""

    def badge(self, studio: dict) -> str:
        if studio.get("business_status") == "CLOSED_TEMPORARILY":
            return '<p class="badge">Temporarily closed</p>'
        return ""

    def photo_block_v2(self, studio: dict) -> str:
        mark = f'<span aria-hidden="true">{esc(initials(studio["name"]))}</span>'
        photo = http_url(studio.get("photo"))
        image = ""
        if photo:
            kind = "Street view of" if "streetview" in photo else ""
            alt = f'{kind} {studio["name"]} in {studio["city"]}, Texas'.strip()
            image = (f'<img src="{esc(photo)}" alt="{esc(alt)}" width="800" height="500" loading="lazy" '
                     f'decoding="async" referrerpolicy="no-referrer" onerror="this.remove()">')
        return f'<div class="photo">{mark}{image}</div>'

    # ------------------------------------------------------------ city hub
    def filter_bar(self, city) -> str:
        counts: Counter = Counter()
        for studio in city.studios:
            for tag in self.tag_ids(studio):
                counts[tag] += 1
        spec_tags = [t for t in counts if not t.startswith("f-")]
        feat_tags = [t for t in counts if t.startswith("f-")]
        spec_order = {item[0]: i for i, item in enumerate(si.SPECIALTIES)}
        feat_order = {f"f-{key}": i for i, (key, _l) in enumerate(si.FEATURES)}
        spec_tags.sort(key=lambda t: (-counts[t], spec_order[t]))
        feat_tags.sort(key=lambda t: feat_order[t])
        chips = "".join(
            f'<button type="button" class="fchip {"tag-feat" if t.startswith("f-") else "tag-spec"}" '
            f'data-tag="{esc(t)}" aria-pressed="false">{esc(self.tag_label(t))} <span class="fcount">{counts[t]}</span></button>'
            for t in spec_tags + feat_tags
        )
        chips_html = f'<div class="filter-chips" role="group" aria-label="Filter by what studios offer">{chips}</div>' if chips else ""
        return f"""<form class="filter-bar" id="filter-bar" role="search" aria-label="Filter {esc(city.name)} photo studios" hidden onsubmit="return false">
  <div class="filter-row">
    <label class="f-field f-search"><span>Search by name</span><input type="search" id="f-q" placeholder="Studio name" autocomplete="off"></label>
    <label class="f-field"><span>Minimum rating</span><select id="f-rating"><option value="0">Any rating</option><option value="3">3.0 and up</option><option value="4">4.0 and up</option><option value="4.5">4.5 and up</option><option value="4.8">4.8 and up</option></select></label>
    <label class="f-field"><span>Sort by</span><select id="f-sort"><option value="rating">Top rated</option><option value="reviews">Most reviews</option><option value="name">Name A–Z</option></select></label>
  </div>
  <div class="filter-row filter-toggles">
    <label class="toggle"><input type="checkbox" id="f-open"> Open now</label>
    <label class="toggle"><input type="checkbox" id="f-hours"> Has listed hours</label>
  </div>
  {chips_html}
  <div class="filter-foot"><span id="f-count" aria-live="polite"></span><button type="button" class="link-btn" id="f-reset">Reset filters</button></div>
</form>"""

    def specialty_links(self, city) -> str:
        pages = self.spec_pages.get(city.slug) or {}
        if not pages:
            return ""
        items = []
        for spec_id, members in sorted(pages.items(), key=lambda kv: (-len(kv[1]), kv[0])):
            _id, label, slug, plural, *_ = si.SPEC_BY_ID[spec_id]
            chip = cat.CAT_BY_ID[spec_id][3].replace(" in Texas", "") if spec_id in cat.NAMED_CITY_IDS else plural
            items.append(
                f'<a class="chip" href="{city.path}{slug}/">{esc(chip)} <span class="muted">{len(members)}</span></a>')
        return f"""<section class="section" id="by-specialty">
  <h2>{esc(city.name)} photo studios by specialty</h2>
  <div class="chips">{"".join(items)}</div>
</section>"""

    def _bump(self, key: str, amount: int = 1) -> None:
        stats = getattr(self, "content_stats", None)
        if stats is None:
            return
        stats[key] = stats.get(key, 0) + amount

    def _price_summary(self, studios: list[dict]) -> dict | None:
        buckets: dict[str, list[tuple[int, dict]]] = {"session": [], "hourly": []}
        for studio in studios:
            prices = self.info[studio["place_id"]].get("prices") or {}
            for kind in ("session", "hourly"):
                amount = prices.get(kind)
                if amount:
                    buckets[kind].append((int(amount), studio))
        kinds = [kind for kind in ("session", "hourly") if buckets[kind]]
        if not kinds:
            return None
        kind = max(kinds, key=lambda item: (len(buckets[item]), item == "session"))
        rows = sorted(buckets[kind], key=lambda row: (row[0], row[1]["name"].lower()))
        low_amount, low_studio = rows[0]
        high_amount, high_studio = rows[-1]
        picked = [rows[0], rows[len(rows) // 2], rows[-1]]
        examples = []
        seen = set()
        for amount, studio in picked:
            if studio["place_id"] in seen:
                continue
            seen.add(studio["place_id"])
            examples.append({"amount": amount, "name": studio["name"], "url": studio["url_path"]})
        return {
            "kind": kind, "n": len(rows),
            "low_amount": low_amount, "low_name": low_studio["name"], "low_url": low_studio["url_path"],
            "high_amount": high_amount, "high_name": high_studio["name"], "high_url": high_studio["url_path"],
            "examples": examples,
        }

    def group_profile(self, city, studios: list[dict], focus_id: str | None) -> dict:
        self.prepare_directory()
        studios = list(studios)
        rated = [studio for studio in studios if studio.get("rating") is not None and studio.get("review_count")]
        review_total = sum(int(studio["review_count"]) for studio in rated)
        weighted = (
            sum(float(studio["rating"]) * int(studio["review_count"]) for studio in rated) / review_total
            if review_total else 0
        )
        top = [{
            "name": studio["name"], "url": studio["url_path"],
            "rating": studio["rating"], "reviews": studio["review_count"],
        } for studio in self.ranked(studios)[:3]]
        spec_counts: Counter = Counter()
        for studio in studios:
            for spec_id in self.info[studio["place_id"]]["specs"]:
                if spec_id != focus_id:
                    spec_counts[spec_id] += 1
        minimum = 1 if len(studios) < 20 else 3
        specialties = []
        for spec_id, count in spec_counts.most_common(8):
            if count < minimum:
                continue
            url = None
            if spec_id in (self.spec_pages.get(city.slug) or {}):
                url = f"{city.path}{si.SPEC_BY_ID[spec_id][2]}/"
            specialties.append((si.SPEC_BY_ID[spec_id][1], count, url))
            if len(specialties) == 3:
                break
        weekend = evening = 0
        usable = 0
        for studio in studios:
            info = self.info[studio["place_id"]]
            if not info["hours_attr"]:
                continue
            usable += 1
            flags = copy.hours_flags(info["week"])
            weekend += int(flags["weekend"])
            evening += int(flags["evening"])
        neighborhoods: Counter = Counter()
        zips = set()
        for studio in studios:
            if studio.get("postal_code"):
                zips.add(studio["postal_code"])
            area = (studio.get("neighborhood") or "").strip()
            if area and area.lower() != city.name.lower():
                neighborhoods[area] += 1
        hood_min = 1 if len(studios) < 15 else 2
        hoods = [(name, count) for name, count in neighborhoods.most_common(6) if count >= hood_min][:3]
        return {
            "name": city.name, "slug": city.slug, "count": len(studios), "city_count": city.count,
            "focus_id": focus_id, "focus_phrase": copy.focus_phrase(focus_id) if focus_id else None,
            "rated_count": len(rated), "review_total": review_total, "weighted_avg": weighted, "top": top,
            "specialties": specialties, "with_hours": usable, "weekend": weekend, "evening": evening,
            "booking": sum(1 for studio in studios if http_url(studio.get("booking_link"))),
            "neighborhoods": hoods, "zip_count": len(zips),
            "temporary": sum(1 for studio in studios if studio.get("business_status") == "CLOSED_TEMPORARILY"),
            "price": self._price_summary(studios),
        }

    def comparison_rows(self, studios: list[dict]) -> list[dict]:
        def sort_key(studio: dict):
            score = self.rank_score(studio)
            return (
                studio.get("business_status") != "OPERATIONAL",
                score == 0,
                -score,
                studio["name"].lower(),
                studio["place_id"],
            )
        rows = []
        for studio in sorted(studios, key=sort_key):
            info = self.info[studio["place_id"]]
            labels = [si.SPEC_BY_ID[key][1] for key in list(info["specs"])[:4]]
            hours = si.hours_summary(info["week"]) if info["week"] else ""
            rows.append({
                "name": studio["name"],
                "url": studio["url_path"],
                "rating": studio.get("rating"),
                "reviews": int(studio.get("review_count") or 0),
                "specialties": ", ".join(labels),
                "hours": hours,
                "booking_url": http_url(studio.get("booking_link")) or "",
                "closed": studio.get("business_status") == "CLOSED_TEMPORARILY",
            })
        return rows

    def _rich_sections(self, city, studios: list[dict], focus_id: str | None, caption: str) -> tuple[str, str, list, str]:
        profile = self.group_profile(city, studios, focus_id)
        if profile.get("price"):
            self._bump("price_mentions")
        intro = copy.render_intro(profile) + copy.method_note()
        faq = copy.render_faq(profile) + extra_faq_for(focus_id)
        table = copy.comparison_table(self.comparison_rows(studios), caption)
        meta = copy.render_meta(profile)
        return intro, table, faq, meta

    def glance_section(self, studio: dict, info: dict) -> str:
        rows = []
        rating = studio.get("rating")
        reviews = int(studio.get("review_count") or 0)
        if rating is not None and reviews:
            noun = "review" if reviews == 1 else "reviews"
            rows.append(("Rating", esc(f"{float(rating):.1f} from {comma(reviews)} Google {noun}")))
        elif rating is not None:
            rows.append(("Rating", esc(f"{float(rating):.1f} on Google")))
        labels = [si.SPEC_BY_ID[key][1] for key in list(info["specs"])[:6]]
        if labels:
            rows.append(("Specialties", esc(", ".join(labels))))
        if info["week"]:
            flags = copy.hours_flags(info["week"])
            hours = si.hours_summary(info["week"])
            bits = []
            if flags["weekend"]:
                bits.append("open Saturday or Sunday")
            if flags["evening"]:
                bits.append("a weekday close at 6 PM or later")
            text = ""
            if bits:
                highlight = "; ".join(bits)
                highlight = highlight[:1].upper() + highlight[1:]
                text = esc(highlight + ". ")
            if hours:
                text += esc(hours)
            if text:
                rows.append(("Hours", text))
        booking = http_url(studio.get("booking_link"))
        if booking:
            self._bump("studio_booking_links")
            rows.append((
                "Booking",
                f'<a href="{esc(booking)}" rel="nofollow noopener noreferrer" target="_blank">Book on the studio\'s scheduling page</a>',
            ))
        else:
            rows.append(("Booking", '<a href="#book">Request a booking on this page</a>'))
        area = (studio.get("neighborhood") or "").strip()
        if area and area.lower() != (studio.get("city") or "").lower():
            rows.append(("Area", esc(area)))
        if studio.get("postal_code"):
            rows.append(("ZIP", esc(studio["postal_code"])))
        self._bump("studio_glance")
        body = "".join(f"<dt>{esc(label)}</dt><dd>{value}</dd>" for label, value in rows)
        return f'<section class="section-block" id="at-a-glance"><h2>At a glance</h2><dl class="facts glance">{body}</dl></section>'

    def checked_details_section(self, studio: dict) -> str:
        """Hand-checked details from the studio's own site, with sources and a checked date."""
        detail = self.details.get(studio["place_id"])
        if not detail:
            return ""
        checked = detail["checked"]
        day = dt_date.fromisoformat(checked)
        checked_label = f"{day.strftime('%B')} {day.day}, {day.year}"
        rows = "".join(f"<dt>{esc(label)}</dt><dd>{esc(text)}</dd>" for label, text in detail.get("facts", []))
        missing = detail.get("not_published") or []
        missing_html = ""
        if missing:
            missing_html = (
                f"<p>Not published by the studio as of this check: {esc(si.join_list(missing))}. "
                "Ask the studio if you need them. This page does not estimate them.</p>"
            )
        food = detail.get("nearby_food") or []
        food_html = ""
        if food:
            items = "".join(f"<li>{esc(item['name'])} <span class=\"muted\">({esc(item['note'])})</span></li>" for item in food)
            note = detail.get("nearby_note") or ""
            food_html = (
                '<h3>Food nearby</h3>'
                f'<ul class="plain-list">{items}</ul>'
                + (f'<p class="note">{esc(note)}</p>' if note else "")
            )
        # Sources are named, not linked: studio homepages stay unlinked on this site.
        sources = "".join(f'<li>{esc(src["label"])}</li>' for src in detail.get("sources", []))
        lede = f'<p>{esc(detail["lede"])}</p>' if detail.get("lede") else ""
        self._bump("studio_checked_details")
        return f"""<section class="section-block" id="checked-details">
  <h2>Checked details</h2>
  <p class="muted">Checked against the studio's own website on <time datetime="{esc(checked)}">{checked_label}</time>.</p>
  {lede}
  <dl class="facts glance">{rows}</dl>
  {missing_html}
  {food_html}
  <h3>Sources</h3>
  <ul class="plain-list">{sources}</ul>
</section>"""

    def website_section(self, info: dict) -> str:
        blurb = (info.get("blurb") or "").strip()
        if not blurb or "fiverr" in blurb.lower() or "order now" in blurb.lower():
            return ""
        self._bump("studio_blurbs")
        return (
            '<section class="section-block" id="from-the-website"><h2>From the studio\'s website</h2>'
            f'<blockquote class="site-quote">{esc(blurb)}</blockquote>'
            '<p class="note">Quoted from the studio\'s public website and trimmed for length. '
            "Phone numbers, email addresses, and links were removed. This is the studio's wording.</p></section>"
        )

    def studio_guide_line(self, studio: dict, city) -> str:
        seen = set()
        links = []
        for spec_id in self.info[studio["place_id"]]["specs"]:
            for guide in guides_for_page(city.slug, spec_id):
                if guide["slug"] in seen:
                    continue
                if guide["kind"] == "specialty" and guide.get("city_slug") != city.slug:
                    continue
                seen.add(guide["slug"])
                links.append(f'<a href="/blog/{esc(guide["slug"])}/">{esc(guide["short"])}</a>')
        if not links:
            return ""
        return f'<p class="muted">Guides: {" · ".join(links)}</p>'

    def build_city(self, city) -> None:
        self.prepare_directory()
        studios = sorted(city.studios, key=lambda s: (
            s.get("rating") is None, -(s.get("rating") or 0), -(s.get("review_count") or 0),
            s["name"].lower(), s["place_id"]))
        cards = "".join(self.studio_card(s, show_city=False, index=i) for i, s in enumerate(studios))
        image = self.city_image(city)
        crumbs = [("Home", "/"), ("Texas", "/tx/"), (city.name, None)]
        noun = "photo studio" if city.count == 1 else "photo studios"
        rich_html = ""
        faq_pairs = []
        if copy.is_rich_city(city):
            self._bump("rich_cities")
            intro, table, faq_pairs, description = self._rich_sections(
                city, studios, None,
                f"All {comma(city.count)} photo studios in {city.name}, sorted by review-weighted score. Studios without reviews follow.",
            )
            lede = intro
            rich_html = table + copy.faq_block(faq_pairs)
        else:
            temporary = sum(1 for studio in studios if studio.get("business_status") == "CLOSED_TEMPORARILY")
            closed_note = f' <span class="muted">{temporary} marked temporarily closed.</span>' if temporary else ""
            rated = [studio for studio in studios if studio.get("rating") is not None and studio.get("review_count")]
            facts = []
            if rated:
                top = rated[0]
                facts.append(
                    f'Top rated: <a href="{esc(top["url_path"])}">{esc(top["name"])}</a> '
                    f'({float(top["rating"]):.1f} from {comma(int(top["review_count"]))} '
                    f'{"review" if int(top["review_count"]) == 1 else "reviews"}).'
                )
            with_hours = sum(1 for studio in studios if self.info[studio["place_id"]]["hours_attr"])
            hour_verb = "lists" if with_hours == 1 else "list"
            lede = (
                f'<p class="lede">{comma(city.count)} {noun} in {esc(city.name)}.{closed_note}</p>'
                f'<p class="muted">{" ".join(facts)} {comma(with_hours)} of {comma(city.count)} {hour_verb} opening hours.</p>'
            )
            description = (
                f"{comma(city.count)} {noun} in {city.name}, Texas, with ratings, reviews, hours, "
                "specialties, and a booking request. Filter to the studio you need."
            )
        note = city_notes.city_note(city)
        note_html = city_notes.city_note_html(
            city,
            '<a href="/blog/photo-studio-rental-texas/">How to rent a photo studio in Texas</a> · '
            '<a href="/categories/photo-studios-for-rent/">Photo studios for rent across Texas</a>',
        )
        if note:
            description = note["description"]
        body = f"""<div class="wrap page-head head-split">
  <div class="head-copy">
    {self.crumbs(crumbs)}
    <p class="eyebrow"><a href="/tx/">Texas</a></p>
    <h1>Photo studios in {esc(city.name)}, Texas</h1>
    <hr class="rule">
    {lede}
  </div>
  <figure class="featured"><img src="{esc(image["src"])}" alt="{esc(image["alt"])}" width="1200" height="630" fetchpriority="high" decoding="async"></figure>
</div>
<div class="wrap">{self.city_blog_callout(city)}{self.guide_callout(city) if copy.is_rich_city(city) else ""}</div>
{self.specialty_links(city)and '<div class="wrap">' + self.specialty_links(city) + '</div>'}
{self.city_category_links(city)and '<div class="wrap">' + self.city_category_links(city) + '</div>'}
<div class="wrap">{note_html}{rich_html}</div>
<section class="section" id="studios"><div class="wrap">
  <h2 class="visually-hidden">All {esc(city.name)} photo studios</h2>
  {self.filter_bar(city)}
  <div class="card-grid" id="studio-grid" data-city="{esc(city.name)}">{cards}</div>
  <p class="no-results" id="no-results" hidden>No studios match those filters. <button type="button" class="link-btn" id="f-reset-2">Reset filters</button></p>
</div></section>
<div class="wrap">{self.nearby_html(city)}{self.cta()}</div>"""
        item_list = {
            "@context": "https://schema.org", "@type": "ItemList",
            "name": f"Photo studios in {city.name}, Texas", "numberOfItems": city.count,
            "itemListElement": [
                {"@type": "ListItem", "position": i, "name": s["name"], "url": self.abs_url(s["url_path"])}
                for i, s in enumerate(studios, start=1)],
        }
        page = {
            "@context": "https://schema.org", "@type": "CollectionPage",
            "name": f"Photo studios in {city.name}, Texas", "url": self.abs_url(city.path),
            "primaryImageOfPage": {"@type": "ImageObject", "url": image["abs"], "width": 1200, "height": 630,
                                   "caption": image["alt"]},
            "image": image["abs"],
        }
        title = note["title"] if note else f"Photo Studios in {city.name}, TX | PhotoStudiosTexas"
        if note:
            page["dateModified"] = note["updated"]
            self.page_lastmod[city.path] = note["updated"]
        schemas = [self.breadcrumb_schema(crumbs, city.path), page, item_list]
        if faq_pairs:
            schemas.append(copy.faq_schema(faq_pairs))
        self.write_page(city.path, self.layout(
            title, description, city.path, body, "",
            schemas, image=image, directory=True))
        for spec_id, members in (self.spec_pages.get(city.slug) or {}).items():
            self.build_specialty(city, spec_id, members)

    def build_specialty(self, city, spec_id: str, members: list[dict]) -> None:
        _id, label, slug, plural, *_ = si.SPEC_BY_ID[spec_id]
        if spec_id in cat.NAMED_CITY_IDS:
            heading = cat.CAT_BY_ID[spec_id][3].replace(" in Texas", "") + f" in {city.name}, TX"
            crumb_label = cat.CAT_BY_ID[spec_id][3].replace(" in Texas", "")
        else:
            heading = f"{plural} in {city.name}, TX"
            crumb_label = plural
        path = f"{city.path}{slug}/"
        members = sorted(members, key=lambda s: (s.get("rating") is None, -(s.get("rating") or 0),
                                                 -(s.get("review_count") or 0), s["name"].lower()))
        cards = "".join(self.studio_card(s, show_city=False, index=i) for i, s in enumerate(members))
        image = self.city_image(city)
        crumbs = [("Home", "/"), ("Texas", "/tx/"), (city.name, city.path), (crumb_label, None)]
        sibling = [
            f'<a class="chip" href="{city.path}{si.SPEC_BY_ID[o][2]}/">{esc(si.SPEC_BY_ID[o][3])} <span class="muted">{len(m)}</span></a>'
            for o, m in sorted(self.spec_pages[city.slug].items(), key=lambda kv: (-len(kv[1]), kv[0])) if o != spec_id]
        sibling_html = f'<section class="section"><h2>More ways to browse {esc(city.name)}</h2><div class="chips">{"".join(sibling)}</div></section>' if sibling else ""
        near = []
        for miles, other in self.nearby[city.slug]:
            if spec_id in self.spec_pages.get(other.slug, {}):
                near.append(f'<a class="chip" href="{other.path}{slug}/">{esc(plural)} in {esc(other.name)}</a>')
        near_html = f'<section class="section"><h2>{esc(plural)} in nearby cities</h2><div class="chips">{"".join(near[:8])}</div></section>' if near else ""
        count = len(members)
        city_noun = "photo studio" if city.count == 1 else "photo studios"
        list_verb = "lists" if count == 1 else "list"
        faq_pairs = []
        rich_html = ""
        guide_html = ""
        if copy.is_rich_city(city):
            self._bump("rich_specialties")
            spec_noun = "studio" if count == 1 else "studios"
            intro, table, faq_pairs, description = self._rich_sections(
                city, members, spec_id,
                f"All {comma(count)} {city.name} {spec_noun} with evidence for {label.lower()}, sorted by review-weighted score.",
            )
            lede = intro + (
                f'<p class="muted">Evidence comes from each listing\'s Google categories, name, and website. '
                f'<a href="{city.path}">See all {comma(city.count)} {esc(city.name)} {city_noun}</a>.'
                f'{self.statewide_link(spec_id)}</p>'
            )
            rich_html = table + copy.faq_block(faq_pairs)
            guide_html = self.guide_callout(city, spec_id)
        else:
            rated = [studio for studio in members if studio.get("rating") is not None and studio.get("review_count")]
            top = ""
            if rated:
                leader = rated[0]
                review_noun = "review" if int(leader["review_count"]) == 1 else "reviews"
                top = (
                    f' Top rated: <a href="{esc(leader["url_path"])}">{esc(leader["name"])}</a> '
                    f'({float(leader["rating"]):.1f} from {comma(int(leader["review_count"]))} {review_noun}).'
                )
            lede = (
                f'<p class="lede">{comma(count)} of {comma(city.count)} {esc(city.name)} {city_noun} {list_verb} '
                f'{esc(label.lower())} in {"its" if count == 1 else "their"} details.{top}</p>'
                f'<p class="muted">Matched from each listing\'s Google categories, name, and website. '
                f'<a href="{city.path}">See all {comma(city.count)} {esc(city.name)} {city_noun}</a>.'
                f'{self.statewide_link(spec_id)}</p>'
            )
            studio_word = "photo studio" if count == 1 else "photo studios"
            that = "lists" if count == 1 else "list"
            description = (
                f"{comma(count)} {city.name}, Texas {studio_word} that {that} {label.lower()}, "
                "with ratings, hours, and a booking request."
            )
        body = f"""<div class="wrap page-head head-split">
  <div class="head-copy">
    {self.crumbs(crumbs)}
    <p class="eyebrow"><a href="{city.path}">{esc(city.name)}</a></p>
    <h1>{esc(heading)}</h1>
    <hr class="rule">
    {lede}
    {guide_html}
  </div>
  <figure class="featured"><img src="{esc(image["src"])}" alt="{esc(image["alt"])}" width="1200" height="630" fetchpriority="high" decoding="async"></figure>
</div>
<div class="wrap">{rich_html}</div>
<section class="section"><div class="wrap"><div class="card-grid" id="studio-grid">{cards}</div></div></section>
<div class="wrap">{sibling_html}{near_html}<p><a href="{city.path}">All photo studios in {esc(city.name)}</a></p>{self.cta()}</div>"""
        item_list = {
            "@context": "https://schema.org", "@type": "ItemList",
            "name": heading if spec_id in cat.NAMED_CITY_IDS else f"{plural} in {city.name}, Texas", "numberOfItems": len(members),
            "itemListElement": [{"@type": "ListItem", "position": i, "name": s["name"], "url": self.abs_url(s["url_path"])}
                                for i, s in enumerate(members, start=1)],
        }
        title = f"{heading} | PhotoStudiosTexas"
        schemas = [self.breadcrumb_schema(crumbs, path), item_list]
        if faq_pairs:
            schemas.append(copy.faq_schema(faq_pairs))
        self.write_page(path, self.layout(title, description, path, body, "",
                                          schemas, image=image, directory=True))

    # ------------------------------------------------------------ studio page
    def hours_section(self, studio: dict, info: dict) -> str:
        week = info["week"]
        tz = studio.get("time_zone") or "America/Chicago"
        extra = ""
        if studio.get("other_hours"):
            for block in studio["other_hours"]:
                rows = "".join(
                    f'<tr><th scope="row">{esc(day)}</th><td>{esc(text)}</td></tr>'
                    for day, text in block["hours"].items())
                extra += (f'<h3>{esc(si.humanize(block["label"]))}</h3>'
                          f'<table class="hours-table hours-extra"><tbody>{rows}</tbody></table>')
        if not week and not extra:
            return ""
        status = ""
        if studio.get("business_status") == "CLOSED_TEMPORARILY":
            status = '<p class="badge">Temporarily closed on Google. Hours below are the regular schedule.</p>'
        table = ""
        if week:
            rows = []
            for day in si.DAY_ORDER + [d for d in week if d not in si.DAY_ORDER]:
                if day not in week:
                    continue
                idx = si.JS_DAY.get(day, "")
                closed = ' class="is-closed"' if week[day]["closed"] else ""
                rows.append(f'<tr data-day="{idx}"{closed}><th scope="row">{esc(day)}</th><td>{esc(week[day]["label"])}</td></tr>')
            attr = f' data-hours="{esc(info["hours_attr"])}" data-tz="{esc(tz)}"' if info["hours_attr"] else ""
            table = (f'<p class="open-status-line" id="open-status" hidden></p>'
                     f'<table class="hours-table"{attr}><caption class="visually-hidden">Opening hours</caption><tbody>{"".join(rows)}</tbody></table>')
        tzl = TZ_LABEL.get(tz, tz)
        return f"""<section class="section-block" id="hours"><h2>Hours</h2>{status}{table}{extra}
<p class="note">Times are in {esc(tzl)}. Hours come from the studio's Google listing and can change, so call before you go.</p></section>"""

    def services_section(self, studio: dict, city, info: dict) -> str:
        parts = []
        specs = info["specs"]
        pages = self.spec_pages.get(city.slug, {})
        if specs:
            chips = []
            for spec_id in specs:
                label = si.SPEC_BY_ID[spec_id][1]
                if spec_id in pages:
                    chips.append(f'<a class="tag tag-spec tag-link" href="{city.path}{si.SPEC_BY_ID[spec_id][2]}/">{esc(label)}</a>')
                else:
                    chips.append(f'<span class="tag tag-spec">{esc(label)}</span>')
            sources = []
            for srcs in specs.values():
                for s in srcs:
                    if s not in sources:
                        sources.append(s)
            based = si.join_list([SOURCE_LABEL.get(s, s) for s in sources])
            parts.append(f'<h3>Specialties (based on listing details)</h3><div class="tags tags-lg">{"".join(chips)}</div>'
                         f'<p class="note">Inferred from {esc(based)}. Not confirmed by the studio.</p>')
        subtypes = studio.get("subtypes") or []
        if subtypes:
            chips = "".join(f'<span class="tag">{esc(s)}</span>' for s in subtypes)
            parts.append(f'<h3>Listed as</h3><div class="tags tags-lg">{chips}</div>')
        if studio.get("description"):
            if scrub_contact(studio["description"]) == studio["description"].strip():
                parts.append(f'<p>{esc(studio["description"])}</p>')
        parts.append(self.studio_category_links(studio))
        return f'<section class="section-block" id="services"><h2>Services &amp; specialties</h2>{"".join(parts)}</section>'

    def amenities_section(self, studio: dict) -> str:
        groups = si.amenity_groups(studio)
        if not groups:
            return ""
        blocks = "".join(
            f'<div class="amenity"><h3>{esc(label)}</h3><ul>{"".join(f"<li>{esc(i)}</li>" for i in items)}</ul></div>'
            for label, items in groups)
        return f'<section class="section-block" id="amenities"><h2>Amenities &amp; details</h2><div class="amenity-grid">{blocks}</div><p class="note">From the studio\'s Google listing. Only features Google marks as available are shown.</p></section>'

    def reviews_section(self, studio: dict) -> str:
        rating, count = studio.get("rating"), studio.get("review_count") or 0
        if rating is None:
            body = '<p class="muted">This listing has no Google reviews yet.</p>'
            return f'<section class="section-block" id="reviews"><h2>Reviews</h2>{body}</section>'
        noun = "review" if count == 1 else "reviews"
        breakdown = studio.get("rating_breakdown")
        bars = ""
        if breakdown:
            total = sum(breakdown.values()) or 1
            rows = []
            for star in ("5", "4", "3", "2", "1"):
                n = breakdown.get(star, 0)
                pct = round(n * 100 / total)
                rows.append(f'<li><span class="bar-label">{star} star</span><span class="bar"><span style="width:{pct}%"></span></span><span class="bar-n">{comma(n)}</span></li>')
            bars = f'<ul class="rating-bars" aria-label="Rating breakdown">{"".join(rows)}</ul>'
        topics = ""
        if studio.get("review_topics"):
            topics = ('<h3>Customers mention</h3><div class="tags">'
                      + "".join(f'<span class="tag">{esc(t)}</span>' for t in studio["review_topics"])
                      + '</div><p class="note">Topics Google surfaces from customer reviews.</p>')
        read = ""
        return f"""<section class="section-block" id="reviews"><h2>Reviews</h2>
<div class="review-summary"><div class="review-score"><b>{float(rating):.1f}</b>{stars(rating)}<span class="muted">{comma(int(count))} Google {noun}</span></div>{bars}</div>
{topics}{read}
<p class="note">Rating and counts come from Google. Individual review text isn't copied here.</p></section>"""

    def map_section(self, studio: dict) -> str:
        lat, lon = studio["latitude"], studio["longitude"]
        d = 0.006
        bbox = f"{lon - d:.5f}%2C{lat - d:.5f}%2C{lon + d:.5f}%2C{lat + d:.5f}"
        src = f"https://www.openstreetmap.org/export/embed.html?bbox={bbox}&amp;layer=mapnik&amp;marker={lat:.6f}%2C{lon:.6f}"
        big = f"https://www.openstreetmap.org/?mlat={lat:.6f}&amp;mlon={lon:.6f}#map=16/{lat:.5f}/{lon:.5f}"
        addr = esc(studio.get("address") or "")
        return f"""<section class="section-block" id="map"><h2>Location</h2>
<p>{addr}</p>
<iframe class="map" title="Map of {esc(studio["name"])}" loading="lazy" referrerpolicy="no-referrer" src="{src}" width="600" height="320"></iframe>
<p class="note"><a href="{big}" rel="noopener noreferrer" target="_blank">View larger map</a> · Map data © OpenStreetMap contributors</p></section>"""

    def actions_html(self, studio: dict) -> str:
        # Phone, email, homepage, and social links stay unpublished. A booking link from the
        # listing is the one outbound URL, next to the request form.
        booking = http_url(studio.get("booking_link"))
        extra = ""
        if booking:
            extra = (
                f'<a class="btn" href="{esc(booking)}" rel="nofollow noopener noreferrer" target="_blank">'
                "Book on their site</a>"
            )
        return f'<div class="actions"><a class="btn btn-orange" href="#book">{CTA_LABEL}</a>{extra}</div>'

    def facts_html(self, studio: dict) -> str:
        info = self.info[studio["place_id"]]
        rows = []
        if studio.get("address"):
            rows.append(("Address", esc(studio["address"])))
        if studio.get("neighborhood"):
            rows.append(("Area", esc(studio["neighborhood"])))
        if studio.get("located_in"):
            rows.append(("Located in", esc(studio["located_in"])))
        if studio.get("postal_code"):
            rows.append(("ZIP", esc(studio["postal_code"])))
        if studio.get("plus_code"):
            rows.append(("Plus code", esc(studio["plus_code"])))
        rows.append(("Google profile", "Verified" if studio.get("verified") else "Not verified"))
        return "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in rows)

    def related_html(self, studio: dict, city, info: dict) -> str:
        blocks = []
        pages = self.spec_pages.get(city.slug, {})
        shown = 0
        for spec_id in info["specs"]:
            members = [s for s in self.city_specs[city.slug].get(spec_id, []) if s["place_id"] != studio["place_id"]]
            if not members or shown >= 2:
                continue
            shown += 1
            members.sort(key=lambda s: (s.get("rating") is None, -(s.get("rating") or 0), -(s.get("review_count") or 0), s["name"].lower()))
            label = si.SPEC_BY_ID[spec_id][1]
            items = "".join(
                f'<li><a href="{esc(s["url_path"])}">{esc(s["name"])}</a>'
                + (f' <span class="muted">★ {float(s["rating"]):.1f}</span>' if s.get("rating") is not None else "") + "</li>"
                for s in members[:6])
            more = ""
            if spec_id in pages:
                plural = si.SPEC_BY_ID[spec_id][3]
                more = f'<p><a href="{city.path}{si.SPEC_BY_ID[spec_id][2]}/">All {esc(plural.lower())} in {esc(city.name)} ({len(pages[spec_id])})</a></p>'
            blocks.append(f'<div><h3>More {esc(city.name)} studios for {esc(label.lower())}</h3><ul class="plain-list">{items}</ul>{more}</div>')
        near = sorted((s for s in city.studios if s["place_id"] != studio["place_id"]),
                      key=lambda s: haversine(studio["latitude"], studio["longitude"], s["latitude"], s["longitude"]))[:4]
        near_cards = ""
        if near:
            idx = {s["place_id"]: i for i, s in enumerate(city.studios)}
            near_cards = (f'<h3>Studios near {esc(studio["name"])}</h3><div class="card-grid card-grid-small">'
                          + "".join(self.studio_card(s, show_city=False, index=idx[s["place_id"]]) for s in near) + "</div>")
        links = (f'<p class="related-links"><a href="{city.path}">All photo studios in {esc(city.name)}</a> · '
                 f'<a href="/services/">Photo editing &amp; enhancement services</a> · <a href="/tx/">All Texas cities</a>'
                 f'{self.studio_blog_link(studio)}</p>')
        return f'<section class="section-block" id="related"><h2>Related studios</h2><div class="related-grid">{"".join(blocks)}</div>{near_cards}{links}</section>'

    def local_business(self, studio: dict) -> dict:
        info = self.info[studio["place_id"]]
        image = self.studio_image(studio, self.city_by_slug[studio["city_slug"]])
        city_img = self.city_image(self.city_by_slug[studio["city_slug"]])["abs"]
        images = [image["og"]["abs"], city_img] if image["own"] and "streetview" not in image["abs"] else [city_img]
        data = {
            "@context": "https://schema.org",
            "@type": ["LocalBusiness", "ProfessionalService"],
            "@id": self.abs_url(studio["url_path"]) + "#business",
            "name": studio["name"],
            "url": self.abs_url(studio["url_path"]),
            "address": {"@type": "PostalAddress", "addressLocality": studio["city"], "addressRegion": "TX", "addressCountry": "US"},
            "geo": {"@type": "GeoCoordinates", "latitude": studio["latitude"], "longitude": studio["longitude"]},
            "image": images,
            "description": info["summary"],
        }
        street = studio.get("street") or studio.get("address")
        if street:
            data["address"]["streetAddress"] = street
        if studio.get("postal_code"):
            data["address"]["postalCode"] = studio["postal_code"]
        if studio.get("rating") is not None and studio.get("review_count"):
            data["aggregateRating"] = {"@type": "AggregateRating", "ratingValue": studio["rating"],
                                        "reviewCount": studio["review_count"], "bestRating": 5, "worstRating": 1}
        spec = si.schema_hours(info["week"])
        if spec:
            data["openingHoursSpecification"] = spec
        about = studio.get("about") or {}
        amenity = [{"@type": "LocationFeatureSpecification", "name": item, "value": True}
                   for group in ("Accessibility", "Parking", "Amenities", "Children") for item in about.get(group, [])]
        if amenity:
            data["amenityFeature"] = amenity
        pay = about.get("Payments")
        if pay:
            data["paymentAccepted"] = ", ".join(pay)
        if info["specs"]:
            data["knowsAbout"] = [si.SPEC_BY_ID[k][1] for k in info["specs"]]
        return data

    def studio_title(self, studio: dict, name_counts: Counter, name_zip_counts: Counter) -> str:
        name, city = studio["name"], studio["city"]
        if name_zip_counts[(name, studio.get("postal_code"))] > 1:
            return f"{name} | {studio['address'] or studio['slug']}"
        if name_counts[name] > 1 and studio.get("postal_code"):
            return f"{name} ({studio['postal_code']}) | {city}, TX Photo Studio"
        return f"{name} | {city}, TX Photo Studio"

    def build_studio(self, studio: dict, city, title: str) -> None:
        info = self.info[studio["place_id"]]
        image = self.studio_image(studio, city)
        others = sorted((o for o in city.studios if o["place_id"] != studio["place_id"]),
                        key=lambda o: (o["name"].lower(), o["place_id"]))
        other_links = "".join(f'<li><a href="{esc(o["url_path"])}">{esc(o["name"])}</a></li>' for o in others)
        other_section = (f'<section class="section"><h2>Other studios in {esc(city.name)}</h2><ul class="link-cols">{other_links}</ul></section>'
                         if other_links else "")
        category = studio.get("category") or "Photo studio"
        crumbs = [("Home", "/"), ("Texas", "/tx/"), (city.name, city.path), (studio["name"], None)]
        rating = studio.get("rating")
        rating_line = ""
        if rating is not None:
            count = studio.get("review_count") or 0
            noun = "review" if count == 1 else "reviews"
            tail = f' <a class="muted" href="#reviews">({comma(int(count))} {noun})</a>' if count else ""
            rating_line = f'<p class="rating rating-lg">{stars(rating)} <b>{float(rating):.1f}</b>{tail}</p>'
        onerr = f"this.onerror=null;this.src='{image['fallback']}';this.width=1200;this.height=630"
        hero = (f'<figure class="featured studio-featured"><img src="{esc(image["src"])}" alt="{esc(image["alt"])}" '
                f'width="{image["width"]}" height="{image["height"]}" fetchpriority="high" decoding="async" '
                f'referrerpolicy="no-referrer" onerror="{onerr}"></figure>')
        body = f"""<div class="wrap page-head">
  {self.crumbs(crumbs)}
  <div class="studio-layout">
    <div class="studio-main">
      {hero}
      {self.badge(studio)}
      <h1>{esc(studio["name"])}</h1>
      <hr class="rule">
      <p class="lede">{esc(category)} in <a href="{city.path}">{esc(city.name)}</a>, Texas.</p>
      {rating_line}
      {self.chips_html(studio, limit=8)}
      {self.actions_html(studio)}
      <div id="owner-profile" data-path="{esc(studio["url_path"])}"></div>
      {self.glance_section(studio, info)}
      {self.checked_details_section(studio)}
      {self.website_section(info)}
      {self.studio_guide_line(studio, city)}
      <p class="summary">{esc(info["summary"])}</p>
      {self.services_section(studio, city, info)}
      {self.studio_lead_section(studio, city)}
      {self.hours_section(studio, info)}
      {self.amenities_section(studio)}
      {self.reviews_section(studio)}
      {self.map_section(studio)}
    </div>
    <aside class="panel studio-aside">
      <h2>Details</h2>
      <dl class="facts">{self.facts_html(studio)}</dl>
      <p class="note">Listing data comes from Google and the studio's website and may be out of date. <a href="/disclaimer/">About our data</a>.</p>
      <p class="claim-links"><strong>Own or manage this studio?</strong><br><a class="btn btn-small claim-cta" href="{esc(self.claim_href(studio["name"], studio["url_path"]))}" rel="nofollow">Claim this listing</a><br><a href="{esc(self.claim_href(studio["name"], studio["url_path"]))}#claim-other" rel="nofollow">Update this listing</a><br><a href="{esc(self.claim_href(studio["name"], studio["url_path"], True))}" rel="nofollow">Request removal</a></p>
    </aside>
  </div>
  {self.related_html(studio, city, info)}
  {self.cta()}
  {other_section}
  {self.nearby_html(city)}
  <p><a href="{city.path}">All photo studios in {esc(city.name)}</a></p>
</div>"""
        detail = self.details.get(studio["place_id"]) or {}
        title = detail.get("title") or title
        bits = [f"{studio['name']} is a {category.lower()} in {city.name}, Texas."]
        if detail.get("lede"):
            bits = [detail["lede"].split(". ")[0].rstrip(".") + "."]
        if studio.get("rating") is not None and studio.get("review_count"):
            bits.append(f"Rated {float(studio['rating']):.1f} from {int(studio['review_count'])} reviews.")
        labels = [si.SPEC_BY_ID[k][1] for k in list(info["specs"])[:3]]
        if labels:
            bits.append("Specialties: " + ", ".join(labels) + ".")
        if studio.get("address"):
            bits.append(studio["address"] + ".")
        self.write_page(studio["url_path"], self.layout(
            title, " ".join(bits), studio["url_path"], body, "",
            [self.breadcrumb_schema(crumbs, studio["url_path"]), self.local_business(studio)],
            image=image["og"] | {"src": image["og"].get("abs")}, directory=True,
            extra_head='<script src="/assets/claimed.js" defer></script>'))

    def build_studios(self) -> None:
        self.prepare_directory()
        for city in self.by_name:
            name_counts = Counter(s["name"] for s in city.studios)
            name_zip_counts = Counter((s["name"], s.get("postal_code")) for s in city.studios)
            self.build_city(city)
            for studio in city.studios:
                self.build_studio(studio, city, self.studio_title(studio, name_counts, name_zip_counts))
