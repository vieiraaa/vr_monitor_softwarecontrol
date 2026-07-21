"use client";

import { GlassCard } from "@/components/glass/GlassCard";
import { Button } from "@/components/ui/Button";
import { useAuth } from "@/lib/auth-context";
import { apiDownload } from "@/lib/api";
import { useGenerateReport, useReports } from "@/lib/queries";

async function downloadReport(id: string) {
  const blob = await apiDownload(`/api/v1/reports/${id}/download`);
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `vr-monitor-relatorio-${id.slice(0, 8)}.pdf`;
  link.click();
  URL.revokeObjectURL(url);
}

export default function ReportsPage() {
  const { data: reports } = useReports();
  const generateReport = useGenerateReport();
  const { user } = useAuth();
  const canWrite = user?.role === "admin" || user?.role === "infra";

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <h1 className="text-lg font-semibold text-text-primary">Relatórios</h1>
        {canWrite && (
          <Button onClick={() => generateReport.mutate()} disabled={generateReport.isPending}>
            {generateReport.isPending ? "Gerando..." : "Gerar agora"}
          </Button>
        )}
      </div>
      <p className="text-xs text-text-tertiary">
        Gerados automaticamente toda segunda-feira às 07h, ou a qualquer momento pelo botão acima.
      </p>

      <div className="flex flex-col gap-2">
        {(reports ?? []).map((report) => (
          <GlassCard key={report.id} className="flex items-center justify-between">
            <div>
              <p className="text-sm text-text-primary">
                {new Date(report.period_start).toLocaleDateString("pt-BR")} até{" "}
                {new Date(report.period_end).toLocaleDateString("pt-BR")}
              </p>
              <p className="text-xs text-text-tertiary">
                Gerado em {new Date(report.generated_at).toLocaleString("pt-BR")}
                {report.sent_to.length > 0 && ` · enviado para ${report.sent_to.length} admin(s)`}
              </p>
            </div>
            <Button variant="ghost" onClick={() => downloadReport(report.id)}>
              Baixar PDF
            </Button>
          </GlassCard>
        ))}
        {(reports ?? []).length === 0 && (
          <p className="text-sm text-text-tertiary">Nenhum relatório gerado ainda.</p>
        )}
      </div>
    </div>
  );
}
