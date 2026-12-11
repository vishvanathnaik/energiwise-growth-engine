"use client";
import Link from "next/link";
import { track } from "@/lib/track";

type Props = { href: string; children: React.ReactNode; location: string; variant?: "primary" | "secondary" | "amber"; className?: string };

const styles = {
  primary: "bg-teal text-white hover:bg-teal-dark",
  secondary: "border-2 border-navy text-navy hover:bg-sky",
  amber: "bg-amber text-navy hover:brightness-95",
};

export function TrackedLink({ href, children, location, variant = "primary", className = "" }: Props) {
  return (
    <Link
      href={href}
      onClick={() => track("cta_click", { cta_location: location, cta_text: String(children), link_url: href })}
      className={`inline-block rounded-lg px-5 py-3 text-center font-semibold transition ${styles[variant]} ${className}`}
    >
      {children}
    </Link>
  );
}
