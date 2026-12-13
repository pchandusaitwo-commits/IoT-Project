from datetime import datetime, timezone
from sqlalchemy import Text

from sqlalchemy import (
    Integer,
    String,
    Float,
    DateTime,
    JSON
)

from sqlalchemy.orm import Mapped, mapped_column

from database.connections import Base


class IntrusionEvent(Base):

    __tablename__ = "intrusion_events"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    device_ip: Mapped[str] = mapped_column(
        String(45),
        index=True
    )

    device_name: Mapped[str] = mapped_column(
        String(100)
    )

    timestamp: Mapped[datetime] = mapped_column(
        DateTime
    )

    probability: Mapped[float] = mapped_column(
        Float
    )

    features: Mapped[dict] = mapped_column(
        JSON
    )

    investigation_status: Mapped[str] = mapped_column(
        String(30),
        default="pending"
    )

    investigation_report: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc).replace(
            tzinfo=None
        )
    )


class Device(Base):

    __tablename__ = "devices"

    ip_address: Mapped[str] = mapped_column(
        String(45),
        primary_key=True
    )

    device_name: Mapped[str] = mapped_column(
        String(100)
    )

    device_type: Mapped[str] = mapped_column(
        String(100)
    )

    description: Mapped[str] = mapped_column(
        Text
    )

    expected_behavior: Mapped[str] = mapped_column(
        Text
    )

    authorized_destinations: Mapped[list] = mapped_column(
        JSON
    )

    authorized_protocols: Mapped[list] = mapped_column(
        JSON
    )

    criticality: Mapped[str] = mapped_column(
        String(20)
    )

    location: Mapped[str] = mapped_column(
        String(100)
    )

    security_risks: Mapped[list] = mapped_column(
        JSON
    )