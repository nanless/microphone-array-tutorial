"""Tests for Phase 0 v2.0 frontend, Markdown <details>, MathJax serial queue, and i18n SSOT."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts import build_markdown_helpers as md_helpers
from scripts import build_site_data, frontend_check

ROOT = Path(__file__).resolve().parent.parent


class MarkdownDetailsTests(unittest.TestCase):
    """Verify md_in_html support and safe markdown='1' injection on <details>."""

    def test_md_in_html_enabled_in_extensions(self) -> None:
        self.assertIn("md_in_html", md_helpers.MARKDOWN_EXTENSIONS)

    def test_details_renders_headings_tables_lists_and_math_without_explicit_attr(self) -> None:
        source = (
            '<details class="tutorial-details">\n'
            "<summary>点击展开推导与算例</summary>\n\n"
            "#### 关键推导步骤\n\n"
            "| 符号 | 公式 | 说明 |\n"
            "|---|---|---|\n"
            "| 功率谱 | $|X(f)|^2$ | 含竖线公式 |\n"
            "| 比较 | $a < b$ | 含小于号 |\n\n"
            "- 第一步：对齐时延 $\\tau_{21}$\n"
            "- 第二步：合并输出\n\n"
            "$$\n"
            "y[n] = \\frac{1}{2}(x_1[n] + x_2[n]) < C\n"
            "$$\n"
            "</details>\n"
        )
        html = md_helpers.render_markdown(source)
        self.assertIn('<details class="tutorial-details">', html)
        self.assertNotIn('markdown="1"', html)
        self.assertIn("<summary>点击展开推导与算例</summary>", html)
        self.assertIn("<h4>关键推导步骤</h4>", html)
        self.assertIn("<table>", html)
        self.assertIn("<td>$|X(f)|^2$</td>", html)
        self.assertIn("<td>$a \\lt  b$</td>", html)
        self.assertIn("<ul>", html)
        self.assertIn("<li>第一步：对齐时延 $\\tau_{21}$</li>", html)
        self.assertIn("y[n] = \\frac{1}{2}(x_1[n] + x_2[n]) \\lt  C", html)

    def test_details_injection_preserves_existing_attr_and_skips_code_and_comments(self) -> None:
        source = (
            "```html\n"
            "<details><summary>代码里的标签不动</summary></details>\n"
            "```\n\n"
            "行内代码 `<details><summary>inline</summary></details>` 也不动。\n\n"
            "<!-- <details><summary>comment</summary></details> -->\n\n"
            '<details markdown="block" class="keep">\n'
            "<summary>已有属性</summary>\n\n"
            "**粗体**\n"
            "</details>\n\n"
            "<details>\n"
            "<summary>普通折叠</summary>\n\n"
            "1. 条目一\n"
            "2. 条目二\n"
            "</details>\n"
        )
        preprocessed = md_helpers.ensure_details_markdown(source)
        self.assertIn("<details><summary>代码里的标签不动</summary></details>", preprocessed)
        self.assertIn("`<details><summary>inline</summary></details>`", preprocessed)
        self.assertIn("<!-- <details><summary>comment</summary></details> -->", preprocessed)
        self.assertIn('<details markdown="block" class="keep">', preprocessed)
        self.assertEqual(preprocessed.count('markdown="1"'), 1)

        html = md_helpers.render_markdown(source)
        self.assertIn("&lt;details&gt;&lt;summary&gt;代码里的标签不动&lt;/summary&gt;&lt;/details&gt;", html)
        self.assertIn("<code>&lt;details&gt;&lt;summary&gt;inline&lt;/summary&gt;&lt;/details&gt;</code>", html)
        self.assertIn("<strong>粗体</strong>", html)
        self.assertIn("<ol>", html)
        self.assertIn("<li>条目一</li>", html)

    def test_nested_details_and_heading_extraction(self) -> None:
        source = (
            '<details class="tutorial-details">\n'
            "<summary>外层</summary>\n\n"
            "### 折叠内小节\n\n"
            "<details>\n"
            "<summary>内层提示</summary>\n\n"
            "内层公式 $x_1 < x_2$\n"
            "</details>\n"
            "</details>\n"
        )
        html = md_helpers.render_markdown(source)
        self.assertIn("<h3>折叠内小节</h3>", html)
        self.assertIn("$x_1 \\lt  x_2$", html)
        self.assertEqual(html.count("<details"), 2)
        headings = md_helpers.parsed_markdown_headings(source)
        self.assertIn((3, "折叠内小节"), headings)


class I18nSSOTAndCopyCleanupTests(unittest.TestCase):
    """Verify scripts/i18n/{zh,en}.json is the sole SSOT with cleaned copy and fixed tracks."""

    def test_frontend_check_i18n_passes(self) -> None:
        res = frontend_check.check_i18n(ROOT, require_all=True)
        self.assertEqual(res.status, "PASS", msg=f"{res.summary}: {res.details}")

    def test_track_names_and_jargon_cleanup(self) -> None:
        zh = build_site_data.load_i18n(ROOT, "zh")
        en = build_site_data.load_i18n(ROOT, "en")

        # Reading track 3-tier naming (fixed misleading "精读")
        self.assertEqual(zh["track.core"], "速览主干")
        self.assertEqual(zh["track.standard"], "标准完整")
        self.assertEqual(zh["track.full"], "深度研究")
        self.assertEqual(en["track.core"], "Quick Core")
        self.assertEqual(en["track.standard"], "Standard")
        self.assertEqual(en["track.full"], "Deep Dive")

        # Verify nested and flat keys come from the exact same SSOT value
        self.assertEqual(zh["track.core"], zh["siteUi"]["readingTrack"]["modes"]["core"])  # type: ignore[index]
        self.assertEqual(en["track.core"], en["siteUi"]["readingTrack"]["modes"]["core"])  # type: ignore[index]
        self.assertEqual(zh["conv.title"], zh["siteUi"]["conventionsDrawer"]["title"])  # type: ignore[index]
        self.assertEqual(en["conv.title"], en["siteUi"]["conventionsDrawer"]["title"])  # type: ignore[index]

        # Jargon removed from both zh.json and en.json
        zh_raw = (ROOT / "scripts" / "i18n" / "zh.json").read_text(encoding="utf-8")
        en_raw = (ROOT / "scripts" / "i18n" / "en.json").read_text(encoding="utf-8")
        for forbidden_zh in ("高危约定防撞抽屉", "分类胶囊", "原地查看源码", "航迹生命周期", '"core": "精读"'):
            self.assertNotIn(forbidden_zh, zh_raw)
        self.assertNotIn("monograph", en_raw.lower())

    def test_load_i18n_tracks_json_mutations_with_zero_hardcoded_drift(self) -> None:
        with tempfile.TemporaryDirectory(prefix="masp_i18n_ssot_") as tmp:
            tmp_root = Path(tmp)
            i18n_dir = tmp_root / "scripts" / "i18n"
            i18n_dir.mkdir(parents=True)
            zh_data = json.loads((ROOT / "scripts" / "i18n" / "zh.json").read_text(encoding="utf-8"))
            en_data = json.loads((ROOT / "scripts" / "i18n" / "en.json").read_text(encoding="utf-8"))
            zh_data["siteUi"]["readingTrack"]["modes"]["core"] = "自定义核心轨"
            zh_data["siteUi"]["conventionsDrawer"]["title"] = "自定义符号面板"
            en_data["siteUi"]["readingTrack"]["modes"]["core"] = "Custom Core"
            (i18n_dir / "zh.json").write_text(json.dumps(zh_data, ensure_ascii=False), encoding="utf-8")
            (i18n_dir / "en.json").write_text(json.dumps(en_data, ensure_ascii=False), encoding="utf-8")

            loaded_zh = build_site_data.load_i18n(tmp_root, "zh")
            loaded_en = build_site_data.load_i18n(tmp_root, "en")
            self.assertEqual(loaded_zh["track.core"], "自定义核心轨")
            self.assertEqual(loaded_zh["conv.title"], "自定义符号面板")
            self.assertEqual(loaded_en["track.core"], "Custom Core")

            # Missing SSOT file raises FileNotFoundError instead of falling back to stale strings
            (i18n_dir / "zh.json").unlink()
            with self.assertRaises(FileNotFoundError):
                build_site_data.load_i18n(tmp_root, "zh")

    def test_no_hardcoded_default_i18n_dict_in_build_site_data(self) -> None:
        self.assertFalse(hasattr(build_site_data, "DEFAULT_I18N"))


class AppJsAndStyleTests(unittest.TestCase):
    """Verify app.js serial MathJax queue, default track, hash-to-details, sidebar accordion, and CSS."""

    def test_style_css_includes_v2_components_without_orphan_dark_theme(self) -> None:
        css = (ROOT / "scripts" / "site_assets" / "style.css").read_text(encoding="utf-8")
        for selector in (
            "details.tutorial-details",
            "details.tutorial-hint",
            ".math-microcard",
            ".chapter-bridge",
            ".solution-link-card",
            "details.masp-side-vol",
        ):
            self.assertIn(selector, css)
        self.assertNotIn('[data-theme="dark"]', css)
        self.assertNotIn("prefers-color-scheme: dark", css)

    @unittest.skipUnless(shutil.which("node"), "Node.js required to execute app.js behavioral test")
    def test_app_js_serial_typeset_default_track_and_hash_details_in_node(self) -> None:
        app_js_path = (ROOT / "scripts" / "site_assets" / "app.js").resolve()
        harness = r"""
