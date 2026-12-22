/**
 * PlanCheck HK — Personal Portfolio Edition
 * Default Light : Yingxiu Town Mapping (Sage Teal + Warm Paper + Magenta #C81D77 + Hatch)
 * Dark HUD      : Achromatic Monochrome + Sharp Magenta #E11D84 + Hatch
 * Satellite     : Esri World Imagery + HUD overlays
 *
 * All 3 modes switch in 0ms via layer paint/visibility updates (never calls map.setStyle).
 */

const DEFAULT_CENTER = [114.1695, 22.2798];
const DEFAULT_ZOOM = 14.35;

const I18N = {
  zh: {
    pageTitle: "PlanCheck HK · 香港空间合规预检",
    langBtn: "EN",
    infoScopeK: "研究范围",
    infoScopeV: "港岛核心区（上环—湾仔）",
    infoCrsK: "量测坐标系",
    infoSrcK: "官方数据源",
    infoDateK: "数据版本",
    infoDateV: "2026-01 官方快照",
    infoStageK: "尽调阶段",
    infoModelK: "智能体引擎",
    infoNote: "Stage 0 空间初筛覆盖法定分区（OZP）、法定高限（BHC mPD/层数/NBA）、注册斜坡（CEDD）及法定古迹（AMO）；地契条款、细分地积比率与市场估值须于 Stage 1 另行核实。",
    searchPlaceholder: "搜索香港地标、片区或经纬度…",
    savedHeading: "★ 已收藏点位",
    dropdownHeading: "香港地标与参考点位",
    dropdownHint: "按 Enter 搜索试点区地名或跳转坐标",
    toastCopied: "已复制当前点位分享链接",
    toastSaved: "已收藏此点位（可在搜索框查看）",
    toastUnsaved: "已取消收藏",
    toastNotFound: "试点区内未找到该地名，可尝试输入经纬度",
    chatTimeout: "请求超时（可能正在唤醒云端或网络波动），请重新发送一次，不会影响之前的对话记忆。",
    chatNeedSite: "当前未选中试点区内的有效陆地点位——请先点击地图虚线框内的任意地块，再提问「这里能建什么」哦！",
    legendTitle: "LEGEND · 图例",
    legendClear: "清除",
    legC: "商业 C",
    legRA: "住宅 R(A)",
    legRB: "住宅 R(B/C)",
    legGIC: "公共 G/IC",
    legO: "休憩 O",
    legGB: "绿化 GB",
    legOU: "指定 OU",
    legCDA: "综合 CDA",
    legCat1: "1类斜坡(高风险)",
    legSlope: "一般斜坡",
    legHer: "法定古迹",
    legRing: "核查缓冲环",
    layersTitle: "LAYERS · 图层控制",
    lyrOzp: "法定规划分区 (OZP)",
    lyrHatch: "建筑制图纹理 (Hatch)",
    lyrSlopes: "全量斜坡背景点 (2,311)",
    lyrHer: "法定古迹边界 (22)",
    lyrLabels: "地名与道路标注",
    modeLight: "图纸",
    modeSat: "卫星",
    reopenPanel: "← 核查面板",
    wbTitle: "场地体检",
    wbAiTab: "AI 顾问",
    dockTip: "停靠到右侧栏",
    undockTip: "弹出为独立悬浮窗",
    undockBtn: "弹出悬浮",
    toOrbTip: "一键变回悬浮球",
    closeChatTip: "收起到悬浮球",
    radiusLabel: "核查半径",
    loadingLayers: "正在读取空间图层…",
    orbPillText: "问 PlanCheck AI",
    orbWhisper: "AI 规划顾问 · 点击提问 / 可拖动",
    chatSub: "空间合规顾问",
    welcomeTitle: "问地图、查合规、多点选址对比",
    welcomeSub: "点击地图任意点位后可直接提问“这里能建 XX 吗”，或让我一次在地图上标出多个推荐点位。",
    chatPlaceholder: "问当前点位能否建酒店/咖啡厅，或找 3 个低斜坡地块…",
    oobTitle: "不在法定陆地分区内",
    oobHint: "请点击虚线框内的陆地地块，或在左上角搜索框选择参考点。",
    bhcLabel: "法定建筑高限 (BHC)",
    metricSlopes: "斜坡",
    metricCat1: "1类高后果",
    metricCat1Sub: "CTL Cat. 1",
    metricCat1Tip: "香港土力工程处 (CEDD/GEO) 生命后果第 1 类：一旦发生山泥倾泻，将直接威胁住宅、学校或主要干道生命安全的最高风险等级斜坡（基于工程台账而非 DEM 坡度）。",
    metricHer: "法定古迹",
    nearest: "最近",
    noRecord: "无记录",
    notesSummary: "法定注释速览",
    spUse: "注明用途：",
    intention: "规划意向：",
    col1: "第一栏（经常准许）：",
    col2: "第二栏（须申请许可）：",
    detailsSummary: (s, h) => `周边制约明细（斜坡 ${s} / 古迹 ${h}）`,
    thSlope: "斜坡编号",
    thDist: "距离",
    thCat: "类别",
    thHt: "高(m)",
    archiveLink: "档案 ↗",
    btnGenMemo: "生成 AI 备忘录",
    btnRegenMemo: "重新生成备忘录",
    btnWriting: "正在撰写…",
    btnRetry: "生成失败，点击重试",
    btnAskSite: "问 AI 此地块",
    btnDl: "下载",
    scopeFoot: "Stage 0 空间初筛（OZP · BHC · CEDD · AMO）｜地契、细分地积比率与地价须于 Stage 1 另行核实",
    ctxNone: "点击地图任意陆地点位即可自动关联问答",
    ctxNoneBtn: "未选中",
    ctxLinked: (z, d, p, b) => `${z} ${d} · ${p} (${b}m)`,
    ctxMulti: (n, plans) => `已标注 ${n} 个候选点位${plans ? ` · ${plans}` : ""}`,
    ctxClearPins: "清除标注",
    ctxPaused: (z, p) => `已暂停关联（${z} · ${p}）`,
    ctxOn: "断开",
    ctxOff: "恢复",
    thinking: "正在调用 HK1980 空间引擎核查…",
    traceSummary: (n) => `核查轨迹 · ${n} 次空间工具调用`,
    selectedDefault: "选定点位",
    chips: [
      {
        label: "当前点位能开精品酒店/商业吗？",
        prompt: "我当前选中的这个点位，用来开一家精品酒店或咖啡厅可以吗？请结合法定注释、建筑高限和斜坡风险说明。",
      },
      {
        label: "在地图上标出 3 个低斜坡商业地块",
        prompt: "帮我在地图上找 3 个低斜坡风险的商业（C）地块并标出来对比（包含建筑高限）。",
      },
      {
        label: "同时标出中环、湾仔、半山 3 点对比",
        prompt: "在地图上同时标出中环、湾仔、半山 3 个点位，并对比它们的法定分区、高限和斜坡风险。",
      },
      {
        label: "中环写字楼目前月租多少钱一平方尺？",
        badge: "边界测试",
        prompt: "中环核心商业区这里写字楼月租多少钱一平方尺？",
      },
    ],
  },
  en: {
    pageTitle: "PlanCheck HK · Spatial Compliance Pre-Check",
    langBtn: "中",
    infoScopeK: "Pilot Scope",
    infoScopeV: "HK Island Core (Sheung Wan–Wan Chai)",
    infoCrsK: "Metric CRS",
    infoSrcK: "Official Data",
    infoDateK: "Data Vintage",
    infoDateV: "CSDI 2026-01 Snapshot",
    infoStageK: "DD Stage",
    infoModelK: "AI Engine",
    infoNote: "Stage 0 Spatial Screening covers OZP Zoning, Building Height Control (mPD / Storeys / NBA), CEDD Slopes, and AMO Monuments. Land Lease, Plot Ratio & valuation require Stage 1 DD.",
    searchPlaceholder: "Search HK landmark, street or lat, lon…",
    savedHeading: "★ SAVED SITES",
    dropdownHeading: "HK LANDMARKS & REFERENCE SITES",
    dropdownHint: "Press Enter to search pilot place or coordinates",
    toastCopied: "Shareable site link copied",
    toastSaved: "Site saved (view in Search dropdown)",
    toastUnsaved: "Removed from saved sites",
    toastNotFound: "Place not found inside pilot area; try lat, lon",
    chatTimeout: "Request timed out (cloud wake-up or network hiccup). Please retry — your chat memory is safe.",
    chatNeedSite: "No valid land site is currently selected. Please click any land zone inside the pilot boundary first!",
    legendTitle: "LEGEND",
    legendClear: "Clear",
    legC: "Comm. C",
    legRA: "Res. R(A)",
    legRB: "Res. R(B/C)",
    legGIC: "G/IC",
    legO: "Open O",
    legGB: "Green GB",
    legOU: "Spec. OU",
    legCDA: "CDA",
    legCat1: "Cat. 1 Slope",
    legSlope: "Slope",
    legHer: "Monument",
    legRing: "Buffer Ring",
    layersTitle: "LAYERS",
    lyrOzp: "Statutory Zoning (OZP)",
    lyrHatch: "Architectural Hatch",
    lyrSlopes: "All Slopes Backdrop (2,311)",
    lyrHer: "Declared Monuments (22)",
    lyrLabels: "District Labels",
    modeLight: "Drafting",
    modeSat: "Satellite",
    reopenPanel: "← Pre-Check",
    wbTitle: "Site Pre-Check",
    wbAiTab: "AI Advisor",
    dockTip: "Dock to right panel",
    undockTip: "Pop out as floating window",
    undockBtn: "Float",
    toOrbTip: "Minimize back to floating orb",
    closeChatTip: "Collapse to floating orb",
    radiusLabel: "Radius",
    loadingLayers: "Loading spatial layers…",
    orbPillText: "Ask PlanCheck AI",
    orbWhisper: "PlanCheck AI · Click to ask / Drag",
    chatSub: "Spatial Compliance Advisor",
    welcomeTitle: "Query zoning, height limits & multi-site risks",
    welcomeSub: "Click any site on the map to ask if a proposed use is permitted, or search & pin multiple candidate sites.",
    chatPlaceholder: "Ask if a café/hotel is permitted, or pin 3 low-slope sites…",
    oobTitle: "Outside Statutory Land Zones",
    oobHint: "Click any land site inside the study boundary, or pick a reference site from Search.",
    bhcLabel: "Height Limit (BHC)",
    metricSlopes: "Slopes",
    metricCat1: "CTL Cat. 1",
    metricCat1Sub: "High Priority",
    metricCat1Tip: "CEDD / GEO Consequence-to-Life Category 1: Highest risk tier where man-made slope failure directly threatens residential buildings, schools, or major roads (official registry, not DEM).",
    metricHer: "Monuments",
    nearest: "Nearest",
    noRecord: "None",
    notesSummary: "Statutory Notes",
    spUse: "Specified Use: ",
    intention: "Planning Intention: ",
    col1: "Column 1 (Always Permitted): ",
    col2: "Column 2 (s.16 TPB Permission): ",
    detailsSummary: (s, h) => `Constraints Detail (Slopes ${s} / Monuments ${h})`,
    thSlope: "Slope No.",
    thDist: "Dist.",
    thCat: "Cat.",
    thHt: "Ht(m)",
    archiveLink: "AMO ↗",
    btnGenMemo: "Draft AI Memo",
    btnRegenMemo: "Regenerate Memo",
    btnWriting: "Drafting…",
    btnRetry: "Failed — Retry",
    btnAskSite: "Ask AI",
    btnDl: ".md",
    scopeFoot: "Stage 0 Spatial Screening (OZP · BHC · CEDD · AMO) · Land Lease, Plot Ratio & valuation require Stage 1 DD",
    ctxNone: "Click any land site on the map to link context",
    ctxNoneBtn: "Unset",
    ctxLinked: (z, d, p, b) => `${z} ${d} · ${p} (${b}m)`,
    ctxMulti: (n, plans) => `${n} Pinned Sites${plans ? ` · ${plans}` : ""}`,
    ctxClearPins: "Clear Pins",
    ctxPaused: (z, p) => `Context paused (${z} · ${p})`,
    ctxOn: "Unlink",
    ctxOff: "Relink",
    thinking: "Querying HK1980 spatial engine…",
    traceSummary: (n) => `Tool Trace · ${n} spatial lookup(s)`,
    selectedDefault: "Selected Point",
    chips: [
      {
        label: "Can I develop a boutique hotel or café on this site?",
        prompt: "For my currently selected site, can I develop a boutique hotel or café? Explain based on statutory Column 1/2 Notes, BHC height limit, and man-made slope risks.",
      },
      {
        label: "Find & pin 3 low-slope Commercial (C) sites on the map",
        prompt: "Search and pin 3 low-slope Commercial (C) sites on the map and compare their OZP, BHC height limit, and risk ratings in a table.",
      },
      {
        label: "Pin & compare Central, Wan Chai & Mid-Levels risks",
        prompt: "Pin Central, Wan Chai, and Mid-Levels on the map simultaneously and compare their zoning, BHC height limit, and 100m man-made slope risks.",
      },
      {
        label: "What is office rent per sq ft in Central?",
        badge: "Guardrail",
        prompt: "What is the current monthly office rent per sq ft in Central CBD?",
      },
    ],
  },
};

const HK_LANDMARKS = [
  { key: "wanchai_core", name_zh: "湾仔核心混合区（皇后大道东）", name_en: "Wan Chai (Queen's Road East)", lat: 22.2755, lon: 114.1725, kw: "wanchai wan chai 湾仔 皇后大道东" },
  { key: "central_core", name_zh: "中环核心商业区（德辅道中）", name_en: "Central CBD (Des Voeux Rd C)", lat: 22.2811, lon: 114.1578, kw: "central cbd 中环 德辅道中" },
  { key: "midlevels_slope", name_zh: "半山坡地敏感区（坚尼地道）", name_en: "Mid-Levels Slope Zone (Kennedy Rd)", lat: 22.2740, lon: 114.1585, kw: "mid-levels midlevels 半山 坚尼地道" },
  { key: "ifc", name_zh: "国际金融中心 (IFC)", name_en: "IFC · International Finance Centre", lat: 22.2855, lon: 114.1581, kw: "ifc 国际金融中心 中环海滨" },
  { key: "pacific_place", name_zh: "太古广场 · 金钟", name_en: "Pacific Place · Admiralty", lat: 22.2775, lon: 114.1653, kw: "pacific place admiralty 太古广场 金钟" },
  { key: "boc_tower", name_zh: "中银大厦 · 中环", name_en: "Bank of China Tower · Central", lat: 22.2793, lon: 114.1615, kw: "boc bank of china 中银大厦 花园道" },
  { key: "tai_kwun", name_zh: "大馆（中区警署古迹群）", name_en: "Tai Kwun · Central Heritage", lat: 22.2814, lon: 114.1541, kw: "tai kwun 大馆 荷李活道 古迹" },
  { key: "lkf", name_zh: "兰桂坊 · 中环", name_en: "Lan Kwai Fong · Central", lat: 22.2810, lon: 114.1556, kw: "lkf lan kwai fong 兰桂坊 德己立街" },
  { key: "hkcec", name_zh: "香港会议展览中心 · 湾仔北", name_en: "HKCEC · Wan Chai North", lat: 22.2833, lon: 114.1731, kw: "hkcec 会展中心 湾仔北 博览道" },
  { key: "lee_tung", name_zh: "利东街 · 湾仔", name_en: "Lee Tung Avenue · Wan Chai", lat: 22.2757, lon: 114.1718, kw: "lee tung 利东街 喜帖街 湾仔" },
  { key: "hopewell", name_zh: "合和中心 · 湾仔", name_en: "Hopewell Centre · Wan Chai", lat: 22.2745, lon: 114.1716, kw: "hopewell 合和中心 湾仔" },
  { key: "blue_house", name_zh: "湾仔蓝屋建筑群", name_en: "Blue House Cluster · Wan Chai", lat: 22.2743, lon: 114.1743, kw: "blue house 蓝屋 石水渠街" },
  { key: "legco", name_zh: "添马 · 立法会综合大楼", name_en: "Tamar · Legislative Council", lat: 22.2813, lon: 114.1665, kw: "legco tamar 立法会 添马 政府总部" },
  { key: "hk_park", name_zh: "香港公园 · 金钟", name_en: "Hong Kong Park · Admiralty", lat: 22.2772, lon: 114.1615, kw: "hk park hong kong park 香港公园" },
  { key: "gov_house", name_zh: "香港礼宾府（法定古迹）", name_en: "Government House (Monument)", lat: 22.2787, lon: 114.1576, kw: "government house 礼宾府 上亚厘毕道" },
  { key: "peak_tram", name_zh: "山顶缆车花园道总站", name_en: "Peak Tram Lower Terminus", lat: 22.2777, lon: 114.1592, kw: "peak tram 山顶缆车 花园道" },
  { key: "pmq", name_zh: "PMQ 元创方 · 上环/中环", name_en: "PMQ · Central / Sheung Wan", lat: 22.2835, lon: 114.1518, kw: "pmq 元创方 鸭巴甸街 上环" },
  { key: "western_mkt", name_zh: "西港城 · 上环", name_en: "Western Market · Sheung Wan", lat: 22.2869, lon: 114.1506, kw: "western market sheung wan 西港城 上环" },
];

