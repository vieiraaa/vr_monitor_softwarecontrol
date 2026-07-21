"use client";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://10.36.170.111:8000";

console.log("API_URL =", API_URL);



let accessToken: string | null =
  typeof window !== "undefined"
    ? localStorage.getItem("vr_access_token")
    : null;

let refreshToken: string | null =
  typeof window !== "undefined"
    ? localStorage.getItem("vr_refresh_token")
    : null;



export function setTokens(access: string, refresh: string) {
  accessToken = access;
  refreshToken = refresh;
  if (typeof window !== "undefined") {
    localStorage.setItem("vr_access_token", access);
    localStorage.setItem("vr_refresh_token", refresh);
  }
}

export function loadTokens() {
  if (typeof window === "undefined") return;
  accessToken = localStorage.getItem("vr_access_token");
  refreshToken = localStorage.getItem("vr_refresh_token");
}

export function clearTokens() {
  accessToken = null;
  refreshToken = null;
  if (typeof window !== "undefined") {
    localStorage.removeItem("vr_access_token");
    localStorage.removeItem("vr_refresh_token");
  }
}

export function getAccessToken() {
  return accessToken;
}

async function refreshAccessToken(): Promise<boolean> {
  if (!refreshToken) return false;
  const res = await fetch(`${API_URL}/api/v1/auth/refresh`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token: refreshToken }),
  });
  if (!res.ok) return false;
  const data = await res.json();
  setTokens(data.access_token, data.refresh_token);
  return true;
}

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

export async function api<T>(path: string, options: RequestInit = {}, retry = true): Promise<T> {
  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string> | undefined),
  };
  if (!(options.body instanceof URLSearchParams)) {
    headers["Content-Type"] = headers["Content-Type"] ?? "application/json";
  }
  if (typeof window !== "undefined" && !accessToken) {
  accessToken = localStorage.getItem("vr_access_token");
  refreshToken = localStorage.getItem("vr_refresh_token");
  }

  if (accessToken) {
    headers["Authorization"] = `Bearer ${accessToken}`;
  }

  const res = await fetch(`${API_URL}${path}`, { ...options, headers });

  if (res.status === 401 && retry) {
    const refreshed = await refreshAccessToken();
    if (refreshed) {
      return api<T>(path, options, false);
    }
    clearTokens();
    if (typeof window !== "undefined") window.location.href = "/login";
    throw new ApiError(401, "Session expired");
  }

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new ApiError(res.status, body.detail ?? res.statusText);
  }

  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

/** For endpoints returning binary content (e.g. PDF reports) — a plain <a href>
 * can't carry the Bearer token, so downloads go through fetch + blob instead. */
export async function apiDownload(path: string): Promise<Blob> {
  const headers: Record<string, string> = {};
  if (accessToken) headers["Authorization"] = `Bearer ${accessToken}`;
  const res = await fetch(`${API_URL}${path}`, { headers });
  if (!res.ok) throw new ApiError(res.status, res.statusText);
  return res.blob();
}

