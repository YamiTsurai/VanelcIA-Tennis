import { type ReactNode, useState } from "react";
import { Link } from "react-router";
import { WeeklyBars } from "../components/charts";
import {
  type Category,
  DataTable,
  lastDays,
  Loaded,
  PeriodPicker,
  periodQuery,
  Tag,
} from "../components/common";
import { useApi } from "../services/api";
import { showDay, showDuration, showName, showNumber } from "../services/format";
import type { Analytics, Average } from "../types/api";

export function Tile({
  label,
  value,
  previous,
  category,
  records,
}: {
  label: string;
  value: string;
  previous: string;
  category: Category;
  records?: number;
}) {
  return (
    <div className="card tile">
      <span className="tile-label">{label}</span>
      <strong>{value}</strong>
      <span className="hint">Previous: {previous}</span>
      <span className="hint">
        <Tag category={category} />
        {records !== undefined && ` ${records} records`}
      </span>
    </div>
  );
}

export function SummaryTiles({ data }: { data: Pick<Analytics, "current" | "previous"> }) {
  const { current: now, previous: before } = data;
  const averageTile = (
    label: string,
    key: keyof typeof now.recovery,
    show: (average: Average) => string,
  ): ReactNode => (
    <Tile
      label={label}
      value={show(now.recovery[key])}
      previous={show(before.recovery[key])}
      records={now.recovery[key].records}
      category="calculated"
    />
  );
  return (
    <div className="tiles">
      <Tile
        label="Training sessions"
        value={showNumber(now.training.sessions)}
        previous={showNumber(before.training.sessions)}
        category="calculated"
      />
      <Tile
        label="Training time"
        value={showDuration(now.training.total_minutes)}
        previous={showDuration(before.training.total_minutes)}
        category="calculated"
      />
      <Tile
        label="Average session"
        value={showDuration(now.training.average_minutes)}
        previous={showDuration(before.training.average_minutes)}
        category="calculated"
      />
      <Tile
        label="Training load"
        value={showNumber(now.training.total_load)}
        previous={showNumber(before.training.total_load)}
        category="calculated"
      />
      <Tile
        label="Matches won and lost"
        value={`${now.matches.wins} – ${now.matches.losses}`}
        previous={`${before.matches.wins} – ${before.matches.losses}`}
        category="calculated"
      />
      <Tile
        label="Win percentage"
        value={showNumber(now.matches.win_percentage, "%")}
        previous={showNumber(before.matches.win_percentage, "%")}
        category="calculated"
      />
      {averageTile("Average sleep", "sleep_minutes", (a) => showDuration(a.value))}
      {averageTile("Average HRV", "hrv_ms", (a) => showNumber(a.value, "ms"))}
      {averageTile("Average resting heart rate", "resting_heart_rate_bpm", (a) =>
        showNumber(a.value, "bpm"),
      )}
      {averageTile("Average fatigue, 1–10", "fatigue", (a) => showNumber(a.value))}
    </div>
  );
}

export function Dashboard() {
  const [period, setPeriod] = useState(() => lastDays(30));
  const state = useApi<Analytics>(`/analytics${periodQuery(period)}`);
  return (
    <>
      <header className="page-header">
        <h1>Dashboard</h1>
      </header>
      <PeriodPicker period={period} onChange={setPeriod} />
      <Loaded state={state}>
        {(data) => {
          const { training, matches } = data.current;
          const types = Object.entries(training.by_type);
          return (
            <>
              <p className="hint">
                Compared with {showDay(data.previous_start)} – {showDay(data.previous_end)}, the
                period of equal length just before.
              </p>
              <SummaryTiles data={data} />
              {training.sessions + matches.matches === 0 ? (
                <p className="empty">
                  No training or matches in this period. Start with <Link to="/training">training</Link>{" "}
                  or <Link to="/matches">matches</Link>.
                </p>
              ) : (
                <>
                  <div className="columns">
                    <section className="card">
                      <h2>Training time per week, min</h2>
                      <WeeklyBars
                        weeks={data.weeks}
                        metric="minutes"
                        name="Training time"
                        format={showDuration}
                      />
                    </section>
                    <section className="card">
                      <h2>Training load per week, points</h2>
                      <WeeklyBars
                        weeks={data.weeks}
                        metric="load"
                        name="Training load"
                        format={showNumber}
                      />
                    </section>
                  </div>
                  <details className="card">
                    <summary>Weekly data table</summary>
                    <DataTable
                      caption="Weekly totals"
                      rows={data.weeks}
                      rowKey={(week) => week.week_start}
                      columns={[
                        { label: "Week of", show: (week) => showDay(week.week_start) },
                        { label: "Sessions", numeric: true, show: (week) => week.sessions },
                        {
                          label: "Time",
                          numeric: true,
                          show: (week) => showDuration(week.minutes),
                        },
                        { label: "Load", numeric: true, show: (week) => showNumber(week.load) },
                        { label: "Matches", numeric: true, show: (week) => week.matches },
                        {
                          label: "Won – lost",
                          numeric: true,
                          show: (week) => `${week.wins} – ${week.losses}`,
                        },
                      ]}
                    />
                    <p className="hint">
                      Only days inside the chosen period are counted. Source records:{" "}
                      <Link to="/training">training</Link>, <Link to="/matches">matches</Link>.
                    </p>
                  </details>
                  <div className="columns">
                    {types.length > 0 && (
                      <section className="card">
                        <h2>Training by type</h2>
                        <DataTable
                          caption="Training by type"
                          rows={types}
                          rowKey={([type]) => type}
                          columns={[
                            { label: "Type", show: ([type]) => showName(type) },
                            { label: "Sessions", numeric: true, show: ([, total]) => total.sessions },
                            {
                              label: "Time",
                              numeric: true,
                              show: ([, total]) => showDuration(total.minutes),
                            },
                          ]}
                        />
                      </section>
                    )}
                    {matches.by_tournament.length > 0 && (
                      <section className="card">
                        <h2>Results by tournament</h2>
                        <DataTable
                          caption="Results by tournament"
                          rows={matches.by_tournament}
                          rowKey={(row) => row.tournament}
                          columns={[
                            { label: "Tournament", show: (row) => row.tournament },
                            { label: "Matches", numeric: true, show: (row) => row.matches },
                            {
                              label: "Won – lost",
                              numeric: true,
                              show: (row) => `${row.wins} – ${row.losses}`,
                            },
                          ]}
                        />
                      </section>
                    )}
                  </div>
                </>
              )}
            </>
          );
        }}
      </Loaded>
    </>
  );
}
