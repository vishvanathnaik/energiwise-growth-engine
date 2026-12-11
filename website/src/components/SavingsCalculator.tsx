"use client";
import { useMemo, useRef, useState } from "react";
import Link from "next/link";
import { calculateSavings, DEFAULTS, eur, num, REGION_YIELD, SavingsInput } from "@/lib/savings";
import { track } from "@/lib/track";

type Field = { key: keyof SavingsInput; label: string; min: number; max: number; step: number; unit: string; help?: string };
const FIELDS: Field[] = [
  { key: "systemKwp", label: "Anlagengröße", min: 3, max: 20, step: 0.5, unit: "kWp" },
  { key: "batteryKwh", label: "Speichergröße (0 = ohne)", min: 0, max: 20, step: 1, unit: "kWh" },
  { key: "annualConsumptionKwh", label: "Jahresverbrauch", min: 1500, max: 12000, step: 100, unit: "kWh" },
  { key: "gridPriceCt", label: "Ihr Strompreis", min: 25, max: 50, step: 0.5, unit: "ct/kWh", help: "Ø 2026: 37,0 ct (BDEW)" },
];

export function SavingsCalculator({ compact = false }: { compact?: boolean }) {
  const [input, setInput] = useState<SavingsInput>(DEFAULTS);
  const [region, setRegion] = useState("Berlin");
  const started = useRef(false);
  const r = useMemo(() => calculateSavings(input), [input]);
  const noBattery = useMemo(() => calculateSavings({ ...input, batteryKwh: 0 }), [input]);

  const update = (key: keyof SavingsInput, value: number) => {
    if (!started.current) {
      started.current = true;
      track("calculator_start", { calculator_type: "savings" });
    }
    setInput((s) => ({ ...s, [key]: value }));
  };

  const complete = () =>
    track("calculator_complete", {
      calculator_type: "savings",
      system_kwp: input.systemKwp,
      battery_kwh: input.batteryKwh,
      region,
      estimated_annual_benefit: r.annualBenefit,
    });

  return (
    <section aria-labelledby="calc-title" className="rounded-2xl border border-sky bg-white p-5 shadow-sm md:p-8">
      <h2 id="calc-title" className="text-2xl font-bold text-navy">Ersparnis-Rechner – alle Annahmen sichtbar</h2>
      <p className="mt-1 text-sm text-slate">Schätzung, kein Angebot. Konservative Standardwerte; jede Zahl veränderbar.</p>
      <div className={`mt-6 grid gap-8 ${compact ? "" : "lg:grid-cols-2"}`}>
        <form className="space-y-5" onSubmit={(e) => e.preventDefault()} aria-label="Eingaben für die Ersparnis-Berechnung">
          <div>
            <label htmlFor="region" className="block font-medium text-navy">Region (bestimmt den Ertrag)</label>
            <select
              id="region"
              value={region}
              onChange={(e) => {
                setRegion(e.target.value);
                update("specificYield", REGION_YIELD[e.target.value]);
              }}
              className="mt-1 w-full rounded-lg border border-slate/40 bg-white px-3 py-2"
            >
              {Object.keys(REGION_YIELD).map((k) => (
                <option key={k} value={k}>{k} – {REGION_YIELD[k]} kWh/kWp (Annahme)</option>
              ))}
            </select>
          </div>
          {FIELDS.map((f) => (
            <div key={f.key}>
              <div className="flex items-baseline justify-between">
                <label htmlFor={f.key} className="font-medium text-navy">{f.label}</label>
                <output htmlFor={f.key} className="tabular font-semibold text-teal">
                  {input[f.key].toLocaleString("de-DE")} {f.unit}
                </output>
              </div>
              <input
                id={f.key}
                type="range"
                min={f.min}
                max={f.max}
                step={f.step}
                value={input[f.key]}
                onChange={(e) => update(f.key, Number(e.target.value))}
                onPointerUp={complete}
                onKeyUp={complete}
                className="mt-2 w-full accent-teal"
              />
              {f.help && <p className="text-xs text-slate">{f.help}</p>}
            </div>
          ))}
        </form>

        <div aria-live="polite">
          <dl className="grid grid-cols-2 gap-3">
            {[
              ["Erzeugung / Jahr", `${num(r.generationKwh)} kWh`],
              ["Selbst genutzt", `${num(r.selfConsumedKwh)} kWh`],
              ["Eigenversorgung", `${Math.round(r.selfSufficiency * 100)} %`],
              ["Eingespeist", `${num(r.exportedKwh)} kWh`],
            ].map(([k, v]) => (
              <div key={k} className="rounded-xl bg-sky p-3">
                <dt className="text-xs text-slate">{k}</dt>
                <dd className="tabular text-lg font-bold text-navy">{v}</dd>
              </div>
            ))}
          </dl>
          <div className="mt-3 rounded-xl bg-navy p-4 text-white">
            <p className="text-sm text-sky">Geschätzter finanzieller Nutzen pro Jahr</p>
            <p className="tabular text-3xl font-bold text-amber">{eur(r.annualBenefit)}</p>
            <p className="tabular mt-1 text-sm text-sky">
              Investition ca. {eur(r.investment)} · einfache Amortisation ≈ {r.simplePaybackYears.toLocaleString("de-DE")} Jahre
            </p>
          </div>
          {input.batteryKwh > 0 && (
            <p className="mt-3 rounded-xl border border-amber bg-amber/10 p-3 text-sm">
              <strong>Ehrlicher Vergleich:</strong> Ohne Speicher läge die Amortisation bei ≈ {noBattery.simplePaybackYears.toLocaleString("de-DE")} Jahren.
              Der Speicher erhöht vor allem Ihre Eigenversorgung (+{Math.round((r.selfSufficiency - noBattery.selfSufficiency) * 100)} Prozentpunkte),
              rechnet sich allein aber langsamer.
            </p>
          )}
          {!compact && (
            <details className="mt-3 text-sm text-slate">
              <summary className="cursor-pointer font-medium text-navy">Annahmen & Formel anzeigen</summary>
              <ul className="mt-2 list-disc space-y-1 pl-5">
                <li>Erzeugung = kWp × spezifischer Ertrag (Region)</li>
                <li>Eigenverbrauchsanteil = 25 % + 1,5 Prozentpunkte je kWh Speicher (max. 50 %), höchstens 80 % des Verbrauchs</li>
                <li>Nutzen = Eigenverbrauch × Strompreis + Einspeisung × {input.feedInCt.toLocaleString("de-DE")} ct (EEG ≤10 kWp ab 08/2026)</li>
                <li>Preise: {eur(input.pvPricePerKwp)}/kWp, {eur(input.batteryPricePerKwh)}/kWh Speicher (Mitte der Spanne lt. Verbraucherzentrale NRW), 0 % MwSt.</li>
                <li>Ohne Degradation, Wartung, Finanzierung, Preisänderungen.</li>
              </ul>
              <Link href="/methodik" className="mt-2 inline-block text-teal underline">Quellen & Methodik</Link>
            </details>
          )}
        </div>
      </div>
    </section>
  );
}
