import type { Metadata, Viewport } from "next";
import { Plus_Jakarta_Sans } from "next/font/google";
import "./globals.css";

const jakarta = Plus_Jakarta_Sans({ subsets: ["latin"], variable: "--font-jakarta", display: "swap" });

export const metadata: Metadata = {
  title: { default: "DocDabba: recovery meals after discharge", template: "%s | DocDabba" },
  description:
    "Doctor-aligned, zero-oil, home-cooked recovery meals for fever, stomach, surgery, maternity and long-term conditions. Delivered warm twice a day.",
};

// Form-filling browser extensions stamp fdprocessedid on every button before React starts, and
// next dev reports each one as a hydration error. This removes only that attribute, only in
// development, and stops after ten seconds, so a real mismatch is still reported.
const STRIP_EXTENSION_ATTRIBUTE = `(() => {
  const name = "fdprocessedid";
  const strip = () => document.querySelectorAll("[" + name + "]").forEach((e) => e.removeAttribute(name));
  const watch = new MutationObserver(strip);
  watch.observe(document, { subtree: true, childList: true, attributes: true, attributeFilter: [name] });
  strip();
  setTimeout(() => watch.disconnect(), 10000);
})()`;

export const viewport: Viewport = { themeColor: "#faf6ee" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en-IN" className={jakarta.variable} data-scroll-behavior="smooth">
      {process.env.NODE_ENV === "development" && (
        <head><script dangerouslySetInnerHTML={{ __html: STRIP_EXTENSION_ATTRIBUTE }} /></head>
      )}
      <body className="font-sans">{children}</body>
    </html>
  );
}
