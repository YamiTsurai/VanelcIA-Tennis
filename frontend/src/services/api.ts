import { useEffect, useState } from "react";

export const SIGNED_OUT = "valencia:signed-out";

const NO_SERVER = "The server is not responding. Check that the backend is running.";

interface ValidationItem {
  loc: (string | number)[];
  msg: string;
}

function readError(body: unknown): string {
  const detail = (body as { detail?: string | ValidationItem[] } | null)?.detail;
  if (typeof detail === "string") return detail;
  if (!Array.isArray(detail)) return "Something went wrong. Please try again.";
  return detail
    .map(({ loc, msg }) => {
      const field = loc.slice(1).join(" ").replaceAll("_", " ");
      const text = msg.replace(/^Value error, /, "");
      return field ? `${field}: ${text}` : text;
    })
    .join("; ");
}

export async function api<T>(
  path: string,
  options: { method?: string; json?: unknown; csv?: Blob } = {},
): Promise<T> {
  const { method = "GET", json, csv } = options;
  let response: Response;
  try {
    response = await fetch(`/api${path}`, {
      method,
      headers: csv
        ? { "Content-Type": "text/csv" }
        : json === undefined
          ? {}
          : { "Content-Type": "application/json" },
      body: csv ?? (json === undefined ? undefined : JSON.stringify(json)),
    });
  } catch {
    throw new Error(NO_SERVER);
  }
  if (response.status === 204) return undefined as T;

  const body: unknown = await response.json().catch(() => null);
  if (response.ok) return body as T;
  if (response.status === 401) window.dispatchEvent(new Event(SIGNED_OUT));
  if (body === null) throw new Error(NO_SERVER);
  throw new Error(readError(body));
}

export function message(error: unknown): string {
  return error instanceof Error ? error.message : String(error);
}

/** Load data for a path. Earlier data stays visible while new data is loading. */
export function useApi<T>(path: string) {
  const [version, setVersion] = useState(0);
  const [state, setState] = useState<{ key: string; data?: T; error?: string }>({ key: "" });
  const key = `${version} ${path}`;

  useEffect(() => {
    let active = true;
    api<T>(path).then(
      (data) => active && setState({ key, data }),
      (error) => active && setState({ key, error: message(error) }),
    );
    return () => {
      active = false;
    };
  }, [key, path]);

  return { ...state, loading: state.key !== key, reload: () => setVersion((v) => v + 1) };
}
