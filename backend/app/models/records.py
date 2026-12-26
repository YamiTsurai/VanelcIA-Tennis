"""Tables the player fills in. Units are part of the column names.

`source` says where the values of a row came from. Calculated values such as
session load are never stored, so they cannot overwrite an original value.
"""

from datetime import date, datetime

from sqlalchemy import CheckConstraint, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.time import utc_now


class RecordMixin:
    id: Mapped[int] = mapped_column(primary_key=True)
    player_id: Mapped[int] = mapped_column(
        ForeignKey("players.id", ondelete="CASCADE"), index=True
    )
    source: Mapped[str] = mapped_column(String(20), default="manual")
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(default=utc_now, onupdate=utc_now)


class TrainingSession(RecordMixin, Base):
    __tablename__ = "training_sessions"
    __table_args__ = (
        CheckConstraint("rpe BETWEEN 1 AND 10", name="ck_training_rpe"),
        CheckConstraint("duration_minutes > 0", name="ck_training_duration"),
    )

    started_at: Mapped[datetime] = mapped_column(index=True)
    training_type: Mapped[str] = mapped_column(String(20))
    duration_minutes: Mapped[int]
    rpe: Mapped[int]
    average_heart_rate_bpm: Mapped[int | None]
    max_heart_rate_bpm: Mapped[int | None]

    @property
    def session_load(self) -> int:
        return self.duration_minutes * self.rpe


class Match(RecordMixin, Base):
    __tablename__ = "matches"

    played_on: Mapped[date] = mapped_column(index=True)
    opponent: Mapped[str] = mapped_column(String(100))
    tournament: Mapped[str | None] = mapped_column(String(150))
    round: Mapped[str | None] = mapped_column(String(50))
    surface: Mapped[str | None] = mapped_column(String(20))
    match_format: Mapped[str] = mapped_column(String(20))
    result: Mapped[str] = mapped_column(String(10))
    score: Mapped[str | None] = mapped_column(String(100))

    stats: Mapped["MatchStats | None"] = relationship(
        cascade="all, delete-orphan", lazy="selectin", uselist=False
    )


class MatchStats(Base):
    __tablename__ = "match_stats"

    match_id: Mapped[int] = mapped_column(
        ForeignKey("matches.id", ondelete="CASCADE"), primary_key=True
    )
    aces: Mapped[int | None]
    double_faults: Mapped[int | None]
    first_serves_attempted: Mapped[int | None]
    first_serves_in: Mapped[int | None]
    first_serve_points_won: Mapped[int | None]
    second_serve_points_won: Mapped[int | None]
    break_points_won: Mapped[int | None]
    break_points_total: Mapped[int | None]
    unforced_errors: Mapped[int | None]
    winners: Mapped[int | None]


class DailyRecovery(RecordMixin, Base):
    """One row per day and source, so a device never overwrites manual entries."""

    __tablename__ = "daily_recovery"
    __table_args__ = (
        UniqueConstraint("player_id", "day", "source", name="uq_recovery_day_source"),
    )

    day: Mapped[date] = mapped_column(index=True)
    sleep_minutes: Mapped[int | None]
    sleep_quality: Mapped[int | None]
    fatigue: Mapped[int | None]
    muscle_soreness: Mapped[int | None]
    stress: Mapped[int | None]
    hrv_ms: Mapped[float | None]
    resting_heart_rate_bpm: Mapped[int | None]
    recovery_score_percent: Mapped[int | None]


class NutritionLog(RecordMixin, Base):
    __tablename__ = "nutrition_logs"

    logged_at: Mapped[datetime] = mapped_column(index=True)
    entry_type: Mapped[str] = mapped_column(String(20))
    description: Mapped[str] = mapped_column(String(500))
    water_ml: Mapped[int | None]
