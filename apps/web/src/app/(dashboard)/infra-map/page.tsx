"use client";

import { GlassCard } from "@/components/glass/GlassCard";
import { useInfraMap } from "@/lib/queries";
import type { InfraMapNode, ServerStatus } from "@/lib/types";

const STATUS_COLOR: Record<ServerStatus, string> = {
  online: "#30D158",
  warning: "#FF9F0A",
  offline: "#FF453A",
  unknown: "var(--text-tertiary)",
};

function buildChildrenIndex(nodes: InfraMapNode[]) {
  const byParent = new Map<string | null, InfraMapNode[]>();
  for (const node of nodes) {
    const key = node.parent_id;
    if (!byParent.has(key)) byParent.set(key, []);
    byParent.get(key)!.push(node);
  }
  return byParent;
}

function NodeBranch({
  node,
  byParent,
  depth,
}: {
  node: InfraMapNode;
  byParent: Map<string | null, InfraMapNode[]>;
  depth: number;
}) {
  const children = byParent.get(node.id) ?? [];
  return (
    <div style={{ marginLeft: depth * 24 }} className="flex flex-col gap-2">
      <div className="flex items-center gap-2 text-sm text-text-primary">
        <span
          className="h-2 w-2 rounded-full"
          style={{ background: STATUS_COLOR[node.status] }}
          aria-hidden
        />
        {node.name}
        <span className="text-xs text-text-tertiary">({node.type})</span>
      </div>
      {children.map((child) => (
        <NodeBranch key={child.id} node={child} byParent={byParent} depth={depth + 1} />
      ))}
    </div>
  );
}

export default function InfraMapPage() {
  const { data: nodes } = useInfraMap();
  const byParent = buildChildrenIndex(nodes ?? []);
  const roots = byParent.get(null) ?? [];

  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-lg font-semibold text-text-primary">Mapa da infraestrutura</h1>
      <GlassCard className="flex flex-col gap-4">
        {roots.map((root) => (
          <NodeBranch key={root.id} node={root} byParent={byParent} depth={0} />
        ))}
        {roots.length === 0 && (
          <p className="text-sm text-text-tertiary">
            Nenhum nó cadastrado ainda — use <code>POST /api/v1/infra-map</code> para montar a
            topologia (Internet → Firewall → Switch → Servidores → VMs).
          </p>
        )}
      </GlassCard>
    </div>
  );
}
