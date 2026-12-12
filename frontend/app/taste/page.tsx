import type { Metadata } from "next";
import { Footer } from "@/components/Footer";
import { Navbar } from "@/components/Navbar";
import { ScannerProvider } from "@/components/Scanner";
import { TasteBox } from "@/components/TasteBox";

export const metadata: Metadata = { title: "Taste box", description: "Try one box of DocDabba's mild, home-style cooking before booking a plan." };

export default function TastePage() {
  return (
    <ScannerProvider>
      <Navbar />
      <main className="wrap py-12 sm:py-16"><TasteBox /></main>
      <Footer />
    </ScannerProvider>
  );
}
