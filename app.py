"""
Voice Command Shopping Assistant - Flask backend.

Endpoints:
  GET  /                      -> serves the frontend
  GET  /api/list               -> current shopping list
  POST /api/command             -> body: {text, lang}. Parses a voice command
                                    and executes it (add/remove/search).
  GET  /api/suggestions        -> smart suggestions (history / seasonal / substitutes)
  POST /api/list/clear         -> empties the list (utility for demos)
"""
import datetime
from flask import Flask, request, jsonify, render_template

import storage
from nlp import parse_command
from data import categorize, get_substitutes, SEASONAL_ITEMS, LANGUAGE_KEYWORDS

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
    item_name = parsed["item"]
    quantity = parsed["quantity"]

    response = {"parsed": parsed}

    if intent == "add":
        category = categorize(item_name)
        item = storage.add_item(item_name, category, quantity)
        response["action"] = "added"
        response["item"] = item
        subs = get_substitutes(item_name)
        if subs:
            response["substitute_suggestion"] = {
                "for_item": item_name,
                "options": subs,
            }

    elif intent == "remove":
        removed = storage.remove_item(item_name)
        response["action"] = "removed" if removed else "not_found"
        response["item_name"] = item_name

    elif intent == "search":
        current = storage.get_list()
        matches = [it for it in current if item_name.lower() in it["name"].lower()]
        if parsed["price_filter"]:
            # demo data has no real prices; filter kept for completeness/extension
            pass
        response["action"] = "search_results"
        response["results"] = matches

    return jsonify(response)


@app.route("/api/suggestions", methods=["GET"])
def suggestions():
    history = storage.get_history()
    current_list = {it["name"].lower() for it in storage.get_list()}

    # 1. "Running low" style suggestions: frequently bought items not currently on list
    frequent = sorted(history.items(), key=lambda kv: kv[1], reverse=True)
    running_low = [
        {"item": name, "message": f"It looks like you're running low on {name}."}
        for name, count in frequent
        if name not in current_list and count >= 1
    ][:5]

    # 2. Seasonal suggestions based on current month
    month = datetime.datetime.now().month
    seasonal = [
        {"item": name, "message": f"{name.title()} is in season right now."}
        for name in SEASONAL_ITEMS.get(month, [])
        if name not in current_list
    ]

    return jsonify({
        "running_low": running_low,
        "seasonal": seasonal,
    })


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
