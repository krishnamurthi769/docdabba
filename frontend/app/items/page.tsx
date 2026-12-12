import type { Metadata } from "next";
import { Footer } from "@/components/Footer";
import { ItemOrder } from "@/components/ItemOrder";
import { Navbar } from "@/components/Navbar";
import { PageHead } from "@/components/PageHead";
import { ScannerProvider } from "@/components/Scanner";

export const metadata: Metadata = { title: "Quick order", description: "Order thin ganji, kanji, ragi malt, moong soup or a hot-water flask. No prescription needed." };

export default function ItemsPage() {
  return (
    <ScannerProvider>
      <Navbar />
      <PageHead title="Quick order." accent="No prescription." sub="Ganji, kanji, hot water. Cooked at home, at your door at 8 AM or 7 PM." />
      <main className="wrap pt-4 pb-20"><ItemOrder /></main>
      <Footer />
    </ScannerProvider>
  );
}
