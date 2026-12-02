# Module 00: အခြေခံသဘောတရားများနှင့် Distributed Systems Core (Fundamentals & Distributed Systems Core)

> **Module ID:** `00-fundamentals`
> **ဘာသာစကား (Language):** မြန်မာ (Burmese) — [English Version](README.md)
> **အခြေအနေ (Status):** `In Review`
> **ကြိုတင်လေ့လာရန် (Prerequisites):** `မရှိပါ (None)`
> **ခန့်မှန်းလေ့လာချိန်:** `၃–၄ နာရီ`

---

## 1. ခြုံငုံသုံးသပ်ချက်နှင့် သင်ယူမှုရည်ရွယ်ချက်များ (Overview and Learning Objectives)

ကြီးမားသော software system တိုင်းသည် နောက်ဆုံးတွင် တူညီသော ရူပဗေဒနှင့် သင်္ချာဆိုင်ရာ ကန့်သတ်ချက်များနှင့် ရင်ဆိုင်ရတတ်သည်—အလင်းအလျင်အကန့်အသတ်ဖြင့် ချိတ်ဆက်ရသော network latency၊ အကန့်အသတ်ရှိသော CPU/memory/I/O queue များ၊ hardware တစ်စိတ်တစ်ပိုင်း ပျက်ယွင်းမှုများ (partial failures) နှင့် data လတ်ဆတ်မှု (freshness) နှင့် အသုံးပြုနိုင်မှု (availability) အကြား အခြေခံ ပဋိပက္ခတို့ ဖြစ်သည်။ ဤအခြေခံများကို ကျော်သွားသော အင်ဂျင်နီယာများသည် whiteboard ပေါ်တွင် သပ်ရပ်သော်လည်း production ထဲတွင် tail-latency amplification၊ retry storms သို့မဟုတ် split-brain writes များကြောင့် ပြိုလဲသွားသော architecture များကို ဒီဇိုင်းဆွဲမိတတ်ကြသည်။

ဤ module သည် လက်စွဲစာအုပ် (handbook) တစ်ခုလုံးတွင် အသုံးပြုမည့် တွက်ချက်မှုနှင့် distributed-systems ဝေါဟာရအခြေခံများကို တည်ဆောက်ပေးသည်။ ဤနေရာတွင် မိတ်ဆက်ထားသော စံဝေါဟာရ (canonical terms) များကို [Canonical Terminology Glossary](../_harness/glossary.md) တွင် မှတ်တမ်းတင်ထားသည်။

ဤ module ကို လေ့လာပြီးဆုံးပါက သင်သည် အောက်ပါတို့ကို လုပ်ဆောင်နိုင်မည် ဖြစ်သည်—
- **Latency** (`p50`, `p95`, `p99`, `p99.9` percentiles) နှင့် **Throughput** တို့၏ ကွာခြားချက်ကို ခွဲခြားသိမြင်နိုင်ပြီး parallel fan-out ကြောင့် tail latency မည်သို့ ဆပွားတိုးလာသည်ကို ရှင်းပြနိုင်မည်။
- **Little's Law** (`L = λ × W`) နှင့် **Amdahl's Law** တို့ကို အသုံးချ၍ concurrency pool များကို တွက်ချက်သတ်မှတ်ခြင်း၊ queue ပြည့်ကျပ်မှု (queue saturation) ကို ရှာဖွေခြင်းနှင့် scaling အမြင့်ဆုံးကန့်သတ်ချက် (ceilings) ကို ခန့်မှန်းနိုင်မည်။
- Eight Fallacies of Distributed Computing အပေါ် မှီခိုခြင်းမရှိဘဲ partial failures၊ clock skew၊ split-brain နှင့် cascading retry storms ကဲ့သို့သော distributed failure modes များကို စစ်ဆေးဖော်ထုတ်နိုင်မည်။
- Distributed data systems များကို **consistency spectrum** (linearizable, sequential, causal, session guarantees, eventual) အတိုင်း အမျိုးအစားခွဲခြားနိုင်ပြီး **CAP** နှင့် **PACELC** တို့ဖြင့် trade-offs များကို သုံးသပ်နိုင်မည်။
- QPS, concurrency, bandwidth နှင့် နှစ်ရှည် storage ပမာဏများအတွက် unit တိကျသော **back-of-the-envelope estimation** တွက်ချက်မှုများကို လျင်မြန်စွာ ပြုလုပ်နိုင်မည်။

---

## 2. အဓိကသဘောတရားများနှင့် Architecture ရှင်းလင်းချက်များ (Core Concepts and Architecture Explanations)

### 2.1 Single-Node ကန့်သတ်ချက်များနှင့် Distributed Systems သို့ ကူးပြောင်းခြင်း

Server တစ်လုံးတည်းသည် vertical ceilings များဖြင့် ကန့်သတ်ခံထားရသည်—CPU core အရေအတွက်၊ memory bandwidth၊ local NVMe IOPS၊ network interface throughput (NIC) နှင့် အရေးကြီးဆုံးမှာ တစ်ခုတည်းသော **fault domain** ဖြစ်နေခြင်းတို့ ဖြစ်သည်။ Node တစ်ခုမှ node များစွာသို့ ပြောင်းလဲခြင်းသည် အဓိက စွမ်းဆောင်ရည် ၂ ခုကို ဖွင့်လှစ်ပေးသည်—
1. **Capacity scaling:** Workload သည် စက်တစ်လုံး၏ စွမ်းရည်ထက် ကျော်လွန်လာသောအခါ compute နှင့် storage ကို စက်များစွာသို့ ခွဲဝေချထားခြင်း။
2. **Fault tolerance:** Redundancy မှတစ်ဆင့် စက်တစ်လုံး၊ rack တစ်ခု သို့မဟုတ် availability-zone (AZ) တစ်ခု ပျက်စီးမှုကို ခံနိုင်ရည်ရှိစေခြင်း။

Production architectures များတွင် system များကို အောက်ပါအတိုင်း ရှင်းလင်းစွာ ခွဲခြားထားလေ့ရှိသည်—
- **Stateless compute tiers:** တာရှည်ခံ local state ကို မသိမ်းဆည်းထားသော application servers များဖြစ်ပြီး မည်သည့် instance မဆို မည်သည့် request ကိုမဆို ဝန်ဆောင်မှုပေးနိုင်သဖြင့် load balancer နောက်တွင် horizontal scale-out ပြုလုပ်ရန် လွယ်ကူသည်။
- **Stateful storage & coordination tiers:** Nodes များအကြား state ကို သိမ်းဆည်းခြင်း သို့မဟုတ် ညှိနှိုင်းခြင်း ပြုလုပ်သော databases, caches နှင့် message brokers များဖြစ်ပြီး replication lag, partitioning နှင့် consensus တို့သည် အဓိက အင်ဂျင်နီယာ စိန်ခေါ်မှုများ ဖြစ်လာသည် ([Module 04](../04-databases/) နှင့် [Module 07](../07-scalability/) တွင် အသေးစိတ် လေ့လာနိုင်သည်)။

---

### 2.2 Latency, Throughput နှင့် Queueing သီအိုရီများ

#### Latency Percentiles နှင့် ပျမ်းမျှတန်ဖိုး (Averages)
- **Throughput** ဆိုသည်မှာ တစ်ယူနစ်အချိန်အတွင်း ပြီးမြောက်သော လုပ်ငန်းနှုန်းဖြစ်သည် (requests/sec `RPS`, queries/sec `QPS`, သို့မဟုတ် `MB/s`)။
- **Latency** ဆိုသည်မှာ request တစ်ခု ပေးပို့ချိန်မှ response ပြန်ရချိန်အထိ ကြာမြင့်ချိန်ဖြစ်သည်။

ပျမ်းမျှတန်ဖိုး (`mean`) သည် skew ဖြစ်နေသော production distribution များတွင် outliers များကို ဖုံးကွယ်ထားတတ်သည်။ Request ၉၉ ခုသည် `10 ms` ဖြင့် ပြီးစီးပြီး ၁ ခုသည် `2,000 ms` ကြာမြင့်ပါက ပျမ်းမျှ (`29.9 ms`) သည် ကောင်းမွန်ပုံပေါ်သော်လည်း အသုံးပြုသူ 1% သည် ၂ စက္ကန့်ကြာ နှေးကွေးမှုကို ခံစားရမည်ဖြစ်သည်။ ထို့ကြောင့် production engineers များသည် percentiles (`p50`, `p95`, `p99`, `p99.9`) ကို တိုင်းတာစောင့်ကြည့်ကြသည်။

**Fan-Out Calls များတွင် Tail Latency ဆပွားတိုးလာခြင်း (Tail Latency Amplification):**
User request တစ်ခုက သီးခြား downstream services `N` ခု (သို့မဟုတ် database shards `N` ခု) ထံသို့ တစ်ပြိုင်နက် (parallel) fan-out ခေါ်ဆိုသောအခါ **အနှေးဆုံး** leaf service ပြန်ဖြေမှသာ parent request ပြီးဆုံးနိုင်သည်။ Leaf တစ်ခုချင်းစီသည် သီးခြားလွတ်လပ်ပြီး ၎င်း၏ `p99` threshold (`P(fast) = 0.99`) အတွင်း ပြီးမြောက်သည်ဟု ယူဆပါက—

