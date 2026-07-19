// The AI Execution page visualizes a LangGraph multi-agent trace, but the
// backend's /chat endpoint only returns a final text response today — it
// doesn't expose per-node execution data. This file holds illustrative
// sample data for that one page until the API exposes real traces.

export type ExecutionNodeStatus = "idle" | "running" | "completed" | "failed";

export interface ExecutionNodeInfo {
  id: string;
  label: string;
  status: ExecutionNodeStatus;
  durationMs?: number;
}

export interface ExecutionRun {
  id: string;
  query: string;
  startedAt: string;
  executionTimeMs: number;
  tokensUsed: number;
  llmUsed: string;
  toolsCalled: string[];
  retrievedDocuments: string[];
  databaseQueries: string[];
  nodes: ExecutionNodeInfo[];
}

export const executionRun: ExecutionRun = {
  id: "run-1",
  query: "My washing machine is making noise. What should I do?",
  startedAt: "2026-07-15T09:30:00",
  executionTimeMs: 4820,
  tokensUsed: 3184,
  llmUsed: "claude-sonnet-5",
  toolsCalled: [
    "search_manuals(appliance_id='...')",
    "get_maintenance_history(appliance_id='...')",
    "get_appliance_status(appliance_id='...')",
  ],
  retrievedDocuments: [
    "Washing Machine - Owner's Manual.pdf (p. 42-44, Troubleshooting)",
    "Washing Machine - Owner's Manual.pdf (p. 12, Drum Assembly)",
  ],
  databaseQueries: [
    "SELECT * FROM appliances WHERE id = '...'",
    "SELECT * FROM maintenance_records WHERE appliance_id = '...' ORDER BY performed_at DESC",
    "SELECT * FROM manuals WHERE appliance_id = '...'",
  ],
  nodes: [
    { id: "user", label: "User", status: "completed", durationMs: 0 },
    { id: "supervisor", label: "Supervisor Agent", status: "completed", durationMs: 320 },
    { id: "appliance", label: "Appliance Agent", status: "completed", durationMs: 640 },
    { id: "manual", label: "Manual Agent", status: "completed", durationMs: 1450 },
    { id: "maintenance", label: "Maintenance Agent", status: "completed", durationMs: 780 },
    { id: "planner", label: "Planner Agent", status: "running", durationMs: 1200 },
    { id: "memory", label: "Memory Agent", status: "idle" },
    { id: "final", label: "Final Response", status: "idle" },
  ],
};