const fs = require("fs");
const vm = require("vm");

function makeEl(tag, attrs = {}) {
  const listeners = new Map();
  const classSet = new Set((attrs.className || "").split(/\s+/).filter(Boolean));
  const el = {
    nodeType: 1,
    tagName: tag.toUpperCase(),
    id: attrs.id || "",
    open: Boolean(attrs.open),
    hidden: false,
    isConnected: true,
    dataset: {},
    style: {},
    attributes: Object.assign({}, attrs.attributes || {}),
    children: [],
    parentElement: null,
    parentNode: null,
    _text: attrs.text || "",
    _scrolled: 0,
    get textContent() { return this._text; },
    set textContent(v) { this._text = String(v); },
    get innerHTML() { return this._innerHTML || ""; },
    set innerHTML(v) {
      this._innerHTML = String(v);
      if (this._innerHTML === "") this.children = [];
    },
    get className() { return Array.from(classSet).join(" "); },
    set className(v) { classSet.clear(); String(v).split(/\s+/).filter(Boolean).forEach(c => classSet.add(c)); },
    classList: {
      add: (...cs) => cs.forEach(c => classSet.add(c)),
      remove: (...cs) => cs.forEach(c => classSet.delete(c)),
      contains: c => classSet.has(c),
      toggle: (c, force) => {
        if (force === undefined) {
          if (classSet.has(c)) { classSet.delete(c); return false; }
          classSet.add(c); return true;
        }
        if (force) classSet.add(c); else classSet.delete(c);
        return Boolean(force);
      }
    },
    getAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attributes, k) ? this.attributes[k] : null; },
    setAttribute(k, v) { this.attributes[k] = String(v); },
    removeAttribute(k) { delete this.attributes[k]; },
    hasAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attributes, k); },
    appendChild(child) {
      if (child && child._isFrag) {
        child.children.forEach(c => this.appendChild(c));
        return child;
      }
      child.parentElement = this;
      child.parentNode = this;
      this.children.push(child);
      return child;
    },
    insertBefore(node, ref) {
      node.parentElement = this;
      node.parentNode = this;
      const idx = this.children.indexOf(ref);
      if (idx === -1) this.children.push(node);
      else this.children.splice(idx, 0, node);
      return node;
    },
    prepend(node) { return this.insertBefore(node, this.children[0] || null); },
    addEventListener(type, fn, capture) {
      const key = type + (capture ? ":cap" : "");
      if (!listeners.has(key)) listeners.set(key, []);
      listeners.get(key).push(fn);
    },
    dispatch(type, ev = {}) {
      const target = ev.target || this;
      const eventObj = Object.assign({ target, defaultPrevented: false, preventDefault() { this.defaultPrevented = true; } }, ev);
      for (const fn of (listeners.get(type + ":cap") || [])) fn(eventObj);
      for (const fn of (listeners.get(type) || [])) fn(eventObj);
    },
    querySelectorAll(sel) {
      const out = [];
      const walk = (node) => {
        for (const c of (node.children || [])) {
          if (matches(c, sel)) out.push(c);
          walk(c);
        }
      };
      walk(this);
      return out;
    },
    querySelector(sel) { return this.querySelectorAll(sel)[0] || null; },
    closest(sel) {
      let cur = this;
      while (cur) {
        if (matches(cur, sel)) return cur;
        cur = cur.parentElement;
      }
      return null;
    },
    contains(other) {
      let cur = other;
      while (cur) { if (cur === this) return true; cur = cur.parentElement; }
      return false;
    },
    getBoundingClientRect() { return { top: 0, bottom: 48, height: 48, left: 0, width: 100 }; },
    scrollIntoView(opts) { this._scrolled += 1; this._scrollOpts = opts; },
    get offsetWidth() { return 100; }
  };
  return el;
}

