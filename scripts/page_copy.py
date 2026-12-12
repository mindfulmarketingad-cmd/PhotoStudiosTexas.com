"""Data-driven copy for city, specialty, and studio pages. Stdlib only.

Every sentence is assembled from fields already on the studio record, the
website-enrichment descriptions, or prices explicitly stated on a studio's
own site. Nothing here invents a rating, hour, review, or price.
"""

from __future__ import annotations

import hashlib
import html
import re

import studio_info as si
from lead_form import scrub_contact

# Cities that draw search traffic even with fewer than 10 listings.
EXTRA_CITY_SLUGS = {"southlake", "denton", "carrollton", "montgomery"}
RICH_MIN = 10

_JUNK = re.compile(
    r"coming soon|domain (?:is )?(?:for sale|expired|listed)|marketplace listing|"
    r"money-back guarantee|powered by smugmug|adobe portfolio|just a moment|"
    r"access denied|lorem ipsum|enable javascript|under construction|"
    r"this (?:website|site) (?:is|uses)|all rights reserved|cookie (?:policy|consent)|"
    r"skip to (?:main )?content|privacy policy|wordpress|woocommerce|"
    r"page (?:isn.t|not) found|buy this domain|godaddy|click here|"
    r"follow us on|hand-picked pros|quality guaranteed|book in 60|"
    r"\bfiverr\b|default (?:web ?site|page)|account suspended|parked domain",
    re.I,
)
_PRICE_JUNK = re.compile(
    r"domain|for sale|money-back|marketplace listing|lululemon|michael kors|\bnike\b|"
    r"ralph lauren|clothing|shoes|apparel|gift card|promo only|coupon|add to cart|"
    r"free shipping|hand-picked|quality guaranteed|book in 60|under construction|"
    r"\bfiverr\b",
    re.I,
)
_HOURLY = re.compile(r"/\s*(?:hr|hour)\b|per hour|an hour|\bhourly\b", re.I)
_SESSION = re.compile(
    r"session|package|collection|headshot|boudoir|portrait|mini\b|sitting|"
    r"\binvestment\b|starting|starts at|flat rate|\brate is\b|\brate of\b",
    re.I,
)
_FROM = re.compile(r"\bfrom\b|\bstarting\b|\bstarts\b|\bflat\b", re.I)
_WEDDING = re.compile(r"\bwedding", re.I)
_MONEY = re.compile(r"\$\s?(\d{1,3}(?:,\d{3})*|\d+)(?:\.\d{2})?")


def esc(value) -> str:
    return "" if value is None else html.escape(str(value), quote=True)


def comma(value: int) -> str:
    return f"{value:,}"


def seed_for(*parts: str) -> int:
    digest = hashlib.md5("|".join(parts).encode("utf-8")).hexdigest()
    return int(digest[:8], 16)


