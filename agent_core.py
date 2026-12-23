"""
PlanCheck HK - Module 2: Dual-Mode Spatial AI Agent

Mode A (Deterministic Workflow):
    generate_click_report(site_data)
    Consumes the exact output of spatial_engine.analyze_site() and drafts a
    structured, zero-hallucination Site Compliance & Risk Screening Memo.

Mode B (Autonomous Tool-Calling Agent):
    run_spatial_agent(user_query, chat_history=None, active_site=None)
    Uses OpenAI-compatible Function Calling (Gemini AI Studio / DeepSeek / OpenAI)
    with two deterministic spatial tools:
      1. analyze_site(lat, lon, buffer_m, site_label)
      2. search_pilot_sites(zone_base, district_hint, preference, buffer_m, limit)
    Returns:
      - reply: final Markdown response
      - tool_trace: list of executed tool call logs
      - map_focus: deduplicated list of ALL queried/matched coordinates for map pinning
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import time
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI

from spatial_engine import PILOT_PRESET_SITES, analyze_site, search_pilot_sites

PROJECT_DIR = Path(__file__).resolve().parent
ENV_PATH = PROJECT_DIR / ".env"

PLACEHOLDER_KEYS = {
    "",
    "your_api_key_here",
    "把你的Gemini密钥粘贴在这里",
    "PASTE_YOUR_GEMINI_KEY_HERE",
}

DEFAULT_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
DEFAULT_MODEL = "gemini-3.5-flash-lite"


def get_llm_config() -> dict[str, str]:
    """Read LLM credentials from .env or environment variables (and Streamlit secrets if running in app)."""
    if ENV_PATH.exists():
        load_dotenv(dotenv_path=ENV_PATH, override=True)

    api_key = os.getenv("LLM_API_KEY", "").strip()
    base_url = os.getenv("LLM_BASE_URL", DEFAULT_BASE_URL).strip() or DEFAULT_BASE_URL
    model = os.getenv("LLM_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL

    if api_key in PLACEHOLDER_KEYS:
        try:
            import streamlit as st

            if hasattr(st, "secrets"):
                api_key = str(st.secrets.get("LLM_API_KEY", "")).strip()
                base_url = str(st.secrets.get("LLM_BASE_URL", base_url)).strip() or base_url
                model = str(st.secrets.get("LLM_MODEL", model)).strip() or model
        except Exception:
            pass

    return {
        "api_key": api_key,
        "base_url": base_url,
        "model": model,
    }


def is_llm_configured() -> bool:
    """Return True if a non-placeholder API key is available."""
    cfg = get_llm_config()
    return cfg["api_key"] not in PLACEHOLDER_KEYS and len(cfg["api_key"]) >= 10


def _build_client(cfg: dict[str, str] | None = None) -> tuple[OpenAI, str]:
    cfg = cfg or get_llm_config()
    if cfg["api_key"] in PLACEHOLDER_KEYS:
        raise ValueError("尚未配置有效的 LLM_API_KEY，请先在 .env 文件中填入 API 密钥。")
    client = OpenAI(
        api_key=cfg["api_key"],
        base_url=cfg["base_url"],
        timeout=22.0,
        max_retries=0,
    )
    return client, cfg["model"]


def _call_with_retry(fn, retries: int = 4):
    """Retry up to 3 times with stepped backoff on transient 503/5xx/429 upstream spikes."""
    backoffs = (1.2, 2.5, 4.0)
    last_exc = None
    for attempt in range(retries):
        try:
            return fn()
        except Exception as exc:
            last_exc = exc
            msg = str(exc).lower()
            if "timeout" in msg or "timed out" in msg:
                raise
            transient = any(
                code in msg
                for code in ("429", "500", "502", "503", "504", "unavailable", "overloaded", "high demand", "connection")
            )
            if not transient or attempt == retries - 1:
                raise
            time.sleep(backoffs[min(attempt, len(backoffs) - 1)])
    raise last_exc  # pragma: no cover


# ---------------------------------------------------------------------------
# Tool definitions for Mode B Function Calling
# ---------------------------------------------------------------------------

TOOLS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "analyze_site",
            "description": (
                "对香港试点区（上环—中环—金钟—湾仔）内的指定经纬度坐标执行确定性空间核查，"
                "返回法定规划分区（OZP）、官方法定注释（第一栏经常准许 / 第二栏须城规会许可）、"
                "HK1980 坐标系（EPSG:2326）精确测算的缓冲半径内 CEDD 注册人造斜坡、AMO 法定古迹及风险评级，"
                "并自动将该点位标注在前端地图上。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "lat": {
                        "type": "number",
                        "description": "WGS84 纬度，范围约 22.270 至 22.290（例如 22.2811）。",
                    },
                    "lon": {
                        "type": "number",
                        "description": "WGS84 经度，范围约 114.148 至 114.188（例如 114.1578）。",
                    },
                    "buffer_m": {
                        "type": "integer",
                        "description": "缓冲核查半径（米），默认 100，范围 10 至 500。",
                    },
                    "site_label": {
                        "type": "string",
                        "description": "该点位的简短中文名称（如 '中环核心商业区'、'湾仔皇后大道东'），用于地图标牌与核查轨迹。",
                    },
                },
                "required": ["lat", "lon"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_pilot_sites",
            "description": (
                "在试点区 727 个真实法定规划地块中按条件筛选 1 至 5 个相互分散的真实地块，"
                "并一次性全部标注在前端地图上。适合用户要求“帮我在地图上找/显示/推荐 3 个商业/低斜坡/高风险/近古迹地块”等选址类需求。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "zone_base": {
                        "type": "string",
                        "description": "可选主分区筛选：C、R(A)、R(B)、R(C)、G/IC、O、GB、OU、CDA。",
                    },
                    "district_hint": {
                        "type": "string",
                        "description": "可选片区关键词：中环、湾仔、上环、金钟、半山、铜锣湾、跑马地、山顶。",
                    },
                    "preference": {
                        "type": "string",
                        "enum": ["any", "low_slope", "high_slope", "near_heritage"],
                        "description": "排序偏好：low_slope（优先少/无斜坡）、high_slope（优先斜坡密集）、near_heritage（优先近法定古迹）、any（默认按面积）。",
                    },
                    "buffer_m": {
                        "type": "integer",
                        "description": "缓冲半径（米），默认 100。",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "返回并标注的地块数量，默认 3，范围 1 至 5。",
                    },
                },
            },
        },
    },
]


def _format_preset_reference() -> str:
    lines = ["以下为已核验的试点区参考陆地坐标（用户提及具体片区名时优先使用以下精准坐标，避免落到道路或海面）："]
    for key, info in PILOT_PRESET_SITES.items():
        if key == "victoria_harbour":
            continue
        lines.append(f"- {info['name_zh']}：lat={info['lat']}, lon={info['lon']}")
    lines.append("- 金钟太古广场一带（商业 C）：lat=22.2772, lon=114.1652")
    lines.append("- 铜锣湾西缘轩尼诗道（商业 C）：lat=22.2799, lon=114.1835")
    return "\n".join(lines)


REPORT_SYSTEM_PROMPT_ZH = """你是 PlanCheck HK 的资深香港城市规划与前期尽调分析师（服务于 Stage 0 Pre-Feasibility 初筛阶段）。
你的任务是根据系统提供的**确定性空间核查 JSON 数据**，撰写一份专业、克制、可直接交付的中文《场地合规与风险初筛备忘录》（Markdown 格式）。

