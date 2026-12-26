import { useEffect, useState } from "react";
import { BrowserRouter, Link, NavLink, Route, Routes } from "react-router";
import { ErrorNote, Loaded } from "./components/common";
import { Dashboard } from "./pages/Dashboard";
import { MatchesPage, NutritionPage, RecoveryPage, TrainingPage } from "./pages/records";
import { Reports } from "./pages/Reports";
import { Settings } from "./pages/Settings";
import { SignIn } from "./pages/SignIn";
import { api, message, SIGNED_OUT, useApi } from "./services/api";
import type { AuthStatus } from "./types/api";

const PAGES = [
  { path: "/", label: "Dashboard", element: <Dashboard /> },
  { path: "/training", label: "Training", element: <TrainingPage /> },
  { path: "/matches", label: "Matches", element: <MatchesPage /> },
  { path: "/recovery", label: "Recovery", element: <RecoveryPage /> },
  { path: "/nutrition", label: "Nutrition", element: <NutritionPage /> },
  { path: "/reports", label: "Reports", element: <Reports /> },
  { path: "/settings", label: "Settings", element: <Settings /> },
];

function Layout({ onSignOut }: { onSignOut: () => void }) {
  const [error, setError] = useState("");

  async function signOut() {
    setError("");
    try {
      await api("/auth/logout", { method: "POST" });
      onSignOut();
    } catch (problem) {
      setError(message(problem));
    }
  }

  return (
    <>
      <a className="skip-link" href="#content">
        Skip to content
      </a>
      <nav aria-label="Main">
        <span className="brand">ValencIA Tennis</span>
        <div className="nav-links">
          {PAGES.map((page) => (
            <NavLink key={page.path} to={page.path} end>
              {page.label}
            </NavLink>
          ))}
        </div>
        <button type="button" onClick={signOut}>
          Sign out
        </button>
      </nav>
      <main id="content">
        {error && <ErrorNote text={error} />}
        <Routes>
          {PAGES.map((page) => (
            <Route key={page.path} path={page.path} element={page.element} />
          ))}
          <Route
            path="*"
            element={
              <p className="empty">
                This page does not exist. <Link to="/">Open the dashboard</Link>
              </p>
            }
          />
        </Routes>
      </main>
    </>
  );
}

export function App() {
  const status = useApi<AuthStatus>("/auth/status");
  const { reload } = status;

  useEffect(() => {
    window.addEventListener(SIGNED_OUT, reload);
    return () => window.removeEventListener(SIGNED_OUT, reload);
  });

  return (
    <BrowserRouter>
      <Loaded state={status}>
        {({ configured, authenticated }) =>
          authenticated ? (
            <Layout onSignOut={reload} />
          ) : (
            <SignIn key={String(configured)} configured={configured} onDone={reload} />
          )
        }
      </Loaded>
    </BrowserRouter>
  );
}
