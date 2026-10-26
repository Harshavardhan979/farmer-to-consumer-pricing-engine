from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Market(Base):
    __tablename__ = "markets"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    address: Mapped[str | None] = mapped_column(Text)
    district: Mapped[str | None] = mapped_column(String(255))
    state: Mapped[str | None] = mapped_column(String(255))
    latitude: Mapped[Decimal | None] = mapped_column(Numeric(10, 7), index=True)
    longitude: Mapped[Decimal | None] = mapped_column(Numeric(10, 7), index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    market_prices: Mapped[list["MarketPrice"]] = relationship(back_populates="market")
    demand_data: Mapped[list["DemandData"]] = relationship(back_populates="market")
    weather_data: Mapped[list["WeatherData"]] = relationship(back_populates="market")
    recommendations: Mapped[list["Recommendation"]] = relationship(back_populates="recommended_market")
    recommendation_options: Mapped[list["RecommendationOption"]] = relationship(back_populates="market")
    transactions: Mapped[list["Transaction"]] = relationship(back_populates="market")
    predictions: Mapped[list["Prediction"]] = relationship(back_populates="market")
