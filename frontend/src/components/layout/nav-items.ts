import type { LucideIcon } from "lucide-react";
import {
  LayoutDashboard,
  Home,
  DoorOpen,
  Refrigerator,
  FileText,
  Wrench,
  Sparkles,
  Workflow,
  Settings,
} from "lucide-react";

export interface NavItem {
  label: string;
  href: string;
  icon: LucideIcon;
}

export const navItems: NavItem[] = [
  { label: "Dashboard", href: "/dashboard", icon: LayoutDashboard },
  { label: "Homes", href: "/homes", icon: Home },
  { label: "Rooms", href: "/rooms", icon: DoorOpen },
  { label: "Appliances", href: "/appliances", icon: Refrigerator },
  { label: "Manuals", href: "/manuals", icon: FileText },
  { label: "Maintenance", href: "/maintenance", icon: Wrench },
  { label: "AI Assistant", href: "/ai-assistant", icon: Sparkles },
  { label: "AI Execution", href: "/ai-execution", icon: Workflow },
  { label: "Settings", href: "/settings", icon: Settings },
];
