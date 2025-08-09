# seed.py
import os, random
from faker import Faker
import psycopg2
from psycopg2.extras import execute_values

DB_URL = os.getenv("DATABASE_URL", "postgresql://postgres:567234@localhost:15432/srm")

N_USERS = 20
N_TASKS = 120
fake = Faker()

def main():
    conn = psycopg2.connect(DB_URL)
    conn.autocommit = False
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM status ORDER BY id;")
            statuses = [r[0] for r in cur.fetchall()]

            users = [(fake.name(), fake.unique.email()) for _ in range(N_USERS)]
            execute_values(cur,
                "INSERT INTO users (fullname, email) VALUES %s RETURNING id;",
                users)
            user_ids = [r[0] for r in cur.fetchall()]

            tasks = []
            for _ in range(N_TASKS):
                tasks.append((
                    fake.sentence(nb_words=5)[:100],
                    fake.paragraph(nb_sentences=3),
                    random.choice(statuses),
                    random.choice(user_ids),
                ))
            execute_values(cur,
                "INSERT INTO tasks (title, description, status_id, user_id) VALUES %s;",
                tasks)

        conn.commit()
        print(f"Seeded: {len(user_ids)} users, {len(tasks)} tasks")
    except:
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    main()