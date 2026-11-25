import { BadgeCheck, Check, Clock, Droplets, Leaf, MessageCircle } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { Logo } from "@/components/Logo";
import { Navbar } from "@/components/Navbar";
import { Protocol } from "@/components/Protocol";
import { ScanButton, ScannerProvider } from "@/components/Scanner";
import { TastingBoxForm } from "@/components/TastingBoxForm";
import { FSSAI_NUMBER, WHATSAPP_NUMBER } from "@/lib/site";
import { PACKAGE_PICTURE, packages, protocols } from "@/lib/catalogue";
import type { PlanCode } from "@/lib/types";

const TRUST = [
  [BadgeCheck, "FSSAI Registered"],
  [Droplets, "100% Boiled/RO Water"],
  [Leaf, "Zero-Oil & Zero-Spice"],
  [Clock, "Fixed 8 AM & 7 PM Delivery"],
] as const;

const EXTRA: Partial<Record<PlanCode, string[]>> = {
  personal: ["Kidney, heart, liver and cancer care", "Pregnancy and children under 12", "Any condition not listed here"],
};
const rupees = (n: number) => `₹${n.toLocaleString("en-IN")}`;
const PLANS = packages.map((p) => ({
  ...p,
  ...(PACKAGE_PICTURE[p.code] ?? { src: "/images/plan-soup.jpg", alt: "" }),
  points: EXTRA[p.code] ?? protocols.filter((x) => x.package === p.code).map((x) => x.name),
}));

