#!/usr/bin/env python3
"""Generate and verify multi-harness rule files from one canonical FRESHNESS-PROTOCOL text."""

from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

DESCRIPTION = (
    "Model-agnostic temporal verification protocol for any LLM and coding agent: "
    "classifies Volatility x Impact Severity (None to Critical), routes volatile checks "
    "to direct registries and primary docs, sweeps secondary parameters, and skips "
    "timeless fundamentals."
)

BODY = """# FRESHNESS-PROTOCOL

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
"""

TARGETS: dict[str, str] = {
    "rules/AGENTS.md": BODY,
    "rules/GEMINI.md": BODY,
    "rules/cline/freshness-protocol.md": BODY,
    "rules/copilot/copilot-instructions.md": BODY,
    "rules/kiro/freshness-protocol.md": BODY,
    "rules/windsurf/freshness-protocol.md": f"---\ntrigger: always_on\n---\n{BODY}",
    "rules/cursor/freshness-protocol.mdc": f"---\ndescription: {DESCRIPTION}\nalwaysApply: true\n---\n{BODY}",
}


def main() -> int:
    check_only = "--check" in sys.argv[1:]
    stale: list[str] = []
    for rel, content in TARGETS.items():
        path = ROOT / rel
        if check_only:
            if not path.exists() or path.read_text() != content:
                stale.append(rel)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
    if check_only:
        if stale:
            print("Out-of-sync rule files:", stale, file=sys.stderr)
            return 1
        print(f"OK: {len(TARGETS)} rule files in sync.")
        return 0
    print(f"Generated {len(TARGETS)} rule files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
