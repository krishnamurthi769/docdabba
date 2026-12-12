import type { Metadata } from "next";
import { Footer } from "@/components/Footer";
import { Navbar } from "@/components/Navbar";
import { PageHead } from "@/components/PageHead";
import { Recipes } from "@/components/Recipes";
import { ScannerProvider } from "@/components/Scanner";

export const metadata: Metadata = { title: "Recipes for recovery", description: "How to cook the mild, home-style dishes on DocDabba's recovery menus." };

export default function RecipesPage() {
  return (
    <ScannerProvider>
      <div className="no-print"><Navbar /></div>
      <div className="no-print"><PageHead title="Cook it" accent="at home." sub="The same mild dishes we cook. Alongside your doctor’s advice, never instead." /></div>
      <main className="wrap pt-4 pb-20"><Recipes /></main>
      <div className="no-print"><Footer /></div>
    </ScannerProvider>
  );
}
