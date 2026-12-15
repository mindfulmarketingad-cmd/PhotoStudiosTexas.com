"""Search-first layout, ported from the GolfSimulatorsNearMe.com format in this site's own theme.

Adds: a Google-style homepage search with a "near you" carousel, a /map/ split view,
a /search/ results page (noindex), a list-and-map browser for city hubs and ranked
city guides, a restyled studio page head, and a light/dark theme switch.
Everything is static HTML plus plain JavaScript; the data ships as /assets/places.json.
"""

from __future__ import annotations

import hashlib
import html
import json
import math
from pathlib import Path

import studio_info as si
from lead_form import CTA_LABEL

ROOT = Path(__file__).resolve().parents[1]
PHOTO_PREFIX = "https://lh3.googleusercontent.com/"
PHOTO_SUFFIX = "=w800-h500-k-no"
ASSET_FILES = ("gstyle.css", "gstyle.js", "gmap.js", "gsearch.js")


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def comma(value: int) -> str:
    return f"{int(value):,}"


def http_url(value):
    if not value:
        return None
    value = str(value).strip()
    return value if value.startswith(("http://", "https://")) else None


def haversine(lat1, lon1, lat2, lon2) -> float:
    r = 3958.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def asset_version() -> str:
    digest = hashlib.sha1()
    for name in ASSET_FILES:
        path = ROOT / "assets" / name
        if path.is_file():
            digest.update(path.read_bytes())
    return digest.hexdigest()[:10]


VERSION = asset_version()

THEME_SCRIPT = (
    "<script>(function(){try{var t=localStorage.getItem('pst-theme');"
    "if(t!=='light'&&t!=='dark'){t=window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';}"
    "document.documentElement.setAttribute('data-theme',t);}catch(e){}})();</script>"
)

ICON_SEARCH = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-3.6-3.6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
ICON_LOCATE = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
ICON_PIN = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" focusable="false"><path d="M12 22s7-6.2 7-12a7 7 0 1 0-14 0c0 5.8 7 12 7 12z" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="10" r="2.5" fill="currentColor"/></svg>'
ICON_DIR = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" focusable="false"><path d="M12 2l10 10-10 10L2 12z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M9 13v-2h5l-1.5-1.5M14 11l-1.5 1.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ICON_CHECK = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" focusable="false"><path d="M5 12.5l4.2 4.2L19 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ICON_MOON = '<svg class="ico-moon" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z" fill="currentColor"/></svg>'
ICON_SUN = '<svg class="ico-sun" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="4.5" fill="currentColor"/><path d="M12 1.5v3M12 19.5v3M1.5 12h3M19.5 12h3M4.6 4.6l2.1 2.1M17.3 17.3l2.1 2.1M4.6 19.4l2.1-2.1M17.3 6.7l2.1-2.1" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
ICON_STAR = '<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true" focusable="false"><path d="M12 2.8l2.8 5.9 6.4.8-4.7 4.4 1.2 6.4L12 17.2l-5.7 3.1 1.2-6.4-4.7-4.4 6.4-.8z" fill="currentColor"/></svg>'

HOME_CHIPS = [
    ("Photo studios near me", "photo studios near me"),
    ("Headshots", "headshots near me"),
    ("Studio rental", "studio rental near me"),
    ("Newborn & baby", "newborn photos near me"),
    ("Self photo studios", "self photo studio near me"),
    ("Open now", "photo studios open now near me"),
    ("Top rated in Houston", "best photo studios in Houston"),
    ("Dallas", "photo studios in Dallas"),
]


def directions_url(studio: dict) -> str:
    url = (f"https://www.google.com/maps/dir/?api=1&destination={studio['latitude']:.6f}%2C{studio['longitude']:.6f}")
    if studio.get("place_id"):
        url += f"&destination_place_id={studio['place_id']}"
    return url


