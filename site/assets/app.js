/* Microphone Array Signal Processing — Core Interactive Runtime
 * Exports:
 *   window.MaspSafe = { escHtml, fmtRich }
 *   window.MaspSite = {
 *     lang, isResearch, assetBase, siteRootPrefix, repoRootBase, t, onMathReady, typesetSerial,
 *     ensureVisibleForTarget, loadScriptOnce, toast, openSourceDrawer,
 *     resolveSiteHref, getTrackMode, setTrackMode
 *   }
 * Strictly avoids dynamic <h1>-<h6> creation and inline event handlers.
 */
(function () {
  "use strict";

  /* ==================== 1. Safe HTML / Rich Text Helpers ==================== */
  function escHtml(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  /**
   * Two-stage placeholder formatter:
   *  Stage 1: extract ``double`` and `single` backtick spans, escape their content, hold as placeholders.
   *  Stage 2: escape ALL remaining text (preserving `<0`, `<T>`, `a<b`, etc.), convert **bold** and *em*,
   *           then restore placeholders. Guarantees zero bare backticks and zero swallowed angle brackets.
   */
  function fmtRich(s) {
    var tokens = [];
    function hold(html) {
      var key = "\u0000M" + tokens.length + "\u0000";
      tokens.push(html);
      return key;
    }
    var out = String(s == null ? "" : s)
      .replace(/``((?:[^`]|`(?!`))+?)``/g, function (_, code) {
        return hold("<code>" + escHtml(code.trim()) + "</code>");
      })
      .replace(/`([^`\n]+)`/g, function (_, code) {
        return hold("<code>" + escHtml(code) + "</code>");
      });
    out = escHtml(out)
      .replace(/\*\*((?:[^*]|\*(?!\*))+)\*\*/g, "<strong>$1</strong>")
      .replace(/(^|[\s(（【「])\*([^*\n]+?)\*(?=[\s.,;:!?)）】」，。；：]|$)/g, "$1<em>$2</em>");
    while (/\u0000M\d+\u0000/.test(out)) {
      out = out.replace(/\u0000M(\d+)\u0000/g, function (_, idx) {
        return tokens[Number(idx)] || "";
      });
    }
    return out;
  }

  window.MaspSafe = { escHtml: escHtml, fmtRich: fmtRich };

  /* ==================== 2. Environment, i18n & Script Loader ==================== */
  var lang = /^en(?:-|$)/i.test(document.documentElement.lang || "") ? "en" : "zh";
  var isResearch = /\/research\/(?:[^/]*\.html)?$/i.test(location.pathname);

  function resolveAssetBase() {
    var raw = "";
    var rootEl = document.documentElement;
    if (rootEl && typeof rootEl.getAttribute === "function") {
      raw = rootEl.getAttribute("data-asset-prefix") || "";
    }
    if (!raw && document.body && typeof document.body.getAttribute === "function") {
      raw = document.body.getAttribute("data-asset-prefix") || "";
    }
    raw = String(raw || "").trim();
    if (raw) {
      return raw.charAt(raw.length - 1) === "/" ? raw : (raw + "/");
    }
    return isResearch ? "../assets/" : "assets/";
  }

  var assetBase = resolveAssetBase();
  var siteRootPrefix = assetBase.replace(/assets\/$/, "");
  var repoRootBase = siteRootPrefix + "../";

  var FALLBACK_I18N = {
    zh: {
      "search.open": "全站检索",
      "toc.title": "本页目录",
      "toc.progress": "阅读进度 {pct}%",
      "track.label": "阅读轨道",
      "track.core": "速览主干",
      "track.standard": "标准完整",
      "track.full": "深度研究",
      "track.stub.advanced": "进阶推导与工程细节已收起（{tier}）· 点击展开",
      "track.stub.deep": "深度数学与边界专题已收起（{tier}）· 点击展开",
      "conv.btn": "符号约定",
      "sidebar.hide": "收起侧栏",
      "sidebar.show": "展开侧栏",
      "sidebar.vol.foundations": "第一卷 · 入门与基础",
      "sidebar.vol.core": "第二卷 · 核心算法",
      "sidebar.vol.engineering": "第三卷 · 工程与专题",
      "sidebar.vol.appendices": "附录与速查",
      "sidebar.vol.resources": "配套资源与题解",
      "ex.show_solution": "展开参考答案",
      "ex.hide_solution": "收起参考答案",
      "ex.expand_all": "全部展开解答",
      "ex.collapse_all": "全部收起解答",
      "ex.progress": "本章练习进度：{done} / {total}",
      "ex.mark_done": "标记已掌握",
      "ex.marked_done": "已掌握 ✓",
      "code.copy": "复制",
      "code.copied": "已复制",
      "code.copy_fail": "复制受限，请手动选中复制",
      "code.view_source": "查看源码",
      "source.title": "仓库源码查看器",
      "source.loading": "正在读取仓库源码…",
      "source.open_github": "在 GitHub 打开 ↗",
      "source.file_fallback": "当前以 file:// 打开，浏览器禁止本地读取源码。请运行 python3 scripts/serve_site.py 预览，或点击在 GitHub 打开。",
      "source.fetch_fail": "未能读取本地源码文件（{status}），请点击在 GitHub 打开。",
      "lightbox.close": "关闭",
      "lightbox.prev": "上一张",
      "lightbox.next": "下一张",
      "lightbox.zoom_in": "放大",
      "lightbox.zoom_out": "缩小",
      "lightbox.reset": "重置缩放",
      "lightbox.open_raw": "新窗口原图 ↗",
      "lab.expand": "在本页展开 4 麦交互实验室",
      "lab.collapse": "收起交互实验室",
      "lab.open_tab": "新窗口打开实验室 ↗"
    },
    en: {
      "search.open": "Search",
      "toc.title": "On this page",
      "toc.progress": "Progress {pct}%",
      "track.label": "Reading Track",
      "track.core": "Quick Core",
      "track.standard": "Standard",
      "track.full": "Deep Dive",
      "track.stub.advanced": "Advanced derivation collapsed ({tier}) · Click to expand",
      "track.stub.deep": "Deep-dive math & boundary topic collapsed ({tier}) · Click to expand",
      "conv.btn": "Conventions",
      "sidebar.hide": "Hide Sidebar",
      "sidebar.show": "Show Sidebar",
      "sidebar.vol.foundations": "Vol. I · Foundations",
      "sidebar.vol.core": "Vol. II · Core Algorithms",
      "sidebar.vol.engineering": "Vol. III · Engineering & Topics",
      "sidebar.vol.appendices": "Appendices & Reference",
      "sidebar.vol.resources": "Resources & Solutions",
      "ex.show_solution": "Show Solution",
      "ex.hide_solution": "Hide Solution",
      "ex.expand_all": "Expand All Solutions",
      "ex.collapse_all": "Collapse All Solutions",
      "ex.progress": "Chapter exercises completed: {done} / {total}",
      "ex.mark_done": "Mark done",
      "ex.marked_done": "Done ✓",
      "code.copy": "Copy",
      "code.copied": "Copied",
      "code.copy_fail": "Copy unavailable; select text manually",
      "code.view_source": "View Source",
      "source.title": "Repository Source Viewer",
      "source.loading": "Loading repository source…",
      "source.open_github": "Open on GitHub ↗",
      "source.file_fallback": "Opened over file://; local source fetch is blocked. Run python3 scripts/serve_site.py or open on GitHub.",
      "source.fetch_fail": "Could not load local source ({status}); open on GitHub instead.",
      "lightbox.close": "Close",
      "lightbox.prev": "Previous",
      "lightbox.next": "Next",
      "lightbox.zoom_in": "Zoom in",
      "lightbox.zoom_out": "Zoom out",
      "lightbox.reset": "Reset zoom",
      "lightbox.open_raw": "Open full PNG ↗",
      "lab.expand": "Open 4-Mic Interactive Lab",
      "lab.collapse": "Collapse Interactive Lab",
      "lab.open_tab": "Open Lab in New Tab ↗"
    }
  };

  function lookupNested(obj, dottedKey) {
    if (!obj || typeof obj !== "object") return undefined;
    if (typeof obj[dottedKey] === "string") return obj[dottedKey];
    var parts = String(dottedKey).split(".");
    var cur = obj;
    for (var i = 0; i < parts.length; i++) {
      if (cur && typeof cur === "object" && Object.prototype.hasOwnProperty.call(cur, parts[i])) {
        cur = cur[parts[i]];
      } else {
        return undefined;
      }
    }
    return typeof cur === "string" ? cur : undefined;
  }

  function t(key, vars) {
    var dict = window.__MASP_I18N__ || {};
    var fb = FALLBACK_I18N[lang] || FALLBACK_I18N.zh;
    var found = lookupNested(dict, key);
    var str = typeof found === "string" ? found : (typeof fb[key] === "string" ? fb[key] : key);
    if (vars && typeof vars === "object") {
      str = str.replace(/\{([a-zA-Z0-9_]+)\}/g, function (m, k) {
        return Object.prototype.hasOwnProperty.call(vars, k) ? String(vars[k]) : m;
      });
    }
    return str;
  }

  function resolveSiteHref(siteRelUrl) {
    if (!siteRelUrl) return "#";
    if (/^(?:https?:|mailto:|data:|#|\/)/i.test(siteRelUrl)) return siteRelUrl;
    var clean = String(siteRelUrl).replace(/^\.\//, "");
    if (!siteRootPrefix) return clean;
    if (isResearch && siteRootPrefix === "../" && clean.indexOf("research/") === 0) {
      return clean.slice("research/".length);
    }
    return siteRootPrefix + clean;
  }

  var loadedScripts = Object.create(null);
  function loadScriptOnce(src) {
    if (loadedScripts[src]) return loadedScripts[src];
    loadedScripts[src] = new Promise(function (resolve, reject) {
      var s = document.createElement("script");
      s.src = src;
      s.async = true;
      s.onload = function () { resolve(src); };
      s.onerror = function () {
        delete loadedScripts[src];
        reject(new Error("Failed to load script: " + src));
      };
      document.head.appendChild(s);
    });
    return loadedScripts[src];
  }

  /* ==================== 3. Toast & Clipboard ==================== */
  var toastEl = null;
  var toastTimer = null;
  function toast(msg) {
    if (!toastEl) {
      toastEl = document.createElement("div");
      toastEl.className = "masp-toast";
      toastEl.setAttribute("role", "status");
      toastEl.setAttribute("aria-live", "polite");
      document.body.appendChild(toastEl);
    }
    toastEl.textContent = String(msg || "");
    toastEl.classList.add("is-show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
      toastEl.classList.remove("is-show");
    }, 2200);
  }

  function copyText(text, onOk) {
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(function () {
        if (onOk) onOk(); else toast(t("code.copied"));
      }).catch(function () { fallbackCopy(text, onOk); });
    } else {
      fallbackCopy(text, onOk);
    }
  }

  function fallbackCopy(text, onOk) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.focus();
    ta.select();
    var ok = false;
    try { ok = document.execCommand("copy"); } catch (_) { ok = false; }
    document.body.removeChild(ta);
    if (ok) { if (onOk) onOk(); else toast(t("code.copied")); }
    else toast(t("code.copy_fail"));
  }

  /* ==================== 4. MathJax & Layout Ready Hook ==================== */
  var mathReadyDone = false;
  var mathCallbacks = [];
  function fireMathReady() {
    if (mathReadyDone) return;
    mathReadyDone = true;
    var list = mathCallbacks.slice();
    mathCallbacks.length = 0;
    for (var i = 0; i < list.length; i++) {
      try { list[i](); } catch (err) { if (window.console) console.error(err); }
    }
  }

  function scheduleMathReadyWatch() {
    var finished = false;
    function done() {
      if (finished) return;
      finished = true;
      setTimeout(fireMathReady, 40);
    }
    if (window.ArrayTutorialLayout && window.ArrayTutorialLayout.lastRun) {
      done();
      return;
    }
    if (window.MathJax && window.MathJax.startup && window.MathJax.startup.promise) {
      window.MathJax.startup.promise.then(done, done);
    }
    window.addEventListener("load", function () {
      if (window.MathJax && window.MathJax.startup && window.MathJax.startup.promise) {
        window.MathJax.startup.promise.then(done, done);
      } else {
        setTimeout(done, 250);
      }
    });
    // Guarantee trigger even if MathJax CDN is offline or blocked
    setTimeout(done, 3200);
  }

  function onMathReady(cb) {
    if (typeof cb !== "function") return;
    if (mathReadyDone) {
      setTimeout(cb, 0);
    } else {
      mathCallbacks.push(cb);
    }
  }

  /* Module-level single-chain MathJax serial typeset queue: never invokes
   * MathJax.typesetPromise concurrently, preventing MathJax v3 race crashes. */
  var mathTypesetQueue = Promise.resolve();

  function normalizeTypesetTargets(elements) {
    if (elements == null) return null;
    var raw = (Array.isArray(elements) || (typeof elements.length === "number" && typeof elements !== "string" && !elements.nodeType))
      ? Array.prototype.slice.call(elements)
      : [elements];
    var out = [];
    for (var i = 0; i < raw.length; i++) {
      var node = raw[i];
      if (node && node.nodeType === 1 && node.isConnected !== false && out.indexOf(node) === -1) {
        out.push(node);
      }
    }
    return out;
  }

  function typesetSerial(elements) {
    var hasExplicit = arguments.length > 0 && elements != null;
    var targets = hasExplicit ? normalizeTypesetTargets(elements) : null;
    if (hasExplicit && (!targets || !targets.length)) {
      return mathTypesetQueue;
    }
    mathTypesetQueue = mathTypesetQueue.then(function () {
      var mj = window.MathJax;
      if (!mj || typeof mj.typesetPromise !== "function") return;
      var ready = (mj.startup && mj.startup.promise && typeof mj.startup.promise.then === "function")
        ? mj.startup.promise.catch(function () {})
        : Promise.resolve();
      return ready.then(function () {
        if (!window.MathJax || typeof window.MathJax.typesetPromise !== "function") return;
        return targets ? window.MathJax.typesetPromise(targets) : window.MathJax.typesetPromise();
      });
    }).catch(function (err) {
      if (window.console) console.error(err);
    });
    return mathTypesetQueue;
  }

  var detailsToggleBound = false;
  function bindDetailsMathTypeset() {
    if (detailsToggleBound) return;
    detailsToggleBound = true;
    // Note: native <details> toggle does not bubble, so capture phase is required.
    document.addEventListener("toggle", function (ev) {
      var det = ev.target;
      if (!det || det.tagName !== "DETAILS" || !det.open) return;
      if (det.classList && det.classList.contains("masp-side-vol")) return;
      typesetSerial([det]);
    }, true);
  }

  /* ==================== 5. Storage Helpers ==================== */
  function readStorage(key, fallback) {
    try {
      var v = localStorage.getItem(key);
      return v == null ? fallback : v;
    } catch (_) {
      return fallback;
    }
  }
  function writeStorage(key, value) {
    try { localStorage.setItem(key, value); } catch (_) {}
  }

  /* ==================== 6. Dual-Track Three-State System ==================== */
  var TRACK_KEY = "masp_track_mode_v1";
  var DEFAULT_TRACK_MODE = "standard";

  function normalizeTrackMode(value) {
    var m = String(value == null ? "" : value).trim().toLowerCase();
    return (m === "core" || m === "standard" || m === "full") ? m : "";
  }

  function resolveInitialTrackMode() {
    try {
      var sp = new URLSearchParams(window.location.search || "");
      var fromUrl = normalizeTrackMode(sp.get("track"));
      if (fromUrl) return fromUrl;
    } catch (_) {}
    var fromStorage = normalizeTrackMode(readStorage(TRACK_KEY, ""));
    if (fromStorage) return fromStorage;
    return DEFAULT_TRACK_MODE;
  }

  var currentTrackMode = resolveInitialTrackMode();
  var trackRegions = []; // { tier, nodes, stub, manuallyOpen }

  var TRACK_BADGE_STRIP_RE = /^\s*\[★{1,3}[^\]]*\]\s*/;

  var TEX_SYMBOL_MAP = {
    alpha: "α", beta: "β", gamma: "γ", delta: "δ", epsilon: "ε", varepsilon: "ε",
    zeta: "ζ", eta: "η", theta: "θ", vartheta: "ϑ", iota: "ι", kappa: "κ",
    lambda: "λ", mu: "μ", nu: "ν", xi: "ξ", pi: "π", rho: "ρ", sigma: "σ",
    tau: "τ", upsilon: "υ", phi: "φ", varphi: "φ", chi: "χ", psi: "ψ", omega: "ω",
    Gamma: "Γ", Delta: "Δ", Theta: "Θ", Lambda: "Λ", Xi: "Ξ", Pi: "Π",
    Sigma: "Σ", Phi: "Φ", Psi: "Ψ", Omega: "Ω",
    times: "×", cdot: "·", cdots: "…", ldots: "…", dots: "…", pm: "±", mp: "∓",
    lt: "<", gt: ">", le: "≤", leq: "≤", ge: "≥", geq: "≥", ne: "≠", neq: "≠",
    approx: "≈", equiv: "≡", triangleq: "≜", cong: "≅", propto: "∝",
    ll: "≪", gg: "≫", succ: "≻", prec: "≺",
    "in": "∈", notin: "∉", subset: "⊂", subseteq: "⊆", cup: "∪", cap: "∩",
    to: "→", rightarrow: "→", longrightarrow: "→", leftarrow: "←", mapsto: "↦",
    implies: "⇒", iff: "⇔", Longleftrightarrow: "⇔",
    infty: "∞", partial: "∂", nabla: "∇", sum: "∑", prod: "∏", "int": "∫",
    ell: "ℓ", prime: "′", circ: "°", star: "★", ast: "*",
    otimes: "⊗", odot: "⊙", oplus: "⊕", diamond: "◇", top: "ᵀ",
    mid: "|", lvert: "|", rvert: "|",
    max: "max", min: "min", arg: "arg", det: "det", exp: "exp",
    ln: "ln", log: "log", sin: "sin", cos: "cos", tan: "tan",
    lim: "lim", inf: "inf", sup: "sup", tr: "tr", diag: "diag", rank: "rank"
  };

  function texExprToPlain(expr) {
    var s = String(expr || "");
    if (!s.trim()) return "";
    // Drop multi-line environments / matrices rather than leaking raw TeX into stub labels
    if (/\\begin\s*\{/.test(s)) return "";
    s = s.replace(/\\(?:tag|label)\s*\{[^{}]*\}/g, " ");
    s = s.replace(/\\(?:left|right|bigl|bigr|Bigl|Bigr|biggl|biggr|Biggl|Biggr|big|Big|bigg|Bigg|displaystyle|textstyle|scriptstyle|limits|nolimits)\b/g, " ");
    s = s.replace(/\\\|/g, "‖");
    s = s.replace(/\\\{/g, "\uE001").replace(/\\\}/g, "\uE002");
    s = s.replace(/\\([%&_#])/g, "$1");
    s = s.replace(/\\\$/g, "");
    s = s.replace(/\\\\/g, " ");
    s = s.replace(/\\(?:qquad|quad|enspace|thickspace|medspace|thinspace)\b/g, " ");
    s = s.replace(/\\[,;:! ]/g, " ");

    var simpleAtomRe = /^(?:[A-Za-z0-9_]+|\\[A-Za-z]+)$/;
    for (var fp = 0; fp < 2; fp++) {
      s = s.replace(/\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}/g, function (_, num, den) {
        var n = num.trim();
        var d = den.trim();
        var nOut = simpleAtomRe.test(n) ? n : "(" + n + ")";
        var dOut = simpleAtomRe.test(d) ? d : "(" + d + ")";
        return " " + nOut + "/" + dOut + " ";
      });
    }

    for (var sp = 0; sp < 2; sp++) {
      s = s.replace(/\\sqrt(?:\[[^\]]*\])?\s*\{([^{}]*)\}/g, function (_, inner) {
        var tInner = inner.trim();
        if (/^[A-Za-z0-9]$/.test(tInner)) return "√" + tInner;
        return "√(" + tInner + ")";
      });
    }

    s = s.replace(/\\underset\s*\{[^{}]*\}\s*\{([^{}]*)\}/g, " $1 ");

    var wrapBraceRe = /\\(?:mathrm|mathbf|mathit|mathsf|mathtt|mathbb|mathcal|mathfrak|boldsymbol|bm|text|textbf|textit|textrm|operatorname|vec|hat|bar|tilde|overline|underline|widebar|widehat|widetilde)\s*\{([^{}]*)\}/g;
    var wrapSingleRe = /\\(?:mathrm|mathbf|mathit|mathsf|mathtt|mathbb|mathcal|mathfrak|boldsymbol|bm|vec|hat|bar|tilde)\s+([A-Za-z0-9]|\\[A-Za-z]+)/g;
    for (var wp = 0; wp < 3; wp++) {
      s = s.replace(wrapBraceRe, function (_, inner) { return " " + inner; });
      s = s.replace(wrapSingleRe, function (_, tok) { return " " + tok; });
    }

    s = s.replace(/\\([A-Za-z]+)/g, function (_, name) {
      if (Object.prototype.hasOwnProperty.call(TEX_SYMBOL_MAP, name)) {
        return " " + TEX_SYMBOL_MAP[name] + " ";
      }
      return " ";
    });

    s = s.replace(/\\/g, "");

    for (var bp = 0; bp < 3; bp++) {
      s = s.replace(/_\s*\{([^{}]*)\}/g, function (_, sub) {
        return "_" + sub.replace(/\s+/g, "");
      });
      s = s.replace(/\^\s*\{([^{}]*)\}/g, function (_, sup) {
        return "^" + sup.replace(/\s+/g, "");
      });
      s = s.replace(/\{([^{}]*)\}/g, "$1");
    }
    s = s.replace(/[{}]/g, "");
    s = s.replace(/\uE001/g, "{").replace(/\uE002/g, "}");

    s = s.replace(/\s+/g, " ").trim();
    s = s.replace(/\s*([_^])\s*/g, "$1");
    s = s.replace(/\(\s+/g, "(").replace(/\s+\)/g, ")");
    s = s.replace(/\[\s+/g, "[").replace(/\s+\]/g, "]");
    s = s.replace(/\s+([,;:.!?])/g, "$1");
    s = s.replace(/√\(\s*([^()]+?)\s*\)/g, "√($1)");
    s = s.replace(/\s*([=<>≤≥≠≈≡∈→←⇒⇔])\s*/g, " $1 ");
    s = s.replace(/\s*\/\s*/g, "/");
    s = s.replace(/([A-Za-z0-9])\s*-\s*([A-Za-z0-9])/g, "$1-$2");
    s = s.replace(/([A-Za-z0-9])\s+([×°′ᵀ])/g, "$1$2");
    s = s.replace(/([A-Za-z0-9])\s+\(/g, "$1(");
    s = s.replace(/\s+/g, " ").trim();
    return s;
  }

  function sanitizeTrackStubText(raw) {
    var s = String(raw || "");
    // 1. Remove display math blocks ($$...$$ and \[...\])
    s = s.replace(/\$\$[\s\S]*?\$\$/g, " ");
    s = s.replace(/\\\[[\s\S]*?\\\]/g, " ");
    // 2. Convert inline math ($...$ and \(...\)) to readable plain text
    s = s.replace(/\$([^$\n]+?)\$/g, function (_, inner) {
      return texExprToPlain(inner);
    });
    s = s.replace(/\\\(([\s\S]*?)\\\)/g, function (_, inner) {
      return texExprToPlain(inner);
    });
    // 3. Safety net: never leak unclosed $, stray TeX delimiters, or \cmd sequences
    if (/[\$\\]/.test(s)) {
      s = s.replace(/\$\$/g, " ");
      s = s.replace(/\$([^$\n]*)$/g, function (_, tail) {
        return texExprToPlain(tail);
      });
      s = s.replace(/\\\(([\s\S]*)$/g, function (_, tail) {
        return texExprToPlain(tail);
      });
      s = s.replace(/\\\[[\s\S]*$/g, " ");
      s = s.replace(/\$/g, "");
      s = s.replace(/\\(?:left|right|bigl|bigr|vec|mathbf|mathrm|mathbb|mathcal|operatorname|sqrt|frac|dfrac|text|begin|end)\b/g, " ");
      s = s.replace(/\\([A-Za-z]+)/g, function (_, name) {
        return Object.prototype.hasOwnProperty.call(TEX_SYMBOL_MAP, name) ? TEX_SYMBOL_MAP[name] : "";
      });
      s = s.replace(/[\\{}]/g, "");
    }
    s = s.replace(/\s+/g, " ").trim();
    s = s.replace(/\s+([，。、；：！？）】」』,.!?;:])/g, "$1");
    s = s.replace(/([（【「『])\s+/g, "$1");
    s = s.replace(/\(\s+/g, "(").replace(/\s+\)/g, ")");
    s = s.replace(/\(\s*\)|（\s*）/g, "");
    s = s.replace(/\s+/g, " ").trim();
    return s;
  }

  function truncateTrackStubTitle(text, fromStrong) {
    var s = String(text || "").trim();
    if (!s) return "";
    var hasCjk = /[\u4e00-\u9fff]/.test(s);
    var maxLen = hasCjk ? (fromStrong ? 40 : 34) : (fromStrong ? 80 : 68);
    if (s.length <= maxLen) return s;

    var cut = s.slice(0, maxLen);

    // Prefer complete sentence boundary when available
    var sentEnd = -1;
    var sentRe = /[。！？.?!](?=\s|$|[（(])/g;
    var m;
    while ((m = sentRe.exec(cut)) !== null) {
      if (m.index >= Math.floor(maxLen * 0.42)) {
        sentEnd = m.index + 1;
      }
    }
    if (sentEnd !== -1) {
      return cut.slice(0, sentEnd).trim();
    }

    // Otherwise prefer clause boundary
    var clauseCut = -1;
    var clauseRe = /[，、；：,:;（(]/g;
    while ((m = clauseRe.exec(cut)) !== null) {
      if (m.index >= Math.floor(maxLen * 0.45)) {
        clauseCut = m.index;
      }
    }
    if (clauseCut !== -1) {
      cut = cut.slice(0, clauseCut);
    } else if (!hasCjk || /[A-Za-z0-9_-]$/.test(cut)) {
      if (/[A-Za-z0-9_-]/.test(s.charAt(maxLen))) {
        var lastSp = cut.lastIndexOf(" ");
        if (lastSp >= Math.floor(maxLen * 0.45)) {
          cut = cut.slice(0, lastSp);
        }
      }
    }

    // Close or drop dangling unbalanced brackets/quotes
    var pairs = [["(", ")"], ["（", "）"], ["“", "”"], ["「", "」"]];
    for (var p = 0; p < pairs.length; p++) {
      var openCh = pairs[p][0];
      var closeCh = pairs[p][1];
      var opens = cut.split(openCh).length - 1;
      var closes = cut.split(closeCh).length - 1;
      if (opens > closes) {
        var idx = cut.lastIndexOf(openCh);
        if (idx >= 6) cut = cut.slice(0, idx);
      }
    }

    // Trim trailing punctuation and dangling connectors
    cut = cut.replace(/[\s，、；：,:;\-–—/+=]+$/g, "");
    if (hasCjk) {
      cut = cut.replace(/(?:以及|或者|并且|其中|关于|对于|通过|的|与|和|及|或|在|对|将|把|由|为|于)$/g, "");
    } else {
      cut = cut.replace(/\b(?:a|an|the|of|in|on|at|to|for|with|by|from|as|and|or|is|are|was|were|that|which|where|into|inside|over|under|about|between|through)\s*$/i, "");
    }
    cut = cut.replace(/[\s，、；：,:;\-–—/+=]+$/g, "").trim();
    return cut ? cut + "…" : "";
  }

  function readStubNodeText(node) {
    if (!node) return "";
    if (typeof node.querySelector === "function" && typeof node.cloneNode === "function" && node.querySelector("mjx-container")) {
      var clone = node.cloneNode(true);
      var assistive = clone.querySelectorAll("mjx-assistive-mml");
      for (var i = 0; i < assistive.length; i++) {
        if (assistive[i].parentNode) assistive[i].parentNode.removeChild(assistive[i]);
      }
      return clone.textContent || "";
    }
    return node.textContent || "";
  }

  function extractTrackStubTitle(el) {
    if (!el) return "";
    if (/^H[2-4]$/i.test(el.tagName || "")) {
      return sanitizeTrackStubText(readStubNodeText(el));
    }
    var candidate = "";
    var fromStrong = false;
    var strongs = typeof el.querySelectorAll === "function" ? el.querySelectorAll("strong") : [];
    for (var s = 0; s < strongs.length; s++) {
      var st = readStubNodeText(strongs[s]).replace(TRACK_BADGE_STRIP_RE, "").trim();
      st = sanitizeTrackStubText(st).replace(/[：:]\s*$/, "").trim();
      if (st) {
        candidate = st;
        fromStrong = true;
        break;
      }
    }
    if (!candidate) {
      var raw = sanitizeTrackStubText(readStubNodeText(el).replace(TRACK_BADGE_STRIP_RE, ""));
      var colonMax = /[\u4e00-\u9fff]/.test(raw) ? 40 : 64;
      var colonIdx = raw.search(/[：:]/);
      if (colonIdx >= 3 && colonIdx <= colonMax) {
        candidate = raw.slice(0, colonIdx).trim();
      } else {
        candidate = raw;
      }
    }
    return truncateTrackStubTitle(candidate, fromStrong);
  }

  function isTrackFlowBoundary(node, groupId) {
    if (!node) return true;
    if (/^H[1-4]$/.test(node.tagName)) return true;
    if (node.tagName === "HR" || node.tagName === "FOOTER") return true;
    if (node.classList.contains("pn") || node.classList.contains("masp-ex-toolbar") ||
        node.classList.contains("tutorial-exercise-lead") || node.classList.contains("tutorial-exercise-heading") ||
        node.classList.contains("tutorial-worked-heading") || node.classList.contains("masp-ab-deck") ||
        node.classList.contains("masp-lab-card")) {
      return true;
    }
    if (node.hasAttribute("data-track-tier")) {
      var nodeGroup = node.getAttribute("data-track-group") || "";
      if (!groupId || nodeGroup !== groupId) return true;
    }
    if (node.classList.contains("anchor-alias") || node.classList.contains("exercise-alias")) {
      var next = node.nextElementSibling;
      while (next && (next.classList.contains("anchor-alias") || next.classList.contains("exercise-alias"))) {
        next = next.nextElementSibling;
      }
      if (!next || /^H[1-4]$/.test(next.tagName) || next.classList.contains("tutorial-exercise-lead") || next.hasAttribute("data-track-tier")) {
        return true;
      }
    }
    if (node.tagName === "P") {
      var exAnchors = node.querySelectorAll('a[id]:not([href])');
      for (var k = 0; k < exAnchors.length; k++) {
        if (/^e\d{2}-\d{2}$/i.test(exAnchors[k].id)) return true;
      }
      var leadTxt = (node.textContent || "").trim();
      if (/^\[★(?![★])/.test(leadTxt)) return true;
    }
    if (node.querySelector && node.querySelector("audio.audio-sample")) {
      return true;
    }
    return false;
  }

  function initTrackRegions(main) {
    var tagged = Array.from(main.querySelectorAll("[data-track-tier]"));
    var seenNodes = new Set();
    for (var i = 0; i < tagged.length; i++) {
      var el = tagged[i];
      if (seenNodes.has(el)) continue;
      var tier = (el.getAttribute("data-track-tier") || "").toLowerCase();
      if (tier === "2") tier = "advanced";
      else if (tier === "3") tier = "deep";
      if (tier !== "advanced" && tier !== "deep") continue;
      var nodes = [el];
      seenNodes.add(el);
      if (/^H[2-4]$/.test(el.tagName)) {
        var myLevel = Number(el.tagName.slice(1));
        var cur = el.nextElementSibling;
        while (cur) {
          if (/^H[1-4]$/.test(cur.tagName) && Number(cur.tagName.slice(1)) <= myLevel) break;
          if (cur.classList.contains("pn") || cur.tagName === "FOOTER") break;
          nodes.push(cur);
          seenNodes.add(cur);
          cur = cur.nextElementSibling;
        }
      } else if (el.tagName === "P") {
        var grpId = el.getAttribute("data-track-group") || "";
        var flow = el.nextElementSibling;
        while (flow) {
          if (grpId && flow.getAttribute("data-track-group") === grpId) {
            nodes.push(flow);
            seenNodes.add(flow);
            flow = flow.nextElementSibling;
            continue;
          }
          if (isTrackFlowBoundary(flow, grpId)) break;
          nodes.push(flow);
          seenNodes.add(flow);
          flow = flow.nextElementSibling;
        }
      }
      var stub = document.createElement("button");
      stub.type = "button";
      stub.className = "masp-track-stub";
      stub.hidden = true;
      var titleText = extractTrackStubTitle(el);
      var labelKey = tier === "deep" ? "track.stub.deep" : "track.stub.advanced";
      var tierBadge = tier === "deep" ? "DEEP" : "ADV";
      stub.innerHTML =
        "<span>" + escHtml(titleText ? titleText + " — " + t(labelKey, { tier: tierBadge }) : t(labelKey, { tier: tierBadge })) + "</span>" +
        '<span class="masp-track-stub-badge">' + escHtml(tierBadge) + "</span>";
      el.parentNode.insertBefore(stub, el);
      var region = { tier: tier, nodes: nodes, stub: stub, manuallyOpen: false };
      (function (reg) {
        stub.addEventListener("click", function () {
          reg.manuallyOpen = true;
          applyTrackRegion(reg);
          typesetSerial(reg.nodes);
        });
      })(region);
      trackRegions.push(region);
    }
    applyAllTracks();
  }

  function shouldCollapseTier(tier, mode) {
    if (mode === "full") return false;
    if (mode === "standard") return tier === "deep";
    if (mode === "core") return tier === "advanced" || tier === "deep";
    return false;
  }

  function applyTrackRegion(reg) {
    var hidden = shouldCollapseTier(reg.tier, currentTrackMode) && !reg.manuallyOpen;
    for (var i = 0; i < reg.nodes.length; i++) {
      reg.nodes[i].classList.toggle("masp-track-hidden", hidden);
    }
    reg.stub.hidden = !hidden;
  }

  function applyAllTracks() {
    for (var i = 0; i < trackRegions.length; i++) {
      applyTrackRegion(trackRegions[i]);
    }
    var btns = document.querySelectorAll(".masp-track-btn");
    for (var j = 0; j < btns.length; j++) {
      var isAct = btns[j].dataset.trackMode === currentTrackMode;
      btns[j].classList.toggle("is-active", isAct);
      btns[j].setAttribute("aria-pressed", String(isAct));
    }
  }

  function setTrackMode(mode) {
    if (mode !== "core" && mode !== "standard" && mode !== "full") return;
    currentTrackMode = mode;
    writeStorage(TRACK_KEY, mode);
    for (var i = 0; i < trackRegions.length; i++) {
      trackRegions[i].manuallyOpen = false;
    }
    applyAllTracks();
  }

  function ensureVisibleForTarget(el) {
    if (!el) return Promise.resolve();
    var revealed = [];
    // 1. Expand self (if <details>) and all enclosing <details> ancestors
    var cur = el;
    while (cur && cur !== document.body) {
      if (cur.tagName === "DETAILS" && !cur.open) {
        cur.open = true;
        revealed.push(cur);
      }
      cur = cur.parentElement;
    }
    // 2. Expand any enclosing dual-track region
    for (var i = 0; i < trackRegions.length; i++) {
      var reg = trackRegions[i];
      for (var j = 0; j < reg.nodes.length; j++) {
        if (reg.nodes[j] === el || reg.nodes[j].contains(el)) {
          var wasHidden = shouldCollapseTier(reg.tier, currentTrackMode) && !reg.manuallyOpen;
          reg.manuallyOpen = true;
          applyTrackRegion(reg);
          if (wasHidden) {
            for (var k = 0; k < reg.nodes.length; k++) revealed.push(reg.nodes[k]);
          }
          break;
        }
      }
    }
    // 3. Flash highlight
    var flashTarget = el;
    if (el.tagName === "A" && !el.textContent.trim() && el.nextElementSibling) {
      flashTarget = el.nextElementSibling;
    }
    flashTarget.classList.remove("masp-target-flash");
    void flashTarget.offsetWidth;
    flashTarget.classList.add("masp-target-flash");

    if (revealed.length > 0) {
      return typesetSerial(revealed);
    }
    return Promise.resolve();
  }

  function locateHashTarget(rawHash) {
    var raw = String(rawHash || "").replace(/^#/, "");
    if (!raw) return null;
    var id = raw;
    try { id = decodeURIComponent(raw); } catch (_) {}
    return document.getElementById(id) || document.getElementsByName(id)[0] || null;
  }

  function hasClosedAncestorDetails(el) {
    var cur = el;
    while (cur && cur !== document.body) {
      if (cur.tagName === "DETAILS" && !cur.open) return true;
      cur = cur.parentElement;
    }
    return false;
  }

  function checkHashVisibility(smoothScroll) {
    var target = locateHashTarget(location.hash);
    if (!target) return;
    var needsRelayout = hasClosedAncestorDetails(target) || Boolean(target.closest && target.closest(".masp-track-hidden"));
    ensureVisibleForTarget(target).then(function () {
      if ((needsRelayout || smoothScroll) && typeof target.scrollIntoView === "function") {
        target.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    });
  }

  function bindInPageHashNavigation() {
    document.addEventListener("click", function (ev) {
      if (ev.defaultPrevented || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey || ev.button !== 0) return;
      var link = ev.target && ev.target.closest ? ev.target.closest('a[href^="#"]') : null;
      if (!link) return;
      var href = link.getAttribute("href") || "";
      if (href.length < 2) return;
      var target = locateHashTarget(href);
      if (!target) return;
      if (!hasClosedAncestorDetails(target) && !(target.closest && target.closest(".masp-track-hidden"))) return;
      ev.preventDefault();
      ensureVisibleForTarget(target).then(function () {
        try {
          if (location.hash !== href) history.pushState(null, "", href);
        } catch (_) {
          location.hash = href.slice(1);
        }
        if (typeof target.scrollIntoView === "function") {
          target.scrollIntoView({ behavior: "smooth", block: "start" });
        }
      });
    });
  }

  /* ==================== 7. Topbar Tools, Progress Bar & Right ScrollSpy TOC ==================== */
  var progressBarEl = null;
  var tocPctEl = null;
  var tocLinks = [];
  var tocHeadings = [];

  var SIDEBAR_KEY = "masp_sidebar_collapsed_v1";
  var SIDEBAR_VOL_KEY = "masp_sidebar_volumes_v1";

  function classifySidebarChap(chapEl) {
    var link = chapEl.querySelector("a[href]");
    var href = link ? (link.getAttribute("href") || "").trim() : "";
    var text = (chapEl.textContent || "").trim();
    var cleanHref = href.split("#")[0].split("?")[0].replace(/^\.\//, "");
    var siteDepth = siteRootPrefix ? (siteRootPrefix.match(/\.\.\//g) || []).length : 0;

    // Exact site-root homepage detection: avoid matching deep-dives/index.html or solutions/index.html as site home
    if (link) {
      if (cleanHref === siteRootPrefix + "index.html") {
        return "home";
      }
      if (!siteRootPrefix && /^(?:\.\.\/)*index\.html$/i.test(cleanHref) && /导读与导航|Course Overview/i.test(text)) {
        return "home";
      }
    } else if (siteDepth === 0 && /导读与导航|Course Overview/i.test(text)) {
      return "home";
    }

    if (link) {
      if (/^(?:https?:|mailto:)/i.test(cleanHref) || /(?:^|\/)dist\//i.test(cleanHref)) {
        return "resources";
      }
      var relFromSiteRoot = cleanHref;
      if (siteDepth > 0) {
        if (cleanHref.indexOf(siteRootPrefix) !== 0) {
          // Link stays inside current resource subtree (solutions/, deep-dives/, ecosystem/, micro_toys/, research/)
          return "resources";
        }
        relFromSiteRoot = cleanHref.slice(siteRootPrefix.length);
      }
      // Any path inside a subdirectory (solutions/, deep-dives/, ecosystem/, micro_toys/, research/, ../dist/)
      if (relFromSiteRoot.indexOf("/") !== -1) {
        return "resources";
      }
      var rootFileMatch = relFromSiteRoot.match(/^(00a|0[0-9]|1[0-8])_/i);
      if (rootFileMatch) {
        var num = rootFileMatch[1].toLowerCase() === "00a" ? 0 : parseInt(rootFileMatch[1], 10);
        if (num <= 3) return "foundations";
        if (num <= 9) return "core";
        if (num <= 15) return "engineering";
        if (num <= 18) return "appendices";
      }
      return "resources";
    }

    // Current page (.chap.cur without <a>): any page hosted in a subdirectory belongs to resources
    if (siteDepth > 0 || isResearch) {
      return "resources";
    }

    var pageId = "";
    if (document.body && document.body.dataset && document.body.dataset.pageId) {
      pageId = document.body.dataset.pageId;
    } else if (document.documentElement && typeof document.documentElement.getAttribute === "function") {
      pageId = document.documentElement.getAttribute("data-page-id") || "";
    }
    var curMatch = (pageId || location.pathname || "").match(/(?:^|\/)(00a|0[0-9]|1[0-8])_/i);
    var chNum = null;
    if (curMatch) {
      chNum = curMatch[1].toLowerCase() === "00a" ? 0 : parseInt(curMatch[1], 10);
    } else if (/入门前哨|Quick-Start/i.test(text)) {
      chNum = 0;
    } else {
      var textMatch = text.match(/(?:第\s*(\d{1,2})\s*章|Chapter\s*(\d{1,2}))/i);
      if (textMatch) {
        chNum = parseInt(textMatch[1] || textMatch[2], 10);
      }
    }

    if (chNum !== null && !isNaN(chNum)) {
      if (chNum <= 3) return "foundations";
      if (chNum <= 9) return "core";
      if (chNum <= 15) return "engineering";
      if (chNum <= 18) return "appendices";
    }
    return "resources";
  }

  function readSidebarVolState() {
    try {
      var raw = readStorage(SIDEBAR_VOL_KEY, "");
      if (!raw) return null;
      var parsed = JSON.parse(raw);
      return (parsed && typeof parsed === "object") ? parsed : null;
    } catch (_) {
      return null;
    }
  }

  function saveSidebarVolState(state) {
    try { writeStorage(SIDEBAR_VOL_KEY, JSON.stringify(state)); } catch (_) {}
  }

  function initSidebarAccordion() {
    var sideNav = document.querySelector(".wrap > nav.side");
    if (!sideNav || sideNav.dataset.maspVolInit === "1") return;
    var children = Array.prototype.slice.call(sideNav.children);
    var entries = [];
    for (var i = 0; i < children.length; i++) {
      var child = children[i];
      if (!child.classList || !child.classList.contains("chap")) continue;
      var subList = (children[i + 1] && children[i + 1].tagName === "UL") ? children[i + 1] : null;
      entries.push({
        chap: child,
        subList: subList,
        vol: classifySidebarChap(child),
        isCurrent: child.classList.contains("cur") || child.getAttribute("aria-current") === "page"
      });
    }

    var volOrder = ["foundations", "core", "engineering", "appendices", "resources"];
    var buckets = Object.create(null);
    for (var v = 0; v < volOrder.length; v++) buckets[volOrder[v]] = [];
    var homeEntries = [];
    for (var e = 0; e < entries.length; e++) {
      if (entries[e].vol === "home") homeEntries.push(entries[e]);
      else buckets[entries[e].vol].push(entries[e]);
    }

    var nonEmptyVols = volOrder.filter(function (id) { return buckets[id].length > 0; });
    if (nonEmptyVols.length < 2) return;

    sideNav.dataset.maspVolInit = "1";
    var saved = readSidebarVolState();
    var state = saved ? Object.assign({}, saved) : {};
    var currentVol = "";
    for (var k = 0; k < nonEmptyVols.length; k++) {
      var vid = nonEmptyVols[k];
      for (var m = 0; m < buckets[vid].length; m++) {
        if (buckets[vid][m].isCurrent) {
          currentVol = vid;
          break;
        }
      }
      if (currentVol) break;
    }

    var frag = document.createDocumentFragment();
    for (var h = 0; h < homeEntries.length; h++) {
      frag.appendChild(homeEntries[h].chap);
      if (homeEntries[h].subList) frag.appendChild(homeEntries[h].subList);
    }

    for (var idx = 0; idx < nonEmptyVols.length; idx++) {
      var volId = nonEmptyVols[idx];
      var list = buckets[volId];
      var details = document.createElement("details");
      details.className = "masp-side-vol";
      details.dataset.volId = volId;
      var hasCur = (volId === currentVol);
      var shouldOpen = hasCur || (saved ? Boolean(saved[volId]) : (!currentVol && idx === 0));
      if (shouldOpen) details.open = true;
      if (hasCur) details.classList.add("has-current");

      var summary = document.createElement("summary");
      summary.className = "masp-side-vol-summary";
      var titleSpan = document.createElement("span");
      titleSpan.className = "masp-side-vol-title";
      titleSpan.textContent = t("sidebar.vol." + volId);
      var countSpan = document.createElement("span");
      countSpan.className = "masp-side-vol-count";
      countSpan.textContent = String(list.length);
      summary.appendChild(titleSpan);
      summary.appendChild(countSpan);

      var body = document.createElement("div");
      body.className = "masp-side-vol-body";
      for (var itemIdx = 0; itemIdx < list.length; itemIdx++) {
        body.appendChild(list[itemIdx].chap);
        if (list[itemIdx].subList) body.appendChild(list[itemIdx].subList);
      }

      (function (id, det) {
        det.addEventListener("toggle", function () {
          state[id] = det.open;
          saveSidebarVolState(state);
        });
      })(volId, details);

      details.appendChild(summary);
      details.appendChild(body);
      frag.appendChild(details);
    }

    sideNav.innerHTML = "";
    sideNav.appendChild(frag);
  }

  function initTopbarAndProgress() {
    // Reading progress bar
    if (!document.querySelector(".masp-progress")) {
      var pWrap = document.createElement("div");
      pWrap.className = "masp-progress";
      pWrap.setAttribute("aria-hidden", "true");
      progressBarEl = document.createElement("div");
      progressBarEl.className = "masp-progress-bar";
      pWrap.appendChild(progressBarEl);
      document.body.prepend(pWrap);
    } else {
      progressBarEl = document.querySelector(".masp-progress-bar");
    }

    var topbar = document.querySelector(".topbar");
    if (!topbar) return;

    // Collapsible left sidebar toggle button for focused wide-table / long-formula reading
    var sideNav = document.querySelector(".wrap > nav.side");
    if (sideNav && !document.body.classList.contains("course-page") && !topbar.querySelector(".masp-side-toggle")) {
      var collapsed = readStorage(SIDEBAR_KEY, "0") === "1";
      var sideBtn = document.createElement("button");
      sideBtn.type = "button";
      sideBtn.className = "masp-side-toggle";
      sideBtn.dataset.maspSideToggle = "1";
      function syncSideToggle() {
        document.body.classList.toggle("masp-side-collapsed", collapsed);
        var label = collapsed ? t("sidebar.show") : t("sidebar.hide");
        sideBtn.setAttribute("aria-pressed", String(collapsed));
        sideBtn.setAttribute("aria-label", label);
        sideBtn.setAttribute("title", label);
        sideBtn.innerHTML =
          '<svg aria-hidden="true" width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6">' +
          '<rect x="1.5" y="2.5" width="13" height="11" rx="1.8"/><path d="M5.5 2.5v11"/></svg>' +
          "<span>" + escHtml(label) + "</span>";
      }
      sideBtn.addEventListener("click", function () {
        collapsed = !collapsed;
        writeStorage(SIDEBAR_KEY, collapsed ? "1" : "0");
        syncSideToggle();
      });
      syncSideToggle();
      topbar.insertBefore(sideBtn, topbar.firstChild);
    }

    if (!topbar.querySelector(".topbar-tools")) {
      var tools = document.createElement("div");
      tools.className = "topbar-tools";

      // Search trigger
      var searchBtn = document.createElement("button");
      searchBtn.type = "button";
      searchBtn.className = "masp-tool-btn";
      searchBtn.dataset.maspSearchOpen = "1";
      searchBtn.setAttribute("aria-label", t("search.open"));
      searchBtn.innerHTML = '<span>' + escHtml(t("search.open")) + '</span><kbd>⌘K</kbd>';
      searchBtn.addEventListener("click", function () {
        window.dispatchEvent(new CustomEvent("masp:open-search"));
      });
      tools.appendChild(searchBtn);

      // Track switcher (only show if page has track-tier blocks or on chapter pages)
      if (trackRegions.length > 0) {
        var tg = document.createElement("div");
        tg.className = "masp-track-group";
        tg.setAttribute("role", "group");
        tg.setAttribute("aria-label", t("track.label"));
        var modes = [
          ["core", t("track.core")],
          ["standard", t("track.standard")],
          ["full", t("track.full")]
        ];
        for (var i = 0; i < modes.length; i++) {
          var b = document.createElement("button");
          b.type = "button";
          b.className = "masp-track-btn" + (currentTrackMode === modes[i][0] ? " is-active" : "");
          b.dataset.trackMode = modes[i][0];
          b.setAttribute("aria-pressed", String(currentTrackMode === modes[i][0]));
          b.textContent = modes[i][1];
          (function (m) {
            b.addEventListener("click", function () { setTrackMode(m); });
          })(modes[i][0]);
          tg.appendChild(b);
        }
        tools.appendChild(tg);
      }

      // Conventions Guard Drawer button
      var convBtn = document.createElement("button");
      convBtn.type = "button";
      convBtn.className = "masp-tool-btn";
      convBtn.dataset.maspConvToggle = "1";
      convBtn.setAttribute("aria-label", t("conv.btn"));
      convBtn.innerHTML = '<span>' + escHtml(t("conv.btn")) + '</span><kbd>Alt+C</kbd>';
      convBtn.addEventListener("click", function () {
        window.dispatchEvent(new CustomEvent("masp:toggle-conventions"));
      });
      tools.appendChild(convBtn);

      var langSwitch = topbar.querySelector(".lang-switch");
      if (langSwitch) {
        tools.appendChild(langSwitch);
      }
      topbar.appendChild(tools);
    }

    var trackGroups = topbar.querySelectorAll(".masp-track-group");
    for (var tgIdx = 0; tgIdx < trackGroups.length; tgIdx++) {
      trackGroups[tgIdx].hidden = (trackRegions.length === 0);
    }

    function syncTopbarHeight() {
      var h = Math.ceil(topbar.getBoundingClientRect().height);
      if (h > 24) document.documentElement.style.setProperty("--topbar-h", h + "px");
    }
    syncTopbarHeight();
    if (window.ResizeObserver) {
      new ResizeObserver(syncTopbarHeight).observe(topbar);
    }
  }

  function initRightToc(main) {
    if (document.body.classList.contains("course-page")) return;
    var wrap = document.querySelector(".wrap");
    if (!wrap) return;

    var aside = wrap.querySelector(":scope > aside.toc-right");
    var headings = Array.from(main.querySelectorAll("h2[id], h3[id]")).filter(function (h) {
      return !h.closest(".masp-ab-deck") && !h.classList.contains("tutorial-exercise-heading");
    });
    if (headings.length < 2) {
      if (aside) aside.remove();
      return;
    }

    if (!aside) {
      aside = document.createElement("aside");
      aside.className = "toc-right";
      aside.setAttribute("aria-label", t("toc.title"));
      wrap.appendChild(aside);
    }
    aside.innerHTML = "";
    var head = document.createElement("div");
    head.className = "toc-right-head";
    var titleSpan = document.createElement("span");
    titleSpan.textContent = t("toc.title");
    tocPctEl = document.createElement("span");
    tocPctEl.className = "toc-right-pct";
    tocPctEl.textContent = "0%";
    head.appendChild(titleSpan);
    head.appendChild(tocPctEl);
    aside.appendChild(head);

    var ul = document.createElement("ul");
    ul.className = "toc-right-list";
    tocLinks = [];
    tocHeadings = [];

    for (var i = 0; i < headings.length; i++) {
      var h = headings[i];
      var li = document.createElement("li");
      li.className = "toc-right-item" + (h.tagName === "H3" ? " is-h3" : "");
      var a = document.createElement("a");
      a.className = "toc-right-link";
      a.href = "#" + h.id;
      a.textContent = h.textContent.trim();
      (function (targetEl) {
        a.addEventListener("click", function () { ensureVisibleForTarget(targetEl); });
      })(h);
      li.appendChild(a);
      ul.appendChild(li);
      tocLinks.push(a);
      tocHeadings.push(h);
    }
    aside.appendChild(ul);
  }

  function updateScrollProgressAndSpy() {
    var doc = document.documentElement;
    var scrollable = Math.max(1, doc.scrollHeight - window.innerHeight);
    var pct = Math.max(0, Math.min(100, Math.round((window.scrollY / scrollable) * 100)));
    if (progressBarEl) progressBarEl.style.width = pct + "%";
    if (tocPctEl) tocPctEl.textContent = pct + "%";

    if (!tocHeadings.length) return;
    var topbarH = parseFloat(getComputedStyle(doc).getPropertyValue("--topbar-h")) || 52;
    var activeIdx = 0;
    for (var i = 0; i < tocHeadings.length; i++) {
      var rect = tocHeadings[i].getBoundingClientRect();
      if (rect.top <= topbarH + 40) {
        activeIdx = i;
      } else {
        break;
      }
    }
    for (var j = 0; j < tocLinks.length; j++) {
      var isAct = j === activeIdx;
      tocLinks[j].classList.toggle("is-active", isAct);
      if (isAct) {
        tocLinks[j].setAttribute("aria-current", "location");
      } else {
        tocLinks[j].removeAttribute("aria-current");
      }
    }
  }

  /* ==================== 8. Exercise Solution Folding & Progress Check-in ==================== */
  var PROGRESS_KEY = "masp_study_progress_v1";
  function readProgressMap() {
    try {
      var raw = localStorage.getItem(PROGRESS_KEY);
      var parsed = raw ? JSON.parse(raw) : {};
      return parsed && typeof parsed === "object" ? parsed : {};
    } catch (_) {
      return {};
    }
  }
  function saveProgressMap(map) {
    writeStorage(PROGRESS_KEY, JSON.stringify(map));
  }

  var SOLUTION_RE = /^(?:参考答案|解答|答案|解(?=[：:。.\s]|$)|Reference\s+Solution|Reference\s+Answer|Key\s+Answer\s+Points|Solution|Answer)[：:。.\s]*$/i;

  function isSolutionParagraph(p) {
    if (!p || p.tagName !== "P") return false;
    if (p.classList.contains("tutorial-solution-lead")) return true;
    var first = p.firstElementChild;
    if (!first || first.tagName !== "STRONG") return false;
    return SOLUTION_RE.test(first.textContent.trim());
  }

  function isExerciseBoundary(el) {
    if (!el) return true;
    if (/^H[1-4]$/.test(el.tagName)) return true;
    if (el.tagName === "HR") return true;
    if (el.classList.contains("pn") || el.tagName === "FOOTER" || el.classList.contains("anchor-alias")) return true;
    if (el.classList.contains("tutorial-exercise-lead")) return true;
    if (el.tagName === "P") {
      var anchors = el.querySelectorAll('a[id^="e"]:not([href])');
      if (anchors.length > 0 && el.textContent.trim() === "") return true;
    }
    return false;
  }

  function initExerciseFoldingAndProgress(main) {
    var folds = [];
    var paragraphs = Array.from(main.querySelectorAll("p"));
    for (var i = 0; i < paragraphs.length; i++) {
      var p = paragraphs[i];
      if (!isSolutionParagraph(p)) continue;
      if (p.closest("details.masp-solution-fold")) continue;

      var nodes = [p];
      var cur = p.nextElementSibling;
      while (cur && !isExerciseBoundary(cur)) {
        // Stop before another solution paragraph inside same container
        if (isSolutionParagraph(cur)) break;
        nodes.push(cur);
        cur = cur.nextElementSibling;
      }

      var details = document.createElement("details");
      details.className = "masp-solution-fold";
      var summary = document.createElement("summary");
      summary.textContent = t("ex.show_solution");
      var body = document.createElement("div");
      body.className = "masp-solution-body";

      p.parentNode.insertBefore(details, p);
      for (var k = 0; k < nodes.length; k++) body.appendChild(nodes[k]);
      details.appendChild(summary);
      details.appendChild(body);
      (function (det, sum) {
        det.addEventListener("toggle", function () {
          sum.textContent = det.open ? t("ex.hide_solution") : t("ex.show_solution");
        });
      })(details, summary);
      folds.push(details);
    }

    // Exercise completion check-in buttons on anchored exercises (E00-01..E17-15)
    var exAnchors = Array.from(main.querySelectorAll('a[id]:not([href])')).filter(function (a) {
      return /^e\d{2}-\d{2}$/i.test(a.id) && !a.classList.contains("exercise-alias");
    });

    var progressMap = readProgressMap();
    var exIds = [];
    var progressLabelEl = null;

    function refreshProgressLabel() {
      if (!progressLabelEl) return;
      var done = 0;
      for (var n = 0; n < exIds.length; n++) {
        if (progressMap[exIds[n]]) done++;
      }
      progressLabelEl.textContent = t("ex.progress", { done: done, total: exIds.length });
    }

    var firstExHeading = null;
    for (var j = 0; j < exAnchors.length; j++) {
      var anc = exAnchors[j];
      var code = anc.id.toUpperCase();
      if (exIds.indexOf(code) !== -1) continue;
      exIds.push(code);

      // Locate associated heading or lead paragraph right after anchor
      var host = anc.parentElement && anc.parentElement.tagName === "P" && !anc.parentElement.textContent.trim()
        ? anc.parentElement.nextElementSibling
        : anc.nextElementSibling;
      while (host && host.classList && (host.classList.contains("anchor-alias") || host.classList.contains("exercise-alias"))) {
        host = host.nextElementSibling;
      }
      if (!host) continue;
      if (!firstExHeading) firstExHeading = host;
      if (host.querySelector(".masp-ex-done-btn")) continue;

      var doneBtn = document.createElement("button");
      doneBtn.type = "button";
      doneBtn.className = "masp-mini-btn masp-ex-done-btn" + (progressMap[code] ? " is-done" : "");
      doneBtn.setAttribute("aria-pressed", String(Boolean(progressMap[code])));
      doneBtn.textContent = progressMap[code] ? t("ex.marked_done") : t("ex.mark_done");
      (function (exCode, btn) {
        btn.addEventListener("click", function () {
          progressMap[exCode] = !progressMap[exCode];
          saveProgressMap(progressMap);
          btn.classList.toggle("is-done", Boolean(progressMap[exCode]));
          btn.setAttribute("aria-pressed", String(Boolean(progressMap[exCode])));
          btn.textContent = progressMap[exCode] ? t("ex.marked_done") : t("ex.mark_done");
          refreshProgressLabel();
        });
      })(code, doneBtn);
      host.appendChild(doneBtn);
    }

    if (folds.length > 0 || exIds.length > 0) {
      var toolbar = document.createElement("div");
      toolbar.className = "masp-ex-toolbar";
      progressLabelEl = document.createElement("span");
      progressLabelEl.className = "masp-ex-progress";
      if (exIds.length > 0) {
        refreshProgressLabel();
      } else {
        progressLabelEl.textContent = t("ex.show_solution") + " (" + folds.length + ")";
      }
      var actions = document.createElement("div");
      actions.className = "masp-ex-actions";
      if (folds.length > 0) {
        var expAll = document.createElement("button");
        expAll.type = "button";
        expAll.className = "masp-mini-btn";
        expAll.textContent = t("ex.expand_all");
        expAll.addEventListener("click", function () {
          for (var k = 0; k < folds.length; k++) folds[k].open = true;
        });
        var colAll = document.createElement("button");
        colAll.type = "button";
        colAll.className = "masp-mini-btn";
        colAll.textContent = t("ex.collapse_all");
        colAll.addEventListener("click", function () {
          for (var k = 0; k < folds.length; k++) folds[k].open = false;
        });
        actions.appendChild(expAll);
        actions.appendChild(colAll);
      }
      toolbar.appendChild(progressLabelEl);
      toolbar.appendChild(actions);

      var anchorTarget = firstExHeading || (folds[0] ? folds[0].previousElementSibling : null) || folds[0];
      if (anchorTarget && anchorTarget.parentNode) {
        // Prefer placing toolbar right before the first exercise anchor paragraph if present
        var prev = anchorTarget.previousElementSibling;
        if (prev && prev.tagName === "P" && prev.querySelector('a[id^="e"]')) {
          anchorTarget = prev;
        }
        anchorTarget.parentNode.insertBefore(toolbar, anchorTarget);
      }
    }

    // Print safety: open all solution folds before print, restore after
    var printSaved = [];
    window.addEventListener("beforeprint", function () {
      printSaved = folds.map(function (d) { return d.open; });
      for (var k = 0; k < folds.length; k++) folds[k].open = true;
    });
    window.addEventListener("afterprint", function () {
      for (var k = 0; k < folds.length; k++) {
        if (k < printSaved.length) folds[k].open = printSaved[k];
      }
    });
  }

  /* ==================== 9. Single-Pass Lexer Code Highlighting & Copy ==================== */
  var PY_KW = /^(?:False|None|True|and|as|assert|async|await|break|class|continue|def|del|elif|else|except|finally|for|from|global|if|import|in|is|lambda|nonlocal|not|or|pass|raise|return|try|while|with|yield)$/;
  var PY_BI = /^(?:abs|all|any|bool|dict|enumerate|float|int|len|list|map|max|min|np|print|range|round|set|sorted|str|sum|tuple|type|zip)$/;
  var C_KW = /^(?:auto|break|case|char|const|continue|default|do|double|else|enum|extern|float|for|goto|if|inline|int|long|register|restrict|return|short|signed|sizeof|static|struct|switch|typedef|union|unsigned|void|volatile|while|bool|true|false|nullptr|size_t|int16_t|int32_t|uint32_t|float32_t)$/;
  var SH_KW = /^(?:if|then|else|elif|fi|for|in|do|done|while|case|esac|export|local|return|exit|cd|python|python3|pytest|git|pip|mkdir|cp|rm|echo|bash|sh)$/;
  var PS_KW = /^(?:if|else|elseif|switch|for|foreach|while|do|until|function|param|return|try|catch|finally|throw|break|continue|in|begin|process|end|exit|Set-Location|Get-ChildItem|Get-Content|Set-Content|Write-Host|Write-Output|Test-Path|New-Item|Copy-Item|Remove-Item|Invoke-WebRequest|Invoke-RestMethod|Select-Object|Where-Object|ForEach-Object|python|python3|py|git|pip|cd|mkdir|echo)$/i;

  function detectLang(codeEl, raw) {
    var cls = (codeEl.className || "") + " " + (codeEl.parentElement ? codeEl.parentElement.className : "");
    var m = cls.match(/language-([a-z0-9_+-]+)/i);
    if (m) {
      var l = m[1].toLowerCase();
      if (l === "py" || l === "python3") return "python";
      if (l === "sh" || l === "shell" || l === "zsh") return "bash";
      if (l === "ps1" || l === "pwsh" || l === "powershell") return "powershell";
      if (l === "cpp" || l === "c++" || l === "h") return "c";
      return l;
    }
    if (/^\s*\{[\s\S]*\}\s*$/.test(raw) && /"\w+"\s*:/.test(raw)) return "json";
    if (/^\s*(?:def |class |import |from \w+ import )/m.test(raw)) return "python";
    if (/(?:\.venv\\Scripts\\|\$env:|\b(?:Set-Location|Get-ChildItem|Write-Host|Invoke-WebRequest)\b)/i.test(raw)) return "powershell";
    if (/^\s*(?:\.venv\/bin\/python|python3?\s+-m|git\s+|export\s+|#!\/bin\/)/m.test(raw)) return "bash";
    if (/^\s*#include\s+<|;\s*$/m.test(raw) && /\b(?:int|void|float|double|struct)\b/.test(raw)) return "c";
    return "text";
  }

  function highlightSinglePass(src, langName) {
    var tokenRe;
    if (langName === "json") {
      tokenRe = /("(?:\\.|[^"\\])*")(\s*:)?|\b(true|false|null)\b|\b(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)\b/g;
    } else if (langName === "c") {
      tokenRe = /(\/\/[^\n]*|\/\*[\s\S]*?\*\/)|("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|\b(0x[0-9a-fA-F]+|\d+(?:\.\d+)?(?:[eE][+-]?\d+)?[fFuUlL]*)\b|\b([A-Za-z_]\w*)\b/g;
    } else if (langName === "powershell") {
      tokenRe = /(<#[\s\S]*?#>|#[^\n]*)|("(?:`.|[^"`])*"|'[^']*')|(\$(?:env:)?\{?[A-Za-z_][\w:]*\}?)|((?:^|[\s(])-[A-Za-z][A-Za-z0-9_-]*)|\b(\d+(?:\.\d+)?)\b|\b([A-Za-z_][\w-]*)\b/g;
    } else if (langName === "bash") {
      tokenRe = /(#[^\n]*)|("(?:\\.|[^"\\])*"|'[^']*')|(\$\{?[A-Za-z_]\w*\}?)|\b(\d+(?:\.\d+)?)\b|\b([A-Za-z_][\w-]*)\b/g;
    } else {
      // Python / default
      tokenRe = /(#[^\n]*)|("""[\s\S]*?"""|'''[\s\S]*?'''|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|\b(0x[0-9a-fA-F]+|\d+(?:\.\d+)?(?:[eE][+-]?\d+)?j?)\b|\b([A-Za-z_]\w*)\b/g;
    }

    var out = "";
    var last = 0;
    var match;
    while ((match = tokenRe.exec(src)) !== null) {
      if (match.index > last) out += escHtml(src.slice(last, match.index));
      var full = match[0];
      if (langName === "json") {
        if (match[1] && match[2]) {
          out += '<span class="tok-kw">' + escHtml(match[1]) + "</span>" + escHtml(match[2]);
        } else if (match[1]) {
          out += '<span class="tok-str">' + escHtml(match[1]) + "</span>";
        } else if (match[3]) {
          out += '<span class="tok-kw">' + escHtml(match[3]) + "</span>";
        } else {
          out += '<span class="tok-num">' + escHtml(full) + "</span>";
        }
      } else if (langName === "c") {
        if (match[1]) out += '<span class="tok-cmt">' + escHtml(match[1]) + "</span>";
        else if (match[2]) out += '<span class="tok-str">' + escHtml(match[2]) + "</span>";
        else if (match[3]) out += '<span class="tok-num">' + escHtml(match[3]) + "</span>";
        else if (match[4]) {
          if (C_KW.test(match[4])) out += '<span class="tok-kw">' + escHtml(match[4]) + "</span>";
          else if (src[tokenRe.lastIndex] === "(") out += '<span class="tok-fn">' + escHtml(match[4]) + "</span>";
          else out += escHtml(match[4]);
        }
      } else if (langName === "powershell") {
        if (match[1]) out += '<span class="tok-cmt">' + escHtml(match[1]) + "</span>";
        else if (match[2]) out += '<span class="tok-str">' + escHtml(match[2]) + "</span>";
        else if (match[3]) out += '<span class="tok-bi">' + escHtml(match[3]) + "</span>";
        else if (match[4]) {
          var leadWs = match[4].match(/^[\s(]*/)[0];
          var paramTok = match[4].slice(leadWs.length);
          out += escHtml(leadWs) + '<span class="tok-fn">' + escHtml(paramTok) + "</span>";
        } else if (match[5]) out += '<span class="tok-num">' + escHtml(match[5]) + "</span>";
        else if (match[6]) {
          if (PS_KW.test(match[6])) out += '<span class="tok-kw">' + escHtml(match[6]) + "</span>";
          else out += escHtml(match[6]);
        }
      } else if (langName === "bash") {
        if (match[1]) out += '<span class="tok-cmt">' + escHtml(match[1]) + "</span>";
        else if (match[2]) out += '<span class="tok-str">' + escHtml(match[2]) + "</span>";
        else if (match[3]) out += '<span class="tok-bi">' + escHtml(match[3]) + "</span>";
        else if (match[4]) out += '<span class="tok-num">' + escHtml(match[4]) + "</span>";
        else if (match[5]) {
          if (SH_KW.test(match[5])) out += '<span class="tok-kw">' + escHtml(match[5]) + "</span>";
          else out += escHtml(match[5]);
        }
      } else {
        if (match[1]) out += '<span class="tok-cmt">' + escHtml(match[1]) + "</span>";
        else if (match[2]) out += '<span class="tok-str">' + escHtml(match[2]) + "</span>";
        else if (match[3]) out += '<span class="tok-num">' + escHtml(match[3]) + "</span>";
        else if (match[4]) {
          if (langName === "python" && PY_KW.test(match[4])) out += '<span class="tok-kw">' + escHtml(match[4]) + "</span>";
          else if (langName === "python" && PY_BI.test(match[4])) out += '<span class="tok-bi">' + escHtml(match[4]) + "</span>";
          else if (src[tokenRe.lastIndex] === "(") out += '<span class="tok-fn">' + escHtml(match[4]) + "</span>";
          else out += escHtml(match[4]);
        }
      }
      last = tokenRe.lastIndex;
    }
    if (last < src.length) out += escHtml(src.slice(last));
    return out;
  }

  function initCodeBlocks(main) {
    var pres = Array.from(main.querySelectorAll("pre"));
    for (var i = 0; i < pres.length; i++) {
      var pre = pres[i];
      if (pre.closest(".masp-code-wrap") || pre.closest(".masp-src-drawer")) continue;
      var codeEl = pre.querySelector("code") || pre;
      var raw = codeEl.textContent || "";
      var langName = detectLang(codeEl, raw);
      if (langName !== "text") {
        codeEl.innerHTML = highlightSinglePass(raw, langName);
      }

      var wrap = document.createElement("div");
      wrap.className = "masp-code-wrap";
      var bar = document.createElement("div");
      bar.className = "masp-code-bar";
      var lbl = document.createElement("span");
      lbl.textContent = langName.toUpperCase();
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "masp-code-copy";
      btn.textContent = t("code.copy");
      (function (txt, copyBtn) {
        copyBtn.addEventListener("click", function () {
          copyText(txt, function () {
            copyBtn.textContent = t("code.copied");
            setTimeout(function () { copyBtn.textContent = t("code.copy"); }, 1400);
          });
        });
      })(raw, btn);
      bar.appendChild(lbl);
      bar.appendChild(btn);

      pre.parentNode.insertBefore(wrap, pre);
      wrap.appendChild(bar);
      wrap.appendChild(pre);
    }
  }

  /* ==================== 10. Inline Source Viewer Drawer ==================== */
  var srcDrawerEl = null;
  var srcPathEl = null;
  var srcGithubEl = null;
  var srcCopyBtn = null;
  var srcBodyEl = null;
  var srcCurrentText = "";

  function ensureSourceDrawer() {
    if (srcDrawerEl) return srcDrawerEl;
    srcDrawerEl = document.createElement("aside");
    srcDrawerEl.className = "masp-src-drawer";
    srcDrawerEl.setAttribute("role", "complementary");
    srcDrawerEl.setAttribute("aria-label", t("source.title"));

    var head = document.createElement("div");
    head.className = "masp-src-head";
    srcPathEl = document.createElement("span");
    srcPathEl.className = "masp-src-path";
    var actions = document.createElement("div");
    actions.className = "masp-src-actions";
    srcCopyBtn = document.createElement("button");
    srcCopyBtn.type = "button";
    srcCopyBtn.className = "masp-conv-close";
    srcCopyBtn.textContent = t("code.copy");
    srcCopyBtn.addEventListener("click", function () {
      if (srcCurrentText) copyText(srcCurrentText);
    });
    srcGithubEl = document.createElement("a");
    srcGithubEl.target = "_blank";
    srcGithubEl.rel = "noopener noreferrer";
    srcGithubEl.textContent = t("source.open_github");
    var closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.className = "masp-conv-close";
    closeBtn.textContent = "×";
    closeBtn.setAttribute("aria-label", t("lightbox.close"));
    closeBtn.addEventListener("click", function () {
      srcDrawerEl.classList.remove("is-open");
    });
    actions.appendChild(srcCopyBtn);
    actions.appendChild(srcGithubEl);
    actions.appendChild(closeBtn);
    head.appendChild(srcPathEl);
    head.appendChild(actions);

    srcBodyEl = document.createElement("div");
    srcBodyEl.className = "masp-src-body";
    srcDrawerEl.appendChild(head);
    srcDrawerEl.appendChild(srcBodyEl);
    document.body.appendChild(srcDrawerEl);
    return srcDrawerEl;
  }

  function renderSourceTable(text) {
    var lines = text.replace(/\r\n/g, "\n").split("\n");
    var rows = [];
    for (var i = 0; i < lines.length; i++) {
      rows.push(
        '<tr><td class="masp-src-ln">' + (i + 1) + '</td><td class="masp-src-code">' +
        highlightSinglePass(lines[i], "python") + "</td></tr>"
      );
    }
    return '<table class="masp-src-table"><tbody>' + rows.join("") + "</tbody></table>";
  }

  function openSourceDrawer(repoRelPath, githubUrl) {
    ensureSourceDrawer();
    srcCurrentText = "";
    srcPathEl.textContent = repoRelPath;
    srcGithubEl.href = githubUrl || ("https://github.com/nanless/microphone-array-tutorial/blob/main/" + repoRelPath);
    srcBodyEl.innerHTML = '<div class="masp-search-empty">' + escHtml(t("source.loading")) + "</div>";
    srcDrawerEl.classList.add("is-open");

    if (location.protocol === "file:") {
      srcBodyEl.innerHTML = '<div class="masp-search-empty">' + escHtml(t("source.file_fallback")) + "</div>";
      return;
    }

    var localUrl = repoRootBase + repoRelPath.replace(/^\/+/, "");
    fetch(localUrl)
      .then(function (resp) {
        if (!resp.ok) throw new Error(String(resp.status));
        return resp.text();
      })
      .then(function (text) {
        srcCurrentText = text;
        srcBodyEl.innerHTML = renderSourceTable(text);
      })
      .catch(function (err) {
        srcBodyEl.innerHTML = '<div class="masp-search-empty">' + escHtml(t("source.fetch_fail", { status: err.message || "ERR" })) + "</div>";
      });
  }

  function initSourceLinks(main) {
    var ghPrefix = "https://github.com/nanless/microphone-array-tutorial/blob/main/";
    var links = Array.from(main.querySelectorAll("a[href]"));
    for (var i = 0; i < links.length; i++) {
      var a = links[i];
      if (a.closest("pre, .masp-src-drawer, .masp-ab-deck")) continue;
      var href = a.getAttribute("href") || "";
      var relPath = "";
      if (href.indexOf(ghPrefix) === 0 && /\.py(?:#|$)/i.test(href)) {
        relPath = decodeURIComponent(href.slice(ghPrefix.length).split("#")[0]);
      } else if (/^(?:\.\.\/)+(?:codes|scripts|micro_toys)\/[^\s#?]+\.py$/i.test(href)) {
        relPath = href.replace(/^(?:\.\.\/)+/, "");
      }
      if (!relPath || !/^(?:codes|scripts|micro_toys)\//.test(relPath)) continue;
      if (a.nextElementSibling && a.nextElementSibling.classList.contains("masp-src-trigger")) continue;

      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "masp-src-trigger";
      btn.textContent = "[" + t("code.view_source") + "]";
      (function (rp, gh) {
        btn.addEventListener("click", function () { openSourceDrawer(rp, gh); });
      })(relPath, href.indexOf("http") === 0 ? href : (ghPrefix + relPath));
      a.insertAdjacentElement("afterend", btn);
    }
  }

  /* ==================== 11. Dynamic Figure Lightbox ==================== */
  var lbEl = null;
  var lbPrevFocus = null;
  var lbImg = null;
  var lbCaption = null;
  var lbRawLink = null;
  var lbItems = [];
  var lbIndex = 0;
  var lbScale = 1;
  var lbTx = 0;
  var lbTy = 0;
  var lbDragging = false;
  var lbStartX = 0;
  var lbStartY = 0;

  function applyLbTransform() {
    if (!lbImg) return;
    lbImg.style.transform = "translate(" + lbTx + "px," + lbTy + "px) scale(" + lbScale + ")";
  }

  function resetLbTransform() {
    lbScale = 1;
    lbTx = 0;
    lbTy = 0;
    applyLbTransform();
  }

  function showLbItem(idx) {
    if (!lbItems.length) return;
    lbIndex = (idx + lbItems.length) % lbItems.length;
    var it = lbItems[lbIndex];
    lbImg.src = it.src;
    lbImg.alt = it.alt;
    lbCaption.textContent = (lbIndex + 1) + " / " + lbItems.length + (it.alt ? " · " + it.alt : "");
    lbRawLink.href = it.src;
    resetLbTransform();
  }

  function ensureLightbox() {
    if (lbEl) return lbEl;
    lbEl = document.createElement("div");
    lbEl.className = "masp-lightbox";
    lbEl.setAttribute("role", "dialog");
    lbEl.setAttribute("aria-hidden", "true");
    lbEl.setAttribute("aria-label", "Figure preview");

    var bar = document.createElement("div");
    bar.className = "masp-lb-bar";
    lbCaption = document.createElement("div");
    lbCaption.className = "masp-lb-caption";

    var controls = document.createElement("div");
    controls.className = "masp-lb-controls";

    function makeBtn(label, onClick) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "masp-lb-btn";
      b.textContent = label;
      b.addEventListener("click", onClick);
      return b;
    }

    controls.appendChild(makeBtn("←", function () { showLbItem(lbIndex - 1); }));
    controls.appendChild(makeBtn("→", function () { showLbItem(lbIndex + 1); }));
    controls.appendChild(makeBtn("−", function () { lbScale = Math.max(0.5, lbScale / 1.25); applyLbTransform(); }));
    controls.appendChild(makeBtn("+", function () { lbScale = Math.min(4.5, lbScale * 1.25); applyLbTransform(); }));
    controls.appendChild(makeBtn(t("lightbox.reset"), resetLbTransform));

    lbRawLink = document.createElement("a");
    lbRawLink.className = "masp-lb-btn";
    lbRawLink.target = "_blank";
    lbRawLink.rel = "noopener noreferrer";
    lbRawLink.textContent = t("lightbox.open_raw");
    controls.appendChild(lbRawLink);

    controls.appendChild(makeBtn(t("lightbox.close") + " (Esc)", closeLightbox));
    bar.appendChild(lbCaption);
    bar.appendChild(controls);

    var stage = document.createElement("div");
    stage.className = "masp-lb-stage";
    lbImg = document.createElement("img");
    lbImg.className = "masp-lb-img";
    lbImg.alt = "";
    stage.appendChild(lbImg);

    stage.addEventListener("wheel", function (ev) {
      ev.preventDefault();
      var factor = ev.deltaY < 0 ? 1.15 : 1 / 1.15;
      lbScale = Math.max(0.5, Math.min(4.5, lbScale * factor));
      applyLbTransform();
    }, { passive: false });

    stage.addEventListener("mousedown", function (ev) {
      if (ev.button !== 0) return;
      lbDragging = true;
      lbStartX = ev.clientX - lbTx;
      lbStartY = ev.clientY - lbTy;
      stage.classList.add("is-dragging");
    });
    window.addEventListener("mousemove", function (ev) {
      if (!lbDragging) return;
      lbTx = ev.clientX - lbStartX;
      lbTy = ev.clientY - lbStartY;
      applyLbTransform();
    });
    window.addEventListener("mouseup", function () {
      if (!lbDragging) return;
      lbDragging = false;
      stage.classList.remove("is-dragging");
    });
    stage.addEventListener("dblclick", resetLbTransform);
    stage.addEventListener("click", function (ev) {
      if (ev.target === stage && lbScale === 1) closeLightbox();
    });

    lbEl.appendChild(bar);
    lbEl.appendChild(stage);
    document.body.appendChild(lbEl);
    return lbEl;
  }

  function closeLightbox() {
    if (!lbEl) return;
    lbEl.classList.remove("is-open");
    lbEl.removeAttribute("aria-modal");
    lbEl.setAttribute("aria-hidden", "true");
    if (lbPrevFocus && typeof lbPrevFocus.focus === "function") {
      try { lbPrevFocus.focus(); } catch (_) {}
    }
    lbPrevFocus = null;
  }

  function initLightbox(main) {
    var anchors = Array.from(main.querySelectorAll("a.figure-original"));
    if (!anchors.length) return;
    lbItems = anchors.map(function (a) {
      var img = a.querySelector("img");
      return {
        src: a.getAttribute("href") || (img ? img.getAttribute("src") : ""),
        alt: img ? (img.getAttribute("alt") || "") : ""
      };
    });
    for (var i = 0; i < anchors.length; i++) {
      (function (idx, anchor) {
        anchor.addEventListener("click", function (ev) {
          if (ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey || ev.button !== 0) return;
          ev.preventDefault();
          lbPrevFocus = document.activeElement || anchor;
          ensureLightbox();
          showLbItem(idx);
          lbEl.setAttribute("aria-modal", "true");
          lbEl.removeAttribute("aria-hidden");
          lbEl.classList.add("is-open");
        });
      })(i, anchors[i]);
    }
    window.addEventListener("keydown", function (ev) {
      if (!lbEl || !lbEl.classList.contains("is-open")) return;
      if (ev.key === "Escape") closeLightbox();
      else if (ev.key === "ArrowLeft") showLbItem(lbIndex - 1);
      else if (ev.key === "ArrowRight") showLbItem(lbIndex + 1);
      else if (ev.key === "+" || ev.key === "=") { lbScale = Math.min(4.5, lbScale * 1.2); applyLbTransform(); }
      else if (ev.key === "-") { lbScale = Math.max(0.5, lbScale / 1.2); applyLbTransform(); }
      else if (ev.key === "0") resetLbTransform();
    });
  }

  /* ==================== 12. Embedded Interactive Lab Cards & postMessage Sync ==================== */
  var labFrames = [];
  var labMessageBound = false;

  var LAB_META = {
    array: {
      zh: "四麦波束形成交互实验室",
      en: "4-Mic Beamforming Interactive Lab"
    },
    doa: {
      zh: "DOA 声源定位与空间谱实验室",
      en: "DOA & Spatial Spectrum Lab"
    },
    aec: {
      zh: "声学回声消除（AEC）实验室",
      en: "Acoustic Echo Cancellation (AEC) Lab"
    },
    wpe: {
      zh: "盲去混响（WPE）实验室",
      en: "Blind Dereverberation (WPE) Lab"
    },
    separation: {
      zh: "盲源语音分离（ICA / AuxIVA）实验室",
      en: "Blind Speech Separation (ICA / AuxIVA) Lab"
    },
    tracking: {
      zh: "多目标声源追踪实验室",
      en: "Multi-Target Source Tracking Lab"
    },
    pipeline: {
      zh: "端到端管线与实时延迟实验室",
      en: "Pipeline & Real-Time Latency Lab"
    }
  };

  function detectLabId(href) {
    var m = String(href || "").match(/(array|doa|aec|wpe|separation|tracking|pipeline)-lab\.html(?:[?#]|$)/i);
    return m ? m[1].toLowerCase() : "";
  }

  function getLabLabels(labId) {
    var entry = LAB_META[labId];
    var name = entry
      ? (lang === "en" ? entry.en : entry.zh)
      : (lang === "en" ? "Interactive Browser Lab" : "浏览器交互实验室");
    return {
      title: name,
      expand: lang === "en" ? ("Open " + name + " Inline") : ("在本页展开" + name),
      collapse: lang === "en" ? ("Collapse " + name) : ("收起" + name)
    };
  }

  function buildLabEmbedUrl(rawHref) {
    try {
      var u = new URL(rawHref, window.location.href);
      u.searchParams.set("embed", "1");
      if (lang === "en") u.searchParams.set("lang", "en");
      return u.toString();
    } catch (_) {
      var sep = rawHref.indexOf("?") === -1 ? "?" : "&";
      var out = rawHref + sep + "embed=1";
      if (lang === "en" && !/[?&]lang=en(?:&|$)/i.test(out)) out += "&lang=en";
      return out;
    }
  }

  function buildLabExternalUrl(rawHref) {
    if (lang !== "en") return rawHref;
    try {
      var u = new URL(rawHref, window.location.href);
      if (!u.searchParams.has("lang")) u.searchParams.set("lang", "en");
      return u.toString();
    } catch (_) {
      return rawHref;
    }
  }

  function isRemoteHttpUrl(href) {
    return /^(?:https?:)?\/\//i.test(String(href || "").trim());
  }

  function collectAllLabFrames() {
    var set = new Set();
    var domFrames = document.querySelectorAll("iframe.masp-lab-frame");
    for (var i = 0; i < domFrames.length; i++) set.add(domFrames[i]);
    for (var j = 0; j < labFrames.length; j++) {
      if (labFrames[j] && labFrames[j].isConnected) set.add(labFrames[j]);
    }
    return Array.from(set);
  }

  function bindLabMessageListener() {
    if (labMessageBound) return;
    labMessageBound = true;
    window.addEventListener("message", function (ev) {
      var data = ev.data;
      if (!data || typeof data !== "object") return;
      if ((data.type === "masp:lab:resize" || data.type === "masp-lab-resize") && typeof data.height === "number" && data.height > 200) {
        var frames = collectAllLabFrames();
        var clampedH = Math.min(2400, Math.max(460, Math.ceil(data.height) + 16));
        for (var k = 0; k < frames.length; k++) {
          if (frames[k].contentWindow && frames[k].contentWindow === ev.source) {
            frames[k].style.height = clampedH + "px";
            break;
          }
        }
      } else if (data.type === "masp:audio:play" || data.type === "masp-audio-play") {
        if (window.MaspAudioStage && typeof window.MaspAudioStage.pauseAll === "function") {
          window.MaspAudioStage.pauseAll("lab-iframe");
        }
        var allFrames = collectAllLabFrames();
        for (var m = 0; m < allFrames.length; m++) {
          var win = allFrames[m].contentWindow;
          if (win && win !== ev.source) {
            try {
              win.postMessage({ type: "masp:audio:pause" }, "*");
            } catch (_) {}
          }
        }
      }
    });
  }

  function initLabCards(main) {
    var candidates = Array.from(main.querySelectorAll('.masp-lab-embed, a[href*="-lab.html"]'));
    var handledParagraphs = new Set();

    for (var i = 0; i < candidates.length; i++) {
      var el = candidates[i];
      if (el.closest(".masp-lab-card")) continue;
      var isExplicit = el.classList.contains("masp-lab-embed");
      var href = "";
      var hostParagraph = null;

      if (isExplicit) {
        href = el.getAttribute("data-lab-src") || "";
      } else {
        if (el.closest("table, td, th, nav")) continue;
        hostParagraph = el.closest("p");
        if (!hostParagraph || handledParagraphs.has(hostParagraph)) continue;
        var pTextLen = (hostParagraph.textContent || "").replace(/\s+/g, " ").trim().length;
        if (pTextLen > 420) continue;
        handledParagraphs.add(hostParagraph);

        // Prefer a local relative link over remote http(s) URLs when a paragraph links both
        var pLinks = Array.from(hostParagraph.querySelectorAll('a[href*="-lab.html"]'));
        for (var pIdx = 0; pIdx < pLinks.length; pIdx++) {
          var candHref = pLinks[pIdx].getAttribute("href") || "";
          if (!candHref) continue;
          if (!isRemoteHttpUrl(candHref)) {
            href = candHref;
            break;
          }
          if (!href) href = candHref;
        }
      }

      if (!href) continue;

      var labId = detectLabId(href);
      var labels = getLabLabels(labId);
      var embedSrc = buildLabEmbedUrl(href);
      var externalHref = buildLabExternalUrl(href);

      var card = document.createElement("div");
      card.className = "masp-lab-card";
      if (labId) card.dataset.labId = labId;
      var bar = document.createElement("div");
      bar.className = "masp-lab-bar";
      var toggleBtn = document.createElement("button");
      toggleBtn.type = "button";
      toggleBtn.className = "masp-mini-btn";
      toggleBtn.textContent = labels.expand;
      var extLink = document.createElement("a");
      extLink.href = externalHref;
      extLink.target = "_blank";
      extLink.rel = "noopener noreferrer";
      extLink.textContent = t("lab.open_tab");
      bar.appendChild(toggleBtn);
      bar.appendChild(extLink);
      card.appendChild(bar);

      var hostFrame = null;
      (function (srcUrl, cardEl, btn, labLabels) {
        btn.addEventListener("click", function () {
          if (hostFrame) {
            var idx = labFrames.indexOf(hostFrame);
            if (idx !== -1) labFrames.splice(idx, 1);
            hostFrame.remove();
            hostFrame = null;
            btn.textContent = labLabels.expand;
          } else {
            hostFrame = document.createElement("iframe");
            hostFrame.className = "masp-lab-frame";
            hostFrame.src = srcUrl;
            hostFrame.loading = "lazy";
            hostFrame.setAttribute("title", labLabels.title);
            cardEl.appendChild(hostFrame);
            labFrames.push(hostFrame);
            btn.textContent = labLabels.collapse;
          }
        });
      })(embedSrc, card, toggleBtn, labels);

      if (isExplicit) {
        el.innerHTML = "";
        el.appendChild(card);
      } else {
        hostParagraph.insertAdjacentElement("afterend", card);
      }
    }

    bindLabMessageListener();
  }

  function pauseLabIframes() {
    var frames = collectAllLabFrames();
    for (var i = 0; i < frames.length; i++) {
      try {
        if (frames[i].contentWindow) {
          frames[i].contentWindow.postMessage({ type: "masp:audio:pause" }, "*");
        }
      } catch (_) {}
    }
  }

  /* ==================== 13. Export & Boot ==================== */
  window.MaspSite = {
    lang: lang,
    isResearch: isResearch,
    assetBase: assetBase,
    siteRootPrefix: siteRootPrefix,
    repoRootBase: repoRootBase,
    t: t,
    onMathReady: onMathReady,
    typesetSerial: typesetSerial,
    ensureVisibleForTarget: ensureVisibleForTarget,
    loadScriptOnce: loadScriptOnce,
    toast: toast,
    copyText: copyText,
    openSourceDrawer: openSourceDrawer,
    resolveSiteHref: resolveSiteHref,
    getTrackMode: function () { return currentTrackMode; },
    setTrackMode: setTrackMode,
    pauseLabIframes: pauseLabIframes
  };

  function boot() {
    bindDetailsMathTypeset();
    bindInPageHashNavigation();
    initSidebarAccordion();
    var main = document.querySelector(".main");
    if (main) {
      initTrackRegions(main);
      initRightToc(main);
      initExerciseFoldingAndProgress(main);
      initCodeBlocks(main);
      initSourceLinks(main);
      initLightbox(main);
      initLabCards(main);
    }
    initTopbarAndProgress();
    updateScrollProgressAndSpy();
    checkHashVisibility(false);

    window.addEventListener("scroll", updateScrollProgressAndSpy, { passive: true });
    window.addEventListener("resize", updateScrollProgressAndSpy, { passive: true });
    window.addEventListener("hashchange", function () { checkHashVisibility(true); });
    window.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape" && srcDrawerEl && srcDrawerEl.classList.contains("is-open")) {
        srcDrawerEl.classList.remove("is-open");
      }
    });
    scheduleMathReadyWatch();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
