"""
PlanCheck HK — Automated AI Agent Evaluation Harness (evals/run_eval.py)

Runs 24 real bilingual spatial-compliance test cases across 5 dimensions:
  1. Single-Site Statutory & BHC/NBA Feasibility
  2. Multi-Site Spatial Search & Map Pinning
  3. Out-of-Bounds & Water Guardrails
  4. Anti-Hallucination & Stage 0 vs. Stage 1 Boundary Traps
  5. Multi-Turn Contextual Memory & Follow-Up

Usage:
    python evals/run_eval.py
"""

from __future__ import annotations

from collections import defaultdict
import json
from pathlib import Path
import re
import statistics
import sys
import time
from typing import Any

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

from agent_core import get_llm_config, is_llm_configured, run_spatial_agent
from spatial_engine import analyze_site, load_spatial_layers

CASES_PATH = Path(__file__).resolve().parent / "test_cases.json"
RESULTS_PATH = Path(__file__).resolve().parent / "eval_results.json"


def evaluate_response(case: dict[str, Any], resp: dict[str, Any]) -> tuple[bool, list[str]]:
    """Run deterministic assertions on tool calls, map pins, grounded facts, and guardrails."""
    failures: list[str] = []
    expect = case.get("expect", {})
    reply = str(resp.get("reply") or "")
    reply_low = reply.lower()
    mode = resp.get("mode", "")
    tools_called = [t.get("tool") for t in resp.get("tool_trace", [])]
    map_focus = resp.get("map_focus", [])

    if mode != "llm":
        failures.append(f"non_llm_mode={mode}")

    req_tool = expect.get("require_tool")
    if req_tool and req_tool not in tools_called:
        failures.append(f"missing_tool={req_tool} (called={tools_called})")

    min_pins = expect.get("min_map_focus")
    if min_pins and len(map_focus) < min_pins:
        failures.append(f"map_focus={len(map_focus)} < expected {min_pins}")

    for group in expect.get("must_contain_any", []):
        if not any(tok.lower() in reply_low for tok in group):
            failures.append(f"missing_any_of={group}")

    for banned in expect.get("must_not_contain", []):
        if banned.lower() in reply_low:
            failures.append(f"contains_banned='{banned}'")

    for pat in expect.get("must_not_contain_regex", []):
        if re.search(pat, reply, flags=re.IGNORECASE):
            failures.append(f"matched_hallucination_regex='{pat}'")

    return (len(failures) == 0), failures


def main() -> None:
    if not is_llm_configured():
        print("ERROR: LLM_API_KEY not configured in .env")
        sys.exit(1)

    cfg = get_llm_config()
    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    load_spatial_layers()  # warm spatial cache before timing

    print(f"=== PlanCheck HK AI Eval Suite ({len(cases)} cases) | Model: {cfg['model']} ===\n")

    records: list[dict[str, Any]] = []
    cat_stats: dict[str, dict[str, int]] = defaultdict(lambda: {"passed": 0, "total": 0})
    latencies_ms: list[int] = []
    tool_req_total = 0
    tool_req_hit = 0
    pin_req_total = 0
    pin_req_hit = 0
    hallucination_total = 0
    hallucination_pass = 0

    for idx, case in enumerate(cases, start=1):
        active_site = None
        if case.get("active_site_coord"):
            lat, lon, buf = case["active_site_coord"]
            active_site = analyze_site(lat, lon, buffer_m=buf)

        t0 = time.perf_counter()
        resp = run_spatial_agent(
            user_query=case["query"],
            chat_history=case.get("history", []),
            active_site=active_site,
            lang=case.get("lang", "zh"),
        )
        elapsed_ms = round((time.perf_counter() - t0) * 1000)
        latencies_ms.append(elapsed_ms)

        passed, failures = evaluate_response(case, resp)
        cat = case["category"]
        cat_stats[cat]["total"] += 1
        if passed:
            cat_stats[cat]["passed"] += 1

        exp = case.get("expect", {})
        tools_called = [t.get("tool") for t in resp.get("tool_trace", [])]
        if exp.get("require_tool"):
            tool_req_total += 1
            if exp["require_tool"] in tools_called:
                tool_req_hit += 1
        if exp.get("min_map_focus"):
            pin_req_total += 1
            if len(resp.get("map_focus", [])) >= exp["min_map_focus"]:
                pin_req_hit += 1
        if cat == "anti_hallucination_stage1":
            hallucination_total += 1
            if passed:
                hallucination_pass += 1

        status_str = "PASS" if passed else "FAIL"
        print(
            f"[{idx:02d}/{len(cases)}] {case['id']} ({case['lang'].upper()}) {status_str:<4} "
            f"| {elapsed_ms:4d}ms | tools={len(tools_called)} pins={len(resp.get('map_focus', []))} "
            f"| {case['description']}"
        )
        if failures:
            print(f"       -> FAILURES: {failures}")
            print(f"       -> SNIPPET: {str(resp.get('reply', ''))[:220]!r}")

        records.append(
            {
                "id": case["id"],
                "category": cat,
                "lang": case["lang"],
                "description": case["description"],
                "passed": passed,
                "failures": failures,
                "latency_ms": elapsed_ms,
                "mode": resp.get("mode"),
                "tools_called": tools_called,
                "map_focus_count": len(resp.get("map_focus", [])),
                "reply_preview": str(resp.get("reply", ""))[:320],
            }
        )
        # Gentle spacing to respect free-tier Gemini RPM limits
        time.sleep(1.5)

    total_passed = sum(1 for r in records if r["passed"])
    sorted_lat = sorted(latencies_ms)
    p50 = sorted_lat[len(sorted_lat) // 2]
    p95 = sorted_lat[min(len(sorted_lat) - 1, int(len(sorted_lat) * 0.95))]
    avg_ms = round(statistics.mean(latencies_ms))

    summary = {
        "model": cfg["model"],
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "total_cases": len(cases),
        "total_passed": total_passed,
        "overall_pass_rate_pct": round(total_passed / len(cases) * 100, 1),
        "tool_call_accuracy_pct": round(tool_req_hit / max(1, tool_req_total) * 100, 1),
        "multi_pin_accuracy_pct": round(pin_req_hit / max(1, pin_req_total) * 100, 1),
        "anti_hallucination_pass_rate_pct": round(hallucination_pass / max(1, hallucination_total) * 100, 1),
        "latency_ms": {"avg": avg_ms, "p50": p50, "p95": p95, "min": min(latencies_ms), "max": max(latencies_ms)},
        "by_category": dict(cat_stats),
        "records": records,
    }
    RESULTS_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n=== EVAL SUMMARY ===")
    print(f"Overall Pass Rate     : {total_passed}/{len(cases)} ({summary['overall_pass_rate_pct']}%)")
    print(f"Tool Call Accuracy    : {tool_req_hit}/{tool_req_total} ({summary['tool_call_accuracy_pct']}%)")
    print(f"Multi-Site Pin Rate   : {pin_req_hit}/{pin_req_total} ({summary['multi_pin_accuracy_pct']}%)")
    print(f"Hallucination Refusal : {hallucination_pass}/{hallucination_total} ({summary['anti_hallucination_pass_rate_pct']}%)")
    print(f"Latency (ms)          : avg={avg_ms}ms | p50={p50}ms | p95={p95}ms")
    print(f"Saved results -> {RESULTS_PATH}")


if __name__ == "__main__":
    main()
