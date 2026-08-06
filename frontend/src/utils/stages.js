/**
 * Single source of truth for stage display metadata. Colors match
 * docs/diagrams/pipeline_board_mockup.svg exactly (amber/blue/violet/
 * green/slate) — the same mapping is used on the dashboard funnel too, so
 * changing a color here only needs to happen in one place.
 */
export const STAGES = [
  { key: "hackathon", label: "Hackathon", color: "#b45309", bg: "#fef3c7" },
  { key: "course_enrolled", label: "Course Enrolled", color: "#1d4ed8", bg: "#dbeafe" },
  { key: "internship", label: "Internship", color: "#6d28d9", bg: "#ede9fe" },
  { key: "placed", label: "Placed", color: "#15803d", bg: "#dcfce7" },
  { key: "dropped", label: "Dropped", color: "#475569", bg: "#e2e8f0" },
];

export function stageMeta(key) {
  return STAGES.find((s) => s.key === key) ?? { label: key, color: "#000", bg: "#eee" };
}
