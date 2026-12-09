"""create_order уровня вашего ДЗ, с защитой от конкуренции.

Задание 2: строка пользователя блокируется SELECT ... FOR UPDATE.
Задание 4: строка товара блокируется тем же способом. Защита баланса не
закрывала склад: два разных покупателя блокировали две разные строки
пользователей и одну и ту же строку товара не блокировали вовсе.

Порядок блокировок фиксирован: сначала пользователь, потом товар. Так две
транзакции не могут встать друг на друга в обратном порядке (deadlock).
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
        product = session.execute(
            select(Product).where(Product.id == product_id).with_for_update()
        ).scalar_one_or_none()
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
