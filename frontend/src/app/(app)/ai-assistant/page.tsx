"use client";

import * as React from "react";
import { Suspense } from "react";
import { useSearchParams } from "next/navigation";
import { motion } from "framer-motion";
import { Sparkles, Workflow } from "lucide-react";
import Link from "next/link";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { ChatSidebar } from "@/components/ai-assistant/chat-sidebar";
import { ChatInput } from "@/components/ai-assistant/chat-input";
import { ChatMessageBubble, TypingIndicator } from "@/components/ai-assistant/chat-message";
import { useAppliance } from "@/lib/hooks/use-appliances";
import { useSendChatMessage, type ChatMessage } from "@/lib/hooks/use-chat";
import { ApiError } from "@/lib/api/client";

const SUGGESTED_PROMPTS = [
  "My washing machine is making noise.",
  "When should I replace my AC filter?",
  "What maintenance is due this month?",
  "Show appliances without manuals.",
  "How healthy is my home?",
];

export default function AiAssistantPage() {
  return (
    <Suspense fallback={null}>
      <AiAssistantContent />
    </Suspense>
  );
}

function AiAssistantContent() {
  const searchParams = useSearchParams();
  const applianceId = searchParams.get("appliance");
  const applianceQuery = useAppliance(applianceId ?? undefined);

  const [messages, setMessages] = React.useState<ChatMessage[]>([]);
  const sendMessage = useSendChatMessage();
  const scrollRef = React.useRef<HTMLDivElement>(null);

  React.useEffect(() => {
    scrollRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sendMessage.isPending]);

  function handleNewChat() {
    setMessages([]);
  }

  async function handleSend(content: string) {
    const userMessage: ChatMessage = {
      id: `msg-${Date.now()}`,
      role: "user",
      content,
      timestamp: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMessage]);

    try {
      const result = await sendMessage.mutateAsync(content);
      const reply: ChatMessage = {
        id: `msg-${Date.now() + 1}`,
        role: "assistant",
        content: result.response,
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, reply]);
    } catch (error) {
      const message = error instanceof ApiError ? error.message : "Something went wrong.";
      toast.error("The assistant couldn't respond", { description: message });
      setMessages((prev) => prev.slice(0, -1));
    }
  }

  const showWelcome = messages.length === 0;

  return (
    <div className="flex h-[calc(100dvh-6rem)] gap-4 md:h-[calc(100dvh-7rem)]">
      <aside className="hidden w-72 shrink-0 rounded-2xl border border-border bg-card lg:block">
        <ChatSidebar onNewChat={handleNewChat} />
      </aside>

      <div className="flex min-w-0 flex-1 flex-col rounded-2xl border border-border bg-card">
        <div className="flex items-center justify-between border-b border-border px-5 py-4">
          <div>
            <h1 className="flex items-center gap-2 text-lg font-semibold">
              <Sparkles className="size-[18px] text-violet-400" /> AI Assistant
            </h1>
            <p className="text-sm text-muted-foreground">
              {applianceQuery.data
                ? `Asking about ${applianceQuery.data.name}`
                : "Ask anything about your homes and appliances"}
            </p>
          </div>
          <Button
            variant="outline"
            size="sm"
            className="gap-1.5"
            nativeButton={false}
            render={<Link href="/ai-execution" />}
          >
            <Workflow className="size-3.5" /> View Execution
          </Button>
        </div>

        <ScrollArea className="flex-1 px-5 py-5">
          {showWelcome ? (
            <div className="flex h-full flex-col items-center justify-center gap-6 py-16 text-center">
              <motion.div
                initial={{ scale: 0.8, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                className="flex size-16 items-center justify-center rounded-2xl bg-gradient-to-br from-violet-500/20 to-indigo-500/10"
              >
                <Sparkles className="size-8 text-violet-400" />
              </motion.div>
              <div>
                <h2 className="text-xl font-semibold">How can I help with your home today?</h2>
                <p className="mt-1 text-sm text-muted-foreground">
                  Ask about appliances, manuals, maintenance, or your overall home health.
                </p>
              </div>
              <div className="grid w-full max-w-lg grid-cols-1 gap-2 sm:grid-cols-2">
                {SUGGESTED_PROMPTS.map((prompt) => (
                  <button
                    key={prompt}
                    onClick={() => handleSend(prompt)}
                    className="rounded-xl border border-border bg-background px-4 py-3 text-left text-sm transition-colors hover:border-violet-500/40 hover:bg-accent"
                  >
                    {prompt}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="space-y-5">
              {messages.map((message) => (
                <ChatMessageBubble key={message.id} message={message} />
              ))}
              {sendMessage.isPending && <TypingIndicator />}
              <div ref={scrollRef} />
            </div>
          )}
        </ScrollArea>

        <div className="p-4 pt-0">
          <ChatInput onSend={handleSend} disabled={sendMessage.isPending} />
        </div>
      </div>
    </div>
  );
}
