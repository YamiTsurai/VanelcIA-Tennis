from datetime import date

from pydantic import BaseModel


class Average(BaseModel):
    value: float | None
    records: int


class TypeTotal(BaseModel):
    sessions: int
    minutes: int


class TrainingSummary(BaseModel):
    sessions: int
    total_minutes: int
    average_minutes: float | None
    total_load: int
    by_type: dict[str, TypeTotal]


class TournamentResult(BaseModel):
    tournament: str
    matches: int
    wins: int
    losses: int


class MatchSummary(BaseModel):
    matches: int
    wins: int
    losses: int
    unknown: int
    win_percentage: float | None
    by_tournament: list[TournamentResult]


class RecoverySummary(BaseModel):
    sleep_minutes: Average
    sleep_quality: Average
    fatigue: Average
    muscle_soreness: Average
    stress: Average
    hrv_ms: Average
    resting_heart_rate_bpm: Average
    recovery_score_percent: Average


class Summary(BaseModel):
    training: TrainingSummary
    matches: MatchSummary
    recovery: RecoverySummary


class WeekPoint(BaseModel):
    week_start: date
    sessions: int = 0
    minutes: int = 0
    load: int = 0
    matches: int = 0
    wins: int = 0
    losses: int = 0


class AnalyticsOut(BaseModel):
    start: date
    end: date
    previous_start: date
    previous_end: date
    current: Summary
    previous: Summary
    weeks: list[WeekPoint]


class Statement(BaseModel):
    """An interpretation together with the data it is based on."""

    text: str
    based_on: str


class WeeklyReport(BaseModel):
    week_start: date
    week_end: date
    method: str
    current: Summary
    previous: Summary
    observations: list[Statement]
    not_enough_data: list[str]
    questions_for_coach: list[str]
