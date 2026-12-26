import pytest

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models import Account, Player, TrainingSession
from app.core.time import utc_now
from tests.helpers import EXAMPLES, add, match, nutrition, recovery, training


@pytest.mark.parametrize("kind", EXAMPLES)
def test_create_read_update_delete(client, kind):
    created = add(client, kind, EXAMPLES[kind])
    url = f"/api/{kind}/{created['id']}"
    assert created["source"] == "manual"
    assert client.get(url).json() == created

    changed = client.put(url, json=EXAMPLES[kind] | {"notes": "Felt good"})
    assert changed.status_code == 200
    assert client.get(url).json()["notes"] == "Felt good"

    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404
    assert client.get(f"/api/{kind}").json() == []


def test_session_load_is_duration_times_rpe(client):
    assert add(client, "training", training(duration_minutes=90, rpe=6))["session_load"] == 540


@pytest.mark.parametrize(
    "changes",
    [
        {"rpe": 0},
        {"rpe": 11},
        {"duration_minutes": 0},
        {"training_type": "chess"},
        {"started_at": "yesterday"},
        {"average_heart_rate_bpm": 180, "max_heart_rate_bpm": 150},
        {"session_load": 1},
        {"source": "guess"},
    ],
)
def test_invalid_training_is_rejected(client, changes):
    assert client.post("/api/training", json=training(**changes)).status_code == 422


def test_match_can_be_saved_with_only_basic_fields(client):
    saved = add(client, "matches", {"played_on": "2026-03-07", "opponent": "Opponent A"})

    assert saved["result"] == "unknown"
    assert saved["stats"] is None


def test_match_statistics_can_be_added_changed_and_removed(client):
    saved = add(client, "matches", match(stats={"aces": 3}))
    url = f"/api/matches/{saved['id']}"
    assert saved["stats"]["aces"] == 3
    assert saved["stats"]["winners"] is None

    changed = client.put(url, json=match(stats={"aces": 4, "winners": 20})).json()
    assert (changed["stats"]["aces"], changed["stats"]["winners"]) == (4, 20)

    assert client.put(url, json=match(stats={"aces": None})).json()["stats"] is None


@pytest.mark.parametrize(
    "changes",
    [
        {"score": "six four"},
        {"score": "6-4 6-4 6-4 6-4"},
        {"score": "4-6 4-6", "result": "win"},
        {"score": "6-4 6-4", "result": "loss"},
        {"opponent": "  "},
        {"stats": {"first_serves_attempted": 10, "first_serves_in": 11}},
        {"stats": {"break_points_won": 3, "break_points_total": 2}},
    ],
)
def test_invalid_match_is_rejected(client, changes):
    assert client.post("/api/matches", json=match(**changes)).status_code == 422


def test_score_is_normalized(client):
    assert add(client, "matches", match(score=" 6:4, 6:3 "))["score"] == "6-4 6-3"


def test_match_can_be_won_by_retirement(client):
    assert add(client, "matches", match(score="4-6 3-2", result="win"))["result"] == "win"


def test_devices_do_not_overwrite_manual_recovery(client):
    add(client, "recovery", recovery(sleep_minutes=480))
    add(client, "recovery", recovery(sleep_minutes=455, source="whoop"))

    assert client.post("/api/recovery", json=recovery()).status_code == 409
    rows = {row["source"]: row["sleep_minutes"] for row in client.get("/api/recovery").json()}
    assert rows == {"manual": 480, "whoop": 455}


def test_recovery_needs_at_least_one_value(client):
    assert client.post("/api/recovery", json={"day": "2026-03-02"}).status_code == 422


def test_nutrition_rejects_negative_water(client):
    assert client.post("/api/nutrition", json=nutrition(water_ml=-1)).status_code == 422


def test_period_filter_includes_both_ends(client):
    for day in ("2026-03-01T23:59", "2026-03-02T00:00", "2026-03-03T23:59", "2026-03-04T00:00"):
        add(client, "training", training(started_at=day))

    rows = client.get("/api/training?from=2026-03-02&to=2026-03-03").json()
    assert [row["started_at"] for row in rows] == ["2026-03-03T23:59:00", "2026-03-02T00:00:00"]
    assert client.get("/api/training?from=2026-03-03&to=2026-03-02").status_code == 422


def test_another_players_record_is_not_visible(client):
    with SessionLocal() as db:
        other = Account(password_hash=hash_password("another one"), player=Player(name="Other"))
        db.add(other)
        db.flush()
        row = TrainingSession(
            player_id=other.player.id, started_at=utc_now(), training_type="tennis",
            duration_minutes=60, rpe=5,
        )
        db.add(row)
        db.commit()
        url = f"/api/training/{row.id}"

    assert client.get(url).status_code == 404
    assert client.put(url, json=training()).status_code == 404
    assert client.delete(url).status_code == 404
    assert client.get("/api/training").json() == []