```text
P(all N leaves respond within p99) = 0.99 ^ N
P(at least 1 leaf exceeds p99)     = 1 - 0.99 ^ N
```

- `N = 1` တွင်: parent requests များ၏ `1%` သည် `p99` tail ကို ထိသည်။
- `N = 20` တွင်: parent requests များ၏ `1 - 0.99^20 ≈ 18.2%` သည် tail ကို ထိသည်။
- `N = 100` တွင်: parent requests များ၏ `1 - 0.99^100 ≈ 63.4%` သည် tail ကို ထိသည်။

#### Little's Law (`L = λ × W`)
Little's Law သည် request ဝင်ရောက်မှုနှင့် ဝန်ဆောင်မှုပေးချိန် distribution မည်သို့ပင်ဖြစ်စေ တည်ငြိမ်သော queueing system တိုင်းအတွက် မှန်ကန်သည်—

```text
L = λ × W
```
- `L`: System အတွင်း တစ်ပြိုင်နက် လုပ်ဆောင်နေဆဲ (in-flight) requests ပျမ်းမျှအရေအတွက် (Concurrency)။
- `λ` (lambda): ပျမ်းမျှ request ဝင်ရောက်နှုန်း (requests/sec)။
- `W`: ပျမ်းမျှ response ကြာချိန် / latency (စက္ကန့်ဖြင့်)။

**Production တွင် အရေးကြီးရခြင်း အကြောင်းရင်း:** API တစ်ခုသည် `λ = 2,000 req/s` ကို `W = 0.020 s` (`20 ms`) ဖြင့် ကိုင်တွယ်နေပါက ပျမ်းမျှ concurrency သည် `L = 40` in-flight requests ဖြစ်သည်။ အကယ်၍ downstream database lock တစ်ခုကြောင့် traffic မတက်ဘဲ `W` သည် `0.500 s` (`500 ms`) သို့ တက်သွားပါက `L` သည် 25× မြင့်တက်ပြီး `1,000` concurrent requests ဖြစ်သွားမည်—QPS မတိုးမီပင် worker thread pools, DB connections နှင့် memory များ ကုန်ခန်းသွားစေသည်။

`M/M/1` queue ခန့်မှန်းချက်တွင် utilization `ρ = λ / μ` (`μ` သည် service capacity) နှင့်အတူ ပျမ်းမျှ response time သည် linear မဟုတ်ဘဲ ထိုးတက်လာသည်—

```text
W ≈ (1 / μ) / (1 - ρ)
```

Utilization `ρ` သည် ~70–80% ကို ကျော်လွန်သည်နှင့် queue စောင့်ဆိုင်းချိန်သည် "hockey-stick" ပုံစံ မတ်စောက်စွာ တက်လာပြီး `p99` latency ကို အလျင်အမြန် မြင့်တက်စေသည်။

#### Amdahl's Law နှင့် Universal Scalability Law
CPU cores သို့မဟုတ် worker nodes များ ထပ်ထည့်ရုံဖြင့် workload ၏ serial (တစ်ခုပြီးမှတစ်ခု လုပ်ရသော) အပိုင်းကို အကန့်အသတ်မဲ့ မြန်ဆန်အောင် မလုပ်နိုင်ပါ။ **Amdahl's Law** သည် workers `s` ခုဖြင့် parallel လုပ်နိုင်သော အပိုင်း `p` ၏ အမြင့်ဆုံး speedup `S(s)` ကို ကန့်သတ်ထားသည်—

```text
S(s) = 1 / ((1 - p) + p / s)
```
လုပ်ငန်း၏ `95%` ကို parallel လုပ်နိုင်လျှင်ပင် (`1 - p = 0.05`) workers အနန္တ (`s -> ∞`) ထည့်သော်လည်း ကျန်ရှိနေသော `5%` serial bottleneck (ဥပမာ- global lock၊ single primary DB writer သို့မဟုတ် coordination step) ကြောင့် အမြင့်ဆုံး speedup သည် `1 / 0.05 = 20×` ထက် မကျော်နိုင်ပါ။

Neil Gunther ၏ **Universal Scalability Law (USL)** သည် contention (`α`) အပြင် cross-node synchronization အတွက် **coherency penalty (`β`)** ကို ထပ်ပေါင်းထည့်ထားသည်—

```text
C(N) = N / (1 + α(N - 1) + β × N(N - 1))
```
`β × N(N - 1)` သည် quadratic အလျင်ဖြင့် ကြီးထွားသောကြောင့် တင်းကျပ်စွာ ချိတ်ဆက်နေသော nodes များ (chatty distributed locks သို့မဟုတ် multi-master synchronous writes ကဲ့သို့) ကို အလွန်အကျွံ scale လုပ်ပါက **retrograde scaling**—nodes ထပ်ထည့်လေ စုစုပေါင်း throughput ကျဆင်းလေ ဖြစ်လာတတ်သည်။

#### Architect တိုင်း သိထားသင့်သော Latency ကိန်းဂဏန်းများ (Orders of Magnitude)
ခေတ်မီ hardware နှင့် cloud network latencies များသည် orders of magnitude 7 ခုကျော် ကွာခြားသည် (Jeff Dean / Peter Norvig ၏ ဂန္ထဝင်ကိန်းဂဏန်းများ၊ Brendan Gregg ၏ systems performance ရည်ညွှန်းချက်များနှင့် ခေတ်မီ NVMe/cloud network တိုင်းတာချက်များအပေါ် အခြေခံသည်)—

| လုပ်ဆောင်ချက် (Operation) | ခန့်မှန်း Latency | နှိုင်းယှဉ်စကေး (L1 = 1 s ဟုယူသော်) |
| :--- | :--- | :--- |
| L1 cache reference | `~0.5–1 ns` | `1 s` |
| Main memory (DRAM) access | `~80–100 ns` | `~2 min` |
| NVMe SSD random 4 KiB read | `~20–100 µs` | `~1–2 days` |
| Intra-AZ network round-trip (same datacenter) | `~0.1–0.5 ms` | `~3–10 days` |
| Cross-AZ network round-trip (same region) | `~0.5–2 ms` | `~2–6 weeks` |
| Cross-continent WAN round-trip (US-East <-> EU-West) | `~70–90 ms` | `~4–6 years` |
| Trans-Pacific WAN round-trip (US-West <-> Tokyo) | `~110–150 ms` | `~7–9 years` |

*အဓိက သင်ခန်းစာ:* Cross-region synchronous round-trip တစ်ကြိမ် (`~80 ms`) သည် DRAM lookup အကြိမ် **800,000** ခန့်နှင့် အချိန်ကုန်ခြင်း တူညီသည်။ Wide-area round-trips များကို လျှော့ချခြင်းသည် latency အတွက် အထိရောက်ဆုံး optimization ဖြစ်လေ့ရှိသည်။

---

### 2.3 Network နှင့် Node ပျက်ယွင်းမှုပုံစံများ (Failure Models)

Single-process ခေါ်ဆိုမှုများနှင့် မတူဘဲ distributed systems များသည် packets များ နှောင့်နှေးခြင်း၊ အစဉ်လွဲခြင်း၊ နှစ်ထပ်ဖြစ်ခြင်း သို့မဟုတ် သတိပေးချက်မရှိဘဲ ပျောက်ဆုံးခြင်းတို့ ဖြစ်နိုင်သော **asynchronous networks** ပေါ်တွင် အလုပ်လုပ်သည်။ အင်ဂျင်နီယာများသည် **Eight Fallacies of Distributed Computing** (Peter Deutsch et al.) ကို ရှောင်ရှား၍ ဒီဇိုင်းဆွဲရမည်—
1. Network သည် ယုံကြည်စိတ်ချရသည် (reliable)။
2. Latency သည် သုညဖြစ်သည်။
3. Bandwidth သည် အကန့်အသတ်မရှိ (infinite)။
4. Network သည် လုံခြုံသည် (secure)။
5. Topology သည် မပြောင်းလဲ။
6. Administrator တစ်ဦးတည်းသာ ရှိသည်။
7. Transport cost သည် သုညဖြစ်သည်။
8. Network သည် တစ်သားတည်းဖြစ်သည် (homogeneous)။

