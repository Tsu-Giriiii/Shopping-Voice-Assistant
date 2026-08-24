# 🛒 Voice Command Shopping Assistant

> ## 🚀 **Live Deployment**
>
> **[Try the Voice Command Shopping Assistant →](https://shopping-voice-assistant.onrender.com/)**
>
> **Successfully deployed on Render.com with a public HTTPS URL.**
> The live deployment supports browser-based microphone access and all core voice-command functionality.

## 📌 Project Overview

The **Voice Command Shopping Assistant** is a web-based, voice-controlled shopping list manager designed to make grocery-list management faster and more natural. The application combines a **Python/Flask backend** with a **vanilla JavaScript frontend** and uses the browser's native **Web Speech API** for speech-to-text, allowing users to interact with their shopping list through natural voice commands without requiring paid APIs, API keys, or external AI services.

The assistant supports commands for adding, removing, updating, searching, reading, and clearing shopping-list items. Its rule-based NLP pipeline identifies user intent, extracts quantities and units, and resolves spoken item names against a curated product catalog. The catalog also provides **multilingual support for English, Hindi, and Spanish**, with language-specific commands and synonyms normalized to canonical product names.

A key feature is **unit- and fraction-aware pricing**, allowing commands such as “500 ml milk,” “half a kg of apples,” or “4 bananas” to produce appropriately scaled prices. The system also provides **purchase-history and seasonal suggestions**, substitute recommendations, product and price-filter searches, categorized lists, voice read-aloud, and **PDF export with estimated totals**.

The application uses lightweight JSON persistence, making it simple to run and demonstrate while keeping the architecture easy to understand and extend. It is also fully deployed on **Render.com**, providing a publicly accessible HTTPS version of the project.

---

## Features

- **Voice input** — tap the mic, speak naturally ("Add milk", "I need half
  a liter of milk", "Add 4 bananas"). All phrasings map to the same intent.
- **Multilingual** — English, Spanish, and Hindi voice commands (switch with
  the dropdown). Easily extendable — see `data.py`.
- **Unit- and fraction-aware pricing** — say it however you actually buy it:
  "500 ml milk", "half a kg of apples", "200 grams of paneer", "4 bananas",
  "half a dozen eggs". Prices scale to match — half a liter of ₹60/liter
  milk costs ₹30, 4 bananas cost a third of a dozen, and so on. See
  [How unit-aware pricing works](#how-unit-aware-pricing-works) below.
- **Smart suggestions** — "running low" reminders based on purchase
  frequency, and seasonal-produce suggestions based on the current month.
- **Substitute suggestions** — offered automatically when you add an item
  that has known alternatives (e.g. milk → almond/soy/oat milk).
- **List management** — add, remove, update quantities, auto-categorize
  (Dairy, Produce, Bakery, Snacks, etc.).
- **Voice search** — "Find me organic apples", "Find toothpaste under $5".
- **Read my list** — "What's on my list?" / "Read my list" / the 🔊 button
  reads the list back to you out loud.
- **Download as PDF** — "Print my list" / "Download my list" / the 🖨️
  button generates a categorized PDF (with prices and an estimated total)
  and downloads it straight to your device.
- **Clear my list** — "Clear my list" / "Empty my list" / the Clear all
  button wipes the list in one go.
- **Dark, low-glare UI** — mobile-first, easy on the eyes for evening use.

---

## Project structure

```
app.py          Flask app & REST API
nlp.py          Rule-based command parser (intent + entity extraction)
data.py         Catalog, unit conversion/pricing, substitutes, seasonal items, language keywords
storage.py      Tiny JSON-file persistence layer
templates/      index.html
static/         app.js (Web Speech API + UI logic), style.css
requirements.txt
Procfile        For Render/Railway/Heroku-style deployment
instructions.md Voice command cheat-sheet and setup walkthrough
```

---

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

---

## 🚀 Deployment — Render.com

The application has been **successfully deployed on Render.com** and is publicly accessible through a secure HTTPS URL.

### 🌐 Live Application

**[https://shopping-voice-assistant.onrender.com/](https://shopping-voice-assistant.onrender.com/)**

The live deployment is fully functional and supports browser-based microphone access. HTTPS is important because the browser's Web Speech API requires a secure context for microphone access when the application is hosted remotely.

---

### Deploying Your Own Instance

1. Push this repository to GitHub.
2. Go to [Render.com](https://render.com/) and select **New → Web Service**.
3. Connect your GitHub repository.
4. Configure the service with:
   - **Build command:** `pip install -r requirements.txt`
   - **Start command:** `gunicorn app:app`
   - **Instance type:** Free
5. Click **Deploy**.

Render will build the application and provide a public HTTPS URL once deployment is complete.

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

---

## How unit-aware pricing works

Every catalog item has one "base unit" it's priced in (milk is priced per
liter, apples per kg, bananas/eggs per dozen, chips per pack, and so on).
`data.py`'s `UNIT_CONVERSION` table records how common spoken units relate
to that base unit — e.g. `ml` is 0.001 of a liter, `g` is 0.001 of a kg,
a single banana is 1/12 of a dozen.

When you add an item, `compute_price()` looks at the quantity + unit you
actually said, converts it into a fraction/multiple of the item's base
unit, and scales the price accordingly:

| You say                | Priced as                | Subtotal (at ₹60/liter milk) |
|-------------------------|--------------------------|-------------------------------|
| "1 liter of milk"       | 1.0 liter                 | ₹60                            |
| "500 ml of milk"        | 0.5 liter                 | ₹30                            |
| "half a liter of milk"  | 0.5 liter                 | ₹30                            |
| "200 g of apple" (₹180/kg) | 0.2 kg                 | ₹36                            |
| "4 bananas" (₹50/dozen)  | 4/12 dozen                | ₹16.67                         |
| "a dozen eggs" (₹75/dozen)| 1 dozen                  | ₹75                            |
| "half a dozen eggs"      | 0.5 dozen                 | ₹37.5                          |

If no unit is recognized for an item, or the item's base unit isn't a
convertible measure (e.g. a "pack" of chips), pricing falls back to the
original behavior: quantity × price. You never have to buy a full kg/liter
of something just because that's how the catalog prices it.

---

## v3 update: unit-aware pricing, PDF export, clear command, dark UI

- **Fractional/alternate units** — "500 ml", "half a liter", "200 g",
  "quarter kg", "4 bananas", "half a dozen eggs" now all parse to the right
  quantity and price (see the table above). Quantities can be non-integer.
- **PDF export** — "Print my list" / "Download my list" or the 🖨️ button
  generates a categorized PDF with per-item prices and an estimated total,
  and downloads it via `GET /api/list/pdf` (uses `reportlab`).
- **Clear-list voice command** — "Clear my list" / "Empty my list" now
  works by voice, not just the button, and gives you a spoken/status
  confirmation either way.
- **Read-aloud is now precise** — only "What's on my list?" / "Read my
  list" / the 🔊 button trigger text-to-speech. "Print my list" is now its
  own intent, so asking for a PDF no longer also reads the list aloud.
- **Dark theme** — the UI was rebuilt around a low-glare dark palette
  (soft sage-green accents, warm off-white text) instead of the previous
  bright-white theme.

---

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


---

## Known limitations / next steps

- NLP is still rule-based + catalog-matching rather than a trained model —
  this was a deliberate trade-off: it's free, has zero added dependencies
  beyond `reportlab` for PDF export, and gives a hard safety guarantee
  (closed vocabulary) that a general-purpose classifier or LLM call would
  need extra guardrails to replicate. The trade-off is coverage: novel
  phrasings or items entirely outside the ~90-item catalog won't resolve.
  Extending the catalog in `data.py` is the main lever for growth.
- Unit conversion only covers volume (liter/ml), weight (kg/g), and count
  (dozen/piece) — items priced in packs, jars, bottles, tubes, etc. don't
  have a smaller/larger fractional unit to convert to, so "200g of chips"
  just falls back to quantity × price rather than being rejected.
- When the same item+brand is added twice with different units (e.g.
  "500 ml milk" then later "1 liter milk"), quantities are summed as raw
  numbers and re-priced using whichever unit is already on the list row —
  fine for the common case of repeating the same unit, but not a full
  unit-normalizing merge.
- Multilingual coverage is EN/ES/HI, both for intent trigger words and for
  item-name synonyms; more languages/items can be added by extending
  `LANGUAGE_KEYWORDS` and `PRODUCT_CATALOG` in `data.py`.
- Persistence is a JSON file — fine for a single-user demo; swap for
  SQLite/Postgres for multi-user use. "Last item" pronoun resolution is
  also global (not per-session), which is fine for a single-user demo but
  would need session scoping for multiple concurrent users.
- Prices in the catalog are illustrative demo data, not a live pricing feed.
