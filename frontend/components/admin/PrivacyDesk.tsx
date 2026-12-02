"use client";

import { Download } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { api } from "@/lib/api";

interface Request { id: number; order_id: string; reference: string; patient_name: string; phone: string; kind: "copy" | "correct"; note: string; created_at: string; done_by: string | null; done_at: string | null }
interface Desk { retention_days: number; enquiry_retention_days: number; requests: Request[]; erasures: { reference: string; by: string; reason: string; at: string; amount: number | null }[] }
const when = (iso: string) => new Date(iso).toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "short" });

export function PrivacyDesk({ token, onError }: { token: string; onError: (e: unknown) => void }) {
  const [desk, setDesk] = useState<Desk | null>(null);
  const load = useCallback(() => { api<Desk>("/api/v1/privacy", { token }).then(setDesk).catch(onError); }, [token, onError]);
  useEffect(load, [load]);

  async function copy(r: Request) {
    try {
      const data = await api<object>(`/api/v1/orders/${r.order_id}/export`, { token });
      const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }));
      const a = Object.assign(document.createElement("a"), { href: url, download: `${r.reference}-copy.json` });
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 10_000);
    } catch (e) { onError(e); }
  }
  async function done(r: Request) {
    try { await api(`/api/v1/privacy/${r.id}/done`, { method: "POST", token }); load(); } catch (e) { onError(e); }
  }

  if (!desk) return <p className="text-mute">Loading...</p>;
  const open = desk.requests.filter((r) => !r.done_at);
  return (
    <div className="grid items-start gap-6 lg:grid-cols-2">
      <section className="border border-line bg-white p-5">
        <h2 className="text-lg font-bold">Requests from families</h2>
        <p className="mt-1 text-mute">Call the booking number and check who is asking before you share anything.</p>
        {open.length === 0 ? <p className="mt-4">Nothing waiting.</p> : (
          <ul className="mt-4 space-y-4">
            {open.map((r) => (
              <li key={r.id} className="border border-ink p-4">
                <p className="font-bold">{r.kind === "copy" ? "Wants a copy of their data" : "Wants a correction"}</p>
                <p>{r.patient_name}, {r.reference}, <a href={`tel:${r.phone}`} className="underline underline-offset-2">{r.phone}</a></p>
                <p className="text-sm text-mute">{when(r.created_at)}</p>
                {r.note && <p className="mt-2">{r.note}</p>}
                <div className="mt-3 flex flex-wrap gap-3">
                  {r.kind === "copy" && <button type="button" onClick={() => void copy(r)} className="btn btn-line min-h-11!"><Download size={17} aria-hidden /> Download the copy</button>}
                  <button type="button" onClick={() => void done(r)} className="btn btn-primary min-h-11!">Mark as done</button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </section>
      <section className="border border-line bg-white p-5">
        <h2 className="text-lg font-bold">Deleted records</h2>
        <p className="mt-1 text-mute">A finished order is deleted {desk.retention_days} days after it ends. Clinic enquiries after {desk.enquiry_retention_days} days. Only the money line below is kept, for your accounts.</p>
        {desk.erasures.length === 0 ? <p className="mt-4">None yet.</p> : (
          <ul className="mt-4 divide-y divide-line border-y border-line">
            {desk.erasures.map((e) => <li key={e.reference + e.at} className="flex flex-wrap justify-between gap-x-4 py-2"><span><strong>{e.reference}</strong> {e.amount != null && `₹${e.amount.toLocaleString("en-IN")}`}</span><span className="text-mute">{e.reason}, {e.by}, {when(e.at)}</span></li>)}
          </ul>
        )}
      </section>
    </div>
  );
}
