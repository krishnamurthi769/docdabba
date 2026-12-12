import { ArrowRight } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { Footer } from "@/components/Footer";
import { Ammas } from "@/components/home/Ammas";
import { Contrast } from "@/components/home/Contrast";
import { Hero } from "@/components/home/Hero";
import { Reveal } from "@/components/home/Reveal";
import { Story } from "@/components/home/Story";
import { Navbar } from "@/components/Navbar";
import { ScanButton, ScannerProvider } from "@/components/Scanner";
import { TastingBoxForm } from "@/components/TastingBoxForm";
import { PACKAGE_PICTURE, packages, protocols } from "@/lib/catalogue";
import type { PlanCode } from "@/lib/types";

const rupees = (n: number) => `₹${n.toLocaleString("en-IN")}`;
const firstOf = (pkg: PlanCode) => protocols.find((p) => p.package === pkg)?.code;

// Round pictures, like the top row of a food app, but for illnesses.
const NEEDS: { label: string; src: string; href?: string; plan?: PlanCode }[] = [
  { label: "Fever", src: "/images/thermometer.jpg", href: `/menu?for=${firstOf("typhoid")}` },
  { label: "Just ganji", src: "/images/rice-porridge.jpg", href: "/items" },
  { label: "Stomach", src: "/images/food-papaya.jpg", href: `/menu?for=${firstOf("digestive")}` },
  { label: "Surgery", src: "/images/plan-soup.jpg", href: `/menu?for=${firstOf("post_surgery")}` },
  { label: "New mother", src: "/images/plan-turmeric.jpg", href: `/menu?for=${firstOf("maternity")}` },
  { label: "Long-term", src: "/images/food-ragi.jpg", href: `/menu?for=${firstOf("long_term")}` },
  { label: "Other", src: "/images/food-palak-dal.jpg", plan: "personal" },
];

const PLANS = packages.map((p) => ({ ...p, ...(PACKAGE_PICTURE[p.code] ?? { src: "/images/plan-soup.jpg", alt: "" }) }));

export default function Home() {
  return (
    <ScannerProvider>
      <Navbar />
      <main className="-mt-[4.75rem]">
        <Hero />
        <Needs />
        <Story />
        <Contrast />
        <Ammas />
        <Plans />
        <Hospitals />
      </main>
      <Footer />
    </ScannerProvider>
  );
}

const TILT = ["-rotate-3", "rotate-2", "-rotate-1", "rotate-3", "-rotate-2", "rotate-1", "-rotate-3"];

function Needs() {
  return (
    <Reveal className="wrap py-14 sm:py-20">
      <h2 data-reveal className="text-3xl font-extrabold tracking-[-0.03em] sm:text-5xl">Who&rsquo;s unwell <span className="serif-i text-terra">at home?</span></h2>
      <ul className="no-bar -mx-5 mt-10 flex gap-5 overflow-x-auto px-5 pt-2 pb-4 sm:gap-7 lg:justify-between">
        {NEEDS.map((n, i) => {
          const face = (
            <span className={`block bg-white p-1.5 pb-0 shadow-[0_10px_18px_-10px_rgb(31_26_23/.55)] transition-transform duration-300 group-hover:-translate-y-1 group-hover:rotate-0 ${TILT[i % TILT.length]}`}>
              <span className="relative block aspect-square w-24 overflow-hidden sm:w-32"><Image src={n.src} alt="" fill sizes="128px" className="object-cover" /></span>
              <span className="hand block py-1.5 text-center text-lg leading-none">{n.label}</span>
            </span>
          );
          return (
            <li key={n.label} data-reveal className="shrink-0">
              {n.href ? <Link href={n.href} className="group block">{face}</Link> : <ScanButton plan={n.plan} className="group block">{face}</ScanButton>}
            </li>
          );
        })}
      </ul>
    </Reveal>
  );
}

function Plans() {
  return (
    <section id="plans" className="py-16 sm:py-24">
      <Reveal className="wrap">
        <div data-reveal className="flex flex-wrap items-end justify-between gap-4">
          <h2 className="text-3xl font-extrabold tracking-[-0.03em] sm:text-5xl">7 days. <span className="serif-i text-terra">Two dabbas a day.</span></h2>
          <Link href="/menu" className="inline-flex min-h-11 items-center gap-1.5 font-semibold underline underline-offset-[6px]">See the full menu <ArrowRight size={16} aria-hidden /></Link>
        </div>
        <div className="no-bar -mx-5 mt-10 flex snap-x gap-6 overflow-x-auto px-5 pt-3 pb-6 md:mx-0 md:grid md:grid-cols-2 md:px-0 lg:grid-cols-3">
          {PLANS.map((p, i) => (
            <article key={p.code} data-reveal className={`paper group relative flex w-[80%] shrink-0 snap-start flex-col p-3 transition-transform duration-300 hover:-translate-y-1 hover:rotate-0 md:w-auto ${i % 2 ? "rotate-[0.8deg]" : "-rotate-[0.8deg]"}`}>
              <span className="tape -top-3 left-1/2 z-10 -translate-x-1/2 rotate-[-2deg]" aria-hidden />
              <div className="relative aspect-[16/10] overflow-hidden">
                <Image src={p.src} alt={p.alt} fill sizes="(min-width: 1024px) 25rem, (min-width: 768px) 50vw, 80vw" className="object-cover transition-transform duration-700 group-hover:scale-105" />
              </div>
              <span className="absolute top-[42%] right-5 -rotate-[8deg] rounded-md border-2 border-[#d3312a] bg-white/80 px-2 py-0.5 text-[0.7rem] font-extrabold tracking-wider text-[#d3312a] uppercase">Dietitian checks first</span>
              <div className="flex flex-1 items-end justify-between gap-3 px-2 pt-4 pb-2">
                <div>
                  <h3 className="text-lg font-bold">{p.name}</h3>
                  <p className="mt-1 font-mono text-sm text-mute">{p.price ? <><strong className="text-lg text-ink">{rupees(p.price)}</strong> / 7 days</> : "Price on request"}</p>
                </div>
                <ScanButton plan={p.code} className="grid size-12 shrink-0 place-items-center rounded-full bg-terra text-white shadow-[0_4px_0_#7a2f17] transition-transform active:translate-y-1 active:shadow-none">
                  <ArrowRight size={20} aria-hidden /><span className="sr-only">Scan and book {p.name}</span>
                </ScanButton>
              </div>
            </article>
          ))}
        </div>
        <p data-reveal className="mt-2 text-mute">Not sure? <Link href="/taste" className="font-semibold text-ink underline underline-offset-4">Try one taste box</Link> or <Link href="/items" className="font-semibold text-ink underline underline-offset-4">just order ganji</Link>.</p>
      </Reveal>
    </section>
  );
}

function Hospitals() {
  return (
    <section id="hospitals" className="grain relative overflow-hidden bg-forest py-16 text-cream sm:py-24">
      <Reveal className="wrap relative grid items-center gap-12 lg:grid-cols-2 lg:gap-16">
        <div data-reveal>
          <p className="text-sm font-bold tracking-[0.25em] text-gold uppercase">For hospitals &amp; clinics</p>
          <h2 className="mt-3 text-4xl leading-[1.02] font-extrabold tracking-[-0.03em] sm:text-6xl">Discharge them with <span className="serif-i text-gold">the right food.</span></h2>
          <p className="mt-5 max-w-md text-lg text-cream/80">One diet card at the discharge desk. We do the rest. No cost to you.</p>
        </div>
        <div data-reveal><TastingBoxForm /></div>
      </Reveal>
    </section>
  );
}
