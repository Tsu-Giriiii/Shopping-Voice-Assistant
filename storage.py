"""
Simple JSON-file-backed storage for the shopping list.

Not a database -- this is a demo app, so a single db.json file on disk is
enough. Every function reads the file, mutates it, and writes it back, so
state survives server restarts.

Item shape stored in "list":
  {id, name, category, quantity, unit, brand, price, subtotal}

`brand` and `price`/`subtotal` are optional (None) for items added without
a brand -- price still gets filled in from data.get_price's base price by
the caller in app.py, so `subtotal` is always available once an item is on
the list.
"""
import json
import os
import threading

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


def add_item(name, category, quantity, unit, brand=None, price=None):
    """
    Adds an item to the list, or -- if an item of the same name AND same
    brand is already on the list -- increments its quantity instead of
    creating a duplicate row. (Two different brands of the same item are
    kept as separate rows, since they have different prices.)
    """
    with _lock:
        data = _load()

        for existing in data["list"]:
            if existing["name"] == name and existing.get("brand") == brand:
                existing["quantity"] += quantity
                if unit and not existing.get("unit"):
                    existing["unit"] = unit
                existing["subtotal"] = round(existing["quantity"] * (existing.get("price") or 0), 2)
                data["history"][name] = data["history"].get(name, 0) + 1
                data["last_item"] = name
                _save(data)
                return existing

        item = {
            "id": data["next_id"],
            "name": name,
            "category": category,
            "quantity": quantity,
            "unit": unit,
            "brand": brand,
            "price": price,
            "subtotal": round(quantity * price, 2) if price is not None else None,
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
                    item["subtotal"] = round(quantity * item["price"], 2)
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
