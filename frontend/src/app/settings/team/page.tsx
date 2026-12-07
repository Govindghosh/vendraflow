"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Building2, Plus, ShieldAlert, Users } from "lucide-react";

import { AuthenticatedShell } from "@/components/layout/AuthenticatedShell";
import { Card, EmptyState, ErrorBanner, StatusBadge, TableSkeleton } from "@/components/ui";
import { ApiClientError } from "@/lib/api-client";
import { createOrganization, createUser, listOrganizations, listUsers, updateUser } from "@/lib/api/admin";
import { useAuth } from "@/lib/auth-context";
import { FRONTEND_ENV } from "@/lib/env";
import type { UserRole } from "@/types/api";
import type { Organization, TeamUser } from "@/types/auth";

export default function TeamSettingsPage() {
  const { user } = useAuth();
  const [users, setUsers] = useState<TeamUser[]>([]);
  const [orgs, setOrgs] = useState<Organization[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showInvite, setShowInvite] = useState(false);
  const [showNewOrg, setShowNewOrg] = useState(false);

  const [inviteEmail, setInviteEmail] = useState("");
  const [inviteName, setInviteName] = useState("");
  const [invitePassword, setInvitePassword] = useState(
    FRONTEND_ENV.ENABLE_DEMO_LOGIN ? FRONTEND_ENV.DEMO_PASSWORD : ""
  );
  const [inviteRole, setInviteRole] = useState<UserRole>("employee");
  const [inviteDept, setInviteDept] = useState("Procurement");

  const [orgName, setOrgName] = useState("");
  const [orgSlug, setOrgSlug] = useState("");
  const [orgIndustry, setOrgIndustry] = useState("Manufacturing");

  const loadData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [usersRes, orgsRes] = await Promise.all([listUsers(), listOrganizations()]);
      setUsers(usersRes.data);
      setOrgs(orgsRes.data);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to load team records.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (user && ["super_admin", "org_admin", "procurement_manager"].includes(user.role)) {
      void loadData();
    } else if (user) {
      setLoading(false);
    }
  }, [user, loadData]);

  async function handleInvite(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      await createUser({
        email: inviteEmail,
        full_name: inviteName,
        password: invitePassword,
        role: inviteRole,
        department: inviteDept,
      });
      setShowInvite(false);
      setInviteEmail("");
      setInviteName("");
      await loadData();
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to create user.");
    }
  }

  async function handleCreateOrg(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      await createOrganization({
        name: orgName,
        slug: orgSlug,
        industry: orgIndustry,
        default_currency: "USD",
      });
      setShowNewOrg(false);
      setOrgName("");
      setOrgSlug("");
      await loadData();
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to create organization.");
    }
  }

  async function handleToggleActive(target: TeamUser) {
    try {
      await updateUser(target.id, { is_active: !target.is_active });
      await loadData();
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to update user.");
    }
  }

  const canManageTeam = user?.role === "super_admin" || user?.role === "org_admin";
  const canViewTeam =
    canManageTeam || user?.role === "procurement_manager";

  return (
    <AuthenticatedShell>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
              Team & Organizations
            </h1>
            <p className="text-sm text-slate-500">
              Manage role-based access control and tenant members.
            </p>
          </div>
          {canManageTeam ? (
            <div className="flex gap-2">
              {user?.role === "super_admin" ? (
                <button
                  type="button"
                  onClick={() => setShowNewOrg((v) => !v)}
                  className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
                >
                  <Building2 className="h-4 w-4" />
                  New Organization
                </button>
              ) : null}
              <button
                type="button"
                onClick={() => setShowInvite((v) => !v)}
                className="inline-flex items-center gap-1.5 rounded-md bg-teal-700 px-3 py-2 text-sm font-medium text-white hover:bg-teal-800"
              >
                <Plus className="h-4 w-4" />
                Add User
              </button>
            </div>
          ) : null}
        </div>

        {!canViewTeam ? (
          <EmptyState
            icon={<ShieldAlert className="h-8 w-8 text-amber-600" />}
            title="Restricted Access"
            description="Your current role does not have permission to view organization user directories."
          />
        ) : (
          <>
            {error ? <ErrorBanner message={error} onRetry={() => void loadData()} /> : null}

            {showInvite ? (
              <Card className="p-4">
                <h2 className="text-sm font-semibold text-slate-900">Invite Team Member</h2>
                <form onSubmit={handleInvite} className="mt-3 grid gap-3 sm:grid-cols-5">
                  <input
                    required
                    placeholder="Full Name"
                    value={inviteName}
                    onChange={(e) => setInviteName(e.target.value)}
                    className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                  />
                  <input
                    required
                    type="email"
                    placeholder="Email"
                    value={inviteEmail}
                    onChange={(e) => setInviteEmail(e.target.value)}
                    className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                  />
                  <select
                    value={inviteRole}
                    onChange={(e) => setInviteRole(e.target.value as UserRole)}
                    className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                  >
                    <option value="employee">Employee</option>
                    <option value="procurement_manager">Procurement Manager</option>
                    <option value="approver">Approver</option>
                    <option value="org_admin">Org Admin</option>
                    {user?.role === "super_admin" ? (
                      <option value="super_admin">Super Admin</option>
                    ) : null}
                  </select>
                  <input
                    required
                    placeholder="Department"
                    value={inviteDept}
                    onChange={(e) => setInviteDept(e.target.value)}
                    className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                  />
                  <button
                    type="submit"
                    className="rounded-md bg-teal-700 px-3 py-1.5 text-sm font-medium text-white hover:bg-teal-800"
                  >
                    Create User
                  </button>
                </form>
              </Card>
            ) : null}

            {showNewOrg && user?.role === "super_admin" ? (
              <Card className="p-4">
                <h2 className="text-sm font-semibold text-slate-900">Create Organization</h2>
                <form onSubmit={handleCreateOrg} className="mt-3 grid gap-3 sm:grid-cols-4">
                  <input
                    required
                    placeholder="Organization Name"
                    value={orgName}
                    onChange={(e) => setOrgName(e.target.value)}
                    className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                  />
                  <input
                    required
                    placeholder="slug-identifier"
                    value={orgSlug}
                    onChange={(e) => setOrgSlug(e.target.value)}
                    className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                  />
                  <input
                    required
                    placeholder="Industry"
                    value={orgIndustry}
                    onChange={(e) => setOrgIndustry(e.target.value)}
                    className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                  />
                  <button
                    type="submit"
                    className="rounded-md bg-teal-700 px-3 py-1.5 text-sm font-medium text-white hover:bg-teal-800"
                  >
                    Create Org
                  </button>
                </form>
              </Card>
            ) : null}

            {loading ? (
              <TableSkeleton rows={6} />
            ) : (
              <Card className="overflow-hidden">
                <div className="flex items-center gap-2 border-b border-slate-200 bg-slate-50 px-4 py-3">
                  <Users className="h-4 w-4 text-slate-500" />
                  <h2 className="text-sm font-semibold text-slate-900">
                    Members ({users.length})
                  </h2>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-sm">
                    <thead className="border-b border-slate-200 bg-slate-50 text-xs font-medium uppercase tracking-wider text-slate-500">
                      <tr>
                        <th className="px-4 py-2.5">Name</th>
                        <th className="px-4 py-2.5">Email</th>
                        <th className="px-4 py-2.5">Role</th>
                        <th className="px-4 py-2.5">Department</th>
                        <th className="px-4 py-2.5">Status</th>
                        {canManageTeam ? <th className="px-4 py-2.5">Actions</th> : null}
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-200">
                      {users.map((u) => (
                        <tr key={u.id} className="hover:bg-slate-50">
                          <td className="px-4 py-2.5 font-medium text-slate-900">{u.full_name}</td>
                          <td className="px-4 py-2.5 text-slate-600">{u.email}</td>
                          <td className="px-4 py-2.5">
                            <StatusBadge label={u.role} tone="accent" />
                          </td>
                          <td className="px-4 py-2.5 text-slate-600">{u.department}</td>
                          <td className="px-4 py-2.5">
                            <StatusBadge
                              label={u.is_active ? "Active" : "Inactive"}
                              tone={u.is_active ? "success" : "neutral"}
                            />
                          </td>
                          {canManageTeam ? (
                            <td className="px-4 py-2.5">
                              <button
                                type="button"
                                onClick={() => void handleToggleActive(u)}
                                className="text-xs font-medium text-teal-700 hover:underline"
                              >
                                {u.is_active ? "Deactivate" : "Activate"}
                              </button>
                            </td>
                          ) : null}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </Card>
            )}

            {orgs.length > 0 ? (
              <Card className="overflow-hidden">
                <div className="flex items-center gap-2 border-b border-slate-200 bg-slate-50 px-4 py-3">
                  <Building2 className="h-4 w-4 text-slate-500" />
                  <h2 className="text-sm font-semibold text-slate-900">
                    Visible Organizations ({orgs.length})
                  </h2>
                </div>
                <div className="grid gap-3 p-4 sm:grid-cols-3">
                  {orgs.map((o) => (
                    <div
                      key={o.id}
                      className="rounded-md border border-slate-200 bg-slate-50 p-3"
                    >
                      <div className="text-sm font-semibold text-slate-900">{o.name}</div>
                      <div className="mt-1 text-xs text-slate-500">
                        Slug: {o.slug} | {o.industry}
                      </div>
                    </div>
                  ))}
                </div>
              </Card>
            ) : null}
          </>
        )}
      </div>
    </AuthenticatedShell>
  );
}
