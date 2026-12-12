"use client";

import { Check, ChefHat, Clock, Printer, Search, Users, X } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { api, ApiError } from "@/lib/api";
import { GROUPS, picture, protocols, recipes, type RecipeInfo } from "@/lib/catalogue";

const ALLERGENS = ["milk", "wheat or gluten", "nuts", "soy", "sesame"];
const short = (a: string) => (a === "wheat or gluten" ? "Wheat" : a[0]!.toUpperCase() + a.slice(1));
interface Family { id: number; by: string; title: string; ingredients: string; method: string; conditions: string[]; note: string; may_contain: string[] }

/** Home cooking that suits recovery. It supports a doctor's treatment; it never replaces it. */
export function Recipes() {
  const [group, setGroup] = useState("");
  const [avoid, setAvoid] = useState<string[]>([]);
  const [query, setQuery] = useState("");
  const [open, setOpen] = useState<RecipeInfo | null>(null);
  const [learn, setLearn] = useState<RecipeInfo | null>(null);
  const [family, setFamily] = useState<Family[]>([]);

  useEffect(() => {
    const q = new URLSearchParams(window.location.search);
    const f = protocols.find((p) => p.code === q.get("for")); if (f) setGroup(f.package);
    const d = q.get("dish"); const r = recipes.find((x) => x.id === d); if (r) setOpen(r);
    api<Family[]>("/api/v1/family-recipes").then(setFamily).catch(() => setFamily([]));
  }, []);

  const codes = useMemo(() => new Set(protocols.filter((p) => p.package === group).map((p) => p.code)), [group]);
  const fits = (conditions: string[]) => !group || conditions.some((c) => codes.has(c));
  const shown = useMemo(() => {
    const words = query.trim().toLowerCase();
    return recipes.filter((r) => fits(r.conditions) && !r.contains?.some((a) => avoid.includes(a))
      && (!words || `${r.name} ${r.ingredients.join(" ")}`.toLowerCase().includes(words)));
  }, [codes, avoid, query]); // eslint-disable-line react-hooks/exhaustive-deps
  const familyShown = family.filter((f) => fits(f.conditions) && !f.may_contain.some((a) => avoid.includes(a)));

  return (
    <div className="mx-auto max-w-6xl">
      <div className="flex flex-wrap items-center gap-3">
        <div className="no-bar -mx-5 flex min-w-0 flex-1 gap-2 overflow-x-auto px-5 pb-1 sm:mx-0 sm:px-0">
          {[["", "All"], ...GROUPS.map((g) => [g.code, GROUP_SHORT[g.code] ?? g.title])].map(([c, label]) => (
            <button key={c} type="button" aria-pressed={group === c} onClick={() => setGroup(c!)}
              className={`chip shrink-0 ${group === c ? "border-ink! bg-ink! text-cream" : ""}`}>{label}</button>
          ))}
        </div>
        <label className="relative w-full sm:w-72"><span className="sr-only">Search</span>
          <Search size={18} className="absolute top-1/2 left-4 -translate-y-1/2 text-mute" aria-hidden />
          <input className="field rounded-full! pl-11!" type="search" placeholder="Search, such as moong" value={query} onChange={(e) => setQuery(e.target.value)} />
        </label>
      </div>
      <div className="mt-4 flex flex-wrap items-center gap-1.5" role="group" aria-label="I avoid">
        <span className="mr-1 text-sm font-semibold text-mute">I avoid</span>
        {ALLERGENS.map((a) => (
          <button key={a} type="button" aria-pressed={avoid.includes(a)} onClick={() => setAvoid((v) => (v.includes(a) ? v.filter((x) => x !== a) : [...v, a]))}
            className={`min-h-9 rounded-full border px-3 text-sm font-semibold ${avoid.includes(a) ? "border-terra bg-terra text-white" : "border-line bg-white hover:border-ink"}`}>{short(a)}</button>
        ))}
        <span className="ml-auto text-sm text-mute" aria-live="polite">{shown.length} {shown.length === 1 ? "recipe" : "recipes"}</span>
      </div>

      <ul key={group + avoid.join() + query} className="rise mt-6 grid grid-cols-2 gap-4 sm:gap-5 lg:grid-cols-4">
        {shown.map((r, i) => {
          const pic = picOf(r, i);
          return (
            <li key={r.id}>
              <button type="button" onClick={() => setOpen(r)} className="card group flex h-full w-full flex-col overflow-hidden text-left transition-all duration-300 hover:-translate-y-1 hover:shadow-xl">
                <span className="relative block aspect-[4/3] w-full overflow-hidden">
                  <Image src={pic.src} alt="" fill sizes="(min-width: 1024px) 18rem, 50vw" className="object-cover transition-transform duration-700 group-hover:scale-110" />
                  <span className="absolute bottom-2 left-2 flex items-center gap-1 rounded-full bg-white/95 px-2.5 py-1 text-xs font-bold"><Clock size={13} aria-hidden /> {r.minutes} min</span>
                </span>
                <span className="flex flex-1 flex-col p-4">
                  <span className="leading-snug font-bold">{r.name}</span>
                  {r.contains?.length ? <span className="mt-1 text-xs text-terra">Has {r.contains.map(short).join(", ").toLowerCase()}</span> : null}
                </span>
              </button>
            </li>
          );
        })}
      </ul>
      {shown.length === 0 && <p className="card mt-6 p-8 text-center text-mute">Nothing matches. Try fewer filters.</p>}

      <section className="mt-20">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div><h2 className="text-3xl font-extrabold tracking-tight sm:text-4xl">From family <span className="serif-i text-terra">kitchens.</span></h2><p className="mt-2 text-mute">Checked by our dietitian first.</p></div>
          <ShareRecipe />
        </div>
        {familyShown.length === 0 ? <p className="card mt-6 p-8 text-center text-mute">None yet. Be the first to share one.</p> : (
          <ul className="mt-6 grid gap-4 md:grid-cols-2">
            {familyShown.map((f) => (
              <li key={f.id} className="card p-6">
                <p className="text-lg font-bold">{f.title}</p>
                <p className="text-sm text-mute">From {f.by}&rsquo;s kitchen</p>
                {f.may_contain.length > 0 && <p className="mt-2 text-sm font-semibold text-terra">May contain {f.may_contain.join(", ")}</p>}
                <h3 className="mt-4 font-semibold">Ingredients</h3><p className="whitespace-pre-line">{f.ingredients}</p>
                <h3 className="mt-3 font-semibold">Method</h3><p className="whitespace-pre-line">{f.method}</p>
                {f.note && <p className="mt-4 rounded-2xl bg-sand p-4 text-sm"><strong>Our dietitian:</strong> {f.note}</p>}
              </li>
            ))}
          </ul>
        )}
      </section>
      <p className="mt-12 text-center text-sm text-mute">Use boiled or filtered water. Eat it the same day. Very unwell? Call your doctor or 108. <Link href="/menu" className="font-semibold text-ink underline underline-offset-4">Or let us cook it</Link>.</p>

      {open && <RecipeDialog r={open} onClose={() => setOpen(null)} onLearn={() => { setLearn(open); setOpen(null); }} />}
      {learn && <LearnDialog r={learn} onClose={() => setLearn(null)} />}
    </div>
  );
}

