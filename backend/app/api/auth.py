from datetime import timedelta

from fastapi import APIRouter, HTTPException, Response
from sqlalchemy import delete, select

from app.api.deps import (
    SESSION_COOKIE,
    CurrentAccount,
    CurrentPlayer,
    Db,
    SessionToken,
    find_account,
)
from app.core.config import COOKIE_SECURE, SESSION_DAYS
from app.core.security import (
    hash_password,
    hash_token,
    login_throttle,
    new_session_token,
    verify_password,
)
from app.core.time import utc_now
from app.models import Account, AuthSession, Player
from app.schemas.account import AuthStatus, PasswordIn, PlayerIn, PlayerOut, SetupIn

router = APIRouter(prefix="/api", tags=["account"])


def _start_session(db: Db, account: Account, response: Response) -> None:
    db.execute(delete(AuthSession).where(AuthSession.expires_at <= utc_now()))
    token = new_session_token()
    lifetime = timedelta(days=SESSION_DAYS)
    db.add(
        AuthSession(
            token_hash=hash_token(token),
            account_id=account.id,
            expires_at=utc_now() + lifetime,
        )
    )
    db.commit()
    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=int(lifetime.total_seconds()),
        httponly=True,
        samesite="strict",
        secure=COOKIE_SECURE,
    )


def _require_password(password: str, account: Account) -> None:
    if login_throttle.is_locked():
        raise HTTPException(429, "Too many attempts. Wait 30 seconds and try again")
    if not verify_password(password, account.password_hash):
        login_throttle.record_failure()
        raise HTTPException(403, "Wrong password")
    login_throttle.reset()


@router.get("/auth/status")
def status(db: Db, token: SessionToken = None) -> AuthStatus:
    return AuthStatus(
        configured=db.scalar(select(Account.id).limit(1)) is not None,
        authenticated=find_account(db, token) is not None,
    )


@router.post("/auth/setup", status_code=201)
def setup(payload: SetupIn, db: Db, response: Response) -> AuthStatus:
    """Create the only account. Works once, on a new database."""
    if db.scalar(select(Account.id).limit(1)) is not None:
        raise HTTPException(409, "The account already exists. Please sign in")
    # The fixed id makes a second, simultaneous setup fail instead of adding an account.
    account = Account(id=1, password_hash=hash_password(payload.password))
    account.player = Player(name=payload.name)
    db.add(account)
    db.flush()
    _start_session(db, account, response)
    return AuthStatus(configured=True, authenticated=True)


@router.post("/auth/login")
def login(payload: PasswordIn, db: Db, response: Response) -> AuthStatus:
    account = db.scalar(select(Account).limit(1))
    if account is None:
        raise HTTPException(409, "Create the account first")
    _require_password(payload.password, account)
    _start_session(db, account, response)
    return AuthStatus(configured=True, authenticated=True)


@router.post("/auth/logout", status_code=204)
def logout(db: Db, response: Response, token: SessionToken = None) -> None:
    if token:
        db.execute(delete(AuthSession).where(AuthSession.token_hash == hash_token(token)))
        db.commit()
    response.delete_cookie(SESSION_COOKIE)


@router.get("/player", response_model=PlayerOut)
def read_player(player: CurrentPlayer):
    return player


@router.put("/player", response_model=PlayerOut)
def update_player(payload: PlayerIn, player: CurrentPlayer, db: Db):
    for name, value in payload.model_dump().items():
        setattr(player, name, value)
    db.commit()
    return player


@router.post("/account/delete", status_code=204)
def delete_account(
    payload: PasswordIn, account: CurrentAccount, db: Db, response: Response
) -> None:
    """Permanently delete the account and every record."""
    _require_password(payload.password, account)
    db.delete(account)
    db.commit()
    response.delete_cookie(SESSION_COOKIE)