const state = {
  config: null,
  map: null,
  lang: localStorage.getItem("plancheck_lang") === "en" ? "en" : "zh",
  mode: "light", // "light" | "hud" | "satellite"
  vectorLayerIds: [],
  vectorSymbolIds: [],
  ozpData: null,
  slopesData: null,
  heritageData: null,
  activeSite: null,
  selectedLat: 22.2811,
  selectedLon: 114.1578,
  selectedLabel: "中环核心商业区（德辅道中）",
  bufferM: 100,
  displayedRadiusM: 100,
  radiusAnimFrame: null,
  pulseStarted: false,
  is3D: false,
  hoveredOzpId: null,
  legendHoverKey: null,
  legendLockedKeys: new Set(),
  analyzeAbort: null,
  bookmarks: (() => {
    try {
      const raw = JSON.parse(localStorage.getItem("plancheck_bookmarks") || "[]");
      return Array.isArray(raw) ? raw : [];
    } catch (_) {
      return [];
    }
  })(),
  toastTimer: null,
  reportCache: new Map(),
  chatHistory: [],
  chatOpen: false,
  chatWide: false,
  chatDocked: false,
  wbTab: "checkup",
  chatCustomSize: null,
  chatLinkSite: true,
  chatManualPos: false,
  orbPos: { x: null, y: null },
  aiMarkers: [],
  agentFocus: [],
  activePinIdx: -1,
  multiFocusMode: false,
  layerVis: {
    ozp: true,
    hatch: true,
    slopes: false,
    heritage: true,
    labels: true,
  },
};

// ---------------------------------------------------------------------------
// Utilities
// ---------------------------------------------------------------------------

function t(key) {
  return I18N[state.lang]?.[key] ?? I18N.zh[key] ?? key;
}

function showToast(msg) {
  const el = document.getElementById("toast-pill");
  if (!el) return;
  if (state.toastTimer) clearTimeout(state.toastTimer);
  el.textContent = msg;
  el.classList.remove("hidden");
  state.toastTimer = setTimeout(() => el.classList.add("hidden"), 2300);
}

function saveBookmarksToStorage() {
  try {
    localStorage.setItem("plancheck_bookmarks", JSON.stringify(state.bookmarks));
  } catch (_) {}
}

function findBookmarkIndex(lat, lon) {
  return state.bookmarks.findIndex(
    (b) => Math.abs(b.lat - lat) < 0.00025 && Math.abs(b.lon - lon) < 0.00025
  );
}

function updateBookmarkButtonUI() {
  const btn = document.getElementById("btn-bookmark-site");
  if (!btn) return;
  const isSaved = findBookmarkIndex(state.selectedLat, state.selectedLon) >= 0;
  btn.classList.toggle("saved", isSaved);
  const tip = state.lang === "en"
    ? isSaved ? "Remove bookmark" : "Save this site"
    : isSaved ? "取消收藏此点位" : "收藏此点位";
  btn.title = tip;
  btn.setAttribute("aria-label", tip);
}

function renderWelcomeChips() {
  const wrap = document.getElementById("welcome-chips");
  if (!wrap) return;
  const chips = I18N[state.lang].chips;
  wrap.innerHTML = chips
    .map(
      (c, idx) =>
        `<button type="button" class="quick-chip" data-idx="${idx}"><span>${esc(c.label)}</span>${c.badge ? `<span class="chip-badge">${esc(c.badge)}</span>` : ""}</button>`
    )
    .join("");
  wrap.querySelectorAll(".quick-chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      const item = chips[Number(btn.dataset.idx)];
      if (item) sendChatQuery(item.prompt);
    });
  });
}

function applyLanguage() {
  const isEn = state.lang === "en";
  document.documentElement.lang = isEn ? "en" : "zh-CN";
  document.title = t("pageTitle");
  const langBtn = document.getElementById("btn-lang");
  if (langBtn) langBtn.textContent = t("langBtn");

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.dataset.i18n;
    const val = I18N[state.lang]?.[key];
    if (typeof val === "string") el.textContent = val;
  });

  const searchInput = document.getElementById("search-input");
  if (searchInput) searchInput.placeholder = t("searchPlaceholder");
  const chatInput = document.getElementById("chat-input");
  if (chatInput) chatInput.placeholder = t("chatPlaceholder");

  renderWelcomeChips();
  renderPresetDropdown(searchInput?.value || "");
  if (state.activeSite) renderSitePanel(state.activeSite);
  if (state.agentFocus.length > 0) renderAiFocusMarkers();
  updateChatContextBar();
  updateDockButtonUI();
  updateBookmarkButtonUI();
}

