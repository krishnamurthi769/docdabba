"use client";

import { AlertTriangle, Check, CircleX, LoaderCircle, LogOut, Phone, Printer } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { api, ApiError } from "@/lib/api";
import { WHATSAPP_NUMBER } from "@/lib/site";
import { stageName, type MenuDay, type MenuDish, type OrderState, type ServiceDay, type TrackOrder } from "@/lib/types";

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
      const r = await api<{ token: string; order: TrackOrder }>("/api/v1/track", { method: "POST", body: JSON.stringify({ reference, phone }) });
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

  if (!order)
    return (
      <form className="mx-auto max-w-md space-y-5 border border-ink bg-white p-6 sm:p-8" onSubmit={(e) => { e.preventDefault(); void signIn(form.reference, form.phone); }}>
        <h1 className="text-2xl font-bold">Track your order</h1>
        {error && (error.startsWith("Your record") ? <p role="status" className="border border-sage p-3.5">{error}</p> : <Alert>{error}</Alert>)}
        <label className="block"><span className="label">Booking reference</span><input className="field uppercase" required maxLength={20} autoCapitalize="characters" autoComplete="off" placeholder="DD-ABC234" value={form.reference} onChange={(e) => setForm({ ...form, reference: e.target.value })} /></label>
        <label className="block"><span className="label">Mobile number used to book</span><input className="field" required type="tel" inputMode="tel" maxLength={20} autoComplete="tel" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} /></label>
        <button type="submit" disabled={busy} className="btn btn-primary w-full">{busy ? "Looking..." : "See my order"}</button>
      </form>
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
        <ol aria-label="Progress" className="no-print grid grid-cols-4 border border-ink bg-white text-center text-[0.8125rem] sm:text-base">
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

      {order.days.length > 0 ? <Calendar order={order} busy={busy} act={act} /> : order.menu.length > 0 && <Menu order={order} busy={busy} act={act} />}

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
    <section aria-label="Payment" className="border border-ink bg-white p-5 sm:p-7">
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

function Mark({ label, state }: { label: string; state: ServiceDay["morning_state"] }) {
  if (state === "DELIVERED") return <span className="flex items-center gap-1 font-semibold text-sage"><Check size={16} aria-hidden /> {label} delivered</span>;
  if (state === "MISSED") return <span className="flex items-center gap-1 font-semibold text-terra"><CircleX size={16} aria-hidden /> {label} not delivered</span>;
  return <span className="text-mute">{label}</span>;
}

type Act = (p: string, b?: object) => Promise<boolean>;

function Dish({ dish, day, box, position, busy, act }: { dish: MenuDish; day: number; box: "morning" | "evening"; position: number; busy: boolean; act: Act }) {
  const notes = [dish.contains?.length ? `Contains ${dish.contains.join(", ")}` : "", dish.original ? `instead of ${dish.original}` : ""].filter(Boolean).join(", ");
  return (
    <li>
      {dish.options.length > 1 ? (
        <select
          aria-label={`Day ${day}, ${box === "morning" ? "8 AM" : "7 PM"}: change ${dish.name}`} disabled={busy} value={dish.name}
          onChange={(e) => void act("choose", { day, box, position, dish: e.target.value })}
          className="no-print min-h-11 w-full border border-[#8d8677] bg-white px-2.5 py-2 font-medium"
        >
          {dish.options.map((o) => <option key={o} value={o}>{o}</option>)}
        </select>
      ) : null}
      <span className={dish.options.length > 1 ? "hidden print:inline" : ""}>{dish.name}</span>
      {notes && <span className="block text-sm text-mute">{notes}</span>}
    </li>
  );
}

function Boxes({ row, states, busy, act }: { row: MenuDay; states?: ServiceDay; busy: boolean; act: Act }) {
  return (
    <dl className="mt-3 grid gap-4 sm:grid-cols-2">
      {(["morning", "evening"] as const).map((b) => (
        <div key={b}>
          <dt><Mark label={b === "morning" ? "8 AM" : "7 PM"} state={states ? states[`${b}_state`] : null} /></dt>
          <dd><ul className="mt-1 space-y-2">{row[b].map((dish, i) => <Dish key={i} dish={dish} day={row.day} box={b} position={i} busy={busy} act={act} />)}</ul></dd>
        </div>
      ))}
    </dl>
  );
}

function ChoiceNote({ order }: { order: TrackOrder }) {
  if (!order.can_choose) return order.state === "DONE" || order.state === "CANCELLED" ? null : <p className="mt-1 text-mute">Your dietitian has fixed this menu for you. Message us if a dish does not suit you.</p>;
  return <p className="mt-1 text-mute">Change up to two dishes a day. Only dishes that are safe for your illness, medicines and allergies are listed. Changes close at 8 PM the evening before.</p>;
}

function Menu({ order, busy, act }: { order: TrackOrder; busy: boolean; act: Act }) {
  return (
    <section>
      <h2 className="text-xl font-bold">Your 7-day menu</h2>
      <ChoiceNote order={order} />
      <ol className="mt-4 border border-ink bg-white">
        {order.menu.map((r) => (
          <li key={r.day} className="border-t border-line p-4 first:border-t-0 sm:p-5">
            <p className="font-bold">Day {r.day} <span className="font-normal text-mute">{stageName(r.stage, r.stage_label)}</span></p>
            <Boxes row={r} busy={busy} act={act} />
          </li>
        ))}
      </ol>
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

function Calendar({ order, busy, act }: { order: TrackOrder; busy: boolean; act: Act }) {
  const changes = order.state === "SCHEDULED" || order.state === "ACTIVE";
  return (
    <section>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-xl font-bold">Your days</h2>
        <button type="button" onClick={() => window.print()} className="no-print flex min-h-11 items-center gap-2 font-semibold underline underline-offset-4"><Printer size={17} aria-hidden /> Print</button>
      </div>
      {changes && <p className="mt-1 text-mute">Away for a day? Skip it before 8 PM the evening before. The plan continues after it, so you still get all seven days.</p>}
      <ChoiceNote order={order} />
      <ol className="mt-4 border border-ink bg-white">
        {order.days.map((r) => (
          <li key={r.date} className={`border-t border-line p-4 first:border-t-0 sm:p-5 ${r.skipped ? "bg-sand" : ""}`}>
            <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-1">
              <p className="font-bold">{nice(r.date)} {r.skipped ? <span className="font-normal text-mute">skipped</span> : <span className="font-normal text-mute">Day {r.day}{r.stage ? `, ${stageName(r.stage, r.stage_label)}` : ""}</span>}</p>
              {changes && !r.locked && (r.skipped || order.skips_left > 0) && (
                <button type="button" disabled={busy} onClick={() => void act(r.skipped ? "resume" : "skip", { date: r.date })} className="no-print min-h-11 font-semibold underline underline-offset-4 disabled:opacity-50">
                  {r.skipped ? "Bring back" : "Skip this day"}<span className="sr-only"> {nice(r.date, true)}</span>
                </button>
              )}
            </div>
            {!r.skipped && (() => { const m = order.menu.find((x) => x.day === r.day); return m && <Boxes row={m} states={r} busy={busy} act={act} />; })()}
          </li>
        ))}
      </ol>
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
