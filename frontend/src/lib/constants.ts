export const STORAGE_KEYS = {
  ACCESS_TOKEN: "vendraflow_access_token",
  REFRESH_TOKEN: "vendraflow_refresh_token",
  SUPER_ADMIN_ORG_ID: "vendraflow_super_admin_org_id",
} as const;

export const AUTH_EVENTS = {
  REFRESHED: "vendraflow:auth-refreshed",
  CLEARED: "vendraflow:auth-cleared",
} as const;

export const HTTP_HEADERS = {
  AUTHORIZATION: "Authorization",
  BEARER_PREFIX: "Bearer ",
  ORG_ID: "X-Organization-Id",
  CONTENT_TYPE: "Content-Type",
  JSON_MIME: "application/json",
} as const;

export const APP_ROUTES = {
  HOME: "/",
  LOGIN: "/login",
  DASHBOARD: "/dashboard",
  PURCHASE_REQUESTS: "/purchase-requests",
  SUPPLIERS: "/suppliers",
  KNOWLEDGE_BASE: "/knowledge-base",
  WORKFLOWS: "/workflows",
  PURCHASE_ORDERS: "/purchase-orders",
  OBSERVABILITY: "/observability",
  TEAM_SETTINGS: "/settings/team",
} as const;

export const AUTH_ENDPOINTS = {
  LOGIN: "/auth/login",
  REFRESH: "/auth/refresh",
  ME: "/auth/me",
  LOGOUT: "/auth/logout",
} as const;

export const DEFAULT_PAGE_SIZES = {
  SUPPLIERS: 20,
  SUPPLIERS_DIRECTORY: 50,
  SUPPLIERS_SELECTOR: 100,
  PURCHASE_REQUESTS: 25,
  ADMIN_USERS: 50,
  WORKFLOWS: 25,
  PURCHASE_ORDERS: 25,
  OBSERVABILITY: 30,
} as const;

export const MIN_PROACTIVE_REFRESH_DELAY_MS = 5_000;

export const ROLE_LABELS: Record<string, string> = {
  super_admin: "Super Admin",
  org_admin: "Org Admin",
  procurement_manager: "Procurement Manager",
  employee: "Employee",
  approver: "Approver",
};

export const DEFAULT_LOGIN_EMAIL = "manager@apex.demo";

export const DEMO_ACCOUNTS = [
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
] as const;
