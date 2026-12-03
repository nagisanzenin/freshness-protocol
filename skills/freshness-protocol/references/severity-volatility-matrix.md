# Volatility × Impact Severity Taxonomy (Model-Agnostic)

Every LLM's parametric memory is a frozen statistical snapshot that lags reality by months to years. Worse, LLMs exhibit **temporal overconfidence** (fluently emitting stale facts without hedging) and **unprompted tool-abstention** (failing to invoke available live tools when a temporal dependency is embedded inside an everyday coding or research task).

To decide *whether* and *how strictly* to verify before answering or implementing, classify every claim or dependency along two orthogonal axes:

1. **Temporal Volatility ($V_0$–$V_4$):** How fast ground truth decays (expected half-life).
2. **Impact Severity (`None` → `Critical`):** Blast radius if the agent emits an outdated value.

---

## Axis 1 — Temporal Volatility ($V_0$–$V_4$)

| Code | Volatility Class | Typical Half-Life | Canonical Domains |
|---|---|---|---|
| **V4** | **Hyper-Volatile** | Days to weeks | LLM/AI model IDs, model deprecations/retirements, API pricing & rate limits, active CVEs / KEV / supply-chain compromises, live benchmark leaderboards, breaking news, stock/market figures |
| **V3** | **Fast-Moving** | Weeks to months | Package/SDK versions (`npm`, `PyPI`, `crates.io`, Go modules), framework major/minor APIs, runtime Active LTS tags (Node, Python, Go, Rust, Postgres, K8s), cloud SKUs/regions, CI/CD runner images & action majors (`actions/*`), Terraform/IaC providers, frontier ML/CS preprints & open-weight model releases |
| **V2** | **Moderate** | Months to quarters | Security standards & checklists (OWASP Top 10, NIST PQC/SP updates), regulatory enforcement timelines & statutory amendments (EU AI Act, GDPR/PDPL guidance), browser/CSS compatibility baselines, recommended cryptographic parameter minimums, cloud architectural defaults |
| **V1** | **Slow-Moving** | Years | Language specs & long-term RFC updates, major database SQL dialect additions, established OS POSIX behaviors, mature scientific consensus |
| **V0** | **Immutable / Timeless** | Never (or historical fact fixed in the past) | Algorithms & asymptotic complexity, math/probability theorems, fixed historical events/papers (e.g., Vaswani 2017 attention formula), core RFC status code semantics, ANSI SQL logical evaluation order, standard cryptographic digest sizes |

---

## Axis 2 — Impact Severity (`None` → `Critical`)

| Level | Label | Operational Consequence of Stale Output | Verification Gate |
|---|---|---|---|
| **S4** | **Critical** | **Immediate failure, security breach, or legal liability:** HTTP 404/410 on retired API/model ID, broken build/CI pipeline from removed runtime or breaking major compiler/SDK change, vulnerable/slopsquatted dependency, wrong active CVE remediation, wrong statutory enforcement deadline or prohibited practice | **HARD STOP — MUST verify live before emitting.** If offline/unreachable, refuse to guess and emit explicit `UNVERIFIED` blocker. |
| **S3** | **High** | **Material rework, degraded architecture, or credibility damage:** Shipping outdated LTS base images or EOL K8s/DB versions, recommending superseded frontier models in benchmarks/docs, referencing an obsolete security taxonomy (e.g., previous OWASP edition), citing outdated SOTA baselines in a research paper | **MUST verify live** before writing code, configs, tables, or formal research prose. If offline, tag `UNVERIFIED` and pin to local lockfile if present. |
| **S2** | **Medium** | **Suboptimal defaults or mild friction:** Pinning slightly older minor SDK/linter versions that still work, outdated IaC provider major constraint (`~> prev` instead of current), slightly stale research draft status (e.g., standard draft vs final) | **SHOULD verify live** when writing new configs, pins, or status claims (batch lookups in 1 parallel turn). |
| **S1** | **Low** | **Minor staleness with negligible blast radius:** Recommending a patch-behind toolchain version in informal discussion, naming a slightly older leaderboard version in casual brainstorming | **Verify if cheap/batched** alongside other lookups, or state temporal qualifier clearly (`as of last verified...`). |
| **S0** | **None** | **Zero staleness risk:** Timeless CS/math/protocol/historical facts, or inspecting code/files already present locally in the repository | **DO NOT SEARCH.** Answer directly from parametric knowledge or local files to save latency and tokens. |

