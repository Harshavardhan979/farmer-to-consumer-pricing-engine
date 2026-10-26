from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class MarketPrice(Base):
    __tablename__ = "market_prices"
    __table_args__ = (
        UniqueConstraint(
            "crop_id",
            "market_id",
            "recorded_at",
            "source",
            "variety",
            "grade",
            name="uq_market_price_observation",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    crop_id: Mapped[int] = mapped_column(ForeignKey("crops.id", ondelete="CASCADE"), nullable=False, index=True)
    market_id: Mapped[int] = mapped_column(ForeignKey("markets.id", ondelete="CASCADE"), nullable=False, index=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    min_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    max_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    modal_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    market_arrivals: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    trading_volume: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    variety: Mapped[str] = mapped_column(String(100), nullable=False, default="")
    grade: Mapped[str] = mapped_column(String(50), nullable=False, default="")
    price_unit: Mapped[str] = mapped_column(String(20), nullable=False, default="INR/quintal")
    source: Mapped[str] = mapped_column(String(100), nullable=False, default="manual")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    crop: Mapped["Crop"] = relationship(back_populates="market_prices")
    market: Mapped["Market"] = relationship(back_populates="market_prices")
