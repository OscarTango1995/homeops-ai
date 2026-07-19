"use client";

import Link from "next/link";
import { CalendarClock, Eye, Pencil, Sparkles, Trash2 } from "lucide-react";
import type { ApplianceWithContext } from "@/lib/hooks/use-appliances";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { WarrantyBadge } from "@/components/shared/health-badge";
import { DeleteConfirmDialog } from "@/components/shared/delete-confirm-dialog";
import { ScheduleMaintenanceDialog } from "@/components/dialogs/schedule-maintenance-dialog";
import { AddApplianceDialog } from "@/components/dialogs/add-appliance-dialog";
import { formatDate } from "@/lib/health";
import { warrantyStatus } from "@/lib/derive";
import { useDeleteAppliance } from "@/lib/hooks/use-appliances";
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip";

const APPLIANCE_EMOJIS = ["🧊", "🍽️", "🔥", "📡", "☕", "🌀", "🧺", "📺", "❄️", "🚿", "🚪", "🌬️", "🔧", "🤖"];

function pickEmoji(seed: string) {
  const code = seed.split("").reduce((sum, ch) => sum + ch.charCodeAt(0), 0);
  return APPLIANCE_EMOJIS[code % APPLIANCE_EMOJIS.length];
}

export function ApplianceCard({ appliance }: { appliance: ApplianceWithContext }) {
  const deleteAppliance = useDeleteAppliance();

  return (
    <Card className="group flex flex-col overflow-hidden py-0 transition-all hover:-translate-y-0.5 hover:shadow-lg">
      <div className="relative flex h-24 items-center justify-center bg-gradient-to-br from-violet-500/20 via-indigo-500/10 to-transparent text-4xl">
        {pickEmoji(appliance.id)}
        {appliance.status && (
          <div className="absolute right-3 top-3">
            <Badge variant="outline" className="border-border bg-card/80 backdrop-blur">
              {appliance.status}
            </Badge>
          </div>
        )}
      </div>
      <CardContent className="flex flex-1 flex-col gap-3 p-4">
        <div>
          <h3 className="font-semibold leading-tight">{appliance.name}</h3>
          <p className="text-xs text-muted-foreground">
            {appliance.brand ?? "Unknown brand"} · {appliance.model ?? "Unknown model"}
          </p>
        </div>

        <div className="grid grid-cols-2 gap-x-3 gap-y-1.5 text-xs">
          <span className="text-muted-foreground">Room</span>
          <span className="text-right font-medium">{appliance.roomName}</span>
          <span className="text-muted-foreground">Purchased</span>
          <span className="text-right font-medium">{formatDate(appliance.purchase_date)}</span>
          <span className="text-muted-foreground">Installed</span>
          <span className="text-right font-medium">{formatDate(appliance.installation_date)}</span>
        </div>

        <div className="flex flex-wrap items-center gap-1.5">
          <WarrantyBadge status={warrantyStatus(appliance)} />
        </div>

        <div className="mt-auto flex items-center gap-1.5 border-t border-border pt-3">
          <Button
            variant="secondary"
            size="sm"
            className="flex-1 gap-1.5"
            nativeButton={false}
            render={<Link href={`/appliances/${appliance.id}`} />}
          >
            <Eye className="size-3.5" /> View
          </Button>
          <Tooltip>
            <TooltipTrigger
              render={
                <Button
                  variant="ghost"
                  size="icon"
                  className="size-8"
                  nativeButton={false}
                  render={<Link href={`/ai-assistant?appliance=${appliance.id}`} />}
                />
              }
            >
              <Sparkles className="size-3.5" />
            </TooltipTrigger>
            <TooltipContent>Ask AI</TooltipContent>
          </Tooltip>
          <ScheduleMaintenanceDialog
            defaultApplianceId={appliance.id}
            trigger={
              <Button variant="ghost" size="icon" className="size-8">
                <CalendarClock className="size-3.5" />
              </Button>
            }
          />
          <AddApplianceDialog
            mode="edit"
            applianceId={appliance.id}
            roomId={appliance.room_id}
            defaultValues={{
              name: appliance.name,
              applianceType: appliance.appliance_type ?? "",
              brand: appliance.brand ?? "",
              model: appliance.model ?? "",
              roomId: appliance.room_id,
              purchaseDate: appliance.purchase_date?.slice(0, 10) ?? "",
            }}
            trigger={
              <Button variant="ghost" size="icon" className="size-8">
                <Pencil className="size-3.5" />
              </Button>
            }
          />
          <DeleteConfirmDialog
            itemName={appliance.name}
            itemType="appliance"
            onConfirm={() => deleteAppliance.mutateAsync({ id: appliance.id, roomId: appliance.room_id })}
            trigger={
              <Button variant="ghost" size="icon" className="size-8 text-rose-400 hover:text-rose-400">
                <Trash2 className="size-3.5" />
              </Button>
            }
          />
        </div>
      </CardContent>
    </Card>
  );
}
