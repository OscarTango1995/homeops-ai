import { CalendarClock } from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { MaintenanceStatusBadge } from "@/components/shared/health-badge";
import { EmptyState } from "@/components/shared/empty-state";
import { formatDate } from "@/lib/health";
import { maintenanceStatus } from "@/lib/derive";
import type { MaintenanceRecordWithContext } from "@/lib/hooks/use-maintenance";

export function UpcomingTimeline({ records }: { records: MaintenanceRecordWithContext[] }) {
  const upcoming = records
    .filter((m) => maintenanceStatus(m) !== "completed")
    .sort(
      (a, b) => new Date(a.next_due_date ?? 0).getTime() - new Date(b.next_due_date ?? 0).getTime()
    );

  return (
    <Card>
      <CardHeader>
        <CardTitle>Upcoming Maintenance</CardTitle>
        <CardDescription>Scheduled and overdue tasks across all homes</CardDescription>
      </CardHeader>
      <CardContent>
        {upcoming.length === 0 ? (
          <EmptyState icon={CalendarClock} title="Nothing upcoming" description="You're all caught up." />
        ) : (
          <ol className="relative space-y-6 border-l border-border pl-6">
            {upcoming.map((item) => (
              <li key={item.id} className="relative">
                <span className="absolute -left-[27px] top-1 flex size-3 items-center justify-center rounded-full bg-background ring-2 ring-violet-500" />
                <div className="flex flex-wrap items-center gap-2">
                  <p className="text-sm font-medium">{item.applianceName}</p>
                  <MaintenanceStatusBadge status={maintenanceStatus(item)} />
                </div>
                <p className="text-sm text-muted-foreground">{item.maintenance_type}</p>
                <p className="mt-1 text-xs text-muted-foreground/70">
                  {formatDate(item.next_due_date)} · {item.homeName}
                </p>
              </li>
            ))}
          </ol>
        )}
      </CardContent>
    </Card>
  );
}
