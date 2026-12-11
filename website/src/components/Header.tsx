"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { NAV } from "@/lib/site";
import { Logo } from "./Logo";
import { track } from "@/lib/track";

export function Header() {
  const [open, setOpen] = useState(false);
  const pathname = usePathname();
  return (
    <header className="sticky top-0 z-40 border-b border-sky bg-white/95 backdrop-blur">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
        <Link href="/" aria-label="EnergiWise Startseite" onClick={() => setOpen(false)}>
          <Logo />
        </Link>
        <nav aria-label="Hauptnavigation" className="hidden lg:block">
          <ul className="flex items-center gap-6 text-[15px]">
            {NAV.map((n) => (
              <li key={n.href}>
                <Link
                  href={n.href}
                  aria-current={pathname.startsWith(n.href) ? "page" : undefined}
                  className={`hover:text-teal ${pathname.startsWith(n.href) ? "font-semibold text-teal" : "text-ink"}`}
                >
                  {n.label}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
        <div className="flex items-center gap-2">
          <Link
            href="/beratung"
            onClick={() => track("cta_click", { cta_location: "header", cta_text: "Beratung buchen" })}
            className="hidden rounded-lg bg-teal px-4 py-2 font-semibold text-white hover:bg-teal-dark sm:inline-block"
          >
            Beratung buchen
          </Link>
          <button
            type="button"
            className="rounded-lg p-2 text-navy lg:hidden"
            aria-expanded={open}
            aria-controls="mobile-nav"
            aria-label={open ? "Menü schließen" : "Menü öffnen"}
            onClick={() => setOpen((o) => !o)}
          >
            <svg viewBox="0 0 24 24" className="h-7 w-7" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2">
              {open ? <path d="M6 6l12 12M18 6L6 18" /> : <path d="M4 7h16M4 12h16M4 17h16" />}
            </svg>
          </button>
        </div>
      </div>
      {open && (
        <nav id="mobile-nav" aria-label="Mobile Navigation" className="border-t border-sky bg-white lg:hidden">
          <ul className="mx-auto max-w-6xl px-4 py-2">
            {[...NAV, { href: "/beratung", label: "Beratung buchen" }].map((n) => (
              <li key={n.href}>
                <Link href={n.href} className="block py-3 text-lg text-navy" onClick={() => setOpen(false)}>
                  {n.label}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
      )}
    </header>
  );
}
