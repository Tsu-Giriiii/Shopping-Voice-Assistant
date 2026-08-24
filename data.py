"""
Static knowledge base for the Voice Shopping Assistant.

v3 changes:
  1. Per-brand pricing. Every catalog entry now carries a `brands` dict of
     {brand_name: price} instead of a single flat price + a plain brand
     list. Generic produce (apples, onions, ...) that realistically has no
     brand keeps an empty `brands` dict and relies on `base_price` instead.
     `get_price(item, brand)` is the single place that resolves "what does
     this actually cost", so callers never have to know which case applies.
  2. The catalog has grown a lot (roughly 90 items across 13 categories)
     so far more of what people actually say gets recognized instead of
     being rejected as "not shoppable".
  3. A new "list" intent ("what's on my list", "read my list", "show my
     list", ...) so the assistant can read the current list back to you,
     by voice command or by button -- see LANGUAGE_KEYWORDS below and the
     /api/command handling of intent == "list" in app.py.

Prices are illustrative demo data (INR) since no live pricing API is wired
in -- documented in the README.
"""

# Each entry: canonical English name -> {
#   category, unit,
#   brands: {brand_name: price, ...}   (empty {} if the item has no brand,
#                                        e.g. fresh produce),
#   base_price: price used when no brand is specified / item has no brands,
#   synonyms: English variants/plurals plus Hindi/Spanish words,
# }
PRODUCT_CATALOG = {
    # ---------------------------------------------------------------- Dairy
    "milk": {
        "category": "Dairy", "unit": "liter",
        "brands": {"Amul": 58, "Mother Dairy": 62, "Nestle": 65},
        "base_price": 60,
        "synonyms": ["milk", "doodh", "दूध", "leche"],
    },
    "almond milk": {
        "category": "Dairy", "unit": "liter",
        "brands": {"Sofit": 175, "Raw Pressery": 190},
        "base_price": 180,
        "synonyms": ["almond milk", "badam doodh"],
    },
    "soy milk": {
        "category": "Dairy", "unit": "liter",
        "brands": {"Sofit": 145},
        "base_price": 150,
        "synonyms": ["soy milk", "soya milk"],
    },
    "oat milk": {
        "category": "Dairy", "unit": "liter",
        "brands": {"Sofit": 195, "Raw Pressery": 210},
        "base_price": 200,
        "synonyms": ["oat milk"],
    },
    "cheese": {
        "category": "Dairy", "unit": "pack",
        "brands": {"Amul": 110, "Britannia": 125, "Go Cheese": 135},
        "base_price": 120,
        "synonyms": ["cheese", "paneer cheese", "queso"],
    },
    "butter": {
        "category": "Dairy", "unit": "pack",
        "brands": {"Amul": 52, "Britannia": 58},
        "base_price": 55,
        "synonyms": ["butter", "makhan", "मक्खन", "mantequilla"],
    },
    "ghee": {
        "category": "Dairy", "unit": "jar",
        "brands": {"Amul": 560, "Patanjali": 480, "Mother Dairy": 540},
        "base_price": 530,
        "synonyms": ["ghee", "clarified butter", "घी"],
    },
    "yogurt": {
        "category": "Dairy", "unit": "cup",
        "brands": {"Epigamia": 45, "Nestle": 38, "Amul": 35},
        "base_price": 40,
        "synonyms": ["yogurt", "curd", "dahi", "दही", "yogur"],
    },
    "paneer": {
        "category": "Dairy", "unit": "pack",
        "brands": {"Amul": 88, "Mother Dairy": 92},
        "base_price": 90,
        "synonyms": ["paneer", "पनीर", "cottage cheese"],
    },
    "cream": {
        "category": "Dairy", "unit": "pack",
        "brands": {"Amul": 70, "Nestle": 75},
        "base_price": 72,
        "synonyms": ["cream", "fresh cream", "malai"],
    },

    # ------------------------------------------------------- Meat & Seafood
    "eggs": {
        "category": "Meat & Seafood", "unit": "dozen",
        "brands": {"Keggs": 78, "Farm Fresh": 72},
        "base_price": 75,
        "synonyms": ["eggs", "egg", "ande", "अंडे", "huevos"],
    },
    "chicken": {
        "category": "Meat & Seafood", "unit": "kg",
        "brands": {"Licious": 235, "Zappfresh": 245},
        "base_price": 220,
        "synonyms": ["chicken", "murgi", "मुर्गी", "pollo"],
    },
    "mutton": {
        "category": "Meat & Seafood", "unit": "kg",
        "brands": {"Licious": 650, "Zappfresh": 680},
        "base_price": 640,
        "synonyms": ["mutton", "lamb", "goat meat", "cordero"],
    },
    "fish": {
        "category": "Meat & Seafood", "unit": "kg",
        "brands": {"Licious": 310, "Zappfresh": 320},
        "base_price": 300,
        "synonyms": ["fish", "machli", "मछली", "pescado"],
    },
    "prawns": {
        "category": "Meat & Seafood", "unit": "kg",
        "brands": {"Licious": 480},
        "base_price": 480,
        "synonyms": ["prawns", "shrimp", "jhinga", "camarones"],
    },
    "bacon": {
        "category": "Meat & Seafood", "unit": "pack",
        "brands": {"Licious": 260, "Zorabian": 275},
        "base_price": 265,
        "synonyms": ["bacon", "tocino"],
    },

    # -------------------------------------------------------------- Produce
    "apple": {
        "category": "Produce", "unit": "kg",
        "brands": {"Kashmiri": 170, "Washington": 220},
        "base_price": 180,
        "synonyms": ["apple", "apples", "seb", "सेब", "manzana"],
    },
    "banana": {
        "category": "Produce", "unit": "dozen",
        "brands": {}, "base_price": 50,
        "synonyms": ["banana", "bananas", "kela", "केला", "platano"],
    },
    "orange": {
        "category": "Produce", "unit": "kg",
        "brands": {}, "base_price": 90,
        "synonyms": ["orange", "oranges", "santra", "संतरा", "naranja"],
    },
    "mango": {
        "category": "Produce", "unit": "kg",
        "brands": {"Alphonso": 220, "Kesar": 160},
        "base_price": 150,
        "synonyms": ["mango", "mangoes", "aam", "आम"],
    },
    "tomato": {
        "category": "Produce", "unit": "kg",
        "brands": {}, "base_price": 40,
        "synonyms": ["tomato", "tomatoes", "tamatar", "टमाटर", "tomate"],
    },
    "potato": {
        "category": "Produce", "unit": "kg",
        "brands": {}, "base_price": 30,
        "synonyms": ["potato", "potatoes", "aloo", "आलू", "papa"],
    },
    "onion": {
        "category": "Produce", "unit": "kg",
        "brands": {}, "base_price": 35,
        "synonyms": ["onion", "onions", "pyaz", "प्याज", "cebolla"],
    },
    "spinach": {
        "category": "Produce", "unit": "bunch",
        "brands": {}, "base_price": 25,
        "synonyms": ["spinach", "palak", "पालक", "espinaca"],
    },
    "carrot": {
        "category": "Produce", "unit": "kg",
        "brands": {}, "base_price": 45,
        "synonyms": ["carrot", "carrots", "gajar", "गाजर", "zanahoria"],
    },
    "grapes": {
        "category": "Produce", "unit": "kg",
        "brands": {}, "base_price": 90,
        "synonyms": ["grapes", "angoor", "अंगूर", "uvas"],
    },
    "watermelon": {
        "category": "Produce", "unit": "kg",
        "brands": {}, "base_price": 40,
        "synonyms": ["watermelon", "tarbooz", "sandia"],
    },
    "cucumber": {
        "category": "Produce", "unit": "kg",
        "brands": {}, "base_price": 35,
        "synonyms": ["cucumber", "kheera", "खीरा", "pepino"],
    },
    "capsicum": {
        "category": "Produce", "unit": "kg",
        "brands": {}, "base_price": 60,
        "synonyms": ["capsicum", "bell pepper", "shimla mirch", "pimiento"],
    },
    "garlic": {
        "category": "Produce", "unit": "kg",
        "brands": {}, "base_price": 180,
        "synonyms": ["garlic", "lahsun", "लहसुन", "ajo"],
    },
    "ginger": {
        "category": "Produce", "unit": "kg",
        "brands": {}, "base_price": 120,
        "synonyms": ["ginger", "adrak", "अदरक", "jengibre"],
    },
    "lemon": {
        "category": "Produce", "unit": "kg",
        "brands": {}, "base_price": 60,
        "synonyms": ["lemon", "lemons", "nimbu", "नींबू", "limon"],
    },
    "cauliflower": {
        "category": "Produce", "unit": "piece",
        "brands": {}, "base_price": 35,
        "synonyms": ["cauliflower", "gobi", "गोभी", "coliflor"],
    },
    "cabbage": {
        "category": "Produce", "unit": "piece",
        "brands": {}, "base_price": 30,
        "synonyms": ["cabbage", "patta gobi", "repollo"],
    },
    "peas": {
        "category": "Produce", "unit": "kg",
        "brands": {}, "base_price": 60,
        "synonyms": ["peas", "matar", "मटर", "guisantes"],
    },
    "broccoli": {
        "category": "Produce", "unit": "kg",
        "brands": {}, "base_price": 90,
        "synonyms": ["broccoli", "brocoli"],
    },
    "pineapple": {
        "category": "Produce", "unit": "piece",
        "brands": {}, "base_price": 70,
        "synonyms": ["pineapple", "ananas", "अनानास", "pina"],
    },
    "papaya": {
        "category": "Produce", "unit": "kg",
        "brands": {}, "base_price": 40,
        "synonyms": ["papaya", "papita", "पपीता"],
    },
    "pomegranate": {
        "category": "Produce", "unit": "kg",
        "brands": {}, "base_price": 150,
        "synonyms": ["pomegranate", "anar", "अनार", "granada"],
    },
    "strawberry": {
        "category": "Produce", "unit": "pack",
        "brands": {}, "base_price": 90,
        "synonyms": ["strawberry", "strawberries", "fresa"],
    },
    "guava": {
        "category": "Produce", "unit": "kg",
        "brands": {}, "base_price": 60,
        "synonyms": ["guava", "amrud", "अमरूद", "guayaba"],
    },

    # --------------------------------------------------------------- Bakery
    "bread": {
        "category": "Bakery", "unit": "loaf",
        "brands": {"Britannia": 42, "Modern": 45, "Harvest Gold": 48},
        "base_price": 45,
        "synonyms": ["bread", "double roti", "pan"],
    },
    "multigrain bread": {
        "category": "Bakery", "unit": "loaf",
        "brands": {"Britannia": 62, "Harvest Gold": 68},
        "base_price": 65,
        "synonyms": ["multigrain bread", "brown bread"],
    },
    "bun": {
        "category": "Bakery", "unit": "pack",
        "brands": {"Britannia": 32, "Modern": 35},
        "base_price": 35,
        "synonyms": ["bun", "buns", "pav"],
    },
    "cake": {
        "category": "Bakery", "unit": "box",
        "brands": {"Britannia": 90, "Monginis": 350},
        "base_price": 150,
        "synonyms": ["cake", "pastel"],
    },
    "croissant": {
        "category": "Bakery", "unit": "piece",
        "brands": {"Modern": 45},
        "base_price": 45,
        "synonyms": ["croissant"],
    },
    "tortilla": {
        "category": "Bakery", "unit": "pack",
        "brands": {"Del Monte": 90},
        "base_price": 90,
        "synonyms": ["tortilla", "wrap", "roti wrap"],
    },

    # -------------------------------------------------------------- Snacks
    "chips": {
        "category": "Snacks", "unit": "pack",
        "brands": {"Lays": 20, "Bingo": 18, "Pringles": 99},
        "base_price": 20,
        "synonyms": ["chips", "kurkure", "papas fritas"],
    },
    "cookies": {
        "category": "Snacks", "unit": "pack",
        "brands": {"Britannia": 35, "Parle": 30, "Oreo": 40},
        "base_price": 40,
        "synonyms": ["cookies", "biscuits", "biscuit", "galletas"],
    },
    "chocolate": {
        "category": "Snacks", "unit": "bar",
        "brands": {"Cadbury": 45, "Nestle": 50, "Ferrero": 90},
        "base_price": 50,
        "synonyms": ["chocolate", "chocolates"],
    },
    "popcorn": {
        "category": "Snacks", "unit": "pack",
        "brands": {"Act II": 30, "Orville": 120},
        "base_price": 30,
        "synonyms": ["popcorn"],
    },
    "nuts": {
        "category": "Snacks", "unit": "pack",
        "brands": {"Happilo": 250, "Tulsi": 220},
        "base_price": 250,
        "synonyms": ["nuts", "dry fruits", "badam", "kaju", "frutos secos"],
    },
    "namkeen": {
        "category": "Snacks", "unit": "pack",
        "brands": {"Haldiram's": 55, "Bikaji": 50},
        "base_price": 50,
        "synonyms": ["namkeen", "bhujia", "mixture"],
    },
    "granola bar": {
        "category": "Snacks", "unit": "pack",
        "brands": {"Yoga Bar": 40, "Kellogg's": 45},
        "base_price": 40,
        "synonyms": ["granola bar", "muesli bar", "energy bar"],
    },

    # ----------------------------------------------------------- Beverages
    "water": {
        "category": "Beverages", "unit": "bottle",
        "brands": {"Bisleri": 20, "Kinley": 20, "Aquafina": 22},
        "base_price": 20,
        "synonyms": ["water", "pani", "पानी", "agua"],
    },
    "juice": {
        "category": "Beverages", "unit": "liter",
        "brands": {"Real": 100, "Tropicana": 115},
        "base_price": 100,
        "synonyms": ["juice", "ras", "jugo"],
    },
    "soda": {
        "category": "Beverages", "unit": "bottle",
        "brands": {"Coca-Cola": 40, "Pepsi": 40, "Sprite": 40},
        "base_price": 40,
        "synonyms": ["soda", "cold drink"],
    },
    "coffee": {
        "category": "Beverages", "unit": "pack",
        "brands": {"Nescafe": 250, "Bru": 220},
        "base_price": 250,
        "synonyms": ["coffee", "cafe"],
    },
    "tea": {
        "category": "Beverages", "unit": "pack",
        "brands": {"Tata Tea": 150, "Lipton": 140},
        "base_price": 150,
        "synonyms": ["tea", "chai", "चाय", "te"],
    },
    "energy drink": {
        "category": "Beverages", "unit": "can",
        "brands": {"Red Bull": 125, "Sting": 40},
        "base_price": 90,
        "synonyms": ["energy drink", "red bull"],
    },
    "milkshake": {
        "category": "Beverages", "unit": "bottle",
        "brands": {"Amul": 45},
        "base_price": 45,
        "synonyms": ["milkshake"],
    },

    # ------------------------------------------------------------- Staples
    "rice": {
        "category": "Staples", "unit": "kg",
        "brands": {"India Gate": 75, "Daawat": 80},
        "base_price": 70,
        "synonyms": ["rice", "chawal", "चावल", "arroz"],
    },
    "flour": {
        "category": "Staples", "unit": "kg",
        "brands": {"Aashirvaad": 48, "Pillsbury": 46},
        "base_price": 45,
        "synonyms": ["flour", "atta", "आटा", "harina"],
    },
    "sugar": {
        "category": "Staples", "unit": "kg",
        "brands": {}, "base_price": 45,
        "synonyms": ["sugar", "cheeni", "चीनी", "azucar"],
    },
    "salt": {
        "category": "Staples", "unit": "kg",
        "brands": {"Tata Salt": 20},
        "base_price": 20,
        "synonyms": ["salt", "namak", "नमक", "sal"],
    },
    "oil": {
        "category": "Staples", "unit": "liter",
        "brands": {"Fortune": 150, "Saffola": 165},
        "base_price": 150,
        "synonyms": ["oil", "tel", "तेल", "aceite"],
    },
    "lentils": {
        "category": "Staples", "unit": "kg",
        "brands": {}, "base_price": 110,
        "synonyms": ["lentils", "dal", "दाल", "lentejas"],
    },
    "pasta": {
        "category": "Staples", "unit": "pack",
        "brands": {"Barilla": 110, "Del Monte": 90},
        "base_price": 90,
        "synonyms": ["pasta"],
    },
    "besan": {
        "category": "Staples", "unit": "kg",
        "brands": {"Aashirvaad": 90},
        "base_price": 90,
        "synonyms": ["besan", "gram flour", "chickpea flour"],
    },
    "poha": {
        "category": "Staples", "unit": "kg",
        "brands": {}, "base_price": 60,
        "synonyms": ["poha", "flattened rice", "पोहा"],
    },
    "semolina": {
        "category": "Staples", "unit": "kg",
        "brands": {}, "base_price": 55,
        "synonyms": ["semolina", "suji", "rava", "सूजी"],
    },
    "oats": {
        "category": "Staples", "unit": "pack",
        "brands": {"Quaker": 140, "Saffola": 130},
        "base_price": 135,
        "synonyms": ["oats", "avena"],
    },
    "quinoa": {
        "category": "Staples", "unit": "pack",
        "brands": {"24 Mantra": 320},
        "base_price": 320,
        "synonyms": ["quinoa"],
    },

    # ------------------------------------------------------ Spices & Sauces
    "turmeric": {
        "category": "Spices & Condiments", "unit": "pack",
        "brands": {"Everest": 45, "MDH": 42},
        "base_price": 45,
        "synonyms": ["turmeric", "haldi", "हल्दी"],
    },
    "chili powder": {
        "category": "Spices & Condiments", "unit": "pack",
        "brands": {"Everest": 55, "MDH": 50},
        "base_price": 55,
        "synonyms": ["chili powder", "chilli powder", "mirchi powder"],
    },
    "cumin": {
        "category": "Spices & Condiments", "unit": "pack",
        "brands": {"Everest": 60, "MDH": 55},
        "base_price": 60,
        "synonyms": ["cumin", "jeera", "जीरा"],
    },
    "garam masala": {
        "category": "Spices & Condiments", "unit": "pack",
        "brands": {"Everest": 65, "MDH": 60},
        "base_price": 65,
        "synonyms": ["garam masala"],
    },
    "ketchup": {
        "category": "Spices & Condiments", "unit": "bottle",
        "brands": {"Kissan": 110, "Heinz": 130},
        "base_price": 115,
        "synonyms": ["ketchup", "tomato sauce"],
    },
    "mayonnaise": {
        "category": "Spices & Condiments", "unit": "jar",
        "brands": {"Veeba": 120, "Hellmann's": 180},
        "base_price": 130,
        "synonyms": ["mayonnaise", "mayo"],
    },
    "mustard sauce": {
        "category": "Spices & Condiments", "unit": "bottle",
        "brands": {"Kissan": 90},
        "base_price": 90,
        "synonyms": ["mustard sauce", "mustard"],
    },
    "soy sauce": {
        "category": "Spices & Condiments", "unit": "bottle",
        "brands": {"Ching's": 85, "Kikkoman": 250},
        "base_price": 95,
        "synonyms": ["soy sauce"],
    },
    "vinegar": {
        "category": "Spices & Condiments", "unit": "bottle",
        "brands": {"Tops": 40},
        "base_price": 40,
        "synonyms": ["vinegar", "sirka"],
    },
    "honey": {
        "category": "Spices & Condiments", "unit": "jar",
        "brands": {"Dabur": 180, "Patanjali": 150},
        "base_price": 170,
        "synonyms": ["honey", "shahad", "शहद", "miel"],
    },
    "jam": {
        "category": "Spices & Condiments", "unit": "jar",
        "brands": {"Kissan": 110, "Druk": 130},
        "base_price": 115,
        "synonyms": ["jam", "mermelada"],
    },
    "peanut butter": {
        "category": "Spices & Condiments", "unit": "jar",
        "brands": {"Pintola": 240, "Sundrop": 220},
        "base_price": 230,
        "synonyms": ["peanut butter"],
    },
    "cereal": {
        "category": "Spices & Condiments", "unit": "pack",
        "brands": {"Kellogg's": 210, "Bagrry's": 190},
        "base_price": 200,
        "synonyms": ["cereal", "cornflakes"],
    },

    # -------------------------------------------------------- Personal Care
    "toothpaste": {
        "category": "Personal Care", "unit": "tube",
        "brands": {"Colgate": 90, "Sensodyne": 130, "Pepsodent": 80},
        "base_price": 90,
        "synonyms": ["toothpaste", "pasta dental"],
    },
    "toothbrush": {
        "category": "Personal Care", "unit": "piece",
        "brands": {"Colgate": 35, "Oral-B": 55},
        "base_price": 40,
        "synonyms": ["toothbrush", "cepillo de dientes"],
    },
    "shampoo": {
        "category": "Personal Care", "unit": "bottle",
        "brands": {"Head & Shoulders": 180, "Dove": 190, "Sunsilk": 150},
        "base_price": 180,
        "synonyms": ["shampoo", "champu"],
    },
    "conditioner": {
        "category": "Personal Care", "unit": "bottle",
        "brands": {"Dove": 195, "Tresemme": 210},
        "base_price": 200,
        "synonyms": ["conditioner"],
    },
    "soap": {
        "category": "Personal Care", "unit": "bar",
        "brands": {"Lux": 38, "Dove": 55, "Lifebuoy": 32},
        "base_price": 40,
        "synonyms": ["soap", "sabun", "साबुन", "jabon"],
    },
    "body wash": {
        "category": "Personal Care", "unit": "bottle",
        "brands": {"Dove": 210, "Nivea": 195},
        "base_price": 200,
        "synonyms": ["body wash", "shower gel"],
    },
    "razor": {
        "category": "Personal Care", "unit": "piece",
        "brands": {"Gillette": 120, "Bic": 60},
        "base_price": 100,
        "synonyms": ["razor", "shaving razor"],
    },
    "sanitary pads": {
        "category": "Personal Care", "unit": "pack",
        "brands": {"Whisper": 95, "Stayfree": 90},
        "base_price": 95,
        "synonyms": ["sanitary pads", "pads"],
    },
    "deodorant": {
        "category": "Personal Care", "unit": "can",
        "brands": {"Axe": 190, "Nivea": 210, "Fogg": 220},
        "base_price": 200,
        "synonyms": ["deodorant", "deo", "perfume spray"],
    },
    "face wash": {
        "category": "Personal Care", "unit": "tube",
        "brands": {"Himalaya": 110, "Garnier": 140},
        "base_price": 120,
        "synonyms": ["face wash"],
    },
    "sunscreen": {
        "category": "Personal Care", "unit": "tube",
        "brands": {"Lakme": 250, "Neutrogena": 450},
        "base_price": 300,
        "synonyms": ["sunscreen", "sunblock"],
    },

    # ----------------------------------------------------------- Household
    "detergent": {
        "category": "Household", "unit": "pack",
        "brands": {"Surf Excel": 200, "Ariel": 210, "Tide": 190},
        "base_price": 200,
        "synonyms": ["detergent", "washing powder"],
    },
    "dishwash liquid": {
        "category": "Household", "unit": "bottle",
        "brands": {"Vim": 95, "Pril": 110},
        "base_price": 100,
        "synonyms": ["dishwash liquid", "dish soap", "vim"],
    },
    "floor cleaner": {
        "category": "Household", "unit": "bottle",
        "brands": {"Lizol": 180, "Domex": 160},
        "base_price": 170,
        "synonyms": ["floor cleaner"],
    },
    "toilet cleaner": {
        "category": "Household", "unit": "bottle",
        "brands": {"Harpic": 95, "Domex": 90},
        "base_price": 95,
        "synonyms": ["toilet cleaner", "harpic"],
    },
    "tissue paper": {
        "category": "Household", "unit": "pack",
        "brands": {"Origami": 60, "Bumtum": 55},
        "base_price": 60,
        "synonyms": ["tissue paper", "tissues", "napkins"],
    },
    "garbage bags": {
        "category": "Household", "unit": "pack",
        "brands": {"Ezee": 90},
        "base_price": 90,
        "synonyms": ["garbage bags", "trash bags", "dustbin bags"],
    },
    "air freshener": {
        "category": "Household", "unit": "can",
        "brands": {"Godrej Aer": 180, "Ambi Pur": 195},
        "base_price": 190,
        "synonyms": ["air freshener", "room freshener"],
    },

    # ------------------------------------------------------------ Baby Care
    "diapers": {
        "category": "Baby Care", "unit": "pack",
        "brands": {"Pampers": 550, "Huggies": 520},
        "base_price": 540,
        "synonyms": ["diapers", "nappies"],
    },
    "baby wipes": {
        "category": "Baby Care", "unit": "pack",
        "brands": {"Pampers": 150, "Himalaya": 130},
        "base_price": 140,
        "synonyms": ["baby wipes", "wipes"],
    },
    "baby food": {
        "category": "Baby Care", "unit": "pack",
        "brands": {"Cerelac": 250, "Farex": 210},
        "base_price": 230,
        "synonyms": ["baby food", "cerelac"],
    },
    "baby powder": {
        "category": "Baby Care", "unit": "bottle",
        "brands": {"Johnson's": 150, "Himalaya": 130},
        "base_price": 140,
        "synonyms": ["baby powder", "talcum powder"],
    },

    # ------------------------------------------------------------- Pet Care
    "dog food": {
        "category": "Pet Care", "unit": "pack",
        "brands": {"Pedigree": 450, "Royal Canin": 900},
        "base_price": 500,
        "synonyms": ["dog food"],
    },
    "cat food": {
        "category": "Pet Care", "unit": "pack",
        "brands": {"Whiskas": 380, "Royal Canin": 850},
        "base_price": 420,
        "synonyms": ["cat food"],
    },
    "pet treats": {
        "category": "Pet Care", "unit": "pack",
        "brands": {"Pedigree": 150, "Whiskas": 140},
        "base_price": 150,
        "synonyms": ["pet treats", "dog treats", "cat treats"],
    },

    # -------------------------------------------------------------- Frozen
    "ice cream": {
        "category": "Frozen", "unit": "tub",
        "brands": {"Amul": 150, "Kwality Walls": 180, "Baskin Robbins": 350},
        "base_price": 180,
        "synonyms": ["ice cream", "helado"],
    },
    "frozen peas": {
        "category": "Frozen", "unit": "pack",
        "brands": {"Safal": 60},
        "base_price": 60,
        "synonyms": ["frozen peas"],
    },
    "frozen paratha": {
        "category": "Frozen", "unit": "pack",
        "brands": {"ID": 90, "Haldiram's": 100},
        "base_price": 95,
        "synonyms": ["frozen paratha", "paratha"],
    },
    "frozen nuggets": {
        "category": "Frozen", "unit": "pack",
        "brands": {"Godrej Yummiez": 180, "Venky's": 170},
        "base_price": 175,
        "synonyms": ["frozen nuggets", "chicken nuggets"],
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


def get_brands(canonical_item_name: str):
    """Returns the dict of {brand_name: price} for an item, or {} if none."""
    entry = PRODUCT_CATALOG.get(canonical_item_name)
    return entry["brands"] if entry else {}


def get_price(canonical_item_name: str, brand: str = None):
    """
    Resolve the price to charge for an item, optionally for a specific brand.
    Falls back to base_price if no brand is given or the brand isn't in the
    catalog for that item.
    """
    entry = PRODUCT_CATALOG.get(canonical_item_name)
    if not entry:
        return None
    if brand and brand in entry["brands"]:
        return entry["brands"][brand]
    return entry["base_price"]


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
        "list": ["show my list", "what's on my list", "whats on my list",
                 "read my list", "print my list", "show list", "read list",
                 "what do i have", "my list"],
        "code": "en-US",
    },
    "es": {
        "add": ["añade", "agrega", "necesito", "quiero", "compra"],
        "remove": ["quita", "elimina", "borra"],
        "search": ["busca", "encuentra", "muéstrame"],
        "update": ["cambia", "actualiza", "aumenta", "pon"],
        "list": ["muestra mi lista", "lee mi lista", "que hay en mi lista",
                 "mi lista"],
        "code": "es-ES",
    },
    "hi": {
        "add": ["जोड़ो", "चाहिए", "खरीदो", "डालो"],
        "remove": ["हटाओ", "निकालो"],
        "search": ["ढूंढो", "खोजो"],
        "update": ["बदलो", "बढ़ाओ", "करदो"],
        "list": ["मेरी सूची दिखाओ", "मेरी लिस्ट दिखाओ", "सूची पढ़ो", "लिस्ट पढ़ो"],
        "code": "hi-IN",
    },
}
