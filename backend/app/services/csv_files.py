"""CSV import and export."""

import csv
import io
from dataclasses import dataclass, field

from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.schemas.records import MatchStatsIn, Schema
from app.services.records import KINDS, RecordKind, list_records

STATS_COLUMNS = tuple(MatchStatsIn.model_fields)
MAX_ROWS = 5000
# Spreadsheet programs run cells that start with these characters as formulas.
FORMULA_START = ("=", "+", "-", "@", "\t", "\r")


class CsvError(ValueError):
    """The whole file cannot be read."""


@dataclass
class ParsedCsv:
    accepted: list[tuple[int, Schema]] = field(default_factory=list)
    rejected: list[tuple[int, str]] = field(default_factory=list)


def input_columns(kind: RecordKind) -> list[str]:
    columns = [name for name in kind.schema_in.model_fields if name != "stats"]
    # The date comes first because it is the first thing a person looks for.
    columns.sort(key=lambda name: name != kind.date_field)
    return columns + (list(STATS_COLUMNS) if kind.name == "matches" else [])


def required_columns(kind: RecordKind) -> list[str]:
    return [name for name, info in kind.schema_in.model_fields.items() if info.is_required()]


def _to_cell(value) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return f"'{value}" if value.startswith(FORMULA_START) else value
    return value.isoformat() if hasattr(value, "isoformat") else str(value)


def _from_cell(cell: str | None) -> str | None:
    cell = (cell or "").strip()
    if cell.startswith("'") and cell[1:].startswith(FORMULA_START):
        cell = cell[1:]
    return cell or None


def export_csv(kind: RecordKind, records: list) -> str:
    columns = input_columns(kind)
    calculated = ["session_load"] if kind.name == "training" else []
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\r\n")
    writer.writerow(columns + calculated)
    for record in records:
        writer.writerow(
            _to_cell(
                getattr(record.stats, name, None)
                if name in STATS_COLUMNS
                else getattr(record, name)
            )
            for name in columns + calculated
        )
    return output.getvalue()


def _identity(kind: RecordKind, item) -> tuple:
    return tuple(getattr(item, name) for name in kind.identity)


def _explain(error: ValidationError) -> str:
    return "; ".join(
        ": ".join(filter(None, (".".join(map(str, item["loc"])), item["msg"])))
        for item in error.errors()
    )


def parse_csv(db: Session, kind: RecordKind, player_id: int, content: bytes) -> ParsedCsv:
    """Check every row without saving anything."""
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise CsvError("The file is not UTF-8. Save it as “CSV UTF-8” and try again") from None

    header = text.split("\n", 1)[0]
    delimiter = ";" if header.count(";") > header.count(",") else ","
    reader = csv.DictReader(io.StringIO(text, newline=""), delimiter=delimiter)
    names = [(name or "").strip() for name in reader.fieldnames or []]
    if not any(names):
        raise CsvError("The file is empty")
    reader.fieldnames = names

    # session_load is calculated, so an exported file may contain it but it is not imported.
    ignored = {"session_load"} if kind.name == "training" else set()
    unknown = [name for name in names if name not in input_columns(kind) and name not in ignored]
    missing = [name for name in required_columns(kind) if name not in names]
    if len(set(names)) != len(names):
        raise CsvError("The header contains the same column twice")
    if unknown:
        raise CsvError(f"Unknown columns: {', '.join(name or '(empty)' for name in unknown)}")
    if missing:
        raise CsvError(f"Missing columns: {', '.join(missing)}")

    seen = {_identity(kind, row) for row in list_records(db, kind, player_id, None, None)}
    parsed = ParsedCsv()
    try:
        for index, row in enumerate(reader):
            if index >= MAX_ROWS:
                raise CsvError(f"The file has more than {MAX_ROWS} rows. Split it into parts")
            line = reader.line_num
            if None in row or None in row.values():
                parsed.rejected.append((line, "wrong number of columns"))
                continue
            values = {name: _from_cell(row[name]) for name in names if name not in ignored}
            values = {name: value for name, value in values.items() if value is not None}
            stats = {name: values.pop(name) for name in STATS_COLUMNS if name in values}
            if stats:
                values["stats"] = stats
            values.setdefault("source", "csv")
            try:
                item = kind.schema_in.model_validate(values)
            except ValidationError as error:
                parsed.rejected.append((line, _explain(error)))
                continue
            identity = _identity(kind, item)
            if identity in seen:
                parsed.rejected.append((line, "duplicate of an existing record or an earlier row"))
                continue
            seen.add(identity)
            parsed.accepted.append((line, item))
    except csv.Error as error:
        raise CsvError(f"The file cannot be read as CSV: {error}") from None
    return parsed


__all__ = ["KINDS", "CsvError", "export_csv", "parse_csv"]
