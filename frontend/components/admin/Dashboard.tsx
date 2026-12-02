"use client";

import { LogOut, RefreshCw } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { Logo } from "@/components/Logo";
import { api, ApiError } from "@/lib/api";
import type { Order, TastingBox } from "@/lib/types";
import { Deliveries } from "./Deliveries";
import { KitchenSheet } from "./KitchenSheet";
import { OrderDesk } from "./OrderDesk";
import { PrivacyDesk } from "./PrivacyDesk";
import { ProtocolRegister } from "./ProtocolRegister";

const KEY = "docdabba-admin";
interface Session { token: string; name: string }

export function Dashboard() {
  const [session, setSession] = useState<Session | null>(null);
  const [ready, setReady] = useState(false);
  const [expired, setExpired] = useState(false);

  useEffect(() => {
    try {
      const saved = sessionStorage.getItem(KEY);
      if (saved) setSession(JSON.parse(saved) as Session);
    } catch { /* storage is blocked: sign in each time */ }
    setReady(true);
  }, []);

  const signIn = (s: Session) => {
    try { sessionStorage.setItem(KEY, JSON.stringify(s)); } catch { /* keep it in memory only */ }
    setExpired(false);
    setSession(s);
  };
  const signOut = useCallback((wasExpired = false) => {
    try { sessionStorage.removeItem(KEY); } catch { /* nothing saved */ }
    setExpired(wasExpired);
    setSession(null);
  }, []);

  if (!ready) return null;
  return session ? <Desk session={session} onSignOut={signOut} /> : <Login expired={expired} onSignIn={signIn} />;
}

function Login({ expired, onSignIn }: { expired: boolean; onSignIn: (s: Session) => void }) {
  const [name, setName] = useState("");
  const [pin, setPin] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(expired ? "Your session ended. Please sign in again." : "");

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      onSignIn(await api<Session>("/api/v1/admin/login", { method: "POST", body: JSON.stringify({ name, pin }) }));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Something went wrong.");
      setPin("");
      setBusy(false);
    }
  }

  return (
    <main className="grid min-h-dvh place-items-center px-5 py-10">
      <form onSubmit={submit} className="w-full max-w-sm space-y-5 border border-ink bg-white p-7">
        <Logo className="h-9 w-auto" />
        <h1 className="text-xl font-bold">Dietitian dashboard</h1>
        {error && <p role="alert" className="border border-terra p-3 text-[0.9375rem]">{error}</p>}
        <label className="block"><span className="label">Your name</span><input className="field" required minLength={2} maxLength={80} autoComplete="name" value={name} onChange={(e) => setName(e.target.value)} /></label>
        <label className="block"><span className="label">PIN</span><input className="field" required type="password" inputMode="numeric" autoComplete="off" value={pin} onChange={(e) => setPin(e.target.value)} /></label>
        <button type="submit" disabled={busy} className="btn btn-primary w-full">{busy ? "Signing in..." : "Sign in"}</button>
        <p className="text-sm text-mute">Your name is recorded on every plan you approve.</p>
      </form>
    </main>
  );
}

type Tab = "orders" | "kitchen" | "deliveries" | "privacy" | "protocols" | "clinics";

