import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api/client";
import type { Reminder } from "@/lib/api/types";

export const remindersKey = ["reminders"] as const;

export function useReminders() {
  return useQuery({
    queryKey: remindersKey,
    queryFn: () => api.get<Reminder[]>("/reminders"),
  });
}

export function useDismissReminder() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (reminderId: string) =>
      api.patch<Reminder>(`/reminders/${reminderId}`, { status: "dismissed" }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: remindersKey });
    },
  });
}
