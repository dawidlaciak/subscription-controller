"""create subscriptions table

Revision ID: 1357d86da9cf
Revises:
Create Date: 2026-12-25 10:50:44.225211

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "1357d86da9cf"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "subscriptions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("price", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column(
            "cycle",
            sa.Enum(
                "miesięczny",
                "roczny",
                name="billing_cycle_enum",
                native_enum=False,
                create_constraint=True,
            ),
            nullable=False,
        ),
        sa.Column("next_payment_date", sa.Date(), nullable=False),
        sa.Column(
            "category",
            sa.Enum(
                "rozrywka",
                "zdrowie",
                "oprogramowanie",
                "zakupy",
                "edukacja",
                name="category_enum",
                native_enum=False,
                create_constraint=True,
            ),
            nullable=False,
        ),
        sa.CheckConstraint("length(currency) = 3", name="check_currency_length"),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("subscriptions")
