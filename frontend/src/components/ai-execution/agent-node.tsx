"use client";

import { Handle, Position, type NodeProps } from "@xyflow/react";
import { CheckCircle2, CircleDashed, Loader2, XCircle } from "lucide-react";
import { cn } from "@/lib/utils";
import type { ExecutionNodeStatus } from "@/lib/mock-data";

const statusConfig: Record<
  ExecutionNodeStatus,
  { label: string; icon: typeof CheckCircle2; className: string; ring: string }
> = {
  idle: {
    label: "Idle",
    icon: CircleDashed,
    className: "border-border bg-card text-muted-foreground",
    ring: "",
  },
  running: {
    label: "Running",
    icon: Loader2,
    className: "border-violet-500/50 bg-violet-500/10 text-violet-400",
    ring: "shadow-[0_0_0_4px_rgba(139,92,246,0.15)]",
  },
  completed: {
    label: "Completed",
    icon: CheckCircle2,
    className: "border-emerald-500/50 bg-emerald-500/10 text-emerald-400",
    ring: "",
  },
  failed: {
    label: "Failed",
    icon: XCircle,
    className: "border-rose-500/50 bg-rose-500/10 text-rose-400",
    ring: "",
  },
};

export type AgentNodeData = {
  label: string;
  status: ExecutionNodeStatus;
  durationMs?: number;
};

export function AgentNode({ data }: NodeProps & { data: AgentNodeData }) {
  const config = statusConfig[data.status];
  const Icon = config.icon;

  return (
    <div
      className={cn(
        "w-52 rounded-xl border px-4 py-3 text-sm shadow-sm backdrop-blur transition-shadow",
        config.className,
        config.ring
      )}
    >
      <Handle type="target" position={Position.Top} className="!bg-border" />
      <div className="flex items-center gap-2">
        <Icon className={cn("size-4 shrink-0", data.status === "running" && "animate-spin")} />
        <span className="font-medium text-foreground">{data.label}</span>
      </div>
      <div className="mt-1 flex items-center justify-between text-xs opacity-80">
        <span>{config.label}</span>
        {data.durationMs !== undefined && <span>{data.durationMs}ms</span>}
      </div>
      <Handle type="source" position={Position.Bottom} className="!bg-border" />
    </div>
  );
}
