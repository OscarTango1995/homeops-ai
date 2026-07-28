import { useMutation, useQueries, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api/client";
import type { Manual } from "@/lib/api/types";
import { useAllAppliances, type ApplianceWithContext } from "@/lib/hooks/use-appliances";

export const manualsForApplianceKey = (applianceId: string) =>
  ["appliances", applianceId, "manuals"] as const;

export function useManualsForAppliance(applianceId: string | undefined) {
  return useQuery({
    queryKey: manualsForApplianceKey(applianceId ?? ""),
    queryFn: () => api.get<Manual[]>(`/appliances/${applianceId}/manuals`),
    enabled: !!applianceId,
  });
}

export interface ManualWithContext extends Manual {
  applianceName: string;
}

/** Aggregates manuals across every appliance the user owns (no flat list endpoint exists). */
export function useAllManuals() {
  const appliancesResult = useAllAppliances();
  const appliances: ApplianceWithContext[] = appliancesResult.data;

  const manualQueries = useQueries({
    queries: appliances.map((appliance) => ({
      queryKey: manualsForApplianceKey(appliance.id),
      queryFn: () => api.get<Manual[]>(`/appliances/${appliance.id}/manuals`),
      enabled: !appliancesResult.isLoading,
    })),
  });

  const isLoading =
    appliancesResult.isLoading || (appliances.length > 0 && manualQueries.some((q) => q.isLoading));
  const isError = appliancesResult.isError || manualQueries.some((q) => q.isError);

  const manuals: ManualWithContext[] = appliances.flatMap((appliance, i) =>
    (manualQueries[i]?.data ?? []).map((manual) => ({
      ...manual,
      applianceName: appliance.name,
    }))
  );

  return { data: manuals, isLoading, isError, appliances };
}

export function useCreateManual() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ applianceId, file }: { applianceId: string; file: File }) => {
      const form = new FormData();
      form.append("file", file);
      return api.postMultipart<Manual>(`/appliances/${applianceId}/manuals`, form);
    },
    onSuccess: (manual) => {
      queryClient.invalidateQueries({ queryKey: manualsForApplianceKey(manual.appliance_id) });
    },
  });
}

export function useDeleteManual() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id }: { id: string; applianceId: string }) => api.delete<void>(`/manuals/${id}`),
    onSuccess: (_data, variables) => {
      queryClient.invalidateQueries({ queryKey: manualsForApplianceKey(variables.applianceId) });
    },
  });
}
