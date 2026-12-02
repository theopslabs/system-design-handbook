#!/usr/bin/env python3
"""Multi-tier capacity planner translating product metrics into infra sizing.

All numbers are illustrative estimations showing explicit units and derivations.
"""

from __future__ import annotations

from dataclasses import dataclass
import math


SECONDS_PER_DAY = 86_400
BYTES_PER_GIB = 1024 ** 3
BYTES_PER_TIB = 1024 ** 4


@dataclass(frozen=True)
class ProductSpec:
    """Product traffic, caching, compute, and storage assumptions."""

    name: str
    dau: int
    requests_per_user_per_day: float
    peak_multiplier: float
    cdn_offload_ratio: float
    read_ratio: float
    cache_hit_ratio: float
    avg_response_bytes: int
    pod_max_qps: int
    target_cpu_utilization: float
    hot_dataset_items: int
    cache_entry_bytes: int
    raw_write_bytes: int
    index_overhead_multiplier: float
    replication_factor: int
    retention_years: int


def plan_capacity(spec: ProductSpec) -> dict[str, float]:
    """Compute multi-tier QPS, pods, cache RAM, bandwidth, and replicated storage."""
    daily_requests = spec.dau * spec.requests_per_user_per_day
    avg_edge_qps = daily_requests / SECONDS_PER_DAY
    peak_edge_qps = avg_edge_qps * spec.peak_multiplier

    origin_peak_qps = peak_edge_qps * (1.0 - spec.cdn_offload_ratio)
    read_peak_qps = origin_peak_qps * spec.read_ratio
    write_peak_qps = origin_peak_qps * (1.0 - spec.read_ratio)

    cache_hit_qps = read_peak_qps * spec.cache_hit_ratio
    db_read_qps = read_peak_qps * (1.0 - spec.cache_hit_ratio)

    # Pod sizing respects target utilization headroom (e.g., 60% max steady-state)
    effective_pod_qps = spec.pod_max_qps * spec.target_cpu_utilization
    required_pods = math.ceil(origin_peak_qps / effective_pod_qps)

    # Cache memory for hot working set (+25% fragmentation/metadata overhead)
    cache_ram_gib = (spec.hot_dataset_items * spec.cache_entry_bytes * 1.25) / BYTES_PER_GIB

    # Network egress (decimal Mbps at edge and origin)
    edge_egress_mbps = (peak_edge_qps * spec.avg_response_bytes * 8) / 1_000_000
    origin_egress_mbps = (origin_peak_qps * spec.avg_response_bytes * 8) / 1_000_000

    # Persistent storage across retention_years with indexes and replication
    daily_origin_writes = daily_requests * (1.0 - spec.cdn_offload_ratio) * (1.0 - spec.read_ratio)
    raw_bytes_total = daily_origin_writes * spec.raw_write_bytes * 365 * spec.retention_years
    replicated_bytes_total = (
        raw_bytes_total * spec.index_overhead_multiplier * spec.replication_factor
    )

    return {
        "daily_requests": daily_requests,
        "avg_edge_qps": avg_edge_qps,
        "peak_edge_qps": peak_edge_qps,
        "origin_peak_qps": origin_peak_qps,
        "read_peak_qps": read_peak_qps,
        "write_peak_qps": write_peak_qps,
        "cache_hit_qps": cache_hit_qps,
        "db_read_qps": db_read_qps,
        "required_pods": float(required_pods),
        "cache_ram_gib": cache_ram_gib,
        "edge_egress_mbps": edge_egress_mbps,
        "origin_egress_mbps": origin_egress_mbps,
        "raw_tib": raw_bytes_total / BYTES_PER_TIB,
        "replicated_tib": replicated_bytes_total / BYTES_PER_TIB,
    }


def main() -> None:
    spec = ProductSpec(
        name="Multi-Tier SaaS Content Platform (Illustrative Estimation)",
        dau=5_000_000,
        requests_per_user_per_day=48.0,
        peak_multiplier=3.6,
        cdn_offload_ratio=0.40,
        read_ratio=0.85,
        cache_hit_ratio=0.90,
        avg_response_bytes=4_096,
        pod_max_qps=400,
        target_cpu_utilization=0.60,
        hot_dataset_items=20_000_000,
        cache_entry_bytes=1_024,
        raw_write_bytes=768,
        index_overhead_multiplier=1.30,
        replication_factor=3,
        retention_years=5,
    )
    out = plan_capacity(spec)

    print(spec.name)
    print("=" * 72)
    print(f"Daily Requests (5M DAU x 48):   {out['daily_requests']:,.0f}")
    print(f"Average Edge QPS:               {out['avg_edge_qps']:,.1f} req/s")
    print(f"Peak Edge QPS (3.6x):           {out['peak_edge_qps']:,.1f} req/s")
    print(f"Origin Peak QPS (after 40% CDN):{out['origin_peak_qps']:,.1f} req/s")
    print(f"  - Origin Read QPS (85%):      {out['read_peak_qps']:,.1f} req/s")
    print(f"  - Cache Hits (90%):           {out['cache_hit_qps']:,.1f} req/s")
    print(f"  - DB Read Replicas (10%):     {out['db_read_qps']:,.1f} req/s")
    print(f"  - Primary DB Write QPS (15%): {out['write_peak_qps']:,.1f} req/s")
    print(f"App Compute Pods (60% target):  {int(out['required_pods'])} pods")
    print(f"Cache Memory (20M items +25%):  {out['cache_ram_gib']:,.2f} GiB")
    print(f"Edge / Origin Egress Bandwidth: {out['edge_egress_mbps']:,.2f} Mbps / {out['origin_egress_mbps']:,.2f} Mbps")
    print(
        f"5-Year Storage (Raw -> 3x+Idx): {out['raw_tib']:,.2f} TiB -> {out['replicated_tib']:,.2f} TiB"
    )


if __name__ == "__main__":
    main()
