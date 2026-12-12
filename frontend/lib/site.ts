const digits = (v: string | undefined) => (v ?? "").replace(/\D/g, "");

// "localhost" can resolve to IPv6 (::1), where the local API does not listen; the IPv4 address always works.
export const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "").replace("//localhost:", "//127.0.0.1:");
export const FSSAI_NUMBER = digits(process.env.NEXT_PUBLIC_FSSAI_NUMBER);
export const WHATSAPP_NUMBER = digits(process.env.NEXT_PUBLIC_WHATSAPP_NUMBER);

export const PRIVACY_EMAIL = (process.env.NEXT_PUBLIC_PRIVACY_EMAIL ?? "").trim();
export const BUSINESS_NAME = (process.env.NEXT_PUBLIC_BUSINESS_NAME ?? "").trim();
export const RETENTION_DAYS = Number(process.env.NEXT_PUBLIC_RETENTION_DAYS) || 90;

export const CONSENT_TEXT =
  "I consent to DocDabba temporarily scanning this document solely to match a dietitian-reviewed recovery meal plan. Raw images are auto-deleted after review.";