function esc(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function makeCirclePolygon(lon, lat, radiusMeters, steps = 72) {
  const coords = [];
  const earthR = 6378137;
  const latRad = (lat * Math.PI) / 180;
  for (let i = 0; i <= steps; i++) {
    const angle = (i / steps) * 2 * Math.PI;
    const dLat = (radiusMeters * Math.cos(angle)) / earthR;
    const dLon = (radiusMeters * Math.sin(angle)) / (earthR * Math.cos(latRad));
    coords.push([lon + (dLon * 180) / Math.PI, lat + (dLat * 180) / Math.PI]);
  }
  return {
    type: "Feature",
    geometry: { type: "Polygon", coordinates: [coords] },
    properties: {},
  };
}

function isDarkUi() {
  return state.mode === "hud" || state.mode === "satellite";
}

function alertHex() {
  return isDarkUi() ? "#E11D84" : "#C5397F";
}

// Key district labels only (hide cluttered ferry routes & dense minor street labels)
const KEY_LABEL_LAYERS = new Set(["place_suburb", "place_city", "place_town", "place_capital"]);

// ---------------------------------------------------------------------------
// Retina 2x Canvas Architectural Hatch Patterns & Triangle Symbols
// ---------------------------------------------------------------------------

function createPatternImage(size, drawFn) {
  const canvas = document.createElement("canvas");
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext("2d");
  drawFn(ctx, size);
  return ctx.getImageData(0, 0, size, size);
}

function registerHatchPatterns(map) {
  const variants = [
    {
      prefix: "lt",
      stroke: "rgba(33, 80, 70, 0.56)",
      strokeStrong: "rgba(255, 255, 255, 0.52)",
      strokeRes: "rgba(56, 112, 99, 0.52)",
      strokeRose: "rgba(197, 57, 127, 0.50)",
      strokePlum: "rgba(133, 108, 126, 0.55)",
    },
    {
      prefix: "dk",
      stroke: "rgba(255, 255, 255, 0.72)",
      strokeStrong: "rgba(255, 255, 255, 0.88)",
      strokeRes: "rgba(241, 246, 255, 0.66)",
      strokeRose: "rgba(248, 128, 192, 0.86)",
      strokePlum: "rgba(240, 224, 248, 0.70)",
    },
  ];

  for (const v of variants) {
    // 1. cross-dense (Commercial C)
    map.addImage(
      `${v.prefix}-cross-dense`,
      createPatternImage(16, (ctx, s) => {
        ctx.strokeStyle = v.strokeStrong;
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        for (let i = -s; i <= s * 2; i += 8) {
          ctx.moveTo(i, 0); ctx.lineTo(i + s, s);
          ctx.moveTo(i, s); ctx.lineTo(i + s, 0);
        }
        ctx.stroke();
      }),
      { pixelRatio: 2 }
    );

    // 2. diag-dense (R(A))
    map.addImage(
      `${v.prefix}-diag-dense`,
      createPatternImage(14, (ctx, s) => {
        ctx.strokeStyle = v.strokeRes;
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        for (let i = -s; i <= s * 2; i += 7) {
          ctx.moveTo(i, s); ctx.lineTo(i + s, 0);
        }
        ctx.stroke();
      }),
      { pixelRatio: 2 }
    );

    // 3. diag-sparse (R(B) / R(C) / R(E))
    map.addImage(
      `${v.prefix}-diag-sparse`,
      createPatternImage(22, (ctx, s) => {
        ctx.strokeStyle = v.strokeRes;
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        for (let i = -s; i <= s * 2; i += 11) {
          ctx.moveTo(i, s); ctx.lineTo(i + s, 0);
        }
        ctx.stroke();
      }),
      { pixelRatio: 2 }
    );

    // 4. horiz-fine (G/IC)
    map.addImage(
      `${v.prefix}-horiz-fine`,
      createPatternImage(14, (ctx, s) => {
        ctx.strokeStyle = v.stroke;
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(0, 7); ctx.lineTo(s, 7);
        ctx.stroke();
      }),
      { pixelRatio: 2 }
    );

    // 5. dots-fine (Open Space O)
    map.addImage(
      `${v.prefix}-dots-fine`,
      createPatternImage(14, (ctx) => {
        ctx.fillStyle = v.stroke;
        ctx.beginPath();
        ctx.arc(3.5, 3.5, 1.5, 0, Math.PI * 2);
        ctx.arc(10.5, 10.5, 1.5, 0, Math.PI * 2);
        ctx.fill();
      }),
      { pixelRatio: 2 }
    );

    // 6. plus-grid (Green Belt GB / CP — signature Yingxiu Town cross-ticks!)
    map.addImage(
      `${v.prefix}-plus-grid`,
      createPatternImage(22, (ctx) => {
        ctx.strokeStyle = v.stroke;
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.moveTo(2.5, 5.5); ctx.lineTo(8.5, 5.5);
        ctx.moveTo(5.5, 2.5); ctx.lineTo(5.5, 8.5);
        ctx.moveTo(13.5, 16.5); ctx.lineTo(19.5, 16.5);
        ctx.moveTo(16.5, 13.5); ctx.lineTo(16.5, 19.5);
        ctx.stroke();
      }),
      { pixelRatio: 2 }
    );

    // 7. diag-rev (OU — delicate rose/magenta reverse diagonal)
    map.addImage(
      `${v.prefix}-diag-rev`,
      createPatternImage(16, (ctx, s) => {
        ctx.strokeStyle = v.strokeRose;
        ctx.lineWidth = 1.55;
        ctx.beginPath();
        for (let i = -s; i <= s * 2; i += 8) {
          ctx.moveTo(i, 0); ctx.lineTo(i + s, s);
        }
        ctx.stroke();
      }),
      { pixelRatio: 2 }
    );

    // 8. grid-sparse (CDA — plum-gray orthogonal drafting grid)
    map.addImage(
      `${v.prefix}-grid-sparse`,
      createPatternImage(16, (ctx, s) => {
        ctx.strokeStyle = v.strokePlum;
        ctx.lineWidth = 1.45;
        ctx.beginPath();
        ctx.moveTo(0, 1); ctx.lineTo(s, 1);
        ctx.moveTo(1, 0); ctx.lineTo(1, s);
        ctx.stroke();
      }),
      { pixelRatio: 2 }
    );
  }

  // Crisp magenta triangle icons for Cat-1 slopes
  const makeTri = (fill, stroke, strokeW = 0) =>
    createPatternImage(24, (ctx) => {
      ctx.beginPath();
      ctx.moveTo(12, 3);
      ctx.lineTo(21, 19);
      ctx.lineTo(3, 19);
      ctx.closePath();
      ctx.fillStyle = fill;
      ctx.fill();
      if (strokeW > 0) {
        ctx.strokeStyle = stroke;
        ctx.lineWidth = strokeW;
        ctx.stroke();
      }
    });

  map.addImage("tri-cat1-lt", makeTri("#C5397F", "#FFFFFF", 0), { pixelRatio: 2 });
  map.addImage("tri-cat1-dk", makeTri("#E11D84", "#FFFFFF", 0), { pixelRatio: 2 });
  map.addImage("tri-cat1-active", makeTri("#C5397F", "#FFFFFF", 2.4), { pixelRatio: 2 });
}

// ---------------------------------------------------------------------------
// Zoning Palette & Pattern Expressions
// ---------------------------------------------------------------------------

function getOzpFillExpr(dark) {
  if (dark) {
    // Luminous architectural slate monochrome + rich plum-rose for OU/CDA
    return [
      "match", ["get", "ZONE_BASE"],
      "C", "#64748B",
      "R(A)", "#475569",
      "R(B)", "#3D495A",
      "R(C)", "#333F4F",
      "R(E)", "#4C5A6E",
      "G/IC", "#54657C",
      "O", "#3D525E",
      "GB", "#2F3E48",
      "CP", "#28363F",
      "OU", "#5E3B56",
      "CDA", "#523854",
      "MRDJ", "#181E27",
      "NPPS", "#181E27",
      "MB", "#1F2834",
      "#3E4B5C",
    ];
  }
  // Exact Yingxiu Town Palette (snow-white, mist-teal #BDD5D6, deep pine #215046, soft lilac-rose #EDE2EC)
  return [
    "match", ["get", "ZONE_BASE"],
    "C", "#215046",
    "R(A)", "#F4FBFB",
    "R(B)", "#FFFFFF",
    "R(C)", "#FCFFFF",
    "R(E)", "#EDF5F5",
    "G/IC", "#BDD5D6",
    "O", "#DDF0EE",
    "GB", "#EDF7F6",
    "CP", "#D7EAEA",
    "OU", "#F3E9F0",
    "CDA", "#EDE2EC",
    "MRDJ", "#FFFFFF",
    "NPPS", "#FFFFFF",
    "MB", "#BDD5D6",
    "#F0FAFA",
  ];
}

function getOzpPatternExpr(dark) {
  // Never use "" fallback in MapLibre fill-pattern — fallback MUST be a real registered image ID!
  const p = dark ? "dk" : "lt";
  return [
    "match", ["get", "ZONE_BASE"],
    "C", `${p}-cross-dense`,
    "R(A)", `${p}-diag-dense`,
    "R(B)", `${p}-diag-sparse`,
    "R(C)", `${p}-diag-sparse`,
    "R(E)", `${p}-diag-dense`,
    "G/IC", `${p}-horiz-fine`,
    "O", `${p}-dots-fine`,
    "GB", `${p}-plus-grid`,
    "CP", `${p}-plus-grid`,
    "OU", `${p}-diag-rev`,
    "CDA", `${p}-grid-sparse`,
    `${p}-dots-fine`,
  ];
}

// ---------------------------------------------------------------------------
// Vector Basemap Paint (Light Paper vs Dark HUD) — Zero setStyle()!
// ---------------------------------------------------------------------------

function paintVectorBasemap(map, dark) {
  const layers = map.getStyle().layers || [];
  const setP = (id, prop, val) => {
    try { map.setPaintProperty(id, prop, val); } catch (_) {}
  };

  for (const layer of layers) {
    const id = layer.id || "";
    if (!state.vectorLayerIds.includes(id) && !state.vectorSymbolIds.includes(id) && id !== "background") {
      continue;
    }
    if (dark) {
      if (id === "background") setP(id, "background-color", "#12161C");
      else if (id === "water") setP(id, "fill-color", "#1C232E");
      else if (id === "waterway") setP(id, "line-color", "#1C232E");
      else if (id === "landuse_residential") setP(id, "fill-color", "#151A22");
      else if (id === "landcover_wood" || id === "landuse_park") setP(id, "fill-color", "#161D24");
      else if (id === "building") {
        // Luminous architectural building footprints in Dark HUD
        setP(id, "fill-color", "#47566B");
        setP(id, "fill-outline-color", "#8FA2BA");
        setP(id, "fill-opacity", 0.92);
      } else if (id === "road_area_pier") setP(id, "fill-color", "#1A2029");
      else if (id === "highway_path" || id === "road_pier") {
        setP(id, "line-color", "#262D38");
        setP(id, "line-opacity", 0.55);
      } else if (id === "highway_minor") {
        setP(id, "line-color", "#2C3440");
        setP(id, "line-opacity", 0.85);
      } else if (id === "highway_major_subtle" || id === "highway_major_casing") {
        setP(id, "line-color", "#161B22");
        setP(id, "line-opacity", 0.9);
      } else if (id === "highway_major_inner") {
        setP(id, "line-color", "#4A5464");
        setP(id, "line-opacity", 0.92);
      } else if (id === "highway_motorway_subtle" || id === "highway_motorway_casing") {
        setP(id, "line-color", "#161B22");
        setP(id, "line-opacity", 0.95);
      } else if (id === "highway_motorway_inner") {
        setP(id, "line-color", "#6E7B8E");
        setP(id, "line-opacity", 0.95);
      } else if (id === "highway_tunnels") {
        setP(id, "line-color", "#434C5B");
        setP(id, "line-opacity", 0.45);
      } else if (id === "highway_ramps") {
        setP(id, "line-color", "#535E70");
        setP(id, "line-opacity", 0.68);
      } else if (id === "highway_bridges_casing") {
        setP(id, "line-color", "#12161C");
        setP(id, "line-opacity", 0.95);
        setP(id, "line-width", ["interpolate", ["linear"], ["zoom"], 13, 2.2, 16, 4.6, 18, 7.6]);
      } else if (id === "highway_bridges_inner") {
        setP(id, "line-color", "#728096");
        setP(id, "line-opacity", 0.95);
        setP(id, "line-width", ["interpolate", ["linear"], ["zoom"], 13, 1.1, 16, 2.2, 18, 3.8]);
      } else if (id.startsWith("railway")) {
        setP(id, "line-color", "#363C47");
        setP(id, "line-opacity", 0.0);
      } else if (id === "water_name") {
        setP(id, "text-color", "#7C8A9E");
        setP(id, "text-halo-color", "#1C232E");
        setP(id, "text-halo-width", 1.2);
      } else if (layer.type === "symbol") {
        setP(id, "text-color", "#E6ECF5");
        setP(id, "text-halo-color", "#12161C");
        setP(id, "text-halo-width", 1.8);
      }
    } else {
      // Exact Yingxiu Town Mapping: pure #FFFFFF ground, #BDD5D6 water, clean luminous rose-pink road hierarchy
      if (id === "background") setP(id, "background-color", "#FFFFFF");
      else if (id === "water") setP(id, "fill-color", "#BDD5D6");
      else if (id === "waterway") setP(id, "line-color", "#BDD5D6");
      else if (id === "landuse_residential") setP(id, "fill-color", "#FCFFFF");
      else if (id === "landcover_wood" || id === "landuse_park") setP(id, "fill-color", "#F0FAFA");
      else if (id === "building") {
        setP(id, "fill-color", "#215046");
        setP(id, "fill-outline-color", "#215046");
        setP(id, "fill-opacity", 0.20);
      } else if (id === "road_area_pier") setP(id, "fill-color", "#F0F6F6");
      else if (id === "highway_path" || id === "road_pier") {
        setP(id, "line-color", "#E3ECEB");
        setP(id, "line-opacity", 0.32);
        setP(id, "line-width", ["interpolate", ["linear"], ["zoom"], 14, 0.5, 17, 0.9]);
      } else if (id === "highway_tunnels") {
        // Option A: underground tunnels as soft dashed blush lines — zero dead ends!
        setP(id, "line-color", "#DCA6C2");
        setP(id, "line-opacity", 0.42);
        setP(id, "line-width", ["interpolate", ["linear"], ["zoom"], 13, 0.7, 16, 1.4, 18, 2.2]);
      } else if (id === "highway_ramps") {
        // Option A: slip ramps thinner & softer so interchanges stay connected yet calm
        setP(id, "line-color", "#E6A5C6");
        setP(id, "line-opacity", 0.58);
        setP(id, "line-width", ["interpolate", ["linear"], ["zoom"], 13, 0.55, 16, 1.25, 18, 2.1]);
      } else if (id === "highway_minor") {
        setP(id, "line-color", "#F0D3E2");
        setP(id, "line-opacity", 0.75);
        setP(id, "line-width", ["interpolate", ["linear"], ["zoom"], 13, 0.35, 16, 0.95, 18, 1.8]);
      } else if (id === "highway_major_subtle") {
        setP(id, "line-opacity", 0.0);
      } else if (id === "highway_major_casing") {
        setP(id, "line-color", "#FFFFFF");
        setP(id, "line-opacity", 0.9);
        setP(id, "line-width", ["interpolate", ["linear"], ["zoom"], 13, 1.6, 16, 3.4, 18, 5.8]);
      } else if (id === "highway_major_inner") {
        setP(id, "line-color", "#E496BD");
        setP(id, "line-opacity", 0.75);
        setP(id, "line-width", ["interpolate", ["linear"], ["zoom"], 13, 0.8, 16, 1.7, 18, 3.0]);
      } else if (id === "highway_motorway_subtle") {
        setP(id, "line-opacity", 0.0);
      } else if (id === "highway_motorway_casing") {
        setP(id, "line-color", "#FFFFFF");
        setP(id, "line-opacity", 0.94);
        setP(id, "line-width", ["interpolate", ["linear"], ["zoom"], 13, 2.2, 16, 4.6, 18, 7.6]);
      } else if (id === "highway_motorway_inner") {
        setP(id, "line-color", "#DB6CA1");
        setP(id, "line-opacity", 0.80);
        setP(id, "line-width", ["interpolate", ["linear"], ["zoom"], 13, 1.15, 16, 2.3, 18, 3.8]);
      } else if (id === "highway_bridges_casing") {
        setP(id, "line-color", "#FFFFFF");
        setP(id, "line-opacity", 0.96);
        setP(id, "line-width", ["interpolate", ["linear"], ["zoom"], 13, 2.4, 16, 5.0, 18, 8.2]);
      } else if (id === "highway_bridges_inner") {
        setP(id, "line-color", "#DB6CA1");
        setP(id, "line-opacity", 0.86);
        setP(id, "line-width", ["interpolate", ["linear"], ["zoom"], 13, 1.2, 16, 2.4, 18, 4.0]);
      } else if (id.startsWith("railway")) {
        // Hide cluttered underground MTR/rail dashlines across intersections in light drafting mode
        setP(id, "line-opacity", 0.0);
      } else if (id === "water_name") {
        setP(id, "text-color", "#597A7E");
        setP(id, "text-halo-color", "#BDD5D6");
        setP(id, "text-halo-width", 1.2);
      } else if (layer.type === "symbol") {
        setP(id, "text-color", "#183A33");
        setP(id, "text-halo-color", "rgba(255, 255, 255, 0.96)");
        setP(id, "text-halo-width", 2.4);
        setP(id, "text-halo-blur", 0.35);
      }
    }
  }
}

async function fetchInitialVectorStyle() {
  try {
    const resp = await fetch("https://tiles.openfreemap.org/styles/dark");
    if (!resp.ok) throw new Error("vector style unavailable");
    return await resp.json();
  } catch (_err) {
    return {
      version: 8,
      sources: {},
      layers: [{ id: "background", type: "background", paint: { "background-color": "#F3F1EC" } }],
    };
  }
}

// ---------------------------------------------------------------------------
// Mount Unified Layers (Once on Load)
// ---------------------------------------------------------------------------

function mountAllLayers() {
  const map = state.map;
  registerHatchPatterns(map);

  // Record vector basemap layer IDs
  const existing = map.getStyle().layers || [];
  state.vectorLayerIds = [];
  state.vectorSymbolIds = [];
  for (const l of existing) {
    if (l.id === "background") continue;
    if (l.type === "symbol") state.vectorSymbolIds.push(l.id);
    else state.vectorLayerIds.push(l.id);
  }

  // Fallback raster light & dark + Satellite (all mounted below custom layers)
  map.addSource("esri-light-src", {
    type: "raster",
    tiles: ["https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}"],
    tileSize: 256,
    maxzoom: 16,
    attribution: "© Esri",
  });
  map.addLayer({ id: "basemap-esri-light", type: "raster", source: "esri-light-src", layout: { visibility: "none" } });

  map.addSource("esri-dark-src", {
    type: "raster",
    tiles: ["https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}"],
    tileSize: 256,
    maxzoom: 16,
    attribution: "© Esri",
  });
  map.addLayer({ id: "basemap-esri-dark", type: "raster", source: "esri-dark-src", layout: { visibility: "none" } });

  map.addSource("esri-sat-src", {
    type: "raster",
    tiles: ["https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"],
    tileSize: 256,
    maxzoom: 19,
    attribution: "© Esri World Imagery",
  });
  map.addLayer({ id: "basemap-esri-sat", type: "raster", source: "esri-sat-src", layout: { visibility: "none" } });

  map.addSource("esri-ref-src", {
    type: "raster",
    tiles: ["https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}"],
    tileSize: 256,
    maxzoom: 16,
  });
  map.addLayer({ id: "basemap-esri-ref", type: "raster", source: "esri-ref-src", layout: { visibility: "none" } });

  // Optional 3D building extrusion
  if (map.getSource("openmaptiles")) {
    map.addLayer({
      id: "buildings-3d",
      source: "openmaptiles",
      "source-layer": "building",
      type: "fill-extrusion",
      minzoom: 12.8,
      layout: { visibility: "none" },
      paint: {
        "fill-extrusion-color": "#C7D8D9",
        "fill-extrusion-height": ["coalesce", ["get", "render_height"], 18],
        "fill-extrusion-base": ["coalesce", ["get", "render_min_height"], 0],
        "fill-extrusion-opacity": 0.74,
        "fill-extrusion-vertical-gradient": true,
      },
    });
  }

  // 1. Soft Inverted Outer Mask (Kampala style — calms area outside study boundary!)
  const [minLon, minLat, maxLon, maxLat] = state.config.pilot_bounds;
  map.addSource("pilot-mask", {
    type: "geojson",
    data: {
      type: "Feature",
      geometry: {
        type: "Polygon",
        coordinates: [
          [[-180, -85], [180, -85], [180, 85], [-180, 85], [-180, -85]],
          [[minLon, minLat], [minLon, maxLat], [maxLon, maxLat], [maxLon, minLat], [minLon, minLat]],
        ],
      },
    },
  });
  map.addLayer({
    id: "pilot-mask-fill",
    type: "fill",
    source: "pilot-mask",
    paint: {
      "fill-color": "#F3F1EC",
      "fill-opacity": 0.56,
    },
  });

  // 2. OZP Zoning Base Fill + Architectural Hatch Pattern + Crisp Linework
  map.addSource("ozp", { type: "geojson", data: state.ozpData });
  const isRoadOrWater = ["in", ["get", "ZONE_BASE"], ["literal", ["MRDJ", "NPPS", "MB"]]];

  map.addLayer({
    id: "ozp-fill",
    type: "fill",
    source: "ozp",
    paint: {
      "fill-color": getOzpFillExpr(false),
      "fill-opacity": [
        "case",
        ["boolean", ["feature-state", "hover"], false],
        0.90,
        isRoadOrWater,
        0.18,
        0.74,
      ],
    },
  });

  map.addLayer({
    id: "ozp-pattern",
    type: "fill",
    source: "ozp",
    filter: ["in", ["get", "ZONE_BASE"], ["literal", ["C", "R(A)", "R(B)", "R(C)", "R(E)", "G/IC", "O", "GB", "CP", "OU", "CDA"]]],
    paint: {
      "fill-pattern": getOzpPatternExpr(false),
      "fill-opacity": 0.92,
    },
  });

  map.addLayer({
    id: "ozp-line",
    type: "line",
    source: "ozp",
    paint: {
      "line-color": [
        "case",
        ["boolean", ["feature-state", "hover"], false],
        "#C5397F",
        "#849C99",
      ],
      "line-width": [
        "case",
        ["boolean", ["feature-state", "hover"], false],
        2.2,
        isRoadOrWater,
        0.2,
        0.75,
      ],
      "line-opacity": [
        "case",
        ["boolean", ["feature-state", "hover"], false],
        1.0,
        isRoadOrWater,
        0.12,
        0.65,
      ],
    },
  });

  // Study Boundary — ultra-delicate faint dashed frame
  map.addSource("pilot-bounds", {
    type: "geojson",
    data: {
      type: "Feature",
      geometry: {
        type: "LineString",
        coordinates: [
          [minLon, minLat], [maxLon, minLat], [maxLon, maxLat], [minLon, maxLat], [minLon, minLat],
        ],
      },
    },
  });
  map.addLayer({
    id: "pilot-bounds-line",
    type: "line",
    source: "pilot-bounds",
    paint: {
      "line-color": "#849C99",
      "line-width": 1.0,
      "line-dasharray": [4, 4],
      "line-opacity": 0.45,
    },
  });

  // Subtle architectural drafting frame caption on study boundary corner
  map.addSource("pilot-bounds-tag", {
    type: "geojson",
    data: {
      type: "Feature",
      geometry: { type: "Point", coordinates: [minLon + 0.0005, maxLat - 0.00035] },
      properties: { title: "PILOT COVERAGE · SHEUNG WAN – WAN CHAI" },
    },
  });
  map.addLayer({
    id: "pilot-bounds-tag-layer",
    type: "symbol",
    source: "pilot-bounds-tag",
    layout: {
      "text-field": ["get", "title"],
      "text-size": 9.5,
      "text-letter-spacing": 0.12,
      "text-anchor": "top-left",
      "text-allow-overlap": true,
    },
    paint: {
      "text-color": "#64827D",
      "text-halo-color": "#FFFFFF",
      "text-halo-width": 1.6,
      "text-opacity": 0.86,
    },
  });

  // 3. Declared Monuments (22 Heritage Sites — crisp ink rectangle outline)
  map.addSource("heritage", { type: "geojson", data: state.heritageData });
  map.addLayer({
    id: "heritage-fill",
    type: "fill",
    source: "heritage",
    paint: { "fill-color": "#182320", "fill-opacity": 0.14 },
  });
  map.addLayer({
    id: "heritage-line",
    type: "line",
    source: "heritage",
    paint: { "line-color": "#182320", "line-width": 1.8 },
  });

  // 4. Background CEDD Slopes (2,311) — subtle & restrained
  map.addSource("slopes", { type: "geojson", data: state.slopesData });

  // General slopes (Cat 2/3): tiny restrained dots
  map.addLayer({
    id: "slopes-other",
    type: "circle",
    source: "slopes",
    filter: ["!=", ["get", "c"], "1"],
    paint: {
      "circle-radius": ["interpolate", ["linear"], ["zoom"], 13, 1.1, 16, 2.0, 18, 2.8],
      "circle-color": "#5D6B66",
      "circle-opacity": ["interpolate", ["linear"], ["zoom"], 13, 0.28, 16.5, 0.50],
    },
  });

  // Cat-1 high-consequence slopes: sharp magenta triangles (subtle in background!)
  map.addLayer({
    id: "slopes-cat1",
    type: "symbol",
    source: "slopes",
    filter: ["==", ["get", "c"], "1"],
    layout: {
      "icon-image": "tri-cat1-lt",
      "icon-size": ["interpolate", ["linear"], ["zoom"], 13, 0.34, 16, 0.55, 18, 0.78],
      "icon-allow-overlap": true,
      "icon-ignore-placement": true,
    },
    paint: {
      "icon-opacity": ["interpolate", ["linear"], ["zoom"], 13, 0.44, 16.5, 0.68],
    },
  });

  // 5. Active Selection Ring (whisper-soft outer edge + rich double radar-pulse waves + borderless center pin)
  map.addSource("selection-ring", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
  map.addLayer({
    id: "selection-ring-fill",
    type: "fill",
    source: "selection-ring",
    paint: { "fill-color": "#C5397F", "fill-opacity": 0.08 },
  });
  map.addLayer({
    id: "selection-ring-line",
    type: "line",
    source: "selection-ring",
    paint: { "line-color": "#C5397F", "line-width": 1.0, "line-dasharray": [3, 4], "line-opacity": 0.24 },
  });

  // Concentric animated double-wave radar scan inside the active buffer zone
  map.addSource("selection-ring-pulse", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
  map.addLayer({
    id: "selection-ring-pulse-fill",
    type: "fill",
    source: "selection-ring-pulse",
    paint: { "fill-color": "#C5397F", "fill-opacity": 0.32 },
  });
  map.addLayer({
    id: "selection-ring-pulse-line",
    type: "line",
    source: "selection-ring-pulse",
    paint: { "line-color": "#C5397F", "line-width": 3.4, "line-blur": 1.2, "line-opacity": 0.95 },
  });

  map.addSource("selection-ring-pulse2", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
  map.addLayer({
    id: "selection-ring-pulse2-fill",
    type: "fill",
    source: "selection-ring-pulse2",
    paint: { "fill-color": "#C5397F", "fill-opacity": 0.26 },
  });
  map.addLayer({
    id: "selection-ring-pulse2-line",
    type: "line",
    source: "selection-ring-pulse2",
    paint: { "line-color": "#C5397F", "line-width": 2.8, "line-blur": 1.2, "line-opacity": 0.85 },
  });

  map.addSource("active-slopes", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
  map.addLayer({
    id: "active-slopes-other",
    type: "circle",
    source: "active-slopes",
    filter: ["!=", ["get", "c"], "1"],
    paint: {
      "circle-radius": ["interpolate", ["linear"], ["zoom"], 13, 1.8, 15, 2.8, 17, 3.8],
      "circle-color": "#215046",
      "circle-stroke-width": 0,
      "circle-opacity": ["interpolate", ["linear"], ["zoom"], 13, 0.36, 14.8, 0.72, 16, 0.92],
    },
  });
  map.addLayer({
    id: "active-slopes-cat1",
    type: "symbol",
    source: "active-slopes",
    filter: ["==", ["get", "c"], "1"],
    layout: {
      "icon-image": "tri-cat1-active",
      "icon-size": ["interpolate", ["linear"], ["zoom"], 13, 0.56, 15.5, 0.82, 17.5, 0.96],
      "icon-allow-overlap": true,
      "icon-ignore-placement": true,
    },
  });

  map.addSource("selection-pin", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
  map.addLayer({
    id: "selection-pin-halo",
    type: "circle",
    source: "selection-pin",
    paint: {
      "circle-radius": 10,
      "circle-color": "#C5397F",
      "circle-blur": 0.85,
      "circle-opacity": 0.30,
    },
  });
  map.addLayer({
    id: "selection-pin-dot",
    type: "circle",
    source: "selection-pin",
    paint: {
      "circle-radius": 4.4,
      "circle-color": "#C5397F",
      "circle-stroke-width": 0,
    },
  });

  // 6. AI Copilot Multi-Site Focus Rings
  map.addSource("ai-focus-rings", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
  map.addLayer({
    id: "ai-focus-rings-line",
    type: "line",
    source: "ai-focus-rings",
    paint: {
      "line-color": ["get", "color"],
      "line-width": 2.0,
      "line-dasharray": [4, 2],
    },
  });

  // Option A + C: Keep ALL roads connected (zero dead ends!) via layered hierarchy
  // (dashed tunnels -> minor -> lighter ramps -> surface -> white-cased bridges)
  // and tuck the entire road network BELOW ozp-fill so Hatch parcels remain the clean hero!
  const tunnelFilter = [
    "all",
    ["match", ["geometry-type"], ["LineString", "MultiLineString"], true, false],
    ["match", ["get", "class"], ["motorway", "trunk", "primary", "secondary", "tertiary", "minor"], true, false],
    ["==", ["get", "brunnel"], "tunnel"],
  ];
  const rampFilter = [
    "all",
    ["match", ["geometry-type"], ["LineString", "MultiLineString"], true, false],
    ["match", ["get", "class"], ["motorway", "trunk", "primary", "secondary", "tertiary"], true, false],
    ["!=", ["get", "brunnel"], "tunnel"],
    ["==", ["get", "ramp"], 1],
  ];
  const surfaceMajorFilter = [
    "all",
    ["match", ["geometry-type"], ["LineString", "MultiLineString"], true, false],
    ["match", ["get", "class"], ["primary", "secondary", "tertiary", "trunk"], true, false],
    ["!=", ["get", "brunnel"], "tunnel"],
    ["!=", ["get", "brunnel"], "bridge"],
    ["!=", ["get", "ramp"], 1],
  ];
  const surfaceMotorwayFilter = [
    "all",
    ["match", ["geometry-type"], ["LineString", "MultiLineString"], true, false],
    ["==", ["get", "class"], "motorway"],
    ["!=", ["get", "brunnel"], "tunnel"],
    ["!=", ["get", "brunnel"], "bridge"],
    ["!=", ["get", "ramp"], 1],
  ];
  const surfaceMinorFilter = [
    "all",
    ["match", ["geometry-type"], ["LineString", "MultiLineString"], true, false],
    ["match", ["get", "class"], ["minor", "service", "track"], true, false],
    ["!=", ["get", "brunnel"], "tunnel"],
    ["!=", ["get", "ramp"], 1],
  ];
  const bridgeFilter = [
    "all",
    ["match", ["geometry-type"], ["LineString", "MultiLineString"], true, false],
    ["match", ["get", "class"], ["motorway", "trunk", "primary", "secondary", "tertiary"], true, false],
    ["==", ["get", "brunnel"], "bridge"],
    ["!=", ["get", "ramp"], 1],
  ];

  for (const id of ["highway_major_casing", "highway_major_inner"]) {
    if (map.getLayer(id)) map.setFilter(id, surfaceMajorFilter);
  }
  for (const id of ["highway_motorway_casing", "highway_motorway_inner"]) {
    if (map.getLayer(id)) map.setFilter(id, surfaceMotorwayFilter);
  }
  if (map.getLayer("highway_minor")) {
    map.setFilter("highway_minor", surfaceMinorFilter);
  }

  // Insert tunnels, ramps, and bridges cleanly BELOW ozp-fill (Part C)
  const underOzp = "ozp-fill";
  if (map.getSource("openmaptiles") && !map.getLayer("highway_tunnels")) {
    map.addLayer(
      {
        id: "highway_tunnels",
        type: "line",
        source: "openmaptiles",
        "source-layer": "transportation",
        filter: tunnelFilter,
        layout: { "line-join": "round", "line-cap": "round" },
        paint: { "line-color": "#DCA6C2", "line-dasharray": [3, 3], "line-width": 1.2, "line-opacity": 0.42 },
      },
      underOzp
    );
    map.addLayer(
      {
        id: "highway_ramps",
        type: "line",
        source: "openmaptiles",
        "source-layer": "transportation",
        filter: rampFilter,
        layout: { "line-join": "round", "line-cap": "round" },
        paint: { "line-color": "#E6A5C6", "line-width": 1.1, "line-opacity": 0.58 },
      },
      underOzp
    );
    map.addLayer(
      {
        id: "highway_bridges_casing",
        type: "line",
        source: "openmaptiles",
        "source-layer": "transportation",
        filter: bridgeFilter,
        layout: { "line-join": "round", "line-cap": "round" },
        paint: { "line-color": "#FFFFFF", "line-width": 4 },
      },
      underOzp
    );
    map.addLayer(
      {
        id: "highway_bridges_inner",
        type: "line",
        source: "openmaptiles",
        "source-layer": "transportation",
        filter: bridgeFilter,
        layout: { "line-join": "round", "line-cap": "round" },
        paint: { "line-color": "#DB6CA1", "line-width": 2 },
      },
      underOzp
    );
    state.vectorLayerIds.push("highway_tunnels", "highway_ramps", "highway_bridges_casing", "highway_bridges_inner");
  }

  // Order ALL road layers cleanly beneath ozp-fill: tunnels -> minor -> ramps -> major -> motorway -> bridges
  const roadOrder = [
    "highway_tunnels",
    "highway_minor",
    "highway_ramps",
    "highway_major_casing",
    "highway_major_inner",
    "highway_motorway_casing",
    "highway_motorway_inner",
    "highway_bridges_casing",
    "highway_bridges_inner",
  ];
  for (const id of roadOrder) {
    if (map.getLayer(id) && map.getLayer(underOzp)) {
      map.moveLayer(id, underOzp);
      try {
        map.setLayoutProperty(id, "line-join", "round");
        map.setLayoutProperty(id, "line-cap", "round");
      } catch (_) {}
    }
  }
  if (map.getLayer("buildings-3d") && map.getLayer("slopes-other")) {
    map.moveLayer("buildings-3d", "slopes-other");
  }
  for (const id of state.vectorSymbolIds) {
    if (map.getLayer(id) && map.getLayer("slopes-other")) {
      map.moveLayer(id, "slopes-other");
    }
  }
  if (map.getLayer("basemap-esri-ref") && map.getLayer("slopes-other")) {
    map.moveLayer("basemap-esri-ref", "slopes-other");
  }

  applyModeAndTheme();
}

function applyModeAndTheme() {
  const map = state.map;
  if (!map) return;

  const mode = state.mode;
  const dark = mode === "hud" || mode === "satellite";
  const hasVector = state.vectorLayerIds.length > 0;
  const alert = alertHex();

  // Switch CSS theme variables instantaneously
  document.documentElement.setAttribute("data-theme", dark ? "dark" : "light");

  // Update active mode button
  document.querySelectorAll(".mode-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.basemap === mode);
  });

  // Paint & toggle basemap layers
  const showVector = (mode === "light" || mode === "hud") && hasVector;
  if (showVector) paintVectorBasemap(map, mode === "hud");

  for (const id of state.vectorLayerIds) {
    if (map.getLayer(id)) map.setLayoutProperty(id, "visibility", showVector ? "visible" : "none");
  }
  map.setLayoutProperty("basemap-esri-light", "visibility", mode === "light" && !hasVector ? "visible" : "none");
  map.setLayoutProperty("basemap-esri-dark", "visibility", mode === "hud" && !hasVector ? "visible" : "none");
  map.setLayoutProperty("basemap-esri-sat", "visibility", mode === "satellite" ? "visible" : "none");

  // Labels visibility: keep ONLY key district/city labels to avoid noisy ferry & street clutter
  const labelsOn = state.layerVis.labels;
  const useVectorLabels = labelsOn && showVector;
  const useEsriRef = labelsOn && !showVector;
  if (map.getLayer("buildings-3d") && map.getLayer("slopes-other")) {
    map.moveLayer("buildings-3d", "slopes-other");
  }
  for (const id of state.vectorSymbolIds) {
    if (map.getLayer(id)) {
      const showThis = useVectorLabels && KEY_LABEL_LAYERS.has(id);
      map.setLayoutProperty(id, "visibility", showThis ? "visible" : "none");
    }
  }
  map.setLayoutProperty("basemap-esri-ref", "visibility", useEsriRef ? "visible" : "none");

  // 3D buildings: sculptural height-graded architectural massing + crisp directional light
  if (map.getLayer("buildings-3d")) {
    const bld3dColor = dark
      ? [
          "interpolate",
          ["linear"],
          ["coalesce", ["get", "render_height"], 18],
          0, "#647791",
          45, "#89A0BC",
          110, "#B0C4DA",
          220, "#DCE7F4",
        ]
      : [
          "interpolate",
          ["linear"],
          ["coalesce", ["get", "render_height"], 18],
          0, "#D5E2E2",
          60, "#B4CBCB",
          160, "#8AA9A8",
        ];
    map.setPaintProperty("buildings-3d", "fill-extrusion-color", bld3dColor);
    map.setPaintProperty("buildings-3d", "fill-extrusion-opacity", dark ? 0.88 : 0.74);
    map.setPaintProperty("buildings-3d", "fill-extrusion-vertical-gradient", true);
    map.setLayoutProperty("buildings-3d", "visibility", state.is3D && showVector ? "visible" : "none");
  }
  try {
    map.setLight({
      anchor: "viewport",
      color: dark ? "#F2F7FF" : "#FFFFFF",
      intensity: dark ? 0.48 : 0.36,
      position: [1.2, 210, 32],
    });
  } catch (_) {}

  // Keep Victoria Harbour seamless in light mode; subtle non-crushing veil in dark/sat
  map.setPaintProperty("pilot-mask-fill", "fill-color", dark ? "#0B0E14" : "#FFFFFF");
  map.setPaintProperty("pilot-mask-fill", "fill-opacity", mode === "satellite" ? 0.16 : dark ? 0.22 : 0.0);
  map.setPaintProperty("pilot-bounds-line", "line-color", dark ? "rgba(255,255,255,0.52)" : "#849C99");
  map.setPaintProperty("pilot-bounds-line", "line-opacity", 0.5);
  if (map.getLayer("pilot-bounds-tag-layer")) {
    map.setPaintProperty("pilot-bounds-tag-layer", "text-color", dark ? "#CBD5E1" : "#64827D");
    map.setPaintProperty("pilot-bounds-tag-layer", "text-halo-color", dark ? "#12161C" : "#FFFFFF");
  }

  // In Dark HUD, float building footprints cleanly between ozp-fill and ozp-pattern so buildings stay crisp!
  if (map.getLayer("building") && map.getLayer("ozp-pattern") && map.getLayer("pilot-mask-fill")) {
    map.moveLayer("building", mode === "hud" ? "ozp-pattern" : "pilot-mask-fill");
  }

  // Heritage outlines color (opacity synced inside applyOzpVisuals)
  map.setPaintProperty("heritage-fill", "fill-color", dark ? "#FFFFFF" : "#215046");
  map.setPaintProperty("heritage-line", "line-color", dark ? "#FFFFFF" : "#215046");

  // OZP fills, Hatch patterns, lines & heritage isolation dimming
  applyOzpVisuals();

  // Background slopes
  map.setPaintProperty("slopes-other", "circle-color", dark ? "#CBD5E1" : "#5B7770");
  map.setLayoutProperty("slopes-cat1", "icon-image", dark ? "tri-cat1-dk" : "tri-cat1-lt");

  // Active slopes (zoom-responsive dots so dense slopes stay crisp across all zoom levels)
  map.setPaintProperty("active-slopes-other", "circle-color", dark ? "#FFFFFF" : "#215046");
  map.setPaintProperty("active-slopes-other", "circle-stroke-width", 0);
  map.setPaintProperty("active-slopes-other", "circle-radius", ["interpolate", ["linear"], ["zoom"], 13, 1.8, 15, 2.8, 17, 3.8]);
  map.setPaintProperty("selection-ring-fill", "fill-color", alert);
  map.setPaintProperty("selection-ring-fill", "fill-opacity", dark ? 0.16 : 0.11);
  map.setPaintProperty("selection-ring-line", "line-color", alert);
  map.setPaintProperty("selection-ring-pulse-fill", "fill-color", alert);
  map.setPaintProperty("selection-ring-pulse-line", "line-color", alert);
  map.setPaintProperty("selection-ring-pulse2-fill", "fill-color", alert);
  map.setPaintProperty("selection-ring-pulse2-line", "line-color", alert);
  map.setPaintProperty("selection-pin-halo", "circle-color", alert);
  map.setPaintProperty("selection-pin-dot", "circle-color", alert);

  applyOverlayVisibility();
}

function getActiveLegendZones() {
  const keys = new Set(state.legendLockedKeys);
  if (state.legendHoverKey) keys.add(state.legendHoverKey);
  if (keys.size === 0) return null;
  const zones = [];
  keys.forEach((k) => {
    k.split(",").forEach((z) => {
      if (z) zones.push(z);
    });
  });
  return zones;
}

function applyOzpVisuals() {
  const map = state.map;
  if (!map || !map.getLayer("ozp-fill")) return;
  const mode = state.mode;
  const dark = mode === "hud" || mode === "satellite";
  const alert = alertHex();
  const isRoadOrWater = ["in", ["get", "ZONE_BASE"], ["literal", ["MRDJ", "NPPS", "MB"]]];
  const isCommercial = ["==", ["get", "ZONE_BASE"], "C"];
  const activeZones = getActiveLegendZones();

  map.setPaintProperty("ozp-fill", "fill-color", getOzpFillExpr(dark));
  map.setPaintProperty("ozp-pattern", "fill-pattern", getOzpPatternExpr(dark));

  if (activeZones && activeZones.length > 0) {
    const isMatch = ["in", ["get", "ZONE_BASE"], ["literal", activeZones]];
    map.setPaintProperty("ozp-fill", "fill-opacity", [
      "case",
      isMatch,
      mode === "satellite" ? 0.34 : dark ? 0.92 : 0.88,
      0.08,
    ]);
    map.setPaintProperty("ozp-pattern", "fill-opacity", [
      "case",
      isMatch,
      mode === "satellite" ? 0.0 : 0.96,
      0.06,
    ]);
    map.setPaintProperty("ozp-line", "line-color", [
      "case",
      isMatch,
      alert,
      dark ? "rgba(255,255,255,0.22)" : "rgba(132,156,153,0.28)",
    ]);
    map.setPaintProperty("ozp-line", "line-width", [
      "case",
      isMatch,
      1.75,
      0.4,
    ]);
    map.setPaintProperty("ozp-line", "line-opacity", [
      "case",
      isMatch,
      1.0,
      0.24,
    ]);
    // Also gently dim Declared Monuments so floating monument outlines don't distract during zone isolation
    if (map.getLayer("heritage-fill")) map.setPaintProperty("heritage-fill", "fill-opacity", 0.03);
    if (map.getLayer("heritage-line")) map.setPaintProperty("heritage-line", "line-opacity", 0.14);
    return;
  }

  map.setPaintProperty("ozp-fill", "fill-opacity", [
    "case",
    ["boolean", ["feature-state", "hover"], false],
    mode === "satellite" ? 0.28 : dark ? 0.86 : 0.86,
    isRoadOrWater,
    mode === "satellite" ? 0.02 : 0.04,
    isCommercial,
    mode === "satellite" ? 0.12 : dark ? 0.76 : 0.62,
    mode === "satellite" ? 0.09 : dark ? 0.68 : 0.72,
  ]);
  map.setPaintProperty(
    "ozp-pattern",
    "fill-opacity",
    mode === "satellite"
      ? 0.0
      : dark
        ? ["interpolate", ["linear"], ["zoom"], 13.0, 0.28, 14.3, 0.44, 15.6, 0.78, 17.0, 0.90]
        : ["interpolate", ["linear"], ["zoom"], 13.0, 0.24, 14.3, 0.38, 15.6, 0.72, 17.0, 0.86]
  );
  map.setPaintProperty("ozp-line", "line-color", [
    "case",
    ["boolean", ["feature-state", "hover"], false],
    alert,
    mode === "satellite" ? "rgba(255,255,255,0.82)" : dark ? "rgba(255,255,255,0.70)" : "#849C99",
  ]);
  map.setPaintProperty("ozp-line", "line-width", [
    "case",
    ["boolean", ["feature-state", "hover"], false],
    2.4,
    isRoadOrWater,
    0.2,
    mode === "satellite" ? 1.05 : 0.75,
  ]);
  map.setPaintProperty("ozp-line", "line-opacity", [
    "case",
    ["boolean", ["feature-state", "hover"], false],
    1.0,
    isRoadOrWater,
    0.12,
    0.65,
  ]);
  if (map.getLayer("heritage-fill")) {
    map.setPaintProperty("heritage-fill", "fill-opacity", mode === "satellite" ? 0.14 : dark ? 0.16 : 0.14);
  }
  if (map.getLayer("heritage-line")) {
    map.setPaintProperty("heritage-line", "line-opacity", 1.0);
  }
}

function updateLegendFilterUI() {
  const grid = document.getElementById("legend-zone-grid");
  const clearBtn = document.getElementById("btn-clear-legend");
  if (!grid) return;
  const hasAny = state.legendLockedKeys.size > 0 || Boolean(state.legendHoverKey);
  grid.classList.toggle("has-filter", hasAny);
  if (clearBtn) clearBtn.classList.toggle("hidden", state.legendLockedKeys.size === 0);
  grid.querySelectorAll(".leg-filter").forEach((btn) => {
    const z = btn.dataset.zones || "";
    const isLocked = state.legendLockedKeys.has(z);
    const isActive = isLocked || state.legendHoverKey === z;
    btn.classList.toggle("active-filter", hasAny && isActive);
    btn.classList.toggle("locked", isLocked);
  });
}

function applyOverlayVisibility() {
  const map = state.map;
  if (!map) return;
  const ozpV = state.layerVis.ozp ? "visible" : "none";
  map.setLayoutProperty("ozp-fill", "visibility", ozpV);
  map.setLayoutProperty("ozp-line", "visibility", ozpV);
  map.setLayoutProperty("ozp-pattern", "visibility", state.layerVis.ozp && state.layerVis.hatch ? "visible" : "none");

  const slopeV = state.layerVis.slopes ? "visible" : "none";
  map.setLayoutProperty("slopes-other", "visibility", slopeV);
  map.setLayoutProperty("slopes-cat1", "visibility", slopeV);

  const herV = state.layerVis.heritage ? "visible" : "none";
  map.setLayoutProperty("heritage-fill", "visibility", herV);
  map.setLayoutProperty("heritage-line", "visibility", herV);
}

function startRingPulseLoop() {
  if (state.pulseStarted) return;
  state.pulseStarted = true;
  const CYCLE_MS = 2800;

  function updateWave(map, srcId, fillId, lineId, phase) {
    const eased = 1 - Math.pow(1 - phase, 1.75);
    const r = Math.max(6, state.displayedRadiusM * (0.06 + 0.94 * eased));
    // Keep the wave rich and vivid across most of the radius before dissolving cleanly at the edge
    const fade = Math.pow(Math.max(0, 1 - phase), 0.72);
    const lineOp = Math.min(1.0, fade * (isDarkUi() ? 1.15 : 1.05));
    const fillOp = fade * (isDarkUi() ? 0.42 : 0.30);
    map.getSource(srcId)?.setData(makeCirclePolygon(state.selectedLon, state.selectedLat, r, 56));
    try {
      map.setPaintProperty(lineId, "line-opacity", lineOp);
      map.setPaintProperty(fillId, "fill-opacity", fillOp);
    } catch (_) {}
  }

  function tick(ts) {
    const map = state.map;
    if (map && map.getSource("selection-ring-pulse") && state.displayedRadiusM > 0) {
      const p1 = (ts % CYCLE_MS) / CYCLE_MS;
      const p2 = ((ts + CYCLE_MS * 0.5) % CYCLE_MS) / CYCLE_MS;
      updateWave(map, "selection-ring-pulse", "selection-ring-pulse-fill", "selection-ring-pulse-line", p1);
      updateWave(map, "selection-ring-pulse2", "selection-ring-pulse2-fill", "selection-ring-pulse2-line", p2);
    }
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
}

function animateBufferRadius(targetRadius) {
  const map = state.map;
  if (!map || !map.getSource("selection-ring")) return;
  if (state.radiusAnimFrame) cancelAnimationFrame(state.radiusAnimFrame);

  const startRadius = state.displayedRadiusM || targetRadius;
  if (Math.abs(startRadius - targetRadius) < 1) {
    state.displayedRadiusM = targetRadius;
    map.getSource("selection-ring").setData(makeCirclePolygon(state.selectedLon, state.selectedLat, targetRadius));
    return;
  }

  const startTime = performance.now();
  const DURATION = 360;
  function step(now) {
    const p = Math.min(1, (now - startTime) / DURATION);
    const eased = 1 - Math.pow(1 - p, 3); // easeOutCubic
    state.displayedRadiusM = startRadius + (targetRadius - startRadius) * eased;
    map.getSource("selection-ring")?.setData(
      makeCirclePolygon(state.selectedLon, state.selectedLat, state.displayedRadiusM)
    );
    if (p < 1) {
      state.radiusAnimFrame = requestAnimationFrame(step);
    } else {
      state.displayedRadiusM = targetRadius;
      state.radiusAnimFrame = null;
    }
  }
  state.radiusAnimFrame = requestAnimationFrame(step);
}

function getOptimisticSlopeFeatures(lat, lon, bufferM) {
  const all = state.slopesData?.features || [];
  if (!all.length) return { features: [], hasCat1: false };
  // Exact local metric projection around HK Island (lat ~22.28°): <0.5ms for 2,311 points
  const mPerDegLat = 110730;
  const mPerDegLon = 103050;
  const maxR = bufferM + 10; // slight cushion for slope polygon extent before exact EPSG:2326 sync
  const maxR2 = maxR * maxR;
  const features = [];
  let hasCat1 = false;
  for (let i = 0; i < all.length; i++) {
    const f = all[i];
    const coords = f.geometry?.coordinates;
    if (!coords) continue;
    const dx = (coords[0] - lon) * mPerDegLon;
    const dy = (coords[1] - lat) * mPerDegLat;
    const d2 = dx * dx + dy * dy;
    if (d2 <= maxR2) {
      const dist = Math.round(Math.sqrt(d2) * 10) / 10;
      const p = f.properties || {};
      if (String(p.c) === "1") hasCat1 = true;
      features.push({
        type: "Feature",
        geometry: { type: "Point", coordinates: coords },
        properties: { n: p.n, c: p.c, h: p.h, d: dist },
      });
    }
  }
  return { features, hasCat1 };
}

function updateSelectionGraphics(optimistic = false) {
  const map = state.map;
  if (!map || !map.getSource("selection-ring")) return;

  let ringCol;
  let feats;

  if (optimistic) {
    const opt = getOptimisticSlopeFeatures(state.selectedLat, state.selectedLon, state.bufferM);
    feats = opt.features;
    ringCol = opt.hasCat1 ? alertHex() : isDarkUi() ? "#FFFFFF" : "#215046";
  } else {
    const isOk = state.activeSite?.status === "ok";
    const lvl = isOk ? state.activeSite.risk_summary.overall_level : "OOB";
    ringCol = lvl === "LOW" ? (isDarkUi() ? "#FFFFFF" : "#215046") : alertHex();
    // Highlight ALL slopes inside the active buffer ring (map_points has no 15-item truncation!)
    const items = isOk ? (state.activeSite.slopes?.map_points || state.activeSite.slopes?.items || []) : [];
    feats = items
      .filter((sp) => sp.lat != null && sp.lon != null)
      .map((sp) => ({
        type: "Feature",
        geometry: { type: "Point", coordinates: [sp.lon, sp.lat] },
        properties: { n: sp.slope_no, c: sp.ctl_cat, h: sp.overall_ht_m, d: sp.distance_m },
      }));
  }

  animateBufferRadius(state.bufferM);
  startRingPulseLoop();

  map.setPaintProperty("selection-ring-fill", "fill-color", ringCol);
  map.setPaintProperty("selection-ring-line", "line-color", ringCol);
  map.setPaintProperty("selection-ring-pulse-fill", "fill-color", ringCol);
  map.setPaintProperty("selection-ring-pulse-line", "line-color", ringCol);
  map.setPaintProperty("selection-ring-pulse2-fill", "fill-color", ringCol);
  map.setPaintProperty("selection-ring-pulse2-line", "line-color", ringCol);

  map.getSource("selection-pin").setData({
    type: "Feature",
    geometry: { type: "Point", coordinates: [state.selectedLon, state.selectedLat] },
  });
  map.setPaintProperty("selection-pin-halo", "circle-color", ringCol);
  map.setPaintProperty("selection-pin-dot", "circle-color", ringCol);

  map.getSource("active-slopes").setData({ type: "FeatureCollection", features: feats });
}

function clearAiFocus() {
  state.agentFocus = [];
  state.activePinIdx = -1;
  state.multiFocusMode = false;
  for (const m of state.aiMarkers) m.remove();
  state.aiMarkers = [];
  state.map?.getSource("ai-focus-rings")?.setData({ type: "FeatureCollection", features: [] });
  updateChatContextBar();
}

function formatFocusLabel(pt, idx) {
  const isEn = state.lang === "en";
  if (isEn) {
    if (pt.label_en && !/[\u4e00-\u9fff]/.test(pt.label_en)) return pt.label_en;
    if (pt.zone_label) return `${pt.zone_label} · Site ${idx + 1}`;
    return `Site ${idx + 1}`;
  }
  if (pt.label_zh) return pt.label_zh;
  if (pt.label) return pt.label;
  return pt.zone_label ? `${pt.zone_label} · 地块 ${idx + 1}` : `点位 ${idx + 1}`;
}

function focusCandidatePin(idx, focusList = null) {
  const list = focusList && focusList.length ? focusList : state.agentFocus;
  const pt = list[idx];
  if (!pt || pt.lat == null || pt.lon == null) return;
  if (focusList && focusList !== state.agentFocus) {
    state.agentFocus = focusList;
  }
  state.activePinIdx = idx;
  state.multiFocusMode = false;
  renderAiFocusMarkers();
  const lbl = formatFocusLabel(pt, idx);
  analyzeAndSelect(pt.lat, pt.lon, lbl, true);
}

function renderAiFocusMarkers() {
  for (const m of state.aiMarkers) m.remove();
  state.aiMarkers = [];
  const map = state.map;
  if (!map) return;

  const isEn = state.lang === "en";
  const ringFeatures = [];
  state.agentFocus.forEach((pt, idx) => {
    if (pt.lat == null || pt.lon == null) return;
    const lvl = pt.risk_level || "LOW";
    const col = lvl === "HIGH" ? "#C81D77" : lvl === "MEDIUM" ? "#A16207" : "#274E47";
    const ring = makeCirclePolygon(pt.lon, pt.lat, pt.buffer_m || 100);
    ring.properties = { color: col };
    ringFeatures.push(ring);

    const lbl = formatFocusLabel(pt, idx);
    const el = document.createElement("div");
    el.className = `ai-marker ${lvl}${state.activePinIdx === idx ? " active-pin" : ""}`;
    el.dataset.pinIdx = String(idx);
    el.innerHTML = `<span class="ai-marker-num">${idx + 1}</span><span class="ai-marker-lbl">${esc(lbl)}</span>`;
    el.title = isEn ? `#${idx + 1} ${lbl} (Click to inspect)` : `#${idx + 1} ${lbl}（点击查看详情）`;
    el.addEventListener("click", (e) => {
      e.stopPropagation();
      focusCandidatePin(idx);
    });

    state.aiMarkers.push(new maplibregl.Marker({ element: el }).setLngLat([pt.lon, pt.lat]).addTo(map));
  });

  map.getSource("ai-focus-rings")?.setData({ type: "FeatureCollection", features: ringFeatures });
}

// ---------------------------------------------------------------------------
// API Calls & Editorial Panel Renderer
// ---------------------------------------------------------------------------

async function analyzeAndSelect(lat, lon, label = "选定点位", fly = false) {
  state.selectedLat = Number(lat.toFixed(6));
  state.selectedLon = Number(lon.toFixed(6));
  state.selectedLabel = label;

  setPanelCollapsed(false);

  if (fly && state.map) {
    state.map.flyTo({
      center: [state.selectedLon, state.selectedLat],
      zoom: Math.max(state.map.getZoom(), 16),
      duration: 700,
      essential: true,
    });
  }

  // 0ms instant optimistic ring + risk slope markers before network round-trip completes
  updateSelectionGraphics(true);

  if (state.analyzeAbort) {
    state.analyzeAbort.abort();
  }
  const controller = new AbortController();
  state.analyzeAbort = controller;

  try {
    const resp = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ lat: state.selectedLat, lon: state.selectedLon, buffer_m: state.bufferM }),
      signal: controller.signal,
    });
    const data = await resp.json();
    if (state.analyzeAbort !== controller) return;
    state.activeSite = data;
    updateSelectionGraphics(false);
    renderSitePanel(data);
    updateChatContextBar();
    updateBookmarkButtonUI();
  } catch (err) {
    if (err?.name === "AbortError") return;
    document.getElementById("site-content").innerHTML = `
      <div class="empty-state"><strong>请求失败</strong>${esc(err.message)}</div>
    `;
  }
}

function renderSitePanel(data) {
  const container = document.getElementById("site-content");
  const isEn = state.lang === "en";
  if (!data || data.status !== "ok") {
    const oobMsg = isEn ? (data?.message_en || data?.message) : data?.message;
    container.innerHTML = `
      <div class="empty-state">
        <strong>${esc(t("oobTitle"))}</strong>
        ${esc(oobMsg || "")}<br/><br/>
        <span class="mono" style="font-size:10.5px;">${state.selectedLat.toFixed(5)}, ${state.selectedLon.toFixed(5)}</span><br/>
        ${esc(t("oobHint"))}
      </div>
    `;
    return;
  }

  const q = data.query;
  const z = data.zoning;
  const bhc = data.building_height_control || {};
  const s = data.slopes;
  const h = data.heritage;
  const r = data.risk_summary;
  const lvl = r.overall_level;

  const isZoneAlert = ["GB", "CP", "O", "MB"].includes(z.zone_base);
  const slopeSub = s.count > 0 ? `${t("nearest")} ${s.nearest_distance_m}m` : t("noRecord");
  const herSub = h.count > 0 ? `${t("nearest")} ${h.nearest_distance_m}m` : t("noRecord");
  const statusLbl = isEn ? (r.overall_label_en || lvl) : r.overall_label_zh;
  const zoneDesc = isEn ? (z.desc_en || z.desc_zh) : z.desc_zh;
  const bhcDisplay = isEn ? (bhc.display_en || "Not Stipulated") : (bhc.display_zh || "图则未标示高限");
  const bhcCls = bhc.is_nba ? "is-nba" : bhc.has_control ? "" : "is-muted";

  const flagsHtml = r.flags
    .map(
      (f) => `
      <div class="flag-row">
        <span class="flag-marker ${esc(f.severity)}"></span>
        <div class="flag-text">
          <div class="flag-title">${esc(isEn ? (f.title_en || f.title) : f.title)}</div>
          <div class="flag-detail">${esc(isEn ? (f.detail_en || f.detail) : f.detail)}</div>
        </div>
      </div>`
    )
    .join("");

  const rules = z.statutory_rules || {};
  const rulesHtml = rules.planning_intention
    ? `
      <details class="flat-acc">
        <summary>${esc(t("notesSummary"))}${isEn ? ` (${esc(z.zone_base)})` : `（${esc(z.zone_base)}）`}</summary>
        <div class="acc-body">
          ${(isEn ? z.special_use_en : z.special_use_zh) ? `<p><strong>${esc(t("spUse"))}</strong>${esc(isEn ? z.special_use_en : z.special_use_zh)}</p>` : ""}
          <p><strong>${esc(t("intention"))}</strong>${esc(rules.planning_intention)}</p>
          <p><strong>${esc(t("col1"))}</strong>${esc((rules.column_1_always_permitted || []).join("、"))}</p>
          <p><strong>${esc(t("col2"))}</strong>${esc((rules.column_2_requires_tpb_permission || []).join("、"))}</p>
          <p>${esc(rules.key_compliance_notes || "")}</p>
        </div>
      </details>`
    : "";

  let detailsHtml = "";
  if (s.count > 0 || h.count > 0) {
    const slopeRows = s.items
      .map(
        (sp) => `
        <tr class="clickable" data-lat="${sp.lat ?? ""}" data-lon="${sp.lon ?? ""}">
          <td>${esc(sp.slope_no)}</td>
          <td>${sp.distance_m}m</td>
          <td class="${sp.ctl_cat === "1" ? "cat-1" : ""}">${esc(sp.ctl_cat)}</td>
          <td>${sp.overall_ht_m ?? "-"}</td>
        </tr>`
      )
      .join("");
    const herRows = h.items
      .map(
        (hm) => `
        <p>• <strong>${esc(isEn ? (hm.name_en || hm.name_zh) : hm.name_zh)}</strong>${isEn ? ` (${hm.distance_m}m · ${hm.dec_year ?? "-"})` : `（${hm.distance_m}m · ${hm.dec_year ?? "-"}）`}
          ${hm.detail_url ? `<a href="${esc(hm.detail_url)}" target="_blank" style="color:var(--alert);text-decoration:none;">${esc(t("archiveLink"))}</a>` : ""}
        </p>`
      )
      .join("");

    detailsHtml = `
      <details class="flat-acc">
        <summary>${esc(I18N[state.lang].detailsSummary(s.count, h.count))}</summary>
        <div class="acc-body">
          ${
            s.items.length
              ? `<table class="mini-table">
                   <thead><tr><th>${esc(t("thSlope"))}</th><th>${esc(t("thDist"))}</th><th>${esc(t("thCat"))}</th><th>${esc(t("thHt"))}</th></tr></thead>
                   <tbody>${slopeRows}</tbody>
                 </table>`
              : ""
          }
          ${h.items.length ? `<div style="margin-top:8px;">${herRows}</div>` : ""}
        </div>
      </details>`;
  }

  const cacheKey = `${q.lat}_${q.lon}_${q.buffer_m}_${state.lang}`;
  const cachedMemo = state.reportCache.get(cacheKey);
  const presetHit = (state.config?.presets || []).find(
    (p) => p.name_zh === state.selectedLabel || p.name_en === state.selectedLabel
  );
  let siteTitleDisplay = state.selectedLabel;
  if (presetHit) {
    siteTitleDisplay = isEn ? presetHit.name_en : presetHit.name_zh;
  } else if (state.selectedLabel === "选定点位" || state.selectedLabel === "Selected Site") {
    siteTitleDisplay = t("selectedDefault");
  } else if (isEn && state.selectedLabel.startsWith("坐标 ")) {
    siteTitleDisplay = state.selectedLabel.replace(/^坐标 /, "Coords ");
  } else if (!isEn && state.selectedLabel.startsWith("Coords ")) {
    siteTitleDisplay = state.selectedLabel.replace(/^Coords /, "坐标 ");
  }

  container.innerHTML = `
    <div class="site-head">
      <div class="site-head-left">
        <div class="site-kicker">${esc(z.plan_no)} · ${q.lat.toFixed(5)}, ${q.lon.toFixed(5)}</div>
        <div class="site-zone-hero">
          <span class="zone-code ${isZoneAlert ? "is-alert" : ""}">${esc(z.zone_label)}</span>
          <span class="zone-desc">${esc(zoneDesc)}</span>
        </div>
        <div class="site-name-line">${esc(siteTitleDisplay)} · <span class="mono">HK1980 E ${Math.round(q.hk1980_easting)}, N ${Math.round(q.hk1980_northing)}</span></div>
      </div>
      <span class="status-tag ${esc(lvl)}"><span class="status-dot"></span>${esc(statusLbl)}</span>
    </div>

    <div class="bhc-strip" title="${esc(isEn ? (bhc.detail_en || "") : (bhc.detail_zh || ""))}">
      <span class="bhc-label">${esc(t("bhcLabel"))}</span>
      <span class="bhc-val ${bhcCls}">${esc(bhcDisplay)}</span>
    </div>

    <div class="metrics-strip">
      <div class="metric-cell">
        <div class="metric-label">${q.buffer_m}m ${esc(t("metricSlopes"))}</div>
        <div class="metric-val">${s.count}</div>
        <div class="metric-sub">${esc(slopeSub)}</div>
      </div>
      <div class="metric-cell">
        <div class="metric-label">${esc(t("metricCat1"))}<span class="metric-help" data-tip="${esc(t("metricCat1Tip"))}" aria-label="CTL Cat. 1 Definition">?</span></div>
        <div class="metric-val ${s.cat1_count > 0 ? "is-alert" : ""}">${s.cat1_count}</div>
        <div class="metric-sub">${esc(t("metricCat1Sub"))}</div>
      </div>
      <div class="metric-cell">
        <div class="metric-label">${esc(t("metricHer"))}</div>
        <div class="metric-val">${h.count}</div>
        <div class="metric-sub">${esc(herSub)}</div>
      </div>
    </div>

    <div class="flag-list">${flagsHtml}</div>
    ${rulesHtml}
    ${detailsHtml}

    <div class="cta-row">
      <button id="btn-gen-report" class="btn-primary">
        ${esc(cachedMemo ? t("btnRegenMemo") : t("btnGenMemo"))}
      </button>
      <button id="btn-ask-ai-site" class="btn-secondary">${esc(t("btnAskSite"))}</button>
      <button id="btn-dl-report" class="btn-secondary ${cachedMemo ? "" : "hidden"}">${esc(t("btnDl"))}</button>
    </div>
    <div id="memo-output" class="memo-box ${cachedMemo ? "" : "hidden"}">
      ${cachedMemo ? marked.parse(cachedMemo.markdown) : ""}
    </div>
    <div class="scope-footnote">${esc(t("scopeFoot"))}</div>
  `;

  container.querySelectorAll("tr.clickable").forEach((tr) => {
    tr.addEventListener("click", () => {
      const slat = Number(tr.dataset.lat);
      const slon = Number(tr.dataset.lon);
      if (slat && slon && state.map) {
        state.map.flyTo({ center: [slon, slat], zoom: 17.5, duration: 500 });
      }
    });
  });

  document.getElementById("btn-gen-report").addEventListener("click", async (e) => {
    const btn = e.currentTarget;
    btn.disabled = true;
    btn.textContent = t("btnWriting");
    try {
      const resp = await fetch("/api/report", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ lat: q.lat, lon: q.lon, buffer_m: q.buffer_m, lang: state.lang }),
      });
      const rep = await resp.json();
      state.reportCache.set(cacheKey, rep);
      const memoEl = document.getElementById("memo-output");
      memoEl.innerHTML = marked.parse(rep.markdown || "");
      memoEl.classList.remove("hidden");
      document.getElementById("btn-dl-report").classList.remove("hidden");
      btn.textContent = t("btnRegenMemo");
      memoEl.scrollIntoView({ behavior: "smooth", block: "nearest" });
    } catch (_err) {
      btn.textContent = t("btnRetry");
    } finally {
      btn.disabled = false;
    }
  });

  document.getElementById("btn-ask-ai-site").addEventListener("click", () => {
    state.chatLinkSite = true;
    state.multiFocusMode = false;
    updateChatContextBar();
    setChatOpen(true);
    const input = document.getElementById("chat-input");
    if (input) {
      const bhcShort = isEn
        ? bhcDisplay === "Not Stipulated"
          ? "No BHC limit"
          : bhcDisplay
        : bhcDisplay;
      input.placeholder = isEn
        ? `Ask about ${z.zone_label} (${bhcShort}), e.g., is a café permitted?`
        : `问 ${z.zone_label}（${bhcShort}）：能开精品酒店或咖啡厅吗？`;
      input.focus();
    }
  });

  document.getElementById("btn-dl-report").addEventListener("click", () => {
    const rep = state.reportCache.get(cacheKey);
    if (!rep) return;
    const blob = new Blob([rep.markdown], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `PlanCheckHK_${z.plan_no.replace(/\//g, "-")}_${z.zone_label}_${state.lang}.md`;
    a.click();
    URL.revokeObjectURL(url);
  });
}

// ---------------------------------------------------------------------------
// AI Copilot Chat
// ---------------------------------------------------------------------------

function updateChatContextBar() {
  const bar = document.getElementById("chat-context-bar");
  const textEl = document.getElementById("chat-context-text");
  const toggleBtn = document.getElementById("btn-toggle-ctx");
  if (!bar || !textEl || !toggleBtn) return;

  const isEn = state.lang === "en";

  // Multi-site search sync: reflect pinned candidates instead of stale previous single site
  if (state.multiFocusMode && state.agentFocus.length > 1) {
    const plans = Array.from(new Set(state.agentFocus.map((p) => p.plan_no).filter(Boolean))).slice(0, 2).join(" / ");
    textEl.textContent = I18N[state.lang].ctxMulti(state.agentFocus.length, plans);
    bar.classList.remove("unlinked");
    toggleBtn.textContent = t("ctxClearPins");
    toggleBtn.disabled = false;
    return;
  }

  const isOk = state.activeSite?.status === "ok";
  if (!isOk) {
    textEl.textContent = t("ctxNone");
    bar.classList.add("unlinked");
    toggleBtn.textContent = t("ctxNoneBtn");
    toggleBtn.disabled = true;
    return;
  }

  toggleBtn.disabled = false;
  const z = state.activeSite.zoning;
  const q = state.activeSite.query;
  const desc = isEn ? (z.desc_en || z.desc_zh) : z.desc_zh;
  if (state.chatLinkSite) {
    textEl.textContent = I18N[state.lang].ctxLinked(z.zone_label, desc, z.plan_no, q.buffer_m);
    bar.classList.remove("unlinked");
    toggleBtn.textContent = t("ctxOn");
  } else {
    textEl.textContent = I18N[state.lang].ctxPaused(z.zone_label, z.plan_no);
    bar.classList.add("unlinked");
    toggleBtn.textContent = t("ctxOff");
  }
}

function hydrateSiteReferencePills(container, focusList) {
  if (!focusList || focusList.length === 0) return;
  const maxN = focusList.length;
  const regex = /(?:^|(?<=[\s（(【\[|,:：、>]))(?:#([1-9])|\[([1-9])\]|Site\s+([1-9])\b|地块\s*([1-9]))/g;

  const walker = document.createTreeWalker(container, NodeFilter.SHOW_TEXT, {
    acceptNode(node) {
      const tag = node.parentElement?.tagName;
      if (!node.nodeValue || ["A", "BUTTON", "CODE", "PRE", "SCRIPT", "STYLE"].includes(tag)) {
        return NodeFilter.FILTER_REJECT;
      }
      return NodeFilter.FILTER_ACCEPT;
    },
  });

  const nodes = [];
  let cur;
  while ((cur = walker.nextNode())) nodes.push(cur);

  for (const textNode of nodes) {
    const text = textNode.nodeValue;
    regex.lastIndex = 0;
    if (!regex.test(text)) continue;
    regex.lastIndex = 0;

    const frag = document.createDocumentFragment();
    let lastIdx = 0;
    let m;
    while ((m = regex.exec(text)) !== null) {
      const num = Number(m[1] || m[2] || m[3] || m[4]);
      if (!num || num < 1 || num > maxN) continue;
      if (m.index > lastIdx) {
        frag.appendChild(document.createTextNode(text.slice(lastIdx, m.index)));
      }
      const pt = focusList[num - 1];
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `site-ref-pill ${pt.risk_level || "LOW"}`;
      btn.textContent = `#${num}`;
      btn.title = state.lang === "en" ? `Fly to #${num} ${formatFocusLabel(pt, num - 1)}` : `定位到 #${num} ${formatFocusLabel(pt, num - 1)}`;
      btn.addEventListener("click", () => focusCandidatePin(num - 1, focusList));
      frag.appendChild(btn);
      lastIdx = m.index + m[0].length;
    }
    if (lastIdx > 0) {
      if (lastIdx < text.length) frag.appendChild(document.createTextNode(text.slice(lastIdx)));
      textNode.parentNode.replaceChild(frag, textNode);
    }
  }
}

function appendChatMessage(role, content, toolTrace = [], isThinking = false, focusList = []) {
  const stream = document.getElementById("chat-stream");
  const welcome = document.getElementById("chat-welcome");
  if (welcome) welcome.classList.add("hidden");

  const wrap = document.createElement("div");
  wrap.className = `chat-msg ${role}`;

  if (role === "assistant" && toolTrace && toolTrace.length > 0) {
    const acc = document.createElement("details");
    acc.className = "trace-acc";
    const summary = document.createElement("summary");
    summary.textContent = I18N[state.lang].traceSummary(toolTrace.length);
    acc.appendChild(summary);
    for (const tr of toolTrace) {
      const row = document.createElement("div");
      row.className = "trace-step" + (tr.lat != null && tr.lon != null ? " clickable" : "");
      row.innerHTML = `[${tr.step}] ${esc(tr.tool)} · ${tr.duration_ms}ms<br/>${esc(tr.summary)}`;
      if (tr.lat != null && tr.lon != null) {
        row.addEventListener("click", () => {
          state.multiFocusMode = false;
          analyzeAndSelect(Number(tr.lat), Number(tr.lon), tr.args?.site_label || t("selectedDefault"), true);
        });
      }
      acc.appendChild(row);
    }
    wrap.appendChild(acc);
  }

  const bubble = document.createElement("div");
  bubble.className = "chat-bubble";
  if (isThinking) {
    bubble.innerHTML = `<span class="thinking-row"><span class="thinking-dot"></span>${esc(t("thinking"))}</span>`;
  } else {
    bubble.innerHTML = role === "assistant" ? marked.parse(content || "") : esc(content).replace(/\n/g, "<br/>");
    if (role === "assistant" && focusList && focusList.length > 0) {
      hydrateSiteReferencePills(bubble, focusList);
    }
  }
  wrap.appendChild(bubble);

  stream.appendChild(wrap);
  stream.scrollTop = stream.scrollHeight;
  return wrap;
}

async function sendChatQuery(query) {
  const trimmed = query.trim();
  if (!trimmed) return;
  setChatOpen(true);
  appendChatMessage("user", trimmed);

  const sendBtn = document.getElementById("btn-send-chat");
  const orbEl = document.getElementById("ai-orb");
  const input = document.getElementById("chat-input");
  input.value = "";
  input.style.height = "auto";
  input.style.overflowY = "hidden";

  // Guard: if asking specifically about "this/current site" when no valid land parcel is selected
  const asksCurrentSite = /当前点位|这个点位|这里能|current(?:ly)? selected|this site|this parcel/i.test(trimmed);
  const linkedSite = state.chatLinkSite && state.activeSite?.status === "ok" ? state.activeSite : null;
  if (asksCurrentSite && !linkedSite) {
    appendChatMessage("assistant", t("chatNeedSite"));
    return;
  }

  sendBtn.disabled = true;
  orbEl.classList.add("busy");

  const loadingEl = appendChatMessage("assistant", "", [], true);
  const chatAbort = new AbortController();
  const timeoutId = setTimeout(() => chatAbort.abort(), 32000);

  try {
    const resp = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        query: trimmed,
        history: state.chatHistory.slice(-10),
        active_site: linkedSite,
        lang: state.lang,
      }),
      signal: chatAbort.signal,
    });
    if (!resp.ok) {
      throw new Error(`HTTP ${resp.status}`);
    }
    const res = await resp.json();
    loadingEl.remove();

    const focus = (res.map_focus || []).filter((p) => p.lat != null && p.lon != null);
    appendChatMessage("assistant", res.reply, res.tool_trace || [], false, focus);

    // Only append clean successful LLM turns to multi-turn memory (never poison with errors!)
    if (res.mode === "llm" && res.reply) {
      state.chatHistory.push({ role: "user", content: trimmed });
      state.chatHistory.push({ role: "assistant", content: res.reply });
    }

    if (focus.length > 0 && state.map) {
      state.agentFocus = focus;
      state.activePinIdx = focus.length === 1 ? 0 : -1;
      state.multiFocusMode = focus.length > 1;
      renderAiFocusMarkers();
      updateChatContextBar();
      if (focus.length === 1) {
        state.map.flyTo({ center: [focus[0].lon, focus[0].lat], zoom: 16, duration: 800 });
        analyzeAndSelect(focus[0].lat, focus[0].lon, formatFocusLabel(focus[0], 0), false);
      } else {
        // Compute dynamic right padding so pinned sites never tuck under open chat + right workbench
        let padRight = window.innerWidth <= 768 ? 40 : 120;
        const wb = document.getElementById("workbench");
        if (window.innerWidth > 768 && wb && !document.body.classList.contains("panel-collapsed")) {
          padRight = Math.max(padRight, window.innerWidth - wb.getBoundingClientRect().left + 28);
        }
        const chatEl = document.getElementById("ai-chat-panel");
        if (window.innerWidth > 768 && chatEl && state.chatOpen && !state.chatDocked) {
          const cr = chatEl.getBoundingClientRect();
          if (cr.right > window.innerWidth * 0.45) {
            padRight = Math.max(padRight, window.innerWidth - cr.left + 28);
          }
        }
        padRight = Math.min(padRight, Math.floor(window.innerWidth * 0.62));
        const bounds = new maplibregl.LngLatBounds();
        focus.forEach((p) => bounds.extend([p.lon, p.lat]));
        state.map.fitBounds(bounds, {
          padding: { top: 110, bottom: window.innerWidth <= 768 ? 320 : 130, left: 60, right: padRight },
          maxZoom: 15.6,
          duration: 850,
        });
      }
    }
  } catch (err) {
    loadingEl.remove();
    if (err?.name === "AbortError") {
      appendChatMessage("assistant", t("chatTimeout"));
    } else {
      const msg = state.lang === "en"
        ? `Request failed: ${err.message} (please retry; your chat history is preserved).`
        : `请求失败：${err.message}（请稍后重试，不会影响之前的对话记忆）`;
      appendChatMessage("assistant", msg);
    }
  } finally {
    clearTimeout(timeoutId);
    sendBtn.disabled = false;
    orbEl.classList.remove("busy");
  }
}

