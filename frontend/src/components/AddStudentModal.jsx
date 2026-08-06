import { useEffect, useState } from "react";
import { getCohorts } from "../api/universities";
import { createStudent } from "../api/students";

export function AddStudentModal({ onClose, onCreated }) {
  const [cohorts, setCohorts] = useState([]);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [cohortId, setCohortId] = useState("");
  const [error, setError] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    getCohorts().then(setCohorts).catch(() => setError("Could not load cohorts."));
  }, []);

  async function handleSubmit(event) {
    event.preventDefault();
    setError(null);
    if (!cohortId) {
      setError("Cohort is required.");
      return;
    }
    setSubmitting(true);
    try {
      await createStudent({ name, email, cohort: Number(cohortId) });
      onCreated();
      onClose();
    } catch (err) {
      const data = err.response?.data;
      setError(
        data?.email?.[0] || data?.cohort?.[0] || data?.name?.[0] || "Could not create student."
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div
      style={{
        position: "fixed",
        inset: 0,
        background: "rgba(0,0,0,0.4)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      <div style={{ background: "#fff", borderRadius: "8px", padding: "1.5rem", width: "320px" }}>
        <h2 style={{ marginTop: 0 }}>Add Student</h2>
        <form onSubmit={handleSubmit}>
          <div style={{ marginBottom: "0.75rem" }}>
            <label htmlFor="student-name">Name</label>
            <br />
            <input
              id="student-name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
              autoFocus
            />
          </div>
          <div style={{ marginBottom: "0.75rem" }}>
            <label htmlFor="student-email">Email</label>
            <br />
            <input
              id="student-email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>
          <div style={{ marginBottom: "0.75rem" }}>
            <label htmlFor="student-cohort">Cohort</label>
            <br />
            <select
              id="student-cohort"
              value={cohortId}
              onChange={(e) => setCohortId(e.target.value)}
              required
            >
              <option value="">Select a cohort...</option>
              {cohorts.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name} ({c.university_name})
                </option>
              ))}
            </select>
          </div>
          {error && (
            <p role="alert" style={{ color: "#b91c1c" }}>
              {error}
            </p>
          )}
          <div style={{ display: "flex", gap: "0.5rem", marginTop: "1rem" }}>
            <button type="submit" disabled={submitting}>
              {submitting ? "Adding..." : "Add Student"}
            </button>
            <button type="button" onClick={onClose} disabled={submitting}>
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
