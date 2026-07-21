"use client";

import { Bell, LogOut, Moon, Search, Shield, Sun } from "lucide-react";
import { useAuth } from "@/lib/auth-context";
import { useTheme } from "@/lib/theme-context";

export function Topbar() {
  const { user, logout } = useAuth();
  const { theme, toggle } = useTheme();

  return (
    <header className="glass-navbar flex items-center justify-between rounded-xl px-4 py-3">
      <div className="flex items-center gap-2 text-sm font-medium text-text-primary">
        <Shield className="mr-2 h-4 w-4 text-info" />
        VR Monitor
      </div>
      <div className="flex items-center gap-4 text-text-secondary">
        <Search size={16} aria-hidden />
        <Bell size={16} aria-hidden />
        <button
          onClick={toggle}
          aria-label="Alternar tema"
          className="ease-standard transition-transform duration-150 hover:scale-110"
        >
          {theme === "dark" ? <Sun size={16} /> : <Moon size={16} />}
        </button>
        {user && (
          <div className="flex items-center gap-2">
            <span className="flex h-7 w-7 items-center justify-center rounded-full bg-info/20 text-xs font-medium text-info">
              {user.name.slice(0, 2).toUpperCase()}
            </span>
            <button
              onClick={logout}
              aria-label="Sair"
              className="text-text-secondary transition-colors hover:text-critical"
            >
              <LogOut size={16} />
            </button>
          </div>
        )}
      </div>
    </header>
  );
}
