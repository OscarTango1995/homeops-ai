import { useMutation, useQueries, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api/client";
import type { MaintenanceRecord, MaintenanceRecordCreate, MaintenanceRecordUpdate } from "@/lib/api/types";
import { useAllAppliances, type ApplianceWithContext } from "@/lib/hooks/use-appliances";

export const maintenanceForApplianceKey = (applianceId: string) =>
  ["appliances", applianceId, "maintenance-records"] as const;

export function useMaintenanceForAppliance(applianceId: string | undefined) {
  return useQuery({
    queryKey: maintenanceForApplianceKey(applianceId ?? ""),
    queryFn: () => api.get<MaintenanceRecord[]>(`/appliances/${applianceId}/maintenance-records`),
    enabled: !!applianceId,
  });
}

export interface MaintenanceRecordWithContext extends MaintenanceRecord {
  applianceName: string;
  homeName: string;
}

/** Aggregates maintenance records across every appliance the user owns (no flat list endpoint exists). */
export function useAllMaintenanceRecords() {
  const appliancesResult = useAllAppliances();
  const appliances: ApplianceWithContext[] = appliancesResult.data;

  const recordQueries = useQueries({
    queries: appliances.map((appliance) => ({
      queryKey: maintenanceForApplianceKey(appliance.id),
      queryFn: () => api.get<MaintenanceRecord[]>(`/appliances/${appliance.id}/maintenance-records`),
      enabled: !appliancesResult.isLoading,
    })),
  });

  const isLoading =
    appliancesResult.isLoading || (appliances.length > 0 && recordQueries.some((q) => q.isLoading));
  const isError = appliancesResult.isError || recordQueries.some((q) => q.isError);

  const records: MaintenanceRecordWithContext[] = appliances.flatMap((appliance, i) =>
    (recordQueries[i]?.data ?? []).map((record) => ({
      ...record,
      applianceName: appliance.name,
      homeName: appliance.homeName,
    }))
  );

  return { data: records, isLoading, isError, appliances };
}

export function useCreateMaintenanceRecord() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ applianceId, data }: { applianceId: string; data: MaintenanceRecordCreate }) =>
      api.post<MaintenanceRecord>(`/appliances/${applianceId}/maintenance-records`, data),
    onSuccess: (record) => {
      queryClient.invalidateQueries({ queryKey: maintenanceForApplianceKey(record.appliance_id) });
    },
  });
}

export function useUpdateMaintenanceRecord() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; applianceId: string; data: MaintenanceRecordUpdate }) =>
      api.patch<MaintenanceRecord>(`/maintenance-records/${id}`, data),
    onSuccess: (record) => {
      queryClient.invalidateQueries({ queryKey: maintenanceForApplianceKey(record.appliance_id) });
    },
  });
}

export function useDeleteMaintenanceRecord() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id }: { id: string; applianceId: string }) =>
      api.delete<void>(`/maintenance-records/${id}`),
    onSuccess: (_data, variables) => {
      queryClient.invalidateQueries({ queryKey: maintenanceForApplianceKey(variables.applianceId) });
    },
  });
}
