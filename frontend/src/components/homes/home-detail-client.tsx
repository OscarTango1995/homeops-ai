"use client";

import Link from "next/link";
import { ArrowLeft, DoorOpen, MapPin, Refrigerator } from "lucide-react";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
} from "@/components/ui/tabs";
import { HomeDetailActions } from "@/components/homes/home-detail-actions";
import { RoomCard } from "@/components/rooms/room-card";
import { AddRoomDialog } from "@/components/dialogs/add-room-dialog";
import { ApplianceCard } from "@/components/appliances/appliance-card";
import { EmptyState } from "@/components/shared/empty-state";
import { useHome } from "@/lib/hooks/use-homes";
import { useRoomsForHome } from "@/lib/hooks/use-rooms";
import { useAllAppliances } from "@/lib/hooks/use-appliances";
import { warrantyCoveragePercent } from "@/lib/derive";
import { ApiError } from "@/lib/api/client";

export function HomeDetailClient({ homeId }: { homeId: string }) {
  const homeQuery = useHome(homeId);
  const roomsQuery = useRoomsForHome(homeId);
  const appliancesResult = useAllAppliances();

  const homeRooms = roomsQuery.data ?? [];
  const homeAppliances = appliancesResult.data.filter((a) => a.homeId === homeId);
  const isLoading = homeQuery.isLoading || roomsQuery.isLoading || appliancesResult.isLoading;

  if (homeQuery.isError) {
    const notFoundError = homeQuery.error instanceof ApiError && homeQuery.error.status === 404;
    return (
      <EmptyState
        icon={MapPin}
        title={notFoundError ? "Home not found" : "Couldn't load this home"}
        description={notFoundError ? "It may have been deleted." : homeQuery.error?.message}
        action={
          <Link href="/homes" className="text-sm text-violet-400 hover:underline">
            Back to Homes
          </Link>
        }
      />
    );
  }

  if (isLoading || !homeQuery.data) {
    return <Skeleton className="h-48 rounded-2xl" />;
  }

  const home = homeQuery.data;

  return (
    <div>
      <Link
        href="/homes"
        className="mb-4 inline-flex items-center gap-1.5 text-sm text-muted-foreground hover:text-foreground"
      >
        <ArrowLeft className="size-3.5" /> Back to Homes
      </Link>

      <div className="flex flex-col gap-6 rounded-2xl border border-border bg-gradient-to-br from-violet-500/10 via-card to-card p-6 sm:flex-row sm:items-center">
        <div className="flex size-20 shrink-0 items-center justify-center rounded-2xl bg-gradient-to-br from-violet-500/20 to-indigo-500/10 text-5xl">
          🏡
        </div>
        <div className="flex-1">
          <h1 className="text-2xl font-semibold tracking-tight md:text-3xl">{home.name}</h1>
          <p className="mt-1 flex items-center gap-1.5 text-sm text-muted-foreground">
            <MapPin className="size-4" /> {home.address}
          </p>
          <div className="mt-4 flex flex-wrap items-center gap-4">
            <span className="flex items-center gap-1.5 text-sm">
              <DoorOpen className="size-4 text-muted-foreground" /> {homeRooms.length} Rooms
            </span>
            <span className="flex items-center gap-1.5 text-sm">
              <Refrigerator className="size-4 text-muted-foreground" /> {homeAppliances.length} Appliances
            </span>
            <div className="flex min-w-[180px] items-center gap-2">
              <Progress value={warrantyCoveragePercent(homeAppliances)} className="h-1.5 w-24" />
              <span className="text-sm font-medium">
                {warrantyCoveragePercent(homeAppliances)}% Under Warranty
              </span>
            </div>
          </div>
        </div>
        <HomeDetailActions home={home} />
      </div>

      <Tabs defaultValue="appliances" className="mt-6">
        <TabsList>
          <TabsTrigger value="appliances">Appliances ({homeAppliances.length})</TabsTrigger>
          <TabsTrigger value="rooms">Rooms ({homeRooms.length})</TabsTrigger>
        </TabsList>

        <TabsContent value="appliances" className="mt-4">
          {homeAppliances.length === 0 ? (
            <EmptyState
              icon={Refrigerator}
              title="No appliances yet"
              description="Add an appliance to start tracking its warranty, manuals, and maintenance."
            />
          ) : (
            <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-3">
              {homeAppliances.map((appliance) => (
                <ApplianceCard key={appliance.id} appliance={appliance} />
              ))}
            </div>
          )}
        </TabsContent>

        <TabsContent value="rooms" className="mt-4">
          {homeRooms.length === 0 ? (
            <EmptyState
              icon={DoorOpen}
              title="No rooms yet"
              action={<AddRoomDialog homeId={home.id} />}
            />
          ) : (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
              {homeRooms.map((room) => (
                <RoomCard
                  key={room.id}
                  room={room}
                  homeName={home.name}
                  applianceCount={homeAppliances.filter((a) => a.room_id === room.id).length}
                />
              ))}
            </div>
          )}
        </TabsContent>
      </Tabs>
    </div>
  );
}
