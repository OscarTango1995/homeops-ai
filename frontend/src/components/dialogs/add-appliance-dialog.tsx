"use client";

import * as React from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { toast } from "sonner";
import { Plus, Refrigerator } from "lucide-react";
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
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { useAllRooms } from "@/lib/hooks/use-rooms";
import { useCreateAppliance, useUpdateAppliance } from "@/lib/hooks/use-appliances";
import { ApiError } from "@/lib/api/client";

const schema = z.object({
  name: z.string().min(2, "Appliance name is required"),
  applianceType: z.string().optional(),
  brand: z.string().optional(),
  model: z.string().optional(),
  roomId: z.string().min(1, "Select a room"),
  purchaseDate: z.string().optional(),
  warrantyExpirationDate: z.string().optional(),
});

type FormValues = z.infer<typeof schema>;

export function AddApplianceDialog({
  trigger,
  mode = "create",
  applianceId,
  roomId,
  defaultValues,
}: {
  trigger?: React.ReactElement;
  mode?: "create" | "edit";
  applianceId?: string;
  /** Fixed room context (e.g. from a room's page). Defaults the room field. */
  roomId?: string;
  defaultValues?: Partial<FormValues>;
}) {
  const [open, setOpen] = React.useState(false);
  const roomsResult = useAllRooms();
  const createAppliance = useCreateAppliance();
  const updateAppliance = useUpdateAppliance();

  const emptyValues: FormValues = {
    name: "",
    applianceType: "",
    brand: "",
    model: "",
    roomId: roomId ?? "",
    purchaseDate: "",
    warrantyExpirationDate: "",
  };

  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { ...emptyValues, ...defaultValues },
  });

  React.useEffect(() => {
    if (open) form.reset({ ...emptyValues, ...defaultValues });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open]);

  async function onSubmit(values: FormValues) {
    const payload = {
      name: values.name,
      appliance_type: values.applianceType || null,
      brand: values.brand || null,
      model: values.model || null,
      purchase_date: values.purchaseDate ? new Date(values.purchaseDate).toISOString() : null,
      warranty_expiration_date: values.warrantyExpirationDate
        ? new Date(values.warrantyExpirationDate).toISOString()
        : null,
    };
    try {
      if (mode === "edit" && applianceId) {
        await updateAppliance.mutateAsync({ id: applianceId, data: payload });
        toast.success(`${values.name} updated`);
      } else {
        await createAppliance.mutateAsync({ roomId: values.roomId, data: payload });
        toast.success(`${values.name} added`, {
          description: "You can now upload a manual or schedule maintenance for it.",
        });
      }
      form.reset();
      setOpen(false);
    } catch (error) {
      const message = error instanceof ApiError ? error.message : "Something went wrong.";
      toast.error(mode === "edit" ? "Couldn't update appliance" : "Couldn't create appliance", {
        description: message,
      });
    }
  }

  const isSubmitting = createAppliance.isPending || updateAppliance.isPending;

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger
        render={
          trigger ?? (
            <Button className="gap-2">
              <Plus className="size-4" /> Add Appliance
            </Button>
          )
        }
      />
      <DialogContent>
        <DialogHeader>
          <div className="flex size-10 items-center justify-center rounded-lg bg-gradient-to-br from-violet-500/15 to-indigo-500/5 text-violet-400">
            <Refrigerator className="size-5" />
          </div>
          <DialogTitle>{mode === "edit" ? "Edit appliance" : "Add a new appliance"}</DialogTitle>
          <DialogDescription>
            Track warranty, manuals, and maintenance for this appliance.
          </DialogDescription>
        </DialogHeader>
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
            <FormField
              control={form.control}
              name="name"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Appliance name</FormLabel>
                  <FormControl>
                    <Input placeholder="e.g. Refrigerator" {...field} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="applianceType"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Type</FormLabel>
                  <FormControl>
                    <Input placeholder="e.g. Refrigerator" {...field} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
            <div className="grid grid-cols-2 gap-4">
              <FormField
                control={form.control}
                name="brand"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Brand</FormLabel>
                    <FormControl>
                      <Input placeholder="Samsung" {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="model"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Model</FormLabel>
                    <FormControl>
                      <Input placeholder="RF28T5001SR" {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
            </div>
            <FormField
              control={form.control}
              name="roomId"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Room</FormLabel>
                  <Select onValueChange={field.onChange} value={field.value}>
                    <FormControl>
                      <SelectTrigger className="w-full">
                        <SelectValue placeholder="Select a room" />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContent>
                      {roomsResult.data.map((room) => (
                        <SelectItem key={room.id} value={room.id}>
                          {room.name} — {room.homeName}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  <FormMessage />
                </FormItem>
              )}
            />
            <div className="grid grid-cols-2 gap-4">
              <FormField
                control={form.control}
                name="purchaseDate"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Purchase date</FormLabel>
                    <FormControl>
                      <Input type="date" {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="warrantyExpirationDate"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Warranty expires</FormLabel>
                    <FormControl>
                      <Input type="date" {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
            </div>
            <DialogFooter>
              <DialogClose render={<Button type="button" variant="outline" />}>
                Cancel
              </DialogClose>
              <Button type="submit" disabled={isSubmitting}>
                {isSubmitting ? "Saving..." : mode === "edit" ? "Save Changes" : "Add Appliance"}
              </Button>
            </DialogFooter>
          </form>
        </Form>
      </DialogContent>
    </Dialog>
  );
}
