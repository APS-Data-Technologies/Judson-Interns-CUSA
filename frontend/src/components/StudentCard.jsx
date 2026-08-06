import { useState } from "react";
import { Link } from "react-router-dom";
import { advanceStudent, dropStudent } from "../api/students";

/**
 * One card on the pipeline board. Advance is a single click (the next
 * stage is always unambiguous — see StageTransitionService); Drop requires
 * a confirm step since it's effectively final for Sprint 1 (Story 3.4).
 */
export function StudentCard({ student, onChanged }) {
  const [confirmingDrop, setConfirmingDrop] = useState(false);
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  const canAdvance = student.stage !== "placed" && student.stage !== "dropped";
  const canDrop = ["hackathon", "course_enrolled", "internship"].includes(student.stage);

  async function handleAdvance() {
    setBusy(true);
    setError(null);
    try {
      await advanceStudent(student.id);
      onChanged();
    } catch (err) {
      setError(err.response?.data?.detail?.[0] || "Could not advance this student.");
    } finally {
      setBusy(false);
    }
  }

  async function handleDrop() {
    setBusy(true);
    setError(null);
    try {
      await dropStudent(student.id);
      onChanged();
    } catch (err) {
      setError(err.response?.data?.detail?.[0] || "Could not drop this student.");
    } finally {
      setBusy(false);
      setConfirmingDrop(false);
    }
  }

  return (
    <div
      style={{
        border: "1px solid #e2e8f0",
        borderRadius: "8px",
        padding: "0.75rem",
        marginBottom: "0.5rem",
        background: "#fff",
      }}
    >
      <Link
        to={`/students/${student.id}`}
        style={{ fontWeight: 600, textDecoration: "none", color: "#0f172a" }}
      >
        {student.name}
      </Link>
      <div style={{ marginTop: "0.25rem" }}>
        <span
          style={{
            display: "inline-block",
            background: "#e0e7ff",
            color: "#4338ca",
            borderRadius: "999px",
            padding: "0.1rem 0.6rem",
            fontSize: "0.75rem",
          }}
        >
          {student.university}
        </span>
      </div>
      <div style={{ fontSize: "0.8rem", color: "#64748b", marginTop: "0.25rem" }}>
        {student.cohort_name}
        {student.days_in_stage !== null && ` · ${student.days_in_stage}d in stage`}
      </div>

      {error && (
        <p role="alert" style={{ color: "#b91c1c", fontSize: "0.8rem" }}>
          {error}
        </p>
      )}

      <div style={{ marginTop: "0.5rem", display: "flex", gap: "0.4rem" }}>
        {canAdvance && (
          <button onClick={handleAdvance} disabled={busy} style={{ fontSize: "0.75rem" }}>
            Advance
          </button>
        )}
        {canDrop && !confirmingDrop && (
          <button
            onClick={() => setConfirmingDrop(true)}
            disabled={busy}
            style={{ fontSize: "0.75rem" }}
          >
            Mark Dropped
          </button>
        )}
        {confirmingDrop && (
          <>
            <button
              onClick={handleDrop}
              disabled={busy}
              style={{ fontSize: "0.75rem", color: "#b91c1c" }}
            >
              Confirm Drop
            </button>
            <button
              onClick={() => setConfirmingDrop(false)}
              disabled={busy}
              style={{ fontSize: "0.75rem" }}
            >
              Cancel
            </button>
          </>
        )}
      </div>
    </div>
  );
}
