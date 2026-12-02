# System Design Handbook

A comprehensive, production-oriented **System Design Handbook** engineered with an **AI Harness Engineering** workflow. Designed for software engineers building scalable, resilient distributed systems in production and preparing for senior/staff-level system design interviews.

---

## How This Handbook Is Engineered

This repository treats technical writing like software engineering:
- **Governance & Standards:** Defined in [AGENTS.md](AGENTS.md).
- **Discovery & Harness Architecture:** Documented in [docs/_harness/architecture-and-requirements.md](docs/_harness/architecture-and-requirements.md).
- **Canonical Terminology:** Maintained in [docs/_harness/glossary.md](docs/_harness/glossary.md) so definitions never drift across modules.
- **Module Contract:** Every module follows the 11-section blueprint in [docs/_harness/module-template.md](docs/_harness/module-template.md).
- **Automated Quality Gates:** Enforced via [docs/_harness/validate_handbook.py](docs/_harness/validate_handbook.py).
- **Module-by-Module Progress:** Tracked in [PROGRESS.md](PROGRESS.md).

---

## Table of Contents & Module Roadmap

| Order | Module | Directory | Scope (Fundamentals to Advanced) |
| :--- | :--- | :--- | :--- |
| `00` | **Fundamentals & Distributed Systems Core** | [docs/00-fundamentals/](docs/00-fundamentals/) | Latency vs. throughput, Amdahl's & Little's Law, CAP/PACELC, consistency models, network/node failure modes, back-of-the-envelope math |
| `01` | **Requirements Analysis, SLAs & Capacity Planning** | [docs/01-requirements/](docs/01-requirements/) | Functional vs. non-functional requirements, SLIs/SLOs/SLAs, error budgets, QPS/bandwidth/storage modeling, API & data contract design |
| `02` | **Architecture Patterns & System Decomposition** | [docs/02-architecture-patterns/](docs/02-architecture-patterns/) | Layered/hexagonal architecture, monolith vs. modular monolith vs. microservices, event-driven architecture, CQRS, Event Sourcing, Saga, BFF, Strangler Fig |
| `03` | **Networking, Protocols & Edge Delivery** | [docs/03-networking/](docs/03-networking/) | DNS, Anycast, TCP/UDP/QUIC, HTTP/1.1/2/3, gRPC, WebSockets, SSE, TLS, CDNs, reverse proxies, L4/L7 load balancing, API Gateways |
| `04` | **Databases, Storage Engines & Data Modeling** | [docs/04-databases/](docs/04-databases/) | B-Trees vs. LSM-Trees, ACID, MVCC, isolation levels, indexing, SQL vs. NoSQL families, sharding/partitioning, replication, Raft/Paxos consensus |
| `05` | **Caching Strategies & Distributed Caches** | [docs/05-caching/](docs/05-caching/) | Cache-aside, read/write-through, write-behind, eviction policies, Redis/Memcached internals, invalidation, thundering herd/stampede, hot keys |
| `06` | **Messaging, Event Streaming & Async Workflows** | [docs/06-messaging/](docs/06-messaging/) | Queues vs. event logs, Kafka/RabbitMQ/SQS, delivery guarantees, ordering, idempotency, Outbox pattern, DLQs, backpressure |
| `07` | **Scalability, Partitioning & Compute Scaling** | [docs/07-scalability/](docs/07-scalability/) | Vertical vs. horizontal scaling, statelessness, consistent hashing, auto-scaling, read replicas, multi-region active-active/passive, data pipelines |
| `08` | **Reliability, Fault Tolerance & Resilience** | [docs/08-reliability/](docs/08-reliability/) | Timeouts, retries with exponential backoff & jitter, circuit breakers, bulkheads, distributed rate limiting, load shedding, chaos engineering, DR/RPO/RTO |
| `09` | **Security, Identity & Compliance** | [docs/09-security/](docs/09-security/) | AuthN vs. AuthZ, OAuth 2.0/OIDC/JWT, RBAC/ABAC, zero-trust networking, mTLS, KMS/secrets, encryption at rest/in transit, OWASP API Top 10, PII/GDPR/SOC2 |
| `10` | **Observability, Telemetry & Operations** | [docs/10-observability/](docs/10-observability/) | Metrics/logs/traces, RED/USE methods, OpenTelemetry, distributed tracing, SLO burn-rate alerting, dashboards, runbooks, blameless postmortems |
| `11` | **Real-World Case Studies & Interview Playbook** | [docs/11-real-world-case-studies/](docs/11-real-world-case-studies/) | End-to-end designs (URL Shortener, Rate Limiter, Chat, Social Feed, Typeahead Search, Video/Ride-Hailing) + 45-min Interview Playbook & L4–L7 rubrics |

---

## Learning Tracks

- **Production Architect Track (Linear):** Read `00` through `11` sequentially, running the hands-on examples and exercises in each module.
- **Interview Preparation Track (Targeted):** Master `00` (Fundamentals) and `01` (Requirements & Estimation), review `03`–`08` (Networking, Databases, Caching, Messaging, Scalability, Reliability), then drill `11` (Case Studies & Interview Playbook).

---

## Repository Structure

```text
system-design-handbook/
├── AGENTS.md                       # AI agent roles, rules, 11-section standard, quality gates
├── README.md                       # Handbook overview and Table of Contents
├── PROGRESS.md                     # Module status, validation gates, and approval log
├── docs/
│   ├── _harness/                   # Discovery spec, glossary, template, automated validator
│   ├── 00-fundamentals/
│   ├── 01-requirements/
│   ├── 02-architecture-patterns/
│   ├── 03-networking/
│   ├── 04-databases/
│   ├── 05-caching/
│   ├── 06-messaging/
│   ├── 07-scalability/
│   ├── 08-reliability/
│   ├── 09-security/
│   ├── 10-observability/
│   └── 11-real-world-case-studies/
└── diagrams/                       # Standalone reusable Mermaid (.mmd) architecture diagrams
```

---

## Harness Validation

Run the automated quality-gate validator from the repository root:

```bash
python3 docs/_harness/validate_handbook.py --all
```
