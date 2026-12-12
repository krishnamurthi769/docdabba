"use client";

import { AlertTriangle, Check, CircleX, LoaderCircle, LogOut, Phone, Printer } from "lucide-react";
import Image from "next/image";
import { useCallback, useEffect, useState } from "react";
import { api, ApiError } from "@/lib/api";
import { recipeId } from "@/lib/catalogue";
import { WHATSAPP_NUMBER } from "@/lib/site";
import { stageName, type TasteStatus, type MenuDay, type MenuDish, type OrderState, type ServiceDay, type TrackOrder } from "@/lib/types";

const TRACK_KEY = "docdabba-track";
const TOKEN_KEY = "docdabba-track-token";
const rupees = (n: number) => `₹${n.toLocaleString("en-IN")}`;
const nice = (iso: string, long = false) =>
  new Date(`${iso}T00:00`).toLocaleDateString("en-IN", long ? { weekday: "long", day: "numeric", month: "long" } : { weekday: "short", day: "numeric", month: "short" });

const STEPS: [string, OrderState[]][] = [
  ["Dietitian review", ["REVIEW"]], ["Payment", ["PAY", "CHECKING"]], ["Meals", ["SCHEDULED", "ACTIVE"]], ["Complete", ["DONE"]],
];
const HEAD: Record<OrderState, string> = {
  REVIEW: "Your dietitian is reviewing the plan", PAY: "Your plan is approved. Please pay to start.", CHECKING: "We are checking your payment",
  SCHEDULED: "Payment received. Your meals are scheduled.", ACTIVE: "Your meals are on the way each day", DONE: "All seven days are complete", CANCELLED: "This order is cancelled",
};
const SUB: Record<OrderState, string> = {
  REVIEW: "Nothing is cooked until a Registered Dietitian approves it. We will message you when it is ready.",
  PAY: "Cooking starts after we confirm your payment.", CHECKING: "Our team matches it with the bank by hand. Your first delivery date appears here once it is confirmed.",
  SCHEDULED: "Two warm boxes a day, at 8 AM and 7 PM.", ACTIVE: "Two warm boxes a day, at 8 AM and 7 PM.",
  DONE: "We hope you are feeling stronger. Follow your doctor for what to eat next.", CANCELLED: "",
};

