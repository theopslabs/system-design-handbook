# Module 01: Requirements Analysis, SLAs & Capacity Planning

> **Module ID:** `01-requirements`
> **Languages:** English | [မြန်မာ (Burmese)](README.my.md)
> **Status:** `In Review`
> **Prerequisites:** [Module 00: Fundamentals & Distributed Systems Core](../00-fundamentals/README.md)
> **Estimated Study Time:** `3–4 hours`

---

## 1. Overview and Learning Objectives

Most architecture failures begin long before a single service is coded or a database is provisioned—they happen when teams confuse vague product wishes (*"make it fast and always up"*) with concrete engineering contracts. Without explicit requirements and capacity bounds, engineers either over-engineer fragile multi-region systems for 100 QPS workloads or under-provision single-node databases that collapse under diurnal traffic spikes and multi-year data growth.

Building directly on the foundational queueing laws and estimation primitives in [Module 00](../00-fundamentals/README.md), this module translates business goals into quantitative **Functional Requirements**, **Non-Functional Requirements (NFRs)**, **SLIs/SLOs/SLAs**, **Error Budgets**, and **Multi-Tier Capacity Plans**. All canonical terms are maintained in the [Canonical Terminology Glossary](../_harness/glossary.md).

By the end of this module, you will be able to:
- Separate **Functional Requirements** (user workflows, APIs, data contracts) from **Non-Functional Requirements** (latency, availability, durability, consistency, security, cost).
- Define precise **SLIs**, **SLOs**, **SLAs**, and **Error Budgets**, including composite dependency availability math (`serial` vs. `parallel` redundancy).
- Design **multi-window error-budget burn-rate alerts** that detect outages early without drowning on-call engineers in alert fatigue.
- Build a **multi-tier capacity model** translating DAU and user actions into Edge QPS, Origin QPS, Cache RAM (`GiB`), DB Read/Write IOPS, Compute Pods, Bandwidth (`Mbps`), and 5-year replicated storage (`TiB`).
- Specify explicit **RPO** (Recovery Point Objective) and **RTO** (Recovery Time Objective) targets that directly drive replication and backup topology.

---

## 2. Core Concepts and Architecture Explanations

### 2.1 Functional vs. Non-Functional Requirements (NFRs)

Every system design—both in production RFCs and interviews—starts by pinning down two distinct requirement classes:

1. **Functional Requirements (What the system does):**
   - Core user journeys and actor roles (e.g., *create short link*, *redirect short link*, *view 30-day click analytics*).
   - API boundaries, payload schemas, idempotency keys, and explicit **out-of-scope** features so scope stays bounded.
   - Dominant **read-to-write ratio** (e.g., `100:1` for URL redirection vs. `1:5` for telemetry ingestion).

