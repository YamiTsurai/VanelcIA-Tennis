"""Example records without real athlete data."""

PASSWORD = "correct horse"


def training(**changes):
    return {
        "started_at": "2026-03-02T18:00",
        "training_type": "tennis",
        "duration_minutes": 90,
        "rpe": 6,
    } | changes


def match(**changes):
    return {
        "played_on": "2026-03-07",
        "opponent": "Opponent A",
        "result": "win",
        "score": "6-4 3-6 7-6(5)",
    } | changes


def recovery(**changes):
    return {"day": "2026-03-02", "sleep_minutes": 480, "fatigue": 4} | changes


def nutrition(**changes):
    return {
        "logged_at": "2026-03-02T12:00",
        "entry_type": "drink",
        "description": "Water",
        "water_ml": 500,
    } | changes


EXAMPLES = {
    "training": training(),
    "matches": match(),
    "recovery": recovery(),
    "nutrition": nutrition(),
}


def add(client, kind, payload):
    response = client.post(f"/api/{kind}", json=payload)
    assert response.status_code == 201, response.text
    return response.json()