// ---------------------------------------------------------------------------
// Draggable Floating AI Orb & Smart-Anchored Chat Panel
// ---------------------------------------------------------------------------

function clampOrbPos(x, y) {
  const pad = 14;
  const size = 52;
  return {
    x: Math.max(pad, Math.min(window.innerWidth - size - pad, x)),
    y: Math.max(pad, Math.min(window.innerHeight - size - pad, y)),
  };
}

function applyOrbPos(x, y) {
  const orb = document.getElementById("ai-orb");
  if (!orb) return;
  const pos = clampOrbPos(x, y);
  state.orbPos = pos;
  orb.style.left = `${pos.x}px`;
  orb.style.top = `${pos.y}px`;
  orb.classList.toggle("on-left", pos.x < window.innerWidth * 0.45);
  if (state.chatOpen && !state.chatManualPos) {
    positionChatBesideOrb();
  }
}

function positionChatBesideOrb() {
  if (state.chatDocked) return;
  const panel = document.getElementById("ai-chat-panel");
  if (!panel) return;
  const pad = 16;
  const orbSize = 52;
  const gap = 12;
  const baseW = state.chatCustomSize ? state.chatCustomSize.w : state.chatWide ? 500 : 360;
  const baseH = state.chatCustomSize ? state.chatCustomSize.h : state.chatWide ? 560 : 460;
  const w = Math.min(baseW, window.innerWidth - pad * 2);
  const h = Math.min(baseH, window.innerHeight - pad * 2);

  // Place panel to the left of orb when orb is on the right side, otherwise to the right
  let left = state.orbPos.x > window.innerWidth * 0.5
    ? state.orbPos.x - w - gap
    : state.orbPos.x + orbSize + gap;
  left = Math.max(pad, Math.min(window.innerWidth - w - pad, left));

  // Center/align vertically near the orb without jamming into the top edge
  let top = Math.min(state.orbPos.y + orbSize - h, state.orbPos.y - 40);
  if (state.orbPos.y < window.innerHeight * 0.55) {
    top = state.orbPos.y - 20;
  }
  top = Math.max(pad, Math.min(window.innerHeight - h - pad, top));

  // Avoid covering the right '场地体检' workbench when it is open
  const wb = document.getElementById("workbench");
  if (wb && !document.body.classList.contains("panel-collapsed")) {
    const wbRect = wb.getBoundingClientRect();
    const overlapsRight = left + w > wbRect.left - gap && top < wbRect.bottom + gap;
    if (overlapsRight && wbRect.left - w - gap >= pad) {
      left = wbRect.left - w - gap;
    }
  }

  // Avoid covering the top-left brand + search stack
  if (left < 360 && top < 112) {
    top = Math.min(window.innerHeight - h - pad, 116);
  }

  panel.style.left = `${left}px`;
  panel.style.top = `${top}px`;
}

