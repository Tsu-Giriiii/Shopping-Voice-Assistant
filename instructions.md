# Instructions

A quick walkthrough for running the app and a cheat-sheet of everything you
can say to it. For architecture/design notes, see `README.md`.

---

## 1. Setup

### 🌐 Live Deployment

The application has been **successfully deployed on Render.com** and is available online:

**[https://shopping-voice-assistant.onrender.com/](https://shopping-voice-assistant.onrender.com/)**

You can use the deployed version directly without installing anything locally. Since
the application is served over HTTPS, browser microphone access is supported for
voice commands.

### 💻 Run Locally

If you want to run the application locally for development or testing:

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 app.py
```

Open **http://localhost:5000** in **Chrome** (best support for the Web
Speech API). Allow microphone access when prompted — this works out of the
box on `localhost`; on any other domain you'll need HTTPS (see the Render
deployment steps in `README.md`).

Pick your language (English / Español / हिन्दी) from the dropdown in the
top right before speaking — it controls both what the browser listens for
and which trigger-word set the backend uses to parse your command.

---

## 2. Voice command cheat-sheet

### Add items
| Say something like…                          | What happens |
|-----------------------------------------------|--------------|
| "Add milk"                                     | Adds 1 (base unit) of milk |
| "I need 2 apples"                              | Adds 2 kg of apples |
| "Add Amul milk"                                | Adds milk, priced at the Amul brand price |
| "Add 500 ml of milk"                           | Adds milk, priced at half the per-liter rate |
| "I need half a liter of milk"                  | Same as above, spoken differently |
| "Add 200 grams of apple"                       | Adds apples, priced at 1/5 of the per-kg rate |
| "Add 4 bananas"                                | Adds 4 individual bananas (not 4 dozen) |
| "Add a dozen eggs" / "half a dozen eggs"       | Adds eggs priced by the (fraction of a) dozen |
| "I want 2 bottles of water"                    | Adds 2 water bottles |

Anything that isn't a recognized grocery item is politely rejected instead
of silently added — e.g. "add 2 chairs" won't go on the list.

### Update a quantity
| Say something like…            | What happens |
|----------------------------------|--------------|
| "Increase milk to 3 liters"     | Sets milk's quantity/unit directly |
| "Actually make it three"        | Updates whichever item you last touched |

### Remove an item
| Say something like…    | What happens |
|--------------------------|--------------|
| "Remove milk"           | Removes milk from the list |
| "Delete bananas"        | Removes bananas from the list |

### Search the catalog
| Say something like…                | What happens |
|--------------------------------------|--------------|
| "Find toothpaste"                    | Shows matching catalog products |
| "Find toothpaste under 100 rupees"   | Filters by price |
| "Find Colgate toothpaste"            | Filters by brand |

Tap "+ Add" on any search result to add it straight to your list.

### Read the list aloud
| Say something like…       | What happens |
|------------------------------|--------------|
| "What's on my list?"        | Reads the list back to you (and shows it as text) |
| "Read my list"               | Same as above |
| 🔊 **Read my list** button   | Same as above, no voice needed |

Only these trigger text-to-speech — asking to print/download will *not*
also read the list aloud.

### Download a PDF
| Say something like…       | What happens |
|------------------------------|--------------|
| "Print my list"              | Downloads a categorized PDF with prices and a total |
| "Download my list"           | Same as above |
| 🖨️ **Download PDF** button   | Same as above, no voice needed |

### Clear the list
| Say something like…       | What happens |
|------------------------------|--------------|
| "Clear my list"              | Empties the whole list |
| "Empty my list"              | Same as above |
| **Clear all** button         | Same as above, no voice needed |

---

## 3. How quantities/units are priced

Say the amount the way you'd actually buy it — the app converts it to the
catalog's pricing unit under the hood:

- **Volume**: liters / ml ("500 ml", "half a liter")
- **Weight**: kg / g ("200 g", "quarter kg")
- **Count**: dozen / piece ("4 bananas", "half a dozen eggs")

Fractions like "half" and "quarter" are understood, as are plain decimals
("0.5 kg"). See the pricing table in `README.md` for worked examples.

---

## 4. Multilingual notes

Item names spoken in Hindi or Spanish (दूध, सेब, leche, manzana, …) are
normalized to a single English name on the list. Intent trigger words
(add/remove/search/update/list/clear/print) are matched per-language in
`data.py`'s `LANGUAGE_KEYWORDS` — extend that dict to add more languages or
phrasings.

---

## 5. Troubleshooting

- **Mic button is disabled / "Voice recognition is not supported"** — use
  Chrome; the Web Speech API isn't available in all browsers.
- **Nothing happens after speaking** — check the browser's mic permission
  for the site, and make sure you're on `localhost` or HTTPS.
- **An item won't add** — it's probably not in the catalog yet. Add it (and
  its synonyms/brands) to `PRODUCT_CATALOG` in `data.py`.
- **PDF download doesn't start** — some browsers block same-tab
  `window.location` downloads triggered from a background fetch; try the
  🖨️ button directly, or check the browser's download prompt/permissions.
