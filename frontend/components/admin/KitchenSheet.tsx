"use client";

import { Printer } from "lucide-react";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { stageName, type PrepSheet } from "@/lib/types";
import { CookingVideos } from "./CookingVideos";

const addDays = (iso: string, n: number) => {
  const [y, m, d] = iso.split("-").map(Number);
  return new Date(Date.UTC(y ?? 0, (m ?? 1) - 1, (d ?? 1) + n)).toISOString().slice(0, 10);
};

export function KitchenSheet({ token, onError }: { token: string; onError: (e: unknown) => void }) {
  const [today, setToday] = useState("");
  const [date, setDate] = useState("");
  const [sheet, setSheet] = useState<PrepSheet | null>(null);

  useEffect(() => {
    api<{ today: string }>("/api/v1/kitchen/dates", { token }).then((d) => { setToday(d.today); setDate(d.today); }).catch(onError);
  }, [token, onError]);

  useEffect(() => {
    if (!date) return;
    let live = true;
    api<PrepSheet>(`/api/v1/kitchen/prep-sheet?date=${date}`, { token }).then((s) => { if (live) setSheet(s); }).catch(onError);
    return () => { live = false; };
  }, [date, token, onError]);

  if (!sheet) return <p className="text-mute">Loading the prep sheet...</p>;
  const tomorrow = addDays(today, 1);
  const day = (n: string, label: string) => (
    <button type="button" aria-pressed={date === n} onClick={() => setDate(n)} className={`min-h-12 border px-5 font-semibold ${date === n ? "border-ink bg-ink text-cream" : "border-[#8d8677] bg-white hover:bg-sand"}`}>{label}</button>
  );

  return (
    <div>
      <div className="no-print mb-6 flex flex-wrap items-center gap-3">
        {day(today, "Today")}{day(tomorrow, "Tomorrow")}
        <input type="date" aria-label="Choose a date" className="field w-auto!" value={date} onChange={(e) => e.target.value && setDate(e.target.value)} />
        <button type="button" onClick={() => window.print()} className="btn btn-line ml-auto"><Printer size={18} aria-hidden /> Print</button>
      </div>

      <h2 className="text-2xl font-bold">
        {new Date(`${sheet.date}T00:00`).toLocaleDateString("en-IN", { weekday: "long", day: "numeric", month: "long", year: "numeric" })}
      </h2>
      <p className="mt-1 text-lg">{sheet.patients === 1 ? "1 patient" : `${sheet.patients} patients`}{sheet.patients > 0 && `, ${sheet.patients * 2} boxes`}{sheet.taste_boxes > 0 && `, plus ${sheet.taste_boxes} taste ${sheet.taste_boxes === 1 ? "box" : "boxes"}`}</p>

      {today && <CookingVideos token={token} date={sheet.date} today={today} onError={onError} />}

      {sheet.awaiting_payment > 0 && <p className="no-print mt-3 border border-line bg-white p-3.5">{sheet.awaiting_payment === 1 ? "1 approved order is" : `${sheet.awaiting_payment} approved orders are`} waiting for payment and not counted here.</p>}

      {sheet.taste_boxes > 0 && <p className="mt-3 border border-line bg-white p-3.5">Includes {sheet.taste_boxes === 1 ? "1 taste box" : `${sheet.taste_boxes} taste boxes`}. Their labels say Taste box.</p>}

      {sheet.patients === 0 && sheet.taste_boxes === 0 ? (
        <p className="mt-6 border border-line bg-white p-8 text-center text-mute">Nothing to cook on this date. A plan starts the morning after its payment is confirmed, or the day after that if it is past 8 PM.</p>
      ) : (
        <>
          {sheet.modifier_summary && <p className="mt-5 border-2 border-terra bg-white p-4 text-lg font-bold">{sheet.modifier_summary}</p>}
          <div className="mt-6 grid gap-6 md:grid-cols-2">
            <Totals title="Morning, 8:00 AM" rows={sheet.morning} />
            <Totals title="Evening, 7:00 PM" rows={sheet.evening} />
          </div>
          <h3 className="mt-10 text-xl font-bold">Box labels</h3>
          <ul className="mt-4 grid gap-4 lg:grid-cols-2">
            {sheet.labels.map((l) => (
              <li key={l.reference} className="break-inside-avoid border border-ink bg-white p-5">
                <div className="flex flex-wrap items-baseline justify-between gap-2"><p className="text-lg font-bold">{l.patient_name}</p><p className="font-semibold">{l.reference}</p></div>
                <p className="text-mute">Day {l.day}, {stageName(l.stage, l.stage_label)}</p>
                {l.allergies && <p className="mt-3 border-2 border-terra p-2 font-bold">Allergies: {l.allergies}</p>}
                {l.modifiers.map((m) => <p key={m} className="mt-2 font-semibold text-terra">{m}</p>)}
                {l.sticker_alerts.map((s) => <p key={s} className="mt-2 border border-dashed border-ink p-2.5 font-semibold">{s}</p>)}
                <dl className="mt-3 grid grid-cols-[auto_1fr] gap-x-4 gap-y-1.5">
                  <dt className="text-mute">8 AM</dt><dd>{l.morning.join("; ")}</dd>
                  <dt className="text-mute">7 PM</dt><dd>{l.evening.join("; ")}</dd>
                  {l.dietitian_notes && <><dt className="text-mute">Notes</dt><dd>{l.dietitian_notes}</dd></>}
                </dl>
              </li>
            ))}
          </ul>
        </>
      )}
    </div>
  );
}

function Totals({ title, rows }: { title: string; rows: { dish: string; portions: number }[] }) {
  return (
    <table className="w-full self-start border border-ink bg-white text-left">
      <caption className="border border-b-0 border-ink bg-ink px-4 py-2.5 text-left font-bold text-cream">{title}</caption>
      <tbody>
        {rows.map((r) => (
          <tr key={r.dish} className="border-b border-line last:border-b-0">
            <td className="px-4 py-2.5">{r.dish}</td>
            <td className="w-20 px-4 py-2.5 text-right text-lg font-bold tabular-nums">{r.portions}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