function matches(el, sel) {
  if (!el || el.nodeType !== 1) return false;
  if (sel === ".main") return el.classList.contains("main");
  if (sel === ".topbar") return el.classList.contains("topbar");
  if (sel === ".wrap") return el.classList.contains("wrap");
  if (sel === ".wrap > nav.side") return el.tagName === "NAV" && el.classList.contains("side");
  if (sel === "a[href]") return el.tagName === "A" && el.hasAttribute("href");
  if (sel === ".masp-track-hidden") return el.classList.contains("masp-track-hidden");
  if (sel === ".masp-track-btn") return el.classList.contains("masp-track-btn");
  if (sel === ".masp-progress") return el.classList.contains("masp-progress");
  if (sel === ".masp-side-toggle") return el.classList.contains("masp-side-toggle");
  if (sel === ".topbar-tools") return el.classList.contains("topbar-tools");
  if (sel === ".lang-switch") return el.classList.contains("lang-switch");
  if (sel === ".masp-track-group") return el.classList.contains("masp-track-group");
  if (sel === "details.masp-side-vol") return el.tagName === "DETAILS" && el.classList.contains("masp-side-vol");
  return false;
}

function runScenario({ search = "", hash = "", storedTrack = null }) {
  const storage = new Map();
  if (storedTrack !== null) storage.set("masp_track_mode_v1", storedTrack);

  const body = makeEl("body");
  const wrap = makeEl("div", { className: "wrap" });
  const side = makeEl("nav", { className: "side" });
  const chapSpecs = [
    { href: "index.html", text: "🏠 导读与导航（首页）" },
    { href: "01_problem-definition.html", text: "第 1 章 · 问题定义" },
    { href: null, text: "第 5 章 · 波束形成", cur: true },
    { href: "10_engineering-practice.html", text: "第 10 章 · 工程实现" },
    { href: "16_appendix-symbols-math.html", text: "第 16 章 · 附录 A" },
    { href: "research/index.html", text: "源码研究" },
  ];
  for (const spec of chapSpecs) {
    const d = makeEl("div", { className: spec.cur ? "chap cur" : "chap", text: spec.text });
    if (spec.cur) d.setAttribute("aria-current", "page");
    if (spec.href) {
      const a = makeEl("a", { text: spec.text, attributes: { href: spec.href } });
      d.appendChild(a);
    }
    side.appendChild(d);
  }
  const main = makeEl("main", { className: "main" });
  const outerDet = makeEl("details", { className: "tutorial-details", open: false });
  const innerDet = makeEl("details", { open: false });
  const targetAnchor = makeEl("div", { id: "deep-proof", text: "$x = y$" });
  innerDet.appendChild(targetAnchor);
  outerDet.appendChild(innerDet);
  main.appendChild(outerDet);
  wrap.appendChild(side);
  wrap.appendChild(main);
  body.appendChild(wrap);

  const docListeners = new Map();
  const winListeners = new Map();

  let inFlight = 0;
  let maxConcurrent = 0;
  const typesetOrder = [];
  let callCounter = 0;

  const document = {
    readyState: "complete",
    documentElement: { lang: "zh-CN", scrollHeight: 2000, style: { setProperty() {} } },
    body,
    head: makeEl("head"),
    createElement: (tag) => makeEl(tag),
    createDocumentFragment: () => ({ _isFrag: true, children: [], appendChild(c) { this.children.push(c); return c; } }),
    querySelector: (sel) => body.querySelector(sel),
    querySelectorAll: (sel) => body.querySelectorAll(sel),
    getElementById: (id) => (id === "deep-proof" ? targetAnchor : null),
    getElementsByName: () => [],
    addEventListener(type, fn, capture) {
      const key = type + (capture ? ":cap" : "");
      if (!docListeners.has(key)) docListeners.set(key, []);
      docListeners.get(key).push(fn);
    },
    dispatch(type, ev) {
      for (const fn of (docListeners.get(type + ":cap") || [])) fn(ev);
      for (const fn of (docListeners.get(type) || [])) fn(ev);
    }
  };

  const sandbox = {
    console,
    setTimeout,
    clearTimeout,
    Promise,
    URL,
    URLSearchParams,
    CustomEvent: function (t) { this.type = t; },
    localStorage: {
      getItem: (k) => (storage.has(k) ? storage.get(k) : null),
      setItem: (k, v) => storage.set(k, String(v))
    },
    location: { pathname: "/site/05_beamforming.html", search, hash, protocol: "http:", href: "http://127.0.0.1:8000/site/05_beamforming.html" + search + hash },
    history: { pushState() {} },
    navigator: {},
    document,
    innerHeight: 900,
    scrollY: 0,
    getComputedStyle: () => ({ getPropertyValue: () => "48px" }),
    MathJax: {
      startup: { promise: Promise.resolve() },
      typesetPromise(nodes) {
        const id = ++callCounter;
        inFlight += 1;
        maxConcurrent = Math.max(maxConcurrent, inFlight);
        typesetOrder.push("start:" + id + ":" + (nodes ? nodes.length : "all"));
        return new Promise((resolve, reject) => {
          setTimeout(() => {
            inFlight -= 1;
            typesetOrder.push("end:" + id);
            if (nodes && nodes[0] && nodes[0].id === "poison") {
              reject(new Error("simulated mathjax error"));
            } else {
              resolve();
            }
          }, 15);
        });
      }
    },
    addEventListener(type, fn) {
      if (!winListeners.has(type)) winListeners.set(type, []);
      winListeners.get(type).push(fn);
    },
    dispatchEvent() {}
  };
  sandbox.window = sandbox;

  vm.runInNewContext(fs.readFileSync(process.argv[1], "utf8"), sandbox);
  return { sandbox, document, side, outerDet, innerDet, targetAnchor, getMetrics: () => ({ maxConcurrent, typesetOrder }) };
}

