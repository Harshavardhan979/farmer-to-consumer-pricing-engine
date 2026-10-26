from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import PredictionModelType, RiskLevel


class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[int] = mapped_column(primary_key=True)
    produce_batch_id: Mapped[int | None] = mapped_column(
        ForeignKey("produce_batches.id", ondelete="CASCADE"), index=True
    )
    crop_id: Mapped[int | None] = mapped_column(ForeignKey("crops.id", ondelete="SET NULL"), index=True)
    market_id: Mapped[int | None] = mapped_column(ForeignKey("markets.id", ondelete="SET NULL"), index=True)
    model_type: Mapped[PredictionModelType] = mapped_column(
        Enum(PredictionModelType, name="prediction_model_type", native_enum=True),
        nullable=False,
        index=True,
    )
    model_version: Mapped[str] = mapped_column(String(50), nullable=False, default="unknown")
    predicted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    target_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    predicted_value: Mapped[Decimal] = mapped_column(Numeric(14, 4), nullable=False)
    value_unit: Mapped[str] = mapped_column(String(50), nullable=False)
    predicted_class: Mapped[RiskLevel | None] = mapped_column(
        Enum(RiskLevel, name="risk_level", native_enum=True, create_type=False)
    )
    confidence: Mapped[Decimal | None] = mapped_column(Numeric(5, 4))
    payload: Mapped[dict | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    produce_batch: Mapped["ProduceBatch | None"] = relationship(back_populates="predictions")
    crop: Mapped["Crop | None"] = relationship(back_populates="predictions")
    market: Mapped["Market | None"] = relationship(back_populates="predictions")
    recommendation_links: Mapped[list["RecommendationPrediction"]] = relationship(
        back_populates="prediction"
    )