export function Track() {
  const [token, setToken] = useState<string | null>(null);
  const [order, setOrder] = useState<TrackOrder | null>(null);
  const [ready, setReady] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [form, setForm] = useState({ reference: "", phone: "" });
  const [tasteBox, setTasteBox] = useState<TasteStatus | null>(null);

  const leave = useCallback((message = "") => {
    try { sessionStorage.removeItem(TOKEN_KEY); sessionStorage.removeItem(TRACK_KEY); } catch { /* nothing saved */ }
    setToken(null);
    setOrder(null);
    setError(message);
  }, []);

  const signIn = useCallback(async (reference: string, phone: string) => {
    setBusy(true);
    setError("");
    try {
      const r = await api<{ token: string | null; order: TrackOrder | null; taste: TasteStatus | null }>("/api/v1/track", { method: "POST", body: JSON.stringify({ reference, phone }) });
      if (r.taste) {
        setTasteBox(r.taste); // shown as it is; nothing is kept in the browser
        return;
      }
      if (!r.token || !r.order) throw new ApiError("Something went wrong.", 500);
      try { sessionStorage.setItem(TOKEN_KEY, r.token); sessionStorage.removeItem(TRACK_KEY); } catch { /* keep it in memory only */ }
      setToken(r.token);
      setOrder(r.order);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Something went wrong.");
    } finally {
      setBusy(false);
      setReady(true);
    }
  }, []);

  useEffect(() => {
    let saved = "", handed: { reference: string; phone: string } | null = null;
    try {
      saved = sessionStorage.getItem(TOKEN_KEY) ?? "";
      handed = JSON.parse(sessionStorage.getItem(TRACK_KEY) ?? "null");
    } catch { /* storage is blocked: the form is shown */ }
    if (handed) {
      setForm(handed);
      void signIn(handed.reference, handed.phone);
    } else if (saved) {
      api<TrackOrder>("/api/v1/track", { token: saved })
        .then((o) => { setToken(saved); setOrder(o); })
        .catch(() => leave())
        .finally(() => setReady(true));
    } else setReady(true);
  }, [signIn, leave]);

  useEffect(() => {
    if (!token) return;
    const timer = setInterval(() => {
      if (document.hidden) return;
      api<TrackOrder>("/api/v1/track", { token }).then(setOrder).catch((e) => { if (e instanceof ApiError && e.status === 401) leave(e.message); });
    }, 30_000);
    return () => clearInterval(timer);
  }, [token, leave]);

  async function act(path: string, body: object = {}): Promise<boolean> {
    if (!token) return false;
    setBusy(true);
    setError("");
    try {
      setOrder(await api<TrackOrder>(`/api/v1/track/${path}`, { method: "POST", token, body: JSON.stringify(body) }));
      return true;
    } catch (e) {
      if (e instanceof ApiError && e.status === 401) leave(e.message);
      else setError(e instanceof ApiError ? e.message : "Something went wrong.");
      return false;
    } finally {
      setBusy(false);
    }
  }

  if (!ready) return <div role="status" className="grid place-items-center py-28"><LoaderCircle size={36} className="animate-spin text-sage" aria-label="Loading" /></div>;

  if (tasteBox)
    return <TasteView box={tasteBox} phone={form.phone} onChange={setTasteBox} onClose={() => { setTasteBox(null); setForm({ reference: "", phone: "" }); }} />;

  if (!order)
    return (
      <div className="glow grain relative overflow-hidden rounded-[2rem] p-5 sm:rounded-[2.5rem] sm:p-10 lg:p-14">
        <div className="relative grid items-center gap-10 lg:grid-cols-2">
          <div className="rise">
            <h1 className="text-4xl leading-[1.05] font-extrabold tracking-tight sm:text-6xl">Where is my <span className="serif-i text-terra">dabba?</span></h1>
            <p className="mt-4 text-lg text-mute">Your reference is in our WhatsApp message.</p>
            <form className="glass mt-8 max-w-md space-y-4 rounded-[1.75rem] p-5 sm:p-6" onSubmit={(e) => { e.preventDefault(); void signIn(form.reference, form.phone); }}>
              {error && (error.startsWith("Your record") ? <p role="status" className="rounded-xl border border-sage p-3.5">{error}</p> : <Alert>{error}</Alert>)}
              <label className="block"><span className="label">Booking reference</span><input className="field uppercase" required maxLength={20} autoCapitalize="characters" autoComplete="off" placeholder="DD-ABC234" value={form.reference} onChange={(e) => setForm({ ...form, reference: e.target.value })} /></label>
              <label className="block"><span className="label">Mobile number</span><input className="field" required type="tel" inputMode="tel" maxLength={20} autoComplete="tel" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} /></label>
              <button type="submit" disabled={busy} className="btn btn-primary w-full">{busy ? "Looking..." : "Track"}</button>
            </form>
          </div>
          <div className="relative mx-auto w-full max-w-md max-lg:hidden" role="img" aria-label="Example of an order on its way">
            <div className="relative aspect-[4/5] overflow-hidden rounded-[2rem] shadow-2xl">
              <Image src="/images/carrier-walk.jpg" alt="" fill sizes="28rem" className="object-cover" />
            </div>
            <div className="glass float absolute -bottom-6 -left-8 w-60 rounded-2xl p-4">
              <p className="text-xs font-semibold tracking-wide text-mute uppercase">Example</p>
              <ol className="mt-2 space-y-2 text-sm">
                {([["Paid", true], ["Amma is cooking", true], ["On the 8 AM ride", false]] as const).map(([t, done]) => (
                  <li key={t} className="flex items-center gap-2">
                    <span className={`grid size-5 place-items-center rounded-full ${done ? "bg-sage text-white" : "border-2 border-terra"}`}>{done ? <Check size={12} strokeWidth={3} aria-hidden /> : <span className="size-1.5 animate-ping rounded-full bg-terra" />}</span>
                    <span className={done ? "" : "font-semibold text-terra"}>{t}</span>
                  </li>
                ))}
              </ol>
            </div>
          </div>
        </div>
      </div>
    );

  const reached = STEPS.findIndex(([, s]) => s.includes(order.state));
  return (
    <div className="mx-auto max-w-3xl space-y-7">
      <header className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="text-mute">Hello {order.first_name}. Booking <span className="font-semibold whitespace-nowrap text-ink">{order.reference}</span></p>
          <h1 className="mt-1 text-2xl font-bold sm:text-4xl">{HEAD[order.state]}</h1>
          {SUB[order.state] && <p className="mt-2 max-w-xl text-lg text-mute">{SUB[order.state]}</p>}
        </div>
        <button type="button" onClick={() => leave()} className="no-print flex min-h-11 items-center gap-2 px-2 font-semibold hover:bg-sand"><LogOut size={18} aria-hidden /> Close</button>
      </header>

      {error && <Alert>{error}</Alert>}

      {order.state !== "CANCELLED" && (
        <ol aria-label="Progress" className="no-print grid grid-cols-4 overflow-hidden rounded-2xl border border-line bg-white text-center text-[0.8125rem] sm:text-base">
          {STEPS.map(([label], i) => (
            <li key={label} aria-current={i === reached ? "step" : undefined} className={`border-l border-ink px-1 py-3 font-semibold first:border-l-0 ${i < reached || order.state === "DONE" ? "bg-sage text-white" : i === reached ? "bg-ink text-cream" : "text-mute"}`}>
              {(i < reached || order.state === "DONE") && <Check size={15} className="mr-1 inline" aria-hidden />}{label}
            </li>
          ))}
        </ol>
      )}

      {order.state === "PAY" && <Pay order={order} busy={busy} onClaim={(utr) => act("payment", { utr })} />}
      {order.state === "CANCELLED" && <Cancelled order={order} />}
      {order.state !== "PAY" && order.state !== "CANCELLED" && order.amount && (
        <p className="border-y border-line py-3"><span className="text-mute">{order.plan_name}, 7 days: </span><strong>{rupees(order.amount)}</strong>{order.paid && <span className="font-semibold text-sage"> paid</span>}</p>
      )}

      {order.menu.length > 0 && <DayPlanner key={order.state} order={order} busy={busy} act={act} />}

      {order.stickers.length > 0 && (
        <section><h2 className="text-lg font-bold">With your medicines</h2><ul className="mt-2 space-y-1.5">{order.stickers.map((t) => <li key={t} className="flex gap-2.5"><AlertTriangle size={19} className="mt-0.5 shrink-0 text-terra" aria-hidden /> {t}</li>)}</ul></section>
      )}
      {order.danger_signs.length > 0 && order.state !== "CANCELLED" && (
        <section className="border border-line bg-sand p-5">
          <h2 className="text-lg font-bold">Call your doctor or 108 at once for</h2>
          <ul className="mt-2 list-disc space-y-1 pl-5">{order.danger_signs.map((t) => <li key={t}>{t}</li>)}</ul>
        </section>
      )}

      {order.can_cancel && <Cancel order={order} busy={busy} act={act} />}
      <YourData order={order} busy={busy} act={act} onErased={() => leave("Your record has been deleted.")} token={token} onError={setError} />
      {WHATSAPP_NUMBER && <p className="no-print"><a href={`https://wa.me/${WHATSAPP_NUMBER}`} target="_blank" rel="noopener noreferrer" className="inline-flex min-h-11 items-center gap-2 font-semibold underline underline-offset-4"><Phone size={18} aria-hidden /> Need help? Message us on WhatsApp</a></p>}
      {order.approved_by && <p className="text-sm text-mute">Plan approved by {order.approved_by}.</p>}
    </div>
  );
}

