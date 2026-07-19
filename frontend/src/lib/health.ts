import type { MaintenanceStatus, WarrantyStatus } from "@/lib/derive";

export const warrantyConfig: Record<
  WarrantyStatus,
  { label: string; badge: string }
> = {
  active: {
    label: "Under Warranty",
    badge: "bg-emerald-500/10 text-emerald-400 border-emerald-500/20",
  },
  expiring: {
    label: "Expiring Soon",
    badge: "bg-amber-500/10 text-amber-400 border-amber-500/20",
  },
  expired: {
    label: "Expired",
    badge: "bg-muted text-muted-foreground border-border",
  },
  none: {
    label: "No Warranty on File",
    badge: "bg-muted text-muted-foreground border-border",
  },
};

export const maintenanceStatusConfig: Record<
  MaintenanceStatus,
  { label: string; badge: string }
> = {
  completed: {
    label: "Completed",
    badge: "bg-emerald-500/10 text-emerald-400 border-emerald-500/20",
  },
  scheduled: {
    label: "Scheduled",
    badge: "bg-sky-500/10 text-sky-400 border-sky-500/20",
  },
  overdue: {
    label: "Overdue",
    badge: "bg-rose-500/10 text-rose-400 border-rose-500/20",
  },
};

export function formatDate(value: string | null | undefined): string {
  if (!value) return "—";
  return new Date(value).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

export function formatCurrency(value: number | string | null | undefined): string {
  const num = typeof value === "string" ? Number(value) : value;
  if (!num) return "—";
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 2,
  }).format(num);
}
