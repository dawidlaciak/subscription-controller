from datetime import date
from decimal import Decimal
from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field
from typing import Annotated

from .models import BillingCycle, Category


class SubscriptionCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    price: Decimal = Field(gt=0, decimal_places=2)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    cycle: BillingCycle
    next_payment_date: date
    category: Category
    notes: str | None = None
    user_id: int = Field(gt=0)


class SubscriptionRead(SubscriptionCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class UserCreate(BaseModel):
    email: Annotated[EmailStr, AfterValidator(str.lower)] = Field(max_length=254)
    password: str = Field(min_length=8, max_length=255)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr


class UserAuthenticationResponse(BaseModel):
    access_token: str
    token_type: str
