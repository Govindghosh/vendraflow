"use client";

import React, { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Activity,
  BookOpen,
  Building2,
  ClipboardList,
  FileCheck2,
  GitBranch,
  LayoutDashboard,
  Menu,
  Users,
  X,
} from "lucide-react";

import { APP_ROUTES } from "@/lib/constants";
import { FRONTEND_ENV } from "@/lib/env";

const NAV_ITEMS = [
  { href: APP_ROUTES.DASHBOARD, label: "Dashboard", icon: LayoutDashboard },
  { href: APP_ROUTES.PURCHASE_REQUESTS, label: "Purchase Requests", icon: ClipboardList },
  { href: APP_ROUTES.SUPPLIERS, label: "Suppliers", icon: Building2 },
  { href: APP_ROUTES.KNOWLEDGE_BASE, label: "Knowledge Base", icon: BookOpen },
  { href: APP_ROUTES.WORKFLOWS, label: "AI Workflows", icon: GitBranch },
  { href: APP_ROUTES.PURCHASE_ORDERS, label: "Purchase Orders", icon: FileCheck2 },
  { href: APP_ROUTES.OBSERVABILITY, label: "AI Observability", icon: Activity },
  { href: APP_ROUTES.TEAM_SETTINGS, label: "Team & Orgs", icon: Users },
];

export function AppShell({
  children,
  topbarRight,
}: {
  children: React.ReactNode;
  topbarRight?: React.ReactNode;
}) {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <div className="flex min-h-screen bg-slate-50 text-slate-900">
      <aside
        className={`fixed inset-y-0 left-0 z-40 w-60 border-r border-slate-200 bg-white transition-transform lg:static lg:translate-x-0 ${
          mobileOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex h-14 items-center justify-between border-b border-slate-200 px-4">
          <Link href={APP_ROUTES.DASHBOARD} className="flex items-center gap-2.5">
            <span className="flex h-7 w-7 items-center justify-center rounded-md bg-teal-700 text-xs font-bold text-white">
              {FRONTEND_ENV.APP_SHORT_CODE}
            </span>
            <span className="text-base font-semibold tracking-tight text-slate-900">
              {FRONTEND_ENV.APP_NAME}
            </span>
          </Link>
          <button
            type="button"
            className="rounded p-1 text-slate-500 lg:hidden"
            onClick={() => setMobileOpen(false)}
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="space-y-1 p-3">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
            return (
              <Link
                key={item.href}
                href={item.href}
                onClick={() => setMobileOpen(false)}
                className={`flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors ${
                  active
                    ? "bg-teal-50 text-teal-800"
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                }`}
              >
                <Icon className={`h-4 w-4 ${active ? "text-teal-700" : "text-slate-500"}`} />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>
      </aside>

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex h-14 items-center justify-between border-b border-slate-200 bg-white px-4 lg:px-6">
          <div className="flex items-center gap-3">
            <button
              type="button"
              className="rounded-md border border-slate-200 p-1.5 text-slate-600 lg:hidden"
              onClick={() => setMobileOpen(true)}
            >
              <Menu className="h-4 w-4" />
            </button>
            <span className="text-xs font-medium uppercase tracking-wider text-slate-500">
              Multi-Tenant AI Procurement Platform
            </span>
          </div>
          <div className="flex items-center gap-3">{topbarRight}</div>
        </header>

        <main className="flex-1 p-4 lg:p-6">{children}</main>
      </div>
    </div>
  );
}
