"""
Rule-based NLP for parsing free-form voice-transcribed shopping commands.

v3 changes:
  - Fractional / decimal quantities: "half a liter", "quarter kg", "0.5 kg"
    now all parse to a numeric (possibly non-integer) quantity, instead of
    only whole numbers / whole number-words. Combined with the unit
    conversion in data.py, this is what lets someone ask for "500 ml milk"
    or "200 g apple" instead of always getting a full liter/kg.
  - Unit vocabulary expanded: ml, gm/gms/kgs abbreviations, and dozen(s) are
    now all recognized units, not just liter/kg/piece.
  - Two new intents: "clear" (wipes the whole list) and "print" (generates
    a downloadable PDF). Both are checked before the more generic "list"
    intent so phrases like "clear my list" or "print my list" -- which
    contain the word "list" -- aren't misclassified as a request to read
    the list aloud.

v2 changes:
  - Item names are now resolved against the PRODUCT_CATALOG (exact synonym
    match, then fuzzy match via difflib). Anything that doesn't resolve is
    reported as unrecognized instead of silently being added as "Other" --
    this is what stops things like "add 2 women" from ending up on the list.
  - New "update" intent: "increase milk to 3", "actually make it three".
    Supports a pronoun ("it") that resolves to the last item touched.
  - Price filter now accepts $, Rs./Rs, ₹, and "rupees"/"dollars".
  - Brand extraction: checks catalog brand lists against the utterance.

Why still rule-based rather than a trained/LLM model? The catalog + fuzzy
matching approach gives us a closed, auditable vocabulary -- which is
exactly the safety property we want (reject non-grocery items), is free,
needs no API key, and runs with zero added dependencies (difflib is
stdlib). A trained intent classifier would generalize better to novel
phrasing, but would also need to be constrained to the same catalog to get
the same safety guarantee, so the catalog is the load-bearing piece either
way.
"""
import re
import difflib
from data import LANGUAGE_KEYWORDS, PRODUCT_CATALOG, SYNONYM_LOOKUP

