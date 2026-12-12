"use client";

import { useState } from "react";
import { api, ApiError } from "@/lib/api";
import { personal, protocols } from "@/lib/catalogue";
import { words } from "@/lib/types";

const COMORBIDITIES = ["diabetes", "hypertension", "kidney_disease", "pregnancy", "heart_disease", "heart_failure", "liver_disease", "thyroid", "anaemia", "cancer", "swallowing_difficulty"];
const EMPTY = {
  patient_name: "", phone: "", address: "", allergies: "", consent_note: "", condition: "typhoid", diagnosis_as_written: "", age_band: "adult",
  fever_status: "unknown", medicines: "", doctor_diet_notes: "", referred_by: "",
};

/** For a family who sent their prescription on WhatsApp. Nothing is uploaded: you type what the paper says. */
export function ManualOrderForm({ token, onDone, onCancel, onError }: { token: string; onDone: (reference: string) => Promise<void>; onCancel: () => void; onError: (e: unknown) => void }) {
  const [form, setForm] = useState(EMPTY);
  const [com, setCom] = useState<string[]>([]);
  const [consent, setConsent] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const set = (k: keyof typeof EMPTY) => (e: { target: { value: string } }) => setForm((f) => ({ ...f, [k]: e.target.value }));

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const body = { ...form, consent_confirmed: consent, comorbidities: com, medicines: form.medicines.split("\n").map((m) => m.trim()).filter(Boolean) };
      const o = await api<{ reference: string }>("/api/v1/orders/manual", { method: "POST", token, body: JSON.stringify(body) });
      await onDone(o.reference);
    } catch (err) {
      if (err instanceof ApiError && err.status !== 401) setError(err.message);
      else onError(err);
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="mb-6 space-y-5 border border-ink bg-white p-5 sm:p-7">
      <div>
        <h2 className="text-xl font-bold">Add an order from WhatsApp</h2>
        <p className="mt-1 text-mute">Read the prescription in the chat and type what it says. Keep the photo in WhatsApp; do not upload it here. The same food rules and approval apply.</p>
      </div>
      {error && <p role="alert" className="border border-terra p-3">{error}</p>}
      <fieldset className="grid gap-4 md:grid-cols-3">
        <legend className="mb-2 font-bold">Family</legend>
        <label className="block"><span className="label">Patient name</span><input className="field" required minLength={2} maxLength={80} value={form.patient_name} onChange={set("patient_name")} /></label>
        <label className="block"><span className="label">WhatsApp number</span><input className="field" required type="tel" maxLength={20} value={form.phone} onChange={set("phone")} /></label>
        <label className="block"><span className="label">Referred by (doctor or clinic)</span><input className="field" maxLength={80} value={form.referred_by} onChange={set("referred_by")} /></label>
        <label className="block md:col-span-2"><span className="label">Delivery address</span><input className="field" required minLength={8} maxLength={400} value={form.address} onChange={set("address")} /></label>
        <label className="block"><span className="label">Food allergies</span><input className="field" maxLength={300} placeholder="None" value={form.allergies} onChange={set("allergies")} /></label>
      </fieldset>
      <fieldset className="grid gap-4 md:grid-cols-3">
        <legend className="mb-2 font-bold">From the prescription</legend>
        <label className="block"><span className="label">Condition</span>
          <select className="field" value={form.condition} onChange={set("condition")}>
            <optgroup label="Has a protocol">{protocols.map((p) => <option key={p.code} value={p.code}>{p.name}</option>)}</optgroup>
            <optgroup label="Personal plan only">{personal.filter((p) => p.code !== "child").map((p) => <option key={p.code} value={p.code}>{p.name}</option>)}</optgroup>
            <optgroup label="Other"><option value="other">Something else</option><option value="unknown">Not written</option></optgroup>
          </select>
        </label>
        <label className="block md:col-span-2"><span className="label">Diagnosis, exactly as written</span><input className="field" required minLength={2} maxLength={200} value={form.diagnosis_as_written} onChange={set("diagnosis_as_written")} /></label>
        <label className="block"><span className="label">Age</span>
          <select className="field" value={form.age_band} onChange={set("age_band")}><option value="adult">12 to 64</option><option value="senior">65 or over</option><option value="child">Under 12</option><option value="unknown">Not written</option></select>
        </label>
        <label className="block"><span className="label">Fever</span>
          <select className="field" value={form.fever_status} onChange={set("fever_status")}><option value="unknown">Not written</option><option value="active_high">High (101 F or more)</option><option value="recovering">Settling</option><option value="afebrile">No fever</option></select>
        </label>
        <label className="block"><span className="label">Medicines, one per line</span><textarea className="field" rows={3} value={form.medicines} onChange={set("medicines")} /></label>
        <fieldset className="md:col-span-3"><legend className="label">Also has</legend>
          <div className="grid grid-cols-2 gap-x-6 sm:grid-cols-3 lg:grid-cols-4">
            {COMORBIDITIES.map((c) => <label key={c} className="flex min-h-11 items-center gap-2.5"><input type="checkbox" className="size-5 accent-sage" checked={com.includes(c)} onChange={() => setCom((v) => (v.includes(c) ? v.filter((x) => x !== c) : [...v, c]))} /> {words(c)}</label>)}
          </div>
        </fieldset>
        <label className="block md:col-span-3"><span className="label">Doctor&rsquo;s food advice, as written</span><input className="field" maxLength={400} value={form.doctor_diet_notes} onChange={set("doctor_diet_notes")} /></label>
      </fieldset>
      <fieldset className="space-y-3 border border-line bg-sand p-4">
        <legend className="font-bold">Consent</legend>
        <label className="block"><span className="label">How and when the family agreed</span><input className="field" required minLength={3} maxLength={200} placeholder="For example, WhatsApp, 2 Dec, 11 AM" value={form.consent_note} onChange={set("consent_note")} /></label>
        <label className="flex gap-3"><input type="checkbox" required checked={consent} onChange={(e) => setConsent(e.target.checked)} className="mt-1 size-5 shrink-0 accent-sage" /><span>The family agreed on WhatsApp that DocDabba may use this prescription only to plan meals, after reading our consent message.</span></label>
      </fieldset>
      <div className="flex flex-wrap gap-3">
        <button type="submit" disabled={busy || !consent} className="btn btn-primary">{busy ? "Saving..." : "Add order"}</button>
        <button type="button" onClick={onCancel} className="btn btn-line">Cancel</button>
      </div>
    </form>
  );
}
