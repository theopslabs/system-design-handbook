#!/usr/bin/env python3
"""Back-of-the-envelope capacity and Little's Law concurrency estimator.

Demonstrates explicit unit conversions (KB vs KiB, Mbps vs MB/s) and concurrency sizing
under healthy and degraded latency conditions. All values are illustrative estimations.
"""

from __future__ import annotations

from dataclasses import dataclass
import math


SECONDS_PER_DAY = 86_400
BYTES_PER_GIB = 1024 ** 3
BYTES_PER_TIB = 1024 ** 4
BYTES_PER_GB = 1000 ** 3


@dataclass(frozen=True)
class WorkloadSpec:
    """Input workload assumptions for back-of-the-envelope estimation."""

    name: str
    daily_requests: int
    peak_multiplier: float
    avg_payload_bytes: int
    write_ratio: float
    record_size_bytes: int
    healthy_latency_ms: float
    degraded_latency_ms: float
    retention_years: int = 5


def estimate_capacity(spec: WorkloadSpec) -> dict[str, float]:
    """Compute QPS, Little's Law concurrency, bandwidth, and multi-year storage."""
    avg_qps = spec.daily_requests / SECONDS_PER_DAY
    peak_qps = avg_qps * spec.peak_multiplier

    # Little's Law: L = lambda * W (concurrency = arrival_rate * mean_latency_seconds)
    healthy_concurrency = peak_qps * (spec.healthy_latency_ms / 1000.0)
    degraded_concurrency = peak_qps * (spec.degraded_latency_ms / 1000.0)

    # Bandwidth (decimal Mbps: bits/sec / 10^6)
    peak_bytes_per_sec = peak_qps * spec.avg_payload_bytes
    peak_mbps = (peak_bytes_per_sec * 8) / 1_000_000

    # Persistent write storage (binary TiB and decimal GB for comparison)
    daily_writes = spec.daily_requests * spec.write_ratio
    daily_storage_bytes = daily_writes * spec.record_size_bytes
    total_storage_bytes = daily_storage_bytes * 365 * spec.retention_years

    return {
        "avg_qps": avg_qps,
        "peak_qps": peak_qps,
        "healthy_concurrency": healthy_concurrency,
        "degraded_concurrency": degraded_concurrency,
        "peak_mbps": peak_mbps,
        "daily_gib": daily_storage_bytes / BYTES_PER_GIB,
        "total_tib": total_storage_bytes / BYTES_PER_TIB,
        "total_tb_decimal": total_storage_bytes / (1000 ** 4),
    }


def main() -> None:
    sample = WorkloadSpec(
        name="URL Shortener / Read-Heavy API (Illustrative Estimation)",
        daily_requests=100_000_000,
        peak_multiplier=3.0,
        avg_payload_bytes=2_048,
        write_ratio=0.05,
        record_size_bytes=512,
        healthy_latency_ms=15.0,
        degraded_latency_ms=150.0,
        retention_years=5,
    )
    res = estimate_capacity(sample)

    print(sample.name)
    print("=" * 68)
    print(f"Daily Requests:              {sample.daily_requests:,}")
    print(f"Average QPS (100M / 86,400): {res['avg_qps']:,.1f} req/s")
    print(f"Peak QPS ({sample.peak_multiplier:.1f}x avg):          {res['peak_qps']:,.1f} req/s")
    print(f"Peak Egress Bandwidth:       {res['peak_mbps']:,.2f} Mbps")
    print(
        f"Concurrency @ {sample.healthy_latency_ms:.0f} ms (Little): "
        f"{math.ceil(res['healthy_concurrency']):,} in-flight requests"
    )
    print(
        f"Concurrency @ {sample.degraded_latency_ms:.0f} ms (10x lag): "
        f"{math.ceil(res['degraded_concurrency']):,} in-flight requests"
    )
    print(f"Daily Write Storage:         {res['daily_gib']:,.2f} GiB/day")
    print(
        f"{sample.retention_years}-Year Raw Storage:         "
        f"{res['total_tib']:,.2f} TiB ({res['total_tb_decimal']:,.2f} TB decimal)"
    )


if __name__ == "__main__":
    main()
