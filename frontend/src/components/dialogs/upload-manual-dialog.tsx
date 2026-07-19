"use client";

import * as React from "react";
import { toast } from "sonner";
import { FileUp, Upload } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { DropZone } from "@/components/shared/drop-zone";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { useAllAppliances } from "@/lib/hooks/use-appliances";
import { useCreateManual } from "@/lib/hooks/use-manuals";
import { ApiError } from "@/lib/api/client";

export function UploadManualDialog({
  trigger,
  defaultApplianceId,
}: {
  trigger?: React.ReactElement;
  defaultApplianceId?: string;
}) {
  const [open, setOpen] = React.useState(false);
  const [file, setFile] = React.useState<File | null>(null);
  const [applianceId, setApplianceId] = React.useState(defaultApplianceId ?? "");
  const appliancesResult = useAllAppliances();
  const createManual = useCreateManual();

  React.useEffect(() => {
    if (open) {
      setApplianceId(defaultApplianceId ?? "");
      setFile(null);
    }
  }, [open, defaultApplianceId]);

  async function handleUpload() {
    if (!file || !applianceId) return;
    try {
      // No file-storage backend exists yet, so we register the manual's metadata only.
      await createManual.mutateAsync({
        applianceId,
        data: {
          filename: file.name,
          file_path: `/uploads/${file.name}`,
          file_size: file.size,
        },
      });
      toast.success("Manual uploaded", {
        description: `${file.name} was added to this appliance.`,
      });
      setOpen(false);
    } catch (error) {
      const message = error instanceof ApiError ? error.message : "Something went wrong.";
      toast.error("Couldn't upload manual", { description: message });
    }
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger
        render={
          trigger ?? (
            <Button className="gap-2">
              <Upload className="size-4" /> Upload Manual
            </Button>
          )
        }
      />
      <DialogContent>
        <DialogHeader>
          <div className="flex size-10 items-center justify-center rounded-lg bg-gradient-to-br from-violet-500/15 to-indigo-500/5 text-violet-400">
            <FileUp className="size-5" />
          </div>
          <DialogTitle>Upload a manual</DialogTitle>
          <DialogDescription>
            Attach a manual&apos;s file info to one of your appliances.
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-4">
          <Select value={applianceId} onValueChange={(value) => setApplianceId(value ?? "")}>
            <SelectTrigger className="w-full">
              <SelectValue placeholder="Link to an appliance" />
            </SelectTrigger>
            <SelectContent>
              {appliancesResult.data.map((a) => (
                <SelectItem key={a.id} value={a.id}>
                  {a.name} — {a.homeName}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

          <DropZone onFileSelected={setFile} />
          {file && (
            <p className="text-sm text-muted-foreground">
              Selected: <span className="font-medium text-foreground">{file.name}</span>
            </p>
          )}
        </div>

        <DialogFooter>
          <DialogClose render={<Button type="button" variant="outline" />}>
            Cancel
          </DialogClose>
          <Button onClick={handleUpload} disabled={!file || !applianceId || createManual.isPending}>
            {createManual.isPending ? "Uploading..." : "Upload & Index"}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
