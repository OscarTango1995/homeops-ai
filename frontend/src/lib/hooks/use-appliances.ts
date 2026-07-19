import { useMutation, useQueries, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api/client";
import type { Appliance, ApplianceCreate, ApplianceUpdate } from "@/lib/api/types";
import { useAllRooms, type RoomWithHomeName } from "@/lib/hooks/use-rooms";

export const appliancesForRoomKey = (roomId: string) => ["rooms", roomId, "appliances"] as const;
export const applianceKey = (id: string) => ["appliances", id] as const;

export function useAppliancesForRoom(roomId: string | undefined) {
  return useQuery({
    queryKey: appliancesForRoomKey(roomId ?? ""),
    queryFn: () => api.get<Appliance[]>(`/rooms/${roomId}/appliances`),
    enabled: !!roomId,
  });
}

export function useAppliance(id: string | undefined) {
  return useQuery({
    queryKey: applianceKey(id ?? ""),
    queryFn: () => api.get<Appliance>(`/appliances/${id}`),
    enabled: !!id,
  });
}

export interface ApplianceWithContext extends Appliance {
  roomName: string;
  homeName: string;
  homeId: string;
}

/** Aggregates appliances across every room the user owns (no flat list endpoint exists). */
export function useAllAppliances() {
  const roomsResult = useAllRooms();
  const rooms: RoomWithHomeName[] = roomsResult.data;

  const applianceQueries = useQueries({
    queries: rooms.map((room) => ({
      queryKey: appliancesForRoomKey(room.id),
      queryFn: () => api.get<Appliance[]>(`/rooms/${room.id}/appliances`),
      enabled: !roomsResult.isLoading,
    })),
  });

  const isLoading = roomsResult.isLoading || (rooms.length > 0 && applianceQueries.some((q) => q.isLoading));
  const isError = roomsResult.isError || applianceQueries.some((q) => q.isError);

  const appliances: ApplianceWithContext[] = rooms.flatMap((room, i) =>
    (applianceQueries[i]?.data ?? []).map((appliance) => ({
      ...appliance,
      roomName: room.name,
      homeName: room.homeName,
      homeId: room.home_id,
    }))
  );

  return { data: appliances, isLoading, isError, rooms, homes: roomsResult.homes };
}

export function useCreateAppliance() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ roomId, data }: { roomId: string; data: ApplianceCreate }) =>
      api.post<Appliance>(`/rooms/${roomId}/appliances`, data),
    onSuccess: (appliance) => {
      queryClient.invalidateQueries({ queryKey: appliancesForRoomKey(appliance.room_id) });
    },
  });
}

export function useUpdateAppliance() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: ApplianceUpdate }) =>
      api.patch<Appliance>(`/appliances/${id}`, data),
    onSuccess: (appliance) => {
      queryClient.invalidateQueries({ queryKey: appliancesForRoomKey(appliance.room_id) });
      queryClient.invalidateQueries({ queryKey: applianceKey(appliance.id) });
    },
  });
}

export function useDeleteAppliance() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id }: { id: string; roomId: string }) => api.delete<void>(`/appliances/${id}`),
    onSuccess: (_data, variables) => {
      queryClient.invalidateQueries({ queryKey: appliancesForRoomKey(variables.roomId) });
    },
  });
}