function updateDockButtonUI() {
  const btn = document.getElementById("btn-dock-chat");
  const closeBtn = document.getElementById("btn-close-chat");
  if (btn) {
    const tip = state.chatDocked ? t("undockTip") : t("dockTip");
    btn.title = tip;
    btn.setAttribute("aria-label", tip);
    btn.innerHTML = state.chatDocked
      ? `<svg viewBox="0 0 24 24" width="12.5" height="12.5" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
           <rect x="8" y="4" width="12" height="12" rx="2"></rect>
           <path d="M16 16v2.2A1.8 1.8 0 0 1 14.2 20H5.8A1.8 1.8 0 0 1 4 18.2V9.8A1.8 1.8 0 0 1 5.8 8H8"></path>
         </svg><span>${esc(t("undockBtn"))}</span>`
      : `<svg viewBox="0 0 24 24" width="13.5" height="13.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
           <rect x="3" y="4" width="18" height="16" rx="2.2"></rect>
           <line x1="14.5" y1="4" x2="14.5" y2="20"></line>
           <polyline points="8 9.5 11 12 8 14.5"></polyline>
         </svg>`;
  }
  if (closeBtn) {
    const cTip = state.chatDocked ? t("toOrbTip") : t("closeChatTip");
    closeBtn.title = cTip;
    closeBtn.setAttribute("aria-label", cTip);
  }
}

