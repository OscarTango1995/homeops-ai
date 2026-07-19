import type { LucideIcon } from "lucide-react";
import { ArrowDownRight, ArrowUpRight } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { cn } from "@/lib/utils";

export function StatCard({
  icon: Icon,
  label,
  value,
  trend,
  trendLabel,
  accent = "violet",
}: {
  icon: LucideIcon;
  label: string;
  value: string;
  trend?: number;
  trendLabel?: string;
  accent?: "violet" | "emerald" | "amber" | "sky" | "rose";
}) {
  const accentMap: Record<string, string> = {
    violet: "from-violet-500/15 to-indigo-500/5 text-violet-400",
    emerald: "from-emerald-500/15 to-emerald-500/5 text-emerald-400",
    amber: "from-amber-500/15 to-amber-500/5 text-amber-400",
    sky: "from-sky-500/15 to-sky-500/5 text-sky-400",
    rose: "from-rose-500/15 to-rose-500/5 text-rose-400",
  };

  const isPositive = (trend ?? 0) >= 0;

  return (
    <Card className="gap-0 overflow-hidden py-0 shadow-sm transition-shadow hover:shadow-md">
      <CardContent className="p-5">
        <div className="flex items-start justify-between">
          <p className="text-sm font-medium text-muted-foreground">{label}</p>
          <div
            className={cn(
              "flex size-9 items-center justify-center rounded-lg bg-gradient-to-br",
              accentMap[accent]
            )}
          >
            <Icon className="size-[18px]" />
          </div>
        </div>
        <p className="mt-3 text-3xl font-semibold tracking-tight">{value}</p>
        {trend !== undefined && (
          <div className="mt-2 flex items-center gap-1 text-xs">
            <span
              className={cn(
                "flex items-center gap-0.5 font-medium",
                isPositive ? "text-emerald-400" : "text-rose-400"
              )}
            >
              {isPositive ? (
                <ArrowUpRight className="size-3.5" />
              ) : (
                <ArrowDownRight className="size-3.5" />
              )}
              {Math.abs(trend)}%
            </span>
            <span className="text-muted-foreground">{trendLabel}</span>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
