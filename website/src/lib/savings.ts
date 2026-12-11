/**
 * Transparent savings model — identical logic to financial-model/savings_model.py.
 * All defaults are documented assumptions (see research/market-research.md §3).
 */
export type SavingsInput = {
  systemKwp: number;
  batteryKwh: number;
  annualConsumptionKwh: number;
  specificYield: number; // kWh per kWp per year
  gridPriceCt: number; // ct/kWh
  feedInCt: number; // ct/kWh
  pvPricePerKwp: number; // EUR
  batteryPricePerKwh: number; // EUR
};

export const REGION_YIELD: Record<string, number> = {
  Berlin: 950,
  Brandenburg: 950,
  Hamburg: 900,
  München: 1050,
};

export const DEFAULTS: SavingsInput = {
  systemKwp: 8,
  batteryKwh: 10,
  annualConsumptionKwh: 4500,
  specificYield: 950,
  gridPriceCt: 37.0, // BDEW 2026 YTD [S10]
  feedInCt: 7.7, // EEG ≤10 kWp from 1 Aug 2026 [S06]
  pvPricePerKwp: 1450, // mid-range Verbraucherzentrale NRW [S12]
  batteryPricePerKwh: 450, // mid-range [S12]
};

/** Share of generation self-consumed: 25 % base + 1.5 pp per kWh battery, max 50 %. */
export function selfConsumptionShare(batteryKwh: number): number {
  return Math.min(0.25 + 0.015 * Math.max(0, batteryKwh), 0.5);
}

/** Self-consumption can never exceed 80 % of household demand (seasonal mismatch). */
export const MAX_AUTARKY = 0.8;

export type SavingsResult = {
  generationKwh: number;
  selfConsumedKwh: number;
  exportedKwh: number;
  avoidedCost: number;
  feedInRevenue: number;
  annualBenefit: number;
  investment: number;
  simplePaybackYears: number;
  selfSufficiency: number;
};

const round = (n: number, d = 0) => Math.round(n * 10 ** d) / 10 ** d;

export function calculateSavings(i: SavingsInput): SavingsResult {
  const generationKwh = i.systemKwp * i.specificYield;
  const selfConsumedKwh = Math.min(
    generationKwh * selfConsumptionShare(i.batteryKwh),
    i.annualConsumptionKwh * MAX_AUTARKY,
  );
  const exportedKwh = generationKwh - selfConsumedKwh;
  const avoidedCost = (selfConsumedKwh * i.gridPriceCt) / 100;
  const feedInRevenue = (exportedKwh * i.feedInCt) / 100;
  const annualBenefit = avoidedCost + feedInRevenue;
  const investment = i.systemKwp * i.pvPricePerKwp + i.batteryKwh * i.batteryPricePerKwh;
  return {
    generationKwh: round(generationKwh),
    selfConsumedKwh: round(selfConsumedKwh),
    exportedKwh: round(exportedKwh),
    avoidedCost: round(avoidedCost),
    feedInRevenue: round(feedInRevenue),
    annualBenefit: round(annualBenefit),
    investment: round(investment),
    simplePaybackYears: annualBenefit > 0 ? round(investment / annualBenefit, 1) : Infinity,
    selfSufficiency: round(selfConsumedKwh / i.annualConsumptionKwh, 3),
  };
}

export const eur = (n: number) =>
  new Intl.NumberFormat("de-DE", { style: "currency", currency: "EUR", maximumFractionDigits: 0 }).format(n);
export const num = (n: number) => new Intl.NumberFormat("de-DE", { maximumFractionDigits: 0 }).format(n);
