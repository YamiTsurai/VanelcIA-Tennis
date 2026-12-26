import { useState } from "react";
import { RecoveryLines, type RecoveryMetric } from "../components/charts";
import { Tag } from "../components/common";
import { type Field, NOTES_FIELD, SOURCE_FIELD } from "../components/RecordForm";
import { RecordPage, type RecordPageConfig } from "../components/RecordPage";
import {
  isoDay,
  nowLocal,
  showDateTime,
  showDay,
  showDuration,
  showName,
  showNumber,
  toClock,
} from "../services/format";
import type { Match, Nutrition, Recovery, Training } from "../types/api";

const today = () => isoDay(new Date());

function rating(name: string, label: string, required = false): Field {
  const scale = { type: "number", min: 1, max: 10, step: 1, category: "subjective" } as const;
  return { name, label: `${label} (1–10)`, required, ...scale };
}

function heartRate(name: string, label: string): Field {
  const scale = { type: "number", min: 20, max: 250, step: 1, category: "measured" } as const;
  return { name, label: `${label} (bpm)`, ...scale };
}

const training: RecordPageConfig<Training> = {
  kind: "training",
  title: "Training",
  itemName: "training session",
  groups: [
    {
      title: "Session",
      fields: [
        { name: "started_at", label: "Date and time", type: "datetime-local", required: true },
        {
          name: "training_type",
          label: "Type",
          type: "select",
          required: true,
          options: ["tennis", "physical", "strength", "cardio", "recovery"],
        },
        {
          name: "duration_minutes",
          label: "Duration (min)",
          type: "number",
          required: true,
          min: 1,
          max: 1440,
          step: 1,
          category: "measured",
        },
        rating("rpe", "Intensity, RPE", true),
        heartRate("average_heart_rate_bpm", "Average heart rate"),
        heartRate("max_heart_rate_bpm", "Maximum heart rate"),
        SOURCE_FIELD,
        NOTES_FIELD,
      ],
    },
  ],
  defaults: () => ({ started_at: nowLocal(), training_type: "tennis", source: "manual" }),
  describe: (record) => `training on ${showDateTime(record.started_at)}`,
  columns: [
    { label: "Date", show: (record) => showDateTime(record.started_at) },
    { label: "Type", show: (record) => showName(record.training_type) },
    { label: "Duration", numeric: true, show: (record) => showDuration(record.duration_minutes) },
    { label: "RPE", numeric: true, show: (record) => record.rpe },
    { label: "Load", numeric: true, show: (record) => showNumber(record.session_load) },
    {
      label: "Heart rate",
      show: (record) =>
        [
          record.average_heart_rate_bpm && `avg ${record.average_heart_rate_bpm}`,
          record.max_heart_rate_bpm && `max ${record.max_heart_rate_bpm}`,
        ]
          .filter(Boolean)
          .join(", "),
    },
  ],
  children: () => (
    <p className="hint">
      Load = duration × RPE <Tag category="calculated" /> It is a simple estimate, not a medical
      metric.
    </p>
  ),
};

export const TrainingPage = () => <RecordPage config={training} />;

const statistic = (name: string, label: string): Field => ({
  name: `stats.${name}`,
  label,
  type: "number",
  min: 0,
  max: 1000,
  step: 1,
});

const matches: RecordPageConfig<Match> = {
  kind: "matches",
  title: "Matches",
  itemName: "match",
  groups: [
    {
      title: "Match",
      fields: [
        { name: "played_on", label: "Date", type: "date", required: true },
        { name: "opponent", label: "Opponent", type: "text", required: true },
        { name: "tournament", label: "Tournament", type: "text" },
        { name: "round", label: "Round", type: "text" },
        {
          name: "surface",
          label: "Surface",
          type: "select",
          options: ["hard", "clay", "grass", "carpet", "other"],
        },
        {
          name: "match_format",
          label: "Format",
          type: "select",
          required: true,
          options: ["one_set", "best_of_3", "best_of_5", "other"],
        },
        {
          name: "result",
          label: "Result",
          type: "select",
          required: true,
          options: ["win", "loss", "unknown"],
        },
        {
          name: "score",
          label: "Score by sets, yours first",
          type: "text",
          placeholder: "6-4 3-6 7-6(5)",
        },
        SOURCE_FIELD,
        NOTES_FIELD,
      ],
    },
    {
      title: "Match statistics (optional)",
      optional: true,
      fields: [
        statistic("aces", "Aces"),
        statistic("double_faults", "Double faults"),
        statistic("first_serves_attempted", "First serves attempted"),
        statistic("first_serves_in", "First serves in"),
        statistic("first_serve_points_won", "Points won on first serve"),
        statistic("second_serve_points_won", "Points won on second serve"),
        statistic("break_points_won", "Break points won"),
        statistic("break_points_total", "Break points total"),
        statistic("unforced_errors", "Unforced errors"),
        statistic("winners", "Winners"),
      ],
    },
  ],
  defaults: () => ({
    played_on: today(),
    match_format: "best_of_3",
    result: "unknown",
    source: "manual",
  }),
  describe: (record) => `match against ${record.opponent} on ${showDay(record.played_on)}`,
  columns: [
    { label: "Date", show: (record) => showDay(record.played_on) },
    { label: "Opponent", show: (record) => record.opponent },
    { label: "Result", show: (record) => showName(record.result) },
    { label: "Score", show: (record) => record.score ?? "" },
    {
      label: "Tournament",
      show: (record) => [record.tournament, record.round].filter(Boolean).join(", "),
    },
    { label: "Surface", show: (record) => (record.surface ? showName(record.surface) : "") },
  ],
};

