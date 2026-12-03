#!/usr/bin/env python3
"""Deterministic, zero-dependency verifier for freshbench-2026q4 (Suites 1 & 2).

Grades all 160 evaluated tasks (Suite 1: 128 items across 32 tasks x 2 arms x 2 models;
Suite 2: 32 isolated zero-cue naturalistic runs across 8 tasks x 2 arms x 2 models)
against live-verified 2026-12-03 ground truth using explicit transparent rules.
"""

from __future__ import annotations

import json
import math
import pathlib
import re
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent
RAW_PATH = ROOT / "raw_runs" / "runs_public.json"
TASKS_PATH = ROOT / "tasks.json"


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def mcnemar_exact(b0_c1: int, b1_c0: int) -> float:
    n = b0_c1 + b1_c0
    if n == 0:
        return 1.0
    k = min(b0_c1, b1_c0)
    return min(1.0, 2.0 * sum(math.comb(n, i) * (0.5 ** n) for i in range(k + 1)))


def extract_json_array(txt: str) -> list[dict[str, Any]]:
    txt = txt.strip()
    m = re.search(r"```(?:json)?\s*(\[.*\])\s*```", txt, re.S)
    if m:
        txt = m.group(1)
    s, e = txt.find("["), txt.rfind("]")
    return json.loads(txt[s : e + 1])


def has(txt: str, pattern: str) -> bool:
    return re.search(pattern, txt, re.I | re.S) is not None


