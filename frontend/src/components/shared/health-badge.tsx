import type { MaintenanceStatus, WarrantyStatus } from "@/lib/derive";
import { maintenanceStatusConfig, warrantyConfig } from "@/lib/health";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

export function WarrantyBadge({ status }: { status: WarrantyStatus }) {
  const config = warrantyConfig[status];
  return (
    <Badge variant="outline" className={cn("font-medium", config.badge)}>
      {config.label}
    </Badge>
  );
}

export function MaintenanceStatusBadge({ status }: { status: MaintenanceStatus }) {
  const config = maintenanceStatusConfig[status];
  return (
    <Badge variant="outline" className={cn("font-medium", config.badge)}>
      {config.label}
    </Badge>
  );
}