---

## Risk Action Matrix (`Volatility × Severity`)

| Volatility \ Severity | **S0 None** | **S1 Low** | **S2 Medium** | **S3 High** | **S4 Critical** |
|---|---|---|---|---|---|
| **V4 (Days–Weeks)** | Skip | Quick verify / qualify | Verify live | **Mandatory live verify** | **HARD GATE: Mandatory primary-source verify** |
| **V3 (Weeks–Months)** | Skip | Batch verify / qualify | Verify live | **Mandatory live verify** | **HARD GATE: Mandatory primary-source verify** |
| **V2 (Months–Quarters)** | Skip | Qualify | Verify if writing spec | **Mandatory live verify** | **HARD GATE: Mandatory primary-source verify** |
| **V1 (Years)** | Skip | Skip | Verify only if uncertain | Verify if version-specific | Verify official spec |
| **V0 (Immutable)** | **NEVER search** | **NEVER search** | **NEVER search** | Local/primary citation only if quoting verbatim | Local/primary citation only if quoting verbatim |

---

## The Implicit-Task Trap (Primary Real-World Failure Mode)

LLMs often remember to verify on **explicit** temporal questions (*"What is the latest version of X?"*), yet **silently abstain from searching** on **implicit** daily tasks where volatile facts are embedded inside a normal deliverable.

Watch for these **8 Implicit Staleness Triggers** — treat EVERY one as a mandatory verification checkpoint even if the user never says "latest", "current", or mentions a date:

1. **Writing any model ID, model comparison table, or `CONTRIBUTING.md` benchmark list** (`V4 × S4/S3`)
2. **Writing `Dockerfile` `FROM`, `docker-compose.yml` tags, or `.tool-versions` / `pyproject.toml` `requires-python`** (`V3 × S3`)
3. **Writing CI/CD workflows (`actions/*`, runner images, Node/Python action runtimes)** (`V3 × S4`)
4. **Writing new SDK integration code for fast-moving APIs (AI providers, cloud SDKs, auth/payment SDKs)** (`V3/V4 × S4`)
5. **Pinning or adding dependencies (`package.json`, `requirements.txt`, `Cargo.toml`, `go.mod`, Terraform providers)** (`V3 × S2–S4`)
6. **Drafting security checklists, compliance guidance, or regulatory timelines** (`V2/V4 × S3–S4`)
7. **Writing a paper's "Related Work", SOTA baseline table, or recent-benchmark section** (`V3/V4 × S3`)
8. **Quoting pricing, quotas, rate limits, deprecation/EOL dates, or "still supported" claims** (`V4 × S3–S4`)

---

## Anti-Conflict Guard: Parametric Memory vs. Live Evidence

When a live authoritative source contradicts your parametric memory (for example, a runtime or SDK is 1–2 major versions ahead of what feels familiar, a familiar model ID is retired, or a compiler was rewritten in a new language):

1. **Trust the verified primary source over parametric intuition.** Do not "correct" a live registry version downward to match older training patterns.
2. **Do not blend versions.** Never pair a newly verified version number with deprecated syntax from an older major release — fetch the current API signature or migration note in the same verification pass.
3. **Cross-check anomalies.** If an unofficial blog claims a surprising breaking change or model ID, confirm against an authoritative primary source (Tier 2/3 in `tool-routing-ladder.md`).
