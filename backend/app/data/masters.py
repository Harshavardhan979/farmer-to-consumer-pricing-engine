from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from hashlib import md5

from app.features.arrivals_features import ArrivalsObservation
from app.features.price_features import PriceObservation
from app.models.crop import Crop
from app.models.enums import CropCategory
from app.models.market import Market

CROPS = [
    {"name": "Tomato", "code": "TOMATO", "category": CropCategory.VEGETABLE, "typical_shelf_life_days": 7},
    {"name": "Onion", "code": "ONION", "category": CropCategory.VEGETABLE, "typical_shelf_life_days": 30},
    {"name": "Potato", "code": "POTATO", "category": CropCategory.VEGETABLE, "typical_shelf_life_days": 45},
    {"name": "Brinjal", "code": "BRINJAL", "category": CropCategory.VEGETABLE, "typical_shelf_life_days": 5},
    {"name": "Cabbage", "code": "CABBAGE", "category": CropCategory.VEGETABLE, "typical_shelf_life_days": 10},
    {"name": "Cauliflower", "code": "CAULIFLOWER", "category": CropCategory.VEGETABLE, "typical_shelf_life_days": 7},
    {"name": "Carrot", "code": "CARROT", "category": CropCategory.VEGETABLE, "typical_shelf_life_days": 14},
    {"name": "Banana", "code": "BANANA", "category": CropCategory.FRUIT, "typical_shelf_life_days": 5},
    {"name": "Mango", "code": "MANGO", "category": CropCategory.FRUIT, "typical_shelf_life_days": 7},
    {"name": "Rice", "code": "RICE", "category": CropCategory.CEREAL, "typical_shelf_life_days": 180},
    {"name": "Wheat", "code": "WHEAT", "category": CropCategory.CEREAL, "typical_shelf_life_days": 180},
    {"name": "Orange", "code": "ORANGE", "category": CropCategory.FRUIT, "typical_shelf_life_days": 14},
    {"name": "Pineapple", "code": "PINEAPPLE", "category": CropCategory.FRUIT, "typical_shelf_life_days": 5},
    {"name": "Papaya", "code": "PAPAYA", "category": CropCategory.FRUIT, "typical_shelf_life_days": 5},
    {"name": "Cucumber", "code": "CUCUMBER", "category": CropCategory.VEGETABLE, "typical_shelf_life_days": 5},
    {"name": "Bitter Gourd", "code": "BITTER_GOURD", "category": CropCategory.VEGETABLE, "typical_shelf_life_days": 4},
]

MARKETS = [
    {
        "name": "Koyambedu Wholesale Market",
        "code": "KOYAMBEDU",
        "district": "Chennai",
        "state": "Tamil Nadu",
        "latitude": Decimal("13.0827000"),
        "longitude": Decimal("80.1950000"),
    },
    {
        "name": "Madurai Market",
        "code": "MADURAI",
        "district": "Madurai",
        "state": "Tamil Nadu",
        "latitude": Decimal("9.9252000"),
        "longitude": Decimal("78.1198000"),
    },
    {
        "name": "Coimbatore Market",
        "code": "COIMBATORE",
        "district": "Coimbatore",
        "state": "Tamil Nadu",
        "latitude": Decimal("11.0168000"),
        "longitude": Decimal("76.9558000"),
    },
    {
        "name": "Kolar APMC",
        "code": "KOLAR_APMC",
        "district": "Kolar",
        "state": "Karnataka",
        "latitude": Decimal("13.1367000"),
        "longitude": Decimal("78.1292000"),
    },
    {
        "name": "Yeshwanthpur APMC",
        "code": "YESHWANTHPUR",
        "district": "Bengaluru Urban",
        "state": "Karnataka",
        "latitude": Decimal("13.0284000"),
        "longitude": Decimal("77.5408000"),
    },
    {
        "name": "Lasalgaon APMC",
        "code": "LASALGAON",
        "district": "Nashik",
        "state": "Maharashtra",
        "latitude": Decimal("20.1428000"),
        "longitude": Decimal("74.2406000"),
    },
    {
        "name": "Agra Mandi",
        "code": "AGRA_MANDI",
        "district": "Agra",
        "state": "Uttar Pradesh",
        "latitude": Decimal("27.1767000"),
        "longitude": Decimal("78.0081000"),
    },
]