const GROUP_SHORT: Record<string, string> = { typhoid: "Fever", digestive: "Stomach", post_surgery: "Surgery", maternity: "New mother", long_term: "Long-term" };
const picOf = (r: RecipeInfo, i: number) => picture(r.conditions[0] ?? "", i);

function Shell({ title, onClose, children, pic }: { title: string; onClose: () => void; children: React.ReactNode; pic?: { src: string; alt: string } }) {
  useEffect(() => {
    const key = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", key);
    document.body.style.overflow = "hidden";
    return () => { window.removeEventListener("keydown", key); document.body.style.overflow = ""; };
  }, [onClose]);
  return (
    <div role="dialog" aria-modal="true" aria-label={title} className="fixed inset-0 z-[60] flex items-end justify-center bg-black/50 backdrop-blur-sm sm:items-center sm:p-6 print:static print:bg-white" onClick={(e) => e.target === e.currentTarget && onClose()}>
      <div className="rise max-h-[92dvh] w-full overflow-y-auto rounded-t-[2rem] bg-cream shadow-2xl sm:max-w-2xl sm:rounded-[2rem] print:max-h-none">
        {pic && <div className="relative h-44 sm:h-56"><Image src={pic.src} alt={pic.alt} fill sizes="42rem" className="object-cover" /></div>}
        <div className="p-6 sm:p-8">
          <div className="flex items-start justify-between gap-4"><h2 className="text-2xl font-extrabold tracking-tight sm:text-3xl">{title}</h2>
            <button type="button" onClick={onClose} aria-label="Close" className="no-print grid size-11 shrink-0 place-items-center rounded-full bg-sand hover:bg-line"><X size={20} /></button></div>
          {children}
        </div>
      </div>
    </div>
  );
}

