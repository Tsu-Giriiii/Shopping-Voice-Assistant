# 🛒 Voice Command Shopping Assistant

A voice-controlled shopping list manager with smart, rule-based suggestions.
Built with a Python/Flask backend and a vanilla JS frontend using the
browser's native Web Speech API for speech-to-text (no paid APIs, no API
keys required).

## Features

- **Voice input** — tap the mic, speak naturally ("Add milk", "I need 2
  apples", "I want to buy bananas"). All phrasings map to the same intent.
- **Multilingual** — English, Spanish, and Hindi voice commands (switch with
  the dropdown). Easily extendable — see `data.py`.
- **Smart suggestions** — "running low" reminders based on purchase
  frequency, and seasonal-produce suggestions based on the current month.
- **Substitute suggestions** — offered automatically when you add an item
  that has known alternatives (e.g. milk → almond/soy/oat milk).
- **List management** — add, remove, auto-categorize (Dairy, Produce,
  Bakery, Snacks, etc.), and quantities ("Add 2 bottles of water").
- **Voice search** — "Find me organic apples", "Find toothpaste under $5".
- **Minimal, mobile-first UI** with live transcript and loading states.

## Project structure

```
app.py          Flask app & REST API
nlp.py          Rule-based command parser (intent + entity extraction)
data.py         Categories, substitutes, seasonal items, language keywords
storage.py      Tiny JSON-file persistence layer
templates/      index.html
static/         app.js (Web Speech API + UI logic), style.css
requirements.txt
Procfile        For Render/Railway/Heroku-style deployment
```

## Run locally

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 app.py
```

Open `http://localhost:5000` in **Chrome** (best Web Speech API support).
Microphone permission is required — voice recognition needs HTTPS or
`localhost`, so it works locally out of the box.

## Deploy (free tier — Render.com)

1. Push this repo to GitHub (see steps below).
2. Go to [render.com](https://render.com) → New → Web Service → connect
   your GitHub repo.
3. Settings:
   - **Build command:** `pip install -r requirements.txt`
   - **Start command:** `gunicorn app:app`
   - **Instance type:** Free
4. Deploy. Render gives you a public HTTPS URL (required for microphone
   access in the browser on non-localhost domains).

## Push to GitHub

```bash
cd voice-shopping-assistant
git init
git add .
git commit -m "Voice command shopping assistant"
git branch -M main
git remote add origin https://github.com/<your-username>/<repo-name>.git
git push -u origin main
```

## Approach (≤200 words)

I built a lightweight, fully offline voice shopping assistant to keep the
project reliable and free of paid dependencies. Speech-to-text runs entirely
in the browser via the Web Speech API, so there's zero latency and zero API
keys. The transcribed text is sent to a Flask backend, where a rule-based
NLP module (`nlp.py`) detects intent (add/remove/search) via keyword
matching, extracts quantities (digits and number-words), strips price
filters ("under $5"), and isolates the item name — all with regex, no ML
model needed, which keeps it fast and debuggable within the time budget.

Items are auto-categorized and persisted in a small JSON store that also
tracks purchase frequency, which powers "running low" suggestions;
seasonal suggestions come from a static month-indexed lookup, and
substitutes are suggested whenever a known-substitutable item is added.
Multilingual support is handled by mapping each language's intent keywords
to the same canonical pipeline, while the Web Speech API does the actual
transcription in that language.

The frontend is a single mobile-first page: tap-to-speak, live transcript,
categorized list view, and tappable suggestion chips.

## v2 update: product catalog + safety, quantity updates, real search

- **Closed-vocabulary safety.** Items are now matched against a curated
  `PRODUCT_CATALOG` in `data.py` (exact synonym match, then a conservative
  `difflib` fuzzy match). Anything that doesn't resolve — "add 2 women",
  gibberish, typos beyond the fuzzy threshold — is rejected outright rather
  than silently added under a fallback "Other" category. This is a
  deliberate design choice: a shopping list should only ever contain
  actual products.
- **Quantity updates.** "Increase milk to 3 liters" resolves the named
  item and sets its quantity/unit directly. "Actually make it three" uses
  no item name at all — it resolves to whichever item was most recently
  touched (tracked via `last_item` in `storage.py`), the same way a human
  assistant would interpret "it" in context.
- **Real catalog search.** "Find toothpaste under 500 Rs" and "Find
  Colgate toothpaste" now search the product catalog (not just your
  current list) and return matching products with demo price/brand data,
  which you can tap to add. Currency parsing accepts `$`, `₹`, `Rs`, and
  "rupees".
- **True multilingual normalization.** Hindi and Spanish item words (दूध,
  leche, सेब, manzana, etc.) resolve to one canonical English name via the
  catalog's `synonyms` list, so the list always displays in English no
  matter which language you spoke the command in.

## Known limitations / next steps

- NLP is still rule-based + catalog-matching rather than a trained model —
  this was a deliberate trade-off: it's free, has zero added dependencies
  (fuzzy matching uses Python's stdlib `difflib`), and gives a hard safety
  guarantee (closed vocabulary) that a general-purpose classifier or LLM
  call would need extra guardrails to replicate. The trade-off is coverage:
  novel phrasings or items entirely outside the ~45-item catalog won't
  resolve. Extending the catalog in `data.py` is the main lever for growth.
- Multilingual coverage is EN/ES/HI, both for intent trigger words and for
  item-name synonyms; more languages/items can be added by extending
  `LANGUAGE_KEYWORDS` and `PRODUCT_CATALOG` in `data.py`.
- Persistence is a JSON file — fine for a single-user demo; swap for
  SQLite/Postgres for multi-user use. "Last item" pronoun resolution is
  also global (not per-session), which is fine for a single-user demo but
  would need session scoping for multiple concurrent users.
- Prices in the catalog are illustrative demo data, not a live pricing feed.
