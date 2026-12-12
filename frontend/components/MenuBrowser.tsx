"use client";

import { CalendarX, Moon, Plus, Repeat, Sun } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { useEffect, useState } from "react";
import { contains, GROUPS, picture, protocols, recipeId, weekOf } from "@/lib/catalogue";
import { ScanButton } from "./Scanner";

const ALLERGENS = ["milk", "wheat or gluten", "nuts", "soy", "sesame"];
const short = (a: string) => (a === "wheat or gluten" ? "Wheat" : a[0]!.toUpperCase() + a.slice(1));
const GROUP_PIC: Record<string, string> = {
  typhoid: "/images/thermometer.jpg", digestive: "/images/food-papaya.jpg", post_surgery: "/images/plan-soup.jpg",
  maternity: "/images/plan-turmeric.jpg", long_term: "/images/food-ragi.jpg",
};
const GROUP_SHORT: Record<string, string> = { typhoid: "Fever", digestive: "Stomach", post_surgery: "Surgery", maternity: "Mother", long_term: "Long-term" };

/** One illness, one day at a time. The dietitian sets each patient's own plan. */
export function MenuBrowser() {
  const [code, setCode] = useState("typhoid");
  const [day, setDay] = useState(1);
  const [avoid, setAvoid] = useState<string[]>([]);

  useEffect(() => {
    const wanted = new URLSearchParams(window.location.search).get("for");
    if (wanted && protocols.some((p) => p.code === wanted)) setCode(wanted);
  }, []);

  const p = protocols.find((x) => x.code === code) ?? protocols[0]!;
  const group = p.package;
  const inGroup = protocols.filter((x) => x.package === group);
  const week = weekOf(p, p.stages[0]!.code);
  const today = week[day - 1] ?? week[0]!;
  const toggle = (a: string) => setAvoid((v) => (v.includes(a) ? v.filter((x) => x !== a) : [...v, a]));
  const pick = (c: string) => { setCode(c); setDay(1); };

  return (
    <div className="mx-auto max-w-5xl">
      {/* Who is it for: round pictures, then the exact illness. */}
      <ul className="no-bar -mx-5 flex gap-4 overflow-x-auto px-5 pb-2 sm:gap-6">
        {GROUPS.map((g) => {
          const on = g.code === group;
          return (
            <li key={g.code} className="shrink-0">
              <button type="button" aria-pressed={on} onClick={() => pick(protocols.find((x) => x.package === g.code)!.code)} className="group w-20 sm:w-24">
                <span className={`relative block size-20 overflow-hidden rounded-full transition-all duration-300 sm:size-24 ${on ? "ring-4 ring-terra ring-offset-2 ring-offset-cream" : "opacity-70 ring-1 ring-line group-hover:opacity-100"}`}>
                  <Image src={GROUP_PIC[g.code] ?? "/images/plan-soup.jpg"} alt="" fill sizes="96px" className="object-cover" />
                </span>
                <span className={`mt-2 block text-center text-sm font-semibold ${on ? "text-terra" : ""}`}>{GROUP_SHORT[g.code] ?? g.title}</span>
              </button>
            </li>
          );
        })}
      </ul>

      {inGroup.length > 1 && (
        <div className="no-bar -mx-5 mt-6 flex gap-2 overflow-x-auto px-5 pb-1">
          {inGroup.map((x) => (
            <button key={x.code} type="button" aria-pressed={x.code === code} onClick={() => pick(x.code)}
              className={`chip shrink-0 ${x.code === code ? "border-ink! bg-ink! text-cream" : ""}`}>{x.name}</button>
          ))}
        </div>
      )}

      <div className="mt-8 flex flex-wrap items-center justify-between gap-4">
        <nav aria-label="Days" className="no-bar -mx-5 flex gap-2 overflow-x-auto px-5 sm:mx-0 sm:px-0">
          {week.map((d) => (
            <button key={d.day} type="button" aria-current={d.day === day ? "true" : undefined} onClick={() => setDay(d.day)}
              className={`grid size-12 shrink-0 place-items-center rounded-full border font-bold transition-colors sm:size-14 ${d.day === day ? "border-terra bg-terra text-white" : "border-line bg-white hover:border-ink"}`}>
              <span className="sr-only">Day </span>{d.day}
            </button>
          ))}
        </nav>
        <div className="flex flex-wrap items-center gap-1.5" role="group" aria-label="I avoid">
          <span className="mr-1 text-sm font-semibold text-mute">I avoid</span>
          {ALLERGENS.map((a) => (
            <button key={a} type="button" aria-pressed={avoid.includes(a)} onClick={() => toggle(a)}
              className={`min-h-9 rounded-full border px-3 text-sm font-semibold ${avoid.includes(a) ? "border-terra bg-terra text-white" : "border-line bg-white hover:border-ink"}`}>{short(a)}</button>
          ))}
        </div>
      </div>

      <p className="mt-5 flex flex-wrap items-center gap-2" aria-live="polite">
        <span className="rounded-full bg-sage/10 px-3 py-1 text-sm font-bold text-sage">Day {today.day} &middot; {today.label}</span>
        <span className="text-mute">{p.name}</span>
      </p>

      <div key={`${code}-${day}`} className="rise mt-5 grid gap-5 md:grid-cols-2">
        {([["morning", "8:00 AM", Sun, 0], ["evening", "7:00 PM", Moon, 1]] as const).map(([box, time, Icon, i]) => {
          const pic = picture(p.code, day + i);
          return (
            <section key={box} className="card overflow-hidden">
              <div className="relative h-36 overflow-hidden sm:h-44">
                <Image src={pic.src} alt={pic.alt} fill sizes="(min-width: 768px) 32rem, 100vw" className="object-cover" />
                <span className="absolute top-3 left-3 flex items-center gap-1.5 rounded-full bg-white/95 px-3 py-1.5 text-sm font-bold"><Icon size={16} className="text-terra" aria-hidden /> {time}</span>
              </div>
              <ul className="divide-y divide-line px-5 py-2">
                {today[box].map((name) => {
                  const has = contains(name);
                  const hit = has.filter((a) => avoid.includes(a));
                  return (
                    <li key={name} className="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1 py-3">
                      <span className={`font-medium ${hit.length ? "text-terra line-through decoration-2" : ""}`}>{name}</span>
                      <span className="flex items-center gap-1.5">
                        {has.map((a) => <span key={a} className={`rounded-full border px-2 text-xs ${hit.includes(a) ? "border-terra text-terra" : "border-line text-mute"}`}>{short(a)}</span>)}
                        {recipeId(name) && <Link href={`/recipes?dish=${recipeId(name)}`} className="text-sm font-semibold whitespace-nowrap text-sage underline underline-offset-4">Recipe<span className="sr-only"> for {name}</span></Link>}
                      </span>
                    </li>
                  );
                })}
              </ul>
            </section>
          );
        })}
      </div>
      {avoid.length > 0 && <p className="mt-3 text-sm text-mute">Crossed-out dishes are swapped for safe ones when you tell us your allergies.</p>}

      <section className="card mt-10 grid gap-6 p-6 sm:grid-cols-[1fr_auto] sm:items-center sm:p-8">
        <ul className="grid gap-4 sm:grid-cols-3">
          <li className="flex items-center gap-3"><Repeat size={22} className="shrink-0 text-sage" aria-hidden /><span className="font-semibold">Swap a dish</span></li>
          <li className="flex items-center gap-3"><CalendarX size={22} className="shrink-0 text-sage" aria-hidden /><span className="font-semibold">Skip a day</span></li>
          <li className="flex items-center gap-3"><Plus size={22} className="shrink-0 text-sage" aria-hidden /><span className="font-semibold">Add extras</span></li>
        </ul>
        <ScanButton plan={p.package}>Book this plan</ScanButton>
      </section>
      <p className="mt-4 text-center text-sm text-mute">A guide: your dietitian sets your own plan. One kitchen uses milk, wheat, nuts, soy and sesame.</p>
    </div>
  );
}
