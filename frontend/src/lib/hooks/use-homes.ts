import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api/client";
import type { Home, HomeCreate, HomeUpdate } from "@/lib/api/types";

export const homesKey = ["homes"] as const;
export const homeKey = (id: string) => ["homes", id] as const;

export function useHomes() {
  return useQuery({
    queryKey: homesKey,
    queryFn: () => api.get<Home[]>("/homes"),
  });
}

export function useHome(id: string | undefined) {
  return useQuery({
    queryKey: homeKey(id ?? ""),
    queryFn: () => api.get<Home>(`/homes/${id}`),
    enabled: !!id,
  });
}

export function useCreateHome() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data: HomeCreate) => api.post<Home>("/homes", data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: homesKey });
    },
  });
}

export function useUpdateHome() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: HomeUpdate }) =>
      api.patch<Home>(`/homes/${id}`, data),
    onSuccess: (home) => {
      queryClient.invalidateQueries({ queryKey: homesKey });
      queryClient.invalidateQueries({ queryKey: homeKey(home.id) });
    },
  });
}

export function useDeleteHome() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api.delete<void>(`/homes/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: homesKey });
    },
  });
}
