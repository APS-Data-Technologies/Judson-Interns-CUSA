import { useEffect, useState } from "react";
import axiosClient from "../api/axiosClient";
import { useAuth } from "../hooks/useAuth";

/**
 * Placeholder route, protected by PrivateRoute as of Story 1.1. Still
 * proves the full-stack scaffold works (Story 0.1's job), and now also
 * shows the logged-in operator's role and a logout action.
 *
 * This page gets replaced by the real pipeline board in Story 3.2.
 */
export default function Home() {
  const [status, setStatus] = useState("checking...");
  const [error, setError] = useState(null);
  const { role, logout } = useAuth();

  useEffect(() => {
    axiosClient
      .get("/api/health/")
      .then((res) => setStatus(res.data.status))
      .catch(() => setError("Could not reach the backend API."));
  }, []);

  return (
    <main style={{ fontFamily: "system-ui, sans-serif", padding: "2rem" }}>
      <h1>CampusUSA Pipeline Tracker</h1>
      <p>
        Signed in as: <strong>{role}</strong>{" "}
        <button onClick={logout} style={{ marginLeft: "0.5rem" }}>
          Log out
        </button>
      </p>
      <p>
        Backend health check:{" "}
        {error ? (
          <strong style={{ color: "#b91c1c" }}>{error}</strong>
        ) : (
          <strong style={{ color: "#15803d" }}>{status}</strong>
        )}
      </p>
    </main>
  );
}