(async () => {
  // 1. Default track is "standard", sidebar accordion groups volumes and opens current vol ("core")
  const s1 = runScenario({ hash: "#deep-proof" });
  if (s1.sandbox.MaspSite.getTrackMode() !== "standard") {
    throw new Error("Expected default track standard, got " + s1.sandbox.MaspSite.getTrackMode());
  }
  const vols = s1.side.querySelectorAll("details.masp-side-vol");
  if (vols.length !== 5) throw new Error("Expected 5 sidebar volumes, got " + vols.length);
  const coreVol = vols.find(v => v.dataset.volId === "core");
  const foundVol = vols.find(v => v.dataset.volId === "foundations");
  if (!coreVol || !coreVol.open) throw new Error("Expected current volume 'core' to be open");
  if (!foundVol || foundVol.open) throw new Error("Expected non-current volume 'foundations' to be collapsed by default");

  // 2. Hash inside closed nested <details> auto-opens all ancestors and scrolls smoothly after serial typeset
  await s1.sandbox.MaspSite.typesetSerial();
  if (!s1.outerDet.open || !s1.innerDet.open) throw new Error("Nested <details> did not expand for hash target");
  if (s1.targetAnchor._scrolled < 1 || !s1.targetAnchor._scrollOpts || s1.targetAnchor._scrollOpts.behavior !== "smooth") {
    throw new Error("Expected smooth scrollIntoView after expanding closed details");
  }

  // 3. Serial queue never runs concurrently & recovers from a failed batch
  const poison = s1.document.createElement("div");
  poison.id = "poison";
  const okEl = s1.document.createElement("div");
  okEl.id = "ok-after-poison";
  const p1 = s1.sandbox.MaspSite.typesetSerial([s1.outerDet]);
  const p2 = s1.sandbox.MaspSite.typesetSerial([poison]);
  const p3 = s1.sandbox.MaspSite.typesetSerial([okEl]);
  await Promise.all([p1, p2, p3]);
  const m = s1.getMetrics();
  if (m.maxConcurrent !== 1) throw new Error("Expected maxConcurrent===1, got " + m.maxConcurrent);
  // Check strict start/end alternation
  for (let i = 0; i < m.typesetOrder.length; i += 2) {
    if (!m.typesetOrder[i].startsWith("start:") || !m.typesetOrder[i + 1].startsWith("end:")) {
      throw new Error("Typeset calls overlapped: " + JSON.stringify(m.typesetOrder));
    }
  }

  // 4. Toggle event on an arbitrary <details> triggers serial typeset
  const beforeCount = m.typesetOrder.length;
  const freshDet = s1.document.createElement("details");
  freshDet.open = true;
  s1.document.dispatch("toggle", { target: freshDet });
  await s1.sandbox.MaspSite.typesetSerial();
  if (s1.getMetrics().typesetOrder.length <= beforeCount) {
    throw new Error("Expected <details> toggle open to enqueue typesetSerial");
  }

  // 5. localStorage legacy value compatibility & URL ?track= override
  const s2 = runScenario({ storedTrack: "full" });
  if (s2.sandbox.MaspSite.getTrackMode() !== "full") {
    throw new Error("Expected localStorage 'full' to be respected");
  }
  const s3 = runScenario({ storedTrack: "full", search: "?track=core" });
  if (s3.sandbox.MaspSite.getTrackMode() !== "core") {
    throw new Error("Expected URL ?track=core to override localStorage");
  }

  console.log("NODE_APP_JS_OK", JSON.stringify({ vols: vols.length, maxConcurrent: m.maxConcurrent, calls: m.typesetOrder.length / 2 }));
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
"""
        proc = subprocess.run(
            ["node", "-e", harness, str(app_js_path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=20,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
        self.assertIn("NODE_APP_JS_OK", proc.stdout)

    @unittest.skipUnless(shutil.which("node"), "Node.js required to execute app.js subdir/lab/micro_toys test")
    def test_app_js_subdir_paths_sidebar_separation_lab_and_micro_toys_in_node(self) -> None:
        app_js_path = (ROOT / "scripts" / "site_assets" / "app.js").resolve()
        search_js_path = (ROOT / "scripts" / "site_assets" / "search.js").resolve()
        glossary_js_path = (ROOT / "scripts" / "site_assets" / "glossary.js").resolve()
        audio_js_path = (ROOT / "scripts" / "site_assets" / "audio_compare.js").resolve()
        sep_lab_path = (ROOT / "scripts" / "labs" / "separation_lab.js").resolve()
        harness = r"""
const fs = require("fs");
const vm = require("vm");

function makeEl(tag, attrs = {}) {
  const listeners = new Map();
  const classSet = new Set((attrs.className || "").split(/\s+/).filter(Boolean));
  const el = {
    nodeType: 1,
    tagName: tag.toUpperCase(),
    id: attrs.id || "",
    open: Boolean(attrs.open),
    hidden: false,
    isConnected: true,
    dataset: Object.assign({}, attrs.dataset || {}),
    style: {},
    attributes: Object.assign({}, attrs.attributes || {}),
    children: [],
    parentElement: null,
    parentNode: null,
    _text: attrs.text || "",
    get textContent() {
      if (this._text) return this._text;
      return this.children.map(c => c.textContent || "").join("");
    },
    set textContent(v) { this._text = String(v); },
    get innerHTML() { return this._innerHTML || ""; },
    set innerHTML(v) {
      this._innerHTML = String(v);
      if (this._innerHTML === "") this.children = [];
    },
    get className() { return Array.from(classSet).join(" "); },
    set className(v) { classSet.clear(); String(v).split(/\s+/).filter(Boolean).forEach(c => classSet.add(c)); },
    classList: {
      add: (...cs) => cs.forEach(c => classSet.add(c)),
      remove: (...cs) => cs.forEach(c => classSet.delete(c)),
      contains: c => classSet.has(c),
      toggle: (c, force) => {
        if (force === undefined) {
          if (classSet.has(c)) { classSet.delete(c); return false; }
          classSet.add(c); return true;
        }
        if (force) classSet.add(c); else classSet.delete(c);
        return Boolean(force);
      }
    },
    getAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attributes, k) ? this.attributes[k] : null; },
    setAttribute(k, v) { this.attributes[k] = String(v); },
    removeAttribute(k) { delete this.attributes[k]; },
    hasAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attributes, k); },
    appendChild(child) {
      if (child && child._isFrag) {
        child.children.forEach(c => this.appendChild(c));
        return child;
      }
      child.parentElement = this;
      child.parentNode = this;
      this.children.push(child);
      return child;
    },
    insertBefore(node, ref) {
      node.parentElement = this;
      node.parentNode = this;
      const idx = this.children.indexOf(ref);
      if (idx === -1) this.children.push(node);
      else this.children.splice(idx, 0, node);
      return node;
    },
    insertAdjacentElement(pos, node) {
      if (!this.parentNode) return node;
      const idx = this.parentNode.children.indexOf(this);
      if (pos === "afterend") {
        node.parentElement = this.parentNode;
        node.parentNode = this.parentNode;
        this.parentNode.children.splice(idx + 1, 0, node);
      }
      return node;
    },
    prepend(node) { return this.insertBefore(node, this.children[0] || null); },
    get nextElementSibling() {
      if (!this.parentNode) return null;
      const idx = this.parentNode.children.indexOf(this);
      return idx >= 0 && idx + 1 < this.parentNode.children.length ? this.parentNode.children[idx + 1] : null;
    },
    addEventListener(type, fn, capture) {
      const key = type + (capture ? ":cap" : "");
      if (!listeners.has(key)) listeners.set(key, []);
      listeners.get(key).push(fn);
    },
    click() {
      for (const fn of (listeners.get("click") || [])) fn({ target: this, preventDefault() {} });
    },
    querySelectorAll(sel) {
      const parts = sel.split(",").map(s => s.trim()).filter(Boolean);
      const out = [];
      const walk = (node) => {
        for (const c of (node.children || [])) {
          if (parts.some(p => matches(c, p))) out.push(c);
          walk(c);
        }
      };
      walk(this);
      return out;
    },
    querySelector(sel) { return this.querySelectorAll(sel)[0] || null; },
    closest(sel) {
      const parts = sel.split(",").map(s => s.trim()).filter(Boolean);
      let cur = this;
      while (cur) {
        if (parts.some(p => matches(cur, p))) return cur;
        cur = cur.parentElement;
      }
      return null;
    },
    contains(other) {
      let cur = other;
      while (cur) { if (cur === this) return true; cur = cur.parentElement; }
      return false;
    },
    getBoundingClientRect() { return { top: 0, bottom: 48, height: 48, left: 0, width: 100 }; },
    get offsetWidth() { return 100; }
  };
  return el;
}

