from datetime import date
from decimal import Decimal
from fastapi import APIRouter, HTTPException, Path, status
from pydantic import BaseModel, Field
from typing import Literal

router = APIRouter()


class SubscriptionCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    price: Decimal = Field(gt=0, decimal_places=2)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    cycle: Literal["miesięczny", "roczny"]
    next_payment_date: date
    category: Literal["rozrywka", "zdrowie", "oprogramowanie", "zakupy", "edukacja"]


class SubscriptionRead(SubscriptionCreate):
    id: int = Field(gt=0)


SUBSCRIPTIONS: list[SubscriptionRead] = [
    SubscriptionRead(
        id=1,
        name="Netflix",
        price=Decimal("55.00"),
        currency="PLN",
        cycle="miesięczny",
        next_payment_date=date(2027, 1, 1),
        category="rozrywka",
    ),
    SubscriptionRead(
        id=2,
        name="Fitatu",
        price=Decimal("250.00"),
        currency="PLN",
        cycle="roczny",
        next_payment_date=date(2027, 1, 1),
        category="zdrowie",
    ),
]


@router.get(
    "/subscriptions",
    response_model=list[SubscriptionRead],
    status_code=status.HTTP_200_OK,
)
def read_all_subscriptions():
    return SUBSCRIPTIONS


@router.post(
    "/subscriptions/add",
    response_model=SubscriptionCreate,
    status_code=status.HTTP_201_CREATED,
)
def create_subscription(request_subscription: SubscriptionRead):
    new_subscription = SubscriptionRead(**request_subscription.model_dump())

    SUBSCRIPTIONS.append(new_subscription)
    return request_subscription


@router.get(
    "/subscriptions/{subscription_id}",
    response_model=SubscriptionRead,
    status_code=status.HTTP_200_OK,
)
def read_subscription(subscription_id: int = Path(gt=0)):
    for subscription in SUBSCRIPTIONS:
        if subscription.id == subscription_id:
            return subscription

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="Subscription not found."
    )


@router.put(
    "/subscriptions/{subscription_id}",
    response_model=SubscriptionRead,
    status_code=status.HTTP_200_OK,
)
def edit_subscription(
    request_subscription: SubscriptionCreate,
    subscription_id: int = Path(gt=0),
):
    for index, subscription in enumerate(SUBSCRIPTIONS):
        if subscription.id == subscription_id:
            updated = SubscriptionRead(
                id=subscription_id,
                **request_subscription.model_dump(),
            )
            SUBSCRIPTIONS[index] = updated
            return updated

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Subscription not found.",
    )


@router.delete(
    "/subscription/{subscription_id}", status_code=status.HTTP_204_NO_CONTENT
)
def delete_subscription(subscription_id: int = Path(gt=0)):
    for index, subscription in enumerate(SUBSCRIPTIONS):
        if subscription.id == subscription_id:
            del SUBSCRIPTIONS[index]
            return

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Subscription not found.",
    )
