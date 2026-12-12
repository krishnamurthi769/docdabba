"use client";

import { useState } from "react";
import { api, ApiError } from "@/lib/api";

const EMPTY = { clinic_name: "", contact_name: "", phone: "", city: "", message: "" };

export function TastingBoxForm() {
  const [form, setForm] = useState(EMPTY);
  const [state, setState] = useState<"idle" | "sending" | "sent">("idle");
  const [error, setError] = useState("");
  const set = (k: keyof typeof EMPTY) => (e: { target: { value: string } }) => setForm((f) => ({ ...f, [k]: e.target.value }));

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setState("sending");
    try {
      await api("/api/v1/tasting-box", { method: "POST", body: JSON.stringify(form) });
      setForm(EMPTY);
      setState("sent");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Something went wrong. Please try again.");
      setState("idle");
    }
  }

  if (state === "sent")
    return (
      <div role="status" className="paper -rotate-1 p-8 text-ink">
        <p className="text-2xl font-bold">Request received.</p>
        <p className="mt-2 text-mute">We will call to fix a time for your tasting box.</p>
        <button type="button" onClick={() => setState("idle")} className="mt-5 min-h-11 font-semibold underline underline-offset-4">Send another request</button>
      </div>
    );

  return (
    <form onSubmit={submit} className="paper relative -rotate-1 space-y-4 p-6 pt-9 text-ink sm:p-8 sm:pt-10">
      <span aria-hidden className="absolute inset-x-0 top-3 border-t-2 border-dashed border-ink/20" />
      <p className="text-xs font-bold tracking-[0.2em] text-sage uppercase">Request slip</p>
      <h3 className="-mt-2 text-2xl font-extrabold">A free tasting box for your doctors</h3>
      {error && <p role="alert" className="rounded-xl border border-terra bg-white p-3 text-ink">{error}</p>}
      <div className="grid gap-4 sm:grid-cols-2">
        <label className="block"><span className="label">Clinic or hospital</span><input className="field" required minLength={2} maxLength={120} autoComplete="organization" value={form.clinic_name} onChange={set("clinic_name")} /></label>
        <label className="block"><span className="label">Your name</span><input className="field" required minLength={2} maxLength={80} autoComplete="name" value={form.contact_name} onChange={set("contact_name")} /></label>
        <label className="block"><span className="label">Phone</span><input className="field" required type="tel" maxLength={20} autoComplete="tel" value={form.phone} onChange={set("phone")} /></label>
        <label className="block"><span className="label">City or town</span><input className="field" required minLength={2} maxLength={80} autoComplete="address-level2" value={form.city} onChange={set("city")} /></label>
      </div>
      <label className="block"><span className="label">Anything we should know (optional)</span><textarea className="field" rows={2} maxLength={1000} value={form.message} onChange={set("message")} /></label>
      <button type="submit" disabled={state === "sending"} className="btn btn-primary w-full">{state === "sending" ? "Sending..." : "Request tasting box"}</button>
    </form>
  );
}
