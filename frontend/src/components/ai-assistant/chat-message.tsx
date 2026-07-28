"use client";

import * as React from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Sparkles } from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { cn } from "@/lib/utils";
import { useAuth } from "@/lib/auth/auth-context";
import { initials } from "@/lib/profile";
import type { ChatMessage } from "@/lib/hooks/use-chat";

export function ChatMessageBubble({ message }: { message: ChatMessage }) {
  const isUser = message.role === "user";
  const { profile } = useAuth();

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}
      className={cn("flex items-start gap-3", isUser && "flex-row-reverse")}
    >
      <Avatar className="mt-0.5 size-8 shrink-0">
        {isUser ? (
          <AvatarFallback className="bg-gradient-to-br from-violet-500 to-indigo-600 text-xs text-white">
            {initials(profile?.name, profile?.email)}
          </AvatarFallback>
        ) : (
          <AvatarFallback className="bg-gradient-to-br from-fuchsia-500/20 to-violet-500/20 text-violet-400">
            <Sparkles className="size-4" />
          </AvatarFallback>
        )}
      </Avatar>
      <div
        className={cn(
          "max-w-[75%] min-w-0 break-words rounded-2xl px-4 py-2.5 text-sm leading-relaxed",
          isUser
            ? "rounded-tr-sm whitespace-pre-wrap bg-gradient-to-br from-violet-600 to-indigo-600 text-white"
            : "rounded-tl-sm border border-border bg-card"
        )}
      >
        {isUser ? (
          message.content
        ) : (
          <div
            className={cn(
              "space-y-2 [&_ol]:list-decimal [&_ul]:list-disc [&_ol]:pl-5 [&_ul]:pl-5",
              "[&_a]:text-violet-400 [&_a]:underline [&_a]:underline-offset-2",
              "[&_code]:rounded [&_code]:bg-muted [&_code]:px-1 [&_code]:py-0.5 [&_code]:text-xs",
              "[&_pre]:overflow-x-auto [&_pre]:rounded-lg [&_pre]:bg-muted [&_pre]:p-3 [&_pre_code]:bg-transparent [&_pre_code]:p-0",
              "[&_strong]:font-semibold [&_h1]:text-base [&_h2]:text-base [&_h3]:text-sm [&_h1]:font-semibold [&_h2]:font-semibold [&_h3]:font-semibold",
              "[&>*:first-child]:mt-0 [&>*:last-child]:mb-0"
            )}
          >
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{message.content}</ReactMarkdown>
          </div>
        )}
      </div>
    </motion.div>
  );
}

const THINKING_LABELS = ["Thinking", "Looking into it", "Working on it", "Almost there"];

export function TypingIndicator() {
  const [labelIndex, setLabelIndex] = React.useState(0);

  React.useEffect(() => {
    const interval = setInterval(() => {
      setLabelIndex((prev) => Math.min(prev + 1, THINKING_LABELS.length - 1));
    }, 2500);
    return () => clearInterval(interval);
  }, []);

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="flex items-start gap-3"
    >
      <Avatar className="mt-0.5 size-8 shrink-0">
        <AvatarFallback className="bg-gradient-to-br from-fuchsia-500/20 to-violet-500/20 text-violet-400">
          <Sparkles className="size-4" />
        </AvatarFallback>
      </Avatar>
      <div className="flex items-center gap-2 rounded-2xl rounded-tl-sm border border-border bg-card px-4 py-3">
        <AnimatePresence mode="wait">
          <motion.span
            key={THINKING_LABELS[labelIndex]}
            initial={{ opacity: 0, y: 4 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -4 }}
            transition={{ duration: 0.2 }}
            className="text-xs font-medium text-muted-foreground"
          >
            {THINKING_LABELS[labelIndex]}
          </motion.span>
        </AnimatePresence>
        <div className="flex items-center gap-1">
          {[0, 1, 2].map((i) => (
            <motion.span
              key={i}
              className="size-1.5 rounded-full bg-muted-foreground"
              animate={{ opacity: [0.3, 1, 0.3] }}
              transition={{ duration: 1.2, repeat: Infinity, delay: i * 0.15 }}
            />
          ))}
        </div>
      </div>
    </motion.div>
  );
}