function Alert({ children }: { children: React.ReactNode }) {
  return <p role="alert" className="flex gap-2.5 border border-terra bg-white p-3.5"><AlertTriangle size={20} className="mt-0.5 shrink-0 text-terra" aria-hidden /> <span>{children}</span></p>;
}

function Pay({ order, busy, onClaim }: { order: TrackOrder; busy: boolean; onClaim: (utr: string) => Promise<boolean> }) {
  const [utr, setUtr] = useState("");
  return (
    <section aria-label="Payment" className="card shadow-sm p-5 sm:p-7">
      <p className="text-mute">{order.plan_name}, 7 days, two boxes a day</p>
      {order.amount ? <p className="text-4xl font-extrabold tracking-tight">{rupees(order.amount)}</p> : <p className="text-2xl font-bold">Our team will tell you the price</p>}
      {order.payment_note && <div className="mt-4"><Alert>About your last payment: {order.payment_note}</Alert></div>}
      {order.upi ? (
        <>
          <div className="mt-5 grid gap-6 sm:grid-cols-[13rem_1fr] sm:items-center">
            {/* eslint-disable-next-line @next/next/no-img-element -- an SVG made by our own server */}
            <img src={order.upi.qr} alt={`UPI QR code to pay ${order.upi.name}`} className="w-52 border border-line max-sm:mx-auto" />
            <div>
              <a href={order.upi.link} className="btn btn-primary w-full sm:hidden">Pay with a UPI app</a>
              <p className="max-sm:mt-4">Scan with any UPI app, or pay to <strong className="break-all">{order.upi.upi_id}</strong>. Check that your app shows <strong>{order.upi.name}</strong> before you pay.</p>
              <p className="mt-2 text-sm text-mute">We never ask for your UPI PIN, card number or OTP.</p>
            </div>
          </div>
          <form className="mt-6 border-t border-line pt-5" onSubmit={(e) => { e.preventDefault(); void onClaim(utr).then((ok) => ok && setUtr("")); }}>
            <label className="block"><span className="label">After paying, enter the 12-digit UPI transaction number (UTR)</span>
              <input className="field" required inputMode="numeric" autoComplete="off" maxLength={20} value={utr} onChange={(e) => setUtr(e.target.value)} />
            </label>
            <button type="submit" disabled={busy || utr.replace(/\D/g, "").length !== 12} className="btn btn-primary mt-4 w-full sm:w-auto">{busy ? "Sending..." : "I have paid"}</button>
          </form>
        </>
      ) : order.amount ? <p className="mt-4">Our team will contact you on your booking number to take the payment.</p> : null}
    </section>
  );
}


