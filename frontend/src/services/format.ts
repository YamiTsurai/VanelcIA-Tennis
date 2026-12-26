export const MISSING = "—";

/** Local calendar date as YYYY-MM-DD. */
export function isoDay(date: Date): string {
  const pad = (value: number) => String(value).padStart(2, "0");
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
}

export function shiftDay(day: string, days: number): string {
  const date = new Date(`${day}T00:00`);
  date.setDate(date.getDate() + days);
  return isoDay(date);
}

export function nowLocal(): string {
  const now = new Date();
  return `${isoDay(now)}T${now.toTimeString().slice(0, 5)}`;
}

export function showDay(day: string): string {
  return new Date(`${day.slice(0, 10)}T00:00`).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

export function showShortDay(day: string): string {
  return new Date(`${day}T00:00`).toLocaleDateString("en-GB", { day: "numeric", month: "short" });
}

export function showDateTime(value: string): string {
  return `${showDay(value)}, ${value.slice(11, 16)}`;
}

/** 450 becomes "7:30", the same form that the duration field accepts. */
export function toClock(minutes: number): string {
  return `${Math.floor(minutes / 60)}:${String(Math.round(minutes % 60)).padStart(2, "0")}`;
}

export function fromClock(value: string): number {
  const [hours = "0", minutes = "0"] = value.split(":");
  return Number(hours) * 60 + Number(minutes);
}

export function showDuration(minutes: number | null): string {
  if (minutes === null) return MISSING;
  const total = Math.round(minutes);
  const hours = Math.floor(total / 60);
  return [hours && `${hours} h`, (total % 60 || !hours) && `${total % 60} min`]
    .filter(Boolean)
    .join(" ");
}

export function showNumber(value: number | null, unit = ""): string {
  if (value === null) return MISSING;
  return `${value.toLocaleString("en-US")}${unit === "%" ? "%" : unit && ` ${unit}`}`;
}

/** "best_of_3" becomes "Best of 3". */
export function showName(value: string | null): string {
  if (!value) return MISSING;
  const special: Record<string, string> = { csv: "CSV", whoop: "WHOOP" };
  const text = value.replaceAll("_", " ");
  return special[value] ?? text.charAt(0).toUpperCase() + text.slice(1);
}