export default function Home() {
  return (
    <ScannerProvider>
      <Navbar />
      <main>
        <section className="wrap grid items-center gap-10 py-10 sm:py-14 lg:grid-cols-[7fr_5fr] lg:gap-16">
          <div>
            <h1 className="text-[2.15rem] leading-[1.06] font-extrabold sm:text-6xl lg:text-7xl">Not a Restaurant. A&nbsp;Recovery Diet.</h1>
            <p className="mt-6 max-w-xl text-lg leading-relaxed text-mute sm:text-xl">
              Doctor-aligned, zero-oil, home-cooked recovery meals for fever, stomach, surgery, maternity and long-term conditions. Delivered warm twice a day in sanitized dabbas.
            </p>
            <div className="mt-9 flex flex-col gap-3 sm:flex-row">
              <ScanButton>Upload Prescription &amp; Book</ScanButton>
              <a href="#hospitals" className="btn btn-line">For Hospitals &amp; Clinics</a>
            </div>
          </div>
          <div className="relative aspect-4/5 max-lg:order-first max-lg:aspect-square max-lg:max-h-[26rem] max-lg:w-full lg:max-h-[38rem]">
            <Image src="/images/hero-dabba.jpg" alt="A three-tier metal dabba with a carrying handle" fill preload sizes="(min-width: 1024px) 30rem, 100vw" className="object-cover object-top" />
          </div>
        </section>

        <section aria-label="Our standards" className="border-y border-line bg-sand">
          <ul className="wrap grid grid-cols-2 lg:grid-cols-4">
            {TRUST.map(([Icon, text]) => (
              <li key={text} className="flex items-center gap-3 py-5 pr-3 font-semibold max-sm:text-[0.9375rem]">
                <Icon size={22} className="shrink-0 text-sage" aria-hidden /> {text}
              </li>
            ))}
          </ul>
        </section>

        <Protocol />

        <section id="plans" className="border-t border-line bg-sand py-20 sm:py-28">
          <div className="wrap">
            <div className="max-w-2xl">
              <h2 className="text-3xl font-bold sm:text-5xl">A plan for every recovery.</h2>
              <p className="mt-5 text-lg text-mute">Seven days, two boxes a day, delivery included. A Registered Dietitian approves every plan before we cook.</p>
            </div>
            <div className="mt-12 grid border border-ink bg-cream sm:grid-cols-2 lg:grid-cols-3">
              {PLANS.map((p) => (
                <article key={p.code} className="flex flex-col border-ink not-first:border-t sm:max-lg:even:border-l lg:not-first:border-t-0 lg:nth-[n+4]:border-t lg:not-nth-[3n+1]:border-l sm:max-lg:nth-2:border-t-0">
                  <div className="relative aspect-16/10"><Image src={p.src} alt={p.alt} fill sizes="(min-width: 1024px) 25rem, (min-width: 640px) 50vw, 100vw" className="object-cover" /></div>
                  <div className="flex flex-1 flex-col p-6 sm:p-8">
                    <h3 className="text-xl font-bold">{p.name}</h3>
                    {p.price ? (
                      <>
                        <p className="mt-4"><span className="text-4xl font-extrabold tracking-tight">{rupees(p.price)}</span> <span className="text-mute">for 7 days</span></p>
                        <p className="mt-1 text-mute">{rupees(Math.round(p.price / 7))} a day, two boxes</p>
                      </>
                    ) : (
                      <>
                        <p className="mt-4 text-2xl leading-10 font-extrabold tracking-tight">Price on request</p>
                        <p className="mt-1 text-mute">Told to you before you pay</p>
                      </>
                    )}
                    <ul className="mt-6 mb-8 space-y-2">
                      {p.points.map((t) => <li key={t} className="flex gap-2.5"><Check size={20} className="mt-0.5 shrink-0 text-sage" aria-hidden /> {t}</li>)}
                    </ul>
                    <ScanButton plan={p.code} className={`btn mt-auto ${p.code === "typhoid" ? "btn-primary" : "btn-line"}`}>Scan &amp; book<span className="sr-only"> {p.name}</span></ScanButton>
                  </div>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section id="hospitals" className="bg-void py-20 text-cream sm:py-28">
          <div className="wrap grid gap-12 lg:grid-cols-2 lg:gap-16">
            <div>
              <h2 className="text-3xl font-bold sm:text-5xl">Help Your Patients Recover Faster After Discharge.</h2>
              <p className="mt-6 max-w-xl text-lg leading-relaxed text-white/75">
                Your team hands over a Recovery Diet Card at the discharge desk. We cook, pack and deliver the food your advice calls for.
              </p>
              <dl className="mt-8 grid grid-cols-2 border-y border-white/25">
                <div className="py-5"><dt className="text-white/75">Cost to your hospital</dt><dd className="mt-1 text-3xl font-bold">Zero</dd></div>
                <div className="border-l border-white/25 py-5 pl-6"><dt className="text-white/75">Commission</dt><dd className="mt-1 text-3xl font-bold">Zero</dd></div>
              </dl>
              <div className="relative mt-8 aspect-3/2"><Image src="/images/clinic.jpg" alt="A clinician in teal scrubs at a desk, holding an apple" fill sizes="(min-width: 1024px) 36rem, 100vw" className="object-cover" /></div>
            </div>
            <div className="lg:pt-2">
              <TastingBoxForm />
              <div className="relative mt-8 hidden aspect-3/2 lg:block"><Image src="/images/tiers.jpg" alt="A dabba taken apart into its three tiers and lid" fill sizes="36rem" className="object-cover" /></div>
            </div>
          </div>
        </section>
      </main>

      <footer className="border-t border-white/20 bg-void py-14 text-cream">
        <div className="wrap">
          <div className="flex flex-col justify-between gap-10 md:flex-row">
            <Logo reversed className="h-10 w-auto self-start" />
            <dl className="grid gap-6 sm:grid-cols-2 sm:gap-12">
              <div><dt className="text-white/65">FSSAI registration no.</dt><dd className="mt-1 font-semibold">{FSSAI_NUMBER || "To be added before launch"}</dd></div>
              <div>
                <dt className="text-white/65">WhatsApp</dt>
                <dd className="mt-1 font-semibold">
                  {WHATSAPP_NUMBER ? (
                    <a href={`https://wa.me/${WHATSAPP_NUMBER}`} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-2 underline underline-offset-4"><MessageCircle size={18} aria-hidden /> +{WHATSAPP_NUMBER}</a>
                  ) : "To be added before launch"}
                </dd>
              </div>
            </dl>
          </div>
          <p className="mt-10 max-w-3xl border-t border-white/20 pt-8 leading-relaxed text-white/75">
            DocDabba provides hygienic nutritional meal support aligned with your doctor&apos;s discharge instructions. We do not diagnose or prescribe medical treatment.
          </p>
          <p className="mt-6 text-sm text-white/65">Photographs are illustrative. <Link href="/credits" className="underline underline-offset-4">Photo credits</Link></p>
        </div>
      </footer>
    </ScannerProvider>
  );
}
