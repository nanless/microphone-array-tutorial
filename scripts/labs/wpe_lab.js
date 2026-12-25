/*
 * scripts/labs/wpe_lab.js
 * 第 7 章 · WPE 盲去混响与保护间隔 Δ 交互声学实验室
 * 依赖约定：无缝适配 window.LabDSP 与 window.LabUI（含 mountShell / initEmbed / postMessage 互斥协议），
 * 同时内置零依赖纯 JS STFT-WPE 算法核与 UI 回退实现，既可经 build_labs.py 独立打包也可通过 window.MaspLabInit(rootEl, opts) 挂载。
 */
(function (global) {
  "use strict";

  const LAB_ID = "wpe";
  const FS = 16000;
  const DURATION_SEC = 2.5;
  const N_SAMPLES = Math.round(FS * DURATION_SEC); // 40000
  const N_FFT = 512; // 32 ms
  const HOP = 128;   // 8 ms (75% overlap)
  const N_BINS = (N_FFT >> 1) + 1; // 257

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

  // 内置原地 Radix-2 复数 FFT
  function fftRadix2(re, im, inverse) {
    const n = re.length;
    for (let i = 1, j = 0; i < n; i++) {
      let bit = n >> 1;
      for (; j & bit; bit >>= 1) j ^= bit;
      j ^= bit;
      if (i < j) {
        const tr = re[i]; re[i] = re[j]; re[j] = tr;
        const ti = im[i]; im[i] = im[j]; im[j] = ti;
      }
    }
    const sign = inverse ? 1.0 : -1.0;
    for (let len = 2; len <= n; len <<= 1) {
      const half = len >> 1;
      const angle = sign * 2.0 * Math.PI / len;
      const wLenRe = Math.cos(angle);
      const wLenIm = Math.sin(angle);
      for (let i = 0; i < n; i += len) {
        let wRe = 1.0;
        let wIm = 0.0;
        for (let j = 0; j < half; j++) {
          const uRe = re[i + j];
          const uIm = im[i + j];
          const vRe = re[i + j + half] * wRe - im[i + j + half] * wIm;
          const vIm = re[i + j + half] * wIm + im[i + j + half] * wRe;
          re[i + j] = uRe + vRe;
          im[i + j] = uIm + vIm;
          re[i + j + half] = uRe - vRe;
          im[i + j + half] = uIm - vIm;
          const nextRe = wRe * wLenRe - wIm * wLenIm;
          wIm = wRe * wLenIm + wIm * wLenRe;
          wRe = nextRe;
        }
      }
    }
    if (inverse) {
      const invN = 1.0 / n;
      for (let i = 0; i < n; i++) {
        re[i] *= invN;
        im[i] *= invN;
      }
    }
  }

  function fastConvolve(signal, kernel) {
    const nSig = signal.length;
    const nKer = kernel.length;
    let nFft = 1;
    while (nFft < nSig + nKer - 1) nFft <<= 1;
    const sRe = new Float64Array(nFft);
    const sIm = new Float64Array(nFft);
    const kRe = new Float64Array(nFft);
    const kIm = new Float64Array(nFft);
    sRe.set(signal);
    kRe.set(kernel);
    fftRadix2(sRe, sIm, false);
    fftRadix2(kRe, kIm, false);
    for (let i = 0; i < nFft; i++) {
      const a = sRe[i], b = sIm[i], c = kRe[i], d = kIm[i];
      sRe[i] = a * c - b * d;
      sIm[i] = a * d + b * c;
    }
    fftRadix2(sRe, sIm, true);
    const out = new Float64Array(nSig);
    for (let i = 0; i < nSig; i++) out[i] = sRe[i];
    return out;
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
    const w = Math.max(220, Math.round(cssWidth));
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

  // ---------- 2. STFT / ISTFT（周期 Hann 窗 + 精确 WOLA 重构） ----------
  const HANN_WIN = (function () {
    const w = new Float64Array(N_FFT);
    for (let n = 0; n < N_FFT; n++) {
      w[n] = 0.5 * (1.0 - Math.cos((2.0 * Math.PI * n) / N_FFT));
    }
    return w;
  })();

  function computeStft(signal) {
    const nFrames = Math.floor((signal.length - N_FFT) / HOP) + 1;
    const re = new Float64Array(N_BINS * nFrames);
    const im = new Float64Array(N_BINS * nFrames);
    const bufRe = new Float64Array(N_FFT);
    const bufIm = new Float64Array(N_FFT);
    for (let t = 0; t < nFrames; t++) {
      const off = t * HOP;
      for (let n = 0; n < N_FFT; n++) {
        bufRe[n] = signal[off + n] * HANN_WIN[n];
        bufIm[n] = 0.0;
      }
      fftRadix2(bufRe, bufIm, false);
      for (let f = 0; f < N_BINS; f++) {
        const idx = f * nFrames + t;
        re[idx] = bufRe[f];
        im[idx] = bufIm[f];
      }
    }
    return { re, im, nFrames, nBins: N_BINS };
  }

  function computeIstft(specRe, specIm, nFrames, outLen) {
    const out = new Float64Array(outLen);
    const norm = new Float64Array(outLen);
    const bufRe = new Float64Array(N_FFT);
    const bufIm = new Float64Array(N_FFT);
    for (let t = 0; t < nFrames; t++) {
      bufRe[0] = specRe[t];
      bufIm[0] = 0.0;
      const nyqIdx = (N_BINS - 1) * nFrames + t;
      bufRe[N_FFT >> 1] = specRe[nyqIdx];
      bufIm[N_FFT >> 1] = 0.0;
      for (let f = 1; f < (N_FFT >> 1); f++) {
        const idx = f * nFrames + t;
        const r = specRe[idx];
        const im = specIm[idx];
        bufRe[f] = r;
        bufIm[f] = im;
        bufRe[N_FFT - f] = r;
        bufIm[N_FFT - f] = -im;
      }
      fftRadix2(bufRe, bufIm, true);
      const off = t * HOP;
      for (let n = 0; n < N_FFT; n++) {
        const idx = off + n;
        if (idx < outLen) {
          const w = HANN_WIN[n];
          out[idx] += bufRe[n] * w;
          norm[idx] += w * w;
        }
      }
    }
    for (let i = 0; i < outLen; i++) {
      if (norm[i] > 1e-8) out[i] /= norm[i];
    }
    return out;
  }

  // ---------- 3. 多共振峰音节干声与物理递归多径 RIR ----------
  const SYLLABLES = [
    { t0: 0.08, dur: 0.16, f0: 155, f1: 730, f2: 1180, f3: 2520 },
    { t0: 0.48, dur: 0.16, f0: 192, f1: 350, f2: 2240, f3: 2960 },
    { t0: 0.88, dur: 0.17, f0: 168, f1: 540, f2: 940,  f3: 2450 },
    { t0: 1.28, dur: 0.16, f0: 212, f1: 520, f2: 1860, f3: 2680 },
    { t0: 1.68, dur: 0.17, f0: 148, f1: 370, f2: 900,  f3: 2360 },
    { t0: 2.06, dur: 0.16, f0: 184, f1: 690, f2: 1260, f3: 2600 }
  ];

  const DRY_ASSETS = (function () {
    const dry = new Float64Array(N_SAMPLES);
    const rng = createPRNG(7001);

    for (let s = 0; s < SYLLABLES.length; s++) {
      const syl = SYLLABLES[s];
      const i0 = Math.max(0, Math.floor(syl.t0 * FS));
      const len = Math.min(N_SAMPLES - i0, Math.floor(syl.dur * FS));
      const exc = new Float64Array(len);
      let phase = 0.0;
      for (let i = 0; i < len; i++) {
        const u = i / FS;
        const att = Math.min(1.0, u / 0.014);
        const rel = Math.min(1.0, (syl.dur - u) / 0.020);
        const env = Math.sin(0.5 * Math.PI * Math.min(att, rel));
        const f0 = syl.f0 * (1.0 + 0.09 * Math.sin(2.0 * Math.PI * 4.2 * u));
        phase += f0 / FS;
        if (phase >= 1.0) phase -= 1.0;
        const glottal = (phase < 0.07) ? (1.0 - phase / 0.07) : -0.075;
        const burst = u < 0.022 ? 0.42 * randn(rng) : 0.09 * randn(rng);
        exc[i] = env * (0.84 * glottal + burst);
      }
      const formants = [
        { f: syl.f1, bw: 90,  amp: 1.00 },
        { f: syl.f2, bw: 140, amp: 0.70 },
        { f: syl.f3, bw: 220, amp: 0.44 }
      ];
      for (let k = 0; k < formants.length; k++) {
        const f = formants[k].f;
        const bw = formants[k].bw;
        const amp = formants[k].amp;
        const r = Math.exp(-Math.PI * bw / FS);
        const a1 = -2.0 * r * Math.cos(2.0 * Math.PI * f / FS);
        const a2 = r * r;
        const b0 = (1.0 - r * r) * 0.5;
        let y1 = 0.0, y2 = 0.0, x1 = 0.0, x2 = 0.0;
        for (let i = 0; i < len; i++) {
          const x0 = exc[i];
          const y0 = b0 * (x0 - x2) - a1 * y1 - a2 * y2;
          dry[i0 + i] += amp * y0;
          x2 = x1; x1 = x0; y2 = y1; y1 = y0;
        }
      }
    }

    let peak = 0.0;
    for (let i = 0; i < N_SAMPLES; i++) peak = Math.max(peak, Math.abs(dry[i]));
    const scale = peak > 1e-12 ? (0.62 / peak) : 1.0;
    for (let i = 0; i < N_SAMPLES; i++) dry[i] *= scale;

    const activeMask = new Uint8Array(N_SAMPLES);
    const gapMask = new Uint8Array(N_SAMPLES);
    for (let s = 0; s < SYLLABLES.length; s++) {
      const syl = SYLLABLES[s];
      const a0 = Math.floor(syl.t0 * FS);
      const a1 = Math.min(N_SAMPLES, Math.floor((syl.t0 + syl.dur) * FS));
      for (let i = a0; i < a1; i++) activeMask[i] = 1;
      // 音节结束 24 ms 后的静音缝隙（严格度量晚期拖尾衰减）
      const g0 = Math.min(N_SAMPLES, Math.floor((syl.t0 + syl.dur + 0.024) * FS));
      const nextT0 = (s + 1 < SYLLABLES.length) ? SYLLABLES[s + 1].t0 : DURATION_SEC;
      const g1 = Math.min(N_SAMPLES, Math.floor((nextT0 - 0.012) * FS));
      for (let i = g0; i < g1; i++) gapMask[i] = 1;
    }

    const rirRng = createPRNG(7002);
    const rirUnitNoise = new Float64Array(FS);
    for (let i = 0; i < FS; i++) rirUnitNoise[i] = randn(rirRng);

    return { dry, activeMask, gapMask, rirUnitNoise };
  })();

  // 基于房间早期反射 + 多径声学递归反馈（严格满足 T60 指数衰减）构造物理多径 RIR
  // 物理意义：声波先经直达与早期墙面反射，随后在房间壁面间按 24～48 ms 往返延迟递归衰减反射，
  // 自然形成饱满的厅堂混响，并与第 7 章 WPE 延迟线性预测（AR 混响尾）物理假设严格一致。
  function buildRir(t60) {
    const rirLen = Math.min(FS, Math.max(Math.round(0.30 * FS), Math.round(1.15 * t60 * FS)));
    const h = new Float64Array(rirLen);
    const tau = t60 / 6.907755278982137;

    // 1) 直达声脉冲（0 ms）+ 两条有益早期反射（7.5 ms、14.5 ms，落在 Δ=3 帧保护区内）
    //    以及两条 26～38 ms 的离散一次墙面/天花板强反射（位于 Δ=3 的预测剥离窗内，但会被 Δ=6 的宽保护区放过）
    h[0] = 1.0;
    const iE1 = Math.round(0.0075 * FS);
    const iE2 = Math.round(0.0145 * FS);
    const iM1 = 3 * HOP; // 24 ms 一次强侧墙反射
    const iM2 = 4 * HOP; // 32 ms 一次天花板反射
    const iM3 = 5 * HOP; // 40 ms 一次后墙反射
    if (iE1 < rirLen) h[iE1] += 0.28 * Math.exp(-(iE1 / FS) / (tau * 1.4));
    if (iE2 < rirLen) h[iE2] -= 0.18 * Math.exp(-(iE2 / FS) / (tau * 1.4));

    const wetScale = clamp((t60 - 0.08) / 0.52, 0.20, 1.35);
    if (iM1 < rirLen) h[iM1] += 0.44 * wetScale * Math.exp(-(iM1 / FS) / tau);
    if (iM2 < rirLen) h[iM2] -= 0.36 * wetScale * Math.exp(-(iM2 / FS) / tau);
    if (iM3 < rirLen) h[iM3] += 0.28 * wetScale * Math.exp(-(iM3 / FS) / tau);

    // 2) 多径声学反馈环：h[n] = h_early_and_mid[n] + sum_m a_m * h[n - d_m]
    const tapsSpec = [
      { d: 3 * HOP, w:  0.60 }, // 24 ms（3 帧）
      { d: 4 * HOP, w: -0.40 }  // 32 ms（4 帧）
    ];
    const avgDelaySec = 0.027;
    const targetLoopGain = clamp(Math.exp(-avgDelaySec / tau) * 0.86, 0.12, 0.82);
    let wSum = 0.0;
    for (let m = 0; m < tapsSpec.length; m++) wSum += Math.abs(tapsSpec[m].w);
    const fbCoeffs = tapsSpec.map((item) => ({
      d: item.d,
      a: (item.w / wSum) * targetLoopGain
    }));

    for (let n = 1; n < rirLen; n++) {
      let acc = 0.0;
      for (let m = 0; m < fbCoeffs.length; m++) {
        const idx = n - fbCoeffs[m].d;
        if (idx >= 0) acc += fbCoeffs[m].a * h[idx];
      }
      h[n] += acc;
    }

    // 3) 叠加轻度漫反射细密纹理，保持真实自然听感且服从指数衰减
    const diffAmp = 0.005 * clamp(t60 / 0.60, 0.25, 1.4);
    const startDiff = Math.round(0.024 * FS);
    for (let i = startDiff; i < rirLen; i++) {
      h[i] += diffAmp * Math.exp(-(i / FS) / tau) * DRY_ASSETS.rirUnitNoise[i];
    }

    return h;
  }

  // ---------- 4. 复数 Hermitian 线性方程组求解（带部分主元高斯消元） ----------
  function solveComplexLinearSystem(aRe, aIm, bRe, bIm, dim) {
    const mRe = new Float64Array(aRe);
    const mIm = new Float64Array(aIm);
    const rRe = new Float64Array(bRe);
    const rIm = new Float64Array(bIm);
    const xRe = new Float64Array(dim);
    const xIm = new Float64Array(dim);

    for (let k = 0; k < dim; k++) {
      let piv = k;
      let maxAbs2 = mRe[k * dim + k] * mRe[k * dim + k] + mIm[k * dim + k] * mIm[k * dim + k];
      for (let i = k + 1; i < dim; i++) {
        const r = mRe[i * dim + k];
        const im = mIm[i * dim + k];
        const a2 = r * r + im * im;
        if (a2 > maxAbs2) {
          maxAbs2 = a2;
          piv = i;
        }
      }
      if (maxAbs2 < 1e-24 || !Number.isFinite(maxAbs2)) {
        return { re: xRe, im: xIm, ok: false };
      }
      if (piv !== k) {
        for (let j = k; j < dim; j++) {
          const i1 = k * dim + j;
          const i2 = piv * dim + j;
          const tr = mRe[i1]; mRe[i1] = mRe[i2]; mRe[i2] = tr;
          const ti = mIm[i1]; mIm[i1] = mIm[i2]; mIm[i2] = ti;
        }
        const br = rRe[k]; rRe[k] = rRe[piv]; rRe[piv] = br;
        const bi = rIm[k]; rIm[k] = rIm[piv]; rIm[piv] = bi;
      }

      const pRe = mRe[k * dim + k];
      const pIm = mIm[k * dim + k];
      const pDen = pRe * pRe + pIm * pIm;

      for (let i = k + 1; i < dim; i++) {
        const eRe = mRe[i * dim + k];
        const eIm = mIm[i * dim + k];
        if (eRe === 0.0 && eIm === 0.0) continue;
        const fRe = (eRe * pRe + eIm * pIm) / pDen;
        const fIm = (eIm * pRe - eRe * pIm) / pDen;
        mRe[i * dim + k] = 0.0;
        mIm[i * dim + k] = 0.0;
        for (let j = k + 1; j < dim; j++) {
          const uRe = mRe[k * dim + j];
          const uIm = mIm[k * dim + j];
          mRe[i * dim + j] -= (fRe * uRe - fIm * uIm);
          mIm[i * dim + j] -= (fRe * uIm + fIm * uRe);
        }
        rRe[i] -= (fRe * rRe[k] - fIm * rIm[k]);
        rIm[i] -= (fRe * rIm[k] + fIm * rRe[k]);
      }
    }

    for (let i = dim - 1; i >= 0; i--) {
      let sRe = rRe[i];
      let sIm = rIm[i];
      for (let j = i + 1; j < dim; j++) {
        const aR = mRe[i * dim + j];
        const aI = mIm[i * dim + j];
        const xR = xRe[j];
        const xI = xIm[j];
        sRe -= (aR * xR - aI * xI);
        sIm -= (aR * xI + aI * xR);
      }
      const dRe = mRe[i * dim + i];
      const dIm = mIm[i * dim + i];
      const dDen = dRe * dRe + dIm * dIm;
      if (dDen < 1e-24 || !Number.isFinite(dDen)) {
        return { re: xRe, im: xIm, ok: false };
      }
      xRe[i] = (sRe * dRe + sIm * dIm) / dDen;
      xIm[i] = (sIm * dRe - sRe * dIm) / dDen;
      if (!Number.isFinite(xRe[i]) || !Number.isFinite(xIm[i])) {
        return { re: xRe, im: xIm, ok: false };
      }
    }
    return { re: xRe, im: xIm, ok: true };
  }

  // ---------- 5. 纯 JS STFT-WPE 核心引擎 ----------
  function normalizeParams(raw) {
    const p = raw || {};
    const t60 = clamp(Number(p.t60 !== undefined ? p.t60 : 0.60), 0.15, 0.90);
    const delta = Math.round(clamp(Number(p.delta !== undefined ? p.delta : 3), 0, 6));
    const taps = Math.round(clamp(Number(p.taps !== undefined ? p.taps : 6), 1, 10));
    const iterations = Math.round(clamp(Number(p.iterations !== undefined ? p.iterations : 3), 1, 3));
    const weighted = p.weighted !== undefined ? Boolean(p.weighted) : true;
    return { t60, delta, taps, iterations, weighted };
  }

  function runWpeSimulation(rawParams) {
    const params = normalizeParams(rawParams);
    const { t60, delta, taps, iterations, weighted } = params;
    const dry = DRY_ASSETS.dry;
    const rir = buildRir(t60);

    // 1. 生成混响输入信号 x = dry * rir
    const reverb = fastConvolve(dry, rir);

    // 2. STFT 分析
    const stftIn = computeStft(reverb);
    const { re: inRe, im: inIm, nFrames, nBins } = stftIn;
    const outRe = new Float64Array(inRe);
    const outIm = new Float64Array(inIm);

    const tStart = delta + taps - 1;
    const effectiveIters = weighted ? iterations : 1;
    const relDiagLoading = 2.0e-4;

    const weights = new Float64Array(nFrames);
    const framePow = new Float64Array(nFrames);
    const rMatRe = new Float64Array(taps * taps);
    const rMatIm = new Float64Array(taps * taps);
    const pVecRe = new Float64Array(taps);
    const pVecIm = new Float64Array(taps);

    if (nFrames > tStart) {
      for (let f = 0; f < nBins; f++) {
        const base = f * nFrames;
        let maxPow = 0.0;
        for (let t = 0; t < nFrames; t++) {
          const r = inRe[base + t];
          const im = inIm[base + t];
          const pw = r * r + im * im;
          if (pw > maxPow) maxPow = pw;
        }
        if (maxPow < 1e-14) continue;
        // 合理动态下限（避免完全无声帧把语音帧反权压成 0 导致正则项占主导）
        const powFloor = 1.5e-3 * maxPow;

        for (let it = 0; it < effectiveIters; it++) {
          if (!weighted) {
            weights.fill(1.0);
          } else {
            // IRLS 时变方差逆权（3 帧轻微时间平滑）
            let minSmoothed = Infinity;
            for (let t = tStart; t < nFrames; t++) {
              let sumP = 0.0;
              let cnt = 0;
              for (let m = -1; m <= 1; m++) {
                const tm = t + m;
                if (tm >= 0 && tm < nFrames) {
                  const zr = outRe[base + tm];
                  const zi = outIm[base + tm];
                  sumP += zr * zr + zi * zi;
                  cnt++;
                }
              }
              const sp = Math.max(sumP / cnt, powFloor);
              framePow[t] = sp;
              if (sp < minSmoothed) minSmoothed = sp;
            }
            for (let t = tStart; t < nFrames; t++) {
              weights[t] = minSmoothed / framePow[t];
            }
          }

          rMatRe.fill(0.0);
          rMatIm.fill(0.0);
          pVecRe.fill(0.0);
          pVecIm.fill(0.0);

          for (let t = tStart; t < nFrames; t++) {
            const w = weights[t];
            const xr = inRe[base + t];
            const xi = inIm[base + t];

            for (let i = 0; i < taps; i++) {
              const ti = base + (t - delta - i);
              const ai = inRe[ti];
              const bi = inIm[ti];
              pVecRe[i] += w * (ai * xr + bi * xi);
              pVecIm[i] += w * (bi * xr - ai * xi);

              for (let j = i; j < taps; j++) {
                const tj = base + (t - delta - j);
                const aj = inRe[tj];
                const bj = inIm[tj];
                const idx = i * taps + j;
                rMatRe[idx] += w * (ai * aj + bi * bj);
                rMatIm[idx] += w * (bi * aj - ai * bj);
              }
            }
          }

          let trace = 0.0;
          for (let i = 0; i < taps; i++) {
            trace += rMatRe[i * taps + i];
            for (let j = i + 1; j < taps; j++) {
              rMatRe[j * taps + i] = rMatRe[i * taps + j];
              rMatIm[j * taps + i] = -rMatIm[i * taps + j];
            }
          }
          const load = relDiagLoading * (trace / taps) + 1e-12;
          for (let i = 0; i < taps; i++) {
            rMatRe[i * taps + i] += load;
          }

          const sol = solveComplexLinearSystem(rMatRe, rMatIm, pVecRe, pVecIm, taps);
          if (!sol.ok) break;
          const gRe = sol.re;
          const gIm = sol.im;

          for (let t = tStart; t < nFrames; t++) {
            let predRe = 0.0;
            let predIm = 0.0;
            for (let j = 0; j < taps; j++) {
              const tj = base + (t - delta - j);
              const aj = inRe[tj];
              const bj = inIm[tj];
              const ur = gRe[j];
              const ui = gIm[j];
              predRe += ur * aj + ui * bj;
              predIm += ur * bj - ui * aj;
            }
            outRe[base + t] = inRe[base + t] - predRe;
            outIm[base + t] = inIm[base + t] - predIm;
          }
        }
      }
    }

    // 3. ISTFT 还原去混响时域信号
    const dereverb = computeIstft(outRe, outIm, nFrames, N_SAMPLES);

    // 4. 并排对数语谱图矩阵（共享 dB 标度）
    const specInDb = new Float32Array(nBins * nFrames);
    const specOutDb = new Float32Array(nBins * nFrames);
    let maxSpecPow = 1e-12;
    for (let i = 0; i < nBins * nFrames; i++) {
      const p = inRe[i] * inRe[i] + inIm[i] * inIm[i];
      if (p > maxSpecPow) maxSpecPow = p;
    }
    const refDb = 10.0 * Math.log10(maxSpecPow);
    for (let i = 0; i < nBins * nFrames; i++) {
      const pIn = inRe[i] * inRe[i] + inIm[i] * inIm[i] + 1e-12;
      const pOut = outRe[i] * outRe[i] + outIm[i] * outIm[i] + 1e-12;
      specInDb[i] = clamp(10.0 * Math.log10(pIn) - refDb, -62.0, 0.0);
      specOutDb[i] = clamp(10.0 * Math.log10(pOut) - refDb, -62.0, 0.0);
    }

    // 5. 物理教学指标计算
    const activeMask = DRY_ASSETS.activeMask;
    const gapMask = DRY_ASSETS.gapMask;
    let pDryActive = 0.0, pRevActive = 0.0, pOutActive = 0.0, dotOutDry = 0.0;
    let pRevGap = 0.0, pOutGap = 0.0;

    for (let i = 0; i < N_SAMPLES; i++) {
      if (activeMask[i]) {
        pDryActive += dry[i] * dry[i];
        pRevActive += reverb[i] * reverb[i];
        pOutActive += dereverb[i] * dereverb[i];
        dotOutDry += dereverb[i] * dry[i];
      }
      if (gapMask[i]) {
        pRevGap += reverb[i] * reverb[i];
        pOutGap += dereverb[i] * dereverb[i];
      }
    }

    const directProjection = pDryActive > 1e-12 ? (Math.max(0.0, dotOutDry) / pDryActive) : 0.0;
    const directPreservationPct = clamp(directProjection * 100.0, 0.0, 100.0);

    const rawTailAttenDb = (pRevGap > 1e-12)
      ? clamp(10.0 * Math.log10((pRevGap + 1e-12) / (pOutGap + 1e-12)), -10.0, 45.0)
      : 0.0;

    const contrastInDb = 10.0 * Math.log10((pRevActive + 1e-12) / (pRevGap + 1e-12));
    const contrastOutDb = 10.0 * Math.log10((pOutActive + 1e-12) / (pOutGap + 1e-12));
    const clarityGainDb = clamp(contrastOutDb - contrastInDb, -15.0, 30.0);

    // 若 Δ=0 把整个信号（含直达声）一并吞噬，以净清晰度视角报告有效拖尾衰减，避免假阳性高 dB 误导读者
    const lateTailAttenDb = (delta === 0) ? Math.min(rawTailAttenDb, clarityGainDb) : rawTailAttenDb;

    const guardMs = (delta * HOP / FS) * 1000.0;
    const predSpanMs = (taps * HOP / FS) * 1000.0;
    const predEndMs = guardMs + predSpanMs;

    let diagCode = "balanced";
    if (delta === 0) diagCode = "zero_delta";
    else if (delta === 1) diagCode = "tight_delta";
    else if (delta >= 5) diagCode = "large_delta";
    else if (!weighted) diagCode = "ols_mode";
    else if (t60 <= 0.22) diagCode = "low_reverb";

    let globalPeak = 0.0;
    for (let i = 0; i < N_SAMPLES; i++) {
      const m = Math.max(Math.abs(dry[i]), Math.abs(reverb[i]), Math.abs(dereverb[i]));
      if (m > globalPeak) globalPeak = m;
    }
    const audioGain = globalPeak > 1e-9 ? (0.86 / globalPeak) : 1.0;

    return {
      params,
      rir,
      signals: { dry, reverb, dereverb },
      audioGain,
      spectrogram: { inDb: specInDb, outDb: specOutDb, nBins, nFrames },
      metrics: {
        directPreservationPct,
        lateTailAttenDb,
        rawTailAttenDb,
        clarityGainDb,
        guardMs,
        predSpanMs,
        predEndMs,
        diagCode
      }
    };
  }

  // ---------- 6. 双语文案词典 ----------
  const COPY = {
    zh: {
      eyebrow: "第 7 章 · WPE 盲去混响交互实验室",
      title: "WPE 盲去混响与保护间隔 Δ 的物理权衡",
      subtitle: "16 kHz / 2.5 s 实时 STFT-WPE 仿真（窗长 32 ms、帧移 8 ms）：观察保护间隔 Δ 如何把房间冲激响应切成「直达声 / 保护豁免 / 预测剥离」三段，对比语谱图静音缝隙与 A/B 听感。",
      chapterLabel: "阅读第 7 章：盲去混响与 WPE →",
      presetLabel: "教学预设",
      presetSep: "：",
      rangeSep: "～",
      presets: [
        { id: "recommended", label: "推荐配置 (T60=0.6s, Δ=3, K=6)" },
        { id: "zero_delta", label: "致命反例：Δ=0 吃掉直达元音" },
        { id: "large_delta", label: "Δ 过大漏除早期拖尾" }
      ],
      t60Label: "房间混响时间 T60",
      deltaLabel: "保护间隔 Δ",
      tapsLabel: "预测抽头数 K",
      itersLabel: "IRLS 迭代次数",
      weightLabel: "回归加权方式",
      wlsOn: "加权 WLS（标准 WPE 时变方差）",
      olsMode: "无加权 OLS（等权最小二乘）",
      unitSec: "s",
      unitFrames: "帧",
      unitRounds: "轮",
      metricDirect: "早期直达声保留率",
      metricTail: "晚期拖尾衰减",
      metricClarity: "音节缝隙清晰度提升",
      metricWindow: "预测剥离窗区间",
      audioSection: "音频 A/B 实时试听（同增益 16-bit WAV，切换保持播放进度）",
      tracks: [
        { id: "dry", label: "干净干声 s[n]" },
        { id: "reverb", label: "混响输入 x[n]" },
        { id: "dereverb", label: "WPE 输出 z[n]" }
      ],
      audioTip: "提示：请先调低音量。对比「混响输入」与「WPE 输出」，重点听六个音节之间的静音缝隙是否重新变得干脆利落；切到 Δ=0 反例则能听出元音被瞬间抽空。",
      rirTitle: "① RIR 三段物理时间轴（随 T60、Δ 与 K 实时滑动）",
      rirSub: "绿色：直达声脉冲；灰色：保护豁免区 [0, Δ·H]（保护直达声与早期有益反射不被减除）；彩色区间（常规蓝 / 归零警报红）：预测剥离窗 [Δ·H, (Δ+K)·H]（递归预测并消除晚期漫反射拖尾）。",
      specTitle: "② 混响输入 vs WPE 输出并排对数语谱图（共享 -62～0 dB 色阶）",
      specSub: "对比左右两图音节之间的纵向静音缝隙：正常 WPE 把横向拖尾擦净而保留饱满共振峰条带；Δ=0 时连元音共振峰也一同被吞噬发暗。",
      specLeft: "混响输入 x[n]（带拖尾）",
      specRight: "WPE 输出 z[n]（去混响后）",
      rirDirect: "直达声",
      rirGuard: "保护豁免区",
      rirPred: "预测剥离窗",
      rirZeroWarn: "保护区归零：预测窗直接撞上直达声！",
      axisTimeMs: "延迟时间 (ms)",
      diag: {
        balanced: "黄金平衡：保护间隔 Δ = 2～4 帧（16～32 ms）既避开了短时语音自相关和早期有益反射，保住直达元音饱满度，又能靠 WLS 加权把音节静音缝隙里的晚期拖尾擦干净。",
        zero_delta: "致命反例（Δ = 0）：保护间隔彻底撤除后，回归向量直接包含当前帧直达声。最小二乘把目标元音也视作“可预测分量”一并减除，导致直达语音被吃掉、输出能量断崖坍塌！",
        tight_delta: "保护偏窄（Δ = 1 帧 = 8 ms）：8 ms 小于语音基音周期与窗长重叠范围，预测器开始明显啃噬稳态元音的短时相关性，音色发干发瘦，建议增至 2～3 帧。",
        large_delta: "Δ 过大漏除早中段拖尾：保护间隔过宽（≥ 40 ms）让大量早期至中段墙面反射逃脱预测窗口，音节间隙仍有浑浊残留，晚期拖尾衰减明显缩水。",
        ols_mode: "无加权 OLS 对比：取消时变方差加权后，高能量语音突发帧主导了最小二乘拟合，不仅更易损伤元音直达成分，对静音缝隙中低能量晚期拖尾的清晰度提升也弱于标准 WLS（WPE）。",
        low_reverb: "轻度混响环境：房间 T60 较短，混响拖尾原本就微弱，WPE 在保持高直达保留率的同时做温和清理。"
      }
    },
    en: {
      eyebrow: "Chapter 7 · WPE Blind Dereverberation Interactive Lab",
      title: "WPE Dereverberation & Prediction Delay Δ Trade-Off",
      subtitle: "16 kHz / 2.5 s real-time STFT-WPE (32 ms window, 8 ms hop): watch Δ partition the room impulse response into direct, guard, and prediction zones, then compare spectrograms and A/B audio.",
      chapterLabel: "Read Chapter 7: Blind Dereverberation & WPE →",
      presetLabel: "Teaching Presets",
      presetSep: ":",
      rangeSep: "–",
      presets: [
        { id: "recommended", label: "Recommended (T60=0.6s, Δ=3, K=6)" },
        { id: "zero_delta", label: "Counterexample: Δ=0 Eats Direct Vowels" },
        { id: "large_delta", label: "Oversized Δ Misses Early Tail" }
      ],
      t60Label: "Reverb Time T60",
      deltaLabel: "Prediction Delay Δ",
      tapsLabel: "Prediction Taps K",
      itersLabel: "IRLS Iterations",
      weightLabel: "Regression Weighting",
      wlsOn: "Weighted WLS (Standard WPE)",
      olsMode: "Unweighted OLS (Equal Weights)",
      unitSec: "s",
      unitFrames: "fr",
      unitRounds: "iters",
      metricDirect: "Direct Preservation",
      metricTail: "Late Tail Attenuation",
      metricClarity: "Gap Clarity Gain",
      metricWindow: "Prediction Window",
      audioSection: "Real-Time A/B Audio (Shared-Gain 16-bit WAV, Preserves Playback Time)",
      tracks: [
        { id: "dry", label: "Clean Dry s[n]" },
        { id: "reverb", label: "Reverb Input x[n]" },
        { id: "dereverb", label: "WPE Output z[n]" }
      ],
      audioTip: "Tip: lower your volume first. Compare Reverb Input vs WPE Output on the silent gaps between the six syllables, then try Δ=0 to hear direct-vowel cancellation.",
      rirTitle: "1 / Three-Zone Physical RIR Timeline (Slides Live with T60, Δ, K)",
      rirSub: "Green: direct impulse; gray: guard band [0, Δ·H] (spares direct speech & early reflections); shaded band (blue normally / red when Δ=0): prediction window [Δ·H, (Δ+K)·H] (predicts and strips late tail).",
      specTitle: "2 / Reverb Input vs WPE Output Log-Spectrograms (Shared -62 to 0 dB Scale)",
      specSub: "Inspect the dark vertical gaps between syllables: standard WPE clears smeared horizontal tails while keeping formant bars bright; Δ=0 cancels the vowels themselves.",
      specLeft: "Reverb Input x[n] (Smeared)",
      specRight: "WPE Output z[n] (Dereverberated)",
      rirDirect: "Direct",
      rirGuard: "Guard Band",
      rirPred: "Prediction Window",
      rirZeroWarn: "Zero guard band: prediction hits direct sound!",
      axisTimeMs: "Delay (ms)",
      diag: {
        balanced: "Balanced trade-off: Δ = 2–4 frames (16–32 ms) clears short-time speech correlation while letting WLS strip late reverberation cleanly from inter-syllable gaps.",
        zero_delta: "Fatal counterexample (Δ = 0): with zero guard delay, the regressor directly includes the current direct frame, causing least squares to cancel the target vowels themselves.",
        tight_delta: "Guard band too narrow (Δ = 1 frame = 8 ms): 8 ms overlaps strong vowel auto-correlation and window leakage, thinning vowel timbre. Prefer 2–3 frames.",
        large_delta: "Oversized Δ (≥ 40 ms): an overly wide guard band exempts early-to-mid wall reflections from prediction, leaving audible coloration and weaker tail attenuation.",
        ols_mode: "Unweighted OLS mode: without inverse time-varying variance weights, loud speech onsets dominate the fit, hurting vowel preservation and weakening gap cleanup.",
        low_reverb: "Mild reverberation: with a short T60, the late tail is modest and WPE performs gentle cleanup while preserving direct speech."
      }
    }
  };

  const PRESETS = {
    recommended: { t60: 0.60, delta: 3, taps: 6, iterations: 3, weighted: true },
    zero_delta:  { t60: 0.60, delta: 0, taps: 6, iterations: 2, weighted: true },
    large_delta: { t60: 0.60, delta: 6, taps: 4, iterations: 3, weighted: true }
  };

  const PARAM_SCHEMA = {
    t60:   { type: "number",  default: 0.60, min: 0.15, max: 0.90 },
    delta: { type: "number",  default: 3,    min: 0,    max: 6,  integer: true },
    taps:  { type: "number",  default: 6,    min: 1,    max: 10, integer: true },
    iters: { type: "number",  default: 3,    min: 1,    max: 3,  integer: true },
    wls:   { type: "boolean", default: true }
  };

  // ---------- 7. 作用域化 CSS 注入 ----------
  function ensureStyles() {
    if (typeof document === "undefined") return;
    if (document.getElementById("masp-wpe-lab-style")) return;
    const style = document.createElement("style");
    style.id = "masp-wpe-lab-style";
    style.textContent = `
.masp-wpe-lab {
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
.masp-wpe-lab.is-standalone { background: var(--bg); padding: 1rem; border-radius: 0.6rem; }
.masp-wpe-lab *, .masp-wpe-lab *::before, .masp-wpe-lab *::after { box-sizing: border-box; }
.masp-wpe-lab .wpe-header { margin-bottom: 0.9rem; }
.masp-wpe-lab .wpe-eyebrow { margin: 0; font-size: 0.78rem; font-weight: 750; letter-spacing: 0.08em; text-transform: uppercase; color: var(--b); }
.masp-wpe-lab .wpe-title { margin: 0.25rem 0 0.35rem; font-size: clamp(1.25rem, 2.8vw, 1.65rem); line-height: 1.2; color: #14171A; letter-spacing: -0.02em; }
.masp-wpe-lab .wpe-sub { margin: 0; color: var(--muted); font-size: 0.9rem; }
.masp-wpe-lab .wpe-card {
  background: var(--panel);
  border: 1px solid var(--line);
  border-top: 2.5px solid #262A30;
  border-radius: 0.5rem;
  padding: 0.95rem 1.05rem;
  margin-bottom: 0.85rem;
  box-shadow: 0 4px 14px rgba(28, 30, 33, 0.04);
}
.masp-wpe-lab .wpe-presets { display: flex; flex-wrap: wrap; align-items: center; gap: 0.45rem; margin-bottom: 0.85rem; }
.masp-wpe-lab .wpe-preset-tag { font-size: 0.82rem; font-weight: 700; color: var(--muted); margin-right: 0.2rem; }
.masp-wpe-lab button.wpe-btn {
  min-height: 36px;
  padding: 0.35rem 0.78rem;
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
.masp-wpe-lab button.wpe-btn:hover { border-color: var(--a); color: var(--a); }
.masp-wpe-lab button.wpe-btn[aria-pressed="true"] { background: var(--a); color: #FFFFFF; border-color: var(--a); font-weight: 700; }
.masp-wpe-lab button.wpe-btn.warn[aria-pressed="true"] { background: var(--b); border-color: var(--b); }
.masp-wpe-lab .wpe-ctrl-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(215px, 1fr));
  gap: 0.75rem 1rem;
  align-items: stretch;
}
.masp-wpe-lab .wpe-ctrl { display: flex; flex-direction: column; justify-content: space-between; gap: 0.32rem; }
.masp-wpe-lab .wpe-ctrl.is-wide { grid-column: 1 / -1; }
.masp-wpe-lab .wpe-ctrl-head { display: flex; justify-content: space-between; align-items: baseline; font-size: 0.83rem; font-weight: 650; color: #26292E; gap: 0.35rem; white-space: nowrap; }
.masp-wpe-lab .wpe-ctrl-val { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; color: var(--a); font-weight: 700; white-space: nowrap; flex-shrink: 0; }
.masp-wpe-lab input[type="range"] { width: 100%; accent-color: var(--a); cursor: pointer; margin: 0.15rem 0; }
.masp-wpe-lab .wpe-mode-toggle { display: flex; gap: 8px; flex-wrap: wrap; }
.masp-wpe-lab .wpe-metrics {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(165px, 1fr));
  gap: 0.55rem;
  margin-bottom: 0.75rem;
}
.masp-wpe-lab .wpe-kpi { background: var(--soft); border: 1px solid var(--line); border-radius: 0.42rem; padding: 0.55rem 0.72rem; }
.masp-wpe-lab .wpe-kpi-label { font-size: 0.77rem; color: var(--muted); line-height: 1.3; }
.masp-wpe-lab .wpe-kpi-val { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; font-size: 1.15rem; font-weight: 750; color: var(--ink); margin-top: 0.12rem; }
.masp-wpe-lab .wpe-kpi-val.good { color: var(--ok); }
.masp-wpe-lab .wpe-kpi-val.warn { color: var(--b); }
.masp-wpe-lab .wpe-kpi-val.info { color: var(--a); }
.masp-wpe-lab .wpe-diag {
  padding: 0.62rem 0.85rem;
  border-radius: 0.4rem;
  background: #F4F6F4;
  border: 1px solid #D8E0DC;
  border-left: 3.5px solid var(--ok);
  font-size: 0.88rem;
  color: #22262A;
}
.masp-wpe-lab .wpe-diag.is-warn { background: #FDF6F3; border-color: #EBD5CC; border-left-color: var(--b); }
.masp-wpe-lab .wpe-audio-bar { display: flex; flex-wrap: wrap; gap: 0.45rem; margin-bottom: 0.6rem; }
.masp-wpe-lab audio { width: 100%; display: block; height: 40px; }
.masp-wpe-lab .wpe-audio-tip { margin: 0.45rem 0 0; font-size: 0.82rem; color: var(--muted); }
.masp-wpe-lab .wpe-chart-title { margin: 0 0 0.2rem; font-size: 0.96rem; font-weight: 720; color: #181B1F; }
.masp-wpe-lab .wpe-chart-sub { margin: 0 0 0.55rem; font-size: 0.81rem; color: var(--muted); line-height: 1.45; }
.masp-wpe-lab .wpe-canvas-wrap {
  width: 100%;
  background: var(--soft);
  border: 1px solid var(--line);
  border-radius: 0.42rem;
  padding: 0.38rem;
  overflow: hidden;
}
.masp-wpe-lab .wpe-spec-grid { display: grid; grid-template-columns: 1fr 1.11fr; gap: 0.7rem; }
.masp-wpe-lab .wpe-spec-col-title { font-size: 0.83rem; font-weight: 700; color: #26292E; margin: 0 0 0.32rem; }
.masp-wpe-lab canvas { display: block; width: 100%; }
@media (max-width: 780px) {
  .masp-wpe-lab .wpe-spec-grid { grid-template-columns: 1fr; }
}
`;
    document.head.appendChild(style);
  }

  // ---------- 8. 科学色表 ----------
  const COLOR_LUT = (function () {
    const stops = [
      [0.00, 18,  23,  38],
      [0.25, 31,  72, 126],
      [0.50, 35, 126, 118],
      [0.75, 212, 140, 44],
      [1.00, 250, 234, 178]
    ];
    const lut = new Uint8ClampedArray(256 * 3);
    for (let i = 0; i < 256; i++) {
      const x = i / 255.0;
      let s0 = stops[0];
      let s1 = stops[stops.length - 1];
      for (let k = 0; k < stops.length - 1; k++) {
        if (x >= stops[k][0] && x <= stops[k + 1][0]) {
          s0 = stops[k];
          s1 = stops[k + 1];
          break;
        }
      }
      const f = (s1[0] > s0[0]) ? ((x - s0[0]) / (s1[0] - s0[0])) : 0.0;
      lut[i * 3]     = Math.round(s0[1] + f * (s1[1] - s0[1]));
      lut[i * 3 + 1] = Math.round(s0[2] + f * (s1[2] - s0[2]));
      lut[i * 3 + 2] = Math.round(s0[3] + f * (s1[3] - s0[3]));
    }
    return lut;
  })();

  // ---------- 9. Canvas 绘图：RIR 三段物理时间轴 & 并排对数语谱图 ----------
  function drawRirTimeline(canvas, sim, t) {
    const wrapW = canvas.parentElement ? Math.max(280, canvas.parentElement.clientWidth - 12) : 820;
    const targetH = 222;
    const { ctx, w, h } = setupHiDPICanvas(canvas, wrapW, targetH);
    const pad = { l: 46, r: 16, t: 34, b: 38 };
    const pw = w - pad.l - pad.r;
    const ph = h - pad.t - pad.b;

    ctx.fillStyle = "#FAF8F3";
    ctx.fillRect(0, 0, w, h);

    const maxMs = 260.0;
    const xMap = (ms) => pad.l + (clamp(ms, 0, maxMs) / maxMs) * pw;
    const midY = pad.t + ph * 0.56;
    const yScale = ph * 0.42;

    const { delta, taps } = sim.params;
    const guardMs = sim.metrics.guardMs;
    const predEndMs = sim.metrics.predEndMs;

    const directW = Math.max(6, xMap(4.5) - xMap(0));
    ctx.fillStyle = "rgba(35, 114, 99, 0.22)";
    ctx.fillRect(xMap(0), pad.t, directW, ph);

    if (guardMs > 0) {
      ctx.fillStyle = "rgba(115, 110, 102, 0.16)";
      ctx.fillRect(xMap(0), pad.t, xMap(guardMs) - xMap(0), ph);
    }

    const pX0 = xMap(guardMs);
    const pX1 = xMap(Math.min(maxMs, predEndMs));
    ctx.fillStyle = delta === 0 ? "rgba(184, 74, 46, 0.22)" : "rgba(31, 90, 146, 0.17)";
    ctx.fillRect(pX0, pad.t, Math.max(3, pX1 - pX0), ph);

    ctx.save();
    ctx.setLineDash([4, 3]);
    ctx.lineWidth = 1.4;
    if (guardMs > 0) {
      ctx.strokeStyle = "#5A554D";
      ctx.beginPath();
      ctx.moveTo(pX0, pad.t);
      ctx.lineTo(pX0, pad.t + ph);
      ctx.stroke();
    }
    ctx.strokeStyle = delta === 0 ? "#B84A2E" : "#1F5A92";
    ctx.beginPath();
    ctx.moveTo(pX1, pad.t);
    ctx.lineTo(pX1, pad.t + ph);
    ctx.stroke();
    ctx.restore();

    ctx.strokeStyle = "rgba(140, 132, 120, 0.22)";
    ctx.lineWidth = 1;
    for (let fr = 1; fr <= 15; fr++) {
      const fx = xMap(fr * (HOP / FS) * 1000.0);
      ctx.beginPath();
      ctx.moveTo(fx, pad.t + ph - 7);
      ctx.lineTo(fx, pad.t + ph);
      ctx.stroke();
    }

    ctx.strokeStyle = "#C5BEB0";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(pad.l, midY);
    ctx.lineTo(pad.l + pw, midY);
    ctx.stroke();

    const rir = sim.rir;
    const maxSample = Math.min(rir.length, Math.round((maxMs / 1000.0) * FS));
    const cols = Math.max(1, Math.floor(pw));
    for (let col = 0; col < cols; col++) {
      const msCenter = (col / cols) * maxMs;
      const i0 = Math.floor((col / cols) * maxSample);
      const i1 = Math.max(i0 + 1, Math.floor(((col + 1) / cols) * maxSample));
      let lo = 0.0, hi = 0.0;
      for (let i = i0; i < i1 && i < rir.length; i++) {
        const v = rir[i];
        if (v < lo) lo = v;
        if (v > hi) hi = v;
      }
      if (msCenter <= 2.0) ctx.fillStyle = "#237263";
      else if (msCenter < guardMs) ctx.fillStyle = "#6F6A62";
      else if (msCenter <= predEndMs) ctx.fillStyle = delta === 0 ? "#B84A2E" : "#1F5A92";
      else ctx.fillStyle = "#9C9488";

      const yTop = midY - clamp(hi, -1.0, 1.0) * yScale;
      const yBot = midY - clamp(lo, -1.0, 1.0) * yScale;
      ctx.fillRect(pad.l + col, yTop, 1.35, Math.max(1.2, yBot - yTop));
    }

    const tauMs = (sim.params.t60 * 1000.0) / 6.907755278982137;
    ctx.save();
    ctx.setLineDash([3, 3]);
    ctx.strokeStyle = "rgba(28, 30, 33, 0.35)";
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    for (let ms = 0; ms <= maxMs; ms += 4) {
      const env = Math.exp(-ms / tauMs);
      const xx = xMap(ms);
      const yy = midY - env * yScale * 0.55;
      if (ms === 0) ctx.moveTo(xx, yy);
      else ctx.lineTo(xx, yy);
    }
    ctx.stroke();
    ctx.restore();

    ctx.font = "650 11px system-ui, sans-serif";
    ctx.textBaseline = "top";
    if (delta === 0) {
      const warnTxt = "⚠ " + t.rirZeroWarn;
      const bw = Math.min(pw - 12, Math.ceil(ctx.measureText(warnTxt).width) + 18);
      const bh = 22;
      const bx = pad.l + 6;
      const by = pad.t + 6;
      const rad = 5;
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(bx + rad, by);
      ctx.lineTo(bx + bw - rad, by);
      ctx.quadraticCurveTo(bx + bw, by, bx + bw, by + rad);
      ctx.lineTo(bx + bw, by + bh - rad);
      ctx.quadraticCurveTo(bx + bw, by + bh, bx + bw - rad, by + bh);
      ctx.lineTo(bx + rad, by + bh);
      ctx.quadraticCurveTo(bx, by + bh, bx, by + bh - rad);
      ctx.lineTo(bx, by + rad);
      ctx.quadraticCurveTo(bx, by, bx + rad, by);
      ctx.closePath();
      ctx.fillStyle = "rgba(253, 242, 238, 0.96)";
      ctx.fill();
      ctx.strokeStyle = "#B84A2E";
      ctx.lineWidth = 1.2;
      ctx.stroke();
      ctx.fillStyle = "#9E2F18";
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      ctx.fillText(warnTxt, bx + 9, by + bh * 0.5 + 0.5, bw - 16);
      ctx.restore();
    } else {
      if (pX0 - pad.l > 42) {
        ctx.fillStyle = "#4A463F";
        ctx.textAlign = "center";
        ctx.fillText("Δ=" + delta + " (" + guardMs.toFixed(0) + " ms)", (pad.l + pX0) * 0.5, pad.t + 6);
      }
      if (pX1 - pX0 > 46) {
        ctx.fillStyle = "#1F5A92";
        ctx.textAlign = "center";
        ctx.fillText("K=" + taps + " (" + guardMs.toFixed(0) + t.rangeSep + predEndMs.toFixed(0) + " ms)", (pX0 + pX1) * 0.5, pad.t + 6);
      }
    }

    ctx.strokeStyle = "#C5BEB0";
    ctx.lineWidth = 1;
    ctx.strokeRect(pad.l, pad.t, pw, ph);

    ctx.font = "11px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = "#5A554D";
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    for (let ms = 0; ms <= maxMs; ms += 40) {
      ctx.fillText(String(ms), xMap(ms), pad.t + ph + 5);
    }
    ctx.textAlign = "right";
    ctx.textBaseline = "bottom";
    ctx.fillText(t.axisTimeMs, pad.l + pw, h - 4);

    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    ctx.fillText("1.0", pad.l - 6, midY - yScale);
    ctx.fillText("0.0", pad.l - 6, midY);
    ctx.fillText("-0.5", pad.l - 6, midY + 0.5 * yScale);

    ctx.font = "650 11px system-ui, sans-serif";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    let lx = pad.l;
    const ly = 15;
    const legendItems = [
      { color: "#237263", text: t.rirDirect },
      { color: "#78736A", text: t.rirGuard + " [0, Δ·H]" },
      { color: delta === 0 ? "#B84A2E" : "#1F5A92", text: t.rirPred + " [Δ·H, (Δ+K)·H]" }
    ];
    for (let k = 0; k < legendItems.length; k++) {
      const item = legendItems[k];
      if (lx + 90 > w) break;
      ctx.fillStyle = item.color;
      ctx.fillRect(lx, ly - 5, 11, 10);
      ctx.fillStyle = "#1C1E21";
      ctx.fillText(item.text, lx + 15, ly);
      lx += ctx.measureText(item.text).width + 30;
    }
  }

  function drawSpectrogram(canvas, dbMatrix, nBins, nFrames, t, playheadSec, showColorbar) {
    const wrapW = canvas.parentElement ? Math.max(240, canvas.parentElement.clientWidth - 10) : 390;
    const targetH = 210;
    const { ctx, w, h } = setupHiDPICanvas(canvas, wrapW, targetH);
    const pad = { l: 38, r: showColorbar ? 64 : 16, t: 10, b: 30 };
    const pw = Math.max(80, Math.floor(w - pad.l - pad.r));
    const ph = Math.max(80, Math.floor(h - pad.t - pad.b));

    ctx.fillStyle = "#FAF8F3";
    ctx.fillRect(0, 0, w, h);

    const maxFreqHz = 6000.0;
    const showBins = Math.min(nBins, Math.round((maxFreqHz / (FS * 0.5)) * (nBins - 1)) + 1);

    if (typeof document !== "undefined") {
      const off = document.createElement("canvas");
      off.width = nFrames;
      off.height = showBins;
      const octx = off.getContext("2d");
      const img = octx.createImageData(nFrames, showBins);
      const data = img.data;
      const minDb = -62.0;
      const spanDb = 62.0;

      for (let f = 0; f < showBins; f++) {
        const rowY = showBins - 1 - f;
        const srcRow = f * nFrames;
        const dstRow = rowY * nFrames;
        for (let fr = 0; fr < nFrames; fr++) {
          const norm = clamp((dbMatrix[srcRow + fr] - minDb) / spanDb, 0.0, 1.0);
          const lutIdx = Math.round(norm * 255) * 3;
          const p = (dstRow + fr) * 4;
          data[p]     = COLOR_LUT[lutIdx];
          data[p + 1] = COLOR_LUT[lutIdx + 1];
          data[p + 2] = COLOR_LUT[lutIdx + 2];
          data[p + 3] = 255;
        }
      }
      octx.putImageData(img, 0, 0);
      ctx.imageSmoothingEnabled = true;
      ctx.drawImage(off, pad.l, pad.t, pw, ph);
    }

    if (playheadSec > 0 && playheadSec < DURATION_SEC) {
      const px = pad.l + (playheadSec / DURATION_SEC) * pw;
      ctx.strokeStyle = "#FFFFFF";
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(px, pad.t);
      ctx.lineTo(px, pad.t + ph);
      ctx.stroke();
    }

    ctx.strokeStyle = "#C5BEB0";
    ctx.lineWidth = 1;
    ctx.strokeRect(pad.l, pad.t, pw, ph);

    if (showColorbar) {
      const cbX = pad.l + pw + 8;
      const cbW = 10;
      for (let py = 0; py < ph; py++) {
        const norm = 1.0 - py / Math.max(1, ph - 1);
        const lutIdx = Math.round(norm * 255) * 3;
        ctx.fillStyle = "rgb(" + COLOR_LUT[lutIdx] + "," + COLOR_LUT[lutIdx + 1] + "," + COLOR_LUT[lutIdx + 2] + ")";
        ctx.fillRect(cbX, pad.t + py, cbW, 1.5);
      }
      ctx.strokeStyle = "#C5BEB0";
      ctx.lineWidth = 1;
      ctx.strokeRect(cbX, pad.t, cbW, ph);

      ctx.font = "10px ui-monospace, SFMono-Regular, Menlo, monospace";
      ctx.fillStyle = "#5A554D";
      ctx.textAlign = "left";
      ctx.textBaseline = "top";
      ctx.fillText("0 dB", cbX + cbW + 4, pad.t);
      ctx.textBaseline = "middle";
      ctx.fillText("-31", cbX + cbW + 4, pad.t + ph * 0.5);
      ctx.textBaseline = "bottom";
      ctx.fillText("-62 dB", cbX + cbW + 4, pad.t + ph);
    }

    ctx.font = "10.5px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = "#5A554D";
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    for (let khz = 0; khz <= 6; khz += 2) {
      const yy = pad.t + ph - (khz / 6.0) * ph;
      ctx.fillText(khz + "k", pad.l - 5, yy);
    }

    ctx.textBaseline = "top";
    for (let s = 0; s <= 2.5; s += 0.5) {
      const xx = pad.l + (s / DURATION_SEC) * pw;
      ctx.textAlign = Math.abs(s - DURATION_SEC) < 1e-6 ? "right" : "center";
      ctx.fillText(s.toFixed(1) + "s", xx, pad.t + ph + 5);
    }
  }

  // ---------- 10. 标准挂载入口 window.MaspLabInit ----------
  function initWpeLab(rootEl, opts) {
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

    const state = Object.assign({}, PRESETS.recommended);
    if (typeof location !== "undefined") {
      const qs = new URLSearchParams(location.search);
      if (qs.has("t60")) state.t60 = clamp(Number(qs.get("t60")), 0.15, 0.90);
      if (qs.has("delta")) state.delta = Math.round(clamp(Number(qs.get("delta")), 0, 6));
      if (qs.has("taps")) state.taps = Math.round(clamp(Number(qs.get("taps")), 1, 10));
      if (qs.has("iters")) state.iterations = Math.round(clamp(Number(qs.get("iters")), 1, 3));
      if (qs.has("wls")) state.weighted = qs.get("wls") !== "0" && qs.get("wls") !== "false";
    }

    function detectPreset(st) {
      const ids = Object.keys(PRESETS);
      for (let i = 0; i < ids.length; i++) {
        const id = ids[i];
        const p = PRESETS[id];
        if (
          Math.abs(st.t60 - p.t60) < 1e-3 &&
          st.delta === p.delta &&
          st.taps === p.taps &&
          st.iterations === p.iterations &&
          st.weighted === p.weighted
        ) {
          return id;
        }
      }
      return "";
    }

    let activePreset = detectPreset(state);
    let activeTrack = "dereverb";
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
          url.searchParams.set("t60", state.t60.toFixed(2));
          url.searchParams.set("delta", String(state.delta));
          url.searchParams.set("taps", String(state.taps));
          url.searchParams.set("iters", String(state.iterations));
          url.searchParams.set("wls", state.weighted ? "1" : "0");
          history.replaceState(null, "", url.toString());
        } catch (_) {}
      }
    }

    if (useShell) {
      const shell = ui.mountShell(rootEl, {
        kickerZh: COPY.zh.eyebrow,
        kickerEn: COPY.en.eyebrow,
        titleZh: COPY.zh.title,
        titleEn: COPY.en.title,
        leadZh: COPY.zh.subtitle,
        leadEn: COPY.en.subtitle,
        chapterPage: "07_wpe-dereverberation.html",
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
              t60: state.t60,
              delta: state.delta,
              taps: state.taps,
              iters: state.iterations,
              wls: state.weighted
            }, PARAM_SCHEMA);
          }
        }
      });
      bodyContainer = shell.body;
    }

    let labRoot, elT60, elDelta, elTaps, elIters, elAudio, cvRir, cvSpecIn, cvSpecOut;
    let rafId = 0;
    let debounceTimer = null;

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
      ["dry", "reverb", "dereverb"].forEach((key) => {
        const bytes = encodeWav16(currentSim.signals[key], FS, currentSim.audioGain);
        const blob = new Blob([bytes], { type: "audio/wav" });
        blobUrls[key] = URL.createObjectURL(blob);
      });
      loadTrack(activeTrack, prevTime, wasPlaying);
    }

    function syncControlsFromState() {
      const t = getCopy();
      elT60.value = state.t60.toFixed(2);
      q('[data-out="t60"]').textContent = state.t60.toFixed(2) + " " + t.unitSec;
      elDelta.value = String(state.delta);
      const guardMs = (state.delta * HOP / FS) * 1000.0;
      q('[data-out="delta"]').textContent = state.delta + " " + t.unitFrames + " (" + guardMs.toFixed(0) + " ms)";
      elTaps.value = String(state.taps);
      const spanMs = (state.taps * HOP / FS) * 1000.0;
      q('[data-out="taps"]').textContent = state.taps + " (" + spanMs.toFixed(0) + " ms)";
      elIters.value = String(state.iterations);
      elIters.disabled = !state.weighted;
      q('[data-out="iterations"]').textContent = state.weighted ? (state.iterations + " " + t.unitRounds) : "1 (OLS)";
      qAll("[data-wls]").forEach((btn) => {
        const isWls = btn.dataset.wls === "1";
        btn.setAttribute("aria-pressed", (isWls === state.weighted) ? "true" : "false");
      });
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
        el.className = "wpe-kpi-val" + (cls ? (" " + cls) : "");
      };
      setKpi("direct", m.directPreservationPct.toFixed(1) + "%", m.directPreservationPct >= 75 ? "good" : (m.directPreservationPct < 40 ? "warn" : "info"));
      setKpi("tail", (m.lateTailAttenDb >= 0 ? "+" : "") + m.lateTailAttenDb.toFixed(1) + " dB", m.lateTailAttenDb >= 6 ? "good" : (m.lateTailAttenDb < 2.5 ? "warn" : "info"));
      setKpi("clarity", (m.clarityGainDb >= 0 ? "+" : "") + m.clarityGainDb.toFixed(1) + " dB", m.clarityGainDb >= 4 ? "good" : (m.clarityGainDb < 1.5 ? "warn" : "info"));
      setKpi("window", m.guardMs.toFixed(0) + t.rangeSep + m.predEndMs.toFixed(0) + " ms", state.delta === 0 ? "warn" : "info");

      const diagEl = q("[data-diag]");
      diagEl.textContent = t.diag[m.diagCode] || t.diag.balanced;
      diagEl.classList.toggle("is-warn", m.diagCode === "zero_delta" || m.diagCode === "tight_delta" || m.diagCode === "large_delta");

      const playSec = elAudio ? elAudio.currentTime : 0;
      drawRirTimeline(cvRir, currentSim, t);
      drawSpectrogram(cvSpecIn, currentSim.spectrogram.inDb, currentSim.spectrogram.nBins, currentSim.spectrogram.nFrames, t, playSec, false);
      drawSpectrogram(cvSpecOut, currentSim.spectrogram.outDb, currentSim.spectrogram.nBins, currentSim.spectrogram.nFrames, t, playSec, true);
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
      currentSim = runWpeSimulation(state);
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
        drawSpectrogram(cvSpecIn, currentSim.spectrogram.inDb, currentSim.spectrogram.nBins, currentSim.spectrogram.nFrames, t, elAudio.currentTime, false);
        drawSpectrogram(cvSpecOut, currentSim.spectrogram.outDb, currentSim.spectrogram.nBins, currentSim.spectrogram.nFrames, t, elAudio.currentTime, true);
      }
      rafId = global.requestAnimationFrame(tickPlayhead);
    }

    function mountBodyDom() {
      const t = getCopy();
      const headerHtml = useShell ? "" : `
        <header class="wpe-header">
          <p class="wpe-eyebrow">${escHtml(t.eyebrow)}</p>
          <h2 class="wpe-title">${escHtml(t.title)}</h2>
          <p class="wpe-sub">${escHtml(t.subtitle)}</p>
        </header>
      `;

      bodyContainer.innerHTML = `
        <div class="masp-wpe-lab${useShell ? "" : " is-standalone"}" data-lab-id="${escHtml(LAB_ID)}">
          ${headerHtml}
          <section class="wpe-card">
            <div class="wpe-presets" role="group" aria-label="${escHtml(t.presetLabel)}">
              <span class="wpe-preset-tag">${escHtml(t.presetLabel + t.presetSep)}</span>
              ${t.presets.map((p) => `<button type="button" class="wpe-btn${p.id !== "recommended" ? " warn" : ""}" data-preset="${escHtml(p.id)}" aria-pressed="${p.id === activePreset ? "true" : "false"}">${escHtml(p.label)}</button>`).join("")}
            </div>

            <div class="wpe-ctrl-grid">
              <div class="wpe-ctrl">
                <div class="wpe-ctrl-head">
                  <span>${escHtml(t.t60Label)}</span>
                  <output class="wpe-ctrl-val" data-out="t60"></output>
                </div>
                <input type="range" data-ctrl="t60" min="0.15" max="0.90" step="0.05">
              </div>

              <div class="wpe-ctrl">
                <div class="wpe-ctrl-head">
                  <span>${escHtml(t.deltaLabel)}</span>
                  <output class="wpe-ctrl-val" data-out="delta"></output>
                </div>
                <input type="range" data-ctrl="delta" min="0" max="6" step="1">
              </div>

              <div class="wpe-ctrl">
                <div class="wpe-ctrl-head">
                  <span>${escHtml(t.tapsLabel)}</span>
                  <output class="wpe-ctrl-val" data-out="taps"></output>
                </div>
                <input type="range" data-ctrl="taps" min="1" max="10" step="1">
              </div>

              <div class="wpe-ctrl">
                <div class="wpe-ctrl-head">
                  <span>${escHtml(t.itersLabel)}</span>
                  <output class="wpe-ctrl-val" data-out="iterations"></output>
                </div>
                <input type="range" data-ctrl="iterations" min="1" max="3" step="1">
              </div>

              <div class="wpe-ctrl is-wide">
                <div class="wpe-ctrl-head"><span>${escHtml(t.weightLabel)}</span></div>
                <div class="wpe-mode-toggle" role="group" aria-label="${escHtml(t.weightLabel)}">
                  <button type="button" class="wpe-btn" data-wls="1" aria-pressed="true">${escHtml(t.wlsOn)}</button>
                  <button type="button" class="wpe-btn" data-wls="0" aria-pressed="false">${escHtml(t.olsMode)}</button>
                </div>
              </div>
            </div>
          </section>

          <section class="wpe-card">
            <div class="wpe-metrics">
              <div class="wpe-kpi"><div class="wpe-kpi-label">${escHtml(t.metricDirect)}</div><div class="wpe-kpi-val" data-kpi="direct">—</div></div>
              <div class="wpe-kpi"><div class="wpe-kpi-label">${escHtml(t.metricTail)}</div><div class="wpe-kpi-val" data-kpi="tail">—</div></div>
              <div class="wpe-kpi"><div class="wpe-kpi-label">${escHtml(t.metricClarity)}</div><div class="wpe-kpi-val" data-kpi="clarity">—</div></div>
              <div class="wpe-kpi"><div class="wpe-kpi-label">${escHtml(t.metricWindow)}</div><div class="wpe-kpi-val" data-kpi="window">—</div></div>
            </div>
            <div class="wpe-diag" data-diag></div>
          </section>

          <section class="wpe-card">
            <h3 class="wpe-chart-title">${escHtml(t.audioSection)}</h3>
            <div class="wpe-audio-bar" role="group" aria-label="${escHtml(t.audioSection)}">
              ${t.tracks.map((tr) => `<button type="button" class="wpe-btn" data-track="${escHtml(tr.id)}" aria-pressed="${tr.id === activeTrack ? "true" : "false"}">${escHtml(tr.label)}</button>`).join("")}
            </div>
            <audio controls preload="auto" data-audio></audio>
            <p class="wpe-audio-tip">${escHtml(t.audioTip)}</p>
          </section>

          <section class="wpe-card">
            <h3 class="wpe-chart-title">${escHtml(t.rirTitle)}</h3>
            <p class="wpe-chart-sub">${escHtml(t.rirSub)}</p>
            <div class="wpe-canvas-wrap"><canvas data-canvas="rir"></canvas></div>
          </section>

          <section class="wpe-card">
            <h3 class="wpe-chart-title">${escHtml(t.specTitle)}</h3>
            <p class="wpe-chart-sub">${escHtml(t.specSub)}</p>
            <div class="wpe-spec-grid">
              <div>
                <p class="wpe-spec-col-title">${escHtml(t.specLeft)}</p>
                <div class="wpe-canvas-wrap"><canvas data-canvas="spec-in"></canvas></div>
              </div>
              <div>
                <p class="wpe-spec-col-title">${escHtml(t.specRight)}</p>
                <div class="wpe-canvas-wrap"><canvas data-canvas="spec-out"></canvas></div>
              </div>
            </div>
          </section>
        </div>
      `;

      labRoot = bodyContainer.querySelector(".masp-wpe-lab");
      elT60 = q('[data-ctrl="t60"]');
      elDelta = q('[data-ctrl="delta"]');
      elTaps = q('[data-ctrl="taps"]');
      elIters = q('[data-ctrl="iterations"]');
      elAudio = q("[data-audio]");
      cvRir = q('[data-canvas="rir"]');
      cvSpecIn = q('[data-canvas="spec-in"]');
      cvSpecOut = q('[data-canvas="spec-out"]');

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

      const scheduleManualRecompute = () => {
        activePreset = "";
        updatePresetHighlight();
        syncControlsFromState();
        if (debounceTimer) clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => recompute(true), 24);
      };
      elT60.addEventListener("input", () => { state.t60 = Number(elT60.value); scheduleManualRecompute(); });
      elDelta.addEventListener("input", () => { state.delta = Number(elDelta.value); scheduleManualRecompute(); });
      elTaps.addEventListener("input", () => { state.taps = Number(elTaps.value); scheduleManualRecompute(); });
      elIters.addEventListener("input", () => { state.iterations = Number(elIters.value); scheduleManualRecompute(); });

      qAll("[data-wls]").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.weighted = btn.dataset.wls === "1";
          activePreset = "";
          updatePresetHighlight();
          recompute(true);
        });
      });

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
              window.parent.postMessage({ type: "masp:audio:play", labId: LAB_ID, sourceId: instanceId }, "*");
              window.parent.postMessage({ type: "masp-audio-play", labId: LAB_ID, sourceId: instanceId }, "*");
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
          drawSpectrogram(cvSpecIn, currentSim.spectrogram.inDb, currentSim.spectrogram.nBins, currentSim.spectrogram.nFrames, curT, elAudio.currentTime, false);
          drawSpectrogram(cvSpecOut, currentSim.spectrogram.outDb, currentSim.spectrogram.nBins, currentSim.spectrogram.nFrames, curT, elAudio.currentTime, true);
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
        if (debounceTimer) clearTimeout(debounceTimer);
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

  function autoMount() {
    if (typeof document === "undefined") return;
    const el = document.getElementById("lab-root");
    if (!el || el.dataset.maspMounted === "1") return;
    if (el.dataset.labId && el.dataset.labId !== LAB_ID) return;
    el.dataset.maspMounted = "1";
    initWpeLab(el, {});
  }
  if (typeof document !== "undefined") {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", autoMount);
    else autoMount();
  }

  if (typeof global !== "undefined") {
    global.MaspLabInit = initWpeLab;
    global.MaspWpeLab = { init: initWpeLab, runSimulation: runWpeSimulation, PRESETS, FS, N_SAMPLES, N_FFT, HOP };
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = { init: initWpeLab, MaspLabInit: initWpeLab, runSimulation: runWpeSimulation, PRESETS, FS, N_SAMPLES, N_FFT, HOP };
  }
})(typeof window !== "undefined" ? window : globalThis);
