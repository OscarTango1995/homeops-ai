"use client";

import Link from "next/link";
import { CalendarClock, Refrigerator, Sparkles, Upload } from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { UploadManualDialog } from "@/components/dialogs/upload-manual-dialog";
import { AddApplianceDialog } from "@/components/dialogs/add-appliance-dialog";
import { ScheduleMaintenanceDialog } from "@/components/dialogs/schedule-maintenance-dialog";

const actionStyles =
  "flex flex-col items-start gap-3 rounded-xl border border-border bg-card p-4 text-left transition-all hover:-translate-y-0.5 hover:border-violet-500/40 hover:shadow-md";

export function QuickActions() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Quick Actions</CardTitle>
        <CardDescription>Common tasks, one click away</CardDescription>
      </CardHeader>
      <CardContent className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <UploadManualDialog
          trigger={
            <button type="button" className={actionStyles}>
              <div className="flex size-9 items-center justify-center rounded-lg bg-gradient-to-br from-violet-500/15 to-indigo-500/5 text-violet-400">
                <Upload className="size-[18px]" />
              </div>
              <span className="text-sm font-medium">Upload Manual</span>
            </button>
          }
        />
        <AddApplianceDialog
          trigger={
            <button type="button" className={actionStyles}>
              <div className="flex size-9 items-center justify-center rounded-lg bg-gradient-to-br from-sky-500/15 to-sky-500/5 text-sky-400">
                <Refrigerator className="size-[18px]" />
              </div>
              <span className="text-sm font-medium">Add Appliance</span>
            </button>
          }
        />
        <Link href="/ai-assistant" className={actionStyles}>
          <div className="flex size-9 items-center justify-center rounded-lg bg-gradient-to-br from-fuchsia-500/15 to-fuchsia-500/5 text-fuchsia-400">
            <Sparkles className="size-[18px]" />
          </div>
          <span className="text-sm font-medium">Ask AI</span>
        </Link>
        <ScheduleMaintenanceDialog
          trigger={
            <button type="button" className={actionStyles}>
              <div className="flex size-9 items-center justify-center rounded-lg bg-gradient-to-br from-amber-500/15 to-amber-500/5 text-amber-400">
                <CalendarClock className="size-[18px]" />
              </div>
              <span className="text-sm font-medium">Schedule Maintenance</span>
            </button>
          }
        />
      </CardContent>
    </Card>
  );
}
