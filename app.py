"""
Voice Command Shopping Assistant - Flask backend.

Endpoints:
  GET  /                      -> serves the frontend
  GET  /api/list               -> current shopping list
  POST /api/command             -> body: {text, lang}. Parses a voice command
                                    and executes it (add/remove/search/update).
  GET  /api/suggestions        -> smart suggestions (history / seasonal / substitutes)
  POST /api/list/clear         -> empties the list (utility for demos)
"""
import datetime
from flask import Flask, request, jsonify, render_template

import storage
from nlp import parse_command
from data import categorize, get_substitutes, SEASONAL_ITEMS, LANGUAGE_KEYWORDS, PRODUCT_CATALOG

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/languages")
def languages():
    return jsonify({code: v["code"] for code, v in LANGUAGE_KEYWORDS.items()})


@app.route("/api/list", methods=["GET"])
def get_list():
    return jsonify({"list": storage.get_list()})


@app.route("/api/list/clear", methods=["POST"])
def clear_list():
    storage.clear_list()
    return jsonify({"ok": True})


@app.route("/api/command", methods=["POST"])
def command():
    payload = request.get_json(force=True) or {}
    text = (payload.get("text") or "").strip()
    lang = payload.get("lang", "en")

    if not text:
        return jsonify({"error": "empty transcript"}), 400

    parsed = parse_command(text, lang=lang)
    intent = parsed["intent"]
    response = {"parsed": parsed}

    # --- ADD -----------------------------------------------------------
    if intent == "add":
        if not parsed["matched"]:
            response["action"] = "rejected"
            response["message"] = (
                f"\"{parsed['item_text'] or text}\" doesn't look like a shoppable "
                f"item I recognize, so I didn't add it. Try naming a grocery item."
            )
            return jsonify(response)

        name = parsed["resolved_item"]
        category = categorize(name)
        item = storage.add_item(name, category, parsed["quantity"], parsed["unit"])
        response["action"] = "added"
        response["item"] = item
        subs = get_substitutes(name)
        if subs:
            response["substitute_suggestion"] = {"for_item": name, "options": subs}

    # --- UPDATE (change quantity) --------------------------------------
    elif intent == "update":
        if parsed["is_pronoun_reference"]:
            name = storage.get_last_item()
            if not name:
                response["action"] = "error"
                response["message"] = "I don't have a recent item to update. Try naming the item directly."
                return jsonify(response)
        elif parsed["matched"]:
            name = parsed["resolved_item"]
        else:
            response["action"] = "rejected"
            response["message"] = f"I couldn't tell which item you meant by \"{parsed['item_text']}\"."
            return jsonify(response)

        updated = storage.set_quantity(name, parsed["quantity"], parsed["unit"])
        if updated:
            response["action"] = "updated"
            response["item"] = updated
        else:
            response["action"] = "error"
            response["message"] = f"\"{name}\" isn't on your list yet, so there's nothing to update."

    # --- REMOVE ----------------------------------------------------------
    elif intent == "remove":
        name = parsed["resolved_item"] if parsed["matched"] else parsed["item_text"]
        removed = storage.remove_item(name)
        response["action"] = "removed" if removed else "not_found"
        response["item_name"] = name

    # --- SEARCH (against the product catalog, not just the current list) --
    elif intent == "search":
        query_text = parsed["item_text"]
        candidates = []
        if parsed["matched"]:
            candidates = [parsed["resolved_item"]]
        elif query_text:
            # loose substring search across catalog names as a fallback
            candidates = [name for name in PRODUCT_CATALOG if query_text.lower() in name]

        results = []
        for name in candidates:
            info = PRODUCT_CATALOG[name]
            if parsed["brand"] and parsed["brand"] not in info["brands"]:
                continue
            if parsed["price_filter"]:
                pf = parsed["price_filter"]
                if pf["op"] == "lt" and not info["price"] < pf["value"]:
                    continue
                if pf["op"] == "gt" and not info["price"] > pf["value"]:
                    continue
            results.append({
                "name": name, "category": info["category"], "price": info["price"],
                "unit": info["unit"], "brands": info["brands"],
            })

        response["action"] = "search_results"
        response["results"] = results

    return jsonify(response)


@app.route("/api/suggestions", methods=["GET"])
def suggestions():
    history = storage.get_history()
    current_list = {it["name"].lower() for it in storage.get_list()}

    frequent = sorted(history.items(), key=lambda kv: kv[1], reverse=True)
    running_low = [
        {"item": name, "message": f"It looks like you're running low on {name}."}
        for name, count in frequent
        if name not in current_list and count >= 1
    ][:5]

    month = datetime.datetime.now().month
    seasonal = [
        {"item": name, "message": f"{name.title()} is in season right now."}
        for name in SEASONAL_ITEMS.get(month, [])
        if name not in current_list
    ]

    return jsonify({"running_low": running_low, "seasonal": seasonal})


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
