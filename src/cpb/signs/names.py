"""Every word the signs show, in one place, so a test can read them all.

All names are invented for this scene (architecture.md A3: no real brand). Katakana-like
glyphs come from `core.font.KANA_CHARS` (an invented script); `kana(seed, n)` picks them.
Pure Python.
"""
from cpb.core import font

NAMES = {
    "banner": "",            # the vertical banner shows invented glyphs only (filled below)
    "koi": "KOIKOI LOUNGE",
    "crawl": "KOIKOI LOUNGE * OPEN LATE * 2F * ",
    "drink": "QUAZZ",
    "drink_tag": "NEW!",
    "face": "HOSHIKO",
    "face_tag": "LINK",
    "ramen": "ZUZU",
    "club": "ODORU",
    "residents": "HEIWA-SO 3",
    "karaoke": "KARAOKE",
    "karaoke_tag": "24H",
    "hotel": "HOTEL",
}
"""The Latin words, by use. Generic words (LOUNGE, HOTEL, KARAOKE) plus invented names."""


def kana(seed, n):
    """n invented katakana-like glyphs, stable for a seed."""
    return font.kana(n, seed=seed)


KANA = {
    "banner": kana(511, 6),
    "crawl": kana(77, 3),
    "drink": kana(31, 3),
    "face": kana(12, 2),
    "ramen": kana(93, 3),
    "club": kana(64, 2),
    "residents": kana(5, 2),
    "karaoke": kana(48, 3),
    "hotel": kana(29, 2),
}
"""The invented-glyph strings, by use."""

SHOWN = []
"""Every string drawn or bent into tubes during a build, in order (the deny-list test reads
it). `say` appends to it."""


def say(text):
    """Record a string that a sign shows and return it."""
    SHOWN.append(text)
    return text


def latin_words():
    """Every Latin string the module can show (NAMES plus whatever `say` recorded)."""
    out = [v for v in NAMES.values() if v]
    out += [s for s in SHOWN if any(c.isalpha() and ord(c) < 128 for c in s)]
    return out
