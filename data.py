"""
Static knowledge base for the Voice Shopping Assistant.

v2: replaces the old open-ended CATEGORY_MAP with a proper PRODUCT_CATALOG.
This is the key fix for two problems:
  1. "Add 2 women" (or anything not actually shoppable) no longer gets added
     with a fallback "Other" category -- if it's not in the catalog (or a
     close fuzzy/synonym match of something in the catalog), it's rejected.
  2. Item names spoken in Hindi/Spanish are mapped to one canonical English
     name via the `synonyms` list, so the list always displays in English
     regardless of which language you spoke in.

Prices are illustrative demo data (INR) since no live pricing API is wired
in -- documented in the README.
"""

# Each entry: canonical English name -> {category, price (INR), brands, synonyms}
# synonyms includes English variants/plurals plus Hindi/Spanish words.
PRODUCT_CATALOG = {
    "milk": {
        "category": "Dairy", "price": 60, "unit": "liter",
        "brands": ["Amul", "Mother Dairy", "Nestle"],
        "synonyms": ["milk", "doodh", "दूध", "leche"],
    },
    "almond milk": {
        "category": "Dairy", "price": 180, "unit": "liter",
        "brands": ["Sofit", "Raw Pressery"],
        "synonyms": ["almond milk", "badam doodh"],
    },
    "soy milk": {
        "category": "Dairy", "price": 150, "unit": "liter",
        "brands": ["Sofit"], "synonyms": ["soy milk", "soya milk"],
    },
    "cheese": {
        "category": "Dairy", "price": 120, "unit": "pack",
        "brands": ["Amul", "Britannia"], "synonyms": ["cheese", "paneer cheese", "queso"],
    },
    "butter": {
        "category": "Dairy", "price": 55, "unit": "pack",
        "brands": ["Amul", "Britannia"], "synonyms": ["butter", "makhan", "मक्खन", "mantequilla"],
    },
    "yogurt": {
        "category": "Dairy", "price": 40, "unit": "cup",
        "brands": ["Epigamia", "Nestle"], "synonyms": ["yogurt", "curd", "dahi", "दही", "yogur"],
    },
    "paneer": {
        "category": "Dairy", "price": 90, "unit": "pack",
        "brands": ["Amul", "Mother Dairy"], "synonyms": ["paneer", "पनीर", "cottage cheese"],
    },
    "eggs": {
        "category": "Meat & Seafood", "price": 6, "unit": "piece",
        "brands": ["Keggs", "Farm Fresh"], "synonyms": ["eggs", "egg", "ande", "अंडे", "huevos"],
    },
    "chicken": {
        "category": "Meat & Seafood", "price": 220, "unit": "kg",
        "brands": ["Licious", "Zappfresh"], "synonyms": ["chicken", "murgi", "मुर्गी", "pollo"],
    },
    "fish": {
        "category": "Meat & Seafood", "price": 300, "unit": "kg",
        "brands": ["Licious"], "synonyms": ["fish", "machli", "मछली", "pescado"],
    },
    "apple": {
        "category": "Produce", "price": 180, "unit": "kg",
        "brands": ["Kashmiri", "Washington"], "synonyms": ["apple", "apples", "seb", "सेब", "manzana"],
    },
    "banana": {
        "category": "Produce", "price": 50, "unit": "dozen",
        "brands": [], "synonyms": ["banana", "bananas", "kela", "केला", "platano"],
    },
    "orange": {
        "category": "Produce", "price": 90, "unit": "kg",
        "brands": [], "synonyms": ["orange", "oranges", "santra", "संतरा", "naranja"],
    },
    "mango": {
        "category": "Produce", "price": 150, "unit": "kg",
        "brands": ["Alphonso"], "synonyms": ["mango", "mangoes", "aam", "आम"],
    },
    "tomato": {
        "category": "Produce", "price": 40, "unit": "kg",
        "brands": [], "synonyms": ["tomato", "tomatoes", "tamatar", "टमाटर", "tomate"],
    },
    "potato": {
        "category": "Produce", "price": 30, "unit": "kg",
        "brands": [], "synonyms": ["potato", "potatoes", "aloo", "आलू", "papa"],
    },
    "onion": {
        "category": "Produce", "price": 35, "unit": "kg",
        "brands": [], "synonyms": ["onion", "onions", "pyaz", "प्याज", "cebolla"],
    },
    "spinach": {
        "category": "Produce", "price": 25, "unit": "bunch",
        "brands": [], "synonyms": ["spinach", "palak", "पालक", "espinaca"],
    },
    "carrot": {
        "category": "Produce", "price": 45, "unit": "kg",
        "brands": [], "synonyms": ["carrot", "carrots", "gajar", "गाजर", "zanahoria"],
    },
    "grapes": {
        "category": "Produce", "price": 90, "unit": "kg",
        "brands": [], "synonyms": ["grapes", "angoor", "अंगूर", "uvas"],
    },
    "watermelon": {
        "category": "Produce", "price": 40, "unit": "kg",
        "brands": [], "synonyms": ["watermelon", "tarbooz", "sandia"],
    },
    "bread": {
        "category": "Bakery", "price": 45, "unit": "loaf",
        "brands": ["Britannia", "Modern"], "synonyms": ["bread", "double roti", "pan"],
    },
    "multigrain bread": {
        "category": "Bakery", "price": 65, "unit": "loaf",
        "brands": ["Britannia"], "synonyms": ["multigrain bread", "brown bread"],
    },
    "bun": {
        "category": "Bakery", "price": 35, "unit": "pack",
        "brands": ["Britannia"], "synonyms": ["bun", "buns", "pav"],
    },
    "chips": {
        "category": "Snacks", "price": 20, "unit": "pack",
        "brands": ["Lays", "Bingo", "Pringles"], "synonyms": ["chips", "kurkure", "papas fritas"],
    },
    "cookies": {
        "category": "Snacks", "price": 40, "unit": "pack",
        "brands": ["Britannia", "Parle", "Oreo"], "synonyms": ["cookies", "biscuits", "biscuit", "galletas"],
    },
    "chocolate": {
        "category": "Snacks", "price": 50, "unit": "bar",
        "brands": ["Cadbury", "Nestle"], "synonyms": ["chocolate", "chocolates"],
    },
    "popcorn": {
        "category": "Snacks", "price": 30, "unit": "pack",
        "brands": ["Act II"], "synonyms": ["popcorn"],
    },
    "nuts": {
        "category": "Snacks", "price": 250, "unit": "pack",
        "brands": ["Happilo"], "synonyms": ["nuts", "dry fruits", "badam", "kaju", "frutos secos"],
    },
    "water": {
        "category": "Beverages", "price": 20, "unit": "bottle",
        "brands": ["Bisleri", "Kinley", "Aquafina"], "synonyms": ["water", "pani", "पानी", "agua"],
    },
    "juice": {
        "category": "Beverages", "price": 100, "unit": "liter",
        "brands": ["Real", "Tropicana"], "synonyms": ["juice", "ras", "jugo"],
    },
    "soda": {
        "category": "Beverages", "price": 40, "unit": "bottle",
        "brands": ["Coca-Cola", "Pepsi"], "synonyms": ["soda", "cold drink"],
    },
    "coffee": {
        "category": "Beverages", "price": 250, "unit": "pack",
        "brands": ["Nescafe", "Bru"], "synonyms": ["coffee", "cafe"],
    },
    "tea": {
        "category": "Beverages", "price": 150, "unit": "pack",
        "brands": ["Tata Tea", "Lipton"], "synonyms": ["tea", "chai", "चाय", "te"],
    },
    "rice": {
        "category": "Staples", "price": 70, "unit": "kg",
        "brands": ["India Gate", "Daawat"], "synonyms": ["rice", "chawal", "चावल", "arroz"],
    },
    "flour": {
        "category": "Staples", "price": 45, "unit": "kg",
        "brands": ["Aashirvaad"], "synonyms": ["flour", "atta", "आटा", "harina"],
    },
    "sugar": {
        "category": "Staples", "price": 45, "unit": "kg",
        "brands": [], "synonyms": ["sugar", "cheeni", "चीनी", "azucar"],
    },
    "salt": {
        "category": "Staples", "price": 20, "unit": "kg",
        "brands": ["Tata Salt"], "synonyms": ["salt", "namak", "नमक", "sal"],
    },
    "oil": {
        "category": "Staples", "price": 150, "unit": "liter",
        "brands": ["Fortune", "Saffola"], "synonyms": ["oil", "tel", "तेल", "aceite"],
    },
    "lentils": {
        "category": "Staples", "price": 110, "unit": "kg",
        "brands": [], "synonyms": ["lentils", "dal", "दाल", "lentejas"],
    },
    "pasta": {
        "category": "Staples", "price": 90, "unit": "pack",
        "brands": ["Barilla"], "synonyms": ["pasta"],
    },
    "toothpaste": {
        "category": "Personal Care", "price": 90, "unit": "tube",
        "brands": ["Colgate", "Sensodyne", "Pepsodent"], "synonyms": ["toothpaste", "pasta dental"],
    },
    "shampoo": {
        "category": "Personal Care", "price": 180, "unit": "bottle",
        "brands": ["Head & Shoulders", "Dove"], "synonyms": ["shampoo", "champu"],
    },
    "soap": {
        "category": "Personal Care", "price": 40, "unit": "bar",
        "brands": ["Lux", "Dove"], "synonyms": ["soap", "sabun", "साबुन", "jabon"],
    },
    "detergent": {
        "category": "Household", "price": 200, "unit": "pack",
        "brands": ["Surf Excel", "Ariel"], "synonyms": ["detergent", "washing powder"],
    },
}

