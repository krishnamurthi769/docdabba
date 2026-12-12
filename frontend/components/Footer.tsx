import { MessageCircle } from "lucide-react";
import Link from "next/link";
import { FSSAI_NUMBER, WHATSAPP_NUMBER } from "@/lib/site";
import { Logo } from "./Logo";

export function Footer() {
  return (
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
        <nav aria-label="Footer" className="mt-6 flex flex-wrap gap-x-6 gap-y-1">
          {[["/menu", "Menu"], ["/recipes", "Recipes"], ["/taste", "Taste box"], ["/items", "Quick order"], ["/track", "Track order"], ["/privacy", "Privacy"]].map(([href, label]) => <Link key={href} href={href!} className="inline-flex min-h-11 items-center underline underline-offset-4">{label}</Link>)}
        </nav>
        <p className="mt-4 text-sm text-white/65">Photographs are illustrative. <Link href="/credits" className="underline underline-offset-4">Photo credits</Link></p>
      </div>
    </footer>
  );
}
