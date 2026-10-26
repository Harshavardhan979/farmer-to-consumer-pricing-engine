from decimal import Decimal

from app.services.units import price_to_kg


def test_quintal_to_kg():
    result = price_to_kg(Decimal("2500"), "INR/quintal")
    assert result == Decimal("25.00")


def test_kg_stays_kg():
    result = price_to_kg(Decimal("25"), "INR/kg")
    assert result == Decimal("25")


def test_none_returns_none():
    assert price_to_kg(None, "INR/quintal") is None