# Flattened synonym -> canonical name lookup, keyed by lowercase synonym text.
SYNONYM_LOOKUP = {}
for canonical, info in PRODUCT_CATALOG.items():
    for syn in info["synonyms"]:
        SYNONYM_LOOKUP[syn.lower()] = canonical
    SYNONYM_LOOKUP[canonical.lower()] = canonical


def categorize(canonical_item_name: str) -> str:
    entry = PRODUCT_CATALOG.get(canonical_item_name)
    return entry["category"] if entry else "Other"


# --- Substitutes ------------------------------------------------------------
SUBSTITUTES = {
    "milk": ["almond milk", "soy milk"],
    "bread": ["multigrain bread"],
    "sugar": ["honey"],
    "rice": ["pasta"],
    "butter": ["oil"],
}

def get_substitutes(item_name: str):
    return SUBSTITUTES.get(item_name.lower().strip(), [])


# --- Seasonal recommendations (by month, 1-12) ------------------------------
SEASONAL_ITEMS = {
    1: ["orange", "carrot", "spinach"],
    2: ["spinach"],
    3: ["mango", "spinach"],
    4: ["mango", "watermelon"],
    5: ["mango", "watermelon"],
    6: ["watermelon"],
    7: ["grapes"],
    8: ["grapes"],
    9: ["grapes", "apple"],
    10: ["apple"],
    11: ["orange"],
    12: ["orange"],
}


