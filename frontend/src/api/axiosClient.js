/**
 * Single shared Axios instance for the whole app.
 *
 * Every API call goes through this file — no component or page should ever
 * call `axios` directly. That keeps the base URL and (from Story 1.1
 * onward) the auth-token interceptor in exactly one place.
 *
 * VITE_API_BASE_URL is a build-time env var so the same built bundle can be
 * pointed at local, staging, or production without a code change — see
 * Story 0.3 (Railway deploy) and Story 0.1 subtask 0.1-T6.
 */
import axios from "axios";
import { getStoredToken } from "./authStorage";

const axiosClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:8000",
  headers: {
    "Content-Type": "application/json",
  },
});

// Story 1.1: attach the auth token to every outgoing request, when one
// exists. Reads directly from localStorage (via authStorage.js) rather
// than from React context, since this module is a plain singleton, not a
// component — it has no access to context.
axiosClient.interceptors.request.use((config) => {
  const token = getStoredToken();
  if (token) {
    config.headers.Authorization = `Token ${token}`;
  }
  return config;
});

export default axiosClient;
