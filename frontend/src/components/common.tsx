import { type ReactNode, useEffect, useState } from "react";
import { isoDay, shiftDay } from "../services/format";

export type Category = "measured" | "subjective" | "calculated" | "interpretation";

/** Tells measured, subjective, calculated and interpreted values apart. */
export function Tag({ category }: { category: Category }) {
  return <span className={`tag tag-${category}`}>{category}</span>;
}

export function ErrorNote({ text, onRetry }: { text: string; onRetry?: () => void }) {
  return (
    <div className="note note-error" role="alert">
      <span>{text}</span>
      {onRetry && (
        <button type="button" onClick={onRetry}>
          Try again
        </button>
      )}
    </div>
  );
}

/** Loading and error states shared by every page that reads data. */
export function Loaded<T>({
  state,
  children,
}: {
  state: { data?: T; error?: string; loading: boolean; reload: () => void };
  children: (data: T) => ReactNode;
}) {
  if (state.error && !state.loading) {
    return <ErrorNote text={state.error} onRetry={state.reload} />;
  }
  if (state.data === undefined) return <p role="status">Loading…</p>;
  return (
    <div className={state.loading ? "stale" : undefined} aria-busy={state.loading}>
      {children(state.data)}
    </div>
  );
}

/** Deleting takes two clicks, so one accidental click never removes data. */
export function DeleteButton({ label, onDelete }: { label: string; onDelete: () => void }) {
  const [armed, setArmed] = useState(false);
  useEffect(() => {
    if (!armed) return;
    const timer = setTimeout(() => setArmed(false), 5000);
    return () => clearTimeout(timer);
  }, [armed]);
  return (
    <button
      type="button"
      className={armed ? "danger" : undefined}
      aria-label={armed ? `Confirm: delete ${label}` : `Delete ${label}`}
      onClick={() => (armed ? onDelete() : setArmed(true))}
    >
      {armed ? "Confirm delete" : "Delete"}
    </button>
  );
}

export interface Period {
  from: string;
  to: string;
}

const PRESETS = [7, 30, 90];

export function lastDays(days: number): Period {
  const today = isoDay(new Date());
  return { from: shiftDay(today, 1 - days), to: today };
}

export function periodQuery({ from, to }: Period): string {
  const query = new URLSearchParams();
  if (from) query.set("from", from);
  if (to) query.set("to", to);
  return query.size ? `?${query}` : "";
}

export function PeriodPicker({
  period,
  onChange,
  allowAll = false,
}: {
  period: Period;
  onChange: (period: Period) => void;
  allowAll?: boolean;
}) {
  const isPreset = (days: number) => {
    const preset = lastDays(days);
    return preset.from === period.from && preset.to === period.to;
  };
  // An empty date is only meaningful where "All" is offered.
  const change = (next: Period) => {
    if (!allowAll && (!next.from || !next.to)) return;
    if (next.from && next.to && next.from > next.to) return;
    onChange(next);
  };
  return (
    <div className="period" role="group" aria-label="Period">
      <div className="segmented">
        {PRESETS.map((days) => (
          <button
            key={days}
            type="button"
            aria-pressed={isPreset(days)}
            onClick={() => onChange(lastDays(days))}
          >
            {days} days
          </button>
        ))}
        {allowAll && (
          <button
            type="button"
            aria-pressed={!period.from && !period.to}
            onClick={() => onChange({ from: "", to: "" })}
          >
            All
          </button>
        )}
      </div>
      <label>
        From
        <input
          type="date"
          value={period.from}
          max={period.to || undefined}
          onChange={(event) => change({ ...period, from: event.target.value })}
        />
      </label>
      <label>
        To
        <input
          type="date"
          value={period.to}
          min={period.from || undefined}
          onChange={(event) => change({ ...period, to: event.target.value })}
        />
      </label>
    </div>
  );
}

export interface Column<T> {
  label: string;
  show: (row: T) => ReactNode;
  numeric?: boolean;
}

/** A table on wide screens and a list of cards on phones. */
export function DataTable<T>({
  caption,
  columns,
  rows,
  rowKey,
}: {
  caption: string;
  columns: Column<T>[];
  rows: T[];
  rowKey: (row: T) => string | number;
}) {
  return (
    <table>
      <caption className="visually-hidden">{caption}</caption>
      <thead>
        <tr>
          {columns.map((column) => (
            <th key={column.label} scope="col" className={column.numeric ? "numeric" : undefined}>
              {column.label}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((row) => (
          <tr key={rowKey(row)}>
            {columns.map((column) => (
              <td
                key={column.label}
                data-label={column.label}
                className={column.numeric ? "numeric" : undefined}
              >
                <span>{column.show(row)}</span>
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}
