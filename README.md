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

## Known limitations / next steps

- NLP is rule-based, not a trained model — great for demo reliability and
  the 8-hour scope, but a fine-tuned intent classifier (or an LLM call)
  would generalize to phrasings not covered by the keyword lists.
- Multilingual coverage is currently EN/ES/HI trigger words; more languages
  can be added by extending `LANGUAGE_KEYWORDS` in `data.py`.
- Persistence is a JSON file — fine for a single-user demo; swap for
  SQLite/Postgres for multi-user use.
- "Price range" filtering on real product prices is stubbed since there's
  no real product catalog/pricing API wired in for the assessment.
