"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "./api";
import type {
  AlertHistoryItem,
  AlertRule,
  DashboardSummary,
  InfraMapNode,
  MetricPoint,
  ReportItem,
  Server,
  User,
} from "./types";

export function useDashboardSummary() {
  return useQuery({
    queryKey: ["dashboard-summary"],
    queryFn: () => api<DashboardSummary>("/api/v1/dashboard/summary"),
    refetchInterval: 7000,
  });
}

export function useServers() {
  return useQuery({
    queryKey: ["servers"],
    queryFn: () => api<Server[]>("/api/v1/servers"),
    refetchInterval: 7000,
  });
}

export function useServer(id: string) {
  return useQuery({
    queryKey: ["servers", id],
    queryFn: () => api<Server>(`/api/v1/servers/${id}`),
    refetchInterval: 7000,
    enabled: !!id,
  });
}

export function useServerMetrics(id: string, hours = 24) {
  return useQuery({
    queryKey: ["servers", id, "metrics", hours],
    queryFn: () => api<MetricPoint[]>(`/api/v1/servers/${id}/metrics?hours=${hours}`),
    refetchInterval: 10000,
    enabled: !!id,
  });
}

export function useCreateServer() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: {
      name: string;
      hostname: string;
      ip_address: string;
      os_type: string;
      os_version?: string;
    }) => api<Server>("/api/v1/servers", { method: "POST", body: JSON.stringify(payload) }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["servers"] }),
  });
}

export function useDeleteServer() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api(`/api/v1/servers/${id}`, { method: "DELETE" }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["servers"] }),
  });
}

export function useAlertRules() {
  return useQuery({
    queryKey: ["alert-rules"],
    queryFn: () => api<AlertRule[]>("/api/v1/alerts/rules"),
  });
}

export function useAlertHistory(status?: "open" | "resolved") {
  return useQuery({
    queryKey: ["alert-history", status ?? "all"],
    queryFn: () =>
      api<AlertHistoryItem[]>(`/api/v1/alerts/history${status ? `?status=${status}` : ""}`),
    refetchInterval: 10000,
  });
}

export function useCreateAlertRule() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: {
      server_id?: string | null;
      metric_type: string;
      operator: string;
      threshold: number | null;
      severity: string;
      notify_emails: string[];
    }) => api<AlertRule>("/api/v1/alerts/rules", { method: "POST", body: JSON.stringify(payload) }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["alert-rules"] }),
  });
}

export function useDeleteAlertRule() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api(`/api/v1/alerts/rules/${id}`, { method: "DELETE" }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["alert-rules"] }),
  });
}

export function useResolveAlert() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api(`/api/v1/alerts/history/${id}/resolve`, { method: "PUT" }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["alert-history"] }),
  });
}

export function useUsers() {
  return useQuery({
    queryKey: ["users"],
    queryFn: () => api<User[]>("/api/v1/users"),
  });
}

export function useCreateUser() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: { name: string; email: string; password: string; role: string }) =>
      api<User>("/api/v1/users", { method: "POST", body: JSON.stringify(payload) }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["users"] }),
  });
}

export function useDeactivateUser() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api(`/api/v1/users/${id}`, { method: "DELETE" }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["users"] }),
  });
}

export function useInfraMap() {
  return useQuery({
    queryKey: ["infra-map"],
    queryFn: () => api<InfraMapNode[]>("/api/v1/infra-map"),
    refetchInterval: 10000,
  });
}

export function useReports() {
  return useQuery({
    queryKey: ["reports"],
    queryFn: () => api<ReportItem[]>("/api/v1/reports"),
  });
}

export function useGenerateReport() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api<ReportItem>("/api/v1/reports/generate", { method: "POST" }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["reports"] }),
  });
}
