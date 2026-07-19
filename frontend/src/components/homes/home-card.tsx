"use client";

import Link from "next/link";
import { DoorOpen, Eye, MapPin, Pencil, Refrigerator, Trash2 } from "lucide-react";
import type { Home } from "@/lib/api/types";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import { AddHomeDialog } from "@/components/dialogs/add-home-dialog";
import { DeleteConfirmDialog } from "@/components/shared/delete-confirm-dialog";
import { useDeleteHome } from "@/lib/hooks/use-homes";

const HOME_EMOJIS = ["🏡", "🏠", "🏢", "🏘️", "🏕️"];

function pickEmoji(seed: string) {
  const code = seed.split("").reduce((sum, ch) => sum + ch.charCodeAt(0), 0);
  return HOME_EMOJIS[code % HOME_EMOJIS.length];
}

function coverageColor(score: number) {
  if (score >= 85) return "text-emerald-400";
  if (score >= 60) return "text-amber-400";
  return "text-rose-400";
}

export function HomeCard({
  home,
  roomCount,
  applianceCount,
  warrantyCoverage,
}: {
  home: Home;
  roomCount: number;
  applianceCount: number;
  warrantyCoverage: number;
}) {
  const deleteHome = useDeleteHome();

  return (
    <Card className="group overflow-hidden py-0 transition-all hover:-translate-y-0.5 hover:shadow-lg">
      <div className="flex h-28 items-center justify-center bg-gradient-to-br from-violet-500/20 via-indigo-500/10 to-transparent text-5xl">
        {pickEmoji(home.id)}
      </div>
      <CardContent className="space-y-4 p-5">
        <div>
          <h3 className="text-lg font-semibold">{home.name}</h3>
          <p className="mt-0.5 flex items-center gap-1 text-sm text-muted-foreground">
            <MapPin className="size-3.5 shrink-0" />
            <span className="truncate">{home.address}</span>
          </p>
        </div>

        <div className="grid grid-cols-2 gap-3 text-sm">
          <div className="flex items-center gap-2 rounded-lg bg-muted/50 px-3 py-2">
            <DoorOpen className="size-4 text-muted-foreground" />
            <span>{roomCount} Rooms</span>
          </div>
          <div className="flex items-center gap-2 rounded-lg bg-muted/50 px-3 py-2">
            <Refrigerator className="size-4 text-muted-foreground" />
            <span>{applianceCount} Appliances</span>
          </div>
        </div>

        <div>
          <div className="mb-1.5 flex items-center justify-between text-xs">
            <span className="text-muted-foreground">Warranty Coverage</span>
            <span className={`font-semibold ${coverageColor(warrantyCoverage)}`}>
              {warrantyCoverage}%
            </span>
          </div>
          <Progress value={warrantyCoverage} className="h-1.5" />
        </div>

        <div className="flex items-center gap-2 border-t border-border pt-3">
          <Button
            variant="secondary"
            size="sm"
            className="flex-1 gap-1.5"
            nativeButton={false}
            render={<Link href={`/homes/${home.id}`} />}
          >
            <Eye className="size-3.5" /> View
          </Button>
          <AddHomeDialog
            mode="edit"
            homeId={home.id}
            defaultValues={{ name: home.name, address: home.address }}
            trigger={
              <Button variant="ghost" size="icon" className="size-8">
                <Pencil className="size-3.5" />
              </Button>
            }
          />
          <DeleteConfirmDialog
            itemName={home.name}
            itemType="home"
            onConfirm={() => deleteHome.mutateAsync(home.id)}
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
