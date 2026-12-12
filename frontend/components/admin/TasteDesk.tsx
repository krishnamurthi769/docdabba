"use client";

import { Phone } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { api, ApiError } from "@/lib/api";

export interface TasteOrder {
  id: number; reference: string; name: string; phone: string; address: string; allergies: string; date: string; slot: "morning" | "evening";
  amount: number | null; state: "NEW" | "CONFIRMED" | "DELIVERED" | "MISSED" | "CANCELLED"; note: string; by: string; created_at: string;
  items?: string[];
}
const nice = (iso: string) => new Date(`${iso}T00:00`).toLocaleDateString("en-IN", { weekday: "short", day: "numeric", month: "short" });
const SLOT = { morning: "8 AM", evening: "7 PM" };
const LOOK: Record<TasteOrder["state"], string> = {
  NEW: "border-terra bg-terra text-white", CONFIRMED: "border-sage bg-white text-sage", DELIVERED: "border-sage bg-sage text-white", MISSED: "border-terra bg-white text-terra", CANCELLED: "border-line bg-white text-mute",
};
const WORD: Record<TasteOrder["state"], string> = { NEW: "Call to confirm", CONFIRMED: "Confirmed", DELIVERED: "Delivered", MISSED: "Not delivered", CANCELLED: "Cancelled" };

/** Taste boxes: call each family, then confirm. Only confirmed boxes reach the kitchen. */
export function TasteDesk({ token, onError, rows: given }: { token: string; onError: (e: unknown) => void; rows?: TasteOrder[] }) {
  const [rows, setRows] = useState<TasteOrder[] | null>(given ?? null);
  const [why, setWhy] = useState<{ id: number; action: "cancel" | "miss" } | null>(null);
  const [note, setNote] = useState("");
  const [error, setError] = useState("");
  const load = useCallback(() => {
    api<TasteOrder[]>("/api/v1/taste/orders", { token })
      .then((all) => setRows(given ? all.filter((t) => given.some((g) => g.id === t.id)) : all))
      .catch(onError);
  }, [token, onError, given]);
  useEffect(() => { if (given) setRows(given); else load(); }, [given, load]);

  async function move(id: number, action: string, text = "") {
    setError("");
    try {
      await api(`/api/v1/taste/orders/${id}`, { method: "POST", token, body: JSON.stringify({ action, note: text }) });
      setWhy(null); setNote("");
      load();
    } catch (e) {
      if (e instanceof ApiError && e.status !== 401) setError(e.message);
      else onError(e);
    }
  }

  if (!rows) return <p className="text-mute">Loading taste boxes...</p>;
  if (!rows.length) return <p className="border border-line bg-white p-8 text-center text-mute">No taste boxes or single items yet. Families ask on the website&rsquo;s Taste box and Ganji pages.</p>;
  return (
    <div>
      {error && <p role="alert" className="mb-4 border border-terra bg-white p-3">{error}</p>}
      <ul className="grid gap-4 lg:grid-cols-2">
        {rows.map((t) => (
          <li key={t.id} className="border border-ink bg-white p-5">
            <div className="flex flex-wrap items-baseline justify-between gap-2">
              <p className="text-lg font-bold">{t.name}</p>
              <span className={`border px-2 py-0.5 text-sm font-semibold ${LOOK[t.state]}`}>{WORD[t.state]}</span>
            </div>
            <p>{t.reference}, {nice(t.date)}, {SLOT[t.slot]}{t.amount ? `, ₹${t.amount}` : ""}</p>
            <p className="font-semibold">{t.items?.length ? t.items.join(", ") : "Taste box"}</p>
            <p className="mt-1">{t.address}</p>
            <p><a href={`tel:${t.phone}`} className="inline-flex min-h-11 items-center gap-2 font-semibold underline underline-offset-4"><Phone size={17} aria-hidden /> {t.phone}</a></p>
            {t.allergies && <p className="border-2 border-terra p-2 font-bold">Allergies: {t.allergies}</p>}
            {t.note && <p className="mt-2 text-mute">{t.note}{t.by && ` (${t.by})`}</p>}
            {why?.id === t.id ? (
              <form className="mt-3 space-y-2" onSubmit={(e) => { e.preventDefault(); void move(t.id, why.action, note); }}>
                <input className="field" required maxLength={300} aria-label="Reason" placeholder="Reason" value={note} onChange={(e) => setNote(e.target.value)} />
                <div className="flex gap-2"><button type="submit" className="btn btn-line min-h-11!">Save</button><button type="button" onClick={() => setWhy(null)} className="min-h-11 px-3 font-semibold">Back</button></div>
              </form>
            ) : (
              <div className="mt-3 flex flex-wrap gap-2">
                {t.state === "NEW" && <button type="button" onClick={() => void move(t.id, "confirm")} className="btn btn-primary min-h-11!">Called: confirm<span className="sr-only"> {t.reference}</span></button>}
                {t.state === "CONFIRMED" && <button type="button" onClick={() => void move(t.id, "deliver")} className="btn btn-line min-h-11!">Delivered<span className="sr-only"> {t.reference}</span></button>}
                {t.state === "CONFIRMED" && <button type="button" onClick={() => { setNote(""); setWhy({ id: t.id, action: "miss" }); }} className="min-h-11 px-2 font-semibold">Not delivered<span className="sr-only"> {t.reference}</span></button>}
                {(t.state === "NEW" || t.state === "CONFIRMED") && <button type="button" onClick={() => { setNote(""); setWhy({ id: t.id, action: "cancel" }); }} className="min-h-11 px-2 font-semibold">Cancel<span className="sr-only"> {t.reference}</span></button>}
                {(t.state === "DELIVERED" || t.state === "MISSED") && <button type="button" onClick={() => void move(t.id, "reopen")} className="min-h-11 px-2 text-sm font-semibold underline underline-offset-4">Undo</button>}
              </div>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}