အရေးကြီးသော production failure modes များတွင် အောက်ပါတို့ ပါဝင်သည်—
- **Partial Failure:** အခြား nodes များ ကောင်းမွန်စွာ အလုပ်လုပ်နေချိန်တွင် အချို့ nodes သို့မဟုတ် links များ ပျက်စီးခြင်း—ထို့ကြောင့် ခေါ်ဆိုသူ (caller) သည် လုံးဝရပ်သွားသော peer နှင့် နှေးကွေးနေသော peer သို့မဟုတ် ACK ပျောက်သွားခြင်းတို့ကို ခွဲခြားရန် မဖြစ်နိုင်ပေ။
- **Clock Skew နှင့် Drift:** Physical quartz clocks များသည် အချိန်လွဲတတ်ပြီး (`~10–50 ppm`) NTP ပြင်ဆင်မှုများကြောင့် နောက်ပြန် သို့မဟုတ် ရှေ့သို့ ခုန်တတ်သည်။ Bounded uncertainty hardware (Google TrueTime ၏ GPS + atomic clocks ကဲ့သို့) မပါဘဲ wall-clock timestamps (`time.time()`) ဖြင့် စက်များအကြား causal event ordering ကို တိကျစွာ မသတ်မှတ်နိုင်ပါ။
- **Split-Brain:** Network partition တစ်ခုက cluster ကို ၂ ခြမ်းခွဲလိုက်သောအခါ တစ်ဖက်စီက အခြားတစ်ဖက် သေဆုံးသွားပြီဟု ယူဆပြီး ကိုယ်ပိုင် leader ရွေးကောက်တင်မြှောက်ကြသဖြင့် quorums သို့မဟုတ် epoch/fencing tokens များဖြင့် မတားဆီးပါက ကွဲလွဲသော writes များ ဖြစ်ပေါ်စေသည်။
- **Retry Storms & Cascading Failures:** Downstream latency တက်လာသောအခါ client များက failed/timed-out requests များကို ထပ်ခါတလဲလဲ retry လုပ်သဖြင့် ဝင်လာသော load ကို ဆပွားများစေပြီး (ဥပမာ- 3× retries သည် 30% overload ကို 300% load ဖြစ်စေသည်) ကျန်းမာသော instances များပါ တစ်ခုပြီးတစ်ခု ပြိုလဲစေသည်။

---

### 2.4 Distributed Consistency Models

State ကို nodes များစွာတွင် replicate လုပ်ထားသောအခါ **consistency** သည် concurrent သို့မဟုတ် ယခင် writes များနှင့် နှိုင်းယှဉ်၍ read operation တစ်ခုက မည်သည့်တန်ဖိုးကို မြင်တွေ့ခွင့်ရှိသည်ကို သတ်မှတ်ပေးသည်—

1. **Linearizability (Strong Consistency):** Data ၏ atomic copy တစ်ခုတည်းသာ ရှိသကဲ့သို့ ပြုမူသည်။ Write တစ်ခု ပြီးဆုံးသွားသည်နှင့် **နောက်ဆက်တွဲ reads အားလုံး** သည် ထို write (သို့မဟုတ် ပိုသစ်သော write) ကို တစ်ကမ္ဘာလုံးအတိုင်းအတာဖြင့် မြင်ရသည်။ Leader election, distributed locks နှင့် inventory/balance နှုတ်ယူမှုများအတွက် လိုအပ်သည်။
2. **Sequential Consistency:** Nodes အားလုံးသည် operations များကို တူညီသော global total order ဖြင့် မြင်တွေ့ရပြီး client တစ်ဦးချင်းစီ၏ operations များသည် ၎င်း၏ program order အတိုင်း ပေါ်လာသည်—သို့သော် real-time wall-clock နယ်နိမိတ်များနှင့် အတိအကျ ကိုက်ညီရန် မလိုအပ်ပေ။
3. **Causal Consistency:** အကြောင်းအကျိုး ဆက်စပ်နေသော operations များ (ဥပမာ- post တစ်ခုဖတ်ပြီးမှ comment ရေးခြင်း) ကို nodes အားလုံးက တူညီသော အစီအစဉ်အတိုင်း မြင်ရပြီး၊ ဆက်စပ်မှုမရှိသော concurrent operations များကိုမူ ကွဲပြားသော အစီအစဉ်ဖြင့် မြင်နိုင်သည်။
4. **Client-Centric Session Guarantees:**
   - *Read-Your-Writes:* User တစ်ဦးသည် မိမိကိုယ်တိုင် ပြောင်းလဲလိုက်သော update ကို အမြဲပြန်မြင်ရသည်။
   - *Monotonic Reads:* User တစ်ဦးသည် version `v2` ကို ဖတ်ပြီးပါက နောက်ပိုင်း reads များသည် ပိုဟောင်းသော version `v1` သို့ နောက်ပြန်မကျသွားရပါ။
5. **Eventual Consistency:** Write အသစ်များ ရပ်တန့်သွားပါက replicas များသည် နောက်ဆုံးတွင် တူညီသော တန်ဖိုးတစ်ခုတည်းသို့ စုစည်းသွားသည် (converge)။ Coordination latency အနည်းဆုံးဖြစ်သော်လည်း application က ချက်ချင်းမြင်ရမည်ဟု ယူဆထားပါက anomaly အန္တရာယ် အများဆုံးဖြစ်သည်။

---

### 2.5 CAP နှင့် PACELC သီအိုရီများ

- **CAP Theorem (Brewer; Gilbert & Lynch, 2002 တွင် သင်္ချာနည်းဖြင့် သက်သေပြ):** Asynchronous distributed data store တစ်ခုတွင် **network partition (`P`)** ဖြစ်ပေါ်သောအခါ system သည် အောက်ပါ ၂ ခုအနက် တစ်ခုကို ရွေးချယ်ရမည်—
  - **Consistency (`C` — အတိအကျဆိုသော် linearizability):** Stale သို့မဟုတ် ကွဲလွဲသော data မပေးမိစေရန် minority/partitioned ဘက်မှ writes/reads များကို ငြင်းပယ်ခြင်း သို့မဟုတ် ပိတ်ဆို့ခြင်း။
  - **Availability (`A`):** Stale data ပြန်ပေးခြင်း သို့မဟုတ် ကွဲလွဲသော writes လက်ခံခြင်း ဖြစ်နိုင်သော်လည်း မပျက်စီးသေးသော node ထံ ရောက်လာသည့် request တိုင်းအတွက် error မဟုတ်သော response ပြန်ပေးခြင်း။
  - *Nodes များအကြား "CA" ဟူသည် အဘယ်ကြောင့် မဖြစ်နိုင်သနည်း-* လက်တွေ့ networks များတွင် partitions (`P`) သည် တစ်ချိန်ချိန်တွင် မဖြစ်မနေ ကြုံတွေ့ရသောကြောင့် distributed stores များသည် partition ကာလအတွင်း `CP` သို့မဟုတ် `AP` သာ ဖြစ်နိုင်သည်။

- **PACELC Theorem (Daniel Abadi, 2012):** CAP သည် ဖြစ်ခဲသော partition အခြေအနေကိုသာ ဖော်ပြသည်။ PACELC သည် ပုံမှန်အလုပ်လုပ်ချိန်ကိုပါ ဖော်ပြသည်—
  > **If** there is a **P**artition, trade off **A**vailability vs. **C**onsistency; **E**lse (ပုံမှန်အခြေအနေ), trade off **L**atency vs. **C**onsistency.

  - **PC/EC:** အမြဲတမ်း linearizable ဖြစ်ပြီး ကျန်းမာနေချိန်တွင်ပင် cross-node replication/quorum latency ကို ပေးဆပ်ရသည် (ဥပမာ- Google Spanner, `etcd`, ZooKeeper)။
  - **PA/EL:** Partition ဖြစ်ချိန်တွင် available ဖြစ်နေပြီး ပုံမှန်အခြေအနေတွင် local/async replicas များမှ ရေး/ဖတ်ခြင်းဖြင့် latency ကို အနည်းဆုံးထားသည် (ဥပမာ- Cassandra default `ONE`, Dynamo-style eventual mode)။
  - **PC/EL သို့မဟုတ် PA/EC:** ချိန်ညှိနိုင်သော hybrid configurations များ (ဥပမာ- DynamoDB သည် ပုံမှန်အားဖြင့် `EL` eventual reads ပေးပြီး request အလိုက် `EC` strongly consistent reads ကို ရွေးချယ်နိုင်သည်)။

---

### 2.6 Back-of-the-Envelope Estimation Toolkit

Back-of-the-envelope တွက်ချက်မှုသည် စကေးနှင့် ဖြစ်နိုင်ခြေကို စစ်ဆေးသည့် **sanity check** တစ်ခုဖြစ်သည် (အသေးစိတ် capacity planning ကို [Module 01](../01-requirements/) တွင် ဆက်လက်လေ့လာပါမည်)။ ယူဆချက်များနှင့် units များကို အမြဲတမ်း ရှင်းလင်းစွာ ဖော်ပြပါ—

