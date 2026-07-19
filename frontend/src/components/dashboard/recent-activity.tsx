import {
  CalendarClock,
  FileText,
  Refrigerator,
  Wrench,
  type LucideIcon,
} from "lucide-react";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { EmptyState } from "@/components/shared/empty-state";

export interface ActivityItem {
  id: string;
  icon: "appliance" | "manual" | "maintenance-scheduled" | "maintenance-done";
  title: string;
  description: string;
  timestamp: string;
}

const iconMap: Record<ActivityItem["icon"], LucideIcon> = {
  appliance: Refrigerator,
  manual: FileText,
  "maintenance-scheduled": CalendarClock,
  "maintenance-done": Wrench,
};

function relativeTime(iso: string) {
  const diffMs = Date.now() - new Date(iso).getTime();
  const minutes = Math.round(diffMs / 60000);
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.round(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.round(hours / 24);
  if (days < 30) return `${days}d ago`;
  return new Date(iso).toLocaleDateString("en-US", { month: "short", day: "numeric" });
}

export function RecentActivity({ items }: { items: ActivityItem[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Recent Activity</CardTitle>
        <CardDescription>What&apos;s happened across your homes</CardDescription>
      </CardHeader>
      <CardContent>
        {items.length === 0 ? (
          <EmptyState icon={Refrigerator} title="No activity yet" />
        ) : (
          <ul className="space-y-5">
            {items.map((item) => {
              const Icon = iconMap[item.icon];
              return (
                <li key={item.id} className="flex gap-3">
                  <div className="flex size-8 shrink-0 items-center justify-center rounded-full bg-muted">
                    <Icon className="size-4 text-muted-foreground" />
                  </div>
                  <div className="min-w-0 flex-1">
                    <p className="text-sm font-medium">{item.title}</p>
                    <p className="text-sm text-muted-foreground">{item.description}</p>
                    <p className="mt-0.5 text-xs text-muted-foreground/70">
                      {relativeTime(item.timestamp)}
                    </p>
                  </div>
                </li>
              );
            })}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}
