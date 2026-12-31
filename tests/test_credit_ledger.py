from datetime import date
import credit_ledger as cl

TODAY = date(2026, 12, 31)
ROWS = [
    {"provider": "a", "model": "m1", "balance": 100, "unit": "$", "expires": "2027-06-01"},
    {"provider": "b", "model": "m2", "balance": 50, "unit": "$", "expires": "2027-01-15"},
    {"provider": "c", "model": "m3", "balance": 0, "unit": "$", "expires": "2027-01-01"},
    {"provider": "d", "model": "m4", "balance": 10, "unit": "$", "expires": "2026-12-01"},
]

def test_burn_order_soonest_first_expired_last():
    assert [r["provider"] for r in cl.burn_order(ROWS, TODAY)] == ["b", "a", "d"]

def test_days_left():
    assert cl.days_left(ROWS[1], TODAY) == 15

def test_spend_hits_soonest_expiring_credit_first():
    rows = [
        {"provider": "x", "model": "later", "balance": 100, "unit": "$", "expires": "2027-12-01"},
        {"provider": "x", "model": "sooner", "balance": 50, "unit": "$", "expires": "2027-01-15"},
        {"provider": "y", "model": "other", "balance": 9, "unit": "$", "expires": "2027-01-10"},
    ]
    charged = cl.spend(rows, "x", 20, TODAY)
    assert charged["model"] == "sooner"
    assert charged["balance"] == 30
    assert rows[0]["balance"] == 100

def test_spend_skips_expired_and_unknown_providers():
    rows = [{"provider": "x", "model": "old", "balance": 10, "unit": "$", "expires": "2026-12-01"}]
    assert cl.spend(rows, "x", 1, TODAY) is None
    assert cl.spend(rows, "nope", 1, TODAY) is None

def test_expiring_within_window():
    got = cl.expiring_within(ROWS, 30, TODAY)
    assert [r["provider"] for r in got] == ["b"]
    assert cl.expiring_within(ROWS, 14, TODAY) == []
