import { useState } from "react";
import { login } from "./api/client";
import { InspectionPage } from "./pages/InspectionPage";
import { MonitoringPage } from "./pages/MonitoringPage";
import { ImprovementPage } from "./pages/ImprovementPage";

type Page = "inspection" | "monitoring" | "improvement";

export function App() {
  const [page, setPage] = useState<Page>("inspection");
  const [isSignedIn, setIsSignedIn] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function signIn(username: string, password: string) {
    setError(null);
    try {
      await login(username, password);
      setIsSignedIn(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sign-in failed");
    }
  }

  if (!isSignedIn) {
    return (
      <main>
        <form
          className="panel login-panel"
          onSubmit={(event) => {
            event.preventDefault();
            const form = new FormData(event.currentTarget);
            void signIn(String(form.get("username")), String(form.get("password")));
          }}
        >
          <h1>Smart Factory AI Monitoring</h1>
          <input name="username" placeholder="Username" defaultValue="admin" required />
          <input name="password" type="password" placeholder="Password" defaultValue="admin" required />
          <button type="submit">Sign in</button>
          {error && <p role="alert">{error}</p>}
        </form>
      </main>
    );
  }

  return (
    <>
      <nav>
        <button type="button" onClick={() => setPage("inspection")}>Inspection</button>
        <button type="button" onClick={() => setPage("monitoring")}>Monitoring</button>
        <button type="button" onClick={() => setPage("improvement")}>Improvement</button>
      </nav>
      {page === "inspection" && <InspectionPage />}
      {page === "monitoring" && <MonitoringPage />}
      {page === "improvement" && <ImprovementPage />}
    </>
  );
}
