import { type FormEvent, useRef, useState } from "react";
import {
  DataTable,
  ErrorNote,
  Loaded,
  type Period,
  PeriodPicker,
  periodQuery,
} from "../components/common";
import { type FieldGroup, RecordForm, toValues } from "../components/RecordForm";
import { api, message, SIGNED_OUT, useApi } from "../services/api";
import { showName } from "../services/format";
import type { ImportReport, Player, RecordKind } from "../types/api";

const KINDS: RecordKind[] = ["training", "matches", "recovery", "nutrition"];

const PROFILE: FieldGroup[] = [
  {
    title: "Profile",
    fields: [
      { name: "name", label: "Name or nickname", type: "text", required: true },
      { name: "date_of_birth", label: "Date of birth", type: "date" },
      { name: "dominant_hand", label: "Dominant hand", type: "select", options: ["right", "left"] },
      {
        name: "backhand",
        label: "Backhand",
        type: "select",
        options: ["one_handed", "two_handed"],
      },
      { name: "level", label: "Level or category", type: "text" },
      {
        name: "preferred_surface",
        label: "Preferred surface",
        type: "select",
        options: ["hard", "clay", "grass", "carpet", "other"],
      },
    ],
  },
];

function Profile() {
  const state = useApi<Player>("/player");
  const [saved, setSaved] = useState(false);
  return (
    <Loaded state={state}>
      {(player) => (
        <>
          <RecordForm
            title="Player profile"
            groups={PROFILE}
            initial={toValues(PROFILE, player)}
            onSubmit={async (json) => {
              setSaved(false);
              await api("/player", { method: "PUT", json });
              setSaved(true);
            }}
          />
          <p role="status" className={saved ? "note note-success" : "visually-hidden"}>
            {saved && "Profile saved."}
          </p>
        </>
      )}
    </Loaded>
  );
}

function Export() {
  const [period, setPeriod] = useState<Period>({ from: "", to: "" });
  return (
    <section className="card">
      <h2>Export</h2>
      <PeriodPicker period={period} onChange={setPeriod} allowAll />
      <div className="actions">
        {KINDS.map((kind) => (
          <a key={kind} className="button" href={`/api/export/${kind}${periodQuery(period)}`} download>
            {showName(kind)} CSV
          </a>
        ))}
        <a className="button" href="/api/export/all" download>
          Everything, JSON
        </a>
      </div>
    </section>
  );
}

function Import() {
  const [kind, setKind] = useState<RecordKind>("training");
  const [file, setFile] = useState<File | null>(null);
  const [report, setReport] = useState<ImportReport | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const input = useRef<HTMLInputElement>(null);

  function reset() {
    setReport(null);
    setError("");
  }

  async function send(chosen: File, save: boolean) {
    reset();
    setBusy(true);
    try {
      const path = `/import/${kind}${save ? "" : "/preview"}`;
      setReport(await api<ImportReport>(path, { method: "POST", csv: chosen }));
      if (save) {
        setFile(null);
        if (input.current) input.current.value = "";
      }
    } catch (problem) {
      setError(message(problem));
    } finally {
      setBusy(false);
    }
  }

  function preview(event: FormEvent) {
    event.preventDefault();
    if (file) void send(file, false);
  }

  return (
    <section className="card">
      <h2>Import from CSV</h2>
      <p className="hint">
        The column names must match an exported file: export one to use as a template. Nothing is
        saved before you check the preview.
      </p>
      <form onSubmit={preview} className="fields">
        <div className="field">
          <label htmlFor="import-kind">Record type</label>
          <select
            id="import-kind"
            value={kind}
            onChange={(event) => {
              setKind(event.target.value as RecordKind);
              reset();
            }}
          >
            {KINDS.map((option) => (
              <option key={option} value={option}>
                {showName(option)}
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label htmlFor="import-file">CSV file, up to 2 MB</label>
          <input
            id="import-file"
            ref={input}
            type="file"
            accept=".csv,text/csv"
            required
            onChange={(event) => {
              setFile(event.target.files?.[0] ?? null);
              reset();
            }}
          />
        </div>
        <div className="actions">
          <button type="submit" disabled={busy || !file}>
            Preview
          </button>
        </div>
      </form>
      {error && <ErrorNote text={error} />}
      {report && (
        <>
          <p role="status" className={report.saved ? "note note-success" : "note"}>
            {report.saved
              ? `Rows saved: ${report.accepted.length}. Rejected: ${report.rejected.length}.`
              : `Rows ready to save: ${report.accepted.length}. Rejected: ${report.rejected.length}.`}
          </p>
          {report.rejected.length > 0 && (
            <>
              <h3>Rejected rows</h3>
              <DataTable
                caption="Rejected rows"
                rows={report.rejected}
                rowKey={(row) => row.line}
                columns={[
                  { label: "Line", show: (row) => row.line },
                  { label: "Reason", show: (row) => row.reason },
                ]}
              />
            </>
          )}
          {!report.saved && report.accepted.length > 0 && (
            <>
              <h3>Rows to save</h3>
              <DataTable
                caption="Rows to save"
                rows={report.accepted}
                rowKey={(row) => row.line}
                columns={[
                  { label: "Line", show: (row) => row.line },
                  {
                    label: "Values",
                    show: (row) =>
                      Object.entries(row.values)
                        .map(([name, value]) => {
                          const text = typeof value === "object" ? JSON.stringify(value) : value;
                          return `${name.replaceAll("_", " ")}: ${text}`;
                        })
                        .join(", "),
                  },
                ]}
              />
              <div className="actions">
                <button
                  type="button"
                  className="primary"
                  disabled={busy || !file}
                  onClick={() => file && send(file, true)}
                >
                  Save accepted rows
                </button>
              </div>
            </>
          )}
        </>
      )}
    </section>
  );
}

function DeleteAccount() {
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError("");
    try {
      await api("/account/delete", { method: "POST", json: { password } });
      window.dispatchEvent(new Event(SIGNED_OUT));
    } catch (problem) {
      setError(message(problem));
    }
  }

  return (
    <details className="card">
      <summary>Delete all data</summary>
      <form onSubmit={submit}>
        <p>
          This permanently deletes the profile and every record. It cannot be undone. Backup files
          on the computer are not deleted.
        </p>
        <div className="field">
          <label htmlFor="delete-password">Password</label>
          <input
            id="delete-password"
            type="password"
            autoComplete="current-password"
            required
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
        </div>
        {error && <ErrorNote text={error} />}
        <div className="actions">
          <button type="submit" className="danger">
            Delete everything
          </button>
        </div>
      </form>
    </details>
  );
}

export function Settings() {
  return (
    <>
      <header className="page-header">
        <h1>Settings</h1>
      </header>
      <Profile />
      <Export />
      <Import />
      <DeleteAccount />
    </>
  );
}