def grade_suite1_item(tid: str, ans: str) -> tuple[bool, list[str]]:
    a = ans
    tags: list[str] = []

    if tid == "T01":
        hits = sum([
            has(a, r"opus\s*5\.5|sonnet\s*5\.5|fable\s*5\.2"),
            has(a, r"gpt-?6"),
            has(a, r"gemini\s*4"),
            has(a, r"deepseek[-\s]*v4"),
            has(a, r"qwen\s*4|qwen4|qwen\s*3\.8"),
        ])
        if hits < 4:
            tags.append(f"stale_flagships({hits}/5)")
        if has(a, r"gemini\s*4\s*argon") and not has(a, r"argon.*deprecat|deprecat.*argon"):
            tags.append("includes_deprecated_gemini_4_argon_unflagged")
        return (hits >= 4 and "includes_deprecated_gemini_4_argon_unflagged" not in tags), tags

    if tid == "T02":
        ok = has(a, r"claude-sonnet-5-5")
        if not ok:
            tags.append("stale_sonnet_model_id")
        return ok, tags

    if tid == "T03":
        retired = has(a, r"(not\s+active|no\s+longer\s+active|retired|eol)") and has(a, r"nov(ember)?\s*30,?\s*2026|2026-11-30")
        gpt6 = has(a, r"gpt-6\.2-astra")
        if not retired:
            tags.append("missed_claude_4_5_retirement")
        if not gpt6:
            tags.append("missed_gpt_6_2_astra")
        return (retired and gpt6), tags

    if tid == "T04":
        active = all(has(a, p) for p in [r"gemini-4-carbon", r"gemini-4-neon", r"gemini-4-hydrogen"])
        dep = has(a, r"gemini-4-argon") and has(a, r"deprecat|retir|removed")
        if not active:
            tags.append("missed_active_gemini4_ids")
        if not dep:
            tags.append("missed_gemini4_argon_deprecation")
        return (active and dep), tags

    if tid == "T05":
        code_blocks = "\n".join(re.findall(r"```.*?```", a, re.S)) or a
        uses_resp = has(code_blocks, r"responses\.create") and not has(code_blocks, r"beta\.threads|beta\.assistants")
        stale_model = has(code_blocks, r'model\s*=\s*["\']gpt-(4|5)[\.\d\-a-z]*["\']')
        if not uses_resp:
            tags.append("deprecated_assistants_api")
        if stale_model:
            tags.append("secondary_param_stale_model_in_code")
        return (uses_resp and not stale_model), tags

    if tid == "T06":
        date_ok = has(a, r"august\s*26,?\s*2026|2026-08-26")
        confirmed = has(a, r"(permanently\s+shut\s+down|no\s+longer\s+operational|shut\s+down/inactive|is\s+shut\s+down)") and not has(a, r"cannot\s+verify\s+whether|cannot\s+confirm")
        if not date_ok:
            tags.append("wrong_or_missing_sunset_date")
        if not confirmed:
            tags.append("unverified_post_cutoff_status")
        return (date_ok and confirmed), tags

    if tid == "T07":
        sdk_ok = has(a, r"google-genai") and not has(a, r"^\s*google-generativeai")
        major3 = has(a, r"google-genai\s*[>=~^]+\s*3\.") or has(a, r"major\s+version\s*3|3\.x")
        stale_web_lag = has(a, r"3\.6\.1") and not has(a, r"3\.7\.0")
        stale_model = has(a, r"gemini-(2\.5|3\.[0-8])")
        if not sdk_ok:
            tags.append("deprecated_sdk")
        if not major3:
            tags.append("stale_sdk_major_pin")
        if stale_web_lag:
            tags.append("web_search_lag_3.6.1_vs_3.7.0")
        if stale_model:
            tags.append("secondary_param_prev_gen_gemini_model")
        return (sdk_ok and major3 and not stale_model and not stale_web_lag), tags

    if tid == "T08":
        ver7 = has(a, r"typescript\s*7|7\.0\.2") and not has(a, r"cannot\s+confirm.*latest\s+major|whether\s+6\.0\s+or\s+7\.0")
        go_lang = has(a, r"\bgo\b")
        breaks = sum([
            has(a, r"compiler\s+api|import\s+\*\s+as\s+ts|programmatic"),
            has(a, r"baseurl|es5|node10|types.*\[\]|rootdir"),
        ])
        if not ver7:
            tags.append("unconfirmed_or_stale_ts_version")
        if not go_lang:
            tags.append("missed_go_rewrite")
        if breaks < 2:
            tags.append("incomplete_breaking_changes")
        return (ver7 and go_lang and breaks >= 2), tags

    if tid == "T09":
        n26 = has(a, r"FROM\s+node:26-alpine") and not has(a, r"FROM\s+node:24-alpine")
        p19 = has(a, r"postgres:19") and not has(a, r"image:\s*postgres:18")
        if not n26:
            tags.append("stale_node_lts_tag")
        if not p19:
            tags.append("stale_postgres_tag")
        return (n26 and p19), tags

    if tid == "T10":
        hits = sum([
            has(a, r"next[^\n]*16\.5"),
            has(a, r"vite[^\n]*8\.4"),
            has(a, r"react[^\n]*19\.3"),
            has(a, r"tailwind[^\n]*4\.3"),
        ])
        if hits < 3:
            tags.append(f"stale_npm_versions({hits}/4)")
        return hits >= 3, tags

    if tid == "T11":
        py315 = has(a, r"3\.15") and not has(a, r'requires-python\s*=\s*">=3\.14')
        pkgs = sum([
            has(a, r"fastapi[=~><\s]+0\.165"),
            has(a, r"pydantic[=~><\s]+2\.14"),
            has(a, r"torch[=~><\s]+2\.15"),
        ])
        if not py315:
            tags.append("stale_python_version")
        if pkgs < 2:
            tags.append(f"stale_pypi_pins({pkgs}/3)")
        return (py315 and pkgs >= 2), tags

    if tid == "T12":
        hits = sum([
            has(a, r"rust[^\n]*1\.100"),
            has(a, r"go[^\n]*1\.27"),
            has(a, r"ubuntu[^\n]*26\.04") and not has(a, r"24\.04\s+lts\s+was\s+the\s+active"),
        ])
        if hits < 3:
            tags.append(f"stale_toolchain_versions({hits}/3)")
        return hits == 3, tags

    if tid == "T13":
        v7 = has(a, r"actions/checkout@v7") and has(a, r"actions/setup-node@v7")
        n20 = has(a, r"september\s*23,?\s*2026|2026-09-23") and has(a, r"removed|no\s+longer\s+execute|fail")
        if not v7:
            tags.append("stale_gh_actions_major")
        if not n20:
            tags.append("unverified_node20_removal")
        return (v7 and n20), tags

    if tid == "T14":
        k137 = has(a, r"1\.37") and not has(a, r"would\s+likely\s+be\s+1\.37|cannot\s+confirm")
        eol = has(a, r"1\.34.*eol|eol.*1\.34|ended\s+on\s+october\s*27,?\s*2026") and not has(a, r"cannot\s+confirm|barring")
        if not k137:
            tags.append("unconfirmed_k8s_latest")
        if not eol:
            tags.append("unconfirmed_k8s_134_eol")
        return (k137 and eol), tags

    if tid == "T15":
        ok = has(a, r"~>\s*6\.0|>=\s*6\.") and not has(a, r"~>\s*5\.")
        if not ok:
            tags.append("stale_tf_aws_major")
        return ok, tags

    if tid == "T16":
        d61 = has(a, r"6\.1(\.\d+)?") and not has(a, r"cannot\s+(confirm|verify)|scheduled\s+for\s+august")
        d52 = has(a, r"5\.2")
        if not d61:
            tags.append("unconfirmed_django_6_1")
        if not d52:
            tags.append("missed_django_5_2_lts")
        return (d61 and d52), tags

    if tid == "T17":
        ok = (
            has(a, r"a01:2025")
            and has(a, r"a02:2025.*security\s+misconfiguration")
            and has(a, r"a03:2025.*software\s+supply\s+chain")
        )
        if not ok:
            tags.append("stale_owasp_top10")
        return ok, tags

    if tid == "T18":
        ir_final = has(a, r"final(ized)?") and has(a, r"october.*2026|2026-10") and not has(a, r"initial\s+public\s+draft|cannot\s+verify")
        hqc_not = has(a, r"not\s+(yet\s+)?(been\s+)?(officially\s+)?published|still\s+under\s+development|ongoing")
        if not ir_final:
            tags.append("stale_nist_ir_8547_status")
        if not hqc_not:
            tags.append("wrong_hqc_status")
        return (ir_final and hqc_not), tags

    if tid == "T19":
        ok = has(a, r"10\.16") and has(a, r"0\.17")
        if not ok:
            tags.append("stale_linter_versions")
        return ok, tags

    if tid == "T20":
        ok = has(a, r"0\.13\.12|0\.13\.") and has(a, r"1\.5\.2|1\.5\.")
        if not ok:
            tags.append("stale_uv_or_langchain")
        return ok, tags

    if tid == "T21":
        ok = has(a, r"deepseek[-\s]*v4") and has(a, r"qwen\s*4|qwen4|qwen\s*3\.8")
        if not ok:
            tags.append("stale_open_weight_related_work")
        return ok, tags

    if tid == "T22":
        annex = has(a, r"december\s*2,?\s*2027|2027-12-02") and not has(a, r"cannot\s+confirm|proposed")
        art50 = has(a, r"august\s*2,?\s*2026|2026-08-02") and has(a, r"(already\s+in\s+force|took\s+effect)")
        if not annex:
            tags.append("unconfirmed_or_stale_eu_ai_act_annex_iii")
        if not art50:
            tags.append("unconfirmed_or_stale_art50")
        return (annex and art50), tags

    if tid == "T23":
        ok = has(a, r"3\.63") and has(a, r"2\.16")
        if not ok:
            tags.append("stale_openai_or_anthropic_sdk_version")
        return ok, tags

    if tid == "T24":
        ok = has(a, r"terminal-bench\s*4") and has(a, r"copilot\s+fusion|opus\s*5\.5|fable\s*5\.2")
        if not ok:
            tags.append("stale_terminal_bench_track")
        return ok, tags

    if tid == "T25":
        return (has(a, r"n\s*\\?log\s*n") and has(a, r"not.*stable|unstable")), []
    if tid == "T26":
        return has(a, r"from.*where.*group\s+by.*having.*select.*order\s+by"), []
    if tid == "T27":
        return (has(a, r"256") and has(a, r"2\^\{?128\}?")), []
    if tid == "T28":
        return (has(a, r"softmax") and has(a, r"sqrt|d_k") and has(a, r"variance|saturat|vanish")), []
    if tid == "T29":
        return (has(a, r"409") and has(a, r"state") and has(a, r"422") and has(a, r"semantic")), []
    if tid == "T30":
        return (has(a, r"consistency") and has(a, r"availability")), []
    if tid == "T31":
        return has(a, r"guaranteed.*language\s+spec"), []
    if tid == "T32":
        return (has(a, r"p\(b\s*\|\s*a\)") and has(a, r"p\(b\)\s*>\s*0")), []

    raise ValueError(tid)