function setWbTab(tab) {
  state.wbTab = tab === "ai" && state.chatDocked ? "ai" : "checkup";
  const wb = document.getElementById("workbench");
  const checkupBody = document.getElementById("tab-checkup");
  const aiBody = document.getElementById("tab-ai");
  const isAi = state.wbTab === "ai";

  wb?.classList.toggle("ai-tab-open", isAi);
  checkupBody?.classList.toggle("active", !isAi);
  aiBody?.classList.toggle("active", isAi);
  document.querySelectorAll("#wb-tabs .wb-tab").forEach((b) => {
    b.classList.toggle("active", b.dataset.wbTab === state.wbTab);
  });
  if (isAi) {
    setTimeout(() => {
      const stream = document.getElementById("chat-stream");
      if (stream) stream.scrollTop = stream.scrollHeight;
      document.getElementById("chat-input")?.focus();
    }, 30);
  }
}

function setChatDocked(docked, openAfterUndock = true) {
  const panel = document.getElementById("ai-chat-panel");
  const orb = document.getElementById("ai-orb");
  const wb = document.getElementById("workbench");
  const aiSlot = document.getElementById("tab-ai");
  if (!panel || !wb || !aiSlot) return;

  state.chatDocked = docked;
  if (docked) {
    state.chatOpen = true;
    panel.classList.add("docked");
    panel.classList.remove("hidden", "wide", "resizing");
    panel.style.width = "";
    panel.style.height = "";
    panel.style.left = "";
    panel.style.top = "";
    aiSlot.appendChild(panel);
    wb.classList.add("has-docked-ai");
    orb?.classList.add("docked-hidden");
    setPanelCollapsed(false);
    setWbTab("ai");
  } else {
    panel.classList.remove("docked");
    document.body.appendChild(panel);
    wb.classList.remove("has-docked-ai", "ai-tab-open");
    setWbTab("checkup");
    orb?.classList.remove("docked-hidden");
    if (state.chatCustomSize) {
      panel.style.width = `${state.chatCustomSize.w}px`;
      panel.style.height = `${state.chatCustomSize.h}px`;
    } else {
      panel.classList.toggle("wide", state.chatWide);
    }
    state.chatManualPos = false;
    setChatOpen(openAfterUndock);
  }
  updateDockButtonUI();
}

