-- queries.sql

-- 🔹 Параметри (міняй під себе)
\set user_id 1
\set status 'new'

\echo '1) Усі завдання певного користувача (:user_id)'
SELECT t.*
FROM tasks t
WHERE t.user_id = :user_id;

\echo '2) Завдання зі статусом :status (через підзапит)'
SELECT *
FROM tasks
WHERE status_id = (SELECT id FROM status WHERE name = :status);

\echo '3) Оновити статус першої задачі користувача (:user_id) -> "in progress"'
UPDATE tasks
SET status_id = (SELECT id FROM status WHERE name = 'in progress')
WHERE id = (
  SELECT id FROM tasks
  WHERE user_id = :user_id
  ORDER BY id
  LIMIT 1
)
RETURNING id, title, status_id;

\echo '4) Користувачі без жодного завдання'
SELECT u.*
FROM users u
WHERE u.id NOT IN (SELECT DISTINCT user_id FROM tasks);

\echo '5) Додати нове завдання для користувача :user_id (status=new)'
INSERT INTO tasks (title, description, status_id, user_id)
VALUES (
  'New task from queries.sql',
  'Auto-created for demo',
  (SELECT id FROM status WHERE name = 'new'),
  :user_id
)
RETURNING id AS new_task_id, title \gset

\echo '  -> створено завдання з id = :new_task_id'
SELECT :new_task_id::int AS inserted_task_id;

\echo '6) Усі незавершені завдання (status != completed)'
SELECT t.*
FROM tasks t
WHERE t.status_id <> (SELECT id FROM status WHERE name = 'completed');

\echo '7) Видалити конкретне завдання (щойно вставлене)'
DELETE FROM tasks
WHERE id = :new_task_id::int
RETURNING id AS deleted_task_id, title;

\echo '8) Користувачі з email LIKE ''%@gmail.com'''
SELECT *
FROM users
WHERE email LIKE '%@gmail.com';

\echo '9) Оновити імʼя користувача (першого за id)'
UPDATE users
SET fullname = fullname || ' (Updated)'
WHERE id = (SELECT id FROM users ORDER BY id LIMIT 1)
RETURNING id, fullname;

\echo '10) Кількість завдань для кожного статусу'
SELECT s.name AS status, COUNT(t.id) AS task_count
FROM status s
LEFT JOIN tasks t ON t.status_id = s.id
GROUP BY s.name
ORDER BY s.name;

\echo '11) Завдання користувачів із доменом email LIKE ''%@example.com'''
SELECT t.*
FROM tasks t
JOIN users u ON u.id = t.user_id
WHERE u.email LIKE '%@example.com';

\echo '12) Завдання без опису (NULL або порожній рядок)'
SELECT *
FROM tasks
WHERE description IS NULL OR description = '';

\echo '13) Користувачі та їхні завдання у статусі "in progress" (INNER JOIN)'
SELECT u.fullname, u.email, t.id AS task_id, t.title
FROM tasks t
JOIN users u  ON u.id = t.user_id
JOIN status s ON s.id = t.status_id
WHERE s.name = 'in progress'
ORDER BY u.fullname, t.id;

\echo '14) Користувачі та кількість їхніх завдань (LEFT JOIN + GROUP BY)'
SELECT u.id, u.fullname, u.email, COUNT(t.id) AS tasks_count
FROM users u
LEFT JOIN tasks t ON t.user_id = u.id
GROUP BY u.id, u.fullname, u.email
ORDER BY u.fullname;