type Act = (p: string, b?: object) => Promise<boolean>;
type Box = "morning" | "evening";
const BOX_TIME: Record<Box, string> = { morning: "8:00 AM", evening: "7:00 PM" };
const before = (iso: string) => {
  const d = new Date(`${iso}T00:00`);
  d.setDate(d.getDate() - 1);
  return d.toLocaleDateString("en-IN", { weekday: "long" });
};

function Chips({ list }: { list: string[] | null }) {
  if (!list?.length) return null;
  return <span className="mt-1 flex flex-wrap gap-1.5">{list.map((a) => <span key={a} className="border border-line px-1.5 text-xs text-mute">{a === "wheat or gluten" ? "wheat" : a}</span>)}</span>;
}

function DishRow({ dish, day, box, position, busy, act }: { dish: MenuDish; day: number; box: Box; position: number; busy: boolean; act: Act }) {
  const [open, setOpen] = useState(false);
  const [pending, setPending] = useState<string | null>(null); // shown at once, before the server answers
  const others = dish.options.filter((o) => o !== dish.name);
  return (
    <li className="py-3">
      <div className="flex flex-wrap items-start justify-between gap-x-4 gap-y-2">
        <div className="min-w-0 flex-1">
          <span className={dish.removed ? "text-mute line-through" : "font-medium"}>{dish.name}</span>
          {dish.removed && <span className="block text-sm text-mute">Left out today</span>}
          {dish.original && <span className="block text-sm text-sage">Your choice, instead of {dish.original}</span>}
          {!dish.removed && <Chips list={dish.contains} />}
          {!dish.removed && recipeId(dish.name) && <a href={`/recipes?dish=${recipeId(dish.name)}`} target="_blank" rel="noopener" className="no-print mt-1 inline-flex min-h-8 items-center text-sm font-semibold text-sage underline underline-offset-4">How to cook<span className="sr-only"> {dish.name}</span></a>}
        </div>
        <div className="no-print flex flex-wrap gap-1">
          {others.length > 0 && <button type="button" aria-expanded={open} onClick={() => setOpen(!open)} className="min-h-11 rounded-full border border-ink bg-white px-4 text-sm font-semibold hover:bg-sand">Change<span className="sr-only"> {dish.name}</span></button>}
          {dish.removable && <button type="button" disabled={busy} onClick={() => void act("choose", { day, box, position, dish: "" })} className="min-h-11 px-3 text-sm font-semibold text-mute underline underline-offset-4">Remove<span className="sr-only"> {dish.name}</span></button>}
          {dish.restorable && <button type="button" disabled={busy} onClick={() => void act("choose", { day, box, position, dish: dish.name })} className="min-h-11 rounded-full border border-ink bg-white px-4 text-sm font-semibold">Bring back<span className="sr-only"> {dish.name}</span></button>}
        </div>
      </div>
      {open && (
        <fieldset className="no-print mt-2 border border-line bg-sand p-3">
          <legend className="sr-only">Choose instead of {dish.name}</legend>
          <p className="mb-1 text-sm text-mute">Safe for you. Pick one:</p>
          {dish.options.map((o) => (
            <label key={o} className="flex min-h-11 items-center gap-3">
              <input type="radio" name={`d${day}${box}${position}`} className="size-5 accent-sage" checked={o === (pending ?? dish.name)} disabled={busy}
                onChange={() => { setPending(o); void act("choose", { day, box, position, dish: o }).then((ok) => { setPending(null); if (ok) setOpen(false); }); }} />
              {o}
            </label>
          ))}
        </fieldset>
      )}
    </li>
  );
}

