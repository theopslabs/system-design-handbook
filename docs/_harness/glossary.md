# Canonical Terminology Glossary

Every module must use the definitions below consistently. When introducing a new foundational term in a module, add its canonical definition here and link back to the defining module.

| Term | Canonical Definition | Defining Module |
| :--- | :--- | :--- |
| **Amdahl's Law** | Formula bounding parallel speedup (`S(s) = 1 / ((1 - p) + p / s)`), showing that the serial fraction `(1 - p)` limits maximum scale-out regardless of worker count. | `00-fundamentals` |
| **Availability** | Percentage of time or successful requests over total requests that a system remains operational according to its SLO (`Uptime / (Uptime + Downtime)` or `Good Requests / Total Requests`). | `00-fundamentals` / `01-requirements` |
| **Backpressure** | Mechanism by which an overloaded downstream consumer signals or throttles an upstream producer to prevent unbounded queue growth and cascading failure. | `06-messaging` |
| **CAP Theorem** | In a distributed data store experiencing a network partition (`P`), the system must choose between returning consistent/linearizable responses (`C`) or remaining available (`A`) for non-failing nodes. | `00-fundamentals` |
| **Clock Skew** | Instantaneous difference in time readings between physical clocks on separate nodes due to quartz drift (`ppm`) or NTP jumps, making raw wall-clock timestamps unsafe for strict ordering. | `00-fundamentals` |
| **Consistency (Strong / Linearizable)** | Every read returns the value of the most recent completed write (or an error), behaving as if there were a single atomic copy of the data. | `00-fundamentals` |
| **Consistency (Eventual)** | Given no new updates, all replicas eventually converge to the same value; reads may temporarily observe stale data. | `00-fundamentals` |
| **Error Budget** | Maximum permissible unreliability (`100% - SLO`) over a rolling compliance window before halting non-critical releases to prioritize reliability work. | `01-requirements` |
| **Error Budget Burn Rate** | Ratio of observed error rate to the SLO's allowed error rate (`Observed Error Ratio / (1 - SLO)`); `1×` consumes the entire budget evenly across the SLO window. | `01-requirements` |
| **Functional Requirement** | Specification of what a system must do—core user journeys, API endpoints, data schemas, and explicit out-of-scope boundaries. | `01-requirements` |
| **Hedged Request** | Tail-latency mitigation where a caller dispatches a duplicate idempotent read to another replica if the primary request exceeds a short threshold (e.g., `p95`), accepting whichever completes first. | `00-fundamentals` |
| **Idempotency** | Property of an operation where executing it multiple times with the same key/input produces the same system state as executing it once. | `06-messaging` |
| **Latency** | Time elapsed between a request being sent and its response being received (measured across percentiles such as `p50`, `p95`, `p99`, `p99.9`). | `00-fundamentals` |
| **Little's Law** | Queueing theorem (`L = λ × W`) relating average in-flight concurrency (`L`), arrival rate (`λ`), and average latency (`W`) in any stable system. | `00-fundamentals` |
| **Non-Functional Requirement (NFR)** | Quantitative constraint on how a system operates under load or failure, covering latency, availability, durability, consistency, security, and cost. | `01-requirements` |
| **PACELC Theorem** | Extension of CAP stating that if there is a Partition (`P`), trade off Availability (`A`) vs. Consistency (`C`); Else (`E`), trade off Latency (`L`) vs. Consistency (`C`). | `00-fundamentals` |
| **Partial Failure** | Failure condition unique to distributed systems where some nodes or network links fail or stall while others continue operating, creating ambiguity between slow and crashed peers. | `00-fundamentals` |
| **Partitioning (Sharding)** | Splitting a logical dataset horizontally across multiple independent storage nodes/shards, typically by a partition key. | `04-databases` / `07-scalability` |
| **Replication** | Maintaining multiple copies of the same data on different nodes/zones to improve durability, fault tolerance, and read scalability. | `04-databases` |
| **RPO (Recovery Point Objective)** | Maximum tolerable duration or volume of data loss following a failure (e.g., `RPO = 0` requires synchronous replication). | `01-requirements` |
| **RTO (Recovery Time Objective)** | Maximum tolerable elapsed time from service disruption until normal operation is restored. | `01-requirements` |
| **SLA (Service Level Agreement)** | Explicit business/legal contract specifying minimum SLO guarantees and financial or operational consequences if violated. | `01-requirements` |
| **SLI (Service Level Indicator)** | Quantitative measurement of a service behavior (e.g., request latency `p99`, HTTP 5xx error ratio). | `01-requirements` |
| **SLO (Service Level Objective)** | Target reliability threshold or range for an SLI over a rolling window (e.g., `99.9%` of requests `< 200 ms` over 30 days). | `01-requirements` |
| **Tail Latency** | High-percentile response times (`p95`, `p99`, `p99.9`) representing the slowest fraction of requests that dominate user experience in fan-out architectures. | `00-fundamentals` |
| **Throughput** | Rate of work completed per unit time (e.g., requests per second `RPS`, queries per second `QPS`, or bytes/sec). | `00-fundamentals` |
| **Universal Scalability Law (USL)** | Capacity model extending Amdahl's Law with contention (`α`) and cross-node coherency (`β`) penalties (`C(N) = N / (1 + α(N-1) + β N(N-1))`), explaining retrograde scaling. | `00-fundamentals` |
