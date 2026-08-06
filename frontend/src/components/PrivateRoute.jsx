import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";

/**
 * Wraps a route that requires login. Redirects to /login when there's no
 * valid token, carrying the originally requested location in route state
 * so Login can send the operator back where they were headed (Story 1.1's
 * AC) instead of always dropping them at "/".
 */
export function PrivateRoute({ children }) {
  const { isAuthenticated } = useAuth();
  const location = useLocation();

  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return children;
}
