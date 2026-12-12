"use client";

import { AlertTriangle, Check, RotateCcw } from "lucide-react";
import { useEffect, useState } from "react";
import { api, ApiError } from "@/lib/api";
import { packageName, protocols } from "@/lib/catalogue";
import { Reading } from "@/components/Reading";
import { PaymentPanel } from "./PaymentPanel";
import { stageName, stageShort, words, type DayPlan, type Order, type Stage } from "@/lib/types";

type Kind = "PENDING" | "MANUAL" | Exclude<Order["state"], "REVIEW">;
const KINDS: Record<Kind, [string, string]> = {
  PENDING: ["Pending approval", "border-ink bg-white text-ink"],
  MANUAL: ["Manual review", "border-terra bg-terra text-white"],
  PAY: ["Waiting for payment", "border-ink bg-sand text-ink"],
  CHECKING: ["Check payment", "border-terra bg-white text-terra"],
  SCHEDULED: ["Scheduled", "border-sage bg-white text-sage"],
  ACTIVE: ["Delivering", "border-sage bg-sage text-white"],
  DONE: ["Complete", "border-line bg-white text-mute"],
  CANCELLED: ["Cancelled", "border-line bg-white text-mute line-through"],
};
const kindOf = (o: Order): Kind => (o.state === "REVIEW" ? (o.status === "MANUAL_REVIEW_REQUIRED" ? "MANUAL" : "PENDING") : o.state);
const refundDue = (o: Order) => (o.billing?.refund_due ?? 0) > 0;
const needsWork = (o: Order) => o.state === "REVIEW" || o.state === "CHECKING" || refundDue(o);
const when = (iso: string | null) => (iso ? new Date(iso).toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "short" }) : "");

export function Badge({ order }: { order: Order }) {
  const [text, look] = KINDS[kindOf(order)];
  return (
    <span className="inline-flex flex-wrap gap-1.5">
      <span className={`inline-block border px-2 py-0.5 text-sm font-semibold whitespace-nowrap ${look}`}>{text}</span>
      {refundDue(order) && <span className="inline-block border border-terra bg-terra px-2 py-0.5 text-sm font-semibold whitespace-nowrap text-white">Refund due</span>}
    </span>
  );
}

interface DeskProps {
  orders: Order[];
  token: string;
  onError: (e: unknown) => void;
  onApproved: () => Promise<void>;
  onKitchen: () => void;
}

const VIEWS: [string, (o: Order) => boolean][] = [
  ["To do", needsWork],
  ["Waiting to pay", (o) => o.state === "PAY"],
  ["Delivering", (o) => o.state === "SCHEDULED" || o.state === "ACTIVE"],
  ["All", () => true],
];

