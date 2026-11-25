import { API_URL } from "./site";

export class ApiError extends Error {
  constructor(message: string, readonly status: number, readonly violations: string[] = []) {
    super(message);
  }
}

function readable(detail: unknown): { message: string; violations: string[] } {
  if (typeof detail === "string") return { message: detail, violations: [] };
  if (Array.isArray(detail)) {
    const first = detail[0] as { msg?: string; loc?: (string | number)[] } | undefined;
    const field = String(first?.loc?.at(-1) ?? "").replace(/_/g, " ");
    const msg = (first?.msg ?? "Please check the form.").replace(/^Value error, /, "");
    return { message: field && !msg.startsWith("Enter") ? `${field}: ${msg}` : msg, violations: [] };
  }
  if (detail && typeof detail === "object") {
    const d = detail as { message?: string; violations?: string[] };
    return { message: d.message ?? "Something went wrong.", violations: d.violations ?? [] };
  }
  return { message: "Something went wrong. Please try again.", violations: [] };
}

export async function api<T>(path: string, init: RequestInit & { token?: string } = {}): Promise<T> {
  const { token, ...rest } = init;
  const headers = new Headers(rest.headers);
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (typeof rest.body === "string") headers.set("Content-Type", "application/json");
  let res: Response;
  try {
    res = await fetch(`${API_URL}${path}`, { ...rest, headers });
  } catch (e) {
    if (e instanceof DOMException && e.name === "AbortError") throw e;
    throw new ApiError("We could not reach the server. Check your connection and try again.", 0);
  }
  const body: unknown = await res.json().catch(() => null);
  if (!res.ok) {
    const { message, violations } = readable((body as { detail?: unknown } | null)?.detail);
    throw new ApiError(message, res.status, violations);
  }
  return body as T;
}
