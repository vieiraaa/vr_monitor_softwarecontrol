import clsx from "clsx";
import type { ServerStatus } from "@/lib/types";

const LABELS: Record<ServerStatus, string> = {
  online: "Online",
  offline: "Offline",
  warning: "Atenção",
  unknown: "Desconhecido",
};

const STYLES: Record<ServerStatus, string> = {
  online: "bg-success/15 text-success",
  offline: "bg-critical/15 text-critical",
  warning: "bg-warning/15 text-warning",
  unknown: "bg-text-tertiary/15 text-text-tertiary",
};

const DOT_COLOR: Record<ServerStatus, string> = {
  online: "bg-success",
  offline: "bg-critical",
  warning: "bg-warning",
  unknown: "bg-text-tertiary",
};

interface StatusBadgeProps {
  status: ServerStatus;
  size?: "sm" | "lg";
}

export function StatusBadge({ status, size = "sm" }: StatusBadgeProps) {
  const isLarge = size === "lg";
  return (
    <span
      className={clsx(
        "inline-flex items-center rounded-full font-medium",
        STYLES[status],
        isLarge ? "gap-2 px-3.5 py-1.5 text-sm" : "gap-1.5 px-2.5 py-1 text-xs"
      )}
    >
      <span className="relative flex" aria-hidden>
        <span
          className={clsx(
            "rounded-full",
            DOT_COLOR[status],
            isLarge ? "h-2.5 w-2.5" : "h-1.5 w-1.5"
          )}
        />
        {status === "online" && (
          <span
            className={clsx(
              "absolute inline-flex h-full w-full animate-ping rounded-full opacity-60",
              DOT_COLOR[status]
            )}
          />
        )}
      </span>
      {LABELS[status]}
    </span>
  );
}
