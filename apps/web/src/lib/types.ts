export type UserRole = "admin" | "infra" | "viewer";

export interface User {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
  last_login: string | null;
}

export type OSType = "windows" | "linux";
export type ServerStatus = "online" | "offline" | "warning" | "unknown";

export interface Server {
  id: string;
  name: string;
  hostname: string;
  ip_address: string;
  os_type: OSType;
  os_version: string | null;
  status: ServerStatus;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  cpu_percent: number | null;
  ram_percent: number | null;
  disk_percent: number | null;
  ram_total_gb: number | null;
  disk_total_gb: number | null;
}

export interface MetricPoint {
  ts: string;
  cpu_percent: number | null;
  ram_percent: number | null;
  disk_percent: number | null;
}

export interface DashboardSummary {
  total_servers: number;
  servers_online: number;
  servers_offline: number;
  availability_percent: number;
  cpu_avg_percent: number | null;
  ram_avg_percent: number | null;
  disk_avg_percent: number | null;
}

export type MetricType = "cpu" | "ram" | "disk" | "status";
export type Operator = "gt" | "lt" | "eq";
export type Severity = "warning" | "critical";
export type AlertStatus = "open" | "resolved";

export interface AlertRule {
  id: string;
  server_id: string | null;
  metric_type: MetricType;
  operator: Operator;
  threshold: number | null;
  severity: Severity;
  notify_emails: string[];
  is_active: boolean;
  created_at: string;
}

export interface AlertHistoryItem {
  id: string;
  rule_id: string;
  server_id: string;
  triggered_at: string;
  resolved_at: string | null;
  value_at_trigger: number | null;
  status: AlertStatus;
}

export type NodeType = "internet" | "firewall" | "switch" | "server" | "vm";

export interface InfraMapNode {
  id: string;
  parent_id: string | null;
  server_id: string | null;
  type: NodeType;
  name: string;
  status: ServerStatus;
  position_x: number | null;
  position_y: number | null;
}

export interface ReportItem {
  id: string;
  generated_at: string;
  period_start: string;
  period_end: string;
  sent_to: string[];
}