function matches(el, sel) {
  if (!el || el.nodeType !== 1) return false;
  if (sel === ".main") return el.classList.contains("main");
  if (sel === ".topbar") return el.classList.contains("topbar");
  if (sel === ".wrap") return el.classList.contains("wrap");
  if (sel === ".wrap > nav.side") return el.tagName === "NAV" && el.classList.contains("side");
  if (sel === "a[href]") return el.tagName === "A" && el.hasAttribute("href");
  if (sel === 'a[href*="-lab.html"]') return el.tagName === "A" && (el.getAttribute("href") || "").includes("-lab.html");
  if (sel === ".masp-lab-embed") return el.classList.contains("masp-lab-embed");
  if (sel === ".masp-lab-card") return el.classList.contains("masp-lab-card");
  if (sel === ".masp-src-trigger") return el.classList.contains("masp-src-trigger");
  if (sel === ".masp-src-drawer") return el.classList.contains("masp-src-drawer");
  if (sel === ".masp-ab-deck") return el.classList.contains("masp-ab-deck");
  if (sel === "pre") return el.tagName === "PRE";
  if (sel === "p") return el.tagName === "P";
  if (sel === "table") return el.tagName === "TABLE";
  if (sel === "td") return el.tagName === "TD";
  if (sel === "th") return el.tagName === "TH";
  if (sel === "nav") return el.tagName === "NAV";
  if (sel === "button") return el.tagName === "BUTTON";
  if (sel === "details.masp-side-vol") return el.tagName === "DETAILS" && el.classList.contains("masp-side-vol");
  if (sel === ".chap") return el.classList.contains("chap");
  return false;
}

function bootApp({ lang = "zh-CN", pathname, assetPrefix, pageId, chapSpecs, mainBuilder }) {
  const body = makeEl("body", { attributes: { "data-asset-prefix": assetPrefix, "data-page-id": pageId }, dataset: { pageId } });
  const wrap = makeEl("div", { className: "wrap" });
  const side = makeEl("nav", { className: "side" });
  for (const spec of chapSpecs) {
    const d = makeEl("div", { className: spec.cur ? "chap cur" : "chap", text: spec.href ? "" : spec.text });
    if (spec.cur) d.setAttribute("aria-current", "page");
    if (spec.href) {
      d.appendChild(makeEl("a", { text: spec.text, attributes: { href: spec.href } }));
    }
    side.appendChild(d);
  }
  const main = makeEl("main", { className: "main" });
  if (mainBuilder) mainBuilder(main);
  wrap.appendChild(side);
  wrap.appendChild(main);
  body.appendChild(wrap);

  const fetched = [];
  const docElAttrs = { "data-asset-prefix": assetPrefix, "data-page-id": pageId };
  const document = {
    readyState: "complete",
    documentElement: {
      lang,
      scrollHeight: 1600,
      style: { setProperty() {} },
      getAttribute(k) { return Object.prototype.hasOwnProperty.call(docElAttrs, k) ? docElAttrs[k] : null; }
    },
    body,
    head: makeEl("head"),
    createElement: (tag) => makeEl(tag),
    createDocumentFragment: () => ({ _isFrag: true, children: [], appendChild(c) { this.children.push(c); return c; } }),
    querySelector: (sel) => body.querySelector(sel),
    querySelectorAll: (sel) => body.querySelectorAll(sel),
    getElementById: () => null,
    getElementsByName: () => [],
    addEventListener() {}
  };

  const sandbox = {
    console,
    setTimeout,
    clearTimeout,
    Promise,
    URL,
    URLSearchParams,
    CustomEvent: function (t) { this.type = t; },
    localStorage: { getItem: () => null, setItem() {} },
    location: { pathname, search: "", hash: "", protocol: "http:", href: "http://127.0.0.1:8000" + pathname },
    history: { pushState() {} },
    navigator: {},
    document,
    innerHeight: 900,
    scrollY: 0,
    getComputedStyle: () => ({ getPropertyValue: () => "48px" }),
    fetch: (url) => {
      fetched.push(url);
      return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("print('ok')\n") });
    },
    addEventListener() {},
    dispatchEvent() {}
  };
  sandbox.window = sandbox;
  vm.runInNewContext(fs.readFileSync(process.argv[1], "utf8"), sandbox);
  return { sandbox, side, main, fetched };
}

// 1. Depth-1 page: deep-dives/math-toolbox.html (data-asset-prefix="../assets/")
const d1 = bootApp({
  pathname: "/site/deep-dives/math-toolbox.html",
  assetPrefix: "../assets/",
  pageId: "deep-dives/math-toolbox",
  chapSpecs: [
    { href: "../index.html", text: "🏠 导读与导航（首页）" },
    { href: "index.html", text: "进阶深度与数学急救手册总览" },
    { href: null, text: "统一数学急救工具箱", cur: true },
    { href: "../solutions/index.html", text: "独立题解与排错库" },
    { href: "../ecosystem/frontiers.html", text: "活体生态年鉴" },
    { href: "../micro_toys/index.html", text: "纯 NumPy 微玩具" },
    { href: "../research/index.html", text: "源码研究" },
    { href: "../00a_quickstart.html", text: "入门前哨" },
    { href: "../05_beamforming.html", text: "第 5 章 · 波束形成" },
    { href: "../10_engineering-practice.html", text: "第 10 章 · 工程实现" },
    { href: "../16_appendix-symbols-math.html", text: "第 16 章 · 附录 A" },
    { href: "../../dist/microphone-array-tutorial.pdf", text: "合订本 PDF" },
  ],
  mainBuilder(main) {
    const pLab = makeEl("p");
    pLab.appendChild(makeEl("a", { text: "盲源分离交互实验室", attributes: { href: "../../assets/readme/lab/separation-lab.html" } }));
    main.appendChild(pLab);

    const pToy = makeEl("p");
    pToy.appendChild(makeEl("a", { text: "toy01_two_mic_align.py", attributes: { href: "../../micro_toys/toy01_two_mic_align.py" } }));
    pToy.appendChild(makeEl("a", { text: "toy09_ica_kurtosis_perm.py", attributes: { href: "https://github.com/nanless/microphone-array-tutorial/blob/main/micro_toys/toy09_ica_kurtosis_perm.py" } }));
    main.appendChild(pToy);
  }
});