export const MatchesPage = () => <RecordPage config={matches} />;

const RECOVERY_CHARTS: Record<RecoveryMetric, { name: string; format: (v: number) => string }> = {
  sleep_minutes: { name: "Sleep duration, h:min", format: toClock },
  hrv_ms: { name: "HRV, ms", format: String },
  resting_heart_rate_bpm: { name: "Resting heart rate, bpm", format: String },
  fatigue: { name: "Fatigue, 1–10", format: String },
  recovery_score_percent: { name: "Recovery Score, %", format: String },
};

function RecoveryChart({ records }: { records: Recovery[] }) {
  const [metric, setMetric] = useState<RecoveryMetric>("sleep_minutes");
  const chart = RECOVERY_CHARTS[metric];
  return (
    <section className="card">
      <div className="card-header">
        <h2>Daily trend</h2>
        <label>
          Metric{" "}
          <select
            value={metric}
            onChange={(event) => setMetric(event.target.value as RecoveryMetric)}
          >
            {Object.entries(RECOVERY_CHARTS).map(([key, { name }]) => (
              <option key={key} value={key}>
                {name}
              </option>
            ))}
          </select>
        </label>
        <Tag category={metric === "fatigue" ? "subjective" : "measured"} />
      </div>
      <RecoveryLines records={records} metric={metric} {...chart} />
      <p className="hint">Gaps are days without a record. The records are in the table below.</p>
    </section>
  );
}

const recovery: RecordPageConfig<Recovery> = {
  kind: "recovery",
  title: "Recovery",
  itemName: "recovery record",
  groups: [
    {
      title: "Recovery",
      fields: [
        { name: "day", label: "Date", type: "date", required: true },
        {
          name: "sleep_minutes",
          label: "Sleep duration (h:min)",
          type: "clock",
          category: "measured",
        },
        rating("sleep_quality", "Sleep quality"),
        rating("fatigue", "Fatigue"),
        rating("muscle_soreness", "Muscle soreness"),
        rating("stress", "Stress"),
        {
          name: "hrv_ms",
          label: "HRV (ms)",
          type: "number",
          min: 0.1,
          max: 500,
          step: 0.1,
          category: "measured",
        },
        heartRate("resting_heart_rate_bpm", "Resting heart rate"),
        {
          name: "recovery_score_percent",
          label: "Recovery Score (%)",
          type: "number",
          min: 0,
          max: 100,
          step: 1,
          category: "measured",
        },
        SOURCE_FIELD,
        NOTES_FIELD,
      ],
    },
  ],
  defaults: () => ({ day: today(), source: "manual" }),
  describe: (record) => `recovery on ${showDay(record.day)} from ${showName(record.source)}`,
  columns: [
    { label: "Date", show: (record) => showDay(record.day) },
    { label: "Sleep", numeric: true, show: (record) => showDuration(record.sleep_minutes) },
    { label: "Quality", numeric: true, show: (record) => showNumber(record.sleep_quality) },
    { label: "Fatigue", numeric: true, show: (record) => showNumber(record.fatigue) },
    { label: "Soreness", numeric: true, show: (record) => showNumber(record.muscle_soreness) },
    { label: "Stress", numeric: true, show: (record) => showNumber(record.stress) },
    { label: "HRV", numeric: true, show: (record) => showNumber(record.hrv_ms, "ms") },
    {
      label: "Resting HR",
      numeric: true,
      show: (record) => showNumber(record.resting_heart_rate_bpm, "bpm"),
    },
    {
      label: "Score",
      numeric: true,
      show: (record) => showNumber(record.recovery_score_percent, "%"),
    },
  ],
  children: (records) => <RecoveryChart records={records} />,
};

export const RecoveryPage = () => <RecordPage config={recovery} />;

const nutrition: RecordPageConfig<Nutrition> = {
  kind: "nutrition",
  title: "Nutrition",
  itemName: "nutrition entry",
  groups: [
    {
      title: "Entry",
      fields: [
        { name: "logged_at", label: "Date and time", type: "datetime-local", required: true },
        {
          name: "entry_type",
          label: "Type",
          type: "select",
          required: true,
          options: ["meal", "snack", "drink", "supplement", "other"],
        },
        { name: "description", label: "Description", type: "text", required: true },
        {
          name: "water_ml",
          label: "Water (ml)",
          type: "number",
          min: 0,
          max: 10000,
          step: 1,
          category: "measured",
        },
        SOURCE_FIELD,
        NOTES_FIELD,
      ],
    },
  ],
  defaults: () => ({ logged_at: nowLocal(), entry_type: "meal", source: "manual" }),
  describe: (record) => `${record.description} on ${showDateTime(record.logged_at)}`,
  columns: [
    { label: "Date", show: (record) => showDateTime(record.logged_at) },
    { label: "Type", show: (record) => showName(record.entry_type) },
    { label: "Description", show: (record) => record.description },
    { label: "Water", numeric: true, show: (record) => showNumber(record.water_ml, "ml") },
  ],
};

export const NutritionPage = () => <RecordPage config={nutrition} />;
