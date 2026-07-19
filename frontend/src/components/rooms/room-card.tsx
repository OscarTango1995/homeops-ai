"use client";

import Link from "next/link";
import { DoorOpen, Eye, Pencil, Refrigerator, Trash2 } from "lucide-react";
import type { Room } from "@/lib/api/types";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { AddRoomDialog } from "@/components/dialogs/add-room-dialog";
import { DeleteConfirmDialog } from "@/components/shared/delete-confirm-dialog";
import { useDeleteRoom } from "@/lib/hooks/use-rooms";

export function RoomCard({
  room,
  homeName,
  applianceCount,
}: {
  room: Room;
  homeName: string;
  applianceCount: number;
}) {
  const deleteRoom = useDeleteRoom();

  return (
    <Card className="group h-full transition-all hover:-translate-y-0.5 hover:shadow-lg">
      <CardContent className="flex items-center gap-4 p-5">
        <div className="flex size-12 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-violet-500/15 to-indigo-500/5 text-violet-400">
          <DoorOpen className="size-6" />
        </div>
        <div className="min-w-0 flex-1">
          <h3 className="truncate font-semibold">{room.name}</h3>
          <p className="truncate text-sm text-muted-foreground">{homeName}</p>
        </div>
        <div className="flex items-center gap-1.5 rounded-full bg-muted px-2.5 py-1 text-xs font-medium text-muted-foreground">
          <Refrigerator className="size-3.5" />
          {applianceCount}
        </div>
        <div className="flex items-center gap-0.5">
          <Button
            variant="ghost"
            size="icon"
            className="size-8"
            nativeButton={false}
            render={<Link href={`/appliances?room=${room.id}`} />}
          >
            <Eye className="size-3.5" />
          </Button>
          <AddRoomDialog
            mode="edit"
            roomId={room.id}
            homeId={room.home_id}
            defaultValues={{ name: room.name }}
            trigger={
              <Button variant="ghost" size="icon" className="size-8">
                <Pencil className="size-3.5" />
              </Button>
            }
          />
          <DeleteConfirmDialog
            itemName={room.name}
            itemType="room"
            onConfirm={() => deleteRoom.mutateAsync({ id: room.id, homeId: room.home_id })}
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