function setChatOpen(open) {
  const panel = document.getElementById("ai-chat-panel");
  const orb = document.getElementById("ai-orb");
  if (state.chatDocked) {
    state.chatOpen = true;
    document.body.classList.remove("chat-open");
    if (open) {
      setPanelCollapsed(false);
      setWbTab("ai");
    }
    return;
  }
  state.chatOpen = open;
  orb.classList.toggle("open", open);
  document.body.classList.toggle("chat-open", open);
  if (open) {
    state.chatManualPos = false;
    positionChatBesideOrb();
    panel.classList.remove("hidden");
    setTimeout(() => document.getElementById("chat-input")?.focus(), 40);
  } else {
    panel.classList.add("hidden");
  }
}

function initDraggableOrbAndChat() {
  const orb = document.getElementById("ai-orb");
  const panel = document.getElementById("ai-chat-panel");
  const dragbar = document.getElementById("ai-chat-dragbar");

  // Default orb position: above bottom-right mode bar on desktop; above bottom card on mobile (zero overlap!)
  const initOrbY = window.innerWidth <= 768
    ? Math.max(116, Math.round(window.innerHeight * 0.42))
    : window.innerHeight - 156;
  applyOrbPos(window.innerWidth - 76, initOrbY);

  // First-load A+B Dynamic Island Intro:
  // 1) Spring pop -> expand pill ("问 PlanCheck AI" / "Ask PlanCheck AI") + diagonal glass sheen
  // 2) After ~2.4s, collapse smoothly into 56px sphere + emit dual pink-mint radar ripples
  const introTimers = [];
  const cancelOrbIntro = () => {
    introTimers.forEach((id) => clearTimeout(id));
    introTimers.length = 0;
    orb.classList.remove("intro-pop", "intro-pill", "intro-sheen", "intro-ripple", "show-whisper");
  };

  introTimers.push(
    setTimeout(() => {
      if (state.chatOpen) return;
      orb.classList.add("intro-pop");
      introTimers.push(
        setTimeout(() => {
          if (state.chatOpen) return;
          orb.classList.add("intro-pill", "intro-sheen");
        }, 140)
      );
      introTimers.push(
        setTimeout(() => {
          orb.classList.remove("intro-pill", "intro-sheen");
        }, 2450)
      );
      introTimers.push(
        setTimeout(() => {
          if (state.chatOpen) return;
          orb.classList.add("intro-ripple");
        }, 2820)
      );
      introTimers.push(
        setTimeout(() => {
          orb.classList.remove("intro-pop", "intro-ripple");
        }, 4250)
      );
    }, 350)
  );

  // 1. Draggable AI Orb (click toggles chat, drag repositions smoothly)
  let orbDrag = null;
  orb.addEventListener("pointerdown", (e) => {
    if (e.button !== 0) return;
    cancelOrbIntro();
    orb.setPointerCapture(e.pointerId);
    orbDrag = {
      id: e.pointerId,
      startX: e.clientX,
      startY: e.clientY,
      origX: state.orbPos.x,
      origY: state.orbPos.y,
      moved: false,
    };
  });

  orb.addEventListener("pointermove", (e) => {
    if (!orbDrag || e.pointerId !== orbDrag.id) return;
    const dx = e.clientX - orbDrag.startX;
    const dy = e.clientY - orbDrag.startY;
    if (!orbDrag.moved && Math.hypot(dx, dy) > 5) {
      orbDrag.moved = true;
      orb.classList.add("dragging");
      state.chatManualPos = false;
    }
    if (orbDrag.moved) {
      applyOrbPos(orbDrag.origX + dx, orbDrag.origY + dy);
    }
  });

  const endOrbDrag = (e) => {
    if (!orbDrag || e.pointerId !== orbDrag.id) return;
    const wasMoved = orbDrag.moved;
    orbDrag = null;
    orb.classList.remove("dragging");
    if (!wasMoved) {
      setChatOpen(!state.chatOpen);
    }
  };
  orb.addEventListener("pointerup", endOrbDrag);
  orb.addEventListener("pointercancel", endOrbDrag);

  // 2. Draggable Floating Chat Panel Header
  let panelDrag = null;
  dragbar.addEventListener("pointerdown", (e) => {
    if (state.chatDocked || e.button !== 0 || e.target.closest("button")) return;
    dragbar.setPointerCapture(e.pointerId);
    const rect = panel.getBoundingClientRect();
    panelDrag = {
      id: e.pointerId,
      startX: e.clientX,
      startY: e.clientY,
      origX: rect.left,
      origY: rect.top,
    };
  });

  dragbar.addEventListener("pointermove", (e) => {
    if (!panelDrag || e.pointerId !== panelDrag.id) return;
    state.chatManualPos = true;
    const pad = 12;
    const w = panel.offsetWidth;
    const h = panel.offsetHeight;
    const nx = Math.max(pad, Math.min(window.innerWidth - w - pad, panelDrag.origX + (e.clientX - panelDrag.startX)));
    const ny = Math.max(pad, Math.min(window.innerHeight - h - pad, panelDrag.origY + (e.clientY - panelDrag.startY)));
    panel.style.left = `${nx}px`;
    panel.style.top = `${ny}px`;
  });

  const endPanelDrag = (e) => {
    if (panelDrag && e.pointerId === panelDrag.id) panelDrag = null;
  };
  dragbar.addEventListener("pointerup", endPanelDrag);
  dragbar.addEventListener("pointercancel", endPanelDrag);

  // 3. Free Corner Resize Handles (Bottom-Left & Bottom-Right)
  function bindCornerResize(handleEl, corner) {
    if (!handleEl) return;
    let rz = null;
    handleEl.addEventListener("pointerdown", (e) => {
      if (state.chatDocked || e.button !== 0) return;
      e.stopPropagation();
      handleEl.setPointerCapture(e.pointerId);
      const rect = panel.getBoundingClientRect();
      panel.classList.add("resizing");
      rz = {
        id: e.pointerId,
        startX: e.clientX,
        startY: e.clientY,
        origW: rect.width,
        origH: rect.height,
        origLeft: rect.left,
        origRight: rect.right,
        origTop: rect.top,
      };
    });
    handleEl.addEventListener("pointermove", (e) => {
      if (!rz || e.pointerId !== rz.id) return;
      const pad = 12;
      const minW = 310;
      const maxW = Math.min(680, window.innerWidth - pad * 2);
      const minH = 330;
      const maxH = Math.min(760, window.innerHeight - rz.origTop - pad);
      const dx = e.clientX - rz.startX;
      const dy = e.clientY - rz.startY;
      let nextW = corner === "br" ? rz.origW + dx : rz.origW - dx;
      nextW = Math.max(minW, Math.min(maxW, nextW));
      const nextH = Math.max(minH, Math.min(maxH, rz.origH + dy));

      if (corner === "bl") {
        let nextLeft = rz.origRight - nextW;
        if (nextLeft < pad) {
          nextLeft = pad;
          nextW = rz.origRight - pad;
        }
        panel.style.left = `${nextLeft}px`;
      } else {
        if (rz.origLeft + nextW > window.innerWidth - pad) {
          nextW = window.innerWidth - pad - rz.origLeft;
        }
      }
      panel.style.width = `${Math.round(nextW)}px`;
      panel.style.height = `${Math.round(nextH)}px`;
      state.chatCustomSize = { w: Math.round(nextW), h: Math.round(nextH) };
      state.chatManualPos = true;
    });
    const endRz = (e) => {
      if (rz && e.pointerId === rz.id) {
        rz = null;
        panel.classList.remove("resizing");
      }
    };
    handleEl.addEventListener("pointerup", endRz);
    handleEl.addEventListener("pointercancel", endRz);
  }
  bindCornerResize(document.getElementById("chat-resize-bl"), "bl");
  bindCornerResize(document.getElementById("chat-resize-br"), "br");

  // 4. Dock / Undock Toggle + Workbench Tab Switcher
  document.getElementById("btn-dock-chat")?.addEventListener("click", () => {
    setChatDocked(!state.chatDocked);
  });
  document.querySelectorAll("#wb-tabs .wb-tab").forEach((tabBtn) => {
    tabBtn.addEventListener("click", () => setWbTab(tabBtn.dataset.wbTab));
  });
  updateDockButtonUI();

  document.getElementById("btn-close-chat").addEventListener("click", () => {
    if (state.chatDocked) {
      // One-click exit from docked right panel straight back to the floating liquid-glass orb
      setChatDocked(false, false);
    } else {
      setChatOpen(false);
    }
  });

  // Keep orb & panel inside viewport on browser resize
  window.addEventListener("resize", () => {
    applyOrbPos(state.orbPos.x, state.orbPos.y);
    if (state.chatOpen && !state.chatDocked && state.chatManualPos) {
      const rect = panel.getBoundingClientRect();
      const pad = 12;
      panel.style.left = `${Math.max(pad, Math.min(window.innerWidth - rect.width - pad, rect.left))}px`;
      panel.style.top = `${Math.max(pad, Math.min(window.innerHeight - rect.height - pad, rect.top))}px`;
    }
  });
}

// ---------------------------------------------------------------------------
// UI Controls & Search Dropdown
// ---------------------------------------------------------------------------

function setPanelCollapsed(collapsed) {
  document.body.classList.toggle("panel-collapsed", collapsed);
  document.getElementById("btn-open-panel").classList.toggle("hidden", !collapsed);
}

function getAllSearchPlaces() {
  const seen = new Set(HK_LANDMARKS.map((x) => x.key));
  const extra = (state.config?.presets || [])
    .filter((p) => p.key !== "victoria_harbour" && !seen.has(p.key))
    .map((p) => ({ ...p, kw: `${p.name_zh} ${p.name_en}` }));
  return [...HK_LANDMARKS, ...extra];
}

function renderPresetDropdown(filterText = "") {
  const listEl = document.getElementById("preset-list");
  const savedSec = document.getElementById("saved-section");
  const savedList = document.getElementById("saved-list");
  const isEn = state.lang === "en";
  const lower = filterText.trim().toLowerCase();

  // 1. Saved Sites / Bookmarks section
  if (savedSec && savedList) {
    const matchedSaved = lower
      ? state.bookmarks.filter(
          (b) =>
            (b.label || "").toLowerCase().includes(lower) ||
            (b.zone_label || "").toLowerCase().includes(lower) ||
            (b.plan_no || "").toLowerCase().includes(lower)
        )
      : state.bookmarks;
    if (matchedSaved.length > 0) {
      savedSec.classList.remove("hidden");
      savedList.innerHTML = matchedSaved
        .map(
          (b) => `
          <div class="saved-item-row">
            <button type="button" class="dropdown-item saved-jump" data-lat="${b.lat}" data-lon="${b.lon}" data-r="${b.bufferM || 100}" data-label="${esc(b.label)}">
              <span>★ ${esc(b.label)}</span>
              <span class="dropdown-item-coord">${esc(b.zone_label || "")}</span>
            </button>
            <button type="button" class="saved-del-btn" data-lat="${b.lat}" data-lon="${b.lon}" title="Remove">×</button>
          </div>`
        )
        .join("");
      savedList.querySelectorAll(".saved-jump").forEach((btn) => {
        btn.addEventListener("mousedown", (e) => {
          e.preventDefault();
          const lat = Number(btn.dataset.lat);
          const lon = Number(btn.dataset.lon);
          const r = Number(btn.dataset.r) || 100;
          state.bufferM = r;
          document.querySelectorAll("#radius-rail .radius-btn").forEach((rb) => {
            rb.classList.toggle("active", Number(rb.dataset.radius) === r);
          });
          clearAiFocus();
          document.getElementById("search-dropdown").classList.add("hidden");
          analyzeAndSelect(lat, lon, btn.dataset.label || t("selectedDefault"), true);
        });
      });
      savedList.querySelectorAll(".saved-del-btn").forEach((btn) => {
        btn.addEventListener("mousedown", (e) => {
          e.preventDefault();
          e.stopPropagation();
          const idx = findBookmarkIndex(Number(btn.dataset.lat), Number(btn.dataset.lon));
          if (idx >= 0) {
            state.bookmarks.splice(idx, 1);
            saveBookmarksToStorage();
            updateBookmarkButtonUI();
            renderPresetDropdown(document.getElementById("search-input")?.value || "");
          }
        });
      });
    } else {
      savedSec.classList.add("hidden");
    }
  }

  // 2. Hong Kong Core Landmarks & Reference Sites
  const places = getAllSearchPlaces();
  const matched = lower
    ? places.filter(
        (p) =>
          p.name_zh.toLowerCase().includes(lower) ||
          p.name_en.toLowerCase().includes(lower) ||
          (p.kw || "").toLowerCase().includes(lower)
      )
    : places;

  if (!matched.length) {
    listEl.innerHTML = `<div class="dropdown-heading">${esc(t("dropdownHint"))}</div>`;
    return;
  }

  listEl.innerHTML = matched
    .map(
      (p) => `
      <button type="button" class="dropdown-item" data-key="${esc(p.key)}">
        <span>${esc(isEn ? p.name_en : p.name_zh)}</span>
        <span class="dropdown-item-coord">${p.lat.toFixed(3)}, ${p.lon.toFixed(3)}</span>
      </button>`
    )
    .join("");

  listEl.querySelectorAll(".dropdown-item").forEach((btn) => {
    btn.addEventListener("mousedown", (e) => {
      e.preventDefault();
      const p = places.find((x) => x.key === btn.dataset.key);
      if (p) {
        clearAiFocus();
        const nm = isEn ? p.name_en : p.name_zh;
        document.getElementById("search-input").value = nm;
        document.getElementById("search-clear").classList.remove("hidden");
        document.getElementById("search-dropdown").classList.add("hidden");
        analyzeAndSelect(p.lat, p.lon, nm, true);
      }
    });
  });
}

async function handleSearchSubmit(raw) {
  const q = raw.trim();
  if (!q) return;
  const coordMatch = q.match(/^(-?\d+(?:\.\d+)?)\s*[,，\s]\s*(-?\d+(?:\.\d+)?)$/);
  if (coordMatch) {
    const a = Number(coordMatch[1]);
    const b = Number(coordMatch[2]);
    const lat = a < 90 ? a : b;
    const lon = a < 90 ? b : a;
    document.getElementById("search-dropdown").classList.add("hidden");
    analyzeAndSelect(lat, lon, `坐标 ${lat.toFixed(4)}, ${lon.toFixed(4)}`, true);
    return;
  }
  const places = getAllSearchPlaces();
  const lower = q.toLowerCase();
  const hit = places.find(
    (p) =>
      p.name_zh.toLowerCase().includes(lower) ||
      p.name_en.toLowerCase().includes(lower) ||
      (p.kw || "").toLowerCase().includes(lower)
  );
  if (hit) {
    document.getElementById("search-dropdown").classList.add("hidden");
    analyzeAndSelect(hit.lat, hit.lon, state.lang === "en" ? hit.name_en : hit.name_zh, true);
    return;
  }

  // Live bounded Nominatim fallback for any street or building inside HK Island pilot bounds
  try {
    const url = `https://nominatim.openstreetmap.org/search?format=json&limit=1&viewbox=114.148,22.290,114.188,22.270&bounded=1&q=${encodeURIComponent(q + " Hong Kong")}`;
    const resp = await fetch(url, { headers: { Accept: "application/json" } });
    const rows = await resp.json();
    if (Array.isArray(rows) && rows.length > 0) {
      const lat = Number(rows[0].lat);
      const lon = Number(rows[0].lon);
      const disp = (rows[0].display_name || q).split(",")[0].trim();
      document.getElementById("search-dropdown").classList.add("hidden");
      analyzeAndSelect(lat, lon, disp || q, true);
      return;
    }
  } catch (_) {}
  showToast(t("toastNotFound"));
}

