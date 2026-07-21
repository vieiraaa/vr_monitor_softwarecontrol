"use client";

import { Activity, Cpu, Database, HardDrive, Server as ServerIcon } from "lucide-react";
import { GlassCard } from "@/components/glass/GlassCard";
import { MetricCard } from "@/components/metrics/MetricCard";
import { ServerCard } from "@/components/metrics/ServerCard";
import { useAlertHistory, useDashboardSummary, useInfraMap, useServers } from "@/lib/queries";

const STATUS_COLOR: Record<string, string> = {
  online: "#30D158",
  warning: "#FF9F0A",
  offline: "#FF453A",
  unknown: "var(--text-tertiary)",
};

export default function DashboardPage() {
  const { data: summary } = useDashboardSummary();
  const { data: servers } = useServers();
  const { data: openAlerts } = useAlertHistory("open");
  const { data: nodes } = useInfraMap();

  return (
    <div className="flex flex-col gap-4">
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-5">
        <MetricCard
          label="Disponibilidade"
          value={summary ? `${summary.availability_percent}%` : "—"}
          icon={Activity}
          accent="#30D158"
        />
        <MetricCard
          label="CPU média"
          value={summary?.cpu_avg_percent != null ? `${summary.cpu_avg_percent}%` : "—"}
          icon={Cpu}
          accent="#0A84FF"
        />
        <MetricCard
          label="RAM média"
          value={summary?.ram_avg_percent != null ? `${summary.ram_avg_percent}%` : "—"}
          icon={Database}
          accent="#0A84FF"
        />
        <MetricCard
          label="Disco médio"
          value={summary?.disk_avg_percent != null ? `${summary.disk_avg_percent}%` : "—"}
          icon={HardDrive}
          accent="#0A84FF"
        />
        <MetricCard
          label="Online"
          value={summary ? `${summary.servers_online}/${summary.total_servers}` : "—"}
          icon={ServerIcon}
          accent="#FF9F0A"
        />
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-[1.4fr_1fr]">
        <GlassCard>
          <p className="mb-3 text-sm font-medium text-text-primary">Mapa da infraestrutura</p>
          <div className="flex flex-wrap items-center gap-2">
            {(nodes ?? []).slice(0, 10).map((node) => (
              <span
                key={node.id}
                className="flex items-center gap-1.5 rounded-full border border-[var(--border-glass)] px-2 py-1 text-xs text-text-secondary"
              >
                <span
                  className="h-1.5 w-1.5 rounded-full"
                  style={{ background: STATUS_COLOR[node.status] }}
                  aria-hidden
                />
                {node.name}
              </span>
            ))}
            {(nodes ?? []).length === 0 && (
              <span className="text-xs text-text-tertiary">Nenhum nó cadastrado ainda.</span>
            )}
          </div>
        </GlassCard>

        <GlassCard>
          <p className="mb-3 text-sm font-medium text-text-primary">Alertas ativos</p>
          <div className="flex flex-col gap-2">
            {(openAlerts ?? []).slice(0, 5).map((alert) => (
              <div key={alert.id} className="flex items-center gap-2 text-xs text-text-secondary">
                <span className="h-1.5 w-1.5 rounded-full bg-critical" aria-hidden />
                Servidor {alert.server_id.slice(0, 8)}
                {alert.value_at_trigger != null && ` · valor ${alert.value_at_trigger}`}
              </div>
            ))}
            {(openAlerts ?? []).length === 0 && (
              <span className="text-xs text-text-tertiary">Nenhum alerta ativo.</span>
            )}
          </div>
        </GlassCard>
      </div>

      <div className="flex flex-col gap-3">
        <p className="text-sm font-medium text-text-primary">Servidores</p>
        <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
          {(servers ?? []).slice(0, 6).map((server) => (
            <ServerCard key={server.id} server={server} />
          ))}
          {(servers ?? []).length === 0 && (
            <p className="text-xs text-text-tertiary">Nenhum servidor cadastrado ainda.</p>
          )}
        </div>
      </div>
    </div>
  );
}