function BoxCard({ row, box, state, busy, act }: { row: MenuDay; box: Box; state: ServiceDay["morning_state"]; busy: boolean; act: Act }) {
  const [adding, setAdding] = useState(false);
  const mine = row.extras.filter((e) => e.box === box);
  const offers = row.extra_offers.filter((o) => !mine.some((e) => e.kind === o.kind));
  return (
    <section className="card shadow-sm p-4 sm:p-5">
      <h3 className="flex items-center justify-between gap-2 font-bold"><span>{BOX_TIME[box]} box</span>
        {state === "DELIVERED" && <span className="flex items-center gap-1 text-sage"><Check size={16} aria-hidden /> Delivered</span>}
        {state === "MISSED" && <span className="flex items-center gap-1 text-terra"><CircleX size={16} aria-hidden /> Not delivered</span>}
      </h3>
      <ul className="divide-y divide-line">
        {row[box].map((dish, i) => <DishRow key={i} dish={dish} day={row.day} box={box} position={i} busy={busy} act={act} />)}
        {mine.map((e) => (
          <li key={e.kind} className="flex flex-wrap items-center justify-between gap-2 py-3">
            <span><span className="font-medium">+ {e.item}</span><span className="block text-sm text-mute">Extra, {rupees(e.price)} paid at the door</span></span>
            {!row.locked && <button type="button" disabled={busy} onClick={() => void act("extra", { day: row.day, box, kind: e.kind, add: false })} className="no-print min-h-11 px-3 text-sm font-semibold text-mute underline underline-offset-4">Remove<span className="sr-only"> {e.item}</span></button>}
          </li>
        ))}
      </ul>
      {offers.length > 0 && (adding ? (
        <div className="no-print mt-2 border border-line bg-sand p-3">
          <p className="mb-1 text-sm text-mute">Paid at the door. Only what is safe for you is listed.</p>
          <ul>
            {offers.map((o) => (
              <li key={o.kind} className="flex flex-wrap items-center justify-between gap-2 py-1.5">
                <span>{o.label} <strong>{rupees(o.price)}</strong></span>
                <button type="button" disabled={busy} onClick={() => void act("extra", { day: row.day, box, kind: o.kind, add: true }).then((ok) => ok && setAdding(false))} className="btn btn-line min-h-11! px-3! bg-white">Add<span className="sr-only"> {o.label}</span></button>
              </li>
            ))}
          </ul>
          <button type="button" onClick={() => setAdding(false)} className="mt-1 min-h-11 text-sm font-semibold">Close</button>
        </div>
      ) : <button type="button" onClick={() => setAdding(true)} className="no-print mt-2 min-h-11 font-semibold text-sage underline underline-offset-4">+ Add an extra<span className="sr-only"> to the {BOX_TIME[box]} box</span></button>)}
    </section>
  );
}

function Address({ row, busy, act }: { row: MenuDay; busy: boolean; act: Act }) {
  const [open, setOpen] = useState(false);
  const [text, setText] = useState(row.address ?? "");
  if (!row.date) return null;
  return (
    <div className="no-print border border-line bg-white p-4">
      <p>{row.address ? <>Delivering this day to <strong>{row.address}</strong></> : "Delivering to your home address."}</p>
      {!row.locked && (open ? (
        <form className="mt-2 space-y-2" onSubmit={(e) => { e.preventDefault(); void act("address", { date: row.date, address: text }).then((ok) => ok && setOpen(false)); }}>
          <label className="block"><span className="label">Address for {nice(row.date, true)} only</span><textarea className="field" rows={2} required minLength={8} maxLength={400} value={text} onChange={(e) => setText(e.target.value)} /></label>
          <div className="flex flex-wrap gap-2"><button type="submit" disabled={busy} className="btn btn-primary min-h-11!">Save</button><button type="button" onClick={() => setOpen(false)} className="btn btn-line min-h-11!">Cancel</button></div>
        </form>
      ) : (
        <div className="mt-1 flex flex-wrap gap-x-4">
          <button type="button" onClick={() => setOpen(true)} className="min-h-11 font-semibold underline underline-offset-4">{row.address ? "Change" : "Deliver somewhere else this day"}</button>
          {row.address && <button type="button" disabled={busy} onClick={() => void act("address", { date: row.date, address: null })} className="min-h-11 font-semibold underline underline-offset-4">Use home address</button>}
        </div>
      ))}
    </div>
  );
}

