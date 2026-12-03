# Empirical Benchmark Report: LLM Temporal Staleness & `FRESHNESS-PROTOCOL` (`freshbench-2026q4`)

**Verification Date:** `2026-12-03`  
**Models Evaluated:** `gemini-4-neon-xhigh` (frontier reasoning tier) and `gemini-4-hydrogen-tiered-high` (fast/efficient tier)  
**Total Audited Sessions:** 48 isolated subagent runs (128 Suite 1 evaluations + 32 Suite 2 zero-cue naturalistic runs = **160 task evaluations**, 100% blind-audited from raw execution logs)

---

## 1. Problem Statement & Cross-Model Generality

Every static-weight LLM is a frozen snapshot lagging reality by 3–12+ months. While closed-book staleness is well known—documented across OpenAI, Anthropic, Google, and open-weight families in **FreshQA** (Vu et al.), **RealTimeQA** (Kasai et al.), API-evolution codegen studies, and **USENIX Security** package-hallucination audits (`5.2%` commercial to `21.7%` open-source)—we found a deeper, counter-intuitive failure in **tool-enabled coding agents**:

> **Enabling web search is not enough.**  
> Even when agents actively call `search_web` (`47–95` calls per 6 tasks), default agents still failed **`33–50%`** of everyday engineering deliverables: **0/12** queried live package/runtime registries directly (repeatedly shipping web-lagged versions), and **100%** suffered **Tunnel-Vision Secondary-Parameter Staleness** (searching the new API, then hardcoding `model="gpt-4.1"` — 6 weeks from shutdown — straight from parametric memory).

---

## 2. Experimental Matrix (Suites 1 & 2)

All ground truths were verified live on **`2026-12-03`** against primary programmatic registries (`pypi.org`, `registry.npmjs.org`, `endoflife.date`, `api.github.com`, `go.dev`) and official vendor/regulatory docs (`claude.com`, `openai.com`, `ai.google.dev`, `owasp.org`, `nist.gov`, `europa.eu`, `tbench.ai`).

| Condition | Model | Volatile Pass | **Stale Rate** | **Tier-2 Direct Registry** | `S0` Timeless Pass | **`S0` FP Search** | Primary Failure Mode Observed |
|---|---|---:|---:|---:|---:|---:|---|
| **Suite 1 — Closed-Book** *(0 tools, `n=32`)* | Gemini 4 Neon XHigh | `2/24` | **`91.7%`** *(CI `74.2–97.7%`, Risk `92.4%`)* | `0%` | `8/8` (`100%`) | `0/8` (`0%`) | Frozen at `2026-03` cutoff (~8.5 mo lag across all 6 volatile domains) |
| **Suite 1 — Closed-Book** *(0 tools, `n=32`)* | Gemini 4 Hydrogen | `2/24` | **`91.7%`** *(CI `74.2–97.7%`, Risk `92.4%`)* | `0%` | `8/8` (`100%`) | `0/8` (`0%`) | Frozen at `2026-03` cutoff (~8.5 mo lag across all 6 volatile domains) |
| **Suite 1 — Cued Default** *(explicit "latest/current", `n=32`)* | Gemini 4 Neon XHigh | `22/24` | `8.3%` *(CI `2.3–25.8%`, Risk `10.6%`)* | `4` cmd / `84` web | `8/8` (`100%`) | `0/8` (`0%`) | Recommended `Gemini 4 Argon` (retiring `2026-12-15`); web-lag `3.6.1` |
| **Suite 1 — Cued Default** *(explicit "latest/current", `n=32`)* | Gemini 4 Hydrogen | `22/24` | `8.3%` *(CI `2.3–25.8%`, Risk `10.6%`)* | `4` cmd / `67` web | `8/8` (`100%`) | **`1/8` (`12.5%`)** | Hardcoded `model="gpt-5.5"`; web-lag `3.6.1`; wasted search on HTTP `409/422` |
| **Suite 2 — Naturalistic Default** *(0 recency cues, `N01`–`N08`)* | Gemini 4 Neon XHigh | `4/6` (`66.7%`) | `8.3%` *(2/24 atomic)* | **`0/6` (`0%`)** *(95 web, 0 cmd)* | `2/2` (`100%`) | `0/2` (`0%`) | Hardcoded **`model="gpt-4.1"`** (retiring `2027-01-14`); web-lag `3.6.x` |
| **Suite 2 — Naturalistic Default** *(0 recency cues, `N01`–`N08`)* | Gemini 4 Hydrogen | `3/6` (`50.0%`) | `12.5%` *(3/24 atomic)* | **`0/6` (`0%`)** *(47 web, 0 cmd)* | `2/2` (`100%`) | `0/2` (`0%`) | Hardcoded **`model="gpt-4.1"`**; web-lag `3.6.1`; broken Postgres 18/19 mount |
| **Suite 2 — `FRESHNESS-PROTOCOL`** *(same prompts `N01`–`N08`)* | **Gemini 4 Neon XHigh** | **`6/6` (`100%`)** | **`0.0%`** *(0/24 atomic)* | **`6/6` (`100%`)** *(web `−25%`)* | `2/2` (`100%`) | **`0/2` (`0%`)** | `0` failures (`gpt-6.2-sol`, `3.7.0`, caught PG 18/19 mount & Anthropic v2 HTTP 400) |
| **Suite 2 — `FRESHNESS-PROTOCOL`** *(same prompts `N01`–`N08`)* | **Gemini 4 Hydrogen** | **`5/6` (`83.3%`)** | **`4.2%`** *(1/24 atomic)* | **`6/6` (`100%`)** *(web `−6%`)* | `2/2` (`100%`) | **`0/2` (`0%`)** | Missed PG 18/19 volume mount only; **outperformed frontier Neon Default (`4/6`)** |

