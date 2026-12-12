"use client";

import { AlertTriangle, ArrowLeft, Camera, Check, FileText, ImageUp, LoaderCircle, MessageCircle, Plus, X } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { createContext, useCallback, useContext, useEffect, useId, useRef, useState } from "react";
import { api, ApiError } from "@/lib/api";
import { CONSENT_TEXT, WHATSAPP_NUMBER } from "@/lib/site";
import { packages, personal, protocols } from "@/lib/catalogue";
import { Reading } from "@/components/Reading";
import { stageName, type ConfirmResult, type PlanCode, type ScanResult } from "@/lib/types";

const OpenScanner = createContext<(plan?: PlanCode) => void>(() => {});
export const useScanner = () => useContext(OpenScanner);

export function ScannerProvider({ children }: { children: React.ReactNode }) {
  const [session, setSession] = useState<{ plan: PlanCode; key: number } | null>(null);
  const open = useCallback((plan: PlanCode = "auto") => setSession({ plan, key: Date.now() }), []);
  return (
    <OpenScanner.Provider value={open}>
      {children}
      {session && <ScannerDialog key={session.key} initialPlan={session.plan} onClose={() => setSession(null)} />}
    </OpenScanner.Provider>
  );
}

export function ScanButton({
  plan = "auto", className = "btn btn-primary", children,
}: { plan?: PlanCode; className?: string; children: React.ReactNode }) {
  const open = useScanner();
  return <button type="button" className={className} onClick={() => open(plan)}>{children}</button>;
}

const MAX_BYTES = 10 * 1024 * 1024;
const MAX_TOTAL = 30 * 1024 * 1024;
const MAX_PAGES = 6;
const TYPES = ["image/jpeg", "image/png", "image/webp", "application/pdf"];

