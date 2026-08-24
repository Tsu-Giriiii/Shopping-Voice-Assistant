"""
Simple JSON-file-backed storage for the shopping list.

Not a database -- this is a demo app, so a single db.json file on disk is
enough. Every function reads the file, mutates it, and writes it back, so
state survives server restarts.

Item shape stored in "list":
  {id, name, category, quantity, unit, brand, price, subtotal}

`brand` is optional (None) for items added without a brand. `price` is the
per-catalog-unit price (e.g. Rs 60/liter for milk) and is filled in by the
caller in app.py via data.get_price / data.compute_price. `subtotal` is the
actual amount for the quantity+unit on the row -- it is unit-aware (see
data.compute_price), so "500 ml milk" and "1 liter milk" have different
subtotals even though they're the same catalog item at the same price.

v2: add_item/set_quantity now accept an explicit `subtotal` rather than
always deriving it as quantity * price, so unit conversion (data.py) can
supply the correct fraction/multiple. If no subtotal is given they still
fall back to the old quantity * price behavior for backwards compatibility.
"""
import json
import os
import threading

from data import compute_price

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "db.json")
_lock = threading.Lock()

_DEFAULT_DB = {"list": [], "history": {}, "next_id": 1, "last_item": None}


def _load():
    if not os.path.exists(DB_PATH):
        return dict(_DEFAULT_DB)
    with open(DB_PATH, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            data = dict(_DEFAULT_DB)
    for key, default in _DEFAULT_DB.items():
        data.setdefault(key, default)
    return data


def _save(data):
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def get_list():
    with _lock:
        return _load()["list"]


def get_history():
    with _lock:
        return _load()["history"]


def get_last_item():
    with _lock:
        return _load()["last_item"]


def clear_list():
    with _lock:
        data = _load()
        data["list"] = []
        _save(data)


def add_item(name, category, quantity, unit, brand=None, price=None, subtotal=None):
    """
    Adds an item to the list, or -- if an item of the same name AND same
    brand is already on the list -- increments its quantity instead of
    creating a duplicate row. (Two different brands of the same item are
    kept as separate rows, since they have different prices.)

    `subtotal` should already be unit-aware (see data.compute_price) --
    it's what gets stored/displayed as-is for a brand-new row. If omitted,
    falls back to quantity * price.
    """
    with _lock:
        data = _load()

        for existing in data["list"]:
            if existing["name"] == name and existing.get("brand") == brand:
                existing["quantity"] += quantity
                if unit and not existing.get("unit"):
                    existing["unit"] = unit
                if existing.get("price") is not None:
                    _, new_subtotal = compute_price(
                        name, brand, existing["quantity"], existing.get("unit")
                    )
                    existing["subtotal"] = new_subtotal
                data["history"][name] = data["history"].get(name, 0) + 1
                data["last_item"] = name
                _save(data)
                return existing

        if subtotal is None and price is not None:
            subtotal = round(quantity * price, 2)

        item = {
            "id": data["next_id"],
            "name": name,
            "category": category,
            "quantity": quantity,
            "unit": unit,
            "brand": brand,
            "price": price,
            "subtotal": subtotal,
        }
        data["list"].append(item)
        data["next_id"] += 1
        data["history"][name] = data["history"].get(name, 0) + 1
        data["last_item"] = name
        _save(data)
        return item


def set_quantity(name, quantity, unit=None):
    with _lock:
        data = _load()
        for item in data["list"]:
            if item["name"] == name:
                item["quantity"] = quantity
                if unit:
                    item["unit"] = unit
                if item.get("price") is not None:
                    _, subtotal = compute_price(name, item.get("brand"), quantity, item.get("unit"))
                    item["subtotal"] = subtotal
                data["last_item"] = name
                _save(data)
                return item
        return None


def remove_item(name):
    with _lock:
        data = _load()
        before = len(data["list"])
        data["list"] = [it for it in data["list"] if it["name"] != name]
        removed = len(data["list"]) < before
        if removed:
            _save(data)
        return removed
