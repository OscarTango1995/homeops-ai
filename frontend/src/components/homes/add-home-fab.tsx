"use client";

import { Plus } from "lucide-react";
import { Button } from "@/components/ui/button";
import { AddHomeDialog } from "@/components/dialogs/add-home-dialog";

export function AddHomeFab() {
  return (
    <AddHomeDialog
      trigger={
        <Button
          size="icon"
          className="fixed bottom-8 right-8 size-14 rounded-full shadow-xl shadow-violet-500/30"
        >
          <Plus className="size-6" />
        </Button>
      }
    />
  );
}
