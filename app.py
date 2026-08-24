"""
Voice Command Shopping Assistant - Flask backend.

Endpoints:
  GET  /                      -> serves the frontend
  GET  /api/list               -> current shopping list
  POST /api/command             -> body: {text, lang}. Parses a voice command
                                    and executes it (add/remove/search/update/
                                    list/clear/print).
  GET  /api/suggestions        -> smart suggestions (history / seasonal / substitutes)
  POST /api/list/clear         -> empties the list (button / "clear my list")
  GET  /api/list/pdf           -> generates and downloads the list as a PDF
                                    (button / "print my list")
"""
import datetime
import io

from flask import Flask, request, jsonify, render_template, send_file
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas as pdf_canvas

import storage
from nlp import parse_command
from data import (
    categorize, get_substitutes, get_price, get_brands,
    compute_price, infer_pricing_unit,
    SEASONAL_ITEMS, LANGUAGE_KEYWORDS, PRODUCT_CATALOG,
)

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


@app.route("/api/list/pdf", methods=["GET"])
def list_pdf():
    """Renders the current list as a simple, categorized PDF and returns it
    as a file download. Used by both the "Download PDF" button and the
    "print my list" / "download my list" voice command."""
    items = storage.get_list()
    buf = io.BytesIO()
    c = pdf_canvas.Canvas(buf, pagesize=A4)
    width, height = A4
    margin = 20 * mm
    y = height - margin

    def new_page():
        nonlocal y
        c.showPage()
        y = height - margin

    c.setFont("Helvetica-Bold", 18)
    c.drawString(margin, y, "Shopping List")
    y -= 8 * mm
    c.setFont("Helvetica", 9)
    c.drawString(margin, y, datetime.datetime.now().strftime("%d %b %Y, %I:%M %p"))
    y -= 12 * mm
    c.setLineWidth(0.5)
    c.line(margin, y, width - margin, y)
    y -= 10 * mm

    if not items:
        c.setFont("Helvetica", 11)
        c.drawString(margin, y, "Your shopping list is empty.")
    else:
        groups = {}
        for it in items:
            groups.setdefault(it["category"], []).append(it)

        grand_total = 0
        for category in sorted(groups):
            cat_items = groups[category]
            if y < margin + 20 * mm:
                new_page()
            c.setFont("Helvetica-Bold", 13)
            c.drawString(margin, y, category)
            y -= 7 * mm

            c.setFont("Helvetica", 10.5)
            for it in cat_items:
                if y < margin + 15 * mm:
                    new_page()
                unit = f" {it['unit']}" if it.get("unit") else ""
                brand = f" ({it['brand']})" if it.get("brand") else ""
                qty = it["quantity"]
                qty_str = str(int(qty)) if float(qty).is_integer() else str(qty)
                line = f"-  {it['name'].title()}{brand}   x{qty_str}{unit}"
                c.drawString(margin + 4 * mm, y, line)
                if it.get("subtotal") is not None:
                    price_str = f"Rs. {it['subtotal']:.2f}"
                    c.drawRightString(width - margin, y, price_str)
                    grand_total += it["subtotal"]
                y -= 6 * mm
            y -= 5 * mm

        if y < margin + 15 * mm:
            new_page()
        c.setLineWidth(0.5)
        c.line(margin, y, width - margin, y)
        y -= 8 * mm
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin, y, "Estimated Total")
        c.drawRightString(width - margin, y, f"Rs. {grand_total:.2f}")

    c.showPage()
    c.save()
    buf.seek(0)

    filename = f"shopping_list_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
    return send_file(buf, mimetype="application/pdf", as_attachment=True, download_name=filename)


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
        brand = parsed["brand"]

        # Unit-aware pricing: scale the per-catalog-unit price by whatever
        # fraction/multiple of that unit was actually requested (e.g. 500 ml
        # of a liter-priced item is half price). infer_pricing_unit() only
        # kicks in when no unit was said at all, and only for dozen-priced
        # items (bananas, eggs), so a bare "add 4 bananas" prices 4 pieces
        # instead of silently assuming 4 dozen.
        pricing_unit = infer_pricing_unit(name, parsed["unit"])
        unit_price, subtotal = compute_price(name, brand, parsed["quantity"], pricing_unit)

        item = storage.add_item(name, category, parsed["quantity"], parsed["unit"], brand, unit_price, subtotal)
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

            # Price filter: if a brand was named, check that brand's price;
            # otherwise match if ANY brand (or the base price, for
            # unbranded items like produce) satisfies the filter.
            candidate_prices = (
                [info["brands"][parsed["brand"]]] if parsed["brand"]
                else (list(info["brands"].values()) or [info["base_price"]])
            )
            if parsed["price_filter"]:
                pf = parsed["price_filter"]
                if pf["op"] == "lt" and not any(p < pf["value"] for p in candidate_prices):
                    continue
                if pf["op"] == "gt" and not any(p > pf["value"] for p in candidate_prices):
                    continue

            results.append({
                "name": name,
                "category": info["category"],
                "unit": info["unit"],
                "base_price": info["base_price"],
                "brands": info["brands"],  # {brand: price}
            })

        response["action"] = "search_results"
        response["results"] = results

    # --- LIST (read the current list back) --------------------------------
    elif intent == "list":
        current = storage.get_list()
        response["action"] = "list_result"
        response["items"] = current
        if not current:
            response["message"] = "Your shopping list is empty."
        else:
            parts = []
            total = 0
            for it in current:
                unit = f" {it['unit']}" if it.get("unit") else ""
                brand = f" {it['brand']}" if it.get("brand") else ""
                parts.append(f"{it['quantity']}{unit}{brand} {it['name']}".strip())
                if it.get("subtotal"):
                    total += it["subtotal"]
            count_word = "item" if len(current) == 1 else "items"
            message = f"You have {len(current)} {count_word} on your list: " + ", ".join(parts) + "."
            if total:
                message += f" Estimated total: ₹{round(total, 2)}."
            response["message"] = message

    # --- CLEAR (wipe the whole list) ---------------------------------------
    elif intent == "clear":
        had_items = bool(storage.get_list())
        storage.clear_list()
        response["action"] = "cleared"
        response["message"] = "Your shopping list has been cleared." if had_items else "Your list was already empty."

    # --- PRINT (generate a downloadable PDF) --------------------------------
    elif intent == "print":
        current = storage.get_list()
        response["action"] = "print_ready"
        response["message"] = "Your list is empty, nothing to print." if not current else "Preparing your PDF…"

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
