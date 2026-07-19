"use client";

import Link from "next/link";
import {
  ArrowLeft,
  Calendar,
  FileText,
  History,
  Sparkles,
  Tag,
  Trash2,
} from "lucide-react";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { MaintenanceStatusBadge, WarrantyBadge } from "@/components/shared/health-badge";
import { EmptyState } from "@/components/shared/empty-state";
import { DeleteConfirmDialog } from "@/components/shared/delete-confirm-dialog";
import { ApplianceDetailActions } from "@/components/appliances/appliance-detail-actions";
import { formatCurrency, formatDate } from "@/lib/health";
import { maintenanceStatus, warrantyStatus } from "@/lib/derive";
import { useAppliance } from "@/lib/hooks/use-appliances";
import { useManualsForAppliance, useDeleteManual } from "@/lib/hooks/use-manuals";
import { useMaintenanceForAppliance } from "@/lib/hooks/use-maintenance";
import { ApiError } from "@/lib/api/client";

const APPLIANCE_EMOJIS = ["🧊", "🍽️", "🔥", "📡", "☕", "🌀", "🧺", "📺", "❄️", "🚿", "🚪", "🌬️", "🔧", "🤖"];

function pickEmoji(seed: string) {
  const code = seed.split("").reduce((sum, ch) => sum + ch.charCodeAt(0), 0);
  return APPLIANCE_EMOJIS[code % APPLIANCE_EMOJIS.length];
}

