import type { Metadata } from "next";
import { Footer } from "@/components/Footer";
import { MenuBrowser } from "@/components/MenuBrowser";
import { Navbar } from "@/components/Navbar";
import { ScannerProvider } from "@/components/Scanner";

export const metadata: Metadata = { title: "Menu", description: "The full seven-day DocDabba menu for each illness, with allergens." };

export default function MenuPage() {
  return (
    <ScannerProvider>
      <Navbar />
      <main className="wrap py-12 sm:py-16"><MenuBrowser /></main>
      <Footer />
    </ScannerProvider>
  );
}
