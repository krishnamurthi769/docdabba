"use client";

import { CookingPot, House, MapPin, ScanLine, UtensilsCrossed } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Logo } from "./Logo";
import { ScanButton } from "./Scanner";

// Three tabs, like an app. Plans and hospitals live on the home page itself.
const LINKS = [["/menu", "Menu"], ["/items", "Quick order"], ["/track", "Track"]] as const;

export function Navbar() {
  const path = usePathname();
  return (
    <>
      <header className="sticky top-0 z-40 px-3 pt-3 sm:px-5">
        <div className="glass mx-auto flex h-16 max-w-[76rem] items-center justify-between gap-4 rounded-full pr-2 pl-5">
          <Link href="/" aria-label="DocDabba home"><Logo className="h-7 w-auto sm:h-8" /></Link>
          <nav aria-label="Main" className="hidden items-center gap-1 lg:flex">
            {LINKS.map(([href, label]) => (
              <Link key={href} href={href} aria-current={path === href ? "page" : undefined}
                className={`rounded-full px-4 py-2 font-medium whitespace-nowrap transition-colors hover:bg-sand ${path === href ? "bg-sand text-ink" : "text-ink/80"}`}>{label}</Link>
            ))}
          </nav>
          <ScanButton className="btn btn-primary min-h-12! px-5! max-sm:min-h-11! max-sm:px-4! max-sm:text-sm">
            <ScanLine size={18} aria-hidden /> <span>Scan<span className="max-sm:hidden"> Prescription</span></span>
          </ScanButton>
        </div>
      </header>
      <BottomTabs path={path} />
    </>
  );
}

/** On a phone the main places sit under the thumb, with the prescription scanner in the middle. */
function BottomTabs({ path }: { path: string }) {
  const tab = (href: string, label: string, Icon: typeof House) => {
    const on = href === "/" ? path === "/" : path.startsWith(href);
    return (
      <Link href={href} aria-current={on ? "page" : undefined}
        className={`flex min-h-14 flex-1 flex-col items-center justify-center gap-0.5 text-[0.72rem] font-semibold ${on ? "text-terra" : "text-ink/70"}`}>
        <Icon size={22} strokeWidth={on ? 2.4 : 1.8} aria-hidden /> {label}
      </Link>
    );
  };
  return (
    <>
      <nav aria-label="Quick" className="no-print fixed inset-x-0 bottom-0 z-40 border-t border-line bg-white/95 pb-[env(safe-area-inset-bottom)] backdrop-blur lg:hidden">
        <div className="mx-auto flex max-w-lg items-center px-2">
          {tab("/", "Home", House)}
          {tab("/menu", "Menu", UtensilsCrossed)}
          <div className="flex flex-1 justify-center">
            <ScanButton className="-mt-7 grid size-16 place-items-center rounded-full border-4 border-cream bg-terra text-white shadow-lg">
              <ScanLine size={26} aria-hidden /><span className="sr-only">Scan prescription</span>
            </ScanButton>
          </div>
          {tab("/items", "Order", CookingPot)}
          {tab("/track", "Track", MapPin)}
        </div>
      </nav>
    </>
  );
}
