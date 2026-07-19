"use client";

import { MessageSquarePlus, Sparkles } from "lucide-react";
import { Button } from "@/components/ui/button";

export function ChatSidebar({ onNewChat }: { onNewChat: () => void }) {
  return (
    <div className="flex h-full flex-col">
      <div className="p-3">
        <Button variant="secondary" className="w-full justify-start gap-2" onClick={onNewChat}>
          <MessageSquarePlus className="size-4" /> New Chat
        </Button>
      </div>
      <div className="flex flex-1 flex-col items-center justify-center gap-2 px-6 text-center">
        <Sparkles className="size-5 text-muted-foreground/50" />
        <p className="text-xs text-muted-foreground">
          Conversation history isn&apos;t saved yet — each chat starts fresh.
        </p>
      </div>
    </div>
  );
}