- **အချိန် စံနှုန်းများ:** `1 day = 86,400 s ≈ 10^5 s`; `1 month ≈ 2.6 × 10^6 s`; `1 year ≈ 3.15 × 10^7 s`။
- **Binary (IEC) နှင့် Decimal (SI) prefixes:**
  - Memory နှင့် OS storage များသည် binary ဖြင့် ဖော်ပြလေ့ရှိသည် (`1 KiB = 1,024 B`, `1 MiB ≈ 1.05 MB`, `1 GiB ≈ 1.07 GB`, `1 TiB ≈ 1.10 TB`)။
  - Networking သည် အမြဲတမ်း decimal bits/sec ကို သုံးသည် (`1 Mbps = 10^6 bits/s = 125,000 bytes/s = 0.125 MB/s`)။
- **Peak QPS နှင့် Average QPS:**
  - `Average QPS = Daily Requests / 86,400`။
  - Production traffic သည် နေ့စဉ် အတက်အကျရှိသောကြောင့် compute နှင့် network headroom တွက်ချက်ရာတွင် `2×–5×` peak multiplier (သို့မဟုတ် flash-sale/live-event spikes များအတွက် `10×+`) ကို အသုံးပြုပါ။

---

## 3. Mermaid Architecture Diagrams

### 3.1 Distributed System တစ်ခု၏ ဖွဲ့စည်းပုံနှင့် Failure Boundaries

*ရှင်းလင်းချက် (Caption):* Client traffic သည် public WAN ကို ဖြတ်၍ edge DNS/CDN နှင့် load balancers မှတစ်ဆင့် horizontally scalable ဖြစ်သော stateless compute instances များသို့ ရောက်ရှိသည်။ Stateful persistence အပိုင်းတွင် low-latency cache lookups၊ synchronous leader writes၊ asynchronous read replicas နှင့် queued background work ဟူ၍ ခွဲခြားထားပြီး မြှားတစ်ခုချင်းစီသည် သီးခြား network boundary နှင့် latency/failure domain တစ်ခုစီကို ကိုယ်စားပြုသည်။ ([Standalone `.mmd` source](../../diagrams/00-distributed-system-anatomy.mmd))

```mermaid
flowchart LR
    Client["Client Device (Browser / Mobile)"] -->|"HTTPS / TLS (Public WAN)"| Edge["Edge DNS & CDN (Anycast)"]
    Edge -->|"L4/L7 Load Balancing"| Gateway["API Gateway / Reverse Proxy"]

    subgraph Compute["Stateless Compute Tier (Horizontally Scalable)"]
        App1["App Instance 1"]
        App2["App Instance 2"]
        AppN["App Instance N"]
    end

    Gateway --> App1
    Gateway --> App2
    Gateway --> AppN

    subgraph State["Stateful Data & Messaging Tier (Fault-Isolated)"]
        Cache["Distributed Cache (In-Memory)"]
        Primary["Primary DB Shard (Leader)"]
        Replica["Read Replica (Follower)"]
        Queue["Event Broker / Queue"]
    end

    App1 -->|"Low-Latency Read (< 2 ms)"| Cache
    App1 -->|"Sync Write (ACID / Quorum)"| Primary
    App2 -->|"Read Query (May Lag)"| Replica
    Primary -.->|"Async Replication Stream"| Replica
    AppN -.->|"Async Event Publish"| Queue
```

### 3.2 PACELC Trade-Off ဆုံးဖြတ်ချက် စီးဆင်းပုံ (Decision Flow)

*ရှင်းလင်းချက် (Caption):* Network partition (`P`) ဖြစ်ပေါ်နေစဉ် data store တစ်ခုသည် availability (`PC`) သို့မဟုတ် linearizability (`PA`) တစ်ခုခုကို စွန့်လွှတ်ရသည်။ ပုံမှန်အခြေအနေ (`E`) တွင်မူ ညှိနှိုင်းမှု latency အပို (`EC`) နှင့် မြန်ဆန်သော local/async operations (`EL`) အကြား ရွေးချယ်ရသည်။ ([Standalone `.mmd` source](../../diagrams/00-cap-pacelc-decision.mmd))

```mermaid
flowchart TD
    Start["Distributed Data Store Operation"] --> Partition{"Network Partition (P) Present?"}

    Partition -->|"Yes (Must Choose C vs A)"| CapChoice{"System Priority Under Partition"}
    CapChoice -->|"Reject Stale / Divergent Writes (PC)"| PC["CP Behavior (e.g., etcd, ZooKeeper, Spanner)"]
    CapChoice -->|"Serve Potentially Stale Data (PA)"| PA["AP Behavior (e.g., Cassandra, Dynamo-style)"]

    Partition -->|"No (Normal Operation: Else E)"| ElseChoice{"Normal-State Priority (L vs C)"}
    ElseChoice -->|"Minimize Read/Write Latency (EL)"| EL["Low Latency via Local/Async Replicas (e.g., Cassandra, DynamoDB default)"]
    ElseChoice -->|"Guarantee Linearizable Reads (EC)"| EC["Strong Consistency via Quorum/Leader Sync (e.g., Spanner, Raft KV)"]
```

### 3.3 Parallel Fan-Out Tail Latency နှင့် Hedged Request ဖြေရှင်းနည်း

*ရှင်းလင်းချက် (Caption):* Parallel fan-out တွင် နှေးကွေးသော `p99` leaf service တစ်ခု (`140 ms`) သည် တစ်ခုလုံး၏ response (`142 ms`) ကို ကြန့်ကြာစေသည်။ တိုတောင်းသော အချိန်ကန့်သတ်ချက် (`20 ms`) ကျော်ပါက hedged backup RPC ပေးပို့ခြင်းဖြင့် အပို read load အနည်းငယ်သာ ကုန်ကျစေပြီး end-to-end latency ကို `~34 ms` အတွင်း ထိန်းချုပ်နိုင်သည်။ ([Standalone `.mmd` source](../../diagrams/00-tail-latency-fanout.mmd))

```mermaid
sequenceDiagram
    participant C as Client
    participant Agg as Aggregator Service
    participant S1 as Leaf Service 1 (Fast: 8 ms)
    participant S2 as Leaf Service 2 (Fast: 10 ms)
    participant S3 as Leaf Service 3 (Slow p99: 140 ms)
    participant S3b as Leaf Service 3 Replica (Hedged: 12 ms)

    Note over C,S3: Unhedged Parallel Fan-Out (Total Latency = max(leaf latencies))
    C->>Agg: GET /dashboard
    par Parallel RPC Dispatch
        Agg->>S1: RPC GetProfile()
        Agg->>S2: RPC GetPreferences()
        Agg->>S3: RPC GetRecommendations()
    end
    S1-->>Agg: 200 OK (8 ms)
    S2-->>Agg: 200 OK (10 ms)
    S3-->>Agg: 200 OK (140 ms - GC pause / contention)
    Agg-->>C: 200 OK (142 ms total)

    Note over C,S3b: Hedged Request Mitigation (Fire backup if > p95 threshold)
    C->>Agg: GET /dashboard
    Agg->>S3: RPC GetRecommendations() [Primary]
    Note right of Agg: Timer expires at 20 ms without reply
    Agg->>S3b: RPC GetRecommendations() [Hedged Copy]
    S3b-->>Agg: 200 OK (12 ms after hedge)
    Agg-->>C: 200 OK (~34 ms total, cancel slow primary)
```

---

## 4. လက်တွေ့ Production Engineering ဖြစ်ရပ်များ (Real-World Engineering Scenarios)

### ဖြစ်ရပ် ၁: Microservice ခွဲထုတ်ရာမှ `p99` Latency အဆမတန် မြင့်တက်ခြင်း
- **အခြေအနေ (Context):** အဖွဲ့တစ်ဖွဲ့သည် e-commerce home page monolith ကို microservices ၂၅ ခု (pricing, inventory, recommendations, promotions, reviews စသည်) ဆီသို့ fan-out ခေါ်ဆိုသော API aggregator အဖြစ် ခွဲထုတ်လိုက်သည်။ Service အဖွဲ့တစ်ခုချင်းစီက `p50 = 10 ms` နှင့် `p99 = 120 ms` ဖြင့် ကောင်းမွန်နေကြောင်း အစီရင်ခံကြသည်။
- **ပြဿနာ (Failure Mode):** တစ်ခုချင်းစီ၏ `p99` သည် လက်ခံနိုင်ဖွယ် ရှိသော်လည်း ပေါင်းစပ် page loads များ၏ `1 - 0.99^25 ≈ 22.2%` သည် အနည်းဆုံး `p99` နှေးကွေးသော leaf တစ်ခုကို စောင့်ဆိုင်းနေရသည်။ User ၄ ဦးလျှင် ၁ ဦးနီးပါးသည် `> 120 ms` backend latency ကို ကြုံတွေ့ရသည်။
- **ဖြေရှင်းနည်း (Mitigation):** Idempotent reads များအတွက်သာ **hedged requests** ကို အသုံးပြုခြင်း (`p95` threshold တွင် စတင်ပြီး retry budget ဖြင့် ကန့်သတ်ထားခြင်း)၊ leaf တစ်ခုချင်းစီအတွက် တင်းကျပ်သော timeout နှင့် **graceful degradation** သတ်မှတ်ခြင်း (`30 ms` budget ကျော်ပါက cached recommendations ပြန်ပေးခြင်း) နှင့် coarse-grained BFF endpoints များဖြင့် fan-out depth ကို လျှော့ချခြင်း။

