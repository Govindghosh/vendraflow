"use client";

import React, { useState } from "react";
import { KeyRound, ShieldCheck, Users } from "lucide-react";

import { Card, ErrorBanner, StatusBadge } from "@/components/ui";
import { ApiClientError } from "@/lib/api-client";
import { useAuth } from "@/lib/auth-context";

const DEMO_ACCOUNTS = [
  {
    group: "Global Platform",
    accounts: [
      {
        label: "Super Admin",
        name: "Aarav Mehta",
        email: "superadmin@vendraflow.demo",
        role: "super_admin",
      },
    ],
  },
  {
    group: "Apex Manufacturing Corp",
    accounts: [
      { label: "Org Admin", name: "Riya Kapoor", email: "admin@apex.demo", role: "org_admin" },
      {
        label: "Procurement Manager",
        name: "Vikram Nair",
        email: "manager@apex.demo",
        role: "procurement_manager",
      },
      { label: "Approver", name: "Neha Deshmukh", email: "approver@apex.demo", role: "approver" },
      { label: "Employee", name: "Rohan Kulkarni", email: "employee@apex.demo", role: "employee" },
    ],
  },
  {
    group: "Nova Industrial Systems (Tenant Isolation Check)",
    accounts: [
      { label: "Org Admin", name: "Meera Joshi", email: "admin@nova.demo", role: "org_admin" },
      {
        label: "Procurement Manager",
        name: "Arjun Bansal",
        email: "manager@nova.demo",
        role: "procurement_manager",
      },
      { label: "Approver", name: "Divya Menon", email: "approver@nova.demo", role: "approver" },
      { label: "Employee", name: "Siddharth Bose", email: "employee@nova.demo", role: "employee" },
    ],
  },
];

export default function LoginPage() {
  const { login } = useAuth();
  const [email, setEmail] = useState("manager@apex.demo");
  const [password, setPassword] = useState("VendraDemo!2026");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await login(email, password);
    } catch (err) {
      if (err instanceof ApiClientError) {
        setError(err.message);
      } else {
        setError("Unable to reach authentication server.");
      }
    } finally {
      setSubmitting(false);
    }
  }

  async function handleQuickSwitch(demoEmail: string) {
    setError(null);
    setEmail(demoEmail);
    setPassword("VendraDemo!2026");
    setSubmitting(true);
    try {
      await login(demoEmail, "VendraDemo!2026");
    } catch (err) {
      if (err instanceof ApiClientError) {
        setError(err.message);
      } else {
        setError("Unable to sign in with demo account. Ensure demo seed has been run.");
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="min-h-screen bg-slate-50 px-4 py-10">
      <div className="mx-auto grid max-w-5xl gap-6 lg:grid-cols-12">
        <div className="lg:col-span-5">
          <Card className="p-6">
            <div className="flex items-center gap-2.5">
              <span className="flex h-8 w-8 items-center justify-center rounded-md bg-teal-700 text-xs font-bold text-white">
                VF
              </span>
              <div>
                <h1 className="text-lg font-semibold text-slate-900">VendraFlow Sign In</h1>
                <p className="text-xs text-slate-500">Multi-Tenant AI Procurement Platform</p>
              </div>
            </div>

            {error ? (
              <div className="mt-4">
                <ErrorBanner message={error} />
              </div>
            ) : null}

            <form onSubmit={handleSubmit} className="mt-6 space-y-4">
              <div>
                <label className="block text-xs font-medium uppercase tracking-wider text-slate-600">
                  Work Email
                </label>
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-teal-700 focus:outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-medium uppercase tracking-wider text-slate-600">
                  Password
                </label>
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-teal-700 focus:outline-none"
                />
              </div>

              <button
                type="submit"
                disabled={submitting}
                className="flex w-full items-center justify-center gap-2 rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800 disabled:opacity-60"
              >
                <KeyRound className="h-4 w-4" />
                {submitting ? "Signing in..." : "Sign In"}
              </button>
            </form>

            <div className="mt-6 flex items-center gap-2 rounded-md border border-slate-200 bg-slate-50 p-3 text-xs text-slate-600">
              <ShieldCheck className="h-4 w-4 shrink-0 text-teal-700" />
              <span>
                Tenant scope and RBAC permissions are enforced strictly from your signed JWT.
              </span>
            </div>
          </Card>
        </div>

        <div className="lg:col-span-7">
          <Card className="p-6">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Users className="h-4 w-4 text-teal-700" />
                <h2 className="text-sm font-semibold text-slate-900">
                  Quick Demo Role Switcher
                </h2>
              </div>
              <StatusBadge label="Password: VendraDemo!2026" tone="neutral" />
            </div>
            <p className="mt-1 text-xs text-slate-500">
              One-click login across organizations and all 5 RBAC roles to verify permissions and
              tenant isolation.
            </p>

            <div className="mt-4 space-y-5">
              {DEMO_ACCOUNTS.map((section) => (
                <div key={section.group}>
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    {section.group}
                  </h3>
                  <div className="mt-2 grid gap-2 sm:grid-cols-2">
                    {section.accounts.map((acc) => (
                      <button
                        key={acc.email}
                        type="button"
                        disabled={submitting}
                        onClick={() => void handleQuickSwitch(acc.email)}
                        className="flex items-center justify-between rounded-md border border-slate-200 bg-white px-3 py-2 text-left transition-colors hover:border-teal-600 hover:bg-teal-50/40 disabled:opacity-60"
                      >
                        <div className="min-w-0">
                          <div className="truncate text-xs font-semibold text-slate-900">
                            {acc.name}
                          </div>
                          <div className="truncate text-xs text-slate-500">{acc.email}</div>
                        </div>
                        <StatusBadge label={acc.label} tone="accent" />
                      </button>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
}
