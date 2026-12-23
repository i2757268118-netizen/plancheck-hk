# PlanCheck HK

**Hong Kong Stage 0 Spatial Compliance Pre-Screening & AI Planning Advisor**
**香港法定空间合规初筛与 AI 规划顾问平台（港岛核心试点区：上环 — 湾仔）**

[English](#english) · [简体中文](#简体中文) · [AI Eval Report](docs/EVAL_REPORT.md)

[![Live Demo](https://img.shields.io/badge/Live_Demo-plancheck--hk.onrender.com-C5397F?style=flat-square)](https://plancheck-hk.onrender.com)
[![AI Eval](https://img.shields.io/badge/AI_Eval-22%2F24_(100%25_Tool_%26_Guardrail)-215046?style=flat-square)](docs/EVAL_REPORT.md)
![Python](https://img.shields.io/badge/Python-3.11%2B-215046?style=flat-square)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-215046?style=flat-square)
![MapLibre GL](https://img.shields.io/badge/MapLibre_GL-WebGL_4.7-C5397F?style=flat-square)
![CRS](https://img.shields.io/badge/CRS-EPSG%3A2326_(HK1980)-215046?style=flat-square)
![Bilingual](https://img.shields.io/badge/UI_%26_AI-EN_%2F_%E4%B8%AD-C5397F?style=flat-square)

---

<a id="english"></a>

## English

### Overview

**PlanCheck HK** is a full-stack spatial pre-feasibility & compliance screening tool built for the **Hong Kong Island Core pilot corridor (Sheung Wan – Central – Admiralty – Wan Chai)**. It combines a **deterministic HK1980 (`EPSG:2326`) GIS spatial engine** with a **Function-Calling AI Advisor**, allowing planners, architects, developers, and analysts to click any site—or query in natural language—to verify statutory zoning, building height limits, geotechnical slope hazards, and declared heritage constraints in seconds.

> **Live Demo**: [https://plancheck-hk.onrender.com](https://plancheck-hk.onrender.com) *(Render free tier wakes in ~30s on cold start — watch the 12s animated preview below immediately)*

### 30-Second Interactive Demo

[![PlanCheck HK Animated Walkthrough](docs/demo-preview.gif)](https://github.com/user-attachments/assets/20d96b11-b1b0-429f-8cb2-99fed00d1fe9)

| Architectural Drafting Mode (Light · 200m Radar Ring & BHC `110 mPD`) | Dark HUD Mode + Multi-Site AI Advisor (`#1 #2 #3` Linked Table) |
| :---: | :---: |
| ![PlanCheck HK Drafting Mode](docs/preview-drafting.png) | ![PlanCheck HK Dark HUD & AI Advisor](docs/preview-hud-ai.png) |

---

### AI Agent Evaluation & Engineering Rigor

Instead of stopping at a working UI prototype, PlanCheck HK includes a reproducible **24-case bilingual evaluation harness** ([`evals/test_cases.json`](evals/test_cases.json) · [`evals/run_eval.py`](evals/run_eval.py)) testing single-site statutory/BHC/NBA feasibility, multi-site pinning, water/out-of-bounds guardrails, Stage 1 hallucination traps, and multi-turn memory.

| Benchmark Dimension | Live Result (`gemini-3.5-flash-lite`) | Details |
| :--- | :---: | :--- |
| **Overall Pass Rate** | **22 / 24 (91.7%)** | Only 2 non-passes were transient upstream Gemini `503` spikes (`100%` logic accuracy excl. 503) |
| **Tool Call Accuracy** | **11 / 11 (100.0%)** | Exact routing between `analyze_site` and `search_pilot_sites` |
| **Multi-Site Map Pinning** | **7 / 7 (100.0%)** | Reliable simultaneous `2–3` site pinning with `#1 #2 #3` linked badges |
| **Hallucination & Stage 1 Refusal** | **5 / 5 (100.0%)** | Zero fabricated rent, Land Lease terms, Plot Ratio/GFA, or footfall figures |
| **Latency (GIS Engine / Full Agent)** | **28.6 ms / 5.98 s (P50)** | Cached `pyproj` + R-tree `sindex` + `GZipMiddleware` (-75%) + 0ms optimistic frontend rendering |

👉 Read the full benchmark breakdown & Before/After iteration retrospective in **[`docs/EVAL_REPORT.md`](docs/EVAL_REPORT.md)**.

---

### Key Capabilities

- **Deterministic HK1980 (`EPSG:2326`) Spatial Engine**: Exact metric point-in-polygon lookup and dynamic multi-radius buffer analysis (`50m / 100m / 150m / 200m / 300m`) across four official Hong Kong CSDI spatial datasets.
- **Statutory Building Height Control (BHC)**: Surfaces statutory height ceilings (`mPD`, `Storeys`) and automatically flags **`Non-Building Area (NBA)`** red-line constraints.
- **Dual-Mode Anti-Hallucination AI Advisor**:
  - **Mode A — Structured Screening Memo**: Generates downloadable Stage 0 compliance memos grounded 100% in deterministic JSON facts, with automatic offline template fallback if API quota is unavailable.
  - **Mode B — Autonomous Spatial Agent**: Uses Function Calling (`analyze_site`, `search_pilot_sites`) to answer site-specific use-feasibility questions (Column 1 vs. Column 2 `s.16` TPB permission vs. `s.12A` rezoning), pin multiple candidate sites simultaneously, expose collapsible **Tool Trace** steps, and link inline `#1` / `#2` / `#3` citations directly to map pins.
- **Bespoke Architectural Cartography (0ms Theme Switching)**:
  - **Drafting (Light)**: Custom architectural hatch textures rendered on Retina 2× Canvas, layered rose-pink road hierarchy, and crisp Swiss typography (`Inter` + `Noto Sans SC` + `IBM Plex Mono`).
  - **HUD (Dark)**: High-contrast monochrome slate with sculptural height-graded 3D building massing and reserved magenta alerts.
  - **Satellite**: Esri World Imagery overlaid with statutory boundaries.
- **Full `EN / 中` Bilingual Experience & Dockable AI Workspace**: One-click language switching across UI, map tooltips, memos, and AI replies; floating draggable liquid-glass AI orb that expands into a resizable window or docks flush into the right workbench.

---

### Official Data Sources (HK CSDI)

| Spatial Layer | Official Source | Cleaned Pilot Scope | Key Attributes |
| --- | --- | --- | --- |
| **Statutory Zoning (OZP)** | Planning Department (CSDI) | `727` polygons (15 base zones) | `PLAN_NO`, `ZONE_LABEL`, `ZONE_BASE`, Statutory Notes (Col. 1 / Col. 2) |
| **Building Height Control (BHC)** | Planning Department (CSDI) | `467` polygons (`317` mPD · `140` Storeys · `10` NBA) | `BHC_TYPE`, `BHC_VALUE`, `NBA` red-line flag |
| **Registered Man-Made Slopes** | GEO / CEDD (CSDI) | `2,311` features | `SLOPE_NO`, `CTL_CAT` (Consequence-to-Life Cat. 1), `OVERALL_HT`, `MAINT_PART` |
| **Declared Monuments** | Antiquities and Monuments Office (CSDI) | `22` monument boundaries | `NAME`, `NAME_TC`, `DEC_YEAR`, official AMO archive link |

---

### Due-Diligence Scope Boundary (Stage 0 vs. Stage 1)

| Stage | Covered by PlanCheck HK? | Scope & Verification Source |
| --- | :---: | --- |
| **Stage 0 — Spatial Pre-Screening** | **Yes** | Official CSDI spatial layers: OZP Zoning & Statutory Notes, BHC (`mPD` / Storeys / `NBA`), CEDD registered man-made slopes (`CTL Cat. 1`), AMO Declared Monuments. |
| **Stage 1 — Legal & Commercial DD** | **Out of Scope (Flagged)** | Private Land Lease conditions, exact Plot Ratio / GFA concessions, land premium / valuation, market rent, and formal GIA / SIMAR / HIA consultancy submissions (require DLO / Land Registry & licensed professionals). |

---

### System Architecture & Data Flow

![PlanCheck HK System Architecture and Data Flow](docs/architecture.svg)

---

### Quick Start (Local)

```bash
# 1. Clone repository
git clone https://github.com/i2757268118-netizen/plancheck-hk.git
cd plancheck-hk

# 2. Create virtual environment & install dependencies
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
# source venv/bin/activate
pip install -r requirements.txt

# 3. Configure environment variables
cp .env.example .env
# Edit .env and set your LLM_API_KEY (Google AI Studio Gemini or DeepSeek)

# 4. Launch server
uvicorn server:app --host localhost --port 8000 --reload
```

Open `http://localhost:8000/` in your browser.

---

### One-Click Cloud Deployment (Render / Docker)

- **Render (Recommended, Free Tier)**:
  1. Push this repository to GitHub (ensure `.env` is never committed — already protected by `.gitignore`).
  2. In [Render](https://render.com/), click **New → Blueprint** (reads `render.yaml` automatically, pre-configured with Singapore region & `/health` check) or **New → Web Service**.
  3. Paste your `LLM_API_KEY` into the Render **Environment Variables** dashboard and deploy.
  4. Built-in per-IP rate limiting (`AI_RATE_LIMIT_PER_HOUR=40`) and automatic `429` offline fallback protect your free API quota on the public web.
- **Docker**:
  ```bash
  docker build -t plancheck-hk .
  docker run -p 8000:8000 --env-file .env plancheck-hk
  ```

---

<a id="简体中文"></a>

## 简体中文

### 项目简介

> **在线体验（Live Demo）**：[https://plancheck-hk.onrender.com](https://plancheck-hk.onrender.com) *（Render 免费版若休眠首次唤醒约需 30 秒，唤醒后秒开）*

**PlanCheck HK** 是一款面向 **香港港岛核心区（上环 — 中环 — 金钟 — 湾仔）** 的 **Stage 0 空间合规初筛与 AI 规划顾问系统**。项目将 **HK1980（`EPSG:2326`）确定性空间计算引擎** 与 **Function-Calling 智能体** 深度结合，支持点击地图任意点位或直接自然语言提问，在秒级完成法定规划分区（OZP）、法定建筑高限（BHC）、注册人造斜坡（CEDD）及法定古迹（AMO）四维合规核查。

### 核心亮点

1. **HK1980 米制精准空间引擎**：全部缓冲区分析（`50m / 100m / 150m / 200m / 300m`）与点面相交均在 `EPSG:2326` 平面坐标系下按米精确测算，彻底避免经纬度球面误差。
2. **四维香港官方 CSDI 图层融合**：整合 727 个法定规划分区、467 处法定建筑高限（`mPD` 主水平基准高度 / 层数 / `NBA` 非建筑用地红线预警）、2,311 处土力工程处注册人造斜坡（识别生命后果第 1 类 `CTL Cat. 1`）及 22 处法定古迹边界。
3. **防幻觉双模式 AI 顾问**：
   - **一键初筛备忘录**：严格基于确定性空间 JSON 撰写结构化尽调备忘录，支持 Markdown 导出，并在无网络/额度受限时自动降级为确定性模板。
   - **自主空间智能体**：通过 `analyze_site` 与 `search_pilot_sites` 工具实现当前点位强联动问答（第一栏经常准许 / 第二栏第 16 条城规会申请 / 第 12A 条改划）、多点条件选址打点、外显可折叠**核查轨迹（Tool Trace）**，以及聊天正文 **`#1` `#2` `#3` 胶囊与地图标牌双向点击联动**。
4. **建筑作品集级制图与交互设计**：
   - 支持 **浅色图纸（Drafting） / 深色 HUD / 卫星** 零延迟瞬切，Retina 2× Canvas 建筑制图纹理（Hatch）、高度渐变 3D 建筑体块与动态双波雷达核查环；
   - 支持 **`EN / 中` 全链路双语切换**，以及**液态玻璃悬浮球 ↔ 停靠右侧栏**自由切换与窗口自由缩放。
5. **严谨的 Stage 0 / Stage 1 尽调边界与公网防护**：明确区隔前期空间初筛与地契/细分地积比率/地价估值等 Stage 1 人工尽调工作；内置 GZip 75% 压缩、按 IP 限流与 429 额度触顶友好降级。
6. **可复现的 24 题 AI 评测体系与迭代复盘**（详见 [`docs/EVAL_REPORT.md`](docs/EVAL_REPORT.md)）：实跑 24 条中英双语用例，工具调用准确率 **100%（11/11）**、多点打点率 **100%（7/7）**、幻觉拦截率 **100%（5/5）**、后端空间查询 **28.6 ms**，并记录了多轮记忆修复、防卡死超时与用户调研需求裁剪的完整迭代过程。

### 项目结构

```text
plancheck-hk/
├── server.py            # FastAPI 后端服务、静态资源托管、GZip 压缩、/health 检查与 IP 限流
├── spatial_engine.py    # EPSG:2326 确定性空间核查引擎与试点区多点检索引擎（~28.6 ms）
├── agent_core.py        # 双语防幻觉 AI 顾问（备忘录生成 + Function-Calling 智能体）
├── evals/               # 24 题自动化 AI 评测集（test_cases.json / run_eval.py / eval_results.json）
├── docs/                # 系统架构图（architecture.svg）、评测复盘报告（EVAL_REPORT.md）与无水印演示动图/截图
├── data/                # 清洗裁剪后的港岛核心试点区 GeoJSON 与法定注释库（约 2.55 MB）
├── web/                 # MapLibre GL JS 4.7 全屏 WebGL 前端（index.html / styles.css / app.js）
├── scripts/             # 原始 CSDI 数据清洗裁剪脚本（prepare_data.py）
├── Dockerfile           # 通用生产容器镜像（支持 Render / Hugging Face Spaces / 本地 Docker）
├── render.yaml          # Render Blueprint 一键免费部署配置（新加坡节点）
├── requirements.txt     # 精简生产依赖
└── .env.example         # 环境变量配置示例（切勿提交 .env）
```

---

> **Disclaimer / 免责声明**: This project is an independent Stage 0 spatial pre-screening prototype built with publicly available Hong Kong CSDI open data for research and portfolio demonstration purposes. It does not constitute formal town planning, legal, geotechnical, or land valuation advice.
