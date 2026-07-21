"use client";

import { ReactNode, createContext, useContext, useEffect, useState } from "react";
import { api, clearTokens, getAccessToken, loadTokens, setTokens } from "./api";
import type { User } from "./types";

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadTokens();
    if (!getAccessToken()) {
      setLoading(false);
      return;
    }
    api<User>("/api/v1/auth/me")
      .then(setUser)
      .catch(() => setUser(null))
      .finally(() => setLoading(false));
  }, []);

  async function login(email: string, password: string) {
    const body = new URLSearchParams();
    body.set("username", email);
    body.set("password", password);
    const data = await api<{ access_token: string; refresh_token: string }>(
      "/api/v1/auth/login",
      { method: "POST", body }
    );
    setTokens(data.access_token, data.refresh_token);
    const me = await api<User>("/api/v1/auth/me");
    setUser(me);
  }

  function logout() {
    clearTokens();
    setUser(null);
    window.location.href = "/login";
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