if (d1.sandbox.MaspSite.assetBase !== "../assets/") throw new Error("d1 assetBase mismatch: " + d1.sandbox.MaspSite.assetBase);
if (d1.sandbox.MaspSite.siteRootPrefix !== "../") throw new Error("d1 siteRootPrefix mismatch: " + d1.sandbox.MaspSite.siteRootPrefix);
if (d1.sandbox.MaspSite.repoRootBase !== "../../") throw new Error("d1 repoRootBase mismatch: " + d1.sandbox.MaspSite.repoRootBase);
if (d1.sandbox.MaspSite.resolveSiteHref("16_appendix-symbols-math.html#sec-16-2") !== "../16_appendix-symbols-math.html#sec-16-2") {
  throw new Error("d1 resolveSiteHref chapter failed");
}
if (d1.sandbox.MaspSite.resolveSiteHref("research/index.html") !== "../research/index.html") {
  throw new Error("d1 resolveSiteHref research failed");
}
// Sidebar checks on depth-1
const d1TopHome = d1.side.children.filter(c => c.classList && c.classList.contains("chap"));
if (d1TopHome.length !== 1 || !d1TopHome[0].textContent.includes("导读与导航")) {
  throw new Error("d1 expected exactly 1 home chap outside volumes, got " + d1TopHome.length);
}
const d1Vols = d1.side.querySelectorAll("details.masp-side-vol");
const d1Res = d1Vols.find(v => v.dataset.volId === "resources");
if (!d1Res || !d1Res.open) throw new Error("d1 resources volume should exist and be open");
const d1ResChaps = d1Res.querySelectorAll(".chap");
if (d1ResChaps.length !== 7) throw new Error("d1 resources volume expected 7 items (deep-dives index/cur + solutions/ecosystem/micro_toys/research/pdf), got " + d1ResChaps.length);

// Separation lab card check
const labCards = d1.main.querySelectorAll(".masp-lab-card");
if (labCards.length !== 1 || labCards[0].dataset.labId !== "separation") {
  throw new Error("Expected separation lab card with data-lab-id='separation'");
}
const labBtn = labCards[0].querySelector("button");
if (!labBtn || !labBtn.textContent.includes("盲源语音分离")) {
  throw new Error("Unexpected separation lab button text: " + (labBtn && labBtn.textContent));
}

// micro_toys source viewer buttons check
const srcTriggers = d1.main.querySelectorAll(".masp-src-trigger");
if (srcTriggers.length !== 2) throw new Error("Expected 2 micro_toys source viewer buttons, got " + srcTriggers.length);
srcTriggers[0].click();
if (d1.fetched[0] !== "../../micro_toys/toy01_two_mic_align.py") {
  throw new Error("Expected fetch '../../micro_toys/toy01_two_mic_align.py', got " + d1.fetched[0]);
}

// 2. Depth-2 page: solutions/exercises/ch00.html (data-asset-prefix="../../assets/")
const d2 = bootApp({
  lang: "en",
  pathname: "/site_en/solutions/exercises/ch00.html",
  assetPrefix: "../../assets/",
  pageId: "solutions/exercises/ch00",
  chapSpecs: [
    { href: "../../index.html", text: "🏠 Course Overview (Home)" },
    { href: "../index.html", text: "Standalone Solutions & Cheatsheet" },
    { href: "../cheatsheets/symptom_troubleshooting.html", text: "Troubleshooting Cheatsheet" },
    { href: null, text: "Chapter 0 · Math Foundations Solutions", cur: true },
    { href: "ch01.html", text: "Chapter 1 · Problem Definition Solutions" },
    { href: "../../deep-dives/index.html", text: "Advanced Deep Dives & Math Toolbox" },
    { href: "../../ecosystem/frontiers.html", text: "Living Ecosystem Yearbook" },
    { href: "../../micro_toys/index.html", text: "Pure-NumPy Micro-Toys" },
    { href: "../../research/index.html", text: "Upstream Source Manuals" },
    { href: "../../00_math-foundations.html", text: "Chapter 0 · Mathematical Foundations" },
    { href: "../../05_beamforming.html", text: "Chapter 5 · Beamforming" },
    { href: "../../10_engineering-practice.html", text: "Chapter 10 · Engineering Practice" },
    { href: "../../16_appendix-symbols-math.html", text: "Chapter 16 · Appendix A" },
    { href: "../../../dist/microphone-array-tutorial-en.pdf", text: "Book PDF" },
  ]
});

if (d2.sandbox.MaspSite.assetBase !== "../../assets/") throw new Error("d2 assetBase mismatch: " + d2.sandbox.MaspSite.assetBase);
if (d2.sandbox.MaspSite.siteRootPrefix !== "../../") throw new Error("d2 siteRootPrefix mismatch: " + d2.sandbox.MaspSite.siteRootPrefix);
if (d2.sandbox.MaspSite.repoRootBase !== "../../../") throw new Error("d2 repoRootBase mismatch: " + d2.sandbox.MaspSite.repoRootBase);
if (d2.sandbox.MaspSite.resolveSiteHref("16_appendix-symbols-math.html#sec-16-2") !== "../../16_appendix-symbols-math.html#sec-16-2") {
  throw new Error("d2 resolveSiteHref chapter failed");
}
if (d2.sandbox.MaspSite.resolveSiteHref("solutions/exercises/ch01.html") !== "../../solutions/exercises/ch01.html") {
  throw new Error("d2 resolveSiteHref solutions failed");
}
const d2TopHome = d2.side.children.filter(c => c.classList && c.classList.contains("chap"));
if (d2TopHome.length !== 1 || !d2TopHome[0].textContent.includes("Course Overview")) {
  throw new Error("d2 expected exactly 1 home chap outside volumes, got " + d2TopHome.length);
}
const d2Vols = d2.side.querySelectorAll("details.masp-side-vol");
const d2ById = Object.fromEntries(d2Vols.map(v => [v.dataset.volId, v]));
if (!d2ById.resources || !d2ById.resources.open) throw new Error("d2 resources volume must be open");
if (d2ById.foundations.querySelectorAll(".chap").length !== 1) {
  throw new Error("d2 foundations must contain only ch00 main chapter, not solution ch00/ch01");
}
if (d2ById.resources.querySelectorAll(".chap").length !== 9) {
  throw new Error("d2 resources expected 9 items, got " + d2ById.resources.querySelectorAll(".chap").length);
}

// 3. Fallback asset prefix in search.js / glossary.js / audio_compare.js when MaspSite is absent
for (const scriptPath of [process.argv[2], process.argv[3], process.argv[4]]) {
  const src = fs.readFileSync(scriptPath, "utf8");
  if (!src.includes("data-asset-prefix")) {
    throw new Error("Missing data-asset-prefix fallback in " + scriptPath);
  }
}

// 4. separation_lab.js permCh1 & angleErrDeg verification
const sepSrc = fs.readFileSync(process.argv[5], "utf8");
if (!sepSrc.includes('const permCh1 = ["A", "A", "A", "B", "B", "B", "B", "B"]')) {
  throw new Error("separation_lab.js permCh1 mismatch");
}
if (sepSrc.includes("(TRUE_ANGLE_DEG + 90) % 90")) {
  throw new Error("separation_lab.js still contains dead angleErrDeg branch");
}

