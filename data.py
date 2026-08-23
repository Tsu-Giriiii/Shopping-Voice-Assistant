"""
Static knowledge base for the Voice Shopping Assistant.
In a production system these would live in a database and be learned/updated
from real user behavior. For this assessment they're hand-curated so the app
is fully functional offline with zero paid services.
"""

# --- Categorization -------------------------------------------------------
CATEGORY_MAP = {
    "milk": "Dairy", "cheese": "Dairy", "butter": "Dairy", "yogurt": "Dairy",
    "curd": "Dairy", "paneer": "Dairy", "cream": "Dairy", "almond milk": "Dairy",
    "soy milk": "Dairy",

    "apple": "Produce", "apples": "Produce", "banana": "Produce", "bananas": "Produce",
    "orange": "Produce", "oranges": "Produce", "tomato": "Produce", "tomatoes": "Produce",
    "potato": "Produce", "potatoes": "Produce", "onion": "Produce", "onions": "Produce",
    "spinach": "Produce", "lettuce": "Produce", "carrot": "Produce", "carrots": "Produce",
    "grapes": "Produce", "mango": "Produce", "mangoes": "Produce",

    "bread": "Bakery", "bun": "Bakery", "buns": "Bakery", "bagel": "Bakery",
    "croissant": "Bakery",

    "chips": "Snacks", "cookies": "Snacks", "biscuits": "Snacks", "chocolate": "Snacks",
    "candy": "Snacks", "popcorn": "Snacks", "nuts": "Snacks",

    "water": "Beverages", "juice": "Beverages", "soda": "Beverages", "coffee": "Beverages",
    "tea": "Beverages",

    "chicken": "Meat & Seafood", "fish": "Meat & Seafood", "eggs": "Meat & Seafood",
    "mutton": "Meat & Seafood", "shrimp": "Meat & Seafood",

    "rice": "Staples", "flour": "Staples", "sugar": "Staples", "salt": "Staples",
    "oil": "Staples", "lentils": "Staples", "pasta": "Staples",

    "toothpaste": "Personal Care", "shampoo": "Personal Care", "soap": "Personal Care",
    "detergent": "Household",
}

def categorize(item_name: str) -> str:
    return CATEGORY_MAP.get(item_name.lower().strip(), "Other")


# --- Substitutes ------------------------------------------------------------
SUBSTITUTES = {
    "milk": ["almond milk", "soy milk", "oat milk"],
    "bread": ["multigrain bread", "gluten-free bread"],
    "sugar": ["honey", "jaggery", "stevia"],
    "rice": ["quinoa", "brown rice"],
    "butter": ["margarine", "olive oil spread"],
}

def get_substitutes(item_name: str):
    return SUBSTITUTES.get(item_name.lower().strip(), [])


# --- Seasonal recommendations (by month, 1-12) ------------------------------
SEASONAL_ITEMS = {
    1: ["oranges", "carrots", "spinach"],
    2: ["strawberries", "spinach", "peas"],
    3: ["mangoes", "spinach"],
    4: ["mangoes", "watermelon"],
    5: ["mangoes", "watermelon", "cucumber"],
    6: ["watermelon", "cucumber", "berries"],
    7: ["berries", "corn", "peaches"],
    8: ["corn", "peaches", "grapes"],
    9: ["grapes", "apples", "pumpkin"],
    10: ["pumpkin", "apples", "sweet potato"],
    11: ["sweet potato", "cranberries", "pumpkin"],
    12: ["oranges", "cranberries", "pomegranate"],
}


# --- Multilingual keyword dictionaries --------------------------------------
# Lightweight, offline, rule-based multilingual support.
# The browser's Web Speech API does the actual speech-to-text transcription
# in the chosen language; this maps the *intent trigger words* of that
# language back to a canonical intent so the same NLP pipeline can run.
LANGUAGE_KEYWORDS = {
    "en": {
        "add": ["add", "i need", "i want", "buy", "get me", "put"],
        "remove": ["remove", "delete", "take off", "drop"],
        "search": ["find", "search", "look for", "show me"],
        "code": "en-US",
    },
    "es": {
        "add": ["añade", "agrega", "necesito", "quiero", "compra"],
        "remove": ["quita", "elimina", "borra"],
        "search": ["busca", "encuentra", "muéstrame"],
        "code": "es-ES",
    },
    "hi": {
        "add": ["जोड़ो", "चाहिए", "खरीदो", "डालो"],
        "remove": ["हटाओ", "निकालो"],
        "search": ["ढूंढो", "खोजो"],
        "code": "hi-IN",
    },
}
