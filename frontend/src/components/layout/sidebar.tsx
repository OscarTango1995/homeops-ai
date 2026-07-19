"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion } from "framer-motion";
import { ChevronsLeft, ChevronsRight, HousePlug, X } from "lucide-react";
import { cn } from "@/lib/utils";
import { navItems } from "@/components/layout/nav-items";
import { useSidebar } from "@/components/layout/sidebar-context";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/components/ui/tooltip";
import { Button } from "@/components/ui/button";
import { useHomes } from "@/lib/hooks/use-homes";
import { useAllAppliances } from "@/lib/hooks/use-appliances";
import { warrantyCoveragePercent } from "@/lib/derive";

function SidebarContent() {
  const pathname = usePathname();
  const { collapsed, setMobileOpen } = useSidebar();
  const homesQuery = useHomes();
  const appliancesResult = useAllAppliances();
  const homeCount = homesQuery.data?.length ?? 0;
  const coverage = warrantyCoveragePercent(appliancesResult.data);

  return (
    <div className="flex h-full flex-col">
      <div className="flex h-16 items-center gap-2 px-4">
        <div className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-violet-500 to-indigo-600 text-white shadow-lg shadow-indigo-500/20">
          <HousePlug className="size-5" />
        </div>
        {!collapsed && (
          <span className="truncate text-base font-semibold tracking-tight">
            HomeOps <span className="text-violet-400">AI</span>
          </span>
        )}
        <Button
          variant="ghost"
          size="icon"
          className="ml-auto size-8 md:hidden"
          onClick={() => setMobileOpen(false)}
        >
          <X className="size-4" />
        </Button>
      </div>

      <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-2">
        {navItems.map((item) => {
          const isActive =
            pathname === item.href || pathname.startsWith(item.href + "/");
          const link = (
            <Link
              key={item.href}
              href={item.href}
              onClick={() => setMobileOpen(false)}
              className={cn(
                "group relative flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors",
                isActive
                  ? "bg-sidebar-accent text-sidebar-accent-foreground"
                  : "text-sidebar-foreground/70 hover:bg-sidebar-accent/60 hover:text-sidebar-foreground",
                collapsed && "justify-center px-2"
              )}
            >
              {isActive && (
                <motion.span
                  layoutId="sidebar-active-pill"
                  className="absolute inset-y-1 left-0 w-1 rounded-full bg-gradient-to-b from-violet-400 to-indigo-500"
                  transition={{ type: "spring", stiffness: 400, damping: 32 }}
                />
              )}
              <item.icon className="size-[18px] shrink-0" />
              {!collapsed && <span className="truncate">{item.label}</span>}
            </Link>
          );

          if (collapsed) {
            return (
              <Tooltip key={item.href}>
                <TooltipTrigger render={link} />
                <TooltipContent side="right">{item.label}</TooltipContent>
              </Tooltip>
            );
          }
          return link;
        })}
      </nav>

      <div
        className={cn(
          "mx-3 mb-3 rounded-xl border border-sidebar-border bg-gradient-to-br from-violet-500/10 to-indigo-500/10 p-3",
          collapsed && "hidden"
        )}
      >
        <p className="text-xs font-medium text-sidebar-foreground">
          Warranty Coverage
        </p>
        <p className="mt-1 text-2xl font-semibold text-violet-400">{coverage}%</p>
        <p className="text-xs text-sidebar-foreground/60">
          Across {homeCount} {homeCount === 1 ? "home" : "homes"}
        </p>
      </div>
    </div>
  );
}

export function DesktopSidebar() {
  const { collapsed, toggle } = useSidebar();

  return (
    <motion.aside
      animate={{ width: collapsed ? 76 : 264 }}
      transition={{ type: "spring", stiffness: 300, damping: 32 }}
      className="relative hidden shrink-0 border-r border-sidebar-border bg-sidebar text-sidebar-foreground md:block"
    >
      <SidebarContent />
      <Button
        variant="secondary"
        size="icon"
        onClick={toggle}
        className="absolute -right-3.5 top-16 size-7 rounded-full border border-border shadow-md"
      >
        {collapsed ? (
          <ChevronsRight className="size-3.5" />
        ) : (
          <ChevronsLeft className="size-3.5" />
        )}
      </Button>
    </motion.aside>
  );
}

export function MobileSidebar() {
  const { mobileOpen, setMobileOpen } = useSidebar();

  if (!mobileOpen) return null;

  return (
    <div className="fixed inset-0 z-50 md:hidden">
      <div
        className="absolute inset-0 bg-black/60 backdrop-blur-sm"
        onClick={() => setMobileOpen(false)}
      />
      <motion.div
        initial={{ x: -280 }}
        animate={{ x: 0 }}
        exit={{ x: -280 }}
        transition={{ type: "spring", stiffness: 320, damping: 34 }}
        className="relative h-full w-[264px] border-r border-sidebar-border bg-sidebar text-sidebar-foreground"
      >
        <SidebarContent />
      </motion.div>
    </div>
  );
}
