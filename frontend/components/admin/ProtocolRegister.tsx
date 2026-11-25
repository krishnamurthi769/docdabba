"use client";

import { BadgeCheck, ChevronDown } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { api, ApiError } from "@/lib/api";
import { packageName, type ProtocolInfo } from "@/lib/catalogue";

interface State extends ProtocolInfo {
  active: boolean;
  signed_by: string | null;
  registration_no: string | null;
  signed_at: string | null;
  changed_since_sign_off: boolean;
}

export function ProtocolRegister({ token, onError }: { token: string; onError: (e: unknown) => void }) {
  const [rows, setRows] = useState<State[] | null>(null);
  const [open, setOpen] = useState("");

  const load = useCallback(
    () => api<State[]>("/api/v1/admin/protocols", { token }).then(setRows).catch(onError),
    [token, onError],
  );
  useEffect(() => { void load(); }, [load]);

  if (!rows) return <p className="text-mute">Loading protocols...</p>;
  const active = rows.filter((r) => r.active).length;
  return (
    <div>
      <p className="max-w-3xl text-lg">
        {active} of {rows.length} protocols draft plans automatically. Orders for the rest arrive as manual review with a suggested plan, until a Registered Dietitian signs the protocol off. Changing a protocol cancels its sign-off.
      </p>
      <ul className="mt-6 border border-line bg-white">
        {rows.map((r) => (
          <li key={r.code} className="border-b border-line last:border-b-0">
            <button type="button" aria-expanded={open === r.code} onClick={() => setOpen(open === r.code ? "" : r.code)} className="flex w-full flex-wrap items-center gap-x-4 gap-y-1 p-4 text-left hover:bg-cream">
              <span className="min-w-0 flex-1 font-bold">{r.name} <span className="font-normal text-mute">{packageName(r.package)}</span></span>
              <Status r={r} />
              <ChevronDown size={20} aria-hidden className={`transition-transform ${open === r.code ? "rotate-180" : ""}`} />
            </button>
            {open === r.code && <Review r={r} token={token} onError={onError} onSigned={load} />}
          </li>
        ))}
      </ul>
    </div>
  );
}

function Status({ r }: { r: State }) {
  if (r.from_playbook && !r.signed_by) return <span className="border border-sage px-2 py-0.5 text-sm font-semibold text-sage">Founder&rsquo;s playbook</span>;
  if (r.active) return <span className="flex items-center gap-1.5 border border-sage bg-sage px-2 py-0.5 text-sm font-semibold text-white"><BadgeCheck size={15} aria-hidden /> Signed off</span>;
  return <span className="border border-terra px-2 py-0.5 text-sm font-semibold text-terra">{r.changed_since_sign_off ? "Changed, sign again" : "Not signed off"}</span>;
}

function Review({ r, token, onError, onSigned }: { r: State; token: string; onError: (e: unknown) => void; onSigned: () => Promise<void> }) {
  const [reg, setReg] = useState("");
  const [sure, setSure] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function sign(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      await api(`/api/v1/admin/protocols/${r.code}/sign-off`, { method: "POST", token, body: JSON.stringify({ registration_no: reg, confirmed: sure }) });
      setReg("");
      setSure(false);
      await onSigned();
    } catch (err) {
      if (err instanceof ApiError && err.status !== 401) setError(err.message);
      else onError(err);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="border-t border-line bg-cream p-4 sm:p-6">
      <p className="max-w-3xl">{r.summary}</p>
      <div className="mt-5 grid gap-5 lg:grid-cols-3">
        {r.stages.map((s) => (
          <section key={s.code} className="border border-line bg-white p-4">
            <h4 className="font-bold">{s.label}</h4>
            <p className="text-sm text-mute">{s.code === "steady" ? "Menus rotate through the week" : `From stage 1: day ${s.days.join(", ")}`}</p>
            {s.menus.map((m, i) => (
              <dl key={i} className="mt-3 border-t border-line pt-3 text-[0.9375rem]">
                <dt className="font-semibold">8:00 AM</dt><dd>{m.morning.join("; ")}</dd>
                <dt className="mt-1.5 font-semibold">7:00 PM</dt><dd>{m.evening.join("; ")}</dd>
              </dl>
            ))}
          </section>
        ))}
      </div>
      <div className="mt-5 grid gap-5 text-[0.9375rem] md:grid-cols-2">
        <div><h4 className="font-bold">Red List</h4><ul className="mt-1 list-disc space-y-1 pl-5">{r.avoid.map((a) => <li key={a.title}>{a.title}: {a.why}</li>)}</ul></div>
        <div><h4 className="font-bold">Warning signs shown to the family</h4><ul className="mt-1 list-disc space-y-1 pl-5">{r.danger.map((d) => <li key={d}>{d}</li>)}</ul></div>
      </div>
      {r.signed_by && <p className="mt-5">Last signed by {r.signed_by}, registration {r.registration_no}, on {new Date(r.signed_at ?? "").toLocaleDateString("en-IN", { dateStyle: "medium" })}.</p>}
      <form onSubmit={sign} className="mt-5 max-w-xl space-y-4 border-t border-line pt-5">
        {error && <p role="alert" className="border border-terra bg-white p-3">{error}</p>}
        <label className="block"><span className="label">Your dietitian registration number</span><input className="field" required minLength={3} maxLength={40} autoComplete="off" value={reg} onChange={(e) => setReg(e.target.value)} /></label>
        <label className="flex gap-3"><input type="checkbox" required className="mt-1 size-5 shrink-0 accent-sage" checked={sure} onChange={(e) => setSure(e.target.checked)} /><span>I am a Registered Dietitian. I have reviewed every stage, the Red List and the warning signs above.</span></label>
        <button type="submit" disabled={busy || !sure} className="btn btn-primary">{busy ? "Saving..." : `Sign off ${r.name}`}</button>
      </form>
    </div>
  );
}