### ဖြစ်ရပ် ၂: Profile ပြင်ဆင်ပြီး ချက်ချင်း Refresh လုပ်ရာတွင် မူလအဟောင်း ပြန်ပေါ်နေခြင်း
- **အခြေအနေ (Context):** Global SaaS app တစ်ခုသည် user settings များကို primary region (`us-east-1`) တစ်ခုတည်းသို့ ရေးသားပြီး reads များကို `~150–400 ms` asynchronous replication lag ရှိသော local read replicas (`eu-west-1`, `ap-southeast-1`) များမှ ဝန်ဆောင်မှုပေးသည်။
- **ပြဿနာ (Failure Mode):** ဥရောပမှ user တစ်ဦးသည် billing email ကို ပြောင်းလဲပြီး `200 OK` ရရှိကာ settings page ကို ချက်ချင်း reload လုပ်လိုက်သည်။ ၎င်း၏ `GET` request သည် replication မရောက်မီ `eu-west-1` သို့ ရောက်သွားသဖြင့် email အဟောင်းကိုသာ မြင်တွေ့ရသည်။ User က data ပျောက်သွားသည်ထင်ပြီး ထပ်မံ submit လုပ်မိတော့သည်။
- **ဖြေရှင်းနည်း (Mitigation):** **Read-Your-Writes** consistency ကို အာမခံပေးခြင်း—`POST` response တွင် monotonic write timestamp/LSN token ပြန်ပေးခြင်း (သို့မဟုတ် TTL တိုတောင်းသော "recently updated" session cookie သိမ်းထားခြင်း) ဖြင့် ခေတ္တအတွင်း ဝင်လာသော reads များကို primary သို့ ပို့ခြင်း သို့မဟုတ် replica ၏ applied LSN မီသည်အထိ စောင့်ဆိုင်းစေခြင်း။

### ဖြစ်ရပ် ၃: မသိသာသော DB Lock ကြောင့် Concurrency ကုန်ခန်းပြီး Retry Storm ဖြစ်ပွားခြင်း
- **အခြေအနေ (Context):** Order service တစ်ခုသည် `λ = 1,500 req/s` ကို `W = 20 ms` ဖြင့် ကိုင်တွယ်နေပြီး connection pool `100` အနက် active DB connections `L = 30` သာ သုံးစွဲနေသည်။ Index မပါသော migration တစ်ခုကြောင့် hot table သည် query တစ်ခုလျှင် `400 ms` lock ကျသွားသည်။
- **ပြဿနာ (Failure Mode):** Little's Law အရ လိုအပ်သော concurrency သည် `1,500 × 0.400 = 600` connections သို့ ခုန်တက်သွားပြီး `100`-connection pool ကို ချက်ချင်း ကုန်ခန်းသွားစေသည်။ ဝင်လာသော requests များ queue ထဲတွင် ပိတ်မိကာ `1 s` client timeout ဖြစ်သွားပြီး client SDKs များက အလိုအလျောက် retry ၃ ကြိမ် ပြုလုပ်သဖြင့် arrival rate သည် `4,500 req/s` ဖြစ်သွားကာ migration ပြီးဆုံးသွားသည့်တိုင် system ကို ပြန်မထနိုင်အောင် ဖိနှိပ်ထားတော့သည်။
- **ဖြေရှင်းနည်း (Mitigation):** Queue အရှည်ကို ကန့်သတ်ခြင်း၊ request deadlines ထက် တိုသော connection-acquisition timeouts သတ်မှတ်ခြင်း၊ exponential backoff with jitter + circuit breakers ထည့်သွင်းခြင်းနှင့် client **retry budgets** သတ်မှတ်ခြင်း ([Module 08](../08-reliability/) တွင် အသေးစိတ် ဖော်ပြထားသည်)။

---

## 5. ဒီဇိုင်းဆုံးဖြတ်ချက်များနှင့် Trade-Offs (Design Decisions and Trade-Offs)

### Trade-Off Matrix 1: Consistency Model ရွေးချယ်မှု

| ဆုံးဖြတ်ချက် ရှုထောင့် | Strong / Linearizable (`CP` / `EC`) | Causal / Session (`Read-Your-Writes`) | Eventual (`AP` / `EL`) |
| :--- | :--- | :--- | :--- |
| **Read/Write Latency** | ပိုများသည် (leader round-trip သို့မဟုတ် quorum consensus လိုအပ်) | အသင့်အတင့်/နည်းသည် (local replicas + token/session pinning) | အနည်းဆုံး (အနီးဆုံး replica မှ ချက်ချင်း ဝန်ဆောင်မှုပေး) |
| **Partition ဖြစ်ချိန် Availability** | Minority/partitioned ဘက်မှ writes/reads များကို ငြင်းပယ်သည် | Reads အတွက် မြင့်မားသည်; writes များ primary သို့ ချိတ်ဆက်ရနိုင်သည် | အမြင့်ဆုံး (နှစ်ဖက်စလုံးက reads/writes လက်ခံနိုင်) |
| **Conflict ကိုင်တွယ်မှု** | Serialization/consensus ဖြင့် ကြိုတင်တားဆီးထားသည် | Causal ordering က မှီခိုမှုအစဉ်ကို ထိန်းသိမ်းပေးသည် | Application က ပြန်လည်ညှိနှိုင်းရမည် (LWW, CRDTs, conflict resolution) |
| **သင့်လျော်သော Workloads** | ငွေစာရင်း (Ledgers), inventory နှုတ်ယူမှု, distributed locks, unique usernames | User profiles, social comments/replies, collaborative metadata | View counters, analytics feeds, CDN edge state, product catalogs |

### Trade-Off Matrix 2: Scaling နှင့် ဆက်သွယ်ရေး နယ်နိမိတ်များ

