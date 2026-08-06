import { Navigate } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";
import { PrivateRoute } from "./PrivateRoute";

/**
 * Route-level admin guard — a non-admin never reaches the wrapped
 * component at all, not just visually hidden (Story 1.2's AC). Composes
 * with PrivateRoute rather than duplicating its redirect-to-/login logic.
 */
export function AdminRoute({ children }) {
  const { role } = useAuth();

  return (
    <PrivateRoute>
      {role === "admin" ? children : <Navigate to="/" replace />}
    </PrivateRoute>
  );
}
