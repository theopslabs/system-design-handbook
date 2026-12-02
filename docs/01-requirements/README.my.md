# Module 01: လိုအပ်ချက်ခွဲခြမ်းစိတ်ဖြာမှု၊ SLA များနှင့် Capacity Planning (Requirements Analysis, SLAs & Capacity Planning)

> **Module ID:** `01-requirements`
> **ဘာသာစကား (Language):** မြန်မာ (Burmese) — [English Version](README.md)
> **အခြေအနေ (Status):** `In Review`
> **ကြိုတင်လေ့လာရန် (Prerequisites):** [Module 00: Fundamentals & Distributed Systems Core](../00-fundamentals/README.my.md)
> **ခန့်မှန်းလေ့လာချိန်:** `၃–၄ နာရီ`

---

## 1. ခြုံငုံသုံးသပ်ချက်နှင့် သင်ယူမှုရည်ရွယ်ချက်များ (Overview and Learning Objectives)

Architecture ကျရှုံးမှုအများစုသည် code တစ်ကြောင်းမျှ မရေးမီ သို့မဟုတ် database တစ်ခုမျှ မတည်ဆောက်မီကတည်းက စတင်တတ်သည်—အဖွဲ့များက မရေရာသော product ဆန္ဒများ (*"မြန်ပြီး အမြဲတမ်း run နေပါစေ"*) ကို တိကျသော engineering contracts များဟု ထင်မှတ်မှားရာမှ ဖြစ်ပေါ်တတ်သည်။ တိကျသော requirements နှင့် capacity ကန့်သတ်ချက်များ မရှိပါက အင်ဂျင်နီယာများသည် 100 QPS သာရှိသော workload အတွက် ရှုပ်ထွေးလွန်းသော multi-region system ကို over-engineer လုပ်မိခြင်း သို့မဟုတ် နေ့စဉ် traffic spike များနှင့် နှစ်ရှည် data ကြီးထွားမှုအောက်တွင် ပြိုလဲသွားမည့် single-node database ကို under-provision လုပ်မိခြင်းတို့ ဖြစ်တတ်သည်။

[Module 00](../00-fundamentals/README.my.md) မှ queueing laws နှင့် estimation အခြေခံများပေါ်တွင် တိုက်ရိုက်တည်ဆောက်၍ ဤ module သည် စီးပွားရေးရည်မှန်းချက်များ (business goals) ကို တိုင်းတာနိုင်သော **Functional Requirements**, **Non-Functional Requirements (NFRs)**, **SLIs/SLOs/SLAs**, **Error Budgets** နှင့် **Multi-Tier Capacity Plans** များအဖြစ်သို့ ပြောင်းလဲပေးသည်။ စံဝေါဟာရအားလုံးကို [Canonical Terminology Glossary](../_harness/glossary.md) တွင် ထိန်းသိမ်းထားသည်။

ဤ module ကို လေ့လာပြီးဆုံးပါက သင်သည် အောက်ပါတို့ကို လုပ်ဆောင်နိုင်မည် ဖြစ်သည်—
- **Functional Requirements** (user workflows, APIs, data contracts) နှင့် **Non-Functional Requirements** (latency, availability, durability, consistency, security, cost) တို့ကို ခွဲခြားသတ်မှတ်နိုင်မည်။
- တိကျသော **SLIs**, **SLOs**, **SLAs** နှင့် **Error Budgets** များကို သတ်မှတ်နိုင်ပြီး composite dependency availability သင်္ချာ (`serial` နှင့် `parallel` redundancy) ကို တွက်ချက်နိုင်မည်။
- Alert fatigue မဖြစ်စေဘဲ outage များကို စောစီးစွာ သိရှိနိုင်သော **multi-window error-budget burn-rate alerts** များကို ဒီဇိုင်းဆွဲနိုင်မည်။
- DAU နှင့် user actions များကို Edge QPS, Origin QPS, Cache RAM (`GiB`), DB Read/Write IOPS, Compute Pods, Bandwidth (`Mbps`) နှင့် ၅ နှစ်စာ replicated storage (`TiB`) အဖြစ်သို့ ပြောင်းလဲတွက်ချက်သည့် **multi-tier capacity model** ကို တည်ဆောက်နိုင်မည်။
- Replication နှင့် backup topology ကို တိုက်ရိုက်ဆုံးဖြတ်ပေးသည့် တိကျသော **RPO** (Recovery Point Objective) နှင့် **RTO** (Recovery Time Objective) ပစ်မှတ်များကို သတ်မှတ်နိုင်မည်။

---

## 2. အဓိကသဘောတရားများနှင့် Architecture ရှင်းလင်းချက်များ (Core Concepts and Architecture Explanations)

### 2.1 Functional နှင့် Non-Functional Requirements (NFRs)

Production RFCs များနှင့် system design interviews နှစ်ခုလုံးတွင် system design တိုင်းသည် အောက်ပါ requirement အမျိုးအစား ၂ ခုကို တိကျစွာ သတ်မှတ်ခြင်းဖြင့် စတင်သည်—

1. **Functional Requirements (System က မည်သည့်အလုပ်ကို လုပ်ဆောင်မည်နည်း):**
   - အဓိက user journeys နှင့် actor roles များ (ဥပမာ- *short link ဖန်တီးခြင်း*၊ *short link redirect လုပ်ခြင်း*၊ *ရက် ၃၀ click analytics ကြည့်ခြင်း*)။
   - API boundaries, payload schemas, idempotency keys များနှင့် scope မပြန့်သွားစေရန် တိကျသော **out-of-scope** features များ။
   - အဓိက **read-to-write ratio** (ဥပမာ- URL redirection အတွက် `100:1` နှင့် telemetry ingestion အတွက် `1:5`)။

