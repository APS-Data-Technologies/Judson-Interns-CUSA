/**
 * Single source of truth for the localStorage key auth data lives under.
 * AuthContext (React state) and axiosClient (the interceptor, which isn't
 * a React component and can't use context) both need this key — defining
 * it once here avoids the two ever drifting out of sync.
 */
export const AUTH_STORAGE_KEY = "campususa_auth";

export function getStoredToken() {
  const stored = localStorage.getItem(AUTH_STORAGE_KEY);
  if (!stored) return null;
  try {
    return JSON.parse(stored)?.token ?? null;
  } catch {
    return null;
  }
}
