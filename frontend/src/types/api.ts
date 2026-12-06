export interface ApiMeta {
  request_id?: string;
  page?: number;
  page_size?: number;
  total?: number;
}

export interface ApiResponse<T> {
  data: T;
  meta: ApiMeta;
}

export interface ApiErrorDetail {
  loc?: (string | number)[];
  msg: string;
  type?: string;
}

export interface ApiErrorPayload {
  error: {
    code: string;
    message: string;
    details?: ApiErrorDetail[];
  };
  meta?: ApiMeta;
}

export type UserRole =
  | "super_admin"
  | "org_admin"
  | "procurement_manager"
  | "employee"
  | "approver";

export interface HealthData {
  status: string;
  db: string;
  pgvector: string;
  ai_provider: string;
  environment: string;
}
