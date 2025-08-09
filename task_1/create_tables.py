# create_tables.py
import os
import psycopg2

DB_HOST = os.getenv("PGHOST", "localhost")
DB_PORT = os.getenv("PGPORT", "15432")
DB_NAME = os.getenv("PGDATABASE", "srm")
DB_USER = os.getenv("PGUSER", "postgres")
DB_PASS = os.getenv("PGPASSWORD", "567234")

SCHEMA_SQL = """
BEGIN;

-- Drop (для відтворюваності)
DROP TABLE IF EXISTS tasks CASCADE;
DROP TABLE IF EXISTS status CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- Таблиця users
CREATE TABLE users (
    id        SERIAL PRIMARY KEY,
    fullname  VARCHAR(100) NOT NULL,
    email     VARCHAR(100) NOT NULL UNIQUE
);

-- Таблиця status
CREATE TABLE status (
    id    SERIAL PRIMARY KEY,
    name  VARCHAR(50) NOT NULL UNIQUE
);

-- Таблиця tasks
CREATE TABLE tasks (
    id          SERIAL PRIMARY KEY,
    title       VARCHAR(100) NOT NULL,
    description TEXT,
    status_id   INTEGER NOT NULL REFERENCES status(id) ON UPDATE CASCADE,
    user_id     INTEGER NOT NULL REFERENCES users(id)  ON DELETE CASCADE ON UPDATE CASCADE
);

-- Базові статуси
INSERT INTO status (name) VALUES
    ('new'),
    ('in progress'),
    ('completed')
ON CONFLICT (name) DO NOTHING;

COMMIT;
"""

def main():
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
    )
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(SCHEMA_SQL)
        print("✅ Таблиці створено успішно, базові статуси додано.")
    finally:
        conn.close()

if __name__ == "__main__":
    main()