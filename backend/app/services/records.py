"""Reading and writing the player's records, shared by the API, CSV and reports."""

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from sqlalchemy import Date, select
from sqlalchemy.orm import Session

from app.models import DailyRecovery, Match, MatchStats, NutritionLog, TrainingSession
from app.schemas.records import (
    MatchIn,
    MatchOut,
    NutritionIn,
    NutritionOut,
    RecoveryIn,
    RecoveryOut,
    Schema,
    TrainingIn,
    TrainingOut,
)


@dataclass(frozen=True)
class RecordKind:
    name: str
    model: type
    schema_in: type[Schema]
    schema_out: type[Schema]
    date_field: str
    # Two records with the same values in these fields are treated as duplicates on import.
    identity: tuple[str, ...]


TRAINING = RecordKind(
    "training", TrainingSession, TrainingIn, TrainingOut, "started_at",
    ("started_at", "training_type", "duration_minutes"),
)
MATCHES = RecordKind(
    "matches", Match, MatchIn, MatchOut, "played_on",
    ("played_on", "opponent", "round", "score"),
)
RECOVERY = RecordKind(
    "recovery", DailyRecovery, RecoveryIn, RecoveryOut, "day", ("day", "source")
)
NUTRITION = RecordKind(
    "nutrition", NutritionLog, NutritionIn, NutritionOut, "logged_at",
    ("logged_at", "entry_type", "description"),
)

KINDS = {kind.name: kind for kind in (TRAINING, MATCHES, RECOVERY, NUTRITION)}


def list_records(
    db: Session, kind: RecordKind, player_id: int, start: date | None, end: date | None
) -> list:
    """Records in an inclusive date range, newest first."""
    column = getattr(kind.model, kind.date_field)
    query = select(kind.model).where(kind.model.player_id == player_id)
    if isinstance(column.type, Date):
        if start:
            query = query.where(column >= start)
        if end:
            query = query.where(column <= end)
    else:
        if start:
            query = query.where(column >= datetime.combine(start, time.min))
        if end:
            query = query.where(column < datetime.combine(end + timedelta(days=1), time.min))
    return list(db.scalars(query.order_by(column.desc(), kind.model.id.desc())))


def fill_record(record, payload: Schema) -> None:
    for name, value in payload.model_dump(exclude={"stats"}).items():
        setattr(record, name, value)
    if isinstance(payload, MatchIn):
        values = payload.stats.model_dump() if payload.stats else {}
        if all(value is None for value in values.values()):
            record.stats = None
        elif record.stats is None:
            record.stats = MatchStats(**values)
        else:
            for name, value in values.items():
                setattr(record.stats, name, value)


def new_record(kind: RecordKind, player_id: int, payload: Schema):
    record = kind.model(player_id=player_id)
    fill_record(record, payload)
    return record
