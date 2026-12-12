"use client";

import Image from "next/image";
import { useRef } from "react";
import { gsap, MOTION, useGSAP } from "./motion";

// In a house with someone sick, the fridge door becomes the notice board. Each step sticks one more thing on it.
const STEPS = [
  { big: "Send the prescription.", small: "A photo is enough. Here or on WhatsApp." },
  { big: "A dietitian writes the week.", small: "From the doctor's advice. Allergies and medicines checked." },
  { big: "An amma cooks it.", small: "In her own kitchen. Mild. No frying." },
  { big: "One ride, many doors.", small: "8 AM and 7 PM. Before the tablet." },
  { big: "Then, the video.", small: "On WhatsApp, after it reaches you. See how it was cooked." },
];

const TILES = { backgroundImage: "linear-gradient(rgb(31 26 23 / .06) 1px, transparent 1px), linear-gradient(90deg, rgb(31 26 23 / .06) 1px, transparent 1px)", backgroundSize: "72px 72px" };

function Magnet({ color, className = "" }: { color: string; className?: string }) {
  return <span aria-hidden className={`absolute z-10 size-[1.6em] rounded-full shadow-[0_0.15em_0.25em_rgb(0_0_0/0.35)] ${className}`} style={{ background: `radial-gradient(circle at 35% 30%, #ffffff88, transparent 45%), ${color}` }} />;
}

/** The fridge door with everything on it. Each [data-item] is one step; the takeaway menu was there before us. */
function Fridge() {
  return (
    <div className="relative mx-auto aspect-[3/4] w-[min(88vw,44dvh)] [container-type:inline-size] lg:w-[min(36rem,62dvh)]" role="img"
      aria-label="A fridge door with a prescription, a dietitian's diet card, a photo of a pot in amma's kitchen, a timetable of dabbas and tablets, and a note that the cooking video came. A takeaway biryani menu is crossed out in red pen.">
      <div className="absolute inset-0 rounded-[2.2rem] bg-gradient-to-br from-[#fbfaf7] via-[#ecebe6] to-[#dcdad3] shadow-[inset_0_0_0_1px_rgb(0_0_0/.06),inset_-14px_0_24px_-12px_rgb(0_0_0/.18),0_30px_60px_-30px_rgb(31_26_23/.6)]" />
      <div className="absolute top-[18%] left-[3%] h-[36%] w-[2.6%] rounded-full bg-gradient-to-r from-[#c9c7c1] to-[#f4f3ef] shadow" aria-hidden />
      <div className="absolute inset-0 text-[2.5cqw] text-ink">
        {/* already on the fridge: the takeaway menu */}
        <div className="paper absolute top-[4%] left-[56%] w-[38%] rotate-[5deg] bg-[#fff4ef] p-[0.9em]">
          <Magnet color="#2f6db5" className="-top-[0.6em] left-[45%]" />
          <p className="text-[1.15em] leading-tight font-black text-[#c0392b] uppercase">Night Biryani Centre</p>
          <p className="text-[0.7em] font-semibold">Free delivery till 2 AM</p>
          <p className="mt-[0.4em] text-[0.75em] leading-snug">Chicken 65 &middot; Mutton biryani &middot; Family pack &middot; Extra masala</p>
          <svg viewBox="0 0 100 100" preserveAspectRatio="none" className="pointer-events-none absolute inset-0 h-full w-full" aria-hidden>
            <path data-cross d="M6 10 L 94 88 M 92 8 L 8 92" fill="none" stroke="#d3312a" strokeWidth="3" strokeLinecap="round" strokeDasharray="260" vectorEffect="non-scaling-stroke" />
          </svg>
        </div>

        {/* 1. the prescription */}
        <div data-item className="paper absolute top-[5%] left-[8%] w-[44%] -rotate-[4deg] p-[0.9em]">
          <Magnet color="#d3312a" className="-top-[0.7em] left-[42%]" />
          <p className="font-serif text-[0.95em] font-bold text-[#1e5c56]">+ OPD Prescription</p>
          <div className="hand biro mt-[0.3em] text-[0.95em] leading-tight">
            <p>Rx &nbsp;T. ~~~ 1-0-1</p>
            <p>&emsp; T. ~~ SOS</p>
            <p className="mt-[0.2em] text-[1.2em]">Adv: <span className="rounded-[50%] border-2 border-[#d3312a] px-[0.3em]">Light diet.</span></p>
          </div>
        </div>

        {/* 2. the dietitian's card */}
        <div data-item className="paper absolute top-[31%] left-[50%] w-[45%] rotate-[2deg] p-[0.9em]">
          <Magnet color="#3d6b59" className="-top-[0.7em] left-[44%]" />
          <p className="text-[0.62em] font-bold tracking-[0.15em] text-sage uppercase">Diet card &middot; Example</p>
          <p className="text-[1em] font-extrabold">Day 1&ndash;3 &middot; Semi-liquid</p>
          <p className="mt-[0.3em] text-[0.72em] leading-snug"><b>8 AM</b> thin moong khichdi<br /><b>7 PM</b> carrot soup, ganji</p>
          <p className="mt-[0.3em] text-[0.68em] text-terra">No fried. No spicy. No raw salad.</p>
          <p className="hand mt-[0.2em] text-right text-[0.9em] text-sage">checked &#10003;</p>
        </div>

        {/* 3. a photo from amma's kitchen */}
        <div data-item className="absolute top-[34%] left-[5%] w-[41%] -rotate-[3deg] bg-white p-[0.55em] pb-[0.3em] shadow-[0_14px_24px_-12px_rgb(31_26_23/.55)]">
          <span className="tape -top-[0.7em] left-[30%] rotate-[-4deg]" />
          <div className="relative aspect-square overflow-hidden"><Image src="/images/steam-pot.jpg" alt="" fill sizes="16rem" className="object-cover" /></div>
          <p className="hand mt-[0.2em] text-center text-[0.95em]">amma&rsquo;s kitchen, 6:40 AM</p>
        </div>

        {/* 4. the timetable */}
        <div data-item className="paper ruled absolute top-[63%] left-[48%] w-[46%] rotate-[3deg] px-[0.9em] pt-[0.9em] pb-[0.6em] text-[0.95em]">
          <Magnet color="#f2ae1c" className="-top-[0.7em] left-[44%]" />
          <ul className="hand biro leading-[2em]">
            <li>8 AM &mdash; dabba &#10003;</li>
            <li>8 AM &mdash; tablet &#10003;</li>
            <li>7 PM &mdash; dabba</li>
            <li>9 PM &mdash; tablet</li>
          </ul>
        </div>

        {/* 5. the video came */}
        <div data-item className="note-yellow absolute top-[71%] left-[9%] w-[35%] -rotate-[5deg] p-[0.8em] pt-[1em]">
          <span className="tape -top-[0.7em] left-[25%] rotate-[3deg]" />
          <p className="hand text-[1em] leading-snug">8:05 &mdash; video came &#10003;<br />saw how she cooked it<br /><span className="text-ink/70">dabba back tmrw</span></p>
        </div>
      </div>
    </div>
  );
}