| ရွေးချယ်မှု | အားသာချက် | အားနည်းချက် / မမြင်ရသော ကုန်ကျစရိတ် | မည်သည့်အချိန်တွင် ရွေးချယ်မလဲ |
| :--- | :--- | :--- | :--- |
| **Vertical Scale-Up** | Distributed coordination မလို၊ intra-node latency နည်း၊ transactions ရိုးရှင်း | Hardware အမြင့်ဆုံးကန့်သတ်ချက်ရှိ၊ single fault domain၊ high-end SKUs စျေးကြီး | Dataset/QPS သည် node ၁–၂ လုံးပေါ်တွင် သက်သောင့်သက်သာ ဆံ့နေချိန် (HA အတွက် replicas မလိုမီ) |
| **Horizontal Scale-Out** | Elastic capacity၊ multi-AZ fault isolation၊ commodity hardware သုံးနိုင် | Network serialization overhead၊ sharding ရှုပ်ထွေးမှု၊ partial failures | Workload သည် စက်တစ်လုံး၏ I/O/CPU ထက် ကျော်လွန်ချိန် သို့မဟုတ် zero-downtime HA လိုအပ်ချိန် |
| **Synchronous RPC** | Request-response ထိန်းချုပ်မှု ရိုးရှင်း၊ error ကို ချက်ချင်းသိနိုင် | အချိန်ချင်း တင်းကျပ်စွာ ချိတ်ဆက်မှု (tight temporal coupling); downstream နှေးကွေးမှုကို ကူးစက်စေ (Little's Law) | Caller သည် user ထံ ချက်ချင်းပြန်ဖြေရန် ထိုရလဒ်ကို အမှန်တကယ် လိုအပ်ချိန် |
| **Asynchronous Messaging** | Availability ကို ခွဲထုတ်ပေး၊ buffering ဖြင့် traffic spikes များကို စုပ်ယူနိုင် | Eventual consistency၊ duplicate delivery ကိုင်တွယ်ရန် လိုအပ်၊ debugging ပိုခက် | Side effects များ (emails, analytics, billing webhooks) ကို out-of-band ဖြင့် နောက်မှ ပြီးမြောက်နိုင်ချိန် |

---

## 6. နည်းပညာ နှိုင်းယှဉ်ချက်များ (Technology Comparisons)

လက်တွေ့ production systems များသည် **PACELC** space ထဲတွင် မည်သည့်နေရာ၌ ရှိနေသည်ကို နားလည်ခြင်းက database ရွေးချယ်မှု မှားယွင်းခြင်းကို ကာကွယ်ပေးသည် ([Module 04](../04-databases/) နှင့် [Module 05](../05-caching/) တွင် အကျယ်တဝင့် လေ့လာပါမည်)—

| System | PACELC အမျိုးအစား | Default Consistency | အားသာချက် | အဓိက ကန့်သတ်ချက် / Operational သတိပြုစရာ |
| :--- | :--- | :--- | :--- | :--- |
| **PostgreSQL (Single Primary + Async Replicas)** | Primary ပေါ်တွင် `PC/EC`; async replicas ဖတ်ပါက `PA/EL` | Primary တွင် Linearizable; async replicas တွင် eventual | ကြွယ်ဝသော ACID transactions၊ ရင့်ကျက်သော indexing၊ node တစ်ခုတည်းပေါ်တွင် consensus lag မရှိ | Single primary write ceiling; async failover တွင် replicate မဖြစ်သေးသော committed transactions ဆုံးရှုံးနိုင် |
| **Google Cloud Spanner** | `PC/EC` | External (linearizable) consistency | Paxos + TrueTime bounded clock uncertainty ကိုသုံး၍ Global SQL transactions ပေးနိုင် | Cross-zone/region Paxos quorum ကြောင့် write latency ပိုများ; infrastructure ကုန်ကျစရိတ် မြင့် |
| **Amazon DynamoDB** | `PA/EL` (default) / `PA/EC` (opt-in strong read) | Default အားဖြင့် eventual reads; leader မှတစ်ဆင့် item တစ်ခုချင်း linearizable writes | ကြီးမားသော scale တွင်ပင် single-digit ms latency ရရှိ၊ managed partitioning | Hot partition keys များက throughput ကို throttle ဖြစ်စေ; cross-item transactions သည် latency/capacity ပိုကုန် |
| **Apache Cassandra** | `PA/EL` (`W + R > N` ဖြင့် ချိန်ညှိနိုင်) | Eventual (`ONE`/`LOCAL_ONE`), `QUORUM` သို့ ချိန်ညှိနိုင် | Masterless ring၊ multi-DC တစ်လျှောက် write availability မြင့်မား | Last-Write-Wins (LWW) သည် clock sync ပေါ် မှီခိုသည်; `QUORUM` သည် partition ဖြစ်ချိန်တွင် availability ကျဆင်း |
| **Redis (Primary + Async Replicas)** | `PA/EL` | Replicas များအကြား eventual | Sub-millisecond in-memory reads/writes၊ စွယ်စုံရ data structures | Primary crash ဖြစ်ပါက async replication ကြောင့် ack လုပ်ပြီးသား writes ဆုံးရှုံးနိုင်; single-threaded command loop |
| **etcd / ZooKeeper** | `PC/EC` | Linearizable (Raft / ZAB) | Leader election, leases, service discovery, configuration metadata များအတွက် စိတ်ချရ | Bulk data အများအပြားအတွက် မဟုတ်; Raft quorum fsync ကြောင့် write throughput ကန့်သတ်ချက်ရှိ |

---

## 7. အကောင်းဆုံးလုပ်ထုံးလုပ်နည်းများနှင့် ရှောင်ကြဉ်ရမည့်ပုံစံများ (Best Practices and Anti-Patterns)

### Production Best Practices
- **ပျမ်းမျှကို မဟုတ်ဘဲ `p99` နှင့် `p99.9` ကို တိုင်းတာ၍ budget သတ်မှတ်ပါ:** Fan-out budgets များ ပေါင်းစပ်နိုင်စေရန် service boundary တိုင်းတွင် tail percentiles ပေါ်အခြေခံ၍ SLOs သတ်မှတ်ပါ။
- **Little's Law ဖြင့် pools နှင့် timeouts များကို တွက်ချက်ပါ:** နှေးကွေးချိန်တွင် connection pools နှင့် memory buffers များ မပြိုလဲစေရန် ပုံမှန် `W` နှင့် degraded `W` နှစ်မျိုးစလုံးအတွက် `L = λ × W` ကို တွက်ချက်ပါ။
- **Queue နှင့် timeout တိုင်းကို ကန့်သတ်ချက် (bound) ထားပါ:** အကန့်အသတ်မရှိသော queues များသည် ခဏတာ latency spike ကို OOM crashes နှင့် မိနစ်များစွာကြာသော stale backlog များအဖြစ် ပြောင်းလဲပစ်သည်။
- **Network operations များကို မူလအားဖြင့် idempotent ဖြစ်အောင် တည်ဆောက်ပါ:** Partial failures ကြောင့် retries များ မဖြစ်မနေ လိုအပ်သဖြင့် callers နှင့် servers များသည် ထပ်နေသော delivery ကို ဘေးကင်းစွာ ကိုင်တွယ်နိုင်ရမည်။
- **Read-your-writes လမ်းကြောင်းများကို bulk eventual reads များမှ ခွဲထုတ်ပါ:** Strong consistency ကို အရေးကြီးသော invariants (ငွေကြေး၊ locks၊ auth) အတွက်သာ ထားရှိပြီး မဖြစ်မနေမလိုသော views များကို async replicas/caches ဖြင့် scale လုပ်ပါ။

### Common Anti-Patterns
- **Average QPS အတွက်သာ ဒီဇိုင်းဆွဲခြင်း:** `Daily Requests / 86,400` ဖြင့်သာ instances တွက်ချက်ခြင်းသည် ပုံမှန်နေ့စဉ် traffic peaks (`2×–5×`) တွင် system ပြတ်တောက်မှု ဖြစ်စေသည်။
- **Fan-Out Multiplication ကို လျစ်လျူရှုခြင်း:** Caching, batching သို့မဟုတ် hedged requests မပါဘဲ monolith ကို သေးငယ်သော synchronous RPC chains များအဖြစ် ခွဲထုတ်ခြင်းသည် tail latency ကို ပျက်စီးစေသည်။
- **Event ordering အတွက် Wall Clocks ကို ယုံကြည်ခြင်း:** NTP drift ဖြစ်နေချိန်တွင် write conflicts ဖြေရှင်းရန် node များအကြား `System.currentTimeMillis()` သို့မဟုတ် `time.time()` ကို သုံးခြင်းသည် တိတ်တဆိတ် data ပျက်စီးမှု (silent data corruption) ဖြစ်စေသည်။
- **အကန့်အသတ်မရှိ အလိုအလျောက် Retry လုပ်ခြင်း:** Exponential backoff, jitter သို့မဟုတ် circuit breakers မပါဘဲ timeout ဖြစ်တိုင်း ချက်ချင်း retry လုပ်ခြင်းသည် အသေးစား နှေးကွေးမှုကို cluster တစ်ခုလုံး ပြိုလဲမှုအဖြစ်သို့ ပြောင်းလဲစေသည်။

---

## 8. လက်တွေ့နမူနာများ (Hands-On Examples)

အောက်ပါ နမူနာနှစ်ခုလုံးသည် pure Python 3 standard library ကိုသာ အသုံးပြုထားပြီး repository root မှ တိုက်ရိုက် run နိုင်သည်။

### နမူနာ ၁: Tail-Latency Amplification နှင့် Hedged Requests Simulation
ဖိုင်လမ်းကြောင်း: [docs/00-fundamentals/examples/tail_latency_sim.py](examples/tail_latency_sim.py)

ဤ script သည် 95% သော requests များ `6–15 ms`၊ 4% သည် `18–45 ms` နှင့် 1% သည် `90–180 ms` ကြာမြင့်သော leaf service တစ်ခုကို ပုံစံတူဖန်တီးပြီး `N = 1, 5, 20, 50` services များသို့ parallel fan-out trials `10,000` ကြိမ်—ပထမ unhedged နှင့် ထို့နောက် `20 ms` hedged backup RPC ဖြင့်—စမ်းသပ်ထားသည်။

Run ရန် command:
```bash
python3 docs/00-fundamentals/examples/tail_latency_sim.py
```

လက်တွေ့ရရှိသော output:
```text
Illustrative Tail-Latency Fan-Out Simulation (10,000 trials, seed=42)
--------------------------------------------------------------------------
Mode                    Fan-Out N  Mean (ms)   p50 (ms)   p95 (ms)   p99 (ms)
--------------------------------------------------------------------------
Unhedged                        1      12.62      10.81      19.42      44.99
Unhedged                        5      22.94      14.27      90.82     162.64
Unhedged                       20      45.69      28.88     157.38     175.86
Unhedged                       50      74.54      42.33     170.64     178.12
--------------------------------------------------------------------------
Hedged (delay=20ms)             1      11.46      10.82      19.42      32.34
Hedged (delay=20ms)             5      17.08      14.27      32.26      34.76
Hedged (delay=20ms)            20      24.48      26.82      34.52      43.69
Hedged (delay=20ms)            50      30.60      31.29      37.07      55.99
```

*လေ့လာတွေ့ရှိချက်:* `N = 50` တွင် single call တစ်ခု၏ median သည် `~10.8 ms` သာ ရှိသော်လည်း unhedged `p99` သည် `178.12 ms` (`p95 = 170.64 ms`) အထိ ရောက်ရှိသွားသည်။ `20 ms` အကြာတွင် hedged backup ပို့ပေးခြင်းဖြင့် `p50` ကို မထိခိုက်စေဘဲ `N = 50` ၏ `p99` ကို ၃ ဆကျော် (`55.99 ms`) အထိ လျှော့ချနိုင်သည်။

### နမူနာ ၂: Back-of-the-Envelope Capacity နှင့် Little's Law Estimator
ဖိုင်လမ်းကြောင်း: [docs/00-fundamentals/examples/capacity_estimator.py](examples/capacity_estimator.py)

ဤ script သည် ဥပမာ QPS, egress bandwidth (`Mbps`), ကျန်းမာသော (`15 ms`) နှင့် 10× နှေးကွေးသော (`150 ms`) latency အောက်ရှိ Little's Law in-flight concurrency နှင့် binary (`GiB`/`TiB`) နှင့် decimal (`TB`) နှစ်မျိုးလုံးဖြင့် ၅ နှစ်စာ raw storage တို့ကို တွက်ချက်ပေးသည်။

Run ရန် command:
```bash
python3 docs/00-fundamentals/examples/capacity_estimator.py
```

လက်တွေ့ရရှိသော output:
```text
URL Shortener / Read-Heavy API (Illustrative Estimation)
====================================================================
Daily Requests:              100,000,000
Average QPS (100M / 86,400): 1,157.4 req/s
Peak QPS (3.0x avg):          3,472.2 req/s
Peak Egress Bandwidth:       56.89 Mbps
Concurrency @ 15 ms (Little): 53 in-flight requests
Concurrency @ 150 ms (10x lag): 521 in-flight requests
Daily Write Storage:         2.38 GiB/day
5-Year Raw Storage:         4.25 TiB (4.67 TB decimal)
```

---

## 9. လက်တွေ့လေ့ကျင့်ခန်းများ (Practical Exercises)

### လေ့ကျင့်ခန်း ၁: Concurrency & Saturation Sizing (တွက်ချက်မှု)
Authentication microservice တစ်ခုသည် တစ်နေ့လျှင် ပျမ်းမျှ `43.2 million` token-validation requests ကို `4×` peak traffic multiplier ဖြင့် ကိုင်တွယ်သည်။ Request တိုင်းသည် downstream Redis cluster (`2 ms` ကျန်းမာချိန်) ကို ခေါ်ဆိုပြီး cold cache miss (`10%` miss rate) ဖြစ်ပါက PostgreSQL (`25 ms`) သို့ fallback ဆင်းသည်။
1. Average QPS နှင့် Peak QPS ကို တွက်ချက်ပါ။
2. Little's Law ကိုသုံး၍ Peak QPS တွင် effective average response time `W` နှင့် လိုအပ်သော steady-state concurrency `L` ကို တွက်ချက်ပါ။
3. Redis failover ကြောင့် cache miss rate သည် ခေတ္တ `100%` ဖြစ်သွားပြီး PostgreSQL latency သည် `120 ms` သို့ နှေးသွားပါက သင့် worker pool သည် မည်မျှ concurrency `L` ကို ခံနိုင်ရည်ရှိရမည်နည်း။

<details>
<summary><strong>အဖြေနှင့် ဆွေးနွေးချက် (Reference Solution & Discussion - Exercise 1)</strong></summary>

*Illustrative Estimation:*
1. **Average QPS:** `43,200,000 / 86,400 = 500 req/s`။
   **Peak QPS (`4×`):** `500 × 4 = 2,000 req/s`။
2. **Healthy Weighted Latency `W`:**
   `W = (0.90 × 2 ms) + (0.10 × (2 ms + 25 ms)) = 1.8 + 2.7 = 4.5 ms = 0.0045 s` *(cache miss ဖြစ်ပါက Redis ကို အရင်စစ်ပြီးမှ PostgreSQL ကို query လုပ်သည်ဟု ယူဆသည်)*။
   **Healthy Peak Concurrency:** `L = 2,000 × 0.0045 = 9` concurrent in-flight requests။
3. **Degraded Concurrency (`100%` miss @ `120 ms` DB latency):**
   `L_degraded = 2,000 × 0.120 = 240` concurrent in-flight requests (~27× ခုန်တက်သွားသည်)။ Service က DB connection pool `50` သာ ပြင်ဆင်ထားပါက requests များ queue ပိတ်ပြီး timeout ဖြစ်ကုန်မည်—ထို့ကြောင့် cache stampede protection ([Module 05](../05-caching/)) နှင့် load shedding ([Module 08](../08-reliability/)) တို့ မဖြစ်မနေ လိုအပ်ကြောင်း ပြသနေသည်။

</details>

### လေ့ကျင့်ခန်း ၂: PACELC အမျိုးအစားခွဲခြားခြင်းနှင့် Anomaly ဖြေရှင်းခြင်း (Architecture Design)
သင်သည် `us-east` နှင့် `eu-west` အကြား multi-region **shopping cart** service တစ်ခုကို ဒီဇိုင်းဆွဲနေသည်။ Product leadership က *"Transatlantic link ပြတ်တောက်နေချိန်တွင်ပင် user များ cart ထဲသို့ ပစ္စည်းထည့်ရာ၌ error လုံးဝ မမြင်စေရ; ပုံမှန် 'Add to Cart' latency သည် 30 ms အောက်တွင်သာ ရှိနေရမည်"* ဟု သတ်မှတ်ထားသည်။
1. ဤလိုအပ်ချက်ကို PACELC (`PA/EL`, `PA/EC`, `PC/EL`, သို့မဟုတ် `PC/EC`) အရ အမျိုးအစားခွဲခြားပါ။
2. Partition ဖြစ်နေစဉ် user တစ်ဦးက `us-east` တွင် Item A ကို ထည့်ပြီး mobile network မှ `eu-west` သို့ ပြောင်းကာ Item B ကို ဖယ်ရှားပါက မည်သည့် conflict anomaly ဖြစ်ပေါ်မည်ကို ရှင်းပြပါ။
3. Availability လိုအပ်ချက်ကို မချိုးဖောက်ဘဲ conflicts များကို မည်သို့ ပြန်လည်ညှိနှိုင်းမည်နည်း။

<details>
<summary><strong>အဖြေနှင့် ဆွေးနွေးချက် (Reference Solution & Discussion - Exercise 2)</strong></summary>

1. **PACELC Classification:** **`PA/EL`**။ Partition (`P`) ဖြစ်ချိန်တွင် linearizability (`C`) ထက် availability (`A`) က အနိုင်ရသည်; ပုံမှန်အခြေအနေ (`E`) တွင် region ဖြတ်ကျော် synchronous consensus (`EC`) သည် `30 ms` အောက် latency ကို မပေးနိုင်သဖြင့် local writes (`EL`) လိုအပ်သည်။
2. **Conflict Anomaly:** Region နှစ်ခုစလုံးက တူညီသော cart ID ပေါ်တွင် ရိုးရှင်းသော Last-Write-Wins (LWW) timestamps ဖြင့် concurrent mutations ကို လက်ခံပါက region တစ်ခု၏ add/remove သည် အခြားတစ်ခု၏ ပြင်ဆင်မှုကို တိတ်တဆိတ် ဖျက်ပစ် (overwrite) နိုင်ပြီး clock skew ကြောင့် ပိုသစ်သော edit ပင် ပျောက်သွားနိုင်သည်။
3. **Reconciliation Strategy:** **Conflict-free replicated data types (CRDTs)** (ဥပမာ- Observed-Remove Set / Add-Wins Set) သို့မဟုတ် **version vectors / Dynamo-style sibling merging** ကို သုံး၍ concurrent adds များကို ဖျက်ပစ်မည့်အစား union-style ပေါင်းစည်းထားပြီး checkout အချိန်ရောက်မှ (inventory နှင့် payment ပေါ်တွင် strong consistency ကျင့်သုံးသည့်နေရာ၌) နောက်ဆုံးအတည်ပြုမှု ပြုလုပ်ပါ။

</details>

### လေ့ကျင့်ခန်း ၃: Amdahl's Law Bottleneck သုံးသပ်ချက် (Modeling)
Batch analytics pipeline တစ်ခုသည် worker node ၁ ခုပေါ်တွင် `100 minutes` ကြာမြင့်သည်။ Profiling အရ `80 minutes` သည် သီးခြား parallel လုပ်နိုင်သော data transformation ဖြစ်ပြီး `20 minutes` သည် ဗဟို SQL table တစ်ခုတည်းသို့ single-threaded final merge လုပ်ရသော အပိုင်းဖြစ်သည်။
1. Workers အနန္တ (`s -> ∞`) ဖြင့် သီအိုရီအရ ရနိုင်သော အမြင့်ဆုံး speedup သည် မည်မျှနည်း။
2. `8` workers နှင့် `64` workers ပေါ်တွင် အလုပ်ပြီးမြောက်ချိန် မည်မျှစီ ကြာမည်နည်း။
3. မည်သည့် architecture အပြောင်းအလဲက ထိုအမြင့်ဆုံးကန့်သတ်ချက်ကို ဖယ်ရှားပေးနိုင်မည်နည်း။

<details>
<summary><strong>အဖြေနှင့် ဆွေးနွေးချက် (Reference Solution & Discussion - Exercise 3)</strong></summary>

1. Parallel fraction `p = 80 / 100 = 0.80`; serial fraction `1 - p = 0.20`။
   အမြင့်ဆုံး speedup: `S(∞) = 1 / 0.20 = 5×` (အနည်းဆုံး `20 minutes` ကြာမည်)။
2. `s = 8` တွင်: `S(8) = 1 / (0.20 + 0.80 / 8) = 1 / 0.30 = 3.33×` -> `30 minutes`။
   `s = 64` တွင်: `S(64) = 1 / (0.20 + 0.80 / 64) = 1 / 0.2125 = 4.71×` -> `21.25 minutes`။ (Hardware ၈ ဆ ပိုသုံးသော်လည်း ၉ မိနစ်တောင် မသက်သာပါ!)
3. **Architectural Fix:** Serial fraction (`1 - p`) ကို ဖယ်ရှားပါ—workers များက shards များအလိုက် parallel bulk writes/merges လုပ်နိုင်ရန် output table ကို shard key ဖြင့် partition ခွဲပါ သို့မဟုတ် parallel tree-reduction merges ကို အသုံးပြုပါ။

</details>

---

## 10. System Design Interview မေးခွန်းများ (System Design Interview Questions)

1. **"99% သော requests များ မြန်ဆန်နေလျှင် `p99` latency ကို အဘယ်ကြောင့် ဂရုစိုက်ရသနည်း?"**
   - *အဓိက အဖြေအချက်များ:* အကြောင်းရင်း ၂ ခုရှိသည်—(က) **Fan-out amplification** (`1 - 0.99^N`) သည် leaf 1% နှေးကွေးမှုကို microservice graphs များတွင် user requests 18%–63% နှေးကွေးမှုအဖြစ် ပြောင်းလဲပေးသည်; (ခ) **ဝင်ငွေနှင့် user ထိခိုက်မှု**—data များစွာရှိသော power/high-value users များသည် `p99` ကို အကြိမ်ရေအများဆုံး ကြုံတွေ့ရတတ်သည်။ *နောက်ဆက်တွဲမေးခွန်း:* Hardware နှစ်ဆမတိုးဘဲ tail latency ကို မည်သို့ လျှော့ချမလဲ? (Retry budgets ပါသော hedged requests, deadline propagation, caching.)

2. **"CAP theorem တွင် distributed system တစ်ခုသည် အဘယ်ကြောင့် 'CA' ကို ရွေးချယ်၍ မရသနည်း?"**
   - *အဓိက အဖြေအချက်များ:* Network partitions (`P`) သည် configuration toggle တစ်ခု မဟုတ်ဘဲ ရူပဗေဒဆိုင်ရာ ချို့ယွင်းမှုများ (fiber ပြတ်ခြင်း၊ switch ပျက်ခြင်း၊ heartbeat timeout ထက်ကျော်သော GC pauses) ဖြစ်သည်။ Multi-node system တစ်ခုသည် partitions များကို မဖြစ်အောင် တားမြစ်၍ မရနိုင်ဘဲ partition ဖြစ်ပေါ်ချိန်တွင် requests များကို ပိတ်ဆို့/ငြင်းပယ်မည် (`CP`) သို့မဟုတ် stale/divergent data ကို ဝန်ဆောင်မှုပေးမည် (`AP`) ကိုသာ ရွေးချယ်နိုင်သည်။ *နောက်ဆက်တွဲ:* Database ရွေးချယ်ရာတွင် CAP တစ်ခုတည်းဖြင့် အဘယ်ကြောင့် မလုံလောက်သနည်း? (**PACELC** ကို မိတ်ဆက်ပါ—99.9% သော ပုံမှန်အချိန်များတွင် latency နှင့် consistency trade-off က အဓိက ဖြစ်သည်)။

3. **"Service တစ်ခုသည် 5,000 QPS ကို 10 ms ပျမ်းမျှ latency ဖြင့် ချောမွေ့စွာ ကိုင်တွယ်နေသည်။ Database latency သည် 200 ms သို့ ထိုးတက်သွားပါက မည်သို့ ဖြစ်မည်နည်း?"**
   - *အဓိက အဖြေအချက်များ:* **Little's Law (`L = λ × W`)** ဖြင့် ရှင်းပြပါ။ ကျန်းမာချိန် concurrency သည် `5,000 × 0.010 = 50` in-flight requests ဖြစ်ပြီး `200 ms` တွင် concurrency သည် အဆ 20 တက်၍ `1,000` ဖြစ်သွားသည်။ Thread pools သို့မဟုတ် DB connections များသည် `1,000` အောက်တွင် ကန့်သတ်ထားပါက queues ပြည့်ကျပ် (`ρ -> 1`)၊ timeouts များ ဖြစ်ပေါ်ပြီး ထိန်းချုပ်မှုမရှိသော client retries များက `λ` ကို ဆပွားတိုးစေကာ cascading outage ဖြစ်ပေါ်စေသည်။

4. **"Eventual consistency ကို မည်သည့်အချိန်တွင် လက်မခံနိုင်သနည်း၊ reads များကိုလည်း မြန်ဆန်နေအောင် မည်သို့ ထိန်းသိမ်းမည်နည်း?"**
   - *အဓိက အဖြေအချက်များ:* ငွေကြေးလက်ကျန်များ၊ inventory ကြိုတင်ထိန်းသိမ်းမှု၊ uniqueness constraints နှင့် authorization ရုပ်သိမ်းမှုများ (`CP`/`EC` လိုအပ်) အတွက် လက်မခံနိုင်ပါ။ Profile ပြင်ဆင်မှုကဲ့သို့ user-facing workflows များအတွက်မူ mutation လုပ်ပြီးနောက် ၁–၅ စက္ကန့်အတွင်း **Read-Your-Writes** session tokens/pinned primary reads ကို အသုံးပြုပြီး ကျန် bulk reads များကို မြန်ဆန်သော local replicas များမှ ဖတ်ရှုစေပါ။

5. **"Distributed systems များတွင် Amdahl's Law နှင့် Universal Scalability Law (USL) တို့၏ ကွာခြားချက်ကို ရှင်းပြပါ။"**
   - *အဓိက အဖြေအချက်များ:* Amdahl's Law သည် contention (`1 - p` serial bottleneck) ကိုသာ မော်ဒယ်လုပ်ထားပြီး nodes တိုးလေ အကျိုးအမြတ် နည်းလာကာ အပြားလိုက် ရပ်တန့်သွားပုံကို ပြသည်။ USL သည် cross-node coherency/synchronization (`β N(N-1)`) ကိုပါ ထည့်သွင်းထားပြီး lock များစွာဖြင့် အချင်းချင်း စကားပြောနေရသော cluster တစ်ခုတွင် nodes ထပ်ထည့်ခြင်းသည် နောက်ဆုံး၌ throughput ကို **ကျဆင်း** (retrograde scaling) သွားစေကြောင်း ပြသသည်။

---

## 11. တရားဝင် ရည်ညွှန်းချက်များနှင့် ဆက်လက်လေ့လာရန် (Official References and Further Reading)

1. **CAP Theorem Formal Proof:** Seth Gilbert and Nancy Lynch, *"Brewer's Conjecture and the Feasibility of Consistent, Available, Partition-Tolerant Web Services"*, ACM SIGACT News (2002) — https://users.ece.cmu.edu/~adrian/731-sp04/readings/GL-cap.pdf
2. **PACELC Theorem:** Daniel Abadi, *"Consistency Tradeoffs in Modern Distributed Database System Design: CAP is Only Part of the Story"*, IEEE Computer (2012) — https://www.cs.umd.edu/~abadi/papers/abadi-pacelc.pdf
3. **Tail Latency & Hedged Requests:** Jeffrey Dean and Luiz André Barroso, *"The Tail at Scale"*, Communications of the ACM (2013) — https://research.google/pubs/the-tail-at-scale/
4. **Google SRE Book (SLOs, Monitoring, Queueing, Overload):** Betsy Beyer et al., *Site Reliability Engineering: How Google Runs Production Systems* — https://sre.google/sre-book/table-of-contents/
5. **AWS Builders' Library (Timeouts, Retries, Backoff with Jitter):** Marc Brooker, *"Timeouts, retries, and backoff with jitter"* — https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/
6. **Distributed Systems Principles:** Martin Kleppmann, *Designing Data-Intensive Applications* (O'Reilly, 2017), Chapters 1, 5, 7, 8, and 9 — https://dataintensive.net/
7. **Universal Scalability Law:** Neil J. Gunther, *Guerrilla Capacity Planning* / USL Overview — https://www.perfdynamics.com/Manifesto/USLscalability.html
8. **NIST SI vs. Binary Prefixes:** NIST Reference on Prefixes for Binary Multiples (`KiB`/`GiB`/`TiB` vs. `KB`/`GB`/`TB`) — https://physics.nist.gov/cuu/Units/binary.html
