import { type ReactNode, useState } from "react";
import { api, message, useApi } from "../services/api";
import { showName } from "../services/format";
import type { BaseRecord, RecordKind } from "../types/api";
import {
  type Column,
  DataTable,
  DeleteButton,
  ErrorNote,
  lastDays,
  Loaded,
  PeriodPicker,
  periodQuery,
} from "./common";
import { type FieldGroup, RecordForm, toValues } from "./RecordForm";

export interface RecordPageConfig<T extends BaseRecord> {
  kind: RecordKind;
  title: string;
  /** Used in buttons and messages, for example "training session". */
  itemName: string;
  groups: FieldGroup[];
  defaults: () => Record<string, string>;
  columns: Column<T>[];
  describe: (record: T) => string;
  children?: (records: T[]) => ReactNode;
}

/** List, add, edit and delete one kind of record. */
export function RecordPage<T extends BaseRecord>({ config }: { config: RecordPageConfig<T> }) {
  const [period, setPeriod] = useState(() => lastDays(30));
  const [editing, setEditing] = useState<T | "new" | null>(null);
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  const state = useApi<T[]>(`/${config.kind}${periodQuery(period)}`);

  function open(target: T | "new") {
    setStatus("");
    setError("");
    setEditing(target);
    window.scrollTo({ top: 0 });
  }

  async function save(payload: Record<string, unknown>) {
    if (editing === "new") await api(`/${config.kind}`, { method: "POST", json: payload });
    else await api(`/${config.kind}/${editing?.id}`, { method: "PUT", json: payload });
    setEditing(null);
    setStatus("Saved.");
    state.reload();
  }

  async function remove(record: T) {
    setStatus("");
    setError("");
    try {
      await api(`/${config.kind}/${record.id}`, { method: "DELETE" });
      setStatus("Deleted.");
      if (editing !== "new" && editing?.id === record.id) setEditing(null);
      state.reload();
    } catch (problem) {
      setError(message(problem));
    }
  }

  const columns: Column<T>[] = [
    ...config.columns,
    { label: "Source", show: (record) => showName(record.source) },
    { label: "Notes", show: (record) => record.notes ?? "" },
    {
      label: "Actions",
      show: (record) => (
        <span className="row-actions">
          <button
            type="button"
            aria-label={`Edit ${config.describe(record)}`}
            onClick={() => open(record)}
          >
            Edit
          </button>
          <DeleteButton label={config.describe(record)} onDelete={() => remove(record)} />
        </span>
      ),
    },
  ];

  return (
    <>
      <header className="page-header">
        <h1>{config.title}</h1>
        {!editing && (
          <button type="button" className="primary" onClick={() => open("new")}>
            Add {config.itemName}
          </button>
        )}
      </header>
      {editing && (
        <RecordForm
          key={editing === "new" ? "new" : editing.id}
          title={editing === "new" ? `Add ${config.itemName}` : `Edit ${config.itemName}`}
          groups={config.groups}
          initial={editing === "new" ? config.defaults() : toValues(config.groups, editing)}
          onSubmit={save}
          onCancel={() => setEditing(null)}
        />
      )}
      <p role="status" className={status ? "note note-success" : "visually-hidden"}>
        {status}
      </p>
      {error && <ErrorNote text={error} />}
      <PeriodPicker period={period} onChange={setPeriod} allowAll />
      <Loaded state={state}>
        {(records) =>
          records.length === 0 ? (
            <p className="empty">
              No records in this period. Add a {config.itemName} or choose a longer period.
            </p>
          ) : (
            <>
              {config.children?.(records)}
              <div className="card">
                <DataTable
                  caption={config.title}
                  columns={columns}
                  rows={records}
                  rowKey={(record) => record.id}
                />
              </div>
            </>
          )
        }
      </Loaded>
    </>
  );
}
