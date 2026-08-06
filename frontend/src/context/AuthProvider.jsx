import { useEffect, useState } from "react";
import axiosClient from "../api/axiosClient";
import { AUTH_STORAGE_KEY } from "../api/authStorage";
import { AuthContext } from "./authContext";

/**
 * Holds { token, role } in React state, mirrored to localStorage so a page
 * refresh doesn't log the operator out (Story 1.1's AC). Reads from
 * localStorage exactly once on mount; every login/logout after that goes
 * through this component's own state + writes back to localStorage.
 */
export function AuthProvider({ children }) {
  const [auth, setAuth] = useState(() => {
    const stored = localStorage.getItem(AUTH_STORAGE_KEY);
    return stored ? JSON.parse(stored) : null;
  });

  useEffect(() => {
    if (auth) {
      localStorage.setItem(AUTH_STORAGE_KEY, JSON.stringify(auth));
    } else {
      localStorage.removeItem(AUTH_STORAGE_KEY);
    }
  }, [auth]);

  async function login(username, password) {
    const response = await axiosClient.post("/api/auth/login/", {
      username,
      password,
    });
    setAuth({ token: response.data.token, role: response.data.role });
  }

  function logout() {
    setAuth(null);
  }

  return (
    <AuthContext.Provider
      value={{
        token: auth?.token ?? null,
        role: auth?.role ?? null,
        isAuthenticated: Boolean(auth?.token),
        login,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}
