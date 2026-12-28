/* Shared UI, bilingual, URL state, iframe embed resize, and high-DPI Canvas library.
 * Exposes window.LabUI (and globalThis.LabUI for Node verification).
 */
(function (root) {
  "use strict";

  const COLORS = {
    bg: "#F6F4EF",
    panel: "#FAF9F6",
    white: "#FFFFFF",
    stone: "#EFEAE0",
    ink: "#1C1E21",
    muted: "#5A554D",
    grid: "#E2DDD2",
    axis: "#B5AEA0",
    blue: "#1F5A92",
    blueDeep: "#16436E",
    red: "#B84A2E",
    green: "#237263",
    amber: "#C67B1E",
    graphite: "#24282E"
  };

  /* ---------- Safe HTML escaping & formatting ---------- */
  function escHtml(value) {
    return String(value === undefined || value === null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function clamp(v, lo, hi) {
    return Math.max(lo, Math.min(hi, v));
  }

  function fmt(num, digits) {
    if (!Number.isFinite(num)) return "—";
    return Number(num).toFixed(digits === undefined ? 1 : digits);
  }

  function fmtSigned(num, digits) {
    if (!Number.isFinite(num)) return "—";
    const d = digits === undefined ? 1 : digits;
    const rounded = Number(num.toFixed(d));
    if (Math.abs(rounded) < Math.pow(10, -(d + 1))) return (0).toFixed(d);
    return (rounded > 0 ? "+" : "") + rounded.toFixed(d);
  }

  /* ---------- DOM builder (no inline onclick) ---------- */
  function el(tag, attrs, children) {
    const node = document.createElement(tag);
    if (attrs) {
      const keys = Object.keys(attrs);
      for (let i = 0; i < keys.length; i++) {
        const k = keys[i];
        const v = attrs[k];
        if (v === undefined || v === null || v === false) continue;
        if (k === "class" || k === "className") node.className = String(v);
        else if (k === "text") node.textContent = String(v);
        else if (k === "style" && typeof v === "object") Object.assign(node.style, v);
        else if (k.indexOf("on") === 0 && typeof v === "function") {
          node.addEventListener(k.slice(2).toLowerCase(), v);
        } else if (k === "dataset" && typeof v === "object") {
          const dKeys = Object.keys(v);
          for (let j = 0; j < dKeys.length; j++) node.dataset[dKeys[j]] = String(v[dKeys[j]]);
        } else if (v === true) {
          node.setAttribute(k, "");
        } else {
          node.setAttribute(k, String(v));
        }
      }
    }
    if (children !== undefined && children !== null) {
      const list = Array.isArray(children) ? children : [children];
      for (let i = 0; i < list.length; i++) {
        const ch = list[i];
        if (ch === undefined || ch === null || ch === false) continue;
        if (typeof ch === "string" || typeof ch === "number") {
          node.appendChild(document.createTextNode(String(ch)));
        } else {
          node.appendChild(ch);
        }
      }
    }
    return node;
  }

  /* ---------- Language & Course URL ---------- */
  let currentLang = "zh";
  if (typeof location !== "undefined" && location.search) {
    const p = new URLSearchParams(location.search).get("lang");
    if (p === "en") currentLang = "en";
  }

  function getLang() {
    return currentLang;
  }

  function isEn() {
    return currentLang === "en";
  }

  function pick(zh, en) {
    return currentLang === "en" ? en : zh;
  }

  function setLang(lang, onChange) {
    currentLang = lang === "en" ? "en" : "zh";
    if (typeof document !== "undefined" && document.documentElement) {
      document.documentElement.lang = currentLang === "en" ? "en" : "zh-CN";
    }
    if (typeof location !== "undefined" && typeof history !== "undefined") {
      try {
        const url = new URL(location.href);
        url.searchParams.set("lang", currentLang);
        history.replaceState(history.state, "", url);
      } catch (_err) {
        // Local file:// origins may disallow replaceState; ignore safely.
      }
    }
    if (typeof onChange === "function") onChange(currentLang);
  }

  function resolveCourseUrl(pagePath, lang) {
    const useEn = (lang || currentLang) === "en";
    const siteDir = useEn ? "site_en/" : "site/";
    const fallbackRoot = "https://nanless.github.io/microphone-array-tutorial/";
    if (typeof location === "undefined") return fallbackRoot + siteDir + pagePath;
    const match = location.pathname.match(/^(.*\/)assets\/readme\/lab(?:\/[^/]+)?\/?$/i);
    const base = match ? new URL(match[1], location.href) : new URL(fallbackRoot);
    return new URL(siteDir + pagePath, base).href;
  }

  /* ---------- URL query state read / write / copy ---------- */
  function readParams(schema) {
    const out = {};
    const params = typeof location !== "undefined"
      ? new URLSearchParams(location.search)
      : new URLSearchParams();
    const keys = Object.keys(schema);
    for (let i = 0; i < keys.length; i++) {
      const key = keys[i];
      const spec = schema[key];
      const raw = params.get(key);
      if (raw === null) {
        out[key] = spec.default;
        continue;
      }
      if (spec.type === "boolean") {
        out[key] = raw === "1" || raw === "true";
      } else if (spec.type === "number") {
        const parsed = Number(raw);
        if (Number.isFinite(parsed)) {
          let val = parsed;
          if (spec.min !== undefined) val = Math.max(spec.min, val);
          if (spec.max !== undefined) val = Math.min(spec.max, val);
          if (spec.integer) val = Math.round(val);
          out[key] = val;
        } else {
          out[key] = spec.default;
        }
      } else {
        out[key] = spec.options && spec.options.indexOf(raw) === -1 ? spec.default : raw;
      }
    }
    return out;
  }

  function buildShareUrl(state, schema, opts) {
    const cfg = opts || {};
    const url = new URL(location.href);
    url.searchParams.set("lang", currentLang);
    if (cfg.stripEmbed !== false) url.searchParams.delete("embed");
    const keys = Object.keys(schema);
    for (let i = 0; i < keys.length; i++) {
      const key = keys[i];
      const spec = schema[key];
      const val = state[key];
      if (spec.type === "boolean") {
        url.searchParams.set(key, val ? "1" : "0");
      } else if (spec.type === "number") {
        url.searchParams.set(key, spec.integer ? String(Math.round(val)) : String(Number(val.toFixed(2))));
      } else {
        url.searchParams.set(key, String(val));
      }
    }
    return url.href;
  }

  function writeParams(state, schema) {
    if (typeof location === "undefined" || typeof history === "undefined") return;
    try {
      const url = new URL(location.href);
      const keys = Object.keys(schema);
      for (let i = 0; i < keys.length; i++) {
        const key = keys[i];
        const spec = schema[key];
        const val = state[key];
        if (spec.type === "boolean") {
          url.searchParams.set(key, val ? "1" : "0");
        } else if (spec.type === "number") {
          url.searchParams.set(key, spec.integer ? String(Math.round(val)) : String(Number(val.toFixed(2))));
        } else {
          url.searchParams.set(key, String(val));
        }
      }
      history.replaceState(history.state, "", url);
    } catch (_err) {
      // Ignore file:// SecurityError
    }
  }

  function copyShareLink(btnEl, state, schema) {
    const shareUrl = buildShareUrl(state, schema, { stripEmbed: true });
    function flash() {
      if (!btnEl) return;
      const orig = btnEl.dataset.origLabel || btnEl.textContent;
      btnEl.dataset.origLabel = orig;
      btnEl.textContent = pick("已复制参数链接", "Link copied");
      btnEl.classList.add("is-active");
      setTimeout(function () {
        btnEl.textContent = pick("复制当前参数链接", "Copy link");
        btnEl.classList.remove("is-active");
      }, 1500);
    }
    if (typeof navigator !== "undefined" && navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(shareUrl).then(flash).catch(function () {
        fallbackCopy(shareUrl, flash);
      });
    } else {
      fallbackCopy(shareUrl, flash);
    }
    return shareUrl;
  }

  function fallbackCopy(text, done) {
    try {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      document.body.removeChild(ta);
      done();
    } catch (_e) {}
  }

  /* ---------- Embed detection & ResizeObserver auto-height ---------- */
  function isEmbed() {
    if (typeof location === "undefined") return false;
    const v = new URLSearchParams(location.search).get("embed");
    return v === "1" || v === "true";
  }

  let embedLabId = "lab";
  let lastPostedHeight = 0;
  let resizeTimer = null;

  function notifyHeight(force) {
    if (typeof document === "undefined" || typeof root === "undefined") return;
    const shell = document.querySelector(".lab-shell") || document.body;
    const h = Math.ceil(shell.getBoundingClientRect().height + (isEmbed() ? 6 : 16));
    if (!force && Math.abs(h - lastPostedHeight) < 2) return;
    lastPostedHeight = h;
    try {
      if (root.parent && root.parent !== root) {
        root.parent.postMessage({ type: "masp:lab:resize", labId: embedLabId, height: h }, "*");
      }
    } catch (_e) {}
  }

  function initEmbed(labId) {
    embedLabId = labId || "lab";
    if (isEmbed() && typeof document !== "undefined") {
      document.documentElement.classList.add("is-embed");
      if (document.body) document.body.classList.add("is-embed");
    }
    const schedule = function () {
      if (resizeTimer) clearTimeout(resizeTimer);
      resizeTimer = setTimeout(function () { notifyHeight(false); }, 40);
    };
    if (typeof ResizeObserver === "function" && typeof document !== "undefined" && document.body) {
      const ro = new ResizeObserver(schedule);
      ro.observe(document.body);
    }
    if (typeof root.addEventListener === "function") {
      root.addEventListener("resize", schedule);
      root.addEventListener("load", function () { notifyHeight(true); });
    }
    setTimeout(function () { notifyHeight(true); }, 60);
  }

  /* ---------- High-DPI Canvas setup & plotting helpers ---------- */
  function setupCanvas(canvas, cssHeight) {
    const dpr = Math.min(root.devicePixelRatio || 1, 2.5);
    const parentW = canvas.parentElement ? canvas.parentElement.clientWidth - 10 : 600;
    const w = Math.max(240, Math.floor(canvas.clientWidth || parentW));
    const h = Math.max(120, Math.floor(cssHeight || 220));
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
    canvas.style.height = h + "px";
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    return { ctx: ctx, w: w, h: h, dpr: dpr };
  }

  function mapX(val, xMin, xMax, box) {
    return box.x + ((val - xMin) / (xMax - xMin)) * box.w;
  }

  function mapY(val, yMin, yMax, box) {
    return box.y + box.h - ((val - yMin) / (yMax - yMin)) * box.h;
  }

  function drawAxes(ctx, box, opts) {
    const cfg = opts || {};
    const xMin = cfg.xMin;
    const xMax = cfg.xMax;
    const yMin = cfg.yMin;
    const yMax = cfg.yMax;
    const xTicks = cfg.xTicks || [];
    const yTicks = cfg.yTicks || [];

    // Plot area background
    ctx.save();
    ctx.fillStyle = COLORS.white;
    ctx.fillRect(box.x, box.y, box.w, box.h);

    // Grid lines
    ctx.strokeStyle = COLORS.grid;
    ctx.lineWidth = 1;
    ctx.beginPath();
    for (let i = 0; i < xTicks.length; i++) {
      const px = Math.round(mapX(xTicks[i], xMin, xMax, box)) + 0.5;
      ctx.moveTo(px, box.y);
      ctx.lineTo(px, box.y + box.h);
    }
    for (let i = 0; i < yTicks.length; i++) {
      const py = Math.round(mapY(yTicks[i], yMin, yMax, box)) + 0.5;
      ctx.moveTo(box.x, py);
      ctx.lineTo(box.x + box.w, py);
    }
    ctx.stroke();

    // Border frame
    ctx.strokeStyle = COLORS.axis;
    ctx.lineWidth = 1.1;
    ctx.strokeRect(box.x + 0.5, box.y + 0.5, box.w - 1, box.h - 1);

    // Tick labels
    ctx.fillStyle = COLORS.muted;
    ctx.font = "11px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    for (let i = 0; i < xTicks.length; i++) {
      const px = mapX(xTicks[i], xMin, xMax, box);
      const txt = cfg.xFormat ? cfg.xFormat(xTicks[i]) : String(xTicks[i]);
      ctx.fillText(txt, px, box.y + box.h + 5);
    }
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    for (let i = 0; i < yTicks.length; i++) {
      const py = mapY(yTicks[i], yMin, yMax, box);
      const txt = cfg.yFormat ? cfg.yFormat(yTicks[i]) : String(yTicks[i]);
      ctx.fillText(txt, box.x - 6, py);
    }

    // Axis titles
    ctx.fillStyle = COLORS.ink;
    ctx.font = "600 11.5px system-ui, -apple-system, 'PingFang SC', sans-serif";
    if (cfg.xLabel) {
      ctx.textAlign = "center";
      ctx.textBaseline = "bottom";
      ctx.fillText(cfg.xLabel, box.x + box.w * 0.5, box.y + box.h + 31);
    }
    if (cfg.yLabel) {
      ctx.save();
      ctx.translate(13, box.y + box.h * 0.5);
      ctx.rotate(-Math.PI / 2);
      ctx.textAlign = "center";
      ctx.textBaseline = "top";
      ctx.fillText(cfg.yLabel, 0, 0);
      ctx.restore();
    }
    if (cfg.title) {
      ctx.textAlign = "left";
      ctx.textBaseline = "top";
      ctx.font = "700 12.5px system-ui, -apple-system, 'PingFang SC', sans-serif";
      ctx.fillText(cfg.title, box.x, 6);
    }
    ctx.restore();
  }

  function drawLineSeries(ctx, box, xs, ys, opts) {
    const cfg = opts || {};
    const xMin = cfg.xMin;
    const xMax = cfg.xMax;
    const yMin = cfg.yMin;
    const yMax = cfg.yMax;
    const color = cfg.color || COLORS.blue;

    ctx.save();
    ctx.beginPath();
    ctx.rect(box.x, box.y, box.w, box.h);
    ctx.clip();

    if (cfg.fillAlpha && cfg.fillAlpha > 0 && xs.length > 1) {
      ctx.beginPath();
      for (let i = 0; i < xs.length; i++) {
        const px = mapX(xs[i], xMin, xMax, box);
        const py = mapY(clamp(ys[i], yMin, yMax), yMin, yMax, box);
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.lineTo(mapX(xs[xs.length - 1], xMin, xMax, box), box.y + box.h);
      ctx.lineTo(mapX(xs[0], xMin, xMax, box), box.y + box.h);
      ctx.closePath();
      ctx.globalAlpha = cfg.fillAlpha;
      ctx.fillStyle = color;
      ctx.fill();
      ctx.globalAlpha = 1;
    }

    ctx.beginPath();
    if (cfg.dash) ctx.setLineDash(cfg.dash);
    ctx.strokeStyle = color;
    ctx.lineWidth = cfg.lineWidth || 2;
    ctx.lineJoin = "round";
    for (let i = 0; i < xs.length; i++) {
      const px = mapX(xs[i], xMin, xMax, box);
      const py = mapY(clamp(ys[i], yMin, yMax), yMin, yMax, box);
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }
    ctx.stroke();
    ctx.restore();
  }

  function drawVerticalMarker(ctx, box, xVal, opts) {
    const cfg = opts || {};
    if (xVal < cfg.xMin || xVal > cfg.xMax) return;
    const px = mapX(xVal, cfg.xMin, cfg.xMax, box);
    const color = cfg.color || COLORS.red;
    ctx.save();
    ctx.strokeStyle = color;
    ctx.lineWidth = cfg.lineWidth || 1.5;
    if (cfg.dash !== false) ctx.setLineDash(cfg.dash || [4, 3]);
    ctx.beginPath();
    ctx.moveTo(px, box.y);
    ctx.lineTo(px, box.y + box.h);
    ctx.stroke();
    ctx.setLineDash([]);

    if (cfg.label) {
      ctx.font = "700 10.5px ui-monospace, SFMono-Regular, Menlo, monospace";
      const tw = ctx.measureText(cfg.label).width;
      const padX = 4;
      const pillW = tw + padX * 2;
      const pillH = 16;
      const pillX = clamp(px - pillW / 2, box.x + 2, box.x + box.w - pillW - 2);
      const yOff = cfg.row ? cfg.row * 19 : 0;
      const pillY = cfg.position === "bottom"
        ? box.y + box.h - pillH - 4 - yOff
        : box.y + 4 + yOff;
      ctx.fillStyle = "rgba(255,255,255,0.92)";
      ctx.strokeStyle = color;
      ctx.lineWidth = 1;
      ctx.fillRect(pillX, pillY, pillW, pillH);
      ctx.strokeRect(pillX, pillY, pillW, pillH);
      ctx.fillStyle = color;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(cfg.label, pillX + pillW / 2, pillY + pillH / 2 + 0.5);
    }
    ctx.restore();
  }

  function drawPolarPattern(ctx, cx, cy, radius, anglesRad, valuesDb, opts) {
    const cfg = opts || {};
    const minDb = cfg.minDb !== undefined ? cfg.minDb : -30;
    const maxDb = cfg.maxDb !== undefined ? cfg.maxDb : 0;
    const color = cfg.color || COLORS.blue;

    ctx.save();
    // Concentric rings
    const rings = [0.33, 0.66, 1.0];
    ctx.strokeStyle = COLORS.grid;
    ctx.lineWidth = 1;
    for (let i = 0; i < rings.length; i++) {
      ctx.beginPath();
      ctx.arc(cx, cy, radius * rings[i], 0, Math.PI * 2);
      ctx.stroke();
    }
    // Radial spokes every 30 deg
    for (let deg = 0; deg < 360; deg += 30) {
      const rad = (deg * Math.PI) / 180;
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.lineTo(cx + radius * Math.sin(rad), cy - radius * Math.cos(rad));
      ctx.stroke();
    }

    // Pattern curve (azimuth 0 = up/+y, positive = right/+x)
    ctx.beginPath();
    for (let i = 0; i < anglesRad.length; i++) {
      const norm = clamp((valuesDb[i] - minDb) / (maxDb - minDb), 0, 1);
      const r = norm * radius;
      const px = cx + r * Math.sin(anglesRad[i]);
      const py = cy - r * Math.cos(anglesRad[i]);
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }
    if (cfg.closed !== false) ctx.closePath();
    ctx.globalAlpha = cfg.fillAlpha !== undefined ? cfg.fillAlpha : 0.14;
    ctx.fillStyle = color;
    ctx.fill();
    ctx.globalAlpha = 1;
    ctx.strokeStyle = color;
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.restore();
  }

  function drawWaveform(ctx, box, samples, opts) {
    const cfg = opts || {};
    const maxAbs = cfg.maxAbs || 1.0;
    const color = cfg.color || COLORS.blue;

    ctx.save();
    ctx.fillStyle = COLORS.white;
    ctx.fillRect(box.x, box.y, box.w, box.h);
    ctx.strokeStyle = COLORS.grid;
    ctx.lineWidth = 1;
    const midY = box.y + box.h * 0.5;
    ctx.beginPath();
    ctx.moveTo(box.x, midY);
    ctx.lineTo(box.x + box.w, midY);
    ctx.stroke();

    ctx.strokeStyle = COLORS.axis;
    ctx.strokeRect(box.x + 0.5, box.y + 0.5, box.w - 1, box.h - 1);

    const N = samples.length;
    if (N > 0) {
      ctx.strokeStyle = color;
      ctx.lineWidth = 1.2;
      const cols = Math.max(1, Math.floor(box.w));
      const step = N / cols;
      ctx.beginPath();
      for (let x = 0; x < cols; x++) {
        const i0 = Math.floor(x * step);
        const i1 = Math.min(N, Math.max(i0 + 1, Math.floor((x + 1) * step)));
        let lo = 1e9;
        let hi = -1e9;
        for (let i = i0; i < i1; i++) {
          const v = samples[i];
          if (v < lo) lo = v;
          if (v > hi) hi = v;
        }
        const yHi = midY - clamp(hi / maxAbs, -1, 1) * (box.h * 0.45);
        const yLo = midY - clamp(lo / maxAbs, -1, 1) * (box.h * 0.45);
        ctx.moveTo(box.x + x + 0.5, yHi);
        ctx.lineTo(box.x + x + 0.5, Math.max(yHi + 0.8, yLo));
      }
      ctx.stroke();
    }
    if (cfg.label) {
      ctx.fillStyle = COLORS.ink;
      ctx.font = "600 11px system-ui, -apple-system, 'PingFang SC', sans-serif";
      ctx.textAlign = "left";
      ctx.textBaseline = "top";
      ctx.fillText(cfg.label, box.x + 6, box.y + 4);
    }
    ctx.restore();
  }

  function warmColorMap(t) {
    // Warm paper-to-deep-blueprint/terracotta perceptual ramp for spectrograms
    const x = clamp(t, 0, 1);
    let r, g, b;
    if (x < 0.35) {
      const u = x / 0.35;
      r = 250 - u * 44;
      g = 248 - u * 36;
      b = 242 - u * 26;
    } else if (x < 0.7) {
      const u = (x - 0.35) / 0.35;
      r = 206 - u * 155;
      g = 212 - u * 110;
      b = 216 - u * 66;
    } else {
      const u = (x - 0.7) / 0.3;
      r = 51 + u * 133;
      g = 102 - u * 28;
      b = 150 - u * 104;
    }
    return [Math.round(r), Math.round(g), Math.round(b)];
  }

  function drawSpectrogram(ctx, box, stftRes, opts) {
    const cfg = opts || {};
    const minDb = cfg.minDb !== undefined ? cfg.minDb : -70;
    const maxDb = cfg.maxDb !== undefined ? cfg.maxDb : 0;
    const numFrames = stftRes.numFrames;
    const numBins = stftRes.numBins;

    ctx.save();
    if (typeof document !== "undefined" && numFrames > 0 && numBins > 0) {
      const off = document.createElement("canvas");
      off.width = numFrames;
      off.height = numBins;
      const octx = off.getContext("2d");
      const img = octx.createImageData(numFrames, numBins);
      const data = img.data;
      const span = Math.max(1, maxDb - minDb);
      for (let f = 0; f < numFrames; f++) {
        for (let k = 0; k < numBins; k++) {
          const val = stftRes.magDb[f * numBins + k];
          const rgb = warmColorMap((val - minDb) / span);
          const row = numBins - 1 - k;
          const idx = (row * numFrames + f) * 4;
          data[idx] = rgb[0];
          data[idx + 1] = rgb[1];
          data[idx + 2] = rgb[2];
          data[idx + 3] = 255;
        }
      }
      octx.putImageData(img, 0, 0);
      ctx.imageSmoothingEnabled = true;
      ctx.drawImage(off, box.x, box.y, box.w, box.h);
    }
    ctx.strokeStyle = COLORS.axis;
    ctx.lineWidth = 1;
    ctx.strokeRect(box.x + 0.5, box.y + 0.5, box.w - 1, box.h - 1);
    ctx.restore();
  }

  const LAB_DIRECTORY = [
    { id: "array",      file: "array-lab.html",      labelZh: "阵列与波束",   labelEn: "Array & Beam" },
    { id: "doa",        file: "doa-lab.html",        labelZh: "DOA 定位",     labelEn: "DOA" },
    { id: "aec",        file: "aec-lab.html",        labelZh: "AEC 回声消除", labelEn: "AEC" },
    { id: "wpe",        file: "wpe-lab.html",        labelZh: "WPE 去混响",   labelEn: "WPE" },
    { id: "separation", file: "separation-lab.html", labelZh: "语音分离",     labelEn: "Separation" },
    { id: "tracking",   file: "tracking-lab.html",   labelZh: "声源追踪",     labelEn: "Tracking" },
    { id: "pipeline",   file: "pipeline-lab.html",   labelZh: "前端管线",     labelEn: "Pipeline" }
  ];

  /* ---------- Reusable Shell & Audio Transport ---------- */
  function mountShell(container, spec) {
    container.textContent = "";
    const shell = el("main", { class: "lab-shell" });
    const activeLabId = spec.labId || (container && container.dataset ? container.dataset.labId : "") || embedLabId;
    const extraChapterSpecs = Array.isArray(spec.extraChapters) ? spec.extraChapters : [];

    // Standalone topnav
    const backLink = el("a", { href: resolveCourseUrl("index.html") });
    const chapterLink = spec.chapterPage
      ? el("a", { href: resolveCourseUrl(spec.chapterPage) })
      : null;
    const extraChapterLinks = extraChapterSpecs.map(function (item) {
      return {
        spec: item,
        topEl: el("a", { href: resolveCourseUrl(item.page) }),
        footerEl: el("a", { href: resolveCourseUrl(item.page) })
      };
    });

    const copyBtnTop = el("button", { type: "button", class: "lab-btn is-sm" });
    const langBtnTop = el("button", { type: "button", class: "lab-btn is-sm" });

    const navLinkChildren = [backLink, chapterLink].concat(
      extraChapterLinks.map(function (entry) { return entry.topEl; })
    );
    const navLinks = el("div", { class: "lab-topnav-links" }, navLinkChildren);
    const navActions = el("div", { class: "lab-topnav-actions" }, [copyBtnTop, langBtnTop]);
    const topNavRow = el("div", { class: "lab-topnav-row" }, [navLinks, navActions]);

    // Compact 6-lab switcher strip (hidden in ?embed=1 along with .lab-topnav)
    const switcherLabel = el("span", { class: "lab-switcher-label" });
    const switcherItems = LAB_DIRECTORY.map(function (item) {
      const isCurrent = item.id === activeLabId;
      const link = el("a", {
        class: "lab-switcher-link" + (isCurrent ? " is-current" : ""),
        href: item.file,
        "aria-current": isCurrent ? "page" : false
      });
      return { item: item, el: link, isCurrent: isCurrent };
    });
    const labSwitcher = el(
      "div",
      { class: "lab-switcher", role: "group" },
      [switcherLabel].concat(switcherItems.map(function (entry) { return entry.el; }))
    );

    const topNav = el("nav", { class: "lab-topnav" }, [topNavRow, labSwitcher]);

    // Embed compact action strip
    const copyBtnEmbed = el("button", { type: "button", class: "lab-btn is-sm" });
    const langBtnEmbed = el("button", { type: "button", class: "lab-btn is-sm" });
    const embedActions = el("div", { class: "lab-embed-actions" }, [copyBtnEmbed, langBtnEmbed]);

    const kicker = el("p", { class: "lab-kicker" });
    const h1 = el("h1");
    const lead = el("p", { class: "lab-lead" });
    const headerLeft = el("div", {}, [kicker, h1, lead]);
    const header = el("header", { class: "lab-header" }, [
      el("div", { class: "lab-header-row" }, [headerLeft, embedActions])
    ]);

    const bodySlot = el("div", { class: "lab-body" });
    const footerText = el("span");
    const footerChapter = spec.chapterPage
      ? el("a", { href: resolveCourseUrl(spec.chapterPage) })
      : null;
    const footerLinkChildren = [footerChapter].concat(
      extraChapterLinks.map(function (entry) { return entry.footerEl; })
    ).filter(Boolean);
    const footerLinks = footerLinkChildren.length > 0
      ? el("div", { class: "lab-footer-links" }, footerLinkChildren)
      : null;
    const footer = el("footer", { class: "lab-footer" }, [footerText, footerLinks]);

    shell.appendChild(topNav);
    shell.appendChild(header);
    shell.appendChild(bodySlot);
    shell.appendChild(footer);
    container.appendChild(shell);

    function syncText() {
      const en = isEn();
      const langSuffix = en ? "?lang=en" : "";
      document.documentElement.lang = en ? "en" : "zh-CN";
      document.title = en ? spec.titleEn : spec.titleZh;
      topNav.setAttribute("aria-label", pick("课程导航", "Course navigation"));
      backLink.textContent = pick("← 返回课程首页", "← Back to Course Home");
      backLink.href = resolveCourseUrl("index.html");
      if (chapterLink) {
        chapterLink.textContent = pick(spec.chapterLabelZh, spec.chapterLabelEn);
        chapterLink.href = resolveCourseUrl(spec.chapterPage);
      }
      for (let i = 0; i < extraChapterLinks.length; i++) {
        const entry = extraChapterLinks[i];
        const txt = pick(entry.spec.labelZh, entry.spec.labelEn);
        const href = resolveCourseUrl(entry.spec.page);
        entry.topEl.textContent = txt;
        entry.topEl.href = href;
        entry.footerEl.textContent = txt;
        entry.footerEl.href = href;
      }
      labSwitcher.setAttribute("aria-label", pick("切换交互声学实验室", "Switch interactive acoustic lab"));
      switcherLabel.textContent = pick("7 大实验室：", "7 Labs:");
      for (let i = 0; i < switcherItems.length; i++) {
        const entry = switcherItems[i];
        entry.el.textContent = pick(entry.item.labelZh, entry.item.labelEn);
        entry.el.href = entry.item.file + langSuffix;
      }
      const copyTxt = pick("复制当前参数链接", "Copy link");
      copyBtnTop.textContent = copyTxt;
      copyBtnEmbed.textContent = copyTxt;
      const langTxt = en ? "简体中文" : "English";
      langBtnTop.textContent = langTxt;
      langBtnTop.lang = en ? "zh-CN" : "en";
      langBtnEmbed.textContent = langTxt;
      langBtnEmbed.lang = en ? "zh-CN" : "en";
      kicker.textContent = pick(spec.kickerZh, spec.kickerEn);
      h1.textContent = pick(spec.titleZh, spec.titleEn);
      lead.textContent = pick(spec.leadZh, spec.leadEn);
      footerText.textContent = pick(
        "《麦克风阵列信号处理：从入门到工业实践》交互实验 · 浏览器本地纯计算，零外部依赖",
        "Microphone Array Signal Processing Interactive Lab · Runs locally in your browser with zero external dependencies"
      );
      if (footerChapter) {
        footerChapter.textContent = pick(spec.chapterLabelZh, spec.chapterLabelEn);
        footerChapter.href = resolveCourseUrl(spec.chapterPage);
      }
    }

    function handleLangToggle() {
      setLang(isEn() ? "zh" : "en", function () {
        syncText();
        if (typeof spec.onLangChange === "function") spec.onLangChange(currentLang);
        notifyHeight(true);
      });
    }

    function handleCopy(ev) {
      if (typeof spec.onCopyLink === "function") spec.onCopyLink(ev.currentTarget);
    }

    langBtnTop.addEventListener("click", handleLangToggle);
    langBtnEmbed.addEventListener("click", handleLangToggle);
    copyBtnTop.addEventListener("click", handleCopy);
    copyBtnEmbed.addEventListener("click", handleCopy);

    syncText();
    return {
      shell: shell,
      body: bodySlot,
      syncText: syncText
    };
  }

  function mountAudioBar(container, player, trackDefs, opts) {
    const cfg = opts || {};
    const bar = el("div", { class: "lab-audio-bar" });
    const playBtn = el("button", { type: "button", class: "lab-btn is-primary is-sm" });
    const stopBtn = el("button", { type: "button", class: "lab-btn is-sm" });
    const loopBtn = el("button", { type: "button", class: "lab-btn is-sm" });
    const dlBtn = el("button", { type: "button", class: "lab-btn is-sm" });

    const seek = el("input", {
      type: "range",
      class: "lab-audio-seek",
      min: "0",
      max: "1000",
      value: "0"
    });
    const timeOut = el("span", { class: "lab-audio-time", text: "0.0s / 0.0s" });
    const trackWrap = el("div", { class: "lab-audio-tracks" });
    const trackBtns = {};

    for (let i = 0; i < trackDefs.length; i++) {
      const td = trackDefs[i];
      const b = el("button", {
        type: "button",
        class: "lab-btn is-sm",
        "aria-pressed": "false",
        onClick: function () {
          if (typeof cfg.beforePlay === "function") cfg.beforePlay();
          player.selectTrack(td.id);
        }
      });
      trackBtns[td.id] = b;
      trackWrap.appendChild(b);
    }

    playBtn.addEventListener("click", function () {
      if (typeof cfg.beforePlay === "function") cfg.beforePlay();
      player.togglePlay();
    });
    stopBtn.addEventListener("click", function () { player.stop(); });
    loopBtn.addEventListener("click", function () {
      player.setLoop(!player.getState().loop);
    });
    seek.addEventListener("input", function () {
      const st = player.getState();
      if (st.duration > 0) player.seek((Number(seek.value) / 1000) * st.duration);
    });
    dlBtn.addEventListener("click", function () {
      if (typeof cfg.beforePlay === "function") cfg.beforePlay();
      const blob = player.getWavBlob();
      if (!blob) return;
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = (cfg.downloadPrefix || "lab-audio") + "-" + (player.getState().activeTrackId || "track") + ".wav";
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
    });

    const row1 = el("div", { class: "lab-audio-row" }, [
      playBtn,
      stopBtn,
      loopBtn,
      el("div", { class: "lab-audio-progress" }, [seek, timeOut]),
      dlBtn
    ]);
    const row2 = el("div", { class: "lab-audio-row" }, [trackWrap]);
    bar.appendChild(row1);
    bar.appendChild(row2);
    container.appendChild(bar);

    function sync(state) {
      const st = state || player.getState();
      playBtn.textContent = st.isPlaying
        ? pick("⏸ 暂停", "⏸ Pause")
        : pick("▶ 播放对比", "▶ Play");
      stopBtn.textContent = pick("■ 停止", "■ Stop");
      loopBtn.textContent = pick("循环", "Loop");
      loopBtn.setAttribute("aria-pressed", String(st.loop));
      dlBtn.textContent = pick("下载 WAV", "Download WAV");
      for (let i = 0; i < trackDefs.length; i++) {
        const td = trackDefs[i];
        const b = trackBtns[td.id];
        b.textContent = pick(td.labelZh, td.labelEn);
        b.setAttribute("aria-pressed", String(st.activeTrackId === td.id));
      }
      updateTime(st.currentTime, st.duration);
    }

    function updateTime(cur, dur) {
      timeOut.textContent = fmt(cur, 1) + "s / " + fmt(dur, 1) + "s";
      seek.value = dur > 0 ? String(Math.round((cur / dur) * 1000)) : "0";
    }

    sync();
    return { el: bar, sync: sync, updateTime: updateTime };
  }

  root.LabUI = {
    COLORS: COLORS,
    LAB_DIRECTORY: LAB_DIRECTORY,
    escHtml: escHtml,
    clamp: clamp,
    fmt: fmt,
    fmtSigned: fmtSigned,
    el: el,
    getLang: getLang,
    isEn: isEn,
    pick: pick,
    setLang: setLang,
    resolveCourseUrl: resolveCourseUrl,
    readParams: readParams,
    writeParams: writeParams,
    buildShareUrl: buildShareUrl,
    copyShareLink: copyShareLink,
    isEmbed: isEmbed,
    initEmbed: initEmbed,
    notifyHeight: notifyHeight,
    setupCanvas: setupCanvas,
    mapX: mapX,
    mapY: mapY,
    drawAxes: drawAxes,
    drawLineSeries: drawLineSeries,
    drawVerticalMarker: drawVerticalMarker,
    drawPolarPattern: drawPolarPattern,
    drawWaveform: drawWaveform,
    drawSpectrogram: drawSpectrogram,
    mountShell: mountShell,
    mountAudioBar: mountAudioBar
  };
})(typeof window !== "undefined" ? window : globalThis);