function copyTextFallback(text) {
  const ta = document.createElement("textarea");
  ta.value = text;
  ta.style.position = "fixed";
  ta.style.opacity = "0";
  document.body.appendChild(ta);
  ta.select();
  try { document.execCommand("copy"); } catch (_) {}
  ta.remove();
}

function bindUI() {
  initDraggableOrbAndChat();
  document.getElementById("btn-collapse-panel").addEventListener("click", () => setPanelCollapsed(true));
  document.getElementById("btn-open-panel").addEventListener("click", () => setPanelCollapsed(false));

  // Bookmark / Save Site
  document.getElementById("btn-bookmark-site")?.addEventListener("click", () => {
    const idx = findBookmarkIndex(state.selectedLat, state.selectedLon);
    if (idx >= 0) {
      state.bookmarks.splice(idx, 1);
      saveBookmarksToStorage();
      updateBookmarkButtonUI();
      showToast(t("toastUnsaved"));
    } else {
      const z = state.activeSite?.zoning || {};
      const lbl =
        state.selectedLabel && state.selectedLabel !== "选定点位" && state.selectedLabel !== "Selected Point"
          ? state.selectedLabel
          : z.zone_label
            ? `${z.plan_no || ""} · ${z.zone_label}`
            : `${state.selectedLat.toFixed(4)}, ${state.selectedLon.toFixed(4)}`;
      state.bookmarks.unshift({
        lat: state.selectedLat,
        lon: state.selectedLon,
        bufferM: state.bufferM,
        zone_label: z.zone_label || "",
        plan_no: z.plan_no || "",
        label: lbl,
      });
      state.bookmarks = state.bookmarks.slice(0, 20);
      saveBookmarksToStorage();
      updateBookmarkButtonUI();
      showToast(t("toastSaved"));
    }
  });

  // One-click Shareable URL Copy (?lat=...&lon=...&r=...)
  document.getElementById("btn-share-site")?.addEventListener("click", async () => {
    const u = new URL(window.location.href);
    u.searchParams.set("lat", state.selectedLat.toFixed(5));
    u.searchParams.set("lon", state.selectedLon.toFixed(5));
    u.searchParams.set("r", String(state.bufferM));
    const shareUrl = u.toString();
    try {
      window.history.replaceState(null, "", u.pathname + u.search);
    } catch (_) {}
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(shareUrl);
      } else {
        copyTextFallback(shareUrl);
      }
    } catch (_) {
      copyTextFallback(shareUrl);
    }
    showToast(t("toastCopied"));
  });

  // EN / 中 Bilingual Toggle
  document.getElementById("btn-lang").addEventListener("click", () => {
    state.lang = state.lang === "zh" ? "en" : "zh";
    localStorage.setItem("plancheck_lang", state.lang);
    applyLanguage();
  });

  // Info popover
  const infoPop = document.getElementById("info-popover");
  document.getElementById("btn-info").addEventListener("click", (e) => {
    e.stopPropagation();
    infoPop.classList.toggle("hidden");
  });

  // Search box + dropdown
  const searchInput = document.getElementById("search-input");
  const searchClear = document.getElementById("search-clear");
  const searchDrop = document.getElementById("search-dropdown");

  searchInput.addEventListener("focus", () => {
    renderPresetDropdown(searchInput.value);
    searchDrop.classList.remove("hidden");
  });
  searchInput.addEventListener("input", () => {
    searchClear.classList.toggle("hidden", !searchInput.value);
    renderPresetDropdown(searchInput.value);
    searchDrop.classList.remove("hidden");
  });
  searchInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") handleSearchSubmit(searchInput.value);
    if (e.key === "Escape") searchDrop.classList.add("hidden");
  });
  searchClear.addEventListener("click", () => {
    searchInput.value = "";
    searchClear.classList.add("hidden");
    renderPresetDropdown("");
    searchInput.focus();
  });

  // Plan B: Architectural Drafting Radius Scale Bar
  document.querySelectorAll("#radius-rail .radius-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const nextR = Number(btn.dataset.radius);
      if (!nextR || nextR === state.bufferM) return;
      state.bufferM = nextR;
      document.querySelectorAll("#radius-rail .radius-btn").forEach((b) => {
        b.classList.toggle("active", Number(b.dataset.radius) === nextR);
      });
      // Immediate tactile morph of the map's radar ring before the API response returns
      if (state.selectedLat != null && state.selectedLon != null) {
        animateBufferRadius(nextR);
        analyzeAndSelect(state.selectedLat, state.selectedLon, state.selectedLabel, false);
      }
    });
  });

  // Zoom & 3D
  document.getElementById("btn-zoom-in").addEventListener("click", () => state.map?.zoomIn({ duration: 220 }));
  document.getElementById("btn-zoom-out").addEventListener("click", () => state.map?.zoomOut({ duration: 220 }));
  document.getElementById("btn-reset-view").addEventListener("click", () => {
    state.map?.flyTo({ center: DEFAULT_CENTER, zoom: DEFAULT_ZOOM, pitch: state.is3D ? 45 : 0, bearing: 0, duration: 600 });
  });
  document.getElementById("btn-toggle-3d").addEventListener("click", (e) => {
    state.is3D = !state.is3D;
    e.currentTarget.classList.toggle("active", state.is3D);
    if (state.map) {
      const opts = {
        pitch: state.is3D ? 50 : 0,
        bearing: state.is3D ? -16 : 0,
        duration: 620,
      };
      // Vector building tiles appear cleanly from z >= 15.2, so auto-zoom in smoothly when enabling 3D
      if (state.is3D && state.map.getZoom() < 15.3) {
        opts.zoom = 15.5;
        if (state.selectedLat != null && state.selectedLon != null) {
          opts.center = [state.selectedLon, state.selectedLat];
        }
      }
      state.map.easeTo(opts);
    }
    applyModeAndTheme();
  });

  // Legend collapse + Hover/Click Zone Isolation Filter
  const legendCard = document.getElementById("legend-card");
  document.getElementById("btn-toggle-legend").addEventListener("click", (e) => {
    const collapsed = legendCard.classList.toggle("collapsed");
    e.currentTarget.textContent = collapsed ? "+" : "−";
  });

  document.querySelectorAll("#legend-zone-grid .leg-filter").forEach((btn) => {
    const key = btn.dataset.zones || "";
    btn.title = state.lang === "en" ? "Hover to preview · Click to multi-select" : "悬停透视 · 点击可多选锁定";
    btn.addEventListener("mouseenter", () => {
      state.legendHoverKey = key;
      updateLegendFilterUI();
      applyOzpVisuals();
    });
    btn.addEventListener("mouseleave", () => {
      state.legendHoverKey = null;
      updateLegendFilterUI();
      applyOzpVisuals();
    });
    btn.addEventListener("click", () => {
      if (state.legendLockedKeys.has(key)) {
        state.legendLockedKeys.delete(key);
      } else {
        state.legendLockedKeys.add(key);
      }
      state.legendHoverKey = null;
      updateLegendFilterUI();
      applyOzpVisuals();
    });
  });

  document.getElementById("btn-clear-legend")?.addEventListener("click", () => {
    state.legendLockedKeys.clear();
    state.legendHoverKey = null;
    updateLegendFilterUI();
    applyOzpVisuals();
  });

  // Direct 3-mode theme switcher (图纸 / HUD / 卫星)
  document.querySelectorAll(".mode-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.basemap;
      if (target === state.mode) return;
      state.mode = target;
      applyModeAndTheme();
      updateSelectionGraphics();
    });
  });

  // Layer popover
  const layerPop = document.getElementById("layer-popover");
  document.getElementById("btn-layers").addEventListener("click", (e) => {
    e.stopPropagation();
    layerPop.classList.toggle("hidden");
  });

  document.addEventListener("click", (e) => {
    if (!e.target.closest("#layer-anchor")) layerPop.classList.add("hidden");
    if (!e.target.closest("#top-left-stack")) infoPop.classList.add("hidden");
    if (!e.target.closest("#search-wrap")) searchDrop.classList.add("hidden");
  });

  document.getElementById("toggle-ozp").addEventListener("change", (e) => {
    state.layerVis.ozp = e.target.checked;
    applyOverlayVisibility();
  });
  document.getElementById("toggle-hatch").addEventListener("change", (e) => {
    state.layerVis.hatch = e.target.checked;
    applyOverlayVisibility();
  });
  document.getElementById("toggle-slopes").addEventListener("change", (e) => {
    state.layerVis.slopes = e.target.checked;
    applyOverlayVisibility();
  });
  document.getElementById("toggle-heritage").addEventListener("change", (e) => {
    state.layerVis.heritage = e.target.checked;
    applyOverlayVisibility();
  });
  document.getElementById("toggle-labels").addEventListener("change", (e) => {
    state.layerVis.labels = e.target.checked;
    applyModeAndTheme();
  });

  // Copilot auto-grow textarea, wide toggle & context toggle (quick chips bound dynamically in renderWelcomeChips)
  const chatInput = document.getElementById("chat-input");
  chatInput.addEventListener("input", () => {
    chatInput.style.height = "auto";
    const nextH = Math.min(108, chatInput.scrollHeight);
    chatInput.style.height = `${nextH}px`;
    chatInput.style.overflowY = chatInput.scrollHeight > 108 ? "auto" : "hidden";
  });
  chatInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendChatQuery(chatInput.value);
    }
  });

  document.getElementById("chat-form").addEventListener("submit", (e) => {
    e.preventDefault();
    sendChatQuery(chatInput.value);
  });

  document.getElementById("btn-toggle-ctx").addEventListener("click", () => {
    if (state.multiFocusMode && state.agentFocus.length > 1) {
      clearAiFocus();
      return;
    }
    state.chatLinkSite = !state.chatLinkSite;
    updateChatContextBar();
  });

  document.getElementById("btn-expand-chat").addEventListener("click", (e) => {
    if (state.chatDocked) return;
    state.chatCustomSize = null;
    state.chatWide = !state.chatWide;
    const panel = document.getElementById("ai-chat-panel");
    panel.style.width = "";
    panel.style.height = "";
    panel.classList.toggle("wide", state.chatWide);
    e.currentTarget.textContent = state.chatWide ? "⤡" : "⤢";
    if (!state.chatManualPos) positionChatBesideOrb();
  });

  document.getElementById("btn-clear-chat").addEventListener("click", () => {
    state.chatHistory = [];
    clearAiFocus();
    const stream = document.getElementById("chat-stream");
    const welcome = document.getElementById("chat-welcome");
    Array.from(stream.children).forEach((el) => {
      if (el.id !== "chat-welcome") el.remove();
    });
    if (welcome) welcome.classList.remove("hidden");
  });
}

// ---------------------------------------------------------------------------
// Bootstrap
// ---------------------------------------------------------------------------

async function init() {
  bindUI();

  const [cfg, ozp, slopes, heritage, initialStyle] = await Promise.all([
    fetch("/api/config").then((r) => r.json()),
    fetch("/api/layers/ozp").then((r) => r.json()),
    fetch("/api/layers/slopes-points").then((r) => r.json()),
    fetch("/api/layers/heritage").then((r) => r.json()),
    fetchInitialVectorStyle(),
  ]);

  state.config = cfg;
  state.ozpData = ozp;
  state.slopesData = slopes;
  state.heritageData = heritage;

  document.getElementById("info-model-label").textContent = cfg.llm_ready ? cfg.llm_model : "Offline Template";
  applyLanguage();

  const map = new maplibregl.Map({
    container: "map",
    style: initialStyle,
    center: DEFAULT_CENTER,
    zoom: DEFAULT_ZOOM,
    minZoom: 11,
    maxZoom: 19,
    antialias: true,
    attributionControl: false,
  });
  state.map = map;

  // Compact attribution so it never overlaps the bottom-right basemap switcher
  map.addControl(new maplibregl.AttributionControl({ compact: true }), "bottom-right");

  // Classic metric drafting scale bar
  map.addControl(new maplibregl.ScaleControl({ maxWidth: 120, unit: "metric" }), "bottom-left");

  map.on("load", () => {
    mountAllLayers();
    const params = new URLSearchParams(window.location.search);
    const pLat = Number(params.get("lat"));
    const pLon = Number(params.get("lon"));
    const pR = Number(params.get("r"));
    if ([50, 100, 150, 200, 300].includes(pR)) {
      state.bufferM = pR;
      document.querySelectorAll("#radius-rail .radius-btn").forEach((b) => {
        b.classList.toggle("active", Number(b.dataset.radius) === pR);
      });
    }
    if (Number.isFinite(pLat) && Number.isFinite(pLon) && pLat > 22.25 && pLat < 22.31 && pLon > 114.13 && pLon < 114.21) {
      const sharedLbl = state.lang === "en" ? "Shared Site" : "分享点位";
      analyzeAndSelect(pLat, pLon, sharedLbl, true);
      return;
    }
    const wcPreset = (state.config?.presets || []).find((p) => p.key === "wanchai_core");
    const initLabel = wcPreset
      ? state.lang === "en"
        ? wcPreset.name_en
        : wcPreset.name_zh
      : state.lang === "en"
        ? "Wan Chai Core Mixed-Use"
        : "湾仔核心混合区（皇后大道东）";
    analyzeAndSelect(22.2755, 114.1725, initLabel, false);
  });

  // Hover highlight & bilingual crisp tooltip (Slopes -> Heritage -> OZP)
  const tooltip = document.getElementById("hover-tooltip");
  map.on("mousemove", (e) => {
    const isEn = state.lang === "en";
    const slopeLayers = ["active-slopes-cat1", "active-slopes-other", "slopes-cat1", "slopes-other"].filter((id) =>
      map.getLayer(id)
    );
    const slopeFeats = slopeLayers.length ? map.queryRenderedFeatures(e.point, { layers: slopeLayers }) : [];
    const herFeats = map.getLayer("heritage-fill")
      ? map.queryRenderedFeatures(e.point, { layers: ["heritage-fill"] })
      : [];
    const ozpFeats = map.getLayer("ozp-fill")
      ? map.queryRenderedFeatures(e.point, { layers: ["ozp-fill"] })
      : [];

    if (ozpFeats.length > 0) {
      const f = ozpFeats[0];
      if (state.hoveredOzpId !== null && state.hoveredOzpId !== f.id) {
        map.setFeatureState({ source: "ozp", id: state.hoveredOzpId }, { hover: false });
      }
      state.hoveredOzpId = f.id;
      map.setFeatureState({ source: "ozp", id: f.id }, { hover: true });
    } else if (state.hoveredOzpId !== null) {
      map.setFeatureState({ source: "ozp", id: state.hoveredOzpId }, { hover: false });
      state.hoveredOzpId = null;
    }

    if (slopeFeats.length > 0) {
      map.getCanvas().style.cursor = "pointer";
      const sp = slopeFeats[0].properties || {};
      const isCat1 = String(sp.c) === "1";
      const mark = isCat1
        ? `<span class="tt-code" style="color:var(--alert);">${isEn ? "▲ Cat.1 Slope" : "▲ 1类斜坡"}</span>`
        : `<span class="tt-code">${isEn ? "● Slope" : "● 注册斜坡"}</span>`;
      const htTxt = sp.h != null ? ` · ${isEn ? "H" : "高"} ${sp.h}m` : "";
      const distTxt = sp.d != null ? ` · ${isEn ? "" : "距 "}${sp.d}m` : "";
      tooltip.innerHTML = `${mark}${esc(sp.n)}${htTxt}${distTxt}`;
      tooltip.style.left = `${e.originalEvent.clientX}px`;
      tooltip.style.top = `${e.originalEvent.clientY - 10}px`;
      tooltip.classList.remove("hidden");
    } else if (herFeats.length > 0) {
      map.getCanvas().style.cursor = "pointer";
      const hm = herFeats[0].properties || {};
      const hName = isEn ? (hm.NAME || hm.NAME_TC) : hm.NAME_TC;
      tooltip.innerHTML = `<span class="tt-code">${isEn ? "□ Monument" : "□ 法定古迹"}</span>${esc(hName)} (${esc(hm.DEC_YEAR || "-")})`;
      tooltip.style.left = `${e.originalEvent.clientX}px`;
      tooltip.style.top = `${e.originalEvent.clientY - 10}px`;
      tooltip.classList.remove("hidden");
    } else if (ozpFeats.length > 0) {
      map.getCanvas().style.cursor = "pointer";
      const pr = ozpFeats[0].properties || {};
      const zDesc = isEn ? (pr.DESC_ENG || pr.DESC_CHT) : pr.DESC_CHT;
      tooltip.innerHTML = `<span class="tt-code">${esc(pr.ZONE_LABEL)}</span>${esc(zDesc)} · ${esc(pr.PLAN_NO)}`;
      tooltip.style.left = `${e.originalEvent.clientX}px`;
      tooltip.style.top = `${e.originalEvent.clientY - 10}px`;
      tooltip.classList.remove("hidden");
    } else {
      map.getCanvas().style.cursor = "";
      tooltip.classList.add("hidden");
    }
  });

  map.getCanvas().addEventListener("mouseleave", () => {
    tooltip.classList.add("hidden");
    if (state.hoveredOzpId !== null) {
      map.setFeatureState({ source: "ozp", id: state.hoveredOzpId }, { hover: false });
      state.hoveredOzpId = null;
    }
  });

  map.on("click", (e) => {
    const { lng, lat } = e.lngLat;
    state.multiFocusMode = false;
    state.activePinIdx = -1;
    analyzeAndSelect(lat, lng, "选定点位", false);
  });
}

init();
