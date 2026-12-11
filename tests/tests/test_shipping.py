"""The checks from SPEC.md, one test per check, plus two for the command."""

import sys
from decimal import Decimal
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from shipping import ShippingError, price_file, shipping_fee  # noqa: E402


def fee(governorate, weight, total):
    return str(shipping_fee(governorate, Decimal(weight), Decimal(total)))


# --- check 1: zone 1 base fee
def test_zone_one_base_fee():
    assert fee("Cairo", "1.00", "300.00") == "50.00"


# --- check 2: 2.0 kg exactly is still inside the base fee
def test_two_kg_exactly_adds_nothing():
    assert fee("Giza", "2.00", "300.00") == "50.00"


# --- check 3: 2.01 kg counts as one extra kilo
def test_just_over_two_kg_adds_ten():
    assert fee("Giza", "2.01", "300.00") == "60.00"


# --- check 4: zone 2, two extra kilos
def test_zone_two_with_two_extra_kilos():
    assert fee("Alexandria", "3.01", "500.00") == "85.00"


# --- check 5: zone 2, half an extra kilo rounds up to one
def test_half_kilo_rounds_up():
    assert fee("Monufia", "2.50", "1499.99") == "75.00"


# --- check 6: free from 1500.00 exactly
def test_free_shipping_at_exactly_1500():
    assert fee("Aswan", "1.50", "1500.00") == "0.00"


# --- check 7: one piastre below 1500.00 is not free
def test_not_free_one_piastre_below_1500():
    assert fee("Aswan", "1.50", "1499.99") == "85.00"


# --- check 8: spacing and case do not matter
def test_spacing_and_case_are_ignored():
    assert fee("  gIZa  ", "1.00", "200.00") == "50.00"


# --- check 9: case plus an extra kilo plus a total under 1500
def test_upper_case_with_extra_kilo():
    assert fee("  CAIRO  ", "2.01", "1499.99") == "60.00"


# --- check 10: a real governorate outside every zone
def test_governorate_in_no_zone():
    with pytest.raises(ShippingError) as caught:
        shipping_fee("Damietta", Decimal("1.00"), Decimal("200.00"))
    assert caught.value.code == "UNKNOWN_GOVERNORATE"


# --- check 11: zero weight
def test_zero_weight():
    with pytest.raises(ShippingError) as caught:
        shipping_fee("Cairo", Decimal("0"), Decimal("300.00"))
    assert caught.value.code == "INVALID_WEIGHT"


# --- check 12: the error wins over free shipping
def test_zero_weight_beats_free_shipping():
    with pytest.raises(ShippingError) as caught:
        shipping_fee("Cairo", Decimal("0"), Decimal("2000.00"))
    assert caught.value.code == "INVALID_WEIGHT"


# --- check 13: negative weight
def test_negative_weight():
    with pytest.raises(ShippingError) as caught:
        shipping_fee("Cairo", Decimal("-1.50"), Decimal("300.00"))
    assert caught.value.code == "INVALID_WEIGHT"


# --- check 14: zone 3, two extra kilos
def test_zone_three_with_two_extra_kilos():
    assert fee("Matrouh", "4.00", "1000.00") == "105.00"


# --- the fee is a Decimal with two decimals, not a float
def test_fee_is_decimal_with_two_decimals():
    result = shipping_fee("Cairo", Decimal("2.01"), Decimal("300.00"))
    assert isinstance(result, Decimal)
    assert str(result) == "60.00"


# --- the command prints one line per order
def test_command_on_orders_csv(capsys):
    assert price_file(str(REPO_ROOT / "orders.csv")) == 0
    lines = capsys.readouterr().out.strip().splitlines()
    assert len(lines) == 30
    assert lines[0] == "ORD-001: 50.00 EGP"
    assert lines[1] == "ORD-002: 60.00 EGP"
    assert lines[2] == "ORD-003: 0.00 EGP"
    assert lines[3] == "ORD-004: 85.00 EGP"
    assert lines[4] == "ORD-005: 50.00 EGP"
    assert lines[5] == "ORD-006: ERROR UNKNOWN_GOVERNORATE"
    assert lines[6] == "ORD-007: ERROR INVALID_WEIGHT"


# --- a bad number does not stop the run
def test_command_on_bad_csv(capsys):
    assert price_file(str(REPO_ROOT / "bad.csv")) == 0
    lines = capsys.readouterr().out.strip().splitlines()
    assert lines == ["ORD-901: ERROR INVALID_NUMBER", "ORD-902: 50.00 EGP"]
