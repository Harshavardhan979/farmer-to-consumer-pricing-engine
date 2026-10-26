from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Index, Numeric, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import RiskLevel


class RecommendationOption(Base):
    __tablename__ = "recommendation_options"
    __table_args__ = (
        Index(
            "uq_recommendation_selected_option",
            "recommendation_id",
            unique=True,
            postgresql_where="is_selected = true",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    recommendation_id: Mapped[int] = mapped_column(
        ForeignKey("recommendations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    selling_time_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    selling_time_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    market_id: Mapped[int] = mapped_column(ForeignKey("markets.id", ondelete="RESTRICT"), nullable=False)
    expected_demand: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    expected_revenue: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    expected_profit: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    spoilage_risk: Mapped[RiskLevel | None] = mapped_column(
        Enum(RiskLevel, name="risk_level", native_enum=True, create_type=False)
    )
    remaining_inventory: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    optimization_score: Mapped[Decimal | None] = mapped_column(Numeric(14, 4))
    is_selected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    recommendation: Mapped["Recommendation"] = relationship(back_populates="options")
    market: Mapped["Market"] = relationship(back_populates="recommendation_options")
