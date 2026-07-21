import { Cpu, Database, HardDrive } from "lucide-react";
import Link from "next/link";
import { GlassCard } from "@/components/glass/GlassCard";
import { StatusBadge } from "@/components/metrics/StatusBadge";
import type { Server } from "@/lib/types";

function MiniMetric({
  icon: Icon,
  value,
  label,
}: {
  icon: typeof Cpu;
  value: number | null;
  label: string;
}) {
  if (value == null) return null;
  return (
    <span
      className="flex items-center gap-1 text-xs text-text-secondary"
      title={`${label}: ${value}%`}
    >
      <Icon size={12} aria-hidden />
      {value}%
    </span>
  );
}

export function ServerCard({ server }: { server: Server }) {
  return (
    <Link href={`/servers/${server.id}`}>
      <GlassCard hover className="flex flex-wrap items-center justify-between gap-3">
        <div className="min-w-0">
          <p className="truncate text-sm font-medium text-text-primary">{server.name}</p>
          <p className="truncate text-xs text-text-tertiary">
            {server.os_version ?? server.os_type} · {server.ip_address}
          </p>
        </div>
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-3">
            <MiniMetric icon={Cpu} value={server.cpu_percent} label="CPU" />
            <MiniMetric icon={Database} value={server.ram_percent} label="RAM" />
            <MiniMetric icon={HardDrive} value={server.disk_percent} label="Disco" />
          </div>
          <StatusBadge status={server.status} />
        </div>
      </GlassCard>
    </Link>
  );
}