class GStyleMixin:
    """Needs Site attributes from build.py and DirectoryMixin/ExtrasMixin helpers."""

    # ------------------------------------------------------------ head and header bits
    def gstyle_head(self) -> str:
        return (f'{THEME_SCRIPT}\n<meta name="color-scheme" content="light dark">\n'
                f'<link rel="stylesheet" href="/assets/gstyle.css?v={VERSION}">\n'
                f'<script src="/assets/gstyle.js?v={VERSION}" defer></script>\n')

    @staticmethod
    def theme_toggle() -> str:
        return (f'<button type="button" class="theme-toggle" data-theme-toggle aria-label="Switch to dark mode" '
                f'title="Switch light or dark mode">{ICON_MOON}{ICON_SUN}</button>')

    # ------------------------------------------------------------ data
    def place_rows(self, dicts: dict) -> list[list]:
        """Compact rows. Repeated strings (hours, category, time zone) go into lookup lists."""
        self.prepare_directory()
        city_idx = {city.slug: i for i, city in enumerate(self.by_name)}
        tag_idx = {t: i for i, t in enumerate(dicts["tagIds"])}

        def ref(kind: str, value: str) -> int:
            table = dicts[kind]
            if value not in dicts["_" + kind]:
                dicts["_" + kind][value] = len(table)
                table.append(value)
            return dicts["_" + kind][value]

        rows = []
        for s in self.studios:
            info = self.info[s["place_id"]]
            rating = s.get("rating")
            photo = http_url(s.get("photo")) or ""
            if "streetview" in photo or "googleapis.com" in photo:
                photo = ""  # street view frames: the monogram reads better at thumbnail size
            elif photo.startswith(PHOTO_PREFIX) and photo.endswith(PHOTO_SUFFIX):
                photo = "~" + photo[len(PHOTO_PREFIX):-len(PHOTO_SUFFIX)]
            if photo:
                dicts["photos"].setdefault(s["city_slug"], {})[s["slug"]] = photo
            rows.append([
                s["name"], s["slug"], city_idx[s["city_slug"]],
                round(s["latitude"], 5), round(s["longitude"], 5),
                float(rating) if rating is not None else 0, int(s.get("review_count") or 0),
                1 if photo else 0, [tag_idx[t] for t in self.tag_ids(s)],
                ref("hours", info["hours_attr"]), ref("tz", s.get("time_zone") or "America/Chicago"),
                s.get("street") or s.get("address") or "", ref("cats", s.get("category") or "Photo studio"),
                0 if s.get("business_status") == "OPERATIONAL" else 1,
                round(self.rank_score(s), 3), s.get("postal_code") or "",
            ])
        return rows

    def write_places(self) -> None:
        self.prepare_directory()
        tags = {}
        for sid, label, *_rest in si.SPECIALTIES:
            tags[sid] = label
        for key, label in si.FEATURES:
            tags[f"f-{key}"] = label
        cities = []
        for city in self.by_name:
            cities.append([city.name, city.slug, city.path, round(city.latitude, 4), round(city.longitude, 4),
                           city.count, self.blog_path(city) if self.has_blog(city) else ""])
        spec_slugs = {sid: item[2] for sid, item in si.SPEC_BY_ID.items()}
        spec_pages = {city.slug: sorted(self.spec_pages.get(city.slug, {}).keys()) for city in self.by_name}
        from guides import GUIDE_DEFS
        guides = [[g["title"], self.guide_path(g)] for g in GUIDE_DEFS]
        guides += [[self.blog_title(c), self.blog_path(c)] for c in self.blog_cities]
        dicts = {"photos": {}, "tagIds": list(tags), "hours": [], "_hours": {}, "tz": [], "_tz": {}, "cats": [], "_cats": {}}
        rows = self.place_rows(dicts)
        payload = {"v": VERSION, "tags": tags, "tagIds": dicts["tagIds"], "hours": dicts["hours"], "tz": dicts["tz"],
                   "cats": dicts["cats"], "photo": [PHOTO_PREFIX, PHOTO_SUFFIX], "specSlugs": spec_slugs,
                   "specPages": spec_pages, "cities": cities, "guides": guides, "s": rows}
        out = ROOT / "dist" / "assets" / "places.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        photo_dir = out.parent / "photos"
        photo_dir.mkdir(parents=True, exist_ok=True)
        for city_slug, photos in dicts["photos"].items():
            (photo_dir / f"{city_slug}.json").write_text(
                json.dumps(photos, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        out.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        for name in ASSET_FILES:
            src = ROOT / "assets" / name
            if src.is_file():
                (ROOT / "dist" / "assets" / name).write_bytes(src.read_bytes())

    # ------------------------------------------------------------ shared pieces
    def gsearch_form(self, value: str = "", size: str = "lg", autofocus: bool = False) -> str:
        af = " autofocus" if autofocus else ""
        return f"""<form class="gsearch gsearch-{size}" action="/search/" method="get" role="search" data-gsearch>
  <div class="gsearch-box">
    <span class="gsearch-ico">{ICON_SEARCH}</span>
    <label class="visually-hidden" for="gq-{size}">Search photo studios, cities, or services</label>
    <input id="gq-{size}" name="q" type="search" value="{esc(value)}" placeholder="Search studios, cities, or services like headshots" autocomplete="off" spellcheck="false" role="combobox" aria-expanded="false" aria-autocomplete="list" aria-controls="gsug-{size}"{af}>
    <button type="button" class="gsearch-locate" data-locate aria-label="Find photo studios near me" title="Studios near me">{ICON_LOCATE}</button>
  </div>
  <ul class="gsug" id="gsug-{size}" role="listbox" aria-label="Suggestions" hidden></ul>
</form>"""

    def nc_card(self, studio: dict) -> str:
        info = self.info[studio["place_id"]]
        photo = http_url(studio.get("photo"))
        img = (f'<img src="{esc(photo)}" alt="" width="320" height="200" loading="lazy" decoding="async" '
               f'referrerpolicy="no-referrer" onerror="this.remove()">') if photo else ""
        rating = studio.get("rating")
        rate = ""
        if rating is not None:
            rate = (f'<span class="nc-rate"><span class="nc-star">{ICON_STAR}</span><b>{float(rating):.1f}</b>'
                    f' <span class="muted">({comma(int(studio.get("review_count") or 0))})</span></span>')
        hours = f' data-hours="{esc(info["hours_attr"])}"' if info["hours_attr"] else ""
        return (f'<li><a class="nc-card" href="{esc(studio["url_path"])}"{hours}>'
                f'<span class="nc-thumb"><span class="nc-mono" aria-hidden="true">{esc(self._initials(studio["name"]))}</span>{img}</span>'
                f'<span class="nc-body"><span class="nc-name">{esc(studio["name"])}</span>'
                f'<span class="nc-loc muted">{esc(studio["city"])}, TX</span>{rate}'
                f'<span class="nc-open" hidden></span></span></a></li>')

    @staticmethod
    def _initials(name: str) -> str:
        words = [w for w in name.replace("&", " ").split() if w[:1].isalnum()]
        return "".join(w[0] for w in words[:2]).upper() or "PS"

    # ------------------------------------------------------------ homepage top
    def home_search_html(self) -> str:
        studio_count, city_count = len(self.studios), len(self.cities)
        chips = "".join(
            f'<a class="ghome-chip" href="/search/?q={esc(q.replace(" ", "+"))}">{esc(label)}</a>'
            for label, q in HOME_CHIPS)
        cards = "".join(self.nc_card(s) for s in self.featured)
        return f"""<section class="ghome">
  <div class="wrap ghome-mid">
    <p class="eyebrow ghome-eyebrow"><a href="/tx/">Texas directory</a></p>
    <h1>Find the Best Photo Studios in Texas</h1>
    <p class="ghome-sub">{comma(studio_count)} photography studios across {comma(city_count)} Texas cities, with ratings, hours, and a map.</p>
    {self.gsearch_form("", "lg")}
    <div class="ghome-btns">
      <button type="button" class="btn btn-orange" data-gsubmit>Search Studios</button>
      <button type="button" class="btn ghome-lucky" data-lucky>I'm Feeling Lucky</button>
      <a class="btn ghome-maplink" href="/map/">Open the map</a>
    </div>
    <div class="ghome-chips" aria-label="Popular searches">{chips}</div>
  </div>
</section>
<section class="nc" data-nc aria-labelledby="nc-title">
  <div class="wrap">
    <div class="nc-head">
      <h2 id="nc-title" data-nc-title>Top-rated photo studios in Texas</h2>
      <p class="nc-note muted" data-nc-note>Sorted by rating and review count. Allow location to see studios near you.</p>
      <div class="nc-arrows">
        <button type="button" class="nc-arrow" data-nc-prev aria-label="Previous studios">‹</button>
        <button type="button" class="nc-arrow" data-nc-next aria-label="Next studios">›</button>
      </div>
    </div>
    <ul class="nc-track" data-nc-track>{cards}</ul>
    <p class="nc-more"><a href="/map/" data-nc-map>See every studio on the map</a> · <a href="/cities/">All cities</a></p>
  </div>
</section>"""

    # ------------------------------------------------------------ /map/
    def build_map_page(self) -> None:
        path = "/map/"
        top = "".join(f'<a class="chip" href="{c.path}">{esc(c.name)} <span class="muted">{c.count}</span></a>'
                      for c in self.by_count[:16])
        body = f"""<div class="gm" data-gmap>
  <aside class="gm-panel" aria-label="Photo studios in the map area">
    <div class="gm-panel-head">
      <h1 class="gm-title">Photo studio map of Texas</h1>
      {self.gsearch_form("", "sm")}
      <div class="gm-bar">
        <p class="gm-count" data-gm-count aria-live="polite">Loading studios…</p>
        <label class="gm-sort">Sort by <select data-gm-sort><option value="best">Best match</option><option value="distance">Distance</option><option value="rating">Rating</option><option value="reviews">Most reviews</option></select></label>
        <button type="button" class="gm-share" data-gm-share>Share</button>
      </div>
    </div>
    <ol class="gm-list" data-gm-list></ol>
    <label class="gm-follow"><input type="checkbox" data-gm-follow checked> Update results when map moves</label>
  </aside>
  <div class="gm-map">
    <div class="gm-canvas" data-gm-canvas role="region" aria-label="Map of photo studios"></div>
    <div class="gm-chips" role="group" aria-label="Filters">
      <button type="button" class="gm-chip" data-gm-chip="r4" aria-pressed="false">Rating 4+</button>
      <button type="button" class="gm-chip" data-gm-chip="open" aria-pressed="false">Open now</button>
      <label class="gm-chip gm-chip-select"><span class="visually-hidden">All filters</span><select data-gm-tag><option value="">All filters</option></select></label>
    </div>
    <button type="button" class="gm-locate" data-gm-locate aria-label="Show studios near my location" title="Near me">{ICON_LOCATE}</button>
    <button type="button" class="gm-collapse" data-gm-collapse aria-label="Hide the results list" aria-expanded="true">‹</button>
  </div>
</div>
<section class="section gm-seo"><div class="wrap">
  <h2>Every photo studio in our Texas directory, on one map</h2>
  <p>The map shows all {comma(len(self.studios))} photo studios across {comma(len(self.cities))} Texas cities. Move or zoom the map and the list updates to the studios in view. Filter by rating, open now, or a service like headshots, newborn sessions, or studio rental, then open a studio for hours, details, and a booking request.</p>
  <h3>Largest cities</h3>
  <div class="chips">{top}</div>
  <p><a href="/cities/">All Texas cities A to Z</a> · <a href="/blog/">Best studios by city</a></p>
</div></section>"""
        schema = {"@context": "https://schema.org", "@type": "WebPage", "name": "Photo studio map of Texas",
                  "url": self.abs_url(path),
                  "description": f"Interactive map of {len(self.studios)} photo studios in Texas."}
        extra = f'<script src="/assets/gmap.js?v={VERSION}" defer></script>\n'
        self.write_page(path, self.layout(
            "Photo Studio Map of Texas | PhotoStudiosTexas.com",
            f"Map of {comma(len(self.studios))} photo studios across Texas. Filter by rating, open now, and services, and see the studios near you.",
            path, body, "map", [schema], extra_head=extra, body_class="page-map"))

    # ------------------------------------------------------------ /search/
    def build_search_page(self) -> None:
        path = "/search/"
        body = f"""<div class="gs" data-gs>
  <div class="gs-top"><div class="wrap gs-top-inner">
    {self.gsearch_form("", "md")}
    <nav class="gs-tabs" aria-label="Result types" data-gs-tabs>
      <a href="/search/" data-tab="all" aria-current="page">All</a>
      <a href="/search/?tab=images" data-tab="images">Images</a>
      <a href="/map/" data-tab="maps">Maps</a>
      <a href="/search/?tab=guides" data-tab="guides">Guides</a>
    </nav>
  </div></div>
  <div class="wrap gs-body">
    <p class="gs-fix" data-gs-fix hidden></p>
    <div class="gs-tools">
      <p class="gs-about muted" data-gs-about>Loading results…</p>
      <div class="gs-filters" data-gs-filters role="group" aria-label="Filters"></div>
      <label class="gs-sort">Sort <select data-gs-sort><option value="best">Best match</option><option value="distance">Distance</option><option value="rating">Rating</option><option value="reviews">Most reviews</option></select></label>
    </div>
    <h1 class="visually-hidden" data-gs-h1>Search photo studios in Texas</h1>
    <section class="gp" data-gs-places hidden aria-labelledby="gp-title">
      <div class="gp-head"><h2 id="gp-title">Places</h2></div>
      <div class="gp-grid">
        <ol class="gp-list" data-gp-list></ol>
        <div class="gp-map"><div class="gp-map-canvas" data-gp-canvas></div><a class="gp-mapbtn btn" data-gp-open href="/map/">Open in Maps</a></div>
      </div>
      <a class="gp-more" data-gp-more href="/map/">More places →</a>
    </section>
    <ol class="gs-results" data-gs-results></ol>
    <div class="gs-images" data-gs-images hidden></div>
    <nav class="gs-pager" data-gs-pager hidden></nav>
    <noscript><p>Search runs in your browser. Browse <a href="/cities/">all Texas cities</a> or the <a href="/map/">studio map</a>.</p></noscript>
  </div>
</div>"""
        doc = self.layout("Search Photo Studios in Texas | PhotoStudiosTexas.com",
                          "Search photo studios across Texas by city, ZIP code, or service.",
                          path, body, "", [], robots="noindex,follow",
                          extra_head=f'<script src="/assets/gsearch.js?v={VERSION}" defer></script>\n',
                          body_class="page-search")
        self._write_unlisted(path, doc)

    # ------------------------------------------------------------ list + map browser
    def browser_row(self, studio: dict, rank: int | None = None) -> str:
        info = self.info[studio["place_id"]]
        tags = self.tag_ids(studio)
        spec = next((t for t in tags if not t.startswith("f-")), "")
        pill = f'<span class="lb-pill">{esc(self.tag_label(spec))}</span>' if spec else ""
        rank_html = f'<span class="lb-rank">#{rank}</span>' if rank else ""
        rating = studio.get("rating")
        rate = ""
        if rating is not None:
            rate = (f'<p class="lb-rate"><span class="nc-star">{ICON_STAR}</span><b>{float(rating):.1f}</b> '
                    f'<span class="muted">({comma(int(studio.get("review_count") or 0))})</span></p>')
        else:
            rate = '<p class="lb-rate muted">No reviews yet</p>'
        closed = '<span class="lb-closed">Temporarily closed</span>' if studio.get("business_status") == "CLOSED_TEMPORARILY" else ""
        chips = "".join(f'<span>{esc(self.tag_label(t))}</span>' for t in tags[:4])
        chips_html = f'<p class="lb-tags">{chips}</p>' if chips else ""
        photo = http_url(studio.get("photo"))
        thumb = (f'<a class="lb-thumb" href="{esc(studio["url_path"])}" tabindex="-1" aria-hidden="true">'
                 f'<span class="nc-mono">{esc(self._initials(studio["name"]))}</span>'
                 + (f'<img src="{esc(photo)}" alt="" width="160" height="120" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="this.remove()">' if photo else "")
                 + "</a>")
        attrs = (f'data-lat="{studio["latitude"]:.5f}" data-lng="{studio["longitude"]:.5f}" '
                 f'data-rating="{float(rating or 0):.1f}" data-reviews="{int(studio.get("review_count") or 0)}" '
                 f'data-tags="{esc(" ".join(tags))}" data-score="{self.rank_score(studio):.3f}"')
        if info["hours_attr"]:
            attrs += f' data-hours="{esc(info["hours_attr"])}" data-tz="{esc(studio.get("time_zone") or "America/Chicago")}"'
        if rank:
            attrs += f' data-rank="{rank}"'
        return f"""<li class="lb-row" {attrs} data-name="{esc(studio["name"])}" data-url="{esc(studio["url_path"])}">
  <div class="lb-main">
    <div class="lb-top">{rank_html}{pill}<span class="lb-open" hidden></span>{closed}{rate}</div>
    <h3 class="lb-name"><a href="{esc(studio["url_path"])}">{esc(studio["name"])}</a></h3>
    <p class="lb-addr">{ICON_PIN}{esc(studio.get("address") or studio["city"] + ", TX")}</p>
    {chips_html}
    <p class="lb-acts"><a href="{esc(studio["url_path"])}">Hours &amp; full details →</a><a href="{esc(studio["url_path"])}#book">Request booking</a><a href="{esc(directions_url(studio))}" target="_blank" rel="noopener noreferrer nofollow">Directions</a></p>
  </div>
  {thumb}
</li>"""

    def list_browser(self, studios: list[dict], *, label: str, ranked: bool, more_href: str = "",
                     more_label: str = "", show: int = 0) -> str:
        counts: dict[str, int] = {}
        for s in studios:
            for t in self.tag_ids(s):
                counts[t] = counts.get(t, 0) + 1
        order = {item[0]: i for i, item in enumerate(si.SPECIALTIES)}
        tags = sorted(counts, key=lambda t: (-counts[t], order.get(t, 99), t))[:12]
        chips = "".join(
            f'<button type="button" class="lb-chip" data-lb-tag="{esc(t)}" aria-pressed="false">{esc(self.tag_label(t))} <span>{counts[t]}</span></button>'
            for t in tags)
        rows = "".join(self.browser_row(s, i + 1 if ranked else None) for i, s in enumerate(studios))
        more = f'<p class="lb-more"><a class="btn" href="{more_href}">{esc(more_label)}</a></p>' if more_href else ""
        sort_first = '<option value="rank">Ranked</option>' if ranked else '<option value="best">Featured &amp; popular</option>'
        return f"""<div class="lb" data-lb data-show="{show}">
  <div class="lb-tools">
    <div class="lb-chips" role="group" aria-label="Filter {esc(label)}">
      <button type="button" class="lb-chip lb-chip-open" data-lb-open aria-pressed="false"><i aria-hidden="true"></i>Open now</button>{chips}
    </div>
    <div class="lb-bar"><p class="lb-count" data-lb-count aria-live="polite">Showing {len(studios)} {esc(label)}</p>
      <label class="lb-sort">Sort <select data-lb-sort>{sort_first}<option value="rating">Rating</option><option value="reviews">Reviews</option><option value="distance">Distance</option></select></label></div>
  </div>
  <div class="lb-split">
    <ol class="lb-list" data-lb-list>{rows}</ol>
    <div class="lb-mapcol"><div class="lb-map" data-lb-map role="region" aria-label="Map of {esc(label)}"></div>
      <p class="lb-map-note muted">Click a pin for hours and directions. <a href="/map/">Open the full map</a></p></div>
  </div>
  <p class="lb-none" data-lb-none hidden>No studios match those filters. <button type="button" class="link-btn" data-lb-reset>Clear filters</button></p>
  {more}
</div>"""

    def city_stat_chips(self, studios: list[dict]) -> str:
        rated = [s for s in studios if s.get("rating") is not None and s.get("review_count")]
        items = [(comma(len(studios)), "studios")]
        if rated:
            avg = sum(float(s["rating"]) for s in rated) / len(rated)
            items.append((f"{avg:.1f}", "average rating"))
            items.append((comma(sum(int(s["review_count"]) for s in rated)), "reviews"))
        with_hours = sum(1 for s in studios if self.info[s["place_id"]]["hours_attr"])
        if with_hours:
            items.append((comma(with_hours), "list hours"))
        return self.stat_chips(items)

    @staticmethod
    def stat_chips(items: list[tuple[str, str]]) -> str:
        return '<div class="lb-stats">' + "".join(f'<span><strong>{esc(v)}</strong> {esc(k)}</span>' for v, k in items) + "</div>"

    # ------------------------------------------------------------ studio page head
    def studio_head_html(self, studio: dict, city, image: dict, rating_line: str, crumbs_html: str) -> str:
        info = self.info[studio["place_id"]]
        category = studio.get("category") or "Photo studio"
        hours = (f' data-hours="{esc(info["hours_attr"])}" data-tz="{esc(studio.get("time_zone") or "America/Chicago")}"'
                 if info["hours_attr"] else "")
        closed = studio.get("business_status") == "CLOSED_TEMPORARILY"
        status_pill = ('<span class="sp-pill sp-closed">Temporarily closed</span>' if closed
                       else f'<span class="sp-pill sp-open" data-open-pill{hours} hidden></span>')
        booking = http_url(studio.get("booking_link"))
        buttons = [f'<a class="btn btn-orange" href="#book">{CTA_LABEL}</a>',
                   f'<a class="btn sp-btn" href="{esc(directions_url(studio))}" target="_blank" rel="noopener noreferrer nofollow">{ICON_DIR} Get Directions</a>']
        if booking:
            buttons.append(f'<a class="btn sp-btn" href="{esc(booking)}" rel="nofollow noopener noreferrer" target="_blank">Book on their site</a>')
        buttons.append(f'<a class="btn sp-btn" href="/map/?focus={esc(studio["slug"])}&amp;city={esc(city.slug)}">View on map</a>')
        onerr = f"this.onerror=null;this.src='{image['fallback']}';this.width=1200;this.height=630"
        return f"""<div class="sp-head">
  {crumbs_html}
  <p class="sp-pills"><span class="sp-pill sp-type">{esc(category)}</span>{status_pill}</p>
  <h1>{esc(studio["name"])}</h1>
  <p class="sp-addr">{ICON_PIN}<span>{esc(studio.get("address") or city.name + ", TX")}</span></p>
  {rating_line}
  <div class="sp-actions">{"".join(buttons)}</div>
</div>
<figure class="sp-photo"><img src="{esc(image["src"])}" alt="{esc(image["alt"])}" width="{image["width"]}" height="{image["height"]}" fetchpriority="high" decoding="async" referrerpolicy="no-referrer" onerror="{onerr}">
<figcaption class="muted">{"Photo from the studio's public Google listing" if image.get("own") else "Illustration: " + esc(city.name) + ", Texas"}</figcaption></figure>"""

    def features_card(self, studio: dict) -> str:
        tags = self.tag_ids(studio)
        items = [self.tag_label(t) for t in tags]
        for _group, values in si.amenity_groups(studio):
            for value in values:
                if value not in items:
                    items.append(value)
        if not items:
            return ""
        lis = "".join(f'<li>{ICON_CHECK}<span>{esc(i)}</span></li>' for i in items[:18])
        return f"""<section class="sp-card sp-features"><h2>Confirmed services &amp; amenities</h2>
<ul class="sp-checks">{lis}</ul>
<p class="note">From the studio's Google listing and its own website. Confirm with the studio before you book.</p></section>"""

    def studio_side_html(self, studio: dict, city) -> str:
        near = []
        for other in self.studios:
            if other["place_id"] == studio["place_id"] or other.get("business_status") != "OPERATIONAL":
                continue
            miles = haversine(studio["latitude"], studio["longitude"], other["latitude"], other["longitude"])
            near.append((miles, other))
        near.sort(key=lambda item: (item[0], item[1]["name"].lower()))
        rows = []
        for miles, other in near[:6]:
            rate = f' · ★ {float(other["rating"]):.1f}' if other.get("rating") is not None else ""
            rows.append(f'<li><a href="{esc(other["url_path"])}">{esc(other["name"])}</a>'
                        f'<span class="muted">{miles:.1f} mi · {esc(other["city"])}{rate}</span></li>')
        pins = [{"lat": round(studio["latitude"], 5), "lng": round(studio["longitude"], 5), "name": studio["name"], "url": studio["url_path"], "main": 1}]
        for _miles, other in near[:6]:
            pins.append({"lat": round(other["latitude"], 5), "lng": round(other["longitude"], 5), "name": other["name"], "url": other["url_path"]})
        pin_json = esc(json.dumps(pins, ensure_ascii=False, separators=(",", ":")))
        return f"""<section class="sp-card sp-minimap"><h2>Location</h2>
<div class="sp-map" data-minimap="{pin_json}" role="region" aria-label="Map of {esc(studio["name"])} and nearby studios"></div>
<p class="sp-map-links"><a href="/map/?focus={esc(studio["slug"])}&amp;city={esc(city.slug)}">Open the full map</a> · <a href="{esc(directions_url(studio))}" target="_blank" rel="noopener noreferrer nofollow">Directions</a></p></section>
<section class="sp-card sp-nearby"><h2>Nearby photo studios</h2>
<ul class="sp-near">{"".join(rows)}</ul>
<p><a href="{city.path}">All photo studios in {esc(city.name)}</a> · <a href="/search/?q={esc(city.name.replace(" ", "+"))}">Search {esc(city.name)}</a></p></section>"""