/** The plan one day at a time: pick a day, then change, remove or add to each box. */
function DayPlanner({ order, busy, act }: { order: TrackOrder; busy: boolean; act: Act }) {
  const paid = order.days.length > 0;
  const stops = paid
    ? order.days.map((r) => ({ key: r.date, day: r.day, date: r.date as string | null, skipped: r.skipped, locked: r.locked, service: r as ServiceDay | undefined }))
    : order.menu.map((m) => ({ key: String(m.day), day: m.day as number | null, date: null as string | null, skipped: false, locked: m.locked, service: undefined as ServiceDay | undefined }));
  const first = Math.max(0, stops.findIndex((s) => !s.locked && !s.skipped));
  const [picked, setPicked] = useState(first);
  const stop = stops[Math.min(picked, stops.length - 1)]!;
  const row = order.menu.find((m) => m.day === stop.day);
  const running = order.state === "SCHEDULED" || order.state === "ACTIVE";
  const done = (s: (typeof stops)[number]) => s.service?.morning_state === "DELIVERED" && s.service?.evening_state === "DELIVERED";

  return (
    <section aria-label="Your plan">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-xl font-bold">{paid ? "Your days" : "Your 7-day menu"}</h2>
        <button type="button" onClick={() => window.print()} className="no-print flex min-h-11 items-center gap-2 font-semibold underline underline-offset-4"><Printer size={17} aria-hidden /> Print</button>
      </div>
      <nav aria-label="Days" className="no-print mt-3 flex gap-2 overflow-x-auto pb-1">
        {stops.map((s, i) => (
          <button key={s.key} type="button" aria-current={i === picked ? "true" : undefined} onClick={() => setPicked(i)}
            className={`min-h-16 min-w-[4.5rem] shrink-0 border px-2 py-1.5 text-center ${i === picked ? "border-ink bg-ink text-cream" : s.skipped ? "border-dashed border-[#8d8677] bg-sand" : "border-[#8d8677] bg-white hover:border-ink"}`}>
            <span className="block text-xs">{s.date ? new Date(`${s.date}T00:00`).toLocaleDateString("en-IN", { weekday: "short" }) : "Day"}</span>
            <span className="block text-lg font-bold">{s.date ? new Date(`${s.date}T00:00`).getDate() : s.day}</span>
            <span className="block text-[0.7rem]">{s.skipped ? "Skipped" : done(s) ? "Delivered" : s.locked ? "Locked" : s.date ? `Day ${s.day}` : ""}</span>
          </button>
        ))}
      </nav>

      <div className="mt-4 space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <p className="text-lg font-bold">{stop.date ? nice(stop.date, true) : `Day ${stop.day}`}{row && <span className="font-normal text-mute">, {stageName(row.stage, row.stage_label)}</span>}</p>
            <p className="text-sm text-mute">
              {stop.locked ? "Locked: this day is already being cooked." : stop.date ? `You can change this day until 8 PM on ${before(stop.date)}.` : "You can change dishes now. Days get dates when your payment is confirmed."}
            </p>
          </div>
          {running && !stop.locked && stop.date && (stop.skipped || order.skips_left > 0) && (
            <button type="button" disabled={busy} onClick={() => void act(stop.skipped ? "resume" : "skip", { date: stop.date })} className="no-print btn btn-line min-h-11! bg-white">
              {stop.skipped ? "Bring this day back" : "Skip this day"}
            </button>
          )}
        </div>
        {stop.skipped ? <p className="border border-dashed border-[#8d8677] bg-sand p-5">This day is skipped. Its meals move to the end of your plan, so you still get all 7 days.</p> : row && (
          <>
            <div className="grid gap-4 md:grid-cols-2">
              {(["morning", "evening"] as const).map((b) => <BoxCard key={b} row={row} box={b} state={stop.service ? stop.service[`${b}_state`] : null} busy={busy} act={act} />)}
            </div>
            <Address key={`${row.day}${row.address}`} row={row} busy={busy} act={act} />
          </>
        )}
        <p className="text-sm text-mute">
          {order.can_choose ? "Up to 2 dish changes a day. Only dishes that are safe for your illness, medicines and allergies are shown. Extras are paid at the door." : order.state === "DONE" || order.state === "CANCELLED" ? "" : "Your dietitian has fixed this menu. Message us if a dish does not suit you."}
        </p>
      </div>
    </section>
  );
}

