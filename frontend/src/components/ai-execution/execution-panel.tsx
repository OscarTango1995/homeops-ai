import { Clock, Cpu, Database, FileSearch, Hash, Wrench } from "lucide-react";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import type { ExecutionRun } from "@/lib/mock-data";

function Section({
  icon: Icon,
  title,
  children,
}: {
  icon: typeof Clock;
  title: string;
  children: React.ReactNode;
}) {
  return (
    <div>
      <div className="mb-2 flex items-center gap-1.5 text-xs font-medium text-muted-foreground">
        <Icon className="size-3.5" /> {title}
      </div>
      {children}
    </div>
  );
}

export function ExecutionPanel({ run }: { run: ExecutionRun }) {
  return (
    <div className="space-y-4">
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Execution Summary</CardTitle>
        </CardHeader>
        <CardContent className="grid grid-cols-2 gap-4">
          <Section icon={Clock} title="Execution Time">
            <p className="text-lg font-semibold">{(run.executionTimeMs / 1000).toFixed(1)}s</p>
          </Section>
          <Section icon={Hash} title="Tokens Used">
            <p className="text-lg font-semibold">{run.tokensUsed.toLocaleString()}</p>
          </Section>
          <Section icon={Cpu} title="LLM Used">
            <Badge variant="outline" className="border-violet-500/20 bg-violet-500/10 text-violet-400">
              {run.llmUsed}
            </Badge>
          </Section>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <Wrench className="size-4" /> Tools Called
          </CardTitle>
        </CardHeader>
        <CardContent>
          <ul className="space-y-1.5">
            {run.toolsCalled.map((tool) => (
              <li
                key={tool}
                className="rounded-md bg-muted/50 px-2.5 py-1.5 font-mono text-xs text-muted-foreground"
              >
                {tool}
              </li>
            ))}
          </ul>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <FileSearch className="size-4" /> Retrieved Documents
          </CardTitle>
        </CardHeader>
        <CardContent>
          <ul className="space-y-1.5">
            {run.retrievedDocuments.map((doc) => (
              <li key={doc} className="text-xs text-muted-foreground">
                {doc}
              </li>
            ))}
          </ul>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <Database className="size-4" /> Database Queries
          </CardTitle>
        </CardHeader>
        <CardContent>
          <ul className="space-y-1.5">
            {run.databaseQueries.map((query) => (
              <li
                key={query}
                className="rounded-md bg-muted/50 px-2.5 py-1.5 font-mono text-xs text-muted-foreground"
              >
                {query}
              </li>
            ))}
          </ul>
        </CardContent>
      </Card>
    </div>
  );
}
