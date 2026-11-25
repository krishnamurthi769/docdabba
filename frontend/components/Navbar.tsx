"use client";

import { Menu, X } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { Logo } from "./Logo";
import { ScanButton } from "./Scanner";

const LINKS = [["#protocol", "Protocol"], ["#plans", "Plans"], ["#hospitals", "For Hospitals"]] as const;

export function Navbar() {
  const [open, setOpen] = useState(false);
  return (
    <header className="sticky top-0 z-40 border-b border-line bg-cream">
      <div className="wrap flex h-18 items-center justify-between gap-4">
        <Link href="/" aria-label="DocDabba home"><Logo className="h-7 w-auto sm:h-9" /></Link>
        <nav aria-label="Main" className="hidden items-center gap-8 md:flex">
          {LINKS.map(([href, label]) => <a key={href} href={href} className="font-medium hover:text-terra">{label}</a>)}
          <ScanButton className="btn btn-primary">Scan Prescription</ScanButton>
        </nav>
        <div className="flex items-center gap-1 md:hidden">
          <ScanButton className="btn btn-primary min-h-11! px-3! py-2! text-sm whitespace-nowrap">Scan Prescription</ScanButton>
          <button type="button" aria-expanded={open} aria-controls="mobile-nav" aria-label={open ? "Close menu" : "Open menu"} onClick={() => setOpen(!open)} className="grid size-11 place-items-center">
            {open ? <X size={24} /> : <Menu size={24} />}
          </button>
        </div>
      </div>
      <nav id="mobile-nav" aria-label="Main" hidden={!open} className="border-t border-line md:hidden">
        {LINKS.map(([href, label]) => <a key={href} href={href} onClick={() => setOpen(false)} className="block border-b border-line px-5 py-4 text-lg font-medium">{label}</a>)}
      </nav>
    </header>
  );
}
