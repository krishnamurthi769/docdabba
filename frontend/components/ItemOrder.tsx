"use client";

import { ArrowRight, Check, LoaderCircle, Minus, Plus, ShoppingBag } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { api, ApiError } from "@/lib/api";
import { WHATSAPP_NUMBER } from "@/lib/site";
import { Reveal } from "./home/Reveal";

interface Offer { code: string; name: string; contains: string[] | null; price: number | null }
interface Info { items: Offer[]; dates: string[]; max_quantity: number }
interface Booked { reference: string; date: string; slot: "morning" | "evening"; price: number | null }
const nice = (iso: string) => new Date(`${iso}T00:00`).toLocaleDateString("en-IN", { weekday: "short", day: "numeric", month: "short" });
const SLOT = { morning: "8 AM", evening: "7 PM" };
const EMPTY = { name: "", phone: "", address: "", allergies: "", date: "", slot: "morning" as "morning" | "evening" };
const PIC: Record<string, string> = {
  ganji: "/images/rice-porridge.jpg", kanji_moong: "/images/plan-curd-rice.jpg", ragi_malt: "/images/food-ragi.jpg",
  moong_soup: "/images/plan-soup.jpg", hot_water: "/images/steel-dabba.jpg",
};

/** A small shop: pick items, then one short form. No prescription needed. */
export function ItemOrder() {
  const [info, setInfo] = useState<Info | null>(null);
  const [failed, setFailed] = useState(false);
  const [form, setForm] = useState(EMPTY);
  const [qty, setQty] = useState<Record<string, number>>({});
  const [consent, setConsent] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [done, setDone] = useState<Booked | null>(null);
  const details = useRef<HTMLFormElement>(null);
  const [formSeen, setFormSeen] = useState(false);

  useEffect(() => {
    api<Info>("/api/v1/items").then((i) => { setInfo(i); setForm((f) => ({ ...f, date: i.dates[0] ?? "" })); }).catch(() => setFailed(true));
  }, []);
  const set = (k: keyof typeof EMPTY) => (e: { target: { value: string } }) => setForm((f) => ({ ...f, [k]: e.target.value }));
  const change = (code: string, by: number) => setQty((q) => ({ ...q, [code]: Math.max(0, Math.min(info?.max_quantity ?? 4, (q[code] ?? 0) + by)) }));
  const chosen = Object.fromEntries(Object.entries(qty).filter(([, n]) => n > 0));
  const offers = info?.items ?? [];
  const count = Object.values(chosen).reduce((a, b) => a + b, 0);
  useEffect(() => {
    const el = details.current;
    if (!el) return;
    const seen = new IntersectionObserver(([e]) => setFormSeen(!!e?.isIntersecting), { rootMargin: "0px 0px -15% 0px" });
    seen.observe(el);
    return () => seen.disconnect();
  }, [count > 0]);
  const priced = Object.keys(chosen).every((c) => offers.find((o) => o.code === c)?.price);
  const total = Object.entries(chosen).reduce((sum, [c, n]) => sum + (offers.find((o) => o.code === c)?.price ?? 0) * n, 0);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      setDone(await api<Booked>("/api/v1/items", { method: "POST", body: JSON.stringify({ ...form, items: chosen, consent }) }));
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Something went wrong. Please try again.");
    } finally {
      setBusy(false);
    }
  }

  if (done)
    return (
      <div role="status" className="card mx-auto max-w-md p-8 text-center shadow-xl">
        <span className="mx-auto grid size-16 place-items-center rounded-full bg-sage text-white"><Check size={32} aria-hidden /></span>
        <p className="mt-5 text-2xl font-bold">Order received</p>
        <p className="mt-1 text-mute">{nice(done.date)}, {SLOT[done.slot]}</p>
        <p className="mt-5 rounded-2xl bg-sand py-4 text-3xl font-bold tracking-wide">{done.reference}</p>
        <p className="mt-5">We call you to confirm before we cook{done.price ? "" : ", and tell you the price"}. Pay at the door.</p>
        <div className="mt-6 grid gap-2">
          <Link href="/track" className="btn btn-primary">Track it</Link>
          {WHATSAPP_NUMBER && <a href={`https://wa.me/${WHATSAPP_NUMBER}`} target="_blank" rel="noopener noreferrer" className="btn btn-line">WhatsApp us</a>}
        </div>
      </div>
    );

  return (
    <div>
      {failed && <p role="alert" className="card mb-6 border-terra! p-4">We could not load the list just now. Please try again in a minute.</p>}
      {!info && !failed && <div className="grid place-items-center py-20"><LoaderCircle size={32} className="animate-spin text-sage" aria-label="Loading" /></div>}

      {info && (
        <Reveal className="grid grid-cols-2 gap-4 sm:gap-6 lg:grid-cols-5">
          {offers.map((o) => {
            const n = qty[o.code] ?? 0;
            return (
              <article key={o.code} data-reveal className={`card group overflow-hidden transition-all duration-300 ${n ? "ring-2 ring-terra" : "hover:-translate-y-1 hover:shadow-xl"}`}>
                <div className="relative aspect-square overflow-hidden">
                  <Image src={PIC[o.code] ?? "/images/plan-soup.jpg"} alt="" fill sizes="(min-width: 1024px) 15rem, 50vw" className="object-cover transition-transform duration-700 group-hover:scale-110" />
                  {n > 0 && <span className="absolute top-3 right-3 grid size-8 place-items-center rounded-full bg-terra font-bold text-white shadow">{n}</span>}
                </div>
                <div className="p-4">
                  <h2 className="leading-snug font-bold">{o.name}</h2>
                  <p className="mt-1 text-sm text-mute">{o.price ? `₹${o.price}` : "Price on call"}</p>
                  {n === 0 ? (
                    <button type="button" onClick={() => change(o.code, 1)} className="mt-3 flex min-h-11 w-full items-center justify-center gap-1.5 rounded-full border border-terra font-bold text-terra transition-colors hover:bg-terra hover:text-white">
                      <Plus size={18} aria-hidden /> Add<span className="sr-only"> {o.name}</span>
                    </button>
                  ) : (
                    <div className="mt-3 flex min-h-11 items-center justify-between rounded-full bg-terra px-1 text-white">
                      <button type="button" aria-label={`One less ${o.name}`} onClick={() => change(o.code, -1)} className="grid size-10 place-items-center rounded-full hover:bg-white/15"><Minus size={18} aria-hidden /></button>
                      <span aria-live="polite" className="font-bold">{n}</span>
                      <button type="button" aria-label={`One more ${o.name}`} onClick={() => change(o.code, 1)} disabled={n >= info.max_quantity} className="grid size-10 place-items-center rounded-full hover:bg-white/15 disabled:opacity-40"><Plus size={18} aria-hidden /></button>
                    </div>
                  )}
                </div>
              </article>
            );
          })}
        </Reveal>
      )}

      <p className="mt-6 text-center text-sm text-mute">Everyday light food, not a diet plan. Unwell? <Link href="/menu" className="font-semibold text-ink underline underline-offset-4">Book a plan</Link>, so a dietitian checks first.</p>

      {count > 0 && (
        <form ref={details} onSubmit={submit} className="card mx-auto mt-12 max-w-2xl scroll-mt-28 space-y-5 p-6 shadow-sm sm:p-8">
          <h2 className="text-2xl font-bold">Where and when?</h2>
          {error && <p role="alert" className="rounded-xl border border-terra p-3">{error}</p>}
          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block"><span className="label">Name</span><input className="field" required minLength={2} maxLength={80} autoComplete="name" value={form.name} onChange={set("name")} /></label>
            <label className="block"><span className="label">Mobile</span><input className="field" required type="tel" inputMode="tel" maxLength={20} autoComplete="tel" value={form.phone} onChange={set("phone")} /></label>
          </div>
          <label className="block"><span className="label">Address</span><textarea className="field" required minLength={8} maxLength={400} rows={2} autoComplete="street-address" value={form.address} onChange={set("address")} /></label>
          <fieldset className="min-w-0">
            <legend className="label">Day</legend>
            <div className="no-bar flex gap-2 overflow-x-auto pb-1 sm:flex-wrap sm:overflow-visible">
              {info?.dates.slice(0, 7).map((d) => (
                <button key={d} type="button" aria-pressed={form.date === d} onClick={() => setForm((f) => ({ ...f, date: d }))}
                  className={`chip shrink-0 ${form.date === d ? "border-ink! bg-ink! text-cream" : ""}`}>{nice(d)}</button>
              ))}
            </div>
          </fieldset>
          <fieldset>
            <legend className="label">Time</legend>
            <div className="flex gap-2">
              {(["morning", "evening"] as const).map((s) => (
                <button key={s} type="button" aria-pressed={form.slot === s} onClick={() => setForm((f) => ({ ...f, slot: s }))}
                  className={`chip ${form.slot === s ? "border-ink! bg-ink! text-cream" : ""}`}>{SLOT[s]}</button>
              ))}
            </div>
          </fieldset>
          <label className="block"><span className="label">Allergies (optional)</span><input className="field" maxLength={300} placeholder="For example, peanuts" value={form.allergies} onChange={set("allergies")} /></label>
          <label className="flex cursor-pointer gap-3 rounded-2xl bg-sand p-4 text-[0.9375rem]">
            <input type="checkbox" required checked={consent} onChange={(e) => setConsent(e.target.checked)} className="mt-1 size-5 shrink-0 accent-sage" />
            <span>You may call me about this order. Delete my details after 90 days. <Link href="/privacy" target="_blank" className="underline underline-offset-2">Privacy</Link></span>
          </label>
          <button type="submit" disabled={busy || !consent} className="btn btn-primary w-full">{busy && <LoaderCircle size={18} className="animate-spin" aria-hidden />} Place order</button>
        </form>
      )}

      {count > 0 && !formSeen && (
        <div className="fixed inset-x-3 bottom-24 z-30 mx-auto max-w-lg lg:bottom-6">
          <button type="button" onClick={() => details.current?.scrollIntoView({ behavior: "smooth" })}
            className="rise flex w-full items-center gap-3 rounded-2xl bg-ink px-5 py-3.5 text-left text-cream shadow-2xl">
            <ShoppingBag size={22} aria-hidden />
            <span className="flex-1"><strong>{count} {count === 1 ? "item" : "items"}</strong><span className="text-cream/70"> &middot; {priced ? `₹${total.toLocaleString("en-IN")}` : "price on call"}</span></span>
            <span className="flex items-center gap-1 font-bold">Continue <ArrowRight size={18} aria-hidden /></span>
          </button>
        </div>
      )}
    </div>
  );
}
