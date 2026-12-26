"""Analytics, weekly report, and data import and export."""

from datetime import date, timedelta
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel

from app.api.deps import CurrentPlayer, Db, PeriodQuery
from app.schemas.account import PlayerOut
from app.schemas.analytics import AnalyticsOut, Summary, WeeklyReport
from app.services.analytics import monday_of, summarize, weekly_points
from app.services.csv_files import CsvError, ParsedCsv, export_csv, parse_csv
from app.services.metrics import METRICS, Metric
from app.services.records import (
    KINDS,
    MATCHES,
    RECOVERY,
    TRAINING,
    RecordKind,
    list_records,
    new_record,
)
from app.services.report import build_weekly_report

router = APIRouter(prefix="/api", tags=["insights"])

MAX_PERIOD_DAYS = 3660
MAX_UPLOAD_BYTES = 2_000_000


def _load(db: Db, player_id: int, start: date, end: date):
    return [
        list_records(db, kind, player_id, start, end) for kind in (TRAINING, MATCHES, RECOVERY)
    ]


def _summary(db: Db, player_id: int, start: date, end: date) -> Summary:
    return summarize(*_load(db, player_id, start, end))


@router.get("/metrics")
def metrics(player: CurrentPlayer) -> dict[str, Metric]:
    """Unit and data category of every metric."""
    return METRICS


@router.get("/analytics")
def analytics(player: CurrentPlayer, db: Db, period: PeriodQuery) -> AnalyticsOut:
    """Totals for a period and for the period of equal length just before it."""
    if period.start is None or period.end is None:
        raise HTTPException(422, "Both dates are required")
    days = (period.end - period.start).days + 1
    if days > MAX_PERIOD_DAYS:
        raise HTTPException(422, "The period must not be longer than 10 years")
    previous_start = period.start - timedelta(days=days)
    previous_end = period.start - timedelta(days=1)
    training, matches, recovery = _load(db, player.id, period.start, period.end)
    return AnalyticsOut(
        start=period.start,
        end=period.end,
        previous_start=previous_start,
        previous_end=previous_end,
        current=summarize(training, matches, recovery),
        previous=_summary(db, player.id, previous_start, previous_end),
        weeks=weekly_points(training, matches, period.start, period.end),
    )


@router.get("/reports/weekly")
def weekly_report(player: CurrentPlayer, db: Db, day: date) -> WeeklyReport:
    """Report for the Monday to Sunday week that contains the given day."""
    start = monday_of(day)
    week = timedelta(days=7)
    end = start + timedelta(days=6)
    return build_weekly_report(
        start,
        _summary(db, player.id, start, end),
        _summary(db, player.id, start - week, end - week),
    )


def _kind(kind_name: str) -> RecordKind:
    if kind_name not in KINDS:
        raise HTTPException(404, "Unknown record type")
    return KINDS[kind_name]


Kind = Annotated[RecordKind, Depends(_kind)]


@router.get("/export/all")
def export_all(player: CurrentPlayer, db: Db, response: Response) -> dict[str, Any]:
    """Everything stored about the player, as JSON."""
    response.headers["Content-Disposition"] = 'attachment; filename="valencia-all-data.json"'
    data: dict[str, Any] = {"player": PlayerOut.model_validate(player).model_dump(mode="json")}
    for kind in KINDS.values():
        data[kind.name] = [
            kind.schema_out.model_validate(row).model_dump(mode="json")
            for row in list_records(db, kind, player.id, None, None)
        ]
    return data


@router.get("/export/{kind_name}")
def export_records(kind: Kind, player: CurrentPlayer, db: Db, period: PeriodQuery) -> Response:
    content = export_csv(kind, list_records(db, kind, player.id, period.start, period.end))
    return Response(
        content.encode("utf-8-sig"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="valencia-{kind.name}.csv"'},
    )


class ImportRow(BaseModel):
    line: int
    values: dict[str, Any]


class RejectedRow(BaseModel):
    line: int
    reason: str


class ImportReport(BaseModel):
    saved: bool
    accepted: list[ImportRow]
    rejected: list[RejectedRow]


async def _parse_upload(request: Request, kind: Kind, player: CurrentPlayer, db: Db) -> ParsedCsv:
    if request.headers.get("content-type", "").split(";")[0].strip() != "text/csv":
        raise HTTPException(415, "Send the file as text/csv")
    content = bytearray()
    async for chunk in request.stream():
        content += chunk
        if len(content) > MAX_UPLOAD_BYTES:
            raise HTTPException(413, "The file is larger than 2 MB")
    try:
        return parse_csv(db, kind, player.id, bytes(content))
    except CsvError as error:
        raise HTTPException(422, str(error)) from None


Upload = Annotated[ParsedCsv, Depends(_parse_upload)]


def _report(parsed: ParsedCsv, saved: bool) -> ImportReport:
    return ImportReport(
        saved=saved,
        accepted=[
            ImportRow(line=line, values=item.model_dump(mode="json", exclude_none=True))
            for line, item in parsed.accepted
        ],
        rejected=[RejectedRow(line=line, reason=reason) for line, reason in parsed.rejected],
    )


@router.post("/import/{kind_name}/preview")
def preview_import(parsed: Upload) -> ImportReport:
    """Check a file and show what would be saved. Nothing is written."""
    return _report(parsed, saved=False)


@router.post("/import/{kind_name}")
def save_import(parsed: Upload, kind: Kind, player: CurrentPlayer, db: Db) -> ImportReport:
    """Check the file again and save the accepted rows together."""
    db.add_all(new_record(kind, player.id, item) for _, item in parsed.accepted)
    db.commit()
    return _report(parsed, saved=True)
