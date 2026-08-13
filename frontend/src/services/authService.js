import api from "./api";

export async function getMe() {
  const response = await api.get("/auth/me");
  return response.data;
}

export const GOOGLE_LOGIN_URL = `${import.meta.env.VITE_API_URL ?? "http://localhost:8000"}/auth/google`;
export const GOOGLE_LOGOUT_URL = `${import.meta.env.VITE_API_URL ?? "http://localhost:8000"}/auth/logout`;
