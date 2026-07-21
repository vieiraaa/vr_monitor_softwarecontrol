"use client";

import clsx from "clsx";
import { Bell, FileText, LayoutDashboard, Network, Server as ServerIcon, Users } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuth } from "@/lib/auth-context";

const ITEMS = [
  { href: "/", label: "Dashboard", icon: LayoutDashboard, adminOnly: false },
  { href: "/servers", label: "Servidores", icon: ServerIcon, adminOnly: false },
  { href: "/alerts", label: "Alertas", icon: Bell, adminOnly: false },
  { href: "/infra-map", label: "Mapa", icon: Network, adminOnly: false },
  { href: "/reports", label: "Relatórios", icon: FileText, adminOnly: false },
  { href: "/users", label: "Usuários", icon: Users, adminOnly: true },
];

export function Sidebar() {
  const pathname = usePathname();
  const { user } = useAuth();

  return (
    <aside className="glass-navbar hidden w-56 flex-col gap-1 rounded-xl p-3 md:flex">
      {ITEMS.filter((item) => !item.adminOnly || user?.role === "admin").map((item) => {
        const Icon = item.icon;
        const active = pathname === item.href;
        return (
          <Link
            key={item.href}
            href={item.href}
            className={clsx(
              "ease-standard flex items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors duration-150",
              active
                ? "bg-info/15 text-info"
                : "text-text-secondary hover:bg-[var(--border-glass)] hover:text-text-primary"
            )}
          >
            <Icon size={16} aria-hidden />
            {item.label}
          </Link>
        );
      })}
    </aside>
  );
}
