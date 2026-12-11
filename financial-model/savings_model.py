"""
Household savings model — Python twin of website/src/lib/savings.ts (same formulas, same defaults).
A unit test (tests/test_models.py) runs the TypeScript version through Node and checks both agree on a grid of inputs.

  python3 financial-model/savings_model.py            # prints the worked example (8 kWp, 10 kWh, 4,500 kWh, Berlin)
"""
from __future__ import annotations

import math

REGION_YIELD = {"Berlin": 950, "Brandenburg": 950, "Hamburg": 900, "München": 1050}  # kWh/kWp/yr [EST, see research §3]
DEFAULTS = dict(system_kwp=8, battery_kwh=10, annual_consumption_kwh=4500, specific_yield=950,
                grid_price_ct=37.0,      # BDEW 2026 YTD household price [S10]
                feed_in_ct=7.7,          # EEG feed-in tariff ≤10 kWp from 1 Aug 2026 [S06]
                pv_price_per_kwp=1450,   # mid-range Verbraucherzentrale NRW [S12]
                battery_price_per_kwh=450)
MAX_AUTARKY = 0.8


def self_consumption_share(battery_kwh: float) -> float:
    return min(0.25 + 0.015 * max(0.0, battery_kwh), 0.5)


def _round(n: float, d: int = 0) -> float:
    # JavaScript Math.round semantics (round half up), not Python's banker's rounding
    f = 10 ** d
    return math.floor(n * f + 0.5) / f


def calculate_savings(system_kwp, battery_kwh, annual_consumption_kwh, specific_yield, grid_price_ct, feed_in_ct,
                      pv_price_per_kwp, battery_price_per_kwh) -> dict:
    gen = system_kwp * specific_yield
    self_used = min(gen * self_consumption_share(battery_kwh), annual_consumption_kwh * MAX_AUTARKY)
    exported = gen - self_used
    avoided = self_used * grid_price_ct / 100
    feed_in = exported * feed_in_ct / 100
    benefit = avoided + feed_in
    invest = system_kwp * pv_price_per_kwp + battery_kwh * battery_price_per_kwh
    return dict(generationKwh=_round(gen), selfConsumedKwh=_round(self_used), exportedKwh=_round(exported),
                avoidedCost=_round(avoided), feedInRevenue=_round(feed_in), annualBenefit=_round(benefit),
                investment=_round(invest), simplePaybackYears=_round(invest / benefit, 1) if benefit > 0 else math.inf,
                selfSufficiency=_round(self_used / annual_consumption_kwh, 3))


if __name__ == "__main__":
    pv = calculate_savings(**{**DEFAULTS, "battery_kwh": 0})
    both = calculate_savings(**DEFAULTS)
    inc = both["annualBenefit"] - pv["annualBenefit"]
    print("PV only     :", pv)
    print("PV + battery:", both)
    print(f"Battery increment: +€{inc:.0f}/yr, increment payback {(both['investment'] - pv['investment']) / inc:.1f} yrs")
