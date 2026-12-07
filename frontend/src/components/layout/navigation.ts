import {
  BarChart3,
  BookOpen,
  Bot,
  Building2,
  ClipboardList,
  GraduationCap,
  LayoutDashboard,
  Settings,
  ShieldCheck,
  Users,
  Wallet,
} from "lucide-react";
import type { Role } from "../../types";
const staff: Role[] = ["admin", "trainer", "auditor"];
export const navigation = [
  {
    path: "/dashboard",
    label: "Overview",
    icon: LayoutDashboard,
    roles: staff,
  },
  { path: "/campaigns", label: "Campaigns", icon: ShieldCheck, roles: staff },
  { path: "/scenarios", label: "Scenarios", icon: BookOpen, roles: staff },
  {
    path: "/policies",
    label: "Policy library",
    icon: ClipboardList,
    roles: staff,
  },
  {
    path: "/targets",
    label: "Participants",
    icon: GraduationCap,
    roles: staff,
  },
  {
    path: "/reports",
    label: "Learning outcomes",
    icon: BarChart3,
    roles: staff,
  },
  {
    path: "/detector",
    label: "Offline detector",
    icon: ShieldCheck,
    roles: staff,
  },
  {
    path: "/learn",
    label: "My learning",
    icon: GraduationCap,
    roles: ["participant"] as Role[],
  },
  {
    path: "/organization",
    label: "Organization",
    icon: Building2,
    roles: staff,
  },
  {
    path: "/users",
    label: "Team & roles",
    icon: Users,
    roles: ["admin"] as Role[],
  },
  { path: "/audit", label: "Audit history", icon: ClipboardList, roles: staff },
  { path: "/usage", label: "Usage & costs", icon: Wallet, roles: staff },
  {
    path: "/ai-assistant",
    label: "Trainer AI",
    icon: Bot,
    roles: ["admin", "trainer"] as Role[],
  },
  {
    path: "/settings",
    label: "Account settings",
    icon: Settings,
    roles: [...staff, "participant"] as Role[],
  },
];
