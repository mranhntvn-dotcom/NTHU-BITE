"""Smart search resolver for food and canteens.

Provides acronym expansion (e.g. XCB -> Xiao Chi Bu) and typo-tolerant
fuzzy matching (e.g. chikcen -> chicken) using standard library difflib.
Runs 100% locally with zero external network dependencies.
"""
from __future__ import annotations

import difflib
import re
from typing import TYPE_CHECKING

from sqlalchemy import select

from app.modules.food.models import Canteen, Dish

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

# Common campus abbreviations & stall shortcuts
CAMPUS_ACRONYMS: dict[str, str] = {
    "xcb": "Xiao Chi Bu",
    "sm": "Shui Mu",
    "sbn": "Su Beef Noodles",
    "bsh": "Bao So Hard",
    "ib": "Ichi-Ban",
    "hc": "Han Cheng",
    "hf": "Haofu",
    "bistro": "Bistro",
}


def extract_initials(name: str) -> str:
    """Extract initials from an English name, ignoring bracketed prefixes."""
    clean = re.sub(r"\[.*?\]", "", name).strip()
    words = re.findall(r"[a-zA-Z]+", clean)
    return "".join(w[0] for w in words).lower()


def get_search_context(db: Session) -> tuple[dict[str, str], set[str]]:
    """Build acronym mapping and word vocabulary from current canteens and dishes."""
    canteen_rows = db.execute(select(Canteen.name)).scalars().all()
    dish_rows = db.execute(
        select(Dish.name, Dish.tags).where(Dish.available.is_(True))
    ).all()

    acronyms = dict(CAMPUS_ACRONYMS)
    vocab: set[str] = set()

    for name in canteen_rows:
        initials = extract_initials(name)
        if len(initials) >= 2:
            acronyms[initials] = name
        for w in re.findall(r"[a-zA-Z]+", name):
            if len(w) >= 3:
                vocab.add(w.lower())

    for name, tags in dish_rows:
        # Extract vendor tag in brackets e.g. [Haofu Curry]
        bracket_match = re.search(r"\[(.*?)\]", name)
        if bracket_match:
            vendor = bracket_match.group(1)
            v_initials = extract_initials(vendor)
            if len(v_initials) >= 2:
                acronyms[v_initials] = vendor

        # Add words from dish name (excluding brackets)
        clean_name = re.sub(r"\[.*?\]", "", name)
        for w in re.findall(r"[a-zA-Z]+", clean_name):
            if len(w) >= 3:
                vocab.add(w.lower())

        # Add tags
        if isinstance(tags, list):
            for t in tags:
                if isinstance(t, str):
                    vocab.add(t.lower())

    return acronyms, vocab


def resolve_smart_query(db: Session, raw_query: str) -> list[str]:
    """Resolve abbreviations and typos in raw_query into a list of search tokens."""
    cleaned = raw_query.strip()
    if not cleaned:
        return []

    acronyms, vocab = get_search_context(db)

    # 1. Check if whole query is a recognized acronym (e.g. 'XCB' -> 'Xiao Chi Bu')
    lower_query = cleaned.lower()
    if lower_query in acronyms:
        return [acronyms[lower_query]]

    # 2. Tokenize query into alphanumeric words
    tokens = re.findall(r"[a-zA-Z0-9]+", cleaned)
    if not tokens:
        return []

    resolved: list[str] = []
    for tok in tokens:
        ltok = tok.lower()
        if ltok in acronyms:
            resolved.append(acronyms[ltok])
        elif ltok in vocab:
            resolved.append(tok)
        else:
            # Fuzzy match typo correction
            matches = difflib.get_close_matches(ltok, vocab, n=1, cutoff=0.7)
            if matches:
                resolved.append(matches[0])
            else:
                resolved.append(tok)

    return resolved
