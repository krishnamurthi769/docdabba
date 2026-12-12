"use client";

import { useRef } from "react";
import { WHATSAPP_NUMBER } from "@/lib/site";
import { gsap, MOTION, useGSAP } from "./motion";

const POINTS = [
  ["She knows this food.", "Ganji, kanji, rasam. What her own mother made."],
  ["The dietitian sets the plan.", "She cooks what the plan says. Nothing more."],
  ["You see her cook.", "A short video on WhatsApp, after it reaches you."],
] as const;
const RECIPE = ["Ganji (for fever days)", "1 cup rice, 8 cups water", "cook till very, very soft", "rock salt, pinch of jeera", "serve warm. no hurry."];
const DISHES = ["Amma's ganji", "Amma's rasam", "Amma's kanji", "Amma's ragi malt", "Amma's moong soup", "Amma's khichdi"];

/** The cooks are Indian women at home, not chefs. Shown as her notebook and a biro doodle: never a stock photo of a stranger. */
export function Ammas() {
  const root = useRef<HTMLElement>(null);
  useGSAP(() => {
    const mm = gsap.matchMedia();
    mm.add(MOTION, () => {
      const at = { trigger: root.current, start: "top 65%", once: true };
      gsap.from("[data-aw]", { yPercent: 110, duration: 0.9, ease: "power4.out", stagger: 0.1, scrollTrigger: at });
      gsap.from("[data-uline]", { strokeDashoffset: 300, duration: 0.6, delay: 0.6, ease: "power2.inOut", scrollTrigger: at });
      gsap.from("[data-point]", { y: 24, opacity: 0, duration: 0.7, stagger: 0.12, delay: 0.4, ease: "power3.out", scrollTrigger: at });
      gsap.from("[data-book]", { y: 80, rotate: 6, opacity: 0, duration: 1, ease: "power3.out", scrollTrigger: at });

      // The doodle draws itself as you scroll past, line by line, like someone sketching in the margin.
      const strokes = gsap.utils.toArray<SVGPathElement>("[data-amma] [data-s]", root.current);
      gsap.set(strokes, { strokeDasharray: 1, strokeDashoffset: 1 });
      gsap.to(strokes, { strokeDashoffset: 0, stagger: 0.04, ease: "none", scrollTrigger: { trigger: "[data-book]", start: "top 75%", end: "center 45%", scrub: 0.6 } });
      gsap.from("[data-r]", { clipPath: "inset(-30% 100% -30% 0)", duration: 0.5, stagger: 0.3, ease: "none", scrollTrigger: { trigger: "[data-book]", start: "top 55%", once: true } });

      gsap.to("[data-steam]", { y: -16, opacity: 0, duration: 2.4, ease: "sine.out", repeat: -1, stagger: { each: 0.8, repeat: -1 } });
      gsap.to("[data-track]", { xPercent: -50, duration: 40, ease: "none", repeat: -1 });
    });
    return () => mm.revert();
  }, { scope: root });

  return (
    <section ref={root} aria-labelledby="ammas" className="grain relative overflow-hidden bg-sand pt-20 sm:pt-28">
      <div className="wrap relative grid items-center gap-14 lg:grid-cols-[5fr_6fr]">
        <div>
          <h2 id="ammas" className="text-5xl leading-[1] font-extrabold tracking-[-0.035em] sm:text-7xl">
            <span className="block overflow-hidden pb-1"><span data-aw className="block">Not chefs.</span></span>
            <span className="relative inline-block overflow-hidden pt-1 pb-3"><span data-aw className="hand block text-[1.15em] font-bold text-terra">Ammas.</span></span>
            <svg viewBox="0 0 300 16" className="-mt-3 block h-[0.25em] w-[3.4em] text-terra" aria-hidden>
              <path data-uline d="M3 10 C 70 3, 160 14, 297 5" fill="none" stroke="currentColor" strokeWidth="4" strokeLinecap="round" strokeDasharray="300" />
            </svg>
          </h2>
          <p data-point className="mt-6 max-w-md text-lg text-mute sm:text-xl">Women who already cook this food at home. Now from their kitchen, for your family.</p>

          <ol className="mt-10 space-y-5 border-l-2 border-ink/15 pl-6">
            {POINTS.map(([big, small], i) => (
              <li key={big} data-point>
                <span className="hand text-xl text-terra">{i + 1}.</span>{" "}
                <span className="text-lg font-bold">{big}</span>
                <span className="block text-mute">{small}</span>
              </li>
            ))}
          </ol>

          <p data-point className="mt-10 text-lg">Our first amma? <span className="hand text-2xl text-terra">The founder&rsquo;s own mother.</span></p>
          {WHATSAPP_NUMBER && (
            <p data-point className="mt-3">
              <a href={`https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent("I cook at home and would like to cook for DocDabba.")}`} target="_blank" rel="noopener noreferrer"
                className="font-semibold underline underline-offset-4">You cook like this? Talk to us</a>
            </p>
          )}
        </div>

        {/* Her notebook: ruled page, red margin, spiral holes, a recipe, a doodle, the dietitian's red tick. */}
        <div data-book className="relative mx-auto w-full max-w-[34rem] -rotate-[2deg] [container-type:inline-size]">
          <span className="tape -top-3 left-[38%] z-10 rotate-[3deg] text-[1.1rem]" />
          <div className="paper ruled relative overflow-hidden rounded-[0.4rem] pt-[9cqw] pr-[5cqw] pb-[7cqw] pl-[16cqw] text-[4.4cqw]" style={{ backgroundColor: "#fffdf3" }}>
            <span aria-hidden className="absolute inset-y-0 left-[12cqw] w-px bg-[#d3312a]/60" />
            <span aria-hidden className="absolute inset-y-0 left-[3cqw] flex flex-col justify-around py-[4cqw]">
              {Array.from({ length: 9 }, (_, i) => <span key={i} className="size-[3cqw] rounded-full bg-sand shadow-[inset_0_1px_2px_rgb(0_0_0/.35)]" />)}
            </span>

            <AmmaDoodle />

            <ul className="hand biro relative max-w-[62%] leading-[2em]">
              {RECIPE.map((r, i) => <li key={r} data-r className={i === 0 ? "font-bold text-terra" : ""}>{r}</li>)}
            </ul>
            <p data-r className="hand relative mt-[0.4em] w-fit -rotate-[3deg] text-[0.95em] text-[#d3312a]">dietitian: ok for Day 1&ndash;3 &#10003;</p>
            <p className="mt-[1.2em] text-[0.5em] text-ink/40">Example page.</p>
          </div>
        </div>
      </div>

      <div aria-hidden className="mt-16 overflow-hidden bg-forest py-4 text-cream sm:mt-24">
        <div data-track className="flex w-max gap-10 whitespace-nowrap">
          {[...DISHES, ...DISHES].map((d, i) => (
            <span key={i} className="flex items-center gap-10 text-2xl font-bold sm:text-3xl">
              <span className={i % 2 ? "hand text-gold" : ""}>{d}</span><span className="text-gold">&#10022;</span>
            </span>
          ))}
        </div>
      </div>
    </section>
  );
}

