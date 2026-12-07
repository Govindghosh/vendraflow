import type { UserRole } from "@/types/api";

export interface UserProfile {
  id: string;
  organization_id: string;
  organization_name: string;
  email: string;
  full_name: string;
  role: UserRole;
  department: string;
  is_active: boolean;
  created_at: string;
}

export interface TokenPayload {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in?: number;
  user: UserProfile;
}

export interface Organization {
  id: string;
  name: string;
  slug: string;
  industry: string;
  default_currency: string;
  is_active: boolean;
  created_at: string;
}

export interface TeamUser {
  id: string;
  organization_id: string;
  email: string;
  full_name: string;
  role: UserRole;
  department: string;
  is_active: boolean;
  created_at: string;
}
