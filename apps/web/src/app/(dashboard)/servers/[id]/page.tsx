"use client";

import type { LucideIcon } from "lucide-react";
import { Cpu, Database, HardDrive } from "lucide-react";
import { useParams } from "next/navigation";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { GlassCard } from "@/components/glass/GlassCard";
import { StatusBadge } from "@/components/metrics/StatusBadge";
import { useServer, useServerMetrics } from "@/lib/queries";
import type { ServerStatus } from "@/lib/types";

const STATUS_GLOW: Record<ServerStatus, string> = {
  online: "rgba(48,209,88,0.12)",
  warning: "rgba(255,159,10,0.12)",
  offline: "rgba(255,69,58,0.14)",
  unknown: "transparent",
};

interface MetricChartCardProps {
  title: string;
  icon: LucideIcon;
  color: string;
  dataKey: "cpu" | "ram" | "disk";
  chartData: { time: string; cpu: number | null; ram: number | null; disk: number | null }[];
  currentPercent: number | null;
  totalGb: number | null;
}

function MetricChartCard({
  title,
  icon: Icon,
  color,
  dataKey,
  chartData,
  currentPercent,
  totalGb,
}: MetricChartCardProps) {
  const usedGb =
    totalGb != null && currentPercent != null
      ? Math.round(totalGb * (currentPercent / 100) * 10) / 10
      : null;

  return (
    <GlassCard>
      <div className="mb-4 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Icon size={16} style={{ color }} aria-hidden />
          <p className="text-sm font-medium text-text-primary">{title}</p>
        </div>
        <span className="text-2xl font-semibold text-text-primary">
          {currentPercent != null ? `${currentPercent}%` : "—"}
        </span>
      </div>

      <p className="mb-3 text-xs text-text-tertiary">
        {totalGb != null && usedGb != null
          ? `Disponível ${totalGb} GB · Usando ${usedGb} GB`
          : "Aguardando dados de capacidade do collector"}
      </p>

      <div className="h-40 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--border-glass)" />
            <XAxis dataKey="time" stroke="var(--text-tertiary)" fontSize={10} />
            <YAxis stroke="var(--text-tertiary)" fontSize={10} unit="%" width={34} />
            <Tooltip
              contentStyle={{
                background: "var(--card-glass)",
                border: "1px solid var(--border-glass)",
                borderRadius: 12,
                backdropFilter: "blur(20px)",
              }}
            />
            <Line type="monotone" dataKey={dataKey} stroke={color} strokeWidth={2} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
      {chartData.length === 0 && (
        <p className="mt-2 text-xs text-text-tertiary">Sem dados no período ainda.</p>
      )}
    </GlassCard>
  );
}

export default function ServerDetailPage() {
  const params = useParams<{ id: string }>();
  const { data: server } = useServer(params.id);
  const { data: metrics } = useServerMetrics(params.id, 24);

  const chartData = (metrics ?? []).map((m) => ({
    time: new Date(m.ts).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" }),
    cpu: m.cpu_percent,
    ram: m.ram_percent,
    disk: m.disk_percent,
  }));

  if (!server) {
    return <p className="text-sm text-text-secondary">Carregando...</p>;
  }

  return (
    <div className="flex flex-col gap-4">
      <GlassCard
        className="flex flex-wrap items-center justify-between gap-4"
        style={{
          background: `linear-gradient(135deg, ${STATUS_GLOW[server.status]}, transparent 60%), var(--card-glass)`,
        }}
      >
        <div>
          <h1 className="text-lg font-semibold text-text-primary">{server.name}</h1>
          <p className="text-xs text-text-tertiary">
            {server.hostname} · {server.ip_address} · {server.os_version ?? server.os_type}
          </p>
        </div>
        <StatusBadge status={server.status} size="lg" />
      </GlassCard>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
        <MetricChartCard
          title="CPU"
          icon={Cpu}
          color="#0A84FF"
          dataKey="cpu"
          chartData={chartData}
          currentPercent={server.cpu_percent}
          totalGb={null}
        />
        <MetricChartCard
          title="RAM"
          icon={Database}
          color="#30D158"
          dataKey="ram"
          chartData={chartData}
          currentPercent={server.ram_percent}
          totalGb={server.ram_total_gb}
        />
        <MetricChartCard
          title="Disco"
          icon={HardDrive}
          color="#FF9F0A"
          dataKey="disk"
          chartData={chartData}
          currentPercent={server.disk_percent}
          totalGb={server.disk_total_gb}
        />
      </div>
    </div>
  );
}
