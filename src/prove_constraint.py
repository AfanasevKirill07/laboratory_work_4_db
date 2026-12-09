"""Доказательство задания 5: база отклоняет отрицательный баланс и склад.

Скрипт намеренно списывает больше, чем есть, без проверки в коде.
Ожидание: IntegrityError от базы, значения до и после одинаковые.
Запуск: python setup.py && alembic stamp base && alembic upgrade head && python prove_constraint.py
(setup.py пересоздаёт таблицы без ограничений, поэтому версию миграций
сбрасываем в base перед накаткой: иначе upgrade решит, что уже готово.)
"""
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from db import engine, SessionLocal

def show(title):
    with engine.connect() as c:
        bal = c.execute(text("SELECT balance FROM users WHERE id = 1")).scalar_one()
        stock = c.execute(text("SELECT stock FROM products WHERE id = 1")).scalar_one()
    print(f"{title}: alice.balance={bal}, товар.stock={stock}")

def attempt(label, sql):
    print(f"\n-- {label}\n   SQL: {sql}")
    try:
        with SessionLocal.begin() as s:
            s.execute(text(sql))
        print("   УСПЕХ — база записала отрицательное значение (ограничение не работает!)")
    except IntegrityError as e:
        print("   ОТКАЗ БАЗЫ:", str(e.orig).strip().splitlines()[0])

show("ДО")
attempt("списать 500 с баланса (есть 100)",
        "UPDATE users SET balance = balance - 500 WHERE id = 1")
attempt("списать 1000 единиц склада (есть 100)",
        "UPDATE products SET stock = stock - 1000 WHERE id = 1")
show("ПОСЛЕ")
