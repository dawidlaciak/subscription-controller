from datetime import date
from decimal import Decimal
from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field
from typing import Annotated

from .types import BillingCycle, Category

EMAIL_MAX_LENGTH = 254
PASSWORD_MAX_LENGTH = 255


class SubscriptionCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    cycle: BillingCycle
    first_payment_date: date
    category: Category
    notes: str | None = Field(default=None, max_length=500)


class SubscriptionRead(SubscriptionCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    next_payment_date: date


class UserCreate(BaseModel):
    email: Annotated[EmailStr, AfterValidator(str.lower)] = Field(
        max_length=EMAIL_MAX_LENGTH
    )
    password: str = Field(min_length=8, max_length=PASSWORD_MAX_LENGTH)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr


class UserAuthenticationResponse(BaseModel):
    access_token: str
    token_type: str