2. **Non-Functional Requirements (How well the system operates under stress):**
   - **Latency:** Target tail percentiles (`p95`, `p99`) separated by endpoint class (e.g., redirect `p99 < 25 ms`, analytics query `p99 < 500 ms`).
   - **Availability:** Percentage of good events over total valid events (`99.9%` vs. `99.99%`), plus planned maintenance policy.
   - **Durability & Data Loss Tolerance:** Annual durability target (e.g., `11 nines` for blob storage) paired with **RPO** (maximum tolerable data loss window, e.g., `RPO = 0` for payments vs. `RPO = 5 min` for logs) and **RTO** (maximum tolerable recovery time, e.g., `RTO < 60 s`).
   - **Consistency:** Exact consistency level required per entity ([Module 00](../00-fundamentals/README.md#24-distributed-consistency-models))—strong linearizability for balances vs. eventual consistency for view counts.
   - **Scalability, Security & Cost:** Peak burst factor, compliance boundaries (PII residency, GDPR retention), and target infrastructure cost per million requests.

---

### 2.2 SLIs, SLOs, SLAs, and Error Budgets

Precision in reliability engineering relies on separating measurement, internal target, and external contract:

- **SLI (Service Level Indicator):** A carefully defined quantitative ratio of good behavior to total valid behavior:
  ```text
  SLI = (Good Events / Valid Events) × 100%
  ```
  *Example:* Proportion of HTTP requests (excluding `4xx` client errors) returning `2xx`/`3xx` within `200 ms` at the load balancer.
- **SLO (Service Level Objective):** The internal reliability target (or range) for an SLI over a rolling compliance window (commonly 28 or 30 days), e.g., `99.95%` availability over 30 days.
- **SLA (Service Level Agreement):** A binding commercial/legal contract with customers specifying minimum guarantees and remedies (service credits, penalties) if breached. **Rule of thumb:** Always set your internal **SLO tighter than your external SLA** (e.g., `99.95%` SLO protecting a `99.9%` SLA) so teams trigger remediation before breaching customer contracts.

#### The Error Budget Formula
An SLO implicitly defines how much unreliability is permitted without halting feature velocity:

```text
Error Budget = 100% - SLO
```

Over a 30-day window (`30 × 86,400 = 2,592,000 seconds = 43,200 minutes`):
- `99.0%` (`1%` budget): `432 minutes` (`7.20 hours`) downtime / `10,000` bad requests per `1M`.
- `99.9%` (`0.1%` budget): `43.20 minutes` downtime / `1,000` bad requests per `1M`.
- `99.95%` (`0.05%` budget): `21.60 minutes` downtime / `500` bad requests per `1M`.
- `99.99%` (`0.01%` budget): `4.32 minutes` downtime / `100` bad requests per `1M`.
- `99.999%` (`0.001%` budget): `25.9 seconds` downtime / `10` bad requests per `1M`.

*Why `100%` is the wrong target:* Pursuing `100%` availability leaves zero error budget for deployments, hardware replacements, or chaos experiments, and drives exponential cost for negligible user benefit (often masked by the user's own cellular or Wi-Fi packet loss).

#### Composite Availability Math (Serial vs. Redundant Dependencies)
Adding hard synchronous dependencies multiplies failure risk:
- **Serial chain** of `N` independent required components:
  ```text
  A_total = A_1 × A_2 × ... × A_N
  ```
  Three services each at `99.95%` yield `0.9995^3 = 99.8501%`—already breaching a `99.9%` top-level SLO!
- **Parallel redundant peers** (active-active or automatic failover where either peer can serve the request):
  ```text
  A_redundant = 1 - (1 - A_1) × (1 - A_2)
  ```
  Two independent peers each at `99.9%` raise tier availability to `1 - (0.001)^2 = 99.9999%` (assuming independent failure domains and zero shared-fate failover bugs).

#### Error Budget Burn Rate
A **burn rate** measures how fast the error budget is being consumed relative to the steady-state sustainable rate (`burn rate = 1×` consumes `100%` of the budget in exactly 30 days):

```text
Burn Rate = Observed Error Ratio / (1 - SLO)
```
For a `99.9%` SLO (`0.1%` allowed error ratio), a `1.44%` error rate is a **`14.4×` burn rate**, exhausting `2%` of the entire 30-day budget (`14.4 × 1h / 720h = 2%`) in just **1 hour**. Multi-window burn-rate alerts (checking both a 1-hour window and a 5-minute confirmation window) catch sharp outages immediately while suppressing transient micro-blips.

---

### 2.3 Multi-Tier Capacity Planning Methodology

Moving beyond single-service estimates from [Module 00](../00-fundamentals/README.md#26-back-of-the-envelope-estimation-toolkit), real production sizing decomposes traffic across tiers because each layer filters or amplifies load differently:

1. **Product Volume -> Edge QPS:**
   ```text
   Daily Requests = DAU × Average Actions per User per Day
   Average Edge QPS = Daily Requests / 86,400
   Peak Edge QPS = Average Edge QPS × Peak Multiplier
   ```
   *Note on Diurnal & Regional Curves:* Single-timezone consumer apps often experience peak-to-average ratios of `2.5×–4×`; global 24-hour workloads flatten closer to `1.5×–2×`; live-event/flash-sale spikes can exceed `10×`.
2. **CDN & Edge Offload:**
   Static assets and cacheable `GET` responses served at the CDN never touch origin compute:
   ```text
   Origin QPS = Edge QPS × (1 - CDN Offload Ratio)
   ```
3. **Read/Write Split & Cache Hit Ratio:**
   ```text
   Origin Read QPS = Origin QPS × Read Ratio
   Origin Write QPS = Origin QPS × (1 - Read Ratio)
   DB Read QPS = Origin Read QPS × (1 - Cache Hit Ratio)
   ```
   Notice the leverage of caching: raising cache hit ratio from `90%` to `95%` cuts **database read QPS in half** (`10%` miss -> `5%` miss).
4. **Compute Pod Sizing (with Headroom):**
   Never size pods for `100%` CPU utilization (Little's Law and `M/M/1` queueing show tail latency spikes sharply above `70%`). Target `50%–65%` steady-state peak utilization and add `N + 1` or `N + 2` AZ failure headroom.
5. **Working-Set Memory (Cache Sizing):**
   Identify the **hot working set** (frequently `80/20` rule: `20%` of active keys drive `80%` of reads) plus `20%–30%` allocator/hash-table overhead.
6. **Persistent Storage Sizing (Multi-Year + Overhead):**
   Raw payload size dramatically underestimates disk requirements. Always multiply by:
   - **Index & metadata overhead** (commonly `1.2×–1.5×` for B-tree secondary indexes/WAL).
   - **Replication factor** (typically `3×` for primary + 2 replicas, or `3×` across AZs).
   - **Retention & compaction headroom** (keep disk utilization `< 70%–80%` for LSM compaction and filesystem performance).

---

### 2.4 API and Data Contract Modeling

Capacity and SLOs depend directly on API shape:
- **Payload Granularity:** Chatty fine-grained APIs inflate connection overhead and fan-out tail latency; coarse-grained or paginated (`cursor`-based, max `page_size`) endpoints bound response memory and egress `Mbps`.
- **Idempotency Contracts:** Write endpoints (`POST /payments`, `POST /orders`) require client-generated `Idempotency-Key` headers so retries under partial failures never duplicate mutations.
- **Growth & Archival Policies:** Defining TTL or cold-tier archival (e.g., move rows older than 90 days from NVMe OLTP DB to object storage) directly caps hot database storage cost.

---

## 3. Mermaid Architecture Diagrams

### 3.1 From Business Goals to Architecture Constraints

*Caption:* Engineering translation pipeline showing how business objectives split into functional contracts and quantitative NFRs/SLOs, which together determine the capacity model and force specific architectural primitives (caching, sharding, replication, queues). ([Standalone `.mmd` source](../../diagrams/01-requirements-to-architecture.mmd))

```mermaid
flowchart LR
    Biz["Business & Product Goals"] --> FR["Functional Requirements (Core APIs & User Flows)"]
    Biz --> NFR["Non-Functional Requirements (Latency, Availability, Durability, Cost)"]

    FR --> Contract["API & Data Contracts (Endpoints, Payloads, Read/Write Ratio)"]
    NFR --> SLO["SLIs, SLOs & Error Budgets (e.g., 99.95% Availability, p99 < 150 ms)"]

    Contract --> Cap["Capacity Model (Peak QPS, Bandwidth, Storage, Concurrency)"]
    SLO --> Cap

    Cap --> Arch["Architecture Decisions (Caching, Sharding, Replication, Async Queues)"]
    SLO --> Arch
```

### 3.2 Closed-Loop SLO and Error Budget Control Loop

*Caption:* Production telemetry feeds rolling 30-day SLI/SLO evaluation. Healthy error budget allows normal release velocity; rapid burn-rate spikes page on-call engineers immediately; exhausted budget triggers a release freeze until reliability work restores margin. ([Standalone `.mmd` source](../../diagrams/01-slo-error-budget-loop.mmd))

```mermaid
flowchart TD
    Traffic["Live Production Requests"] --> Telemetry["Collect SLIs (Good Events / Valid Events)"]
    Telemetry --> Eval["Evaluate Rolling 30-Day SLO Window"]
    Eval --> Budget{"Error Budget Remaining > 0?"}

    Budget -->|"Yes (Budget Healthy)"| Ship["Allow Normal Feature Releases & Chaos Drills"]
    Budget -->|"Fast Burn Alert (e.g., 2% Budget in 1h)"| Page["Page On-Call Engineer Immediately"]
    Budget -->|"No (Budget Exhausted)"| Freeze["Freeze Non-Critical Releases; Prioritize Reliability Work"]

    Freeze --> Postmortem["Blameless Postmortem & Remediation"]
    Postmortem --> Traffic
    Ship --> Traffic
```

### 3.3 Multi-Tier Traffic Filtering and Capacity Breakdown

*Caption:* Illustrative traffic cascade showing how `10,000` Peak Edge QPS reduces via `40%` CDN offload (`6,000` Origin QPS), splits into `85%` reads and `15%` writes, and leverages a `90%` cache hit ratio so read replicas absorb only `510` QPS while the primary handles `900` Write QPS. ([Standalone `.mmd` source](../../diagrams/01-capacity-tier-breakdown.mmd))

```mermaid
flowchart LR
    Edge["Edge Traffic (10,000 Peak QPS)"] -->|"CDN Static/Cache Offload (40%)"| CDN["CDN Edge Cache (4,000 QPS)"]
    Edge -->|"Origin Traffic (6,000 Peak QPS)"| LB["L7 Load Balancer & API Pods"]

    LB -->|"85% Reads (5,100 QPS)"| Cache["Distributed Cache (90% Hit Ratio)"]
    Cache -->|"90% Cache Hits (4,590 QPS)"| Hit["Fast In-Memory Reply"]
    Cache -->|"10% Cache Misses (510 QPS)"| ReadDB["Read Replicas (510 QPS)"]

    LB -->|"15% Writes (900 QPS)"| PrimaryDB["Primary DB Cluster (900 Write QPS)"]
    PrimaryDB -->|"Replication Factor 3x + Indexes"| Storage["5-Year Total Replicated Storage"]
```

---

## 4. Real-World Engineering Scenarios

### Scenario 1: The "Four-Nines" Dependency Trap
- **Context:** A product team commits to a `99.99%` (`4.32 min/month` downtime) customer-facing SLA for a new Checkout API. During architecture review, they chain 4 synchronous internal microservices on the critical path: Auth (`99.95%`), Pricing (`99.95%`), Inventory (`99.95%`), and Tax (`99.95%`), plus an external payment gateway (`99.9%`).
- **Failure Mode:** Composite serial availability is `0.9995^4 × 0.999 ≈ 99.70%` (`~2.16 hours/month` expected outage)—30× worse than the promised `99.99%` SLA! Every routine deploy or transient dependency blip blows through the monthly budget.
- **Remediation:** Decouple non-critical steps asynchronously, cache/fallback tax & pricing rules locally with bounded staleness, add multi-PSP active failover for payments, and align the external SLA (`99.9%`) safely below the measured composite SLO (`99.95%`).

### Scenario 2: Unbudgeted Storage Explosion on an Audit Log Pipeline
- **Context:** An engineering team estimates storage for a `500 writes/sec` API by multiplying `500 × 86,400 × 365 × 500 bytes ≈ 7.9 TB/year` and provisions a single `10 TB` primary SSD volume.
- **Failure Mode:** Within 4 months, disk hits `85%` and crashes. They omitted: (a) 3 secondary B-Tree indexes (`+60%` overhead), (b) write-ahead log (WAL) retention & daily snapshots, (c) `3×` cross-AZ replication footprint (`3 × 1.6 = 4.8×` multiplier), and (d) `2.5×` YoY customer growth. Real footprint is `~38 TB/year` before growth.
- **Remediation:** Always model raw payload × index overhead × replication factor × compaction headroom, and enforce time-based partitioning + cold object-storage archival ([Module 07](../07-scalability/)).

### Scenario 3: Alert Fatigue Fixed via Multi-Window Error-Budget Burn Rates
- **Context:** An API team configures a naive alert: *"Page on-call whenever 5-minute 5xx rate exceeds 0.1%."* During normal traffic fluctuations and brief GC pauses, on-call receives 18 wake-up pages per week—almost none representing real SLO risk—leading engineers to mute alerts.
- **Failure Mode:** When a real slow-burn memory leak raises 5xx errors steadily to `0.5%` over 4 days, engineers ignore the noisy channel until 100% of the monthly error budget is burned.
- **Remediation:** Replace static 5xx thresholds with Google SRE-style **multi-window burn-rate alerts**: page only when *both* the 1-hour and 5-minute windows burn at `>= 14.4×` (`2%` monthly budget in 1h), and route slow `1×` burns to a daily ticket queue.

---

## 5. Design Decisions and Trade-Offs

### Trade-Off Matrix 1: Availability Target vs. Cost & Complexity

| Target Availability | Monthly Downtime Budget | Typical Architecture Requirement | Operational & Financial Cost |
| :--- | :--- | :--- | :--- |
| **`99.0%` (Two 9s)** | `7.20 hours` | Single VM/container + nightly DB snapshots | Lowest; acceptable for internal batch tools or dev environments |
| **`99.9%` (Three 9s)** | `43.20 min` | Multi-instance stateless compute + Primary/Standby DB in 1–2 AZs | Low-moderate; automated health checks and fast DB failover needed |
| **`99.95%` (Three-and-a-half 9s)** | `21.60 min` | Multi-AZ active-active compute + automated multi-AZ DB failover + canary deploys | Moderate; requires zero-downtime schema migrations and strict CI/CD rollbacks |
| **`99.99%` (Four 9s)** | `4.32 min` | Multi-AZ zero-downtime + regional isolation / graceful degradation + burn-rate alerting | High; zero manual intervention tolerances for common failures |
| **`99.999%` (Five 9s)** | `25.9 sec` | Multi-region active-active, edge routing failover, formal chaos testing, hardware diversity | Very high; multi-region consistency conflicts and 3×+ infra spend |

### Trade-Off Matrix 2: RPO vs. RTO Continuity Targets

| Continuity Tier | RPO (Data Loss) | RTO (Recovery Time) | Typical Mechanism | Cost / Latency Impact |
| :--- | :--- | :--- | :--- | :--- |
| **Cold Backup / Restore** | Hours (`1–24 h`) | Hours (`2–12 h`) | Scheduled snapshots to object storage | Lowest cost; zero runtime write penalty |
| **Warm Standby (Async Replica)** | Seconds (`1–60 s`) | Minutes (`1–15 min`) | Cross-AZ/region async streaming replication + DNS/VIP promotion | Moderate cost; no sync WAN write penalty |
| **Active-Active Zero-Loss** | `0` (Zero committed loss) | Seconds (`< 30 s`) | Synchronous quorum replication (Raft/Paxos across AZs/regions) | Highest cost; synchronous network RTT added to every write |

---

## 6. Technology Comparisons

### Approaches to Traffic & Capacity Estimation vs. SLO Implementation

| Mechanism / Tool Class | Representative Tools | Primary Purpose | Strengths | Limitations / Pitfalls |
| :--- | :--- | :--- | :--- | :--- |
| **SLI / SLO & Burn-Rate Engines** | Prometheus + Sloth / Pyrra, Datadog SLOs, Google Cloud Monitoring | Evaluate rolling SLO compliance and trigger burn-rate alerts | Standardized multi-window burn math; eliminates static threshold noise | Poorly filtered SLIs (e.g., counting `4xx` user typos or healthchecks) distort burn rates |
| **Load & Stress Testing** | `k6`, Locust, Gatling, Vegeta | Empirically measure `pod_max_qps` and `p99` knee curves before launch | Validates Little's Law concurrency limits and GC/DB pool bottlenecks in staging | Synthetic uniform traffic can miss production cache key skew (Zipf distribution) |
| **API Contract & Rate Specs** | OpenAPI 3.1, Protobuf / gRPC schemas | Enforce payload sizes, pagination bounds, and idempotency headers | Prevents unbounded response sizes and breaking schema drift early | Requires strict CI linting and backward-compatibility discipline |
| **Automated Autoscaling** | Kubernetes HPA/VPA, AWS Auto Scaling | Dynamically match compute pods to diurnal QPS curves | Cuts idle off-peak compute spend by `40%–60%` | Pod startup / cold-cache warmup lag (`30–120 s`) cannot absorb instant flash spikes alone |

---

## 7. Best Practices and Anti-Patterns

### Production Best Practices
- **Anchor every NFR to a percentile and denominator:** Write *"Search API `p99 < 150 ms` for valid `2xx`/`3xx` queries up to `6,000` origin QPS"* rather than *"Search must be fast."*
- **Separate read/write paths in capacity spreadsheets:** Never average read and write IOPS—writes drive replication, locking, compaction, and WAL throughput, whereas reads scale via caching and replicas.
- **Model peak-to-average AND hot-key skew:** Account for diurnal `3×` bursts and assume `20%` of keys drive `80%` of accesses when sizing cache memory and shard limits.
- **Keep internal SLOs stricter than external SLAs:** Maintain a safety buffer (e.g., `99.95%` SLO for a `99.9%` SLA) and enforce clear error-budget policies (release freezes when budget hits zero).
- **Define RPO/RTO per data domain, not globally:** Financial ledger records need `RPO = 0`; clickstream analytics may tolerate `RPO = 5 min` at 10× lower cost.

### Common Anti-Patterns
- **Copy-Pasting "99.99%" Without Composite Math:** Promising four-nines availability while depending synchronously on lower-availability third-party APIs guarantees SLA breaches.
- **Sizing Compute at 100% Utilization:** Provisioning `10` pods when each maxes out at `1/10th` of peak QPS leaves zero headroom for rolling deploys, AZ loss, or `M/M/1` queueing latency spikes.
- **Forgetting Index, Replication, and Compaction Multipliers:** Computing 5-year storage using raw JSON/row byte size underestimates real disk needs by `3×–6×`.
- **Ignoring Delete/Archival Lifecycle in Requirements:** Assuming data grows forever without retention/TTL requirements leads to unbounded table scans and exploding storage bills.

---

## 8. Hands-On Examples

Both scripts below run with pure Python 3 standard library from the repository root.

### Example 1: Error Budgets, Composite Availability & SRE Burn Rates
File: [docs/01-requirements/examples/slo_error_budget.py](examples/slo_error_budget.py)

Computes 30-day and 1-year downtime allowances, bad-request budgets over 500M monthly requests, serial vs. redundant composite availability, and Google SRE multi-window burn-rate thresholds.

Run command:
```bash
python3 docs/01-requirements/examples/slo_error_budget.py
```

Observed output:
```text
Illustrative Error Budget Table (30-Day Window, 500M Monthly Requests)
------------------------------------------------------------------------------
SLO Target   Error Budget   30d Downtime    1y Downtime       Bad Reqs / 30d
------------------------------------------------------------------------------
99.000     % 1.000        % 7.20 hrs        3.65 days              5,000,000
99.900     % 0.100        % 43.20 min       8.76 hrs                 500,000
99.950     % 0.050        % 21.60 min       4.38 hrs                 250,000
99.990     % 0.010        % 4.32 min        52.56 min                 50,000
99.999     % 0.001        % 25.9 sec        5.26 min                   5,000

Composite Availability Examples
------------------------------------------------------------------------------
3 Serial Dependencies @ 99.95% each:           99.8501%
2 Redundant Active-Active Peers @ 99.9% each:  99.9999%
Gateway (99.95%) + Redundant Tier (99.9999%):  99.9499%

Google SRE Multi-Window Burn-Rate Thresholds (30-Day SLO = 99.9%)
------------------------------------------------------------------------------
Page    | Window:    1h | Budget Share:  2.0% | Burn Rate:  14.4x | Error Ratio Threshold: 1.44%
Page    | Window:    6h | Budget Share:  5.0% | Burn Rate:   6.0x | Error Ratio Threshold: 0.60%
Ticket  | Window:   72h | Budget Share: 10.0% | Burn Rate:   1.0x | Error Ratio Threshold: 0.10%
```

### Example 2: Multi-Tier Capacity Planner (DAU -> Pods, Cache RAM & Storage)
File: [docs/01-requirements/examples/capacity_planner.py](examples/capacity_planner.py)

Models a SaaS content platform (`5M` DAU, `48` requests/user/day, `3.6×` peak multiplier, `40%` CDN offload, `85:15` read/write split, `90%` cache hit ratio, `60%` target pod CPU utilization, `20M` hot cache items, and `3×` replication with `1.3×` index overhead over 5 years).

Run command:
```bash
python3 docs/01-requirements/examples/capacity_planner.py
```

Observed output:
```text
Multi-Tier SaaS Content Platform (Illustrative Estimation)
========================================================================
Daily Requests (5M DAU x 48):   240,000,000
Average Edge QPS:               2,777.8 req/s
Peak Edge QPS (3.6x):           10,000.0 req/s
Origin Peak QPS (after 40% CDN):6,000.0 req/s
  - Origin Read QPS (85%):      5,100.0 req/s
  - Cache Hits (90%):           4,590.0 req/s
  - DB Read Replicas (10%):     510.0 req/s
  - Primary DB Write QPS (15%): 900.0 req/s
App Compute Pods (60% target):  25 pods
Cache Memory (20M items +25%):  23.84 GiB
Edge / Origin Egress Bandwidth: 327.68 Mbps / 196.61 Mbps
5-Year Storage (Raw -> 3x+Idx): 27.53 TiB -> 107.38 TiB
```

---

## 9. Practical Exercises

### Exercise 1: Composite Availability & Error Budget Design (Calculation)
A fintech payment API promises a `99.95%` external SLA. Its synchronous request path crosses:
- API Gateway (`99.99%`)
- Fraud Scoring Service (`99.95%`)
- Ledger Database (`99.99%`)
- External Card Processor (`99.90%`)
1. Calculate the composite availability if all four dependencies are strictly required in series. Does it meet the `99.95%` SLA?
2. Suppose you add an automatic secondary Card Processor (`99.90%`) in active-active parallel failover and make Fraud Scoring gracefully degrade to local rule checks (`99.999%` effective availability). Recompute the composite availability.
3. For a `99.95%` internal SLO over 30 days, how many minutes of total downtime budget remain, and at what 5xx error ratio does a 1-hour `14.4×` burn-rate page fire?

<details>
<summary><strong>Reference Solution & Discussion (Exercise 1)</strong></summary>

1. **Serial Composite Availability:**
   `0.9999 × 0.9995 × 0.9999 × 0.9990 = 0.998301` (`99.8301%`).
   **Result:** Fails the `99.95%` SLA (expects `~73.4 minutes` downtime/month vs. `21.6 minutes` allowed).
2. **With Parallel Redundancy & Graceful Degradation:**
   - Redundant Card Processors: `1 - (1 - 0.9990)^2 = 0.999999` (`99.9999%`).
   - New serial product: `0.9999 × 0.99999 × 0.9999 × 0.999999 ≈ 0.999789` (`99.9789%`).
   **Result:** Meets and safely exceeds the `99.95%` SLA.
3. **30-Day Budget & Burn-Rate Threshold:**
   - Allowed downtime: `43,200 min × 0.0005 = 21.60 minutes/month`.
   - `14.4×` burn rate threshold: `14.4 × 0.0005 = 0.0072` (**`0.72%` observed error ratio** sustained over the 1h + 5m alert windows).

</details>

### Exercise 2: Multi-Tier Capacity Sizing Under Cache Failure (Capacity Modeling)
A social bookmarking platform has `2M` DAU averaging `43.2` requests/user/day, a `3×` peak multiplier, no CDN for dynamic API calls (`0%` offload), an `80:20` read/write ratio, and a `95%` cache hit ratio. Each app pod handles `500` QPS max (`50%` utilization target). Each read DB replica safely handles `400` QPS.
1. Compute Average QPS, Peak QPS, Read QPS, Write QPS, and steady-state DB Read QPS.
2. How many app pods are required?
3. If the cache cluster restarts cold (`0%` cache hit ratio for 3 minutes), what DB Read QPS hits the read replicas, and how does that compare to steady-state?

<details>
<summary><strong>Reference Solution & Discussion (Exercise 2)</strong></summary>

*Illustrative Estimation:*
1. **QPS Breakdown:**
   - Daily requests: `2,000,000 × 43.2 = 86,400,000`.
   - Average QPS: `86,400,000 / 86,400 = 1,000 req/s`.
   - Peak QPS (`3×`): `3,000 req/s`.
   - Read QPS (`80%`): `2,400 req/s`; Write QPS (`20%`): `600 req/s`.
   - Steady-state DB Read QPS (`5%` miss): `2,400 × 0.05 = 120 req/s` (fits easily on `1–2` replicas for HA).
2. **App Compute Pods:**
   Effective pod capacity = `500 × 0.50 = 250 req/s`.
   Pods required = `3,000 / 250 = 12 pods` (plus `1–2` pods for AZ failure margin).
3. **Cold Cache Shock (`0%` Hit Ratio):**
   DB Read QPS spikes from `120 req/s` to **`2,400 req/s` (a 20× surge)**—requiring `2,400 / 400 = 6` read replicas just to survive a cache wipe, or request coalescing + rate limiting ([Module 05](../05-caching/)).

</details>

### Exercise 3: Writing Production-Grade NFRs for a File Upload Service (Requirements Spec)
Rewrite these three vague stakeholder requests into verifiable engineering requirements (specifying SLI, target, denominator, RPO/RTO, or constraints):
1. *"Users should be able to upload videos quickly."*
2. *"Never lose uploaded user files."*
3. *"Keep our monthly cloud database bill predictable."*

<details>
<summary><strong>Reference Solution & Discussion (Exercise 3)</strong></summary>

1. **Upload Performance:** *"Control-plane upload initiation (`POST /uploads` returning a pre-signed chunk URL) shall achieve `p99 < 150 ms` measured at the L7 gateway up to `2,000` peak QPS; direct-to-object-storage chunked uploads shall support resumable `5–16 MiB` parts over TLS."*
2. **Durability & Recovery:** *"Once `POST /uploads/{id}/complete` returns `200 OK`, video blobs are persisted across `>= 3` AZs targeting `99.999999999%` annual durability (`RPO = 0` for committed metadata via synchronous multi-AZ replication; `RTO < 5 minutes` for control-plane regional failover)."*
3. **Cost Predictability:** *"Raw metadata storage is bounded via a 3-year retention TTL/archival rule, pagination is capped at `page_size <= 100`, and CDN origin-shielding targets `>= 85%` bandwidth offload for video playback."*

</details>

---

## 10. System Design Interview Questions

1. **"Before drawing boxes, what are the first 5 questions you ask to nail down requirements and capacity?"**
   - *Key Answer Points:* (1) Core user actions and explicit out-of-scope features; (2) Scale (DAU, peak QPS, read/write ratio); (3) Latency & availability SLOs (`p99` target, `99.9%` vs. `99.99%`); (4) Consistency & durability tolerance (`RPO/RTO`, strong vs. eventual per entity); (5) Payload size, media/blob needs, and retention window.

2. **"Why shouldn't internal engineering SLOs equal the external customer SLA?"**
   - *Key Answer Points:* Zero safety margin means any anomaly that trips your internal alert has already breached your legal/financial SLA. Setting the internal SLO tighter (e.g., `99.95%` SLO vs. `99.9%` SLA) gives engineering time to react, freeze releases, and preserve customer trust before paying SLA credits.

3. **"Walk me through estimating storage for 5 years. What hidden multipliers do candidates usually forget?"**
   - *Key Answer Points:* Candidates often compute `writes/day × payload_bytes × 365 × 5` and stop. Production storage requires accounting for: (a) **replication factor (`3×`)**, (b) **index & metadata overhead (`1.2×–1.5×`)**, (c) **WAL/snapshot/backup retention**, (d) **filesystem/compaction headroom (`~20–30%` free space)**, and (e) **YoY traffic growth** or TTL archival rules.

4. **"Your system has a `99.9%` availability SLO. Explain Error Budgets and how they resolve the conflict between product teams and SREs."**
   - *Key Answer Points:* Error budget (`0.1%` = `43.2 min/30d`) turns reliability into a shared quantitative currency. When budget remains, product teams ship fast and run chaos experiments; when budget hits zero, releases freeze (except P0 fixes/reliability work) until stability recovers. Both teams align on objective numbers rather than politics.

5. **"Why does sizing compute pods for 100% CPU utilization cause `p99` outages even if QPS stays flat?"**
   - *Key Answer Points:* Connect [Module 00](../00-fundamentals/README.md)'s `M/M/1` queueing (`W ∝ 1/(1 - ρ)`) with capacity planning: above ~`70%` utilization, small arrival bursts or GC pauses drive exponential queue buildup; plus real clusters lose `1` AZ or `1–2` pods during rolling deployments, requiring `50%–65%` target utilization headroom.

---

## 11. Official References and Further Reading

1. **Google SRE Book — Service Level Objectives (Ch. 4) & Embracing Risk (Ch. 3):** Betsy Beyer et al. — https://sre.google/sre-book/service-level-objectives/
2. **Google SRE Workbook — Implementing SLOs & Alerting on SLOs (Burn-Rate Math):** Betsy Beyer et al. — https://sre.google/workbook/alerting-on-slos/
3. **AWS Well-Architected Framework — Reliability Pillar (RPO, RTO, Workload Planning):** Amazon Web Services — https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/welcome.html
4. **Google Cloud Architecture Framework — Reliability & Capacity Planning:** Google Cloud — https://cloud.google.com/architecture/framework/reliability
5. **AWS Builders' Library — Availability and Beyond (Dependencies & Redundancy Math):** Amazon Web Services — https://aws.amazon.com/builders-library/
6. **NIST SP 800-34 Rev. 1 — Contingency Planning Guide (RPO & RTO Definitions):** National Institute of Standards and Technology — https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final