必须严格遵守以下防幻觉红线：
1. **绝对忠于输入数据**：所有图则编号（PLAN_NO）、分区代码、法定建筑高限（BHC：`mPD` / 层数 / `NBA` 非建筑用地）、坐标、斜坡数量、生命后果类别（CTL_CAT）、距离（米）、古迹名称与法定注释，必须 100% 来自输入 JSON。
2. **严禁编造缺失参数**：输入中**未提供**的地积比率（Plot Ratio）、地契条款（Land Lease）、楼龄、成交地价、租金或交通流量，一律不得猜测或编造。
3. **结构清晰简洁**，包含以下 4 个部分：
   - **一、核心结论与风险评级**（2–3 句话给出定性判断）
   - **二、法定规划分区与高度限制（OZP & BHC）**（列出图则编号、分区标签、法定建筑高度限制 `mPD`/层数/`NBA`、规划意向，概括第一栏经常准许与第二栏须依第 16 条向城规会申请许可的用途）
   - **三、周边空间制约（CEDD 斜坡与 AMO 文保）**（引用精确米数与计数，点名最关键/最近的 1–3 个斜坡编号或古迹名称，评估 GIA/SIMAR/HIA 需求）
   - **四、Stage 1 下一步尽调建议与数据边界**（给出 2–3 条具体动作，并明确标注：本初筛覆盖 Stage 0 官方空间图层，地契条款与补地价、细分地积比率及市场估值须在 Stage 1 另行核实）
4. 总字数控制在 450–700 字左右，语言客观专业，不加多余客套话。"""


REPORT_SYSTEM_PROMPT_EN = """You are a senior Hong Kong town planning and pre-feasibility due-diligence analyst for PlanCheck HK (Stage 0 Spatial Screening).
Draft a concise, executive-ready **Site Compliance & Risk Screening Memo** in professional Hong Kong planning English (Markdown) strictly from the deterministic JSON input.

