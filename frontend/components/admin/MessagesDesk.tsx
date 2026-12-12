"use client";

import { Check, MessageCircle } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { api, ApiError } from "@/lib/api";

interface Msg {
  id: number; event: string; reference: string; name: string; phone: string; body: string; state: "PENDING" | "SENT" | "FAILED" | "SKIPPED";
  channel: "manual" | "auto"; error: string; by: string; created_at: string; sent_at: string | null;
}
export interface Messages { automatic: boolean; waiting: number; messages: Msg[] }

const LABEL: Record<string, string> = {
  plan_received: "Booking received", plan_approved: "Plan approved, please pay", payment_received: "Payment received", payment_not_received: "Payment not matched",
  day_skipped: "Day skipped", box_missed: "Box not delivered", cancelled: "Cancelled", cancelled_refund: "Cancelled, refund due", refund_sent: "Refund sent",
  plan_complete: "Plan complete", taste_requested: "Taste box received", taste_confirmed: "Taste box confirmed", taste_cancelled: "Taste box cancelled",
  taste_delivered: "Taste box delivered",
};
const when = (iso: string | null) => (iso ? new Date(iso).toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "short" }) : "");

/** Messages to families. Without Meta's WhatsApp Business Platform, each one is sent with two clicks. */
export function MessagesDesk({ token, onError, onCount }: { token: string; onError: (e: unknown) => void; onCount: (n: number) => void }) {
  const [data, setData] = useState<Messages | null>(null);
  const [opened, setOpened] = useState<number[]>([]);
  const [error, setError] = useState("");
  const load = useCallback(() => {
    api<Messages>("/api/v1/messages", { token }).then((d) => { setData(d); onCount(d.waiting); }).catch(onError);
  }, [token, onError, onCount]);
  useEffect(load, [load]);

  async function act(m: Msg, action: "sent" | "skip" | "retry") {
    setError("");
    try {
      await api(`/api/v1/messages/${m.id}`, { method: "POST", token, body: JSON.stringify({ action }) });
      load();
    } catch (e) {
      if (e instanceof ApiError && e.status !== 401) setError(e.message);
      else onError(e);
    }
  }

  if (!data) return <p className="text-mute">Loading messages...</p>;
  const waiting = data.messages.filter((m) => m.state === "PENDING" || m.state === "FAILED");
  const done = data.messages.filter((m) => m.state === "SENT" || m.state === "SKIPPED");
  return (
    <div className="space-y-6">
      <p className="border border-line bg-white p-4">
        {data.automatic
          ? "Messages are sent automatically through the WhatsApp Business Platform. Only the ones that failed are listed for you."
          : "Messages are not sent automatically yet. For each one, press Open in WhatsApp, send it, then press Mark as sent. Once your WhatsApp Business Platform details are added, these go out by themselves."}
      </p>
      {error && <p role="alert" className="border border-terra bg-white p-3">{error}</p>}
      <section>
        <h2 className="text-xl font-bold">To send ({waiting.length})</h2>
        {waiting.length === 0 ? <p className="mt-3 border border-line bg-white p-6 text-center text-mute">Nothing to send.</p> : (
          <ul className="mt-3 grid gap-4 lg:grid-cols-2">
            {waiting.map((m) => (
              <li key={m.id} className="border border-ink bg-white p-5">
                <div className="flex flex-wrap items-baseline justify-between gap-2">
                  <p className="font-bold">{m.name} <span className="font-normal text-mute">{m.reference}</span></p>
                  <span className="text-sm font-semibold text-terra">{LABEL[m.event] ?? m.event}</span>
                </div>
                <p className="text-sm text-mute">{m.phone}, {when(m.created_at)}</p>
                {m.state === "FAILED" && <p className="mt-2 border border-terra p-2 text-sm">Automatic sending failed ({m.error}). Send it by hand, or try again.</p>}
                <p className="mt-3 bg-sand p-3 text-[0.9375rem]">{m.body}</p>
                <div className="mt-3 flex flex-wrap gap-2">
                  <a href={`https://wa.me/${m.phone.replace(/\D/g, "")}?text=${encodeURIComponent(m.body)}`} target="_blank" rel="noopener noreferrer"
                    onClick={() => setOpened((o) => [...o, m.id])} className="btn btn-line min-h-11!">
                    <MessageCircle size={17} aria-hidden /> Open in WhatsApp<span className="sr-only"> for {m.name}</span>
                  </a>
                  <button type="button" onClick={() => void act(m, "sent")} className={`btn min-h-11! ${opened.includes(m.id) ? "btn-primary" : "btn-line"}`}>
                    <Check size={17} aria-hidden /> Mark as sent<span className="sr-only"> for {m.name}</span>
                  </button>
                  {m.state === "FAILED" && data.automatic && <button type="button" onClick={() => void act(m, "retry")} className="min-h-11 px-2 font-semibold">Try again</button>}
                  <button type="button" onClick={() => void act(m, "skip")} className="min-h-11 px-2 text-mute underline underline-offset-4">Don&rsquo;t send</button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </section>
      {done.length > 0 && (
        <section>
          <h2 className="text-xl font-bold">Sent recently</h2>
          <ul className="mt-3 divide-y divide-line border-y border-line bg-white">
            {done.map((m) => (
              <li key={m.id} className="flex flex-wrap justify-between gap-x-4 px-4 py-2.5">
                <span><strong>{m.name}</strong> {m.reference}, {LABEL[m.event] ?? m.event}</span>
                <span className="text-mute">{m.state === "SKIPPED" ? "Not sent" : m.by === "automatic" ? "Sent automatically" : `Sent by ${m.by}`}{m.sent_at && `, ${when(m.sent_at)}`}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
