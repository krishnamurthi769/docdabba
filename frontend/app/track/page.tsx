import type { Metadata } from "next";
import { Footer } from "@/components/Footer";
import { Navbar } from "@/components/Navbar";
import { ScannerProvider } from "@/components/Scanner";
import { Track } from "@/components/Track";

export const metadata: Metadata = { title: "Track your order", robots: { index: false, follow: false } };

export default function TrackPage() {
  return (
    <ScannerProvider>
      <div className="no-print"><Navbar /></div>
      <main className="wrap min-h-[70dvh] pt-6 pb-16 sm:pt-10 print:py-0"><Track /></main>
      <div className="no-print"><Footer /></div>
    </ScannerProvider>
  );
}
