// Contracts of the FastAPI backend. Keep in step with backend/app/schemas.

export type RecordKind = "training" | "matches" | "recovery" | "nutrition";
export type Source = "manual" | "garmin" | "whoop" | "csv";

export interface BaseRecord {
  id: number;
  source: Source;
  notes: string | null;
  created_at: string;
  updated_at: string;
}

export interface Training extends BaseRecord {
  started_at: string;
  training_type: string;
  duration_minutes: number;
  rpe: number;
  average_heart_rate_bpm: number | null;
  max_heart_rate_bpm: number | null;
  session_load: number;
}

export interface Match extends BaseRecord {
  played_on: string;
  opponent: string;
  tournament: string | null;
  round: string | null;
  surface: string | null;
  match_format: string;
  result: "win" | "loss" | "unknown";
  score: string | null;
  stats: Record<string, number | null> | null;
}

export interface Recovery extends BaseRecord {
  day: string;
  sleep_minutes: number | null;
  sleep_quality: number | null;
  fatigue: number | null;
  muscle_soreness: number | null;
  stress: number | null;
  hrv_ms: number | null;
  resting_heart_rate_bpm: number | null;
  recovery_score_percent: number | null;
}

export interface Nutrition extends BaseRecord {
  logged_at: string;
  entry_type: string;
  description: string;
  water_ml: number | null;
}

export interface AuthStatus {
  configured: boolean;
  authenticated: boolean;
}

export interface Player {
  id: number;
  name: string;
  date_of_birth: string | null;
  dominant_hand: string | null;
  backhand: string | null;
  level: string | null;
  preferred_surface: string | null;
  created_at: string;
}

export interface Average {
  value: number | null;
  records: number;
}

export interface Summary {
  training: {
    sessions: number;
    total_minutes: number;
    average_minutes: number | null;
    total_load: number;
    by_type: Record<string, { sessions: number; minutes: number }>;
  };
  matches: {
    matches: number;
    wins: number;
    losses: number;
    unknown: number;
    win_percentage: number | null;
    by_tournament: { tournament: string; matches: number; wins: number; losses: number }[];
  };
  recovery: Record<
    | "sleep_minutes"
    | "sleep_quality"
    | "fatigue"
    | "muscle_soreness"
    | "stress"
    | "hrv_ms"
    | "resting_heart_rate_bpm"
    | "recovery_score_percent",
    Average
  >;
}

export interface WeekPoint {
  week_start: string;
  sessions: number;
  minutes: number;
  load: number;
  matches: number;
  wins: number;
  losses: number;
}

export interface Analytics {
  start: string;
  end: string;
  previous_start: string;
  previous_end: string;
  current: Summary;
  previous: Summary;
  weeks: WeekPoint[];
}

export interface WeeklyReport {
  week_start: string;
  week_end: string;
  method: string;
  current: Summary;
  previous: Summary;
  observations: { text: string; based_on: string }[];
  not_enough_data: string[];
  questions_for_coach: string[];
}

export interface ImportReport {
  saved: boolean;
  accepted: { line: number; values: Record<string, unknown> }[];
  rejected: { line: number; reason: string }[];
}
