"use client";

import * as React from "react";
import { RotateCcw } from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { Button } from "@/components/ui/button";
import { ExecutionFlow } from "@/components/ai-execution/execution-flow";
import { ExecutionPanel } from "@/components/ai-execution/execution-panel";
import { executionRun, type ExecutionNodeInfo } from "@/lib/mock-data";
import { Badge } from "@/components/ui/badge";

function resetNodes(): ExecutionNodeInfo[] {
  return executionRun.nodes.map((n) => ({ ...n, status: "idle" }));
}

export default function AiExecutionPage() {
  const [nodes, setNodes] = React.useState<ExecutionNodeInfo[]>(executionRun.nodes);
  const [isPlaying, setIsPlaying] = React.useState(false);

  function replay() {
    if (isPlaying) return;
    setIsPlaying(true);
    const sequence = resetNodes();
    setNodes(sequence);

    executionRun.nodes.forEach((_, i) => {
      setTimeout(() => {
        setNodes((prev) =>
          prev.map((n, idx) =>
            idx === i ? { ...n, status: "running" } : idx < i ? { ...n, status: executionRun.nodes[idx].status } : n
          )
        );
      }, i * 650);
      setTimeout(() => {
        setNodes((prev) =>
          prev.map((n, idx) => (idx === i ? { ...n, status: executionRun.nodes[idx].status } : n))
        );
        if (i === executionRun.nodes.length - 1) setIsPlaying(false);
      }, i * 650 + 450);
    });
  }

  return (
    <div>
      <PageHeader
        title="AI Execution"
        description="A visualization of the LangGraph multi-agent execution path."
        actions={
          <Button variant="outline" className="gap-1.5" onClick={replay} disabled={isPlaying}>
            <RotateCcw className="size-3.5" /> Replay
          </Button>
        }
      />

      <div className="mb-4 flex flex-wrap items-center gap-2 rounded-xl border border-border bg-muted/30 px-4 py-3 text-sm text-muted-foreground">
        <Badge variant="outline" className="border-amber-500/20 bg-amber-500/10 text-amber-400">
          Illustrative data
        </Badge>
        <span>
          <span className="font-medium text-foreground">Query:</span> &ldquo;{executionRun.query}&rdquo; — the
          /chat endpoint doesn&apos;t expose per-node traces yet, so this graph is a sample of what it will
          show.
        </span>
      </div>

      <div className="grid grid-cols-1 gap-4 xl:grid-cols-[1fr_360px]">
        <ExecutionFlow nodes={nodes} />
        <ExecutionPanel run={executionRun} />
      </div>
    </div>
  );
}
