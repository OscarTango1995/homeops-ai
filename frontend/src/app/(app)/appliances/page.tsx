"use client";

import * as React from "react";
import { Suspense } from "react";
import { useSearchParams } from "next/navigation";
import { Refrigerator, Search } from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { ApplianceCard } from "@/components/appliances/appliance-card";
import { AddApplianceDialog } from "@/components/dialogs/add-appliance-dialog";
import { EmptyState } from "@/components/shared/empty-state";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { useAllAppliances } from "@/lib/hooks/use-appliances";
import { warrantyStatus } from "@/lib/derive";

export default function AppliancesPage() {
  return (
    <Suspense fallback={null}>
      <AppliancesContent />
    </Suspense>
  );
}

function AppliancesContent() {
  const searchParams = useSearchParams();
  const roomFilterFromUrl = searchParams.get("room") ?? "all";

  const [search, setSearch] = React.useState("");
  const [warranty, setWarranty] = React.useState("all");
  const [room, setRoom] = React.useState(roomFilterFromUrl);

  const appliancesResult = useAllAppliances();

  const filtered = appliancesResult.data.filter((a) => {
    const haystack = `${a.name} ${a.brand ?? ""} ${a.model ?? ""}`.toLowerCase();
    const matchesSearch = haystack.includes(search.toLowerCase());
    const matchesWarranty = warranty === "all" || warrantyStatus(a) === warranty;
    const matchesRoom = room === "all" || a.room_id === room;
    return matchesSearch && matchesWarranty && matchesRoom;
  });

  const uniqueRooms = Array.from(
    new Map(appliancesResult.data.map((a) => [a.room_id, a.roomName])).entries()
  );

  return (
    <div>
      <PageHeader
        title="Appliances"
        description="Track warranty, manuals, and maintenance for every appliance."
        actions={<AddApplianceDialog />}
      />

      <div className="mb-5 flex flex-col gap-3 sm:flex-row">
        <div className="relative flex-1">
          <Search className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            placeholder="Search by name, brand, or model..."
            className="pl-9"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <Select value={warranty} onValueChange={(value) => setWarranty(value ?? "all")}>
          <SelectTrigger className="w-full sm:w-44">
            <SelectValue placeholder="Warranty" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Warranty</SelectItem>
            <SelectItem value="active">Active</SelectItem>
            <SelectItem value="expiring">Expiring Soon</SelectItem>
            <SelectItem value="expired">Expired</SelectItem>
            <SelectItem value="none">No Warranty on File</SelectItem>
          </SelectContent>
        </Select>
        <Select value={room} onValueChange={(value) => setRoom(value ?? "all")}>
          <SelectTrigger className="w-full sm:w-48">
            <SelectValue placeholder="Room" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Rooms</SelectItem>
            {uniqueRooms.map(([id, name]) => (
              <SelectItem key={id} value={id}>
                {name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      {appliancesResult.isLoading ? (
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-3">
          {Array.from({ length: 6 }).map((_, i) => (
            <Skeleton key={i} className="h-[320px] rounded-xl" />
          ))}
        </div>
      ) : filtered.length === 0 ? (
        <EmptyState
          icon={Refrigerator}
          title="No appliances found"
          description="Try adjusting your filters or search term."
        />
      ) : (
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-3">
          {filtered.map((appliance) => (
            <ApplianceCard key={appliance.id} appliance={appliance} />
          ))}
        </div>
      )}
    </div>
  );
}