export function OrderDesk({ orders, token, onError, onApproved, onKitchen }: DeskProps) {
  const [view, setView] = useState(orders.some(needsWork) ? "To do" : "All");
  const [search, setSearch] = useState("");
  const [picked, setPicked] = useState<string | null>(null);
  const test = VIEWS.find(([v]) => v === view)?.[1] ?? (() => true);
  const words = search.trim().toLowerCase();
  const shown = orders.filter((o) => test(o) && (!words || `${o.patient_name} ${o.reference} ${o.phone}`.toLowerCase().includes(words)));
  const order = orders.find((o) => o.id === picked) ?? shown.find(needsWork) ?? shown[0];

  if (!orders.length) return <p className="border border-line bg-white p-10 text-center text-mute">No orders yet. Confirmed bookings appear here.</p>;

  return (
    <div className="grid items-start gap-6 xl:grid-cols-[18rem_1fr]">
      <aside className="border border-line bg-white xl:sticky xl:top-4">
        <div className="space-y-3 border-b border-line p-3">
          <label className="block"><span className="sr-only">Search orders</span><input className="field" type="search" placeholder="Search name, reference or phone" value={search} onChange={(e) => { setSearch(e.target.value); setPicked(null); }} /></label>
          <div role="group" aria-label="Show" className="flex flex-wrap gap-1.5">
            {VIEWS.map(([v, t]) => (
              <button key={v} type="button" aria-pressed={view === v} onClick={() => { setView(v); setPicked(null); }}
                className={`min-h-11 border px-2.5 text-sm font-semibold ${view === v ? "border-ink bg-ink text-cream" : "border-[#8d8677] bg-white hover:border-ink"}`}>
                {v} {orders.filter(t).length}
              </button>
            ))}
          </div>
        </div>
        <ul className="max-h-[70dvh] overflow-y-auto">
          {shown.map((o) => (
            <li key={o.id} className="border-b border-line last:border-b-0">
              <button type="button" aria-current={o.id === order?.id} onClick={() => setPicked(o.id)} className={`w-full border-l-4 p-4 text-left ${o.id === order?.id ? "border-terra bg-cream" : "border-transparent hover:bg-cream"}`}>
                <span className="block font-bold">{o.patient_name}</span>
                <span className="block text-sm text-mute">{o.reference}, {packageName(o.plan_code)}</span>
                <span className="mt-2 block"><Badge order={o} /></span>
              </button>
            </li>
          ))}
          {!shown.length && <li className="p-5 text-center text-mute">{words ? "No order matches." : view === "To do" ? "Nothing to do. All caught up." : "None here."}</li>}
        </ul>
      </aside>
      {order && <OrderDetail key={order.id + order.status + (order.cancellation ? "x" : "")} order={order} token={token} onError={onError} onApproved={onApproved} onPick={setPicked} onKitchen={onKitchen} />}
    </div>
  );
}

type DetailProps = { order: Order; token: string; onError: (e: unknown) => void; onApproved: () => Promise<void>; onPick: (id: string) => void; onKitchen: () => void };
interface EditDay { day: number; stage: Stage; stage_label: string; morning: string; evening: string; purpose: string }
const toEdit = (p: DayPlan[]): EditDay[] => p.map((d) => ({ ...d, morning: d.morning.join("\n"), evening: d.evening.join("\n") }));
const toPlan = (p: EditDay[]): DayPlan[] => p.map((d) => ({ ...d, morning: lines(d.morning), evening: lines(d.evening) }));
const lines = (s: string) => s.split("\n").map((x) => x.trim()).filter(Boolean);