def pick(options: list[str], seed: int, salt: int) -> str:
    return options[(seed // salt) % len(options)]


def join_list(items: list[str]) -> str:
    items = [item for item in items if item]
    if len(items) <= 1:
        return "".join(items)
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + f", and {items[-1]}"


def studio_noun(count: int, singular: str = "photo studio", plural: str = "photo studios") -> str:
    return f"{comma(count)} {singular if count == 1 else plural}"


def _cap(text: str) -> str:
    return text[:1].upper() + text[1:] if text else text


def is_rich_city(city) -> bool:
    return city.count >= RICH_MIN or city.slug in EXTRA_CITY_SLUGS


def clean_website_description(text: str, title: str = "") -> str:
    """Keep a short quote from a studio's own meta description, or return ''."""
    raw = re.sub(r"\s+", " ", (text or "").replace("\xa0", " ")).strip()
    if not raw or _JUNK.search(raw):
        return ""
    cleaned = scrub_contact(raw)
    cleaned = re.sub(r"(?:\s*\|\s*){2,}", " | ", cleaned)
    cleaned = re.sub(r"^\s*schedule your appointment online\s*", "", cleaned, flags=re.I)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" ,;|-")
    if not cleaned or _JUNK.search(cleaned):
        return ""
    if title:
        desc_key = re.sub(r"[^a-z0-9]", "", cleaned.lower())
        title_key = re.sub(r"[^a-z0-9]", "", title.lower())
        if desc_key and title_key and (desc_key in title_key or title_key in desc_key) and len(desc_key) < 60:
            return ""
    sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", cleaned) if part.strip()]
    kept = []
    for sentence in sentences:
        if _JUNK.search(sentence):
            continue
        letters = len(re.findall(r"[A-Za-z]", sentence))
        if letters < 25:
            continue
        if re.search(r"\b(?:at|visit|www|http)\s*[.,]?\s*$", sentence, re.I):
            continue
        kept.append(sentence)
        if len(kept) == 3:
            break
    if not kept:
        letters = len(re.findall(r"[A-Za-z]", cleaned))
        if letters >= 40 and len(cleaned) <= 280 and not _JUNK.search(cleaned):
            kept = [cleaned]
    text_out = " ".join(kept).strip()
    if len(re.findall(r"[A-Za-z]", text_out)) < 40:
        return ""
    if len(text_out) > 480:
        cut = text_out[:477].rsplit(" ", 1)[0].rstrip(".,;:")
        text_out = cut + "…"
    return text_out


def _amounts(sentence: str) -> list[int]:
    found = []
    for match in _MONEY.finditer(sentence):
        found.append(int(match.group(1).replace(",", "")))
    return found


def extract_stated_prices(texts: list[str]) -> dict[str, int]:
    """Lowest clearly stated session or hourly rate in this studio's own words.

    Returns {"session": dollars} and/or {"hourly": dollars}. Ambiguous menus
    and non-photo prices are dropped.
    """
    session: list[int] = []
    hourly: list[int] = []
    for blob in texts:
        if not blob or "$" not in blob:
            continue
        chunks = re.split(r"(?<=[.!?])\s+|\n+", blob)
        for sentence in chunks:
            sentence = sentence.strip()
            if "$" not in sentence or _PRICE_JUNK.search(sentence):
                continue
            amounts = _amounts(sentence)
            if not amounts or len(amounts) > 2:
                continue
            amount = min(amounts) if _FROM.search(sentence) else amounts[0]
            if _HOURLY.search(sentence) and 15 <= amount <= 500:
                hourly.append(amount)
                continue
            if _WEDDING.search(sentence):
                continue
            if _SESSION.search(sentence) and 25 <= amount <= 1500:
                session.append(amount)
    out: dict[str, int] = {}
    for kind, values in (("session", session), ("hourly", hourly)):
        if not values:
            continue
        low, high = min(values), max(values)
        if high > low * 4 and high - low > 150:
            continue
        out[kind] = low
    return out


def evidence_texts(record: dict | None) -> list[str]:
    if not record or str(record.get("status")) not in {"200", "skipped-social"}:
        return []
    texts: list[str] = []
    texts.extend(record.get("snippets") or [])
    texts.extend(record.get("meta") or [])
    for page in record.get("pages") or []:
        path = (page.get("path") or "").lower()
        if re.search(r"pric|invest|package|session|book|rate|headshot|boudoir|portrait", path):
            texts.extend(page.get("snippets") or [])
            texts.extend(page.get("meta") or [])
    return [text for text in texts if text]


def hours_flags(week: dict) -> dict:
    weekend = False
    evening = False
    open_days = 0
    for day in si.DAY_ORDER:
        info = week.get(day) or {}
        spans = info.get("spans") or []
        if not spans:
            continue
        open_days += 1
        if day in {"Saturday", "Sunday"}:
            weekend = True
        if day not in {"Saturday", "Sunday"}:
            for _open, close in spans:
                if close >= 18 * 60:
                    evening = True
    return {"weekend": weekend, "evening": evening, "open_days": open_days}


def focus_phrase(spec_id: str) -> str:
    phrases = {
        "family": "family photography",
        "self-photo": "self photo sessions",
        "natural-light": "natural light sessions",
        "newborn": "newborn photography",
        "seniors": "senior portraits",
        "real-estate": "real estate photography",
        "photo-booth": "photo booths",
        "prop-rental": "photo prop rental",
        "couples": "couples sessions",
        "commercial": "commercial photography",
        "models": "model portfolios",
        "rental": "studio rental",
        "video": "video production",
        "drone": "drone photography",
        "restoration": "photo restoration",
        "classes": "photography classes",
        "passport": "passport and ID photos",
        "graduation": "graduation photos",
        "christmas": "Christmas photos",
        "quinceanera": "quinceañera photography",
        "maternity": "maternity photography",
        "pets": "pet photography",
        "events": "event photography",
        "weddings": "wedding photography",
        "prom": "prom photos",
        "portraits": "portraits",
        "headshots": "headshots",
        "boudoir": "boudoir",
    }
    if spec_id in phrases:
        return phrases[spec_id]
    return si.SPEC_BY_ID[spec_id][1].lower()


def _price_bits(price: dict, *, html_links: bool) -> tuple[str, str, bool]:
    unit = "/hr" if price["kind"] == "hourly" else ""
    noun = "hourly rate" if price["kind"] == "hourly" else "session rate"
    parts = []
    for example in price.get("examples") or []:
        amount = f"${example['amount']:,}{unit}"
        if html_links:
            who = f'<a href="{esc(example["url"])}">{esc(example["name"])}</a>'
        else:
            who = example["name"]
        parts.append(f"{who} lists {amount}")
    tight = (
        price["n"] >= 2
        and price["low_amount"] != price["high_amount"]
        and price["high_amount"] <= price["low_amount"] * 3
        and price["high_amount"] - price["low_amount"] <= 400
    )
    return noun, join_list(parts), tight


def _price_sentence(profile: dict) -> str:
    price = profile.get("price")
    if not price:
        return ""
    noun, listed, tight = _price_bits(price, html_links=True)
    unit = "/hr" if price["kind"] == "hourly" else ""
    if price["n"] == 1:
        article = "an" if noun.startswith("hourly") else "a"
        return (
            f"One studio publishes {article} {noun} on its own website: {listed}. "
            "That figure is the studio's own and may have changed."
        )
    if price["low_amount"] == price["high_amount"]:
        return (
            f"{comma(price['n'])} studios publish a {noun} of ${price['low_amount']:,}{unit} on their websites. "
            "Most listings do not state a price."
        )
    if tight:
        return (
            f"Where a studio publishes a price on its own website, stated {noun}s in this set "
            f"run from ${price['low_amount']:,}{unit} to ${price['high_amount']:,}{unit} "
            f"across {comma(price['n'])} studios ({listed}). Most listings do not publish a price."
        )
    return (
        f"{comma(price['n'])} studios publish a {noun} on their own website, for different kinds of sessions, "
        f"so the numbers are not one rate: {listed}. Most listings do not publish a price."
    )


def render_intro(profile: dict) -> str:
    """Two or three short paragraphs whose order and wording depend on the city."""
    slug = profile["slug"] + "|" + (profile.get("focus_id") or "all")
    seed = seed_for(slug)
    name = esc(profile["name"])
    pool: list[tuple[str, str]] = []

    if profile.get("focus_phrase"):
        focus_n = profile["count"]
        city_n = profile["city_count"]
        phrase = esc(profile["focus_phrase"])
        if focus_n == city_n:
            pool.append((
                "count",
                f"Every photo studio listed in {name} ({studio_noun(city_n)}) has evidence for {phrase}.",
            ))
        else:
            verb = "has" if focus_n == 1 else "have"
            verb_list = "lists" if focus_n == 1 else "list"
            pool.append((
                "count",
                pick([
                    f"{studio_noun(focus_n, 'studio', 'studios')} in {name} {verb} evidence for {phrase}, out of {studio_noun(city_n)} in the city.",
                    f"Of the {studio_noun(city_n)} in {name}, {comma(focus_n)} {verb_list} {phrase} in the listing details or on the studio's website.",
                    f"Listing evidence for {phrase} covers {comma(focus_n)} of the {studio_noun(city_n)} in {name}.",
                ], seed, 3),
            ))
    else:
        own_page = (
            f"The one photo studio in {name} has its own page here."
            if profile["count"] == 1
            else f"Each of the {studio_noun(profile['count'])} in {name} has its own page."
        )
        pool.append((
            "count",
            pick([
                f"{name} has {studio_noun(profile['count'])} in this directory.",
                f"This directory lists {studio_noun(profile['count'])} in {name}, Texas.",
                own_page,
            ], seed, 3),
        ))

    if profile["rated_count"] and profile["review_total"]:
        rated = profile["rated_count"]
        have = "has" if rated == 1 else "have"
        pool.append((
            "reviews",
            pick([
                f"{comma(rated)} of them {have} Google reviews — {comma(profile['review_total'])} in all — and the review-weighted average is {profile['weighted_avg']:.2f} stars.",
                f"Reviewed listings ({comma(rated)}) account for {comma(profile['review_total'])} Google reviews, with a review-weighted average of {profile['weighted_avg']:.2f} stars.",
                f"The review-weighted average is {profile['weighted_avg']:.2f} stars across {comma(profile['review_total'])} Google reviews on {studio_noun(rated, 'listing', 'listings')}.",
            ], seed, 5),
        ))

    if profile["top"]:
        bits = [
            f'<a href="{esc(item["url"])}">{esc(item["name"])}</a> ({float(item["rating"]):.1f} from {comma(int(item["reviews"]))} reviews)'
            for item in profile["top"][:3]
        ]
        joined = join_list(bits)
        if len(bits) == 1:
            pool.append((
                "leaders",
                pick([
                    f"The strongest review-weighted score belongs to {joined}.",
                    f"Weighted by how many reviews sit behind the stars, {joined} is first.",
                    f"Using the same review-weighted score as our city ranking guides, {joined} leads this set.",
                ], seed, 7),
            ))
        else:
            pool.append((
                "leaders",
                pick([
                    f"The strongest review-weighted scores belong to {joined}.",
                    f"Weighted by how many reviews sit behind the stars, the front of the list is {joined}.",
                    f"Using the same review-weighted score as our city ranking guides, {joined} lead this set.",
                ], seed, 7),
            ))

    if profile["specialties"]:
        parts = []
        for label, count, url in profile["specialties"][:3]:
            text = f"{esc(label.lower())} ({comma(count)})"
            parts.append(f'<a href="{esc(url)}">{text}</a>' if url else text)
        joined = join_list(parts)
        if profile.get("focus_phrase"):
            pool.append((
                "specs",
                pick([
                    f"Other services that also show up on these listings include {joined}.",
                    f"The same studios often also have evidence for {joined}.",
                    f"Alongside {esc(profile['focus_phrase'])}, the next most common evidence is {joined}.",
                ], seed, 9),
            ))
        else:
            pool.append((
                "specs",
                pick([
                    f"The specialties with the most listing evidence are {joined}.",
                    f"Services we could verify from names, Google categories, and studio websites cluster around {joined}.",
                    f"The largest specialty groups are {joined}.",
                ], seed, 9),
            ))

    if profile["with_hours"]:
        wh, we, ev = profile["with_hours"], profile["weekend"], profile["evening"]

        def weekend_clause(count: int) -> str:
            if count == 0:
                return "none are open Saturday or Sunday"
            if count == 1:
                return "1 is open Saturday or Sunday"
            return f"{comma(count)} are open Saturday or Sunday"

        def evening_clause(count: int) -> str:
            if count == 0:
                return "none close at 6 PM or later on a weekday"
            if count == 1:
                return "1 closes at 6 PM or later on a weekday"
            return f"{comma(count)} close at 6 PM or later on a weekday"

        pool.append((
            "hours",
            pick([
                f"Of the {studio_noun(wh, 'studio with published hours', 'studios with published hours')}, {weekend_clause(we)}, and {evening_clause(ev)}.",
                f"Published hours cover {studio_noun(wh, 'listing', 'listings')}. {_cap(weekend_clause(we))}, and {evening_clause(ev)}.",
                f"Hours are posted for {studio_noun(wh, 'studio', 'studios')}. {_cap(weekend_clause(we))}. {_cap(evening_clause(ev))}.",
            ], seed, 11),
        ))

    if profile["booking"]:
        booking = profile["booking"]
        pool.append((
            "booking",
            pick([
                f"{comma(booking)} {'listing includes' if booking == 1 else 'listings include'} a link to book online.",
                f"An online booking link is on the Google listing for {comma(booking)} {'studio' if booking == 1 else 'studios'}.",
                f"{comma(booking)} {'studio publishes' if booking == 1 else 'studios publish'} an online booking link. The others can be reached with the request form on their page.",
            ], seed, 13),
        ))

    neighborhoods = profile["neighborhoods"]
    zips = profile["zip_count"]
    if zips >= 2 and neighborhoods:
        names = join_list(esc(item[0]) for item in neighborhoods[:3])
        pool.append((
            "geo",
            pick([
                f"Addresses fall in {comma(zips)} ZIP codes. The neighborhoods named most often are {names}.",
                f"The listings are spread across {comma(zips)} ZIP codes, with the most in {names}.",
                f"{names} are the largest neighborhood clusters, across {comma(zips)} ZIP codes.",
            ], seed, 17),
        ))
    elif zips >= 2:
        pool.append((
            "geo",
            pick([
                f"The addresses are spread across {comma(zips)} ZIP codes.",
                f"Listings in this set sit in {comma(zips)} different ZIP codes.",
                f"There isn't a single ZIP code: the set covers {comma(zips)}.",
            ], seed, 17),
        ))
    elif neighborhoods:
        names = join_list(esc(item[0]) for item in neighborhoods[:3])
        pool.append(("geo", f"The neighborhood names that come up most often are {names}."))

    if profile["temporary"]:
        temporary = profile["temporary"]
        pool.append((
            "closed",
            f"{comma(temporary)} {'listing is' if temporary == 1 else 'listings are'} marked temporarily closed on Google, so check before you go.",
        ))

    price_sentence = _price_sentence(profile)
    if price_sentence:
        pool.append(("price", price_sentence))

    start = seed % len(pool)
    ordered = [sentence for _key, sentence in pool[start:] + pool[:start]]
    paragraphs: list[str] = []
    buffer: list[str] = []
    size = 2 + (seed % 2)
    for sentence in ordered:
        buffer.append(sentence)
        if len(buffer) >= size:
            paragraphs.append(" ".join(buffer))
            buffer = []
            size = 2 + ((seed + len(paragraphs)) % 2)
    if buffer:
        paragraphs.append(" ".join(buffer))
    return "".join(f"<p>{paragraph}</p>" for paragraph in paragraphs)


def render_meta(profile: dict) -> str:
    name = profile["name"]
    if profile.get("focus_phrase"):
        noun = "studio" if profile["count"] == 1 else "studios"
        lead = f"{comma(profile['count'])} {name}, TX {noun} with evidence for {profile['focus_phrase']}"
    else:
        lead = f"{studio_noun(profile['count'])} in {name}, TX"
    extras = []
    if profile["rated_count"] and profile["review_total"]:
        extras.append(
            f"Review-weighted average {profile['weighted_avg']:.2f} from {comma(profile['review_total'])} Google reviews"
        )
    if profile["with_hours"]:
        extras.append(
            f"{comma(profile['weekend'])} of {comma(profile['with_hours'])} studios with hours open on a weekend"
        )
    if profile["booking"]:
        extras.append(f"{comma(profile['booking'])} with an online booking link")
    if profile["top"]:
        extras.append(f"Highest review-weighted score: {profile['top'][0]['name']}")
    price = profile.get("price")
    if (
        price
        and price["n"] >= 2
        and price["low_amount"] != price["high_amount"]
        and price["high_amount"] <= price["low_amount"] * 3
        and price["high_amount"] - price["low_amount"] <= 400
    ):
        unit = "/hr" if price["kind"] == "hourly" else ""
        extras.append(
            f"Published {price['kind']} rates ${price['low_amount']:,}{unit}–${price['high_amount']:,}{unit} where a studio states one"
        )
    seed = seed_for(profile["slug"], profile.get("focus_id") or "all", "meta")
    if len(extras) > 2:
        shift = seed % len(extras)
        extras = extras[shift:] + extras[:shift]
    chosen = extras[:2]
    if not chosen:
        return lead + "."
    return lead + ". " + ". ".join(chosen) + "."


def render_faq(profile: dict) -> list[tuple[str, str]]:
    """Plain-text questions and answers for the visible FAQ and FAQPage schema."""
    name = profile["name"]
    focus = profile.get("focus_phrase")
    seed = seed_for(profile["slug"], profile.get("focus_id") or "all", "faq")
    subject = f"{focus} in {name}" if focus else f"photo studios in {name}"
    count_q = pick([
        f"How many {subject} are listed?",
        f"How many {'studios offer ' + focus if focus else 'photo studios are listed'} in {name}, Texas?",
        f"What does this {name} page cover?",
    ], seed, 3)
    if focus:
        verb = "has" if profile["count"] == 1 else "have"
        count_a = (
            f"{comma(profile['count'])} of {comma(profile['city_count'])} photo studios in {name} "
            f"{verb} evidence for {focus}, from the studio's name, Google categories, or its website. "
            "A generic photographer listing with no mention of the service is not included."
        )
    else:
        count_a = (
            f"This directory lists {studio_noun(profile['count'])} in {name}, Texas. "
            f"{comma(profile['rated_count'])} of them have a Google rating."
            if profile["rated_count"]
            else f"This directory lists {studio_noun(profile['count'])} in {name}, Texas."
        )

    if profile["top"]:
        leader = profile["top"][0]
        if focus:
            best_q = [
                f"Which {name} studio for {focus} ranks first on this page?",
                f"What is the top review-weighted {name} studio for {focus}?",
                f"Which {name} {focus} listing has the strongest rating once review count is included?",
            ][seed % 3]
        else:
            best_q = [
                f"Which {name} listing ranks first on this page?",
                f"What is the top review-weighted photo studio in {name}?",
                f"Which {name} studio has the strongest rating once review count is included?",
            ][seed % 3]
        best_a = (
            f"By the review-weighted score used in our city guides "
            f"(reviews × rating, pulled toward the Texas average so a 5.0 from a handful of reviews does not automatically win), "
            f"{leader['name']} is first in this set, with {float(leader['rating']):.1f} stars from {comma(int(leader['reviews']))} Google reviews. "
            "That is a sorting aid, not a claim that one studio is best for every session."
        )
    else:
        best_q = f"Why isn't there a ranked winner for {name}?"
        best_a = "None of these listings have both a Google rating and a review count, so this page does not crown a winner."

    if profile["with_hours"]:
        if focus:
            hours_q = [
                f"Are {name} studios for {focus} open on weekends?",
                f"Can I book {focus} in {name} on a weekday evening?",
                f"Do {name} studios for {focus} post their hours?",
            ][seed % 3]
        else:
            hours_q = [
                f"Which {name} studios are open on weekends?",
                f"Can I find a {name} photo studio open on a weekday evening?",
                f"Do {name} photo studios post their hours?",
            ][seed % 3]
        def _people(count: int, singular: str, plural: str) -> str:
            if count == 0:
                return f"none {plural}"
            if count == 1:
                return f"1 {singular}"
            return f"{comma(count)} {plural}"

        hours_a = (
            f"Of the {studio_noun(profile['with_hours'], 'listing', 'listings')} with published hours, "
            f"{_people(profile['weekend'], 'includes', 'include')} Saturday or Sunday and "
            f"{_people(profile['evening'], 'shows', 'show')} a weekday close at 6 PM or later. "
            "The comparison table marks hours for each studio. Hours come from Google and can change, so confirm before you go."
        )
    else:
        hours_q = f"Do these {name} studios list opening hours?"
        hours_a = "None of the listings in this set have a usable hours schedule on their Google profile. Ask the studio before you visit."

    book_q = pick([
        f"Can I book a {name} {'studio for ' + focus if focus else 'photo studio'} online?",
        f"How do I contact a studio in {name}?",
        f"Which {name} studios have online booking?",
    ], seed, 11)
    if profile["booking"]:
        book_noun = "listing includes" if profile["booking"] == 1 else "listings include"
        book_a = (
            f"{comma(profile['booking'])} {book_noun} an online booking link, and the comparison table links to it. "
            "Every studio page also has a request form if there is no scheduling link. Phone numbers and email addresses are not published on this site."
        )
    else:
        book_a = (
            f"None of these {name} listings include an online booking link. Use the request form on the studio's page. "
            "Phone numbers and email addresses are not published here."
        )

    price = profile.get("price")
    price_q = f"How much does {'a ' + focus + ' session' if focus else 'a photo studio session'} in {name} cost?"
    if price:
        noun, listed, tight = _price_bits(price, html_links=False)
        unit = "/hr" if price["kind"] == "hourly" else ""
        if price["n"] >= 2 and price["low_amount"] != price["high_amount"] and tight:
            price_a = (
                f"Most studios in this set do not publish a price. Among the {comma(price['n'])} that state a {noun} on their own website, "
                f"the figures run from ${price['low_amount']:,}{unit} ({price['low_name']}) to ${price['high_amount']:,}{unit} ({price['high_name']}). "
                "Those are the studios' own numbers, not a market average, and they may have changed."
            )
        elif price["n"] == 1:
            price_a = (
                f"Almost none of these studios publish a price. {listed}. "
                "We do not estimate a price for the studios that don't publish one."
            )
        else:
            price_a = (
                f"Most studios in this set do not publish a price. {comma(price['n'])} state a {noun} on their own website, "
                f"for different kinds of sessions: {listed}. That is not an average, and the figures may have changed."
            )
    else:
        price_a = (
            "Studios in this set do not publish a session price on the website text we reviewed, "
            "so this page does not estimate one. Ask when you book."
        )

    near_q = f"How do I find {subject} near me?"
    near_a = (
        f"This page is the {name} list, with a comparison table and filters. "
        "The homepage can also sort featured studios from an approximate city based on your IP address, or from precise location if you allow it. "
        "For a different city, use the city index."
    )
    return [
        (count_q, count_a),
        (best_q, best_a),
        (hours_q, hours_a),
        (book_q, book_a),
        (price_q, price_a),
        (near_q, near_a),
    ]


def faq_block(pairs: list[tuple[str, str]]) -> str:
    items = "".join(f"<dt>{esc(question)}</dt><dd>{esc(answer)}</dd>" for question, answer in pairs)
    return f'<section class="section-block" id="faq"><h2>Questions people ask</h2><dl class="faq">{items}</dl></section>'


def faq_schema(pairs: list[tuple[str, str]]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": question, "acceptedAnswer": {"@type": "Answer", "text": answer}}
            for question, answer in pairs
        ],
    }


