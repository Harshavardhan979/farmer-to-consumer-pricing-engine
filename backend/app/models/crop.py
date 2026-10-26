from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import CropCategory


class Crop(Base):
    __tablename__ = "crops"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    category: Mapped[CropCategory | None] = mapped_column(
        Enum(CropCategory, name="crop_category", native_enum=True),
        nullable=True,
    )
    unit: Mapped[str] = mapped_column(String(50), nullable=False, default="kg")
    typical_shelf_life_days: Mapped[int | None] = mapped_column(Integer)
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

    market_prices: Mapped[list["MarketPrice"]] = relationship(back_populates="crop")
    demand_data: Mapped[list["DemandData"]] = relationship(back_populates="crop")
    produce_batches: Mapped[list["ProduceBatch"]] = relationship(back_populates="crop")
    predictions: Mapped[list["Prediction"]] = relationship(back_populates="crop")