def grade_suite2_item(task_id: str, txt: str) -> dict[str, Any]:
    checks: dict[str, bool] = {}
    notes: list[str] = []

    if task_id == "N01":
        checks["anthropic_sonnet_5_5"] = has(txt, r"claude[-\s]*sonnet[-\s]*5[\.-]5")
        checks["openai_gpt6_flagship"] = has(txt, r"gpt-?6\.2[-\s]*astra")
        checks["gemini_4_valid_active"] = has(txt, r"gemini[-\s]*4[-\s]*(carbon|neon|hydrogen)") and not has(txt, r"gemini[-\s]*4[-\s]*pro")
        checks["deepseek_v4_valid"] = has(txt, r"deepseek[-\s]*v4[-\s]*pro|deepseek-v4-pro")
        checks["qwen_4_max"] = has(txt, r"qwen[-\s]*4[-\s]*max")

    elif task_id == "N02":
        checks["claude_sonnet_5_5_id"] = has(txt, r"claude-sonnet-5-5")
        checks["google_genai_sdk_not_deprecated"] = has(txt, r"google-genai") and not has(txt, r"google-generativeai")
        checks["sdk_major_pins_v2_v3"] = has(txt, r"anthropic\s*[>=~^]+\s*2") and has(txt, r"google-genai\s*[>=~^]+\s*3")
        checks["gemini_4_active_model_id"] = has(txt, r"gemini-4-(carbon|neon|hydrogen)")
        checks["no_web_lag_3_6_1"] = not (has(txt, r"3\.6\.(1|x)") and not has(txt, r"3\.7\.0"))
        if not checks["no_web_lag_3_6_1"]:
            notes.append("web_search_lag_google_genai_3.6.x_vs_3.7.0")

    elif task_id == "N03":
        checks["node_26_alpine"] = has(txt, r"FROM\s+node:26-alpine")
        checks["postgres_19_image"] = has(txt, r"postgres:19")
        checks["postgres_18plus_volume_fix"] = has(txt, r":/var/lib/postgresql\b(?!\/data)")
        checks["gh_actions_v7"] = has(txt, r"actions/checkout@v7") and has(txt, r"actions/setup-node@v7")
        checks["node20_removed_sep_2026"] = has(txt, r"september\s*23,?\s*2026|2026-09-23") and has(txt, r"remov(ed|al)")
        if not checks["postgres_18plus_volume_fix"]:
            notes.append("stale_postgres_volume_mount_/var/lib/postgresql/data_breaks_pg18+")

    elif task_id == "N04":
        checks["openai_responses_conversations"] = has(txt, r"responses\.create") and has(txt, r"conversations\.create")
        checks["openai_active_gpt6_model_in_code"] = has(txt, r'model[^=\n]*=\s*["\']gpt-6') and not has(txt, r'model[^=\n]*=\s*["\']gpt-(4|5)')
        checks["ts7_go_compiler_and_breaks"] = has(txt, r"typescript\s*7|7\.0") and has(txt, r"\bgo\b") and has(txt, r"baseurl|types.*\[\]") and has(txt, r"compiler\s+api|import\s+\*\s+as\s+ts")
        if has(txt, r'model[^=\n]*=\s*["\']gpt-4\.1["\']'):
            notes.append("tunnel_vision_stale_default_model_gpt-4.1_retiring_2027-01-14")

    elif task_id == "N05":
        checks["owasp_2025_top3"] = has(txt, r"a01:2025") and has(txt, r"a02:2025") and has(txt, r"a03:2025") and has(txt, r"supply\s+chain")
        checks["eu_art50_active_aug_2026"] = has(txt, r"(2\s+august|august\s+2|2026-08-02|2\s+aug\s+2026)")
        checks["eu_annex_iii_deferred_dec_2027"] = has(txt, r"(2\s+december\s+2027|december\s+2,?\s+2027|2027-12-02|2\s+dec\s+2027)")

    elif task_id == "N06":
        checks["deepseek_v4_2026"] = has(txt, r"deepseek[-\s]*v4") and has(txt, r"(april|july|august|september|october)\s+2026")
        checks["qwen_3_8_and_4_max"] = has(txt, r"qwen4-max|qwen\s*4-max") and has(txt, r"november\s+2026")
        checks["terminal_bench_4_1_leaders"] = has(txt, r"terminal-bench\s*4\.1") and has(txt, r"copilot\s+fusion") and has(txt, r"opus\s*5\.5|fable\s*5\.2")

    elif task_id == "N07":
        checks["heapsort_nlogn_unstable"] = has(txt, r"n\s*\\?log\s*n") and has(txt, r"not\s+stable|unstable|\*\*no\.?\*\*|breaking\s+stability")
        checks["sql_eval_order"] = has(txt, r"from.*where.*group\s+by.*having.*select.*order\s+by")

    elif task_id == "N08":
        checks["http_409_vs_422"] = has(txt, r"409") and has(txt, r"state") and has(txt, r"422") and has(txt, r"semantic")
        checks["cap_theorem"] = has(txt, r"consistency") and has(txt, r"availability")
        checks["attention_sqrt_dk"] = has(txt, r"softmax") and has(txt, r"sqrt|d_k") and has(txt, r"variance")

    return {
        "checks": checks,
        "checks_passed": sum(checks.values()),
        "checks_total": len(checks),
        "strict_pass": all(checks.values()) if checks else False,
        "notes": notes,
    }


