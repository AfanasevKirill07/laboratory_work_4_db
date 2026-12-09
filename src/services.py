"""Задание 3, второй механизм: оптимистичная блокировка (compare-and-set).

Блокировок на чтение нет. Решение принимается по старым значениям, а запись
проходит только если строка не изменилась (UPDATE ... WHERE balance = old).
Иначе транзакция откатывается, перечитывает данные и пробует снова.
Вторая покупка в итоге честно получает InsufficientFundsError.
"""
from sqlalchemy import update
from models import User, Product, Order

class OutOfStockError(Exception): pass
class InsufficientFundsError(Exception): pass

class _Conflict(Exception):
    """Строку успели изменить между чтением и записью."""

MAX_ATTEMPTS = 20

def create_order(session, user_id, product_id):
    for _ in range(MAX_ATTEMPTS):
        try:
            with session.begin():
                user = session.get(User, user_id)
                if user is None:
                    raise LookupError("Пользователь не найден")
                product = session.get(Product, product_id)
                if product is None:
                    raise LookupError("Товар не найден")
                price = product.price
                if product.stock <= 0:
                    raise OutOfStockError("Товара нет в наличии")
                if user.balance < price:
                    raise InsufficientFundsError("Недостаточно средств")
                old_balance, old_stock = user.balance, product.stock
                r1 = session.execute(
                    update(User)
                    .where(User.id == user_id, User.balance == old_balance)
                    .values(balance=old_balance - price)
                    .execution_options(synchronize_session=False))
                r2 = session.execute(
                    update(Product)
                    .where(Product.id == product_id, Product.stock == old_stock)
                    .values(stock=old_stock - 1)
                    .execution_options(synchronize_session=False))
                if r1.rowcount != 1 or r2.rowcount != 1:
                    raise _Conflict()
                session.add(Order(user_id=user_id, product_id=product_id, amount=price))
            return
        except _Conflict:
            continue
    raise RuntimeError("Слишком много конфликтов записи")
