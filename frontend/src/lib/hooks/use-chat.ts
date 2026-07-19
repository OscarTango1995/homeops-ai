import { useMutation } from "@tanstack/react-query";
import { api } from "@/lib/api/client";
import type { ChatRequest, ChatResponse } from "@/lib/api/types";

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: string;
}

export function useSendChatMessage() {
  return useMutation({
    mutationFn: (message: string) => api.post<ChatResponse>("/chat", { message } satisfies ChatRequest),
  });
}
