# Verification Source Hierarchy & Tool-Routing Ladder

Generic web search is slow, noisy, and vulnerable to SEO spam or stale blog posts. Whenever `FRESHNESS-PROTOCOL` triggers verification, climb the **5-Tier Authoritative Tool-Routing Ladder** from highest signal-to-noise (most authoritative, fastest, machine-structured) downward, adapting to whichever tools exist in your current agent harness.

---

## The 5-Tier Tool-Routing Ladder

### Tier 1 — Local Project & Environment Truth *(Always check first for existing projects)*
Before looking up "latest" versions externally, check what the repository or local runtime already pins. Upgrading unasked can break compatibility.
- **What to inspect:** `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `package.json`, `pyproject.toml`, `uv.lock`, `poetry.lock`, `requirements.txt`, `Cargo.lock`, `go.mod`, `Dockerfile`, `.github/workflows/*.yml`, `.terraform.lock.hcl`, local installed CLI (`--version`).
- **Rule:** For *modifying existing code*, match the project's pinned version unless the user asks to upgrade or remediate a CVE/deprecation. For *greenfield code, recommendations, upgrades, or research*, proceed to Tiers 2–4.

### Tier 2 — Direct Programmatic Registries & Authoritative JSON APIs *(Prefer over Web Search for versions, releases, EOL)*
When shell/HTTP execution is available, query canonical machine-readable endpoints directly. One batched script call checks 10 packages in ~1–2 seconds with **zero SEO noise** and **100% accuracy**.

| Domain | Direct Authoritative Endpoint / Command |
|---|---|
| **Python packages (PyPI)** | `https://pypi.org/pypi/<pkg>/json` or `pip index versions <pkg>` |
| **JavaScript / TS packages (npm)** | `https://registry.npmjs.org/<pkg>/latest` or `npm view <pkg> version` |
| **Rust crates** | `https://crates.io/api/v1/crates/<crate>` |
| **Go toolchain / modules** | `https://go.dev/dl/?mode=json` / `https://proxy.golang.org/<mod>/@latest` |
| **Runtime & Infra LTS / EOL** | `https://endoflife.date/api/<product>.json` (`nodejs`, `python`, `postgresql`, `kubernetes`, `ubuntu`, `django`, etc.) |
| **GitHub Actions & OSS releases** | `https://api.github.com/repos/<owner>/<repo>/releases/latest` (or `gh release view`) |
| **Security advisories / CVEs** | `https://api.osv.dev/v1/query` (OSV), `https://services.nvd.nist.gov/rest/json/cves/2.0`, GitHub Advisory DB (`gh api /advisories`) |

### Tier 3 — Specialized Domain Tools & MCP Servers *(Prefer for scientific literature, docs, regulatory/clinical data)*
If your harness exposes domain-specific tools or MCP servers, route directly to them before generic web search:
- **Library / Framework Docs MCPs:** Context7, official vendor doc MCPs, `llms.txt` endpoints on official docs domains.
- **Scientific Literature:** arXiv API / `literature-search-arxiv`, OpenAlex (`literature-search-openalex`), PubMed (`pubmed-database`), Europe PMC, bioRxiv/medRxiv.
- **Biomedical / Regulatory / Clinical:** openFDA, ClinicalTrials.gov, ClinVar, UniProt, ChEMBL.
- **Code Hosting / Issue Trackers:** GitHub/GitLab MCPs or CLI (`gh`).

### Tier 4 — Live Web Search & Official Primary Docs *(For model IDs, pricing, deprecations, breaking changes, regulations, SOTA)*
Use live web search (`search_web`, `WebSearch`, `google_search`, etc.) + primary page fetch when no structured JSON registry exists:
- **Dynamic query hygiene (CRITICAL):**
  - Read the runtime clock first (`$TODAY`, `$CURRENT_YEAR`). **Never embed stale years from memory** in search queries.
  - Anchor queries to **official primary domains** and **current year/month**:
    - Good: `"official Anthropic API model IDs" <current_year>`, `"OpenAI API deprecations" <current_year>`, `"EU AI Act enforcement timeline" <current_year> site:europa.eu`
    - Bad: `"latest Claude model"` (often returns outdated SEO listicles), `"Node.js LTS 2024"` (year-poisoned from memory!)
- **Source priority when resolving conflicts:**
  1. Official vendor docs, changelogs, release notes, government gazettes, RFCs, arXiv primary papers.
  2. Official GitHub repos/issues/releases.
  3. Independent benchmark trackers (e.g., official leaderboard domains).
  4. Avoid relying solely on SEO blogs, AI-generated summary sites, or undated tutorials.

### Tier 5 — Honest Degraded Mode *(When Offline, Sandboxed, or Tool-Blocked)*
If your environment has **no web search AND no outbound network/registry access** (e.g., `--network none` container, air-gapped runner):
1. **Never fabricate freshness.** Do not state an unverified model ID, version, CVE, or deadline as current fact.
2. **Fall back to Tier 1** (whatever the repository's own lockfiles/configs pin).
3. **Emit an explicit disclosure marker** next to every unverified volatile item:
   - `UNVERIFIED (offline — verify before production): <best-effort placeholder>`
4. For `S4 Critical` items (security advisories, retired APIs, legal deadlines), explicitly flag that live verification is required before merging or shipping.

---

## Cross-Harness Capability Mapping (Platform-Agnostic)

Never assume fixed tool names. Inspect the tools available in your current session and bind them dynamically:

| Capability Needed | Example Tool Names Across Harnesses | Fallback if Unavailable |
|---|---|---|
| **Runtime clock** | System metadata timestamp, `date -u +%Y-%m-%d` via shell | Ask user or treat any post-training claim as `UNVERIFIED` |
| **Registry / API query** | `run_command` / `Bash` (`curl`, `python3`, `npm view`, `gh`) | Use Web Search targeting the registry/GitHub release page |
| **Web search** | `search_web`, `WebSearch`, `google_search`, `tavily_search`, `brave_search` | Shell `curl` to official JSON/docs endpoints, or Tier 5 Degraded Mode |
| **Docs / URL fetch** | `read_url_content`, `WebFetch`, `fetch` MCP, browser subagent | `curl -fsSL` (for static docs/JSON) or search snippets |
| **Domain research** | Domain skills/MCPs (`arxiv`, `openalex`, `pubmed`, `context7`) | Web Search scoped to `site:arxiv.org`, `site:nist.gov`, `site:owasp.org`, etc. |

---

## Efficiency Rules (Respect Token & Latency Budgets)

1. **Batch all independent verifications in ONE parallel turn.** Checking 6 package versions via one small Python/curl script or 3 parallel `search_web` calls costs 1 round-trip, not 6.
2. **Never re-verify inside the same session.** Once a version/model ID/status is verified in the current conversation, reuse the cached value.
3. **Never search `V0 / S0` timeless facts.** Algorithms, math theorems, core protocol RFC semantics, and pure local-code refactoring need zero external calls.
4. **Keep receipts terse.** Cite only the verified value, authoritative source, and date checked (e.g., `verified 2026-12-03 via pypi.org`), never multi-paragraph search summaries.
