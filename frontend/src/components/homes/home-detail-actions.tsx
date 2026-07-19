"use client";

import { useRouter } from "next/navigation";
import { Pencil, Trash2 } from "lucide-react";
import type { Home } from "@/lib/api/types";
import { Button } from "@/components/ui/button";
import { AddHomeDialog } from "@/components/dialogs/add-home-dialog";
import { DeleteConfirmDialog } from "@/components/shared/delete-confirm-dialog";
import { useDeleteHome } from "@/lib/hooks/use-homes";

export function HomeDetailActions({ home }: { home: Home }) {
  const router = useRouter();
  const deleteHome = useDeleteHome();

  return (
    <div className="flex items-center gap-2">
      <AddHomeDialog
        mode="edit"
        homeId={home.id}
        defaultValues={{ name: home.name, address: home.address }}
        trigger={
          <Button variant="secondary" className="gap-1.5">
            <Pencil className="size-3.5" /> Edit
          </Button>
        }
      />
      <DeleteConfirmDialog
        itemName={home.name}
        itemType="home"
        onConfirm={async () => {
          await deleteHome.mutateAsync(home.id);
          router.push("/homes");
        }}
        trigger={
          <Button variant="outline" className="gap-1.5 text-rose-400 hover:text-rose-400">
            <Trash2 className="size-3.5" /> Delete
          </Button>
        }
      />
    </div>
  );
}
