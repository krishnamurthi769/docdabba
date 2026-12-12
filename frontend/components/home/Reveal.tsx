"use client";

import { useRef } from "react";
import { gsap, MOTION, ScrollTrigger, useGSAP } from "./motion";

/** Children marked data-reveal rise in, one after another, as they scroll into view. */
export function Reveal({ children, className }: { children: React.ReactNode; className?: string }) {
  const root = useRef<HTMLDivElement>(null);
  useGSAP(() => {
    const mm = gsap.matchMedia();
    mm.add(MOTION, () => {
      const items = gsap.utils.toArray<HTMLElement>("[data-reveal]", root.current);
      gsap.set(items, { y: 40, opacity: 0 });
      ScrollTrigger.batch(items, {
        start: "top 88%",
        once: true,
        onEnter: (batch) => gsap.to(batch, { y: 0, opacity: 1, duration: 0.8, ease: "power3.out", stagger: 0.08 }),
      });
    });
    return () => mm.revert();
  }, { scope: root });
  return <div ref={root} className={className}>{children}</div>;
}
