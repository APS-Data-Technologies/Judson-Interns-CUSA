import { useEffect, useState } from "react";
import { getUniversities, getCohorts } from "../api/universities";

/**
 * Story 3.7 (Should/stretch). Cohort dropdown is scoped to the selected
 * university, per the sprint doc's task breakdown for this story.
 */
export function FilterBar({ filters, onChange }) {
  const [universities, setUniversities] = useState([]);
  const [cohorts, setCohorts] = useState([]);

  useEffect(() => {
    getUniversities().then(setUniversities);
    getCohorts().then(setCohorts);
  }, []);

  const cohortsForSelectedUniversity = filters.university
    ? cohorts.filter((c) => String(c.university) === String(filters.university))
    : cohorts;

  return (
    <div style={{ display: "flex", gap: "0.5rem", marginBottom: "1rem", alignItems: "center" }}>
      <select
        value={filters.university || ""}
        onChange={(e) => onChange({ ...filters, university: e.target.value, cohort: "" })}
      >
        <option value="">All Universities</option>
        {universities.map((u) => (
          <option key={u.id} value={u.id}>
            {u.name}
          </option>
        ))}
      </select>
      <select
        value={filters.cohort || ""}
        onChange={(e) => onChange({ ...filters, cohort: e.target.value })}
      >
        <option value="">All Cohorts</option>
        {cohortsForSelectedUniversity.map((c) => (
          <option key={c.id} value={c.id}>
            {c.name}
          </option>
        ))}
      </select>
      <input
        type="text"
        placeholder="Search by name or email..."
        value={filters.search || ""}
        onChange={(e) => onChange({ ...filters, search: e.target.value })}
      />
    </div>
  );
}
