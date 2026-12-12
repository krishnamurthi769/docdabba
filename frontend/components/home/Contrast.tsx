"use client";

import { useRef } from "react";
import { gsap, MOTION, useGSAP } from "./motion";

const US = ["We", "bring", "ganji", "at", "8 AM."];

/** The whole idea in two lines: the strike-through draws as you scroll, then our line rises in. */
export function Contrast() {
  const root = useRef<HTMLElement>(null);

  useGSAP(() => {
    const mm = gsap.matchMedia();
    mm.add(MOTION, () => {
      gsap.set("[data-us]", { yPercent: 110 });
      gsap.timeline({ scrollTrigger: { trigger: root.current, start: "top top", end: "bottom bottom", scrub: 0.5 } })
        .from("[data-strike]", { strokeDashoffset: 900, ease: "none", duration: 1 })
        .to("[data-them]", { opacity: 0.25, duration: 0.6 }, ">-0.2")
        .to("[data-stage]", { backgroundColor: "#0e4b45", color: "#faf6ee", duration: 0.8 }, "<")
        .to("[data-us]", { yPercent: 0, stagger: 0.12, duration: 0.6, ease: "power3.out" }, ">-0.2")
        .to({}, { duration: 0.6 });
    });
    return () => mm.revert();
  }, { scope: root });

  return (
    <section ref={root} aria-label="Apps bring biryani at midnight. We bring ganji at 8 AM." className="relative h-[260vh] motion-reduce:h-auto">
      <div data-stage className="sticky top-0 flex h-dvh items-center bg-cream text-ink motion-reduce:static motion-reduce:h-auto motion-reduce:bg-forest motion-reduce:py-24 motion-reduce:text-cream">
        <div className="wrap" aria-hidden>
          <p data-them className="relative inline-block text-4xl leading-tight font-extrabold tracking-tight sm:text-7xl motion-reduce:opacity-40">
            Apps bring biryani at midnight.
            <svg viewBox="0 0 400 40" preserveAspectRatio="none" className="pointer-events-none absolute top-[30%] -left-[2%] h-[55%] w-[104%] overflow-visible" aria-hidden>
              <path data-strike d="M4 22 C 60 14, 120 26, 190 18 S 330 12, 396 20 M 10 30 C 90 22, 200 32, 280 24 S 370 20, 392 26" fill="none" stroke="#d3312a" strokeWidth="5" strokeLinecap="round" strokeDasharray="900" vectorEffect="non-scaling-stroke" />
            </svg>
          </p>
          <p className="mt-6 text-4xl leading-tight font-extrabold tracking-tight sm:mt-10 sm:text-7xl">
            {US.map((w, i) => (
              <span key={w} className="inline-block overflow-hidden pr-[0.25em] pb-2 align-bottom">
                <span data-us className={`inline-block ${i >= 2 ? "hand text-gold" : ""}`}>{w}</span>
              </span>
            ))}
          </p>
        </div>
      </div>
    </section>
  );
}
