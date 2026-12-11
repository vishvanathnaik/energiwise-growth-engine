export function LogoMark({ className = "h-8 w-8" }: { className?: string }) {
  return (
    <svg viewBox="0 0 40 40" className={className} aria-hidden="true">
      <rect width="40" height="40" rx="10" fill="#0B2A3C" />
      <path d="M9 22a11 11 0 0 1 22 0Z" fill="#F2A51A" />
      <rect x="8" y="25" width="24" height="2.6" rx="1.3" fill="#E6F0F4" />
      <rect x="11" y="29.5" width="18" height="2.6" rx="1.3" fill="#7FA7B8" />
      <rect x="14" y="34" width="12" height="2.6" rx="1.3" fill="#0E6B5C" />
    </svg>
  );
}

export function Logo({ dark = false }: { dark?: boolean }) {
  return (
    <span className="flex items-center gap-2">
      <LogoMark />
      <span className={`text-xl font-semibold tracking-tight ${dark ? "text-white" : "text-navy"}`}>
        Energi<span className={dark ? "text-amber" : "text-teal"}>Wise</span>
      </span>
    </span>
  );
}
