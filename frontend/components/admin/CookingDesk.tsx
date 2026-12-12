"use client";

import { Phone } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { api } from "@/lib/api";
import { protocols, recipes } from "@/lib/catalogue";

interface Help { id: number; name: string; phone: string; dishes: string[]; how: string; when: string; note: string; state: "NEW" | "DONE"; done_by: string; created_at: string }
interface Fam { id: number; by: string; name: string; phone: string; title: string; ingredients: string; method: string; suggested_for: string; state: "PENDING" | "APPROVED" | "REJECTED"; conditions: string[]; note: string; may_contain: string[]; claims: string[]; created_at: string }
const when = (iso: string) => new Date(iso).toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "short" });
const dish = (id: string) => recipes.find((r) => r.id === id)?.name ?? id;

/** Families who asked our cook to show them a dish. */
export function CookingHelpDesk({ token, onError }: { token: string; onError: (e: unknown) => void }) {
  const [rows, setRows] = useState<Help[] | null>(null);
  const load = useCallback(() => { api<Help[]>("/api/v1/cooking-help/requests", { token }).then(setRows).catch(onError); }, [token, onError]);
  useEffect(load, [load]);
  if (!rows) return <p className="text-mute">Loading...</p>;
  if (!rows.length) return <p className="border border-line bg-white p-8 text-center text-mute">No cooking-help requests yet. Families ask from a recipe on the Recipes page.</p>;
  return (
    <ul className="grid gap-4 lg:grid-cols-2">
      {rows.map((h) => (
        <li key={h.id} className={`border bg-white p-5 ${h.state === "NEW" ? "border-ink" : "border-line text-mute"}`}>
          <div className="flex flex-wrap justify-between gap-2"><p className="text-lg font-bold">{h.name}</p><span className="text-sm font-semibold">{h.how === "video" ? "Video call" : "Phone call"}{h.when && `, ${h.when}`}</span></div>
          <p><a href={`tel:${h.phone}`} className="inline-flex min-h-11 items-center gap-2 font-semibold underline underline-offset-4"><Phone size={17} aria-hidden /> {h.phone}</a></p>
          <p className="mt-1"><strong>Wants to learn:</strong> {h.dishes.map(dish).join("; ")}</p>
          {h.note && <p className="mt-1">{h.note}</p>}
          <p className="mt-1 text-sm text-mute">{when(h.created_at)}{h.state === "DONE" && `. Done by ${h.done_by}`}</p>
          {h.state === "NEW" && <button type="button" onClick={() => api(`/api/v1/cooking-help/requests/${h.id}/done`, { method: "POST", token }).then(load).catch(onError)} className="btn btn-primary mt-3 min-h-11!">Called: mark done<span className="sr-only"> for {h.name}</span></button>}
        </li>
      ))}
    </ul>
  );
}

/** Recipes families shared. Nothing is public until a dietitian approves it. */
export function FamilyRecipeDesk({ token, onError }: { token: string; onError: (e: unknown) => void }) {
  const [rows, setRows] = useState<Fam[] | null>(null);
  const [picked, setPicked] = useState<Record<number, string[]>>({});
  const [notes, setNotes] = useState<Record<number, string>>({});
  const [error, setError] = useState("");
  const load = useCallback(() => { api<Fam[]>("/api/v1/family-recipes/review", { token }).then(setRows).catch(onError); }, [token, onError]);
  useEffect(load, [load]);
  async function review(f: Fam, action: "approve" | "reject") {
    setError("");
    try { await api(`/api/v1/family-recipes/${f.id}`, { method: "POST", token, body: JSON.stringify({ action, conditions: picked[f.id] ?? [], note: notes[f.id] ?? "" }) }); load(); }
    catch (e) { setError(e instanceof Error ? e.message : "Something went wrong."); }
  }
  if (!rows) return <p className="text-mute">Loading...</p>;
  if (!rows.length) return <p className="border border-line bg-white p-8 text-center text-mute">No family recipes yet.</p>;
  return (
    <div className="space-y-4">
      {error && <p role="alert" className="border border-terra bg-white p-3">{error}</p>}
      <ul className="grid gap-4 lg:grid-cols-2">
        {rows.map((f) => (
          <li key={f.id} className={`border bg-white p-5 ${f.state === "PENDING" ? "border-ink" : "border-line"}`}>
            <div className="flex flex-wrap justify-between gap-2"><p className="text-lg font-bold">{f.title}</p><span className="text-sm font-semibold">{f.state === "PENDING" ? "To review" : f.state === "APPROVED" ? "Published" : "Not published"}</span></div>
            <p className="text-sm text-mute">From {f.name}{f.phone && `, ${f.phone}`}, {when(f.created_at)}{f.suggested_for && `. Family says: ${f.suggested_for}`}</p>
            {f.claims.length > 0 && <p className="mt-2 border-2 border-terra p-2 font-semibold">Promises a cure ({f.claims.join(", ")}). It cannot be published with these words.</p>}
            {f.may_contain.length > 0 && <p className="mt-2 font-semibold text-terra">May contain {f.may_contain.join(", ")}</p>}
            <h3 className="mt-3 font-semibold">Ingredients</h3><p className="whitespace-pre-line">{f.ingredients}</p>
            <h3 className="mt-3 font-semibold">Method</h3><p className="whitespace-pre-line">{f.method}</p>
            {f.state === "PENDING" ? (
              <div className="mt-4 space-y-3 border-t border-line pt-3">
                <label className="block"><span className="label">Suits recovery from (choose one or more)</span>
                  <select multiple className="field h-36!" value={picked[f.id] ?? []} onChange={(e) => setPicked((p) => ({ ...p, [f.id]: [...e.target.selectedOptions].map((o) => o.value) }))}>
                    {protocols.map((p) => <option key={p.code} value={p.code}>{p.name}</option>)}
                  </select>
                </label>
                <label className="block"><span className="label">Note for families (or the reason for not publishing)</span><input className="field" maxLength={400} value={notes[f.id] ?? ""} onChange={(e) => setNotes((n) => ({ ...n, [f.id]: e.target.value }))} /></label>
                <div className="flex flex-wrap gap-3"><button type="button" onClick={() => void review(f, "approve")} className="btn btn-primary min-h-11!">Approve and publish</button><button type="button" onClick={() => void review(f, "reject")} className="btn btn-line min-h-11!">Do not publish</button></div>
              </div>
            ) : f.note && <p className="mt-3 text-sm text-mute">Note: {f.note}</p>}
          </li>
        ))}
      </ul>
    </div>
  );
}
