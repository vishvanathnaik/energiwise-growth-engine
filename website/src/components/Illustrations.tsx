/** Original SVG illustrations (no stock photos, no licensing risk). */
export function HouseSolar({ className = "w-full" }: { className?: string }) {
  return (
    <svg viewBox="0 0 480 340" className={className} role="img" aria-labelledby="hs-t">
      <title id="hs-t">Illustration: Einfamilienhaus mit Solaranlage, Batteriespeicher und Sonne</title>
      <rect width="480" height="340" rx="24" fill="#E6F0F4" />
      <circle cx="392" cy="74" r="38" fill="#F2A51A" />
      <g stroke="#F2A51A" strokeWidth="5" strokeLinecap="round">
        <path d="M392 18v12M392 118v12M336 74h12M436 74h12M352 34l8 8M424 106l8 8M352 114l8-8M424 42l8-8" />
      </g>
      <rect x="0" y="286" width="480" height="54" fill="#cfe0d6" />
      <path d="M96 170 240 82l144 88v124H96Z" fill="#FAF8F3" stroke="#0B2A3C" strokeWidth="4" />
      <path d="M80 178 240 76l160 102" fill="none" stroke="#0B2A3C" strokeWidth="10" strokeLinejoin="round" />
      <g fill="#0B2A3C" stroke="#7FA7B8" strokeWidth="2">
        <path d="M128 160 190 120h46l-60 40Z" /><path d="M184 160 244 120h46l-60 40Z" />
        <path d="M240 160 300 120h0l44 28-14 12Z" />
      </g>
      <rect x="146" y="212" width="54" height="50" rx="4" fill="#E6F0F4" stroke="#0B2A3C" strokeWidth="4" />
      <rect x="220" y="222" width="44" height="72" rx="4" fill="#0E6B5C" />
      <rect x="290" y="212" width="54" height="50" rx="4" fill="#E6F0F4" stroke="#0B2A3C" strokeWidth="4" />
      <rect x="404" y="214" width="40" height="72" rx="8" fill="#0B2A3C" />
      <rect x="412" y="228" width="24" height="10" rx="2" fill="#0E6B5C" />
      <rect x="412" y="242" width="24" height="10" rx="2" fill="#0E6B5C" />
      <rect x="412" y="256" width="24" height="10" rx="2" fill="#F2A51A" />
      <path d="M384 250h20" stroke="#F2A51A" strokeWidth="4" strokeDasharray="6 5" />
      <text x="424" y="306" textAnchor="middle" fontSize="13" fill="#0B2A3C" fontFamily="sans-serif">Speicher</text>
    </svg>
  );
}

export function BatteryArt({ className = "w-full" }: { className?: string }) {
  return (
    <svg viewBox="0 0 480 300" className={className} role="img" aria-labelledby="ba-t">
      <title id="ba-t">Illustration: Stromspeicher mit Ladestand-Anzeige und Tagesverlauf</title>
      <rect width="480" height="300" rx="24" fill="#0B2A3C" />
      <rect x="60" y="60" width="120" height="190" rx="16" fill="#E6F0F4" />
      <rect x="96" y="44" width="48" height="20" rx="6" fill="#E6F0F4" />
      {[0, 1, 2, 3].map((i) => (
        <rect key={i} x="76" y={200 - i * 42} width="88" height="34" rx="6" fill={i < 3 ? "#0E6B5C" : "#7FA7B8"} />
      ))}
      <text x="120" y="275" textAnchor="middle" fill="#E6F0F4" fontSize="14" fontFamily="sans-serif">Ladestand 75 %</text>
      <path d="M220 220 Q 290 60 360 140 T 440 200" fill="none" stroke="#F2A51A" strokeWidth="5" />
      <path d="M220 230h220" stroke="#7FA7B8" strokeWidth="2" />
      <text x="230" y="250" fill="#E6F0F4" fontSize="12" fontFamily="sans-serif">06:00</text>
      <text x="320" y="250" fill="#E6F0F4" fontSize="12" fontFamily="sans-serif">13:00</text>
      <text x="410" y="250" fill="#E6F0F4" fontSize="12" fontFamily="sans-serif">21:00</text>
      <text x="230" y="80" fill="#F2A51A" fontSize="14" fontFamily="sans-serif">Sonnenstrom tagsüber speichern,</text>
      <text x="230" y="100" fill="#F2A51A" fontSize="14" fontFamily="sans-serif">abends selbst nutzen</text>
    </svg>
  );
}

export function DashboardArt({ className = "w-full" }: { className?: string }) {
  const bars = [32, 48, 70, 92, 110, 120, 116, 98, 76, 52, 34, 26];
  return (
    <svg viewBox="0 0 480 300" className={className} role="img" aria-labelledby="da-t">
      <title id="da-t">Illustration: Energiemanagement-Dashboard mit monatlicher Erzeugung</title>
      <rect width="480" height="300" rx="24" fill="#FFFFFF" stroke="#E6F0F4" strokeWidth="4" />
      <text x="32" y="44" fill="#0B2A3C" fontSize="18" fontWeight="700" fontFamily="sans-serif">Ihre Erzeugung (Beispiel)</text>
      {bars.map((h, i) => (
        <rect key={i} x={40 + i * 34} y={250 - h * 1.4} width="22" height={h * 1.4} rx="4" fill={i >= 4 && i <= 7 ? "#F2A51A" : "#0E6B5C"} />
      ))}
      <path d="M32 252h420" stroke="#556270" strokeWidth="2" />
      <text x="32" y="280" fill="#556270" fontSize="12" fontFamily="sans-serif">Jan</text>
      <text x="420" y="280" fill="#556270" fontSize="12" fontFamily="sans-serif">Dez</text>
    </svg>
  );
}
