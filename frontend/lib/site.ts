const digits = (v: string | undefined) => (v ?? "").replace(/\D/g, "");

export const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");
export const FSSAI_NUMBER = digits(process.env.NEXT_PUBLIC_FSSAI_NUMBER);
export const WHATSAPP_NUMBER = digits(process.env.NEXT_PUBLIC_WHATSAPP_NUMBER);

export const CONSENT_TEXT =
  "I consent to DocDabba temporarily scanning this document solely to match a dietitian-reviewed recovery meal plan. Raw images are auto-deleted after review.";
