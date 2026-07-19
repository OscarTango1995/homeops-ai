"use client";

import { Home as HomeIcon } from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { HomeCard } from "@/components/homes/home-card";
import { AddHomeDialog } from "@/components/dialogs/add-home-dialog";
import { AddHomeFab } from "@/components/homes/add-home-fab";
import { EmptyState } from "@/components/shared/empty-state";
import { Skeleton } from "@/components/ui/skeleton";
import { useHomes } from "@/lib/hooks/use-homes";
import { useAllRooms } from "@/lib/hooks/use-rooms";
import { useAllAppliances } from "@/lib/hooks/use-appliances";
import { warrantyCoveragePercent } from "@/lib/derive";

export default function HomesPage() {
  const homesQuery = useHomes();
  const roomsResult = useAllRooms();
  const appliancesResult = useAllAppliances();

  const homes = homesQuery.data ?? [];
  const isLoading = homesQuery.isLoading || roomsResult.isLoading || appliancesResult.isLoading;

  return (
    <div className="relative pb-16">
      <PageHeader
        title="Homes"
        description="Manage every property you're tracking with HomeOps AI."
        actions={<AddHomeDialog />}
      />

      {isLoading ? (
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-3">
          {Array.from({ length: 3 }).map((_, i) => (
            <Skeleton key={i} className="h-[320px] rounded-xl" />
          ))}
        </div>
      ) : homes.length === 0 ? (
        <EmptyState
          icon={HomeIcon}
          title="No homes yet"
          description="Add your first home to start tracking rooms and appliances."
          action={<AddHomeDialog />}
        />
      ) : (
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-3">
          {homes.map((home) => {
            const homeAppliances = appliancesResult.data.filter((a) => a.homeId === home.id);
            return (
              <HomeCard
                key={home.id}
                home={home}
                roomCount={roomsResult.data.filter((r) => r.home_id === home.id).length}
                applianceCount={homeAppliances.length}
                warrantyCoverage={warrantyCoveragePercent(homeAppliances)}
              />
            );
          })}
        </div>
      )}

      <AddHomeFab />
    </div>
  );
}
