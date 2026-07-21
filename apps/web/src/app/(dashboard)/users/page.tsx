"use client";

import { FormEvent, useState } from "react";
import { GlassCard } from "@/components/glass/GlassCard";
import { Button } from "@/components/ui/Button";
import { Input, Select } from "@/components/ui/Input";
import { useCreateUser, useDeactivateUser, useUsers } from "@/lib/queries";

const EMPTY_FORM = { name: "", email: "", password: "", role: "viewer" };

export default function UsersPage() {
  const { data: users } = useUsers();
  const createUser = useCreateUser();
  const deactivateUser = useDeactivateUser();
  const [form, setForm] = useState(EMPTY_FORM);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      await createUser.mutateAsync(form);
      setForm(EMPTY_FORM);
    } catch {
      setError("Não foi possível criar o usuário. O email já pode estar em uso.");
    }
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-lg font-semibold text-text-primary">Usuários</h1>

      <GlassCard>
        <form onSubmit={handleSubmit} className="grid grid-cols-1 gap-3 md:grid-cols-4">
          <Input
            required
            placeholder="Nome"
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
          />
          <Input
            required
            type="email"
            placeholder="Email"
            value={form.email}
            onChange={(e) => setForm({ ...form, email: e.target.value })}
          />
          <Input
            required
            type="password"
            placeholder="Senha"
            value={form.password}
            onChange={(e) => setForm({ ...form, password: e.target.value })}
          />
          <Select value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })}>
            <option value="viewer">Visualização</option>
            <option value="infra">Infraestrutura</option>
            <option value="admin">Administrador</option>
          </Select>
          {error && <p className="text-xs text-critical md:col-span-4">{error}</p>}
          <Button type="submit" disabled={createUser.isPending} className="md:col-span-4">
            {createUser.isPending ? "Salvando..." : "Criar usuário"}
          </Button>
        </form>
      </GlassCard>

      <div className="flex flex-col gap-2">
        {(users ?? []).map((u) => (
          <GlassCard key={u.id} className="flex items-center justify-between">
            <div>
              <p className="text-sm text-text-primary">
                {u.name} <span className="text-text-tertiary">· {u.role}</span>
              </p>
              <p className="text-xs text-text-tertiary">
                {u.email}
                {!u.is_active && " · inativo"}
              </p>
            </div>
            {u.is_active && (
              <Button variant="danger" onClick={() => deactivateUser.mutate(u.id)}>
                Desativar
              </Button>
            )}
          </GlassCard>
        ))}
        {(users ?? []).length === 0 && (
          <p className="text-sm text-text-tertiary">Nenhum usuário cadastrado ainda.</p>
        )}
      </div>
    </div>
  );
}
