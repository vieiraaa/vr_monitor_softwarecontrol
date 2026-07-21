import type { LucideIcon } from "lucide-react";
import { GlassCard } from "@/components/glass/GlassCard";

interface MetricCardProps {
  label: string;
  value: string;
  icon?: LucideIcon;
  accent?: string;
}

export function MetricCard({ label, value, icon: Icon, accent }: MetricCardProps) {
  return (
    <GlassCard className="flex min-h-[108px] flex-col justify-between gap-3">
      <div className="flex items-center gap-2">
        {Icon && (
          <Icon size={15} style={{ color: accent ?? "var(--text-secondary)" }} aria-hidden />
        )}
        <span className="text-xs leading-tight text-text-secondary">{label}</span>
      </div>
      <span className="text-3xl font-semibold leading-none text-text-primary">{value}</span>
    </GlassCard>
  );
}