BASE_PRICES = {
    "TOMATO": 2600.0,
    "ONION": 1800.0,
    "POTATO": 1600.0,
    "BRINJAL": 2200.0,
    "CABBAGE": 1400.0,
    "CAULIFLOWER": 2100.0,
    "CARROT": 2300.0,
    "BANANA": 2800.0,
    "MANGO": 4500.0,
    "RICE": 3200.0,
    "WHEAT": 2500.0,
    "ORANGE": 3200.0,
    "PINEAPPLE": 3500.0,
    "PAPAYA": 2800.0,
    "CUCUMBER": 1900.0,
    "BITTER_GOURD": 2400.0,
}

BASE_ARRIVALS = {
    "TOMATO": 42.0,
    "ONION": 55.0,
    "POTATO": 60.0,
    "BRINJAL": 28.0,
    "CABBAGE": 33.0,
    "CAULIFLOWER": 24.0,
    "CARROT": 22.0,
    "BANANA": 18.0,
    "MANGO": 16.0,
    "RICE": 80.0,
    "WHEAT": 75.0,
    "ORANGE": 20.0,
    "PINEAPPLE": 15.0,
    "PAPAYA": 18.0,
    "CUCUMBER": 25.0,
    "BITTER_GOURD": 12.0,
}


def _offset(key: str, modulo: int) -> int:
    return int(md5(key.encode()).hexdigest()[:6], 16) % modulo


def build_fallback_crops() -> list[Crop]:
    crops: list[Crop] = []
    for index, data in enumerate(CROPS, start=1):
        crops.append(
            Crop(
                id=index,
                name=data["name"],
                code=data["code"],
                category=data["category"],
                typical_shelf_life_days=data["typical_shelf_life_days"],
                unit="kg",
                is_active=True,
            )
        )
    return crops


def build_fallback_markets() -> list[Market]:
    markets: list[Market] = []
    for index, data in enumerate(MARKETS, start=1):
        markets.append(
            Market(
                id=index,
                name=data["name"],
                code=data["code"],
                district=data["district"],
                state=data["state"],
                latitude=data["latitude"],
                longitude=data["longitude"],
                is_active=True,
            )
        )
    return markets


def find_fallback_crop(name: str) -> Crop | None:
    needle = name.strip().lower()
    for crop in build_fallback_crops():
        if crop.name.lower() == needle or crop.code.lower() == needle:
            return crop
    return None


def _daily_anchor() -> datetime:
    return datetime.now(timezone.utc).replace(hour=6, minute=0, second=0, microsecond=0)


def series_points(crop: Crop, market: Market, days: int = 14) -> list[dict[str, float | datetime]]:
    key = f"{crop.code}:{market.code}"
    price_base = BASE_PRICES.get(crop.code, 2000.0) + _offset(key, 180)
    arrivals_base = BASE_ARRIVALS.get(crop.code, 30.0) + (_offset(key[::-1], 12))
    anchor = _daily_anchor()
    points: list[dict[str, float | datetime]] = []
    for day in range(days, 0, -1):
        recorded_at = anchor - timedelta(days=day - 1)
        drift = (days - day) * 6.0
        wave = 25.0 if day % 3 == 0 else -10.0
        modal = max(100.0, price_base + drift + wave)
        arrivals = max(1.0, arrivals_base - day * 0.4 + (3.0 if day % 2 == 0 else -1.5))
        points.append(
            {
                "recorded_at": recorded_at,
                "modal_price": modal,
                "min_price": modal - 80,
                "max_price": modal + 90,
                "arrivals_tonnes": arrivals,
            }
        )
    return points


def fallback_price_history(crop: Crop, market: Market, days: int = 14) -> list[PriceObservation]:
    return [
        PriceObservation(
            recorded_at=point["recorded_at"],  # type: ignore[arg-type]
            modal_price=float(point["modal_price"]),
            min_price=float(point["min_price"]),
            max_price=float(point["max_price"]),
        )
        for point in series_points(crop, market, days)
    ]


def fallback_arrivals_history(crop: Crop, market: Market, days: int = 14) -> list[ArrivalsObservation]:
    return [
        ArrivalsObservation(
            recorded_at=point["recorded_at"],  # type: ignore[arg-type]
            arrivals_tonnes=float(point["arrivals_tonnes"]),
            min_price=float(point["min_price"]),
            max_price=float(point["max_price"]),
            modal_price=float(point["modal_price"]),
        )
        for point in series_points(crop, market, days)
    ]
