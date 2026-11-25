import type { Metadata } from "next";
import Link from "next/link";
import { Logo } from "@/components/Logo";
import { credits } from "@/lib/credits";

export const metadata: Metadata = { title: "Photo credits" };

export default function Credits() {
  return (
    <main className="wrap max-w-3xl! py-10">
      <Link href="/" aria-label="DocDabba home"><Logo /></Link>
      <h1 className="mt-12 text-3xl font-bold sm:text-4xl">Photo credits</h1>
      <p className="mt-4 text-lg text-mute">
        Photographs come from Wikimedia Commons and show the kind of food and dabba we mean. They were not taken in our kitchen. Each was cropped and resized; the cropped versions stay under the same licence.
      </p>
      <ul className="mt-8 border-t border-line">
        {credits.map((c) => (
          <li key={c.file} className="border-b border-line py-4">
            <a href={c.source} className="font-semibold underline underline-offset-4" rel="noopener noreferrer" target="_blank">{c.title}</a>
            <p className="mt-1 text-mute">{c.author}, <a href={c.licenceUrl} className="underline underline-offset-4" rel="license noopener noreferrer" target="_blank">{c.licence}</a></p>
          </li>
        ))}
      </ul>
    </main>
  );
}
