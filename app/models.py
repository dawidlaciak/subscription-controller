from datetime import date
from decimal import Decimal
from sqlalchemy import CheckConstraint, Enum, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column
from typing import get_args

from .database import Base
from .types import BillingCycle, Category


class Subscription(Base):
    __tablename__ = "subscriptions"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    price: Mapped[Decimal] = mapped_column(Numeric(precision=10, scale=2))
    currency: Mapped[str] = mapped_column(String(3))
    cycle: Mapped[BillingCycle] = mapped_column(
        Enum(
            *get_args(BillingCycle),
            name="billing_cycle_enum",
            native_enum=False,
            create_constraint=True,
        )
    )
    first_payment_date: Mapped[date] = mapped_column()
    next_payment_date: Mapped[date] = mapped_column()
    category: Mapped[Category] = mapped_column(
        Enum(
            *get_args(Category),
            name="category_enum",
            native_enum=False,
            create_constraint=True,
        )
    )
    notes: Mapped[str | None] = mapped_column(String(500))
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )

    __table_args__ = (
        CheckConstraint("length(currency) = 3", name="check_currency_length"),
    )


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), index=True, unique=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
