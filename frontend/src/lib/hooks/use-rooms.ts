import { useMutation, useQueries, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api/client";
import type { Room, RoomCreate, RoomUpdate } from "@/lib/api/types";
import { useHomes } from "@/lib/hooks/use-homes";

export const roomsForHomeKey = (homeId: string) => ["homes", homeId, "rooms"] as const;
export const roomKey = (id: string) => ["rooms", id] as const;

export function useRoomsForHome(homeId: string | undefined) {
  return useQuery({
    queryKey: roomsForHomeKey(homeId ?? ""),
    queryFn: () => api.get<Room[]>(`/homes/${homeId}/rooms`),
    enabled: !!homeId,
  });
}

export interface RoomWithHomeName extends Room {
  homeName: string;
}

/** Aggregates rooms across every home the user owns (no flat list endpoint exists). */
export function useAllRooms() {
  const homesQuery = useHomes();
  const homes = homesQuery.data ?? [];

  const roomQueries = useQueries({
    queries: homes.map((home) => ({
      queryKey: roomsForHomeKey(home.id),
      queryFn: () => api.get<Room[]>(`/homes/${home.id}/rooms`),
      enabled: homesQuery.isSuccess,
    })),
  });

  const isLoading = homesQuery.isLoading || (homes.length > 0 && roomQueries.some((q) => q.isLoading));
  const isError = homesQuery.isError || roomQueries.some((q) => q.isError);

  const rooms: RoomWithHomeName[] = homes.flatMap((home, i) =>
    (roomQueries[i]?.data ?? []).map((room) => ({ ...room, homeName: home.name }))
  );

  return { data: rooms, isLoading, isError, homes };
}

export function useCreateRoom() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ homeId, data }: { homeId: string; data: RoomCreate }) =>
      api.post<Room>(`/homes/${homeId}/rooms`, data),
    onSuccess: (room) => {
      queryClient.invalidateQueries({ queryKey: roomsForHomeKey(room.home_id) });
    },
  });
}

export function useUpdateRoom() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: RoomUpdate }) =>
      api.patch<Room>(`/rooms/${id}`, data),
    onSuccess: (room) => {
      queryClient.invalidateQueries({ queryKey: roomsForHomeKey(room.home_id) });
      queryClient.invalidateQueries({ queryKey: roomKey(room.id) });
    },
  });
}

export function useDeleteRoom() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id }: { id: string; homeId: string }) => api.delete<void>(`/rooms/${id}`),
    onSuccess: (_data, variables) => {
      queryClient.invalidateQueries({ queryKey: roomsForHomeKey(variables.homeId) });
    },
  });
}
