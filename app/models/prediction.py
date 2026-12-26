import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    SmallInteger,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    model_version_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("model_versions.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    pregnancies: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    glucose: Mapped[Decimal] = mapped_column(
        Numeric(7, 2),
        nullable=False,
    )

    blood_pressure: Mapped[Decimal] = mapped_column(
        Numeric(7, 2),
        nullable=False,
    )

    skin_thickness: Mapped[Decimal] = mapped_column(
        Numeric(7, 2),
        nullable=False,
    )

    insulin: Mapped[Decimal] = mapped_column(
        Numeric(8, 2),
        nullable=False,
    )

    bmi: Mapped[Decimal] = mapped_column(
        Numeric(6, 2),
        nullable=False,
    )

    diabetes_pedigree_function: Mapped[Decimal] = mapped_column(
        Numeric(7, 4),
        nullable=False,
    )

    age: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    prediction: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
    )

    probability: Mapped[Decimal] = mapped_column(
        Numeric(6, 5),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
    )

    user: Mapped["User"] = relationship( # type: ignore
        "User",
        back_populates="predictions",
    )

    model_version: Mapped["ModelVersion"] = relationship( # type: ignore
        "ModelVersion",
        back_populates="predictions",
    )
