import { type FormEvent, useState } from "react";
import { ErrorNote } from "../components/common";
import { api, message } from "../services/api";

/** Creates the account on first use, then asks for the password. */
export function SignIn({ configured, onDone }: { configured: boolean; onDone: () => void }) {
  const [name, setName] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      await api(configured ? "/auth/login" : "/auth/setup", {
        method: "POST",
        json: configured ? { password } : { name, password },
      });
      onDone();
    } catch (problem) {
      setError(message(problem));
      setBusy(false);
    }
  }

  return (
    <main className="sign-in">
      <form className="card" onSubmit={submit}>
        <h1>ValencIA Tennis</h1>
        <p>
          {configured
            ? "Enter your password to continue."
            : "Create your profile. It is stored only in this application's database."}
        </p>
        {!configured && (
          <div className="field">
            <label htmlFor="name">Name or nickname</label>
            <input
              id="name"
              required
              maxLength={100}
              value={name}
              onChange={(event) => setName(event.target.value)}
            />
          </div>
        )}
        <div className="field">
          <label htmlFor="password">
            {configured ? "Password" : "Password, at least 8 characters"}
          </label>
          <input
            id="password"
            type="password"
            required
            minLength={configured ? undefined : 8}
            autoComplete={configured ? "current-password" : "new-password"}
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
        </div>
        {error && <ErrorNote text={error} />}
        <button type="submit" className="primary" disabled={busy}>
          {configured ? "Sign in" : "Create profile"}
        </button>
      </form>
    </main>
  );
}