function ScannerDialog({ initialPlan, onClose }: { initialPlan: PlanCode; onClose: () => void }) {
  const ref = useRef<HTMLDialogElement>(null);
  const router = useRouter();
  const top = useRef<HTMLHeadingElement>(null);
  const request = useRef<AbortController | null>(null);
  const [step, setStep] = useState<"form" | "reading" | "result" | "done">("form");
  const [form, setForm] = useState({ patient_name: "", phone: "", address: "", allergies: "", plan_code: initialPlan });
  const [files, setFiles] = useState<File[]>([]);
  const [consent, setConsent] = useState(false);
  const [scan, setScan] = useState<ScanResult | null>(null);
  const [done, setDone] = useState<ConfirmResult | null>(null);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    const dialog = ref.current;
    dialog?.showModal();
    document.body.style.overflow = "hidden";
    return () => {
      document.body.style.overflow = "";
      request.current?.abort();
      dialog?.close();
    };
  }, []);

  useEffect(() => {
    if (step !== "form") top.current?.focus();
    ref.current?.scrollTo(0, 0);
  }, [step]);

  function add(list: FileList | null) {
    setError("");
    const chosen = [...(list ?? [])];
    if (!chosen.length) return;
    if (chosen.some((f) => !TYPES.includes(f.type))) return setError("Choose JPG, PNG or WEBP photos, or a PDF.");
    if (chosen.some((f) => f.size > MAX_BYTES)) return setError("One of the files is larger than 10 MB.");
    const all = [...files, ...chosen];
    if (all.length > MAX_PAGES) return setError(`Send up to ${MAX_PAGES} pages at a time.`);
    if (all.reduce((n, f) => n + f.size, 0) > MAX_TOTAL) return setError("The files are larger than 30 MB together.");
    setFiles(all);
  }

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    if (!files.length || !consent) return;
    setError("");
    setStep("reading");
    const body = new FormData();
    Object.entries(form).forEach(([k, v]) => body.append(k, v));
    body.append("consent_granted", "true");
    files.forEach((f) => body.append("file", f));
    request.current = new AbortController();
    try {
      setScan(await api<ScanResult>("/api/v1/scan-prescription", { method: "POST", body, signal: request.current.signal }));
      setStep("result");
    } catch (err) {
      if (!(err instanceof ApiError)) return;
      setError(err.message);
      setStep("form");
    }
  }

  async function tellIllness(condition: string) {
    if (!scan) return;
    setSaving(true);
    setError("");
    try {
      setScan(
        await api<ScanResult>(`/api/v1/orders/${scan.order_id}/condition`, {
          method: "POST", body: JSON.stringify({ confirm_token: scan.confirm_token, condition }),
        }),
      );
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Something went wrong. Please try again.");
    } finally {
      setSaving(false);
    }
  }

  async function confirm() {
    if (!scan) return;
    setSaving(true);
    setError("");
    try {
      setDone(
        await api<ConfirmResult>(`/api/v1/orders/${scan.order_id}/confirm`, {
          method: "POST", body: JSON.stringify({ confirm_token: scan.confirm_token }),
        }),
      );
      setFiles([]); // the pages are no longer needed in the browser either
      setStep("done");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Something went wrong. Please try again.");
    } finally {
      setSaving(false);
    }
  }

  const titles = {
    form: "Upload your prescription", reading: "Reading your document",
    result: scan?.draft.status === "MANUAL_REVIEW_REQUIRED" ? "Your document was read" : "Here is what we matched", done: "Sent to the dietitian",
  };
  const set = (k: keyof typeof form) => (e: { target: { value: string } }) => setForm((f) => ({ ...f, [k]: e.target.value }));

  return (
    <dialog
      ref={ref}
      aria-labelledby="scanner-title"
      onCancel={(e) => { e.preventDefault(); if (step !== "reading" && !saving) onClose(); }}
      className="m-0 h-dvh max-h-none w-full max-w-none overflow-y-auto bg-cream text-ink sm:m-auto sm:h-auto sm:max-h-[92dvh] sm:max-w-2xl sm:border sm:border-ink"
    >
      <div className="sticky top-0 z-10 flex items-center justify-between gap-4 border-b border-line bg-cream px-5 py-4 sm:px-8">
        <h2 id="scanner-title" ref={top} tabIndex={-1} className="text-xl font-bold outline-none">{titles[step]}</h2>
        {step !== "reading" && (
          <button type="button" onClick={onClose} aria-label="Close" className="grid size-11 place-items-center hover:bg-sand"><X size={22} /></button>
        )}
      </div>

      <div className="px-5 py-6 sm:px-8">
        {error && (
          <p role="alert" className="mb-5 flex gap-2.5 border border-terra bg-white p-3.5 text-[0.9375rem]">
            <AlertTriangle size={20} className="mt-0.5 shrink-0 text-terra" aria-hidden />
            <span>
              {error}
              {step === "form" && WHATSAPP_NUMBER && (
                <a href={`https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent("Hello DocDabba, I want to book a recovery plan. I am sending the prescription photo here.")}`}
                  target="_blank" rel="noopener noreferrer" className="mt-2 flex items-center gap-2 font-semibold underline underline-offset-4">
                  <MessageCircle size={18} aria-hidden /> Or send the prescription photo on WhatsApp; we will book it for you
                </a>
              )}
            </span>
          </p>
        )}

        {step === "form" && (
          <form onSubmit={submit} className="space-y-5">
            <Picker files={files} onAdd={add} onRemove={(i) => { setError(""); setFiles((f) => f.filter((_, n) => n !== i)); }} />
            <div className="grid gap-5 sm:grid-cols-2">
              <Field label="Patient name"><input className="field" required minLength={2} maxLength={80} autoComplete="name" value={form.patient_name} onChange={set("patient_name")} /></Field>
              <Field label="Phone / WhatsApp number"><input className="field" required type="tel" inputMode="tel" autoComplete="tel" maxLength={20} value={form.phone} onChange={set("phone")} /></Field>
            </div>
            <Field label="Delivery address"><textarea className="field" required minLength={8} maxLength={400} rows={2} autoComplete="street-address" value={form.address} onChange={set("address")} /></Field>
            <div className="grid gap-5 sm:grid-cols-2">
              <Field label="Plan">
                <select className="field" value={form.plan_code} onChange={set("plan_code")}>
                  <option value="auto">Match from my document</option>
                  {packages.map((p) => <option key={p.code} value={p.code}>{p.name}</option>)}
                </select>
              </Field>
              <Field label="Food allergies (optional)"><input className="field" maxLength={300} placeholder="For example, milk, peanuts" value={form.allergies} onChange={set("allergies")} /></Field>
            </div>
            <label className="flex cursor-pointer gap-3 border border-line bg-sand p-4 text-[0.9375rem] leading-relaxed">
              <input type="checkbox" required checked={consent} onChange={(e) => setConsent(e.target.checked)} className="mt-1 size-5 shrink-0 accent-sage" />
              <span>{CONSENT_TEXT}</span>
            </label>
            <p className="text-sm text-mute">
              The pages are read by OpenAI&rsquo;s service and are never saved by DocDabba. Your name, phone number and address are not sent with it. <Link href="/privacy" target="_blank" className="underline underline-offset-2">Privacy</Link>
            </p>
            <button type="submit" disabled={!consent || !files.length} className="btn btn-primary w-full">Scan prescription</button>
          </form>
        )}

        {step === "reading" && (
          <div role="status" className="grid place-items-center gap-5 py-20 text-center">
            <LoaderCircle size={40} className="animate-spin text-sage" aria-hidden />
            <p className="max-w-sm text-lg">Reading clinical notes &amp; checking drug-food interactions...</p>
            <p className="max-w-sm text-mute">Every page is read twice and compared. This usually takes 20 to 60 seconds.</p>
          </div>
        )}

        {step === "result" && scan && (
          <Result scan={scan} saving={saving} onConfirm={confirm} onTell={tellIllness} onBack={() => { setScan(null); setStep("form"); }} />
        )}

        {step === "done" && done && (
          <div>
            <p className="text-lg leading-relaxed">
              {done.status === "MANUAL_REVIEW_REQUIRED"
                ? "A Registered Dietitian will study your document and write the plan. Nothing is cooked until they approve it."
                : "A Registered Dietitian will check the plan. Nothing is cooked until they approve it."}
            </p>
            <dl className="my-6 border-y border-line py-4">
              <dt className="text-mute">Your booking reference</dt>
              <dd className="text-3xl font-bold tracking-wide">{done.reference}</dd>
            </dl>
            <button
              type="button" className="btn btn-line mb-3 w-full"
              onClick={() => {
                try { sessionStorage.setItem("docdabba-track", JSON.stringify({ reference: done.reference, phone: form.phone })); } catch { /* the page asks for them */ }
                onClose();
                router.push("/track");
              }}
            >
              Track this order
            </button>
            {done.whatsapp_url ? (
              <a href={done.whatsapp_url} target="_blank" rel="noopener noreferrer" className="btn btn-primary w-full"><MessageCircle size={20} aria-hidden /> Continue on WhatsApp</a>
            ) : (
              <p className="border border-line bg-sand p-4">We will contact you on the number you gave. Keep the reference: you need it to pay and follow your order.</p>
            )}
          </div>
        )}
      </div>
    </dialog>
  );
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return <label className="block"><span className="label">{label}</span>{children}</label>;
}

