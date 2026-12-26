import { useState } from "react";
import { Loaded, Tag } from "../components/common";
import { useApi } from "../services/api";
import { isoDay, shiftDay, showDay } from "../services/format";
import type { WeeklyReport } from "../types/api";
import { SummaryTiles } from "./Dashboard";

export function Reports() {
  const [day, setDay] = useState(() => isoDay(new Date()));
  const state = useApi<WeeklyReport>(`/reports/weekly?day=${day}`);
  return (
    <>
      <header className="page-header">
        <h1>Weekly report</h1>
        <div className="actions">
          <button type="button" onClick={() => setDay(shiftDay(day, -7))}>
            Previous week
          </button>
          <button type="button" onClick={() => setDay(shiftDay(day, 7))}>
            Next week
          </button>
          <button type="button" onClick={() => window.print()}>
            Print
          </button>
        </div>
      </header>
      <Loaded state={state}>
        {(report) => (
          <>
            <h2>
              {showDay(report.week_start)} – {showDay(report.week_end)}
            </h2>
            {report.week_end >= isoDay(new Date()) && (
              <p className="note">
                This week is not over yet, so its totals are compared with a full week.
              </p>
            )}
            <SummaryTiles data={report} />
            <section className="card">
              <div className="card-header">
                <h2>Compared with the week before</h2>
                <Tag category="interpretation" />
              </div>
              <p className="hint">How this text is made: {report.method}.</p>
              {report.observations.length === 0 ? (
                <p>There is nothing to compare yet.</p>
              ) : (
                <ul>
                  {report.observations.map((item) => (
                    <li key={item.text}>
                      {item.text} <span className="hint">Based on {item.based_on}.</span>
                    </li>
                  ))}
                </ul>
              )}
            </section>
            {report.not_enough_data.length > 0 && (
              <section className="card">
                <h2>Not enough data</h2>
                <ul>
                  {report.not_enough_data.map((text) => (
                    <li key={text}>{text}</li>
                  ))}
                </ul>
              </section>
            )}
            {report.questions_for_coach.length > 0 && (
              <section className="card">
                <h2>Questions to discuss with your coach</h2>
                <ul>
                  {report.questions_for_coach.map((text) => (
                    <li key={text}>{text}</li>
                  ))}
                </ul>
              </section>
            )}
            <p className="hint">
              This report describes recorded data. It is not medical advice and does not decide
              whether you are ready to compete.
            </p>
          </>
        )}
      </Loaded>
    </>
  );
}