function RecipeDialog({ r, onClose, onLearn }: { r: RecipeInfo; onClose: () => void; onLearn: () => void }) {
  return (
    <Shell title={r.name} onClose={onClose} pic={picOf(r, 0)}>
      <p className="mt-3 flex flex-wrap items-center gap-2 text-sm">
        <span className="chip min-h-0! py-1"><Clock size={15} aria-hidden /> {r.minutes} min</span>
        <span className="chip min-h-0! py-1"><Users size={15} aria-hidden /> 1 portion</span>
        {r.contains?.length ? <span className="chip min-h-0! border-terra! py-1 text-terra">Has {r.contains.join(", ")}</span> : null}
      </p>
      <h3 className="mt-6 text-lg font-bold">You need</h3>
      <ul className="mt-2 grid gap-1.5 sm:grid-cols-2">{r.ingredients.map((i) => <li key={i} className="flex gap-2"><Check size={18} className="mt-0.5 shrink-0 text-sage" aria-hidden /> {i}</li>)}</ul>
      <h3 className="mt-6 text-lg font-bold">Method</h3>
      <ol className="mt-3 space-y-3">{r.steps.map((s, i) => <li key={s} className="flex gap-3"><span className="grid size-7 shrink-0 place-items-center rounded-full bg-terra text-sm font-bold text-white">{i + 1}</span><span>{s}</span></li>)}</ol>
      <p className="mt-6 rounded-2xl bg-white p-4"><strong>To serve:</strong> {r.serve}</p>
      <p className="mt-3 text-sm text-mute">Your doctor and dietitian decide what suits you.</p>
      <div className="no-print mt-6 flex flex-wrap gap-3">
        <button type="button" onClick={onLearn} className="btn btn-primary"><ChefHat size={18} aria-hidden /> Learn it with our cook</button>
        <button type="button" onClick={() => window.print()} className="btn btn-line"><Printer size={18} aria-hidden /> Print</button>
      </div>
    </Shell>
  );
}

function LearnDialog({ r, onClose }: { r: RecipeInfo; onClose: () => void }) {
  const [form, setForm] = useState({ name: "", phone: "", how: "video", when: "", note: "" });
  const [extra, setExtra] = useState<string[]>([]);
  const [consent, setConsent] = useState(false);
  const [state, setState] = useState<"idle" | "busy" | "done">("idle");
  const [error, setError] = useState("");
  const set = (k: keyof typeof form) => (e: { target: { value: string } }) => setForm((f) => ({ ...f, [k]: e.target.value }));
  async function send(e: React.FormEvent) {
    e.preventDefault();
    setState("busy"); setError("");
    try {
      await api("/api/v1/cooking-help", { method: "POST", body: JSON.stringify({ ...form, dishes: [r.id, ...extra], consent }) });
      setState("done");
    } catch (err) { setError(err instanceof ApiError ? err.message : "Something went wrong."); setState("idle"); }
  }
  return (
    <Shell title="Learn to cook it with us" onClose={onClose}>
      {state === "done" ? (
        <div role="status" className="mt-4 space-y-3"><p className="text-lg">Thank you. Our cook will call you on WhatsApp to fix a time and show you how to make <strong>{r.name}</strong>.</p>
          <button type="button" onClick={onClose} className="btn btn-primary">Done</button></div>
      ) : (
        <form onSubmit={send} className="mt-4 space-y-4">
          <p className="text-mute">Our cook shows you, step by step, on a phone or video call. Pick a time that suits you.</p>
          {error && <p role="alert" className="rounded-xl border border-terra bg-white p-3">{error}</p>}
          <p><strong>{r.name}</strong></p>
          <label className="block"><span className="label">Add other dishes (optional, up to 4)</span>
            <select className="field" value="" onChange={(e) => e.target.value && extra.length < 4 && setExtra((v) => [...new Set([...v, e.target.value])])}>
              <option value="">Choose a dish</option>{recipes.filter((x) => x.id !== r.id && !extra.includes(x.id)).map((x) => <option key={x.id} value={x.id}>{x.name}</option>)}
            </select>
          </label>
          {extra.length > 0 && <ul className="flex flex-wrap gap-2">{extra.map((id) => <li key={id}><button type="button" onClick={() => setExtra((v) => v.filter((x) => x !== id))} className="min-h-11 rounded-full border border-ink bg-white px-4 text-sm">{recipes.find((x) => x.id === id)?.name} ✕</button></li>)}</ul>}
          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block"><span className="label">Your name</span><input className="field" required minLength={2} maxLength={80} autoComplete="name" value={form.name} onChange={set("name")} /></label>
            <label className="block"><span className="label">WhatsApp number</span><input className="field" required type="tel" maxLength={20} autoComplete="tel" value={form.phone} onChange={set("phone")} /></label>
          </div>
          <fieldset><legend className="label">How</legend><div className="flex gap-6">{(["video", "call"] as const).map((h) => <label key={h} className="flex min-h-11 items-center gap-2.5"><input type="radio" name="how" className="size-5 accent-sage" checked={form.how === h} onChange={() => setForm((f) => ({ ...f, how: h }))} /> {h === "video" ? "Video call" : "Phone call"}</label>)}</div></fieldset>
          <label className="block"><span className="label">Good time for you (optional)</span><input className="field" maxLength={80} placeholder="For example, weekday evenings" value={form.when} onChange={set("when")} /></label>
          <label className="flex cursor-pointer gap-3 rounded-2xl bg-sand p-4 text-[0.9375rem]"><input type="checkbox" required checked={consent} onChange={(e) => setConsent(e.target.checked)} className="mt-1 size-5 shrink-0 accent-sage" /><span>DocDabba may contact me on this number about cooking help. My details are deleted after 90 days. <Link href="/privacy" target="_blank" className="underline underline-offset-2">Privacy</Link></span></label>
          <button type="submit" disabled={state === "busy" || !consent} className="btn btn-primary w-full">Ask for cooking help</button>
        </form>
      )}
    </Shell>
  );
}

