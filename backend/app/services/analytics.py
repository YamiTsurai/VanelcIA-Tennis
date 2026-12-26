"""Calculated values. Missing data stays missing: averages use only recorded values."""

from collections import defaultdict
from datetime import date, timedelta

from app.schemas.analytics import (
    Average,
    MatchSummary,
    RecoverySummary,
    Summary,
    TournamentResult,
    TrainingSummary,
    TypeTotal,
    WeekPoint,
)
from app.schemas.records import RECOVERY_METRICS


def average(values) -> Average:
    known = [value for value in values if value is not None]
    if not known:
        return Average(value=None, records=0)
    return Average(value=round(sum(known) / len(known), 1), records=len(known))


def summarize_training(sessions) -> TrainingSummary:
    by_type = defaultdict(lambda: TypeTotal(sessions=0, minutes=0))
    for session in sessions:
        by_type[session.training_type].sessions += 1
        by_type[session.training_type].minutes += session.duration_minutes
    return TrainingSummary(
        sessions=len(sessions),
        total_minutes=sum(session.duration_minutes for session in sessions),
        average_minutes=average(session.duration_minutes for session in sessions).value,
        total_load=sum(session.session_load for session in sessions),
        by_type=dict(by_type),
    )


def win_percentage(wins: int, losses: int) -> float | None:
    """Matches with an unknown result are left out."""
    decided = wins + losses
    return round(100 * wins / decided, 1) if decided else None


def summarize_matches(matches) -> MatchSummary:
    def count(items, result):
        return sum(match.result == result for match in items)

    tournaments = defaultdict(list)
    for match in matches:
        if match.tournament:
            tournaments[match.tournament].append(match)

    wins, losses = count(matches, "win"), count(matches, "loss")
    return MatchSummary(
        matches=len(matches),
        wins=wins,
        losses=losses,
        unknown=count(matches, "unknown"),
        win_percentage=win_percentage(wins, losses),
        by_tournament=[
            TournamentResult(
                tournament=name,
                matches=len(items),
                wins=count(items, "win"),
                losses=count(items, "loss"),
            )
            for name, items in sorted(tournaments.items())
        ],
    )


def summarize(training, matches, recovery) -> Summary:
    return Summary(
        training=summarize_training(training),
        matches=summarize_matches(matches),
        recovery=RecoverySummary(
            **{
                metric: average(getattr(row, metric) for row in recovery)
                for metric in RECOVERY_METRICS
            }
        ),
    )


def monday_of(day: date) -> date:
    return day - timedelta(days=day.weekday())


def weekly_points(training, matches, start: date, end: date) -> list[WeekPoint]:
    """One point per calendar week that overlaps the period."""
    points = {}
    week = monday_of(start)
    while week <= end:
        points[week] = WeekPoint(week_start=week)
        week += timedelta(days=7)
    for session in training:
        point = points[monday_of(session.started_at.date())]
        point.sessions += 1
        point.minutes += session.duration_minutes
        point.load += session.session_load
    for match in matches:
        point = points[monday_of(match.played_on)]
        point.matches += 1
        point.wins += match.result == "win"
        point.losses += match.result == "loss"
    return list(points.values())
