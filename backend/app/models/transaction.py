from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Numeric, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    farmer_id: Mapped[int] = mapped_column(ForeignKey("farmers.id", ondelete="CASCADE"), nullable=False, index=True)
    produce_batch_id: Mapped[int] = mapped_column(
        ForeignKey("produce_batches.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    market_id: Mapped[int] = mapped_column(ForeignKey("markets.id", ondelete="RESTRICT"), nullable=False)
    recommendation_id: Mapped[int | None] = mapped_column(
        ForeignKey("recommendations.id", ondelete="SET NULL")
    )
    quantity_sold: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    selling_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    total_revenue: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    transport_cost: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    storage_cost: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    other_cost: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    profit: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    sold_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    farmer: Mapped["Farmer"] = relationship(back_populates="transactions")
    produce_batch: Mapped["ProduceBatch"] = relationship(back_populates="transactions")
    market: Mapped["Market"] = relationship(back_populates="transactions")
    recommendation: Mapped["Recommendation | None"] = relationship(back_populates="transactions")
