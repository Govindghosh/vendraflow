import { apiFetch } from "@/lib/api-client";
import { DEFAULT_PAGE_SIZES } from "@/lib/constants";
import type { Organization, TeamUser } from "@/types/auth";
import type { UserRole } from "@/types/api";

export async function listOrganizations() {
  return apiFetch<Organization[]>("/organizations");
}

export async function createOrganization(payload: {
  name: string;
  slug: string;
  industry: string;
  default_currency: string;
}) {
  return apiFetch<Organization>("/organizations", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function listUsers(page = 1, pageSize: number = DEFAULT_PAGE_SIZES.ADMIN_USERS) {
  return apiFetch<TeamUser[]>(`/users?page=${page}&page_size=${pageSize}`);
}

export async function createUser(payload: {
  organization_id?: string;
  email: string;
  full_name: string;
  password: string;
  role: UserRole;
  department: string;
}) {
  return apiFetch<TeamUser>("/users", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function updateUser(
  userId: string,
  payload: {
    full_name?: string;
    role?: UserRole;
    department?: string;
    is_active?: boolean;
  }
) {
  return apiFetch<TeamUser>(`/users/${userId}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}