export function ApplianceDetailClient({ applianceId }: { applianceId: string }) {
  const applianceQuery = useAppliance(applianceId);
  const manualsQuery = useManualsForAppliance(applianceId);
  const maintenanceQuery = useMaintenanceForAppliance(applianceId);
  const deleteManual = useDeleteManual();

  if (applianceQuery.isError) {
    const notFoundError = applianceQuery.error instanceof ApiError && applianceQuery.error.status === 404;
    return (
      <EmptyState
        icon={Tag}
        title={notFoundError ? "Appliance not found" : "Couldn't load this appliance"}
        description={notFoundError ? "It may have been deleted." : applianceQuery.error?.message}
        action={
          <Link href="/appliances" className="text-sm text-violet-400 hover:underline">
            Back to Appliances
          </Link>
        }
      />
    );
  }

  if (applianceQuery.isLoading || !applianceQuery.data) {
    return <Skeleton className="h-48 rounded-2xl" />;
  }

  const appliance = applianceQuery.data;
  const history = [...(maintenanceQuery.data ?? [])].sort(
    (a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
  );
  const manuals = manualsQuery.data ?? [];

  return (
    <div>
      <Link
        href="/appliances"
        className="mb-4 inline-flex items-center gap-1.5 text-sm text-muted-foreground hover:text-foreground"
      >
        <ArrowLeft className="size-3.5" /> Back to Appliances
      </Link>

      <div className="flex flex-col gap-6 rounded-2xl border border-border bg-gradient-to-br from-violet-500/10 via-card to-card p-6 sm:flex-row sm:items-center">
        <div className="flex size-20 shrink-0 items-center justify-center rounded-2xl bg-gradient-to-br from-violet-500/20 to-indigo-500/10 text-5xl">
          {pickEmoji(appliance.id)}
        </div>
        <div className="flex-1">
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-2xl font-semibold tracking-tight md:text-3xl">{appliance.name}</h1>
          </div>
          <p className="mt-1 text-sm text-muted-foreground">
            {appliance.brand ?? "Unknown brand"} · {appliance.model ?? "Unknown model"}
          </p>
        </div>
        <ApplianceDetailActions appliance={appliance} />
      </div>

      <div className="mt-6 grid grid-cols-1 gap-4 lg:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Overview</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3 text-sm">
            <div className="flex items-center justify-between">
              <span className="text-muted-foreground">Purchase Date</span>
              <span className="font-medium">{formatDate(appliance.purchase_date)}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-muted-foreground">Installed</span>
              <span className="font-medium">{formatDate(appliance.installation_date)}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-muted-foreground">Status</span>
              <span className="font-medium">{appliance.status ?? "—"}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-muted-foreground">Manuals on File</span>
              <span className="font-medium">{manuals.length}</span>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-base">
              <Tag className="size-4" /> Specifications
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3 text-sm">
            <div className="flex items-center justify-between">
              <span className="text-muted-foreground">Type</span>
              <span className="font-medium">{appliance.appliance_type ?? "—"}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-muted-foreground">Brand</span>
              <span className="font-medium">{appliance.brand ?? "—"}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-muted-foreground">Model</span>
              <span className="font-medium">{appliance.model ?? "—"}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-muted-foreground">Serial Number</span>
              <span className="font-medium">{appliance.serial_number ?? "—"}</span>
            </div>
            {appliance.notes && (
              <div>
                <span className="text-muted-foreground">Notes</span>
                <p className="mt-1 font-medium">{appliance.notes}</p>
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-base">
              <Calendar className="size-4" /> Warranty
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3 text-sm">
            <div className="flex items-center justify-between">
              <span className="text-muted-foreground">Status</span>
              <WarrantyBadge status={warrantyStatus(appliance)} />
            </div>
            <div className="flex items-center justify-between">
              <span className="text-muted-foreground">Expires</span>
              <span className="font-medium">{formatDate(appliance.warranty_expiration_date)}</span>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="mt-4 grid grid-cols-1 gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-base">
              <History className="size-4" /> Maintenance Timeline
            </CardTitle>
            <CardDescription>Full service history for this appliance</CardDescription>
          </CardHeader>
          <CardContent>
            {history.length === 0 ? (
              <EmptyState icon={History} title="No maintenance history yet" />
            ) : (
              <ol className="relative space-y-6 border-l border-border pl-6">
                {history.map((record) => (
                  <li key={record.id} className="relative">
                    <span className="absolute -left-[27px] top-1 flex size-3 items-center justify-center rounded-full bg-background ring-2 ring-violet-500" />
                    <div className="flex flex-wrap items-center gap-2">
                      <p className="text-sm font-medium">{record.maintenance_type}</p>
                      <MaintenanceStatusBadge status={maintenanceStatus(record)} />
                    </div>
                    {record.description && (
                      <p className="text-sm text-muted-foreground">{record.description}</p>
                    )}
                    <p className="text-xs text-muted-foreground">
                      {formatDate(record.performed_at ?? record.next_due_date)} ·{" "}
                      {formatCurrency(record.cost)}
                    </p>
                  </li>
                ))}
              </ol>
            )}
          </CardContent>
        </Card>

        <div className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <FileText className="size-4" /> Uploaded Manuals
              </CardTitle>
            </CardHeader>
            <CardContent>
              {manuals.length === 0 ? (
                <p className="text-sm text-muted-foreground">No manuals uploaded yet.</p>
              ) : (
                <ul className="space-y-2">
                  {manuals.map((manual) => (
                    <li
                      key={manual.id}
                      className="flex items-center gap-2 rounded-lg bg-muted/50 px-3 py-2 text-sm"
                    >
                      <FileText className="size-4 shrink-0 text-muted-foreground" />
                      <span className="min-w-0 flex-1 truncate">{manual.filename}</span>
                      <DeleteConfirmDialog
                        itemName={manual.filename}
                        itemType="manual"
                        onConfirm={() =>
                          deleteManual.mutateAsync({ id: manual.id, applianceId })
                        }
                        trigger={
                          <Button variant="ghost" size="icon" className="size-6 shrink-0 text-rose-400">
                            <Trash2 className="size-3" />
                          </Button>
                        }
                      />
                    </li>
                  ))}
                </ul>
              )}
            </CardContent>
          </Card>

          <Card className="border-violet-500/20 bg-gradient-to-br from-violet-500/10 to-transparent">
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base text-violet-400">
                <Sparkles className="size-4" /> Ask AI About This Appliance
              </CardTitle>
              <CardDescription>
                Get troubleshooting help or maintenance guidance from HomeOps AI.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Button
                variant="secondary"
                className="w-full gap-1.5"
                nativeButton={false}
                render={<Link href={`/ai-assistant?appliance=${appliance.id}`} />}
              >
                <Sparkles className="size-3.5" /> Open AI Assistant
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
