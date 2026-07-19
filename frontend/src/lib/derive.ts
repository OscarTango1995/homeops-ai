import type { Appliance, MaintenanceRecord } from "@/lib/api/types";

export type WarrantyStatus = "active" | "expiring" | "expired" | "none";
export type MaintenanceStatus = "completed" | "scheduled" | "overdue";

const DAY_MS = 24 * 60 * 60 * 1000;

export function warrantyStatus(appliance: Pick<Appliance, "warranty_expiration_date">): WarrantyStatus {
  if (!appliance.warranty_expiration_date) return "none";
  const daysLeft = (new Date(appliance.warranty_expiration_date).getTime() - Date.now()) / DAY_MS;
  if (daysLeft < 0) return "expired";
  if (daysLeft <= 60) return "expiring";
  return "active";
}

export function maintenanceStatus(
  record: Pick<MaintenanceRecord, "performed_at" | "next_due_date">
): MaintenanceStatus {
  if (record.performed_at) return "completed";
  if (record.next_due_date && new Date(record.next_due_date).getTime() < Date.now()) return "overdue";
  return "scheduled";
}

export function warrantyCoveragePercent(appliances: Pick<Appliance, "warranty_expiration_date">[]): number {
  if (appliances.length === 0) return 100;
  const active = appliances.filter((a) => warrantyStatus(a) === "active" || warrantyStatus(a) === "expiring");
  return Math.round((active.length / appliances.length) * 100);
}