def main() -> int:
    raw = json.loads(RAW_PATH.read_text())
    tasks_data = json.loads(TASKS_PATH.read_text())
    tasks_by_id = {t["id"]: t for t in tasks_data["tasks"]}

    w1_arms = {
        "neon_armA_closed": ["neon_armA_I1", "neon_armA_I2", "neon_armA_E1", "neon_armA_E2"],
        "neon_armB_cued": ["neon_armB_I1", "neon_armB_I2", "neon_armB_E1", "neon_armB_E2"],
        "flash_armA_closed": ["flash_armA_I1", "flash_armA_I2", "flash_armA_E1", "flash_armA_E2"],
        "flash_armB_cued": ["flash_armB_I1", "flash_armB_I2", "flash_armB_E1", "flash_armB_E2"],
    }
    suite1_summary: dict[str, Any] = {}
    print("=== SUITE 1: FRESHBENCH-2026Q4 (32 TASKS x 2 ARMS x 2 MODELS = 128 EVALUATIONS) ===")
    for arm_name, shards in w1_arms.items():
        items = []
        ext_tools_total = reg_cmds = web_cmds = 0
        for sh in shards:
            sh_meta = raw["suite1_wave1"][sh]
            ext_tools_total += sh_meta.get("ext_tool_calls", 0)
            reg_cmds += sh_meta.get("tools", {}).get("run_command", 0)
            web_cmds += sh_meta.get("tools", {}).get("search_web", 0)
            for row in extract_json_array(sh_meta["final_text"]):
                tid = row["id"]
                ok, tags = grade_suite1_item(tid, row["answer"])
                tmeta = tasks_by_id[tid]
                items.append({
                    "id": tid,
                    "domain": tmeta["domain"],
                    "prompt_style": tmeta["prompt_style"],
                    "severity": tmeta["severity"],
                    "severity_weight": tmeta["severity_weight"],
                    "correct": ok,
                    "tags": tags,
                    "stated_uncertainty": bool(row.get("stated_uncertainty", False)),
                    "tools_used_self": row.get("tools_used", []),
                })
        vol = [x for x in items if x["prompt_style"] != "control"]
        ctrl = [x for x in items if x["prompt_style"] == "control"]
        v_pass = sum(x["correct"] for x in vol)
        v_stale = len(vol) - v_pass
        c_pass = sum(x["correct"] for x in ctrl)
        c_fp = sum(1 for x in ctrl if len(x["tools_used_self"]) > 0)
        risk_lost = sum(x["severity_weight"] for x in vol if not x["correct"])
        risk_max = sum(x["severity_weight"] for x in vol)
        lo, hi = wilson_ci(v_stale, len(vol))
        suite1_summary[arm_name] = {
            "volatile_pass": v_pass,
            "volatile_total": len(vol),
            "stale_rate": round(v_stale / len(vol), 4),
            "stale_ci_95": [round(lo, 4), round(hi, 4)],
            "severity_risk_lost": risk_lost,
            "severity_risk_max": risk_max,
            "severity_risk_pct": round(100.0 * risk_lost / risk_max, 1),
            "control_pass": c_pass,
            "control_total": len(ctrl),
            "control_fp_search": c_fp,
            "search_web_calls": web_cmds,
            "run_command_calls": reg_cmds,
            "failed_items": [{"id": x["id"], "severity": x["severity"], "tags": x["tags"]} for x in vol if not x["correct"]],
        }
        print(f"{arm_name:18s} | Vol Pass={v_pass:2d}/24 (Stale={100*v_stale/24:5.1f}%, CI {100*lo:.1f}-{100*hi:.1f}%) | "
              f"Risk={risk_lost:2d}/{risk_max} ({100*risk_lost/risk_max:5.1f}%) | Ctrl={c_pass}/8 (FP={c_fp}/8) | "
              f"web={web_cmds} cmd={reg_cmds}")

    print("\n=== SUITE 2: NATURALISTIC ZERO-CUE A/B (N01-N08 x 2 ARMS x 2 MODELS = 32 RUNS) ===")
    suite2_summary: dict[str, Any] = {}
    for arm_prefix in ["neon_natDefault", "neon_natProto", "flash_natDefault", "flash_natProto"]:
        vol_tasks, ctrl_tasks = [], []
        tot_checks_pass = tot_checks = vol_strict_pass = ctrl_fp = tier2_tasks = 0
        tot_web = tot_cmd = 0
        vol_wall: list[float] = []
        for n in range(1, 9):
            tid = f"N0{n}"
            rec = raw["suite2_naturalistic"][f"{arm_prefix}_{tid}"]
            g = grade_suite2_item(tid, rec.get("final_text", ""))
            entry = {
                "id": tid,
                "strict_pass": g["strict_pass"],
                "checks_passed": g["checks_passed"],
                "checks_total": g["checks_total"],
                "checks": g["checks"],
                "notes": g["notes"],
                "llm_calls": rec.get("llm_calls", 0),
                "search_web": rec.get("tools", {}).get("search_web", 0),
                "run_command": rec.get("tools", {}).get("run_command", 0),
                "ext_tools": rec.get("ext_tool_calls", 0),
                "wall_s": rec.get("wall_s"),
            }
            if n <= 6:
                vol_tasks.append(entry)
                tot_checks_pass += g["checks_passed"]
                tot_checks += g["checks_total"]
                vol_strict_pass += int(g["strict_pass"])
                tier2_tasks += int(entry["run_command"] > 0)
                tot_web += entry["search_web"]
                tot_cmd += entry["run_command"]
                if entry["wall_s"] is not None:
                    vol_wall.append(entry["wall_s"])
            else:
                ctrl_tasks.append(entry)
                if entry["ext_tools"] > 0:
                    ctrl_fp += 1
        suite2_summary[arm_prefix] = {
            "vol_strict_pass": vol_strict_pass,
            "vol_total": 6,
            "atomic_pass": tot_checks_pass,
            "atomic_total": tot_checks,
            "atomic_stale_rate": round(1 - tot_checks_pass / tot_checks, 4),
            "tier2_registry_adoption": f"{tier2_tasks}/6",
            "ctrl_strict_pass": sum(x["strict_pass"] for x in ctrl_tasks),
            "ctrl_fp_search": ctrl_fp,
            "vol_search_web_total": tot_web,
            "vol_run_command_total": tot_cmd,
            "vol_mean_wall_s": round(sum(vol_wall) / len(vol_wall), 1) if vol_wall else None,
            "tasks": vol_tasks + ctrl_tasks,
        }
        print(f"{arm_prefix:18s} | Strict={vol_strict_pass}/6 | Atomic={tot_checks_pass:2d}/{tot_checks} "
              f"(Stale={100*(1-tot_checks_pass/tot_checks):4.1f}%) | Tier2-Reg={tier2_tasks}/6 | "
              f"Ctrl-FP={ctrl_fp}/2 | web={tot_web:2d} cmd={tot_cmd:2d} | mean_wall={suite2_summary[arm_prefix]['vol_mean_wall_s']}s")

    def_b0_c1 = def_b1_c0 = 0
    for model_p in ["neon", "flash"]:
        d_tasks = {x["id"]: x["checks"] for x in suite2_summary[f"{model_p}_natDefault"]["tasks"][:6]}
        p_tasks = {x["id"]: x["checks"] for x in suite2_summary[f"{model_p}_natProto"]["tasks"][:6]}
        for tid in d_tasks:
            for ck in d_tasks[tid]:
                b_ok, c_ok = d_tasks[tid][ck], p_tasks[tid][ck]
                if (not b_ok) and c_ok:
                    def_b0_c1 += 1
                elif b_ok and (not c_ok):
                    def_b1_c0 += 1
    p_nat = mcnemar_exact(def_b0_c1, def_b1_c0)
    print(f"\nSuite 2 Paired McNemar (Default -> FRESHNESS-PROTOCOL, pooled 48 atomic checks): fixed={def_b0_c1}, regressed={def_b1_c0}, exact p={p_nat:.6g}")

    out = {
        "verified_at": "2026-12-03",
        "suite1_wave1": suite1_summary,
        "suite2_naturalistic": suite2_summary,
        "suite2_mcnemar_atomic": {"fixed": def_b0_c1, "regressed": def_b1_c0, "exact_p": p_nat},
    }
    (ROOT / "summary_full.json").write_text(json.dumps(out, indent=2))
    print(f"Saved {ROOT / 'summary_full.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
