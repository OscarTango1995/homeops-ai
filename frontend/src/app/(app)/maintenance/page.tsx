"use client";

import { CalendarClock, CheckCircle2, Wrench } from "lucide-react";
import { toast } from "sonner";
import { PageHeader } from "@/components/shared/page-header";
import { ScheduleMaintenanceDialog } from "@/components/dialogs/schedule-maintenance-dialog";
import { MaintenanceStatusBadge } from "@/components/shared/health-badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { EmptyState } from "@/components/shared/empty-state";
import { Skeleton } from "@/components/ui/skeleton";
import { ApiError } from "@/lib/api/client";
import { formatCurrency, formatDate } from "@/lib/health";
import { maintenanceStatus } from "@/lib/derive";
import { useAllMaintenanceRecords, useUpdateMaintenanceRecord } from "@/lib/hooks/use-maintenance";

export default function MaintenancePage() {
  const recordsResult = useAllMaintenanceRecords();
  const records = recordsResult.data;
  const updateRecord = useUpdateMaintenanceRecord();

  async function markComplete(id: string, applianceId: string, label: string) {
    try {
      await updateRecord.mutateAsync({
        id,
        applianceId,
        data: { performed_at: new Date().toISOString() },
      });
      toast.success("Marked as completed", { description: `${label} moved to service history.` });
    } catch (error) {
      const message = error instanceof ApiError ? error.message : "Something went wrong.";
      toast.error("Couldn't mark as completed", { description: message });
    }
  }

  const upcoming = records
    .filter((m) => maintenanceStatus(m) !== "completed")
    .sort(
      (a, b) =>
        new Date(a.next_due_date ?? 0).getTime() - new Date(b.next_due_date ?? 0).getTime()
    );
  const past = records
    .filter((m) => maintenanceStatus(m) === "completed")
    .sort((a, b) => new Date(b.performed_at ?? 0).getTime() - new Date(a.performed_at ?? 0).getTime());

  return (
    <div>
      <PageHeader
        title="Maintenance"
        description="Track service history and stay ahead of what's due."
        actions={<ScheduleMaintenanceDialog />}
      />

      <Card className="mb-6">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <CalendarClock className="size-[18px] text-amber-400" /> Upcoming Maintenance
          </CardTitle>
          <CardDescription>Scheduled and overdue tasks across all homes</CardDescription>
        </CardHeader>
        <CardContent>
          {recordsResult.isLoading ? (
            <div className="space-y-4">
              {Array.from({ length: 3 }).map((_, i) => (
                <Skeleton key={i} className="h-14 rounded-lg" />
              ))}
            </div>
          ) : upcoming.length === 0 ? (
            <EmptyState icon={CalendarClock} title="Nothing upcoming" description="You're all caught up." />
          ) : (
            <ol className="relative space-y-6 border-l border-border pl-6">
              {upcoming.map((record) => {
                const status = maintenanceStatus(record);
                return (
                  <li key={record.id} className="relative">
                    <span
                      className={`absolute -left-[27px] top-1 flex size-3 items-center justify-center rounded-full bg-background ring-2 ${
                        status === "overdue" ? "ring-rose-500" : "ring-violet-500"
                      }`}
                    />
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex flex-wrap items-center gap-2">
                        <p className="text-sm font-medium">{record.applianceName}</p>
                        <MaintenanceStatusBadge status={status} />
                      </div>
                      <Button
                        variant="outline"
                        size="sm"
                        className="gap-1.5"
                        disabled={updateRecord.isPending}
                        onClick={() => markComplete(record.id, record.appliance_id, record.maintenance_type)}
                      >
                        <CheckCircle2 className="size-3.5" /> Mark complete
                      </Button>
                    </div>
                    <p className="text-sm text-muted-foreground">{record.maintenance_type}</p>
                    <p className="mt-1 text-xs text-muted-foreground/70">
                      {formatDate(record.next_due_date)} · {record.homeName}
                    </p>
                  </li>
                );
              })}
            </ol>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Wrench className="size-[18px] text-muted-foreground" /> Service History
          </CardTitle>
          <CardDescription>Completed maintenance across all homes</CardDescription>
        </CardHeader>
        <CardContent>
          {recordsResult.isLoading ? (
            <div className="space-y-4">
              {Array.from({ length: 3 }).map((_, i) => (
                <Skeleton key={i} className="h-14 rounded-lg" />
              ))}
            </div>
          ) : past.length === 0 ? (
            <EmptyState icon={Wrench} title="No maintenance history yet" />
          ) : (
            <ol className="relative space-y-6 border-l border-border pl-6">
              {past.map((record) => (
                <li key={record.id} className="relative">
                  <span className="absolute -left-[27px] top-1 flex size-3 items-center justify-center rounded-full bg-background ring-2 ring-emerald-500" />
                  <div className="flex flex-wrap items-center gap-2">
                    <p className="text-sm font-medium">{record.applianceName}</p>
                    <MaintenanceStatusBadge status={maintenanceStatus(record)} />
                  </div>
                  <p className="text-sm text-muted-foreground">{record.maintenance_type}</p>
                  <p className="mt-1 text-xs text-muted-foreground/70">
                    {formatDate(record.performed_at)} · {record.homeName} · {formatCurrency(record.cost)}
                  </p>
                </li>
              ))}
            </ol>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