function YourData({ order, busy, act, token, onErased, onError }: { order: TrackOrder; busy: boolean; act: Act; token: string | null; onErased: () => void; onError: (m: string) => void }) {
  const [open, setOpen] = useState<"" | "correct" | "erase">("");
  const [text, setText] = useState("");
  const [working, setWorking] = useState(false);
  async function erase() {
    setWorking(true);
    try {
      await api("/api/v1/track/erase", { method: "POST", token: token ?? "", body: JSON.stringify({ confirm: text.trim().toUpperCase() }) });
      onErased();
    } catch (e) {
      onError(e instanceof ApiError ? e.message : "Something went wrong.");
      setWorking(false);
    }
  }
  const link = "min-h-11 text-left font-semibold underline underline-offset-4 disabled:no-underline disabled:opacity-60";
  return (
    <section className="no-print border-t border-line pt-5">
      <h2 className="text-lg font-bold">Your data</h2>
      <div className="mt-1 flex flex-col items-start gap-x-6 sm:flex-row sm:flex-wrap">
        {order.open_requests.includes("copy") ? <p className="flex min-h-11 items-center text-mute">We will call you about your copy.</p> : <button type="button" disabled={busy} onClick={() => void act("request", { kind: "copy" })} className={link}>Ask for a copy</button>}
        {order.open_requests.includes("correct") ? <p className="flex min-h-11 items-center text-mute">We will call you about the correction.</p> : <button type="button" onClick={() => { setText(""); setOpen("correct"); }} className={link}>Report a mistake</button>}
        <button type="button" onClick={() => { setText(""); setOpen("erase"); }} className={link}>Delete my data</button>
      </div>
      {open === "correct" && (
        <form className="mt-3 space-y-3 border border-line bg-white p-5" onSubmit={(e) => { e.preventDefault(); void act("request", { kind: "correct", note: text }).then((ok) => ok && setOpen("")); }}>
          <label className="block"><span className="label">What is wrong?</span><textarea className="field" rows={2} required maxLength={500} value={text} onChange={(e) => setText(e.target.value)} /></label>
          <div className="flex gap-3"><button type="submit" disabled={busy} className="btn btn-primary">Send</button><button type="button" onClick={() => setOpen("")} className="btn btn-line">Back</button></div>
        </form>
      )}
      {open === "erase" && (
        <form className="mt-3 space-y-3 border border-terra bg-white p-5" onSubmit={(e) => { e.preventDefault(); void erase(); }}>
          {order.erase_blocked ? <><p>{order.erase_blocked}</p><button type="button" onClick={() => setOpen("")} className="btn btn-line">Back</button></> : (
            <>
              <p>This deletes your name, phone, address, illness, medicines, menu and choices. {order.state === "REVIEW" || order.state === "PAY" ? "Your booking is cancelled. " : ""}Only the booking reference and payment stay, for our accounts. It cannot be undone.</p>
              <label className="block"><span className="label">Type DELETE to confirm</span><input className="field" autoComplete="off" value={text} onChange={(e) => setText(e.target.value)} /></label>
              <div className="flex flex-wrap gap-3"><button type="button" onClick={() => setOpen("")} className="btn btn-line">Keep my data</button><button type="submit" disabled={working || text.trim().toUpperCase() !== "DELETE"} className="btn btn-primary">Delete for ever</button></div>
            </>
          )}
        </form>
      )}
    </section>
  );
}

function Cancelled({ order }: { order: TrackOrder }) {
  if (!order.paid) return <p className="border border-line bg-white p-5">Nothing was cooked and nothing is owed. If you have already paid, message us with your payment number and we will return it.</p>;
  return (
    <div className="border border-line bg-white p-5">
      {order.refund_due > 0 && <p className="text-lg"><strong>{rupees(order.refund_due)}</strong> will be returned to you for the days not served. Our team sends it by hand.</p>}
      {order.refunded != null && <p className="text-lg"><strong>{rupees(order.refunded)}</strong> has been returned to you.</p>}
      {order.days.length > 0 && <p className="mt-2 text-mute">Days already locked are still delivered.</p>}
    </div>
  );
}