function ShareRecipe() {
  const [open, setOpen] = useState(false);
  const empty = { name: "", phone: "", title: "", ingredients: "", method: "", suggested_for: "" };
  const [form, setForm] = useState(empty);
  const [consent, setConsent] = useState(false);
  const [state, setState] = useState<"idle" | "busy" | "done">("idle");
  const [error, setError] = useState("");
  const set = (k: keyof typeof empty) => (e: { target: { value: string } }) => setForm((f) => ({ ...f, [k]: e.target.value }));
  async function send(e: React.FormEvent) {
    e.preventDefault(); setState("busy"); setError("");
    try { await api("/api/v1/family-recipes", { method: "POST", body: JSON.stringify({ ...form, consent }) }); setState("done"); setForm(empty); }
    catch (err) { setError(err instanceof ApiError ? err.message : "Something went wrong."); setState("idle"); }
  }
  return (
    <>
      <button type="button" onClick={() => { setState("idle"); setOpen(true); }} className="btn btn-line bg-white">Share your family recipe</button>
      {open && (
        <Shell title="Share your family recipe" onClose={() => setOpen(false)}>
          {state === "done" ? (
            <div role="status" className="mt-4 space-y-3"><p className="text-lg">Thank you. Our dietitian will read it. If it suits recovery, it will appear here with your first name.</p><button type="button" onClick={() => setOpen(false)} className="btn btn-primary">Done</button></div>
          ) : (
            <form onSubmit={send} className="mt-4 space-y-4">
              <p className="text-mute">A mild dish your family makes when someone is recovering. Please do not say it cures anything; food supports recovery, the doctor treats the illness.</p>
              {error && <p role="alert" className="rounded-xl border border-terra bg-white p-3">{error}</p>}
              <label className="block"><span className="label">Name of the dish</span><input className="field" required minLength={3} maxLength={120} value={form.title} onChange={set("title")} /></label>
              <label className="block"><span className="label">Ingredients, one per line</span><textarea className="field" required minLength={10} maxLength={2000} rows={4} value={form.ingredients} onChange={set("ingredients")} /></label>
              <label className="block"><span className="label">How to make it</span><textarea className="field" required minLength={20} maxLength={4000} rows={5} value={form.method} onChange={set("method")} /></label>
              <label className="block"><span className="label">When does your family make it? (optional)</span><input className="field" maxLength={200} placeholder="For example, after fever" value={form.suggested_for} onChange={set("suggested_for")} /></label>
              <div className="grid gap-4 sm:grid-cols-2">
                <label className="block"><span className="label">Your name</span><input className="field" required minLength={2} maxLength={80} value={form.name} onChange={set("name")} /></label>
                <label className="block"><span className="label">WhatsApp number</span><input className="field" required type="tel" maxLength={20} value={form.phone} onChange={set("phone")} /></label>
              </div>
              <label className="flex cursor-pointer gap-3 rounded-2xl bg-sand p-4 text-[0.9375rem]"><input type="checkbox" required checked={consent} onChange={(e) => setConsent(e.target.checked)} className="mt-1 size-5 shrink-0 accent-sage" /><span>DocDabba may publish this recipe with my first name after its dietitian checks it. My number is used only to ask me about it, and is removed when it is published.</span></label>
              <button type="submit" disabled={state === "busy" || !consent} className="btn btn-primary w-full">Send to our dietitian</button>
            </form>
          )}
        </Shell>
      )}
    </>
  );
}
