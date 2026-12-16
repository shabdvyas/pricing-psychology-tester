"""Pricing Psychology Tester

Test charm pricing, decoy tiers and anchor prices on a product catalogue, estimating conversion lift and revenue impact of each price ending.
Pure standard-library Python. Run directly for a self-contained demo.
"""
from __future__ import annotations
import math
from dataclasses import dataclass, field
from datetime import date, timedelta
from statistics import mean, median

def inr(amount: float) -> str:
    """Format rupees in Indian digit grouping (lakh/crore style)."""
    sign = "-" if amount < 0 else ""
    whole = int(abs(round(amount)))
    s = str(whole)
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:]); head = head[:-2]
        if head: parts.insert(0, head)
        s = ",".join(parts + [tail])
    return f"{sign}\u20b9{s}"

def pct(part: float, whole: float) -> float:
    return 0.0 if whole == 0 else part / whole * 100

def bar(value: float, maximum: float, width: int = 28) -> str:
    if maximum <= 0: return ""
    filled = max(0, min(width, round(value / maximum * width)))
    return "#" * filled + "-" * (width - filled)

def growth(start: float, rate_pct: float, periods: int) -> list[float]:
    values, current = [], start
    for _ in range(periods):
        current *= 1 + rate_pct / 100
        values.append(current)
    return values

@dataclass
class Product:
    name: str; cost: float; current_price: float; monthly_units: int
    def demand_at(self, price: float) -> float:
        elasticity = -1.4
        units = self.monthly_units * (price / self.current_price) ** elasticity
        if price % 100 == 99 or price % 10 == 9:
            units *= 1.08  # charm-pricing lift
        if price % 1000 == 0:
            units *= 0.97  # round-thousand resistance
        return units
    def profit_at(self, price: float) -> float:
        return (price - self.cost) * self.demand_at(price)

def charm(price: float) -> float:
    return math.ceil(price / 100) * 100 - 1

def decoy_test() -> list[str]:
    plans = [("Basic", 499, 0.45), ("Pro", 999, 0.35), ("Pro+ (decoy)", 1099, 0.05), ("Team", 1999, 0.15)]
    lines = ["Plan mix with a decoy tier (Pro+ makes Pro look like value):"]
    revenue = 0.0
    for name, price, share in plans:
        customers = share * 1000
        revenue += price * customers
        lines.append(f"  {name:<14} {inr(price)}/mo  {share*100:.0f}% of 1000 users")
    lines.append(f"  Blended revenue: {inr(revenue)}/month")
    return lines

def run_demo() -> list[str]:
    products = [Product("Wireless earbuds", 650, 1299, 800),
                Product("Phone case", 120, 399, 2000),
                Product("Online course", 300, 1999, 350)]
    lines = ["Charm-pricing test:", ""]
    for p in products:
        options = [p.current_price, charm(p.current_price), round(p.current_price * 1.1) - 1]
        best = max(options, key=p.profit_at)
        lines.append(f"{p.name}: current {inr(p.current_price)} profit {inr(p.profit_at(p.current_price))}/mo")
        lines.append(f"  best tested price {inr(best)} -> profit {inr(p.profit_at(best))}/mo")
    lines.append("")
    lines += decoy_test()
    return lines


def main() -> None:
    print("=" * 64)
    print("Pricing Psychology Tester")
    print("=" * 64)
    for line in run_demo():
        print(line)
    print("-" * 64)
    print("Author: Shabd Vyas \u2014 AI Engineer | https://shabdvyas.in")

if __name__ == "__main__":
    main()