function Cancel({ order, busy, act }: { order: TrackOrder; busy: boolean; act: (p: string, b?: object) => Promise<boolean> }) {
  const [open, setOpen] = useState(false);
  const [reason, setReason] = useState("");
  if (!open) return <p className="no-print border-t border-line pt-5"><button type="button" onClick={() => setOpen(true)} className="min-h-11 font-semibold underline underline-offset-4">Cancel this order</button></p>;
  return (
    <section className="no-print border border-terra bg-white p-5">
      <h2 className="text-lg font-bold">Cancel this order?</h2>
      <p className="mt-1">
        {order.paid ? <>Days already locked are still delivered. You will get back <strong>{rupees(order.refund_if_cancelled)}</strong> for the days not served.</> : "Nothing has been cooked, so nothing is owed."} This cannot be undone.
      </p>
      <label className="mt-4 block"><span className="label">Reason (optional)</span><input className="field" maxLength={300} value={reason} onChange={(e) => setReason(e.target.value)} /></label>
      <div className="mt-4 flex flex-wrap gap-3">
        <button type="button" onClick={() => setOpen(false)} className="btn btn-line">Keep my order</button>
        <button type="button" disabled={busy} onClick={() => void act("cancel", { reason })} className="btn btn-primary">Yes, cancel it</button>
      </div>
    </section>
  );
}

const TASTE_HEAD: Record<TasteStatus["state"], string> = {
  NEW: "We will call you to confirm your taste box", CONFIRMED: "Your taste box is confirmed", DELIVERED: "Your taste box was delivered",
  MISSED: "We could not deliver your taste box", CANCELLED: "This taste box is cancelled",
};

function TasteView({ box, phone, onChange, onClose }: { box: TasteStatus; phone: string; onChange: (b: TasteStatus) => void; onClose: () => void }) {
  const what = box.reference.startsWith("IT-") ? "order" : "taste box";
  const head = TASTE_HEAD[box.state].replace("taste box", what);
  const [asking, setAsking] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  async function cancel() {
    setBusy(true);
    setError("");
    try {
      onChange(await api<TasteStatus>("/api/v1/taste/cancel", { method: "POST", body: JSON.stringify({ reference: box.reference, phone }) }));
      setAsking(false);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Something went wrong.");
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <header className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="text-mute">Hello {box.first_name}. {what === "order" ? "Order" : "Taste box"} <span className="font-semibold text-ink">{box.reference}</span></p>
          <h1 className="mt-1 text-2xl font-bold sm:text-4xl">{head}</h1>
        </div>
        <button type="button" onClick={onClose} className="flex min-h-11 items-center gap-2 px-2 font-semibold hover:bg-sand"><LogOut size={18} aria-hidden /> Close</button>
      </header>
      {error && <Alert>{error}</Alert>}
      <dl className="grid grid-cols-[auto_1fr] gap-x-6 gap-y-2 border-y border-line py-4 text-lg">
        <dt className="text-mute">When</dt><dd>{nice(box.date, true)}, {box.slot === "morning" ? "8:00 AM" : "7:00 PM"}</dd>
        <dt className="text-mute">Price</dt><dd>{box.price ? `${rupees(box.price)}, paid at the door` : "We tell you when we call"}</dd>
      </dl>
      <section>
        <h2 className="text-lg font-bold">In the box</h2>
        <ul className="mt-2 list-disc space-y-1 pl-5">{box.menu.map((d) => <li key={d.name}>{d.name}</li>)}</ul>
      </section>
      {box.can_cancel && (asking ? (
        <section className="border border-terra bg-white p-5">
          <p>Cancel this {what}? It cannot be undone.</p>
          <div className="mt-4 flex flex-wrap gap-3">
            <button type="button" onClick={() => setAsking(false)} className="btn btn-line">Keep it</button>
            <button type="button" disabled={busy} onClick={() => void cancel()} className="btn btn-primary">Yes, cancel it</button>
          </div>
        </section>
      ) : <p className="border-t border-line pt-5"><button type="button" onClick={() => setAsking(true)} className="min-h-11 font-semibold underline underline-offset-4">Cancel this {what}</button></p>)}
      <p className="text-mute">Liked it? <a href="/menu" className="font-semibold underline underline-offset-4">See the 7-day plans</a>.</p>
    </div>
  );
}
