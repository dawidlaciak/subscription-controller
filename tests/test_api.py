import pytest

from datetime import date

EXAMPLE_SUBSCRIPTION = {
    "name": "Netflix",
    "price": "49.99",
    "currency": "PLN",
    "cycle": "miesięczny",
    "first_payment_date": "2027-01-31",
    "category": "rozrywka",
}

NEW_SUBSCRIPTION = {
    "name": "Spotify",
    "price": "39.99",
    "currency": "PLN",
    "cycle": "miesięczny",
    "first_payment_date": "2026-11-30",
    "category": "rozrywka",
}


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200


@pytest.mark.parametrize(
    "method, path",
    [
        ("get", "/subscriptions"),
        ("post", "/subscriptions"),
        ("get", "/subscriptions/1"),
        ("put", "/subscriptions/1"),
        ("delete", "/subscriptions/1"),
        ("get", "/subscriptions/upcoming"),
        ("get", "/users/me"),
    ],
)
def test_subscription_endpoints_require_token(client, method, path):
    response = getattr(client, method)(path)

    assert response.status_code == 401


def test_user_a_isolated_from_user_b(client, register_and_login):
    user_a = register_and_login("a@user.com")
    user_b = register_and_login("b@user.com")

    subscription_request = client.post(
        "/subscriptions", json=EXAMPLE_SUBSCRIPTION, headers=user_a
    )
    assert subscription_request.status_code == 201

    subscription_id = subscription_request.json()["id"]

    user_a_request = client.get(f"/subscriptions/{subscription_id}", headers=user_a)
    assert user_a_request.status_code == 200

    user_b_request = client.get(f"/subscriptions/{subscription_id}", headers=user_b)
    assert user_b_request.status_code == 404

    user_b_request = client.put(
        f"/subscriptions/{subscription_id}", json=NEW_SUBSCRIPTION, headers=user_b
    )
    assert user_b_request.status_code == 404
    assert user_a_request.json()["name"] == EXAMPLE_SUBSCRIPTION["name"]

    user_b_request = client.delete(f"/subscriptions/{subscription_id}", headers=user_b)
    assert user_b_request.status_code == 404

    user_a_request = client.get("/subscriptions", headers=user_a)
    assert user_a_request.status_code == 200
    assert len(user_a_request.json()) == 1

    user_b_request = client.get("/subscriptions", headers=user_b)
    assert user_b_request.status_code == 200
    assert len(user_b_request.json()) == 0


def test_post_computes_next_payment_date(client, register_and_login, frozen_today):
    user = register_and_login("user@example.com")
    subscription_request = client.post(
        "/subscriptions", json=EXAMPLE_SUBSCRIPTION, headers=user
    )

    assert subscription_request.status_code == 201
    assert subscription_request.json()["next_payment_date"] == "2027-02-28"


def test_put_with_changed_cycle_computes_next_payment_date(
    client, register_and_login, frozen_today
):
    user = register_and_login("user@example.com")
    subscription_request = client.post(
        "/subscriptions", json=EXAMPLE_SUBSCRIPTION, headers=user
    )

    assert subscription_request.status_code == 201
    assert subscription_request.json()["next_payment_date"] == "2027-02-28"

    updated = {**EXAMPLE_SUBSCRIPTION, "cycle": "roczny"}

    subscription_id = subscription_request.json()["id"]
    subscription_put_request = client.put(
        f"/subscriptions/{subscription_id}", json=updated, headers=user
    )

    assert subscription_put_request.status_code == 200
    assert subscription_put_request.json()["next_payment_date"] == "2028-01-31"


def test_post_ignores_user_id_from_body(client, register_and_login):
    user_a = register_and_login("a@user.com")
    user_b = register_and_login("b@user.com")

    b_id = client.get("/users/me", headers=user_b).json()["id"]
    new_subscription_request = client.post("/subscriptions", json={**EXAMPLE_SUBSCRIPTION, "user_id": b_id}, headers=user_a)

    assert new_subscription_request.status_code == 201

    a_subscriptions = client.get("/subscriptions", headers=user_a)
    b_subscriptions = client.get("/subscriptions", headers=user_b)

    assert len(a_subscriptions.json()) == 1
    assert len(b_subscriptions.json()) == 0


def test_upcoming_returns_payments_within_days_sorted(
    client, register_and_login, frozen_today, monkeypatch
):
    user = register_and_login("user@example.com")

    def create(name, first_payment_date):
        payload = {
            **EXAMPLE_SUBSCRIPTION,
            "name": name,
            "first_payment_date": first_payment_date,
        }
        response = client.post("/subscriptions", json=payload, headers=user)
        assert response.status_code == 201

    monkeypatch.setattr(
        "app.routers.subscriptions.today_utc", lambda: date(2027, 2, 14)
    )
    create("yesterday", "2027-02-14")

    monkeypatch.setattr(
        "app.routers.subscriptions.today_utc", lambda: frozen_today
    )

    create("plus7", "2027-02-22")
    create("plus8", "2027-02-23")
    create("today", "2027-02-15")
    create("plus3", "2027-02-18")

    def upcoming_names(days):
        response = client.get(f"/subscriptions/upcoming?days={days}", headers=user)
        assert response.status_code == 200
        return [item["name"] for item in response.json()]

    assert upcoming_names(7) == ["today", "plus3", "plus7"]
    assert upcoming_names(3) == ["today", "plus3"]


@pytest.mark.parametrize(
    "path",
    [
        ("/subscriptions/upcoming?days=0"),
        ("/subscriptions/upcoming?days=-5"),
        ("/subscriptions/upcoming?days=abc"),
    ],
)
def test_upcoming_with_incorrect_days(client, register_and_login, path):
    user = register_and_login("user@example.com")
    assert client.get(path, headers=user).status_code == 422


@pytest.mark.parametrize(
    "field, value",
    [
        ("currency", "pln"),
        ("price", "9.999"),
        ("notes", "a" * 501),
    ],
)
def test_post_subscription_with_incorrect_values(client, register_and_login, field, value):
    user = register_and_login("user@example.com")
    assert client.post("/subscriptions", json={**EXAMPLE_SUBSCRIPTION, field: value}, headers=user).status_code == 422