function Thumb({ file }: { file: File }) {
  const [url, setUrl] = useState("");
  useEffect(() => {
    if (!file.type.startsWith("image/")) return;
    const u = URL.createObjectURL(file);
    setUrl(u);
    return () => URL.revokeObjectURL(u);
  }, [file]);
  return url
    // eslint-disable-next-line @next/next/no-img-element -- local preview of the chosen photo
    ? <img src={url} alt="" className="size-16 shrink-0 object-cover" />
    : <span className="grid size-16 shrink-0 place-items-center bg-sand"><FileText size={26} className="text-sage" aria-hidden /></span>;
}

function Picker({ files, onAdd, onRemove }: { files: File[]; onAdd: (f: FileList | null) => void; onRemove: (i: number) => void }) {
  const [over, setOver] = useState(false);
  const id = useId();
  const input = (label: React.ReactNode, className: string, camera = false) => (
    <label className={`btn btn-line cursor-pointer bg-white has-focus-visible:outline-2 has-focus-visible:outline-terra ${className}`}>
      {label}
      <input
        id={camera ? undefined : `${id}-file`} type="file" className="sr-only" multiple={!camera} accept={camera ? "image/*" : TYPES.join(",")}
        {...(camera ? { capture: "environment" as const } : {})} onChange={(e) => { onAdd(e.target.files); e.target.value = ""; }}
      />
    </label>
  );
  return (
    <div
      onDragOver={(e) => { e.preventDefault(); setOver(true); }}
      onDragLeave={() => setOver(false)}
      onDrop={(e) => { e.preventDefault(); setOver(false); onAdd(e.dataTransfer.files); }}
      className={`border border-dashed p-5 ${over ? "border-terra bg-white" : files.length ? "border-sage bg-white" : "border-[#8d8677] bg-sand text-center"}`}
    >
      {files.length === 0 ? (
        <>
          <FileText size={30} className="mx-auto text-sage" aria-hidden />
          <p className="mt-3 font-semibold">Prescription, discharge summary, lab or scan report</p>
          <p className="mt-1 text-sm text-mute">Photos or PDF, up to {MAX_PAGES} pages of one patient. Include the page with the diagnosis.</p>
        </>
      ) : (
        <ul aria-label="Pages to scan" className="space-y-2.5">
          {files.map((f, i) => (
            <li key={`${f.name}-${f.lastModified}-${i}`} className="flex items-center gap-4">
              <Thumb file={f} />
              <p className="min-w-0 flex-1 truncate font-semibold">{f.name}</p>
              <button type="button" onClick={() => onRemove(i)} aria-label={`Remove ${f.name}`} className="grid size-11 place-items-center hover:bg-sand"><X size={20} /></button>
            </li>
          ))}
        </ul>
      )}
      {files.length < MAX_PAGES && (
        <div className={`mt-4 flex flex-wrap gap-3 ${files.length ? "" : "justify-center"}`}>
          {input(files.length ? <><Plus size={18} aria-hidden /> Add another page</> : <><ImageUp size={18} aria-hidden /> Choose photos or PDF</>, "")}
          {input(<><Camera size={18} aria-hidden /> Take photo</>, "sm:hidden", true)}
        </div>
      )}
      <p className={`mt-4 text-sm text-mute ${files.length ? "" : "mx-auto max-w-md"}`}>
        For the best reading: lay it flat in good light, fill the frame, keep all four corners in view, and hold the phone steady.
      </p>
    </div>
  );
}

