"use client";

import { Bar, BarChart, CartesianGrid, XAxis, YAxis } from "recharts";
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

const chartConfig = {
  percent: {
    label: "Coverage %",
    color: "var(--chart-2)",
  },
} satisfies ChartConfig;

export function ManualCoverageChart({
  data,
}: {
  data: { home: string; covered: number; total: number }[];
}) {
  const chartData = data.map((d) => ({
    ...d,
    percent: d.total === 0 ? 0 : Math.round((d.covered / d.total) * 100),
  }));

  return (
    <Card>
      <CardHeader>
        <CardTitle>Manual Coverage</CardTitle>
        <CardDescription>Appliances with at least one manual on file, by home</CardDescription>
      </CardHeader>
      <CardContent>
        {chartData.length === 0 ? (
          <p className="py-8 text-sm text-muted-foreground">No homes yet.</p>
        ) : (
          <ChartContainer config={chartConfig} className="h-[240px] w-full">
            <BarChart data={chartData} layout="vertical" margin={{ left: 8 }}>
              <CartesianGrid horizontal={false} strokeDasharray="3 3" />
              <XAxis type="number" dataKey="percent" hide domain={[0, 100]} />
              <YAxis
                type="category"
                dataKey="home"
                tickLine={false}
                axisLine={false}
                width={100}
              />
              <ChartTooltip
                content={
                  <ChartTooltipContent
                    formatter={(value, _name, item) => (
                      <span>
                        {String(value)}% covered ({item.payload.covered}/
                        {item.payload.total})
                      </span>
                    )}
                  />
                }
              />
              <Bar dataKey="percent" fill="var(--color-percent)" radius={6} />
            </BarChart>
          </ChartContainer>
        )}
      </CardContent>
    </Card>
  );
}
