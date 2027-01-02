/*
 * scripts/labs/wpe_lab.js
 * 第 7 章 · WPE 盲去混响与保护间隔 Δ 交互声学实验室（真实离线音频版）
 * 依赖约定：无缝适配 window.LabDSP（含 loadRealAudioBundle / loadRealMultiChannelWav）与 window.LabUI，
 * 默认异步加载 real_audio/ 离线 16 kHz PCM16 真实录音，在浏览器内直接运行单/多通道 STFT-WPE IRLS 去混响，
 * 并支持与 StoRM/SGMSE+ 官方神经输出及干净参考干声的同增益 A/B 实听对比。
 */
(function (global) {
  "use strict";

  const LAB_ID = "wpe";
  const FS = 16000;
  const N_FFT = 512; // 32 ms
  const HOP = 128;   // 8 ms (75% overlap)
  const N_BINS = (N_FFT >> 1) + 1; // 257
  const MAX_REAL_SEC = 5.0; // 限制单次实时 IRLS 处理时长在 5 s 内以保证交互流畅
  const REAL_MANIFEST_URL = "real_audio/MANIFEST.json";

  // 锁定离线真实录音目录契约（严禁外链，严禁静默回退到合成伪语音）
  const REAL_SAMPLES = {
    storm_real: {
      id: "storm_real",
      files: {
        reverb: "real_audio/wpe_reverb_real.wav",
        storm: "real_audio/wpe_storm_out.wav",
        clean: "real_audio/wpe_clean_ref.wav"
      },
      isMeasuredRirRendered: false,
      labelZh: "① StoRM / SGMSE+ 官方真实去混响配对（含神经 A/B 对照）",
      labelEn: "1. StoRM / SGMSE+ Official Dereverberation Pair (w/ Neural A/B)",
      badgeZh: "真实去混响基准配对",
      badgeEn: "Real Dereverberation Pair",
      datasetZh: "StoRM / SGMSE+ 官方评测配对（混响输入 + StoRM 神经去混响 + 干净参考）",
      datasetEn: "StoRM / SGMSE+ Official Benchmark Pair (Reverb + StoRM Neural + Clean Ref)",
      license: "MIT / Official Demo",
      channelsDescZh: "单通道配对（16 kHz PCM16）",
      channelsDescEn: "Mono Paired (16 kHz PCM16)"
    },
    slr28_4ch: {
      id: "slr28_4ch",
      files: {
        reverb: "real_audio/wpe_slr28_4ch.wav"
      },
      isMeasuredRirRendered: true,
      labelZh: "② 4 通道 OpenSLR SLR28 实测 RIR × AISHELL-3 真实中文语音",
      labelEn: "2. 4-Ch OpenSLR SLR28 Measured RIR × AISHELL-3 Real Mandarin",
      badgeZh: "物理实测 RIR 渲染 · 4 通道多麦",
      badgeEn: "Physical Measured-RIR Rendering · 4-Ch Array",
      datasetZh: "OpenSLR SLR28 物理实测房间冲激响应卷积 AISHELL-3 真实中文人声（物理实测 RIR 渲染）",
      datasetEn: "OpenSLR SLR28 Real-Measured RIR convolved with AISHELL-3 Real Mandarin Speech (Measured-RIR Rendering)",
      license: "Apache-2.0",
      channelsDescZh: "4 通道多麦录音（支持 4ch 多麦 WPE vs 1ch 对比）",
      channelsDescEn: "4-Ch Array Recording (Supports 4-Ch vs 1-Ch WPE)"
    }
  };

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
    const nFrames = signal.length >= N_FFT
      ? Math.floor((signal.length - N_FFT) / HOP) + 1
      : 1;
    const re = new Float64Array(N_BINS * nFrames);
    const im = new Float64Array(N_BINS * nFrames);
    const bufRe = new Float64Array(N_FFT);
    const bufIm = new Float64Array(N_FFT);
    for (let t = 0; t < nFrames; t++) {
      const off = t * HOP;
      for (let n = 0; n < N_FFT; n++) {
        const idx = off + n;
        bufRe[n] = (idx < signal.length ? signal[idx] : 0.0) * HANN_WIN[n];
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

  // ---------- 3. 真实音频冲激响应 / 自相关包络估计与语音活跃区掩蔽 ----------
  // 当存在干净参考 s[n] 时，用频域 Wiener 反卷积估计真实物理房间冲激响应；
  // 当仅有混响录音时，计算真实信号的短时能量自相关衰减轮廓，绝不伪造合成 RIR。
  function estimateEmpiricalRirProfile(reverbSig, cleanRef, sr) {
    const outSamples = Math.round(0.26 * sr); // 260 ms
    const profile = new Float64Array(outSamples);
    let mode = "autocorr";

    if (cleanRef && cleanRef.length >= 2048) {
      mode = "deconv";
      let nFft = 4096;
      const maxLen = Math.min(reverbSig.length, cleanRef.length, 32768);
      while (nFft < maxLen) nFft <<= 1;
      if (nFft > 65536) nFft = 65536;
      const xRe = new Float64Array(nFft);
      const xIm = new Float64Array(nFft);
      const sRe = new Float64Array(nFft);
      const sIm = new Float64Array(nFft);
      const copyN = Math.min(maxLen, nFft);
      for (let i = 0; i < copyN; i++) {
        const w = 0.5 * (1.0 - Math.cos((2.0 * Math.PI * i) / (copyN - 1)));
        xRe[i] = reverbSig[i] * w;
        sRe[i] = cleanRef[i] * w;
      }
      fftRadix2(xRe, xIm, false);
      fftRadix2(sRe, sIm, false);

      let meanS2 = 0;
      for (let k = 0; k < nFft; k++) meanS2 += sRe[k] * sRe[k] + sIm[k] * sIm[k];
      meanS2 /= nFft;
      const reg = Math.max(1e-12, 0.015 * meanS2);

      const hRe = new Float64Array(nFft);
      const hIm = new Float64Array(nFft);
      for (let k = 0; k < nFft; k++) {
        const den = sRe[k] * sRe[k] + sIm[k] * sIm[k] + reg;
        hRe[k] = (xRe[k] * sRe[k] + xIm[k] * sIm[k]) / den;
        hIm[k] = (xIm[k] * sRe[k] - xRe[k] * sIm[k]) / den;
      }
      fftRadix2(hRe, hIm, true);

      // 寻找直达声主峰位置（允许前 40 ms 内轻微对齐偏差）
      const searchEnd = Math.min(Math.round(0.06 * sr), nFft >> 1);
      let peakIdx = 0;
      let peakAbs = 0;
      for (let i = 0; i < searchEnd; i++) {
        const a = Math.abs(hRe[i]);
        if (a > peakAbs) {
          peakAbs = a;
          peakIdx = i;
        }
      }
      const sign = hRe[peakIdx] >= 0 ? 1.0 : -1.0;
      const norm = peakAbs > 1e-12 ? (sign / peakAbs) : 1.0;
      for (let i = 0; i < outSamples; i++) {
        const srcIdx = peakIdx + i;
        profile[i] = srcIdx < nFft ? hRe[srcIdx] * norm : 0.0;
      }
      return { rir: profile, mode };
    }

    // 盲估计：计算归一化频域自相关（FFT-based），真实反映 0～260 ms 的房间混响时间相关尾
    let nFft = 8192;
    const copyN = Math.min(reverbSig.length, 32768);
    while (nFft < copyN * 2 && nFft < 65536) nFft <<= 1;
    const rRe = new Float64Array(nFft);
    const rIm = new Float64Array(nFft);
    const lim = Math.min(copyN, nFft >> 1);
    for (let i = 0; i < lim; i++) rRe[i] = reverbSig[i];
    fftRadix2(rRe, rIm, false);
    for (let k = 0; k < nFft; k++) {
      rRe[k] = rRe[k] * rRe[k] + rIm[k] * rIm[k];
      rIm[k] = 0.0;
    }
    fftRadix2(rRe, rIm, true);
    const r0 = Math.max(1e-12, Math.abs(rRe[0]));
    for (let i = 0; i < outSamples; i++) {
      profile[i] = clamp(rRe[i] / r0, -1.0, 1.0);
    }
    return { rir: profile, mode };
  }

  // 基于真实参考/混响波形自动切分“高能量语音帧”与“音节间混响尾缝隙帧”
  function computeRealSpeechMasks(refOrReverb, sr) {
    const N = refOrReverb.length;
    const win = Math.round(0.024 * sr);
    const step = Math.round(0.008 * sr);
    const nFr = Math.max(1, Math.floor((N - win) / step) + 1);
    const energies = new Float64Array(nFr);
    const sorted = [];
    for (let f = 0; f < nFr; f++) {
      const start = f * step;
      let e = 0;
      for (let i = 0; i < win && start + i < N; i++) {
        const v = refOrReverb[start + i];
        e += v * v;
      }
      energies[f] = e / win;
      sorted.push(energies[f]);
    }
    sorted.sort((a, b) => a - b);
    const p80 = sorted[Math.min(sorted.length - 1, Math.floor(sorted.length * 0.78))] || 1e-9;
    const p25 = sorted[Math.min(sorted.length - 1, Math.floor(sorted.length * 0.28))] || 1e-12;
    const activeTh = Math.max(1e-8, p80 * 0.35);
    const gapTh = Math.max(1e-10, Math.min(activeTh * 0.22, p25 * 2.2));

    const activeMask = new Uint8Array(N);
    const gapMask = new Uint8Array(N);
    let activeCnt = 0;
    let gapCnt = 0;
    for (let f = 0; f < nFr; f++) {
      const start = f * step;
      const end = Math.min(N, start + step);
      if (energies[f] >= activeTh) {
        for (let i = start; i < end; i++) { activeMask[i] = 1; activeCnt++; }
      } else if (energies[f] <= gapTh) {
        for (let i = start; i < end; i++) { gapMask[i] = 1; gapCnt++; }
      }
    }
    // 兜底确保非空掩码（例如极短平稳片段）
    if (activeCnt < 160) {
      for (let i = 0; i < N; i++) activeMask[i] = 1;
    }
    if (gapCnt < 160) {
      const p40 = sorted[Math.floor(sorted.length * 0.40)] || activeTh;
      for (let f = 0; f < nFr; f++) {
        if (energies[f] <= p40) {
          const start = f * step;
          const end = Math.min(N, start + step);
          for (let i = start; i < end; i++) gapMask[i] = 1;
        }
      }
    }
    return { activeMask, gapMask };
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

  // ---------- 5. 纯 JS 单/多通道 STFT-WPE 核心引擎（直接运行于真实录音） ----------
  function normalizeParams(raw) {
    const p = raw || {};
    const sampleId = REAL_SAMPLES[p.sampleId] ? p.sampleId : "storm_real";
    const delta = Math.round(clamp(Number(p.delta !== undefined ? p.delta : 3), 0, 6));
    const taps = Math.round(clamp(Number(p.taps !== undefined ? p.taps : 6), 1, 10));
    const iterations = Math.round(clamp(Number(p.iterations !== undefined ? p.iterations : 3), 1, 3));
    const weighted = p.weighted !== undefined ? Boolean(p.weighted) : true;
    const useMultiCh = p.useMultiCh !== undefined ? Boolean(p.useMultiCh) : true;
    return { sampleId, delta, taps, iterations, weighted, useMultiCh };
  }

  function runWpeOnRealAudio(realData, rawParams) {
    if (!realData || !realData.reverbChannels || !realData.reverbChannels.length) {
      return null;
    }
    const params = normalizeParams(rawParams);
    const { delta, taps, iterations, weighted, useMultiCh } = params;

    const allCh = realData.reverbChannels;
    const availM = allCh.length;
    const activeM = (availM > 1 && useMultiCh) ? Math.min(availM, 4) : 1;
    const maxSamples = Math.round(MAX_REAL_SEC * FS);
    let nSamples = Math.min(allCh[0].length, maxSamples);
    if (realData.cleanRef) nSamples = Math.min(nSamples, realData.cleanRef.length);
    if (realData.stormOut) nSamples = Math.min(nSamples, realData.stormOut.length);

    const channels = [];
    for (let m = 0; m < activeM; m++) {
      channels.push(allCh[m].subarray(0, nSamples));
    }
    const reverb0 = channels[0];
    const cleanRef = realData.cleanRef ? realData.cleanRef.subarray(0, nSamples) : null;
    const stormOut = realData.stormOut ? realData.stormOut.subarray(0, nSamples) : null;
    const durationSec = nSamples / FS;

    // 多麦等权平均对照（用于 4ch 样本的未去混响对比）
    let chAvg = null;
    if (availM > 1) {
      chAvg = new Float64Array(nSamples);
      const invM = 1.0 / availM;
      for (let m = 0; m < availM; m++) {
        const cm = allCh[m];
        for (let i = 0; i < nSamples; i++) chAvg[i] += cm[i] * invM;
      }
    }

    // 1. 多通道 STFT 分析
    const stfts = channels.map((sig) => computeStft(sig));
    const nFrames = stfts[0].nFrames;
    const nBins = stfts[0].nBins;
    const inRe0 = stfts[0].re;
    const inIm0 = stfts[0].im;
    const outRe = new Float64Array(inRe0);
    const outIm = new Float64Array(inIm0);

    // 2. 单/多通道 WPE IRLS（M * K 维度回归向量预测通道 0 晚期混响）
    const dim = activeM * taps;
    const tStart = delta + taps - 1;
    const effectiveIters = weighted ? iterations : 1;
    const relDiagLoading = activeM > 1 ? 8.0e-4 : 3.0e-4;

    const weights = new Float64Array(nFrames);
    const framePow = new Float64Array(nFrames);
    const rMatRe = new Float64Array(dim * dim);
    const rMatIm = new Float64Array(dim * dim);
    const pVecRe = new Float64Array(dim);
    const pVecIm = new Float64Array(dim);
    const regRe = new Float64Array(dim);
    const regIm = new Float64Array(dim);

    // 记录每个延迟抽头 k 的平均预测滤波器能量，用于真实 RIR 轴可视化
    const tapEnergy = new Float64Array(taps);

    if (nFrames > tStart) {
      for (let f = 0; f < nBins; f++) {
        const base = f * nFrames;
        let maxPow = 0.0;
        for (let t = 0; t < nFrames; t++) {
          const r = inRe0[base + t];
          const im = inIm0[base + t];
          const pw = r * r + im * im;
          if (pw > maxPow) maxPow = pw;
        }
        if (maxPow < 1e-14) continue;
        const powFloor = 2.0e-3 * maxPow;

        let lastGRe = null;
        let lastGIm = null;

        for (let it = 0; it < effectiveIters; it++) {
          if (!weighted) {
            weights.fill(1.0);
          } else {
            let minSmoothed = Infinity;
            for (let t = tStart; t < nFrames; t++) {
              let sumP = 0.0;
              let cnt = 0;
              for (let s = -1; s <= 1; s++) {
                const tm = t + s;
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
            const xr = inRe0[base + t];
            const xi = inIm0[base + t];

            // 组装当前帧的多通道延迟回归向量 [m=0..M-1, k=0..K-1]
            let idxD = 0;
            for (let m = 0; m < activeM; m++) {
              const mRe = stfts[m].re;
              const mIm = stfts[m].im;
              for (let k = 0; k < taps; k++) {
                const tk = base + (t - delta - k);
                regRe[idxD] = mRe[tk];
                regIm[idxD] = mIm[tk];
                idxD++;
              }
            }

            for (let i = 0; i < dim; i++) {
              const ai = regRe[i];
              const bi = regIm[i];
              pVecRe[i] += w * (ai * xr + bi * xi);
              pVecIm[i] += w * (bi * xr - ai * xi);

              const rowOff = i * dim;
              for (let j = i; j < dim; j++) {
                const aj = regRe[j];
                const bj = regIm[j];
                rMatRe[rowOff + j] += w * (ai * aj + bi * bj);
                rMatIm[rowOff + j] += w * (bi * aj - ai * bj);
              }
            }
          }

          let trace = 0.0;
          for (let i = 0; i < dim; i++) {
            trace += rMatRe[i * dim + i];
            for (let j = i + 1; j < dim; j++) {
              rMatRe[j * dim + i] = rMatRe[i * dim + j];
              rMatIm[j * dim + i] = -rMatIm[i * dim + j];
            }
          }
          const load = relDiagLoading * (trace / dim) + 1e-12;
          for (let i = 0; i < dim; i++) {
            rMatRe[i * dim + i] += load;
          }

          const sol = solveComplexLinearSystem(rMatRe, rMatIm, pVecRe, pVecIm, dim);
          if (!sol.ok) break;
          lastGRe = sol.re;
          lastGIm = sol.im;

          for (let t = tStart; t < nFrames; t++) {
            let predRe = 0.0;
            let predIm = 0.0;
            let idxD = 0;
            for (let m = 0; m < activeM; m++) {
              const mRe = stfts[m].re;
              const mIm = stfts[m].im;
              for (let k = 0; k < taps; k++) {
                const tk = base + (t - delta - k);
                const aj = mRe[tk];
                const bj = mIm[tk];
                const ur = lastGRe[idxD];
                const ui = lastGIm[idxD];
                predRe += ur * aj + ui * bj;
                predIm += ur * bj - ui * aj;
                idxD++;
              }
            }
            outRe[base + t] = inRe0[base + t] - predRe;
            outIm[base + t] = inIm0[base + t] - predIm;
          }
        }

        if (lastGRe && lastGIm) {
          for (let m = 0; m < activeM; m++) {
            for (let k = 0; k < taps; k++) {
              const idxD = m * taps + k;
              tapEnergy[k] += lastGRe[idxD] * lastGRe[idxD] + lastGIm[idxD] * lastGIm[idxD];
            }
          }
        }
      }
    }

    // 3. ISTFT 还原去混响时域信号
    const dereverb = computeIstft(outRe, outIm, nFrames, nSamples);

    // 4. 并排对数语谱图矩阵（共享 dB 标度，含可选 StoRM 语谱图）
    const stftStorm = stormOut ? computeStft(stormOut) : null;
    const specInDb = new Float32Array(nBins * nFrames);
    const specOutDb = new Float32Array(nBins * nFrames);
    const specStormDb = stftStorm ? new Float32Array(nBins * nFrames) : null;

    let maxSpecPow = 1e-12;
    for (let i = 0; i < nBins * nFrames; i++) {
      const p = inRe0[i] * inRe0[i] + inIm0[i] * inIm0[i];
      if (p > maxSpecPow) maxSpecPow = p;
    }
    const refDb = 10.0 * Math.log10(maxSpecPow);
    for (let i = 0; i < nBins * nFrames; i++) {
      const pIn = inRe0[i] * inRe0[i] + inIm0[i] * inIm0[i] + 1e-12;
      const pOut = outRe[i] * outRe[i] + outIm[i] * outIm[i] + 1e-12;
      specInDb[i] = clamp(10.0 * Math.log10(pIn) - refDb, -62.0, 0.0);
      specOutDb[i] = clamp(10.0 * Math.log10(pOut) - refDb, -62.0, 0.0);
      if (specStormDb && stftStorm) {
        const pSt = stftStorm.re[i] * stftStorm.re[i] + stftStorm.im[i] * stftStorm.im[i] + 1e-12;
        specStormDb[i] = clamp(10.0 * Math.log10(pSt) - refDb, -62.0, 0.0);
      }
    }

    // 5. 真实信号指标计算（无合成真值假设）
    const masks = computeRealSpeechMasks(cleanRef || reverb0, FS);
    const activeMask = masks.activeMask;
    const gapMask = masks.gapMask;

    let pRefActive = 0.0, pRevActive = 0.0, pOutActive = 0.0, dotOutRef = 0.0;
    let pRevGap = 0.0, pOutGap = 0.0, pStormActive = 0.0, pStormGap = 0.0;

    for (let i = 0; i < nSamples; i++) {
      const rV = reverb0[i];
      const oV = dereverb[i];
      const refV = cleanRef ? cleanRef[i] : rV;
      if (activeMask[i]) {
        pRefActive += refV * refV;
        pRevActive += rV * rV;
        pOutActive += oV * oV;
        dotOutRef += oV * refV;
        if (stormOut) pStormActive += stormOut[i] * stormOut[i];
      }
      if (gapMask[i]) {
        pRevGap += rV * rV;
        pOutGap += oV * oV;
        if (stormOut) pStormGap += stormOut[i] * stormOut[i];
      }
    }

    // 直达声保留率：有干净参考时使用活跃帧投影/相关性；无参考时使用活跃帧能量保留比
    let directPreservationPct = 0.0;
    if (cleanRef) {
      const rmsOut = Math.sqrt(Math.max(pOutActive, 1e-12));
      const rmsRef = Math.sqrt(Math.max(pRefActive, 1e-12));
      const energyRatio = Math.min(1.0, Math.sqrt(pOutActive / Math.max(pRevActive, 1e-12)));
      const corr = Math.max(0.0, dotOutRef / (rmsOut * rmsRef));
      // 结合幅值保留与相关度，避免 Δ=0 吞噬信号或仅缩放造成假象
      directPreservationPct = clamp(100.0 * Math.min(1.0, 0.55 * energyRatio + 0.45 * corr * Math.min(1.0, rmsOut / rmsRef)), 0.0, 100.0);
    } else {
      directPreservationPct = clamp(100.0 * Math.sqrt(pOutActive / Math.max(pRevActive, 1e-12)), 0.0, 100.0);
    }

    const rawTailAttenDb = (pRevGap > 1e-12)
      ? clamp(10.0 * Math.log10((pRevGap + 1e-12) / (pOutGap + 1e-12)), -10.0, 45.0)
      : 0.0;

    const contrastInDb = 10.0 * Math.log10((pRevActive + 1e-12) / (pRevGap + 1e-12));
    const contrastOutDb = 10.0 * Math.log10((pOutActive + 1e-12) / (pOutGap + 1e-12));
    const clarityGainDb = clamp(contrastOutDb - contrastInDb, -15.0, 30.0);

    let stormClarityGainDb = null;
    if (stormOut && pStormGap > 1e-12) {
      const contrastStormDb = 10.0 * Math.log10((pStormActive + 1e-12) / (pStormGap + 1e-12));
      stormClarityGainDb = clamp(contrastStormDb - contrastInDb, -15.0, 30.0);
    }

    // 若 Δ=0 吞噬了直达语音本身，从缝隙衰减中扣除活跃段整体坍塌量，避免把“全频段归零”误报为高去混响增益
    const activeDropDb = Math.max(0.0, 10.0 * Math.log10((pRevActive + 1e-12) / (pOutActive + 1e-12)));
    const lateTailAttenDb = (delta === 0)
      ? clamp(rawTailAttenDb - activeDropDb, -15.0, 4.0)
      : rawTailAttenDb;

    const guardMs = (delta * HOP / FS) * 1000.0;
    const predSpanMs = (taps * HOP / FS) * 1000.0;
    const predEndMs = guardMs + predSpanMs;

    let diagCode = "balanced";
    if (delta === 0) diagCode = "zero_delta";
    else if (delta === 1) diagCode = "tight_delta";
    else if (delta >= 5) diagCode = "large_delta";
    else if (!weighted) diagCode = "ols_mode";
    else if (activeM > 1) diagCode = "multich_balanced";

    let globalPeak = 0.0;
    const sigsForGain = [reverb0, dereverb];
    if (cleanRef) sigsForGain.push(cleanRef);
    if (stormOut) sigsForGain.push(stormOut);
    if (chAvg) sigsForGain.push(chAvg);
    for (let s = 0; s < sigsForGain.length; s++) {
      const arr = sigsForGain[s];
      for (let i = 0; i < arr.length; i++) {
        const a = Math.abs(arr[i]);
        if (a > globalPeak) globalPeak = a;
      }
    }
    const audioGain = globalPeak > 1e-9 ? (0.86 / globalPeak) : 1.0;

    // 真实录音冲激响应 / 自相关包络
    const rirEst = estimateEmpiricalRirProfile(reverb0, cleanRef, FS);

    return {
      params,
      activeM,
      availM,
      durationSec,
      nSamples,
      rir: rirEst.rir,
      rirMode: rirEst.mode,
      tapEnergy,
      signals: {
        reverb: reverb0,
        dereverb,
        storm: stormOut,
        clean: cleanRef,
        chAvg
      },
      audioGain,
      spectrogram: {
        inDb: specInDb,
        outDb: specOutDb,
        stormDb: specStormDb,
        nBins,
        nFrames
      },
      metrics: {
        directPreservationPct,
        lateTailAttenDb,
        rawTailAttenDb,
        clarityGainDb,
        stormClarityGainDb,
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
      eyebrow: "第 7 章 · WPE 盲去混响交互实验室（真实离线录音）",
      title: "WPE 盲去混响与保护间隔 Δ 的物理权衡",
      subtitle: "直接加载 16 kHz 离线真实录音在浏览器运行单/多通道 STFT-WPE（窗长 32 ms、帧移 8 ms）：观察保护间隔 Δ 切分实测冲激响应，并实听对比经典线性 WPE 与 StoRM 官方神经去混响。",
      chapterLabel: "阅读第 7 章：盲去混响与 WPE →",
      sampleSectionLabel: "真实录音样本切换",
      loadingMsg: "正在加载 16 kHz 离线真实录音（real_audio/）…",
      fileOriginTitle: "无法加载离线真实录音（检测到 file:// 本地直开或本地服务未启动）",
      fileOriginBody: "浏览器安全策略禁止 file:// 页面通过 fetch() 读取本地 WAV 文件。本实验室严格使用真实录音，不会静默回退到合成假人声。请在仓库根目录运行本地预览服务后再通过 HTTP 打开：",
      retryBtn: "重试加载真实录音",
      presetLabel: "教学预设",
      presetSep: "：",
      rangeSep: "～",
      presets: [
        { id: "recommended", label: "推荐配置 (Δ=3, K=6, WLS)" },
        { id: "zero_delta", label: "致命反例：Δ=0 吃掉直达元音" },
        { id: "large_delta", label: "Δ 过大漏除早中段拖尾 (Δ=6)" }
      ],
      deltaLabel: "保护间隔 Δ",
      tapsLabel: "预测抽头数 K",
      itersLabel: "IRLS 迭代次数",
      weightLabel: "回归加权方式",
      chModeLabel: "阵列通道模式",
      chMode4: "4 通道联合多麦 WPE（推荐）",
      chMode1: "仅单通道 Ch0 WPE（对比）",
      chModeMonoNote: "当前样本为单通道配对（切换到 4ch SLR28 样本可体验多麦 WPE）",
      wlsOn: "加权 WLS（标准 WPE 时变方差）",
      olsMode: "无加权 OLS（等权最小二乘）",
      unitFrames: "帧",
      unitRounds: "轮",
      metricDirect: "活跃语音保留率",
      metricTail: "缝隙拖尾衰减",
      metricClarity: "峰谷清晰度提升",
      metricWindow: "预测剥离窗区间",
      audioSection: "真实音频 A/B 实时试听（同增益 16-bit WAV，切换保持播放进度）",
      tracksStorm: [
        { id: "reverb", label: "真实混响输入 x[n]" },
        { id: "dereverb", label: "浏览器实时 WPE 输出 z[n]" },
        { id: "storm", label: "StoRM 官方神经输出（A/B）" },
        { id: "clean", label: "干净参考干声 s[n]" }
      ],
      tracksSlr28: [
        { id: "reverb", label: "实测 RIR 混响输入 Ch0" },
        { id: "dereverb", label: "浏览器实时 WPE 输出 z[n]" },
        { id: "chAvg", label: "4 麦直接平均（无 WPE）" }
      ],
      audioTipStorm: "提示：对比「真实混响输入」「浏览器实时 WPE」与「StoRM 官方神经输出」——线性 WPE 极好保留原始音色与零生成幻觉，StoRM 则以扩散生成进一步抹平极深混响尾；切到 Δ=0 反例可听出真实元音被抽空。",
      audioTipSlr28: "提示：本样本为 OpenSLR SLR28 真实实测房间冲激响应卷积 AISHELL-3 真实中文语音（4 通道）。对比「4 通道多麦 WPE」与「单通道 Ch0 WPE」，体会空间自由度如何大幅提升真实去混响效果。",
      rirTitle: "① 真实信号延迟轴与三段物理区间（随 Δ 与 K 实时滑动）",
      rirSubDeconv: "波形为由真实配对（x[n], s[n]）频域反卷积估计的实测房间冲激响应；绿色：直达声主峰；灰色：保护豁免区 [0, Δ·H]；彩色区间：WPE 预测剥离窗 [Δ·H, (Δ+K)·H]。",
      rirSubAutocorr: "波形为真实 4ch 混响语音的归一化自相关衰减轮廓（无独立干声时盲估计）；灰色：保护豁免区 [0, Δ·H]；彩色区间：WPE 预测剥离窗 [Δ·H, (Δ+K)·H]。",
      specTitle: "② 混响输入 vs 去混响输出并排对数语谱图（共享 -62～0 dB 色阶）",
      specSub: "对比左右两图真实音节之间的纵向静音缝隙与共振峰条带；在 StoRM 配对样本下可一键切换右侧查看浏览器 WPE 或 StoRM 神经语谱图。",
      specLeft: "真实混响输入 x[n]",
      specRightWpe: "浏览器实时 WPE 输出 z[n]",
      specRightStorm: "StoRM 官方神经去混响输出",
      specViewWpe: "右图显示：实时 WPE",
      specViewStorm: "右图显示：StoRM 神经",
      rirDirect: "直达主峰",
      rirGuard: "保护豁免区",
      rirPred: "预测剥离窗",
      rirZeroWarn: "保护区归零：预测窗直接撞上真实直达元音！",
      axisTimeMs: "延迟时间 (ms)",
      diag: {
        balanced: "黄金平衡：在真实混响语音上，保护间隔 Δ = 2～4 帧（16～32 ms）避开了短时基音自相关，保住真实元音与共振峰质感，同时用 WLS 加权擦净音节间的晚期混响拖尾。",
        multich_balanced: "多通道 WPE 优势生效：联合利用 4 个麦克风的延迟预测回归向量（dim = 4×K），比单通道拥有更充分的声学自由度，在真实实测 RIR 房间中显著压低晚期拖尾且不损伤中文吐字清晰度。",
        zero_delta: "致命反例（Δ = 0）：保护间隔归零后，回归向量包含当前帧真实语音。最小二乘把真实元音本身也当成可预测信号一并减除，导致活跃语音能量断崖坍塌、听感严重空洞发干！",
        tight_delta: "保护偏窄（Δ = 1 帧 = 8 ms）：8 ms 小于真实语音基音周期与 32 ms 窗重叠范围，预测器开始啃噬稳态元音，建议增大 Δ 至 2～3 帧。",
        large_delta: "Δ 过大漏除早中段拖尾：保护间隔过宽（≥ 40 ms）放过了大量早期至中段墙面反射，真实听感仍带明显厅堂染色，缝隙拖尾衰减缩水。",
        ols_mode: "无加权 OLS 对比：取消 WPE 时变方差反权后，高能量爆破音与重音帧主导了最小二乘拟合，不仅更易损耗直达元音，对静音缝隙中低能量混响尾的清理也弱于标准 WLS（WPE）。"
      }
    },
    en: {
      eyebrow: "Chapter 7 · WPE Blind Dereverberation Lab (Real Offline Audio)",
      title: "WPE Dereverberation & Prediction Delay Δ Trade-Off",
      subtitle: "Runs single/multi-channel STFT-WPE IRLS (32 ms window, 8 ms hop) directly on real 16 kHz offline recordings in your browser, with A/B audition against StoRM neural dereverberation and clean reference speech.",
      chapterLabel: "Read Chapter 7: Blind Dereverberation & WPE →",
      sampleSectionLabel: "Real Recording Sample",
      loadingMsg: "Loading real 16 kHz offline recordings (real_audio/)…",
      fileOriginTitle: "Cannot Load Offline Real Audio (file:// Restriction or Server Not Running)",
      fileOriginBody: "Browsers block fetch() on local WAV files when opened via file://. This lab uses real recordings strictly and never silently falls back to synthetic speech. Start the local server from the repo root and open over HTTP:",
      retryBtn: "Retry Loading Real Audio",
      presetLabel: "Teaching Presets",
      presetSep: ":",
      rangeSep: "–",
      presets: [
        { id: "recommended", label: "Recommended (Δ=3, K=6, WLS)" },
        { id: "zero_delta", label: "Counterexample: Δ=0 Eats Direct Vowels" },
        { id: "large_delta", label: "Oversized Δ Misses Early Tail (Δ=6)" }
      ],
      deltaLabel: "Prediction Delay Δ",
      tapsLabel: "Prediction Taps K",
      itersLabel: "IRLS Iterations",
      weightLabel: "Regression Weighting",
      chModeLabel: "Array Channel Mode",
      chMode4: "4-Ch Multi-Mic WPE (Recommended)",
      chMode1: "Single-Ch Ch0 WPE (Compare)",
      chModeMonoNote: "Current sample is mono paired (switch to 4-ch SLR28 to test multi-mic WPE)",
      wlsOn: "Weighted WLS (Standard WPE)",
      olsMode: "Unweighted OLS (Equal Weights)",
      unitFrames: "fr",
      unitRounds: "iters",
      metricDirect: "Active Speech Retention",
      metricTail: "Gap Tail Attenuation",
      metricClarity: "Peak/Gap Clarity Gain",
      metricWindow: "Prediction Window",
      audioSection: "Real-Audio A/B Audition (Shared-Gain 16-bit WAV, Preserves Playback Time)",
      tracksStorm: [
        { id: "reverb", label: "Real Reverb Input x[n]" },
        { id: "dereverb", label: "Browser Live WPE z[n]" },
        { id: "storm", label: "StoRM Official Neural (A/B)" },
        { id: "clean", label: "Clean Reference s[n]" }
      ],
      tracksSlr28: [
        { id: "reverb", label: "Measured-RIR Reverb Ch0" },
        { id: "dereverb", label: "Browser Live WPE z[n]" },
        { id: "chAvg", label: "4-Mic Simple Average (No WPE)" }
      ],
      audioTipStorm: "Tip: compare Real Reverb Input, Browser Live WPE, and StoRM Official Neural Output—linear WPE preserves natural timbre with zero generative artifacts, while StoRM diffusion removes deeper tails; try Δ=0 to hear direct-vowel cancellation.",
      audioTipSlr28: "Tip: physical measured-RIR rendering (OpenSLR SLR28 real measured RIR × AISHELL-3 real Mandarin speech, 4 channels). Toggle 4-Ch vs 1-Ch WPE to hear the spatial dereverberation advantage.",
      rirTitle: "1 / Empirical Delay Profile & Three-Zone WPE Timeline (Slides Live with Δ, K)",
      rirSubDeconv: "Empirical impulse response deconvolved from the real (x[n], s[n]) pair; green: direct peak; gray: guard band [0, Δ·H]; shaded band: WPE prediction window [Δ·H, (Δ+K)·H].",
      rirSubAutocorr: "Normalized autocorrelation decay profile computed directly from the real 4-ch reverberant speech; gray: guard band [0, Δ·H]; shaded band: WPE prediction window [Δ·H, (Δ+K)·H].",
      specTitle: "2 / Reverb Input vs Dereverberated Output Log-Spectrograms (Shared -62 to 0 dB)",
      specSub: "Compare the vertical inter-syllable gaps and formant bars; on the StoRM pair, toggle the right spectrogram between live browser WPE and official StoRM neural output.",
      specLeft: "Real Reverb Input x[n]",
      specRightWpe: "Browser Live WPE z[n]",
      specRightStorm: "StoRM Official Neural Output",
      specViewWpe: "Right View: Live WPE",
      specViewStorm: "Right View: StoRM Neural",
      rirDirect: "Direct Peak",
      rirGuard: "Guard Band",
      rirPred: "Prediction Window",
      rirZeroWarn: "Zero guard band: prediction hits direct real vowels!",
      axisTimeMs: "Delay (ms)",
      diag: {
        balanced: "Balanced trade-off on real reverberant speech: Δ = 2–4 frames (16–32 ms) clears short-time pitch correlation while WLS strips late tails from real inter-syllable gaps.",
        multich_balanced: "Multi-channel WPE active: jointly regressing across all 4 mics (dim = 4×K) provides richer spatial degrees of freedom on the measured-RIR recording without thinning speech timbre.",
        zero_delta: "Fatal counterexample (Δ = 0): zero guard delay exposes the current direct speech frame to least squares, cancelling real vowels and collapsing active speech energy.",
        tight_delta: "Guard band too narrow (Δ = 1 frame = 8 ms): 8 ms overlaps real vowel periodicity and 32 ms window leakage, thinning timbre. Prefer 2–3 frames.",
        large_delta: "Oversized Δ (≥ 40 ms): an overly wide guard band exempts early-to-mid wall reflections, leaving audible room coloration.",
        ols_mode: "Unweighted OLS mode: without inverse time-varying variance weights, loud speech bursts dominate the fit and weaken late-tail cleanup."
      }
    }
  };

  const PRESETS = {
    recommended: { delta: 3, taps: 6, iterations: 3, weighted: true },
    zero_delta:  { delta: 0, taps: 6, iterations: 2, weighted: true },
    large_delta: { delta: 6, taps: 4, iterations: 3, weighted: true }
  };

  const PARAM_SCHEMA = {
    sample: { type: "string", default: "storm_real", options: ["storm_real", "slr28_4ch"] },
    delta:  { type: "number", default: 3, min: 0, max: 6, integer: true },
    taps:   { type: "number", default: 6, min: 1, max: 10, integer: true },
    iters:  { type: "number", default: 3, min: 1, max: 3, integer: true },
    wls:    { type: "boolean", default: true },
    mc:     { type: "boolean", default: true }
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
.masp-wpe-lab .wpe-real-bar {
  display: flex;
  flex-direction: column;
  gap: 0.55rem;
  padding-bottom: 0.78rem;
  margin-bottom: 0.78rem;
  border-bottom: 1px dashed var(--line);
}
.masp-wpe-lab .wpe-sample-row { display: flex; flex-wrap: wrap; align-items: center; gap: 0.45rem; }
.masp-wpe-lab .wpe-provenance {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.4rem 0.65rem;
  padding: 0.48rem 0.72rem;
  border-radius: 0.38rem;
  background: #EFF6F4;
  border: 1px solid #C5DDD6;
  font-size: 0.82rem;
  color: #1F3B34;
}
.masp-wpe-lab .wpe-prov-badge {
  display: inline-block;
  padding: 0.1rem 0.48rem;
  border-radius: 999px;
  background: #237263;
  color: #FFFFFF;
  font-size: 0.74rem;
  font-weight: 700;
  white-space: nowrap;
}
.masp-wpe-lab .wpe-prov-badge.is-rir { background: #1F5A92; }
.masp-wpe-lab .wpe-prov-meta { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.77rem; color: #3D524C; }
.masp-wpe-lab .wpe-status-banner {
  padding: 0.85rem 1rem;
  border-radius: 0.45rem;
  margin-bottom: 0.85rem;
  border: 1px solid #C9D9E8;
  border-left: 4px solid var(--a);
  background: #EEF4FA;
  font-size: 0.88rem;
}
.masp-wpe-lab .wpe-status-banner.is-error {
  border-color: #E7BEB0;
  border-left-color: var(--b);
  background: #FDF2EE;
  color: #5C2214;
}
.masp-wpe-lab .wpe-status-banner code {
  display: inline-block;
  margin-top: 0.35rem;
  padding: 0.25rem 0.55rem;
  border-radius: 0.3rem;
  background: #FFFFFF;
  border: 1px solid #E2CEC6;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.84rem;
  color: #181B1F;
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
.masp-wpe-lab button.wpe-btn:hover:not(:disabled) { border-color: var(--a); color: var(--a); }
.masp-wpe-lab button.wpe-btn:disabled { opacity: 0.52; cursor: not-allowed; }
.masp-wpe-lab button.wpe-btn[aria-pressed="true"] { background: var(--a); color: #FFFFFF; border-color: var(--a); font-weight: 700; }
.masp-wpe-lab button.wpe-btn.warn[aria-pressed="true"] { background: var(--b); border-color: var(--b); }
.masp-wpe-lab button.wpe-btn.ok[aria-pressed="true"] { background: var(--ok); border-color: var(--ok); }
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
.masp-wpe-lab .wpe-mode-toggle { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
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
.masp-wpe-lab .wpe-spec-col-head { display: flex; justify-content: space-between; align-items: center; gap: 0.4rem; margin-bottom: 0.32rem; flex-wrap: wrap; }
.masp-wpe-lab .wpe-spec-col-title { font-size: 0.83rem; font-weight: 700; color: #26292E; margin: 0; }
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

  // ---------- 9. Canvas 绘图：实测 RIR 三段物理时间轴 & 并排对数语谱图 ----------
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
      if (msCenter <= 2.5) ctx.fillStyle = "#237263";
      else if (msCenter < guardMs) ctx.fillStyle = "#6F6A62";
      else if (msCenter <= predEndMs) ctx.fillStyle = delta === 0 ? "#B84A2E" : "#1F5A92";
      else ctx.fillStyle = "#9C9488";

      const yTop = midY - clamp(hi, -1.0, 1.0) * yScale;
      const yBot = midY - clamp(lo, -1.0, 1.0) * yScale;
      ctx.fillRect(pad.l + col, yTop, 1.35, Math.max(1.2, yBot - yTop));
    }

    // 绘制实际学到的 WPE 预测抽头能量柱（真实反映浏览器 WPE 正在剥离哪个延迟段的混响）
    if (sim.tapEnergy && sim.tapEnergy.length === taps) {
      let maxTE = 0;
      for (let k = 0; k < taps; k++) if (sim.tapEnergy[k] > maxTE) maxTE = sim.tapEnergy[k];
      if (maxTE > 1e-12) {
        const barW = Math.max(3, (xMap(8.0) - xMap(0)) * 0.55);
        for (let k = 0; k < taps; k++) {
          const tapMs = (delta + k) * (HOP / FS) * 1000.0;
          if (tapMs > maxMs) break;
          const bx = xMap(tapMs);
          const bh = (sim.tapEnergy[k] / maxTE) * (ph * 0.24);
          ctx.fillStyle = delta === 0 ? "rgba(184, 74, 46, 0.45)" : "rgba(31, 90, 146, 0.42)";
          ctx.fillRect(bx, pad.t + ph - bh, barW, bh);
        }
      }
    }

    ctx.font = "650 11px system-ui, sans-serif";
    ctx.textBaseline = "top";
    if (delta === 0) {
      const warnTxt = "⚠ " + t.rirZeroWarn;
      const bw = Math.min(pw - 12, Math.ceil(ctx.measureText(warnTxt).width) + 18);
      const bh = 22;
      const bx = pad.l + 6;
      const by = pad.t + 6;
      ctx.save();
      ctx.fillStyle = "rgba(253, 242, 238, 0.96)";
      ctx.strokeStyle = "#B84A2E";
      ctx.lineWidth = 1.2;
      ctx.fillRect(bx, by, bw, bh);
      ctx.strokeRect(bx, by, bw, bh);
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

  function drawSpectrogram(canvas, dbMatrix, nBins, nFrames, durationSec, playheadSec, showColorbar) {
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

    if (typeof document !== "undefined" && dbMatrix && nFrames > 0) {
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

    const dur = Math.max(0.1, durationSec || 2.5);
    if (playheadSec > 0 && playheadSec < dur) {
      const px = pad.l + (playheadSec / dur) * pw;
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
    const stepS = dur > 4.0 ? 1.0 : 0.5;
    for (let s = 0; s <= dur + 1e-6; s += stepS) {
      const xx = pad.l + (Math.min(s, dur) / dur) * pw;
      ctx.textAlign = Math.abs(s - dur) < 0.15 ? "right" : (s === 0 ? "left" : "center");
      ctx.fillText(s.toFixed(1) + "s", xx, pad.t + ph + 5);
    }
  }

  // ---------- 10. 真实离线录音加载器（通过 LabDSP.loadRealAudioBundle / loadRealMultiChannelWav） ----------
  function findManifestMeta(bundle, url) {
    if (!bundle || !Array.isArray(bundle.allEntries)) return null;
    const targetName = url.split("/").pop();
    for (let i = 0; i < bundle.allEntries.length; i++) {
      const entry = bundle.allEntries[i];
      if (entry.url && entry.url.split("/").pop() === targetName) return entry;
      if (entry.files) {
        const keys = Object.keys(entry.files);
        for (let j = 0; j < keys.length; j++) {
          if (entry.files[keys[j]].split("/").pop() === targetName) return entry;
        }
      }
    }
    return null;
  }

  // ---------- 11. 标准挂载入口 window.MaspLabInit ----------
  function initWpeLab(rootEl, opts) {
    if (!rootEl) return null;
    ensureStyles();
    const ui = getUI();
    const dsp = getDSP();
    const options = opts || {};

    let lang = "zh";
    if (options.lang === "en") lang = "en";
    else if (typeof ui.getLang === "function") lang = ui.getLang() === "en" ? "en" : "zh";
    else if (typeof location !== "undefined" && new URLSearchParams(location.search).get("lang") === "en") lang = "en";

    if (typeof ui.initEmbed === "function") {
      try { ui.initEmbed(LAB_ID); } catch (_) {}
    }

    const state = Object.assign({ sampleId: "storm_real", useMultiCh: true }, PRESETS.recommended);
    if (typeof location !== "undefined") {
      const qs = new URLSearchParams(location.search);
      if (qs.has("sample") && REAL_SAMPLES[qs.get("sample")]) state.sampleId = qs.get("sample");
      if (qs.has("delta")) state.delta = Math.round(clamp(Number(qs.get("delta")), 0, 6));
      if (qs.has("taps")) state.taps = Math.round(clamp(Number(qs.get("taps")), 1, 10));
      if (qs.has("iters")) state.iterations = Math.round(clamp(Number(qs.get("iters")), 1, 3));
      if (qs.has("wls")) state.weighted = qs.get("wls") !== "0" && qs.get("wls") !== "false";
      if (qs.has("mc")) state.useMultiCh = qs.get("mc") !== "0" && qs.get("mc") !== "false";
    }

    function detectPreset(st) {
      const ids = Object.keys(PRESETS);
      for (let i = 0; i < ids.length; i++) {
        const id = ids[i];
        const p = PRESETS[id];
        if (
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
    let rightSpecMode = "wpe"; // "wpe" | "storm"
    let currentSim = null;
    let manifestBundle = null;
    let loadStatus = "loading"; // "loading" | "ready" | "error"
    let loadErrorMsg = "";
    let loadSeq = 0;
    const loadedCache = {};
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
          url.searchParams.set("sample", state.sampleId);
          url.searchParams.set("delta", String(state.delta));
          url.searchParams.set("taps", String(state.taps));
          url.searchParams.set("iters", String(state.iterations));
          url.searchParams.set("wls", state.weighted ? "1" : "0");
          url.searchParams.set("mc", state.useMultiCh ? "1" : "0");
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
        chapterPage: "07_wpe-dereverberation.html",
        chapterLabelZh: COPY.zh.chapterLabel,
        chapterLabelEn: COPY.en.chapterLabel,
        onLangChange: function (newLang) {
          lang = newLang === "en" ? "en" : "zh";
          mountBodyDom();
          if (loadStatus === "ready" && loadedCache[state.sampleId]) {
            recompute(true);
          } else {
            renderStatusBanner();
          }
        },
        onCopyLink: function (btn) {
          syncUrlState();
          if (typeof ui.copyShareLink === "function") {
            ui.copyShareLink(btn, {
              sample: state.sampleId,
              delta: state.delta,
              taps: state.taps,
              iters: state.iterations,
              wls: state.weighted,
              mc: state.useMultiCh
            }, PARAM_SCHEMA);
          }
        }
      });
      bodyContainer = shell.body;
    }

    let labRoot, elDelta, elTaps, elIters, elAudio, cvRir, cvSpecIn, cvSpecOut;
    let rafId = 0;
    let debounceTimer = null;

    function q(sel) { return labRoot ? labRoot.querySelector(sel) : null; }
    function qAll(sel) { return labRoot ? Array.from(labRoot.querySelectorAll(sel)) : []; }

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
      if (!blobUrls[trackKey]) {
        trackKey = blobUrls.dereverb ? "dereverb" : Object.keys(blobUrls)[0];
      }
      if (!trackKey) return;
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
      const keys = ["reverb", "dereverb", "storm", "clean", "chAvg"];
      for (let i = 0; i < keys.length; i++) {
        const key = keys[i];
        const sig = currentSim.signals[key];
        if (!sig) continue;
        const bytes = encodeWav16(sig, FS, currentSim.audioGain);
        const blob = new Blob([bytes], { type: "audio/wav" });
        blobUrls[key] = URL.createObjectURL(blob);
      }
      loadTrack(activeTrack, prevTime, wasPlaying);
    }

    function renderStatusBanner() {
      const box = q("[data-status-box]");
      if (!box) return;
      const t = getCopy();
      if (loadStatus === "loading") {
        box.hidden = false;
        box.className = "wpe-status-banner";
        box.textContent = t.loadingMsg;
      } else if (loadStatus === "error") {
        box.hidden = false;
        box.className = "wpe-status-banner is-error";
        box.innerHTML =
          "<strong>" + escHtml(t.fileOriginTitle) + "</strong><br>" +
          escHtml(t.fileOriginBody) + "<br>" +
          "<code>python scripts/serve_site.py</code>" +
          (loadErrorMsg ? '<div style="margin-top:0.35rem;font-size:0.78rem;opacity:0.82;">' + escHtml(loadErrorMsg) + "</div>" : "") +
          '<div style="margin-top:0.5rem;"><button type="button" class="wpe-btn" data-action="retry-load">' + escHtml(t.retryBtn) + "</button></div>";
        const retry = box.querySelector('[data-action="retry-load"]');
        if (retry) {
          retry.addEventListener("click", () => {
            delete loadedCache[state.sampleId];
            loadRealSample(state.sampleId);
          });
        }
      } else {
        box.hidden = true;
        box.textContent = "";
      }
      notifyEmbedHeight();
    }

    function renderProvenanceBadge() {
      const prov = q("[data-provenance]");
      if (!prov) return;
      const meta = REAL_SAMPLES[state.sampleId] || REAL_SAMPLES.storm_real;
      const loaded = loadedCache[state.sampleId];
      const mEntry = loaded ? loaded.manifestEntry : null;
      const datasetTxt = (mEntry && mEntry.dataset)
        ? (lang === "en" ? (mEntry.labelEn || meta.datasetEn) + " · " + mEntry.dataset : (mEntry.labelZh || meta.datasetZh) + " · " + mEntry.dataset)
        : (lang === "en" ? meta.datasetEn : meta.datasetZh);
      const licTxt = (mEntry && mEntry.license) ? mEntry.license : meta.license;
      const chInfo = loaded
        ? (loaded.numChannels + " ch · " + (loaded.sampleRate / 1000).toFixed(0) + " kHz · " + loaded.durationSec.toFixed(2) + " s")
        : (lang === "en" ? meta.channelsDescEn : meta.channelsDescZh);

      prov.innerHTML =
        '<span class="wpe-prov-badge' + (meta.isMeasuredRirRendered ? " is-rir" : "") + '">' +
        escHtml(lang === "en" ? meta.badgeEn : meta.badgeZh) + "</span>" +
        "<span>" + escHtml(datasetTxt) + "</span>" +
        '<span class="wpe-prov-meta">[' + escHtml(licTxt) + " · " + escHtml(chInfo) + "]</span>";
    }

    function syncControlsFromState() {
      if (!labRoot) return;
      const t = getCopy();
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
      qAll("[data-sample]").forEach((btn) => {
        btn.setAttribute("aria-pressed", btn.dataset.sample === state.sampleId ? "true" : "false");
      });
      const isMultiSample = state.sampleId === "slr28_4ch";
      qAll("[data-mc]").forEach((btn) => {
        btn.disabled = !isMultiSample;
        const wantMc = btn.dataset.mc === "1";
        btn.setAttribute("aria-pressed", (isMultiSample && wantMc === state.useMultiCh) ? "true" : "false");
      });
      const mcNote = q("[data-mc-note]");
      if (mcNote) mcNote.hidden = isMultiSample;
      renderProvenanceBadge();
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
        if (!el) return;
        el.textContent = text;
        el.className = "wpe-kpi-val" + (cls ? (" " + cls) : "");
      };
      setKpi("direct", m.directPreservationPct.toFixed(1) + "%", m.directPreservationPct >= 70 ? "good" : (m.directPreservationPct < 45 ? "warn" : "info"));
      setKpi("tail", (m.lateTailAttenDb >= 0 ? "+" : "") + m.lateTailAttenDb.toFixed(1) + " dB", m.lateTailAttenDb >= 4 ? "good" : (m.lateTailAttenDb < 1.5 ? "warn" : "info"));
      setKpi("clarity", (m.clarityGainDb >= 0 ? "+" : "") + m.clarityGainDb.toFixed(1) + " dB", m.clarityGainDb >= 2.5 ? "good" : (m.clarityGainDb < 0.8 ? "warn" : "info"));
      setKpi("window", m.guardMs.toFixed(0) + t.rangeSep + m.predEndMs.toFixed(0) + " ms", state.delta === 0 ? "warn" : "info");

      const diagEl = q("[data-diag]");
      let diagText = t.diag[m.diagCode] || t.diag.balanced;
      if (m.stormClarityGainDb !== null && m.diagCode !== "zero_delta") {
        diagText += lang === "en"
          ? (" (StoRM official neural reference peak/gap clarity gain on this clip: " + (m.stormClarityGainDb >= 0 ? "+" : "") + m.stormClarityGainDb.toFixed(1) + " dB.)")
          : ("（同段音频上 StoRM 官方神经去混响参考的峰谷清晰度提升为 " + (m.stormClarityGainDb >= 0 ? "+" : "") + m.stormClarityGainDb.toFixed(1) + " dB，可在下方播放器一键 A/B 对比。）");
      }
      diagEl.textContent = diagText;
      diagEl.classList.toggle("is-warn", m.diagCode === "zero_delta" || m.diagCode === "tight_delta" || m.diagCode === "large_delta");

      const rirSubEl = q("[data-rir-sub]");
      if (rirSubEl) {
        rirSubEl.textContent = currentSim.rirMode === "deconv" ? t.rirSubDeconv : t.rirSubAutocorr;
      }

      const playSec = elAudio ? elAudio.currentTime : 0;
      drawRirTimeline(cvRir, currentSim, t);
      drawSpectrogram(cvSpecIn, currentSim.spectrogram.inDb, currentSim.spectrogram.nBins, currentSim.spectrogram.nFrames, currentSim.durationSec, playSec, false);

      const useStormSpec = rightSpecMode === "storm" && currentSim.spectrogram.stormDb;
      const rightTitleEl = q("[data-spec-right-title]");
      if (rightTitleEl) {
        rightTitleEl.textContent = useStormSpec ? t.specRightStorm : t.specRightWpe;
      }
      drawSpectrogram(
        cvSpecOut,
        useStormSpec ? currentSim.spectrogram.stormDb : currentSim.spectrogram.outDb,
        currentSim.spectrogram.nBins,
        currentSim.spectrogram.nFrames,
        currentSim.durationSec,
        playSec,
        true
      );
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
      const loaded = loadedCache[state.sampleId];
      if (!loaded) {
        renderStatusBanner();
        return;
      }
      currentSim = runWpeOnRealAudio(loaded, state);
      renderStatusBanner();
      renderMetricsAndCharts();
      rebuildAudioBlobs(preserveAudio);
      syncUrlState();
      notifyEmbedHeight();
    }

    async function loadRealSample(sampleId) {
      const seq = ++loadSeq;
      const spec = REAL_SAMPLES[sampleId] || REAL_SAMPLES.storm_real;
      state.sampleId = spec.id;
      rightSpecMode = "wpe";

      if (loadedCache[spec.id]) {
        loadStatus = "ready";
        loadErrorMsg = "";
        mountBodyDom();
        recompute(false);
        return;
      }

      loadStatus = "loading";
      loadErrorMsg = "";
      mountBodyDom();
      renderStatusBanner();

      if (typeof dsp.loadRealMultiChannelWav !== "function") {
        loadStatus = "error";
        loadErrorMsg = "LabDSP.loadRealMultiChannelWav is unavailable.";
        renderStatusBanner();
        return;
      }

      try {
        if (!manifestBundle && typeof dsp.loadRealAudioBundle === "function") {
          try {
            manifestBundle = await dsp.loadRealAudioBundle(REAL_MANIFEST_URL, { labId: LAB_ID });
          } catch (_) {
            manifestBundle = null;
          }
        }

        const fMap = spec.files;
        const tasks = [dsp.loadRealMultiChannelWav(fMap.reverb, FS)];
        if (fMap.storm) tasks.push(dsp.loadRealMultiChannelWav(fMap.storm, FS));
        if (fMap.clean) tasks.push(dsp.loadRealMultiChannelWav(fMap.clean, FS));

        const results = await Promise.all(tasks);
        if (seq !== loadSeq) return;

        const revWav = results[0];
        let idx = 1;
        const stormWav = fMap.storm ? results[idx++] : null;
        const cleanWav = fMap.clean ? results[idx++] : null;

        loadedCache[spec.id] = {
          sampleId: spec.id,
          reverbChannels: revWav.channels,
          stormOut: stormWav ? stormWav.channels[0] : null,
          cleanRef: cleanWav ? cleanWav.channels[0] : null,
          numChannels: revWav.numChannels,
          sampleRate: revWav.sampleRate,
          durationSec: Math.min(revWav.durationSec, MAX_REAL_SEC),
          manifestEntry: findManifestMeta(manifestBundle, fMap.reverb)
        };

        loadStatus = "ready";
        loadErrorMsg = "";
        activeTrack = "dereverb";
        mountBodyDom();
        recompute(false);
      } catch (err) {
        if (seq !== loadSeq) return;
        loadStatus = "error";
        loadErrorMsg = err && err.message ? String(err.message) : String(err);
        currentSim = null;
        renderStatusBanner();
      }
    }

    function tickPlayhead() {
      if (!elAudio || elAudio.paused || elAudio.ended) {
        rafId = 0;
        return;
      }
      if (currentSim) {
        const useStormSpec = rightSpecMode === "storm" && currentSim.spectrogram.stormDb;
        drawSpectrogram(cvSpecIn, currentSim.spectrogram.inDb, currentSim.spectrogram.nBins, currentSim.spectrogram.nFrames, currentSim.durationSec, elAudio.currentTime, false);
        drawSpectrogram(
          cvSpecOut,
          useStormSpec ? currentSim.spectrogram.stormDb : currentSim.spectrogram.outDb,
          currentSim.spectrogram.nBins,
          currentSim.spectrogram.nFrames,
          currentSim.durationSec,
          elAudio.currentTime,
          true
        );
      }
      rafId = global.requestAnimationFrame(tickPlayhead);
    }

    function mountBodyDom() {
      const t = getCopy();
      const isStorm = state.sampleId === "storm_real";
      const trackList = isStorm ? t.tracksStorm : t.tracksSlr28;
      const audioTip = isStorm ? t.audioTipStorm : t.audioTipSlr28;
      const headerHtml = useShell ? "" : `
        <header class="wpe-header">
          <p class="wpe-eyebrow">${escHtml(t.eyebrow)}</p>
          <h2 class="wpe-title">${escHtml(t.title)}</h2>
          <p class="wpe-sub">${escHtml(t.subtitle)}</p>
        </header>
      `;

      const specToggleHtml = isStorm ? `
        <div class="wpe-mode-toggle" role="group">
          <button type="button" class="wpe-btn" style="min-height:28px;padding:0.15rem 0.55rem;font-size:0.78rem;" data-spec-view="wpe" aria-pressed="${rightSpecMode === "wpe" ? "true" : "false"}">${escHtml(t.specViewWpe)}</button>
          <button type="button" class="wpe-btn ok" style="min-height:28px;padding:0.15rem 0.55rem;font-size:0.78rem;" data-spec-view="storm" aria-pressed="${rightSpecMode === "storm" ? "true" : "false"}">${escHtml(t.specViewStorm)}</button>
        </div>
      ` : "";

      bodyContainer.innerHTML = `
        <div class="masp-wpe-lab${useShell ? "" : " is-standalone"}" data-lab-id="${escHtml(LAB_ID)}">
          ${headerHtml}
          <div class="wpe-status-banner" data-status-box hidden></div>
          <section class="wpe-card">
            <div class="wpe-real-bar">
              <div class="wpe-sample-row" role="group" aria-label="${escHtml(t.sampleSectionLabel)}">
                <span class="wpe-preset-tag">${escHtml(t.sampleSectionLabel + t.presetSep)}</span>
                <button type="button" class="wpe-btn ok" data-sample="storm_real" aria-pressed="${state.sampleId === "storm_real" ? "true" : "false"}">${escHtml(lang === "en" ? REAL_SAMPLES.storm_real.labelEn : REAL_SAMPLES.storm_real.labelZh)}</button>
                <button type="button" class="wpe-btn ok" data-sample="slr28_4ch" aria-pressed="${state.sampleId === "slr28_4ch" ? "true" : "false"}">${escHtml(lang === "en" ? REAL_SAMPLES.slr28_4ch.labelEn : REAL_SAMPLES.slr28_4ch.labelZh)}</button>
              </div>
              <div class="wpe-provenance" data-provenance></div>
            </div>

            <div class="wpe-presets" role="group" aria-label="${escHtml(t.presetLabel)}">
              <span class="wpe-preset-tag">${escHtml(t.presetLabel + t.presetSep)}</span>
              ${t.presets.map((p) => `<button type="button" class="wpe-btn${p.id !== "recommended" ? " warn" : ""}" data-preset="${escHtml(p.id)}" aria-pressed="${p.id === activePreset ? "true" : "false"}">${escHtml(p.label)}</button>`).join("")}
            </div>

            <div class="wpe-ctrl-grid">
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

              <div class="wpe-ctrl is-wide">
                <div class="wpe-ctrl-head"><span>${escHtml(t.chModeLabel)}</span></div>
                <div class="wpe-mode-toggle" role="group" aria-label="${escHtml(t.chModeLabel)}">
                  <button type="button" class="wpe-btn" data-mc="1" aria-pressed="true">${escHtml(t.chMode4)}</button>
                  <button type="button" class="wpe-btn" data-mc="0" aria-pressed="false">${escHtml(t.chMode1)}</button>
                  <span style="font-size:0.78rem;color:var(--muted);" data-mc-note>${escHtml(t.chModeMonoNote)}</span>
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
              ${trackList.map((tr) => `<button type="button" class="wpe-btn${tr.id === "storm" ? " ok" : ""}" data-track="${escHtml(tr.id)}" aria-pressed="${tr.id === activeTrack ? "true" : "false"}">${escHtml(tr.label)}</button>`).join("")}
            </div>
            <audio controls preload="auto" data-audio></audio>
            <p class="wpe-audio-tip">${escHtml(audioTip)}</p>
          </section>

          <section class="wpe-card">
            <h3 class="wpe-chart-title">${escHtml(t.rirTitle)}</h3>
            <p class="wpe-chart-sub" data-rir-sub>${escHtml(t.rirSubDeconv)}</p>
            <div class="wpe-canvas-wrap"><canvas data-canvas="rir"></canvas></div>
          </section>

          <section class="wpe-card">
            <h3 class="wpe-chart-title">${escHtml(t.specTitle)}</h3>
            <p class="wpe-chart-sub">${escHtml(t.specSub)}</p>
            <div class="wpe-spec-grid">
              <div>
                <div class="wpe-spec-col-head">
                  <p class="wpe-spec-col-title">${escHtml(t.specLeft)}</p>
                </div>
                <div class="wpe-canvas-wrap"><canvas data-canvas="spec-in"></canvas></div>
              </div>
              <div>
                <div class="wpe-spec-col-head">
                  <p class="wpe-spec-col-title" data-spec-right-title>${escHtml(t.specRightWpe)}</p>
                  ${specToggleHtml}
                </div>
                <div class="wpe-canvas-wrap"><canvas data-canvas="spec-out"></canvas></div>
              </div>
            </div>
          </section>
        </div>
      `;

      labRoot = bodyContainer.querySelector(".masp-wpe-lab");
      elDelta = q('[data-ctrl="delta"]');
      elTaps = q('[data-ctrl="taps"]');
      elIters = q('[data-ctrl="iterations"]');
      elAudio = q("[data-audio]");
      cvRir = q('[data-canvas="rir"]');
      cvSpecIn = q('[data-canvas="spec-in"]');
      cvSpecOut = q('[data-canvas="spec-out"]');

      qAll("[data-sample]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const sid = btn.dataset.sample;
          if (!REAL_SAMPLES[sid] || sid === state.sampleId) return;
          loadRealSample(sid);
        });
      });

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
        debounceTimer = setTimeout(() => recompute(true), 30);
      };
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

      qAll("[data-mc]").forEach((btn) => {
        btn.addEventListener("click", () => {
          if (btn.disabled) return;
          state.useMultiCh = btn.dataset.mc === "1";
          recompute(true);
        });
      });

      qAll("[data-spec-view]").forEach((btn) => {
        btn.addEventListener("click", () => {
          rightSpecMode = btn.dataset.specView === "storm" ? "storm" : "wpe";
          qAll("[data-spec-view]").forEach((b) => {
            b.setAttribute("aria-pressed", b.dataset.specView === rightSpecMode ? "true" : "false");
          });
          if (currentSim) renderMetricsAndCharts();
        });
      });

      qAll("[data-track]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const key = btn.dataset.track;
          const wasPlaying = !elAudio.paused;
          const curSec = elAudio.currentTime || 0;
          if (key === "storm" && state.sampleId === "storm_real") {
            rightSpecMode = "storm";
            qAll("[data-spec-view]").forEach((b) => {
              b.setAttribute("aria-pressed", b.dataset.specView === rightSpecMode ? "true" : "false");
            });
            if (currentSim) renderMetricsAndCharts();
          } else if (key === "dereverb" && state.sampleId === "storm_real") {
            rightSpecMode = "wpe";
            qAll("[data-spec-view]").forEach((b) => {
              b.setAttribute("aria-pressed", b.dataset.specView === rightSpecMode ? "true" : "false");
            });
            if (currentSim) renderMetricsAndCharts();
          }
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
          const useStormSpec = rightSpecMode === "storm" && currentSim.spectrogram.stormDb;
          drawSpectrogram(cvSpecIn, currentSim.spectrogram.inDb, currentSim.spectrogram.nBins, currentSim.spectrogram.nFrames, currentSim.durationSec, elAudio.currentTime, false);
          drawSpectrogram(
            cvSpecOut,
            useStormSpec ? currentSim.spectrogram.stormDb : currentSim.spectrogram.outDb,
            currentSim.spectrogram.nBins,
            currentSim.spectrogram.nFrames,
            currentSim.durationSec,
            elAudio.currentTime,
            true
          );
        }
      });

      syncControlsFromState();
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
    loadRealSample(state.sampleId);

    return {
      id: LAB_ID,
      recompute: () => recompute(false),
      loadSample: (sid) => loadRealSample(sid),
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
    global.MaspWpeLab = {
      init: initWpeLab,
      runSimulation: runWpeOnRealAudio,
      runWpeOnRealAudio,
      REAL_SAMPLES,
      PRESETS,
      FS,
      N_FFT,
      HOP
    };
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      init: initWpeLab,
      MaspLabInit: initWpeLab,
      runSimulation: runWpeOnRealAudio,
      runWpeOnRealAudio,
      REAL_SAMPLES,
      PRESETS,
      FS,
      N_FFT,
      HOP
    };
  }
})(typeof window !== "undefined" ? window : globalThis);
