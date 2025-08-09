#!/usr/bin/env bash
set -euo pipefail

# docker run -d --name mongo-secure -p 27017:27017 \
#   -e MONGO_INITDB_ROOT_USERNAME=admin -e MONGO_INITDB_ROOT_PASSWORD=pass mongo:7
export MONGODB_URI="${MONGODB_URI:-mongodb://admin:pass@localhost:27017/?authSource=admin}"
export MONGO_DB="${MONGO_DB:-cats_db}"
export MONGO_COLLECTION="${MONGO_COLLECTION:-cats}"

echo "== Delete all (чистий старт) =="
python main.py delete-all || true

echo "== Create =="
python main.py create --name barsik --age 3 --feature "ходить в капці" --feature "рудий"
python main.py create --name murzik --age 2 --feature "сірий"

echo "== Read all =="
python main.py read-all

echo "== Read by name (barsik) =="
python main.py read --name barsik

echo "== Update age (barsik -> 4) =="
python main.py update-age --name barsik --age 4
python main.py read --name barsik

echo "== Add feature (murzik) =="
python main.py add-feature --name murzik --feature "дає себе гладити"
python main.py read --name murzik

echo "== Duplicate create (barsik) — має попередити і не створити =="
python main.py create --name barsik --age 5

echo "== Delete by name (barsik) =="
python main.py delete --name barsik
python main.py read-all

echo "== Delete all (фінальна очистка) =="
python main.py delete-all
python main.py read-all

echo "✔ Done"