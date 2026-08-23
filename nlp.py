"""
Rule-based NLP for parsing free-form voice-transcribed shopping commands.

Why rule-based instead of a trained model or LLM API?
- Zero cost, zero latency, zero API keys / rate limits -> reliable for a demo.
- Shopping commands follow fairly predictable patterns, so regex + keyword
  matching gets very good coverage for this domain in the time budget.
- Easy to explain and extend (documented in README).

This module exports one function: parse_command(text, lang="en") -> dict
"""
import re
from data import LANGUAGE_KEYWORDS

WORD_NUMBERS = {
    "a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}

FILLER_WORDS = {
    "please", "to", "my", "list", "the", "some", "of", "on", "for", "me",
    "bottles", "bottle", "cans", "can", "bags", "bag", "boxes", "box",
    "from", "under", "over", "below", "above", "less", "than", "more",
    "dollars", "dollar",
}


def _detect_intent(text: str, lang: str):
    keywords = LANGUAGE_KEYWORDS.get(lang, LANGUAGE_KEYWORDS["en"])
    text_lower = text.lower()
    for intent in ("remove", "search", "add"):  # check remove/search before add
        for kw in keywords[intent]:
            if kw in text_lower:
                return intent, kw
    return "add", None  # default: assume they're adding something


def _extract_quantity(text: str):
    """Returns (quantity:int, text_without_quantity:str)"""
    m = re.search(r"\b(\d+)\b", text)
    if m:
        qty = int(m.group(1))
        cleaned = text[:m.start()] + text[m.end():]
        return qty, cleaned
    for word, val in WORD_NUMBERS.items():
        m = re.search(rf"\b{word}\b", text, re.IGNORECASE)
        if m:
            cleaned = text[:m.start()] + text[m.end():]
            return val, cleaned
    return 1, text


def _extract_price_filter(text: str):
    """Detect 'under $5' / 'less than 5 dollars' / 'over $10' style filters."""
    m = re.search(r"(under|below|less than)\s*\$?(\d+(?:\.\d+)?)", text, re.IGNORECASE)
    if m:
        return {"op": "lt", "value": float(m.group(2))}
    m = re.search(r"(over|above|more than)\s*\$?(\d+(?:\.\d+)?)", text, re.IGNORECASE)
    if m:
        return {"op": "gt", "value": float(m.group(2))}
    return None


def _extract_item(text: str, matched_keyword: str, lang: str):
    keywords = LANGUAGE_KEYWORDS.get(lang, LANGUAGE_KEYWORDS["en"])
    cleaned = text.lower()

    # strip the matched intent phrase
    if matched_keyword:
        cleaned = cleaned.replace(matched_keyword, " ")

    # strip any other keyword phrases from any intent (in case of overlap)
    for intent_words in keywords.values():
        if isinstance(intent_words, list):
            for kw in intent_words:
                cleaned = cleaned.replace(kw, " ")

    # strip price filter phrase
    cleaned = re.sub(r"(under|below|less than|over|above|more than)\s*\$?\d+(\.\d+)?", " ", cleaned, flags=re.IGNORECASE)

    tokens = [t for t in re.split(r"\W+", cleaned) if t]
    tokens = [t for t in tokens if t not in FILLER_WORDS]
    item = " ".join(tokens).strip()
    return item


def parse_command(text: str, lang: str = "en") -> dict:
    """
    Main entry point.
    Returns a dict:
      {
        "intent": "add" | "remove" | "search",
        "item": str,
        "quantity": int,
        "price_filter": {"op": "lt"/"gt", "value": float} | None,
        "raw_text": str
      }
    """
    raw = text.strip()
    intent, matched_kw = _detect_intent(raw, lang)
    price_filter = _extract_price_filter(raw)

    # Strip the price-filter phrase BEFORE quantity extraction so its number
    # (e.g. the "5" in "under $5") is never mistaken for an item quantity.
    text_no_price = re.sub(
        r"(under|below|less than|over|above|more than)\s*\$?\d+(\.\d+)?",
        " ", raw, flags=re.IGNORECASE,
    )
    qty, text_no_qty = _extract_quantity(text_no_price)
    item = _extract_item(text_no_qty, matched_kw, lang)

    return {
        "intent": intent,
        "item": item if item else raw,
        "quantity": qty,
        "price_filter": price_filter,
        "raw_text": raw,
    }
