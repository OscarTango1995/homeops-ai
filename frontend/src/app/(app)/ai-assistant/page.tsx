"use client";

import * as React from "react";
import { Suspense } from "react";
import { useSearchParams } from "next/navigation";
import { motion } from "framer-motion";
import { Sparkles } from "lucide-react";
import { toast } from "sonner";
import { ScrollArea } from "@/components/ui/scroll-area";
import { ChatSidebar } from "@/components/ai-assistant/chat-sidebar";
import { ChatInput } from "@/components/ai-assistant/chat-input";
import { ChatMessageBubble, TypingIndicator } from "@/components/ai-assistant/chat-message";
import { useAppliance } from "@/lib/hooks/use-appliances";
import { useConversationMessages, useSendChatMessage, type ChatMessage } from "@/lib/hooks/use-chat";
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

  const [activeConversationId, setActiveConversationId] = React.useState<string | null>(null);
  const [messages, setMessages] = React.useState<ChatMessage[]>([]);
  const sendMessage = useSendChatMessage();
  const conversationMessages = useConversationMessages(activeConversationId ?? undefined);
  const scrollRef = React.useRef<HTMLDivElement>(null);
  const messageIdRef = React.useRef(0);

  function nextMessageId() {
    messageIdRef.current += 1;
    return `msg-${messageIdRef.current}`;
  }

  React.useEffect(() => {
    scrollRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sendMessage.isPending]);

  React.useEffect(() => {
    // Intentional sync-on-settle, not a candidate for derived render-time
    // state: `messages` also holds optimistic entries appended locally in
    // handleSend before the server confirms them. This effect lets the
    // server-confirmed list (real ids) supersede those optimistic ones once
    // the query resolves, which is what avoids duplicate/mismatched-id
    // messages when a brand-new conversation gets its id assigned mid-send.
    if (conversationMessages.data) {
      // eslint-disable-next-line react-hooks/set-state-in-effect
      setMessages(
        conversationMessages.data.map((message) => ({
          id: message.id,
          role: message.role,
          content: message.content,
          timestamp: message.created_at,
        })),
      );
    }
  }, [conversationMessages.data]);

  function handleNewChat() {
    setActiveConversationId(null);
    setMessages([]);
  }

  function handleSelectConversation(id: string) {
    setActiveConversationId(id);
  }

  async function handleSend(content: string, file?: File | null) {
    const userMessage: ChatMessage = {
      id: nextMessageId(),
      role: "user",
      content: file ? `${content}\n\n📎 ${file.name}` : content,
      timestamp: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMessage]);

    try {
      const result = await sendMessage.mutateAsync({ message: content, conversationId: activeConversationId, file });
      setActiveConversationId(result.conversation_id);
      const reply: ChatMessage = {
        id: nextMessageId(),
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
        <ChatSidebar
          activeConversationId={activeConversationId}
          onNewChat={handleNewChat}
          onSelectConversation={handleSelectConversation}
        />
      </aside>

      <div className="flex min-h-0 min-w-0 flex-1 flex-col rounded-2xl border border-border bg-card">
        <div className="border-b border-border px-5 py-4">
          <h1 className="flex items-center gap-2 text-lg font-semibold">
            <Sparkles className="size-[18px] text-violet-400" /> AI Assistant
          </h1>
          <p className="text-sm text-muted-foreground">
            {applianceQuery.data
              ? `Asking about ${applianceQuery.data.name}`
              : "Ask anything about your homes and appliances"}
          </p>
        </div>

        <ScrollArea className="min-h-0 flex-1 px-5 py-5">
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
