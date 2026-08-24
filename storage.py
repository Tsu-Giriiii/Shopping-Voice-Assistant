"""
Very small JSON-file-backed persistence layer.
Good enough for an assessment project; swap for SQLite/Postgres in production.
File is created automatically on first run.
"""
import json
import os
import threading

DB_PATH = os.path.join(os.path.dirname(__file__), "db.json")
_lock = threading.Lock()

_DEFAULT_DB = {
    "list": [],        # [{id, name, category, quantity, unit}]
    "history": {},      # {item_name: times_added}
    "next_id": 1,
    "last_item": None,  # canonical name of the most recently added/updated item
}


def _load():
    if not os.path.exists(DB_PATH):
        _save(_DEFAULT_DB)
    with open(DB_PATH, "r") as f:
        db = json.load(f)
    db.setdefault("last_item", None)  # backwards-compat for older db.json files
    return db


def _save(db):
    with open(DB_PATH, "w") as f:
        json.dump(db, f, indent=2)


def get_list():
    with _lock:
        return _load()["list"]


def add_item(name: str, category: str, quantity: int = 1, unit: str = None):
    with _lock:
        db = _load()
        for it in db["list"]:
            if it["name"].lower() == name.lower():
                it["quantity"] += quantity
                if unit:
                    it["unit"] = unit
                db["history"][name.lower()] = db["history"].get(name.lower(), 0) + 1
                db["last_item"] = name.lower()
                _save(db)
                return it

        item = {
            "id": db["next_id"],
            "name": name,
            "category": category,
            "quantity": quantity,
            "unit": unit,
        }
        db["list"].append(item)
        db["next_id"] += 1
        db["history"][name.lower()] = db["history"].get(name.lower(), 0) + 1
        db["last_item"] = name.lower()
        _save(db)
        return item


def set_quantity(name: str, quantity: int, unit: str = None):
    """Sets (not increments) an existing item's quantity. Returns the item or None."""
    with _lock:
        db = _load()
        for it in db["list"]:
            if it["name"].lower() == name.lower():
                it["quantity"] = quantity
                if unit:
                    it["unit"] = unit
                db["last_item"] = name.lower()
                _save(db)
                return it
        return None


def remove_item(name: str):
    with _lock:
        db = _load()
        before = len(db["list"])
        db["list"] = [it for it in db["list"] if it["name"].lower() != name.lower()]
        if db.get("last_item") == name.lower():
            db["last_item"] = None
        _save(db)
        return before != len(db["list"])


def get_history():
    with _lock:
        return _load()["history"]


def get_last_item():
    with _lock:
        return _load().get("last_item")


def clear_list():
    with _lock:
        db = _load()
        db["list"] = []
        db["last_item"] = None
        _save(db)
