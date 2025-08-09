-- schema.sql
BEGIN;


DROP TABLE IF EXISTS tasks CASCADE;
DROP TABLE IF EXISTS status CASCADE;
DROP TABLE IF EXISTS users CASCADE;

CREATE TABLE users (
    id        SERIAL PRIMARY KEY,
    fullname  VARCHAR(100) NOT NULL,
    email     VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE status (
    id    SERIAL PRIMARY KEY,
    name  VARCHAR(50) NOT NULL UNIQUE
);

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