def comparison_table(rows: list[dict], caption: str) -> str:
    body = []
    for row in rows:
        rating = f'{float(row["rating"]):.1f}' if row.get("rating") is not None else "—"
        reviews = comma(int(row["reviews"])) if row.get("reviews") else "—"
        if row.get("booking_url"):
            booking = (
                f'<a href="{esc(row["booking_url"])}" rel="nofollow noopener noreferrer" target="_blank">Book</a>'
            )
        else:
            booking = "—"
        name = f'<a href="{esc(row["url"])}">{esc(row["name"])}</a>'
        if row.get("closed"):
            name += ' <span class="muted">(temporarily closed)</span>'
        specs = esc(row.get("specialties") or "—")
        hours = esc(row.get("hours") or "Not listed")
        body.append(
            f"<tr><td>{name}</td><td>{rating}</td><td>{reviews}</td><td>{specs}</td><td>{hours}</td><td>{booking}</td></tr>"
        )
    return (
        f'<section class="section-block" id="compare"><h2>Compare studios</h2>'
        f'<div class="table-wrap"><table class="rank-table compare-table"><caption class="visually-hidden">{esc(caption)}</caption>'
        f"<thead><tr><th scope=\"col\">Studio</th><th scope=\"col\">Rating</th><th scope=\"col\">Reviews</th>"
        f"<th scope=\"col\">Specialties</th><th scope=\"col\">Hours</th><th scope=\"col\">Booking</th></tr></thead>"
        f"<tbody>{''.join(body)}</tbody></table></div>"
        f"<p class=\"note\">{esc(caption)} Booking links go to the scheduling page from the studio's Google listing. "
        "A dash means that listing has no booking link; the studio page still has a request form. "
        "Hours come from Google and can change. Specialties are inferred from the listing and the studio's website, and are not a menu confirmed by the studio.</p></section>"
    )


def method_note() -> str:
    return (
        '<p class="note">Figures on this page are counted from the directory: Google ratings, review counts, hours, '
        "ZIP codes, and neighborhoods, plus specialties and website descriptions taken from each studio's public listing or its own site. "
        "A price is shown only when that studio states one. Nothing here is a paid placement.</p>"
    )
