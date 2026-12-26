"""Request and response contracts for the player's records."""

from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    NaiveDatetime,
    StringConstraints,
    field_validator,
    model_validator,
)

from app.services.score import check_score, format_score, parse_score

Source = Literal["manual", "garmin", "whoop", "csv"]
Surface = Literal["hard", "clay", "grass", "carpet", "other"]
Rating = Annotated[int, Field(ge=1, le=10)]
Count = Annotated[int, Field(ge=0, le=1000)]
HeartRate = Annotated[int, Field(ge=20, le=250)]


def text(max_length: int):
    return Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=max_length)
    ]


class Schema(BaseModel):
    model_config = ConfigDict(from_attributes=True, extra="forbid")


class RecordIn(Schema):
    source: Source = "manual"
    notes: text(2000) | None = None


class RecordOut(Schema):
    id: int
    created_at: datetime
    updated_at: datetime


class TrainingIn(RecordIn):
    started_at: NaiveDatetime
    training_type: Literal["tennis", "physical", "strength", "cardio", "recovery"]
    duration_minutes: int = Field(ge=1, le=1440)
    rpe: Rating
    average_heart_rate_bpm: HeartRate | None = None
    max_heart_rate_bpm: HeartRate | None = None

    @model_validator(mode="after")
    def check_heart_rate(self):
        average, maximum = self.average_heart_rate_bpm, self.max_heart_rate_bpm
        if average is not None and maximum is not None and average > maximum:
            raise ValueError("average heart rate cannot exceed maximum heart rate")
        return self


class TrainingOut(TrainingIn, RecordOut):
    session_load: int


class MatchStatsIn(Schema):
    aces: Count | None = None
    double_faults: Count | None = None
    first_serves_attempted: Count | None = None
    first_serves_in: Count | None = None
    first_serve_points_won: Count | None = None
    second_serve_points_won: Count | None = None
    break_points_won: Count | None = None
    break_points_total: Count | None = None
    unforced_errors: Count | None = None
    winners: Count | None = None

    @model_validator(mode="after")
    def check_parts(self):
        for part, whole in (
            ("first_serves_in", "first_serves_attempted"),
            ("first_serve_points_won", "first_serves_in"),
            ("break_points_won", "break_points_total"),
        ):
            a, b = getattr(self, part), getattr(self, whole)
            if a is not None and b is not None and a > b:
                raise ValueError(f"{part} cannot exceed {whole}")
        return self


class MatchIn(RecordIn):
    played_on: date
    opponent: text(100)
    tournament: text(150) | None = None
    round: text(50) | None = None
    surface: Surface | None = None
    match_format: Literal["one_set", "best_of_3", "best_of_5", "other"] = "best_of_3"
    result: Literal["win", "loss", "unknown"] = "unknown"
    score: text(100) | None = None
    stats: MatchStatsIn | None = None

    @field_validator("score")
    @classmethod
    def normalize_score(cls, value):
        return None if value is None else format_score(parse_score(value))

    @model_validator(mode="after")
    def check_result(self):
        if self.score is not None:
            check_score(self.score, self.match_format, self.result)
        return self


class MatchOut(MatchIn, RecordOut):
    pass


RECOVERY_METRICS = (
    "sleep_minutes",
    "sleep_quality",
    "fatigue",
    "muscle_soreness",
    "stress",
    "hrv_ms",
    "resting_heart_rate_bpm",
    "recovery_score_percent",
)


class RecoveryIn(RecordIn):
    day: date
    sleep_minutes: int | None = Field(default=None, ge=0, le=1440)
    sleep_quality: Rating | None = None
    fatigue: Rating | None = None
    muscle_soreness: Rating | None = None
    stress: Rating | None = None
    hrv_ms: float | None = Field(default=None, gt=0, le=500)
    resting_heart_rate_bpm: HeartRate | None = None
    recovery_score_percent: int | None = Field(default=None, ge=0, le=100)

    @model_validator(mode="after")
    def check_not_empty(self):
        if all(getattr(self, name) is None for name in RECOVERY_METRICS):
            raise ValueError("enter at least one recovery value")
        return self


class RecoveryOut(RecoveryIn, RecordOut):
    pass


class NutritionIn(RecordIn):
    logged_at: NaiveDatetime
    entry_type: Literal["meal", "snack", "drink", "supplement", "other"]
    description: text(500)
    water_ml: int | None = Field(default=None, ge=0, le=10000)


class NutritionOut(NutritionIn, RecordOut):
    pass
