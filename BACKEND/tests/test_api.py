import pytest

import app.db


# ---------- GET /health ----------

def test_health_ok(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_health_returns_503_when_database_is_down(client, monkeypatch):
    # Point the app at a port where nothing is listening
    monkeypatch.setattr(
        app.db, "DATABASE_URL", "postgresql://postgres:test@localhost:1/wiremit_test"
    )
    r = client.get("/health")
    assert r.status_code == 503


# ---------- POST /transfers ----------

def test_create_transfer_success(client):
    r = client.post(
        "/transfers", json={"customerId": 1, "recipientId": 1, "amount": "100.00"}
    )
    assert r.status_code == 201
    body = r.json()
    assert body["id"] == 13
    assert body["amount"] == "100.00"
    assert body["fee"] == "3.00"
    assert body["total"] == "103.00"
    assert body["status"] == "PENDING"


def test_create_transfer_applies_minimum_fee(client):
    r = client.post(
        "/transfers", json={"customerId": 1, "recipientId": 1, "amount": "50.00"}
    )
    assert r.status_code == 201
    assert r.json()["fee"] == "2.00"
    assert r.json()["total"] == "52.00"


@pytest.mark.parametrize("amount", ["10.00", "1000.00"])
def test_create_transfer_accepts_boundary_amounts(client, amount):
    r = client.post(
        "/transfers", json={"customerId": 1, "recipientId": 1, "amount": amount}
    )
    assert r.status_code == 201


@pytest.mark.parametrize(
    "payload, expected_text",
    [
        ({"customerId": 1, "recipientId": 1, "amount": "5"}, "between 10 and 1000"),
        ({"customerId": 1, "recipientId": 1, "amount": "9.99"}, "between 10 and 1000"),
        ({"customerId": 1, "recipientId": 1, "amount": "1000.01"}, "between 10 and 1000"),
        ({"customerId": 1, "recipientId": 1, "amount": "10.999"}, "2 decimal places"),
        ({"customerId": 1, "recipientId": 1, "amount": "abc"}, "amount"),
        ({"customerId": 1, "recipientId": 1}, "amount"),
        ({"customerId": 0, "recipientId": 1, "amount": "50"}, "customerId"),
        ({"customerId": 1, "recipientId": 1, "amount": "50", "status": "PAID"}, "status"),
        ({"customerId": 99, "recipientId": 1, "amount": "50"}, "customer 99 does not exist"),
        # recipient 3 belongs to customer 2, not customer 1
        (
            {"customerId": 1, "recipientId": 3, "amount": "50"},
            "recipient 3 does not exist for customer 1",
        ),
    ],
)
def test_create_transfer_rejects_invalid_input(client, payload, expected_text):
    r = client.post("/transfers", json=payload)
    assert r.status_code == 400
    assert expected_text in r.json()["detail"]


def test_invalid_transfer_is_not_saved(client):
    client.post("/transfers", json={"customerId": 1, "recipientId": 1, "amount": "5"})
    r = client.get("/customers/1/transfers")
    assert len(r.json()) == 5  # customer 1 has 5 seed transfers, none added


# ---------- GET /transfers/{id} ----------

def test_get_transfer(client):
    r = client.get("/transfers/1")
    assert r.status_code == 200
    assert r.json()["id"] == 1
    assert r.json()["status"] == "PAID"


def test_get_transfer_not_found(client):
    assert client.get("/transfers/9999").status_code == 404


# ---------- PATCH /transfers/{id}/cancel ----------

def test_cancel_pending_transfer(client):
    r = client.patch("/transfers/5/cancel")  # seed transfer 5 is PENDING
    assert r.status_code == 200
    assert r.json()["status"] == "CANCELLED"
    # The change was really saved
    assert client.get("/transfers/5").json()["status"] == "CANCELLED"


def test_cancel_twice_returns_409(client):
    assert client.patch("/transfers/5/cancel").status_code == 200
    r = client.patch("/transfers/5/cancel")
    assert r.status_code == 409
    assert "CANCELLED" in r.json()["detail"]


def test_cancel_paid_transfer_returns_409(client):
    r = client.patch("/transfers/1/cancel")  # seed transfer 1 is PAID
    assert r.status_code == 409
    assert client.get("/transfers/1").json()["status"] == "PAID"


def test_cancel_missing_transfer_returns_404(client):
    assert client.patch("/transfers/9999/cancel").status_code == 404


# ---------- GET /customers/{id}/transfers ----------

def test_list_customer_transfers_newest_first(client):
    r = client.get("/customers/1/transfers")
    assert r.status_code == 200
    transfers = r.json()
    assert len(transfers) == 5
    assert all(t["customerId"] == 1 for t in transfers)
    dates = [t["createdAt"] for t in transfers]
    assert dates == sorted(dates, reverse=True)


def test_list_filter_by_status(client):
    r = client.get("/customers/1/transfers?status=PAID")
    assert r.status_code == 200
    assert {t["id"] for t in r.json()} == {1, 2, 4}
    assert all(t["status"] == "PAID" for t in r.json())


def test_list_filter_is_case_insensitive(client):
    r = client.get("/customers/1/transfers?status=pending")
    assert r.status_code == 200
    assert [t["id"] for t in r.json()] == [5]


def test_list_rejects_invalid_status(client):
    assert client.get("/customers/1/transfers?status=DONE").status_code == 400


def test_list_unknown_customer_returns_404(client):
    assert client.get("/customers/99/transfers").status_code == 404


def test_customer_with_no_transfers_gets_empty_list(client):
    r = client.get("/customers/4/transfers")  # Nyasha, never sent a transfer
    assert r.status_code == 200
    assert r.json() == []

# ---------- GET /customers, recipients, summary (used by the web page) ----------

def test_list_customers(client):
    r = client.get("/customers")
    assert r.status_code == 200
    assert [c["id"] for c in r.json()] == [1, 2, 3, 4]
    assert r.json()[0]["fullName"] == "Tendai Moyo"


def test_list_recipients_only_returns_that_customers(client):
    r = client.get("/customers/1/recipients")
    assert r.status_code == 200
    assert {x["id"] for x in r.json()} == {1, 2}


def test_recipients_unknown_customer_returns_404(client):
    assert client.get("/customers/99/recipients").status_code == 404


def test_summary_for_customer_with_no_transfers(client):
    r = client.get("/customers/4/summary")
    assert r.status_code == 200
    assert r.json() == {
        "totalTransferred": "0",
        "totalFees": "0",
        "transferCount": 0,
    }


def test_summary_grows_after_a_new_transfer(client):
    before = client.get("/customers/1/summary").json()
    client.post(
        "/transfers", json={"customerId": 1, "recipientId": 1, "amount": "100.00"}
    )
    after = client.get("/customers/1/summary").json()
    assert float(after["totalTransferred"]) - float(before["totalTransferred"]) == 100
    assert float(after["totalFees"]) - float(before["totalFees"]) == 3
    assert after["transferCount"] == before["transferCount"] + 1


def test_summary_ignores_cancelled_transfers(client):
    before = client.get("/customers/1/summary").json()
    client.patch("/transfers/5/cancel")  # seed transfer 5 is PENDING, 66.67
    after = client.get("/customers/1/summary").json()
    assert float(before["totalTransferred"]) - float(after["totalTransferred"]) == pytest.approx(66.67)
    assert after["transferCount"] == before["transferCount"] - 1


def test_summary_unknown_customer_returns_404(client):
    assert client.get("/customers/99/summary").status_code == 404    