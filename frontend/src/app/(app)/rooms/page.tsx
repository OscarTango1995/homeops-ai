"use client";

import { DoorOpen } from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { RoomCard } from "@/components/rooms/room-card";
import { AddRoomDialog } from "@/components/dialogs/add-room-dialog";
import { EmptyState } from "@/components/shared/empty-state";
import { Skeleton } from "@/components/ui/skeleton";
import { useAllRooms } from "@/lib/hooks/use-rooms";
import { useAllAppliances } from "@/lib/hooks/use-appliances";

export default function RoomsPage() {
  const roomsResult = useAllRooms();
  const appliancesResult = useAllAppliances();
  const homeGroups = Array.from(new Set(roomsResult.data.map((r) => r.homeName)));
  const isLoading = roomsResult.isLoading || appliancesResult.isLoading;

  return (
    <div>
      <PageHeader
        title="Rooms"
        description="Every room across your homes, and what's inside them."
        actions={<AddRoomDialog />}
      />

      {isLoading ? (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {Array.from({ length: 4 }).map((_, i) => (
            <Skeleton key={i} className="h-[92px] rounded-xl" />
          ))}
        </div>
      ) : roomsResult.data.length === 0 ? (
        <EmptyState
          icon={DoorOpen}
          title="No rooms yet"
          description="Add a room to one of your homes to start tracking appliances."
          action={<AddRoomDialog />}
        />
      ) : (
        <div className="space-y-8">
          {homeGroups.map((homeName) => (
            <div key={homeName}>
              <h2 className="mb-3 text-sm font-semibold text-muted-foreground">{homeName}</h2>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
                {roomsResult.data
                  .filter((r) => r.homeName === homeName)
                  .map((room) => (
                    <RoomCard
                      key={room.id}
                      room={room}
                      homeName={room.homeName}
                      applianceCount={appliancesResult.data.filter((a) => a.room_id === room.id).length}
                    />
                  ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
