from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import RecommendationAction, RiskLevel


class Recommendation(Base):
    __tablename__ = "recommendations"

    id: Mapped[int] = mapped_column(primary_key=True)
    farmer_id: Mapped[int] = mapped_column(ForeignKey("farmers.id", ondelete="CASCADE"), nullable=False, index=True)
    produce_batch_id: Mapped[int] = mapped_column(
        ForeignKey("produce_batches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    recommended_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    recommended_time_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    recommended_time_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    recommended_market_id: Mapped[int] = mapped_column(
        ForeignKey("markets.id", ondelete="RESTRICT"), nullable=False
    )
    expected_demand: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    expected_revenue: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    expected_profit: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    spoilage_risk: Mapped[RiskLevel | None] = mapped_column(
        Enum(RiskLevel, name="risk_level", native_enum=True)
    )
    freshness_score: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    confidence: Mapped[Decimal | None] = mapped_column(Numeric(5, 4))
    action: Mapped[RecommendationAction] = mapped_column(
        Enum(RecommendationAction, name="recommendation_action", native_enum=True),
        nullable=False,
    )
    reason: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    farmer: Mapped["Farmer"] = relationship(back_populates="recommendations")
    produce_batch: Mapped["ProduceBatch"] = relationship(back_populates="recommendations")
    recommended_market: Mapped["Market"] = relationship(back_populates="recommendations")
    options: Mapped[list["RecommendationOption"]] = relationship(back_populates="recommendation")
    prediction_links: Mapped[list["RecommendationPrediction"]] = relationship(
        back_populates="recommendation"
    )
    transactions: Mapped[list["Transaction"]] = relationship(back_populates="recommendation")
