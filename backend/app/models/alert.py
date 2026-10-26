from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import AlertType


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(primary_key=True)
    farmer_id: Mapped[int] = mapped_column(ForeignKey("farmers.id", ondelete="CASCADE"), nullable=False, index=True)
    produce_batch_id: Mapped[int | None] = mapped_column(
        ForeignKey("produce_batches.id", ondelete="CASCADE"), index=True
    )
    type: Mapped[AlertType] = mapped_column(
        Enum(AlertType, name="alert_type", native_enum=True),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

    farmer: Mapped["Farmer"] = relationship(back_populates="alerts")
    produce_batch: Mapped["ProduceBatch | None"] = relationship(back_populates="alerts")