function OrderDetail({ order, token, onError, onApproved, onPick, onKitchen }: DetailProps) {
  const { extraction: x, draft } = order;
  const approved = order.status === "APPROVED";
  const closed = approved || order.cancellation !== null; // nothing left to approve
  const manual = order.status === "MANUAL_REVIEW_REQUIRED";
  const [plan, setPlan] = useState<EditDay[]>(() => toEdit(order.approved_plan ?? draft.plan));
  const [notes, setNotes] = useState(order.dietitian_notes);
  const [start, setStart] = useState("");
  const [swaps, setSwaps] = useState(order.status !== "MANUAL_REVIEW_REQUIRED");
  const [amount, setAmount] = useState(order.listed_price ? String(order.listed_price) : "");
  const [earliest, setEarliest] = useState("");
  const [template, setTemplate] = useState(draft.protocol_code ?? "typhoid");
  const [stage, setStage] = useState<Stage | "">("");
  const [loaded, setLoaded] = useState<string | null>(null);
  const stages = protocols.find((p) => p.code === template)?.stages ?? [];
  const [override, setOverride] = useState(false);
  const [violations, setViolations] = useState<string[]>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (closed) return;
    let live = true;
    api<{ next_start: string }>("/api/v1/kitchen/dates", { token })
      .then((d) => { if (live) { setEarliest(d.next_start); setStart(d.next_start); } })
      .catch(onError);
    return () => { live = false; };
  }, [closed, token, onError]);

  const edited = !closed && draft.plan.length > 0 && JSON.stringify(toPlan(plan)) !== JSON.stringify(draft.plan);
  const edit = (i: number, k: "morning" | "evening", v: string) => {
    setViolations([]);
    setOverride(false);
    setPlan((p) => p.map((d, n) => (n === i ? { ...d, [k]: v } : d)));
  };

  async function loadTemplate() {
    setError("");
    try {
      const q = new URLSearchParams({ protocol: template, ...(stage ? { stage } : {}) });
      setPlan(toEdit(await api<DayPlan[]>(`/api/v1/orders/${order.id}/template?${q}`, { token })));
      setLoaded(template);
    } catch (err) {
      if (err instanceof ApiError && err.status === 422) setError(err.message);
      else onError(err);
    }
  }

  async function approve() {
    setBusy(true);
    setError("");
    try {
      await api(`/api/v1/orders/${order.id}/approve`, {
        method: "PATCH", token,
        body: JSON.stringify({ plan: plan.length ? toPlan(plan) : null, dietitian_notes: notes, start_date: start || null, override_red_list: override, protocol_code: loaded, amount: amount ? Number(amount) : null, allow_swaps: swaps }),
      });
      onPick(order.id);
      await onApproved();
    } catch (err) {
      setBusy(false);
      if (err instanceof ApiError && err.status !== 401) {
        setError(err.message);
        setViolations(err.violations);
      } else onError(err);
    }
  }

  return (
    <article className="min-w-0">
      <header className="border border-line bg-white p-5">
        <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
          <h2 className="text-2xl font-bold">{order.patient_name}</h2>
          <Badge order={order} />
        </div>
        <dl className="mt-3 flex flex-wrap gap-x-8 gap-y-2 text-[0.9375rem]">
          <Pair k="Reference" v={order.reference} />
          <Pair k="Plan" v={packageName(order.plan_code)} />
          <Pair k="Phone" v={<a href={`tel:${order.phone}`} className="underline underline-offset-2">{order.phone}</a>} />
          <Pair k="Address" v={order.address} />
          <Pair k="Received" v={when(order.confirmed_at)} />
          {order.referred_by && <Pair k="Referred by" v={order.referred_by} />}
          {approved && <Pair k="Approved" v={`${order.approved_by}, ${when(order.approved_at)}`} />}
          {approved && order.start_date && <Pair k="First delivery" v={new Date(`${order.start_date}T00:00`).toLocaleDateString("en-IN", { dateStyle: "medium" })} />}
        </dl>
      </header>

      <NextStep order={order} />
      {closed && <PaymentPanel order={order} token={token} onError={onError} onChanged={onApproved} />}

      <div className="mt-5 grid items-start gap-5 lg:grid-cols-[22rem_1fr]">
        <details open={!closed} className="group border border-line bg-white">
          <summary className="flex min-h-12 cursor-pointer items-center justify-between gap-2 p-5 font-bold">Patient, document and alerts<span className="text-sm font-normal text-mute group-open:hidden">Show</span></summary>
        <section aria-label="What the document says" className="space-y-5 px-5 pb-5">
          {order.allergies && <p className="border-2 border-terra p-3 font-semibold">Allergies: {order.allergies}</p>}
          {draft.manual_review_reasons.length > 0 && (
            <Block title="Why it needs you"><ul className="list-disc space-y-1 pl-5">{draft.manual_review_reasons.map((r) => <li key={r}>{r}</li>)}</ul></Block>
          )}
          {draft.clinical_alerts.length > 0 && (
            <Block title="Clinical alerts">
              <ul className="space-y-2.5">{draft.clinical_alerts.map((a) => <li key={a} className="flex gap-2"><AlertTriangle size={18} className="mt-0.5 shrink-0 text-terra" aria-hidden /><span>{a}</span></li>)}</ul>
            </Block>
          )}
          {draft.kitchen_modifiers.length > 0 && <Block title="Kitchen modifiers"><ul className="space-y-1">{draft.kitchen_modifiers.map((m) => <li key={m}>{m}</li>)}</ul></Block>}
          <Block title="Medicines">
            {x.medications.length ? (
              <ul className="divide-y divide-line border-y border-line">{x.medications.map((m, i) => <li key={i} className="flex justify-between gap-3 py-1.5"><span className="font-medium">{m.brand_or_generic}</span><span className="text-mute">{words(m.drug_class_guess)}</span></li>)}</ul>
            ) : <p className="text-mute">None read.</p>}
          </Block>
          <Block title="How it was understood">
            <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1">
              <dt className="text-mute">Condition</dt><dd>{words(x.primary_condition)}{x.also_conditions?.length ? `, with ${x.also_conditions.map(words).join(", ")}` : ""}</dd>
              {x.family_condition && <><dt className="text-mute">Family says</dt><dd>{words(x.family_condition)}</dd></>}
              {x.suggested_condition && <><dt className="text-mute">May point to</dt><dd>{words(x.suggested_condition)}</dd></>}
              <dt className="text-mute">Age</dt><dd>{x.age_band}</dd>
              <dt className="text-mute">Legibility</dt><dd>{Math.round(x.legibility_score * 100)}%</dd>
            </dl>
          </Block>
          <Reading x={x} />
        </section>
        </details>

        <section aria-label="Seven-day plan" className="min-w-0 border border-line bg-white p-5">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h3 className="text-lg font-bold">{approved ? "Approved plan" : "Seven-day plan"}</h3>
            {edited && <button type="button" onClick={() => { setPlan(toEdit(draft.plan)); setViolations([]); setOverride(false); }} className="flex min-h-11 items-center gap-2 font-semibold underline underline-offset-4"><RotateCcw size={16} aria-hidden /> Undo edits</button>}
          </div>

          {!plan.length && !closed && (
            <div className="mt-4 border border-dashed border-[#8d8677] bg-cream p-5">
              <p>No plan was drafted, because this order needs your judgement. Load the closest protocol as a starting point only if it suits this patient, then edit it. This patient&rsquo;s medicine, allergy and diabetes rules are applied.</p>
              <div className="mt-4 flex flex-wrap gap-3">
                <select aria-label="Protocol" className="field w-auto! max-w-full" value={template} onChange={(e) => { setTemplate(e.target.value); setStage(""); }}>
                  {protocols.map((p) => <option key={p.code} value={p.code}>{p.name}</option>)}
                </select>
                <select aria-label="Starting stage" className="field w-auto!" value={stage || stages[0]?.code} onChange={(e) => setStage(e.target.value as Stage)}>
                  {stages.map((s) => <option key={s.code} value={s.code}>{stageName(s.code, s.label)}</option>)}
                </select>
                <button type="button" onClick={loadTemplate} className="btn btn-line">Load protocol</button>
              </div>
            </div>
          )}

          {plan.length > 0 && (
            <div className="mt-4 overflow-x-auto">
              <table className="w-full border-collapse text-left max-md:block">
                <thead className="max-md:hidden"><tr className="border-b border-ink"><th className="w-32 py-2 pr-3 font-semibold">Day</th><th className="py-2 pr-3 font-semibold">8:00 AM</th><th className="py-2 font-semibold">7:00 PM</th></tr></thead>
                <tbody className="max-md:block">
                  {plan.map((d, i) => (
                    <tr key={d.day} className="border-b border-line align-top max-md:block max-md:pb-3">
                      <th scope="row" className="py-3 pr-3 font-bold max-md:block max-md:pb-0"><span className="md:hidden">Day </span>{d.day}<span className="block text-sm font-normal text-mute">{stageShort(d.stage)}</span></th>
                      {(["morning", "evening"] as const).map((k) => (
                        <td key={k} className="py-2 pr-3 last:pr-0 max-md:block max-md:pr-0">
                          <span aria-hidden className="mb-1 block font-semibold md:hidden">{k === "morning" ? "8:00 AM" : "7:00 PM"}</span>
                          {closed ? <span className="block py-1 whitespace-pre-line">{d[k]}</span> : (
                            <textarea aria-label={`Day ${d.day} ${k} box, one dish per line`} className="field dishes text-[0.9375rem]!" rows={d[k].split("\n").length * 2} value={d[k]} onChange={(e) => edit(i, k, e.target.value)} />
                          )}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {closed ? (
            <div className="mt-5 space-y-4">
              {order.dietitian_notes && <Block title="Dietitian notes"><p className="whitespace-pre-line">{order.dietitian_notes}</p></Block>}
              {approved && <button type="button" onClick={onKitchen} className="btn btn-line">Open kitchen prep sheet</button>}
            </div>
          ) : (
            <div className="mt-6 space-y-4 border-t border-line pt-5">
              <div className="grid gap-4 md:grid-cols-[1fr_11rem_9rem]">
                <label className="block"><span className="label">Dietitian notes{manual ? " (required)" : " (optional)"}</span><textarea className="field" rows={2} maxLength={2000} value={notes} onChange={(e) => setNotes(e.target.value)} /></label>
                <label className="block"><span className="label">First delivery</span><input type="date" className="field" min={earliest} value={start} onChange={(e) => setStart(e.target.value)} /></label>
                <label className="block"><span className="label">Price (₹)</span><input type="number" className="field" min={1} max={100000} step={1} required value={amount} onChange={(e) => setAmount(e.target.value)} /></label>
              </div>
              <label className="flex gap-3"><input type="checkbox" className="mt-1 size-5 shrink-0 accent-sage" checked={swaps} onChange={(e) => setSwaps(e.target.checked)} /><span>The family may change up to two dishes a day, only for dishes of the same kind that pass this patient&rsquo;s rules. Calories are not counted.</span></label>
              {error && (
                <div role="alert" className="border border-terra p-4">
                  <p className="font-semibold">{error}</p>
                  {violations.length > 0 && (
                    <>
                      <ul className="mt-2 list-disc space-y-1 pl-5">{violations.map((v) => <li key={v}>{v}</li>)}</ul>
                      <label className="mt-3 flex gap-3"><input type="checkbox" className="mt-1 size-5 accent-terra" checked={override} onChange={(e) => setOverride(e.target.checked)} /><span>I have reviewed these foods and allow them for this patient. My reason is in the notes.</span></label>
                    </>
                  )}
                </div>
              )}
              <button type="button" onClick={approve} disabled={busy || !plan.length || !amount} className="btn btn-primary w-full sm:w-auto"><Check size={19} aria-hidden /> {busy ? "Approving..." : "Approve & Ask for Payment"}</button>
            </div>
          )}
        </section>
      </div>
      {!closed && <PaymentPanel order={order} token={token} onError={onError} onChanged={onApproved} />}
    </article>
  );
}

function Pair({ k, v }: { k: string; v: React.ReactNode }) {
  return <div><dt className="text-mute">{k}</dt><dd className="font-medium">{v}</dd></div>;
}

function Block({ title, children }: { title: string; children: React.ReactNode }) {
  return <div className="text-[0.9375rem]"><h3 className="mb-1.5 text-base font-bold">{title}</h3>{children}</div>;
}

const money = (n: number) => `₹${n.toLocaleString("en-IN")}`;

/** One plain sentence on what to do with this order now. */
function NextStep({ order }: { order: Order }) {
  const b = order.billing;
  let text: string;
  if (order.state === "REVIEW") text = order.status === "MANUAL_REVIEW_REQUIRED"
    ? "Read why it needs you, write or load a plan, add a note, then press Approve & Ask for Payment at the bottom."
    : "Check the 7-day plan below, then press Approve & Ask for Payment at the bottom.";
  else if (order.state === "PAY") text = "Waiting for the family to pay. Send them the \u201cplan approved\u201d message from Messages if you have not.";
  else if (order.state === "CHECKING") text = `Check your bank for ${b ? money(b.amount) : "the payment"}${b?.utr ? ` with payment number ${b.utr}` : ""}, then press Confirm payment below.`;
  else if (b && b.refund_due > 0) text = `Return ${money(b.refund_due)} to the family from your bank or UPI app, then record it below.`;
  else if (order.state === "SCHEDULED") text = `Paid. Meals start on ${order.days.find((d) => !d.skipped)?.date ?? "the first day"}. Nothing to do until then.`;
  else if (order.state === "ACTIVE") text = "Delivering. Mark each box in Today, Deliveries.";
  else if (order.state === "DONE") text = "All seven days are done.";
  else text = "Cancelled. Nothing more to do.";
  return <p className="mt-4 border-l-4 border-terra bg-white p-4 text-lg"><strong>Next step: </strong>{text}</p>;
}