console.log("NODE_SUBDIR_AND_V2_OK");
"""
        proc = subprocess.run(
            [
                "node",
                "-e",
                harness,
                str(app_js_path),
                str(search_js_path),
                str(glossary_js_path),
                str(audio_js_path),
                str(sep_lab_path),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=20,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
        self.assertIn("NODE_SUBDIR_AND_V2_OK", proc.stdout)

    def test_i18n_contains_symmetric_separation_lab_and_updated_resources_label(self) -> None:
        zh = json.loads((ROOT / "scripts" / "i18n" / "zh.json").read_text(encoding="utf-8"))
        en = json.loads((ROOT / "scripts" / "i18n" / "en.json").read_text(encoding="utf-8"))
        self.assertIn("separation", zh["labs"])
        self.assertIn("separation", en["labs"])
        self.assertEqual(set(zh["labs"]["separation"].keys()), set(en["labs"]["separation"].keys()))
        self.assertEqual(zh["siteUi"]["sidebarVolumes"]["resources"], "配套资源与题解")
        self.assertEqual(en["siteUi"]["sidebarVolumes"]["resources"], "Resources & Solutions")

    @unittest.skipUnless(shutil.which("node"), "Node.js required to verify modal/lightbox a11y")
    def test_search_modal_and_lightbox_aria_modal_and_focus_restoration_in_node(self) -> None:
        app_js_path = (ROOT / "scripts" / "site_assets" / "app.js").resolve()
        search_js_path = (ROOT / "scripts" / "site_assets" / "search.js").resolve()
        harness = r"""
const fs = require("fs");
const vm = require("vm");

function makeDomEnv() {
  const winListeners = new Map();
  const docListeners = new Map();

  function makeEl(tag, attrs = {}) {
    const listeners = new Map();
    const classSet = new Set((attrs.className || "").split(/\s+/).filter(Boolean));
    const el = {
      nodeType: 1,
      tagName: tag.toUpperCase(),
      id: attrs.id || "",
      type: attrs.type || "",
      href: attrs.href || "",
      src: attrs.src || "",
      alt: attrs.alt || "",
      value: "",
      open: false,
      hidden: false,
      isConnected: true,
      dataset: Object.assign({}, attrs.dataset || {}),
      style: {},
      attributes: Object.assign({}, attrs.attributes || {}),
      children: [],
      parentElement: null,
      parentNode: null,
      focusCalls: 0,
      _text: attrs.text || "",
      get textContent() { return this._text; },
      set textContent(v) { this._text = String(v); },
      get innerHTML() { return this._innerHTML || ""; },
      set innerHTML(v) { this._innerHTML = String(v); if (this._innerHTML === "") this.children = []; },
      get className() { return Array.from(classSet).join(" "); },
      set className(v) { classSet.clear(); String(v).split(/\s+/).filter(Boolean).forEach(c => classSet.add(c)); },
      classList: {
        add: (...cs) => cs.forEach(c => classSet.add(c)),
        remove: (...cs) => cs.forEach(c => classSet.delete(c)),
        contains: c => classSet.has(c),
        toggle: (c, force) => {
          if (force === undefined) {
            if (classSet.has(c)) { classSet.delete(c); return false; }
            classSet.add(c); return true;
          }
          if (force) classSet.add(c); else classSet.delete(c);
          return Boolean(force);
        }
      },
      getAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attributes, k) ? this.attributes[k] : null; },
      setAttribute(k, v) { this.attributes[k] = String(v); },
      removeAttribute(k) { delete this.attributes[k]; },
      hasAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attributes, k); },
      appendChild(child) {
        if (child && child._isFrag) {
          child.children.forEach(c => this.appendChild(c));
          return child;
        }
        child.parentElement = this;
        child.parentNode = this;
        this.children.push(child);
        return child;
      },
      insertBefore(node, ref) {
        node.parentElement = this;
        node.parentNode = this;
        const idx = this.children.indexOf(ref);
        if (idx === -1) this.children.push(node);
        else this.children.splice(idx, 0, node);
        return node;
      },
      prepend(node) { return this.insertBefore(node, this.children[0] || null); },
      addEventListener(type, fn, capture) {
        const key = type + (capture ? ":cap" : "");
        if (!listeners.has(key)) listeners.set(key, []);
        listeners.get(key).push(fn);
      },
      dispatch(type, ev = {}) {
        const eventObj = Object.assign({
          target: this,
          button: 0,
          defaultPrevented: false,
          preventDefault() { this.defaultPrevented = true; }
        }, ev);
        for (const fn of (listeners.get(type + ":cap") || [])) fn(eventObj);
        for (const fn of (listeners.get(type) || [])) fn(eventObj);
      },
      focus() {
        this.focusCalls += 1;
        document.activeElement = this;
      },
      select() {},
      scrollIntoView() {},
      querySelectorAll(sel) {
        const out = [];
        const walk = (node) => {
          for (const c of (node.children || [])) {
            if (matches(c, sel)) out.push(c);
            walk(c);
          }
        };
        walk(this);
        return out;
      },
      querySelector(sel) { return this.querySelectorAll(sel)[0] || null; },
      closest(sel) {
        let cur = this;
        while (cur) { if (matches(cur, sel)) return cur; cur = cur.parentElement; }
        return null;
      },
      contains(other) {
        let cur = other;
        while (cur) { if (cur === this) return true; cur = cur.parentElement; }
        return false;
      },
      getBoundingClientRect() { return { top: 0, bottom: 48, height: 48, left: 0, width: 100 }; },
      get offsetWidth() { return 100; }
    };
    return el;
  }

  function matches(el, sel) {
    if (!el || el.nodeType !== 1) return false;
    if (sel === ".main") return el.classList.contains("main");
    if (sel === ".topbar") return el.classList.contains("topbar");
    if (sel === ".wrap") return el.classList.contains("wrap");
    if (sel === ".wrap > nav.side") return el.tagName === "NAV" && el.classList.contains("side");
    if (sel === "a.figure-original") return el.tagName === "A" && el.classList.contains("figure-original");
    if (sel === "img") return el.tagName === "IMG";
    if (sel === ".masp-search-backdrop") return el.classList.contains("masp-search-backdrop");
    if (sel === ".masp-lightbox") return el.classList.contains("masp-lightbox");
    if (sel === ".masp-pill") return el.classList.contains("masp-pill");
    if (sel === ".masp-search-item") return el.classList.contains("masp-search-item");
    if (sel === "button") return el.tagName === "BUTTON";
    return false;
  }

  const body = makeEl("body");
  const wrap = makeEl("div", { className: "wrap" });
  const side = makeEl("nav", { className: "side" });
  const main = makeEl("main", { className: "main" });

  const searchTrigger = makeEl("button", { id: "search-trigger", text: "Search" });
  const figAnchor = makeEl("a", {
    id: "fig-trigger",
    className: "figure-original",
    attributes: { href: "../figures/fig01_binaural.png" }
  });
  const figImg = makeEl("img", {
    attributes: { src: "../figures/fig01_binaural.png", alt: "Figure 1" }
  });
  figAnchor.appendChild(figImg);
  main.appendChild(searchTrigger);
  main.appendChild(figAnchor);
  wrap.appendChild(side);
  wrap.appendChild(main);
  body.appendChild(wrap);

  const document = {
    readyState: "complete",
    activeElement: null,
    documentElement: {
      lang: "zh-CN",
      scrollHeight: 1200,
      style: { setProperty() {} },
      getAttribute() { return null; }
    },
    body,
    head: makeEl("head"),
    createElement: (tag) => makeEl(tag),
    createDocumentFragment: () => ({ _isFrag: true, children: [], appendChild(c) { this.children.push(c); return c; } }),
    querySelector: (sel) => body.querySelector(sel),
    querySelectorAll: (sel) => body.querySelectorAll(sel),
    getElementById: () => null,
    getElementsByName: () => [],
    addEventListener(type, fn, capture) {
      const key = type + (capture ? ":cap" : "");
      if (!docListeners.has(key)) docListeners.set(key, []);
      docListeners.get(key).push(fn);
    }
  };

  const sandbox = {
    console,
    setTimeout,
    clearTimeout,
    Promise,
    URL,
    URLSearchParams,
    CustomEvent: function (t) { this.type = t; },
    localStorage: { getItem: () => null, setItem() {} },
    location: { pathname: "/site/01_problem-definition.html", search: "", hash: "", protocol: "http:", href: "http://127.0.0.1:8000/site/01_problem-definition.html" },
    history: { pushState() {} },
    navigator: {},
    document,
    innerHeight: 900,
    scrollY: 0,
    getComputedStyle: () => ({ getPropertyValue: () => "48px" }),
    fetch: () => Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({ items: [] }) }),
    addEventListener(type, fn) {
      if (!winListeners.has(type)) winListeners.set(type, []);
      winListeners.get(type).push(fn);
    },
    dispatchEvent(ev) {
      for (const fn of (winListeners.get(ev.type) || [])) fn(ev);
    },
    dispatchWin(type, ev = {}) {
      const eventObj = Object.assign({ defaultPrevented: false, preventDefault() { this.defaultPrevented = true; } }, ev);
      for (const fn of (winListeners.get(type) || [])) fn(eventObj);
    }
  };
  sandbox.window = sandbox;
  return { sandbox, document, body, searchTrigger, figAnchor };
}

