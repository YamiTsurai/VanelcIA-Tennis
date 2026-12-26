from datetime import UTC, datetime


def utc_now() -> datetime:
    """Current UTC time without tzinfo, because SQLite does not store time zones."""
    return datetime.now(UTC).replace(tzinfo=None)
