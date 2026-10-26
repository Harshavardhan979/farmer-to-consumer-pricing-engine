from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, Enum, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import BatchStatus


class ProduceBatch(Base):
    __tablename__ = "produce_batches"

    id: Mapped[int] = mapped_column(primary_key=True)
    farmer_id: Mapped[int] = mapped_column(ForeignKey("farmers.id", ondelete="CASCADE"), nullable=False, index=True)
    crop_id: Mapped[int] = mapped_column(ForeignKey("crops.id", ondelete="RESTRICT"), nullable=False, index=True)
    quantity: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    unit: Mapped[str] = mapped_column(String(50), nullable=False, default="kg")
    harvest_date: Mapped[date] = mapped_column(Date, nullable=False)
    initial_freshness: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    storage_condition: Mapped[str | None] = mapped_column(String(100))
    transport_time: Mapped[Decimal | None] = mapped_column(Numeric(6, 2))
    farmer_min_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    production_cost: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    transport_cost: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    storage_cost: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    status: Mapped[BatchStatus] = mapped_column(
        Enum(BatchStatus, name="batch_status", native_enum=True),
        nullable=False,
        default=BatchStatus.active,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    farmer: Mapped["Farmer"] = relationship(back_populates="produce_batches")
    crop: Mapped["Crop"] = relationship(back_populates="produce_batches")
    freshness_records: Mapped[list["FreshnessRecord"]] = relationship(back_populates="produce_batch")
    predictions: Mapped[list["Prediction"]] = relationship(back_populates="produce_batch")
    recommendations: Mapped[list["Recommendation"]] = relationship(back_populates="produce_batch")
    transactions: Mapped[list["Transaction"]] = relationship(back_populates="produce_batch")
    alerts: Mapped[list["Alert"]] = relationship(back_populates="produce_batch")
