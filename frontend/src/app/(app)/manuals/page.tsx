"use client";

import { FileText, Trash2 } from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { UploadManualDialog } from "@/components/dialogs/upload-manual-dialog";
import { DeleteConfirmDialog } from "@/components/shared/delete-confirm-dialog";
import { EmptyState } from "@/components/shared/empty-state";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { formatDate } from "@/lib/health";
import { useAllManuals, useDeleteManual } from "@/lib/hooks/use-manuals";

function formatSize(bytes: number) {
  if (bytes >= 1024 * 1024) return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  if (bytes >= 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${bytes} B`;
}

export default function ManualsPage() {
  const manualsResult = useAllManuals();
  const deleteManual = useDeleteManual();
  const manuals = manualsResult.data;

  return (
    <div>
      <PageHeader
        title="Manuals"
        description="Every manual you've uploaded, linked to its appliance."
        actions={<UploadManualDialog />}
      />

      <Card>
        <CardHeader>
          <CardTitle>All Manuals</CardTitle>
          <CardDescription>{manuals.length} documents on file</CardDescription>
        </CardHeader>
        <CardContent className="p-0">
          {manualsResult.isLoading ? (
            <div className="space-y-2 p-4">
              {Array.from({ length: 4 }).map((_, i) => (
                <Skeleton key={i} className="h-10 rounded-lg" />
              ))}
            </div>
          ) : manuals.length === 0 ? (
            <div className="p-6">
              <EmptyState
                icon={FileText}
                title="No manuals yet"
                description="Upload a manual and link it to one of your appliances."
                action={<UploadManualDialog />}
              />
            </div>
          ) : (
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Manual Name</TableHead>
                    <TableHead>Appliance</TableHead>
                    <TableHead>Upload Date</TableHead>
                    <TableHead>File Size</TableHead>
                    <TableHead className="text-right">Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {manuals.map((manual) => (
                    <TableRow key={manual.id}>
                      <TableCell className="max-w-[280px]">
                        <div className="flex items-center gap-2">
                          <FileText className="size-4 shrink-0 text-muted-foreground" />
                          <span className="truncate font-medium">{manual.filename}</span>
                        </div>
                      </TableCell>
                      <TableCell className="text-muted-foreground">{manual.applianceName}</TableCell>
                      <TableCell className="text-muted-foreground">{formatDate(manual.uploaded_at)}</TableCell>
                      <TableCell className="text-muted-foreground">{formatSize(manual.file_size)}</TableCell>
                      <TableCell className="text-right">
                        <DeleteConfirmDialog
                          itemName={manual.filename}
                          itemType="manual"
                          onConfirm={() =>
                            deleteManual.mutateAsync({ id: manual.id, applianceId: manual.appliance_id })
                          }
                          trigger={
                            <Button variant="ghost" size="icon" className="size-8 text-rose-400 hover:text-rose-400">
                              <Trash2 className="size-4" />
                            </Button>
                          }
                        />
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
