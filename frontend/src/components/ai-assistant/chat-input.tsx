"use client";

import * as React from "react";
import { ArrowUp, FileText, Paperclip, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";

export function ChatInput({
  onSend,
  disabled,
}: {
  onSend: (value: string, file?: File | null) => void;
  disabled?: boolean;
}) {
  const [value, setValue] = React.useState("");
  const [file, setFile] = React.useState<File | null>(null);
  const fileInputRef = React.useRef<HTMLInputElement>(null);

  function handleSend() {
    if (disabled) return;
    const trimmed = value.trim();
    const content = trimmed || (file ? "Here's a manual for this appliance." : "");
    if (!content) return;
    onSend(content, file);
    setValue("");
    setFile(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
  }

  return (
    <div className="rounded-2xl border border-border bg-card p-2 shadow-sm">
      {file && (
        <div className="mb-2 flex items-center gap-2 rounded-lg bg-muted/60 px-3 py-1.5 text-xs">
          <FileText className="size-3.5 shrink-0 text-violet-400" />
          <span className="min-w-0 flex-1 truncate">{file.name}</span>
          <button
            type="button"
            onClick={() => {
              setFile(null);
              if (fileInputRef.current) fileInputRef.current.value = "";
            }}
            className="text-muted-foreground hover:text-foreground"
            aria-label="Remove attachment"
          >
            <X className="size-3.5" />
          </button>
        </div>
      )}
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
      <input
        ref={fileInputRef}
        type="file"
        accept="application/pdf"
        className="hidden"
        onChange={(e) => setFile(e.target.files?.[0] ?? null)}
      />
      <div className="flex items-center justify-between px-1 pb-1">
        <Button
          variant="ghost"
          size="icon"
          className="size-8 text-muted-foreground"
          disabled={disabled}
          onClick={() => fileInputRef.current?.click()}
        >
          <Paperclip className="size-4" />
        </Button>
        <Button
          size="icon"
          className="size-8 rounded-full"
          onClick={handleSend}
          disabled={disabled || (!value.trim() && !file)}
        >
          <ArrowUp className="size-4" />
        </Button>
      </div>
    </div>
  );
}