# --- Multilingual keyword dictionaries --------------------------------------
# Lightweight, offline, rule-based multilingual support.
# The browser's Web Speech API does the actual speech-to-text transcription
# in the chosen language; this maps the *intent trigger words* of that
# language back to a canonical intent so the same NLP pipeline can run.
# Item *names* are separately normalized to English via SYNONYM_LOOKUP above.
LANGUAGE_KEYWORDS = {
    "en": {
        "add": ["add", "i need", "i want", "buy", "get me", "put"],
        "remove": ["remove", "delete", "take off", "drop"],
        "search": ["find", "search", "look for", "show me"],
        "update": ["increase", "change", "update", "set", "make it", "actually"],
        "code": "en-US",
    },
    "es": {
        "add": ["añade", "agrega", "necesito", "quiero", "compra"],
        "remove": ["quita", "elimina", "borra"],
        "search": ["busca", "encuentra", "muéstrame"],
        "update": ["cambia", "actualiza", "aumenta", "pon"],
        "code": "es-ES",
    },
    "hi": {
        "add": ["जोड़ो", "चाहिए", "खरीदो", "डालो"],
        "remove": ["हटाओ", "निकालो"],
        "search": ["ढूंढो", "खोजो"],
        "update": ["बदलो", "बढ़ाओ", "करदो"],
        "code": "hi-IN",
    },
}
