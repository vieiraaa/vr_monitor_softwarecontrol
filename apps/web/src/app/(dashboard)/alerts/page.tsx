"use client";

import { FormEvent, useState } from "react";
import { GlassCard } from "@/components/glass/GlassCard";
import { Button } from "@/components/ui/Button";
import { Input, Select } from "@/components/ui/Input";
import { useAuth } from "@/lib/auth-context";
import {
  useAlertHistory,
  useAlertRules,
  useCreateAlertRule,
  useDeleteAlertRule,
  useResolveAlert,
} from "@/lib/queries";

const OPERATOR_LABEL: Record<string, string> = { gt: ">", lt: "<", eq: "=" };

export default function AlertsPage() {
  const [tab, setTab] = useState<"rules" | "history">("rules");
  const { data: rules } = useAlertRules();
  const { data: history } = useAlertHistory();
  const createRule = useCreateAlertRule();
  const deleteRule = useDeleteAlertRule();
  const resolveAlert = useResolveAlert();
  const { user } = useAuth();
  const canWrite = user?.role === "admin" || user?.role === "infra";

  const [form, setForm] = useState({
    metric_type: "cpu",
    operator: "gt",
    threshold: 90,
    severity: "warning",
    notify_emails: "",
  });

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    await createRule.mutateAsync({
      metric_type: form.metric_type,
      operator: form.operator,
      threshold: form.metric_type === "status" ? null : Number(form.threshold),
      severity: form.severity,
      notify_emails: form.notify_emails
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean),
    });
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex gap-2">
        <Button variant={tab === "rules" ? "primary" : "ghost"} onClick={() => setTab("rules")}>
          Regras
        </Button>
        <Button variant={tab === "history" ? "primary" : "ghost"} onClick={() => setTab("history")}>
          Histórico
        </Button>
      </div>

      {tab === "rules" && (
        <div className="flex flex-col gap-4">
          {canWrite && (
            <GlassCard>
              <form onSubmit={handleSubmit} className="grid grid-cols-1 gap-3 md:grid-cols-5">
                <Select
                  value={form.metric_type}
                  onChange={(e) => setForm({ ...form, metric_type: e.target.value })}
                >
                  <option value="cpu">CPU</option>
                  <option value="ram">RAM</option>
                  <option value="disk">Disco</option>
                  <option value="status">Offline</option>
                </Select>
                <Select
                  value={form.operator}
                  onChange={(e) => setForm({ ...form, operator: e.target.value })}
                  disabled={form.metric_type === "status"}
                >
                  <option value="gt">maior que</option>
                  <option value="lt">menor que</option>
                </Select>
                <Input
                  type="number"
                  placeholder="Limite (%)"
                  value={form.threshold}
                  disabled={form.metric_type === "status"}
                  onChange={(e) => setForm({ ...form, threshold: Number(e.target.value) })}
                />
                <Select
                  value={form.severity}
                  onChange={(e) => setForm({ ...form, severity: e.target.value })}
                >
                  <option value="warning">Aviso</option>
                  <option value="critical">Crítico</option>
                </Select>
                <Input
                  placeholder="emails (separados por vírgula)"
                  value={form.notify_emails}
                  onChange={(e) => setForm({ ...form, notify_emails: e.target.value })}
                />
                <Button type="submit" disabled={createRule.isPending} className="md:col-span-5">
                  {createRule.isPending ? "Salvando..." : "Criar regra"}
                </Button>
              </form>
            </GlassCard>
          )}

          <div className="flex flex-col gap-2">
            {(rules ?? []).map((rule) => (
              <GlassCard key={rule.id} className="flex items-center justify-between">
                <span className="text-sm text-text-primary">
                  {rule.metric_type === "status"
                    ? "Servidor offline"
                    : `${rule.metric_type} ${OPERATOR_LABEL[rule.operator]} ${rule.threshold}%`}{" "}
                  <span className="text-text-tertiary">· {rule.severity}</span>
                </span>
                {canWrite && (
                  <Button variant="danger" onClick={() => deleteRule.mutate(rule.id)}>
                    Remover
                  </Button>
                )}
              </GlassCard>
            ))}
            {(rules ?? []).length === 0 && (
              <p className="text-sm text-text-tertiary">Nenhuma regra cadastrada.</p>
            )}
          </div>
        </div>
      )}

      {tab === "history" && (
        <div className="flex flex-col gap-2">
          {(history ?? []).map((alert) => (
            <GlassCard key={alert.id} className="flex items-center justify-between">
              <div>
                <p className="text-sm text-text-primary">
                  Servidor {alert.server_id.slice(0, 8)}
                  {alert.value_at_trigger != null && ` · valor ${alert.value_at_trigger}`}
                </p>
                <p className="text-xs text-text-tertiary">
                  {new Date(alert.triggered_at).toLocaleString("pt-BR")} · {alert.status}
                </p>
              </div>
              {alert.status === "open" && canWrite && (
                <Button variant="ghost" onClick={() => resolveAlert.mutate(alert.id)}>
                  Resolver
                </Button>
              )}
            </GlassCard>
          ))}
          {(history ?? []).length === 0 && (
            <p className="text-sm text-text-tertiary">Nenhum alerta no histórico.</p>
          )}
        </div>
      )}
    </div>
  );
}
