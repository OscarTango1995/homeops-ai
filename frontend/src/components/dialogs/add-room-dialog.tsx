"use client";

import * as React from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { toast } from "sonner";
import { DoorOpen, Plus } from "lucide-react";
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
import { useHomes } from "@/lib/hooks/use-homes";
import { useCreateRoom, useUpdateRoom } from "@/lib/hooks/use-rooms";
import { ApiError } from "@/lib/api/client";

const schema = z.object({
  name: z.string().min(1, "Room name is required"),
  homeId: z.string().min(1, "Select a home"),
});

export function AddRoomDialog({
  trigger,
  mode = "create",
  roomId,
  homeId,
  defaultValues,
}: {
  trigger?: React.ReactElement;
  mode?: "create" | "edit";
  roomId?: string;
  /** Fixed home context (e.g. from a home's detail page). Hides the home selector. */
  homeId?: string;
  defaultValues?: { name: string };
}) {
  const [open, setOpen] = React.useState(false);
  const homesQuery = useHomes();
  const createRoom = useCreateRoom();
  const updateRoom = useUpdateRoom();

  const form = useForm<z.infer<typeof schema>>({
    resolver: zodResolver(schema),
    defaultValues: { name: defaultValues?.name ?? "", homeId: homeId ?? "" },
  });

  React.useEffect(() => {
    if (open) form.reset({ name: defaultValues?.name ?? "", homeId: homeId ?? "" });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open]);

  async function onSubmit(values: z.infer<typeof schema>) {
    try {
      if (mode === "edit" && roomId) {
        await updateRoom.mutateAsync({ id: roomId, data: { name: values.name } });
        toast.success(`${values.name} updated`);
      } else {
        await createRoom.mutateAsync({ homeId: values.homeId, data: { name: values.name } });
        toast.success(`${values.name} added`);
      }
      form.reset();
      setOpen(false);
    } catch (error) {
      const message = error instanceof ApiError ? error.message : "Something went wrong.";
      toast.error(mode === "edit" ? "Couldn't update room" : "Couldn't create room", {
        description: message,
      });
    }
  }

  const isSubmitting = createRoom.isPending || updateRoom.isPending;

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger
        render={
          trigger ?? (
            <Button className="gap-2">
              <Plus className="size-4" /> Add Room
            </Button>
          )
        }
      />
      <DialogContent>
        <DialogHeader>
          <div className="flex size-10 items-center justify-center rounded-lg bg-gradient-to-br from-violet-500/15 to-indigo-500/5 text-violet-400">
            <DoorOpen className="size-5" />
          </div>
          <DialogTitle>{mode === "edit" ? "Edit room" : "Add a new room"}</DialogTitle>
          <DialogDescription>
            {mode === "edit" ? "Update this room's name." : "Add a room to start tracking appliances in it."}
          </DialogDescription>
        </DialogHeader>
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
            <FormField
              control={form.control}
              name="name"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Room name</FormLabel>
                  <FormControl>
                    <Input placeholder="e.g. Kitchen" {...field} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
            {!homeId && mode === "create" && (
              <FormField
                control={form.control}
                name="homeId"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Home</FormLabel>
                    <Select onValueChange={field.onChange} value={field.value}>
                      <FormControl>
                        <SelectTrigger className="w-full">
                          <SelectValue placeholder="Select a home" />
                        </SelectTrigger>
                      </FormControl>
                      <SelectContent>
                        {(homesQuery.data ?? []).map((home) => (
                          <SelectItem key={home.id} value={home.id}>
                            {home.name}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                    <FormMessage />
                  </FormItem>
                )}
              />
            )}
            <DialogFooter>
              <DialogClose render={<Button type="button" variant="outline" />}>Cancel</DialogClose>
              <Button type="submit" disabled={isSubmitting}>
                {isSubmitting ? "Saving..." : mode === "edit" ? "Save Changes" : "Add Room"}
              </Button>
            </DialogFooter>
          </form>
        </Form>
      </DialogContent>
    </Dialog>
  );
}
