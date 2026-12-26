import { type FormEvent, useId, useState } from "react";
import { message } from "../services/api";
import { fromClock, showName, toClock } from "../services/format";
import { type Category, ErrorNote, Tag } from "./common";

export interface Field {
  /** Name in the API. A dot reaches into a nested object, for example "stats.aces". */
  name: string;
  label: string;
  type: "date" | "datetime-local" | "number" | "text" | "textarea" | "select" | "clock";
  required?: boolean;
  options?: string[];
  min?: number;
  max?: number;
  step?: number;
  placeholder?: string;
  category?: Category;
}

export interface FieldGroup {
  title: string;
  optional?: boolean;
  fields: Field[];
}

type Values = Record<string, string>;
type Payload = Record<string, unknown>;

export const SOURCE_FIELD: Field = {
  name: "source",
  label: "Data source",
  type: "select",
  required: true,
  options: ["manual", "garmin", "whoop", "csv"],
};

export const NOTES_FIELD: Field = { name: "notes", label: "Notes", type: "textarea" };

export function toValues(groups: FieldGroup[], record: object): Values {
  const values: Values = {};
  for (const { name, type } of groups.flatMap((group) => group.fields)) {
    const value = name
      .split(".")
      .reduce<unknown>((part, key) => (part as Payload | null | undefined)?.[key], record);
    if (value === null || value === undefined) values[name] = "";
    else if (type === "clock") values[name] = toClock(Number(value));
    else if (type === "datetime-local") values[name] = String(value).slice(0, 16);
    else values[name] = String(value);
  }
  return values;
}

function toPayload(groups: FieldGroup[], values: Values): Payload {
  const payload: Payload = {};
  for (const { name, type } of groups.flatMap((group) => group.fields)) {
    const text = (values[name] ?? "").trim();
    const value = !text
      ? null
      : type === "number"
        ? Number(text)
        : type === "clock"
          ? fromClock(text)
          : text;
    const [key = name, child] = name.split(".");
    if (!child) payload[key] = value;
    else if (value !== null) payload[key] = { ...(payload[key] as Payload), [child]: value };
  }
  return payload;
}

function Input({
  field,
  value,
  onChange,
}: {
  field: Field;
  value: string;
  onChange: (value: string) => void;
}) {
  const id = useId();
  const common = {
    id,
    value,
    required: field.required,
    onChange: (event: { target: { value: string } }) => onChange(event.target.value),
  };
  return (
    <div className={field.type === "textarea" ? "field wide" : "field"}>
      <label htmlFor={id}>
        {field.label}
        {field.required && <span aria-hidden="true"> *</span>}
      </label>
      {field.type === "select" ? (
        <select {...common}>
          {!field.required && <option value="">Not set</option>}
          {field.options?.map((option) => (
            <option key={option} value={option}>
              {showName(option)}
            </option>
          ))}
        </select>
      ) : field.type === "textarea" ? (
        <textarea {...common} rows={3} maxLength={2000} />
      ) : field.type === "clock" ? (
        <input
          {...common}
          type="text"
          inputMode="numeric"
          pattern="([01]?\d|2[0-3]):[0-5]\d"
          title="Hours and minutes, for example 7:30"
          placeholder="7:30"
        />
      ) : (
        <input
          {...common}
          type={field.type}
          min={field.min}
          max={field.max}
          step={field.step}
          placeholder={field.placeholder}
        />
      )}
      {field.category && <Tag category={field.category} />}
    </div>
  );
}

export function RecordForm({
  title,
  groups,
  initial,
  submitLabel = "Save",
  onSubmit,
  onCancel,
}: {
  title: string;
  groups: FieldGroup[];
  initial: Values;
  submitLabel?: string;
  onSubmit: (payload: Payload) => Promise<void>;
  onCancel?: () => void;
}) {
  const [values, setValues] = useState(initial);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setSaving(true);
    setError("");
    try {
      await onSubmit(toPayload(groups, values));
    } catch (problem) {
      setError(message(problem));
    } finally {
      setSaving(false);
    }
  }

  return (
    <form className="card" onSubmit={submit} aria-label={title}>
      <h2>{title}</h2>
      {groups.map((group) => {
        const inputs = (
          <div className="fields">
            {group.fields.map((field) => (
              <Input
                key={field.name}
                field={field}
                value={values[field.name] ?? ""}
                onChange={(value) => setValues((all) => ({ ...all, [field.name]: value }))}
              />
            ))}
          </div>
        );
        if (!group.optional) return <div key={group.title}>{inputs}</div>;
        return (
          <details key={group.title} open={group.fields.some((field) => initial[field.name])}>
            <summary>{group.title}</summary>
            {inputs}
          </details>
        );
      })}
      {error && <ErrorNote text={error} />}
      <div className="actions">
        <button type="submit" className="primary" disabled={saving}>
          {saving ? "Saving…" : submitLabel}
        </button>
        {onCancel && (
          <button type="button" onClick={onCancel}>
            Cancel
          </button>
        )}
      </div>
    </form>
  );
}