2. **Non-Functional Requirements (System သည် ဝန်အားအောက်တွင် မည်မျှကောင်းမွန်စွာ အလုပ်လုပ်မည်နည်း):**
   - **Latency:** Endpoint အမျိုးအစားအလိုက် tail percentiles (`p95`, `p99`) ပစ်မှတ်များ (ဥပမာ- redirect `p99 < 25 ms`, analytics query `p99 < 500 ms`)။
   - **Availability:** စုစုပေါင်း valid events အနက် good events ရာခိုင်နှုန်း (`99.9%` vs. `99.99%`) နှင့် planned maintenance မူဝါဒ။
   - **Durability & Data Loss Tolerance:** နှစ်စဉ် durability ပစ်မှတ် (ဥပမာ- blob storage အတွက် `11 nines`) နှင့်အတူ **RPO** (ခွင့်ပြုနိုင်သော အမြင့်ဆုံး data ဆုံးရှုံးမှုအချိန်၊ ဥပမာ- payments အတွက် `RPO = 0` နှင့် logs အတွက် `RPO = 5 min`) နှင့် **RTO** (ခွင့်ပြုနိုင်သော အမြင့်ဆုံး ပြန်လည်ကောင်းမွန်ချိန်၊ ဥပမာ- `RTO < 60 s`)။
   - **Consistency:** Entity တစ်ခုချင်းစီအတွက် လိုအပ်သော consistency အဆင့် ([Module 00](../00-fundamentals/README.my.md#24-distributed-consistency-models))—ငွေစာရင်းလက်ကျန်အတွက် strong linearizability နှင့် view counts အတွက် eventual consistency။
   - **Scalability, Security & Cost:** Peak burst factor, compliance ကန့်သတ်ချက်များ (PII residency, GDPR retention) နှင့် request ၁ သန်းလျှင် ကုန်ကျစရိတ် ပစ်မှတ်။

---

### 2.2 SLIs, SLOs, SLAs နှင့် Error Budgets

Reliability engineering တွင် တိကျမှုရှိစေရန် တိုင်းတာချက် (measurement)၊ အတွင်းပိုင်းပစ်မှတ် (internal target) နှင့် ပြင်ပစာချုပ် (external contract) တို့ကို ခွဲခြားထားရသည်—

- **SLI (Service Level Indicator):** စုစုပေါင်း valid events အနက် ကောင်းမွန်သော behavior အချိုးအစားကို တိကျစွာ တိုင်းတာသည့် ကိန်းဂဏန်း—
  ```text
  SLI = (Good Events / Valid Events) × 100%
  ```
  *ဥပမာ:* Load balancer တွင် `4xx` client errors များကို ဖယ်ထုတ်ပြီး `200 ms` အတွင်း `2xx`/`3xx` ပြန်ပေးနိုင်သော HTTP requests အချိုးအစား။
- **SLO (Service Level Objective):** Rolling compliance window (ပုံမှန် 28 သို့မဟုတ် 30 ရက်) အတွင်း SLI တစ်ခုအတွက် အတွင်းပိုင်း reliability ပစ်မှတ် (ဥပမာ- ရက် ၃၀ အတွင်း `99.95%` availability)။
- **SLA (Service Level Agreement):** Customer များနှင့် ချုပ်ဆိုထားသော စီးပွားရေး/ဥပဒေဆိုင်ရာ စာချုပ်ဖြစ်ပြီး ချိုးဖောက်ပါက ပေးဆောင်ရမည့် လျော်ကြေး/credits များ ပါဝင်သည်။ **အခြေခံစည်းမျဉ်း:** Customer စာချုပ် မချိုးဖောက်မီ အဖွဲ့များက ကြိုတင်ပြင်ဆင်နိုင်ရန် အတွင်းပိုင်း **SLO ကို ပြင်ပ SLA ထက် အမြဲတမ်း ပိုမိုတင်းကျပ်စွာ** (ဥပမာ- `99.9%` SLA ကို ကာကွယ်ရန် `99.95%` SLO) သတ်မှတ်ပါ။

#### Error Budget တွက်ချက်ပုံ
SLO တစ်ခုသည် feature release အရှိန်အဟုန်ကို မရပ်တန့်ဘဲ ခွင့်ပြုနိုင်သော unreliability ပမာဏကို သတ်မှတ်ပေးသည်—

```text
Error Budget = 100% - SLO
```

ရက် ၃၀ ကာလ (`30 × 86,400 = 2,592,000 seconds = 43,200 minutes`) အတွင်း—
- `99.0%` (`1%` budget): `432 minutes` (`7.20 hours`) downtime / `1M` လျှင် `10,000` bad requests။
- `99.9%` (`0.1%` budget): `43.20 minutes` downtime / `1M` လျှင် `1,000` bad requests။
- `99.95%` (`0.05%` budget): `21.60 minutes` downtime / `1M` လျှင် `500` bad requests။
- `99.99%` (`0.01%` budget): `4.32 minutes` downtime / `1M` လျှင် `100` bad requests။
- `99.999%` (`0.001%` budget): `25.9 seconds` downtime / `1M` လျှင် `10` bad requests။

*အဘယ်ကြောင့် `100%` သည် မှားယွင်းသော ပစ်မှတ်ဖြစ်သနည်း-* `100%` availability ကို ကြိုးပမ်းခြင်းသည် deployments၊ hardware လဲလှယ်ခြင်း သို့မဟုတ် chaos experiments များအတွက် error budget သုည ဖြစ်စေပြီး user ၏ ကိုယ်ပိုင် cellular/Wi-Fi packet loss ကြောင့်ပင် မသိသာနိုင်သော အကျိုးအမြတ်အတွက် ကုန်ကျစရိတ်ကို အဆမတန် မြင့်တက်စေသည်။

#### Composite Availability သင်္ချာ (Serial နှင့် Redundant Dependencies)
Synchronous dependencies များ ထပ်ထည့်ခြင်းသည် ပျက်ယွင်းနိုင်ခြေကို ဆပွားများစေသည်—
- သီးခြား လိုအပ်သော components `N` ခုပါဝင်သည့် **Serial chain**:
  ```text
  A_total = A_1 × A_2 × ... × A_N
  ```
  `99.95%` စီရှိသော service ၃ ခု ဆက်တိုက်ချိတ်ဆက်ပါက `0.9995^3 = 99.8501%` သာ ရရှိပြီး `99.9%` SLO ကို ချိုးဖောက်ပြီးသား ဖြစ်နေသည်။
- တစ်ခုခုက request ကို ဝန်ဆောင်မှုပေးနိုင်သော **Parallel redundant peers** (active-active သို့မဟုတ် automatic failover):
  ```text
  A_redundant = 1 - (1 - A_1) × (1 - A_2)
  ```
  `99.9%` စီရှိသော သီးခြား peer ၂ ခုသည် tier availability ကို `1 - (0.001)^2 = 99.9999%` အထိ မြှင့်တင်ပေးသည် (သီးခြား failure domains ဖြစ်ပြီး shared-fate failover bugs မရှိဟု ယူဆသည်)။

#### Error Budget Burn Rate
**Burn rate** သည် ပုံမှန်ရေရှည်ခံနှုန်း (`burn rate = 1×` သည် ရက် ၃၀ အတိတွင် budget ၏ `100%` ကို သုံးစွဲသည်) နှင့် နှိုင်းယှဉ်၍ error budget မည်မျှမြန်ဆန်စွာ ကုန်ဆုံးနေသည်ကို တိုင်းတာသည်—

```text
Burn Rate = Observed Error Ratio / (1 - SLO)
```
`99.9%` SLO (`0.1%` ခွင့်ပြု error ratio) အတွက် `1.44%` error rate သည် **`14.4×` burn rate** ဖြစ်ပြီး **၁ နာရီ** အတွင်းမှာပင် ရက် ၃၀ budget တစ်ခုလုံး၏ `2%` (`14.4 × 1h / 720h = 2%`) ကို ကုန်ဆုံးစေသည်။ Multi-window burn-rate alerts (1-hour window နှင့် 5-minute confirmation window နှစ်ခုစလုံးကို စစ်ဆေးခြင်း) သည် ပြင်းထန်သော outage များကို ချက်ချင်းဖမ်းမိစေပြီး ခဏတာ micro-blips များကို လျစ်လျူရှုပေးသည်။

---

### 2.3 Multi-Tier Capacity Planning နည်းလမ်း (Methodology)

[Module 00](../00-fundamentals/README.my.md#26-back-of-the-envelope-estimation-toolkit) မှ single-service ခန့်မှန်းချက်များထက် ကျော်လွန်၍ လက်တွေ့ production sizing သည် tier တစ်ခုချင်းစီက load ကို မတူညီစွာ စစ်ထုတ်ခြင်း သို့မဟုတ် ချဲ့ထွင်ခြင်းကြောင့် အဆင့်အလိုက် ခွဲခြမ်းတွက်ချက်ရသည်—

1. **Product Volume -> Edge QPS:**
   ```text
   Daily Requests = DAU × Average Actions per User per Day
   Average Edge QPS = Daily Requests / 86,400
   Peak Edge QPS = Average Edge QPS × Peak Multiplier
   ```
   *Diurnal & Regional Curves မှတ်ချက်:* Timezone တစ်ခုတည်းရှိ consumer apps များသည် peak-to-average ratio `2.5×–4×` ရှိတတ်ပြီး global 24-hour workloads များသည် `1.5×–2×` ဝန်းကျင် ညီညာလေ့ရှိကာ live-event/flash-sale spikes များသည် `10×` ကျော်နိုင်သည်။
2. **CDN & Edge Offload:**
   CDN တွင် ဝန်ဆောင်မှုပေးနိုင်သော static assets နှင့် cacheable `GET` responses များသည် origin compute သို့ မရောက်ရှိပါ—
   ```text
   Origin QPS = Edge QPS × (1 - CDN Offload Ratio)
   ```
3. **Read/Write Split & Cache Hit Ratio:**
   ```text
   Origin Read QPS = Origin QPS × Read Ratio
   Origin Write QPS = Origin QPS × (1 - Read Ratio)
   DB Read QPS = Origin Read QPS × (1 - Cache Hit Ratio)
   ```
   Caching ၏ အကျိုးသက်ရောက်မှုကို သတိပြုပါ—cache hit ratio ကို `90%` မှ `95%` သို့ မြှင့်တင်လိုက်ရုံဖြင့် **database read QPS ကို ထက်ဝက်** (`10%` miss -> `5%` miss) လျှော့ချပေးနိုင်သည်။
4. **Compute Pod Sizing (Headroom ဖြင့်):**
   Pods များကို `100%` CPU utilization အတွက် ဘယ်တော့မှ မတွက်ချက်ပါနှင့် (Little's Law နှင့် `M/M/1` queueing အရ `70%` အထက်တွင် tail latency ထိုးတက်သည်)။ Steady-state peak utilization ကို `50%–65%` ထားရှိပြီး `N + 1` သို့မဟုတ် `N + 2` AZ failure headroom ထည့်ပေါင်းပါ။
5. **Working-Set Memory (Cache Sizing):**
   **Hot working set** (မကြာခဏ `80/20` စည်းမျဉ်း—active keys ၏ `20%` က reads ၏ `80%` ကို ဖြစ်စေသည်) အပြင် `20%–30%` allocator/hash-table overhead ကို ထည့်တွက်ပါ။
6. **Persistent Storage Sizing (နှစ်ရှည် + Overhead):**
   Raw payload size တစ်ခုတည်းဖြင့် တွက်ချက်ခြင်းသည် disk လိုအပ်ချက်ကို အလွန်အမင်း လျှော့တွက်မိစေသည်။ အောက်ပါတို့ကို အမြဲတမ်း မြှောက်ထည့်ပါ—
   - **Index & metadata overhead** (B-tree secondary indexes/WAL အတွက် ပုံမှန် `1.2×–1.5×`)။
   - **Replication factor** (primary + 2 replicas သို့မဟုတ် AZs များအကြား ပုံမှန် `3×`)။
   - **Retention & compaction headroom** (LSM compaction နှင့် filesystem စွမ်းဆောင်ရည်အတွက် disk utilization ကို `< 70%–80%` အောက်တွင် ထိန်းထားပါ)။

---

### 2.4 API နှင့် Data Contract Modeling

Capacity နှင့် SLOs များသည် API ပုံစံအပေါ် တိုက်ရိုက်မူတည်သည်—
- **Payload Granularity:** သေးငယ်လွန်းသော (chatty) APIs များသည် connection overhead နှင့် fan-out tail latency ကို မြင့်တက်စေသည်; coarse-grained သို့မဟုတ် paginated (`cursor`-based, max `page_size`) endpoints များက response memory နှင့် egress `Mbps` ကို ကန့်သတ်ပေးသည်။
- **Idempotency Contracts:** Write endpoints (`POST /payments`, `POST /orders`) များတွင် partial failures ကြောင့် retry လုပ်ရာ၌ duplicate mutations မဖြစ်စေရန် client က ဖန်တီးပေးသော `Idempotency-Key` headers လိုအပ်သည်။
- **Growth & Archival Policies:** TTL သို့မဟုတ် cold-tier archival (ဥပမာ- ရက် ၉၀ ထက် ဟောင်းသော rows များကို NVMe OLTP DB မှ object storage သို့ ရွှေ့ခြင်း) သတ်မှတ်ခြင်းက hot database storage ကုန်ကျစရိတ်ကို တိုက်ရိုက် ထိန်းချုပ်ပေးသည်။

---

## 3. Mermaid Architecture Diagrams

### 3.1 Business Goals မှ Architecture Constraints များသို့

*ရှင်းလင်းချက် (Caption):* Business objectives များမှ functional contracts နှင့် quantitative NFRs/SLOs များအဖြစ်သို့ ခွဲထွက်သွားပုံနှင့် ၎င်းတို့ နှစ်ခုပေါင်းစပ်၍ capacity model ကို ဆုံးဖြတ်ပြီး တိကျသော architectural primitives (caching, sharding, replication, queues) များကို ဖြစ်ပေါ်စေပုံကို ပြသထားသည်။ ([Standalone `.mmd` source](../../diagrams/01-requirements-to-architecture.mmd))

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

### 3.2 Closed-Loop SLO နှင့် Error Budget ထိန်းချုပ်မှုစနစ်

*ရှင်းလင်းချက် (Caption):* Production telemetry သည် ရက် ၃၀ rolling SLI/SLO စစ်ဆေးမှုသို့ ပေးပို့သည်။ Error budget ကျန်ရှိပါက ပုံမှန် release အရှိန်အတိုင်း သွားခွင့်ရှိပြီး၊ burn-rate အမြန်တက်ပါက on-call အင်ဂျင်နီယာထံ ချက်ချင်း page ပို့ကာ၊ budget ကုန်ဆုံးသွားပါက stability ပြန်ကောင်းသည်အထိ non-critical releases များကို ရပ်တန့်စေသည်။ ([Standalone `.mmd` source](../../diagrams/01-slo-error-budget-loop.mmd))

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

### 3.3 Multi-Tier Traffic Filtering နှင့် Capacity ခွဲခြမ်းစိတ်ဖြာပုံ

*ရှင်းလင်းချက် (Caption):* `10,000` Peak Edge QPS သည် `40%` CDN offload ကြောင့် `6,000` Origin QPS သို့ လျော့ကျသွားပုံ၊ `85%` reads နှင့် `15%` writes ခွဲထွက်ပုံနှင့် `90%` cache hit ratio ကြောင့် read replicas များသည် `510` QPS သာ ခံရပြီး primary DB သည် `900` Write QPS ကို ကိုင်တွယ်ပုံကို ပြသထားသည်။ ([Standalone `.mmd` source](../../diagrams/01-capacity-tier-breakdown.mmd))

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

## 4. လက်တွေ့ Production Engineering ဖြစ်ရပ်များ (Real-World Engineering Scenarios)

### ဖြစ်ရပ် ၁: "Four-Nines" Dependency ထောင်ချောက်
- **အခြေအနေ (Context):** Product အဖွဲ့တစ်ဖွဲ့သည် Checkout API အသစ်အတွက် `99.99%` (`4.32 min/month` downtime) customer SLA ကို ကတိပေးလိုက်သည်။ Architecture review တွင် critical path ပေါ်၌ synchronous internal microservices ၄ ခု (Auth `99.95%`, Pricing `99.95%`, Inventory `99.95%`, Tax `99.95%`) နှင့် external payment gateway (`99.9%`) တို့ကို ဆက်တိုက်ချိတ်ဆက်ထားကြောင်း တွေ့ရသည်။
- **ပြဿနာ (Failure Mode):** Serial composite availability သည် `0.9995^4 × 0.999 ≈ 99.70%` (`~2.16 hours/month` outage) ဖြစ်နေပြီး ကတိပေးထားသော `99.99%` SLA ထက် အဆ 30 ပိုဆိုးနေသည်။ ပုံမှန် deploy တစ်ခု သို့မဟုတ် ခေတ္တ dependency blip တစ်ခုကပင် လစဉ် budget ကို ချိုးဖောက်သွားစေသည်။
- **ဖြေရှင်းနည်း (Remediation):** မဖြစ်မနေမလိုသော အဆင့်များကို asynchronously ခွဲထုတ်ခြင်း၊ tax & pricing စည်းမျဉ်းများကို local cache ဖြင့် bounded staleness fallback ထားခြင်း၊ payments အတွက် multi-PSP active failover ထည့်ခြင်းနှင့် ပြင်ပ SLA (`99.9%`) ကို တိုင်းတာထားသော composite SLO (`99.95%`) အောက်တွင် ဘေးကင်းစွာ သတ်မှတ်ခြင်း။

### ဖြစ်ရပ် ၂: Audit Log Pipeline တွင် ကြိုတင်မတွက်ထားသော Storage ပေါက်ကွဲမှု
- **အခြေအနေ (Context):** Engineering အဖွဲ့တစ်ဖွဲ့သည် `500 writes/sec` API အတွက် storage ကို `500 × 86,400 × 365 × 500 bytes ≈ 7.9 TB/year` ဟု တွက်ချက်ပြီး `10 TB` primary SSD volume တစ်ခုတည်းသာ ပြင်ဆင်ထားသည်။
- **ပြဿနာ (Failure Mode):** ၄ လအတွင်း disk သည် `85%` ပြည့်ပြီး crash ဖြစ်သွားသည်။ ၎င်းတို့ မေ့လျော့ခဲ့သည်များမှာ—(က) secondary B-Tree indexes ၃ ခု (`+60%` overhead), (ခ) WAL retention နှင့် daily snapshots, (ဂ) `3×` cross-AZ replication footprint (`3 × 1.6 = 4.8×` multiplier), နှင့် (ဃ) `2.5×` YoY customer တိုးတက်မှုတို့ ဖြစ်သည်။ တကယ့် footprint သည် growth မပါမီပင် `~38 TB/year` ဖြစ်နေသည်။
- **ဖြေရှင်းနည်း (Remediation):** Raw payload × index overhead × replication factor × compaction headroom ကို အမြဲတမ်း တွက်ချက်ပြီး time-based partitioning + cold object-storage archival ကို ကျင့်သုံးပါ ([Module 07](../07-scalability/))။

### ဖြစ်ရပ် ၃: Multi-Window Burn Rates ဖြင့် Alert Fatigue ကို ဖြေရှင်းခြင်း
- **အခြေအနေ (Context):** API အဖွဲ့တစ်ဖွဲ့သည် ရိုးရှင်းသော alert တစ်ခု ထားရှိသည်—*"5-minute 5xx rate သည် 0.1% ကျော်တိုင်း on-call ကို page ပို့ပါ။"* ပုံမှန် traffic အတက်အကျနှင့် ခဏတာ GC pauses များကြောင့် on-call သည် တစ်ပတ်လျှင် ၁၈ ကြိမ် နိုးထရပြီး အများစုမှာ တကယ့် SLO အန္တရာယ် မဟုတ်သဖြင့် engineers များက alert channel ကို mute လုပ်လိုက်ကြသည်။
- **ပြဿနာ (Failure Mode):** တကယ့် slow-burn memory leak တစ်ခုက ၄ ရက်ကြာ `0.5%` 5xx errors ဖြစ်စေသောအခါ engineers များက noisy channel ကို လျစ်လျူရှုထားမိသဖြင့် လစဉ် error budget 100% ကုန်ခန်းသွားတော့သည်။
- **ဖြေရှင်းနည်း (Remediation):** Static 5xx thresholds များအစား Google SRE ပုံစံ **multi-window burn-rate alerts** ကို အစားထိုးပါ—1-hour နှင့် 5-minute windows *နှစ်ခုစလုံး* တွင် `>= 14.4×` (`2%` budget in 1h) လောင်ကျွမ်းမှသာ page ပို့ပြီး နှေးကွေးသော `1×` burns များကို daily ticket queue သို့ ပို့ပါ။

---

## 5. ဒီဇိုင်းဆုံးဖြတ်ချက်များနှင့် Trade-Offs (Design Decisions and Trade-Offs)

### Trade-Off Matrix 1: Availability ပစ်မှတ် နှင့် ကုန်ကျစရိတ်/ရှုပ်ထွေးမှု

| Availability ပစ်မှတ် | လစဉ် Downtime Budget | ပုံမှန် Architecture လိုအပ်ချက် | Operational & ငွေကြေး ကုန်ကျစရိတ် |
| :--- | :--- | :--- | :--- |
| **`99.0%` (Two 9s)** | `7.20 hours` | Single VM/container + ညစဉ် DB snapshots | အနည်းဆုံး; internal batch tools သို့မဟုတ် dev environments အတွက် သင့်လျော် |
| **`99.9%` (Three 9s)** | `43.20 min` | Multi-instance stateless compute + 1–2 AZs တွင် Primary/Standby DB | နည်း-အသင့်အတင့်; automated health checks နှင့် မြန်ဆန်သော DB failover လိုအပ် |
| **`99.95%` (Three-and-a-half 9s)** | `21.60 min` | Multi-AZ active-active compute + automated multi-AZ DB failover + canary deploys | အသင့်အတင့်; zero-downtime schema migrations နှင့် တင်းကျပ်သော CI/CD rollbacks လိုအပ် |
| **`99.99%` (Four 9s)** | `4.32 min` | Multi-AZ zero-downtime + regional isolation / graceful degradation + burn-rate alerting | မြင့်မား; ပုံမှန် failures များအတွက် လူကိုယ်တိုင် ဝင်ပါရန် ခွင့်မပြုနိုင် |
| **`99.999%` (Five 9s)** | `25.9 sec` | Multi-region active-active, edge routing failover, formal chaos testing, hardware diversity | အလွန်မြင့်မား; multi-region consistency conflicts နှင့် 3×+ infra ကုန်ကျစရိတ် |

### Trade-Off Matrix 2: RPO နှင့် RTO Continuity ပစ်မှတ်များ

| Continuity Tier | RPO (Data ဆုံးရှုံးမှု) | RTO (ပြန်လည်ကောင်းမွန်ချိန်) | ပုံမှန် နည်းလမ်း | ကုန်ကျစရိတ် / Latency သက်ရောက်မှု |
| :--- | :--- | :--- | :--- | :--- |
| **Cold Backup / Restore** | နာရီပိုင်း (`1–24 h`) | နာရီပိုင်း (`2–12 h`) | Object storage သို့ အချိန်မှန် snapshots ယူခြင်း | ကုန်ကျစရိတ် အနည်းဆုံး; runtime write နှောင့်နှေးမှု မရှိ |
| **Warm Standby (Async Replica)** | စက္ကန့်ပိုင်း (`1–60 s`) | မိနစ်ပိုင်း (`1–15 min`) | Cross-AZ/region async streaming replication + DNS/VIP promotion | ကုန်ကျစရိတ် အသင့်အတင့်; sync WAN write နှောင့်နှေးမှု မရှိ |
| **Active-Active Zero-Loss** | `0` (Committed loss မရှိ) | စက္ကန့်ပိုင်း (`< 30 s`) | AZs/regions ဖြတ်ကျော် synchronous quorum replication (Raft/Paxos) | ကုန်ကျစရိတ် အမြင့်ဆုံး; write တိုင်းတွင် synchronous network RTT ထပ်ပေါင်း |

---

## 6. နည်းပညာ နှိုင်းယှဉ်ချက်များ (Technology Comparisons)

### Traffic/Capacity Estimation နှင့် SLO အကောင်အထည်ဖော်မှု နည်းလမ်းများ

| နည်းလမ်း / Tool အမျိုးအစား | ကိုယ်စားပြု Tools | အဓိက ရည်ရွယ်ချက် | အားသာချက်များ | ကန့်သတ်ချက် / သတိပြုစရာများ |
| :--- | :--- | :--- | :--- | :--- |
| **SLI / SLO & Burn-Rate Engines** | Prometheus + Sloth / Pyrra, Datadog SLOs, Google Cloud Monitoring | Rolling SLO compliance စစ်ဆေးခြင်းနှင့် burn-rate alerts ထုတ်ပေးခြင်း | စံပြု multi-window burn math; static threshold noise ကို ဖယ်ရှားပေး | SLIs များကို မှားယွင်းစွာ စစ်ထုတ်မိပါက (`4xx` user typos/healthchecks ထည့်တွက်မိလျှင်) burn rates လွဲမှား |
| **Load & Stress Testing** | `k6`, Locust, Gatling, Vegeta | Launch မတိုင်မီ `pod_max_qps` နှင့် `p99` knee curves ကို တိုင်းတာခြင်း | Staging တွင် Little's Law concurrency နှင့် GC/DB pool bottlenecks ကို စစ်ဆေးနိုင် | Synthetic uniform traffic သည် production cache key skew (Zipf distribution) ကို လွတ်သွားနိုင် |
| **API Contract & Rate Specs** | OpenAPI 3.1, Protobuf / gRPC schemas | Payload sizes, pagination bounds နှင့် idempotency headers ကို ထိန်းချုပ်ခြင်း | အကန့်အသတ်မရှိ response ကြီးထွားမှုနှင့် schema drift ကို စောစီးစွာ ကာကွယ် | တင်းကျပ်သော CI linting နှင့် backward-compatibility စည်းကမ်း လိုအပ် |
| **Automated Autoscaling** | Kubernetes HPA/VPA, AWS Auto Scaling | Diurnal QPS curves နှင့်အညီ compute pods ကို အလိုအလျောက် ချိန်ညှိခြင်း | Off-peak compute ကုန်ကျစရိတ်ကို `40%–60%` လျှော့ချပေး | Pod startup / cold-cache warmup lag (`30–120 s`) ကြောင့် ရုတ်တရက် flash spikes များကို ချက်ချင်း မစုပ်ယူနိုင် |

---

## 7. အကောင်းဆုံးလုပ်ထုံးလုပ်နည်းများနှင့် ရှောင်ကြဉ်ရမည့်ပုံစံများ (Best Practices and Anti-Patterns)

### Production Best Practices
- **NFR တိုင်းကို percentile နှင့် denominator ဖြင့် တိကျစွာ ချိတ်ဆက်ပါ:** *"Search သည် မြန်ရမည်"* ဟု ရေးမည့်အစား *"Search API သည် `6,000` origin QPS အထိ valid `2xx`/`3xx` queries များအတွက် `p99 < 150 ms` ရရှိရမည်"* ဟု သတ်မှတ်ပါ။
- **Capacity တွက်ချက်မှုတွင် read နှင့် write လမ်းကြောင်းကို ခွဲထားပါ:** Read နှင့် write IOPS ကို ဘယ်တော့မှ ပျမ်းမျှမယူပါနှင့်—writes များက replication, locking, compaction နှင့် WAL throughput ကို ဖိအားပေးပြီး reads များက caching နှင့် replicas ဖြင့် scale လုပ်သည်။
- **Peak-to-average နှင့် hot-key skew နှစ်ခုစလုံးကို ထည့်တွက်ပါ:** Cache memory နှင့် shard limits များ တွက်ချက်ရာတွင် နေ့စဉ် `3×` bursts များအပြင် keys ၏ `20%` က accesses ၏ `80%` ကို ဖြစ်စေသည်ဟု ယူဆပါ။
- **အတွင်းပိုင်း SLOs များကို ပြင်ပ SLAs များထက် ပိုတင်းကျပ်ထားပါ:** Safety buffer (`99.9%` SLA အတွက် `99.95%` SLO) ထားရှိပြီး error-budget မူဝါဒ (budget သုညရောက်လျှင် release freeze) ကို တိကျစွာ ကျင့်သုံးပါ။
- **RPO/RTO ကို တစ်ကမ္ဘာလုံးတူညီစွာ မသတ်မှတ်ဘဲ data domain အလိုက် သတ်မှတ်ပါ:** ငွေကြေးစာရင်းများအတွက် `RPO = 0` လိုအပ်သော်လည်း clickstream analytics သည် `RPO = 5 min` ဖြင့် ကုန်ကျစရိတ် ၁၀ ဆ သက်သာစွာ ခံနိုင်ရည်ရှိသည်။

### Common Anti-Patterns
- **Composite Math မတွက်ဘဲ "99.99%" ကို ကူးချသတ်မှတ်ခြင်း:** Availability နည်းသော third-party APIs များအပေါ် synchronously မှီခိုနေလျက် four-nines ကတိပေးခြင်းသည် SLA ချိုးဖောက်မှု သေချာစေသည်။
- **100% Utilization ဖြင့် Compute Pods တွက်ချက်ခြင်း:** Peak QPS ၏ `1/10th` အပြည့် ခံနိုင်သော pods `10` ခုသာ ထားရှိခြင်းသည် rolling deploys, AZ ဆုံးရှုံးမှု သို့မဟုတ် `M/M/1` queueing spikes များအတွက် နေရာလွတ် သုည ဖြစ်စေသည်။
- **Index, Replication နှင့် Compaction Multipliers များကို မေ့လျော့ခြင်း:** Raw JSON/row byte size ဖြင့်သာ ၅ နှစ်စာ storage တွက်ချက်ခြင်းသည် တကယ့် disk လိုအပ်ချက်ကို `3×–6×` လျှော့တွက်မိစေသည်။
- **Requirements တွင် Delete/Archival Lifecycle ကို လျစ်လျူရှုခြင်း:** Retention/TTL rules မရှိဘဲ data သည် ထာဝရ ကြီးထွားနေမည်ဟု ယူဆခြင်းက အကန့်အသတ်မရှိ table scans နှင့် storage ကုန်ကျစရိတ် မြင့်တက်မှုကို ဖြစ်စေသည်။

---

## 8. လက်တွေ့နမူနာများ (Hands-On Examples)

အောက်ပါ script နှစ်ခုစလုံးသည် repository root မှ pure Python 3 standard library ဖြင့် တိုက်ရိုက် run နိုင်သည်။

### နမူနာ ၁: Error Budgets, Composite Availability နှင့် SRE Burn Rates
ဖိုင်လမ်းကြောင်း: [docs/01-requirements/examples/slo_error_budget.py](examples/slo_error_budget.py)

ရက် ၃၀ နှင့် ၁ နှစ်စာ downtime ခွင့်ပြုချက်များ၊ လစဉ် requests 500M အပေါ် bad-request budgets၊ serial vs. redundant composite availability နှင့် Google SRE multi-window burn-rate thresholds များကို တွက်ချက်ပေးသည်။

Run ရန် command:
```bash
python3 docs/01-requirements/examples/slo_error_budget.py
```

လက်တွေ့ရရှိသော output:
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

### နမူနာ ၂: Multi-Tier Capacity Planner (DAU -> Pods, Cache RAM & Storage)
ဖိုင်လမ်းကြောင်း: [docs/01-requirements/examples/capacity_planner.py](examples/capacity_planner.py)

SaaS content platform တစ်ခု (`5M` DAU, `48` requests/user/day, `3.6×` peak multiplier, `40%` CDN offload, `85:15` read/write split, `90%` cache hit ratio, `60%` target pod CPU utilization, `20M` hot cache items နှင့် ၅ နှစ်စာ `3×` replication + `1.3×` index overhead) ကို မော်ဒယ်လုပ်တွက်ချက်ထားသည်။

Run ရန် command:
```bash
python3 docs/01-requirements/examples/capacity_planner.py
```

လက်တွေ့ရရှိသော output:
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

## 9. လက်တွေ့လေ့ကျင့်ခန်းများ (Practical Exercises)

### လေ့ကျင့်ခန်း ၁: Composite Availability နှင့် Error Budget ဒီဇိုင်း (တွက်ချက်မှု)
Fintech payment API တစ်ခုသည် `99.95%` ပြင်ပ SLA ကို ကတိပေးထားသည်။ ၎င်း၏ synchronous request လမ်းကြောင်းသည် အောက်ပါတို့ကို ဖြတ်သန်းသည်—
- API Gateway (`99.99%`)
- Fraud Scoring Service (`99.95%`)
- Ledger Database (`99.99%`)
- External Card Processor (`99.90%`)
1. ဤ ၄ ခုစလုံးကို series အတိုင်း မဖြစ်မနေ လိုအပ်ပါက composite availability ကို တွက်ချက်ပါ။ `99.95%` SLA ကို ပြည့်မီပါသလား။
2. Active-active parallel failover ဖြင့် ဒုတိယ Card Processor (`99.90%`) ကို ထပ်ပေါင်းပြီး Fraud Scoring ကို local rule checks (`99.999%` effective availability) သို့ gracefully degrade လုပ်နိုင်သည်ဟု ယူဆပါက composite availability ကို ပြန်တွက်ပါ။
3. ရက် ၃၀ အတွင်း `99.95%` အတွင်းပိုင်း SLO အတွက် စုစုပေါင်း downtime budget မည်မျှ မိနစ် ကျန်ရှိသနည်း၊ 1-hour `14.4×` burn-rate page သည် မည်သည့် 5xx error ratio တွင် ပွင့်မည်နည်း။

<details>
<summary><strong>အဖြေနှင့် ဆွေးနွေးချက် (Reference Solution & Discussion - Exercise 1)</strong></summary>

1. **Serial Composite Availability:**
   `0.9999 × 0.9995 × 0.9999 × 0.9990 = 0.998301` (`99.8301%`)။
   **ရလဒ်:** `99.95%` SLA ကို မပြည့်မီပါ (ခွင့်ပြု `21.6 minutes` အစား တစ်လလျှင် `~73.4 minutes` downtime ဖြစ်နိုင်သည်)။
2. **Parallel Redundancy & Graceful Degradation ဖြင့်:**
   - Redundant Card Processors: `1 - (1 - 0.9990)^2 = 0.999999` (`99.9999%`)။
   - Serial မြှောက်လဒ်အသစ်: `0.9999 × 0.99999 × 0.9999 × 0.999999 ≈ 0.999789` (`99.9789%`)။
   **ရလဒ်:** `99.95%` SLA ကို ဘေးကင်းစွာ ပြည့်မီကျော်လွန်သည်။
3. **30-Day Budget & Burn-Rate Threshold:**
   - ခွင့်ပြု downtime: `43,200 min × 0.0005 = 21.60 minutes/month`။
   - `14.4×` burn rate threshold: `14.4 × 0.0005 = 0.0072` (1h + 5m alert windows အတွင်း **`0.72%` error ratio** ဆက်တိုက်ဖြစ်ပေါ်လျှင် page ပွင့်မည်)။

</details>

### လေ့ကျင့်ခန်း ၂: Cache ပျက်စီးချိန်အောက်ရှိ Multi-Tier Capacity Sizing (Capacity Modeling)
Social bookmarking platform တစ်ခုတွင် `2M` DAU ရှိပြီး တစ်နေ့လျှင် ပျမ်းမျှ `43.2` requests/user/day ရှိကာ `3×` peak multiplier, dynamic APIs အတွက် CDN offload `0%`, `80:20` read/write ratio နှင့် `95%` cache hit ratio ရှိသည်။ App pod တစ်ခုသည် `500` QPS max (`50%` utilization target) ကိုင်တွယ်နိုင်ပြီး read DB replica တစ်ခုသည် `400` QPS ကို ဘေးကင်းစွာ ကိုင်တွယ်နိုင်သည်။
1. Average QPS, Peak QPS, Read QPS, Write QPS နှင့် steady-state DB Read QPS တို့ကို တွက်ချက်ပါ။
2. App pods မည်မျှ လိုအပ်သနည်း။
3. Cache cluster သည် ၃ မိနစ်ကြာ cold restart (`0%` cache hit ratio) ဖြစ်သွားပါက read replicas များထံ မည်မျှ DB Read QPS ရောက်ရှိမည်နည်း၊ steady-state နှင့် နှိုင်းယှဉ်ပြပါ။

<details>
<summary><strong>အဖြေနှင့် ဆွေးနွေးချက် (Reference Solution & Discussion - Exercise 2)</strong></summary>

*Illustrative Estimation:*
1. **QPS ခွဲခြမ်းစိတ်ဖြာမှု:**
   - Daily requests: `2,000,000 × 43.2 = 86,400,000`။
   - Average QPS: `86,400,000 / 86,400 = 1,000 req/s`။
   - Peak QPS (`3×`): `3,000 req/s`။
   - Read QPS (`80%`): `2,400 req/s`; Write QPS (`20%`): `600 req/s`။
   - Steady-state DB Read QPS (`5%` miss): `2,400 × 0.05 = 120 req/s` (HA အတွက် replicas `1–2` ခုပေါ်တွင် အလွယ်တကူ ဆံ့သည်)။
2. **App Compute Pods:**
   Effective pod capacity = `500 × 0.50 = 250 req/s`။
   လိုအပ်သော pods = `3,000 / 250 = 12 pods` (AZ failure margin အတွက် `1–2` pods ထပ်ပေါင်းပါ)။
3. **Cold Cache Shock (`0%` Hit Ratio):**
   DB Read QPS သည် `120 req/s` မှ **`2,400 req/s` (အဆ 20 မြင့်တက်)** သွားပြီး cache wipe ကို ခံနိုင်ရန် read replicas `2,400 / 400 = 6` ခု လိုအပ်ခြင်း သို့မဟုတ် request coalescing + rate limiting ([Module 05](../05-caching/)) လိုအပ်ကြောင်း ပြသနေသည်။

</details>

### လေ့ကျင့်ခန်း ၃: File Upload Service အတွက် Production-Grade NFRs ရေးသားခြင်း (Requirements Spec)
အောက်ပါ မရေရာသော stakeholder တောင်းဆိုချက် ၃ ခုကို စစ်ဆေးတိုင်းတာနိုင်သော engineering requirements (SLI, target, denominator, RPO/RTO သို့မဟုတ် constraints များ ဖော်ပြ၍) အဖြစ် ပြန်လည်ရေးသားပါ—
1. *"Users များ videos များကို မြန်မြန် upload လုပ်နိုင်သင့်သည်။"*
2. *"Upload လုပ်ထားသော user files များကို ဘယ်တော့မှ မပျောက်စေရ။"*
3. *"ကျွန်ုပ်တို့၏ လစဉ် cloud database ကုန်ကျစရိတ်ကို ခန့်မှန်းနိုင်အောင် ထိန်းထားပါ။"*

<details>
<summary><strong>အဖြေနှင့် ဆွေးနွေးချက် (Reference Solution & Discussion - Exercise 3)</strong></summary>

1. **Upload Performance:** *"Pre-signed chunk URL ပြန်ပေးသော control-plane upload initiation (`POST /uploads`) သည် L7 gateway တွင် `2,000` peak QPS အထိ `p99 < 150 ms` ရရှိရမည်; direct-to-object-storage chunked uploads များသည် TLS ပေါ်တွင် `5–16 MiB` resumable parts များကို ပံ့ပိုးရမည်။"*
2. **Durability & Recovery:** *"`POST /uploads/{id}/complete` က `200 OK` ပြန်ပေးပြီးသည်နှင့် video blobs များကို `>= 3` AZs တွင် `99.999999999%` နှစ်စဉ် durability ပစ်မှတ်ဖြင့် သိမ်းဆည်းမည် (committed metadata အတွက် synchronous multi-AZ replication ဖြင့် `RPO = 0`; control-plane regional failover အတွက် `RTO < 5 minutes`)။"*
3. **Cost Predictability:** *"Raw metadata storage ကို 3-year retention TTL/archival rule ဖြင့် ကန့်သတ်ထားပြီး pagination ကို `page_size <= 100` ဖြင့် ကန့်သတ်ကာ video playback အတွက် CDN origin-shielding မှ `>= 85%` bandwidth offload ရရှိရန် ရည်မှန်းသည်။"*

</details>

---

## 10. System Design Interview မေးခွန်းများ (System Design Interview Questions)

1. **"Box များ မဆွဲမီ requirements နှင့် capacity ကို တိကျစေရန် ပထမဆုံး မေးသင့်သော မေးခွန်း ၅ ခုမှာ အဘယ်နည်း?"**
   - *အဓိက အဖြေအချက်များ:* (၁) အဓိက user actions နှင့် out-of-scope features; (၂) စကေး (DAU, peak QPS, read/write ratio); (၃) Latency & availability SLOs (`p99` target, `99.9%` vs. `99.99%`); (၄) Consistency & durability tolerance (`RPO/RTO`, entity အလိုက် strong vs. eventual); (၅) Payload size, media/blob လိုအပ်ချက်နှင့် retention window။

2. **"အတွင်းပိုင်း engineering SLOs များသည် အဘယ်ကြောင့် ပြင်ပ customer SLA နှင့် တူညီမနေသင့်သနည်း?"**
   - *အဓိက အဖြေအချက်များ:* Safety margin သုည ဖြစ်နေပါက အတွင်းပိုင်း alert ပွင့်စေသော ပြဿနာတိုင်းသည် ဥပဒေ/ငွေကြေး SLA ကို ချိုးဖောက်ပြီးသား ဖြစ်နေမည်။ အတွင်းပိုင်း SLO ကို ပိုတင်းကျပ်ထားခြင်း (`99.9%` SLA အတွက် `99.95%` SLO) သည် SLA credits မပေးရမီ engineering က တုံ့ပြန်ဖြေရှင်းရန် အချိန်ရရှိစေသည်။

3. **"၅ နှစ်စာ storage ကို မည်သို့ ခန့်မှန်းတွက်ချက်မည်နည်း။ Candidates များ မေ့လေ့ရှိသော မြှောက်ကိန်းများမှာ အဘယ်နည်း?"**
   - *အဓိက အဖြေအချက်များ:* Candidates များသည် `writes/day × payload_bytes × 365 × 5` ဖြင့်သာ ရပ်တန့်လေ့ရှိသည်။ Production storage တွင် (က) **replication factor (`3×`)**၊ (ခ) **index & metadata overhead (`1.2×–1.5×`)**၊ (ဂ) **WAL/snapshot/backup retention**၊ (ဃ) **filesystem/compaction headroom (`~20–30%` free space)** နှင့် (င) **YoY traffic growth** သို့မဟုတ် TTL archival rules များ ထည့်တွက်ရသည်။

4. **"သင့် system တွင် `99.9%` availability SLO ရှိသည်။ Error Budgets နှင့် ၎င်းတို့က product teams နှင့် SREs အကြား ပဋိပက္ခကို မည်သို့ ဖြေရှင်းပေးသည်ကို ရှင်းပြပါ။"**
   - *အဓိက အဖြေအချက်များ:* Error budget (`0.1%` = `43.2 min/30d`) သည် reliability ကို မျှဝေသုံးစွဲနိုင်သော ကိန်းဂဏန်းအဖြစ် ပြောင်းလဲပေးသည်။ Budget ကျန်နေချိန်တွင် product teams များက features များ မြန်မြန် release လုပ်နိုင်ပြီး chaos tests လုပ်နိုင်သည်; budget သုညရောက်ပါက stability ပြန်ကောင်းသည်အထိ releases များ ရပ်ဆိုင်း (P0 fixes/reliability work မှလွဲ၍) ရသည်။ နိုင်ငံရေးအရ ငြင်းခုံမှုအစား ဓမ္မဓိဋ္ဌာန်ကျသော ကိန်းဂဏန်းပေါ်တွင် ညှိနှိုင်းနိုင်သည်။

5. **"QPS ငြိမ်နေသော်လည်း 100% CPU utilization ဖြင့် compute pods တွက်ချက်ခြင်းသည် အဘယ်ကြောင့် `p99` outages ဖြစ်စေသနည်း?"**
   - *အဓိက အဖြေအချက်များ:* [Module 00](../00-fundamentals/README.my.md) မှ `M/M/1` queueing (`W ∝ 1/(1 - ρ)`) နှင့် capacity planning ကို ချိတ်ဆက်ရှင်းပြပါ—utilization `~70%` အထက်တွင် သေးငယ်သော arrival bursts သို့မဟုတ် GC pauses များကပင် queue ကို အဆမတန် စုပုံစေသည်; ထို့ပြင် rolling deployments သို့မဟုတ် AZ `1` ခု ဆုံးရှုံးချိန်အတွက် `50%–65%` target utilization headroom မဖြစ်မနေ လိုအပ်သည်။

---

## 11. တရားဝင် ရည်ညွှန်းချက်များနှင့် ဆက်လက်လေ့လာရန် (Official References and Further Reading)

1. **Google SRE Book — Service Level Objectives (Ch. 4) & Embracing Risk (Ch. 3):** Betsy Beyer et al. — https://sre.google/sre-book/service-level-objectives/
2. **Google SRE Workbook — Implementing SLOs & Alerting on SLOs (Burn-Rate Math):** Betsy Beyer et al. — https://sre.google/workbook/alerting-on-slos/
3. **AWS Well-Architected Framework — Reliability Pillar (RPO, RTO, Workload Planning):** Amazon Web Services — https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/welcome.html
4. **Google Cloud Architecture Framework — Reliability & Capacity Planning:** Google Cloud — https://cloud.google.com/architecture/framework/reliability
5. **AWS Builders' Library — Availability and Beyond (Dependencies & Redundancy Math):** Amazon Web Services — https://aws.amazon.com/builders-library/
6. **NIST SP 800-34 Rev. 1 — Contingency Planning Guide (RPO & RTO Definitions):** National Institute of Standards and Technology — https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final
