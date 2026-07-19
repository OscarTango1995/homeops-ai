"use client";

import { Cell, Pie, PieChart } from "recharts";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  ChartConfig,
  ChartContainer,
  ChartTooltip,
  ChartTooltipContent,
} from "@/components/ui/chart";
import type { Appliance } from "@/lib/api/types";
import { warrantyStatus } from "@/lib/derive";

const BUCKETS: { key: "active" | "expiring" | "expired" | "none"; label: string; color: string }[] = [
  { key: "active", label: "Active", color: "#34d399" },
  { key: "expiring", label: "Expiring Soon", color: "#fbbf24" },
  { key: "expired", label: "Expired", color: "#fb7185" },
  { key: "none", label: "No Warranty on File", color: "#71717a" },
];

const chartConfig = BUCKETS.reduce(
  (acc, b) => ({ ...acc, [b.label]: { label: b.label, color: b.color } }),
  { value: { label: "Appliances" } } as ChartConfig
);

export function HealthDistributionChart({ appliances }: { appliances: Pick<Appliance, "warranty_expiration_date">[] }) {
  const data = BUCKETS.map((b) => ({
    status: b.label,
    value: appliances.filter((a) => warrantyStatus(a) === b.key).length,
    color: b.color,
  })).filter((d) => d.value > 0);

  return (
    <Card>
      <CardHeader>
        <CardTitle>Warranty Status</CardTitle>
        <CardDescription>Current warranty coverage across all appliances</CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col items-center gap-4 sm:flex-row">
        {data.length === 0 ? (
          <p className="py-8 text-sm text-muted-foreground">No appliances yet.</p>
        ) : (
          <>
            <ChartContainer config={chartConfig} className="h-[200px] w-full max-w-[200px]">
              <PieChart>
                <ChartTooltip content={<ChartTooltipContent hideLabel />} />
                <Pie
                  data={data}
                  dataKey="value"
                  nameKey="status"
                  innerRadius={50}
                  outerRadius={80}
                  strokeWidth={4}
                >
                  {data.map((entry) => (
                    <Cell key={entry.status} fill={entry.color} />
                  ))}
                </Pie>
              </PieChart>
            </ChartContainer>
            <div className="flex flex-1 flex-col gap-2.5">
              {data.map((item) => (
                <div key={item.status} className="flex items-center justify-between text-sm">
                  <div className="flex items-center gap-2">
                    <span className="size-2.5 rounded-full" style={{ backgroundColor: item.color }} />
                    <span className="text-muted-foreground">{item.status}</span>
                  </div>
                  <span className="font-medium">{item.value}</span>
                </div>
              ))}
            </div>
          </>
        )}
      </CardContent>
    </Card>
  );
}
