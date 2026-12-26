import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { shiftDay, showDay, showName, showShortDay } from "../services/format";
import type { Recovery, Source, WeekPoint } from "../types/api";

const AXIS = {
  stroke: "var(--axis)",
  tick: { fill: "var(--text-secondary)", fontSize: 12 },
  tickLine: false,
};
const TOOLTIP = {
  contentStyle: {
    background: "var(--surface)",
    border: "1px solid var(--axis)",
    borderRadius: 8,
    color: "var(--text)",
  },
  itemStyle: { color: "var(--text)" },
  isAnimationActive: false,
};

// A source keeps its colour whichever sources are on screen.
const SOURCE_COLORS: Record<Source, string> = {
  manual: "var(--series-1)",
  garmin: "var(--series-2)",
  whoop: "var(--series-3)",
  csv: "var(--series-4)",
};

export function WeeklyBars({
  weeks,
  metric,
  name,
  format,
}: {
  weeks: WeekPoint[];
  metric: "minutes" | "load";
  name: string;
  format: (value: number) => string;
}) {
  return (
    <div className="chart" role="img" aria-label={`${name} per week. The data table follows.`}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={weeks} accessibilityLayer={false}>
          <CartesianGrid vertical={false} stroke="var(--grid)" />
          <XAxis dataKey="week_start" tickFormatter={showShortDay} minTickGap={16} {...AXIS} />
          <YAxis width={48} axisLine={false} allowDecimals={false} {...AXIS} />
          <Tooltip
            cursor={{ fill: "var(--grid)", opacity: 0.5 }}
            labelFormatter={(day) => `Week of ${showDay(String(day))}`}
            formatter={(value) => [format(Number(value)), name]}
            {...TOOLTIP}
          />
          <Bar
            dataKey={metric}
            fill="var(--series-1)"
            maxBarSize={24}
            radius={[4, 4, 0, 0]}
            isAnimationActive={false}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export type RecoveryMetric =
  | "sleep_minutes"
  | "hrv_ms"
  | "resting_heart_rate_bpm"
  | "fatigue"
  | "recovery_score_percent";

/** One line per source. Days without a record stay empty and are not filled in. */
export function RecoveryLines({
  records,
  metric,
  name,
  format,
}: {
  records: Recovery[];
  metric: RecoveryMetric;
  name: string;
  format: (value: number) => string;
}) {
  const known = records.filter((record) => record[metric] !== null);
  const days = known.map((record) => record.day).sort();
  const first = days[0];
  const last = days.at(-1);
  if (!first || !last) return <p className="empty">No values of this kind in the period.</p>;

  const byDay = new Map<string, Record<string, string | number | null>>();
  for (let day = first; day <= last; day = shiftDay(day, 1)) byDay.set(day, { day });
  for (const record of known) byDay.get(record.day)![record.source] = record[metric];
  const sources = (Object.keys(SOURCE_COLORS) as Source[]).filter((source) =>
    known.some((record) => record.source === source),
  );

  return (
    <div className="chart" role="img" aria-label={`${name} per day. The data table follows.`}>
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={[...byDay.values()]} accessibilityLayer={false}>
          <CartesianGrid vertical={false} stroke="var(--grid)" />
          <XAxis dataKey="day" tickFormatter={showShortDay} minTickGap={24} {...AXIS} />
          <YAxis
            width={56}
            axisLine={false}
            domain={["auto", "auto"]}
            tickFormatter={(value) => format(Number(value))}
            {...AXIS}
          />
          <Tooltip
            labelFormatter={(day) => showDay(String(day))}
            formatter={(value, source) => [format(Number(value)), showName(String(source))]}
            {...TOOLTIP}
          />
          {sources.length > 1 && (
            <Legend
              formatter={(source) => (
                <span style={{ color: "var(--text-secondary)" }}>{showName(String(source))}</span>
              )}
            />
          )}
          {sources.map((source) => (
            <Line
              key={source}
              dataKey={source}
              stroke={SOURCE_COLORS[source]}
              strokeWidth={2}
              dot={{ r: 4, fill: SOURCE_COLORS[source], stroke: "var(--surface)", strokeWidth: 2 }}
              activeDot={{ r: 6 }}
              isAnimationActive={false}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
