from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class FreshnessRecord(Base):
    __tablename__ = "freshness_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    produce_batch_id: Mapped[int] = mapped_column(
        ForeignKey("produce_batches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    freshness_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    spoilage_risk: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    estimated_remaining_days: Mapped[Decimal | None] = mapped_column(Numeric(6, 2))
    temperature: Mapped[Decimal | None] = mapped_column(Numeric(6, 2))
    humidity: Mapped[Decimal | None] = mapped_column(Numeric(6, 2))
    source: Mapped[str] = mapped_column(String(100), nullable=False, default="manual")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    produce_batch: Mapped["ProduceBatch"] = relationship(back_populates="freshness_records")
