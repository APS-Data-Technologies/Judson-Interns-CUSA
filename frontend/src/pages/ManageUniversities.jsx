import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { createUniversity, getUniversities, updateUniversity } from "../api/universities";
import { useAuth } from "../hooks/useAuth";

/**
 * Admin-only — route-guarded in App.jsx (role !== 'admin' never reaches
 * this component, not just visually hidden). Lists all universities
 * (including inactive ones, unlike the dropdowns elsewhere) and lets an
 * admin add new ones or toggle is_active.
 */
export default function ManageUniversities() {
  const [universities, setUniversities] = useState([]);
  const [name, setName] = useState("");
  const [region, setRegion] = useState("");
  const [error, setError] = useState(null);
  const { role } = useAuth();

  function load() {
    getUniversities().then(setUniversities).catch(() => setError("Could not load universities."));
  }

  useEffect(load, []);

  async function handleAdd(event) {
    event.preventDefault();
    setError(null);
    try {
      await createUniversity({ name, region });
      setName("");
      setRegion("");
      load();
    } catch (err) {
      setError(err.response?.data?.name?.[0] || "Could not add university.");
    }
  }

  async function toggleActive(uni) {
    await updateUniversity(uni.id, { is_active: !uni.is_active });
    load();
  }

  if (role !== "admin") {
    // Defense in depth — App.jsx's route guard should already prevent
    // reaching this component at all for a non-admin.
    return <p>You don't have access to this page.</p>;
  }

  return (
    <main style={{ fontFamily: "system-ui, sans-serif", padding: "1.5rem", maxWidth: "480px" }}>
      <Link to="/">&larr; Back to board</Link>
      <h1>Manage Universities</h1>

      <form onSubmit={handleAdd} style={{ marginBottom: "1.5rem" }}>
        <input
          placeholder="University name"
          value={name}
          onChange={(e) => setName(e.target.value)}
          required
        />
        <input
          placeholder="Region (optional)"
          value={region}
          onChange={(e) => setRegion(e.target.value)}
          style={{ marginLeft: "0.5rem" }}
        />
        <button type="submit" style={{ marginLeft: "0.5rem" }}>
          Add
        </button>
      </form>

      {error && <p style={{ color: "#b91c1c" }}>{error}</p>}

      <table style={{ width: "100%", borderCollapse: "collapse" }}>
        <thead>
          <tr style={{ textAlign: "left", borderBottom: "1px solid #e2e8f0" }}>
            <th>Name</th>
            <th>Region</th>
            <th>Active</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {universities.map((uni) => (
            <tr key={uni.id} style={{ borderBottom: "1px solid #f1f5f9" }}>
              <td>{uni.name}</td>
              <td>{uni.region || "—"}</td>
              <td>{uni.is_active ? "Yes" : "No"}</td>
              <td>
                <button onClick={() => toggleActive(uni)}>
                  {uni.is_active ? "Deactivate" : "Activate"}
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  );
}
