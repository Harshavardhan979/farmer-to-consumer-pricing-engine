from decimal import Decimal


def price_to_kg(amount: Decimal | float | None, unit: str) -> Decimal | None:
    if amount is None:
        return None

    value = Decimal(str(amount))
    normalized = unit.strip().lower()

    if normalized in {"inr/kg", "kg", "inr per kg"}:
        return value
    if normalized in {"inr/quintal", "quintal", "inr per quintal"}:
        return (value / Decimal("100")).quantize(Decimal("0.01"))

    return value
