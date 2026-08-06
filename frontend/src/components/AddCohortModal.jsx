import { useEffect, useState } from "react";
import { createCohort, getUniversities } from "../api/universities";

export function AddCohortModal({ onClose, onCreated }) {
  const [universities, setUniversities] = useState([]);
  const [name, setName] = useState("");
  const [universityId, setUniversityId] = useState("");
  const [error, setError] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    getUniversities()
      .then((all) => setUniversities(all.filter((u) => u.is_active)))
      .catch(() => setError("Could not load universities."));
  }, []);

  async function handleSubmit(event) {
    event.preventDefault();
    setError(null);
    if (!universityId) {
      setError("University is required.");
      return;
    }
    setSubmitting(true);
    try {
      await createCohort({ name, university: Number(universityId) });
      onCreated();
      onClose();
    } catch (err) {
      const data = err.response?.data;
      setError(data?.university?.[0] || data?.name?.[0] || "Could not create cohort.");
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
        <h2 style={{ marginTop: 0 }}>Add Hackathon Cohort</h2>
        <form onSubmit={handleSubmit}>
          <div style={{ marginBottom: "0.75rem" }}>
            <label htmlFor="cohort-name">Cohort name</label>
            <br />
            <input
              id="cohort-name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
              autoFocus
            />
          </div>
          <div style={{ marginBottom: "0.75rem" }}>
            <label htmlFor="cohort-university">University / MoU</label>
            <br />
            <select
              id="cohort-university"
              value={universityId}
              onChange={(e) => setUniversityId(e.target.value)}
              required
            >
              <option value="">Select an active university...</option>
              {universities.map((u) => (
                <option key={u.id} value={u.id}>
                  {u.name}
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
              {submitting ? "Adding..." : "Add Cohort"}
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
