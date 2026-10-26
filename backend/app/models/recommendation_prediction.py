from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class RecommendationPrediction(Base):
    __tablename__ = "recommendation_predictions"

    recommendation_id: Mapped[int] = mapped_column(
        ForeignKey("recommendations.id", ondelete="CASCADE"), primary_key=True
    )
    prediction_id: Mapped[int] = mapped_column(
        ForeignKey("predictions.id", ondelete="CASCADE"), primary_key=True
    )

    recommendation: Mapped["Recommendation"] = relationship(back_populates="prediction_links")
    prediction: Mapped["Prediction"] = relationship(back_populates="recommendation_links")
