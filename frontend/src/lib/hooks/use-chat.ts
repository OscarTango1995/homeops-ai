import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api/client";
import type { ChatResponse, ConversationResponse, MessageResponse } from "@/lib/api/types";

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: string;
}

export const conversationsKey = ["conversations"] as const;
export const conversationMessagesKey = (id: string) => ["conversations", id, "messages"] as const;

export function useConversations() {
  return useQuery({
    queryKey: conversationsKey,
    queryFn: () => api.get<ConversationResponse[]>("/conversations"),
  });
}

export function useConversationMessages(conversationId: string | undefined) {
  return useQuery({
    queryKey: conversationMessagesKey(conversationId ?? ""),
    queryFn: () => api.get<MessageResponse[]>(`/conversations/${conversationId}/messages`),
    enabled: !!conversationId,
  });
}

export function useSendChatMessage() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      message,
      conversationId,
      file,
    }: {
      message: string;
      conversationId: string | null;
      file?: File | null;
    }) => {
      const form = new FormData();
      form.append("message", message);
      if (conversationId) form.append("conversation_id", conversationId);
      if (file) form.append("file", file);
      return api.postMultipart<ChatResponse>("/chat", form);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: conversationsKey });
    },
  });
}

export function useDeleteConversation() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (conversationId: string) => api.delete<void>(`/conversations/${conversationId}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: conversationsKey });
    },
  });
}