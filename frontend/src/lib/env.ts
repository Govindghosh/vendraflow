function parsePositiveSeconds(raw: string | undefined, fallbackSeconds: number): number {
  const parsed = Number(raw);
  if (!Number.isFinite(parsed) || parsed <= 0) {
    return fallbackSeconds;
  }
  return parsed;
}

function parseBooleanFlag(raw: string | undefined, fallback: boolean): boolean {
  if (raw === undefined || raw === "") return fallback;
  return raw.toLowerCase() !== "false" && raw !== "0";
}

export const FRONTEND_ENV = {
  API_BASE_URL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1",
  APP_NAME: process.env.NEXT_PUBLIC_APP_NAME || "VendraFlow",
  APP_SHORT_CODE: process.env.NEXT_PUBLIC_APP_SHORT_CODE || "VF",
  TOKEN_EXPIRE_SKEW_MS:
    parsePositiveSeconds(process.env.NEXT_PUBLIC_TOKEN_EXPIRE_SKEW_SECONDS, 15) * 1000,
  TOKEN_REFRESH_BUFFER_MS:
    parsePositiveSeconds(process.env.NEXT_PUBLIC_TOKEN_REFRESH_BUFFER_SECONDS, 45) * 1000,
  TOKEN_VISIBILITY_BUFFER_MS:
    parsePositiveSeconds(process.env.NEXT_PUBLIC_TOKEN_VISIBILITY_BUFFER_SECONDS, 60) * 1000,
  ENABLE_DEMO_LOGIN: parseBooleanFlag(process.env.NEXT_PUBLIC_ENABLE_DEMO_LOGIN, true),
  DEMO_PASSWORD: process.env.NEXT_PUBLIC_DEMO_PASSWORD || "VendraDemo!2026",
} as const;
