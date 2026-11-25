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
      <div role="status" className="border border-white/25 p-8">
        <p className="text-2xl font-bold">Request received.</p>
        <p className="mt-2 text-white/75">We will call to fix a time for your tasting box.</p>
        <button type="button" onClick={() => setState("idle")} className="mt-5 min-h-11 font-semibold underline underline-offset-4">Send another request</button>
      </div>
    );

  return (
    <form onSubmit={submit} className="space-y-4 border border-white/25 p-6 sm:p-8">
      <h3 className="text-2xl font-bold">Request Free Doctor Tasting Box</h3>
      {error && <p role="alert" className="border border-terra-light bg-white p-3 text-ink">{error}</p>}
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
