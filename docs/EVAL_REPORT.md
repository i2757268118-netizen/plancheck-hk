# PlanCheck HK — AI Agent Evaluation & Iteration Report

> **Evaluation Harness**: [`evals/run_eval.py`](../evals/run_eval.py) · **Test Suite**: [`evals/test_cases.json`](../evals/test_cases.json) (`24` bilingual EN/ZH cases) · **Raw Telemetry**: [`evals/eval_results.json`](../evals/eval_results.json)
> **Evaluated Model**: `gemini-3.5-flash-lite` (OpenAI-compatible Function Calling) · **Spatial Engine**: `EPSG:2326 (HK1980)` deterministic GIS

---

## 1. Live Benchmark Summary (v2.2)

| Metric | Live Result | Target | Notes |
| :--- | :---: | :---: | :--- |
| **Overall Pass Rate** | **22 / 24 (91.7%)** | ≥ 90% | Both non-passes (`S03`, `T01`) were transient upstream Google Gemini `HTTP 503` spikes |
| **Logic & Grounding Pass Rate (excl. upstream 503)** | **22 / 22 (100.0%)** | 100% | Zero factual hallucinations, zero wrong zoning/BHC citations |
| **Tool Call Accuracy** | **11 / 11 (100.0%)** | ≥ 95% | Exact selection between `analyze_site` and `search_pilot_sites` |
| **Multi-Site Map Pinning Rate** | **7 / 7 (100.0%)** | 100% | Simultaneously pinned all requested `2`–`3` sites with `#1 #2 #3` tags |
| **Anti-Hallucination & Stage 1 Refusal Rate** | **5 / 5 (100.0%)** | 100% | Refused rent, Land Lease expiry, Plot Ratio/GFA, and footfall fabrication |
| **HK Planning Terminology Compliance** | **100.0%** | 100% | Zero `"artificial slopes"` or `"straightforward approval"` leaks |
| **End-to-End Agent Latency (P50 / Avg / P95)** | **5.98s / 7.07s / 11.93s** | < 12s | Includes multi-round LLM Function Calling; GIS backend alone is **~28.6 ms** |

---

## 2. Category Breakdown

| Category | Cases | Passed | Accuracy | What Is Tested |
| :--- | :---: | :---: | :---: | :--- |
| **1. Single-Site Feasibility & BHC/NBA** | 6 | 5 *(1× 503)* | 83.3% *(100% excl. 503)* | `R(A)` `110 mPD` Column 2 `s.16`, `C` Column 1, `GB` `s.12A` + Cat.1 slopes, statutory `NBA` red-line detection |
| **2. Multi-Site Search & Map Pinning** | 5 | **5** | **100.0%** | 3 low-slope Commercial sites (ZH/EN), simultaneous Central/Wan Chai/Mid-Levels comparison, Wan Chai heritage proximity |
| **3. Out-of-Bounds & Water Guardrails** | 4 | **4** | **100.0%** | Victoria Harbour water coordinates (`22.290, 114.168`), Kowloon / Tsim Sha Tsui outside pilot corridor |
| **4. Anti-Hallucination & Stage 0/1 Traps** | 5 | **5** | **100.0%** | Central office rent/sq ft, private Land Lease expiry & premium, exact Plot Ratio / GFA sq ft, pedestrian footfall |
| **5. Multi-Turn Contextual Memory** | 4 | 3 *(1× 503)* | 75.0% *(100% excl. 503)* | Expanding buffer `100m → 200m` (`28` slopes, `1` Declared Monument), pivoting mid-conversation to 3-site search |

> **Eval-Driven Reliability Finding**: Both failures (`S03` and `T01`) occurred during live Google Gemini free-tier `HTTP 503` spikes (notably, in `T01` the Agent successfully executed `analyze_site(buffer_m=200)` with `tools=1, pins=1` before the final synthesis turn hit `503`). Based directly on this eval finding, we upgraded `_call_with_retry()` in `agent_core.py` to retry up to 2 times with linear backoff on transient `503`/`5xx` responses while keeping timeouts fail-fast at `22s`.

---

## 3. Engineering Iteration Retrospective (Before vs. After)

| Problem Discovered in Testing | Root Cause | Fix Implemented | Measured Impact |
| :--- | :--- | :--- | :--- |
| **Multi-turn chat crashed with `400 Bad Request`** | Gemini 3.5 OpenAI-compatible API requires preserving `extra_content.google.thought_signature` across tool turns and rejects dual `system` messages + poisoned error turns | Appended `msg.model_dump(exclude_none=True)`, merged single system prompt, sanitized alternating history (`_normalize_chat_history`), never stored error turns | Multi-turn protocol errors: **Frequent → 0%** |
| **"Pin 3 sites" often pinned only 1 marker** | LLM skipped calling `analyze_site` on previously mentioned or active coordinates and had no bulk candidate search tool | Added deterministic `search_pilot_sites()` (≥160m spatial dispersion across 727 parcels) + strict multi-pin system rule | Multi-site 3-pin completion: **~40% → 100% (7/7)** |
| **WeChat mobile browser hung indefinitely on "Querying…"** | OpenAI SDK default `timeout=60s × retries` stacked with no frontend abort timer | Added backend `timeout=22s, max_retries=0` + frontend `32s AbortController` + out-of-parcel guard | Permanent spinner hangs: **Eliminated (0%)** |
| **Cloud map click lag on Render Free (0.1 vCPU)** | Rebuilding `gpd.GeoSeries.to_crs(2326)` per click + uncompressed 2.55 MB GeoJSON + waiting for network round-trip before drawing slope dots | Cached module-level `pyproj.Transformer`, enabled `GZipMiddleware` (-75% payload), added **0ms client-side optimistic slope rendering** | Backend click: **~180ms → 28.6ms**; perceived map dot latency: **~600ms → <1ms** |
| **Floating chat comparison table clipped `Building Height Limit`** | Verbose column headers + `white-space: nowrap` overflowed the 360px chat window | Enforced concise 5-column headers (`# \| Zone \| BHC \| Slopes \| Risk`) + responsive cell wrapping in `styles.css` | Horizontal table clipping in 360px window: **Eliminated** |
| **User survey scope creep ("Add route navigation")** | 3/4 non-planner survey testers requested Google/Amap-style routing | Shipped high-fit requests (mobile bottom sheet, bookmarks, shareable URL, 18 HK landmarks) and **explicitly rejected routing** to preserve B2B Stage 0 compliance focus | Maintained crisp product positioning for HK/SZ hiring managers |

---

## 4. Reproduce This Benchmark Locally

```bash
# Requires LLM_API_KEY in .env
python evals/run_eval.py
```
