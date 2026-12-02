#!/usr/bin/env python3
"""Simulate tail-latency amplification in parallel RPC fan-out and hedged requests.

All numbers are illustrative synthetic latencies using a fixed seed for reproducibility.
"""

from __future__ import annotations

import random
from typing import Sequence


def sample_leaf_latency_ms(rng: random.Random) -> float:
    """Sample a realistic skewed single-service latency in milliseconds.

    95% of calls complete quickly (~6-15 ms); 4% experience moderate contention
    (~18-45 ms); 1% hit a long tail (e.g., GC pause or lock stall: ~90-180 ms).
    """
    roll = rng.random()
    if roll < 0.95:
        return rng.uniform(6.0, 15.0)
    if roll < 0.99:
        return rng.uniform(18.0, 45.0)
    return rng.uniform(90.0, 180.0)


def sample_hedged_latency_ms(rng: random.Random, hedge_delay_ms: float) -> float:
    """Simulate a single RPC protected by a hedged backup request after hedge_delay_ms."""
    primary = sample_leaf_latency_ms(rng)
    if primary <= hedge_delay_ms:
        return primary
    backup = hedge_delay_ms + sample_leaf_latency_ms(rng)
    return min(primary, backup)


def percentile(sorted_values: Sequence[float], pct: float) -> float:
    """Return the linear-nearest percentile from an already-sorted non-empty sequence."""
    idx = min(len(sorted_values) - 1, max(0, int(round((pct / 100.0) * (len(sorted_values) - 1)))))
    return sorted_values[idx]


def run_fanout_trial(
    fanout_n: int,
    trials: int = 10_000,
    seed: int = 42,
    hedge_delay_ms: float | None = None,
) -> tuple[float, float, float, float]:
    """Run Monte Carlo fan-out trials and return (mean, p50, p95, p99) in ms."""
    rng = random.Random(seed)
    totals: list[float] = []
    for _ in range(trials):
        if hedge_delay_ms is None:
            latencies = [sample_leaf_latency_ms(rng) for _ in range(fanout_n)]
        else:
            latencies = [sample_hedged_latency_ms(rng, hedge_delay_ms) for _ in range(fanout_n)]
        totals.append(max(latencies))

    totals.sort()
    mean_val = sum(totals) / len(totals)
    return (
        mean_val,
        percentile(totals, 50.0),
        percentile(totals, 95.0),
        percentile(totals, 99.0),
    )


def main() -> None:
    fanouts = [1, 5, 20, 50]
    print("Illustrative Tail-Latency Fan-Out Simulation (10,000 trials, seed=42)")
    print("-" * 74)
    print(f"{'Mode':<22} {'Fan-Out N':>10} {'Mean (ms)':>10} {'p50 (ms)':>10} {'p95 (ms)':>10} {'p99 (ms)':>10}")
    print("-" * 74)

    for n in fanouts:
        mean_v, p50, p95, p99 = run_fanout_trial(n, hedge_delay_ms=None)
        print(f"{'Unhedged':<22} {n:>10} {mean_v:>10.2f} {p50:>10.2f} {p95:>10.2f} {p99:>10.2f}")

    print("-" * 74)
    for n in fanouts:
        mean_v, p50, p95, p99 = run_fanout_trial(n, hedge_delay_ms=20.0)
        print(f"{'Hedged (delay=20ms)':<22} {n:>10} {mean_v:>10.2f} {p50:>10.2f} {p95:>10.2f} {p99:>10.2f}")


if __name__ == "__main__":
    main()
