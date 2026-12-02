import type { Metadata } from "next";
import Link from "next/link";
import { Footer } from "@/components/Footer";
import { Navbar } from "@/components/Navbar";
import { ScannerProvider } from "@/components/Scanner";
import { BUSINESS_NAME, PRIVACY_EMAIL, RETENTION_DAYS, WHATSAPP_NUMBER } from "@/lib/site";

export const metadata: Metadata = { title: "Privacy", description: "What DocDabba keeps, why, for how long, and how to delete it." };

export default function PrivacyPage() {
  return (
    <ScannerProvider>
      <Navbar />
      <main className="wrap py-12 sm:py-16">
        <div className="max-w-3xl space-y-10 text-lg leading-relaxed">
          <header>
            <h1 className="text-3xl font-bold sm:text-5xl">Your privacy, in plain words.</h1>
            <p className="mt-5 text-mute">{BUSINESS_NAME || "DocDabba"} runs this service. We handle health information, so we keep little, use it only to feed you safely, and delete it.</p>
          </header>
          <section><h2 className="text-2xl font-bold">What we take, and why</h2><ul className="mt-3 list-disc space-y-2 pl-6"><li><strong>Your pages</strong> (prescription, discharge summary or report): read once to match a plan. They are never saved. We keep only what was read from them: the illness, medicines, test results and advice.</li><li><strong>Name, mobile number and address:</strong> to deliver and to reach you.</li><li><strong>Allergies and dish choices:</strong> to keep you safe.</li><li><strong>Payment amount and transaction number:</strong> to match your payment. We never see your UPI PIN, card or bank password.</li></ul></section>
          <section><h2 className="text-2xl font-bold">Who sees it</h2><ul className="mt-3 list-disc space-y-2 pl-6"><li><strong>OpenAI</strong> reads the pages for us, outside India. Your name, phone and address from the form are not sent, but the page itself may show your name. We ask OpenAI not to store it. OpenAI says it may keep requests for up to 30 days to check for misuse.</li><li><strong>The dietitian</strong> sees what was read, to approve your plan.</li><li><strong>The kitchen</strong> sees your name, allergies, dishes and medicine-timing stickers.</li><li><strong>The delivery person</strong> sees your name, phone and address only.</li><li>If you press a WhatsApp button, WhatsApp carries that message. It has no medical details.</li><li>We do not sell data, and this site has no advertising or tracking cookies.</li></ul></section>
          <section><h2 className="text-2xl font-bold">How long we keep it</h2><ul className="mt-3 list-disc space-y-2 pl-6"><li>Pages you upload: not kept.</li><li>A scan you do not confirm: deleted after 24 hours.</li><li>A finished order: deleted {RETENTION_DAYS} days after it ends.</li><li>After that, one line stays for our accounts: the booking reference, amount, payment and refund numbers, and dates. No name, phone, address or illness.</li></ul></section>
          <section id="rights"><h2 className="text-2xl font-bold">Your choices</h2><ul className="mt-3 list-disc space-y-2 pl-6"><li><strong>Delete it now, or take back consent:</strong> open <Link href="/track" className="underline underline-offset-4">Track order</Link> and choose Delete my data. If meals are still due, cancel first.</li><li><strong>Get a copy, or correct a mistake:</strong> ask on the same page. We call your booking number to check it is you, then send it.</li><li><strong>Complain:</strong> write to us first. You may also complain to the Data Protection Board of India.</li></ul></section>
          <section>
            <h2 className="text-2xl font-bold">Children</h2>
            <p className="mt-3">A parent or guardian must book for anyone under 18.</p>
          </section>
          <section>
            <h2 className="text-2xl font-bold">Contact</h2>
            <p className="mt-3">{PRIVACY_EMAIL ? <a href={`mailto:${PRIVACY_EMAIL}`} className="underline underline-offset-4">{PRIVACY_EMAIL}</a> : "Email: to be added before launch"}{WHATSAPP_NUMBER && <>, WhatsApp +{WHATSAPP_NUMBER}</>}</p>
          </section>
          <p className="border-t border-line pt-6 text-base text-mute">DocDabba supports your doctor&apos;s advice with food. We do not diagnose or prescribe. In an emergency call 108.</p>
        </div>
      </main>
      <Footer />
    </ScannerProvider>
  );
}
