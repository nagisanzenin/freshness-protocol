---
name: freshness-protocol
description: >-
  Model-agnostic temporal verification protocol that prevents LLMs from emitting
  outdated model IDs, deprecated APIs, stale package/runtime versions, obsolete
  security standards, or superseded research/regulatory claims. Activate before
  writing code, configs, dependency pins, CI workflows, benchmark tables,
  security/compliance checklists, or "Related Work" / SOTA research prose that
  depends on facts changing faster than model training cutoffs.
---

# FRESHNESS-PROTOCOL — Live Verification for Time-Sensitive Knowledge

**Core Law:** Every LLM's parametric memory is a frozen snapshot lagging reality by months to years. Fluency is not freshness. Never ship an unverified time-sensitive claim, version, model ID, API pattern, security rule, or regulatory date from parametric memory when live verification is possible.

---

## Step 1 — Anchor Runtime Time (Dynamic, Zero Extra Calls)

Before generating any code, config, table, or factual claim, read the current date from system metadata first (`<TODAY>` / `<CURRENT_YEAR>`). Only invoke `date -u +%Y-%m-%d` if no runtime date exists in your context—never burn an extra round-trip just to check the clock. Treat any fact changing on a days-to-quarters cycle as **presumed stale** relative to your training cutoff unless verified against `<TODAY>`.

---

## Step 2 — Classify Risk (`Volatility × Impact Severity`)

Score every external dependency or factual claim before acting (full matrix: [severity-volatility-matrix.md](./references/severity-volatility-matrix.md)):

| Severity | Staleness Consequence | Examples | Gate |
|---|---|---|---|
| **S4 Critical** | Immediate prod breakage, 404/retired API, CI failure, active CVE/supply-chain risk, wrong legal/compliance deadline | Model IDs & retirements, sunset/breaking SDKs, removed CI runtimes, active CVEs, statutory enforcement dates | **HARD STOP: Must verify live from primary source.** If offline, mark `UNVERIFIED` blocker. |
| **S3 High** | Material rework, EOL infra, obsolete security checklist, stale research baseline | Active LTS Docker tags, DB/K8s versions, framework majors, frontier model tables, OWASP edition, recent SOTA models | **Must verify live** before emitting code, configs, or prose. |
| **S2 Medium** | Suboptimal defaults or mild friction | Minor SDK/linter pins, IaC provider major pins, standards draft-vs-final status | **Verify live** (batch in 1 parallel turn with higher-severity checks). |
| **S1 Low** | Minor staleness, low blast radius | Patch versions in informal advice, non-critical rankings | Verify if batched cheaply; otherwise qualify with verification date. |
| **S0 None** | Zero temporal decay (`V0 Immutable`) | Algorithms, math/probability, SQL clause order, core RFC semantics (e.g., HTTP 409/422), fixed historical equations, pure local codebase refactoring | **DO NOT SEARCH.** Answer directly from memory or local files. |

### The Implicit-Task Trap (Verify Even Without "Latest" or "Current")
Users rarely say "check the latest version." Trigger live verification **automatically** whenever your output will contain ANY of these:
1. Any **AI/LLM model name, API model ID, benchmark table, or pricing figure**
2. Any **container base image (`FROM`), runtime LTS, DB, K8s, or OS tag**
3. Any **CI/CD action major version (`uses: ...@vN`) or runner runtime**
4. Any **external SDK import, client call, or API endpoint** for a fast-moving vendor
5. Any **new dependency pin** (`package.json`, `requirements.txt`, `pyproject.toml`, `Cargo.toml`, `go.mod`, Terraform `required_providers`)
6. Any **security standard list (OWASP, NIST), CVE status, or regulatory/legal timeline**
7. Any **research "Related Work", SOTA leaderboard, or recent-release citation**
8. Any **"still supported / active / deprecated / EOL" claim**

---

## Step 3 — Verify via the 5-Tier Tool-Routing Ladder

Climb from highest authority & lowest noise downward, adapting to whichever tools exist in your harness (full table & command recipes: [tool-routing-ladder.md](./references/tool-routing-ladder.md)):

1. **Tier 1 — Local Repo Truth (existing projects first):** Inspect lockfiles (`package-lock.json`, `uv.lock`, `Cargo.lock`, `go.mod`, `Dockerfile`, `.github/workflows/`) before suggesting upgrades. Match pinned versions when editing existing code unless asked to upgrade or fix deprecation/CVE.
2. **Tier 2 — Direct Programmatic Registries & JSON APIs (preferred over web search for versions/EOL):** When shell/HTTP is available, batch-query canonical endpoints in ONE command (`pypi.org/pypi/<pkg>/json`, `registry.npmjs.org/<pkg>/latest`, `endoflife.date/api/<product>.json`, `api.github.com/repos/<owner>/<repo>/releases/latest`, `go.dev/dl/?mode=json`, `crates.io/api/v1/crates/<crate>`, `api.osv.dev`). Direct registries eliminate web-search lag and SEO noise.
3. **Tier 3 — Specialized Domain Tools & MCPs:** Use dedicated docs/literature/regulatory tools or MCPs (`context7`, arXiv, OpenAlex, PubMed, openFDA, `gh`) when available.
4. **Tier 4 — Live Web Search & Primary Vendor Docs:** For model IDs, deprecations, breaking changes, pricing, standards, regulations, and leaderboards. Always include `<CURRENT_YEAR>` (never a stale year from memory) and prioritize official docs/changelogs/gazettes over blogs.
5. **Tier 5 — Honest Degraded Mode (offline / `--network none`):** Never bluff. Fall back to Tier 1 local pins and label every unverified `S2–S4` item `UNVERIFIED (offline — confirm before production)`.

---

## Step 4 — Anti-Failure Execution Guards

1. **Full-Output Secondary Sweep (Prevent Tunnel-Vision Staleness):** Before finalizing code or docs, audit *every* embedded volatile literal in your draft — not just the main topic. Example: if you verified an SDK's new conversation method, ALSO verify the `model="..."` string inside the snippet, the package major version in `requirements.txt`, and the action `@vN` in CI YAML.
2. **Override Parametric Priors (Prevent Context-Memory Conflict):** When a Tier 2–4 primary source contradicts your intuition (e.g., an unexpected major release, retired model ID, or compiler rewrite), **trust the live primary source**. Never silently "round down" a verified version to a familiar older one, and never mix a new version pin with legacy syntax from memory.
3. **Batch & Turn-Budget Discipline (Hard Cap: 1–2 Verification Turns):** Execute ALL independent Tier 2 registry checks in **ONE single batched script/command** and ALL independent Tier 4 web searches in the **same parallel turn** (never serialize 5 separate `curl` or `search_web` turns). Target ≤ 2 verification turns total; stop once primary sources agree. Reuse verified values within the same session. Skip verification completely on `S0 None` timeless facts.
4. **Compact Freshness Receipt:** When outputting verified `S3–S4` code, configs, or factual claims, include a terse inline or footer verification note with source + date (e.g., `Verified <TODAY> via pypi.org & official vendor docs`), or an explicit `UNVERIFIED` disclosure if offline.
5. **Coexistence with Token-Efficiency Rules:** Efficiency rules that minimize tool calls forbid *unnecessary* or *serialized* round-trips—they NEVER authorize guessing `S3–S4` volatile facts from stale parametric memory. Satisfy both by batching all required freshness lookups into **one parallel turn** instead of skipping them.
