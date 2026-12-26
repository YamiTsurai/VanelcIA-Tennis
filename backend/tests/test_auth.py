from datetime import timedelta

from sqlalchemy import select, update

from app.core.database import SessionLocal
from app.core.time import utc_now
from app.main import app
from app.models import Account, AuthSession, TrainingSession
from tests.helpers import EXAMPLES, PASSWORD, add

PUBLIC = {"/", "/health", "/api/auth/status", "/api/auth/setup", "/api/auth/login",
          "/api/auth/logout"}


def test_every_other_endpoint_requires_sign_in(anonymous):
    checked = 0
    for path, operations in app.openapi()["paths"].items():
        if path in PUBLIC:
            continue
        url = path.replace("{record_id}", "1").replace("{kind_name}", "training")
        for method in operations:
            response = anonymous.request(method, url, headers={"Content-Type": "text/csv"})
            assert response.status_code == 401, f"{method} {path}"
            checked += 1
    assert checked >= 25


def test_setup_works_only_once(client, anonymous):
    response = anonymous.post("/api/auth/setup", json={"name": "Other", "password": "12345678"})

    assert response.status_code == 409


def test_setup_rejects_short_password(anonymous):
    response = anonymous.post("/api/auth/setup", json={"name": "Player", "password": "short"})

    assert response.status_code == 422


def test_login_and_logout(client, anonymous):
    assert anonymous.post("/api/auth/login", json={"password": "wrong"}).status_code == 403
    assert anonymous.post("/api/auth/login", json={"password": PASSWORD}).status_code == 200
    assert anonymous.get("/api/player").json()["name"] == "Test Player"

    token = anonymous.cookies["valencia_session"]
    assert anonymous.post("/api/auth/logout").status_code == 204
    anonymous.cookies.set("valencia_session", token)
    assert anonymous.get("/api/player").status_code == 401


def test_session_cookie_is_protected(client, anonymous):
    response = anonymous.post("/api/auth/login", json={"password": PASSWORD})

    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie
    assert "samesite=strict" in cookie


def test_repeated_failures_lock_login(client, anonymous):
    for _ in range(5):
        anonymous.post("/api/auth/login", json={"password": "wrong"})

    assert anonymous.post("/api/auth/login", json={"password": PASSWORD}).status_code == 429


def test_expired_session_is_rejected(client):
    with SessionLocal() as db:
        db.execute(update(AuthSession).values(expires_at=utc_now() - timedelta(seconds=1)))
        db.commit()

    assert client.get("/api/player").status_code == 401


def test_secrets_are_not_stored_in_plain_text(client):
    with SessionLocal() as db:
        assert PASSWORD not in db.scalar(select(Account.password_hash))
        assert db.scalar(select(AuthSession.token_hash)) != client.cookies["valencia_session"]


def test_player_profile_can_be_updated(client):
    profile = {"name": "New Name", "dominant_hand": "left", "backhand": "two_handed"}

    assert client.put("/api/player", json=profile).status_code == 200
    assert client.get("/api/player").json().items() >= profile.items()
    assert client.put("/api/player", json={"name": "X", "backhand": "none"}).status_code == 422


def test_account_deletion_needs_password_and_removes_everything(client):
    for kind, payload in EXAMPLES.items():
        add(client, kind, payload)

    assert client.post("/api/account/delete", json={"password": "wrong"}).status_code == 403
    assert client.post("/api/account/delete", json={"password": PASSWORD}).status_code == 204

    with SessionLocal() as db:
        assert db.scalar(select(Account)) is None
        assert db.scalar(select(TrainingSession)) is None
    assert client.get("/api/auth/status").json() == {"configured": False, "authenticated": False}
