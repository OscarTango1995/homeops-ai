"use client";

import * as React from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { toast } from "sonner";
import { Home, Plus } from "lucide-react";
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
import { useCreateHome, useUpdateHome } from "@/lib/hooks/use-homes";
import { ApiError } from "@/lib/api/client";

const schema = z.object({
  name: z.string().min(2, "Home name is required"),
  address: z.string().min(4, "Address is required"),
});

export function AddHomeDialog({
  trigger,
  mode = "create",
  homeId,
  defaultValues,
}: {
  trigger?: React.ReactElement;
  mode?: "create" | "edit";
  homeId?: string;
  defaultValues?: z.infer<typeof schema>;
}) {
  const [open, setOpen] = React.useState(false);
  const createHome = useCreateHome();
  const updateHome = useUpdateHome();
  const form = useForm<z.infer<typeof schema>>({
    resolver: zodResolver(schema),
    defaultValues: defaultValues ?? { name: "", address: "" },
  });

  React.useEffect(() => {
    if (open) form.reset(defaultValues ?? { name: "", address: "" });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open]);

  async function onSubmit(values: z.infer<typeof schema>) {
    try {
      if (mode === "edit" && homeId) {
        await updateHome.mutateAsync({ id: homeId, data: values });
        toast.success(`${values.name} updated`, { description: "Your changes have been saved." });
      } else {
        await createHome.mutateAsync(values);
        toast.success(`${values.name} added`, {
          description: "Your new home is ready to set up rooms and appliances.",
        });
      }
      form.reset();
      setOpen(false);
    } catch (error) {
      const message = error instanceof ApiError ? error.message : "Something went wrong.";
      toast.error(mode === "edit" ? "Couldn't update home" : "Couldn't create home", {
        description: message,
      });
    }
  }

  const isSubmitting = createHome.isPending || updateHome.isPending;

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger
        render={
          trigger ?? (
            <Button className="gap-2">
              <Plus className="size-4" /> Add Home
            </Button>
          )
        }
      />
      <DialogContent>
        <DialogHeader>
          <div className="flex size-10 items-center justify-center rounded-lg bg-gradient-to-br from-violet-500/15 to-indigo-500/5 text-violet-400">
            <Home className="size-5" />
          </div>
          <DialogTitle>{mode === "edit" ? "Edit home" : "Add a new home"}</DialogTitle>
          <DialogDescription>
            {mode === "edit"
              ? "Update this home's name and address."
              : "Give your home a name and address to start tracking rooms and appliances."}
          </DialogDescription>
        </DialogHeader>
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
            <FormField
              control={form.control}
              name="name"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Home name</FormLabel>
                  <FormControl>
                    <Input placeholder="e.g. Maple Street House" {...field} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="address"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Address</FormLabel>
                  <FormControl>
                    <Input placeholder="214 Maple Street, Austin, TX" {...field} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
            <DialogFooter>
              <DialogClose render={<Button type="button" variant="outline" />}>
                Cancel
              </DialogClose>
              <Button type="submit" disabled={isSubmitting}>
                {isSubmitting ? "Saving..." : mode === "edit" ? "Save Changes" : "Create Home"}
              </Button>
            </DialogFooter>
          </form>
        </Form>
      </DialogContent>
    </Dialog>
  );
}