export function Story() {
  const root = useRef<HTMLElement>(null);

  useGSAP(() => {
    const mm = gsap.matchMedia();
    mm.add(MOTION, () => {
      const items = gsap.utils.toArray<HTMLElement>("[data-item]", root.current);
      const lines = gsap.utils.toArray<HTMLElement>("[data-line]", root.current);
      gsap.set(lines.slice(1), { opacity: 0, yPercent: 50 });

      const tl = gsap.timeline({ scrollTrigger: { trigger: root.current, start: "top 75%", end: "bottom bottom", scrub: 0.5 } });
      items.forEach((item, i) => {
        // Slapped on by hand: comes in from above at an angle, lands, settles.
        tl.from(item, { y: -120, x: i % 2 ? 60 : -60, rotate: i % 2 ? 22 : -22, scale: 1.25, opacity: 0, duration: 0.55, ease: "back.out(1.8)" }, i);
        if (i > 0) {
          tl.to(lines[i - 1]!, { opacity: 0, yPercent: -50, duration: 0.35 }, i - 0.05)
            .to(lines[i]!, { opacity: 1, yPercent: 0, duration: 0.35 }, i + 0.15);
        }
        if (i === 1) tl.from("[data-cross]", { strokeDashoffset: 260, duration: 0.5, ease: "power2.in" }, i + 0.35);
      });
      tl.to({}, { duration: 0.6 });
    });
    return () => mm.revert();
  }, { scope: root });

  return (
    <>
      <section ref={root} aria-label="How it works" className="relative h-[520vh] bg-[#efe9dd] motion-reduce:hidden" style={TILES}>
        <div className="sticky top-0 flex h-dvh flex-col justify-center overflow-hidden pt-20">
          <div className="wrap grid items-center gap-6 lg:grid-cols-[1fr_1fr] lg:gap-16">
            <div className="relative min-h-[8.5rem] sm:min-h-[12rem]">
              {STEPS.map((s, i) => (
                <div key={s.big} data-line className="absolute inset-x-0 top-1/2 -translate-y-1/2">
                  <p className="hand text-2xl text-terra">{i + 1} of 5</p>
                  <h2 className="mt-1 text-[2.2rem] leading-[1.02] font-extrabold tracking-[-0.03em] sm:text-6xl">{s.big}</h2>
                  <p className="mt-3 max-w-md text-lg text-mute sm:text-xl">{s.small}</p>
                </div>
              ))}
            </div>
            <Fridge />
          </div>
        </div>
      </section>

      {/* Reduced motion: the full fridge and the steps, still. */}
      <section aria-label="How it works" className="hidden bg-[#efe9dd] py-16 motion-reduce:block" style={TILES}>
        <div className="wrap grid items-center gap-10 lg:grid-cols-2">
          <ol className="space-y-6">
            {STEPS.map((s, i) => (
              <li key={s.big}><p className="hand text-xl text-terra">{i + 1} of 5</p><h2 className="text-2xl font-extrabold">{s.big}</h2><p className="text-mute">{s.small}</p></li>
            ))}
          </ol>
          <Fridge />
        </div>
      </section>
    </>
  );
}
