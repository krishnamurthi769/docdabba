"use client";

import { Check, CircleX, Phone, Printer } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { api, ApiError } from "@/lib/api";
import type { DeliverySheet, DeliveryStop } from "@/lib/types";
import { TasteDesk } from "./TasteDesk";

type Box = "morning" | "evening";
const BOXES: [Box, string][] = [["morning", "8 AM"], ["evening", "7 PM"]];

export function Deliveries({ token, onError }: { token: string; onError: (e: unknown) => void }) {
  const [today, setToday] = useState("");
  const [date, setDate] = useState("");
  const [sheet, setSheet] = useState<DeliverySheet | null>(null);
  const [busy, setBusy] = useState("");
  const [missing, setMissing] = useState<{ stop: DeliveryStop; box: Box } | null>(null);
  const [note, setNote] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    api<{ today: string }>("/api/v1/kitchen/dates", { token }).then((d) => { setToday(d.today); setDate(d.today); }).catch(onError);
  }, [token, onError]);

  useEffect(() => {
    if (!date) return;
    let live = true;
    api<DeliverySheet>(`/api/v1/deliveries?date=${date}`, { token }).then((s) => { if (live) setSheet(s); }).catch(onError);
    return () => { live = false; };
  }, [date, token, onError]);

  const mark = useCallback(async (stop: DeliveryStop, box: Box, state: "DELIVERED" | "MISSED" | null, why = "") => {
    setBusy(stop.order_id + box);
    setError("");
    try {
      setSheet(await api<DeliverySheet>("/api/v1/deliveries", { method: "POST", token, body: JSON.stringify({ order_id: stop.order_id, date, box, state, note: why }) }));
      setMissing(null);
      setNote("");
    } catch (e) {
      if (e instanceof ApiError && e.status !== 401) setError(e.message);
      else onError(e);
    } finally {
      setBusy("");
    }
  }, [date, token, onError]);

  if (!sheet) return <p className="text-mute">Loading deliveries...</p>;
  const future = date > today;
  const done = (b: Box) => sheet.stops.filter((s) => s[`${b}_state`] === "DELIVERED").length;
  return (
    <div>
      <div className="no-print mb-6 flex flex-wrap items-center gap-3">
        <button type="button" aria-pressed={date === today} onClick={() => setDate(today)} className={`min-h-12 border px-5 font-semibold ${date === today ? "border-ink bg-ink text-cream" : "border-[#8d8677] bg-white hover:bg-sand"}`}>Today</button>
        <input type="date" aria-label="Choose a date" className="field w-auto!" value={date} onChange={(e) => e.target.value && setDate(e.target.value)} />
        <button type="button" onClick={() => window.print()} className="btn btn-line ml-auto"><Printer size={18} aria-hidden /> Print</button>
      </div>
      <h2 className="text-2xl font-bold">{new Date(`${sheet.date}T00:00`).toLocaleDateString("en-IN", { weekday: "long", day: "numeric", month: "long", year: "numeric" })}</h2>
      <p className="mt-1 text-lg">{sheet.stops.length === 1 ? "1 stop" : `${sheet.stops.length} stops`}{sheet.stops.length > 0 && `. 8 AM: ${done("morning")} of ${sheet.stops.length} delivered. 7 PM: ${done("evening")} of ${sheet.stops.length} delivered.`}</p>
      {future && <p className="mt-2 text-mute">This is a future date. Boxes can be marked on the day.</p>}
      {error && <p role="alert" className="mt-4 border border-terra bg-white p-3.5">{error}</p>}
      {sheet.taste.length > 0 && (
        <section className="mt-6">
          <h3 className="text-xl font-bold">Taste boxes</h3>
          <div className="mt-3"><TasteDesk token={token} onError={onError} rows={sheet.taste} /></div>
        </section>
      )}
      {sheet.stops.length === 0 && sheet.taste.length === 0 ? <p className="mt-6 border border-line bg-white p-8 text-center text-mute">No deliveries on this date. Only paid orders appear here.</p> : (
        <ul className="mt-6 grid gap-4 lg:grid-cols-2">
          {sheet.stops.map((s) => (
            <li key={s.order_id} className="break-inside-avoid border border-ink bg-white p-5">
              <div className="flex flex-wrap items-baseline justify-between gap-2"><p className="text-lg font-bold">{s.patient_name}</p><p className="font-semibold">{s.reference}, day {s.day}</p></div>
              <p className="mt-1">{s.address_changed && <strong className="block text-terra">Different address today:</strong>}{s.address}</p>
              {s.collect > 0 && <p className="mt-2 border-2 border-terra p-2 font-bold">Collect ₹{s.collect.toLocaleString("en-IN")} for extras: {s.extras.join("; ")}</p>}
              <p className="mt-1"><a href={`tel:${s.phone}`} className="inline-flex min-h-11 items-center gap-2 font-semibold underline underline-offset-4"><Phone size={17} aria-hidden /> {s.phone}</a></p>
              <div className="mt-3 grid gap-3 border-t border-line pt-3 sm:grid-cols-2">
                {BOXES.map(([b, label]) => {
                  const state = s[`${b}_state`], open = missing?.stop.order_id === s.order_id && missing.box === b;
                  return (
                    <div key={b}>
                      <p className="font-semibold">{label}{state && <span className={state === "DELIVERED" ? "text-sage" : "text-terra"}> {state === "DELIVERED" ? "delivered" : "not delivered"}</span>}</p>
                      {state === "MISSED" && <p className="text-sm">{s[`${b}_note`]}</p>}
                      {!future && (state ? (
                        <button type="button" disabled={busy === s.order_id + b} onClick={() => void mark(s, b, null)} className="no-print min-h-11 text-sm font-semibold underline underline-offset-4">Undo<span className="sr-only"> {label} for {s.patient_name}</span></button>
                      ) : open ? (
                        <form className="no-print mt-1 space-y-2" onSubmit={(e) => { e.preventDefault(); void mark(s, b, "MISSED", note); }}>
                          <input className="field" aria-label="Why was it not delivered?" placeholder="Why? For example, door locked" required maxLength={300} value={note} onChange={(e) => setNote(e.target.value)} />
                          <div className="flex gap-2"><button type="submit" className="btn btn-line min-h-11!">Save</button><button type="button" onClick={() => setMissing(null)} className="min-h-11 px-3 font-semibold">Back</button></div>
                        </form>
                      ) : (
                        <div className="no-print mt-1 flex flex-wrap gap-2">
                          <button type="button" disabled={busy === s.order_id + b} onClick={() => void mark(s, b, "DELIVERED")} className="btn btn-line min-h-11! px-3!"><Check size={17} aria-hidden /> Delivered<span className="sr-only"> {label} for {s.patient_name}</span></button>
                          <button type="button" onClick={() => { setNote(""); setMissing({ stop: s, box: b }); }} className="flex min-h-11 items-center gap-1.5 px-2 font-semibold"><CircleX size={17} aria-hidden /> Not delivered<span className="sr-only"> {label} for {s.patient_name}</span></button>
                        </div>
                      ))}
                    </div>
                  );
                })}
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
