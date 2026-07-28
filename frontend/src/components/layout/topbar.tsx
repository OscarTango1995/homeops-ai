"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { useTheme } from "@/components/providers/theme-provider";
import {
  Bell,
  Menu,
  Moon,
  Search,
  Sun,
  LogOut,
  Settings as SettingsIcon,
  User,
  X,
} from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuGroup,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { useSidebar } from "@/components/layout/sidebar-context";
import { useAuth } from "@/lib/auth/auth-context";
import { initials } from "@/lib/profile";
import { useAllMaintenanceRecords } from "@/lib/hooks/use-maintenance";
import { useReminders, useDismissReminder } from "@/lib/hooks/use-reminders";
import { maintenanceStatus } from "@/lib/derive";
import Link from "next/link";

export function Topbar() {
  const { setMobileOpen } = useSidebar();
  const { theme, setTheme } = useTheme();
  const { profile, logout } = useAuth();
  const router = useRouter();
  const recordsResult = useAllMaintenanceRecords();
  const remindersResult = useReminders();
  const dismissReminder = useDismissReminder();

  const dueSoon = recordsResult.data
    .filter((r) => maintenanceStatus(r) !== "completed")
    .sort(
      (a, b) => new Date(a.next_due_date ?? 0).getTime() - new Date(b.next_due_date ?? 0).getTime()
    )
    .slice(0, 4);

  const activeReminders = (remindersResult.data ?? [])
    .filter((r) => r.status !== "dismissed")
    .sort((a, b) => new Date(a.due_date).getTime() - new Date(b.due_date).getTime())
    .slice(0, 5);

  return (
    <header className="sticky top-0 z-30 flex h-16 items-center gap-3 border-b border-border bg-background/80 px-4 backdrop-blur-md md:px-6">
      <Button
        variant="ghost"
        size="icon"
        className="md:hidden"
        onClick={() => setMobileOpen(true)}
      >
        <Menu className="size-5" />
      </Button>

      <div className="relative w-full max-w-md">
        <Search className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          placeholder="Search homes, appliances, manuals..."
          className="pl-9 bg-muted/40"
        />
      </div>

      <div className="ml-auto flex items-center gap-1.5">
        <Button
          variant="ghost"
          size="icon"
          onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
          aria-label="Toggle dark mode"
        >
          {theme === "dark" ? (
            <Sun className="size-[18px]" />
          ) : (
            <Moon className="size-[18px]" />
          )}
        </Button>

        <DropdownMenu>
          <DropdownMenuTrigger
            render={<Button variant="ghost" size="icon" className="relative" />}
          >
            <Bell className="size-[18px]" />
            {(dueSoon.length > 0 || activeReminders.length > 0) && (
              <span className="absolute right-1.5 top-1.5 size-2 rounded-full bg-violet-500 ring-2 ring-background" />
            )}
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-80">
            <DropdownMenuGroup>
              <DropdownMenuLabel className="flex items-center justify-between">
                Reminders
                <Badge variant="secondary">{activeReminders.length}</Badge>
              </DropdownMenuLabel>
              <DropdownMenuSeparator />
              {activeReminders.length === 0 ? (
                <p className="px-2 py-3 text-sm text-muted-foreground">No reminders set.</p>
              ) : (
                activeReminders.map((reminder) => (
                  <div
                    key={reminder.id}
                    className="flex items-start justify-between gap-2 rounded-md px-1.5 py-1.5 text-sm hover:bg-accent"
                  >
                    <div className="min-w-0">
                      <p className="truncate font-medium">{reminder.title}</p>
                      <p className="text-xs text-muted-foreground">
                        {reminder.status === "sent"
                          ? "Due now"
                          : `Due ${new Date(reminder.due_date).toLocaleDateString()}`}
                      </p>
                    </div>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="size-6 shrink-0 text-muted-foreground hover:text-rose-400"
                      onClick={(e) => {
                        e.stopPropagation();
                        dismissReminder.mutate(reminder.id);
                      }}
                      aria-label="Dismiss reminder"
                    >
                      <X className="size-3.5" />
                    </Button>
                  </div>
                ))
              )}
            </DropdownMenuGroup>

            <DropdownMenuSeparator />

            <DropdownMenuGroup>
              <DropdownMenuLabel className="flex items-center justify-between">
                Maintenance due
                <Badge variant="secondary">{dueSoon.length}</Badge>
              </DropdownMenuLabel>
              <DropdownMenuSeparator />
              {dueSoon.length === 0 ? (
                <p className="px-2 py-3 text-sm text-muted-foreground">You&apos;re all caught up.</p>
              ) : (
                dueSoon.map((item) => (
                  <DropdownMenuItem
                    key={item.id}
                    closeOnClick={false}
                    className="flex-col items-start gap-0.5 py-2"
                    render={<Link href="/maintenance" />}
                  >
                    <span className="text-sm font-medium">{item.applianceName}</span>
                    <span className="text-xs text-muted-foreground line-clamp-1">
                      {item.maintenance_type}
                    </span>
                  </DropdownMenuItem>
                ))
              )}
            </DropdownMenuGroup>
          </DropdownMenuContent>
        </DropdownMenu>

        <DropdownMenu>
          <DropdownMenuTrigger
            render={<Button variant="ghost" className="gap-2 px-1.5 md:px-2" />}
          >
            <Avatar className="size-7">
              <AvatarImage src="" alt="User" />
              <AvatarFallback className="bg-gradient-to-br from-violet-500 to-indigo-600 text-xs text-white">
                {initials(profile?.name, profile?.email)}
              </AvatarFallback>
            </Avatar>
            <span className="hidden text-sm font-medium md:inline">
              {profile?.name ?? profile?.email ?? "Account"}
            </span>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-56">
            <DropdownMenuGroup>
              <DropdownMenuLabel>My Account</DropdownMenuLabel>
              <DropdownMenuSeparator />
              <DropdownMenuItem closeOnClick={false} render={<Link href="/settings" />}>
                <User className="size-4" /> Profile
              </DropdownMenuItem>
              <DropdownMenuItem closeOnClick={false} render={<Link href="/settings" />}>
                <SettingsIcon className="size-4" /> Settings
              </DropdownMenuItem>
              <DropdownMenuSeparator />
              <DropdownMenuItem variant="destructive" onClick={() => { logout(); router.push("/login"); }}>
                <LogOut className="size-4" /> Log out
              </DropdownMenuItem>
            </DropdownMenuGroup>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </header>
  );
}
