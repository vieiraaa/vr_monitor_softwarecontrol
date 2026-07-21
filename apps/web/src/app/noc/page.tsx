"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { useAuth } from "@/lib/auth-context";
import { useDashboardSummary, useServers } from "@/lib/queries";

const STATUS_COLOR: Record<string, string> = {
  online: "#30D158",
  warning: "#FF9F0A",
  offline: "#FF453A",
  unknown: "var(--text-tertiary)",
};

export default function NocPage() {
  const { user, loading } = useAuth();
  const router = useRouter();
  const { data: summary } = useDashboardSummary();
  const { data: servers } = useServers();

  useEffect(() => {
    if (!loading && !user) router.push("/login");
  }, [loading, user, router]);

  if (!summary) return null;

  const kpis = [
    { label: "Disponibilidade", value: `${summary.availability_percent}%` },
    { label: "CPU média", value: summary.cpu_avg_percent != null ? `${summary.cpu_avg_percent}%` : "—" },
    { label: "RAM média", value: summary.ram_avg_percent != null ? `${summary.ram_avg_percent}%` : "—" },
    { label: "Disco médio", value: summary.disk_avg_percent != null ? `${summary.disk_avg_percent}%` : "—" },
    { label: "Online", value: `${summary.servers_online}/${summary.total_servers}` },
  ];

  return (
    <div className="min-h-screen p-8">
      <div className="mb-8 grid grid-cols-5 gap-6">
        {kpis.map((kpi) => (
          <div key={kpi.label} className="glass-card p-8 text-center">
            <p className="mb-2 text-sm text-text-secondary">{kpi.label}</p>
            <p className="text-5xl font-semibold text-text-primary">{kpi.value}</p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-4 gap-4">
        {(servers ?? []).map((server) => (
          <div key={server.id} className="glass-card flex items-center justify-between p-4">
            <span className="text-sm text-text-primary">{server.name}</span>
            <span
              className="h-3 w-3 rounded-full"
              style={{ background: STATUS_COLOR[server.status] }}
              aria-hidden
            />
          </div>
        ))}
      </div>
    </div>
  );
}
