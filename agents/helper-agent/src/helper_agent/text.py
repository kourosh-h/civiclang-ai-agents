"""Text helpers: normalisation, tokenising and a light Swedish/English stemmer.

Everything here is plain Python with no model calls. Retrieval quality comes
from these few rules, so they are kept small and testable.
"""

from __future__ import annotations

import re
import unicodedata

_WORD = re.compile(r"[a-zåäöéüæø0-9]+(?:-[a-zåäöéüæø0-9]+)*", re.IGNORECASE)

# Words that carry no meaning for search. English questions are mixed with
# Swedish examples, so both lists are used. Swedish grammar words such as en,
# ett, att, inte and som are NOT stopwords: learners ask about exactly those.
STOPWORDS = frozenset(
    """
    a an and are as at be but by can do does for from how i if in into is it its
    me my of on or so than that the their them then there these they this to
    was we what when where which who why will with you your about should would
    could tell explain please give show use used using get much many any some
    och på för med av till så var men eller från vid
    """.split()
)

# Longest suffixes first. A light stemmer is enough: it lets "verbs", "verb",
# "verbet" and "verben" meet, which is what matters for search.
_SV_SUFFIXES = (
    "arnas", "ernas", "ornas", "andet", "heten", "heter", "arna", "erna", "orna",
    "ande", "ende", "aste", "het", "are", "ast", "ens", "ets", "en", "et", "ar",
    "er", "or", "na", "an", "a", "e", "s",
)
_EN_SUFFIXES = ("ations", "ation", "ings", "ing", "ies", "ed", "es", "ly", "s")


def normalise(text: str) -> str:
    """Lower-case, NFC-normalise and collapse whitespace."""
    text = unicodedata.normalize("NFC", text or "")
    text = text.replace(" ", " ")
    return re.sub(r"\s+", " ", text).strip().lower()


def fold(text: str) -> str:
    """Remove accents (å→a, ö→o). Used only as a fallback for typed questions
    from learners who have no Swedish keyboard."""
    decomposed = unicodedata.normalize("NFKD", normalise(text))
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def stem(word: str) -> str:
    """Strip one common ending, keeping at least three letters of the stem."""
    if len(word) <= 3 or word.isdigit():
        return word
    for suffix in _EN_SUFFIXES + _SV_SUFFIXES:
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)]
    return word


def words(text: str) -> list[str]:
    """Raw words, lower-cased, stopwords kept."""
    return _WORD.findall(normalise(text))


def tokens(text: str) -> list[str]:
    """Search tokens: words without stopwords, stemmed, plus an accent-folded
    copy when folding changes the word (so 'forstaelse' finds 'förståelse')."""
    out: list[str] = []
    for w in words(text):
        if w in STOPWORDS:
            continue
        s = stem(w)
        out.append(s)
        f = fold(s)
        if f != s:
            out.append(f)
    return out


def shorten(text: str, limit: int) -> str:
    """Cut text to at most `limit` characters on a word boundary."""
    text = re.sub(r"\s+", " ", text or "").strip()
    if len(text) <= limit:
        return text
    cut = text[: limit - 1].rsplit(" ", 1)[0]
    return cut + "…"