WORD_NUMBERS = {
    "a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}

# Checked before WORD_NUMBERS so "half a kg" resolves to 0.5, not 1 (which
# is what "a" alone would give).
FRACTION_WORDS = {
    "half": 0.5, "quarter": 0.25,
}

FILLER_WORDS = {
    "please", "to", "my", "list", "the", "some", "of", "on", "for", "me",
    "a", "an",
    "bottles", "bottle", "cans", "can", "bags", "bag", "boxes", "box",
    "from", "under", "over", "below", "above", "less", "than", "more",
    "dollars", "dollar", "rupees", "rupee", "rs", "actually", "it",
}

UNIT_WORDS = {
    "liter", "liters", "litre", "litres",
    "ml", "milliliter", "milliliters", "millilitre", "millilitres",
    "kg", "kgs", "kilogram", "kilograms",
    "gram", "grams", "g", "gm", "gms",
    "piece", "pieces", "unit", "units",
    "dozen", "dozens",
}

ALL_SYNONYMS = list(SYNONYM_LOOKUP.keys())


def resolve_item(raw_text: str):
    """
    Try to map free-form text to a canonical catalog item.
    Returns (canonical_name, matched: bool).
    Exact synonym match first, then fuzzy match with a conservative cutoff
    so we don't accidentally accept unrelated words.
    """
    text = raw_text.lower().strip()
    if not text:
        return None, False

    if text in SYNONYM_LOOKUP:
        return SYNONYM_LOOKUP[text], True

    # try each token combination (helps with e.g. "organic apples" -> "apple")
    tokens = text.split()
    for n in range(len(tokens), 0, -1):
        for i in range(len(tokens) - n + 1):
            phrase = " ".join(tokens[i:i + n])
            if phrase in SYNONYM_LOOKUP:
                return SYNONYM_LOOKUP[phrase], True

    # fuzzy fallback -- catches minor mis-transcriptions ("tooth paste")
    close = difflib.get_close_matches(text, ALL_SYNONYMS, n=1, cutoff=0.8)
    if close:
        return SYNONYM_LOOKUP[close[0]], True

    # fuzzy match against individual tokens too (helps multi-word utterances)
    for tok in tokens:
        close = difflib.get_close_matches(tok, ALL_SYNONYMS, n=1, cutoff=0.85)
        if close:
            return SYNONYM_LOOKUP[close[0]], True

    return None, False


def _detect_intent(text: str, lang: str):
    keywords = LANGUAGE_KEYWORDS.get(lang, LANGUAGE_KEYWORDS["en"])
    text_lower = text.lower()
    # "clear" and "print" are checked before "list" since phrases like
    # "clear my list" / "print my list" contain the word "list" and would
    # otherwise get misread as a request to read the list aloud. "list" is
    # itself checked before the other generic intents for the same reason
    # (its trigger phrases are specific multi-word phrases that should win
    # over shorter coincidental matches).
    for intent in ("clear", "print", "remove", "list", "search", "update", "add"):
        # Prefer longer/more specific trigger phrases first so e.g.
        # "show my list" (list) doesn't get shadowed by a shorter
        # coincidental match.
        for kw in sorted(keywords.get(intent, []), key=len, reverse=True):
            if kw in text_lower:
                return intent, kw
    return "add", None


def _extract_quantity(text: str):
    """Returns (quantity:int|float, unit:str|None, text_without_quantity:str)"""
    m = re.search(r"\b(\d+(?:\.\d+)?)\b", text)
    if m:
        qty = float(m.group(1))
        if qty.is_integer():
            qty = int(qty)
        rest = text[:m.start()] + text[m.end():]
    else:
        qty, rest = None, text
        for word, val in FRACTION_WORDS.items():
            wm = re.search(rf"\b{word}\b", text, re.IGNORECASE)
            if wm:
                qty = val
                rest = text[:wm.start()] + text[wm.end():]
                break
        if qty is None:
            for word, val in WORD_NUMBERS.items():
                wm = re.search(rf"\b{word}\b", text, re.IGNORECASE)
                if wm:
                    qty = val
                    rest = text[:wm.start()] + text[wm.end():]
                    break

    unit = None
    um = re.search(r"\b(" + "|".join(UNIT_WORDS) + r")\b", rest, re.IGNORECASE)
    if um:
        unit = um.group(1).lower()
        rest = rest[:um.start()] + rest[um.end():]

    return (qty if qty is not None else 1), unit, rest


def _extract_price_filter(text: str):
    """Detect 'under $5' / 'under 500 rs' / 'over ₹100' style filters."""
    currency = r"(?:\$|₹|rs\.?|rupees?|dollars?)"
    m = re.search(rf"(under|below|less than)\s*{currency}?\s*(\d+(?:\.\d+)?)\s*{currency}?", text, re.IGNORECASE)
    if m:
        return {"op": "lt", "value": float(m.group(2))}
    m = re.search(rf"(over|above|more than)\s*{currency}?\s*(\d+(?:\.\d+)?)\s*{currency}?", text, re.IGNORECASE)
    if m:
        return {"op": "gt", "value": float(m.group(2))}
    return None


def _extract_brand(text: str):
    """
    Looks for a known brand name anywhere in the utterance, e.g.
    "add amul milk" -> "Amul". Brands are now a {brand: price} dict per
    catalog item rather than a flat list, so we scan the keys.
    """
    text_lower = text.lower()
    for canonical, info in PRODUCT_CATALOG.items():
        for brand in info["brands"]:
            if brand.lower() in text_lower:
                return brand
    return None


def _strip_known_phrases(text: str, lang: str, matched_kw: str):
    keywords = LANGUAGE_KEYWORDS.get(lang, LANGUAGE_KEYWORDS["en"])
    cleaned = text.lower()
    if matched_kw:
        cleaned = cleaned.replace(matched_kw, " ")
    for intent_words in keywords.values():
        if isinstance(intent_words, list):
            for kw in intent_words:
                cleaned = cleaned.replace(kw, " ")
    currency = r"(?:\$|₹|rs\.?|rupees?|dollars?)"
    cleaned = re.sub(rf"(under|below|less than|over|above|more than)\s*{currency}?\s*\d+(\.\d+)?\s*{currency}?",
                      " ", cleaned, flags=re.IGNORECASE)
    return cleaned


def _extract_item_text(text: str):
    # Split on whitespace (not \W+): \W fragments Devanagari words because
    # combining vowel signs (matras) aren't matched by \w, which previously
    # broke "दूध" into separate characters. Whitespace splitting plus
    # stripping edge punctuation is script-agnostic and keeps words intact.
    tokens = [t.strip(".,!?;:'\"") for t in text.split()]
    tokens = [t for t in tokens if t and t.lower() not in FILLER_WORDS]
    return " ".join(tokens).strip()


def parse_command(text: str, lang: str = "en") -> dict:
    """
    Main entry point.
    Returns a dict:
      {
        "intent": "add" | "remove" | "search" | "update" | "list" | "clear" | "print",
        "item_text": str,          # cleaned free-form text (pre-resolution)
        "resolved_item": str|None, # canonical catalog name, if matched
        "matched": bool,
        "quantity": int|float,
        "unit": str|None,
        "price_filter": {...}|None,
        "brand": str|None,
        "is_pronoun_reference": bool,   # True for "make it three" style commands
        "raw_text": str,
      }
    """
    raw = text.strip()
    intent, matched_kw = _detect_intent(raw, lang)
    price_filter = _extract_price_filter(raw)
    brand = _extract_brand(raw)

    text_no_price = re.sub(
        r"(under|below|less than|over|above|more than)\s*(?:\$|₹|rs\.?|rupees?|dollars?)?\s*\d+(\.\d+)?\s*(?:\$|₹|rs\.?|rupees?|dollars?)?",
        " ", raw, flags=re.IGNORECASE,
    )
    qty, unit, text_no_qty = _extract_quantity(text_no_price)
    cleaned = _strip_known_phrases(text_no_qty, lang, matched_kw)
    item_text = _extract_item_text(cleaned)

    is_pronoun = (item_text.strip() == "") or (raw.lower().strip().endswith(" it")) or (" it " in f" {raw.lower()} ")
    # Only treat as pronoun reference for update intent with empty/near-empty item text
    is_pronoun_reference = intent == "update" and not item_text

    resolved, matched = (None, False)
    if item_text:
        resolved, matched = resolve_item(item_text)

    return {
        "intent": intent,
        "item_text": item_text,
        "resolved_item": resolved,
        "matched": matched,
        "quantity": qty,
        "unit": unit,
        "price_filter": price_filter,
        "brand": brand,
        "is_pronoun_reference": is_pronoun_reference,
        "raw_text": raw,
    }
