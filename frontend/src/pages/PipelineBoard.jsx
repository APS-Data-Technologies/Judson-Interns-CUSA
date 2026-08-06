import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getStudents } from "../api/students";
import { StudentCard } from "../components/StudentCard";
import { AddStudentModal } from "../components/AddStudentModal";
import { AddCohortModal } from "../components/AddCohortModal";
import { FilterBar } from "../components/FilterBar";
import { STAGES } from "../utils/stages";
import { useAuth } from "../hooks/useAuth";

export default function PipelineBoard() {
  const [students, setStudents] = useState([]);
  const [filters, setFilters] = useState({});
  const [showAddModal, setShowAddModal] = useState(false);
  const [showCohortModal, setShowCohortModal] = useState(false);
  const [error, setError] = useState(null);
  const { role, logout } = useAuth();

  const loadStudents = useCallback(() => {
    getStudents(filters)
      .then(setStudents)
      .catch(() => setError("Could not load students."));
  }, [filters]);

  useEffect(() => {
    loadStudents();
  }, [loadStudents]);

  return (
    <main style={{ fontFamily: "system-ui, sans-serif", padding: "1.5rem" }}>
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          marginBottom: "1rem",
        }}
      >
        <h1 style={{ margin: 0 }}>CampusUSA Pipeline Tracker</h1>
        <div>
          <span>
            Signed in as: <strong>{role}</strong>
          </span>
          {role === "admin" && (
            <Link to="/admin/universities" style={{ marginLeft: "0.75rem" }}>
              Manage Universities
            </Link>
          )}
          <button onClick={logout} style={{ marginLeft: "0.5rem" }}>
            Log out
          </button>
        </div>
      </div>

      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <FilterBar filters={filters} onChange={setFilters} />
        <div style={{ display: "flex", gap: "0.5rem" }}>
          <button onClick={() => setShowCohortModal(true)}>+ New Cohort</button>
          <button onClick={() => setShowAddModal(true)}>+ New Student</button>
        </div>
      </div>

      {error && <p style={{ color: "#b91c1c" }}>{error}</p>}

      <div style={{ display: "flex", gap: "1rem", marginTop: "1rem" }}>
        {STAGES.map((stage) => {
          const studentsInStage = students.filter((s) => s.stage === stage.key);
          return (
            <div
              key={stage.key}
              style={{
                flex: 1,
                minWidth: "180px",
                background: stage.bg,
                borderRadius: "8px",
                padding: "0.75rem",
              }}
            >
              <h3 style={{ margin: "0 0 0.5rem 0", color: stage.color, fontSize: "0.95rem" }}>
                {stage.label} ({studentsInStage.length})
              </h3>
              {studentsInStage.map((student) => (
                <StudentCard key={student.id} student={student} onChanged={loadStudents} />
              ))}
            </div>
          );
        })}
      </div>

      {showAddModal && (
        <AddStudentModal onClose={() => setShowAddModal(false)} onCreated={loadStudents} />
      )}
      {showCohortModal && (
        <AddCohortModal onClose={() => setShowCohortModal(false)} onCreated={loadStudents} />
      )}
    </main>
  );
}