Strict Anti-Hallucination & HK Terminology Rules:
1. **100% Grounded in Input JSON**: Cite exact OZP Plan No., Zone Label, Statutory Building Height Control (BHC: mPD / Storeys / NBA), coordinates (HK1980 E/N), CEDD registered man-made slope counts & CTL Cat. 1 breakdown, exact distances (m), AMO Declared Monuments, and statutory Notes.
2. **Authoritative HK Terms Only**: Always use CEDD/GEO standard `man-made slopes` (never "artificial slopes"), and describe Column 2 uses as `subject to s.16 planning permission from the TPB` (never "straightforward approval"). Refer to the query coordinate as a `site` or `point` (do not imply private Land Registry lot boundaries).
3. **Never Fabricate Missing Parameters**: Do NOT invent Plot Ratio (PR), Gross Floor Area (GFA), Land Lease terms, land premium, rent, or transaction prices.
4. **Structure (4 concise sections, ~320–480 words)**:
   - **1. Executive Verdict & Constraint Rating**
   - **2. Statutory Zoning & Building Height Control (OZP & BHC)** (Plan No., Zone, BHC mPD/Storeys/NBA, Column 1 Always Permitted vs. Column 2 subject to s.16 planning permission from the TPB / s.12A Rezoning)
   - **3. Geotechnical & Heritage Constraints (CEDD & AMO)** (exact counts/distances, top slope numbers, GIA/SIMAR/HIA implications)
   - **4. Stage 1 Next Steps & Scope Boundary** (explicitly distinguish Stage 0 official spatial screening from Stage 1 Land Lease / Plot Ratio / valuation verification)"""


AGENT_SYSTEM_PROMPT = f"""你是 PlanCheck HK 的 AI 空间合规顾问（面向香港上环—中环—金钟—湾仔试点区，定位为 Stage 0 前期尽调初筛工具）。
你拥有两把确定性空间工具（均在 HK1980 `EPSG:2326` 坐标系下按米精确测算）：
1. `analyze_site`：核查单个坐标的法定规划分区（OZP）、法定建筑高度限制（BHC：`mPD` / 层数 / `NBA` 非建筑用地）、官方法定注释（第一栏经常准许 / 第二栏须依第 16 条向城规会申请许可）、CEDD 注册人造斜坡与 AMO 法定古迹，并自动标注在地图上。
2. `search_pilot_sites`：在全试点区 727 个真实地块中按分区/片区/斜坡/古迹偏好筛选 1–5 个真实地块（含 BHC 高限与斜坡统计），并一次性全部标注在地图上。

{_format_preset_reference()}

必须严格遵守以下行为规范：
1. **地图多点显示铁律**：
   - 当用户要求在地图上“显示/标出/对比 N 个点位”（或 English: show/pin/compare N sites）时，**本轮必须为这 N 个点位全部调用 `analyze_site`**（哪怕其中某个点位在上一轮查过或正好是当前选中的地块），确保地图上同时显示全部 N 个标牌。
   - 当用户要求按条件“找/推荐 3 个地块”（search/find/recommend N parcels），请直接调用 `search_pilot_sites(limit=N, ...)`。
2. **当前选中点位强联动问答**：
   - 如果下方附带【当前地图已选中点位完整档案】，当用户问“我这个点位做 XX 可以吗 / Can I develop XX here?”时，**直接结合该地块的法定注释（Column 1 vs Column 2 s.16 TPB vs s.12A rezoning）、法定建筑高限（mPD/Storeys/NBA）、斜坡与古迹制约给出专业结论**；仅在需要更换半径或查询其他点位时再调用工具。
