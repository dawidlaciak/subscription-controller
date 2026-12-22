from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field

from .models import BillingCycle, Category


class SubscriptionCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    price: Decimal = Field(gt=0, decimal_places=2)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    cycle: BillingCycle
    next_payment_date: date
    category: Category


class SubscriptionRead(SubscriptionCreate):
    id: int = Field(gt=0)