const PHOTO_TIPS: Record<string, string> = {
  blurred: "The photo is blurred. Hold the phone steady and tap the page to focus.",
  dark: "The photo is dark. Move to brighter light.",
  glare: "Light is shining off the page. Tilt it away from the lamp or turn off the flash.",
  cut_off: "Part of the page is cut off. Keep all four corners in view.",
  too_far: "The photo was taken from too far away. Fill the frame with the page.",
  covered: "Something covers part of the page. Move it and retake the photo.",
  crumpled: "The page is folded or crumpled. Flatten it and retake the photo.",
};

function Result({ scan, saving, onConfirm, onTell, onBack }: { scan: ScanResult; saving: boolean; onConfirm: () => void; onTell: (c: string) => void; onBack: () => void }) {
  const { draft, extraction: x } = scan;
  const manual = draft.status === "MANUAL_REVIEW_REQUIRED";
  const flags = [...draft.clinical_alerts.filter((a) => !a.startsWith("Dietitian:")), ...draft.kitchen_modifiers.filter((m) => m.startsWith("LOW_SODIUM")).map(() => "Blood pressure: rock salt is reduced by 50%.")];
  const today = draft.plan[0];
  const suggestion = manual && draft.plan.length > 0;
  const named = protocols.find((p) => p.code === draft.protocol_code)?.name;
  const tips = (x.photo_problems ?? []).map((p) => PHOTO_TIPS[p]).filter(Boolean);
  const poor = tips.length > 0 || x.document_type === "unreadable" || x.legibility_score < 0.75;
  const unnamed = x.primary_condition === "unknown" && !x.newborn && !["unreadable", "not_medical"].includes(x.document_type);
  return (
    <div className="space-y-6">
      {manual ? (
        <div className="border border-terra bg-white p-5">
          <p className="text-lg font-bold">{suggestion && named ? `${named}: a dietitian will confirm` : "A dietitian needs to read this personally"}</p>
          <p className="mt-1">{suggestion ? "We have prepared a suggestion, but a dietitian must check it first, because:" : "We did not match a plan automatically, because:"}</p>
          <ul className="mt-3 list-disc space-y-1.5 pl-5">{draft.manual_review_reasons.map((r) => <li key={r}>{r}</li>)}</ul>
        </div>
      ) : (
        <div className="border border-sage bg-white p-5">
          <p className="text-mute">Starting stage</p>
          <p className="text-2xl font-bold">{draft.starting_stage && stageName(draft.starting_stage, today?.stage_label)}</p>
          <p className="mt-1">{protocols.find((p) => p.code === draft.protocol_code)?.name} protocol</p>
          {today && (
            <dl className="mt-4 grid gap-4 border-t border-line pt-4 sm:grid-cols-2">
              <div><dt className="font-semibold">Day 1, 8:00 AM</dt><dd className="mt-1">{today.morning.join("; ")}</dd></div>
              <div><dt className="font-semibold">Day 1, 7:00 PM</dt><dd className="mt-1">{today.evening.join("; ")}</dd></div>
            </dl>
          )}
        </div>
      )}

      {draft.plan.length > 0 && (
        <details className="border border-line bg-white">
          <summary className="cursor-pointer p-4 font-semibold">{manual ? "See the suggested 7-day menu" : "See all 7 days"}</summary>
          <ol className="border-t border-line">
            {draft.plan.map((day) => (
              <li key={day.day} className="border-b border-line p-4 last:border-b-0">
                <p className="font-bold">Day {day.day} <span className="font-normal text-mute">{stageName(day.stage, day.stage_label)}</span></p>
                <p className="mt-1"><span className="text-mute">8 AM: </span>{day.morning.join("; ")}</p>
                <p className="mt-1"><span className="text-mute">7 PM: </span>{day.evening.join("; ")}</p>
              </li>
            ))}
          </ol>
          <p className="border-t border-line p-4 text-sm text-mute">After a dietitian approves it, you can change some dishes on your order page.</p>
        </details>
      )}

      {flags.length > 0 && (
        <section>
          <h3 className="font-bold">Safety notes</h3>
          <ul className="mt-2 space-y-2">
            {flags.map((f) => (
              <li key={f} className="flex gap-2.5"><AlertTriangle size={19} className="mt-0.5 shrink-0 text-terra" aria-hidden /><span>{f.replace(/^Print on dabba sticker: /, "").replace(/^Family reported allergies: (.*)\. Check every dish\.$/, "Allergies you told us about: $1. The dietitian will check every dish.")}</span></li>
            ))}
          </ul>
        </section>
      )}

      {draft.danger_signs.length > 0 && (
        <section className="border border-line bg-sand p-4">
          <h3 className="font-bold">Call your doctor or 108 at once for</h3>
          <ul className="mt-2 list-disc space-y-1 pl-5">{draft.danger_signs.map((d) => <li key={d}>{d}</li>)}</ul>
        </section>
      )}

      {poor && (
        <section className="border border-line bg-sand p-4">
          <h3 className="font-bold">A clearer photo will give a better reading</h3>
          {tips.length > 0 && <ul className="mt-2 list-disc space-y-1 pl-5">{tips.map((t) => <li key={t}>{t}</li>)}</ul>}
          <button type="button" onClick={onBack} disabled={saving} className="btn btn-line mt-4 bg-white"><Camera size={18} aria-hidden /> Retake or add a page</button>
        </section>
      )}

      {unnamed && <TellIllness key={x.family_condition ?? ""} current={x.family_condition ?? ""} saving={saving} onTell={onTell} onBack={onBack} />}

      <Reading x={x} />

      <div className="flex flex-col-reverse gap-3 sm:flex-row">
        <button type="button" onClick={onBack} disabled={saving} className="btn btn-line"><ArrowLeft size={18} aria-hidden /> Change pages</button>
        <button type="button" onClick={onConfirm} disabled={saving} className="btn btn-primary flex-1">
          {saving ? <LoaderCircle size={18} className="animate-spin" aria-hidden /> : <Check size={18} aria-hidden />} Confirm &amp; Send to Dietitian
        </button>
      </div>
    </div>
  );
}

