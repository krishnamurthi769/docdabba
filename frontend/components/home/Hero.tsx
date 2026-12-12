"use client";

import { ArrowRight, ScanLine } from "lucide-react";
import Link from "next/link";
import { useRef } from "react";
import { ScanButton } from "../Scanner";
import { gsap, MOTION, useGSAP } from "./motion";

/** The scribble a doctor makes for a medicine nobody can read. Seeded, so server and browser draw the same. */
function Scrawl({ w, seed }: { w: number; seed: number }) {
  let d = "M2 12", x = 2;
  for (let i = 0; x < w - 6; i++) {
    const h = 4 + ((seed * (i + 3) * 7) % 9);
    x += 6;
    d += ` q 1.5 ${-h} 3 -1 q 1.5 ${(h * 0.7).toFixed(1)} 3 2`;
  }
  return <svg viewBox={`0 0 ${w} 20`} className="inline-block h-[1.1em] align-middle" style={{ width: `${w / 12}em` }} aria-hidden><path d={d} fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" /></svg>;
}

const QUESTIONS = ["curd ok? night also??", "idli yes. chutney NO?", "banana = cold??", "Ajji: rasam. Chikkamma: NO.", "how many days??"];

export function Hero() {
  const root = useRef<HTMLElement>(null);

  useGSAP(() => {
    const scene = root.current?.querySelector<HTMLElement>("[data-scene]");
    const pen = root.current?.querySelector<HTMLElement>("[data-pen]");
    if (!scene || !pen) return;
    const mm = gsap.matchMedia();
    mm.add(MOTION, () => {
      // Send the pen's tip (its bottom-left corner) to the start or end of a written line.
      const box = () => scene.getBoundingClientRect();
      const at = (el: Element, end: boolean) => {
        const r = el.getBoundingClientRect(), p = pen.getBoundingClientRect();
        const tipX = p.left - (gsap.getProperty(pen, "x") as number), tipY = p.bottom - (gsap.getProperty(pen, "y") as number);
        return { x: (end ? r.right : r.left) - tipX, y: r.bottom - r.height * 0.3 - tipY };
      };

      const tl = gsap.timeline({ defaults: { ease: "power3.out" } });
      tl.from("[data-h]", { yPercent: 105, duration: 0.9, stagger: 0.12, ease: "power4.out" })
        .from("[data-cta]", { y: 20, opacity: 0, duration: 0.6, stagger: 0.1 }, 0.5)
        .from("[data-paper]", { y: 90, rotate: -9, opacity: 0, duration: 1 }, 0.1)
        .from("[data-strip]", { x: 80, y: -50, rotate: 50, opacity: 0, duration: 0.9 }, 0.35)
        .from(pen, { x: 140, y: 90, opacity: 0, duration: 0.8 }, 0.45);

      // The doctor writes: each line is uncovered left to right while the pen tip travels along it.
      const lines = gsap.utils.toArray<HTMLElement>("[data-write]", scene);
      gsap.set(lines, { clipPath: "inset(-30% 100% -30% 0)" });
      lines.forEach((line, i) => {
        const secs = Math.max(0.2, line.offsetWidth / 520);
        tl.to(pen, { x: () => at(line, false).x, y: () => at(line, false).y, duration: 0.16, ease: "power1.inOut" }, i ? ">" : 1.15)
          .to(line, { clipPath: "inset(-30% 0% -30% 0)", duration: secs, ease: "none" })
          .to(pen, { x: () => at(line, true).x, y: () => at(line, true).y, duration: secs, ease: "none" }, "<");
      });

      // Red pen around the only words anyone can read, then an arrow to the family's note.
      tl.from("[data-circle]", { strokeDashoffset: 400, duration: 0.7, ease: "power2.inOut" }, ">+0.1")
        .to(pen, { x: 0, y: 0, duration: 0.6, ease: "power2.inOut" }, "<")
        .from("[data-arrow]", { strokeDashoffset: 200, duration: 0.45, ease: "power2.in" }, ">-0.2")
        .from("[data-sticky]", { scale: 1.3, rotate: 16, y: -40, opacity: 0, duration: 0.5, ease: "back.out(2.2)" }, ">-0.05")
        .from("[data-q]", { clipPath: "inset(-30% 100% -30% 0)", duration: 0.35, stagger: 0.22, ease: "none" }, ">")
        .from("[data-more]", { opacity: 0, duration: 0.2 }, ">")
        .from("[data-count]", { textContent: 0, snap: { textContent: 1 }, duration: 0.8, ease: "power1.out" }, "<")
        .from("[data-stamp]", { scale: 2.6, rotate: -40, opacity: 0, duration: 0.32, ease: "power4.in" }, ">+0.15")
        .to(scene, { x: 3, y: 2, duration: 0.05, yoyo: true, repeat: 5, ease: "none" }, ">");

      // A table you could touch: things at different heights shift differently under the pointer.
      const layers = gsap.utils.toArray<HTMLElement>("[data-depth]", scene).map((el) => ({
        d: Number(el.dataset.depth), x: gsap.quickTo(el, "xPercent", { duration: 0.8, ease: "power3" }), y: gsap.quickTo(el, "yPercent", { duration: 0.8, ease: "power3" }),
      }));
      const section = root.current;
      const move = (e: PointerEvent) => {
        const s = box(), mx = (e.clientX - s.left) / s.width - 0.5, my = (e.clientY - s.top) / s.height - 0.5;
        layers.forEach((l) => { l.x(mx * l.d); l.y(my * l.d); });
      };
      section?.addEventListener("pointermove", move);
      return () => section?.removeEventListener("pointermove", move);
    });
    return () => mm.revert();
  }, { scope: root });

  return (
    <section ref={root} className="grain relative overflow-hidden bg-terra pt-28 pb-16 text-cream sm:pt-36 sm:pb-24">
      <div className="wrap relative grid items-center gap-12 lg:grid-cols-[1fr_1.1fr]">
        <div className="min-w-0">
          <p className="text-sm font-bold tracking-[0.25em] text-cream/75 uppercase">After the discharge</p>
          <h1 className="mt-4 text-[2.6rem] leading-[0.98] font-extrabold tracking-[-0.035em] sm:text-7xl">
            <span className="block overflow-hidden pb-1"><span data-h className="block">The doctor wrote</span></span>
            <span className="block overflow-hidden pb-1"><span data-h className="block">2 words.</span></span>
            <span className="block overflow-hidden pb-1 text-gold"><span data-h className="block">The family has</span></span>
            <span className="block overflow-hidden pb-2 text-gold"><span data-h className="block">47 questions.</span></span>
          </h1>
          <p data-cta className="mt-6 max-w-md text-lg text-cream/85">Send us the prescription. A dietitian turns it into a week of home food, at 8 AM and 7 PM.</p>
          <div data-cta className="mt-8 flex flex-wrap items-center gap-x-6 gap-y-4">
            <ScanButton className="inline-flex min-h-14 items-center gap-3 rounded-full bg-cream py-2 pr-6 pl-2 font-bold text-ink shadow-[0_6px_0_#7a2f17] transition-transform hover:-translate-y-0.5 active:translate-y-1 active:shadow-[0_2px_0_#7a2f17]">
              <span className="grid size-10 place-items-center rounded-full bg-terra text-white"><ScanLine size={19} aria-hidden /></span>
              Send the prescription
            </ScanButton>
            <Link href="/items" className="inline-flex items-center gap-1.5 font-semibold underline decoration-cream/40 underline-offset-[6px] hover:decoration-cream">
              Just need ganji? <ArrowRight size={17} aria-hidden />
            </Link>
          </div>
        </div>

        {/* The table: a prescription, a tablet strip, a biro, the family's sticky note, our stamp. */}
        <div data-scene role="img" aria-label="A doctor's prescription with the advice 'light diet' circled in red pen, a sticky note full of the family's questions, and a DocDabba stamp: we cook the answer, twice a day."
          className="relative mx-auto aspect-[10/9] w-full max-w-[40rem] select-none [container-type:inline-size]">
          <div className="absolute inset-0 text-[2.15cqw] text-ink">
            <div data-strip data-depth="6" className="absolute top-[1%] left-[70%] w-[28%] rotate-[14deg]">
              <div className="grid grid-cols-4 gap-[0.5em] rounded-[0.9em] bg-gradient-to-br from-[#eef0f2] via-[#c9ced3] to-[#e7eaed] p-[0.8em] shadow-lg">
                {Array.from({ length: 8 }, (_, i) => (
                  <span key={i} className={`aspect-square rounded-full ${i < 3 ? "bg-[#9aa1a8] shadow-inner" : "bg-gradient-to-br from-white to-[#e9e4da] shadow"}`} />
                ))}
              </div>
            </div>

            <div data-paper data-depth="2" className="paper absolute top-[3%] left-[1%] w-[62%] -rotate-[2.5deg] px-[1.6em] pt-[1.4em] pb-[1.2em]">
              <div className="flex items-center gap-[0.6em] border-b-2 border-[#1e5c56]/70 pb-[0.6em]">
                <span className="text-[2.4em] leading-none font-black text-[#1e5c56]">+</span>
                <span>
                  <span className="block font-serif text-[1.45em] leading-tight font-bold text-[#1e5c56]">OPD Prescription</span>
                  <span className="block text-[0.62em] tracking-[0.18em] text-[#1e5c56]/80 uppercase">General medicine &middot; Consultation</span>
                </span>
              </div>
              <div className="hand biro mt-[0.7em] flex items-end gap-[0.5em] text-[1.05em]">
                <span className="font-sans text-[0.7em] text-ink/60">Age/Sex</span><span data-write>54 / M</span>
                <span className="ml-auto font-sans text-[0.7em] text-ink/60">Date</span><span data-write>9/12</span>
              </div>
              <div className="hand biro mt-[0.6em] space-y-[0.15em] text-[1.15em] leading-snug">
                <p className="flex items-baseline gap-[0.4em]"><span className="font-serif text-[2em] leading-none text-[#1e5c56] italic">Rx</span><span data-write>Dx &ndash; Ent. fever ? wk 2</span></p>
                <p className="pl-[1.2em]"><span data-write className="inline-block">1) T. <Scrawl w={70} seed={3} /> 1-0-1 &times; 14d</span></p>
                <p className="pl-[1.2em]"><span data-write className="inline-block">2) T. <Scrawl w={50} seed={5} /> SOS</span></p>
                <p className="pl-[1.2em]"><span data-write className="inline-block">3) ORS <Scrawl w={40} seed={7} /></span></p>
              </div>
              <p className="hand biro relative mt-[0.8em] flex items-baseline gap-[0.4em] text-[1.6em]">
                <span data-write>Adv:</span>
                <span className="relative inline-block">
                  <span data-write className="inline-block font-bold">Light diet.</span>
                  <svg viewBox="0 0 210 60" preserveAspectRatio="none" className="pointer-events-none absolute top-[-35%] left-[-18%] h-[170%] w-[136%] overflow-visible" aria-hidden>
                    <path data-circle d="M14 34 C 18 8, 170 0, 198 22 C 214 40, 150 56, 70 54 C 20 52, 4 40, 22 18 C 30 10, 60 6, 90 6" fill="none" stroke="#d3312a" strokeWidth="2.6" strokeLinecap="round" strokeDasharray="400" vectorEffect="non-scaling-stroke" />
                  </svg>
                </span>
              </p>
              <div className="mt-[0.9em] flex items-end justify-between">
                <span className="hand biro text-[0.95em]" data-write>Review after 7 days</span>
                <span className="hand biro text-[1.2em]" data-write>Dr <Scrawl w={44} seed={9} /> sd/-</span>
              </div>
              <p className="mt-[0.6em] border-t border-ink/15 pt-[0.4em] text-[0.55em] text-ink/45">Example prescription. Not a real patient.</p>
            </div>

            <svg viewBox="0 0 100 90" preserveAspectRatio="none" className="pointer-events-none absolute inset-0 h-full w-full" aria-hidden>
              <path data-arrow d="M36 38 C 45 42, 53 35, 59 28 M 56.2 28.4 L 59 28 L 58.6 30.9" fill="none" stroke="#d3312a" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round" strokeDasharray="200" vectorEffect="non-scaling-stroke" />
            </svg>

            <div data-sticky data-depth="4" className="note-yellow absolute top-[22%] left-[61%] w-[38%] rotate-[3deg] px-[1.2em] pt-[1.6em] pb-[1em]">
              <span className="tape -top-[0.8em] left-1/2 -translate-x-1/2 -rotate-3" />
              <p className="hand text-[1.55em] leading-none text-ink/85">light diet = ??</p>
              <svg viewBox="0 0 100 6" preserveAspectRatio="none" className="h-[0.5em] w-[80%] text-ink/60" aria-hidden><path d="M1 4 C 30 1, 60 5, 99 2" fill="none" stroke="currentColor" strokeWidth="1.5" vectorEffect="non-scaling-stroke" /></svg>
              <ul className="hand mt-[0.4em] space-y-[0.1em] text-[1.05em] leading-snug text-ink/80">
                {QUESTIONS.map((q) => <li key={q} data-q>- {q}</li>)}
              </ul>
              <p data-more className="hand mt-[0.3em] text-right text-[0.95em] text-ink/70">+ <span data-count>41</span> more questions</p>
            </div>

            <div data-stamp data-depth="8" className="absolute top-[62%] left-[64%] grid aspect-square w-[30%] -rotate-[8deg] place-items-center rounded-full bg-gold text-center text-ink shadow-[0.35em_0.4em_0_#1f1a17]">
              <div className="absolute inset-[6%] rounded-full border-2 border-dashed border-ink/60" />
              <p className="px-[0.8em] leading-tight"><span className="block text-[1.5em] font-extrabold tracking-tight">We cook the answer.</span><span className="mt-[0.3em] block text-[0.85em] font-semibold">Twice a day, 8 AM &amp; 7 PM</span></p>
            </div>

            <div data-pen className="pointer-events-none absolute top-[64%] left-[44%] w-[20%]">
              <svg viewBox="0 0 120 120" className="h-auto w-full drop-shadow-[3px_6px_4px_rgba(31,26,23,0.35)]" aria-hidden>
                <path d="M4 116 L16 104" stroke="#b9bcc0" strokeWidth="5" strokeLinecap="round" />
                <path d="M16 104 L104 16" stroke="#eef2f7" strokeWidth="11" strokeLinecap="round" />
                <path d="M16 104 L104 16" stroke="#1d3a8a" strokeWidth="1.8" opacity=".8" />
                <path d="M80 40 L113 7" stroke="#1d3a8a" strokeWidth="12" strokeLinecap="round" />
                <path d="M86 40 L104 30" stroke="#1d3a8a" strokeWidth="3" strokeLinecap="round" />
                <circle cx="4" cy="116" r="1.8" fill="#1d3a8a" />
              </svg>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
