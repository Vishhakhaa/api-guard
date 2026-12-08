# from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import (
    Integer, String, Float, Text, DateTime,
    ForeignKey, CheckConstraint, Index
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from datetime import datetime

class Base(DeclarativeBase):
    pass

class HealthCheck(Base):
    __tablename__ = "health_checks"

    __table_args__ = (
    CheckConstraint("response_time >= 0", name="check_response_time_positive"),
    CheckConstraint(
        "health IN ('Healthy', 'Unhealthy')",
        name="check_health_valid"
    ),
        Index("idx_health_checks_service_id", "service_id"),
        Index("idx_health_checks_health", "health"),
        Index("idx_health_checks_checked_at", "checked_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    service_id: Mapped[int | None] = mapped_column(
    ForeignKey("monitored_services.id", ondelete="SET NULL"),
    nullable=True
)
    service: Mapped["MonitoredService"] = relationship(back_populates="health_checks")
    status_code: Mapped[int | None] = mapped_column(Integer, nullable=True)
    health: Mapped[str] = mapped_column(String)
    response_time: Mapped[float | None] = mapped_column(Float, nullable=True)
    checked_at: Mapped[datetime] = mapped_column(DateTime)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)


class MonitoredService(Base):
    __tablename__ = "monitored_services"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String)
    url: Mapped[str] = mapped_column(String, unique=True)

    health_checks: Mapped[list["HealthCheck"]] = relationship(
        back_populates="service",
        passive_deletes=True
    )