function Desk({ session, onSignOut }: { session: Session; onSignOut: (expired?: boolean) => void }) {
  const { token } = session;
  const [tab, setTab] = useState<Tab>("orders");
  const [orders, setOrders] = useState<Order[] | null>(null);
  const [clinics, setClinics] = useState<TastingBox[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const onError = useCallback((err: unknown) => {
    if (err instanceof ApiError && err.status === 401) onSignOut(true);
    else setError(err instanceof ApiError ? err.message : "Something went wrong.");
  }, [onSignOut]);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const [o, c] = await Promise.all([
        api<Order[]>("/api/v1/orders", { token }),
        api<TastingBox[]>("/api/v1/tasting-box", { token }),
      ]);
      setOrders(o);
      setClinics(c);
      setError("");
    } catch (err) {
      onError(err);
    } finally {
      setLoading(false);
    }
  }, [token, onError]);

  useEffect(() => {
    void load();
    const timer = setInterval(() => { if (!document.hidden) void load(); }, 30_000);
    return () => clearInterval(timer);
  }, [load]);

  const open = orders?.filter((o) => o.state === "REVIEW" || o.state === "CHECKING" || (o.billing?.refund_due ?? 0) > 0).length ?? 0;
  const tabs: [Tab, string][] = [
    ["orders", `Orders${open ? ` (${open} to do)` : ""}`],
    ["kitchen", "Today's Kitchen Prep Sheet"],
    ["deliveries", "Deliveries"],
    ["protocols", "Protocols"],
    ["privacy", "Privacy"],
    ["clinics", `Clinic requests${clinics.length ? ` (${clinics.length})` : ""}`],
  ];

  return (
    <div className="min-h-dvh">
      <header className="no-print border-b border-line bg-cream">
        <div className="mx-auto flex max-w-[110rem] flex-wrap items-center justify-between gap-3 px-5 py-3">
          <Logo className="h-8 w-auto" />
          <div className="flex items-center gap-2">
            <span className="mr-2 font-medium max-sm:hidden">{session.name}</span>
            <button type="button" onClick={() => void load()} aria-label="Refresh" className="grid size-11 place-items-center hover:bg-sand"><RefreshCw size={19} className={loading ? "animate-spin" : ""} /></button>
            <button type="button" onClick={() => onSignOut()} className="flex min-h-11 items-center gap-2 px-3 font-semibold hover:bg-sand"><LogOut size={18} aria-hidden /> Sign out</button>
          </div>
        </div>
        <nav aria-label="Dashboard" className="mx-auto flex max-w-[110rem] overflow-x-auto px-5">
          {tabs.map(([key, label]) => (
            <button key={key} type="button" aria-current={tab === key ? "page" : undefined} onClick={() => setTab(key)}
              className={`min-h-12 border-b-2 px-4 font-semibold whitespace-nowrap first:pl-0 ${tab === key ? "border-terra text-ink" : "border-transparent text-mute hover:text-ink"}`}>{label}</button>
          ))}
        </nav>
      </header>

      <main className="mx-auto max-w-[110rem] px-5 py-6 print:p-0">
        {error && <p role="alert" className="no-print mb-5 border border-terra bg-white p-3.5">{error}</p>}
        {/* Hidden rather than removed, so unsaved plan edits survive a look at the kitchen sheet. */}
        <div hidden={tab !== "orders"}>
          {orders === null ? <p className="text-mute">Loading orders...</p> : (
            <OrderDesk orders={orders} token={token} onError={onError} onApproved={load} onKitchen={() => setTab("kitchen")} />
          )}
        </div>
        {tab === "kitchen" && <KitchenSheet token={token} onError={onError} />}
        {tab === "deliveries" && <Deliveries token={token} onError={onError} />}
        {tab === "protocols" && <ProtocolRegister token={token} onError={onError} />}
        {tab === "privacy" && <PrivacyDesk token={token} onError={onError} />}
        {tab === "clinics" && <Clinics rows={clinics} />}
      </main>
    </div>
  );
}

function Clinics({ rows }: { rows: TastingBox[] }) {
  if (!rows.length) return <p className="border border-line bg-white p-8 text-center text-mute">No tasting box requests yet.</p>;
  return (
    <ul className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
      {rows.map((r) => (
        <li key={r.id} className="border border-line bg-white p-5">
          <p className="text-lg font-bold">{r.clinic_name}</p>
          <p>{r.contact_name}, {r.city}</p>
          <p className="mt-2"><a href={`tel:${r.phone}`} className="font-semibold underline underline-offset-4">{r.phone}</a></p>
          {r.message && <p className="mt-3 text-mute">{r.message}</p>}
          <p className="mt-3 text-sm text-mute">{new Date(r.created_at).toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "short" })}</p>
        </li>
      ))}
    </ul>
  );
}
