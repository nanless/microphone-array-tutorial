/* Microphone Array Signal Processing — Synchronized Web Audio A/B Compare Deck
 * Exports:
 *   window.MaspAudioStage = { claim, release, pauseAll }
 * Features:
 *   - Global single-active audio mutex across A/B decks, native <audio>, course_home LOCATA, and lab iframes
 *   - Auto-groups consecutive/related .audio-sample tracks into hardware-clock-aligned Web Audio A/B decks
 *   - 15 ms linear crossfade click-free switching, hotkeys 1–9 & Space, multi-channel selector
 *   - HiDPI Canvas waveform + 512-pt Radix-2 STFT spectrogram + score window overlays & loop region drag
 *   - Blind A/B shuffle/pick/reveal mode
 *   - Pre-rendered plot_meta cursor sync & click-to-seek
 *   - Graceful file:// fallback to native <audio> with serve_site.py hint
 */
(function () {
  "use strict";

  /* ==================== 1. Global Single-Active Audio Mutex ==================== */
  var activeOwner = null;
  var activePauseFn = null;
  var nativeIdSeq = 0;

  function isMediaElement(x) {
    if (!x || typeof x !== "object") return false;
    if (typeof HTMLMediaElement !== "undefined" && x instanceof HTMLMediaElement) return true;
    return x.nodeType === 1 && (x.tagName === "AUDIO" || x.tagName === "VIDEO") && typeof x.pause === "function";
  }

  function normalizeStageOwner(ownerOrEl, pauseFn) {
    if (isMediaElement(ownerOrEl)) {
      var el = ownerOrEl;
      if (!el.dataset.maspStageId) {
        el.dataset.maspStageId = "native-audio-" + (++nativeIdSeq);
      }
      var fn = typeof pauseFn === "function" ? pauseFn : function () {
        if (!el.paused) {
          try { el.pause(); } catch (_) {}
        }
      };
      return { id: el.dataset.maspStageId, pauseFn: fn };
    }
    return {
      id: ownerOrEl == null ? "" : String(ownerOrEl),
      pauseFn: typeof pauseFn === "function" ? pauseFn : null
    };
  }

  var MaspAudioStage = {
    claim: function (ownerId, pauseFn) {
      var norm = normalizeStageOwner(ownerId, pauseFn);
      var id = norm.id;
      var fn = norm.pauseFn;
      if (activeOwner && activeOwner === id) {
        activePauseFn = fn;
        return;
      }
      if (activeOwner && activeOwner !== id && typeof activePauseFn === "function") {
        try { activePauseFn(); } catch (_) {}
      }
      // Pause any native <audio> element other than the claimant
      var audios = document.querySelectorAll("audio");
      for (var i = 0; i < audios.length; i++) {
        if (audios[i].dataset.maspStageId !== id && !audios[i].paused) {
          try { audios[i].pause(); } catch (_) {}
        }
      }
      // Notify any embedded lab iframes
      if (id !== "lab-iframe" && window.MaspSite && typeof window.MaspSite.pauseLabIframes === "function") {
        window.MaspSite.pauseLabIframes();
      }
      activeOwner = id;
      activePauseFn = fn;
    },
    release: function (ownerId) {
      var id = normalizeStageOwner(ownerId).id;
      if (activeOwner === id) {
        activeOwner = null;
        activePauseFn = null;
      }
    },
    pauseAll: function (exceptOwnerId) {
      var hasExcept = exceptOwnerId != null && exceptOwnerId !== "";
      var exceptId = hasExcept ? normalizeStageOwner(exceptOwnerId).id : null;
      if (activeOwner && activeOwner !== exceptId && typeof activePauseFn === "function") {
        try { activePauseFn(); } catch (_) {}
        activeOwner = null;
        activePauseFn = null;
      }
      var audios = document.querySelectorAll("audio");
      for (var i = 0; i < audios.length; i++) {
        if ((!exceptId || audios[i].dataset.maspStageId !== exceptId) && !audios[i].paused) {
          try { audios[i].pause(); } catch (_) {}
        }
      }
      if (exceptId !== "lab-iframe" && window.MaspSite && typeof window.MaspSite.pauseLabIframes === "function") {
        window.MaspSite.pauseLabIframes();
      }
    }
  };
  window.MaspAudioStage = MaspAudioStage;

  // Capture play events from all native <audio> elements (including course_home LOCATA)
  document.addEventListener("play", function (ev) {
    var el = ev.target;
    if (!el || el.tagName !== "AUDIO") return;
    MaspAudioStage.claim(el);
  }, true);

  /* ==================== 2. Helpers & Shared AudioContext ==================== */
  var sharedCtx = null;
  function getAudioContext() {
    if (!sharedCtx) {
      var Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return null;
      sharedCtx = new Ctx();
    }
    if (sharedCtx.state === "suspended") {
      sharedCtx.resume().catch(function () {});
    }
    return sharedCtx;
  }

  function fallbackAssetBase() {
    var rootEl = document.documentElement;
    var raw = (rootEl && typeof rootEl.getAttribute === "function" && rootEl.getAttribute("data-asset-prefix")) ||
      (document.body && typeof document.body.getAttribute === "function" && document.body.getAttribute("data-asset-prefix")) || "";
    raw = String(raw || "").trim();
    if (raw) return raw.charAt(raw.length - 1) === "/" ? raw : (raw + "/");
    return /\/research\//i.test(location.pathname) ? "../assets/" : "assets/";
  }

  function site() {
    if (window.MaspSite) return window.MaspSite;
    var ab = fallbackAssetBase();
    var srp = ab.replace(/assets\/$/, "");
    return {
      lang: /^en/i.test(document.documentElement.lang || "") ? "en" : "zh",
      assetBase: ab,
      siteRootPrefix: srp,
      t: function (k) { return k; },
      resolveSiteHref: function (u) {
        if (!u) return "#";
        if (/^(?:https?:|mailto:|data:|#|\/)/i.test(u)) return u;
        return srp + String(u).replace(/^\.\//, "");
      },
      loadScriptOnce: function (src) {
        return new Promise(function (resolve, reject) {
          var s = document.createElement("script");
          s.src = src;
          s.onload = resolve;
          s.onerror = reject;
          document.head.appendChild(s);
        });
      }
    };
  }

  function escHtml(s) {
    return window.MaspSafe ? window.MaspSafe.escHtml(s) : String(s || "").replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function normalizeAudioKey(src) {
    if (!src) return "";
    var clean = String(src).split("#")[0].split("?")[0];
    // Strip ../site/ (English edition) or ../ (research pages)
    if (clean.indexOf("assets/") !== -1) {
      var idx = clean.indexOf("assets/");
      return "../" + clean.slice(idx);
    }
    clean = clean.replace(/^(?:\.\.\/)+site\//, "");
    clean = clean.replace(/^(?:\.\.\/)+/, "");
    return clean;
  }

  function fmtTime(sec) {
    var s = Math.max(0, Number(sec) || 0);
    var m = Math.floor(s / 60);
    var rem = s - m * 60;
    return (m > 0 ? m + ":" + (rem < 10 ? "0" : "") : "") + rem.toFixed(2) + "s";
  }

  /* ==================== 3. 512-Point In-Place Radix-2 FFT & STFT Spectrogram ==================== */
  var FFT_N = 512;
  var FFT_HOP = 128;
  var HANN_512 = new Float32Array(FFT_N);
  var BIT_REV = new Uint16Array(FFT_N);
  var COS_TAB = new Float32Array(FFT_N / 2);
  var SIN_TAB = new Float32Array(FFT_N / 2);

  (function initFftTables() {
    var bits = 9; // log2(512)
    for (var i = 0; i < FFT_N; i++) {
      HANN_512[i] = 0.5 * (1 - Math.cos((2 * Math.PI * i) / FFT_N));
      var rev = 0;
      for (var b = 0; b < bits; b++) rev = (rev << 1) | ((i >> b) & 1);
      BIT_REV[i] = rev;
    }
    for (var k = 0; k < FFT_N / 2; k++) {
      var ang = (-2 * Math.PI * k) / FFT_N;
      COS_TAB[k] = Math.cos(ang);
      SIN_TAB[k] = Math.sin(ang);
    }
  })();

  function fft512(re, im) {
    for (var i = 0; i < FFT_N; i++) {
      var j = BIT_REV[i];
      if (j > i) {
        var tr = re[i]; re[i] = re[j]; re[j] = tr;
        var ti = im[i]; im[i] = im[j]; im[j] = ti;
      }
    }
    for (var size = 2; size <= FFT_N; size <<= 1) {
      var half = size >> 1;
      var step = FFT_N / size;
      for (var start = 0; start < FFT_N; start += size) {
        for (var k = 0; k < half; k++) {
          var idx = k * step;
          var wr = COS_TAB[idx];
          var wi = SIN_TAB[idx];
          var u = start + k;
          var v = u + half;
          var vr = re[v] * wr - im[v] * wi;
          var vi = re[v] * wi + im[v] * wr;
          re[v] = re[u] - vr;
          im[v] = im[u] - vi;
          re[u] += vr;
          im[u] += vi;
        }
      }
    }
  }

  // Academic warm-paper-friendly spectrogram palette (deep navy -> teal -> amber -> rust)
  var SPEC_LUT = (function buildPalette() {
    var stops = [
      [0.00, 248, 246, 241],
      [0.20, 206, 224, 238],
      [0.45, 42, 114, 156],
      [0.70, 35, 114, 99],
      [0.86, 212, 134, 46],
      [1.00, 168, 46, 28]
    ];
    var lut = new Uint8ClampedArray(256 * 3);
    for (var i = 0; i < 256; i++) {
      var v = i / 255;
      var s0 = stops[0], s1 = stops[stops.length - 1];
      for (var s = 0; s < stops.length - 1; s++) {
        if (v >= stops[s][0] && v <= stops[s + 1][0]) {
          s0 = stops[s]; s1 = stops[s + 1]; break;
        }
      }
      var t = s1[0] > s0[0] ? (v - s0[0]) / (s1[0] - s0[0]) : 0;
      lut[i * 3] = Math.round(s0[1] + (s1[1] - s0[1]) * t);
      lut[i * 3 + 1] = Math.round(s0[2] + (s1[2] - s0[2]) * t);
      lut[i * 3 + 2] = Math.round(s0[3] + (s1[3] - s0[3]) * t);
    }
    return lut;
  })();

  function getChannelMonoData(buffer, chMode) {
    var nCh = buffer.numberOfChannels;
    var len = buffer.length;
    if (typeof chMode === "number" && chMode >= 0 && chMode < nCh) {
      return buffer.getChannelData(chMode);
    }
    if (nCh === 1 || chMode === "all") {
      return buffer.getChannelData(0);
    }
    var out = new Float32Array(len);
    var scale = 1 / nCh;
    for (var c = 0; c < nCh; c++) {
      var d = buffer.getChannelData(c);
      for (var i = 0; i < len; i++) out[i] += d[i] * scale;
    }
    return out;
  }

  function computeSpectrogramOffscreen(samples) {
    var totalFrames = Math.max(1, Math.floor((samples.length - FFT_N) / FFT_HOP) + 1);
    var stride = Math.max(1, Math.ceil(totalFrames / 420));
    var cols = Math.max(1, Math.ceil(totalFrames / stride));
    var bins = FFT_N / 2 + 1;
    var off = document.createElement("canvas");
    off.width = cols;
    off.height = bins;
    var ctx = off.getContext("2d");
    var img = ctx.createImageData(cols, bins);
    var px = img.data;

    var re = new Float32Array(FFT_N);
    var im = new Float32Array(FFT_N);
    var mags = new Float32Array(cols * bins);
    var maxDb = -120;

    for (var col = 0; col < cols; col++) {
      var offset = col * stride * FFT_HOP;
      for (var i = 0; i < FFT_N; i++) {
        var s = offset + i < samples.length ? samples[offset + i] : 0;
        re[i] = s * HANN_512[i];
        im[i] = 0;
      }
      fft512(re, im);
      for (var b = 0; b < bins; b++) {
        var p = re[b] * re[b] + im[b] * im[b];
        var db = 10 * Math.log10(p + 1e-12);
        mags[col * bins + b] = db;
        if (db > maxDb) maxDb = db;
      }
    }

    var minDb = maxDb - 72;
    var invSpan = 1 / Math.max(1, maxDb - minDb);
    for (var col2 = 0; col2 < cols; col2++) {
      for (var b2 = 0; b2 < bins; b2++) {
        var norm = Math.max(0, Math.min(1, (mags[col2 * bins + b2] - minDb) * invSpan));
        var ci = Math.min(255, Math.floor(norm * 255)) * 3;
        var y = bins - 1 - b2;
        var o = (y * cols + col2) * 4;
        px[o] = SPEC_LUT[ci];
        px[o + 1] = SPEC_LUT[ci + 1];
        px[o + 2] = SPEC_LUT[ci + 2];
        px[o + 3] = 255;
      }
    }
    ctx.putImageData(img, 0, 0);
    return off;
  }

  /* ==================== 4. Deck Class (Web Audio Synchronized A/B Engine) ==================== */
  var deckSeq = 0;
  var lastActiveDeck = null;

  function fmtGain(gain) {
    var num = Number(gain);
    if (!isFinite(num)) return String(gain);
    return num.toFixed(4).replace(/\.?0+$/, "");
  }

  function getPlotBox(pm) {
    if (!pm || typeof pm !== "object") return [0, 1];
    if (Array.isArray(pm.plot_box) && pm.plot_box.length === 2) return pm.plot_box;
    if (typeof pm.plot_x0_pct === "number" && typeof pm.plot_x1_pct === "number") {
      return [pm.plot_x0_pct / 100, pm.plot_x1_pct / 100];
    }
    return [0, 1];
  }

  function AudioCompareDeck(tracks, options) {
    this.id = "ab-deck-" + (++deckSeq);
    this.tracks = tracks; // [{ src, normKey, label, meta, audioEl }]
    this.options = options || {};
    this.activeIdx = 0;
    this.buffers = new Array(tracks.length);
    this.specCache = Object.create(null);
    this.loading = false;
    this.loaded = false;
    this.failed = false;

    this.playing = false;
    this.startCtxTime = 0;
    this.offsetSec = 0;
    var initMeta = this._groupMeta();
    this.duration = (initMeta && typeof initMeta.duration_s === "number" && initMeta.duration_s > 0) ? initMeta.duration_s : 0;
    this.volume = 0.85;
    this.chMode = "all"; // "all" | "mono" | 0..N-1

    this.loopEnabled = false;
    this.loopStart = 0;
    this.loopEnd = 0;

    this.blindMode = false;
    this.blindOrder = [];
    this.blindPickedPos = -1;
    this.blindRevealed = false;

    this.nodes = null; // { sources, gains, master }
    this.rafId = 0;
    this.dragStartSec = null;

    this.windows = this._collectWindows();
    this.plotMeta = this._findPlotMeta();
    this.viewMode = (this.plotMeta && (this.plotMeta.image || this.plotMeta.src)) ? "plot" : "wave"; // "wave" | "spec" | "both" | "plot"
    this.el = this._buildDom();
  }

  function resolveWindowLabel(win, lang) {
    if (!win || typeof win !== "object") return "";
    if (lang === "en") {
      return String(win.label_en || win.label || win.label_zh || "");
    }
    return String(win.label_zh || win.label || win.label_en || "");
  }

  AudioCompareDeck.prototype._collectWindows = function () {
    var out = [];
    var seen = Object.create(null);
    for (var i = 0; i < this.tracks.length; i++) {
      var m = this.tracks[i].meta;
      if (m && Array.isArray(m.windows) && m.windows.length) {
        for (var j = 0; j < m.windows.length; j++) {
          var w = m.windows[j];
          var key = String(w.label || w.label_zh || w.label_en || "") + ":" + Number(w.start_s).toFixed(3) + ":" + Number(w.end_s).toFixed(3);
          if (!seen[key]) {
            seen[key] = true;
            out.push(w);
          }
        }
      }
    }
    return out;
  };

  AudioCompareDeck.prototype._findPlotMeta = function () {
    for (var i = 0; i < this.tracks.length; i++) {
      var m = this.tracks[i].meta;
      if (m && m.plot_meta && typeof m.plot_meta === "object" && (m.plot_meta.image || m.plot_meta.src)) {
        return m.plot_meta;
      }
    }
    return null;
  };

  AudioCompareDeck.prototype._activePlotMeta = function () {
    var tr = this.tracks[this.activeIdx];
    if (tr && tr.meta && tr.meta.plot_meta && typeof tr.meta.plot_meta === "object" && (tr.meta.plot_meta.image || tr.meta.plot_meta.src)) {
      return tr.meta.plot_meta;
    }
    return this.plotMeta;
  };

  AudioCompareDeck.prototype._resolvePlotSrc = function (pm) {
    if (!pm) return "";
    var S = site();
    var imgRel = (S.lang === "en" && pm.image_en) ? pm.image_en : (pm.image || pm.src || "");
    if (!imgRel) return "";
    if (/^(?:https?:|data:|\/)/i.test(imgRel)) return imgRel;
    if (typeof S.resolveSiteHref === "function") return S.resolveSiteHref(imgRel);
    var prefix = typeof S.siteRootPrefix === "string"
      ? S.siteRootPrefix
      : (S.assetBase ? S.assetBase.replace(/assets\/$/, "") : (S.isResearch ? "../" : ""));
    return prefix + imgRel;
  };

  AudioCompareDeck.prototype._syncPlotImage = function () {
    if (!this.plotImg) return;
    var pm = this._activePlotMeta();
    var resolved = this._resolvePlotSrc(pm);
    if (resolved && this.plotImg.getAttribute("src") !== resolved) {
      this.plotImg.setAttribute("src", resolved);
    }
    var tr = this.tracks[this.activeIdx];
    var isBlindHidden = this.blindMode && !this.blindRevealed;
    var blindPos = isBlindHidden ? this.blindOrder.indexOf(this.activeIdx) : -1;
    var capLabel = isBlindHidden
      ? ("Track " + String.fromCharCode(65 + Math.max(0, blindPos)))
      : (tr ? tr.label : "");
    this.plotImg.alt = capLabel ? (capLabel + " — Audio analysis plot") : "Audio analysis plot";
    if (this.plotCaption) {
      var S = site();
      if (pm && pm.per_track && capLabel) {
        this.plotCaption.textContent = (S.lang === "en" ? "Current track: " : "当前轨道：") + capLabel;
        this.plotCaption.hidden = false;
      } else {
        this.plotCaption.hidden = true;
      }
    }
  };

  AudioCompareDeck.prototype._formatMetaBadge = function (meta) {
    if (!meta || !meta.fs) return "";
    return meta.fs + " Hz · " + (meta.channels || 1) + "ch" + (meta.duration_s ? " · " + Number(meta.duration_s).toFixed(2) + "s" : "");
  };

  AudioCompareDeck.prototype._syncMetaBadge = function () {
    if (!this.fsBadge) return;
    var tr = this.tracks[this.activeIdx];
    var m = (tr && tr.meta) || this._groupMeta();
    var txt = this._formatMetaBadge(m);
    if (txt) this.fsBadge.textContent = txt;
  };

  AudioCompareDeck.prototype._groupMeta = function () {
    for (var i = 0; i < this.tracks.length; i++) {
      if (this.tracks[i].meta) return this.tracks[i].meta;
    }
    return null;
  };

  AudioCompareDeck.prototype._buildDom = function () {
    var S = site();
    var self = this;
    var meta = this._groupMeta();
    var deck = document.createElement("div");
    deck.className = "masp-ab-deck";
    deck.setAttribute("tabindex", "0");
    deck.setAttribute("role", "region");
    deck.setAttribute("aria-label", S.t("audio.deck_title"));

    // Header
    var head = document.createElement("div");
    head.className = "masp-ab-head";
    var titleWrap = document.createElement("div");
    titleWrap.className = "masp-ab-title-wrap";
    var titleEl = document.createElement("span");
    titleEl.className = "masp-ab-title";
    titleEl.textContent = S.t("audio.deck_title") + (meta && meta.group ? " · " + meta.group : "");
    titleWrap.appendChild(titleEl);
    if (meta && (meta.is_real || meta.folder === "../assets/real_audio_clinic")) {
      var realBadge = document.createElement("span");
      realBadge.className = "masp-ab-badge is-real";
      realBadge.textContent = S.lang === "en" ? "Real Audio" : "真实音频";
      titleWrap.appendChild(realBadge);
    }
    if (meta && meta.fs) {
      this.fsBadge = document.createElement("span");
      this.fsBadge.className = "masp-ab-badge";
      this.fsBadge.textContent = this._formatMetaBadge(meta);
      titleWrap.appendChild(this.fsBadge);
    }
    if (meta && meta.gain != null) {
      var gBadge = document.createElement("span");
      gBadge.className = "masp-ab-badge";
      gBadge.textContent = S.t("audio.gain_badge", { gain: fmtGain(meta.gain) });
      titleWrap.appendChild(gBadge);
    }

    var headTools = document.createElement("div");
    headTools.className = "masp-ab-head-tools";

    // View mode buttons
    var views = [
      ["wave", S.t("audio.view_wave")],
      ["spec", S.t("audio.view_spec")],
      ["both", S.t("audio.view_both")]
    ];
    if (this.plotMeta && (this.plotMeta.image || this.plotMeta.src)) {
      views.push(["plot", S.t("audio.view_plot")]);
    }
    this.viewBtns = [];
    for (var v = 0; v < views.length; v++) {
      var vb = document.createElement("button");
      vb.type = "button";
      vb.className = "masp-mini-btn" + (views[v][0] === this.viewMode ? " is-done" : "");
      vb.dataset.viewMode = views[v][0];
      vb.textContent = views[v][1];
      (function (vm) {
        vb.addEventListener("click", function () { self.setViewMode(vm); });
      })(views[v][0]);
      headTools.appendChild(vb);
      this.viewBtns.push(vb);
    }

    // Blind A/B toggle
    this.blindBtn = document.createElement("button");
    this.blindBtn.type = "button";
    this.blindBtn.className = "masp-mini-btn";
    this.blindBtn.textContent = S.t("audio.blind_on");
    this.blindBtn.addEventListener("click", function () { self.toggleBlindMode(); });
    headTools.appendChild(this.blindBtn);

    head.appendChild(titleWrap);
    head.appendChild(headTools);
    deck.appendChild(head);

    // Blind A/B Banner
    this.blindBanner = document.createElement("div");
    this.blindBanner.className = "masp-ab-blind-banner";
    this.blindBanner.hidden = true;
    deck.appendChild(this.blindBanner);

    // Track selector strip
    this.tracksBar = document.createElement("div");
    this.tracksBar.className = "masp-ab-tracks";
    deck.appendChild(this.tracksBar);
    this._renderTrackButtons();

    // Canvas & optional pre-rendered plot area
    var canvasWrap = document.createElement("div");
    canvasWrap.className = "masp-ab-canvas-wrap";
    this.canvas = document.createElement("canvas");
    this.canvas.className = "masp-ab-canvas";
    canvasWrap.appendChild(this.canvas);

    this.plotWrap = document.createElement("div");
    this.plotWrap.className = "masp-ab-plot-wrap";
    if (this.plotMeta && (this.plotMeta.image || this.plotMeta.src)) {
      var plotStage = document.createElement("div");
      plotStage.className = "masp-ab-plot-stage";
      var plotImg = document.createElement("img");
      plotImg.decoding = "async";
      this.plotImg = plotImg;
      this.plotCursor = document.createElement("div");
      this.plotCursor.className = "masp-ab-plot-cursor";
      plotStage.appendChild(plotImg);
      plotStage.appendChild(this.plotCursor);
      this.plotCaption = document.createElement("div");
      this.plotCaption.className = "masp-ab-plot-caption";
      this.plotCaption.hidden = true;
      this.plotWrap.appendChild(plotStage);
      this.plotWrap.appendChild(this.plotCaption);
      this._syncPlotImage();
      plotStage.addEventListener("click", function (ev) {
        var pm = self._activePlotMeta();
        var dur = self.duration || (pm && typeof pm.t_max === "number" ? pm.t_max : 0);
        if (!dur) return;
        var rect = plotStage.getBoundingClientRect();
        var box = getPlotBox(pm);
        var xFrac = (ev.clientX - rect.left) / Math.max(1, rect.width);
        var rel = (xFrac - box[0]) / Math.max(0.01, box[1] - box[0]);
        var tMin = (pm && typeof pm.t_min === "number") ? pm.t_min : 0;
        var tMax = (pm && typeof pm.t_max === "number") ? pm.t_max : dur;
        var targetSec = Math.max(0, Math.min(dur, tMin + Math.max(0, Math.min(1, rel)) * (tMax - tMin)));
        self.seekTo(targetSec);
      });
    }
    canvasWrap.appendChild(this.plotWrap);
    if (this.viewMode === "plot") {
      this.plotWrap.classList.add("is-open");
      this.canvas.style.display = "none";
    }
    deck.appendChild(canvasWrap);

    // Score window quick-jump chips
    if (this.windows.length) {
      var winBar = document.createElement("div");
      winBar.className = "masp-ab-windows";
      for (var w = 0; w < this.windows.length; w++) {
        var win = this.windows[w];
        var wb = document.createElement("button");
        wb.type = "button";
        wb.className = "masp-ab-win-chip";
        wb.textContent = resolveWindowLabel(win, S.lang) + " [" + win.start_s.toFixed(2) + "–" + win.end_s.toFixed(2) + "s]";
        (function (wn) {
          wb.addEventListener("click", function () {
            self.loopStart = wn.start_s;
            self.loopEnd = wn.end_s;
            self.loopEnabled = true;
            self._syncLoopBtn();
            self.seekTo(wn.start_s);
            if (!self.playing) self.play();
          });
        })(win);
        winBar.appendChild(wb);
      }
      deck.appendChild(winBar);
    }

    // Controls bar
    var ctrl = document.createElement("div");
    ctrl.className = "masp-ab-controls";
    this.playBtn = document.createElement("button");
    this.playBtn.type = "button";
    this.playBtn.className = "masp-ab-play";
    this.playBtn.textContent = S.t("audio.play");
    this.playBtn.addEventListener("click", function () { self.togglePlay(); });

    this.stopBtn = document.createElement("button");
    this.stopBtn.type = "button";
    this.stopBtn.className = "masp-mini-btn";
    this.stopBtn.textContent = S.t("audio.stop");
    this.stopBtn.addEventListener("click", function () { self.stop(); });

    this.timeEl = document.createElement("span");
    this.timeEl.className = "masp-ab-time";
    this.timeEl.textContent = "0.00s / " + (meta && meta.duration_s ? fmtTime(meta.duration_s) : "--");

    this.loopBtn = document.createElement("button");
    this.loopBtn.type = "button";
    this.loopBtn.className = "masp-mini-btn";
    this.loopBtn.textContent = S.t("audio.loop_off");
    this.loopBtn.addEventListener("click", function () {
      self.loopEnabled = !self.loopEnabled;
      if (self.loopEnabled && self.loopEnd <= self.loopStart && self.duration > 0) {
        self.loopStart = 0;
        self.loopEnd = self.duration;
      }
      self._syncLoopBtn();
      self.draw();
    });

    this.chSelect = document.createElement("select");
    this.chSelect.className = "masp-ab-select";
    this.chSelect.hidden = true;
    this.chSelect.addEventListener("change", function () {
      var val = self.chSelect.value;
      self.chMode = (val === "all" || val === "mono") ? val : Number(val);
      self.specCache = Object.create(null);
      if (self.playing) {
        var cur = self.currentTime();
        self._stopNodesOnly();
        self._startNodesAt(cur);
      }
      self.draw();
    });

    var vol = document.createElement("input");
    vol.type = "range";
    vol.className = "masp-ab-vol";
    vol.min = "0";
    vol.max = "1";
    vol.step = "0.02";
    vol.value = String(this.volume);
    vol.setAttribute("aria-label", "Volume");
    vol.addEventListener("input", function () {
      self.volume = Number(vol.value);
      if (self.nodes && self.nodes.master && sharedCtx) {
        self.nodes.master.gain.setTargetAtTime(self.volume, sharedCtx.currentTime, 0.01);
      }
    });

    ctrl.appendChild(this.playBtn);
    ctrl.appendChild(this.stopBtn);
    ctrl.appendChild(this.timeEl);
    ctrl.appendChild(this.loopBtn);
    ctrl.appendChild(this.chSelect);
    ctrl.appendChild(vol);
    deck.appendChild(ctrl);

    // Reveal results box
    this.revealEl = document.createElement("div");
    this.revealEl.className = "masp-ab-reveal";
    this.revealEl.hidden = true;
    deck.appendChild(this.revealEl);

    // Status / hint bar
    this.statusEl = document.createElement("div");
    this.statusEl.className = "masp-ab-status";
    this.statusEl.textContent = S.t("audio.shortcut_hint");
    deck.appendChild(this.statusEl);

    // Canvas pointer interactions (click to seek, drag to select loop region)
    this._bindCanvasPointer();

    // Keyboard shortcuts while focused inside deck
    deck.addEventListener("keydown", function (ev) {
      if (ev.target && /^(INPUT|SELECT|TEXTAREA)$/.test(ev.target.tagName)) return;
      self.handleKey(ev);
    });

    return deck;
  };

  AudioCompareDeck.prototype._syncLoopBtn = function () {
    var S = site();
    this.loopBtn.classList.toggle("is-done", this.loopEnabled);
    this.loopBtn.textContent = this.loopEnabled ? S.t("audio.loop_on") : S.t("audio.loop_off");
  };

  AudioCompareDeck.prototype._renderTrackButtons = function () {
    var self = this;
    this.tracksBar.innerHTML = "";
    var order = this.blindMode ? this.blindOrder : this.tracks.map(function (_, i) { return i; });
    for (var pos = 0; pos < order.length; pos++) {
      var realIdx = order[pos];
      var tr = this.tracks[realIdx];
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "masp-ab-track-btn" + (realIdx === this.activeIdx ? " is-active" : "");
      var label = this.blindMode
        ? ("Track " + String.fromCharCode(65 + pos) + (this.blindPickedPos === pos ? " ★" : ""))
        : tr.label;
      btn.innerHTML =
        (pos < 9 ? '<span class="masp-ab-key">' + (pos + 1) + "</span>" : "") +
        "<span>" + escHtml(label) + "</span>";
      (function (rIdx) {
        btn.addEventListener("click", function () {
          lastActiveDeck = self;
          self.selectTrack(rIdx);
        });
      })(realIdx);
      this.tracksBar.appendChild(btn);
    }
  };

  AudioCompareDeck.prototype._syncChannelSelect = function () {
    var S = site();
    var maxCh = 1;
    for (var i = 0; i < this.buffers.length; i++) {
      if (this.buffers[i] && this.buffers[i].numberOfChannels > maxCh) {
        maxCh = this.buffers[i].numberOfChannels;
      }
    }
    if (maxCh <= 1) {
      this.chSelect.hidden = true;
      return;
    }
    this.chSelect.hidden = false;
    var prev = String(this.chMode);
    var opts = [
      '<option value="all">' + escHtml(S.t("audio.ch_all")) + "</option>",
      '<option value="mono">' + escHtml(S.t("audio.ch_mono")) + "</option>"
    ];
    for (var c = 0; c < maxCh; c++) {
      opts.push('<option value="' + c + '">' + escHtml(S.t("audio.ch_n", { n: c + 1 })) + "</option>");
    }
    this.chSelect.innerHTML = opts.join("");
    this.chSelect.value = prev;
  };

  AudioCompareDeck.prototype._bindCanvasPointer = function () {
    var self = this;
    function xToSec(ev) {
      var rect = self.canvas.getBoundingClientRect();
      var frac = Math.max(0, Math.min(1, (ev.clientX - rect.left) / Math.max(1, rect.width)));
      return frac * (self.duration || 0);
    }
    this.canvas.addEventListener("pointerdown", function (ev) {
      if (!self.duration) return;
      self.canvas.setPointerCapture(ev.pointerId);
      self.dragStartSec = xToSec(ev);
    });
    this.canvas.addEventListener("pointermove", function (ev) {
      if (self.dragStartSec == null || !self.duration) return;
      var cur = xToSec(ev);
      if (Math.abs(cur - self.dragStartSec) > 0.04) {
        self.loopStart = Math.min(self.dragStartSec, cur);
        self.loopEnd = Math.max(self.dragStartSec, cur);
        self.loopEnabled = true;
        self._syncLoopBtn();
        self.draw();
      }
    });
    this.canvas.addEventListener("pointerup", function (ev) {
      if (self.dragStartSec == null || !self.duration) return;
      var endSec = xToSec(ev);
      var dist = Math.abs(endSec - self.dragStartSec);
      var start = self.dragStartSec;
      self.dragStartSec = null;
      if (dist <= 0.04) {
        self.seekTo(endSec);
      } else {
        self.loopStart = Math.min(start, endSec);
        self.loopEnd = Math.max(start, endSec);
        self.loopEnabled = true;
        self._syncLoopBtn();
        self.seekTo(self.loopStart);
      }
    });
  };

  AudioCompareDeck.prototype.ensureLoaded = function () {
    var self = this;
    var S = site();
    if (this.loaded) return Promise.resolve(true);
    if (this.loading) {
      return new Promise(function (resolve) {
        var check = setInterval(function () {
          if (!self.loading) { clearInterval(check); resolve(self.loaded); }
        }, 60);
      });
    }
    var ctx = getAudioContext();
    if (!ctx) {
      this._triggerFallback();
      return Promise.resolve(false);
    }
    this.loading = true;
    this.statusEl.className = "masp-ab-status";
    this.statusEl.textContent = S.t("audio.loading");

    var promises = this.tracks.map(function (tr, idx) {
      return fetch(tr.src)
        .then(function (resp) {
          if (!resp.ok) throw new Error("HTTP " + resp.status);
          return resp.arrayBuffer();
        })
        .then(function (arr) {
          return ctx.decodeAudioData(arr);
        })
        .then(function (buf) {
          self.buffers[idx] = buf;
          return buf;
        });
    });

    return Promise.all(promises)
      .then(function () {
        self.loading = false;
        self.loaded = true;
        var maxDur = 0;
        for (var i = 0; i < self.buffers.length; i++) {
          if (self.buffers[i] && self.buffers[i].duration > maxDur) maxDur = self.buffers[i].duration;
        }
        self.duration = maxDur;
        self._syncChannelSelect();
        self.statusEl.textContent = S.t("audio.shortcut_hint");
        self.timeEl.textContent = fmtTime(self.offsetSec) + " / " + fmtTime(self.duration);
        self.draw();
        return true;
      })
      .catch(function () {
        self.loading = false;
        self._triggerFallback();
        return false;
      });
  };

  AudioCompareDeck.prototype._triggerFallback = function () {
    var S = site();
    this.failed = true;
    this.statusEl.className = "masp-ab-status is-warn";
    this.statusEl.textContent = S.t("audio.file_fallback");
    if (this.rawDetails) this.rawDetails.open = true;
  };

  AudioCompareDeck.prototype.currentTime = function () {
    if (!this.playing || !sharedCtx) return this.offsetSec;
    var elapsed = Math.max(0, sharedCtx.currentTime - this.startCtxTime);
    return Math.min(this.duration, this.offsetSec + elapsed);
  };

  AudioCompareDeck.prototype._buildRouteNode = function (ctx, buf, gainNode) {
    var src = ctx.createBufferSource();
    src.buffer = buf;
    if (typeof this.chMode === "number" && buf.numberOfChannels > 1 && this.chMode < buf.numberOfChannels) {
      var splitter = ctx.createChannelSplitter(buf.numberOfChannels);
      var merger = ctx.createChannelMerger(2);
      src.connect(splitter);
      splitter.connect(merger, this.chMode, 0);
      splitter.connect(merger, this.chMode, 1);
      merger.connect(gainNode);
    } else if (this.chMode === "mono" && buf.numberOfChannels > 1) {
      gainNode.channelCount = 1;
      gainNode.channelCountMode = "explicit";
      src.connect(gainNode);
    } else {
      src.connect(gainNode);
    }
    return src;
  };

  AudioCompareDeck.prototype._startNodesAt = function (sec) {
    var ctx = getAudioContext();
    if (!ctx || !this.loaded) return;
    var startOffset = Math.max(0, Math.min(this.duration - 0.005, sec));
    var master = ctx.createGain();
    master.gain.value = this.volume;
    master.connect(ctx.destination);

    var sources = [];
    var gains = [];
    var startAt = ctx.currentTime + 0.015; // Shared hardware clock start anchor

    for (var i = 0; i < this.buffers.length; i++) {
      var buf = this.buffers[i];
      if (!buf) continue;
      var g = ctx.createGain();
      g.gain.setValueAtTime(i === this.activeIdx ? 1.0 : 0.0, startAt);
      g.connect(master);
      var src = this._buildRouteNode(ctx, buf, g);
      if (startOffset < buf.duration) {
        src.start(startAt, startOffset);
      }
      sources[i] = src;
      gains[i] = g;
    }

    this.nodes = { sources: sources, gains: gains, master: master };
    this.startCtxTime = startAt;
    this.offsetSec = startOffset;
    this.playing = true;
    this.playBtn.textContent = site().t("audio.pause");
    this._startRaf();
  };

  AudioCompareDeck.prototype._stopNodesOnly = function () {
    if (this.nodes) {
      for (var i = 0; i < this.nodes.sources.length; i++) {
        if (this.nodes.sources[i]) {
          try { this.nodes.sources[i].stop(); } catch (_) {}
          try { this.nodes.sources[i].disconnect(); } catch (_) {}
        }
      }
      try { this.nodes.master.disconnect(); } catch (_) {}
      this.nodes = null;
    }
    this.playing = false;
    cancelAnimationFrame(this.rafId);
  };

  AudioCompareDeck.prototype.play = function () {
    var self = this;
    lastActiveDeck = this;
    this.ensureLoaded().then(function (ok) {
      if (!ok) return;
      MaspAudioStage.claim(self.id, function () { self.pause(); });
      if (self.offsetSec >= self.duration - 0.02) self.offsetSec = 0;
      if (self.loopEnabled && self.loopEnd > self.loopStart) {
        if (self.offsetSec < self.loopStart || self.offsetSec >= self.loopEnd) {
          self.offsetSec = self.loopStart;
        }
      }
      self._stopNodesOnly();
      self._startNodesAt(self.offsetSec);
    });
  };

  AudioCompareDeck.prototype.pause = function () {
    if (!this.playing) return;
    this.offsetSec = this.currentTime();
    this._stopNodesOnly();
    this.playBtn.textContent = site().t("audio.play");
    MaspAudioStage.release(this.id);
    this.draw();
  };

  AudioCompareDeck.prototype.stop = function () {
    this._stopNodesOnly();
    this.offsetSec = 0;
    this.playBtn.textContent = site().t("audio.play");
    this.timeEl.textContent = "0.00s / " + fmtTime(this.duration);
    MaspAudioStage.release(this.id);
    this.draw();
  };

  AudioCompareDeck.prototype.togglePlay = function () {
    if (this.playing) this.pause(); else this.play();
  };

  AudioCompareDeck.prototype.seekTo = function (sec) {
    this.offsetSec = Math.max(0, Math.min(this.duration || 0, sec));
    if (this.playing) {
      this._stopNodesOnly();
      this._startNodesAt(this.offsetSec);
    } else {
      this.timeEl.textContent = fmtTime(this.offsetSec) + " / " + fmtTime(this.duration);
      this.draw();
    }
  };

  AudioCompareDeck.prototype.selectTrack = function (realIdx) {
    if (realIdx < 0 || realIdx >= this.tracks.length) return;
    var prevIdx = this.activeIdx;
    this.activeIdx = realIdx;
    this._renderTrackButtons();
    this._syncMetaBadge();
    this._syncPlotImage();
    if (this.blindMode) this._renderBlindBanner();

    if (this.playing && this.nodes && sharedCtx && prevIdx !== realIdx) {
      // 15 ms click-free linear crossfade on hardware clock
      var now = sharedCtx.currentTime;
      var fadeSec = 0.015;
      for (var i = 0; i < this.nodes.gains.length; i++) {
        var g = this.nodes.gains[i];
        if (!g) continue;
        g.gain.cancelScheduledValues(now);
        g.gain.setValueAtTime(g.gain.value, now);
        g.gain.linearRampToValueAtTime(i === realIdx ? 1.0 : 0.0, now + fadeSec);
      }
    }
    this.draw();
  };

  AudioCompareDeck.prototype.setViewMode = function (mode) {
    this.viewMode = mode;
    for (var i = 0; i < this.viewBtns.length; i++) {
      this.viewBtns[i].classList.toggle("is-done", this.viewBtns[i].dataset.viewMode === mode);
    }
    this.canvas.classList.toggle("is-tall", mode === "both");
    this.plotWrap.classList.toggle("is-open", mode === "plot");
    this.canvas.style.display = mode === "plot" ? "none" : "block";
    if (mode === "plot") this._syncPlotImage();
    this.draw();
  };

  AudioCompareDeck.prototype.toggleBlindMode = function () {
    var S = site();
    if (!this.blindMode) {
      this.blindMode = true;
      this.blindRevealed = false;
      this.blindPickedPos = -1;
      // Fisher-Yates shuffle
      this.blindOrder = this.tracks.map(function (_, i) { return i; });
      for (var i = this.blindOrder.length - 1; i > 0; i--) {
        var j = Math.floor(Math.random() * (i + 1));
        var tmp = this.blindOrder[i]; this.blindOrder[i] = this.blindOrder[j]; this.blindOrder[j] = tmp;
      }
      this.activeIdx = this.blindOrder[0];
      this.blindBtn.textContent = S.t("audio.blind_exit");
      this.blindBtn.classList.add("is-done");
      this.revealEl.hidden = true;
      this._renderBlindBanner();
    } else {
      this.blindMode = false;
      this.blindRevealed = false;
      this.blindBanner.hidden = true;
      this.revealEl.hidden = true;
      this.blindBtn.textContent = S.t("audio.blind_on");
      this.blindBtn.classList.remove("is-done");
    }
    this._renderTrackButtons();
    this._syncMetaBadge();
    this._syncPlotImage();
    this.draw();
  };

  AudioCompareDeck.prototype._renderBlindBanner = function () {
    var S = site();
    var self = this;
    this.blindBanner.hidden = false;
    var curPos = this.blindOrder.indexOf(this.activeIdx);
    this.blindBanner.innerHTML = "";
    var msg = document.createElement("span");
    msg.textContent = S.t("audio.blind_banner");
    var btns = document.createElement("div");
    btns.style.display = "flex";
    btns.style.gap = "6px";

    var pickBtn = document.createElement("button");
    pickBtn.type = "button";
    pickBtn.className = "masp-mini-btn" + (this.blindPickedPos === curPos ? " is-done" : "");
    pickBtn.textContent = this.blindPickedPos === curPos ? S.t("audio.blind_picked") : S.t("audio.blind_pick");
    pickBtn.addEventListener("click", function () {
      self.blindPickedPos = curPos;
      self._renderTrackButtons();
      self._renderBlindBanner();
    });

    var revBtn = document.createElement("button");
    revBtn.type = "button";
    revBtn.className = "masp-mini-btn";
    revBtn.textContent = S.t("audio.blind_reveal");
    revBtn.addEventListener("click", function () { self._revealBlind(); });

    btns.appendChild(pickBtn);
    btns.appendChild(revBtn);
    this.blindBanner.appendChild(msg);
    this.blindBanner.appendChild(btns);
  };

  AudioCompareDeck.prototype._revealBlind = function () {
    var S = site();
    this.blindRevealed = true;
    var rows = [];
    for (var pos = 0; pos < this.blindOrder.length; pos++) {
      var realIdx = this.blindOrder[pos];
      var tr = this.tracks[realIdx];
      var mark = pos === this.blindPickedPos ? " ★" : "";
      var extra = "";
      if (tr.meta && tr.meta.metrics) {
        var keys = Object.keys(tr.meta.metrics).slice(0, 3);
        if (keys.length) {
          extra = " (" + keys.map(function (k) { return k + "=" + tr.meta.metrics[k]; }).join(", ") + ")";
        }
      }
      rows.push(
        "<div><strong>Track " + String.fromCharCode(65 + pos) + mark + "</strong> → " +
        escHtml(tr.label) + '<span style="color:var(--ink-muted)">' + escHtml(extra) + "</span></div>"
      );
    }
    this.revealEl.innerHTML =
      '<div style="font-weight:700;margin-bottom:4px">' + escHtml(S.t("audio.blind_revealed")) + "</div>" +
      rows.join("");
    this.revealEl.hidden = false;
    this._syncPlotImage();
  };

  AudioCompareDeck.prototype.handleKey = function (ev) {
    if (ev.key === " ") {
      ev.preventDefault();
      this.togglePlay();
      return true;
    }
    if (/^[1-9]$/.test(ev.key)) {
      var pos = Number(ev.key) - 1;
      var order = this.blindMode ? this.blindOrder : this.tracks.map(function (_, i) { return i; });
      if (pos < order.length) {
        ev.preventDefault();
        this.selectTrack(order[pos]);
        return true;
      }
    }
    return false;
  };

  AudioCompareDeck.prototype._startRaf = function () {
    var self = this;
    cancelAnimationFrame(this.rafId);
    function tick() {
      if (!self.playing) return;
      var cur = self.currentTime();
      if (self.loopEnabled && self.loopEnd > self.loopStart + 0.03 && cur >= self.loopEnd) {
        self._stopNodesOnly();
        self._startNodesAt(self.loopStart);
        return;
      }
      if (cur >= self.duration) {
        if (self.loopEnabled) {
          self._stopNodesOnly();
          self._startNodesAt(self.loopStart || 0);
          return;
        }
        self.stop();
        return;
      }
      self.timeEl.textContent = fmtTime(cur) + " / " + fmtTime(self.duration);
      self.draw(cur);
      self.rafId = requestAnimationFrame(tick);
    }
    this.rafId = requestAnimationFrame(tick);
  };

  AudioCompareDeck.prototype.draw = function (overrideSec) {
    var curSec = typeof overrideSec === "number" ? overrideSec : this.currentTime();

    // Sync pre-rendered plot cursor
    if (this.plotCursor) {
      var pm = this._activePlotMeta();
      var durRef = this.duration || (pm && typeof pm.t_max === "number" ? pm.t_max : 0);
      if (durRef > 0) {
        var box = getPlotBox(pm);
        var tMin = (pm && typeof pm.t_min === "number") ? pm.t_min : 0;
        var tMax = (pm && typeof pm.t_max === "number") ? pm.t_max : durRef;
        var frac = Math.max(0, Math.min(1, (curSec - tMin) / Math.max(0.001, tMax - tMin)));
        var pct = (box[0] + frac * (box[1] - box[0])) * 100;
        this.plotCursor.style.left = pct.toFixed(2) + "%";
      }
    }

    if (this.viewMode === "plot") return;

    var canvas = this.canvas;
    var rect = canvas.getBoundingClientRect();
    var cssW = Math.max(260, Math.round(rect.width || 600));
    var cssH = this.viewMode === "both" ? 220 : 150;
    var dpr = Math.min(2, window.devicePixelRatio || 1);
    if (canvas.width !== Math.round(cssW * dpr) || canvas.height !== Math.round(cssH * dpr)) {
      canvas.width = Math.round(cssW * dpr);
      canvas.height = Math.round(cssH * dpr);
    }
    var ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#FFFFFF";
    ctx.fillRect(0, 0, cssW, cssH);

    var buf = this.buffers[this.activeIdx];
    if (!buf) {
      var S = site();
      var guide = S.t("audio.canvas_placeholder");
      if (!guide || guide === "audio.canvas_placeholder") {
        guide = S.lang === "en"
          ? "Click Play to decode waveform & spectrogram · Keys 1–9 switch tracks"
          : "点击「播放」实时解码波形与语谱图 · 数字键 1–9 切轨";
      }
      ctx.fillStyle = "#FAF8F4";
      ctx.fillRect(0, 0, cssW, cssH);
      ctx.save();
      ctx.strokeStyle = "#DDD7CB";
      ctx.setLineDash([5, 5]);
      ctx.lineWidth = 1;
      ctx.strokeRect(12.5, 12.5, Math.max(10, cssW - 25), Math.max(10, cssH - 25));
      ctx.restore();
      ctx.strokeStyle = "#E8E3D9";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(22, cssH / 2);
      ctx.lineTo(cssW - 22, cssH / 2);
      ctx.stroke();

      var fontSize = cssW < 420 ? 11.5 : 13;
      ctx.font = "600 " + fontSize + "px -apple-system, 'PingFang SC', 'Segoe UI', sans-serif";
      ctx.fillStyle = "#5A554D";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      if (ctx.measureText(guide).width > cssW - 44 && guide.indexOf(" · ") !== -1) {
        var parts = guide.split(" · ");
        ctx.fillText(parts[0], cssW / 2, cssH / 2 - 10);
        ctx.fillStyle = "#7A7469";
        ctx.font = "500 " + Math.max(11, fontSize - 1) + "px -apple-system, 'PingFang SC', 'Segoe UI', sans-serif";
        ctx.fillText(parts.slice(1).join(" · "), cssW / 2, cssH / 2 + 12);
      } else {
        ctx.fillText(guide, cssW / 2, cssH / 2);
      }
      return;
    }

    var samples = getChannelMonoData(buf, this.chMode);
    var dur = this.duration || buf.duration || 1;

    // Draw waveform and/or spectrogram
    if (this.viewMode === "wave" || this.viewMode === "both") {
      var waveH = this.viewMode === "both" ? Math.floor(cssH * 0.44) : cssH;
      this._drawWaveform(ctx, samples, cssW, 0, waveH);
    }
    if (this.viewMode === "spec" || this.viewMode === "both") {
      var specY = this.viewMode === "both" ? Math.floor(cssH * 0.46) : 0;
      var specH = cssH - specY;
      var cacheKey = this.activeIdx + ":" + this.chMode;
      if (!this.specCache[cacheKey]) {
        this.specCache[cacheKey] = computeSpectrogramOffscreen(samples);
      }
      ctx.drawImage(this.specCache[cacheKey], 0, specY, cssW, specH);
    }

    // Score windows shading
    var curLang = site().lang;
    for (var w = 0; w < this.windows.length; w++) {
      var wn = this.windows[w];
      var x0 = (wn.start_s / dur) * cssW;
      var x1 = (wn.end_s / dur) * cssW;
      ctx.fillStyle = w % 2 === 0 ? "rgba(35, 114, 99, 0.14)" : "rgba(31, 90, 146, 0.12)";
      ctx.fillRect(x0, 0, Math.max(2, x1 - x0), cssH);
      ctx.fillStyle = "#1A574B";
      ctx.font = "10.5px monospace";
      ctx.textAlign = "left";
      ctx.fillText(resolveWindowLabel(wn, curLang), x0 + 4, 13);
    }

    // Active loop region highlight
    if (this.loopEnabled && this.loopEnd > this.loopStart) {
      var lx0 = (this.loopStart / dur) * cssW;
      var lx1 = (this.loopEnd / dur) * cssW;
      ctx.fillStyle = "rgba(184, 74, 46, 0.16)";
      ctx.fillRect(lx0, 0, Math.max(2, lx1 - lx0), cssH);
      ctx.strokeStyle = "#B84A2E";
      ctx.lineWidth = 1.5;
      ctx.strokeRect(lx0 + 0.5, 0.5, Math.max(2, lx1 - lx0) - 1, cssH - 1);
    }

    // Playhead cursor
    var px = (curSec / dur) * cssW;
    ctx.strokeStyle = "#B84A2E";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(px, 0);
    ctx.lineTo(px, cssH);
    ctx.stroke();
  };

  AudioCompareDeck.prototype._drawWaveform = function (ctx, samples, w, yTop, h) {
    var mid = yTop + h / 2;
    var amp = (h / 2) - 6;
    ctx.strokeStyle = "#E8E3D9";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(0, mid);
    ctx.lineTo(w, mid);
    ctx.stroke();

    var step = Math.max(1, Math.floor(samples.length / w));
    ctx.fillStyle = "#1F5A92";
    for (var x = 0; x < w; x++) {
      var start = x * step;
      var end = Math.min(samples.length, start + step);
      var mn = 0, mx = 0;
      for (var i = start; i < end; i++) {
        var v = samples[i];
        if (v < mn) mn = v;
        if (v > mx) mx = v;
      }
      var y1 = mid - mx * amp;
      var y2 = mid - mn * amp;
      ctx.fillRect(x, y1, 1, Math.max(1, y2 - y1));
    }
  };

  /* ==================== 5. Auto-Grouping & Mounting ==================== */
  function cleanTrackLabel(raw) {
    var s = String(raw || "").trim();
    if (!s) return "";
    // Convert mathematical ring operator after digits (e.g. 12∘ -> 12°)
    s = s.replace(/(\d+(?:\.\d+)?)\s*\u2218/g, "$1°");
    // Clean simple inline LaTeX fragments inside audio track button labels
    s = s.replace(/\$([^$\n]+)\$/g, function (_, inner) {
      var t = inner
        .replace(/\\mathrm\{([^}]*)\}/g, "$1")
        .replace(/\\vec\s*\{?([A-Za-z])\}?/g, "$1")
        .replace(/\^\s*\{\\circ\}|\^\\circ/g, "°")
        .replace(/\\Delta/g, "Δ")
        .replace(/\\beta/g, "β")
        .replace(/\\eta/g, "η")
        .replace(/\\theta/g, "θ")
        .replace(/\\alpha/g, "α")
        .replace(/\\lambda/g, "λ")
        .replace(/\\mu/g, "μ")
        .replace(/\\sigma/g, "σ")
        .replace(/\\tau/g, "τ")
        .replace(/\\phi/g, "φ")
        .replace(/\\omega/g, "ω")
        .replace(/\\pi/g, "π")
        .replace(/\\,/g, " ")
        .replace(/\\\s+/g, " ")
        .replace(/\\([a-zA-Z]+)/g, "$1")
        .replace(/[{}]/g, "")
        .replace(/\s+/g, " ")
        .trim();
      return t;
    });
    s = s.replace(/(\d+(?:\.\d+)?)\s*\u2218/g, "$1°");
    return s.replace(/\s+/g, " ").trim();
  }

  function extractTrackDescriptor(audioEl, audioMap) {
    var S = site();
    var src = audioEl.getAttribute("src") || "";
    var normKey = normalizeAudioKey(src);
    var meta = audioMap[normKey] || null;
    var label = "";
    if (meta) {
      label = S.lang === "en"
        ? (meta.title_en || meta.title || "")
        : (meta.title_zh || meta.title || "");
    }
    if (!label) {
      var prevA = audioEl.previousElementSibling;
      if (prevA && prevA.tagName === "A" && prevA.textContent.trim()) {
        label = prevA.textContent.trim();
      }
    }
    if (!label) label = audioEl.getAttribute("aria-label") || "";
    label = cleanTrackLabel(label);
    if (!label) label = src.split("/").pop() || "Track";
    return {
      src: src,
      normKey: normKey,
      label: label,
      meta: meta,
      audioEl: audioEl
    };
  }

  function groupKeyOf(track) {
    if (track.meta && track.meta.group) return track.meta.folder + "::" + track.meta.group;
    var parts = track.normKey.split("/");
    return parts.length > 1 ? parts[0] : "default";
  }

  function upgradePageAudioGroups(audioMap) {
    var main = document.querySelector(".main");
    if (!main) return;
    var S = site();
    var handled = new Set();
    var mountedDecks = [];

    function registerMountedDeck(deck) {
      mountedDecks.push(deck);
      deck.draw();
      if (typeof requestAnimationFrame === "function") {
        requestAnimationFrame(function () { deck.draw(); });
      }
    }

    // Case A: <ul> or <ol> containing >= 2 .audio-sample tracks
    var lists = Array.from(main.querySelectorAll("ul, ol"));
    for (var i = 0; i < lists.length; i++) {
      var list = lists[i];
      if (list.closest(".masp-ab-deck")) continue;
      var audios = Array.from(list.querySelectorAll("audio.audio-sample")).filter(function (a) { return !handled.has(a); });
      if (audios.length < 2) continue;

      // Partition into sub-groups if a single list mixes distinct audio groups
      var subGroups = [];
      for (var j = 0; j < audios.length; j++) {
        var desc = extractTrackDescriptor(audios[j], audioMap);
        var gk = groupKeyOf(desc);
        var last = subGroups[subGroups.length - 1];
        if (last && last.key === gk) last.tracks.push(desc);
        else subGroups.push({ key: gk, tracks: [desc] });
      }
      if (subGroups.length === 1 && subGroups[0].tracks.length >= 2) {
        for (var k = 0; k < audios.length; k++) handled.add(audios[k]);
        var deck = new AudioCompareDeck(subGroups[0].tracks);
        var rawDetails = document.createElement("details");
        rawDetails.className = "masp-ab-raw-details";
        var rawSum = document.createElement("summary");
        rawSum.textContent = S.t("audio.raw_toggle", { n: subGroups[0].tracks.length });
        rawDetails.appendChild(rawSum);
        list.parentNode.insertBefore(deck.el, list);
        rawDetails.appendChild(list);
        deck.el.appendChild(rawDetails);
        deck.rawDetails = rawDetails;
        if (location.protocol === "file:") {
          deck._triggerFallback();
        }
        registerMountedDeck(deck);
      } else if (subGroups.length > 1) {
        // Multi-subgroup list (e.g., index.html Fig. 29 spatial / aec / gsc_gate):
        // upgrade each <li> or independent subgroup into its own A/B deck
        var mountSubGroupDeck = function (tracks, insertFn) {
          if (tracks.length < 2) return;
          for (var tk = 0; tk < tracks.length; tk++) handled.add(tracks[tk].audioEl);
          var sgDeck = new AudioCompareDeck(tracks);
          var sgRaw = document.createElement("details");
          sgRaw.className = "masp-ab-raw-details";
          var sgSum = document.createElement("summary");
          sgSum.textContent = S.t("audio.raw_toggle", { n: tracks.length });
          sgRaw.appendChild(sgSum);
          var sgRawList = document.createElement("div");
          sgRawList.className = "masp-ab-raw-list";
          for (var trIdx = 0; trIdx < tracks.length; trIdx++) {
            var itemRow = document.createElement("div");
            itemRow.className = "masp-ab-raw-item";
            var itemLbl = document.createElement("span");
            itemLbl.textContent = tracks[trIdx].label + " ";
            itemRow.appendChild(itemLbl);
            itemRow.appendChild(tracks[trIdx].audioEl);
            sgRawList.appendChild(itemRow);
          }
          sgRaw.appendChild(sgRawList);
          sgDeck.el.appendChild(sgRaw);
          sgDeck.rawDetails = sgRaw;
          insertFn(sgDeck.el);
          if (location.protocol === "file:") {
            sgDeck._triggerFallback();
          }
          registerMountedDeck(sgDeck);
        };

        var directItems = Array.from(list.children).filter(function (ch) { return ch.tagName === "LI"; });
        for (var liIdx = 0; liIdx < directItems.length; liIdx++) {
          var li = directItems[liIdx];
          var liAudios = Array.from(li.querySelectorAll("audio.audio-sample")).filter(function (a) { return !handled.has(a); });
          if (liAudios.length < 2) continue;
          var liSubGroups = [];
          for (var la = 0; la < liAudios.length; la++) {
            var liDesc = extractTrackDescriptor(liAudios[la], audioMap);
            var liGk = groupKeyOf(liDesc);
            var liLast = liSubGroups[liSubGroups.length - 1];
            if (liLast && liLast.key === liGk) liLast.tracks.push(liDesc);
            else liSubGroups.push({ key: liGk, tracks: [liDesc] });
          }
          for (var ls = 0; ls < liSubGroups.length; ls++) {
            if (liSubGroups[ls].tracks.length >= 2) {
              mountSubGroupDeck(liSubGroups[ls].tracks, (function (hostLi) {
                return function (deckEl) { hostLi.appendChild(deckEl); };
              })(li));
            }
          }
        }

        // Fallback for any multi-track subgroup spanning multiple <li> items
        for (var sgIdx = 0; sgIdx < subGroups.length; sgIdx++) {
          var remTracks = subGroups[sgIdx].tracks.filter(function (tr) { return !handled.has(tr.audioEl); });
          if (remTracks.length >= 2) {
            var anchorLi = remTracks[remTracks.length - 1].audioEl.closest("li");
            mountSubGroupDeck(remTracks, (function (hostEl, fallbackList) {
              return function (deckEl) {
                if (hostEl && hostEl.parentNode === fallbackList) hostEl.appendChild(deckEl);
                else fallbackList.insertAdjacentElement("afterend", deckEl);
              };
            })(anchorLi, list));
          }
        }
      }
    }

    // Case B: Tables containing >= 2 .audio-sample tracks of the same group (insert deck above table, keep table intact)
    var tables = Array.from(main.querySelectorAll("table"));
    for (var t = 0; t < tables.length; t++) {
      var tbl = tables[t];
      if (tbl.closest(".masp-ab-deck")) continue;
      var tAudios = Array.from(tbl.querySelectorAll("audio.audio-sample")).filter(function (a) { return !handled.has(a); });
      if (tAudios.length < 2) continue;
      var tTracks = tAudios.map(function (a) { return extractTrackDescriptor(a, audioMap); });
      var firstKey = groupKeyOf(tTracks[0]);
      var sameGroup = tTracks.every(function (tr) { return groupKeyOf(tr) === firstKey; });
      if (!sameGroup) continue;
      for (var m = 0; m < tAudios.length; m++) handled.add(tAudios[m]);
      var tDeck = new AudioCompareDeck(tTracks);
      var anchorHost = tbl.closest(".table-scroll") || tbl;
      anchorHost.parentNode.insertBefore(tDeck.el, anchorHost);
      if (location.protocol === "file:") {
        tDeck._triggerFallback();
      }
      registerMountedDeck(tDeck);
    }

    // Case C: Consecutive <p> siblings with same-group .audio-sample tracks
    var allRemaining = Array.from(main.querySelectorAll("audio.audio-sample")).filter(function (a) { return !handled.has(a); });
    var run = [];
    function flushRun() {
      if (run.length >= 2) {
        var tracks = run.map(function (r) { return r.desc; });
        var pDeck = new AudioCompareDeck(tracks);
        var host = run[0].p;
        host.parentNode.insertBefore(pDeck.el, host);
        var rawDet = document.createElement("details");
        rawDet.className = "masp-ab-raw-details";
        var sum = document.createElement("summary");
        sum.textContent = S.t("audio.raw_toggle", { n: tracks.length });
        rawDet.appendChild(sum);
        for (var r = 0; r < run.length; r++) {
          handled.add(run[r].desc.audioEl);
          rawDet.appendChild(run[r].p);
        }
        pDeck.el.appendChild(rawDet);
        pDeck.rawDetails = rawDet;
        if (location.protocol === "file:") {
          pDeck._triggerFallback();
        }
        registerMountedDeck(pDeck);
      }
      run = [];
    }

    for (var u = 0; u < allRemaining.length; u++) {
      var aEl = allRemaining[u];
      var pEl = aEl.closest("p");
      if (!pEl || pEl.parentElement !== main) { flushRun(); continue; }
      var descP = extractTrackDescriptor(aEl, audioMap);
      var gkP = groupKeyOf(descP);
      if (run.length && run[run.length - 1].p.nextElementSibling === pEl && run[run.length - 1].key === gkP) {
        run.push({ p: pEl, key: gkP, desc: descP });
      } else {
        flushRun();
        run = [{ p: pEl, key: gkP, desc: descP }];
      }
    }
    flushRun();

    if (mountedDecks.length) {
      window.addEventListener("resize", function () {
        for (var d = 0; d < mountedDecks.length; d++) {
          if (!mountedDecks[d].playing) mountedDecks[d].draw();
        }
      }, { passive: true });
    }
  }

  // Global hotkey relay to the currently active/playing A/B deck
  window.addEventListener("keydown", function (ev) {
    if (!lastActiveDeck || !lastActiveDeck.playing) return;
    if (ev.metaKey || ev.ctrlKey || ev.altKey) return;
    if (ev.target && /^(INPUT|SELECT|TEXTAREA|BUTTON)$/.test(ev.target.tagName)) return;
    if (document.querySelector(".masp-search-backdrop.is-open, .masp-lightbox.is-open")) return;
    lastActiveDeck.handleKey(ev);
  });

  function boot() {
    var main = document.querySelector(".main");
    if (!main || !main.querySelector("audio.audio-sample")) return;
    var S = site();
    var loadMeta = window.__MASP_AUDIO_INDEX__
      ? Promise.resolve()
      : S.loadScriptOnce(S.assetBase + "audio_index.js").catch(function () {});
    loadMeta.then(function () {
      var idx = window.__MASP_AUDIO_INDEX__;
      var map = (idx && idx.items) ? idx.items : {};
      upgradePageAudioGroups(map);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
