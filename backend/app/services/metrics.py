"""Unit and data category of every metric (README section 8.6)."""

from typing import Literal

from pydantic import BaseModel


class Metric(BaseModel):
    unit: str
    category: Literal["measured", "subjective", "calculated"]


def _group(category: str, **units: str) -> dict[str, Metric]:
    return {name: Metric(unit=unit, category=category) for name, unit in units.items()}


METRICS = {
    **_group(
        "measured",
        duration_minutes="min",
        average_heart_rate_bpm="bpm",
        max_heart_rate_bpm="bpm",
        sleep_minutes="min",
        hrv_ms="ms",
        resting_heart_rate_bpm="bpm",
        recovery_score_percent="%",
        water_ml="ml",
    ),
    **_group(
        "subjective",
        rpe="1–10",
        sleep_quality="1–10",
        fatigue="1–10",
        muscle_soreness="1–10",
        stress="1–10",
    ),
    **_group("calculated", session_load="points", win_percentage="%"),
}
