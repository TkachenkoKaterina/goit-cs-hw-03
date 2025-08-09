Проєкт: Коти у MongoDB
======================

Опис
-----
Цей проєкт реалізує CRUD-операції (Create, Read, Update, Delete) з використанням MongoDB та бібліотеки PyMongo.
Кожен документ у колекції містить інформацію про кота:

{
    "name": "barsik",
    "age": 3,
    "features": ["ходить в капці", "дає себе гладити", "рудий"]
}

Вимоги
------
- Python 3.10+ (рекомендовано Python 3.12)
- Встановлений MongoDB (локально через Docker або MongoDB Atlas)
- Віртуальне середовище Python
- Бібліотеки з requirements.txt

Встановлення залежностей
------------------------
1. Активуйте віртуальне середовище:
   python -m venv .venv
   source .venv/bin/activate    # Linux / MacOS
   .venv\Scripts\activate       # Windows

2. Встановіть залежності:
   pip install -r requirements.txt

Запуск MongoDB (локально через Docker)
---------------------------------------
docker run -d --name mongo-secure \
  -p 27017:27017 \
  -e MONGO_INITDB_ROOT_USERNAME=admin \
  -e MONGO_INITDB_ROOT_PASSWORD=pass \
  mongo:7

Параметри підключення
---------------------
Експортуйте змінну середовища:
export MONGODB_URI="mongodb://admin:pass@localhost:27017/?authSource=admin"

Основні команди
---------------
- Створити кота:
  python main.py create --name barsik --age 3 --feature "ходить в капці" --feature "рудий"

- Вивести всіх котів:
  python main.py read-all

- Знайти кота за ім'ям:
  python main.py read --name barsik

- Оновити вік:
  python main.py update-age --name barsik --age 4

- Додати характеристику:
  python main.py add-feature --name barsik --feature "дає себе гладити"

- Видалити кота:
  python main.py delete --name barsik

- Видалити всіх котів:
  python main.py delete-all

Тестування
----------
У проєкті є скрипт test_mongo.sh, який проганяє всі CRUD-операції автоматично.
Запуск:
chmod +x test_mongo.sh
./test_mongo.sh

Автор
-----
Робота виконана згідно з вимогами домашнього завдання з використанням PyMongo та MongoDB.