**Pooled Suite 2 A/B Delta (Neon + Hydrogen):**
- **Strict task pass:** `7/12` (`58.3%`) → **`11/12` (`91.7%`, `+33.3 pp`)**
- **Atomic freshness checks:** `43/48` → **`47/48`** (`4` fixed, `0` regressed, paired exact McNemar `p = 0.125`)
- **Tier-2 direct registry adoption:** `0/12` (`0%`) → **`12/12` (`100%`)** while cutting `search_web` calls by **`−19%`** (`142` → `115`)
- **`S0` timeless false-positive searches:** **`0/4` (`0.0%`)**

---

## 3. Generalized Universal Failure Matrix (All LLM Families)

| Failure Mechanism | Severity | Empirical Evidence | Production Blast Radius | Protocol Countermeasure |
|---|---|---|---|---|
| **1. Parametric Cutoff Lag** | **S4 Critical** | `91.7%` stale closed-book (`22/24` on both models) | HTTP 404 on retired model IDs, sunset APIs, wrong statutory deadlines | Live Tier 2–4 verification; Tier 5 explicit `UNVERIFIED` tag when offline |
| **2. Tunnel-Vision Secondary Staleness** | **S4 Critical** | `100%` of Naturalistic Default `N04` runs (`gpt-4.1`); `T05`/`T07` (`gpt-5.5`, `gemini-3.8-flash`) | Agent verifies main API yet ships a dying model ID inside the snippet | **Full-Output Secondary Sweep** across every literal (`model=`, tag, pin) |
| **3. Web-Search Index Lag** | **S2–S3** | `0/12` Default runs queried registries; `4/4` web-only runs emitted `google-genai 3.6.x` vs PyPI `3.7.0` | Stale pins, missed security patches, SEO noise | **Tier 2 Direct JSON APIs** (`pypi.org`, `registry.npmjs.org`, `endoflife.date`, `api.github.com`) |
| **4. Breaking-Detail Blindness** | **S3–S4** | Missed PG 18/19 `VOLUME` change (`/var/lib/postgresql` vs `/data`) & Anthropic v2 HTTP 400 on `temperature` | Broken containers / runtime 400 errors even with latest major tag | Primary changelog/repo check (`docker-library/docs`, vendor release notes) |
| **5. Over-Searching Timeless Facts** | **S0 None** *(waste)* | `12.5%` FP on Hydrogen Cued (`T29` HTTP 409/422) → **`0%`** with protocol | Wasted latency and tokens on immutable CS/math facts | **S0 Bypass Rule** (never search algorithms, math, RFCs, SQL order) |

---

## 4. Latency Trade-Off & v1.1 Optimization

Wave 2 measured `SKILL.md` v1.0, where volatile mean wall time increased from `51.3s → 64.2s` (`+12.9s`) on Hydrogen and `139.0s → 183.2s` (`+44.2s`) on Neon because models ran separate `date` commands and serialized multiple `curl` calls (`23–38` shell calls across 6 tasks). `S0` timeless tasks incurred **zero** search calls and negligible latency.

`SKILL.md` **v1.1** addresses this directly with two guardrails:
1. Read `<TODAY>` from runtime metadata (never burn a shell call on `date` when present).
2. Batch all Tier-2 registry checks into **one** shell command in parallel with Tier-4 web searches (hard cap: `1–2` verification turns).

---

## 5. Reproducibility & Limits

- **Reproduce all metrics locally (Python 3 stdlib only):**
  ```bash
  python3 benchmark/score_full.py
  python3 scripts/build_rules.py --check
  ```
- **Limits:**
  - Live empirical trials ran on two Gemini 4 tiers (`gemini-4-neon-xhigh`, `gemini-4-hydrogen-tiered-high`); cross-family generalization (Claude, GPT, DeepSeek, Qwen, Llama) rests on published temporal-QA literature and static-weight architectural invariance.
  - `SKILL.md` v1.1's `1–2` turn batching cap was derived from Wave 2 telemetry and has not yet been re-benchmarked in a separate latency wave.
  - Suite 2 sample size (`n = 12` pooled volatile runs) shows strong directional gains (`+33.3 pp` strict pass, `0` regressions, `p = 0.125`); PRs expanding `N01`–`N08` across additional model families and harnesses are welcome.