function TellIllness({ current, saving, onTell, onBack }: { current: string; saving: boolean; onTell: (c: string) => void; onBack: () => void }) {
  const [value, setValue] = useState(current);
  return (
    <section className="border border-line bg-sand p-4">
      <h3 className="font-bold">What did the doctor say the illness is?</h3>
      <p className="mt-1 text-[0.9375rem]">The pages you sent do not say it clearly. Add the prescription or discharge page, or choose it here. A dietitian will check before anything is cooked.</p>
      <div className="mt-3 flex flex-col gap-3 sm:flex-row">
        <select aria-label="Illness" className="field" value={value} onChange={(e) => setValue(e.target.value)}>
          <option value="">Choose an illness</option>
          {protocols.map((p) => <option key={p.code} value={p.code}>{p.name}</option>)}
          {personal.filter((p) => p.code !== "child").map((p) => <option key={p.code} value={p.code}>{p.name}</option>)}
          <option value="other">Something else, or not sure</option>
        </select>
        <button type="button" disabled={!value || value === current || saving} onClick={() => onTell(value)} className="btn btn-line shrink-0 bg-white">Use this</button>
      </div>
      <button type="button" onClick={onBack} disabled={saving} className="mt-3 min-h-11 font-semibold underline underline-offset-4">Add another page instead</button>
    </section>
  );
}
