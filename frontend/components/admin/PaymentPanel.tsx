"use client";

import { AlertTriangle, MessageCircle } from "lucide-react";
import { useState } from "react";
import { api, ApiError } from "@/lib/api";
import type { Order } from "@/lib/types";

const rupees = (n: number) => `₹${n.toLocaleString("en-IN")}`;
const when = (iso: string | null) => (iso ? new Date(iso).toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "short" }) : "");
const nice = (iso: string) => new Date(`${iso}T00:00`).toLocaleDateString("en-IN", { weekday: "short", day: "numeric", month: "short" });

export function PaymentPanel({ order, token, onError, onChanged }: { order: Order; token: string; onError: (e: unknown) => void; onChanged: () => Promise<void> }) {
  const b = order.billing;
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [method, setMethod] = useState("upi");
  const [reference, setReference] = useState("");
  const [checked, setChecked] = useState(false);
  const [note, setNote] = useState("");
  const [amount, setAmount] = useState("");
  const [refund, setRefund] = useState("");
  const [reason, setReason] = useState("");
  const [cancelling, setCancelling] = useState(false);
  const [erasing, setErasing] = useState(false);
  const [word, setWord] = useState("");

  async function send(path: string, body: object) {
    setBusy(true);
    setError("");
    try {
      await api(`/api/v1/orders/${order.id}/${path}`, { method: "POST", token, body: JSON.stringify(body) });
      await onChanged();
      setChecked(false); setReference(""); setNote(""); setAmount(""); setRefund(""); setCancelling(false); setErasing(false);
    } catch (e) {
      if (e instanceof ApiError && e.status !== 401) setError(e.message);
      else onError(e);
    } finally {
      setBusy(false);
    }
  }

  const live = !order.cancellation;
  const waiting = b && b.state !== "PAID" && (live || b.state === "CLAIMED");
  const canChangeDays = live && b?.state === "PAID" && order.state !== "DONE";
  return (
    <section aria-label={b ? "Payment and days" : "Customer"} className="mt-5 border border-line bg-white p-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h3 className="text-lg font-bold">{b ? "Payment and days" : "Customer"}</h3>
        <a href={order.customer_whatsapp_url} target="_blank" rel="noopener noreferrer" className="flex min-h-11 items-center gap-2 font-semibold underline underline-offset-4"><MessageCircle size={18} aria-hidden /> Message the customer</a>
      </div>
      {error && <p role="alert" className="mt-3 border border-terra p-3">{error}</p>}
      {order.warnings.map((w) => <p key={w} className="mt-3 flex gap-2"><AlertTriangle size={18} className="mt-0.5 shrink-0 text-terra" aria-hidden /> {w}</p>)}
      {order.cancellation && <p className="mt-3 border border-terra p-3">Cancelled by {order.cancellation.by} on {when(order.cancellation.at)}. No food from {nice(order.cancellation.from_date)}.{order.cancellation.reason && ` Reason: ${order.cancellation.reason}`}</p>}

      {b && (
        <dl className="mt-3 flex flex-wrap gap-x-8 gap-y-2">
          <div><dt className="text-mute">Amount</dt><dd className="font-bold">{b.amount ? rupees(b.amount) : "Not set"}</dd></div>
          <div><dt className="text-mute">Status</dt><dd className="font-bold">{b.state === "PAID" ? "Paid" : b.state === "CLAIMED" ? "Customer says paid" : "Not paid"}</dd></div>
          {b.utr && <div><dt className="text-mute">Payment number</dt><dd className="font-medium">{b.utr}</dd></div>}
          {b.confirmed_at && <div><dt className="text-mute">Confirmed</dt><dd className="font-medium">{b.confirmed_by}, {b.method}, {when(b.confirmed_at)}</dd></div>}
          {b.refund_amount != null && <div><dt className="text-mute">Returned</dt><dd className="font-medium">{rupees(b.refund_amount)}, {b.refund_ref}</dd></div>}
        </dl>
      )}
      {b && b.utr_used_on.length > 0 && <p role="alert" className="mt-3 border-2 border-terra p-3 font-semibold">The same payment number was given on {b.utr_used_on.join(", ")}. Check the bank carefully.</p>}

      {waiting && (
        <div className="mt-4 grid gap-5 border-t border-line pt-4 md:grid-cols-2">
          <form className="space-y-3" onSubmit={(e) => { e.preventDefault(); void send("payment", { action: "confirm", method, reference }); }}>
            <p className="font-semibold">Money received</p>
            <div className="grid grid-cols-2 gap-3">
              <label><span className="label">How</span><select className="field" value={method} onChange={(e) => setMethod(e.target.value)}><option value="upi">UPI</option><option value="cash">Cash</option><option value="bank">Bank transfer</option></select></label>
              <label><span className="label">Bank reference</span><input className="field" maxLength={40} value={reference} onChange={(e) => setReference(e.target.value)} /></label>
            </div>
            <label className="flex gap-3"><input type="checkbox" required className="mt-1 size-5 shrink-0 accent-sage" checked={checked} onChange={(e) => setChecked(e.target.checked)} /><span>I have seen {b.amount ? rupees(b.amount) : "the amount"} in our account or in cash.</span></label>
            <button type="submit" disabled={busy || !checked || !b.amount} className="btn btn-primary">Confirm payment</button>
          </form>
          <div className="space-y-5">
            {b.state === "CLAIMED" && (
              <form className="space-y-3" onSubmit={(e) => { e.preventDefault(); void send("payment", { action: "reject", note }); }}>
                <label className="block"><span className="label">Not received? Tell the customer why</span><input className="field" required maxLength={300} placeholder="For example, the amount was ₹1" value={note} onChange={(e) => setNote(e.target.value)} /></label>
                <button type="submit" disabled={busy} className="btn btn-line">Payment not received</button>
              </form>
            )}
            {b.state === "DUE" && (
              <form className="space-y-3" onSubmit={(e) => { e.preventDefault(); void send("payment", { action: "amount", amount: Number(amount) }); }}>
                <label className="block"><span className="label">Change the amount (₹)</span><input className="field" type="number" required min={1} max={100000} step={1} value={amount} onChange={(e) => setAmount(e.target.value)} /></label>
                <button type="submit" disabled={busy} className="btn btn-line">Save amount</button>
              </form>
            )}
          </div>
        </div>
      )}

      {b && b.refund_due > 0 && (
        <form className="mt-4 space-y-3 border-t border-line pt-4" onSubmit={(e) => { e.preventDefault(); void send("refund", { reference: refund }); }}>
          <p><strong>Return {rupees(b.refund_due)}</strong> to the customer from your bank or UPI app, then record it here.</p>
          <label className="block max-w-sm"><span className="label">Refund reference</span><input className="field" required minLength={3} maxLength={60} value={refund} onChange={(e) => setRefund(e.target.value)} /></label>
          <button type="submit" disabled={busy} className="btn btn-primary">Refund sent</button>
        </form>
      )}

      {b?.state === "PAID" && order.days.length > 0 && (
        <ol className="mt-4 grid gap-x-6 border-t border-line pt-2 md:grid-cols-2">
          {order.days.map((r) => (
            <li key={r.date} className="flex min-h-12 flex-wrap items-center justify-between gap-x-3 border-b border-line py-1.5">
              <span><strong>{nice(r.date)}</strong> {r.skipped ? <span className="text-mute">skipped</span> : `day ${r.day}`}{r.morning_state && <span className="text-mute">, 8 AM {r.morning_state.toLowerCase()}</span>}{r.evening_state && <span className="text-mute">, 7 PM {r.evening_state.toLowerCase()}</span>}</span>
              {canChangeDays && (r.locked ? <span className="text-sm text-mute">locked</span> : (
                <button type="button" disabled={busy} onClick={() => void send(r.skipped ? "resume" : "skip", { date: r.date })} className="min-h-11 text-sm font-semibold underline underline-offset-4">{r.skipped ? "Bring back" : "Skip"}<span className="sr-only"> {nice(r.date)}</span></button>
              ))}
            </li>
          ))}
        </ol>
      )}

      {order.status === "APPROVED" && (
        <div className="mt-4 border-t border-line pt-4">
          <div className="flex flex-wrap items-center justify-between gap-x-4">
            <h4 className="font-bold">Dish choices</h4>
            {live && order.state !== "DONE" && <button type="button" disabled={busy} onClick={() => void send("choices", { allow: !order.swaps_allowed })} className="min-h-11 font-semibold underline underline-offset-4">{order.swaps_allowed ? "Fix the menu" : "Let the family choose"}</button>}
          </div>
          {order.choices.length === 0 ? <p className="text-mute">{order.swaps_allowed ? "The family can change dishes. None changed." : "The menu is fixed."}</p> : (
            <>
              <ul className="space-y-1">{order.choices.map((c) => <li key={`${c.day}${c.box}${c.original}`}>Day {c.day}, {c.box === "morning" ? "8 AM" : "7 PM"}: <strong>{c.chosen}</strong> <span className="text-mute">instead of {c.original}</span></li>)}</ul>
              {live && order.state !== "DONE" && <button type="button" disabled={busy} onClick={() => void send("choices", { reset: true })} className="min-h-11 font-semibold underline underline-offset-4">Put the approved menu back</button>}
            </>
          )}
        </div>
      )}

      {live && order.state !== "DONE" && (cancelling ? (
        <form className="mt-4 space-y-3 border border-terra p-4" onSubmit={(e) => { e.preventDefault(); void send("cancel", { reason }); }}>
          <label className="block"><span className="label">Reason for cancelling</span><input className="field" required maxLength={300} value={reason} onChange={(e) => setReason(e.target.value)} /></label>
          <p className="text-sm">Locked days are still cooked. This cannot be undone.</p>
          <div className="flex flex-wrap gap-3"><button type="button" onClick={() => setCancelling(false)} className="btn btn-line">Keep the order</button><button type="submit" disabled={busy} className="btn btn-primary">Cancel the order</button></div>
        </form>
      ) : <button type="button" onClick={() => setCancelling(true)} className="mt-4 min-h-11 font-semibold underline underline-offset-4">Cancel this order</button>)}

      {erasing ? (
        <form className="mt-4 space-y-3 border border-terra p-4" onSubmit={(e) => { e.preventDefault(); void send("erase", { confirm: word.trim().toUpperCase(), reason }); }}>
          {order.erase_blocked ? <p>{order.erase_blocked}</p> : (
            <>
              <p>Only when the family asks. Everything except the money line is deleted. It cannot be undone.</p>
              <label className="block"><span className="label">Reason</span><input className="field" required maxLength={60} value={reason} onChange={(e) => setReason(e.target.value)} /></label>
              <label className="block"><span className="label">Type DELETE</span><input className="field" autoComplete="off" value={word} onChange={(e) => setWord(e.target.value)} /></label>
            </>
          )}
          <div className="flex flex-wrap gap-3"><button type="button" onClick={() => setErasing(false)} className="btn btn-line">Back</button>{!order.erase_blocked && <button type="submit" disabled={busy || word.trim().toUpperCase() !== "DELETE"} className="btn btn-primary">Delete the record</button>}</div>
        </form>
      ) : <button type="button" onClick={() => { setWord(""); setReason(""); setErasing(true); }} className="mt-1 block min-h-11 text-mute underline underline-offset-4">Delete this record</button>}
    </section>
  );
}
