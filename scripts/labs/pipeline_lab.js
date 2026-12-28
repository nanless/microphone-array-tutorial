/*!
 * MASP Interactive Lab — Chapters 10, 11 & 14:
 *   Panel A: Real-Time Front-End Cascade Latency Waterfall & RTF Budgeter
 *   Panel B: Wearable Hear-Through Comb Filtering (with 16-bit WAV) & Head-Tracking Inverse Rotation
 * Zero external dependencies; compatible with window.LabDSP / window.LabUI if present.
 * Standard entry: window.MaspLabInit(rootEl, opts)
 */
(function (global) {
  'use strict';

  var STYLE_ID = 'masp-pipeline-lab-css';

  // ---------------------------------------------------------------------------
  // Utility & Escaping
  // ---------------------------------------------------------------------------
  function escHtml(str) {
    if (global.LabUI && typeof global.LabUI.escHtml === 'function') {
      return global.LabUI.escHtml(str);
    }
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function clamp(v, lo, hi) {
    return v < lo ? lo : (v > hi ? hi : v);
  }

  function wrapDeg180(deg) {
    var d = ((deg + 180) % 360 + 360) % 360 - 180;
    return d === -180 ? 180 : d;
  }

  // ---------------------------------------------------------------------------
  // Panel A Math Core: Cascade Latency Waterfall & True vs Misleading RTF
  // ---------------------------------------------------------------------------
  var PRODUCT_PRESETS = {
    tws: {
      id: 'tws',
      zhName: 'TWS 耳机（上行通话）',
      enName: 'TWS Earbuds (Uplink Voice)',
      fs: 16000,
      N: 256,
      H: 128,
      maxLatencyMs: 25.0,
      maxRtf: 0.50,
      modules: { dma: true, aec: false, wpe: false, mvdr: true, neural: true, agc: true },
      neuralLookahead: 0,
      tProcMs: 3.4,
      zhNote: '电池受限且需兼容蓝牙链路；本地 AFE 关键路径宜控在 25 ms 内、RTF ≤ 0.50（留足中断与蓝牙抖动余量）。',
      enNote: 'Battery-constrained BLE link; keep local AFE latency ≤ 25 ms and RTF ≤ 0.50.'
    },
    speaker: {
      id: 'speaker',
      zhName: '智能音箱（远场唤醒/通话）',
      enName: 'Smart Speaker (Far-Field)',
      fs: 16000,
      N: 512,
      H: 128,
      maxLatencyMs: 60.0,
      maxRtf: 0.70,
      modules: { dma: true, aec: true, wpe: true, mvdr: true, neural: true, agc: true },
      neuralLookahead: 1,
      tProcMs: 4.8,
      zhNote: '强自播回声 + 家庭混响场景，必开 AEC；远场唤醒与云端交互通常容许 60 ms 以内本地前端延迟。',
      enNote: 'Strong playback echo + room reverberation; AEC mandatory, local AFE budget up to 60 ms.'
    },
    soundbar: {
      id: 'soundbar',
      zhName: '会议条形机（全双工远场）',
      enName: 'Conference Soundbar',
      fs: 16000,
      N: 512,
      H: 128,
      maxLatencyMs: 40.0,
      maxRtf: 0.65,
      modules: { dma: true, aec: true, wpe: true, mvdr: true, neural: true, agc: true },
      neuralLookahead: 0,
      tProcMs: 4.5,
      zhNote: '遵循 ITU-T G.114 150 ms 口到耳总预算，扣除编解码与网络抖动后，本机 AFE 关键路径通常仅余 20～40 ms。',
      enNote: 'Within ITU-T G.114 150 ms mouth-to-ear target, local AFE gets roughly 20–40 ms.'
    },
    automotive: {
      id: 'automotive',
      zhName: '车载座舱（ICC 扩声/语音）',
      enName: 'Automotive Cabin (ICC / Voice)',
      fs: 16000,
      N: 256,
      H: 64,
      maxLatencyMs: 18.0,
      maxRtf: 0.55,
      modules: { dma: true, aec: true, wpe: false, mvdr: true, neural: false, agc: true },
      neuralLookahead: 0,
      tProcMs: 1.8,
      zhNote: '车内前排到后排实时扩声（ICC）延迟极严（≤ 18 ms），须压短窗长与帧移，避免直达声与扩声产生回声错位。',
      enNote: 'In-Car Communication (ICC) requires ultra-low latency (≤ 18 ms) to avoid acoustic echo against direct voice.'
    }
  };

  var MODULE_META = [
    { id: 'dma',    zh: 'DMA 乒乓缓冲',   en: 'DMA Ping-Pong',    baseCostMs: 0.15, usesStft: false },
    { id: 'aec',    zh: 'AEC PBFDAF',    en: 'AEC PBFDAF',       baseCostMs: 0.95, usesStft: true },
    { id: 'wpe',    zh: '在线 WPE 去混响', en: 'Online WPE',      baseCostMs: 1.25, usesStft: true },
    { id: 'mvdr',   zh: 'MVDR 波束形成',  en: 'MVDR Beamformer',  baseCostMs: 0.70, usesStft: true },
    { id: 'neural', zh: '轻量神经后滤',   en: 'Neural Postfilter', baseCostMs: 2.10, usesStft: true },
    { id: 'agc',    zh: '因果 AGC / 限幅', en: 'Causal AGC / Limiter', baseCostMs: 0.20, usesStft: false }
  ];

  function estimateSuggestedTProc(modules, fs, N) {
    var scale = (fs / 16000) * (N / 512);
    var sum = 0.05;
    for (var i = 0; i < MODULE_META.length; i++) {
      var m = MODULE_META[i];
      if (!modules[m.id]) continue;
      if (m.usesStft) {
        sum += m.baseCostMs * Math.max(0.45, Math.min(2.6, 0.35 + 0.65 * scale));
      } else {
        sum += m.baseCostMs;
      }
    }
    return Number(clamp(sum, 0.2, 20.0).toFixed(2));
  }

  function computePipelineBudget(cfg) {
    var fs = Math.max(8000, Number(cfg.fs) || 16000);
    var N = Math.max(64, Number(cfg.N) || 512);
    var H = clamp(Number(cfg.H) || 128, 16, Math.floor(N / 2));
    var tProcMs = clamp(Number(cfg.tProcMs) || 4.0, 0.1, 30.0);
    var mods = cfg.modules || {};
    var preset = PRODUCT_PRESETS[cfg.presetId] || PRODUCT_PRESETS.soundbar;
    var usesStft = !!(mods.aec || mods.wpe || mods.mvdr || mods.neural);

    var frameHopMs = (H / fs) * 1000.0;
    var windowMs = (N / fs) * 1000.0;

    // 1) Hardware ADC/DAC + DMA ping-pong input buffering
    var adcDacMs = 0.8;
    var dmaPingPongMs = mods.dma ? frameHopMs : 0.0;

    // 2) STFT Symmetric WOLA structural delay = N/fs = H/fs (hop fill) + (N-H)/fs (synthesis overlap tail)
    var wolaHopMs = usesStft ? frameHopMs : 0.0;
    var wolaOverlapTailMs = usesStft ? ((N - H) / fs) * 1000.0 : 0.0;
    var wolaTotalMs = wolaHopMs + wolaOverlapTailMs;

    // Note: if DMA is aligned with H, DMA half-buffer fills the exact first H samples needed by STFT,
    // while symmetric WOLA still incurs the remaining (N - H)/fs synthesis overlap tail.
    // To prevent double-counting the initial H fill, separate clearly:
    //   - DMA input acquisition wait (if DMA enabled): H/fs; else STFT hop acquisition: H/fs
    //   - Symmetric WOLA overlap-add tail (if STFT enabled): (N - H)/fs
    var segAdcDac = adcDacMs;
    var segHopFill = (mods.dma || usesStft) ? frameHopMs : 0.0;
    var segWolaTail = usesStft ? wolaOverlapTailMs : 0.0;
    var segLookahead = (mods.neural && cfg.neuralLookahead > 0 ? cfg.neuralLookahead * frameHopMs : 0.0) +
                       (mods.agc ? 1.5 : 0.0);
    var segCompute = tProcMs;

    var totalLatencyMs = segAdcDac + segHopFill + segWolaTail + segLookahead + segCompute;

    // Alternative: analysis-only / asymmetric short synthesis window lower bound (drops overlap tail)
    var shortWindowLowerBoundMs = segAdcDac + segHopFill + segLookahead + segCompute;

    // Strict RTF definition (Ch.10 §10.4): processing time / newly added audio duration (H / fs)
    var trueRtf = tProcMs / Math.max(1e-6, frameHopMs);
    // Common pitfall: dividing by window length N / fs
    var wrongWindowRtf = tProcMs / Math.max(1e-6, windowMs);
    var understatementFactor = windowMs / Math.max(1e-6, frameHopMs);

    var latencyPass = totalLatencyMs <= preset.maxLatencyMs;
    var rtfHardRealtimePass = trueRtf < 1.0;
    var rtfPresetPass = trueRtf <= preset.maxRtf;
    var overallPass = latencyPass && rtfPresetPass && rtfHardRealtimePass;

    // Trap alert: true RTF violates budget (or >= 1.0) while wrong window-length RTF looks falsely green
    var falseGreenTrap = (!rtfPresetPass && wrongWindowRtf <= preset.maxRtf) || (!rtfHardRealtimePass && wrongWindowRtf < 1.0);

    return {
      fs: fs,
      N: N,
      H: H,
      tProcMs: tProcMs,
      usesStft: usesStft,
      frameHopMs: frameHopMs,
      windowMs: windowMs,
      wolaTotalMs: wolaTotalMs,
      segments: {
        adcDacMs: segAdcDac,
        hopFillMs: segHopFill,
        wolaTailMs: segWolaTail,
        lookaheadMs: segLookahead,
        computeMs: segCompute
      },
      totalLatencyMs: totalLatencyMs,
      shortWindowLowerBoundMs: shortWindowLowerBoundMs,
      trueRtf: trueRtf,
      wrongWindowRtf: wrongWindowRtf,
      understatementFactor: understatementFactor,
      preset: preset,
      latencyPass: latencyPass,
      rtfHardRealtimePass: rtfHardRealtimePass,
      rtfPresetPass: rtfPresetPass,
      overallPass: overallPass,
      falseGreenTrap: falseGreenTrap
    };
  }

  function computeSroNullCountdown(sroPpm) {
    var ppm = clamp(Number(sroPpm) || 0, 0, 500);
    var eps = ppm * 1e-6;
    function tNull(freqHz) {
      if (eps <= 1e-12) return Infinity;
      return 1.0 / (2.0 * freqHz * eps);
    }
    return {
      sroPpm: ppm,
      eps: eps,
      tNull1k: tNull(1000),
      tNull4k: tNull(4000),
      tNull8k: tNull(8000)
    };
  }

  // ---------------------------------------------------------------------------
  // Panel B Math Core 1: Hear-Through Comb Filter (Ch.14 §14.10 Eq. 14-26, 14-27)
  // ---------------------------------------------------------------------------
  function computeCombResponse(tauMs, leakRatio, invertPolarity, fMaxHz, nPoints) {
    var tauSec = clamp(Number(tauMs) || 0.5, 0.05, 8.0) * 1e-3;
    var rLeak = clamp(Number(leakRatio), 0.0, 1.0);
    var gLeak = rLeak;
    var gHt = (1.0 - rLeak) * (invertPolarity ? -1.0 : 1.0);
    var fMax = fMaxHz || 8000;
    var N = nPoints || 401;

    var freqs = new Float64Array(N);
    var magDb = new Float64Array(N);
    var absGLeak = Math.abs(gLeak);
    var absGHt = Math.abs(gHt);
    var peakAmp = Math.max(1e-6, absGLeak + absGHt);
    var minAmp = Math.abs(absGLeak - absGHt);

    for (var i = 0; i < N; i++) {
      var f = (i / (N - 1)) * fMax;
      freqs[i] = f;
      var phase = 2.0 * Math.PI * f * tauSec;
      var p2 = gLeak * gLeak + gHt * gHt + 2.0 * gLeak * gHt * Math.cos(phase);
      var mag = Math.sqrt(Math.max(0.0, p2));
      magDb[i] = 20.0 * Math.log10(Math.max(1e-3, mag)); // floor at -60 dB
    }

    // Analytical notches in [0, fMax]
    var notches = [];
    var firstNotchHz;
    if (!invertPolarity) {
      // f_m = (2m + 1) / (2 * tau)
      firstNotchHz = 1.0 / (2.0 * tauSec);
      for (var m = 0; m < 200; m++) {
        var fn = (2 * m + 1) / (2.0 * tauSec);
        if (fn > fMax) break;
        notches.push(fn);
      }
    } else {
      // Inverted polarity: notches at f_m = m / tau (including DC = 0 Hz!)
      firstNotchHz = 0.0;
      for (var mi = 0; mi < 200; mi++) {
        var fni = mi / tauSec;
        if (fni > fMax) break;
        notches.push(fni);
      }
    }

    var notchDepthDb = (absGLeak > 1e-4 && absGHt > 1e-4)
      ? 20.0 * Math.log10(Math.max(1e-3, minAmp / peakAmp))
      : 0.0;

    return {
      tauMs: tauSec * 1e3,
      gLeak: gLeak,
      gHt: gHt,
      invertPolarity: !!invertPolarity,
      freqs: freqs,
      magDb: magDb,
      firstNotchHz: firstNotchHz,
      notches: notches,
      notchCount: notches.length,
      notchDepthDb: notchDepthDb,
      transparentPass: !invertPolarity && (tauSec * 1e3 <= 0.105)
    };
  }

  // Deterministic 48 kHz rich speech-like + broadband test signal for clear comb audition
  var AUDIO_FS = 48000;
  var AUDIO_DUR_S = 2.6;
  var cachedBaseSignal = null;

  function getHearThroughBaseSignal() {
    if (cachedBaseSignal) return cachedBaseSignal;
    var len = Math.round(AUDIO_FS * AUDIO_DUR_S);
    var x = new Float64Array(len);

    // Deterministic LCG noise for fricative/broadband texture (makes comb coloration unmistakable)
    var lcg = 123456789;
    function nextNoise() {
      lcg = (Math.imul(lcg, 1664525) + 1013904223) >>> 0;
      return (lcg / 2147483648.0) - 1.0;
    }

    // 1-pole smoothed broadband pink-ish noise
    var lp1 = 0, lp2 = 0;
    var syllables = [
      { t0: 0.08, dur: 0.42, f0Start: 135, f0End: 165, f1: 680, f2: 1450 },
      { t0: 0.58, dur: 0.38, f0Start: 170, f0End: 140, f1: 520, f2: 2150 },
      { t0: 1.05, dur: 0.46, f0Start: 145, f0End: 185, f1: 780, f2: 1280 },
      { t0: 1.62, dur: 0.44, f0Start: 160, f0End: 125, f1: 480, f2: 1920 },
      { t0: 2.12, dur: 0.38, f0Start: 130, f0End: 150, f1: 620, f2: 1680 }
    ];

    var phase = 0;
    for (var n = 0; n < len; n++) {
      var t = n / AUDIO_FS;
      var w = nextNoise();
      lp1 = 0.65 * lp1 + 0.35 * w;
      lp2 = 0.88 * lp2 + 0.12 * lp1;
      var wideNoise = lp1 - 0.3 * lp2; // rich 400 Hz - 7 kHz spectrum

      var val = 0.10 * wideNoise * (0.5 + 0.5 * Math.sin(2.0 * Math.PI * 1.6 * t));

      for (var s = 0; s < syllables.length; s++) {
        var sy = syllables[s];
        var u = t - sy.t0;
        if (u <= 0 || u >= sy.dur) continue;
        var frac = u / sy.dur;
        var env = Math.sin(Math.PI * frac);
        env = env * env;
        var f0 = sy.f0Start + (sy.f0End - sy.f0Start) * frac;
        phase += 2.0 * Math.PI * f0 / AUDIO_FS;

        // Glottal-like rich harmonics shaped around two vocal formants
        var harm = 0;
        for (var h = 1; h <= 18; h++) {
          var fh = h * f0;
          var r1 = Math.exp(-0.5 * Math.pow((fh - sy.f1) / 260.0, 2));
          var r2 = Math.exp(-0.5 * Math.pow((fh - sy.f2) / 420.0, 2));
          var weight = (0.28 / Math.sqrt(h)) + 0.65 * r1 + 0.45 * r2;
          harm += weight * Math.sin(h * phase);
        }
        // Add consonant burst at onset of each syllable
        var burst = u < 0.045 ? (1.0 - u / 0.045) * 0.45 * wideNoise : 0.0;
        val += env * (0.14 * harm + 0.16 * wideNoise) + burst;
      }

      // Soft master scaling well below clipping
      x[n] = clamp(val * 0.55, -0.85, 0.85);
    }

    cachedBaseSignal = x;
    return x;
  }

  function renderHearThroughSamples(tauMs, leakRatio, invertPolarity, mode) {
    var base = getHearThroughBaseSignal();
    var len = base.length;
    var out = new Float64Array(len);

    if (mode === 'direct') {
      // Uncolored direct reference at identical nominal 1.0 peak-gain scale
      for (var i = 0; i < len; i++) {
        out[i] = base[i] * 0.85;
      }
      return out;
    }

    var rLeak = clamp(Number(leakRatio), 0.0, 1.0);
    var gLeak = rLeak;
    var gHt = (1.0 - rLeak) * (invertPolarity ? -1.0 : 1.0);
    var delaySamples = clamp(Number(tauMs) || 0.5, 0.05, 8.0) * 1e-3 * AUDIO_FS;
    var dInt = Math.floor(delaySamples);
    var frac = delaySamples - dInt;

    // Shared export scale = 0.85 (no per-mode auto peak normalization, preserving true comb attenuation)
    for (var n = 0; n < len; n++) {
      var direct = base[n];
      var delayed = 0.0;
      var idx = n - dInt;
      if (idx >= 1) {
        delayed = (1.0 - frac) * base[idx] + frac * base[idx - 1];
      } else if (idx === 0) {
        delayed = (1.0 - frac) * base[0];
      }
      out[n] = (gLeak * direct + gHt * delayed) * 0.85;
    }
    return out;
  }

  function encodeWav16(samples, sampleRate) {
    if (global.LabDSP && typeof global.LabDSP.encodeWav16 === 'function') {
      return global.LabDSP.encodeWav16(samples, sampleRate);
    }
    var n = samples.length;
    var bytes = new Uint8Array(44 + n * 2);
    var view = new DataView(bytes.buffer);
    function writeStr(off, s) {
      for (var i = 0; i < s.length; i++) bytes[off + i] = s.charCodeAt(i);
    }
    writeStr(0, 'RIFF');
    view.setUint32(4, 36 + n * 2, true);
    writeStr(8, 'WAVE');
    writeStr(12, 'fmt ');
    view.setUint32(16, 16, true);
    view.setUint16(20, 1, true); // PCM
    view.setUint16(22, 1, true); // mono
    view.setUint32(24, sampleRate, true);
    view.setUint32(28, sampleRate * 2, true);
    view.setUint16(32, 2, true);
    view.setUint16(34, 16, true);
    writeStr(36, 'data');
    view.setUint32(40, n * 2, true);
    for (var k = 0; k < n; k++) {
      var v = Math.round(clamp(samples[k], -1.0, 1.0) * 32767);
      view.setInt16(44 + 2 * k, clamp(v, -32768, 32767), true);
    }
    return bytes;
  }

  // ---------------------------------------------------------------------------
  // Panel B Math Core 2: Head-Tracking Inverse Rotation R_z^T vs Wrong R_z
  // Ch.14 §14.3: right-hand Z-Y-X, +x forward, +y left, yaw phi_z > 0 = turn left
  // ---------------------------------------------------------------------------
  var ROOM_SOURCES = [
    { id: 'A', zh: '演讲者 A（房间正前 +x）', en: 'Speaker A (World +x)', worldDeg: 0.0, color: '#1F5A92' },
    { id: 'B', zh: '吉他 B（房间左前 +42°）', en: 'Guitar B (World +42°)', worldDeg: 42.0, color: '#237263' }
  ];

  function computeHeadTracking(yawDeg, useInverseTranspose) {
    var phi = clamp(Number(yawDeg) || 0, -180, 180) * Math.PI / 180.0;
    var c = Math.cos(phi);
    var s = Math.sin(phi);

    // R_z(phi) = [[c, -s], [s, c]]; R_z^T(phi) = [[c, s], [-s, c]]
    var mat = useInverseTranspose
      ? [[c, s], [-s, c]]
      : [[c, -s], [s, c]];

    var results = ROOM_SOURCES.map(function (src) {
      var thW = src.worldDeg * Math.PI / 180.0;
      var wx = Math.cos(thW);
      var wy = Math.sin(thW);

      var hx = mat[0][0] * wx + mat[0][1] * wy;
      var hy = mat[1][0] * wx + mat[1][1] * wy;
      var perceivedDeg = wrapDeg180(Math.atan2(hy, hx) * 180.0 / Math.PI);
      var trueRelDeg = wrapDeg180(src.worldDeg - yawDeg);
      var errDeg = wrapDeg180(perceivedDeg - trueRelDeg);

      return {
        id: src.id,
        zh: src.zh,
        en: src.en,
        color: src.color,
        worldDeg: src.worldDeg,
        worldVec: [wx, wy],
        headVec: [hx, hy],
        perceivedDeg: perceivedDeg,
        trueRelDeg: trueRelDeg,
        errDeg: errDeg
      };
    });

    return {
      yawDeg: yawDeg,
      useInverseTranspose: !!useInverseTranspose,
      matrix2x2: mat,
      sources: results
    };
  }

  // ---------------------------------------------------------------------------
  // Scoped CSS
  // ---------------------------------------------------------------------------
  function injectStyles() {
    if (typeof document === 'undefined' || document.getElementById(STYLE_ID)) return;
    var css = [
      '.ppl-lab{--p-bg:#F6F4EF;--p-panel:#FFFFFF;--p-soft:#FAF8F3;--p-ink:#1C1E21;--p-muted:#5A554D;--p-line:#DDD7CB;--p-line2:#C5BEB0;--p-blue:#1F5A92;--p-red:#B84A2E;--p-green:#237263;--p-amber:#B5741A;font-family:system-ui,-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:var(--p-ink);background:var(--p-bg);border:1px solid var(--p-line);border-top:3px solid #262A30;border-radius:10px;padding:16px 18px;box-sizing:border-box;line-height:1.55;}',
      '.ppl-lab *,.ppl-lab *::before,.ppl-lab *::after{box-sizing:border-box;}',
      '.ppl-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:10px 16px;padding-bottom:12px;margin-bottom:14px;border-bottom:1px solid var(--p-line);}',
      '.ppl-kicker{font-size:11px;font-weight:750;letter-spacing:.08em;text-transform:uppercase;color:var(--p-red);margin-bottom:2px;}',
      '.ppl-title{font-size:19px;font-weight:750;color:#14171A;letter-spacing:-.015em;}',
      '.ppl-sub{font-size:13px;color:var(--p-muted);margin-top:2px;}',
      '.ppl-tabs{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px;border-bottom:1px solid var(--p-line);padding-bottom:10px;}',
      '.ppl-tab{min-height:38px;padding:6px 15px;border-radius:7px;border:1px solid var(--p-line2);background:var(--p-panel);color:var(--p-ink);font:inherit;font-size:13.5px;font-weight:650;cursor:pointer;transition:all .14s;}',
      '.ppl-tab:hover{border-color:var(--p-blue);color:var(--p-blue);}',
      '.ppl-tab[aria-selected="true"]{background:var(--p-blue);border-color:var(--p-blue);color:#FFFFFF;}',
      '.ppl-panel[hidden]{display:none !important;}',
      '.ppl-btn{min-height:32px;padding:4px 11px;border-radius:6px;border:1px solid var(--p-line2);background:var(--p-panel);color:var(--p-ink);font:inherit;font-size:12.5px;font-weight:600;cursor:pointer;transition:all .14s;}',
      '.ppl-btn:hover{border-color:var(--p-blue);color:var(--p-blue);}',
      '.ppl-btn[aria-pressed="true"]{background:var(--p-blue);border-color:var(--p-blue);color:#FFFFFF;}',
      '.ppl-btn.warn-btn[aria-pressed="true"]{background:var(--p-red);border-color:var(--p-red);color:#FFFFFF;}',
      '.ppl-btn.ok-btn[aria-pressed="true"]{background:var(--p-green);border-color:var(--p-green);color:#FFFFFF;}',
      '.ppl-row-wrap{display:flex;flex-wrap:wrap;gap:7px;align-items:center;margin-bottom:10px;}',
      '.ppl-grid-2{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(260px,0.95fr);gap:12px;align-items:stretch;}',
      '.ppl-grid-eq{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;align-items:stretch;}',
      '.ppl-card{background:var(--p-panel);border:1px solid var(--p-line);border-radius:8px;padding:12px 14px;display:flex;flex-direction:column;min-width:0;}',
      '.ppl-card-title{font-size:14px;font-weight:720;color:#181B1F;margin-bottom:4px;}',
      '.ppl-card-sub{font-size:12px;color:var(--p-muted);margin-bottom:9px;}',
      '.ppl-modules{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px;}',
      '.ppl-chk{display:inline-flex;align-items:center;gap:6px;padding:5px 10px;border-radius:6px;border:1px solid var(--p-line);background:var(--p-soft);font-size:12.5px;font-weight:600;cursor:pointer;user-select:none;}',
      '.ppl-chk input{accent-color:var(--p-blue);width:15px;height:15px;margin:0;cursor:pointer;}',
      '.ppl-sliders{display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:10px 14px;padding:10px 12px;background:var(--p-soft);border:1px solid var(--p-line);border-radius:7px;margin-bottom:12px;align-items:end;}',
      '.ppl-ctrl{display:flex;flex-direction:column;justify-content:flex-end;gap:4px;min-width:0;}',
      '.ppl-ctrl-head{display:flex;justify-content:space-between;align-items:flex-end;gap:6px;min-height:2.4em;font-size:12px;font-weight:620;line-height:1.25;}',
      '.ppl-ctrl-head sub,.ppl-card-sub sub,.ppl-trap-box sub,.ppl-readout-mono sub,.ppl-chk sub,.ppl-trap sub{font-size:0.78em;line-height:0;}',
      '.ppl-val{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12.5px;font-weight:750;color:var(--p-blue);font-variant-numeric:tabular-nums;white-space:nowrap;flex-shrink:0;}',
      '.ppl-lab input[type="range"]{width:100%;accent-color:var(--p-blue);cursor:pointer;margin:2px 0;}',
      '.ppl-lab select{min-height:30px;border:1px solid var(--p-line2);border-radius:5px;padding:2px 7px;background:#FFFFFF;font:inherit;font-size:12.5px;color:var(--p-ink);}',
      '.ppl-canvas-wrap{position:relative;width:100%;min-height:230px;flex:1 1 auto;}',
      '.ppl-canvas-wrap.tall{min-height:265px;}',
      '.ppl-canvas{display:block;width:100%;height:100%;border-radius:6px;border:1px solid #E4DFD4;background:#FCFBF8;}',
      '.ppl-status-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-bottom:10px;}',
      '.ppl-lamp{display:flex;align-items:center;gap:9px;padding:9px 11px;border-radius:7px;border:1px solid var(--p-line);background:var(--p-soft);}',
      '.ppl-lamp.pass{border-color:#A8D3C8;background:#F1F8F5;}',
      '.ppl-lamp.fail{border-color:#E5B2A2;background:#FDF3F0;}',
      '.ppl-dot{width:13px;height:13px;border-radius:50%;flex:none;}',
      '.ppl-lamp.pass .ppl-dot{background:#1F8A6B;box-shadow:0 0 0 3px rgba(31,138,107,0.2);}',
      '.ppl-lamp.fail .ppl-dot{background:#C23B22;box-shadow:0 0 0 3px rgba(194,59,34,0.22);}',
      '.ppl-lamp-k{font-size:11px;color:var(--p-muted);font-weight:600;}',
      '.ppl-lamp-v{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:15px;font-weight:750;font-variant-numeric:tabular-nums;}',
      '.ppl-lamp-sub{font-size:11px;color:var(--p-muted);margin-top:2px;line-height:1.3;}',
      '.ppl-trap{padding:10px 12px;border-radius:7px;border:1px solid #E8C58E;border-left:4px solid var(--p-amber);background:#FFF9EE;margin-bottom:10px;}',
      '.ppl-trap.danger{border-color:#E5A898;border-left-color:var(--p-red);background:#FDF2EE;}',
      '.ppl-trap-title{font-size:12.5px;font-weight:750;color:#7A3B12;margin-bottom:5px;}',
      '.ppl-trap.danger .ppl-trap-title{color:#9C2B18;}',
      '.ppl-trap-nums{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-bottom:5px;}',
      '.ppl-trap-box{background:#FFFFFF;border:1px solid #EADCC6;border-radius:6px;padding:6px 8px;}',
      '.ppl-trap-box .k{font-size:11px;color:var(--p-muted);}',
      '.ppl-trap-box .v{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:16px;font-weight:750;font-variant-numeric:tabular-nums;}',
      '.ppl-sro-card{margin-top:10px;padding:10px 12px;border-radius:7px;border:1px solid #DFB9AE;border-left:4px solid var(--p-red);background:#FDF6F3;}',
      '.ppl-sro-card.safe{border-color:#B7D7CF;border-left-color:var(--p-green);background:#F2F8F6;}',
      '.ppl-sro-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px;margin:8px 0 6px;}',
      '.ppl-sro-box{background:#FFFFFF;border:1px solid var(--p-line);border-radius:6px;padding:6px 8px;text-align:center;}',
      '.ppl-sro-box.primary{border-color:#DFB9AE;background:#FFF9F7;}',
      '.ppl-sro-box .k{font-size:11px;color:var(--p-muted);}',
      '.ppl-sro-box .v{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:15px;font-weight:760;color:#14171A;margin-top:2px;font-variant-numeric:tabular-nums;}',
      '.ppl-sro-box.primary .v{color:var(--p-red);font-size:17px;}',
      '.ppl-sro-card.safe .ppl-sro-box.primary .v{color:var(--p-green);}',
      '.ppl-note{margin-top:8px;padding:8px 11px;border-radius:6px;background:#F4F6F4;border:1px solid #D8E0DC;border-left:3.5px solid var(--p-green);font-size:12.5px;color:#22262A;}',
      '.ppl-audio-box{margin-top:9px;padding:9px 11px;border-radius:7px;background:var(--p-soft);border:1px solid var(--p-line);}',
      '.ppl-audio-box audio{width:100%;margin-top:7px;display:block;height:36px;}',
      '.ppl-mini-kpis{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px;margin-bottom:9px;}',
      '.ppl-mk{background:var(--p-soft);border:1px solid var(--p-line);border-radius:6px;padding:6px 8px;}',
      '.ppl-mk .k{font-size:10.5px;color:var(--p-muted);}',
      '.ppl-mk .v{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:14px;font-weight:750;font-variant-numeric:tabular-nums;}',
      '.ppl-readout-mono{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;background:var(--p-soft);border:1px solid var(--p-line);border-radius:6px;padding:7px 10px;margin-top:8px;white-space:pre-wrap;line-height:1.5;}',
      '@media (max-width:920px){.ppl-grid-2,.ppl-grid-eq{grid-template-columns:1fr;}}'
    ].join('\n');
    var style = document.createElement('style');
    style.id = STYLE_ID;
    style.textContent = css;
    document.head.appendChild(style);
  }

  // ---------------------------------------------------------------------------
  // Canvas Utilities & Drawing
  // ---------------------------------------------------------------------------
  function setupCanvas(canvas, minW, minH) {
    var rect = canvas.getBoundingClientRect();
    var w = Math.max(minW || 260, Math.round(rect.width || 560));
    var h = Math.max(minH || 210, Math.round(rect.height || 240));
    var dpr = Math.min(2.5, global.devicePixelRatio || 1);
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
    var ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx: ctx, w: w, h: h };
  }

  function drawWaterfallCanvas(canvas, b, isEn) {
    var s = setupCanvas(canvas, 300, 232);
    var ctx = s.ctx, W = s.w, H = s.h;

    // Waterfall rows (build first so pad.l dynamically accommodates the widest Y-axis label without clipping)
    var rows = [
      {
        label: isEn ? 'ADC/DAC Conv.' : 'ADC/DAC 转换',
        start: 0,
        dur: b.segments.adcDacMs,
        color: '#6E7781'
      },
      {
        label: isEn ? 'Hop Fill (H/fₛ)' : '帧移凑帧 H/fₛ',
        start: b.segments.adcDacMs,
        dur: b.segments.hopFillMs,
        color: '#1F5A92'
      },
      {
        label: isEn ? 'WOLA Tail (N-H)/fₛ' : '对称 WOLA 尾 (N-H)/fₛ',
        start: b.segments.adcDacMs + b.segments.hopFillMs,
        dur: b.segments.wolaTailMs,
        color: '#B84A2E'
      },
      {
        label: isEn ? 'Lookahead (NN/AGC)' : '算法前瞻 (神经/AGC)',
        start: b.segments.adcDacMs + b.segments.hopFillMs + b.segments.wolaTailMs,
        dur: b.segments.lookaheadMs,
        color: '#B5741A'
      },
      {
        label: isEn ? 'Frame Compute' : '单帧计算耗时',
        start: b.segments.adcDacMs + b.segments.hopFillMs + b.segments.wolaTailMs + b.segments.lookaheadMs,
        dur: b.segments.computeMs,
        color: '#237263'
      }
    ];
    var totalLabel = isEn ? 'Total E2E' : '端到端总延迟';

    ctx.font = '600 11px system-ui, -apple-system, sans-serif';
    var maxLabelW = 0;
    for (var li = 0; li < rows.length; li++) {
      maxLabelW = Math.max(maxLabelW, ctx.measureText(rows[li].label).width);
    }
    ctx.font = '700 11.5px system-ui, -apple-system, sans-serif';
    maxLabelW = Math.max(maxLabelW, ctx.measureText(totalLabel).width);

    var padL = Math.max(146, Math.ceil(maxLabelW) + 18);
    var pad = { l: Math.min(padL, Math.floor(W * 0.44)), r: 34, t: 26, b: 38 };
    var pw = Math.max(80, W - pad.l - pad.r);
    var ph = H - pad.t - pad.b;

    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = '#FCFBF8';
    ctx.fillRect(0, 0, W, H);

    var maxAxisMs = Math.max(b.totalLatencyMs * 1.24, b.preset.maxLatencyMs * 1.24, 28.0);
    function xOf(ms) { return pad.l + (ms / maxAxisMs) * pw; }
    var rx = xOf(b.preset.maxLatencyMs);

    // Grid lines
    var step = maxAxisMs <= 30 ? 5 : maxAxisMs <= 70 ? 10 : 20;
    ctx.strokeStyle = '#EAE5DB';
    ctx.lineWidth = 1;
    ctx.font = '10.5px ui-monospace, SFMono-Regular, Menlo, monospace';
    ctx.fillStyle = '#5A554D';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    for (var m = 0; m <= maxAxisMs; m += step) {
      var xm = xOf(m);
      ctx.beginPath();
      ctx.moveTo(xm, pad.t);
      ctx.lineTo(xm, pad.t + ph);
      ctx.stroke();
      ctx.fillText(m + ' ms', xm, pad.t + ph + 5);
    }

    // Product latency redline vertical marker (drawn behind pill-backed labels so labels stay crisp)
    ctx.strokeStyle = '#C23B22';
    ctx.lineWidth = 2;
    ctx.setLineDash([5, 3]);
    ctx.beginPath();
    ctx.moveTo(rx, pad.t - 4);
    ctx.lineTo(rx, pad.t + ph);
    ctx.stroke();
    ctx.setLineDash([]);

    function drawBarValueLabel(valTxt, x1, x2, cy, textColor, fontStr, allowInside) {
      ctx.save();
      ctx.font = fontStr;
      var tw = ctx.measureText(valTxt).width;
      var defaultX = x2 + 5;
      var nearRedline = (rx >= defaultX - 6 && rx <= defaultX + tw + 6);
      var overflowsRight = (defaultX + tw > W - 6);
      var bw = x2 - x1;

      // Prefer inside bar (right-aligned white text) if label collides with redline or right edge and fits cleanly
      var insideLeft = x2 - tw - 6;
      var insideHitsRedline = (rx >= insideLeft - 3 && rx <= x2 + 3);
      if (allowInside && (nearRedline || overflowsRight) && bw >= tw + 12 && !insideHitsRedline) {
        ctx.fillStyle = '#FFFFFF';
        ctx.textAlign = 'right';
        ctx.textBaseline = 'middle';
        ctx.fillText(valTxt, x2 - 5, cy);
        ctx.restore();
        return;
      }

      var pillX = defaultX;
      if (nearRedline) {
        if (rx + 6 + tw + 6 <= W - 4) {
          pillX = Math.max(defaultX, rx + 7);
        } else if (x1 - tw - 12 >= pad.l + 4) {
          pillX = x1 - tw - 10;
        } else {
          pillX = Math.min(defaultX, W - tw - 8);
        }
      } else if (overflowsRight) {
        pillX = W - tw - 8;
      }

      if (nearRedline || overflowsRight) {
        var bx = pillX - 4;
        var by = cy - 8;
        var bwPill = tw + 8;
        var bhPill = 16;
        ctx.fillStyle = 'rgba(252, 251, 248, 0.95)';
        ctx.strokeStyle = '#DDD7CB';
        ctx.lineWidth = 0.9;
        ctx.fillRect(bx, by, bwPill, bhPill);
        ctx.strokeRect(bx, by, bwPill, bhPill);
      }

      ctx.fillStyle = textColor;
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      ctx.fillText(valTxt, pillX, cy);
      ctx.restore();
    }

    var rowH = ph / (rows.length + 1.25);
    var barH = Math.min(22, rowH * 0.62);

    for (var i = 0; i < rows.length; i++) {
      var r = rows[i];
      var cy = pad.t + (i + 0.5) * rowH;
      ctx.fillStyle = '#2A2D31';
      ctx.font = '600 11px system-ui, -apple-system, sans-serif';
      ctx.textAlign = 'right';
      ctx.textBaseline = 'middle';
      ctx.fillText(r.label, pad.l - 8, cy, pad.l - 12);

      var x1 = xOf(r.start);
      var x2 = xOf(r.start + r.dur);
      var bw = Math.max(r.dur > 0 ? 3 : 0, x2 - x1);
      if (bw > 0) {
        ctx.fillStyle = r.color;
        ctx.fillRect(x1, cy - barH * 0.5, bw, barH);
      }
      drawBarValueLabel(r.dur.toFixed(1) + ' ms', x1, x2, cy, '#26292E', '700 10.5px ui-monospace, SFMono-Regular, Menlo, monospace', true);
    }

    // Total stacked summary bar at bottom
    var ty = pad.t + (rows.length + 0.65) * rowH;
    ctx.fillStyle = '#14171A';
    ctx.font = '700 11.5px system-ui, -apple-system, sans-serif';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    ctx.fillText(totalLabel, pad.l - 8, ty, pad.l - 12);

    var acc = 0;
    for (var j = 0; j < rows.length; j++) {
      var seg = rows[j];
      if (seg.dur <= 0) continue;
      ctx.fillStyle = seg.color;
      ctx.fillRect(xOf(acc), ty - barH * 0.55, Math.max(1.5, xOf(acc + seg.dur) - xOf(acc)), barH * 1.1);
      acc += seg.dur;
    }
    drawBarValueLabel(
      b.totalLatencyMs.toFixed(1) + ' ms',
      xOf(0),
      xOf(acc),
      ty,
      b.latencyPass ? '#237263' : '#B84A2E',
      '750 11.5px ui-monospace, SFMono-Regular, Menlo, monospace',
      false
    );

    ctx.fillStyle = '#C23B22';
    ctx.font = '700 10.5px system-ui, -apple-system, sans-serif';
    ctx.textAlign = rx > pad.l + pw * 0.72 ? 'right' : 'left';
    ctx.textBaseline = 'bottom';
    ctx.fillText(
      (isEn ? 'Budget Limit ' : '产品红线 ') + b.preset.maxLatencyMs.toFixed(0) + ' ms',
      rx + (rx > pad.l + pw * 0.72 ? -4 : 4),
      pad.t - 4
    );

    // WOLA vs Hop comparison bracket annotation at bottom
    ctx.fillStyle = '#5A554D';
    ctx.font = '600 10px system-ui, -apple-system, sans-serif';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'bottom';
    var foot = isEn
      ? ('Symmetric WOLA N/fₛ = ' + b.windowMs.toFixed(1) + ' ms vs Hop H/fₛ = ' + b.frameHopMs.toFixed(1) + ' ms (overlap tail adds +' + b.segments.wolaTailMs.toFixed(1) + ' ms)')
      : ('对称 WOLA 整窗延迟 N/fₛ = ' + b.windowMs.toFixed(1) + ' ms vs 帧移周期 H/fₛ = ' + b.frameHopMs.toFixed(1) + ' ms（合成重叠尾多出 +' + b.segments.wolaTailMs.toFixed(1) + ' ms）');
    ctx.fillText(foot, 10, H - 3, W - 20);
  }

  function drawCombCanvas(canvas, comb, isEn) {
    var s = setupCanvas(canvas, 280, 234);
    var ctx = s.ctx, W = s.w, H = s.h;
    var pad = { l: 46, r: 16, t: 32, b: 34 };
    var pw = W - pad.l - pad.r;
    var ph = H - pad.t - pad.b;

    function xOfF(f) { return pad.l + (f / 8000.0) * pw; }
    function yOfDb(db) { return pad.t + ((6.0 - clamp(db, -36.0, 6.0)) / 42.0) * ph; }

    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = '#FCFBF8';
    ctx.fillRect(0, 0, W, H);

    // Core voice band shading (300 - 3400 Hz)
    ctx.fillStyle = 'rgba(31, 90, 146, 0.07)';
    ctx.fillRect(xOfF(300), pad.t, xOfF(3400) - xOfF(300), ph);

    // Grid
    ctx.strokeStyle = '#EAE5DB';
    ctx.lineWidth = 1;
    var dbTicks = [6, 0, -6, -12, -20, -30];
    ctx.font = '10.5px ui-monospace, SFMono-Regular, Menlo, monospace';
    ctx.fillStyle = '#5A554D';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    for (var yi = 0; yi < dbTicks.length; yi++) {
      var y = yOfDb(dbTicks[yi]);
      ctx.beginPath();
      ctx.moveTo(pad.l, y); ctx.lineTo(pad.l + pw, y);
      ctx.stroke();
      ctx.fillText(dbTicks[yi] + ' dB', pad.l - 5, y);
    }

    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    for (var f = 0; f <= 8000; f += 1000) {
      var xf = xOfF(f);
      ctx.beginPath();
      ctx.moveTo(xf, pad.t); ctx.lineTo(xf, pad.t + ph);
      ctx.stroke();
      ctx.fillText((f / 1000) + 'k', xf, pad.t + ph + 5);
    }

    // 0 dB reference line
    ctx.strokeStyle = '#C9C2B5';
    ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.moveTo(pad.l, yOfDb(0)); ctx.lineTo(pad.l + pw, yOfDb(0));
    ctx.stroke();
    ctx.setLineDash([]);

    // Draw frequency response curve
    ctx.strokeStyle = comb.transparentPass ? '#237263' : '#B84A2E';
    ctx.lineWidth = 2.1;
    ctx.beginPath();
    for (var i = 0; i < comb.freqs.length; i++) {
      var xp = xOfF(comb.freqs[i]);
      var yp = yOfDb(comb.magDb[i]);
      if (i === 0) ctx.moveTo(xp, yp);
      else ctx.lineTo(xp, yp);
    }
    ctx.stroke();

    // Mark first notch f0 badge in dedicated top headroom strip (never covers 0 dB line or red peaks)
    var badgeBox = null;
    if (comb.firstNotchHz <= 8000 && Math.abs(comb.gLeak) > 0.02 && Math.abs(comb.gHt) > 0.02) {
      var fnX = xOfF(comb.firstNotchHz);
      ctx.strokeStyle = '#1F5A92';
      ctx.lineWidth = 1.5;
      ctx.setLineDash([3, 3]);
      ctx.beginPath();
      ctx.moveTo(fnX, pad.t); ctx.lineTo(fnX, pad.t + ph);
      ctx.stroke();
      ctx.setLineDash([]);

      var f0Text = 'f₀ = ' + (comb.firstNotchHz >= 1000
        ? (comb.firstNotchHz / 1000).toFixed(2) + ' kHz'
        : comb.firstNotchHz.toFixed(0) + ' Hz');
      ctx.font = '700 10.5px ui-monospace, SFMono-Regular, Menlo, monospace';
      var tw = ctx.measureText(f0Text).width + 10;
      var bx = clamp(fnX - tw * 0.5, pad.l + 2, pad.l + pw - tw - 2);
      var by = 8;
      ctx.fillStyle = '#1F5A92';
      ctx.fillRect(bx, by, tw, 17);
      ctx.fillStyle = '#FFFFFF';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(f0Text, bx + tw * 0.5, by + 8.5);
      badgeBox = { x1: bx, x2: bx + tw };
    } else if (comb.firstNotchHz > 8000) {
      var beyondTxt = (isEn ? 'First notch > 8 kHz (' : '首陷波推至 8 kHz 外（') +
        (comb.firstNotchHz / 1000).toFixed(1) + (isEn ? ' kHz)' : ' kHz）');
      ctx.fillStyle = '#237263';
      ctx.font = '700 10.5px system-ui, -apple-system, sans-serif';
      ctx.textAlign = 'right';
      ctx.textBaseline = 'middle';
      var bW = ctx.measureText(beyondTxt).width;
      ctx.fillText(beyondTxt, pad.l + pw - 2, 16.5);
      badgeBox = { x1: pad.l + pw - 2 - bW, x2: pad.l + pw - 2 };
    }

    // Core voice band label in top strip without colliding with f0 badge
    var bandTxt = isEn ? 'Voice Band (0.3–3.4 kHz)' : '核心语音频带 (0.3～3.4 kHz)';
    ctx.font = '600 10px system-ui, -apple-system, sans-serif';
    var bandW = ctx.measureText(bandTxt).width;
    var bandCx = xOfF(1850);
    if (badgeBox && (bandCx - bandW * 0.5 < badgeBox.x2 + 6 && bandCx + bandW * 0.5 > badgeBox.x1 - 6)) {
      if (badgeBox.x2 + 8 + bandW <= pad.l + pw) {
        bandCx = badgeBox.x2 + 8 + bandW * 0.5;
      } else if (badgeBox.x1 - 8 - bandW >= pad.l) {
        bandCx = badgeBox.x1 - 8 - bandW * 0.5;
      }
    }
    ctx.fillStyle = '#4B6B8A';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(bandTxt, clamp(bandCx, pad.l + bandW * 0.5 + 2, pad.l + pw - bandW * 0.5 - 2), 16.5);

    // Axis title
    ctx.fillStyle = '#4B4842';
    ctx.font = '600 11px system-ui, -apple-system, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'bottom';
    ctx.fillText(isEn ? 'Frequency f (Hz, 0–8 kHz)' : '频率 f（Hz，0～8 kHz）', pad.l + pw * 0.5, H - 2);
  }

  function drawHeadTrackingCanvas(canvas, ht, isEn) {
    var s = setupCanvas(canvas, 300, 240);
    var ctx = s.ctx, W = s.w, H = s.h;

    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = '#FCFBF8';
    ctx.fillRect(0, 0, W, H);

    // Split into Left (World Frame) and Right (Head Frame)
    var midX = W * 0.5;
    ctx.strokeStyle = '#E4DFD4';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(midX, 12); ctx.lineTo(midX, H - 12);
    ctx.stroke();

    var radius = Math.max(38, Math.min((midX - 88) * 0.5, (H - 70) * 0.37));
    var cLeft = { x: midX * 0.5, y: H * 0.54 };
    var cRight = { x: midX + midX * 0.5, y: H * 0.54 };

    // Convert math azimuth (0 = +x UP on canvas, +90 deg = +y LEFT on canvas) to canvas (dx, dy)
    function dirToCanvas(deg, r) {
      var rad = deg * Math.PI / 180.0;
      // Forward (+x, 0 deg) is UP (-y canvas); Left (+y, +90 deg) is LEFT (-x canvas)
      return { dx: -Math.sin(rad) * r, dy: -Math.cos(rad) * r };
    }

    function drawHeadIcon(cx, cy, headYawDeg, scaleR) {
      ctx.save();
      ctx.translate(cx, cy);
      // Positive yaw = turn LEFT = counter-clockwise on top-down canvas
      ctx.rotate(-headYawDeg * Math.PI / 180.0);

      // Ears (Left ear at -x, Right ear at +x)
      ctx.fillStyle = '#237263';
      ctx.beginPath();
      ctx.ellipse(-scaleR * 0.98, 0, scaleR * 0.22, scaleR * 0.40, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#B84A2E';
      ctx.beginPath();
      ctx.ellipse(scaleR * 0.98, 0, scaleR * 0.22, scaleR * 0.40, 0, 0, Math.PI * 2);
      ctx.fill();

      // Head circle
      ctx.fillStyle = '#EFEAE0';
      ctx.strokeStyle = '#2A2E34';
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      ctx.arc(0, 0, scaleR * 0.88, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      // Nose pointer triangle pointing UP (+x_head) with crisp white halo
      ctx.fillStyle = '#1F5A92';
      ctx.strokeStyle = '#FFFFFF';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(0, -scaleR * 1.44);
      ctx.lineTo(-scaleR * 0.38, -scaleR * 0.78);
      ctx.lineTo(scaleR * 0.38, -scaleR * 0.78);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      // Enlarged 11px bold L / R labels placed cleanly outside the ears
      ctx.font = '700 11px system-ui, -apple-system, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.lineJoin = 'round';
      ctx.lineWidth = 2.6;
      ctx.strokeStyle = '#FCFBF8';
      var earOutX = scaleR * 1.54;
      ctx.strokeText('L', -earOutX, 0);
      ctx.fillStyle = '#237263';
      ctx.fillText('L', -earOutX, 0);
      ctx.strokeText('R', earOutX, 0);
      ctx.fillStyle = '#B84A2E';
      ctx.fillText('R', earOutX, 0);
      ctx.restore();
    }

    function drawCompassRing(cx, cy, r, title, subAxis) {
      ctx.fillStyle = '#181B1F';
      ctx.font = '700 12px system-ui, -apple-system, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'top';
      ctx.fillText(title, cx, 8);

      ctx.strokeStyle = '#DED8CC';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.stroke();

      // Crosshairs (+x up, +y left)
      ctx.strokeStyle = '#ECE7DD';
      ctx.setLineDash([3, 3]);
      ctx.beginPath();
      ctx.moveTo(cx, cy - r - 8); ctx.lineTo(cx, cy + r + 8);
      ctx.moveTo(cx - r - 12, cy); ctx.lineTo(cx + r + 12, cy);
      ctx.stroke();
      ctx.setLineDash([]);

      ctx.fillStyle = '#6E685F';
      ctx.font = '600 9.5px ui-monospace, SFMono-Regular, Menlo, monospace';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'bottom';
      ctx.fillText('+x (0°)', cx, cy - r - 8);
      // Shift ±90° outward by 10px so circumference source dots never collide with labels
      ctx.textAlign = 'right';
      ctx.textBaseline = 'middle';
      ctx.fillText('+90°', cx - r - 16, cy);
      ctx.textAlign = 'left';
      ctx.fillText('-90°', cx + r + 16, cy);
      if (subAxis) {
        ctx.textAlign = 'center';
        ctx.textBaseline = 'top';
        ctx.fillText(subAxis, cx, cy + r + 10);
      }
    }

    // LEFT: World Room Frame
    drawCompassRing(
      cLeft.x, cLeft.y, radius,
      isEn ? 'World Frame (Room Fixed)' : '世界坐标系（房间俯视）',
      (isEn ? 'Head yaw φz = ' : '头部偏航 φz = ') + (ht.yawDeg >= 0 ? '+' : '') + ht.yawDeg.toFixed(0) + '°'
    );

    // Yaw arc in world frame
    if (Math.abs(ht.yawDeg) > 1) {
      ctx.strokeStyle = 'rgba(31, 90, 146, 0.45)';
      ctx.lineWidth = 2;
      var aStart = -Math.PI * 0.5;
      var aEnd = aStart - ht.yawDeg * Math.PI / 180.0;
      ctx.beginPath();
      ctx.arc(cLeft.x, cLeft.y, radius * 0.52, aStart, aEnd, ht.yawDeg > 0);
      ctx.stroke();
    }

    drawHeadIcon(cLeft.x, cLeft.y, ht.yawDeg, radius * 0.28);

    // Draw fixed world sources
    for (var i = 0; i < ht.sources.length; i++) {
      var sw = ht.sources[i];
      var p = dirToCanvas(sw.worldDeg, radius * 0.96);
      var sx = cLeft.x + p.dx, sy = cLeft.y + p.dy;
      ctx.fillStyle = sw.color;
      ctx.beginPath();
      ctx.arc(sx, sy, 7, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#FFFFFF';
      ctx.font = '700 9.5px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(sw.id, sx, sy);
    }

    // RIGHT: Head Subjective Frame
    drawCompassRing(
      cRight.x, cRight.y, radius,
      ht.useInverseTranspose
        ? (isEn ? 'Head Frame: Rᵀ (World-Locked ✓)' : '头部坐标系：正确逆旋转 Rᵀ ✓')
        : (isEn ? 'Head Frame: Wrong R (Mirrored ✗)' : '头部坐标系：错误正旋转 R ✗'),
      ht.useInverseTranspose
        ? (isEn ? 'Sources stay anchored in room' : '声源准确锁在真实物理方位')
        : (isEn ? 'Mirror flip error = 2φz!' : '镜像翻转故障！方位偏差 = 2φz')
    );

    drawHeadIcon(cRight.x, cRight.y, 0, radius * 0.28);

    for (var j = 0; j < ht.sources.length; j++) {
      var sh = ht.sources[j];
      // Draw ghost of true physical relative direction if wrong rotation is enabled
      if (!ht.useInverseTranspose && Math.abs(sh.errDeg) > 1.0) {
        var ptTrue = dirToCanvas(sh.trueRelDeg, radius * 0.96);
        var tx = cRight.x + ptTrue.dx, ty = cRight.y + ptTrue.dy;
        ctx.strokeStyle = 'rgba(35, 114, 99, 0.55)';
        ctx.lineWidth = 1.6;
        ctx.setLineDash([3, 2]);
        ctx.beginPath();
        ctx.arc(tx, ty, 7, 0, Math.PI * 2);
        ctx.stroke();
        ctx.setLineDash([]);
      }

      var ptPerc = dirToCanvas(sh.perceivedDeg, radius * 0.96);
      var px = cRight.x + ptPerc.dx, py = cRight.y + ptPerc.dy;

      // Connecting ray
      ctx.strokeStyle = ht.useInverseTranspose ? sh.color : '#B84A2E';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(cRight.x, cRight.y);
      ctx.lineTo(px, py);
      ctx.stroke();

      ctx.fillStyle = ht.useInverseTranspose ? sh.color : '#B84A2E';
      ctx.beginPath();
      ctx.arc(px, py, 7.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#FFFFFF';
      ctx.font = '700 9.5px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(sh.id, px, py);
    }
  }

  // ---------------------------------------------------------------------------
  // Lab Schema & Mount Entry
  // ---------------------------------------------------------------------------
  var LAB_ID = 'pipeline';
  var PARAM_SCHEMA = {
    tab: { type: 'string', default: 'budget', options: ['budget', 'wearable'] },
    preset: { type: 'string', default: 'soundbar', options: ['tws', 'speaker', 'soundbar', 'automotive'] },
    fs: { type: 'number', default: 16000, min: 8000, max: 48000, integer: true },
    N: { type: 'number', default: 512, min: 128, max: 1024, integer: true },
    H: { type: 'number', default: 128, min: 32, max: 512, integer: true },
    tProcMs: { type: 'number', default: 4.5, min: 0.2, max: 16.0 },
    sroPpm: { type: 'number', default: 50, min: 0, max: 300, integer: true },
    nnLa: { type: 'number', default: 0, min: 0, max: 1, integer: true },
    dma: { type: 'boolean', default: true },
    aec: { type: 'boolean', default: true },
    wpe: { type: 'boolean', default: true },
    mvdr: { type: 'boolean', default: true },
    neural: { type: 'boolean', default: true },
    agc: { type: 'boolean', default: true },
    tauMs: { type: 'number', default: 2.0, min: 0.05, max: 8.0 },
    leakRatio: { type: 'number', default: 0.5, min: 0.0, max: 1.0 },
    invertPol: { type: 'boolean', default: false },
    audioMode: { type: 'string', default: 'comb', options: ['direct', 'comb'] },
    yawDeg: { type: 'number', default: 90, min: -180, max: 180, integer: true },
    invRot: { type: 'boolean', default: true }
  };

  function initPipelineLab(rootEl, opts) {
    if (!rootEl) return null;
    injectStyles();

    var UI = global.LabUI || null;
    var options = opts || {};

    var lang = 'zh';
    if (options.lang === 'en' || options.lang === 'zh') {
      lang = options.lang;
      if (UI && typeof UI.setLang === 'function' && UI.getLang() !== lang) {
        UI.setLang(lang);
      }
    } else if (UI && typeof UI.getLang === 'function') {
      lang = UI.getLang() === 'en' ? 'en' : 'zh';
    } else if (typeof location !== 'undefined' && location.search) {
      if (new URLSearchParams(location.search).get('lang') === 'en') lang = 'en';
    }

    if (UI && typeof UI.initEmbed === 'function') {
      try { UI.initEmbed(LAB_ID); } catch (_) {}
    }

    var isEn = lang === 'en';

    var urlSearch = (typeof location !== 'undefined' && location.search)
      ? new URLSearchParams(location.search)
      : null;
    var parsedParams = (UI && typeof UI.readParams === 'function')
      ? UI.readParams(PARAM_SCHEMA)
      : null;

    var initialPresetId = (parsedParams && PRODUCT_PRESETS[parsedParams.preset])
      ? parsedParams.preset
      : 'soundbar';
    var prInit = PRODUCT_PRESETS[initialPresetId] || PRODUCT_PRESETS.soundbar;

    var state = {
      activeTab: options.tab === 'wearable'
        ? 'wearable'
        : (parsedParams && parsedParams.tab === 'wearable' ? 'wearable' : 'budget'),
      // Panel A
      presetId: initialPresetId,
      fs: prInit.fs,
      N: prInit.N,
      H: prInit.H,
      tProcMs: prInit.tProcMs,
      sroPpm: 50,
      neuralLookahead: prInit.neuralLookahead,
      modules: Object.assign({}, prInit.modules),
      // Panel B1 (Hear-Through)
      tauMs: 2.0,
      leakRatio: 0.5,
      invertPolarity: false,
      audioMode: 'comb', // 'direct' | 'comb'
      // Panel B2 (Head Tracking)
      yawDeg: 90,
      useInverseTranspose: true,
      animatingYaw: false
    };

    // Apply explicit URL overrides on top of preset defaults
    if (urlSearch && parsedParams) {
      var validFs = [8000, 16000, 32000, 48000];
      var validN = [128, 256, 512, 1024];
      var validH = [32, 64, 128, 256, 512];
      if (urlSearch.has('fs') && validFs.indexOf(parsedParams.fs) !== -1) state.fs = parsedParams.fs;
      if (urlSearch.has('N') && validN.indexOf(parsedParams.N) !== -1) state.N = parsedParams.N;
      if (urlSearch.has('H') && validH.indexOf(parsedParams.H) !== -1) state.H = parsedParams.H;
      if (urlSearch.has('tProcMs')) state.tProcMs = parsedParams.tProcMs;
      if (urlSearch.has('sroPpm')) state.sroPpm = parsedParams.sroPpm;
      if (urlSearch.has('nnLa')) state.neuralLookahead = parsedParams.nnLa;
      var modKeys = ['dma', 'aec', 'wpe', 'mvdr', 'neural', 'agc'];
      for (var mk = 0; mk < modKeys.length; mk++) {
        if (urlSearch.has(modKeys[mk])) state.modules[modKeys[mk]] = parsedParams[modKeys[mk]];
      }
      if (urlSearch.has('tauMs')) state.tauMs = parsedParams.tauMs;
      if (urlSearch.has('leakRatio')) state.leakRatio = parsedParams.leakRatio;
      if (urlSearch.has('invertPol')) state.invertPolarity = parsedParams.invertPol;
      if (urlSearch.has('audioMode')) state.audioMode = parsedParams.audioMode;
      if (urlSearch.has('yawDeg')) state.yawDeg = parsedParams.yawDeg;
      if (urlSearch.has('invRot')) state.useInverseTranspose = parsedParams.invRot;
    }

    function getShareState() {
      return {
        tab: state.activeTab,
        preset: state.presetId,
        fs: state.fs,
        N: state.N,
        H: state.H,
        tProcMs: state.tProcMs,
        sroPpm: state.sroPpm,
        nnLa: state.neuralLookahead,
        dma: !!state.modules.dma,
        aec: !!state.modules.aec,
        wpe: !!state.modules.wpe,
        mvdr: !!state.modules.mvdr,
        neural: !!state.modules.neural,
        agc: !!state.modules.agc,
        tauMs: state.tauMs,
        leakRatio: state.leakRatio,
        invertPol: !!state.invertPolarity,
        audioMode: state.audioMode,
        yawDeg: Math.round(state.yawDeg),
        invRot: !!state.useInverseTranspose
      };
    }

    function syncUrlAndHeight() {
      if (UI && typeof UI.writeParams === 'function') {
        UI.writeParams(getShareState(), PARAM_SCHEMA);
      }
      if (UI && typeof UI.notifyHeight === 'function') {
        UI.notifyHeight(false);
      }
    }

    var useShell = Boolean(UI && typeof UI.mountShell === 'function' && options.useShell !== false);
    var bodyContainer = rootEl;

    function qs(sel) { return bodyContainer.querySelector(sel); }
    function qsa(sel) { return bodyContainer.querySelectorAll(sel); }

    var wfCanvas = null;
    var combCanvas = null;
    var headCanvas = null;
    var audioEl = null;
    var currentBlobUrl = null;
    var animTimer = null;
    var animPhase = 0;
    var audioDebounce = null;

    function revokeAudioUrl() {
      if (currentBlobUrl && typeof URL !== 'undefined' && typeof URL.revokeObjectURL === 'function') {
        try { URL.revokeObjectURL(currentBlobUrl); } catch (_) { /* ignore */ }
      }
      currentBlobUrl = null;
    }

    function rebuildAudioClip(autoPlay) {
      if (!audioEl || typeof Blob === 'undefined' || typeof URL === 'undefined' || typeof URL.createObjectURL !== 'function') {
        return;
      }
      var samples = renderHearThroughSamples(state.tauMs, state.leakRatio, state.invertPolarity, state.audioMode);
      var wavBytes = encodeWav16(samples, AUDIO_FS);
      revokeAudioUrl();
      var blob = new Blob([wavBytes], { type: 'audio/wav' });
      currentBlobUrl = URL.createObjectURL(blob);
      var wasPlaying = !audioEl.paused;
      audioEl.src = currentBlobUrl;
      audioEl.load();
      if (autoPlay || wasPlaying) {
        var playPromise = audioEl.play();
        if (playPromise && typeof playPromise.catch === 'function') {
          playPromise.catch(function () { /* ignore autoplay restriction */ });
        }
      }
      qs('[data-out="audio-tag"]').textContent = state.audioMode === 'direct'
        ? (isEn ? '48 kHz 16-bit WAV · Clean Direct' : '48 kHz 16-bit WAV · 原始直达参考')
        : ('48 kHz 16-bit WAV · τ = ' + state.tauMs.toFixed(2) + ' ms');
    }

    function syncHopOptions() {
      var hSel = qs('[data-in="H"]');
      var maxH = Math.floor(state.N / 2);
      if (state.H > maxH) state.H = maxH;
      for (var i = 0; i < hSel.options.length; i++) {
        var val = parseInt(hSel.options[i].value, 10);
        hSel.options[i].disabled = val > maxH;
      }
      hSel.value = String(state.H);
    }

    function renderBudgetPanel() {
      syncHopOptions();
      qs('[data-in="fs"]').value = String(state.fs);
      qs('[data-in="N"]').value = String(state.N);
      qs('[data-in="tproc"]').value = String(state.tProcMs);
      qs('[data-in="nn-lookahead"]').checked = state.neuralLookahead > 0;
      var sroIn = qs('[data-in="sro-ppm"]');
      if (sroIn) sroIn.value = String(state.sroPpm);

      qsa('[data-prod]').forEach(function (b) {
        b.setAttribute('aria-pressed', b.getAttribute('data-prod') === state.presetId ? 'true' : 'false');
      });
      var trapBtn = qs('[data-action="false-green-trap"]');
      if (trapBtn) {
        var isTrapPreset = state.N === 1024 && state.H === 128 && Math.abs(state.tProcMs - 9.2) < 0.05;
        trapBtn.setAttribute('aria-pressed', isTrapPreset ? 'true' : 'false');
      }
      qsa('[data-mod]').forEach(function (chk) {
        chk.checked = !!state.modules[chk.getAttribute('data-mod')];
      });

      var b = computePipelineBudget(state);
      qs('[data-out="fs"]').textContent = (b.fs / 1000).toFixed(0) + ' kHz';
      qs('[data-out="N"]').textContent = b.N + ' (' + b.windowMs.toFixed(1) + ' ms)';
      qs('[data-out="H"]').textContent = b.H + ' (' + b.frameHopMs.toFixed(1) + ' ms)';
      qs('[data-out="tproc"]').textContent = b.tProcMs.toFixed(1) + ' ms';

      var latLamp = qs('[data-lamp="latency"]');
      latLamp.classList.toggle('pass', b.latencyPass);
      latLamp.classList.toggle('fail', !b.latencyPass);
      qs('[data-out="lat-status"]').textContent =
        b.totalLatencyMs.toFixed(1) + ' / ' + b.preset.maxLatencyMs.toFixed(0) + ' ms ' + (b.latencyPass ? '✓' : '✗');
      qs('[data-out="lat-sub"]').textContent = isEn
        ? 'Critical path within mouth-to-ear budget'
        : '口到耳预算内的本地关键路径';

      var rtfLamp = qs('[data-lamp="rtf"]');
      var rtfOk = b.rtfPresetPass && b.rtfHardRealtimePass;
      rtfLamp.classList.toggle('pass', rtfOk);
      rtfLamp.classList.toggle('fail', !rtfOk);
      qs('[data-out="rtf-status"]').textContent =
        b.trueRtf.toFixed(2) + ' / ' + b.preset.maxRtf.toFixed(2) + ' ' + (rtfOk ? '✓' : '✗');
      var headroomPct = Math.max(0, Math.round((1.0 - b.preset.maxRtf) * 100));
      qs('[data-out="rtf-sub"]').textContent = isEn
        ? ('Keep ' + headroomPct + '% headroom against OS jitter')
        : ('留 ' + headroomPct + '% 余量防系统抖动丢帧');

      // RTF Pitfall Alert Card
      var trapBox = qs('[data-box="trap"]');
      trapBox.classList.toggle('danger', !b.rtfHardRealtimePass || b.falseGreenTrap);
      qs('[data-out="rtf-true"]').textContent = b.trueRtf.toFixed(3);
      qs('[data-out="rtf-true"]').style.color = !b.rtfHardRealtimePass ? '#B84A2E' : (!b.rtfPresetPass ? '#B5741A' : '#237263');
      qs('[data-out="rtf-wrong"]').textContent = b.wrongWindowRtf.toFixed(3);

      if (isEn) {
        qs('[data-out="trap-title"]').textContent = b.falseGreenTrap
          ? '⚠ CRITICAL TRAP: Window-Length RTF Hides a Real-Time Violation!'
          : 'RTF Denominator Pitfall Check (Understated by ' + b.understatementFactor.toFixed(1) + '×)';
        qs('[data-out="trap-desc"]').innerHTML = !b.rtfHardRealtimePass
          ? ('Real RTF = ' + b.trueRtf.toFixed(2) + ' ≥ 1.0 causes frame overrun/dropouts every hop (' + b.frameHopMs.toFixed(1) + ' ms), yet dividing by window N/f<sub>s</sub> (' + b.windowMs.toFixed(1) + ' ms) falsely reports ' + b.wrongWindowRtf.toFixed(2) + '!')
          : ('Each call advances only H/f<sub>s</sub> = ' + b.frameHopMs.toFixed(1) + ' ms of new audio. Dividing t<sub>proc</sub> by window N/f<sub>s</sub> = ' + b.windowMs.toFixed(1) + ' ms understates true compute load by ' + b.understatementFactor.toFixed(1) + '×.');
        qs('[data-out="budget-note"]').textContent = b.preset.enNote +
          ' (Short-synthesis / analysis-only lower bound: ' + b.shortWindowLowerBoundMs.toFixed(1) + ' ms.)';
      } else {
        qs('[data-out="trap-title"]').textContent = b.falseGreenTrap
          ? '⚠ 严重指标陷阱：误用窗长算 RTF 正在掩盖实时违约！'
          : 'RTF 口径防坑警示（误用窗长会虚低 ' + b.understatementFactor.toFixed(1) + ' 倍）';
        qs('[data-out="trap-desc"]').innerHTML = !b.rtfHardRealtimePass
          ? ('真实 RTF = ' + b.trueRtf.toFixed(2) + ' ≥ 1.0，每帧移周期（' + b.frameHopMs.toFixed(1) + ' ms）都会超时爆帧丢音；但若错误除以窗长 N/f<sub>s</sub>（' + b.windowMs.toFixed(1) + ' ms），报表竟虚报为 ' + b.wrongWindowRtf.toFixed(2) + '！')
          : ('重叠 STFT 每次只推进 H/f<sub>s</sub> = ' + b.frameHopMs.toFixed(1) + ' ms 新增音频，因此 RTF 必须除以帧移 H/f<sub>s</sub>；错除窗长 N/f<sub>s</sub> = ' + b.windowMs.toFixed(1) + ' ms 会把真实算力负载低估 ' + b.understatementFactor.toFixed(1) + ' 倍。');
        qs('[data-out="budget-note"]').textContent = b.preset.zhNote +
          '（若改用仅分析/非对称短合成窗去掉重叠尾，延迟下界可降至 ' + b.shortWindowLowerBoundMs.toFixed(1) + ' ms。）';
      }

      if (state.activeTab === 'budget' && wfCanvas) {
        drawWaterfallCanvas(wfCanvas, b, isEn);
      }

      // SRO clock-drift & 4 kHz phase-inversion death countdown t_null = 1/(2*f*eps)
      var sro = computeSroNullCountdown(state.sroPpm);
      var sroCard = qs('[data-box="sro"]');
      if (sroCard) {
        sroCard.classList.toggle('safe', sro.sroPpm === 0);
        qs('[data-out="sro-ppm"]').textContent = sro.sroPpm + ' ppm (ε = ' + sro.sroPpm + '×10⁻⁶)';
        var fmtSec = function (sec) {
          if (!isFinite(sec)) return isEn ? '∞ (Synced)' : '∞（同源同步）';
          return sec >= 100 ? (sec.toFixed(0) + ' s') : (sec.toFixed(2) + ' s');
        };
        qs('[data-out="sro-1k"]').textContent = fmtSec(sro.tNull1k);
        qs('[data-out="sro-4k"]').textContent = fmtSec(sro.tNull4k);
        qs('[data-out="sro-8k"]').textContent = fmtSec(sro.tNull8k);
        qs('[data-out="sro-desc"]').textContent = sro.sroPpm === 0
          ? (isEn
            ? 'Shared master clock (0 ppm): zero cumulative phase drift between capture and playback/nodes.'
            : '硬件同源主时钟（0 ppm）：各通道与回采参考之间无累积相位漂移，高频波束与 AEC 可长期稳定。')
          : (isEn
            ? ('At ' + sro.sroPpm + ' ppm crystal mismatch, a 4 kHz signal drifts by half a cycle (180° phase inversion / null!) in only ' + sro.tNull4k.toFixed(2) + ' s. Use hardware clock sync or online SRO resampling.')
            : ('两块独立晶振仅差 ' + sro.sroPpm + ' ppm，只需 ' + sro.tNull4k.toFixed(2) + ' 秒就会让 4 kHz 高频漂移半个周期（180° 反相静音/波束塌陷、AEC 失锁）。工程必须采用硬件同源时钟或在线 SRO 估计重采样。'));
      }
    }

    function renderCombSection(refreshAudio, autoPlay) {
      qs('[data-in="tau"]').value = state.tauMs.toFixed(2);
      qs('[data-in="leak"]').value = state.leakRatio.toFixed(2);
      qs('[data-in="invert-pol"]').checked = state.invertPolarity;

      qs('[data-out="tau"]').textContent = state.tauMs.toFixed(2) + ' ms';
      qs('[data-out="leak"]').innerHTML = (state.leakRatio * 100).toFixed(0) + '% (g<sub>ht</sub>=' + ((1 - state.leakRatio) * (state.invertPolarity ? -1 : 1)).toFixed(2) + ')';

      qsa('[data-audiomode]').forEach(function (b) {
        b.setAttribute('aria-pressed', b.getAttribute('data-audiomode') === state.audioMode ? 'true' : 'false');
      });

      var comb = computeCombResponse(state.tauMs, state.leakRatio, state.invertPolarity, 8000, 401);
      qs('[data-out="f0"]').textContent = comb.firstNotchHz >= 1000
        ? (comb.firstNotchHz / 1000).toFixed(2) + ' kHz'
        : comb.firstNotchHz.toFixed(0) + ' Hz';
      qs('[data-out="notches"]').textContent = String(comb.notchCount);
      qs('[data-out="depth"]').textContent = comb.notchDepthDb <= -59.5 ? '<-60 dB' : comb.notchDepthDb.toFixed(1) + ' dB';

      if (state.activeTab === 'wearable' && combCanvas) {
        drawCombCanvas(combCanvas, comb, isEn);
      }
      if (refreshAudio) {
        rebuildAudioClip(!!autoPlay);
      }
    }

    function renderHeadSection() {
      qs('[data-in="yaw"]').value = String(Math.round(state.yawDeg));
      qs('[data-out="yaw"]').textContent = (state.yawDeg >= 0 ? '+' : '') + Math.round(state.yawDeg) + '°';

      qsa('[data-rot]').forEach(function (b) {
        var wantInv = b.getAttribute('data-rot') === 'inv';
        b.setAttribute('aria-pressed', wantInv === state.useInverseTranspose ? 'true' : 'false');
      });

      var ht = computeHeadTracking(state.yawDeg, state.useInverseTranspose);
      if (state.activeTab === 'wearable' && headCanvas) {
        drawHeadTrackingCanvas(headCanvas, ht, isEn);
      }

      var sA = ht.sources[0];
      var m = ht.matrix2x2;
      var matHtml = ht.useInverseTranspose ? 'R<sub>z</sub><sup>T</sup>(φ<sub>z</sub>)' : 'R<sub>z</sub>(φ<sub>z</sub>) [WRONG]';
      var parenText = '(' +
        (isEn ? 'True rel ' : '物理真值 ') + (sA.trueRelDeg >= 0 ? '+' : '') + sA.trueRelDeg.toFixed(1) + '°, ' +
        (isEn ? 'Error ' : '误差 ') + Math.abs(sA.errDeg).toFixed(1) + '°)';
      var line1 = matHtml + ' = [[' + m[0][0].toFixed(2) + ', ' + m[0][1].toFixed(2) + '], [' + m[1][0].toFixed(2) + ', ' + m[1][1].toFixed(2) + ']]';
      var line2 = escHtml(
        (isEn ? 'Speaker A (World 0°): head vec = [' : '演讲者 A（世界 0°）：头部系方向 = [') +
        sA.headVec[0].toFixed(2) + ', ' + sA.headVec[1].toFixed(2) + ']ᵀ  →  ' +
        (sA.perceivedDeg >= 0 ? '+' : '') + sA.perceivedDeg.toFixed(1) + '°  '
      ) + '<span style="white-space:nowrap;">' + escHtml(parenText) + '</span>';
      qs('[data-out="ht-readout"]').innerHTML = line1 + '\n' + line2;
    }

    function stopYawAnim() {
      state.animatingYaw = false;
      if (animTimer !== null) {
        if (typeof cancelAnimationFrame === 'function') cancelAnimationFrame(animTimer);
        else clearInterval(animTimer);
        animTimer = null;
      }
      var btn = qs('[data-action="toggle-anim"]');
      if (btn) btn.textContent = isEn ? '▶ Auto Head Turn' : '▶ 自动摇头动画';
    }

    function startYawAnim() {
      stopYawAnim();
      state.animatingYaw = true;
      animPhase = Math.asin(clamp(state.yawDeg / 110.0, -1, 1));
      var btn = qs('[data-action="toggle-anim"]');
      if (btn) btn.textContent = isEn ? '⏸ Pause Head Turn' : '⏸ 暂停摇头动画';
      var lastTs = Date.now();
      function step() {
        if (!state.animatingYaw) return;
        var now = Date.now();
        var dtSec = Math.min(0.08, (now - lastTs) / 1000.0);
        lastTs = now;
        animPhase += dtSec * 1.15;
        state.yawDeg = Math.round(110.0 * Math.sin(animPhase));
        renderHeadSection();
        if (typeof requestAnimationFrame === 'function') {
          animTimer = requestAnimationFrame(step);
        } else {
          animTimer = setTimeout(step, 33);
        }
      }
      step();
    }

    function scheduleAudioRebuild() {
      if (audioDebounce) clearTimeout(audioDebounce);
      audioDebounce = setTimeout(function () {
        rebuildAudioClip(false);
      }, 120);
    }

    function mountBody() {
      var presetBtnsHtml = Object.keys(PRODUCT_PRESETS).map(function (pid) {
        var pr = PRODUCT_PRESETS[pid];
        return '<button type="button" class="ppl-btn" data-prod="' + escHtml(pid) + '" aria-pressed="' + (state.presetId === pid ? 'true' : 'false') + '">' + escHtml(isEn ? pr.enName : pr.zhName) + '</button>';
      }).join('');

      var modChecksHtml = MODULE_META.map(function (m) {
        return '<label class="ppl-chk"><input type="checkbox" data-mod="' + escHtml(m.id) + '"' + (state.modules[m.id] ? ' checked' : '') + '><span>' + escHtml(isEn ? m.en : m.zh) + '</span></label>';
      }).join('');

      var headHtml = useShell ? '' : [
        '  <div class="ppl-head">',
        '    <div>',
        '      <div class="ppl-kicker">' + escHtml(isEn ? 'Chapters 10, 11 & 14 · Engineering & Wearable Interactive Lab' : '第 10、11、14 章 · 实时工程选型与可穿戴声学交互实验室') + '</div>',
        '      <div class="ppl-title">' + escHtml(isEn ? 'Real-Time Cascade Budgeter + Hear-Through Comb & Head Tracking' : '实时前端级联预算器 · 通透梳状滤波与头追逆旋转实验室') + '</div>',
        '      <div class="ppl-sub">' + escHtml(isEn ? 'Compare symmetric WOLA N/fs vs Hop H/fs, avoid the RTF window-length trap, audition 0.1 ms vs 2.0 ms comb coloration, and test Rᵀ vs R head tracking.' : '拆解对称 WOLA 整窗延迟与帧移周期、避开窗长算 RTF 陷阱、亲耳对比 0.1 ms 与 2.0 ms 通透染色，并验证头部逆旋转 Rᵀ。') + '</div>',
        '    </div>',
        '  </div>'
      ].join('\n');

      bodyContainer.innerHTML = [
        '<div class="ppl-lab" role="region" aria-label="' + escHtml(isEn ? 'Real-Time Pipeline & Wearable Audio Lab' : '实时级联选型与可穿戴通透/头追实验室') + '">',
        headHtml,
        '  <div class="ppl-tabs" role="tablist">',
        '    <button type="button" class="ppl-tab" role="tab" data-tab="budget" aria-selected="' + (state.activeTab === 'budget' ? 'true' : 'false') + '">' + escHtml(isEn ? 'Panel A · Real-Time Cascade Latency & RTF Budgeter' : '面板 A · 实时前端级联延迟与 RTF 预算器') + '</button>',
        '    <button type="button" class="ppl-tab" role="tab" data-tab="wearable" aria-selected="' + (state.activeTab === 'wearable' ? 'true' : 'false') + '">' + escHtml(isEn ? 'Panel B · Wearable Hear-Through Comb & Head Tracking' : '面板 B · 可穿戴通透梳状滤波 & 头追逆旋转') + '</button>',
        '  </div>',

        // ======================= PANEL A =======================
        '  <div class="ppl-panel" role="tabpanel" data-panel="budget"' + (state.activeTab !== 'budget' ? ' hidden' : '') + '>',
        '    <div class="ppl-row-wrap">' + presetBtnsHtml +
        '<button type="button" class="ppl-btn warn-btn" data-action="false-green-trap" aria-pressed="false">' + escHtml(isEn ? '⚠ False-Green Trap (Real Overrun vs Window RTF)' : '⚠ 假绿灯陷阱（真实爆帧 vs 误算绿灯）') + '</button>' +
        '</div>',
        '    <div class="ppl-modules">' + modChecksHtml,
        '      <label class="ppl-chk"><input type="checkbox" data-in="nn-lookahead"><span>' + (isEn ? 'Neural 1-Frame Lookahead (+H/f<sub>s</sub>)' : '神经后滤开 1 帧前瞻 (+H/f<sub>s</sub>)') + '</span></label>',
        '    </div>',
        '    <div class="ppl-sliders">',
        '      <div class="ppl-ctrl">',
        '        <div class="ppl-ctrl-head"><span>' + (isEn ? 'Sample Rate f<sub>s</sub>' : '采样率 f<sub>s</sub>') + '</span><span class="ppl-val" data-out="fs"></span></div>',
        '        <select data-in="fs"><option value="8000">8000 Hz</option><option value="16000" selected>16000 Hz</option><option value="32000">32000 Hz</option><option value="48000">48000 Hz</option></select>',
        '      </div>',
        '      <div class="ppl-ctrl">',
        '        <div class="ppl-ctrl-head"><span>' + escHtml(isEn ? 'Window Length N' : 'STFT 窗长 N') + '</span><span class="ppl-val" data-out="N"></span></div>',
        '        <select data-in="N"><option value="128">128</option><option value="256">256</option><option value="512" selected>512</option><option value="1024">1024</option></select>',
        '      </div>',
        '      <div class="ppl-ctrl">',
        '        <div class="ppl-ctrl-head"><span>' + escHtml(isEn ? 'Frame Hop H' : '帧移 H') + '</span><span class="ppl-val" data-out="H"></span></div>',
        '        <select data-in="H"><option value="32">32</option><option value="64">64</option><option value="128" selected>128</option><option value="256">256</option><option value="512">512</option></select>',
        '      </div>',
        '      <div class="ppl-ctrl">',
        '        <div class="ppl-ctrl-head"><span>' + (isEn ? 'Per-Frame Compute t<sub>proc</sub>' : '单帧算力耗时 t<sub>proc</sub>') + '</span><span class="ppl-val" data-out="tproc"></span></div>',
        '        <input type="range" data-in="tproc" min="0.2" max="16.0" step="0.1" value="4.5">',
        '      </div>',
        '    </div>',
        '    <div class="ppl-grid-2">',
        '      <div class="ppl-card">',
        '        <div class="ppl-card-title">' + (isEn ? 'End-to-End Latency Waterfall (Symmetric WOLA vs Hop)' : '端到端关键路径延迟瀑布条（区分 WOLA N/f<sub>s</sub> 与帧移 H/f<sub>s</sub>）') + '</div>',
        '        <div class="ppl-card-sub">' + (isEn ? 'Symmetric WOLA requires N/f<sub>s</sub> structural latency; causal WPE/MVDR use past history only and add zero future lookahead.' : '对称 WOLA 的稳态结构延迟等于整窗长 N/f<sub>s</sub>；因果在线 WPE 与递归 MVDR 只读取历史帧，不增未来前瞻延迟。') + '</div>',
        '        <div class="ppl-canvas-wrap"><canvas class="ppl-canvas" data-canvas="waterfall"></canvas></div>',
        '      </div>',
        '      <div class="ppl-card">',
        '        <div class="ppl-status-grid">',
        '          <div class="ppl-lamp" data-lamp="latency"><span class="ppl-dot"></span><div><div class="ppl-lamp-k">' + escHtml(isEn ? 'Latency Budget' : '端到端延迟验收') + '</div><div class="ppl-lamp-v" data-out="lat-status">—</div><div class="ppl-lamp-sub" data-out="lat-sub"></div></div></div>',
        '          <div class="ppl-lamp" data-lamp="rtf"><span class="ppl-dot"></span><div><div class="ppl-lamp-k">' + escHtml(isEn ? 'Real-Time Factor' : '实时因子 RTF 验收') + '</div><div class="ppl-lamp-v" data-out="rtf-status">—</div><div class="ppl-lamp-sub" data-out="rtf-sub"></div></div></div>',
        '        </div>',
        '        <div class="ppl-trap" data-box="trap">',
        '          <div class="ppl-trap-title" data-out="trap-title"></div>',
        '          <div class="ppl-trap-nums">',
        '            <div class="ppl-trap-box"><div class="k">' + (isEn ? 'True RTF = t<sub>proc</sub> / (H/f<sub>s</sub>)' : '真实口径 t<sub>proc</sub> / (H/f<sub>s</sub>)') + '</div><div class="v" data-out="rtf-true">—</div></div>',
        '            <div class="ppl-trap-box"><div class="k">' + (isEn ? 'Wrong RTF = t<sub>proc</sub> / (N/f<sub>s</sub>)' : '误用窗长 t<sub>proc</sub> / (N/f<sub>s</sub>)') + '</div><div class="v" data-out="rtf-wrong">—</div></div>',
        '          </div>',
        '          <div style="font-size:12px;" data-out="trap-desc"></div>',
        '        </div>',
        '        <div class="ppl-note" data-out="budget-note"></div>',
        '        <div class="ppl-sro-card" data-box="sro">',
        '          <div class="ppl-ctrl">',
        '            <div class="ppl-ctrl-head"><span>' + (isEn ? 'Clock Drift SRO (ppm) · t<sub>null</sub> = 1 / (2fε)' : 'SRO 晶振偏差 (ppm) · 反相静音倒计时 t<sub>null</sub> = 1/(2fε)') + '</span><span class="ppl-val" data-out="sro-ppm"></span></div>',
        '            <input type="range" data-in="sro-ppm" min="0" max="300" step="5" value="' + escHtml(state.sroPpm) + '">',
        '          </div>',
        '          <div class="ppl-sro-grid">',
        '            <div class="ppl-sro-box"><div class="k">' + escHtml(isEn ? '1 kHz Null Time' : '1 kHz 反相归零') + '</div><div class="v" data-out="sro-1k">—</div></div>',
        '            <div class="ppl-sro-box primary"><div class="k">' + escHtml(isEn ? '4 kHz Death Countdown' : '4 kHz 死亡倒计时') + '</div><div class="v" data-out="sro-4k">—</div></div>',
        '            <div class="ppl-sro-box"><div class="k">' + escHtml(isEn ? '8 kHz Null Time' : '8 kHz 反相归零') + '</div><div class="v" data-out="sro-8k">—</div></div>',
        '          </div>',
        '          <div style="font-size:12px;color:#3A3530;" data-out="sro-desc"></div>',
        '        </div>',
        '      </div>',
        '    </div>',
        '  </div>',

        // ======================= PANEL B =======================
        '  <div class="ppl-panel" role="tabpanel" data-panel="wearable"' + (state.activeTab !== 'wearable' ? ' hidden' : '') + '>',
        '    <div class="ppl-grid-eq">',
        '      <div class="ppl-card">',
        '        <div class="ppl-card-title">' + escHtml(isEn ? 'B1 · Hear-Through Comb Filter (0–8 kHz) & 16-bit WAV Audition' : 'B1 · 通透模式双路径梳状滤波（0～8 kHz）与 16-bit WAV 实听') + '</div>',
        '        <div class="ppl-card-sub">' + (isEn ? 'H(f) = g<sub>leak</sub> + g<sub>ht</sub> · exp(-j2πfτ). Compare 0.1 ms transparent hear-through vs 2.0 ms metallic tin-can comb coloration.' : '鼓膜双路径叠加 H(f) = g<sub>leak</sub> + g<sub>ht</sub>·e<sup>-j2πfτ</sup>。拖动延迟并点击下方切换试听，亲耳感受 0.1 ms 透明与 2.0 ms 铁桶金属感。') + '</div>',
        '        <div class="ppl-row-wrap">',
        '          <button type="button" class="ppl-btn" data-tau="0.10">0.10 ms (' + escHtml(isEn ? 'Transparent' : '透明基准') + ')</button>',
        '          <button type="button" class="ppl-btn" data-tau="0.50">0.50 ms (' + escHtml(isEn ? '1 kHz Notch' : '1 kHz 首谷') + ')</button>',
        '          <button type="button" class="ppl-btn" data-tau="2.00">2.00 ms (' + escHtml(isEn ? 'Tin-Can' : '铁桶金属感') + ')</button>',
        '          <button type="button" class="ppl-btn" data-tau="6.00">6.00 ms (' + escHtml(isEn ? 'Frame Delay' : '分帧灾难') + ')</button>',
        '        </div>',
        '        <div class="ppl-sliders" style="margin-bottom:9px;">',
        '          <div class="ppl-ctrl">',
        '            <div class="ppl-ctrl-head"><span>' + (isEn ? 'Processing Delay τ<sub>proc</sub>' : '通透净延迟 τ<sub>proc</sub>') + '</span><span class="ppl-val" data-out="tau"></span></div>',
        '            <input type="range" data-in="tau" min="0.05" max="8.00" step="0.05" value="2.00">',
        '          </div>',
        '          <div class="ppl-ctrl">',
        '            <div class="ppl-ctrl-head"><span>' + (isEn ? 'Leakage Ratio g<sub>leak</sub>' : '直达漏声 g<sub>leak</sub>') + '</span><span class="ppl-val" data-out="leak"></span></div>',
        '            <input type="range" data-in="leak" min="0.00" max="1.00" step="0.05" value="0.50">',
        '          </div>',
        '        </div>',
        '        <div class="ppl-row-wrap" style="margin-bottom:7px;">',
        '          <label class="ppl-chk"><input type="checkbox" data-in="invert-pol"><span>' + (isEn ? 'Invert Receiver Polarity (g<sub>ht</sub> &lt; 0: DC Bass Null!)' : '受话器反相接反（g<sub>ht</sub> &lt; 0：低频直流空洞）') + '</span></label>',
        '        </div>',
        '        <div class="ppl-mini-kpis">',
        '          <div class="ppl-mk"><div class="k">' + escHtml(isEn ? 'First Notch f₀' : '第一陷波 f₀') + '</div><div class="v" data-out="f0">—</div></div>',
        '          <div class="ppl-mk"><div class="k">' + escHtml(isEn ? 'Notches (0–8 kHz)' : '0～8 kHz 凹口总数') + '</div><div class="v" data-out="notches">—</div></div>',
        '          <div class="ppl-mk"><div class="k">' + escHtml(isEn ? 'Max Notch Depth' : '最大峰谷深度') + '</div><div class="v" data-out="depth">—</div></div>',
        '        </div>',
        '        <div class="ppl-canvas-wrap"><canvas class="ppl-canvas" data-canvas="comb"></canvas></div>',
        '        <div class="ppl-audio-box">',
        '          <div class="ppl-row-wrap" style="margin-bottom:0;">',
        '            <button type="button" class="ppl-btn ok-btn" data-audiomode="direct" aria-pressed="false">' + escHtml(isEn ? 'Listen: Clean Direct Voice (No Comb)' : '试听：原始直达人声（清晰无染色）') + '</button>',
        '            <button type="button" class="ppl-btn warn-btn" data-audiomode="comb" aria-pressed="true">' + escHtml(isEn ? 'Listen: Hear-Through Delayed (Comb)' : '试听：叠加通透延迟声（铁桶梳状染色）') + '</button>',
        '            <span style="font-size:11.5px;color:#5A554D;" data-out="audio-tag"></span>',
        '          </div>',
        '          <audio controls preload="auto" data-el="audio"></audio>',
        '        </div>',
        '      </div>',

        '      <div class="ppl-card">',
        '        <div class="ppl-card-title">' + escHtml(isEn ? 'B2 · Head-Tracking Inverse Rotation Rᵀ vs Wrong R' : 'B2 · 头部追踪逆旋转 Rᵀ 与误用正旋转 R 对比动画') + '</div>',
        '        <div class="ppl-card-sub">' + (isEn ? 'Turning the head left (+φ<sub>z</sub>) moves a front world source to the right ear (-φ<sub>z</sub>). Forgetting the transpose flips the soundstage backward.' : '头向左偏航 (+φ<sub>z</sub>) 时，房间正前声源应落到佩戴者右耳 (-φ<sub>z</sub>)。若漏写矩阵转置，声场将随头反向镜像甩飞！') + '</div>',
        '        <div class="ppl-row-wrap">',
        '          <button type="button" class="ppl-btn ok-btn" data-rot="inv" aria-pressed="true">' + escHtml(isEn ? 'Correct Inverse Rᵀ (World-Locked)' : '正确逆旋转 Rᵀ（世界锁定）') + '</button>',
        '          <button type="button" class="ppl-btn warn-btn" data-rot="fwd" aria-pressed="false">' + escHtml(isEn ? 'Wrong Forward R (Mirror Flip Bug)' : '错误正旋转 R（镜像甩飞故障）') + '</button>',
        '          <button type="button" class="ppl-btn" data-action="toggle-anim">' + escHtml(isEn ? '▶ Auto Head Turn' : '▶ 自动摇头动画') + '</button>',
        '        </div>',
        '        <div class="ppl-sliders" style="margin-bottom:8px;">',
        '          <div class="ppl-ctrl">',
        '            <div class="ppl-ctrl-head"><span>' + (isEn ? 'Head Yaw Angle φ<sub>z</sub>' : '头部偏航角 φ<sub>z</sub>（正值向左转）') + '</span><span class="ppl-val" data-out="yaw"></span></div>',
        '            <input type="range" data-in="yaw" min="-180" max="180" step="1" value="90">',
        '          </div>',
        '        </div>',
        '        <div class="ppl-row-wrap" style="margin-bottom:8px;">',
        '          <button type="button" class="ppl-btn" data-yaw="0">0°</button>',
        '          <button type="button" class="ppl-btn" data-yaw="45">+45° (' + escHtml(isEn ? 'Left' : '左转') + ')</button>',
        '          <button type="button" class="ppl-btn" data-yaw="90">+90° (' + escHtml(isEn ? 'Left' : '左转') + ')</button>',
        '          <button type="button" class="ppl-btn" data-yaw="-90">-90° (' + escHtml(isEn ? 'Right' : '右转') + ')</button>',
        '        </div>',
        '        <div class="ppl-canvas-wrap tall"><canvas class="ppl-canvas" data-canvas="head"></canvas></div>',
        '        <div class="ppl-readout-mono" data-out="ht-readout"></div>',
        '      </div>',
        '    </div>',
        '  </div>',
        '</div>'
      ].join('\n');

      wfCanvas = qs('[data-canvas="waterfall"]');
      combCanvas = qs('[data-canvas="comb"]');
      headCanvas = qs('[data-canvas="head"]');
      audioEl = qs('[data-el="audio"]');

      if (audioEl) {
        audioEl.addEventListener('play', function () {
          if (typeof global !== 'undefined') {
            try {
              if (global.parent && global.parent !== global) {
                global.parent.postMessage({ type: 'masp:audio:play', labId: LAB_ID }, '*');
              }
            } catch (_) {}
          }
        });
      }

      // Tabs
      qsa('[data-tab]').forEach(function (tabBtn) {
        tabBtn.addEventListener('click', function () {
          var target = tabBtn.getAttribute('data-tab');
          state.activeTab = target;
          qsa('[data-tab]').forEach(function (b) {
            b.setAttribute('aria-selected', b.getAttribute('data-tab') === target ? 'true' : 'false');
          });
          qsa('[data-panel]').forEach(function (p) {
            p.hidden = p.getAttribute('data-panel') !== target;
          });
          if (target === 'budget') {
            stopYawAnim();
            renderBudgetPanel();
          } else {
            renderCombSection(false, false);
            renderHeadSection();
          }
          syncUrlAndHeight();
        });
      });

      // Panel A events
      qsa('[data-prod]').forEach(function (btn) {
        btn.addEventListener('click', function () {
          var pid = btn.getAttribute('data-prod');
          var pr = PRODUCT_PRESETS[pid];
          if (!pr) return;
          state.presetId = pid;
          state.fs = pr.fs;
          state.N = pr.N;
          state.H = pr.H;
          state.modules = Object.assign({}, pr.modules);
          state.neuralLookahead = pr.neuralLookahead;
          state.tProcMs = pr.tProcMs;
          renderBudgetPanel();
          syncUrlAndHeight();
        });
      });

      qsa('[data-mod]').forEach(function (chk) {
        chk.addEventListener('change', function () {
          state.modules[chk.getAttribute('data-mod')] = chk.checked;
          state.tProcMs = estimateSuggestedTProc(state.modules, state.fs, state.N);
          renderBudgetPanel();
          syncUrlAndHeight();
        });
      });

      qs('[data-in="nn-lookahead"]').addEventListener('change', function (e) {
        state.neuralLookahead = e.target.checked ? 1 : 0;
        renderBudgetPanel();
        syncUrlAndHeight();
      });
      qs('[data-in="fs"]').addEventListener('change', function (e) {
        state.fs = parseInt(e.target.value, 10) || 16000;
        renderBudgetPanel();
        syncUrlAndHeight();
      });
      qs('[data-in="N"]').addEventListener('change', function (e) {
        state.N = parseInt(e.target.value, 10) || 512;
        renderBudgetPanel();
        syncUrlAndHeight();
      });
      qs('[data-in="H"]').addEventListener('change', function (e) {
        state.H = parseInt(e.target.value, 10) || 128;
        renderBudgetPanel();
        syncUrlAndHeight();
      });
      qs('[data-in="tproc"]').addEventListener('input', function (e) {
        state.tProcMs = parseFloat(e.target.value) || 1.0;
        renderBudgetPanel();
        syncUrlAndHeight();
      });
      var sroSlider = qs('[data-in="sro-ppm"]');
      if (sroSlider) {
        sroSlider.addEventListener('input', function (e) {
          state.sroPpm = parseInt(e.target.value, 10) || 0;
          renderBudgetPanel();
          syncUrlAndHeight();
        });
      }
      var falseGreenBtn = qs('[data-action="false-green-trap"]');
      if (falseGreenBtn) {
        falseGreenBtn.addEventListener('click', function () {
          state.presetId = 'soundbar';
          state.fs = 16000;
          state.N = 1024;
          state.H = 128;
          state.tProcMs = 9.2;
          state.modules = { dma: true, aec: true, wpe: true, mvdr: true, neural: true, agc: true };
          state.neuralLookahead = 1;
          renderBudgetPanel();
          syncUrlAndHeight();
        });
      }

      // Panel B1 events (Hear-Through)
      qsa('[data-tau]').forEach(function (btn) {
        btn.addEventListener('click', function () {
          state.tauMs = parseFloat(btn.getAttribute('data-tau'));
          state.audioMode = 'comb';
          renderCombSection(true, false);
          syncUrlAndHeight();
        });
      });
      qs('[data-in="tau"]').addEventListener('input', function (e) {
        state.tauMs = parseFloat(e.target.value);
        renderCombSection(false, false);
        scheduleAudioRebuild();
        syncUrlAndHeight();
      });
      qs('[data-in="leak"]').addEventListener('input', function (e) {
        state.leakRatio = parseFloat(e.target.value);
        renderCombSection(false, false);
        scheduleAudioRebuild();
        syncUrlAndHeight();
      });
      qs('[data-in="invert-pol"]').addEventListener('change', function (e) {
        state.invertPolarity = e.target.checked;
        renderCombSection(true, false);
        syncUrlAndHeight();
      });
      qsa('[data-audiomode]').forEach(function (btn) {
        btn.addEventListener('click', function () {
          state.audioMode = btn.getAttribute('data-audiomode');
          renderCombSection(true, true);
          syncUrlAndHeight();
        });
      });

      // Panel B2 events (Head Tracking)
      qsa('[data-rot]').forEach(function (btn) {
        btn.addEventListener('click', function () {
          state.useInverseTranspose = btn.getAttribute('data-rot') === 'inv';
          renderHeadSection();
          syncUrlAndHeight();
        });
      });
      qs('[data-in="yaw"]').addEventListener('input', function (e) {
        stopYawAnim();
        state.yawDeg = parseFloat(e.target.value) || 0;
        renderHeadSection();
        syncUrlAndHeight();
      });
      qsa('[data-yaw]').forEach(function (btn) {
        btn.addEventListener('click', function () {
          stopYawAnim();
          state.yawDeg = parseFloat(btn.getAttribute('data-yaw')) || 0;
          renderHeadSection();
          syncUrlAndHeight();
        });
      });
      qs('[data-action="toggle-anim"]').addEventListener('click', function () {
        if (state.animatingYaw) stopYawAnim();
        else startYawAnim();
      });
    }

    if (useShell) {
      var shell = UI.mountShell(rootEl, {
        labId: LAB_ID,
        chapterPage: '10_engineering-practice.html',
        chapterLabelZh: '第 10 章：实时工程实践',
        chapterLabelEn: 'Ch. 10: Real-Time Engineering',
        extraChapters: [
          {
            page: '11_selection-guide.html',
            labelZh: '第 11 章：系统选型与验收',
            labelEn: 'Ch. 11: Selection & Acceptance'
          },
          {
            page: '14_spatial-wearable-arrays.html',
            labelZh: '第 14 章：空间可穿戴阵列 →',
            labelEn: 'Ch. 14: Spatial Wearable Arrays →'
          }
        ],
        kickerZh: '第 10、11、14 章 · 实时工程选型与可穿戴声学交互实验室',
        kickerEn: 'Chapters 10, 11 & 14 · Engineering & Wearable Interactive Lab',
        titleZh: '端到端多麦语音前端管线实验室',
        titleEn: 'End-to-End Multi-Mic Front-End Pipeline Lab',
        leadZh: '拆解对称 WOLA 整窗延迟与帧移周期、避开窗长算 RTF 陷阱、亲耳对比 0.1 ms 与 2.0 ms 通透染色，并验证头部逆旋转 Rᵀ。',
        leadEn: 'Compare symmetric WOLA N/fs vs Hop H/fs, avoid the RTF window-length trap, audition 0.1 ms vs 2.0 ms comb coloration, and test Rᵀ vs R head tracking.',
        onLangChange: function (newLang) {
          stopYawAnim();
          lang = newLang === 'en' ? 'en' : 'zh';
          isEn = lang === 'en';
          mountBody();
          renderBudgetPanel();
          renderCombSection(true, false);
          renderHeadSection();
          if (UI && typeof UI.notifyHeight === 'function') UI.notifyHeight(true);
        },
        onCopyLink: function (btn) {
          UI.copyShareLink(btn, getShareState(), PARAM_SCHEMA);
        }
      });
      bodyContainer = shell.body;
    }

    var onExternalAudio = function (ev) {
      var data = ev && ev.data;
      if (!data || typeof data !== 'object' || !audioEl) return;
      var isPauseEvt = data.type === 'masp:audio:pause' || data.type === 'masp-audio-pause';
      if (isPauseEvt && (!data.labId || data.labId !== LAB_ID)) {
        if (!audioEl.paused) audioEl.pause();
      }
    };

    var onResize = function () {
      if (state.activeTab === 'budget') renderBudgetPanel();
      else {
        renderCombSection(false, false);
        renderHeadSection();
      }
    };
    if (typeof global.addEventListener === 'function') {
      global.addEventListener('resize', onResize);
      global.addEventListener('message', onExternalAudio);
    }

    // Initial mount + render + pre-generate WAV so audio player is immediately playable
    mountBody();
    renderBudgetPanel();
    renderCombSection(true, false);
    renderHeadSection();
    if (UI && typeof UI.notifyHeight === 'function') UI.notifyHeight(true);

    return {
      destroy: function () {
        stopYawAnim();
        revokeAudioUrl();
        if (audioDebounce) clearTimeout(audioDebounce);
        if (typeof global.removeEventListener === 'function') {
          global.removeEventListener('resize', onResize);
          global.removeEventListener('message', onExternalAudio);
        }
      },
      getState: function () { return Object.assign({}, state); }
    };
  }

  // Auto-mount standalone HTML host (<div id="lab-root" data-lab-id="pipeline">)
  function autoMount() {
    if (typeof document === 'undefined') return;
    var el = document.getElementById('lab-root');
    if (!el || el.dataset.maspMounted === '1') return;
    if (el.dataset.labId && el.dataset.labId !== LAB_ID) return;
    el.dataset.maspMounted = '1';
    initPipelineLab(el, {});
  }
  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', autoMount);
    } else {
      autoMount();
    }
  }

  // Register standard entry and named registry
  global.MaspLabs = global.MaspLabs || {};
  global.MaspLabs.pipeline = initPipelineLab;
  global.MaspLabInit = initPipelineLab;

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
      init: initPipelineLab,
      MaspLabInit: initPipelineLab,
      PARAM_SCHEMA: PARAM_SCHEMA,
      computePipelineBudget: computePipelineBudget,
      computeSroNullCountdown: computeSroNullCountdown,
      computeCombResponse: computeCombResponse,
      renderHearThroughSamples: renderHearThroughSamples,
      encodeWav16: encodeWav16,
      computeHeadTracking: computeHeadTracking,
      PRODUCT_PRESETS: PRODUCT_PRESETS,
      escHtml: escHtml
    };
  }
})(typeof window !== 'undefined' ? window : globalThis);
