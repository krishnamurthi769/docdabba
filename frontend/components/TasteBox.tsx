"use client";

import { Check, LoaderCircle } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { api, ApiError } from "@/lib/api";
import { WHATSAPP_NUMBER } from "@/lib/site";

interface Info { menu: { name: string; contains: string[] | null }[]; price: number | null; dates: string[] }
interface Booked { reference: string; date: string; slot: "morning" | "evening"; price: number | null }
const nice = (iso: string) => new Date(`${iso}T00:00`).toLocaleDateString("en-IN", { weekday: "long", day: "numeric", month: "long" });
const SLOT = { morning: "8:00 AM", evening: "7:00 PM" };
const EMPTY = { name: "", phone: "", address: "", allergies: "", date: "", slot: "evening" as "morning" | "evening" };

export function TasteBox() {
  const [info, setInfo] = useState<Info | null>(null);
  const [form, setForm] = useState(EMPTY);
  const [consent, setConsent] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [done, setDone] = useState<Booked | null>(null);

  useEffect(() => {
    api<Info>("/api/v1/taste").then((i) => { setInfo(i); setForm((f) => ({ ...f, date: i.dates[0] ?? "" })); }).catch(() => setError("We could not load the taste box just now. Please try again later."));
  }, []);
  const set = (k: keyof typeof EMPTY) => (e: { target: { value: string } }) => setForm((f) => ({ ...f, [k]: e.target.value }));

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      setDone(await api<Booked>("/api/v1/taste", { method: "POST", body: JSON.stringify({ ...form, consent }) }));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Something went wrong. Please try again.");
    } finally {
      setBusy(false);
    }
  }

  const price = info?.price ? `₹${info.price.toLocaleString("en-IN")}` : null;
  return (
    <div className="grid items-start gap-10 lg:grid-cols-[5fr_6fr] lg:gap-16">
      <div>
        <h1 className="text-3xl font-bold sm:text-5xl">Taste our cooking first.</h1>
        <p className="mt-5 text-lg text-mute">One box of the mild, home-style food we cook every day. Try it before you book a 7-day plan for someone you care for.</p>
        <section className="mt-8 card shadow-sm p-6">
          <h2 className="text-xl font-bold">In the taste box</h2>
          {info ? (
            <ul className="mt-3 space-y-2.5">
              {info.menu.map((d) => (
                <li key={d.name} className="flex gap-2.5"><Check size={20} className="mt-0.5 shrink-0 text-sage" aria-hidden /><span>{d.name}{d.contains?.length ? <span className="block text-sm text-mute">Contains {d.contains.join(", ")}</span> : null}</span></li>
              ))}
            </ul>
          ) : <p className="mt-3 text-mute">Loading...</p>}
          <p className="mt-5 border-t border-line pt-4 text-lg">{price ? <><strong>{price}</strong>, paid at the door by cash or UPI.</> : "We tell you the price when we call to confirm. You pay at the door."}</p>
          <p className="mt-2 text-sm text-mute">No milk, wheat, nuts, soy or sesame in this box, but it is made in a kitchen that also uses them. It has moong dal, rice and fruit.</p>
        </section>
        <p className="mt-6 text-mute">This is a sample of our cooking, not a diet plan. For someone who is unwell, <Link href="/menu" className="font-semibold underline underline-offset-4">book a plan</Link> so a dietitian can check their doctor&rsquo;s advice.</p>
      </div>

      {done ? (
        <div role="status" className="border border-sage bg-white p-7">
          <p className="flex items-center gap-2 text-lg font-bold text-sage"><Check size={22} aria-hidden /> Request received</p>
          <dl className="my-5 border-y border-line py-4"><dt className="text-mute">Your reference</dt><dd className="text-3xl font-bold tracking-wide">{done.reference}</dd></dl>
          <p className="text-lg">{nice(done.date)}, {SLOT[done.slot]}.</p>
          <p className="mt-3">We will call you before we cook it, to confirm{done.price ? "" : " and tell you the price"}. Nothing is cooked until then.</p>
          <p className="mt-3">To check it or cancel it, open <Link href="/track" className="font-semibold underline underline-offset-4">Track order</Link> with this reference and your mobile number.</p>
          {WHATSAPP_NUMBER && <a href={`https://wa.me/${WHATSAPP_NUMBER}`} target="_blank" rel="noopener noreferrer" className="btn btn-line mt-6 w-full">Message us on WhatsApp</a>}
        </div>
      ) : (
        <form onSubmit={submit} className="space-y-5 card shadow-sm p-6 sm:p-8">
          <h2 className="text-xl font-bold">Ask for a taste box</h2>
          {error && <p role="alert" className="border border-terra p-3">{error}</p>}
          <div className="grid gap-5 sm:grid-cols-2">
            <label className="block"><span className="label">Your name</span><input className="field" required minLength={2} maxLength={80} autoComplete="name" value={form.name} onChange={set("name")} /></label>
            <label className="block"><span className="label">Mobile number</span><input className="field" required type="tel" inputMode="tel" maxLength={20} autoComplete="tel" value={form.phone} onChange={set("phone")} /></label>
          </div>
          <label className="block"><span className="label">Delivery address</span><textarea className="field" required minLength={8} maxLength={400} rows={2} autoComplete="street-address" value={form.address} onChange={set("address")} /></label>
          <div className="grid gap-5 sm:grid-cols-2">
            <label className="block"><span className="label">Day</span>
              <select className="field" required value={form.date} onChange={set("date")}>{info?.dates.map((d) => <option key={d} value={d}>{nice(d)}</option>)}</select>
            </label>
            <fieldset><legend className="label">Time</legend>
              <div className="flex gap-6">{(["morning", "evening"] as const).map((s) => <label key={s} className="flex min-h-12 items-center gap-2.5"><input type="radio" name="slot" className="size-5 accent-sage" checked={form.slot === s} onChange={() => setForm((f) => ({ ...f, slot: s }))} /> {SLOT[s]}</label>)}</div>
            </fieldset>
          </div>
          <label className="block"><span className="label">Food allergies (optional)</span><input className="field" maxLength={300} placeholder="For example, peanuts" value={form.allergies} onChange={set("allergies")} /></label>
          <label className="flex cursor-pointer gap-3 border border-line bg-sand p-4 text-[0.9375rem] leading-relaxed">
            <input type="checkbox" required checked={consent} onChange={(e) => setConsent(e.target.checked)} className="mt-1 size-5 shrink-0 accent-sage" />
            <span>DocDabba may call me on this number about this box. My details are deleted after 90 days. <Link href="/privacy" target="_blank" className="underline underline-offset-2">Privacy</Link></span>
          </label>
          <button type="submit" disabled={busy || !consent || !info} className="btn btn-primary w-full">{busy ? <LoaderCircle size={18} className="animate-spin" aria-hidden /> : null} Ask for a taste box</button>
          <p className="text-sm text-mute">One taste box per number a month. Choose a day at least one evening ahead; the next day&rsquo;s cooking is fixed at 8 PM.</p>
        </form>
      )}
    </div>
  );
}
