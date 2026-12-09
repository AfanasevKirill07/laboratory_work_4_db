"""Ограничение в схеме: баланс и склад не бывают отрицательными.

Защита на уровне приложения (FOR UPDATE в services.py) не даёт ошибке
случиться при штатной работе. CHECK-ограничение не даёт записать
отрицательное значение, даже если код где-то ошибётся: база отклонит
UPDATE целиком.

Миграция накатывается на уже созданную схему (setup.py её не пересоздаёт).
"""
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_users_balance_nonnegative", "users", "balance >= 0")
    op.create_check_constraint(
        "ck_products_stock_nonnegative", "products", "stock >= 0")


def downgrade() -> None:
    op.drop_constraint("ck_products_stock_nonnegative", "products", type_="check")
    op.drop_constraint("ck_users_balance_nonnegative", "users", type_="check")
