"use client";

import Link from "next/link";
import { CalendarClock, Sparkles, Upload } from "lucide-react";
import type { Appliance } from "@/lib/api/types";
import { Button } from "@/components/ui/button";
import { UploadManualDialog } from "@/components/dialogs/upload-manual-dialog";
import { ScheduleMaintenanceDialog } from "@/components/dialogs/schedule-maintenance-dialog";

export function ApplianceDetailActions({ appliance }: { appliance: Appliance }) {
  return (
    <div className="flex flex-wrap items-center gap-2">
      <UploadManualDialog
        defaultApplianceId={appliance.id}
        trigger={
          <Button variant="secondary" className="gap-1.5">
            <Upload className="size-3.5" /> Upload Manual
          </Button>
        }
      />
      <Button
        className="gap-1.5"
        nativeButton={false}
        render={<Link href={`/ai-assistant?appliance=${appliance.id}`} />}
      >
        <Sparkles className="size-3.5" /> Ask AI
      </Button>
      <ScheduleMaintenanceDialog
        defaultApplianceId={appliance.id}
        trigger={
          <Button variant="outline" className="gap-1.5">
            <CalendarClock className="size-3.5" /> Schedule Reminder
          </Button>
        }
      />
    </div>
  );
}
