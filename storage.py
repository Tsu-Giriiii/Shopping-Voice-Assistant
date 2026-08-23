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
    "list": [],       # [{id, name, category, quantity}]
    "history": {},     # {item_name: times_added}
    "next_id": 1,
}


def _load():
    if not os.path.exists(DB_PATH):
        _save(_DEFAULT_DB)
    with open(DB_PATH, "r") as f:
        return json.load(f)


def _save(db):
    with open(DB_PATH, "w") as f:
        json.dump(db, f, indent=2)


def get_list():
    with _lock:
        return _load()["list"]


def add_item(name: str, category: str, quantity: int = 1):
    with _lock:
        db = _load()
        # if item already on list, just bump quantity
        for it in db["list"]:
            if it["name"].lower() == name.lower():
                it["quantity"] += quantity
                db["history"][name.lower()] = db["history"].get(name.lower(), 0) + 1
                _save(db)
                return it

        item = {
            "id": db["next_id"],
            "name": name,
            "category": category,
            "quantity": quantity,
        }
        db["list"].append(item)
        db["next_id"] += 1
        db["history"][name.lower()] = db["history"].get(name.lower(), 0) + 1
        _save(db)
        return item


def remove_item(name: str):
    with _lock:
        db = _load()
        before = len(db["list"])
        db["list"] = [it for it in db["list"] if it["name"].lower() != name.lower()]
        _save(db)
        return before != len(db["list"])


def get_history():
    with _lock:
        return _load()["history"]


def clear_list():
    with _lock:
        db = _load()
        db["list"] = []
        _save(db)
