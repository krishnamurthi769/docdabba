"use client";

import { ChevronDown, Moon, PhoneCall, Sun } from "lucide-react";
import Image from "next/image";
import { useRef, useState } from "react";
import { GROUPS, personal, picture, protocols, type ProtocolInfo } from "@/lib/catalogue";
import { ScanButton } from "./Scanner";

const dayText = (days: number[]) => (days.length > 1 ? `Days ${days[0]}–${days.at(-1)}` : `Day ${days[0]}`);

export function Protocol() {
  const [code, setCode] = useState("typhoid");
  const chosen = protocols.find((p) => p.code === code) ?? protocols[0]!;

  return (
    <section id="protocol" className="border-t border-line py-20 sm:py-28">
      <div className="wrap">
        <div className="max-w-2xl">
          <h2 className="text-3xl font-bold sm:text-5xl">Different illness, different dabba.</h2>
          <p className="mt-5 text-lg text-mute">Choose what your doctor has diagnosed. Each condition has its own menu, its own foods to avoid and its own warning signs. A Registered Dietitian approves every plan.</p>
        </div>

        <label className="mt-10 block lg:hidden">
          <span className="label">Condition</span>
          <select className="field" value={code} onChange={(e) => setCode(e.target.value)}>
            {GROUPS.map((g) => (
              <optgroup key={g.code} label={g.title}>
                {protocols.filter((p) => p.package === g.code).map((p) => <option key={p.code} value={p.code}>{p.name}</option>)}
              </optgroup>
            ))}
          </select>
        </label>

        <div className="mt-6 grid items-start gap-8 lg:mt-12 lg:grid-cols-[16rem_1fr]">
          <nav aria-label="Conditions" className="space-y-6 max-lg:hidden">
            {GROUPS.map((g) => (
              <div key={g.code}>
                <h3 className="text-sm font-semibold tracking-normal text-mute">{g.title}</h3>
                <ul className="mt-1.5 border-l border-line">
                  {protocols.filter((p) => p.package === g.code).map((p) => (
                    <li key={p.code}>
                      <button type="button" aria-pressed={p.code === code} onClick={() => setCode(p.code)}
                        className={`-ml-px w-full border-l-2 py-1.5 pl-4 text-left ${p.code === code ? "border-terra font-bold text-ink" : "border-transparent hover:border-ink"}`}>
                        {p.name}
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </nav>
          <Panel key={chosen.code} protocol={chosen} />
        </div>

        <div className="mt-16 border-t border-ink pt-10">
          <div className="grid gap-8 lg:grid-cols-[20rem_1fr] lg:gap-14">
            <div>
              <h3 className="text-2xl font-bold">Some plans we only write personally</h3>
              <p className="mt-3 text-mute">A fixed menu is not safe for these. Upload your document and a dietitian writes the plan with you and your doctor&rsquo;s advice.</p>
              <ScanButton plan="personal" className="btn btn-line mt-5">Ask for a personal plan</ScanButton>
            </div>
            <dl className="grid gap-x-10 sm:grid-cols-2">
              {personal.map((p) => (
                <div key={p.code} className="border-b border-line py-3.5">
                  <dt className="font-bold">{p.name}</dt>
                  <dd className="text-mute">{p.why}</dd>
                </div>
              ))}
            </dl>
          </div>
        </div>
      </div>
    </section>
  );
}

function Panel({ protocol: p }: { protocol: ProtocolInfo }) {
  const [active, setActive] = useState(0);
  const [open, setOpen] = useState(false);
  const tabs = useRef<(HTMLButtonElement | null)[]>([]);
  const isSteady = p.stages.length === 1;
  const views = isSteady
    ? p.stages[0]!.menus.map((menu, i) => ({ title: `Menu ${i + 1}`, sub: "", days: [] as number[], menus: [menu], purpose: p.stages[0]!.purpose, label: p.stages[0]!.label }))
    : p.stages.map((s, i) => ({ title: `Stage ${i + 1}`, sub: dayText(s.days), days: s.days, menus: s.menus, purpose: s.purpose, label: s.label }));
  const v = views[active] ?? views[0]!;
  const img = picture(p.code, active);

  function onKey(e: React.KeyboardEvent) {
    const move: Record<string, number> = { ArrowRight: active + 1, ArrowLeft: active - 1, Home: 0, End: views.length - 1 };
    const to = move[e.key];
    if (to === undefined) return;
    e.preventDefault();
    const next = (to + views.length) % views.length;
    setActive(next);
    tabs.current[next]?.focus();
  }

  return (
    <article className="min-w-0">
      <h3 className="text-3xl font-bold">{p.name}</h3>
      <p className="mt-2 max-w-2xl text-lg text-mute">{p.summary}</p>

      <div role="tablist" aria-label={`${p.name} menus`} onKeyDown={onKey} className="mt-6 grid border border-ink" style={{ gridTemplateColumns: `repeat(${views.length}, minmax(0, 1fr))` }}>
        {views.map((t, i) => (
          <button
            key={t.title} ref={(el) => { tabs.current[i] = el; }} id={`tab-${i}`} role="tab" type="button"
            aria-selected={i === active} aria-controls="stage-panel" tabIndex={i === active ? 0 : -1} onClick={() => setActive(i)}
            className={`border-ink px-2 py-3.5 text-left not-first:border-l sm:px-5 ${i === active ? "bg-ink text-cream" : "hover:bg-sand"}`}
          >
            <span className="block font-bold sm:text-lg">{t.title}</span>
            {t.sub && <span className="block text-sm sm:text-base">{t.sub}<span className="hidden xl:inline">: {t.label}</span></span>}
          </button>
        ))}
      </div>

      <div id="stage-panel" role="tabpanel" aria-labelledby={`tab-${active}`} className="grid border border-t-0 border-ink md:grid-cols-[5fr_7fr]">
        <div className="relative aspect-4/3 md:aspect-auto md:min-h-[26rem]">
          <Image key={img.src} src={img.src} alt={img.alt} fill sizes="(min-width: 1024px) 24rem, 100vw" className="object-cover" />
        </div>
        <div className="flex flex-col border-ink p-6 max-md:border-t sm:p-8 md:border-l">
          <h4 className="text-xl font-bold">{v.label}</h4>
          {v.days.length > 0 ? (
            <ol aria-label={`This stage covers ${dayText(v.days).toLowerCase()}`} className="mt-4 grid grid-cols-7 gap-1.5">
              {[1, 2, 3, 4, 5, 6, 7].map((d) => (
                <li key={d} className={`border py-1.5 text-center text-sm font-semibold ${v.days.includes(d) ? "border-sage bg-sage text-white" : "border-line text-mute"}`}>{d}</li>
              ))}
            </ol>
          ) : <p className="mt-1 text-mute">The {views.length} menus repeat through the week, for as long as you need.</p>}
          <dl className="mt-6 space-y-6">
            <Box icon={<Sun size={20} className="text-terra" aria-hidden />} title="Morning Box, 8:00 AM" options={v.menus.map((m) => m.morning)} />
            <Box icon={<Moon size={20} className="text-terra" aria-hidden />} title="Evening Box, 7:00 PM" options={v.menus.map((m) => m.evening)} />
            <div className="border-t border-line pt-5">
              <dt className="font-bold text-sage">Clinical Purpose</dt>
              <dd className="mt-1 leading-relaxed">{v.purpose}</dd>
            </div>
          </dl>
        </div>
      </div>

      <div className="mt-5 border border-terra bg-white">
        <h4>
          <button type="button" aria-expanded={open} aria-controls="red-list" onClick={() => setOpen(!open)} className="flex w-full items-center justify-between gap-4 p-5 text-left text-lg font-bold text-terra">
            Strict Red List: never packed for {p.name.charAt(0).toLowerCase() + p.name.slice(1)}
            <ChevronDown size={22} aria-hidden className={`shrink-0 transition-transform ${open ? "rotate-180" : ""}`} />
          </button>
        </h4>
        <dl id="red-list" hidden={!open} className="border-t border-line px-5 pb-2">
          {p.avoid.map((a) => (
            <div key={a.title} className="border-b border-line py-3.5 last:border-b-0">
              <dt className="font-bold">{a.title}</dt>
              <dd className="text-mute">{a.why}</dd>
            </div>
          ))}
        </dl>
      </div>

      <div className="mt-5 border border-line bg-sand p-5">
        <p className="flex items-center gap-2.5 font-bold"><PhoneCall size={19} className="shrink-0 text-terra" aria-hidden /> Call your doctor or 108 at once for:</p>
        <ul className="mt-2 list-disc space-y-1 pl-10">{p.danger.map((d) => <li key={d}>{d}</li>)}</ul>
      </div>
    </article>
  );
}

function Box({ icon, title, options }: { icon: React.ReactNode; title: string; options: string[][] }) {
  const unique = [...new Map(options.map((o) => [o.join(), o])).values()];
  return (
    <div>
      <dt className="flex items-center gap-2.5 font-bold">{icon} {title}</dt>
      {unique.map((dishes, i) => (
        <dd key={i} className="mt-1.5 leading-relaxed">
          {i > 0 && <span className="font-semibold text-mute">or </span>}{dishes.join(". ")}.
        </dd>
      ))}
    </div>
  );
}
