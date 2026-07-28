"use client";

import * as React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { AnimatePresence, motion } from "framer-motion";
import { Maximize2, MessageCircle, Sparkles, X } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { ChatInput } from "@/components/ai-assistant/chat-input";
import { ChatMessageBubble, TypingIndicator } from "@/components/ai-assistant/chat-message";
import { useSendChatMessage, type ChatMessage } from "@/lib/hooks/use-chat";
import { ApiError } from "@/lib/api/client";

const SUGGESTED_PROMPTS = [
  "My washing machine is making noise.",
  "What maintenance is due this month?",
  "How healthy is my home?",
];

export function ChatWidget() {
  const pathname = usePathname();
  const [open, setOpen] = React.useState(false);
  const [conversationId, setConversationId] = React.useState<string | null>(null);
  const [messages, setMessages] = React.useState<ChatMessage[]>([]);
  const sendMessage = useSendChatMessage();
  const scrollRef = React.useRef<HTMLDivElement>(null);
  const messageIdRef = React.useRef(0);

  function nextMessageId() {
    messageIdRef.current += 1;
    return `msg-${messageIdRef.current}`;
  }

  React.useEffect(() => {
    if (open) scrollRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sendMessage.isPending, open]);

  // Hide on the full assistant page to avoid two chat UIs stacked on top of each other.
  if (pathname?.startsWith("/ai-assistant")) return null;

  async function handleSend(content: string, file?: File | null) {
    const userMessage: ChatMessage = {
      id: nextMessageId(),
      role: "user",
      content: file ? `${content}\n\n📎 ${file.name}` : content,
      timestamp: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMessage]);

    try {
      const result = await sendMessage.mutateAsync({ message: content, conversationId, file });
      setConversationId(result.conversation_id);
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
    <>
      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, y: 16, scale: 0.96 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 16, scale: 0.96 }}
            transition={{ duration: 0.18, ease: "easeOut" }}
            className="fixed bottom-24 right-6 z-50 flex h-[min(560px,calc(100dvh-8rem))] w-[min(380px,calc(100vw-3rem))] flex-col overflow-hidden rounded-2xl border border-border bg-card shadow-2xl md:right-8"
          >
            <div className="flex items-center justify-between border-b border-border px-4 py-3">
              <div className="flex items-center gap-2">
                <div className="flex size-8 items-center justify-center rounded-full bg-gradient-to-br from-violet-500/20 to-indigo-500/10">
                  <Sparkles className="size-4 text-violet-400" />
                </div>
                <div>
                  <p className="text-sm leading-none font-semibold">AI Assistant</p>
                  <p className="mt-1 text-[11px] text-muted-foreground">Ask about your home</p>
                </div>
              </div>
              <div className="flex items-center gap-1">
                <Button
                  variant="ghost"
                  size="icon-sm"
                  nativeButton={false}
                  render={<Link href="/ai-assistant" aria-label="Open full assistant" />}
                >
                  <Maximize2 className="size-3.5" />
                </Button>
                <Button
                  variant="ghost"
                  size="icon-sm"
                  onClick={() => setOpen(false)}
                  aria-label="Close chat"
                >
                  <X className="size-3.5" />
                </Button>
              </div>
            </div>

            <ScrollArea className="min-h-0 flex-1 px-4 py-4">
              {showWelcome ? (
                <div className="flex h-full flex-col items-center justify-center gap-4 py-6 text-center">
                  <Sparkles className="size-6 text-violet-400" />
                  <p className="text-sm text-muted-foreground">
                    Ask about appliances, manuals, maintenance, or your home health.
                  </p>
                  <div className="flex w-full flex-col gap-2">
                    {SUGGESTED_PROMPTS.map((prompt) => (
                      <button
                        key={prompt}
                        onClick={() => handleSend(prompt)}
                        className="rounded-xl border border-border bg-background px-3 py-2 text-left text-xs transition-colors hover:border-violet-500/40 hover:bg-accent"
                      >
                        {prompt}
                      </button>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="space-y-4">
                  {messages.map((message) => (
                    <ChatMessageBubble key={message.id} message={message} />
                  ))}
                  {sendMessage.isPending && <TypingIndicator />}
                  <div ref={scrollRef} />
                </div>
              )}
            </ScrollArea>

            <div className="p-3 pt-0">
              <ChatInput onSend={handleSend} disabled={sendMessage.isPending} />
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      <Button
        size="icon"
        onClick={() => setOpen((prev) => !prev)}
        aria-label={open ? "Close AI Assistant" : "Open AI Assistant"}
        className="fixed right-6 bottom-6 z-50 size-14 rounded-full bg-gradient-to-br from-violet-600 to-indigo-600 text-white shadow-xl shadow-violet-500/30 hover:from-violet-500 hover:to-indigo-500 md:right-8"
      >
        <AnimatePresence mode="wait" initial={false}>
          <motion.span
            key={open ? "close" : "open"}
            initial={{ opacity: 0, rotate: -45 }}
            animate={{ opacity: 1, rotate: 0 }}
            exit={{ opacity: 0, rotate: 45 }}
            transition={{ duration: 0.15 }}
            className="flex"
          >
            {open ? <X className="size-6" /> : <MessageCircle className="size-6" />}
          </motion.span>
        </AnimatePresence>
      </Button>
    </>
  );
}
