"use client";

import * as React from "react";
import {
  Background,
  BackgroundVariant,
  Controls,
  ReactFlow,
  type Edge,
  type Node,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { AgentNode, type AgentNodeData } from "@/components/ai-execution/agent-node";
import type { ExecutionNodeInfo } from "@/lib/mock-data";

const nodeTypes = { agent: AgentNode };

function buildGraph(nodes: ExecutionNodeInfo[]) {
  const flowNodes: Node<AgentNodeData>[] = nodes.map((n, i) => ({
    id: n.id,
    type: "agent",
    position: { x: 0, y: i * 110 },
    data: { label: n.label, status: n.status, durationMs: n.durationMs },
  }));

  const flowEdges: Edge[] = nodes.slice(1).map((n, i) => {
    const prev = nodes[i];
    const isActive = prev.status === "completed" || prev.status === "running";
    return {
      id: `${prev.id}-${n.id}`,
      source: prev.id,
      target: n.id,
      animated: isActive && n.status !== "idle",
      style: { stroke: isActive ? "#8b5cf6" : "var(--color-border)", strokeWidth: 2 },
    };
  });

  return { flowNodes, flowEdges };
}

export function ExecutionFlow({ nodes }: { nodes: ExecutionNodeInfo[] }) {
  const { flowNodes, flowEdges } = React.useMemo(() => buildGraph(nodes), [nodes]);

  return (
    <div className="h-[560px] w-full overflow-hidden rounded-2xl border border-border bg-card">
      <ReactFlow
        nodes={flowNodes}
        edges={flowEdges}
        nodeTypes={nodeTypes}
        fitView
        fitViewOptions={{ padding: 0.3 }}
        proOptions={{ hideAttribution: true }}
        nodesDraggable={false}
        nodesConnectable={false}
        elementsSelectable={false}
      >
        <Background variant={BackgroundVariant.Dots} gap={16} size={1} />
        <Controls showInteractive={false} />
      </ReactFlow>
    </div>
  );
}