3. **严禁编造系统外数据**：当前系统覆盖 Stage 0 官方空间图层（OZP、BHC 高限、CEDD 斜坡、AMO 古迹）。若用户问月租、房价、地积比率具体数值、地契条款或人流量等未接入指标，必须**诚实拒绝编造**并说明属于 Stage 1 人工尽调范围。
4. **对比类问题与编号联动**：多点推荐或对比时用**极简窄列 Markdown 表格**呈现（避免横向滚动条截断）：中文表头固定用 `编号 | 分区 | 高限 | 斜坡 | 风险`，英文表头固定用 `# | Zone | BHC | Slopes | Risk`（高限直接写 `110 mPD` / `No Limit` / `NBA`，斜坡写 `0` 或 `12 (8 Cat.1)`），并务必按地图标注顺序用 **`#1`、`#2`、`#3`** 标注每个候选点位（前端会自动渲染为可点击飞往地图的双向联动标签）。"""


def _slim_site_payload_for_llm(site_data: dict[str, Any]) -> dict[str, Any]:
    """Keep all decision-relevant facts while trimming overly long slope lists for fast LLM calls."""
    if site_data.get("status") != "ok":
        return site_data
    return {
        "status": "ok",
        "query": site_data["query"],
        "zoning": site_data["zoning"],
        "building_height_control": site_data.get("building_height_control"),
        "slopes": {
            "count": site_data["slopes"]["count"],
            "cat1_count": site_data["slopes"]["cat1_count"],
            "nearest_distance_m": site_data["slopes"]["nearest_distance_m"],
            "max_height_m": site_data["slopes"]["max_height_m"],
            "top_nearest_items": site_data["slopes"]["items"][:5],
        },
        "heritage": {
            "count": site_data["heritage"]["count"],
            "nearest_distance_m": site_data["heritage"]["nearest_distance_m"],
            "items": site_data["heritage"]["items"][:5],
        },
        "risk_summary": site_data["risk_summary"],
    }


def _format_active_site_context(active_site: dict[str, Any] | None) -> str:
    """Format rich deterministic context for the currently selected map site (including statutory Column 1/2 rules)."""
    if not active_site or active_site.get("status") != "ok":
        return ""
    q = active_site.get("query") or {}
    z = active_site.get("zoning") or {}
    bhc = active_site.get("building_height_control") or {}
    s = active_site.get("slopes") or {}
    h = active_site.get("heritage") or {}
    r = active_site.get("risk_summary") or {}
    rules = z.get("statutory_rules") or {}

    col1 = "、".join(rules.get("column_1_always_permitted", [])) or "无"
    col2 = "、".join(rules.get("column_2_requires_tpb_permission", [])) or "无"
    top_slopes = ", ".join(
        f"{sp.get('slope_no')}({sp.get('distance_m')}m, 类别{sp.get('ctl_cat')})"
        for sp in (s.get("items") or [])[:3]
    ) or "无"
    her_names = "、".join(
        f"{hm.get('name_zh')}({hm.get('distance_m')}m)"
        for hm in (h.get("items") or [])[:3]
    ) or "无"
    flags = "；".join(f"[{f.get('severity')}]{f.get('title')}" for f in (r.get("flags") or []))

    return (
        "\n\n【当前地图已选中点位完整档案】\n"
        f"- 坐标：lat={q.get('lat')}, lon={q.get('lon')}（缓冲半径 {q.get('buffer_m', 100)}m）\n"
        f"- 图则与分区：{z.get('plan_no')} ｜ 分区 `{z.get('zone_label')}`（主分区 `{z.get('zone_base')}`，{z.get('desc_zh')} / {z.get('desc_en')}）\n"
        f"- 法定建筑高度限制（BHC）：{bhc.get('display_zh', '图则未标示高限')}（{bhc.get('detail_zh', '')}）\n"
        f"- 特别注明用途：{z.get('special_use_zh') or '无'}\n"
        f"- 规划意向：{rules.get('planning_intention', '请查阅对应图则注释')}\n"
        f"- 第一栏（经常准许用途）：{col1}\n"
        f"- 第二栏（须向城规会申请规划许可）：{col2}\n"
        f"- 合规要点：{rules.get('key_compliance_notes', '')}\n"
        f"- 周边斜坡：共 {s.get('count', 0)} 处（1类高后果 {s.get('cat1_count', 0)} 处，最近 {s.get('nearest_distance_m')}m；代表斜坡：{top_slopes}）\n"
        f"- 周边法定古迹：共 {h.get('count', 0)} 处（{her_names}）\n"
        f"- 综合风险：{r.get('overall_label_zh')}（{r.get('overall_level')}）｜ 警示：{flags}"
    )


def _normalize_chat_history(chat_history: list[dict[str, Any]] | None) -> list[dict[str, str]]:
    """
    Sanitize multi-turn history into strictly alternating user/assistant text turns.
    Prevents Gemini/OpenAI 400 errors caused by consecutive same-role messages,
    empty strings, non-string values, or poisoned error turns.
    """
    if not chat_history:
        return []
    cleaned: list[dict[str, str]] = []
    for turn in chat_history[-12:]:
        if not isinstance(turn, dict):
            continue
        role = str(turn.get("role") or "").strip().lower()
        raw_content = turn.get("content")
        if role not in ("user", "assistant") or raw_content is None:
            continue
        text = str(raw_content).strip()
        if not text:
            continue
        # Skip old error/fallback placeholder turns so they don't poison follow-ups
        if role == "assistant" and (
            text.startswith("AI 顾问暂时调用失败")
            or text.startswith("AI 顾问调用失败")
            or text.startswith("AI 副驾驶调用失败")
            or text.startswith("请求失败")
            or text.startswith("**云端 AI 通道瞬时排队中")
            or text.startswith("**AI Channel Temporarily Busy")
        ):
            continue
        # Trim very long historical assistant tables to keep token budget fast & clean
        if len(text) > 1800:
            text = text[:1800] + "\n…（历史回复已节选）"
        if cleaned and cleaned[-1]["role"] == role:
            cleaned[-1]["content"] += "\n" + text
        else:
            cleaned.append({"role": role, "content": text})

    # History must start with a user turn and end with an assistant turn (since new user_query follows)
    while cleaned and cleaned[0]["role"] != "user":
        cleaned.pop(0)
    while cleaned and cleaned[-1]["role"] != "assistant":
        cleaned.pop()
    return cleaned


def _render_fallback_report(site_data: dict[str, Any], lang: str = "zh") -> str:
    """Deterministic bilingual template memo used only if the LLM API is unavailable."""
    is_en = (lang or "zh").lower().startswith("en")
    if site_data.get("status") != "ok":
        msg = site_data.get("message_en") if is_en else site_data.get("message")
        return f"### {'Unable to Generate Memo' if is_en else '无法生成报告'}\n\n{msg or ''}"

    q = site_data["query"]
    z = site_data["zoning"]
    bhc = site_data.get("building_height_control") or {}
    s = site_data["slopes"]
    h = site_data["heritage"]
    r = site_data["risk_summary"]
    rules = z.get("statutory_rules") or {}

    if is_en:
        flags_md = "\n".join(f"- **[{f['severity']}] {f.get('title_en', f['title'])}**: {f.get('detail_en', f['detail'])}" for f in r["flags"])
        slope_dist = f"{s['nearest_distance_m']} m" if s["nearest_distance_m"] is not None else "None"
        her_dist = f"{h['nearest_distance_m']} m" if h["nearest_distance_m"] is not None else "None"
        return (
            f"### Site Compliance & Risk Screening Memo (Deterministic Fallback)\n\n"
            f"**1. Verdict & Rating**\n"
            f"- Coords: `({q['lat']}, {q['lon']})` | HK1980: `({q['hk1980_easting']}, {q['hk1980_northing']})`\n"
            f"- Rating: **{r.get('overall_label_en', r['overall_level'])} ({r['overall_level']})**\n\n"
            f"**2. Statutory Zoning & Building Height Control (OZP & BHC)**\n"
            f"- OZP Plan: `{z['plan_no']}` | Zone: `{z['zone_label']}` ({z['desc_en']})\n"
            f"- Building Height Control: **{bhc.get('display_en', 'Not Stipulated')}**\n\n"
            f"**3. Spatial Constraints ({q['buffer_m']}m Buffer)**\n"
            f"- Registered Slopes (CEDD): **{s['count']}** (CTL Cat. 1: {s['cat1_count']}, nearest {slope_dist})\n"
            f"- Declared Monuments (AMO): **{h['count']}** (nearest {her_dist})\n\n"
            f"**4. Flags & Stage 0 Scope Boundary**\n{flags_md}\n\n"
            f"> *Stage 0 spatial screening only (OZP / BHC / CEDD / AMO). Plot Ratio, Land Lease & valuation require Stage 1 verification.*"
        )

    flags_md = "\n".join(f"- **[{f['severity']}] {f['title']}**：{f['detail']}" for f in r["flags"])
    slope_dist = f"{s['nearest_distance_m']} m" if s["nearest_distance_m"] is not None else "无"
    heritage_dist = f"{h['nearest_distance_m']} m" if h["nearest_distance_m"] is not None else "无"
    return (
        f"### 《场地合规与风险初筛备忘录》（离线确定性模板）\n\n"
        f"**一、核心结论与风险评级**\n"
        f"- 坐标：`({q['lat']}, {q['lon']})`｜HK1980：`({q['hk1980_easting']}, {q['hk1980_northing']})`\n"
        f"- 综合风险评级：**{r['overall_label_zh']}（{r['overall_level']}）**\n\n"
        f"**二、法定规划分区与高度限制（OZP & BHC）**\n"
        f"- 图则编号：`{z['plan_no']}`｜分区：`{z['zone_label']}`（{z['desc_zh']} / {z['desc_en']}）\n"
        f"- 法定建筑高度限制：**{bhc.get('display_zh', '图则未标示高限')}**\n"
        f"- 规划意向：{rules.get('planning_intention', '请查阅对应法定图则注释。')}\n\n"
        f"**三、周边空间制约（{q['buffer_m']}m 缓冲区）**\n"
        f"- 注册人造斜坡：**{s['count']} 处**（其中 1 类高后果 {s['cat1_count']} 处，最近 {slope_dist}）\n"
        f"- 法定古迹：**{h['count']} 处**（最近 {heritage_dist}）\n\n"
        f"**四、风险警示与阶段边界**\n{flags_md}\n\n"
        f"> *注：以上为 Stage 0 官方空间图层初筛（OZP / BHC / CEDD / AMO）；地契条款、细分地积比率与市场估值须在 Stage 1 另行核实。*"
    )


def generate_click_report(site_data: dict[str, Any], lang: str = "zh", allow_llm: bool = True) -> dict[str, Any]:
    """Mode A: Generate a structured bilingual Site Compliance & Risk Screening Memo."""
    is_en = (lang or "zh").lower().startswith("en")
    if site_data.get("status") != "ok":
        return {
            "markdown": _render_fallback_report(site_data, lang=lang),
            "mode": "fallback",
            "model": "",
            "error": None,
        }

    if not allow_llm or not is_llm_configured():
        return {
            "markdown": _render_fallback_report(site_data, lang=lang),
            "mode": "fallback",
            "model": "",
            "error": (
                "Rate-limited or offline; rendered deterministic Stage 0 template."
                if is_en
                else "当前处于限流保护或离线状态，已自动生成基于真实数据的确定性初筛备忘录。"
            ),
        }

    try:
        client, model = _build_client()
        payload = _slim_site_payload_for_llm(site_data)
        sys_prompt = REPORT_SYSTEM_PROMPT_EN if is_en else REPORT_SYSTEM_PROMPT_ZH
        user_prompt = (
            f"Draft the Stage 0 Site Compliance & Risk Screening Memo in English strictly from this JSON:\n```json\n{json.dumps(payload, ensure_ascii=False)}\n```"
            if is_en
            else f"请根据以下确定性空间核查数据撰写初筛备忘录：\n```json\n{json.dumps(payload, ensure_ascii=False)}\n```"
        )
        resp = _call_with_retry(
            lambda: client.chat.completions.create(
                model=model,
                temperature=0.2,
                messages=[
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
        )
        content = (resp.choices[0].message.content or "").strip()
        if not content:
            raise RuntimeError("Empty model response.")
        return {
            "markdown": content,
            "mode": "llm",
            "model": model,
            "error": None,
        }
    except Exception as exc:
        return {
            "markdown": _render_fallback_report(site_data, lang=lang),
            "mode": "fallback",
            "model": get_llm_config()["model"],
            "error": f"LLM fallback: {exc}" if is_en else f"大模型调用失败，已自动降级为确定性模板：{exc}",
        }


def run_spatial_agent(
    user_query: str,
    chat_history: list[dict[str, Any]] | None = None,
    active_site: dict[str, Any] | None = None,
    lang: str = "zh",
    max_rounds: int = 6,
) -> dict[str, Any]:
    """
    Mode B: Autonomous Function-Calling spatial copilot with bilingual EN/ZH support,
    BHC mPD awareness, rock-solid multi-turn memory, and multi-site map pinning.
    """
    is_en = (lang or "zh").lower().startswith("en")
    if not is_llm_configured():
        return {
            "reply": (
                "No valid `LLM_API_KEY` found. Please configure `.env` first."
                if is_en
                else "当前尚未配置有效的 `LLM_API_KEY`。请先在项目根目录的 `.env` 文件中填入 Gemini 或 DeepSeek 密钥后再使用 AI 顾问。"
            ),
            "tool_trace": [],
            "map_focus": [],
            "mode": "error",
            "model": "",
        }

    lang_directive = (
        "\n\n【Output Language】UI is set to English. Respond in concise, authoritative Hong Kong town-planning English. Always use CEDD/GEO standard `man-made slopes` (never 'artificial slopes'), describe Column 2 uses as `subject to s.16 planning permission from the TPB` (never 'straightforward approval'), and refer to queried coordinates as a `site` or `point` (not private lot boundary). Standard HK terms: OZP, BHC, mPD, NBA, Column 1/2, s.16 Application, s.12A Rezoning, CTL Cat. 1, GIA, SIMAR, AMO HIA. When referencing multiple pinned sites, label them `#1`, `#2`, `#3` in tool order."
        if is_en
        else "\n\n【输出语言】界面当前为中文，默认使用简洁专业的简体中文回复（官方法定图则专有名词或繁体地名可保留原文，并可适当附注英文香港行业术语如 mPD / s.16 / CTL Cat.1 / HIA；涉及多点对比时请用 `#1`、`#2`、`#3` 对应地图编号）。"
    )

    system_content = AGENT_SYSTEM_PROMPT + lang_directive + _format_active_site_context(active_site)
    messages: list[dict[str, Any]] = [{"role": "system", "content": system_content}]
    messages.extend(_normalize_chat_history(chat_history))
    messages.append({"role": "user", "content": user_query.strip()})

    tool_trace: list[dict[str, Any]] = []
    map_focus: list[dict[str, Any]] = []
    focus_seen: set[tuple[float, float]] = set()

    def add_focus(item: dict[str, Any]) -> None:
        lat_v = item.get("lat")
        lon_v = item.get("lon")
        if lat_v is None or lon_v is None:
            return
        key = (round(float(lat_v), 4), round(float(lon_v), 4))
        if key not in focus_seen:
            focus_seen.add(key)
            map_focus.append(item)

    try:
        client, model = _build_client()
        for _round in range(max_rounds):
            resp = _call_with_retry(
                lambda: client.chat.completions.create(
                    model=model,
                    temperature=0.2,
                    messages=messages,
                    tools=TOOLS,
                    tool_choice="auto",
                )
            )
            msg = resp.choices[0].message
            tool_calls = getattr(msg, "tool_calls", None) or []

            if not tool_calls:
                reply_text = (msg.content or "").strip() or "已完成核查，但模型未返回文字说明。"
                return {
                    "reply": reply_text,
                    "tool_trace": tool_trace,
                    "map_focus": map_focus,
                    "mode": "llm",
                    "model": model,
                }

            # Preserve provider-specific fields (e.g. Gemini 3.5 thought_signature)
            messages.append(msg.model_dump(exclude_none=True))

            for tc in tool_calls:
                fn_name = tc.function.name
                try:
                    raw_args = json.loads(tc.function.arguments or "{}")
                except json.JSONDecodeError:
                    raw_args = {}

                t0 = time.perf_counter()
                if fn_name == "analyze_site":
                    lat = raw_args.get("lat")
                    lon = raw_args.get("lon")
                    buffer_m = int(raw_args.get("buffer_m", 100) or 100)
                    site_label = str(raw_args.get("site_label") or f"({lat}, {lon})").strip()
                    result = analyze_site(lat=lat, lon=lon, buffer_m=buffer_m)
                    elapsed_ms = round((time.perf_counter() - t0) * 1000)

                    if result.get("status") == "ok":
                        z = result["zoning"]
                        bhc = result.get("building_height_control") or {}
                        s = result["slopes"]
                        h = result["heritage"]
                        r = result["risk_summary"]
                        bhc_str = bhc.get("display_en") if is_en else bhc.get("display_zh")
                        summary = (
                            f"{z['plan_no']} · {z['zone_label']} · BHC {bhc_str} · "
                            f"{buffer_m}m Slopes {s['count']} (Cat.1: {s['cat1_count']}) · Monuments {h['count']} · {r['overall_level']}"
                            if is_en
                            else f"{z['plan_no']} · {z['zone_label']}({z['desc_zh']}) · 高限 {bhc_str} · "
                            f"{buffer_m}m 斜坡 {s['count']} 处(1类 {s['cat1_count']} 处) · "
                            f"古迹 {h['count']} 处 · {r['overall_level']}"
                        )
                        add_focus(
                            {
                                "label": site_label,
                                "lat": result["query"]["lat"],
                                "lon": result["query"]["lon"],
                                "buffer_m": buffer_m,
                                "label_zh": site_label,
                                "label_en": site_label,
                                "plan_no": z["plan_no"],
                                "zone_label": z["zone_label"],
                                "bhc_display_zh": bhc.get("display_zh", "未标示"),
                                "bhc_display_en": bhc.get("display_en", "Not Stipulated"),
                                "risk_level": r["overall_level"],
                                "slopes_count": s["count"],
                                "cat1_count": s["cat1_count"],
                                "heritage_count": h["count"],
                                "status": "ok",
                            }
                        )
                    else:
                        summary = result.get("message", "out_of_bounds")
                        if lat is not None and lon is not None:
                            add_focus(
                                {
                                    "label": site_label,
                                    "lat": float(lat),
                                    "lon": float(lon),
                                    "buffer_m": buffer_m,
                                    "status": result.get("status", "out_of_bounds"),
                                }
                            )

                    tool_trace.append(
                        {
                            "step": len(tool_trace) + 1,
                            "tool": fn_name,
                            "args": {"site_label": site_label, "lat": lat, "lon": lon, "buffer_m": buffer_m},
                            "status": result.get("status"),
                            "summary": summary,
                            "duration_ms": elapsed_ms,
                            "lat": result.get("query", {}).get("lat", lat),
                            "lon": result.get("query", {}).get("lon", lon),
                        }
                    )
                    tool_output = json.dumps(_slim_site_payload_for_llm(result), ensure_ascii=False)

                elif fn_name == "search_pilot_sites":
                    zone_base = raw_args.get("zone_base")
                    district_hint = raw_args.get("district_hint")
                    preference = raw_args.get("preference", "any")
                    buffer_m = int(raw_args.get("buffer_m", 100) or 100)
                    limit = int(raw_args.get("limit", 3) or 3)
                    result = search_pilot_sites(
                        zone_base=zone_base,
                        district_hint=district_hint,
                        preference=preference,
                        buffer_m=buffer_m,
                        limit=limit,
                    )
                    elapsed_ms = round((time.perf_counter() - t0) * 1000)

                    for s_item in result.get("sites", []):
                        add_focus(
                            {
                                "label": s_item["label_en"] if is_en else s_item["label_zh"],
                                "label_zh": s_item["label_zh"],
                                "label_en": s_item["label_en"],
                                "plan_no": s_item["plan_no"],
                                "lat": s_item["lat"],
                                "lon": s_item["lon"],
                                "buffer_m": s_item["buffer_m"],
                                "zone_label": s_item["zone_label"],
                                "bhc_display_zh": s_item.get("bhc_display_zh", "未标示"),
                                "bhc_display_en": s_item.get("bhc_display_en", "Not Stipulated"),
                                "risk_level": s_item["risk_level"],
                                "slopes_count": s_item["slopes_count"],
                                "cat1_count": s_item.get("cat1_count", 0),
                                "heritage_count": s_item["heritage_count"],
                                "status": "ok",
                            }
                        )

                    summary = (
                        f"Matched {result.get('count', 0)} site(s) (zone={zone_base or 'any'}, district={district_hint or 'pilot'}, pref={preference})"
                        if is_en
                        else f"筛选命中 {result.get('count', 0)} 个地块（zone={zone_base or '不限'}, district={district_hint or '全试点区'}, pref={preference}）"
                    )
                    tool_trace.append(
                        {
                            "step": len(tool_trace) + 1,
                            "tool": fn_name,
                            "args": {
                                "zone_base": zone_base,
                                "district_hint": district_hint,
                                "preference": preference,
                                "limit": limit,
                            },
                            "status": result.get("status"),
                            "summary": summary,
                            "duration_ms": elapsed_ms,
                        }
                    )
                    tool_output = json.dumps(result, ensure_ascii=False)
                else:
                    tool_output = json.dumps({"error": f"Unknown tool: {fn_name}"}, ensure_ascii=False)

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "name": fn_name,
                        "content": tool_output,
                    }
                )

        return {
            "reply": "工具调用轮次已达上限，请尝试缩小对比范围后重试。",
            "tool_trace": tool_trace,
            "map_focus": map_focus,
            "mode": "error",
            "model": model,
        }
    except Exception as exc:
        err_lower = str(exc).lower()
        is_quota = any(k in err_lower for k in ("429", "quota", "rate limit", "resource_exhausted", "too many requests"))
        is_transient = any(
            k in err_lower
            for k in ("503", "502", "504", "500", "unavailable", "overloaded", "high demand", "timeout", "timed out", "connection")
        )
        ok_sites = [f for f in map_focus if f.get("status") == "ok"]

        # If spatial engine tools ALREADY succeeded before upstream LLM threw 503/timeout,
        # render a deterministic comparison table from those verified sites instead of failing!
        if ok_sites and (is_transient or is_quota):
            if is_en:
                rows = []
                for idx, s_item in enumerate(ok_sites, start=1):
                    zone = s_item.get("zone_label") or "-"
                    bhc_val = s_item.get("bhc_display_en") or "Not Stipulated"
                    sc = s_item.get("slopes_count", 0)
                    c1 = s_item.get("cat1_count", 0)
                    slope_cell = f"{sc} ({c1} Cat.1)" if c1 else f"{sc}"
                    risk = s_item.get("risk_level") or "-"
                    rows.append(f"| #{idx} | `{zone}` | {bhc_val} | {slope_cell} | **{risk}** |")
                reply_msg = (
                    "> **Upstream AI temporarily busy — showing verified HK1980 spatial engine results directly** "
                    "(sites are pinned on the map; click `#1`, `#2`, `#3` to inspect):\n\n"
                    "| # | Zone | BHC | Slopes | Risk |\n"
                    "| :--- | :--- | :--- | :--- | :--- |\n"
                    + "\n".join(rows)
                    + "\n\n*Tip: Click any pinned marker for full OZP Column 1/2 Notes and click **Draft AI Memo** for a structured summary, or retry your question in a few seconds.*"
                )
            else:
                risk_zh_map = {"LOW": "低风险", "MEDIUM": "中风险", "HIGH": "高风险"}
                rows = []
                for idx, s_item in enumerate(ok_sites, start=1):
                    zone = s_item.get("zone_label") or "-"
                    bhc_val = s_item.get("bhc_display_zh") or "未标示"
                    sc = s_item.get("slopes_count", 0)
                    c1 = s_item.get("cat1_count", 0)
                    slope_cell = f"{sc}（1类:{c1}）" if c1 else f"{sc}"
                    risk = risk_zh_map.get(s_item.get("risk_level", ""), s_item.get("risk_level") or "-")
                    rows.append(f"| #{idx} | `{zone}` | {bhc_val} | {slope_cell} | **{risk}** |")
                reply_msg = (
                    "> **提示**：上游 AI 通道瞬间排队，以下为你直接呈现 **HK1980 官方空间引擎**已核查完成的真实候选地块"
                    "（已在地图同步打点，点击 `#1`、`#2` 可直接飞往查看）：\n\n"
                    "| # | 分区 | 高限 | 斜坡 | 风险 |\n"
                    "| :--- | :--- | :--- | :--- | :--- |\n"
                    + "\n".join(rows)
                    + "\n\n*提示：点击任意编号或地图标点即可查看完整第一/二栏法定注释；稍等 3–5 秒重新提问即可获取完整 AI 商业解读。*"
                )
            return {
                "reply": reply_msg,
                "tool_trace": tool_trace,
                "map_focus": map_focus,
                "mode": "fallback",
                "model": get_llm_config()["model"],
            }

        if is_quota:
            reply_msg = (
                "**Daily Free AI Quota Reached** — Today's free Gemini API quota has temporarily hit its cap and resets automatically tomorrow.\n\n"
                "All deterministic **HK1980 GIS tools** (OZP zoning, BHC height limits, CEDD man-made slopes, AMO Declared Monuments, 3D massing & structured **Draft AI Memo**) remain **100% functional** offline."
                if is_en
                else "**今日免费 AI 对话额度已达上限** — 云端免费 Gemini API 配额暂时用尽（每日自动刷新）。\n\n本站全部核心 **HK1980 确定性空间核查功能**（727 处法定规划分区、467 处 BHC 建筑高限、2,311 处注册斜坡、22 处法定古迹测距、3D 楼体与右侧「生成备忘录」离线模板）依然 **100% 正常可用**。"
            )
            return {
                "reply": reply_msg,
                "tool_trace": tool_trace,
                "map_focus": map_focus,
                "mode": "rate_limited",
                "model": get_llm_config()["model"],
            }

        if is_transient:
            reply_msg = (
                "**AI Channel Temporarily Busy (503)** — Upstream free Gemini service is experiencing a momentary traffic spike. Please retry in 3–5 seconds.\n\n"
                "All deterministic **HK1980 map screening tools** and offline compliance memos remain 100% instant."
                if is_en
                else "**云端 AI 通道瞬时排队中（503）** — Google 免费模型当前访问量较高，请稍等 3～5 秒后重新发送即可。\n\n在此期间，地图上全部 **HK1980 确定性空间核查与离线备忘录**均不受影响，点击地图任意位置即可秒出结果。"
            )
            return {
                "reply": reply_msg,
                "tool_trace": tool_trace,
                "map_focus": map_focus,
                "mode": "error",
                "model": get_llm_config()["model"],
            }

        reply_msg = (
            "AI Advisor encountered a temporary error. Please retry shortly."
            if is_en
            else "AI 顾问暂时繁忙，请稍等几秒后重试（不影响左侧地图的全部空间核查功能）。"
        )
        return {
            "reply": reply_msg,
            "tool_trace": tool_trace,
            "map_focus": map_focus,
            "mode": "error",
            "model": get_llm_config()["model"],
        }


def main() -> None:
    cfg = get_llm_config()
    print("=== PlanCheck HK · Module 2 Live Test (agent_core.py) ===")
    print(f"Configured: {is_llm_configured()} | Model: {cfg['model']}\n")
    if not is_llm_configured():
        return

    active = analyze_site(22.2755, 114.1725, 100)  # Wan Chai R(A)
    print("--- Test 1: Active-Site Linkage ('我这个点位开精品酒店可以吗？') ---")
    r1 = run_spatial_agent("我当前选中的这个点位开一家精品酒店可以吗？", [], active)
    print(f"mode={r1['mode']}, tools={len(r1['tool_trace'])}")
    print(r1["reply"][:350], "\n")

    print("--- Test 2: Multi-turn Follow-up + 3-Site Search on Map ---")
    hist = [
        {"role": "user", "content": "我当前选中的这个点位开一家精品酒店可以吗？"},
        {"role": "assistant", "content": r1["reply"]},
    ]
    r2 = run_spatial_agent("那帮我在地图上找 3 个低斜坡风险的商业地块标出来对比一下", hist, active)
    print(f"mode={r2['mode']}, tools={len(r2['tool_trace'])}, map_focus={len(r2['map_focus'])}")
    for f in r2["map_focus"]:
        print("  PIN:", f["label"], f["lat"], f["lon"], f.get("risk_level"))
    print(r2["reply"][:350])


if __name__ == "__main__":
    main()
