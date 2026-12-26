# Data dictionary

The tables are defined in `backend/app/models`, the validation rules in
`backend/app/schemas/records.py`.

## Data categories

| Category | Meaning | Where it is stored |
|---|---|---|
| Measured | From a device or another reliable source | Database |
| Subjective | The player's own rating, 1–10 | Database |
| Calculated | Computed by the application | Never stored; computed on request |
| Interpretation | Text in the weekly report | Never stored; labelled "interpretation" |

`GET /api/metrics` returns the unit and category of every metric.

## Fields shared by all records

| Field | Notes |
|---|---|
| `source` | `manual`, `garmin`, `whoop` or `csv` |
| `notes` | Optional, up to 2000 characters |
| `created_at`, `updated_at` | UTC |

Dates and times entered by the player are local times without a time zone.

## `training_sessions`

| Field | Unit | Category | Required |
|---|---|---|---|
| `started_at` | local date and time | | yes |
| `training_type` | `tennis`, `physical`, `strength`, `cardio`, `recovery` | | yes |
| `duration_minutes` | min, 1–1440 | measured | yes |
| `rpe` | 1–10 | subjective | yes |
| `average_heart_rate_bpm`, `max_heart_rate_bpm` | bpm, 20–250 | measured | no |
| `session_load` | points, `duration_minutes × rpe` | calculated | not stored |

## `matches` and `match_stats`

Required: `played_on` and `opponent`. The format defaults to `best_of_3` and the
result to `unknown`. The score is text with the player's games first:
`6-4 3-6 7-6(5)`. A score that contradicts the format or result is rejected.
Unfinished sets are allowed, because a match can end by retirement.

All statistics are optional and live in `match_stats`, one row per match.

## `daily_recovery`

One row per day **and source**, so device data never overwrites a manual entry.
At least one value is required.

| Field | Unit | Category |
|---|---|---|
| `sleep_minutes` | min | measured |
| `sleep_quality`, `fatigue`, `muscle_soreness`, `stress` | 1–10 | subjective |
| `hrv_ms` | ms | measured |
| `resting_heart_rate_bpm` | bpm | measured |
| `recovery_score_percent` | % | measured (provided by the device) |

## `nutrition_logs`

`logged_at`, `entry_type` (`meal`, `snack`, `drink`, `supplement`, `other`),
`description`, and an optional `water_ml` (ml, measured).

## Account tables

`accounts` holds the password hash, `auth_sessions` holds hashes of session
tokens, and `players` holds the profile.
