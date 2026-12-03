"""Title Case every h1-h6 heading in a generated HTML document."""

from __future__ import annotations

import re

SMALL = {
    "a", "an", "and", "as", "at", "but", "by", "for", "if", "in", "nor",
    "of", "off", "on", "or", "per", "so", "the", "to", "up", "via", "vs", "with",
}
HEADING = re.compile(r"(<h([1-6])\b[^>]*>)(.*?)(</h\2>)", re.S | re.I)
# Text between tags; entities such as &amp; are kept out of the word pattern.
TEXT = re.compile(r">([^<]+)(?=<)|^([^<]+)")
APOS = re.compile(r"&#(?:x27|39);", re.I)
TOKEN = re.compile(r"&#?\w+;|[A-Za-z0-9][A-Za-z0-9’']*|[^A-Za-z0-9&]+|&")


def _cap(word: str) -> str:
    return word[:1].upper() + word[1:]


def _word(word: str, first: bool, last: bool) -> str:
    # Keep acronyms, brand spellings (iPhone, AtLast), and words with digits as written.
    if any(ch.isdigit() for ch in word) or any(ch.isupper() for ch in word[1:]) or word[:1].isupper():
        return word
    lower = word.lower()
    if lower in SMALL and not first and not last:
        return lower
    return _cap(word)


def title_case_text(text: str, first: bool = True, last: bool = True) -> str:
    escaped_apostrophe = bool(APOS.search(text))
    if escaped_apostrophe:
        text = APOS.sub("'", text)
    tokens = TOKEN.findall(text)
    word_idx = [i for i, tok in enumerate(tokens) if tok[:1].isalnum()]
    out = list(tokens)
    for n, i in enumerate(word_idx):
        is_first = first and n == 0
        is_last = last and n == len(word_idx) - 1
        out[i] = _word(tokens[i], is_first, is_last)
    result = "".join(out)
    return result.replace("'", "&#x27;") if escaped_apostrophe else result


def _heading_inner(inner: str) -> str:
    parts = re.split(r"(<[^>]+>)", inner)
    text_idx = [i for i, part in enumerate(parts) if part and not part.startswith("<") and part.strip()]
    for n, i in enumerate(text_idx):
        parts[i] = title_case_text(parts[i], first=(n == 0), last=(n == len(text_idx) - 1))
    return "".join(parts)


def title_case_headings(document: str) -> str:
    return HEADING.sub(lambda m: m.group(1) + _heading_inner(m.group(3)) + m.group(4), document)
