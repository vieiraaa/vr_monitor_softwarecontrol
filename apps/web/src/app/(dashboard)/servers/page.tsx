"use client";

import { FormEvent, useState } from "react";
import { GlassCard } from "@/components/glass/GlassCard";
import { ServerCard } from "@/components/metrics/ServerCard";
import { Button } from "@/components/ui/Button";
import { Input, Select } from "@/components/ui/Input";
import { useAuth } from "@/lib/auth-context";
import { useCreateServer, useServers } from "@/lib/queries";

const EMPTY_FORM = { name: "", hostname: "", ip_address: "", os_type: "linux", os_version: "" };

export default function ServersPage() {
  const { data: servers, isLoading } = useServers();
  const { user } = useAuth();
  const createServer = useCreateServer();
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(EMPTY_FORM);
  const [error, setError] = useState<string | null>(null);

  const canWrite = user?.role === "admin" || user?.role === "infra";

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      await createServer.mutateAsync(form);
      setForm(EMPTY_FORM);
      setShowForm(false);
    } catch {
      setError("Não foi possível cadastrar. Verifique se o hostname/IP já existem.");
    }
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <h1 className="text-lg font-semibold text-text-primary">Servidores</h1>
        {canWrite && (
          <Button onClick={() => setShowForm((v) => !v)}>
            {showForm ? "Cancelar" : "Novo servidor"}
          </Button>
        )}
      </div>

      {showForm && (
        <GlassCard>
          <form onSubmit={handleSubmit} className="grid grid-cols-1 gap-3 md:grid-cols-2">
            <Input
              required
              placeholder="Nome"
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
            />
            <Input
              required
              placeholder="Hostname"
              value={form.hostname}
              onChange={(e) => setForm({ ...form, hostname: e.target.value })}
            />
            <Input
              required
              placeholder="Endereço IP"
              value={form.ip_address}
              onChange={(e) => setForm({ ...form, ip_address: e.target.value })}
            />
            <Select
              value={form.os_type}
              onChange={(e) => setForm({ ...form, os_type: e.target.value })}
            >
              <option value="linux">Linux</option>
              <option value="windows">Windows</option>
            </Select>
            <Input
              placeholder="Versão do SO (opcional)"
              value={form.os_version}
              onChange={(e) => setForm({ ...form, os_version: e.target.value })}
              className="md:col-span-2"
            />
            {error && <p className="text-xs text-critical md:col-span-2">{error}</p>}
            <Button type="submit" disabled={createServer.isPending} className="md:col-span-2">
              {createServer.isPending ? "Salvando..." : "Cadastrar"}
            </Button>
          </form>
        </GlassCard>
      )}

      <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
        {isLoading && <p className="text-sm text-text-secondary">Carregando...</p>}
        {(servers ?? []).map((server) => (
          <ServerCard key={server.id} server={server} />
        ))}
        {!isLoading && (servers ?? []).length === 0 && (
          <p className="text-sm text-text-tertiary">Nenhum servidor cadastrado ainda.</p>
        )}
      </div>
    </div>
  );
}