const appSrc = fs.readFileSync(process.argv[1], "utf8");
const searchSrc = fs.readFileSync(process.argv[2], "utf8");

// Guard static creation code: neither ensureModal nor ensureLightbox hardcodes aria-modal="true"
const modalCreator = searchSrc.slice(searchSrc.indexOf("function ensureModal()"), searchSrc.indexOf("function updatePills"));
if (modalCreator.includes('setAttribute("aria-modal", "true")')) {
  throw new Error("search.js ensureModal() must not statically set aria-modal='true'");
}
if (!modalCreator.includes('setAttribute("aria-hidden", "true")')) {
  throw new Error("search.js ensureModal() must initialize aria-hidden='true'");
}
const lbCreator = appSrc.slice(appSrc.indexOf("function ensureLightbox()"), appSrc.indexOf("function closeLightbox"));
if (lbCreator.includes('setAttribute("aria-modal", "true")')) {
  throw new Error("app.js ensureLightbox() must not statically set aria-modal='true'");
}
if (!lbCreator.includes('setAttribute("aria-hidden", "true")')) {
  throw new Error("app.js ensureLightbox() must initialize aria-hidden='true'");
}

const env = makeDomEnv();
vm.runInNewContext(appSrc, env.sandbox);
vm.runInNewContext(searchSrc, env.sandbox);

// 1. Search modal lifecycle: open -> aria-modal="true" & no aria-hidden -> close -> no aria-modal, aria-hidden="true", focus restored
env.searchTrigger.focus();
const prevSearchFocusCalls = env.searchTrigger.focusCalls;
env.sandbox.MaspSearch.open();
const modal = env.body.querySelector(".masp-search-backdrop");
if (!modal) throw new Error("Search modal backdrop not created");
if (modal.getAttribute("aria-modal") !== "true") throw new Error("Open search modal missing aria-modal='true'");
if (modal.hasAttribute("aria-hidden")) throw new Error("Open search modal must remove aria-hidden");
if (!modal.classList.contains("is-open")) throw new Error("Open search modal missing is-open");

env.sandbox.MaspSearch.close();
if (modal.hasAttribute("aria-modal")) throw new Error("Closed search modal still has aria-modal");
if (modal.getAttribute("aria-hidden") !== "true") throw new Error("Closed search modal missing aria-hidden='true'");
if (modal.classList.contains("is-open")) throw new Error("Closed search modal still has is-open");
if (env.document.activeElement !== env.searchTrigger || env.searchTrigger.focusCalls !== prevSearchFocusCalls + 1) {
  throw new Error("Closed search modal did not restore focus to trigger");
}

// 2. Lightbox lifecycle: click anchor -> aria-modal="true" & no aria-hidden -> Escape close -> no aria-modal, aria-hidden="true", focus restored
env.figAnchor.focus();
const prevFigFocusCalls = env.figAnchor.focusCalls;
env.figAnchor.dispatch("click", { button: 0 });
const lb = env.body.querySelector(".masp-lightbox");
if (!lb) throw new Error("Lightbox element not created");
if (lb.getAttribute("aria-modal") !== "true") throw new Error("Open lightbox missing aria-modal='true'");
if (lb.hasAttribute("aria-hidden")) throw new Error("Open lightbox must remove aria-hidden");
if (!lb.classList.contains("is-open")) throw new Error("Open lightbox missing is-open");

env.sandbox.dispatchWin("keydown", { key: "Escape" });
if (lb.hasAttribute("aria-modal")) throw new Error("Closed lightbox still has aria-modal");
if (lb.getAttribute("aria-hidden") !== "true") throw new Error("Closed lightbox missing aria-hidden='true'");
if (lb.classList.contains("is-open")) throw new Error("Closed lightbox still has is-open");
if (env.document.activeElement !== env.figAnchor || env.figAnchor.focusCalls !== prevFigFocusCalls + 1) {
  throw new Error("Closed lightbox did not restore focus to trigger");
}

console.log("NODE_MODAL_LIGHTBOX_A11Y_OK");
"""
        proc = subprocess.run(
            ["node", "-e", harness, str(app_js_path), str(search_js_path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=20,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
        self.assertIn("NODE_MODAL_LIGHTBOX_A11Y_OK", proc.stdout)


if __name__ == "__main__":
    unittest.main()
