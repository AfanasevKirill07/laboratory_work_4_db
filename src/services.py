"""create_order уровня вашего ДЗ, с защитой от конкуренции.

Задание 2: строка пользователя блокируется SELECT ... FOR UPDATE. Вторая
транзакция ждёт коммита первой и уже читает свежий баланс.
"""
from sqlalchemy import select
from models import User, Product, Order

class OutOfStockError(Exception): pass
class InsufficientFundsError(Exception): pass

def create_order(session, user_id, product_id):
    with session.begin():
        user = session.execute(
            select(User).where(User.id == user_id).with_for_update()
        ).scalar_one_or_none()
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
        user.balance -= price
        product.stock -= 1
        session.add(Order(user_id=user_id, product_id=product_id, amount=price))
