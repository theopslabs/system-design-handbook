#!/usr/bin/env python3
"""SLO, Error Budget, Composite Availability, and Burn-Rate Calculator.

All numbers are illustrative calculations based on standard SRE formulas.
"""

from __future__ import annotations

import math


DAYS_30_SECONDS = 30 * 86_400
YEAR_SECONDS = 365 * 86_400


def format_duration(seconds: float) -> str:
    """Format a duration in seconds as human-readable d/h/m/s."""
    if seconds >= 86_400:
        return f"{seconds / 86_400:.2f} days"
    if seconds >= 3_600:
        return f"{seconds / 3_600:.2f} hrs"
    if seconds >= 60:
        return f"{seconds / 60:.2f} min"
    return f"{seconds:.1f} sec"


def serial_availability(components: list[float]) -> float:
    """Compute end-to-end availability when all dependencies are in series."""
    total = 1.0
    for avail in components:
        total *= avail
    return total


def parallel_availability(replicas: list[float]) -> float:
    """Compute availability of independent redundant replicas in parallel."""
    unavail = 1.0
    for avail in replicas:
        unavail *= 1.0 - avail
    return 1.0 - unavail


def burn_rate_for_budget_share(window_hours: float, budget_pct_consumed: float, slo_window_days: int = 30) -> float:
    """Return the burn rate multiplier needed to consume budget_pct_consumed in window_hours."""
    total_hours = slo_window_days * 24.0
    return (budget_pct_consumed / 100.0) * (total_hours / window_hours)


def main() -> None:
    targets = [0.99, 0.999, 0.9995, 0.9999, 0.99999]
    monthly_requests = 500_000_000

    print("Illustrative Error Budget Table (30-Day Window, 500M Monthly Requests)")
    print("-" * 78)
    print(f"{'SLO Target':<12} {'Error Budget':<14} {'30d Downtime':<15} {'1y Downtime':<15} {'Bad Reqs / 30d':>16}")
    print("-" * 78)
    for slo in targets:
        err = 1.0 - slo
        d30 = format_duration(DAYS_30_SECONDS * err)
        y1 = format_duration(YEAR_SECONDS * err)
        bad_reqs = int(round(monthly_requests * err))
        print(f"{slo * 100:<11.3f}% {err * 100:<13.3f}% {d30:<15} {y1:<15} {bad_reqs:>16,}")

    print("\nComposite Availability Examples")
    print("-" * 78)
    serial = serial_availability([0.9995, 0.9995, 0.9995])
    redundant_db = parallel_availability([0.999, 0.999])
    with_redundancy = serial_availability([0.9995, redundant_db])
    print(f"3 Serial Dependencies @ 99.95% each:           {serial * 100:.4f}%")
    print(f"2 Redundant Active-Active Peers @ 99.9% each:  {redundant_db * 100:.4f}%")
    print(f"Gateway (99.95%) + Redundant Tier (99.9999%):  {with_redundancy * 100:.4f}%")

    print("\nGoogle SRE Multi-Window Burn-Rate Thresholds (30-Day SLO = 99.9%)")
    print("-" * 78)
    slo = 0.999
    err_rate = 1.0 - slo
    for hours, share_pct, severity in [(1.0, 2.0, "Page"), (6.0, 5.0, "Page"), (72.0, 10.0, "Ticket")]:
        rate = burn_rate_for_budget_share(hours, share_pct)
        observed_err = rate * err_rate * 100
        print(
            f"{severity:<7} | Window: {hours:>4.0f}h | Budget Share: {share_pct:>4.1f}% "
            f"| Burn Rate: {rate:>5.1f}x | Error Ratio Threshold: {observed_err:.2f}%"
        )


if __name__ == "__main__":
    main()
