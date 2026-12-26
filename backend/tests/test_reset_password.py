import pytest

from app import reset_password
from tests.helpers import PASSWORD


def answer(monkeypatch, *passwords):
    answers = iter(passwords)
    monkeypatch.setattr(reset_password, "getpass", lambda _prompt: next(answers))


def test_reset_changes_password_and_signs_out(client, monkeypatch):
    answer(monkeypatch, "new password", "new password")

    reset_password.main()

    assert client.get("/api/player").status_code == 401
    assert client.post("/api/auth/login", json={"password": PASSWORD}).status_code == 403
    assert client.post("/api/auth/login", json={"password": "new password"}).status_code == 200


@pytest.mark.parametrize("answers", [("short",), ("new password", "different one")])
def test_reset_refuses_bad_input(client, monkeypatch, answers):
    answer(monkeypatch, *answers)

    with pytest.raises(SystemExit):
        reset_password.main()

    assert client.post("/api/auth/login", json={"password": PASSWORD}).status_code == 200
