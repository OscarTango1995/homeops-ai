"use client";

import * as React from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { toast } from "sonner";
import { CalendarClock, Plus } from "lucide-react";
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
import { Textarea } from "@/components/ui/textarea";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { useAllAppliances } from "@/lib/hooks/use-appliances";
import { useCreateMaintenanceRecord } from "@/lib/hooks/use-maintenance";
import { ApiError } from "@/lib/api/client";

const schema = z.object({
  applianceId: z.string().min(1, "Select an appliance"),
  maintenanceType: z.string().min(1, "Describe the type of maintenance"),
  nextDueDate: z.string().min(1, "Date is required"),
  cost: z.string().optional(),
  description: z.string().optional(),
});

type FormValues = z.infer<typeof schema>;

export function ScheduleMaintenanceDialog({
  trigger,
  defaultApplianceId,
}: {
  trigger?: React.ReactElement;
  defaultApplianceId?: string;
}) {
  const [open, setOpen] = React.useState(false);
  const appliancesResult = useAllAppliances();
  const createRecord = useCreateMaintenanceRecord();

  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      applianceId: defaultApplianceId ?? "",
      maintenanceType: "",
      nextDueDate: "",
      cost: "",
      description: "",
    },
  });

  async function onSubmit(values: FormValues) {
    const appliance = appliancesResult.data.find((a) => a.id === values.applianceId);
    try {
      await createRecord.mutateAsync({
        applianceId: values.applianceId,
        data: {
          maintenance_type: values.maintenanceType,
          description: values.description || null,
          cost: values.cost ? Number(values.cost) : null,
          next_due_date: new Date(values.nextDueDate).toISOString(),
        },
      });
      toast.success("Maintenance scheduled", {
        description: `${appliance?.name ?? "Appliance"} — ${values.maintenanceType}`,
      });
      form.reset();
      setOpen(false);
    } catch (error) {
      const message = error instanceof ApiError ? error.message : "Something went wrong.";
      toast.error("Couldn't schedule maintenance", { description: message });
    }
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger
        render={
          trigger ?? (
            <Button className="gap-2">
              <Plus className="size-4" /> Schedule Maintenance
            </Button>
          )
        }
      />
      <DialogContent>
        <DialogHeader>
          <div className="flex size-10 items-center justify-center rounded-lg bg-gradient-to-br from-violet-500/15 to-indigo-500/5 text-violet-400">
            <CalendarClock className="size-5" />
          </div>
          <DialogTitle>Schedule maintenance</DialogTitle>
          <DialogDescription>
            Add an upcoming maintenance task for one of your appliances.
          </DialogDescription>
        </DialogHeader>
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
            <FormField
              control={form.control}
              name="applianceId"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Appliance</FormLabel>
                  <Select onValueChange={field.onChange} value={field.value}>
                    <FormControl>
                      <SelectTrigger className="w-full">
                        <SelectValue placeholder="Select an appliance" />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContent>
                      {appliancesResult.data.map((a) => (
                        <SelectItem key={a.id} value={a.id}>
                          {a.name} — {a.homeName}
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
                name="maintenanceType"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Type</FormLabel>
                    <FormControl>
                      <Input placeholder="e.g. Filter replacement" {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="nextDueDate"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Due date</FormLabel>
                    <FormControl>
                      <Input type="date" {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
            </div>
            <FormField
              control={form.control}
              name="cost"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Estimated cost (optional)</FormLabel>
                  <FormControl>
                    <Input type="number" step="0.01" placeholder="0.00" {...field} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="description"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Description</FormLabel>
                  <FormControl>
                    <Textarea
                      placeholder="e.g. Replace water filter and inspect seals"
                      {...field}
                    />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
            <DialogFooter>
              <DialogClose render={<Button type="button" variant="outline" />}>
                Cancel
              </DialogClose>
              <Button type="submit" disabled={createRecord.isPending}>
                {createRecord.isPending ? "Scheduling..." : "Schedule"}
              </Button>
            </DialogFooter>
          </form>
        </Form>
      </DialogContent>
    </Dialog>
  );
}
