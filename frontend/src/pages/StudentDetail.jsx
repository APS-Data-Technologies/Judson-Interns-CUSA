import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { getStudentHistory } from "../api/students";
import { stageMeta } from "../utils/stages";

export default function StudentDetail() {
  const { id } = useParams();
  const [events, setEvents] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    getStudentHistory(id)
      .then(setEvents)
      .catch(() => setError("Could not load this student's history."));
  }, [id]);

  return (
    <main style={{ fontFamily: "system-ui, sans-serif", padding: "1.5rem", maxWidth: "480px" }}>
      <Link to="/">&larr; Back to board</Link>
      <h1>Stage History</h1>

      {error && <p style={{ color: "#b91c1c" }}>{error}</p>}

      {events && events.length === 0 && <p>No history yet.</p>}

      {events &&
        events.map((event) => {
          const to = stageMeta(event.to_stage);
          return (
            <div
              key={event.id}
              style={{
                borderLeft: `3px solid ${to.color}`,
                paddingLeft: "0.75rem",
                marginBottom: "1rem",
              }}
            >
              <div style={{ fontWeight: 600 }}>
                {event.from_stage ? `${stageMeta(event.from_stage).label} → ` : "Created at "}
                {to.label}
              </div>
              <div style={{ fontSize: "0.85rem", color: "#64748b" }}>
                {event.performed_by_username} ·{" "}
                {new Date(event.performed_at).toLocaleString()}
              </div>
            </div>
          );
        })}
    </main>
  );
}
