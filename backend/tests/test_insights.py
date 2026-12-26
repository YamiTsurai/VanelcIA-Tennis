import json

import pytest

from tests.helpers import EXAMPLES, add, match, recovery, training

CSV = {"Content-Type": "text/csv"}


def analytics(client, start, end):
    response = client.get(f"/api/analytics?from={start}&to={end}")
    assert response.status_code == 200, response.text
    return response.json()


def test_empty_period_has_no_invented_averages(client):
    result = analytics(client, "2026-03-02", "2026-03-08")["current"]

    assert result["training"]["average_minutes"] is None
    assert result["matches"]["win_percentage"] is None
    assert result["recovery"]["hrv_ms"] == {"value": None, "records": 0}


def test_training_totals_and_previous_period(client):
    add(client, "training", training(started_at="2026-03-01T10:00", duration_minutes=30, rpe=5))
    add(client, "training", training(started_at="2026-03-02T10:00", duration_minutes=60, rpe=5))
    add(client, "training", training(started_at="2026-03-08T22:00", duration_minutes=90, rpe=8,
                                     training_type="strength"))

    result = analytics(client, "2026-03-02", "2026-03-08")

    assert result["current"]["training"] == {
        "sessions": 2,
        "total_minutes": 150,
        "average_minutes": 75.0,
        "total_load": 1020,
        "by_type": {
            "tennis": {"sessions": 1, "minutes": 60},
            "strength": {"sessions": 1, "minutes": 90},
        },
    }
    assert (result["previous_start"], result["previous_end"]) == ("2026-02-23", "2026-03-01")
    assert result["previous"]["training"]["total_load"] == 150
    assert [week["load"] for week in result["weeks"]] == [1020]


def test_win_percentage_ignores_unknown_results(client):
    add(client, "matches", match(tournament="Open"))
    add(client, "matches", match(tournament="Open", score="4-6 4-6", result="loss"))
    add(client, "matches", match(opponent="Opponent B", score=None, result="unknown"))

    result = analytics(client, "2026-03-01", "2026-03-31")["current"]["matches"]

    assert (result["wins"], result["losses"], result["unknown"]) == (1, 1, 1)
    assert result["win_percentage"] == 50.0
    assert result["by_tournament"] == [
        {"tournament": "Open", "matches": 2, "wins": 1, "losses": 1}
    ]


def test_recovery_average_counts_only_recorded_values(client):
    add(client, "recovery", recovery(day="2026-03-02", hrv_ms=60))
    add(client, "recovery", recovery(day="2026-03-03", hrv_ms=70))
    add(client, "recovery", recovery(day="2026-03-04"))

    result = analytics(client, "2026-03-02", "2026-03-08")["current"]["recovery"]

    assert result["hrv_ms"] == {"value": 65.0, "records": 2}
    assert result["sleep_minutes"]["records"] == 3


def test_weeks_without_records_are_kept(client):
    add(client, "training", training(started_at="2026-03-20T10:00"))

    weeks = analytics(client, "2026-03-04", "2026-03-22")["weeks"]

    assert [week["week_start"] for week in weeks] == ["2026-03-02", "2026-03-09", "2026-03-16"]
    assert [week["sessions"] for week in weeks] == [0, 0, 1]


def test_weekly_report_says_when_data_is_missing(client):
    report = client.get("/api/reports/weekly?day=2026-03-04").json()

    assert (report["week_start"], report["week_end"]) == ("2026-03-02", "2026-03-08")
    assert report["observations"] == []
    assert len(report["not_enough_data"]) == 5


