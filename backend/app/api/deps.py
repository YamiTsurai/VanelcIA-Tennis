from dataclasses import dataclass
from datetime import date
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import hash_token
from app.core.time import utc_now
from app.models import Account, AuthSession, Player

SESSION_COOKIE = "valencia_session"

Db = Annotated[Session, Depends(get_db)]
SessionToken = Annotated[str | None, Cookie(alias=SESSION_COOKIE)]


def find_account(db: Session, token: str | None) -> Account | None:
    if not token:
        return None
    session = db.get(AuthSession, hash_token(token))
    if session is None or session.expires_at <= utc_now():
        return None
    return db.get(Account, session.account_id)


def current_account(db: Db, token: SessionToken = None) -> Account:
    account = find_account(db, token)
    if account is None:
        raise HTTPException(401, "Please sign in")
    return account


CurrentAccount = Annotated[Account, Depends(current_account)]


def current_player(account: CurrentAccount) -> Player:
    return account.player


CurrentPlayer = Annotated[Player, Depends(current_player)]


@dataclass(frozen=True)
class Period:
    start: date | None
    end: date | None


def read_period(
    start: Annotated[date | None, Query(alias="from")] = None,
    end: Annotated[date | None, Query(alias="to")] = None,
) -> Period:
    if start and end and start > end:
        raise HTTPException(422, "The start date must not be after the end date")
    return Period(start, end)


PeriodQuery = Annotated[Period, Depends(read_period)]
