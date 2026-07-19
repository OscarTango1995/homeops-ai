"use client";

import {
  Activity,
  ClipboardList,
  FileText,
  Home as HomeIcon,
  Refrigerator,
  Timer,
} from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { StatCard } from "@/components/shared/stat-card";
import { MaintenanceChart } from "@/components/dashboard/maintenance-chart";
import { HealthDistributionChart } from "@/components/dashboard/health-distribution-chart";
import { ManualCoverageChart } from "@/components/dashboard/manual-coverage-chart";
import { RecentActivity, type ActivityItem } from "@/components/dashboard/recent-activity";
import { UpcomingTimeline } from "@/components/dashboard/upcoming-timeline";
import { QuickActions } from "@/components/dashboard/quick-actions";
import { useHomes } from "@/lib/hooks/use-homes";
import { useAllAppliances } from "@/lib/hooks/use-appliances";
import { useAllManuals } from "@/lib/hooks/use-manuals";
import { useAllMaintenanceRecords } from "@/lib/hooks/use-maintenance";
import { warrantyCoveragePercent, maintenanceStatus } from "@/lib/derive";

function lastSixMonthsBuckets() {
  const now = new Date();
  return Array.from({ length: 6 }).map((_, i) => {
    const d = new Date(now.getFullYear(), now.getMonth() - (5 - i), 1);
    return { key: `${d.getFullYear()}-${d.getMonth()}`, month: d.toLocaleDateString("en-US", { month: "short" }) };
  });
}

export default function DashboardPage() {
  const homesQuery = useHomes();
  const appliancesResult = useAllAppliances();
  const manualsResult = useAllManuals();
  const recordsResult = useAllMaintenanceRecords();

  const homes = homesQuery.data ?? [];
  const appliances = appliancesResult.data;
  const manuals = manualsResult.data;
  const records = recordsResult.data;

  const upcomingCount = records.filter((m) => maintenanceStatus(m) !== "completed").length;
  const overdueCount = records.filter((m) => maintenanceStatus(m) === "overdue").length;

  const buckets = lastSixMonthsBuckets();
  const monthlyData = buckets.map((b) => ({
    month: b.month,
    count: records.filter((r) => {
      const date = r.performed_at ?? r.next_due_date;
      if (!date) return false;
      const d = new Date(date);
      return `${d.getFullYear()}-${d.getMonth()}` === b.key;
    }).length,
  }));

  const coverageByHome = homes.map((home) => {
    const homeAppliances = appliances.filter((a) => a.homeId === home.id);
    const covered = homeAppliances.filter((a) =>
      manuals.some((m) => m.appliance_id === a.id)
    ).length;
    return { home: home.name, covered, total: homeAppliances.length };
  });

  const activity: ActivityItem[] = [
    ...appliances.map((a) => ({
      id: `appliance-${a.id}`,
      icon: "appliance" as const,
      title: "Appliance added",
      description: `${a.name} added to ${a.roomName}, ${a.homeName}`,
      timestamp: a.created_at,
    })),
    ...manuals.map((m) => ({
      id: `manual-${m.id}`,
      icon: "manual" as const,
      title: "Manual uploaded",
      description: `${m.filename} linked to ${m.applianceName}`,
      timestamp: m.uploaded_at,
    })),
    ...records.map((r) => ({
      id: `record-${r.id}`,
      icon: r.performed_at ? ("maintenance-done" as const) : ("maintenance-scheduled" as const),
      title: r.performed_at ? "Maintenance completed" : "Maintenance scheduled",
      description: `${r.maintenance_type} — ${r.applianceName}`,
      timestamp: r.performed_at ?? r.created_at,
    })),
  ]
    .sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime())
    .slice(0, 6);

  const avgWarranty = warrantyCoveragePercent(appliances);

  return (
    <div>
      <PageHeader
        title="Dashboard"
        description="A live overview of your homes, appliances, and maintenance."
      />

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-6">
        <StatCard icon={Activity} label="Warranty Coverage" value={`${avgWarranty}%`} accent="violet" />
        <StatCard icon={HomeIcon} label="Total Homes" value={String(homes.length)} accent="sky" />
        <StatCard icon={Refrigerator} label="Total Appliances" value={String(appliances.length)} accent="emerald" />
        <StatCard icon={FileText} label="Manuals Uploaded" value={String(manuals.length)} accent="violet" />
        <StatCard icon={ClipboardList} label="Upcoming Maintenance" value={String(upcomingCount)} accent="amber" />
        <StatCard icon={Timer} label="Overdue" value={String(overdueCount)} accent="rose" />
      </div>

      <div className="mt-6 grid grid-cols-1 gap-4 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <MaintenanceChart data={monthlyData} />
        </div>
        <HealthDistributionChart appliances={appliances} />
      </div>

      <div className="mt-4 grid grid-cols-1 gap-4 lg:grid-cols-3">
        <ManualCoverageChart data={coverageByHome} />
        <div className="lg:col-span-2">
          <QuickActions />
        </div>
      </div>

      <div className="mt-4 grid grid-cols-1 gap-4 lg:grid-cols-2">
        <RecentActivity items={activity} />
        <UpcomingTimeline records={records} />
      </div>
    </div>
  );
}
