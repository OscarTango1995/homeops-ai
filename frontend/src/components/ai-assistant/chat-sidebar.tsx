"use client";

import { MessageSquarePlus, MessageSquareText, Sparkles, Trash2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { DeleteConfirmDialog } from "@/components/shared/delete-confirm-dialog";
import { cn } from "@/lib/utils";
import { useConversations, useDeleteConversation } from "@/lib/hooks/use-chat";

export function ChatSidebar({
  activeConversationId,
  onNewChat,
  onSelectConversation,
}: {
  activeConversationId: string | null;
  onNewChat: () => void;
  onSelectConversation: (id: string) => void;
}) {
  const conversations = useConversations();
  const deleteConversation = useDeleteConversation();

  return (
    <div className="flex h-full min-h-0 flex-col">
      <div className="p-3">
        <Button variant="secondary" className="w-full justify-start gap-2" onClick={onNewChat}>
          <MessageSquarePlus className="size-4" /> New Chat
        </Button>
      </div>

      {conversations.isLoading ? (
        <div className="flex flex-1 items-center justify-center px-6 text-center text-xs text-muted-foreground">
          Loading conversations...
        </div>
      ) : conversations.data && conversations.data.length > 0 ? (
        <ScrollArea className="min-h-0 flex-1 px-2">
          <div className="flex flex-col gap-1 pb-3">
            {conversations.data.map((conversation) => (
              <div
                key={conversation.id}
                className={cn(
                  "group/conversation flex items-center gap-1 rounded-lg pr-1 transition-colors hover:bg-accent",
                  activeConversationId === conversation.id && "bg-accent",
                )}
              >
                <button
                  onClick={() => onSelectConversation(conversation.id)}
                  className={cn(
                    "flex min-w-0 flex-1 items-center gap-2 px-3 py-2 text-left text-sm",
                    activeConversationId === conversation.id ? "text-foreground" : "text-muted-foreground",
                  )}
                >
                  <MessageSquareText className="size-3.5 shrink-0" />
                  <span className="truncate">{conversation.title || "New conversation"}</span>
                </button>
                <DeleteConfirmDialog
                  itemName={conversation.title || "This conversation"}
                  itemType="conversation"
                  onConfirm={async () => {
                    await deleteConversation.mutateAsync(conversation.id);
                    if (conversation.id === activeConversationId) {
                      onNewChat();
                    }
                  }}
                  trigger={
                    <Button
                      variant="ghost"
                      size="icon"
                      className="size-7 shrink-0 text-muted-foreground opacity-0 group-hover/conversation:opacity-100 hover:text-rose-400"
                    >
                      <Trash2 className="size-3.5" />
                    </Button>
                  }
                />
              </div>
            ))}
          </div>
        </ScrollArea>
      ) : (
        <div className="flex flex-1 flex-col items-center justify-center gap-2 px-6 text-center">
          <Sparkles className="size-5 text-muted-foreground/50" />
          <p className="text-xs text-muted-foreground">No conversations yet — start a new chat.</p>
        </div>
      )}
    </div>
  );
}