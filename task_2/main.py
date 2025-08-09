# main.py
"""
MongoDB CRUD для колекції котів.
Документ має вигляд:
{
    "_id": ObjectId(...),
    "name": "barsik",
    "age": 3,
    "features": ["ходить в капці", "дає себе гладити", "рудий"]
}
"""

import os
import sys
from typing import List, Optional, Dict, Any
from pymongo import MongoClient, ASCENDING
from pymongo.collection import Collection
from pymongo.errors import PyMongoError, DuplicateKeyError
import argparse


# === Конфіг: можна перевизначити змінними середовища ===
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("MONGO_DB", "cats_db")
COLLECTION_NAME = os.getenv("MONGO_COLLECTION", "cats")


def get_collection() -> Collection:
    """Повертає підключення до колекції та гарантує індекс унікальності name."""
    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
    db = client[DB_NAME]
    col = db[COLLECTION_NAME]
    # Унікальний індекс на name, щоб ім’я кота не дублювалось
    col.create_index([("name", ASCENDING)], unique=True)
    return col


# ==========================
# CRUD-функції
# ==========================

def create_cat(name: str, age: int, features: Optional[List[str]] = None) -> Optional[str]:
    """
    Create: додає нового кота.
    Повертає _id як рядок або None, якщо запис уже існує.
    """
    if not name or age is None:
        raise ValueError("Потрібні 'name' та 'age'.")
    if age < 0:
        raise ValueError("Вік не може бути від’ємним.")
    features = features or []

    doc = {"name": name, "age": age, "features": features}
    col = get_collection()
    try:
        res = col.insert_one(doc)
        return str(res.inserted_id)
    except DuplicateKeyError:
        print(f"[WARN] Кіт з ім’ям '{name}' вже існує.", file=sys.stderr)
        return None
    except PyMongoError as e:
        print(f"[ERROR] Create failed: {e}", file=sys.stderr)
        return None


def read_all() -> List[Dict[str, Any]]:
    """Read: повертає список усіх котів."""
    col = get_collection()
    try:
        return list(col.find({}, {"_id": 0}))  # без _id для охайного виводу
    except PyMongoError as e:
        print(f"[ERROR] Read all failed: {e}", file=sys.stderr)
        return []


def read_by_name(name: str) -> Optional[Dict[str, Any]]:
    """Read: знаходить кота за ім’ям."""
    col = get_collection()
    try:
        return col.find_one({"name": name}, {"_id": 0})
    except PyMongoError as e:
        print(f"[ERROR] Read by name failed: {e}", file=sys.stderr)
        return None


def update_age(name: str, new_age: int) -> bool:
    """Update: оновлює вік кота за ім’ям. Повертає True, якщо щось оновлено."""
    if new_age < 0:
        raise ValueError("Вік не може бути від’ємним.")
    col = get_collection()
    try:
        res = col.update_one({"name": name}, {"$set": {"age": new_age}})
        return res.modified_count > 0
    except PyMongoError as e:
        print(f"[ERROR] Update age failed: {e}", file=sys.stderr)
        return False


def add_feature(name: str, feature: str) -> bool:
    """
    Update: додає нову характеристику до features.
    Використовує $addToSet, щоб уникати дублікатів.
    """
    if not feature:
        raise ValueError("Порожня характеристика не допускається.")
    col = get_collection()
    try:
        res = col.update_one({"name": name}, {"$addToSet": {"features": feature}})
        return res.modified_count > 0
    except PyMongoError as e:
        print(f"[ERROR] Add feature failed: {e}", file=sys.stderr)
        return False


def delete_by_name(name: str) -> bool:
    """Delete: видаляє одного кота за ім’ям. True, якщо видалено."""
    col = get_collection()
    try:
        res = col.delete_one({"name": name})
        return res.deleted_count > 0
    except PyMongoError as e:
        print(f"[ERROR] Delete by name failed: {e}", file=sys.stderr)
        return False


def delete_all() -> int:
    """Delete: видаляє ВСІ записи. Повертає кількість видалених документів."""
    col = get_collection()
    try:
        res = col.delete_many({})
        return res.deleted_count
    except PyMongoError as e:
        print(f"[ERROR] Delete all failed: {e}", file=sys.stderr)
        return 0


# ==========================
# CLI (argparse)
# ==========================

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="CRUD для котів у MongoDB (PyMongo).")
    sub = p.add_subparsers(dest="cmd", required=True)

    # create
    sp = sub.add_parser("create", help="Створити кота")
    sp.add_argument("--name", required=True)
    sp.add_argument("--age", type=int, required=True)
    sp.add_argument("--feature", action="append", help="Можна вказати кілька разів", default=[])

    # read-all
    sub.add_parser("read-all", help="Показати всіх котів")

    # read-by-name
    sp = sub.add_parser("read", help="Знайти кота за ім’ям")
    sp.add_argument("--name", required=True)

    # update-age
    sp = sub.add_parser("update-age", help="Оновити вік кота за ім’ям")
    sp.add_argument("--name", required=True)
    sp.add_argument("--age", type=int, required=True)

    # add-feature
    sp = sub.add_parser("add-feature", help="Додати характеристику коту")
    sp.add_argument("--name", required=True)
    sp.add_argument("--feature", required=True)

    # delete-by-name
    sp = sub.add_parser("delete", help="Видалити кота за ім’ям")
    sp.add_argument("--name", required=True)

    # delete-all
    sub.add_parser("delete-all", help="Видалити всіх котів (НЕБЕЗПЕЧНО)")

    return p


def main():
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.cmd == "create":
            _id = create_cat(args.name, args.age, args.feature)
            print("Створено." if _id else "Не створено (можливо, дубль).")

        elif args.cmd == "read-all":
            for doc in read_all():
                print(doc)

        elif args.cmd == "read":
            doc = read_by_name(args.name)
            print(doc if doc else "Не знайдено.")

        elif args.cmd == "update-age":
            ok = update_age(args.name, args.age)
            print("Оновлено." if ok else "Нічого не оновлено (кота не знайдено).")

        elif args.cmd == "add-feature":
            ok = add_feature(args.name, args.feature)
            print("Додано." if ok else "Нічого не додано (кота не знайдено або фіча вже є).")

        elif args.cmd == "delete":
            ok = delete_by_name(args.name)
            print("Видалено." if ok else "Нічого не видалено (кота не знайдено).")

        elif args.cmd == "delete-all":
            count = delete_all()
            print(f"Видалено документів: {count}")

    except ValueError as ve:
        print(f"[INPUT ERROR] {ve}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()