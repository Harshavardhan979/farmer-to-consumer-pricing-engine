"""Idempotent seed for master crops, markets, and bootstrap price history."""

from datetime import timezone
from decimal import Decimal
from pathlib import Path
import sys

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.data.masters import CROPS, MARKETS, series_points
from app.db.session import SessionLocal
from app.models.crop import Crop
from app.models.demand_data import DemandData
from app.models.market import Market
from app.models.market_price import MarketPrice


def seed() -> None:
    db = SessionLocal()
    try:
        for crop_data in CROPS:
            existing = db.query(Crop).filter(Crop.code == crop_data["code"]).first()
            if existing is None:
                db.add(Crop(**crop_data, unit="kg", is_active=True))
            else:
                existing.category = crop_data["category"]
                existing.typical_shelf_life_days = crop_data["typical_shelf_life_days"]
                existing.is_active = True

        for market_data in MARKETS:
            existing = db.query(Market).filter(Market.code == market_data["code"]).first()
            if existing is None:
                db.add(Market(**market_data, is_active=True))

        db.commit()

        crops = {crop.code: crop for crop in db.query(Crop).all()}
        markets = {market.code: market for market in db.query(Market).all()}

        for crop in crops.values():
            for market in markets.values():
                for point in series_points(crop, market, days=14):
                    recorded_at = point["recorded_at"]
                    if recorded_at.tzinfo is None:
                        recorded_at = recorded_at.replace(tzinfo=timezone.utc)
                    existing_price = (
                        db.query(MarketPrice)
                        .filter(
                            MarketPrice.crop_id == crop.id,
                            MarketPrice.market_id == market.id,
                            MarketPrice.recorded_at == recorded_at,
                            MarketPrice.source == "seed",
                            MarketPrice.variety == "",
                            MarketPrice.grade == "",
                        )
                        .first()
                    )
                    if existing_price is None:
                        db.add(
                            MarketPrice(
                                crop_id=crop.id,
                                market_id=market.id,
                                recorded_at=recorded_at,
                                min_price=Decimal(str(point["min_price"])),
                                max_price=Decimal(str(point["max_price"])),
                                modal_price=Decimal(str(point["modal_price"])),
                                market_arrivals=Decimal(str(point["arrivals_tonnes"])),
                                variety="",
                                grade="",
                                price_unit="INR/quintal",
                                source="seed",
                            )
                        )

                    existing_demand = (
                        db.query(DemandData)
                        .filter(
                            DemandData.crop_id == crop.id,
                            DemandData.market_id == market.id,
                            DemandData.recorded_at == recorded_at,
                            DemandData.source == "seed",
                        )
                        .first()
                    )
                    if existing_demand is None:
                        db.add(
                            DemandData(
                                crop_id=crop.id,
                                market_id=market.id,
                                recorded_at=recorded_at,
                                quantity_demanded=Decimal(str(point["arrivals_tonnes"])),
                                price=Decimal(str(point["modal_price"])),
                                day_of_week=recorded_at.weekday(),
                                source="seed",
                            )
                        )

        db.commit()
        print("Seed completed.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