def test_weekly_report_compares_weeks_and_names_its_data(client):
    add(client, "training", training(started_at="2026-02-24T10:00", duration_minutes=60, rpe=5))
    add(client, "training", training(started_at="2026-03-03T10:00", duration_minutes=90, rpe=5))
    for week, sleep in (("2026-02-2", 480), ("2026-03-0", 420)):
        for day in (3, 4, 5):
            add(client, "recovery", recovery(day=f"{week}{day}", sleep_minutes=sleep))

    add(client, "matches", match(played_on="2026-03-08"))

    report = client.get("/api/reports/weekly?day=2026-03-08").json()
    assert "Matches: 1 won, 0 lost." in [item["text"] for item in report["observations"]]
    texts = [item["text"] for item in report["observations"]]

    assert "Training time was 50% higher than the week before: 90 min, previously 60." in texts
    assert "Average sleep duration was 12% lower than the week before: 420 min, previously 480." in texts
    assert all(item["based_on"] for item in report["observations"])
    assert report["questions_for_coach"]


@pytest.mark.parametrize("kind", EXAMPLES)
def test_exported_file_can_be_imported_again(client, kind):
    payload = EXAMPLES[kind] | {"notes": '=HYPERLINK("x"), "quoted"\nsecond line', "source": "garmin"}
    if kind == "matches":
        payload["stats"] = {"aces": 3}
    saved = add(client, kind, payload)
    exported = client.get(f"/api/export/{kind}")
    assert exported.headers["content-type"].startswith("text/csv")
    assert "'=HYPERLINK" in exported.text

    client.delete(f"/api/{kind}/{saved['id']}")
    result = client.post(f"/api/import/{kind}", content=exported.content, headers=CSV).json()
    assert (result["saved"], len(result["accepted"]), result["rejected"]) == (True, 1, [])

    restored = client.get(f"/api/{kind}").json()[0]
    technical = {"id", "created_at", "updated_at"}
    assert {k: v for k, v in restored.items() if k not in technical} == {
        k: v for k, v in saved.items() if k not in technical
    }

    again = client.post(f"/api/import/{kind}", content=exported.content, headers=CSV).json()
    assert again["accepted"] == []
    assert "duplicate" in again["rejected"][0]["reason"]


def test_preview_reports_bad_rows_and_saves_nothing(client):
    content = (
        "started_at;training_type;duration_minutes;rpe\n"
        "2026-03-02 18:00;tennis;90;6\n"
        "2026-03-03 18:00;tennis;90;12\n"
        "not a date;tennis;90;6\n"
        "2026-03-04 18:00;tennis\n"
    )

    result = client.post("/api/import/training/preview", content=content, headers=CSV).json()

    assert result["saved"] is False
    assert [row["line"] for row in result["accepted"]] == [2]
    assert result["accepted"][0]["values"]["source"] == "csv"
    assert [row["line"] for row in result["rejected"]] == [3, 4, 5]
    assert client.get("/api/training").json() == []


@pytest.mark.parametrize(
    ("content", "message"),
    [
        (b"", "empty"),
        (b"started_at,training_type\n", "Missing columns: duration_minutes, rpe"),
        (b"started_at,training_type,duration_minutes,rpe,mood\n", "Unknown columns: mood"),
        ("started_at,Тип\n".encode("cp1251"), "UTF-8"),
    ],
)
def test_unreadable_files_are_refused(client, content, message):
    response = client.post("/api/import/training/preview", content=content, headers=CSV)

    assert response.status_code == 422
    assert message in response.json()["detail"]


def test_upload_limits(client):
    url = "/api/import/training/preview"
    assert client.post(url, content=b"x" * 2_000_001, headers=CSV).status_code == 413
    assert client.post(url, json={}).status_code == 415
    assert client.get("/api/export/secrets").status_code == 404


def test_export_respects_the_period(client):
    add(client, "training", training(started_at="2026-03-02T10:00"))
    add(client, "training", training(started_at="2026-04-02T10:00"))

    text = client.get("/api/export/training?from=2026-04-01&to=2026-04-30").text

    assert "2026-04-02" in text
    assert "2026-03-02" not in text


def test_full_export_contains_every_kind(client):
    for kind, payload in EXAMPLES.items():
        add(client, kind, payload)

    data = client.get("/api/export/all").json()

    assert data["player"]["name"] == "Test Player"
    assert all(len(data[kind]) == 1 for kind in EXAMPLES)
    assert "password" not in json.dumps(data)
