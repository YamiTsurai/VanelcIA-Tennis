"""Weekly summary built from fixed rules.

It compares two weeks, names the records behind every statement and says when
there is too little data. It never prescribes training, gives medical advice or
judges whether the player is fit to compete.
"""

from datetime import date, timedelta

from app.schemas.analytics import Statement, Summary, WeeklyReport

METHOD = "Fixed rules, no AI model"
# A comparison of averages needs at least this many records in each week.
MIN_RECORDS = 3
# Changes smaller than this share are not reported as a change.
MIN_CHANGE_PERCENT = 10

RECOVERY_LABELS = {
    "sleep_minutes": ("Sleep duration", "min"),
    "hrv_ms": ("HRV", "ms"),
    "resting_heart_rate_bpm": ("Resting heart rate", "bpm"),
    "fatigue": ("Subjective fatigue", "out of 10"),
}


def _change(current: float, previous: float) -> float:
    return 100 * (current - previous) / previous


def _describe(label: str, unit: str, current: float, previous: float) -> str:
    change = _change(current, previous)
    if abs(change) < MIN_CHANGE_PERCENT:
        return f"{label} stayed about the same: {current:g} {unit}, previously {previous:g}."
    word = "higher" if change > 0 else "lower"
    return (
        f"{label} was {abs(change):.0f}% {word} than the week before: "
        f"{current:g} {unit}, previously {previous:g}."
    )


def build_weekly_report(week_start: date, current: Summary, previous: Summary) -> WeeklyReport:
    observations: list[Statement] = []
    missing: list[str] = []
    questions: list[str] = []

    now, before = current.training, previous.training
    basis = f"{now.sessions} training sessions this week, {before.sessions} the week before"
    if now.sessions and before.sessions:
        for label, unit, a, b in (
            ("Training time", "min", now.total_minutes, before.total_minutes),
            ("Training load", "points", now.total_load, before.total_load),
        ):
            observations.append(Statement(text=_describe(label, unit, a, b), based_on=basis))
        if abs(_change(now.total_load, before.total_load)) >= 25:
            questions.append("My training load changed noticeably this week. Was that planned?")
    elif now.sessions:
        observations.append(
            Statement(
                text=f"{now.total_minutes} min of training, load {now.total_load} points.",
                based_on=basis,
            )
        )
        missing.append("Training comparison: no sessions recorded the week before.")
    else:
        missing.append("Training: no sessions recorded this week.")

    matches = current.matches
    if matches.matches:
        text = f"Matches: {matches.wins} won, {matches.losses} lost"
        if matches.unknown:
            text += f", {matches.unknown} without a result"
        observations.append(
            Statement(text=text + ".", based_on=f"this week's match records: {matches.matches}")
        )
        if matches.losses:
            questions.append("What should we work on after this week's lost matches?")

    for metric, (label, unit) in RECOVERY_LABELS.items():
        a, b = getattr(current.recovery, metric), getattr(previous.recovery, metric)
        if a.records < MIN_RECORDS or b.records < MIN_RECORDS or not b.value:
            missing.append(
                f"{label}: {a.records} records this week and {b.records} the week before; "
                f"at least {MIN_RECORDS} in each are needed to compare."
            )
            continue
        observations.append(
            Statement(
                text=_describe(f"Average {label if label == 'HRV' else label.lower()}", unit, a.value, b.value),
                based_on=f"{a.records} records this week, {b.records} the week before",
            )
        )
        if metric == "fatigue" and _change(a.value, b.value) >= 25:
            questions.append("I felt more tired than the week before. Should we discuss the plan?")

    return WeeklyReport(
        week_start=week_start,
        week_end=week_start + timedelta(days=6),
        method=METHOD,
        current=current,
        previous=previous,
        observations=observations,
        not_enough_data=missing,
        questions_for_coach=questions,
    )