/** A biro sketch in the corner of the page: amma at the stove, stirring. Every stroke draws itself. */
function AmmaDoodle() {
  const s = { fill: "none", stroke: "#1d3a8a", strokeWidth: 2.2, strokeLinecap: "round" as const, strokeLinejoin: "round" as const, pathLength: 1 };
  return (
    <svg data-amma viewBox="60 120 320 320" className="absolute top-[4cqw] right-[3cqw] w-[40%]" role="img" aria-label="A biro doodle of an amma in a saree stirring a pot">
      {/* head, hair, bun, jasmine, bindi, face */}
      <path data-s {...s} d="M200 154 a44 44 0 1 0 0.1 0" />
      <path data-s {...s} d="M156 196 C150 140 250 140 244 196" />
      <path data-s {...s} d="M242 152 a18 18 0 1 0 0.1 0" />
      <path data-s {...s} d="M254 150 a4 4 0 1 0 0.1 0 M260 162 a4 4 0 1 0 0.1 0 M260 175 a4 4 0 1 0 0.1 0" />
      <path data-s {...s} d="M200 178 a4 4 0 1 0 0.1 0" />
      <path data-s {...s} d="M180 198 q7 6 14 0 M206 198 q7 6 14 0 M186 216 q14 12 28 0" />
      {/* neck, blouse, saree, pallu */}
      <path data-s {...s} d="M190 240 L190 266 M210 240 L210 266" />
      <path data-s {...s} d="M164 274 C182 262 218 262 236 274" />
      <path data-s {...s} d="M164 274 C140 310 118 360 112 430 M236 274 C262 310 284 360 288 430" />
      <path data-s {...s} d="M150 296 C 190 326, 228 380, 248 430" />
      <path data-s {...s} d="M140 318 C 182 346, 212 392, 228 430" />
      {/* arm and ladle */}
      <path data-s {...s} d="M236 288 C262 298 282 310 298 318" />
      <path data-s {...s} d="M300 318 L292 356" />
      {/* pot and stove */}
      <path data-s {...s} d="M248 352 L260 420 L340 420 L352 352" />
      <path data-s {...s} d="M248 352 C 260 340, 340 340, 352 352 C 340 364, 260 364, 248 352" />
      <path data-s {...s} d="M232 428 L 368 428" />
      {/* steam */}
      {[278, 304, 330].map((x) => <path key={x} data-steam fill="none" stroke="#1d3a8a" strokeOpacity=".5" strokeWidth="2" strokeLinecap="round" d={`M${x} 336 c-10 -14 10 -22 0 -36 c-8 -12 6 -20 2 -30`} vectorEffect="non-scaling-stroke" />)}
    </svg>
  );
}
