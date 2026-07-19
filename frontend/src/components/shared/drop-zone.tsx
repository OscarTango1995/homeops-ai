"use client";

import * as React from "react";
import { UploadCloud } from "lucide-react";
import { cn } from "@/lib/utils";

export function DropZone({
  onFileSelected,
}: {
  onFileSelected?: (file: File) => void;
}) {
  const [isDragging, setIsDragging] = React.useState(false);
  const inputRef = React.useRef<HTMLInputElement>(null);

  function handleFiles(files: FileList | null) {
    const file = files?.[0];
    if (file) onFileSelected?.(file);
  }

  return (
    <div
      onDragOver={(e) => {
        e.preventDefault();
        setIsDragging(true);
      }}
      onDragLeave={() => setIsDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setIsDragging(false);
        handleFiles(e.dataTransfer.files);
      }}
      onClick={() => inputRef.current?.click()}
      className={cn(
        "flex cursor-pointer flex-col items-center justify-center gap-2 rounded-xl border-2 border-dashed border-border bg-muted/30 px-6 py-10 text-center transition-colors",
        isDragging && "border-violet-500 bg-violet-500/5"
      )}
    >
      <div className="flex size-11 items-center justify-center rounded-full bg-gradient-to-br from-violet-500/15 to-indigo-500/5 text-violet-400">
        <UploadCloud className="size-5" />
      </div>
      <p className="text-sm font-medium">
        Drag &amp; drop a PDF, or{" "}
        <span className="text-violet-400 underline underline-offset-2">browse</span>
      </p>
      <p className="text-xs text-muted-foreground">PDF up to 25MB</p>
      <input
        ref={inputRef}
        type="file"
        accept="application/pdf"
        className="hidden"
        onChange={(e) => handleFiles(e.target.files)}
      />
    </div>
  );
}
