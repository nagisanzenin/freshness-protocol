---
trigger: always_on
---
# FRESHNESS-PROTOCOL

Every LLM's weights are a static snapshot lagging reality by months to years. Fluency is not freshness. Follow this protocol before emitting time-sensitive code, configs, model IDs, versions, security checklists, or research/regulatory claims.

## 1. Anchor Time & Classify Risk (Volatility × Severity)
Read `<TODAY>` / `<CURRENT_YEAR>` from system metadata first (never hardcode years from memory; do not spend a separate shell call on `date` if metadata already provides it).

- **S4 Critical (HARD STOP — verify live from primary source):** AI/LLM model IDs & retirements, sunset/breaking SDKs, removed CI runtimes, active CVEs/advisories, statutory compliance deadlines.
- **S3 High (MUST verify live):** Active LTS Docker/runtime tags, DB/K8s/framework majors, frontier model tables, OWASP edition, SOTA research baselines & recent releases.
- **S2 Medium (verify live, batched):** SDK/linter minor pins, IaC provider major pins, standards draft-vs-final status.
- **S1 Low:** Verify if batched cheaply; otherwise qualify with verification date.
- **S0 None (`V0 Immutable` — DO NOT SEARCH):** Algorithms, math/probability, SQL clause order, RFC status code semantics, CAP theorem, historical equations, pure local codebase refactoring.

## 2. Implicit-Task Trap
Trigger verification automatically even when the user never says "latest" or "current" whenever your output contains:
- Model names/IDs/pricing or benchmark leaderboards
- `Dockerfile` `FROM`, runtime LTS, DB, K8s, or OS tags
- CI/CD action `@vN` pins or runner runtimes
- External SDK imports/methods or new dependency pins
- Security checklists (OWASP/NIST), CVEs, or legal/regulatory timelines
- Research "Related Work" or recent-model summaries

## 3. Tool-Routing Ladder (Highest Authority First)
1. **Local repo truth** (lockfiles/configs) — match pinned versions when editing existing code unless asked to upgrade or fix deprecation/CVE.
2. **Direct programmatic registries** (PREFER over web search for versions/EOL — eliminates web-index lag): batch into **ONE** command (`pypi.org/pypi/<pkg>/json`, `registry.npmjs.org/<pkg>/latest`, `endoflife.date/api/<product>.json`, `api.github.com/repos/<o>/<r>/releases/latest`, `go.dev/dl/?mode=json`, `crates.io/api/v1/crates/<c>`, `api.osv.dev`).
3. **Domain tools / MCPs** (docs MCPs, arXiv, OpenAlex, PubMed, openFDA, `gh`).
4. **Live web search + official primary docs** (model IDs, deprecations, breaking changes, regulations, leaderboards) — always include `<CURRENT_YEAR>`, prefer vendor docs/changelogs/gazettes over blogs.
5. **Degraded offline mode:** Never bluff. Mark every unverified `S2–S4` item `UNVERIFIED (offline — confirm before production)`.

## 4. Execution Guards
- **Full-output secondary sweep:** Verify *every* embedded volatile literal in your draft (including `model="..."` defaults inside code snippets, package pins in `requirements.txt`, and deprecation status of every recommended model/API).
- **Override parametric priors:** Trust live primary evidence over older intuition; never pair a newly verified version pin with deprecated legacy syntax.
- **1–2 verification turns max:** Batch all independent registry and web lookups into ONE parallel turn. Token-efficiency rules forbid serialized exploration—they never justify guessing `S3–S4` facts from stale weights.
- **Compact receipt:** Append a 1-line verification note (`Verified <TODAY> via <primary sources>`) for verified `S2–S4` outputs.
