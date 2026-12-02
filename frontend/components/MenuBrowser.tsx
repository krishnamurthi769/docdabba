"use client";

import { Moon, Sun } from "lucide-react";
import { useEffect, useState } from "react";
import { contains, GROUPS, protocols, weekOf } from "@/lib/catalogue";
import { stageName } from "@/lib/types";
import { ScanButton } from "./Scanner";

const ALLERGENS = ["milk", "wheat or gluten", "nuts", "soy", "sesame"];

/** The whole week for any condition, with allergens. What is cooked for one patient is set by their dietitian. */
export function MenuBrowser() {
  const [code, setCode] = useState("typhoid");
  const [start, setStart] = useState("");
  const [avoid, setAvoid] = useState<string[]>([]);

  useEffect(() => {
    const wanted = new URLSearchParams(window.location.search).get("for");
    if (wanted && protocols.some((p) => p.code === wanted)) setCode(wanted);
  }, []);

  const p = protocols.find((x) => x.code === code) ?? protocols[0]!;
  const from = p.stages.some((s) => s.code === start) ? start : p.stages[0]!.code;
  const week = weekOf(p, from);
  const toggle = (a: string) => setAvoid((v) => (v.includes(a) ? v.filter((x) => x !== a) : [...v, a]));
  const dish = (name: string) => {
    const has = contains(name);
    const hit = has.filter((a) => avoid.includes(a));
    return (
      <li key={name} className={hit.length ? "text-terra" : ""}>
        {name}
        {has.length > 0 && <span className={`block text-sm ${hit.length ? "font-semibold" : "text-mute"}`}>{hit.length ? `Contains ${hit.join(", ")}. Swapped when you tell us.` : `Contains ${has.join(", ")}`}</span>}
      </li>
    );
  };

  return (
    <>
      <div className="max-w-2xl">
        <h1 className="text-3xl font-bold sm:text-5xl">The menu, day by day.</h1>
        <p className="mt-5 text-lg text-mute">Choose the illness to see the whole week. After your dietitian approves your plan, you can change dishes within the choices that are safe for you, until 8 PM the evening before.</p>
      </div>

      <div className="mt-9 grid gap-5 border border-ink bg-white p-5 sm:p-7 lg:grid-cols-[1fr_1fr]">
        <label className="block">
          <span className="label">Illness</span>
          <select className="field" value={code} onChange={(e) => { setCode(e.target.value); setStart(""); }}>
            {GROUPS.map((g) => (
              <optgroup key={g.code} label={g.title}>
                {protocols.filter((x) => x.package === g.code).map((x) => <option key={x.code} value={x.code}>{x.name}</option>)}
              </optgroup>
            ))}
          </select>
        </label>
        {p.stages.length > 1 && (
          <label className="block">
            <span className="label">Starting from</span>
            <select className="field" value={from} onChange={(e) => setStart(e.target.value)}>
              {p.stages.map((s) => <option key={s.code} value={s.code}>{stageName(s.code, s.label)}</option>)}
            </select>
          </label>
        )}
        <fieldset className="lg:col-span-2">
          <legend className="label">Mark dishes that contain</legend>
          <div className="flex flex-wrap gap-x-6 gap-y-1">
            {ALLERGENS.map((a) => (
              <label key={a} className="flex min-h-11 items-center gap-2.5"><input type="checkbox" className="size-5 accent-sage" checked={avoid.includes(a)} onChange={() => toggle(a)} /> {a[0]!.toUpperCase() + a.slice(1)}</label>
            ))}
          </div>
        </fieldset>
      </div>

      <p className="mt-6 text-lg" aria-live="polite"><strong>{p.name}.</strong> {p.summary}</p>

      <ol className="mt-6 grid border border-ink bg-white md:grid-cols-2 xl:grid-cols-3">
        {week.map((d) => (
          <li key={d.day} className="border-t border-line p-5 first:border-t-0 sm:p-6 md:border-l md:border-line md:[&:nth-child(2)]:border-t-0 md:max-xl:odd:border-l-0 xl:[&:nth-child(3)]:border-t-0 xl:[&:nth-child(3n+1)]:border-l-0">
            <h2 className="text-xl font-bold">Day {d.day} <span className="text-base font-normal text-mute">{stageName(d.stage, d.label)}</span></h2>
            <div className="mt-4 space-y-4">
              <div><h3 className="flex items-center gap-2 font-bold"><Sun size={18} className="text-terra" aria-hidden /> 8:00 AM</h3><ul className="mt-1.5 space-y-1.5">{d.morning.map(dish)}</ul></div>
              <div><h3 className="flex items-center gap-2 font-bold"><Moon size={18} className="text-terra" aria-hidden /> 7:00 PM</h3><ul className="mt-1.5 space-y-1.5">{d.evening.map(dish)}</ul></div>
            </div>
          </li>
        ))}
        <li className="flex flex-col justify-between gap-5 border-t border-line bg-sand p-5 sm:p-6 md:border-l md:max-xl:border-l xl:col-span-2">
          <div>
            <h2 className="text-xl font-bold">Make it yours, safely</h2>
            <ul className="mt-3 list-disc space-y-1.5 pl-5">
              <li>Your medicines, allergies and other illnesses change this menu automatically.</li>
              <li>Swap up to two dishes a day for others of the same kind.</li>
              <li>Skip a day, and it moves to the end of your plan.</li>
              <li>Not allowed: adding dishes from outside your plan. That is what keeps it safe.</li>
            </ul>
          </div>
          <ScanButton plan={p.package}>Scan &amp; book</ScanButton>
        </li>
      </ol>
      <p className="mt-5 text-sm text-mute">Cooked in one kitchen that uses milk, wheat, nuts, soy and sesame. Tell us about every allergy when you book. This menu is a guide. Your dietitian sets your own plan.</p>
    </>
  );
}
