/*
 * scripts/labs/aec_lab.js
 * 第 6 章 · AEC 回声消除、双讲冻结与削波交互声学实验室
 * 依赖约定：无缝适配 window.LabDSP 与 window.LabUI（含 mountShell / initEmbed / postMessage 互斥协议），
 * 同时内置零依赖纯 JS 算法核与 UI 回退实现，既可经 build_labs.py 独立打包也可通过 window.MaspLabInit(rootEl, opts) 挂载。
 */
(function (global) {
  "use strict";

  const LAB_ID = "aec";
  const FS = 16000;
  const DURATION_SEC = 3.0;
  const N_SAMPLES = Math.round(FS * DURATION_SEC); // 48000
  const DT_START_SEC = 1.0;
  const DT_END_SEC = 2.1;
  const DT_START = Math.round(DT_START_SEC * FS);
  const DT_END = Math.round(DT_END_SEC * FS);
  const TRUE_RIR_LEN = 64;

  // ---------- 1. 宿主适配与内置容错工具 ----------
  function getUI() {
    return (global && global.LabUI) ? global.LabUI : {};
  }

  function getDSP() {
    return (global && global.LabDSP) ? global.LabDSP : {};
  }

  function escHtml(value) {
    const ui = getUI();
    if (typeof ui.escHtml === "function") return ui.escHtml(String(value));
    return String(value === undefined || value === null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function createPRNG(seed) {
    const dsp = getDSP();
    if (typeof dsp.createPRNG === "function") return dsp.createPRNG(seed);
    if (typeof dsp.mulberry32 === "function") return dsp.mulberry32(seed);
    let a = (seed >>> 0) || 1;
    return function () {
      a |= 0;
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function randn(rng) {
    let u = 0;
    let v = 0;
    while (u <= 1e-12) u = rng();
    while (v <= 1e-12) v = rng();
    return Math.sqrt(-2.0 * Math.log(u)) * Math.cos(2.0 * Math.PI * v);
  }

  function clamp(v, lo, hi) {
    if (!Number.isFinite(v)) return lo;
    return v < lo ? lo : (v > hi ? hi : v);
  }

  function encodeWav16(samples, sampleRate, gain) {
    const dsp = getDSP();
    const scale = Number.isFinite(gain) && gain > 0 ? gain : 1.0;
    const scaled = new Float32Array(samples.length);
    for (let i = 0; i < samples.length; i++) {
      let s = samples[i] * scale;
      if (!Number.isFinite(s)) s = 0;
      if (s > 0.999) s = 0.999;
      else if (s < -0.999) s = -0.999;
      scaled[i] = s;
    }
    if (typeof dsp.encodeWav === "function") {
      try {
        const res = dsp.encodeWav(scaled, sampleRate);
        if (res instanceof Uint8Array || res instanceof ArrayBuffer) return res;
      } catch (_) {}
    }
    const numSamples = scaled.length;
    const buffer = new ArrayBuffer(44 + numSamples * 2);
    const view = new DataView(buffer);
    const bytes = new Uint8Array(buffer);
    const writeStr = (off, str) => {
      for (let i = 0; i < str.length; i++) bytes[off + i] = str.charCodeAt(i);
    };
    writeStr(0, "RIFF");
    view.setUint32(4, 36 + numSamples * 2, true);
    writeStr(8, "WAVE");
    writeStr(12, "fmt ");
    view.setUint32(16, 16, true);
    view.setUint16(20, 1, true);
    view.setUint16(22, 1, true);
    view.setUint32(24, sampleRate, true);
    view.setUint32(28, sampleRate * 2, true);
    view.setUint16(32, 2, true);
    view.setUint16(34, 16, true);
    writeStr(36, "data");
    view.setUint32(40, numSamples * 2, true);
    for (let i = 0; i < numSamples; i++) {
      const q = Math.round(scaled[i] * 32767);
      view.setInt16(44 + i * 2, Math.max(-32768, Math.min(32767, q)), true);
    }
    return bytes;
  }

  function setupHiDPICanvas(canvas, cssWidth, cssHeight) {
    const ui = getUI();
    if (typeof ui.setupCanvas === "function") {
      try {
        const res = ui.setupCanvas(canvas, cssHeight);
        if (res && res.ctx && typeof res.ctx.clearRect === "function") {
          return { ctx: res.ctx, w: res.w, h: res.h };
        }
      } catch (_) {}
    }
    const dpr = Math.max(1, Math.min(2.5, (global && global.devicePixelRatio) ? global.devicePixelRatio : 1));
    const w = Math.max(240, Math.round(cssWidth));
    const h = Math.max(120, Math.round(cssHeight));
    canvas.style.width = w + "px";
    canvas.style.height = h + "px";
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    return { ctx, w, h };
  }

  // ---------- 2. 确定性声学信号与核心 AEC 仿真引擎 ----------
  function applyFormantBank(excitation, fs, formants) {
    const n = excitation.length;
    const out = new Float64Array(n);
    for (let k = 0; k < formants.length; k++) {
      const f0 = formants[k].f;
      const bw = formants[k].bw;
      const amp = formants[k].amp;
      const r = Math.exp(-Math.PI * bw / fs);
      const a1 = -2.0 * r * Math.cos(2.0 * Math.PI * f0 / fs);
      const a2 = r * r;
      const b0 = (1.0 - r * r) * 0.5;
      let y1 = 0.0, y2 = 0.0, x1 = 0.0, x2 = 0.0;
      for (let i = 0; i < n; i++) {
        const x0 = excitation[i];
        const y0 = b0 * (x0 - x2) - a1 * y1 - a2 * y2;
        out[i] += amp * y0;
        x2 = x1; x1 = x0; y2 = y1; y1 = y0;
      }
    }
    return out;
  }

  function synthesizeSpeechLike(fs, length, seed, config) {
    const rng = createPRNG(seed);
    const exc = new Float64Array(length);
    let phase = 0.0;
    let pink = 0.0;
    for (let i = 0; i < length; i++) {
      const t = i / fs;
      let env = 0.0;
      for (let s = 0; s < config.syllables.length; s++) {
        const seg = config.syllables[s];
        const u = t - seg.t0;
        if (u > 0.0 && u < seg.dur) {
          const attack = Math.min(1.0, u / 0.022);
          const release = Math.min(1.0, (seg.dur - u) / 0.030);
          env = Math.max(env, Math.sin(0.5 * Math.PI * Math.min(attack, release)));
        }
      }
      if (env <= 0.0) continue;
      const f0 = config.f0Base + config.f0Span * Math.sin(2.0 * Math.PI * config.f0Rate * t + config.phase0);
      phase += f0 / fs;
      if (phase >= 1.0) phase -= 1.0;
      const glottal = (phase < 0.08) ? (1.0 - phase / 0.08) : -0.09;
      const white = randn(rng);
      pink = 0.65 * pink + 0.35 * white;
      exc[i] = env * (config.voicedMix * glottal + config.noiseMix * pink);
    }
    const shaped = applyFormantBank(exc, fs, config.formants);
    let sumSq = 0.0;
    let activeCount = 0;
    for (let i = 0; i < length; i++) {
      if (Math.abs(shaped[i]) > 1e-6) {
        sumSq += shaped[i] * shaped[i];
        activeCount++;
      }
    }
    const rms = activeCount > 0 ? Math.sqrt(sumSq / activeCount) : 1.0;
    const scale = rms > 1e-12 ? (config.targetRms / rms) : 0.0;
    for (let i = 0; i < length; i++) shaped[i] *= scale;
    return shaped;
  }

  // 构建真实稀疏声学回声路径 h[0..63]（主峰在 ℓ=10，便于对比 IPNLMS 稀疏加速与非因果截断）
  function buildTrueEchoPath() {
    const h = new Float64Array(TRUE_RIR_LEN);
    const rng = createPRNG(20260601);
    h[10] = 0.68;
    h[11] = -0.22;
    h[12] = 0.10;
    h[19] = -0.32;
    h[20] = 0.12;
    h[29] = 0.22;
    h[30] = -0.08;
    h[42] = -0.15;
    h[53] = 0.09;
    for (let l = 13; l < TRUE_RIR_LEN; l++) {
      const decay = Math.exp(-(l - 10) / 18.0);
      h[l] += 0.010 * decay * randn(rng);
    }
    return h;
  }

  const BASE_ASSETS = (function () {
    // 远端语音：覆盖 0–3.0 s，低沉语调 + 宽带纹理，充分激励自适应滤波器
    const farSyllables = [
      { t0: 0.02, dur: 0.45 },
      { t0: 0.50, dur: 0.48 },
      { t0: 1.01, dur: 0.51 },
      { t0: 1.55, dur: 0.53 },
      { t0: 2.11, dur: 0.42 },
      { t0: 2.55, dur: 0.42 }
    ];
    const farEnd = synthesizeSpeechLike(FS, N_SAMPLES, 6001, {
      syllables: farSyllables,
      f0Base: 132,
      f0Span: 22,
      f0Rate: 1.3,
      phase0: 0.2,
      voicedMix: 0.42,
      noiseMix: 0.78,
      targetRms: 0.22,
      formants: [
        { f: 520, bw: 135, amp: 0.92 },
        { f: 1420, bw: 210, amp: 0.78 },
        { f: 2680, bw: 320, amp: 0.56 }
      ]
    });

    // 近端语音：仅在 1.00–2.10 s 双讲期活跃，音色清亮且能量略强于回声，极易辨识
    const nearSyllables = [
      { t0: 1.02, dur: 0.32 },
      { t0: 1.38, dur: 0.34 },
      { t0: 1.75, dur: 0.32 }
    ];
    const nearEnd = synthesizeSpeechLike(FS, N_SAMPLES, 6002, {
      syllables: nearSyllables,
      f0Base: 264,
      f0Span: 44,
      f0Rate: 2.7,
      phase0: 1.1,
      voicedMix: 0.78,
      noiseMix: 0.25,
      targetRms: 0.24,
      formants: [
        { f: 780, bw: 95, amp: 0.96 },
        { f: 2060, bw: 170, amp: 0.80 },
        { f: 3280, bw: 240, amp: 0.54 }
      ]
    });

    // 真实麦克风底噪（约 -52 dB，稳态 ERLE 上限约 30–34 dB）
    const noiseRng = createPRNG(6003);
    const micNoise = new Float64Array(N_SAMPLES);
    for (let i = 0; i < N_SAMPLES; i++) {
      micNoise[i] = 0.0020 * randn(noiseRng);
    }

    const hTrue = buildTrueEchoPath();
    return { farEnd, nearEnd, micNoise, hTrue };
  })();

  function normalizeParams(raw) {
    const p = raw || {};
    const algo = (p.algo === "nlms" || p.algo === "ipnlms") ? p.algo : "ipnlms";
    const mu = clamp(Number(p.mu !== undefined ? p.mu : 0.65), 0.05, 1.2);
    const filterLen = Math.round(clamp(Number(p.filterLen !== undefined ? p.filterLen : 64), 32, 128));
    const dtdEnabled = p.dtdEnabled !== undefined ? Boolean(p.dtdEnabled) : true;
    const clipEnabled = p.clipEnabled !== undefined ? Boolean(p.clipEnabled) : false;
    const clipStrength = clamp(Number(p.clipStrength !== undefined ? p.clipStrength : 0.75), 0.0, 1.0);
    let delayOffset = Math.round(Number(p.delayOffset !== undefined ? p.delayOffset : 0));
    if (delayOffset < -20) delayOffset = -20;
    if (delayOffset > 20) delayOffset = 20;
    const pbfdafNoDiscard = Boolean(p.pbfdafNoDiscard);
    return { algo, mu, filterLen, dtdEnabled, clipEnabled, clipStrength, delayOffset, pbfdafNoDiscard };
  }

  // 主仿真核：严格因果 NLMS/IPNLMS + 无死锁 Benesty NCC/能量比因果 DTD（支持 PBFDAF 循环混叠破坏演示）
  function runAecSimulation(rawParams) {
    const params = normalizeParams(rawParams);
    const { algo, mu, filterLen, dtdEnabled, clipEnabled, clipStrength, delayOffset, pbfdafNoDiscard } = params;
    const xRefRaw = BASE_ASSETS.farEnd;
    const sNear = BASE_ASSETS.nearEnd;
    const vNoise = BASE_ASSETS.micNoise;
    const hTrue = BASE_ASSETS.hTrue;

    // 1. 功放非线性削波（仅作用于扬声器路径，参考端仍为线性信号）
    const xSpk = new Float64Array(N_SAMPLES);
    const effectiveClip = clipEnabled ? clipStrength : 0.0;
    if (effectiveClip > 1e-4) {
      const drive = 1.0 + 7.5 * effectiveClip;
      let pRaw = 0.0;
      let pClip = 0.0;
      for (let n = 0; n < N_SAMPLES; n++) {
        const c = Math.tanh(drive * xRefRaw[n]) / drive;
        xSpk[n] = c;
        pRaw += xRefRaw[n] * xRefRaw[n];
        pClip += c * c;
      }
      const matchGain = pClip > 1e-12 ? Math.sqrt(pRaw / pClip) : 1.0;
      for (let n = 0; n < N_SAMPLES; n++) xSpk[n] *= matchGain;
    } else {
      xSpk.set(xRefRaw);
    }

    // 2. 真实声学回声 y[n] = (hTrue * xSpk)[n]
    const yEcho = new Float64Array(N_SAMPLES);
    for (let n = 0; n < N_SAMPLES; n++) {
      let acc = 0.0;
      const maxL = Math.min(TRUE_RIR_LEN, n + 1);
      for (let l = 0; l < maxL; l++) {
        acc += hTrue[l] * xSpk[n - l];
      }
      yEcho[n] = acc;
    }

    // 3. 麦克风混合信号 d[n] = yEcho[n] + sNear[n] + vNoise[n]
    const dMic = new Float64Array(N_SAMPLES);
    for (let n = 0; n < N_SAMPLES; n++) {
      dMic[n] = yEcho[n] + sNear[n] + vNoise[n];
    }

    // 4. 供给 AEC 的参考信号 xFeed[n]（带参考对齐误差偏移）
    const xFeed = new Float64Array(N_SAMPLES);
    for (let n = 0; n < N_SAMPLES; n++) {
      const srcIdx = n + delayOffset;
      xFeed[n] = (srcIdx >= 0 && srcIdx < N_SAMPLES) ? xRefRaw[srcIdx] : 0.0;
    }

    // 参考坐标系下的等效真实冲激响应（含 [-20..-1] 非因果盲区与 [0..] 因果区）
    const nonCausalLen = 20;
    const hNonCausal = new Float64Array(nonCausalLen);
    const hAlignedLen = Math.max(filterLen, TRUE_RIR_LEN + 20);
    const hAligned = new Float64Array(hAlignedLen);
    for (let l = 0; l < TRUE_RIR_LEN; l++) {
      const shifted = l + delayOffset;
      if (shifted >= 0 && shifted < hAlignedLen) {
        hAligned[shifted] = hTrue[l];
      } else if (shifted < 0 && shifted >= -nonCausalLen) {
        hNonCausal[shifted + nonCausalLen] = hTrue[l];
      }
    }

    // 5. 逐样本因果自适应滤波 + 因果 Benesty 相关性/能量比双讲检测
    const w = new Float64Array(filterLen);
    const gains = new Float64Array(filterLen);
    const xBuf = new Float64Array(filterLen);
    const eOut = new Float64Array(N_SAMPLES);
    const yHat = new Float64Array(N_SAMPLES);
    const echoResid = new Float64Array(N_SAMPLES);
    const frozenFlag = new Uint8Array(N_SAMPLES);

    // 安全的参考能量门限与正则化（避免远端停顿时底噪被极小分母放大炸飞权重）
    const regEps = 0.015;
    const xActiveMinEnergy = 0.025; // 约 -22 dB 相对活跃参考向量能量
    const kappa = 0.0;
    const uniformGain = (1.0 - kappa) / (2.0 * filterLen);
    const propCoeff = (1.0 + kappa) * 0.5;
    const gainFloor = 1e-4;

    // 因果 Benesty NCC + 能量比 + 自适应基线过冲保护 DTD（无死锁、削波下不误冻）
    const alphaEnv = 0.965; // ~1.8 ms 时间常数
    const alphaBase = 0.996; // 慢速跟踪单讲基线误差（适配功放非线性底噪而不误冻）
    let pD = 1e-6;
    let pYhat = 1e-6;
    let rDY = 0.0;
    let pX = 1e-6;
    let pErrBase = 0.002;
    let hangCount = 0;
    const hangSamples = Math.round(0.085 * FS); // 85 ms 挂起覆盖双讲音节缝隙
    let filterReady = false;
    let readyCounter = 0;

    let frozenInDt = 0;
    let frozenTotal = 0;

    const blockB = 64;
    for (let n = 0; n < N_SAMPLES; n++) {
      if (pbfdafNoDiscard) {
        // PBFDAF 重叠保留法“忘记丢前半块”等价于 B 点块内循环卷积（块尾未来样本折返污染块首）
        const blkStart = Math.floor(n / blockB) * blockB;
        const posInBlk = n - blkStart;
        for (let l = 0; l < filterLen; l++) {
          const wrapped = ((posInBlk - l) % blockB + blockB) % blockB;
          const idx = blkStart + wrapped;
          xBuf[l] = idx < N_SAMPLES ? xFeed[idx] : 0.0;
        }
      } else {
        for (let l = filterLen - 1; l > 0; l--) {
          xBuf[l] = xBuf[l - 1];
        }
        xBuf[0] = xFeed[n];
      }

      let pred = 0.0;
      let xEnergy = 0.0;
      for (let l = 0; l < filterLen; l++) {
        const xv = xBuf[l];
        pred += w[l] * xv;
        xEnergy += xv * xv;
      }

      const dVal = dMic[n];
      const err = dVal - pred;
      yHat[n] = pred;
      eOut[n] = err;
      echoResid[n] = yEcho[n] - pred;

      // 更新因果能量与相关性平滑量
      pD = alphaEnv * pD + (1.0 - alphaEnv) * (dVal * dVal);
      pYhat = alphaEnv * pYhat + (1.0 - alphaEnv) * (pred * pred);
      rDY = alphaEnv * rDY + (1.0 - alphaEnv) * (dVal * pred);
      pX = alphaEnv * pX + (1.0 - alphaEnv) * (xBuf[0] * xBuf[0]);

      // 判定滤波器是否已初步锁定回声路径（至少 0.20 s 且相关性稳定高）
      const nccDY = (pD > 1e-5 && pYhat > 1e-5) ? (rDY / Math.sqrt(pD * pYhat)) : 0.0;
      if (!filterReady && n > 3000 && nccDY > 0.82 && pYhat > 0.42 * pD) {
        readyCounter++;
        if (readyCounter > 350) filterReady = true;
      }

      let isFrozen = false;
      if (dtdEnabled) {
        let trigger = false;
        if (filterReady) {
          // 1) 自适应基线瞬时残差突跳保护：相对当前单讲基线误差突然暴涨且相关性下降
          const instJump = (err * err > Math.max(0.0012, 16.0 * pErrBase)) && (dVal * dVal > 0.0012) && (pD > 1.05 * pYhat);
          // 2) Benesty 相关性下跌 + 麦克风能量抬升
          const corrDrop = (pD > 0.0018 && nccDY < 0.80 && pD > 1.25 * pYhat);
          // 3) 远端停顿但麦克风存在活跃近端语音
          const nearOnly = (pX < 0.0008 && pD > 0.0018);
          if (instJump || corrDrop || nearOnly) {
            trigger = true;
          }
        } else {
          // 未锁定前采用保守 Geigel 能量门限
          if (pD > 1.65 * (pX + 0.002) && pD > 0.006) {
            trigger = true;
          }
        }
        if (trigger) {
          hangCount = hangSamples;
        }
        if (hangCount > 0) {
          isFrozen = true;
          hangCount--;
        }
      }

      if (isFrozen) {
        frozenFlag[n] = 1;
        frozenTotal++;
        if (n >= DT_START && n < DT_END) frozenInDt++;
        continue;
      }

      // 仅在非冻结、活跃单讲期更新单讲基线误差水平（削波场景会自动适应非线性残差底而不误冻）
      if (xEnergy >= xActiveMinEnergy) {
        pErrBase = alphaBase * pErrBase + (1.0 - alphaBase) * (err * err);
      }

      // 远端停顿静音期不做权重更新（防止底噪破坏已收敛的回声模型）
      if (xEnergy < xActiveMinEnergy) continue;

      if (algo === "nlms") {
        const step = (mu * err) / (xEnergy + regEps);
        for (let l = 0; l < filterLen; l++) {
          w[l] += step * xBuf[l];
        }
      } else {
        // IPNLMS (Benesty & Huang 2004)
        let l1Norm = 0.0;
        for (let l = 0; l < filterLen; l++) {
          l1Norm += Math.abs(w[l]);
        }
        const denomGain = 2.0 * l1Norm + gainFloor;
        let weightedEnergy = 0.0;
        for (let l = 0; l < filterLen; l++) {
          const g = uniformGain + propCoeff * Math.abs(w[l]) / denomGain;
          gains[l] = g;
          weightedEnergy += g * xBuf[l] * xBuf[l];
        }
        const ipEps = uniformGain * regEps;
        const step = (mu * err) / (weightedEnergy + ipEps);
        for (let l = 0; l < filterLen; l++) {
          w[l] += step * gains[l] * xBuf[l];
        }
      }
    }

    // 6. 分帧 ERLE 曲线（50 ms 窗，25 ms 帧移）
    const winLen = Math.round(0.05 * FS);
    const hopLen = Math.round(0.025 * FS);
    const nFrames = Math.floor((N_SAMPLES - winLen) / hopLen) + 1;
    const times = new Float64Array(nFrames);
    const erleObs = new Float64Array(nFrames);
    const erleTrueEcho = new Float64Array(nFrames);
    const frameFrozenRatio = new Float64Array(nFrames);

    for (let f = 0; f < nFrames; f++) {
      const start = f * hopLen;
      times[f] = (start + 0.5 * winLen) / FS;
      let sumD = 0.0, sumE = 0.0, sumY = 0.0, sumEr = 0.0, fz = 0;
      for (let i = 0; i < winLen; i++) {
        const idx = start + i;
        sumD += dMic[idx] * dMic[idx];
        sumE += eOut[idx] * eOut[idx];
        sumY += yEcho[idx] * yEcho[idx];
        sumEr += echoResid[idx] * echoResid[idx];
        fz += frozenFlag[idx];
      }
      const floor = 1e-9;
      erleObs[f] = (sumD > 1e-4) ? clamp(10.0 * Math.log10((sumD + floor) / (sumE + floor)), -15.0, 42.0) : 0.0;
      erleTrueEcho[f] = (sumY > 1e-4) ? clamp(10.0 * Math.log10((sumY + floor) / (sumEr + floor)), -15.0, 42.0) : 0.0;
      frameFrozenRatio[f] = fz / winLen;
    }

    // 7. 汇总教学指标
    function calcSegmentErle(sigNum, sigDen, i0, i1) {
      let pNum = 0.0;
      let pDen = 0.0;
      for (let i = i0; i < i1; i++) {
        pNum += sigNum[i] * sigNum[i];
        pDen += sigDen[i] * sigDen[i];
      }
      if (pNum < 1e-9) return 0.0;
      return clamp(10.0 * Math.log10((pNum + 1e-12) / (pDen + 1e-12)), -15.0, 45.0);
    }

    const erlePreDt = calcSegmentErle(dMic, eOut, Math.round(0.45 * FS), DT_START);
    const erleDuringDtTrue = calcSegmentErle(yEcho, echoResid, DT_START, DT_END);
    const erlePostDt = calcSegmentErle(dMic, eOut, Math.round(2.15 * FS), N_SAMPLES);

    // 归一化失配度 NPM = 10*log10(||h_true_full - w||^2 / ||h_true_full||^2)
    let hNormSq = 0.0;
    let diffSq = 0.0;
    for (let l = 0; l < nonCausalLen; l++) {
      hNormSq += hNonCausal[l] * hNonCausal[l];
      diffSq += hNonCausal[l] * hNonCausal[l];
    }
    const maxCompare = Math.max(hAlignedLen, filterLen);
    for (let l = 0; l < maxCompare; l++) {
      const hv = l < hAlignedLen ? hAligned[l] : 0.0;
      const wv = l < filterLen ? w[l] : 0.0;
      hNormSq += hv * hv;
      const d = hv - wv;
      diffSq += d * d;
    }
    const npmDb = clamp(10.0 * Math.log10((diffSq + 1e-12) / (hNormSq + 1e-12)), -45.0, 20.0);

    // 双讲期近端语音保真度（归一化同相相关性 %）
    let dotNS = 0.0, pS = 0.0, pEdt = 0.0;
    for (let i = DT_START; i < DT_END; i++) {
      dotNS += sNear[i] * eOut[i];
      pS += sNear[i] * sNear[i];
      pEdt += eOut[i] * eOut[i];
    }
    const nearPreservationPct = (pS > 1e-12 && pEdt > 1e-12)
      ? clamp((Math.max(0.0, dotNS) / Math.sqrt(pS * pEdt)) * 100.0, 0.0, 100.0)
      : 0.0;

    const dtFreezePct = clamp((frozenInDt / Math.max(1, DT_END - DT_START)) * 100.0, 0.0, 100.0);

    let diagCode = "healthy";
    if (pbfdafNoDiscard) {
      diagCode = "circular_aliasing";
    } else if (delayOffset < -8) {
      diagCode = "noncausal";
    } else if (effectiveClip >= 0.25) {
      diagCode = "nonlinear_clip";
    } else if (!dtdEnabled && erleDuringDtTrue < 12.0) {
      diagCode = "dt_diverge";
    } else if (filterLen < 48 || (delayOffset > 10 && filterLen < 72)) {
      diagCode = "under_modeled";
    } else if (mu > 1.05) {
      diagCode = "high_mu";
    }

    let globalPeak = 0.0;
    for (let i = 0; i < N_SAMPLES; i++) {
      const m = Math.max(Math.abs(xRefRaw[i]), Math.abs(sNear[i]), Math.abs(dMic[i]), Math.abs(eOut[i]));
      if (m > globalPeak) globalPeak = m;
    }
    const audioGain = globalPeak > 1e-9 ? (0.86 / globalPeak) : 1.0;

    return {
      params,
      signals: { farEnd: xRefRaw, nearEnd: sNear, mic: dMic, residual: eOut },
      audioGain,
      curves: { times, erleObs, erleTrueEcho, frameFrozenRatio },
      taps: { hNonCausal, hAligned, wHat: w, nonCausalLen },
      metrics: {
        erlePreDt,
        erleDuringDtTrue,
        erlePostDt,
        npmDb,
        nearPreservationPct,
        dtFreezePct,
        frozenRatioTotal: frozenTotal / N_SAMPLES,
        diagCode
      }
    };
  }

  // ---------- 3. 双语文案词典 ----------
  const COPY = {
    zh: {
      eyebrow: "第 6 章 · 声学回声消除交互实验室",
      title: "AEC 回声消除、双讲冻结与功放削波",
      subtitle: "16 kHz / 3.0 s 实时仿真：0.0～1.0 s 远端单讲收敛，1.0～2.1 s 双讲考验，2.1～3.0 s 恢复单讲。拖动参数并切换四路音频，直观比较线性收敛、双讲发散、削波触顶与非因果截断。",
      chapterLabel: "阅读第 6 章：声学回声消除 →",
      presetLabel: "教学预设",
      presetSep: "：",
      presets: [
        { id: "normal", label: "正常单讲 + 双讲冻结" },
        { id: "no_dtd", label: "关闭 DTD：双讲权重发散" },
        { id: "clip", label: "功放削波：ERLE 触顶失效" },
        { id: "noncausal", label: "参考延迟错位：非因果截断" },
        { id: "pbfdaf_wrap", label: "破坏演示：PBFDAF 忘记丢前半块" }
      ],
      algoLabel: "自适应算法",
      algoNlms: "NLMS（均匀步长）",
      algoIpnlms: "IPNLMS（稀疏比例加速）",
      muLabel: "步长 μ",
      lenLabel: "滤波器长度 L",
      lenUnit: "抽头",
      delayLabel: "参考对齐偏移",
      delayNeg: "-20 样本（参考滞后 / 非因果）",
      delayZero: "0 样本（精确因果对齐）",
      delayPos: "+20 样本（参考超前 / 尾部延后）",
      dtdLabel: "双讲检测冻结（DTD）",
      dtdOn: "开启冻结",
      dtdOff: "关闭冻结",
      clipLabel: "功放软削波（tanh 非线性）",
      pbfdafBugLabel: "PBFDAF 破坏开关（循环混叠）",
      pbfdafBugOn: "忘记丢前半块（开启污染）",
      pbfdafBugOff: "正常丢前半块（线性卷积）",
      audioSection: "音频 A/B 实时试听（同增益 16-bit WAV，切换保持播放进度）",
      tracks: [
        { id: "farEnd", label: "远端播放参考 x[n]" },
        { id: "nearEnd", label: "近端干净人声 s[n]" },
        { id: "mic", label: "麦克风混合拾音 d[n]" },
        { id: "residual", label: "消回声输出 e[n]" }
      ],
      audioTip: "提示：请先调低音量。对比「麦克风混合」与「AEC 输出残差」，在 1.0～2.1 s 双讲段重点留意近端清亮语音是否清晰保留。",
      metricPre: "双讲前稳态 ERLE",
      metricDtEcho: "双讲期真实回声抑制",
      metricPost: "双讲后恢复 ERLE",
      metricNpm: "路径失配度 NPM",
      metricNear: "双讲近端语音保真",
      metricFreeze: "双讲期 DTD 冻结率",
      hintPre: "越高回声越干净",
      hintDt: "越高双讲越稳健",
      hintPost: "越高恢复越彻底",
      hintNpm: "越负拟合越准",
      hintNear: "越近 100% 越保真",
      hintFreeze: "双讲期宜近 100%",
      chartErleTitle: "① ERLE 随时间收敛曲线（阴影区为 1.0～2.1 s 双讲期）",
      chartErleSub: "实线：观测 ERLE = 10 log10(E[d²]/E[e²])；虚线：真实回声分量抑制量（不含近端语音）；顶部浅橙条带为 DTD 触发冻结时段。",
      chartTapsTitle: "② 真实回声路径 h[ℓ] vs 估计抽头 ŵ[ℓ]",
      chartTapsSub: "翠绿杆为参考坐标系下的真实多径回声响应，蓝线为自适应滤波器最终估计抽头。左端浅红区（ℓ < 0）代表因果滤波器无法触及的非因果盲区。",
      tapEndPrefix: "滤波器终点 L=",
      chartWaveTitle: "③ 麦克风混合波形 d[n] vs 线性残差波形 e[n]",
      chartWaveSub: "上轨：麦克风拾取混合信号（远端回声 + 1.0～2.1 s 近端语音）；下轨：AEC 线性抵消后的输出残差。播放时红色竖线同步指示当前时刻。",
      legendObsErle: "观测 ERLE",
      legendTrueErle: "真实回声抑制",
      legendFreeze: "DTD 冻结",
      legendHTrue: "真实路径 h[ℓ]",
      legendWHat: "估计抽头 ŵ[ℓ]",
      legendNonCausal: "非因果盲区 (ℓ < 0)",
      axisTime: "时间 (s)",
      axisErle: "ERLE (dB)",
      axisTap: "抽头索引 ℓ（样本）",
      phase1: "远端单讲",
      phase2: "双讲期",
      phase3: "恢复单讲",
      waveMicTag: "麦克风混合 d[n]",
      waveResTag: "AEC 残差 e[n]",
      diag: {
        healthy: "状态正常：单讲阶段快速收敛至高 ERLE，双讲期 DTD 及时冻结权重，保住了近端清亮语音且双讲结束后无需漫长重收敛。",
        dt_diverge: "双讲发散：关闭 DTD 后，近端语音被自适应算法误当成误差去拟合，权重剧烈偏离真实路径，双讲期真实回声抑制崩塌且双讲结束后出现残余回声爆发。",
        nonlinear_clip: "功放非线性触顶：扬声器 tanh 软削顶产生了参考信号中不存在的奇次谐波，线性 FIR 滤波器再怎么调步长，ERLE 也会在低位触顶失效。",
        noncausal: "非因果截断：参考信号滞后 20 样本，真实直达回声主峰落入 ℓ < 0 的未来区。因果 FIR 滤波器只能拟合残余拖尾，主峰完全无法消除。",
        circular_aliasing: "PBFDAF 循环混叠污染：频域分块重叠保留法（Overlap-Save）若忘记丢弃受循环卷积污染的前半块，块尾部的信号会周期性折返混入块首（B=64 样本）。线性回声估计被循环折返破坏，ERLE 暴跌，试听输出会出现明显块边界杂音。",
        under_modeled: "滤波长度偏短：当前抽头数 L 未能覆盖真实回声路径的延迟尾部，未被建模的反射能量直接构成 ERLE 天花板。",
        high_mu: "步长偏激进：μ 接近上限虽可加快初期下降，但稳态失调增大且在噪声下更易抖动，建议调回 0.40～0.80 区间。"
      }
    },
    en: {
      eyebrow: "Chapter 6 · Acoustic Echo Cancellation Interactive Lab",
      title: "AEC Convergence, Double-Talk Freeze & Amplifier Clipping",
      subtitle: "16 kHz / 3.0 s real-time simulation: 0.0–1.0 s far-end single-talk, 1.0–2.1 s double-talk, 2.1–3.0 s recovery. Adjust parameters and A/B listen across four tracks.",
      chapterLabel: "Read Chapter 6: Acoustic Echo Cancellation →",
      presetLabel: "Teaching Presets",
      presetSep: ":",
      presets: [
        { id: "normal", label: "Single-Talk + DTD Freeze" },
        { id: "no_dtd", label: "DTD Off: Weight Divergence" },
        { id: "clip", label: "Amp Clipping: ERLE Ceiling" },
        { id: "noncausal", label: "Delay Offset: Non-Causal Cut" },
        { id: "pbfdaf_wrap", label: "Breakage: PBFDAF Circular Aliasing" }
      ],
      algoLabel: "Adaptive Algorithm",
      algoNlms: "NLMS (Uniform Step)",
      algoIpnlms: "IPNLMS (Proportionate)",
      muLabel: "Step Size μ",
      lenLabel: "Filter Length L",
      lenUnit: "taps",
      delayLabel: "Reference Alignment Offset",
      delayNeg: "-20 samples (Non-causal)",
      delayZero: "0 samples (Exact causal)",
      delayPos: "+20 samples (Ref leading)",
      dtdLabel: "Double-Talk Freeze (DTD)",
      dtdOn: "Freeze On",
      dtdOff: "Freeze Off",
      clipLabel: "Amplifier Soft Clipping (tanh)",
      pbfdafBugLabel: "PBFDAF Bug (Circular Aliasing)",
      pbfdafBugOn: "Skip Half-Block Discard (Corrupt)",
      pbfdafBugOff: "Discard Half-Block (Linear Conv)",
      audioSection: "Real-Time A/B Audio (Shared-Gain 16-bit WAV, Preserves Playback Time)",
      tracks: [
        { id: "farEnd", label: "Far-End Playback x[n]" },
        { id: "nearEnd", label: "Clean Near-End Voice s[n]" },
        { id: "mic", label: "Mic Mix (Echo+Voice) d[n]" },
        { id: "residual", label: "Echo-Cancelled Output e[n]" }
      ],
      audioTip: "Tip: lower your volume first. Switch between Mic Mix and AEC Residual during 1.0–2.1 s to hear near-end speech preservation.",
      metricPre: "Pre-DT Steady ERLE",
      metricDtEcho: "True Echo Supp. (DT)",
      metricPost: "Post-DT Recovery ERLE",
      metricNpm: "Misalignment NPM",
      metricNear: "Near-End Fidelity",
      metricFreeze: "DT Freeze Coverage",
      hintPre: "Higher = cleaner echo",
      hintDt: "Higher = stabler DT",
      hintPost: "Higher = full recovery",
      hintNpm: "More negative = better",
      hintNear: "Closer to 100% = better",
      hintFreeze: "Near 100% during DT",
      chartErleTitle: "1 / ERLE Convergence Over Time (Shaded: 1.0–2.1 s Double-Talk)",
      chartErleSub: "Solid: observed ERLE = 10 log10(E[d²]/E[e²]); dashed: true echo-component suppression; top amber bar marks active DTD freeze.",
      chartTapsTitle: "2 / True Echo Path h[ℓ] vs Estimated Filter Taps ŵ[ℓ]",
      chartTapsSub: "Teal stems show the aligned true multipath RIR; blue curve shows estimated taps. Left light-red shaded region (ℓ < 0) is the unreachable non-causal zone.",
      tapEndPrefix: "Filter end L=",
      chartWaveTitle: "3 / Microphone Mix d[n] vs Linear AEC Residual e[n]",
      chartWaveSub: "Top track: microphone capture (echo + near-end speech during 1.0–2.1 s); bottom track: linear AEC output residual.",
      legendObsErle: "Observed ERLE",
      legendTrueErle: "True Echo Supp.",
      legendFreeze: "DTD Freeze",
      legendHTrue: "True Path h[ℓ]",
      legendWHat: "Estimated ŵ[ℓ]",
      legendNonCausal: "Non-Causal (ℓ < 0)",
      axisTime: "Time (s)",
      axisErle: "ERLE (dB)",
      axisTap: "Tap Index ℓ (samples)",
      phase1: "Far-End Only",
      phase2: "Double-Talk",
      phase3: "Recovery",
      waveMicTag: "Mic Mix d[n]",
      waveResTag: "AEC Residual e[n]",
      diag: {
        healthy: "Healthy tracking: rapid convergence during single-talk, timely DTD weight freeze during double-talk preserving near-end speech, and instant recovery afterward.",
        dt_diverge: "Double-talk divergence: with DTD disabled, near-end speech corrupts the adaptive weights, collapsing echo suppression and causing bursts after double-talk.",
        nonlinear_clip: "Nonlinear clipping ceiling: speaker tanh saturation creates odd harmonics absent from the linear reference, capping linear FIR ERLE.",
        noncausal: "Non-causal truncation: a -20 sample reference lag pushes the direct echo peak into ℓ < 0, where a causal FIR filter cannot predict it.",
        circular_aliasing: "PBFDAF circular aliasing: forgetting to discard the circular-convolution half-block in overlap-save wraps block-tail samples back into the block start (B=64), collapsing ERLE and injecting audible block-rate artifacts.",
        under_modeled: "Insufficient filter length: L does not span the delayed reflection tail, leaving unmodeled echo energy as an ERLE ceiling.",
        high_mu: "Aggressive step size: high μ increases steady-state misadjustment and sensitivity to noise. Consider 0.40–0.80."
      }
    }
  };

  const PRESETS = {
    normal:      { algo: "ipnlms", mu: 0.65, filterLen: 64, dtdEnabled: true,  clipEnabled: false, clipStrength: 0.75, delayOffset: 0,   pbfdafNoDiscard: false },
    no_dtd:      { algo: "nlms",   mu: 0.85, filterLen: 64, dtdEnabled: false, clipEnabled: false, clipStrength: 0.75, delayOffset: 0,   pbfdafNoDiscard: false },
    clip:        { algo: "ipnlms", mu: 0.65, filterLen: 64, dtdEnabled: true,  clipEnabled: true,  clipStrength: 0.85, delayOffset: 0,   pbfdafNoDiscard: false },
    noncausal:   { algo: "ipnlms", mu: 0.65, filterLen: 64, dtdEnabled: true,  clipEnabled: false, clipStrength: 0.75, delayOffset: -20, pbfdafNoDiscard: false },
    pbfdaf_wrap: { algo: "ipnlms", mu: 0.65, filterLen: 64, dtdEnabled: true,  clipEnabled: false, clipStrength: 0.75, delayOffset: 0,   pbfdafNoDiscard: true  }
  };

  const PARAM_SCHEMA = {
    algo:      { type: "string",  default: "ipnlms", options: ["ipnlms", "nlms"] },
    mu:        { type: "number",  default: 0.65, min: 0.05, max: 1.20 },
    L:         { type: "number",  default: 64,   min: 32,   max: 128, integer: true },
    dtd:       { type: "boolean", default: true },
    clip:      { type: "number",  default: 0,    min: 0,    max: 1.00 },
    delay:     { type: "number",  default: 0,    min: -20,  max: 20,  integer: true },
    noDiscard: { type: "boolean", default: false }
  };

  // ---------- 4. 作用域化 CSS 注入 ----------
  function ensureStyles() {
    if (typeof document === "undefined") return;
    if (document.getElementById("masp-aec-lab-style")) return;
    const style = document.createElement("style");
    style.id = "masp-aec-lab-style";
    style.textContent = `
.masp-aec-lab {
  --bg: var(--lab-bg, #F6F4EF);
  --panel: var(--lab-panel, #FFFFFF);
  --soft: var(--lab-soft, #FAF8F3);
  --stone: var(--lab-stone, #EFEAE0);
  --ink: var(--lab-ink, #1C1E21);
  --muted: var(--lab-muted, #5A554D);
  --a: var(--lab-a, #1F5A92);
  --b: var(--lab-b, #B84A2E);
  --ok: var(--lab-ok, #237263);
  --line: var(--lab-line, #DDD7CB);
  --line-strong: var(--lab-line-strong, #C5BEB0);
  color: var(--ink);
  font: 15px/1.6 system-ui, -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
  box-sizing: border-box;
}
.masp-aec-lab.is-standalone { background: var(--bg); padding: 1rem; border-radius: 0.6rem; }
.masp-aec-lab *, .masp-aec-lab *::before, .masp-aec-lab *::after { box-sizing: border-box; }
.masp-aec-lab .aec-header { margin-bottom: 0.9rem; }
.masp-aec-lab .aec-eyebrow { margin: 0; font-size: 0.78rem; font-weight: 750; letter-spacing: 0.08em; text-transform: uppercase; color: var(--b); }
.masp-aec-lab .aec-title { margin: 0.25rem 0 0.35rem; font-size: clamp(1.25rem, 2.8vw, 1.65rem); line-height: 1.2; color: #14171A; letter-spacing: -0.02em; }
.masp-aec-lab .aec-sub { margin: 0; color: var(--muted); font-size: 0.9rem; }
.masp-aec-lab .aec-card {
  background: var(--panel);
  border: 1px solid var(--line);
  border-top: 2.5px solid #262A30;
  border-radius: 0.5rem;
  padding: 0.95rem 1.05rem;
  margin-bottom: 0.85rem;
  box-shadow: 0 4px 14px rgba(28, 30, 33, 0.04);
}
.masp-aec-lab .aec-presets { display: flex; flex-wrap: wrap; align-items: center; gap: 0.45rem; margin-bottom: 0.85rem; }
.masp-aec-lab .aec-preset-tag { font-size: 0.82rem; font-weight: 700; color: var(--muted); margin-right: 0.2rem; }
.masp-aec-lab button.aec-btn {
  min-height: 36px;
  padding: 0.35rem 0.75rem;
  border-radius: 0.38rem;
  border: 1px solid var(--line-strong);
  background: var(--soft);
  color: var(--ink);
  font: inherit;
  font-size: 0.86rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.14s ease;
}
.masp-aec-lab button.aec-btn:hover { border-color: var(--a); color: var(--a); }
.masp-aec-lab button.aec-btn[aria-pressed="true"] { background: var(--a); color: #FFFFFF; border-color: var(--a); font-weight: 700; }
.masp-aec-lab button.aec-btn.warn[aria-pressed="true"] { background: var(--b); border-color: var(--b); }
.masp-aec-lab .aec-ctrl-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(225px, 1fr));
  gap: 0.75rem 1rem;
  align-items: start;
}
.masp-aec-lab .aec-ctrl { display: flex; flex-direction: column; gap: 0.32rem; }
.masp-aec-lab .aec-ctrl-head { display: flex; justify-content: space-between; align-items: baseline; font-size: 0.84rem; font-weight: 650; color: #26292E; gap: 0.35rem; }
.masp-aec-lab .aec-ctrl-val { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; color: var(--a); font-weight: 700; white-space: nowrap; flex-shrink: 0; }
.masp-aec-lab input[type="range"] { width: 100%; accent-color: var(--a); cursor: pointer; margin: 0.15rem 0; }
.masp-aec-lab select {
  width: 100%;
  min-height: 36px;
  padding: 0.32rem 0.45rem;
  border-radius: 0.38rem;
  border: 1px solid var(--line-strong);
  background: var(--soft);
  color: var(--ink);
  font: inherit;
  font-size: 0.82rem;
}
.masp-aec-lab .aec-toggle-row { display: flex; gap: 0.45rem; flex-wrap: wrap; align-items: center; }
.masp-aec-lab .aec-check {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  padding: 0.32rem 0.65rem;
  border-radius: 0.38rem;
  background: var(--stone);
  border: 1px solid #D5CEC0;
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
  min-height: 36px;
}
.masp-aec-lab .aec-check input { width: 1rem; height: 1rem; accent-color: var(--b); margin: 0; }
.masp-aec-lab .aec-metrics {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(145px, 1fr));
  gap: 0.55rem;
  margin-bottom: 0.75rem;
}
.masp-aec-lab .aec-kpi { background: var(--soft); border: 1px solid var(--line); border-radius: 0.42rem; padding: 0.55rem 0.7rem; }
.masp-aec-lab .aec-kpi-label { font-size: 0.77rem; color: var(--muted); line-height: 1.3; }
.masp-aec-lab .aec-kpi-val { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; font-size: 1.15rem; font-weight: 750; color: var(--ink); margin-top: 0.12rem; }
.masp-aec-lab .aec-kpi-val.good { color: var(--ok); }
.masp-aec-lab .aec-kpi-val.warn { color: var(--b); }
.masp-aec-lab .aec-kpi-val.info { color: var(--a); }
.masp-aec-lab .aec-kpi-hint { font-size: 0.72rem; color: var(--muted); margin-top: 0.14rem; line-height: 1.25; }
.masp-aec-lab .aec-diag {
  padding: 0.62rem 0.85rem;
  border-radius: 0.4rem;
  background: #F4F6F4;
  border: 1px solid #D8E0DC;
  border-left: 3.5px solid var(--ok);
  font-size: 0.88rem;
  color: #22262A;
}
.masp-aec-lab .aec-diag.is-warn { background: #FDF6F3; border-color: #EBD5CC; border-left-color: var(--b); }
.masp-aec-lab .aec-audio-bar { display: flex; flex-wrap: wrap; gap: 0.45rem; margin-bottom: 0.6rem; }
.masp-aec-lab audio { width: 100%; display: block; height: 40px; }
.masp-aec-lab .aec-audio-tip { margin: 0.45rem 0 0; font-size: 0.82rem; color: var(--muted); }
.masp-aec-lab .aec-charts-two {
  display: grid;
  grid-template-columns: 1.15fr 0.85fr;
  gap: 0.85rem;
  margin-bottom: 0.85rem;
}
.masp-aec-lab .aec-charts-two > .aec-card { margin-bottom: 0; }
.masp-aec-lab .aec-chart-title { margin: 0 0 0.2rem; font-size: 0.96rem; font-weight: 720; color: #181B1F; }
.masp-aec-lab .aec-chart-sub { margin: 0 0 0.55rem; font-size: 0.81rem; color: var(--muted); line-height: 1.45; }
.masp-aec-lab .aec-canvas-wrap {
  width: 100%;
  background: var(--soft);
  border: 1px solid var(--line);
  border-radius: 0.42rem;
  padding: 0.35rem;
  overflow: hidden;
}
.masp-aec-lab canvas { display: block; width: 100%; }
@media (max-width: 860px) {
  .masp-aec-lab .aec-charts-two { grid-template-columns: 1fr; }
}
`;
    document.head.appendChild(style);
  }

  // ---------- 5. Canvas 绘图引擎 ----------
  function drawErleChart(canvas, sim, t, playheadSec) {
    const wrapW = canvas.parentElement ? Math.max(280, canvas.parentElement.clientWidth - 12) : 540;
    const targetH = 252;
    const { ctx, w, h } = setupHiDPICanvas(canvas, wrapW, targetH);
    const pad = { l: 46, r: 16, t: 46, b: 36 };
    const pw = w - pad.l - pad.r;
    const ph = h - pad.t - pad.b;

    ctx.fillStyle = "#FAF8F3";
    ctx.fillRect(0, 0, w, h);

    const yMin = -5;
    const yMax = 38;
    const xMap = (sec) => pad.l + (sec / DURATION_SEC) * pw;
    const yMap = (db) => pad.t + ph - ((clamp(db, yMin, yMax) - yMin) / (yMax - yMin)) * ph;

    const dtX0 = xMap(DT_START_SEC);
    const dtX1 = xMap(DT_END_SEC);
    ctx.fillStyle = "rgba(184, 74, 46, 0.10)";
    ctx.fillRect(dtX0, pad.t, dtX1 - dtX0, ph);

    ctx.strokeStyle = "#E4DFD4";
    ctx.lineWidth = 1;
    ctx.font = "11px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = "#5A554D";
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    for (let db = 0; db <= 35; db += 10) {
      const yy = yMap(db);
      ctx.beginPath();
      ctx.moveTo(pad.l, yy);
      ctx.lineTo(pad.l + pw, yy);
      ctx.stroke();
      ctx.fillText(String(db), pad.l - 6, yy);
    }
    ctx.strokeStyle = "#C5BEB0";
    ctx.beginPath();
    ctx.moveTo(pad.l, yMap(0));
    ctx.lineTo(pad.l + pw, yMap(0));
    ctx.stroke();

    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    for (let s = 0; s <= 3.0; s += 0.5) {
      const xx = xMap(s);
      ctx.strokeStyle = "#EAE5DB";
      ctx.beginPath();
      ctx.moveTo(xx, pad.t);
      ctx.lineTo(xx, pad.t + ph);
      ctx.stroke();
      ctx.fillStyle = "#5A554D";
      ctx.fillText(s.toFixed(1), xx, pad.t + ph + 5);
    }

    const { times, erleObs, erleTrueEcho, frameFrozenRatio } = sim.curves;
    for (let f = 0; f < times.length; f++) {
      if (frameFrozenRatio[f] > 0.35) {
        const x0 = xMap(Math.max(0, times[f] - 0.014));
        const x1 = xMap(Math.min(DURATION_SEC, times[f] + 0.014));
        ctx.fillStyle = "rgba(196, 123, 26, 0.84)";
        ctx.fillRect(x0, pad.t + 2, Math.max(2, x1 - x0), 5);
      }
    }

    ctx.save();
    ctx.setLineDash([4, 3]);
    ctx.strokeStyle = "rgba(184, 74, 46, 0.55)";
    ctx.beginPath();
    ctx.moveTo(dtX0, pad.t);
    ctx.lineTo(dtX0, pad.t + ph);
    ctx.moveTo(dtX1, pad.t);
    ctx.lineTo(dtX1, pad.t + ph);
    ctx.stroke();
    ctx.restore();

    ctx.save();
    ctx.setLineDash([5, 4]);
    ctx.strokeStyle = "#237263";
    ctx.lineWidth = 2.0;
    ctx.beginPath();
    for (let f = 0; f < times.length; f++) {
      const xx = xMap(times[f]);
      const yy = yMap(erleTrueEcho[f]);
      if (f === 0) ctx.moveTo(xx, yy);
      else ctx.lineTo(xx, yy);
    }
    ctx.stroke();
    ctx.restore();

    ctx.strokeStyle = "#1F5A92";
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    for (let f = 0; f < times.length; f++) {
      const xx = xMap(times[f]);
      const yy = yMap(erleObs[f]);
      if (f === 0) ctx.moveTo(xx, yy);
      else ctx.lineTo(xx, yy);
    }
    ctx.stroke();

    if (playheadSec > 0 && playheadSec < DURATION_SEC) {
      const px = xMap(playheadSec);
      ctx.strokeStyle = "#B84A2E";
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(px, pad.t);
      ctx.lineTo(px, pad.t + ph);
      ctx.stroke();
    }

    ctx.strokeStyle = "#C5BEB0";
    ctx.lineWidth = 1;
    ctx.strokeRect(pad.l, pad.t, pw, ph);

    // Phase labels placed in the dedicated top headroom strip above the plot box (never crossed by negative ERLE curves)
    const phaseY = pad.t - 11;
    ctx.font = "650 10.5px system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillStyle = "#5A554D";
    ctx.fillText(t.phase1, xMap(0.5), phaseY);
    const p2w = ctx.measureText(t.phase2).width + 10;
    ctx.fillStyle = "rgba(184, 74, 46, 0.12)";
    ctx.fillRect(xMap(1.55) - p2w * 0.5, phaseY - 8, p2w, 16);
    ctx.fillStyle = "#B84A2E";
    ctx.fillText(t.phase2, xMap(1.55), phaseY);
    ctx.fillStyle = "#5A554D";
    ctx.fillText(t.phase3, xMap(2.55), phaseY);

    ctx.font = "600 11px system-ui, sans-serif";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    let lx = pad.l;
    const ly = 13;
    ctx.strokeStyle = "#1F5A92";
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    ctx.moveTo(lx, ly);
    ctx.lineTo(lx + 16, ly);
    ctx.stroke();
    ctx.fillStyle = "#1C1E21";
    ctx.fillText(t.legendObsErle, lx + 20, ly);
    lx += ctx.measureText(t.legendObsErle).width + 32;

    ctx.save();
    ctx.setLineDash([4, 3]);
    ctx.strokeStyle = "#237263";
    ctx.lineWidth = 2.0;
    ctx.beginPath();
    ctx.moveTo(lx, ly);
    ctx.lineTo(lx + 16, ly);
    ctx.stroke();
    ctx.restore();
    ctx.fillText(t.legendTrueErle, lx + 20, ly);
    lx += ctx.measureText(t.legendTrueErle).width + 32;

    if (lx + 65 < w) {
      ctx.fillStyle = "rgba(196, 123, 26, 0.85)";
      ctx.fillRect(lx, ly - 3, 12, 6);
      ctx.fillStyle = "#1C1E21";
      ctx.fillText(t.legendFreeze, lx + 16, ly);
    }

    ctx.fillStyle = "#5A554D";
    ctx.font = "11px system-ui, sans-serif";
    ctx.textAlign = "right";
    ctx.textBaseline = "bottom";
    ctx.fillText(t.axisTime, pad.l + pw, h - 4);
    ctx.save();
    ctx.translate(12, pad.t + ph / 2);
    ctx.rotate(-Math.PI / 2);
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(t.axisErle, 0, 0);
    ctx.restore();
  }

  function drawTapsChart(canvas, sim, t) {
    const wrapW = canvas.parentElement ? Math.max(260, canvas.parentElement.clientWidth - 12) : 420;
    const targetH = 238;
    const { ctx, w, h } = setupHiDPICanvas(canvas, wrapW, targetH);
    const pad = { l: 42, r: 14, t: 30, b: 36 };
    const pw = w - pad.l - pad.r;
    const ph = h - pad.t - pad.b;

    ctx.fillStyle = "#FAF8F3";
    ctx.fillRect(0, 0, w, h);

    const { hNonCausal, hAligned, wHat, nonCausalLen } = sim.taps;
    const showNonCausal = sim.params.delayOffset < 0;
    const xMin = showNonCausal ? -nonCausalLen : 0;
    const xMax = Math.max(sim.params.filterLen, 72);

    let yPeak = 0.8;
    for (let i = 0; i < hNonCausal.length; i++) yPeak = Math.max(yPeak, Math.abs(hNonCausal[i]));
    for (let i = 0; i < Math.min(xMax, hAligned.length); i++) yPeak = Math.max(yPeak, Math.abs(hAligned[i]));
    for (let i = 0; i < wHat.length; i++) yPeak = Math.max(yPeak, Math.abs(wHat[i]));
    yPeak = Math.min(1.5, Math.max(0.8, yPeak * 1.15));

    const xMap = (idx) => pad.l + ((idx - xMin) / (xMax - xMin)) * pw;
    const yMap = (val) => pad.t + ph * 0.5 - (clamp(val, -yPeak, yPeak) / yPeak) * (ph * 0.46);

    if (showNonCausal) {
      const zeroX = xMap(0);
      ctx.fillStyle = "rgba(184, 74, 46, 0.11)";
      ctx.fillRect(pad.l, pad.t, zeroX - pad.l, ph);
      ctx.strokeStyle = "rgba(184, 74, 46, 0.65)";
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(zeroX, pad.t);
      ctx.lineTo(zeroX, pad.t + ph);
      ctx.stroke();
    }

    const lenX = xMap(sim.params.filterLen);
    if (sim.params.filterLen < xMax) {
      ctx.save();
      ctx.setLineDash([4, 3]);
      ctx.strokeStyle = "#8A8275";
      ctx.beginPath();
      ctx.moveTo(lenX, pad.t);
      ctx.lineTo(lenX, pad.t + ph);
      ctx.stroke();
      ctx.restore();
    }
    // Draw filter-end cutoff label at top of L line
    ctx.save();
    ctx.font = "650 10px system-ui, sans-serif";
    const endLbl = t.tapEndPrefix + sim.params.filterLen;
    const endW = ctx.measureText(endLbl).width + 8;
    const endH = 15;
    let endBoxX = lenX - endW * 0.5;
    if (endBoxX + endW > pad.l + pw - 2) endBoxX = Math.min(lenX - endW - 4, pad.l + pw - endW - 2);
    if (endBoxX < pad.l + 2) endBoxX = pad.l + 2;
    ctx.fillStyle = "rgba(250, 248, 243, 0.94)";
    ctx.strokeStyle = "#B8B0A2";
    ctx.lineWidth = 0.9;
    ctx.fillRect(endBoxX, pad.t + 4, endW, endH);
    ctx.strokeRect(endBoxX, pad.t + 4, endW, endH);
    ctx.fillStyle = "#4A463F";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(endLbl, endBoxX + endW * 0.5, pad.t + 4 + endH * 0.5 + 0.5);
    ctx.restore();

    ctx.strokeStyle = "#C5BEB0";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(pad.l, yMap(0));
    ctx.lineTo(pad.l + pw, yMap(0));
    ctx.stroke();

    ctx.font = "10.5px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = "#5A554D";
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    const yTicks = [-0.6, 0, 0.6];
    for (let k = 0; k < yTicks.length; k++) {
      if (Math.abs(yTicks[k]) <= yPeak) {
        ctx.fillText(yTicks[k].toFixed(1), pad.l - 5, yMap(yTicks[k]));
      }
    }

    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    const stepTick = xMax - xMin > 90 ? 20 : 16;
    for (let idx = Math.ceil(xMin / stepTick) * stepTick; idx <= xMax; idx += stepTick) {
      const xx = xMap(idx);
      ctx.strokeStyle = "#ECE7DD";
      ctx.beginPath();
      ctx.moveTo(xx, pad.t);
      ctx.lineTo(xx, pad.t + ph);
      ctx.stroke();
      ctx.fillStyle = "#5A554D";
      ctx.fillText(String(idx), xx, pad.t + ph + 5);
    }

    const y0 = yMap(0);
    if (showNonCausal) {
      ctx.strokeStyle = "#B84A2E";
      ctx.fillStyle = "#B84A2E";
      ctx.lineWidth = 1.6;
      for (let i = 0; i < nonCausalLen; i++) {
        const v = hNonCausal[i];
        if (Math.abs(v) < 0.004) continue;
        const xx = xMap(i - nonCausalLen);
        const yy = yMap(v);
        ctx.beginPath();
        ctx.moveTo(xx, y0);
        ctx.lineTo(xx, yy);
        ctx.stroke();
        ctx.beginPath();
        ctx.arc(xx, yy, 2.6, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    ctx.strokeStyle = "#237263";
    ctx.fillStyle = "#237263";
    ctx.lineWidth = 1.6;
    const hShow = Math.min(xMax, hAligned.length);
    for (let l = 0; l < hShow; l++) {
      const v = hAligned[l];
      if (Math.abs(v) < 0.004) continue;
      const xx = xMap(l);
      const yy = yMap(v);
      ctx.beginPath();
      ctx.moveTo(xx, y0);
      ctx.lineTo(xx, yy);
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(xx, yy, 2.3, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.strokeStyle = "#1F5A92";
    ctx.lineWidth = 1.9;
    ctx.beginPath();
    for (let l = 0; l < wHat.length; l++) {
      const xx = xMap(l);
      const yy = yMap(wHat[l]);
      if (l === 0) ctx.moveTo(xx, yy);
      else ctx.lineTo(xx, yy);
    }
    ctx.stroke();

    ctx.strokeStyle = "#C5BEB0";
    ctx.lineWidth = 1;
    ctx.strokeRect(pad.l, pad.t, pw, ph);

    ctx.font = "600 11px system-ui, sans-serif";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    let lx = pad.l;
    const ly = 14;
    ctx.fillStyle = "#237263";
    ctx.beginPath();
    ctx.arc(lx + 4, ly, 3.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#1C1E21";
    ctx.fillText(t.legendHTrue, lx + 12, ly);
    lx += ctx.measureText(t.legendHTrue).width + 22;

    ctx.strokeStyle = "#1F5A92";
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    ctx.moveTo(lx, ly);
    ctx.lineTo(lx + 14, ly);
    ctx.stroke();
    ctx.fillText(t.legendWHat, lx + 18, ly);
    lx += ctx.measureText(t.legendWHat).width + 24;

    if (showNonCausal && lx + 60 < w) {
      ctx.fillStyle = "rgba(184, 74, 46, 0.22)";
      ctx.fillRect(lx, ly - 5, 11, 10);
      ctx.fillStyle = "#B84A2E";
      ctx.fillText(t.legendNonCausal, lx + 15, ly);
    }

    ctx.fillStyle = "#5A554D";
    ctx.font = "11px system-ui, sans-serif";
    ctx.textAlign = "right";
    ctx.textBaseline = "bottom";
    ctx.fillText(t.axisTap, pad.l + pw, h - 4);
  }

  function drawWaveformChart(canvas, sim, t, playheadSec) {
    const wrapW = canvas.parentElement ? Math.max(280, canvas.parentElement.clientWidth - 12) : 820;
    const targetH = 190;
    const { ctx, w, h } = setupHiDPICanvas(canvas, wrapW, targetH);
    const pad = { l: 46, r: 16, t: 12, b: 28 };
    const pw = w - pad.l - pad.r;
    const ph = h - pad.t - pad.b;
    const gap = 12;
    const laneH = (ph - gap) * 0.5;

    ctx.fillStyle = "#FAF8F3";
    ctx.fillRect(0, 0, w, h);

    const xMap = (sec) => pad.l + (sec / DURATION_SEC) * pw;
    const dtX0 = xMap(DT_START_SEC);
    const dtX1 = xMap(DT_END_SEC);

    let peak = 0.2;
    const mic = sim.signals.mic;
    const res = sim.signals.residual;
    for (let i = 0; i < N_SAMPLES; i += 4) {
      const a = Math.abs(mic[i]);
      const b = Math.abs(res[i]);
      if (a > peak) peak = a;
      if (b > peak) peak = b;
    }
    peak *= 1.08;

    function drawLane(sig, topY, color, label) {
      ctx.fillStyle = "rgba(184, 74, 46, 0.09)";
      ctx.fillRect(dtX0, topY, dtX1 - dtX0, laneH);
      const midY = topY + laneH * 0.5;
      ctx.strokeStyle = "#E0DAD0";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(pad.l, midY);
      ctx.lineTo(pad.l + pw, midY);
      ctx.stroke();

      const cols = Math.max(1, Math.floor(pw));
      ctx.fillStyle = color;
      for (let col = 0; col < cols; col++) {
        const i0 = Math.floor((col / cols) * N_SAMPLES);
        const i1 = Math.max(i0 + 1, Math.floor(((col + 1) / cols) * N_SAMPLES));
        let lo = 0.0, hi = 0.0;
        for (let i = i0; i < i1; i++) {
          const v = sig[i];
          if (v < lo) lo = v;
          if (v > hi) hi = v;
        }
        const yTop = midY - (hi / peak) * (laneH * 0.46);
        const yBot = midY - (lo / peak) * (laneH * 0.46);
        ctx.fillRect(pad.l + col, yTop, 1.15, Math.max(1.0, yBot - yTop));
      }

      ctx.strokeStyle = "#C5BEB0";
      ctx.strokeRect(pad.l, topY, pw, laneH);
      ctx.fillStyle = "rgba(255, 255, 255, 0.88)";
      ctx.fillRect(pad.l + 6, topY + 5, 118, 17);
      ctx.fillStyle = color;
      ctx.font = "650 11px system-ui, sans-serif";
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      ctx.fillText(label, pad.l + 10, topY + 13.5);
    }

    drawLane(mic, pad.t, "#5A554D", t.waveMicTag);
    drawLane(res, pad.t + laneH + gap, "#1F5A92", t.waveResTag);

    if (playheadSec > 0 && playheadSec < DURATION_SEC) {
      const px = xMap(playheadSec);
      ctx.strokeStyle = "#B84A2E";
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(px, pad.t);
      ctx.lineTo(px, pad.t + ph);
      ctx.stroke();
    }

    ctx.font = "11px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = "#5A554D";
    ctx.textBaseline = "top";
    for (let s = 0; s <= 3.0; s += 0.5) {
      ctx.textAlign = Math.abs(s - DURATION_SEC) < 1e-6 ? "right" : "center";
      ctx.fillText(s.toFixed(1) + "s", xMap(s), pad.t + ph + 5);
    }
  }

  // ---------- 6. 标准挂载入口 window.MaspLabInit ----------
  function initAecLab(rootEl, opts) {
    if (!rootEl) return null;
    ensureStyles();
    const ui = getUI();
    const options = opts || {};

    let lang = "zh";
    if (options.lang === "en") lang = "en";
    else if (typeof ui.getLang === "function") lang = ui.getLang() === "en" ? "en" : "zh";
    else if (typeof location !== "undefined" && new URLSearchParams(location.search).get("lang") === "en") lang = "en";

    if (typeof ui.initEmbed === "function") {
      try { ui.initEmbed(LAB_ID); } catch (_) {}
    }

    const state = Object.assign({}, PRESETS.normal);
    if (typeof location !== "undefined") {
      const qs = new URLSearchParams(location.search);
      if (qs.get("algo") === "nlms" || qs.get("algo") === "ipnlms") state.algo = qs.get("algo");
      if (qs.has("mu")) state.mu = clamp(Number(qs.get("mu")), 0.05, 1.2);
      if (qs.has("L")) state.filterLen = Math.round(clamp(Number(qs.get("L")), 32, 128));
      if (qs.has("dtd")) state.dtdEnabled = qs.get("dtd") !== "0" && qs.get("dtd") !== "false";
      if (qs.has("clip")) {
        const c = Number(qs.get("clip"));
        if (Number.isFinite(c)) {
          state.clipEnabled = c > 0;
          if (c > 0) state.clipStrength = clamp(c, 0.1, 1.0);
        }
      }
      if (qs.has("delay")) state.delayOffset = Math.round(clamp(Number(qs.get("delay")), -20, 20));
      if (qs.has("noDiscard")) state.pbfdafNoDiscard = qs.get("noDiscard") === "1" || qs.get("noDiscard") === "true";
    }

    function detectPreset(st) {
      const ids = Object.keys(PRESETS);
      for (let i = 0; i < ids.length; i++) {
        const id = ids[i];
        const p = PRESETS[id];
        if (
          st.algo === p.algo &&
          Math.abs(st.mu - p.mu) < 1e-3 &&
          st.filterLen === p.filterLen &&
          st.dtdEnabled === p.dtdEnabled &&
          st.clipEnabled === p.clipEnabled &&
          (!st.clipEnabled || Math.abs(st.clipStrength - p.clipStrength) < 1e-3) &&
          st.delayOffset === p.delayOffset &&
          Boolean(st.pbfdafNoDiscard) === Boolean(p.pbfdafNoDiscard)
        ) {
          return id;
        }
      }
      return "";
    }

    let activeTrack = "residual";
    let activePreset = detectPreset(state);
    let currentSim = null;
    const blobUrls = {};
    const instanceId = LAB_ID + "-" + Math.random().toString(36).slice(2, 8);
    const useShell = Boolean(typeof ui.mountShell === "function" && options.useShell !== false);
    let bodyContainer = rootEl;

    function getCopy() {
      return COPY[lang] || COPY.zh;
    }

    function syncUrlState() {
      if (typeof history !== "undefined" && typeof location !== "undefined" && history.replaceState) {
        try {
          const url = new URL(location.href);
          url.searchParams.set("algo", state.algo);
          url.searchParams.set("mu", state.mu.toFixed(2));
          url.searchParams.set("L", String(state.filterLen));
          url.searchParams.set("dtd", state.dtdEnabled ? "1" : "0");
          url.searchParams.set("clip", state.clipEnabled ? state.clipStrength.toFixed(2) : "0");
          url.searchParams.set("delay", String(state.delayOffset));
          url.searchParams.set("noDiscard", state.pbfdafNoDiscard ? "1" : "0");
          history.replaceState(null, "", url.toString());
        } catch (_) {}
      }
    }

    if (useShell) {
      const shell = ui.mountShell(rootEl, {
        labId: LAB_ID,
        kickerZh: COPY.zh.eyebrow,
        kickerEn: COPY.en.eyebrow,
        titleZh: COPY.zh.title,
        titleEn: COPY.en.title,
        leadZh: COPY.zh.subtitle,
        leadEn: COPY.en.subtitle,
        chapterPage: "06_aec.html",
        chapterLabelZh: COPY.zh.chapterLabel,
        chapterLabelEn: COPY.en.chapterLabel,
        onLangChange: function (newLang) {
          lang = newLang === "en" ? "en" : "zh";
          mountBodyDom();
          recompute(true);
        },
        onCopyLink: function (btn) {
          syncUrlState();
          if (typeof ui.copyShareLink === "function") {
            ui.copyShareLink(btn, {
              algo: state.algo,
              mu: state.mu,
              L: state.filterLen,
              dtd: state.dtdEnabled,
              clip: state.clipEnabled ? state.clipStrength : 0,
              delay: state.delayOffset,
              noDiscard: Boolean(state.pbfdafNoDiscard)
            }, PARAM_SCHEMA);
          }
        }
      });
      bodyContainer = shell.body;
    }

    let labRoot, elAlgo, elMu, elLen, elDelay, elDtd, elDtdText, elClip, elClipStr, elPbfdafBug, elPbfdafBugText, elAudio, cvErle, cvTaps, cvWave;
    let rafId = 0;

    function q(sel) { return labRoot.querySelector(sel); }
    function qAll(sel) { return Array.from(labRoot.querySelectorAll(sel)); }

    function revokeAllBlobs() {
      if (typeof URL === "undefined" || typeof URL.revokeObjectURL !== "function") return;
      Object.keys(blobUrls).forEach((k) => {
        if (blobUrls[k]) {
          URL.revokeObjectURL(blobUrls[k]);
          delete blobUrls[k];
        }
      });
    }

    function loadTrack(trackKey, seekSec, autoPlay) {
      activeTrack = trackKey;
      qAll("[data-track]").forEach((btn) => {
        btn.setAttribute("aria-pressed", btn.dataset.track === activeTrack ? "true" : "false");
      });
      const url = blobUrls[activeTrack];
      if (!url || !elAudio) return;
      elAudio.src = url;
      const onMeta = () => {
        elAudio.removeEventListener("loadedmetadata", onMeta);
        if (seekSec > 0 && Number.isFinite(elAudio.duration)) {
          elAudio.currentTime = Math.min(seekSec, Math.max(0, elAudio.duration - 0.05));
        }
        if (autoPlay) elAudio.play().catch(() => {});
      };
      elAudio.addEventListener("loadedmetadata", onMeta);
      elAudio.load();
    }

    function rebuildAudioBlobs(preservePlayback) {
      if (!currentSim || !elAudio || typeof Blob === "undefined" || typeof URL === "undefined") return;
      const wasPlaying = preservePlayback && !elAudio.paused;
      const prevTime = preservePlayback ? elAudio.currentTime : 0;
      revokeAllBlobs();
      ["farEnd", "nearEnd", "mic", "residual"].forEach((key) => {
        const bytes = encodeWav16(currentSim.signals[key], FS, currentSim.audioGain);
        const blob = new Blob([bytes], { type: "audio/wav" });
        blobUrls[key] = URL.createObjectURL(blob);
      });
      loadTrack(activeTrack, prevTime, wasPlaying);
    }

    function syncControlsFromState() {
      const t = getCopy();
      elAlgo.value = state.algo;
      elMu.value = state.mu.toFixed(2);
      q('[data-out="mu"]').textContent = state.mu.toFixed(2);
      elLen.value = String(state.filterLen);
      q('[data-out="filterLen"]').textContent = state.filterLen + " " + t.lenUnit + " (" + ((state.filterLen / FS) * 1000).toFixed(1) + " ms)";
      elDelay.value = String(state.delayOffset);
      elDtd.checked = state.dtdEnabled;
      elDtdText.textContent = state.dtdEnabled ? t.dtdOn : t.dtdOff;
      elClip.checked = state.clipEnabled;
      elClipStr.value = state.clipStrength.toFixed(2);
      elClipStr.disabled = !state.clipEnabled;
      q('[data-out="clipStrength"]').textContent = state.clipEnabled ? (Math.round(state.clipStrength * 100) + "%") : (lang === "en" ? "Off" : "关闭");
      if (elPbfdafBug) {
        elPbfdafBug.checked = Boolean(state.pbfdafNoDiscard);
        elPbfdafBugText.textContent = state.pbfdafNoDiscard ? t.pbfdafBugOn : t.pbfdafBugOff;
      }
    }

    function updatePresetHighlight() {
      qAll("[data-preset]").forEach((btn) => {
        btn.setAttribute("aria-pressed", btn.dataset.preset === activePreset ? "true" : "false");
      });
    }

    function renderMetricsAndCharts() {
      if (!currentSim || !labRoot) return;
      const t = getCopy();
      const m = currentSim.metrics;
      const setKpi = (key, text, cls) => {
        const el = q('[data-kpi="' + key + '"]');
        el.textContent = text;
        el.className = "aec-kpi-val" + (cls ? (" " + cls) : "");
      };
      setKpi("pre", m.erlePreDt.toFixed(1) + " dB", m.erlePreDt >= 18 ? "good" : (m.erlePreDt < 10 ? "warn" : "info"));
      setKpi("dt", m.erleDuringDtTrue.toFixed(1) + " dB", m.erleDuringDtTrue >= 16 ? "good" : (m.erleDuringDtTrue < 10 ? "warn" : "info"));
      setKpi("post", m.erlePostDt.toFixed(1) + " dB", m.erlePostDt >= 18 ? "good" : (m.erlePostDt < 10 ? "warn" : "info"));
      setKpi("npm", m.npmDb.toFixed(1) + " dB", m.npmDb <= -12 ? "good" : (m.npmDb > -5 ? "warn" : "info"));
      setKpi("near", m.nearPreservationPct.toFixed(1) + "%", m.nearPreservationPct >= 88 ? "good" : (m.nearPreservationPct < 70 ? "warn" : "info"));
      setKpi("freeze", m.dtFreezePct.toFixed(0) + "%", state.dtdEnabled ? "info" : "warn");

      const diagEl = q("[data-diag]");
      diagEl.textContent = t.diag[m.diagCode] || t.diag.healthy;
      diagEl.classList.toggle("is-warn", m.diagCode !== "healthy");

      const playSec = elAudio ? elAudio.currentTime : 0;
      drawErleChart(cvErle, currentSim, t, playSec);
      drawTapsChart(cvTaps, currentSim, t);
      drawWaveformChart(cvWave, currentSim, t, playSec);
    }

    function notifyEmbedHeight() {
      if (typeof ui.notifyHeight === "function") {
        try { ui.notifyHeight(true); return; } catch (_) {}
      }
      if (typeof window !== "undefined" && window.parent && window.parent !== window) {
        try {
          const h = Math.ceil(rootEl.getBoundingClientRect().height);
          window.parent.postMessage({ type: "masp:lab:resize", labId: LAB_ID, height: h }, "*");
        } catch (_) {}
      }
    }

    function recompute(preserveAudio) {
      syncControlsFromState();
      currentSim = runAecSimulation(state);
      renderMetricsAndCharts();
      rebuildAudioBlobs(preserveAudio);
      syncUrlState();
      notifyEmbedHeight();
    }

    function tickPlayhead() {
      if (!elAudio || elAudio.paused || elAudio.ended) {
        rafId = 0;
        return;
      }
      if (currentSim) {
        const t = getCopy();
        drawErleChart(cvErle, currentSim, t, elAudio.currentTime);
        drawWaveformChart(cvWave, currentSim, t, elAudio.currentTime);
      }
      rafId = global.requestAnimationFrame(tickPlayhead);
    }

    function mountBodyDom() {
      const t = getCopy();
      const headerHtml = useShell ? "" : `
        <header class="aec-header">
          <p class="aec-eyebrow">${escHtml(t.eyebrow)}</p>
          <h2 class="aec-title">${escHtml(t.title)}</h2>
          <p class="aec-sub">${escHtml(t.subtitle)}</p>
        </header>
      `;

      bodyContainer.innerHTML = `
        <div class="masp-aec-lab${useShell ? "" : " is-standalone"}" data-lab-id="${escHtml(LAB_ID)}">
          ${headerHtml}
          <section class="aec-card">
            <div class="aec-presets" role="group" aria-label="${escHtml(t.presetLabel)}">
              <span class="aec-preset-tag">${escHtml(t.presetLabel + t.presetSep)}</span>
              ${t.presets.map((p) => `<button type="button" class="aec-btn${p.id !== "normal" ? " warn" : ""}" data-preset="${escHtml(p.id)}" aria-pressed="${p.id === activePreset ? "true" : "false"}">${escHtml(p.label)}</button>`).join("")}
            </div>

            <div class="aec-ctrl-grid">
              <div class="aec-ctrl">
                <div class="aec-ctrl-head"><span>${escHtml(t.algoLabel)}</span></div>
                <select data-ctrl="algo" aria-label="${escHtml(t.algoLabel)}">
                  <option value="ipnlms">${escHtml(t.algoIpnlms)}</option>
                  <option value="nlms">${escHtml(t.algoNlms)}</option>
                </select>
              </div>

              <div class="aec-ctrl">
                <div class="aec-ctrl-head">
                  <span>${escHtml(t.muLabel)}</span>
                  <output class="aec-ctrl-val" data-out="mu"></output>
                </div>
                <input type="range" data-ctrl="mu" min="0.05" max="1.20" step="0.05">
              </div>

              <div class="aec-ctrl">
                <div class="aec-ctrl-head">
                  <span>${escHtml(t.lenLabel)}</span>
                  <output class="aec-ctrl-val" data-out="filterLen"></output>
                </div>
                <input type="range" data-ctrl="filterLen" min="32" max="128" step="8">
              </div>

              <div class="aec-ctrl">
                <div class="aec-ctrl-head"><span>${escHtml(t.delayLabel)}</span></div>
                <select data-ctrl="delayOffset" aria-label="${escHtml(t.delayLabel)}">
                  <option value="0">${escHtml(t.delayZero)}</option>
                  <option value="-20">${escHtml(t.delayNeg)}</option>
                  <option value="20">${escHtml(t.delayPos)}</option>
                </select>
              </div>

              <div class="aec-ctrl">
                <div class="aec-ctrl-head"><span>${escHtml(t.dtdLabel)}</span></div>
                <div class="aec-toggle-row">
                  <label class="aec-check">
                    <input type="checkbox" data-ctrl="dtdEnabled">
                    <span data-dtd-text></span>
                  </label>
                </div>
              </div>

              <div class="aec-ctrl">
                <div class="aec-ctrl-head">
                  <span>${escHtml(t.clipLabel)}</span>
                  <output class="aec-ctrl-val" data-out="clipStrength"></output>
                </div>
                <div class="aec-toggle-row">
                  <label class="aec-check">
                    <input type="checkbox" data-ctrl="clipEnabled">
                    <span>tanh</span>
                  </label>
                  <input type="range" data-ctrl="clipStrength" min="0.10" max="1.00" step="0.05" style="flex:1;min-width:110px;">
                </div>
              </div>

              <div class="aec-ctrl" style="grid-column:1 / -1;">
                <div class="aec-ctrl-head"><span>${escHtml(t.pbfdafBugLabel)}</span></div>
                <div class="aec-toggle-row">
                  <label class="aec-check">
                    <input type="checkbox" data-ctrl="pbfdafNoDiscard">
                    <span data-pbfdaf-text></span>
                  </label>
                </div>
              </div>
            </div>
          </section>

          <section class="aec-card">
            <div class="aec-metrics">
              <div class="aec-kpi"><div class="aec-kpi-label">${escHtml(t.metricPre)}</div><div class="aec-kpi-val" data-kpi="pre">—</div><div class="aec-kpi-hint">${escHtml(t.hintPre)}</div></div>
              <div class="aec-kpi"><div class="aec-kpi-label">${escHtml(t.metricDtEcho)}</div><div class="aec-kpi-val" data-kpi="dt">—</div><div class="aec-kpi-hint">${escHtml(t.hintDt)}</div></div>
              <div class="aec-kpi"><div class="aec-kpi-label">${escHtml(t.metricPost)}</div><div class="aec-kpi-val" data-kpi="post">—</div><div class="aec-kpi-hint">${escHtml(t.hintPost)}</div></div>
              <div class="aec-kpi"><div class="aec-kpi-label">${escHtml(t.metricNpm)}</div><div class="aec-kpi-val" data-kpi="npm">—</div><div class="aec-kpi-hint">${escHtml(t.hintNpm)}</div></div>
              <div class="aec-kpi"><div class="aec-kpi-label">${escHtml(t.metricNear)}</div><div class="aec-kpi-val" data-kpi="near">—</div><div class="aec-kpi-hint">${escHtml(t.hintNear)}</div></div>
              <div class="aec-kpi"><div class="aec-kpi-label">${escHtml(t.metricFreeze)}</div><div class="aec-kpi-val" data-kpi="freeze">—</div><div class="aec-kpi-hint">${escHtml(t.hintFreeze)}</div></div>
            </div>
            <div class="aec-diag" data-diag></div>
          </section>

          <section class="aec-card">
            <h3 class="aec-chart-title">${escHtml(t.audioSection)}</h3>
            <div class="aec-audio-bar" role="group" aria-label="${escHtml(t.audioSection)}">
              ${t.tracks.map((tr) => `<button type="button" class="aec-btn" data-track="${escHtml(tr.id)}" aria-pressed="${tr.id === activeTrack ? "true" : "false"}">${escHtml(tr.label)}</button>`).join("")}
            </div>
            <audio controls preload="auto" data-audio></audio>
            <p class="aec-audio-tip">${escHtml(t.audioTip)}</p>
          </section>

          <div class="aec-charts-two">
            <section class="aec-card">
              <h3 class="aec-chart-title">${escHtml(t.chartErleTitle)}</h3>
              <p class="aec-chart-sub">${escHtml(t.chartErleSub)}</p>
              <div class="aec-canvas-wrap"><canvas data-canvas="erle"></canvas></div>
            </section>
            <section class="aec-card">
              <h3 class="aec-chart-title">${escHtml(t.chartTapsTitle)}</h3>
              <p class="aec-chart-sub">${escHtml(t.chartTapsSub)}</p>
              <div class="aec-canvas-wrap"><canvas data-canvas="taps"></canvas></div>
            </section>
          </div>

          <section class="aec-card">
            <h3 class="aec-chart-title">${escHtml(t.chartWaveTitle)}</h3>
            <p class="aec-chart-sub">${escHtml(t.chartWaveSub)}</p>
            <div class="aec-canvas-wrap"><canvas data-canvas="wave"></canvas></div>
          </section>
        </div>
      `;

      labRoot = bodyContainer.querySelector(".masp-aec-lab");
      elAlgo = q('[data-ctrl="algo"]');
      elMu = q('[data-ctrl="mu"]');
      elLen = q('[data-ctrl="filterLen"]');
      elDelay = q('[data-ctrl="delayOffset"]');
      elDtd = q('[data-ctrl="dtdEnabled"]');
      elDtdText = q("[data-dtd-text]");
      elClip = q('[data-ctrl="clipEnabled"]');
      elClipStr = q('[data-ctrl="clipStrength"]');
      elPbfdafBug = q('[data-ctrl="pbfdafNoDiscard"]');
      elPbfdafBugText = q("[data-pbfdaf-text]");
      elAudio = q("[data-audio]");
      cvErle = q('[data-canvas="erle"]');
      cvTaps = q('[data-canvas="taps"]');
      cvWave = q('[data-canvas="wave"]');

      qAll("[data-preset]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const pid = btn.dataset.preset;
          if (!PRESETS[pid]) return;
          Object.assign(state, PRESETS[pid]);
          activePreset = pid;
          updatePresetHighlight();
          recompute(true);
        });
      });

      const onManualEdit = () => {
        activePreset = "";
        updatePresetHighlight();
        recompute(true);
      };
      elAlgo.addEventListener("change", () => { state.algo = elAlgo.value; onManualEdit(); });
      elMu.addEventListener("input", () => { state.mu = Number(elMu.value); onManualEdit(); });
      elLen.addEventListener("input", () => { state.filterLen = Number(elLen.value); onManualEdit(); });
      elDelay.addEventListener("change", () => { state.delayOffset = Number(elDelay.value); onManualEdit(); });
      elDtd.addEventListener("change", () => { state.dtdEnabled = elDtd.checked; onManualEdit(); });
      elClip.addEventListener("change", () => { state.clipEnabled = elClip.checked; onManualEdit(); });
      elClipStr.addEventListener("input", () => { state.clipStrength = Number(elClipStr.value); onManualEdit(); });
      if (elPbfdafBug) {
        elPbfdafBug.addEventListener("change", () => { state.pbfdafNoDiscard = elPbfdafBug.checked; onManualEdit(); });
      }

      qAll("[data-track]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const key = btn.dataset.track;
          const wasPlaying = !elAudio.paused;
          const curSec = elAudio.currentTime || 0;
          loadTrack(key, curSec, wasPlaying);
        });
      });

      elAudio.addEventListener("play", () => {
        if (typeof window !== "undefined") {
          try {
            window.dispatchEvent(new CustomEvent("masp-audio-play", { detail: { sourceId: instanceId, labId: LAB_ID } }));
            if (window.parent && window.parent !== window) {
              window.parent.postMessage({ type: "masp:audio:play", labId: LAB_ID }, "*");
            }
          } catch (_) {}
        }
        if (!rafId && typeof global.requestAnimationFrame === "function") {
          rafId = global.requestAnimationFrame(tickPlayhead);
        }
      });

      elAudio.addEventListener("pause", () => {
        if (rafId && typeof global.cancelAnimationFrame === "function") {
          global.cancelAnimationFrame(rafId);
          rafId = 0;
        }
      });

      elAudio.addEventListener("seeked", () => {
        if (currentSim) {
          const curT = getCopy();
          drawErleChart(cvErle, currentSim, curT, elAudio.currentTime);
          drawWaveformChart(cvWave, currentSim, curT, elAudio.currentTime);
        }
      });
    }

    const onExternalAudio = (ev) => {
      const data = ev && (ev.detail || ev.data);
      if (!data || !elAudio) return;
      const isPlayEvt = data.type === "masp:audio:play" || data.type === "masp-audio-play" || data.type === "lab-audio-play" || ev.type === "masp-audio-play";
      const isPauseEvt = data.type === "masp:audio:pause" || data.type === "masp-audio-pause";
      if (isPauseEvt || (isPlayEvt && data.sourceId !== instanceId && data.labId !== LAB_ID)) {
        if (!elAudio.paused) elAudio.pause();
      }
    };
    if (typeof window !== "undefined") {
      window.addEventListener("message", onExternalAudio);
      window.addEventListener("masp-audio-play", onExternalAudio);
    }

    let resizeTimer = null;
    const onResize = () => {
      if (resizeTimer) clearTimeout(resizeTimer);
      resizeTimer = setTimeout(() => {
        if (currentSim) renderMetricsAndCharts();
        notifyEmbedHeight();
      }, 60);
    };
    let ro = null;
    if (typeof ResizeObserver !== "undefined") {
      ro = new ResizeObserver(onResize);
      ro.observe(rootEl);
    } else if (typeof window !== "undefined") {
      window.addEventListener("resize", onResize);
    }

    mountBodyDom();
    recompute(false);

    return {
      id: LAB_ID,
      recompute: () => recompute(false),
      destroy: () => {
        revokeAllBlobs();
        if (rafId && typeof global.cancelAnimationFrame === "function") global.cancelAnimationFrame(rafId);
        if (ro) ro.disconnect();
        if (typeof window !== "undefined") {
          window.removeEventListener("message", onExternalAudio);
          window.removeEventListener("masp-audio-play", onExternalAudio);
          window.removeEventListener("resize", onResize);
        }
      }
    };
  }

  // 自动挂载独立 HTML 宿主（兼容 build_labs.py 生成的 <div id="lab-root" data-lab-id="aec">）
  function autoMount() {
    if (typeof document === "undefined") return;
    const el = document.getElementById("lab-root");
    if (!el || el.dataset.maspMounted === "1") return;
    if (el.dataset.labId && el.dataset.labId !== LAB_ID) return;
    el.dataset.maspMounted = "1";
    initAecLab(el, {});
  }
  if (typeof document !== "undefined") {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", autoMount);
    else autoMount();
  }

  if (typeof global !== "undefined") {
    global.MaspLabInit = initAecLab;
    global.MaspAecLab = { init: initAecLab, runSimulation: runAecSimulation, PRESETS, FS, N_SAMPLES };
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = { init: initAecLab, MaspLabInit: initAecLab, runSimulation: runAecSimulation, PRESETS, FS, N_SAMPLES };
  }
})(typeof window !== "undefined" ? window : globalThis);
