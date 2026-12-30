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
