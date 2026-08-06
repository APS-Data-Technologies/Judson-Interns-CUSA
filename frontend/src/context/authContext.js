import { createContext } from "react";

/**
 * The raw context object lives in its own file, separate from the
 * AuthProvider component (AuthContext.jsx) — a file that exports both a
 * component and a non-component breaks React Fast Refresh. useAuth.js and
 * AuthContext.jsx both import from here.
 */
export const AuthContext = createContext(null);
