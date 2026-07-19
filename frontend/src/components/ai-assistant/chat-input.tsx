"use client";

import * as React from "react";
import { ArrowUp, Paperclip } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";

export function ChatInput({
  onSend,
  disabled,
}: {
  onSend: (value: string) => void;
  disabled?: boolean;
}) {
  const [value, setValue] = React.useState("");

  function handleSend() {
    const trimmed = value.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setValue("");
  }

  return (
    <div className="rounded-2xl border border-border bg-card p-2 shadow-sm">
      <Textarea
        value={value}
        onChange={(e) => setValue(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            handleSend();
          }
        }}
        placeholder="Ask about any appliance, manual, or maintenance task..."
        className="min-h-[52px] resize-none border-0 shadow-none focus-visible:ring-0"
      />
      <div className="flex items-center justify-between px-1 pb-1">
        <Button variant="ghost" size="icon" className="size-8 text-muted-foreground" disabled>
          <Paperclip className="size-4" />
        </Button>
        <Button
          size="icon"
          className="size-8 rounded-full"
          onClick={handleSend}
          disabled={disabled || !value.trim()}
        >
          <ArrowUp className="size-4" />
        </Button>
      </div>
    </div>
  );
}
