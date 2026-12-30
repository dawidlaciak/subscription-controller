import pytest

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