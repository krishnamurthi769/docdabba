import type { Metadata } from "next";
import { Footer } from "@/components/Footer";
import { MenuBrowser } from "@/components/MenuBrowser";
import { Navbar } from "@/components/Navbar";
import { PageHead } from "@/components/PageHead";
import { ScannerProvider } from "@/components/Scanner";

export const metadata: Metadata = { title: "Menu", description: "The full seven-day DocDabba menu for each illness, with allergens." };

export default function MenuPage() {
  return (
    <ScannerProvider>
      <Navbar />
      <PageHead title="The menu." accent="Day by day." sub="Pick who it is for. Mild home food, two boxes a day." />
      <main className="wrap pt-4 pb-20"><MenuBrowser /></main>
      <Footer />
    </ScannerProvider>
  );
}
