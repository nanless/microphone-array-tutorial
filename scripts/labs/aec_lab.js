/*
 * scripts/labs/aec_lab.js
 * 第 6 章 · AEC 回声消除、双讲冻结与真实录音对比实验室
 * 默认通过 LabDSP.loadRealAudioBundle('real_audio/MANIFEST.json') 加载三组真实配对录音：
 *   1) AEC-Challenge 真机双讲 (aec_dt_lpb + aec_dt_mic)
 *   2) AEC-Challenge 真机远端单讲 (aec_stfe_lpb + aec_stfe_mic)
 *   3) NKF-AEC 官方论文移动双讲 Demo (nkf_aec_lpb + nkf_aec_mic + nkf_aec_out)
 * 直接在真实录音上运行多分区频域 PBFDAF / IPNLMS / NLMS 与因果 DTD 冻结，
 * 并在 NKF-AEC 样本下同步展示与试听官方论文神经卡尔曼滤波输出。
 */
(function (global) {
  "use strict";

  const LAB_ID = "aec";
  const FS = 16000;
  const MANIFEST_URL = "real_audio/MANIFEST.json";

  // Locked verified real paired WAV catalog (relative offline paths only)
  const REAL_PAIR_FALLBACKS = [
    {
      id: "aec_dt",
      labelZh: "AEC-Challenge · 真机双讲实录（Double-Talk）",
      labelEn: "AEC-Challenge · Real Device Double-Talk",
      dataset: "Microsoft AEC-Challenge (Real Double-Talk)",
      license: "CC BY 4.0",
      files: {
        lpb: "real_audio/aec_dt_lpb.wav",
        mic: "real_audio/aec_dt_mic.wav"
      },
      noteZh: "真实消费级终端双讲录音：远端回声与近端真人语音同时重叠，重点检验 DTD 冻结保护与双讲期残差干净度。",
      noteEn: "Real-device double-talk recording with overlapping far-end echo and near-end human speech; tests DTD freeze protection."
    },
    {
      id: "aec_stfe",
      labelZh: "AEC-Challenge · 真机远端单讲实录（Far-End Single-Talk）",
      labelEn: "AEC-Challenge · Real Device Far-End Single-Talk",
      dataset: "Microsoft AEC-Challenge (Real Far-End Single-Talk)",
      license: "CC BY 4.0",
      files: {
        lpb: "real_audio/aec_stfe_lpb.wav",
        mic: "real_audio/aec_stfe_mic.wav"
      },
      noteZh: "真实设备远端单讲录音（无近端人声）：观测 ERLE 直接等价于真实回声抑制深度，适合对比 PBFDAF、IPNLMS 与 NLMS 的收敛极限。",
      noteEn: "Real-device far-end single-talk recording (no near-end voice): observed ERLE directly reflects echo suppression depth."
    },
    {
      id: "nkf_aec",
      labelZh: "NKF-AEC · 官方论文移动双讲 Demo（含神经输出对照）",
      labelEn: "NKF-AEC · Official Paper Moving Double-Talk (+ Neural Output)",
      dataset: "NKF-AEC Official Paper Demo (Zhang et al., ICASSP 2023)",
      license: "MIT / Official Paper Demo",
      files: {
        lpb: "real_audio/nkf_aec_lpb.wav",
        mic: "real_audio/nkf_aec_mic.wav",
        out: "real_audio/nkf_aec_out.wav"
      },
      noteZh: "包含论文官方神经卡尔曼滤波输出（nkf_aec_out.wav）：可直接在下方曲线与音频播放器中与经典线性 PBFDAF/NLMS 残差逐帧 A/B 对比。",
      noteEn: "Includes official Neural Kalman Filter output (nkf_aec_out.wav) for direct ERLE curve and A/B listening comparison against linear AEC."
    }
  ];

  // ---------- 1. 宿主适配与容错工具 ----------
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

  // ---------- 2. 真实录音粗延迟估计与多算法因果 AEC 核心 ----------
  function fftInPlaceFallback(re, im, inverse) {
    const dsp = getDSP();
    if (typeof dsp.fftInPlace === "function") return dsp.fftInPlace(re, im, inverse);
    const n = re.length;
    for (let i = 1, j = 0; i < n; i++) {
      let bit = n >> 1;
      for (; j & bit; bit >>= 1) j ^= bit;
      j ^= bit;
      if (i < j) {
        let tmp = re[i]; re[i] = re[j]; re[j] = tmp;
        tmp = im[i]; im[i] = im[j]; im[j] = tmp;
      }
    }
    const sign = inverse ? 1 : -1;
    for (let len = 2; len <= n; len <<= 1) {
      const half = len >> 1;
      const angle = (sign * 2 * Math.PI) / len;
      const wStepRe = Math.cos(angle);
      const wStepIm = Math.sin(angle);
      for (let i = 0; i < n; i += len) {
        let wRe = 1.0, wIm = 0.0;
        for (let j = 0; j < half; j++) {
          const uRe = re[i + j], uIm = im[i + j];
          const vRe = re[i + j + half] * wRe - im[i + j + half] * wIm;
          const vIm = re[i + j + half] * wIm + im[i + j + half] * wRe;
          re[i + j] = uRe + vRe;
          im[i + j] = uIm + vIm;
          re[i + j + half] = uRe - vRe;
          im[i + j + half] = uIm - vIm;
          const nextRe = wRe * wStepRe - wIm * wStepIm;
          wIm = wRe * wStepIm + wIm * wStepRe;
          wRe = nextRe;
        }
      }
    }
    if (inverse) {
      for (let i = 0; i < n; i++) { re[i] /= n; im[i] /= n; }
    }
    return { re, im };
  }

  /**
   * Estimates bulk acoustic + hardware round-trip delay (samples: mic lags lpb by lag >= 0)
   * using FFT-based regularized GCC-PHAT over the recording.
   */
  function estimateBulkDelay(far, mic, fs) {
    const N = Math.min(far.length, mic.length, Math.round(6.0 * fs));
    if (N < 512) return 0;
    let nfft = 1;
    while (nfft < N * 2 && nfft < 65536) nfft <<= 1;
    const useLen = Math.min(N, nfft >> 1);
    const xRe = new Float64Array(nfft);
    const xIm = new Float64Array(nfft);
    const dRe = new Float64Array(nfft);
    const dIm = new Float64Array(nfft);
    for (let i = 0; i < useLen; i++) {
      xRe[i] = far[i];
      dRe[i] = mic[i];
    }
    fftInPlaceFallback(xRe, xIm, false);
    fftInPlaceFallback(dRe, dIm, false);

    // Cross-spectrum D(k) * conj(X(k)) -> peak at positive lag when mic is delayed relative to far
    const gRe = new Float64Array(nfft);
    const gIm = new Float64Array(nfft);
    let maxMag = 0;
    for (let k = 0; k < nfft; k++) {
      const re = dRe[k] * xRe[k] + dIm[k] * xIm[k];
      const im = dIm[k] * xRe[k] - dRe[k] * xIm[k];
      const m = Math.hypot(re, im);
      gRe[k] = re;
      gIm[k] = im;
      if (m > maxMag) maxMag = m;
    }
    const floor = Math.max(0.02 * maxMag, 1e-18);
    for (let k = 0; k < nfft; k++) {
      const m = Math.hypot(gRe[k], gIm[k]) + floor;
      // Regularized GCC-PHAT sharply locks onto the direct acoustic echo arrival peak
      gRe[k] /= m;
      gIm[k] /= m;
    }
    fftInPlaceFallback(gRe, gIm, true);

    const maxPosLag = Math.min(Math.round(0.32 * fs), (nfft >> 1) - 1);
    const maxNegLag = Math.min(Math.round(0.10 * fs), (nfft >> 1) - 1);
    let bestLag = 0;
    let bestVal = -Infinity;
    for (let lag = -maxNegLag; lag <= maxPosLag; lag++) {
      const idx = (lag + nfft) % nfft;
      const v = Math.abs(gRe[idx]);
      if (v > bestVal) {
        bestVal = v;
        bestLag = lag;
      }
    }
    return bestLag;
  }

  function normalizeParams(raw) {
    const p = raw || {};
    const algo = (p.algo === "pbfdaf" || p.algo === "nlms" || p.algo === "ipnlms") ? p.algo : "pbfdaf";
    const mu = clamp(Number(p.mu !== undefined ? p.mu : 0.45), 0.05, 1.0);
    const filterLen = Math.round(clamp(Number(p.filterLen !== undefined ? p.filterLen : 512), 64, 1024));
    const dtdEnabled = p.dtdEnabled !== undefined ? Boolean(p.dtdEnabled) : true;
    const clipEnabled = p.clipEnabled !== undefined ? Boolean(p.clipEnabled) : false;
    const clipStrength = clamp(Number(p.clipStrength !== undefined ? p.clipStrength : 0.65), 0.0, 1.0);
    let delayOffset = Math.round(Number(p.delayOffset !== undefined ? p.delayOffset : 0));
    if (delayOffset < -80) delayOffset = -80;
    if (delayOffset > 80) delayOffset = 80;
    const pbfdafNoDiscard = Boolean(p.pbfdafNoDiscard);
    return { algo, mu, filterLen, dtdEnabled, clipEnabled, clipStrength, delayOffset, pbfdafNoDiscard };
  }

  /**
   * Partitioned Block Frequency-Domain Adaptive Filter (PBFDAF, overlap-save)
   * with causal Benesty correlation/energy DTD and optional circular-aliasing breakage mode.
   */
  function runPbfdaf(xFeed, dMic, params, fs) {
    const N = xFeed.length;
    const B = 64;
    const Nfft = B * 2; // 128
    const K = B + 1;    // 65 unique bins
    const P = Math.max(1, Math.ceil(params.filterLen / B));
    const L = P * B;

    const W_re = new Array(P);
    const W_im = new Array(P);
    const X_re = new Array(P);
    const X_im = new Array(P);
    for (let p = 0; p < P; p++) {
      W_re[p] = new Float64Array(K);
      W_im[p] = new Float64Array(K);
      X_re[p] = new Float64Array(K);
      X_im[p] = new Float64Array(K);
    }

    // Scale-invariant energy baselines for real-world recordings of any loudness
    let meanX2 = 0, meanD2 = 0;
    for (let i = 0; i < N; i++) {
      meanX2 += xFeed[i] * xFeed[i];
      meanD2 += dMic[i] * dMic[i];
    }
    meanX2 = Math.max(meanX2 / Math.max(1, N), 1e-8);
    meanD2 = Math.max(meanD2 / Math.max(1, N), 1e-8);

    const psd = new Float64Array(K);
    psd.fill(meanX2 * Nfft * 0.5);
    const xPrev = new Float64Array(B);
    const fftRe = new Float64Array(Nfft);
    const fftIm = new Float64Array(Nfft);
    const yRe = new Float64Array(Nfft);
    const yIm = new Float64Array(Nfft);
    const eRe = new Float64Array(Nfft);
    const eIm = new Float64Array(Nfft);

    const eOut = new Float64Array(N);
    const yHat = new Float64Array(N);
    const frozenFlag = new Uint8Array(N);

    const gammaPsd = 0.85;
    const regEps = meanX2 * Nfft * 0.12;
    const xActiveThr = meanX2 * 0.03;
    const alphaEnv = 0.84;
    let pD = meanD2 * 0.1, pY = meanD2 * 0.01, rDY = 0.0, pX = meanX2 * 0.1, pErrBase = meanD2 * 0.2;
    let hangBlocks = 0;
    const hangMaxBlocks = Math.max(3, Math.round((0.065 * fs) / B));
    let consecFrozen = 0;
    const maxConsecFrozen = Math.max(20, Math.round((0.9 * fs) / B));
    let locked = false;
    let lockCount = 0;
    let frozenSamples = 0;

    const numBlocks = Math.ceil(N / B);
    for (let blk = 0; blk < numBlocks; blk++) {
      const start = blk * B;
      const curLen = Math.min(B, N - start);

      // Shift partition history X[P-1] <- ... <- X[0]
      const oldRe = X_re[P - 1];
      const oldIm = X_im[P - 1];
      for (let p = P - 1; p > 0; p--) {
        X_re[p] = X_re[p - 1];
        X_im[p] = X_im[p - 1];
      }
      X_re[0] = oldRe;
      X_im[0] = oldIm;

      // Build 2B overlap-save input block [xPrev, xCur]
      fftRe.fill(0);
      fftIm.fill(0);
      for (let i = 0; i < B; i++) fftRe[i] = xPrev[i];
      for (let i = 0; i < curLen; i++) {
        const xv = xFeed[start + i];
        fftRe[B + i] = xv;
        xPrev[i] = xv;
      }
      for (let i = curLen; i < B; i++) xPrev[i] = 0;

      fftInPlaceFallback(fftRe, fftIm, false);
      for (let k = 0; k < K; k++) {
        X_re[0][k] = fftRe[k];
        X_im[0][k] = fftIm[k];
      }

      // Frequency-domain filtering Y(k) = sum_p W_p(k) X_p(k)
      yRe.fill(0);
      yIm.fill(0);
      for (let k = 0; k < K; k++) {
        let sr = 0, si = 0;
        for (let p = 0; p < P; p++) {
          const wr = W_re[p][k], wi = W_im[p][k];
          const xr = X_re[p][k], xi = X_im[p][k];
          sr += wr * xr - wi * xi;
          si += wr * xi + wi * xr;
        }
        yRe[k] = sr;
        yIm[k] = si;
        if (k > 0 && k < B) {
          yRe[Nfft - k] = sr;
          yIm[Nfft - k] = -si;
        }
      }
      fftInPlaceFallback(yRe, yIm, true);

      // Overlap-save output extraction (normal: discard first B; breakage bug: take first B circularly aliased!)
      const outOffset = params.pbfdafNoDiscard ? 0 : B;
      let blkD = 0, blkY = 0, blkDY = 0, blkX = 0, blkE = 0;
      for (let i = 0; i < curLen; i++) {
        const dVal = dMic[start + i];
        const yVal = yRe[outOffset + i];
        const eVal = dVal - yVal;
        const xVal = xFeed[start + i];
        yHat[start + i] = yVal;
        eOut[start + i] = eVal;
        blkD += dVal * dVal;
        blkY += yVal * yVal;
        blkDY += dVal * yVal;
        blkX += xVal * xVal;
        blkE += eVal * eVal;
      }
      const invLen = 1.0 / Math.max(1, curLen);
      blkD *= invLen; blkY *= invLen; blkDY *= invLen; blkX *= invLen; blkE *= invLen;

      pD = alphaEnv * pD + (1 - alphaEnv) * blkD;
      pY = alphaEnv * pY + (1 - alphaEnv) * blkY;
      rDY = alphaEnv * rDY + (1 - alphaEnv) * blkDY;
      pX = alphaEnv * pX + (1 - alphaEnv) * blkX;

      const ncc = (pD > 1e-9 && pY > 1e-9) ? (rDY / Math.sqrt(pD * pY)) : 0;
      if (!locked && blk > 14 && ncc > 0.68 && pY > 0.28 * pD) {
        lockCount++;
        if (lockCount > 6) locked = true;
      }

      let isFrozen = false;
      if (params.dtdEnabled) {
        let trigger = false;
        const nearOnly = (pX < meanX2 * 0.025 && pD > meanD2 * 0.12);
        if (locked) {
          const corrDrop = (pD > meanD2 * 0.10 && ncc < 0.45 && pD > 1.85 * pY);
          const errJump = (blkE > Math.max(meanD2 * 0.18, 12.0 * pErrBase)) && (pD > 1.55 * pY) && (ncc < 0.62);
          if (corrDrop || errJump || nearOnly) trigger = true;
        } else if (nearOnly) {
          trigger = true;
        }
        if (trigger && consecFrozen < maxConsecFrozen) hangBlocks = hangMaxBlocks;
        if (hangBlocks > 0) {
          isFrozen = true;
          hangBlocks--;
          consecFrozen++;
        } else {
          consecFrozen = 0;
        }
      }

      if (isFrozen) {
        for (let i = 0; i < curLen; i++) frozenFlag[start + i] = 1;
        frozenSamples += curLen;
        continue;
      }

      if (blkX > xActiveThr) {
        pErrBase = 0.94 * pErrBase + 0.06 * blkE;
      } else {
        continue;
      }

      // Error block FFT: zero-padded first half [0..B-1], error in second half [B..2B-1]
      eRe.fill(0);
      eIm.fill(0);
      for (let i = 0; i < curLen; i++) eRe[B + i] = eOut[start + i];
      fftInPlaceFallback(eRe, eIm, false);

      // Update per-bin PSD and normalized partition weights
      for (let k = 0; k < K; k++) {
        let binP = 0;
        for (let p = 0; p < P; p++) {
          binP += X_re[p][k] * X_re[p][k] + X_im[p][k] * X_im[p][k];
        }
        psd[k] = gammaPsd * psd[k] + (1 - gammaPsd) * binP;
      }

      const muEff = params.mu * 0.55;
      for (let p = 0; p < P; p++) {
        fftRe.fill(0);
        fftIm.fill(0);
        for (let k = 0; k < K; k++) {
          const step = muEff / (psd[k] + regEps * P);
          const xr = X_re[p][k], xi = X_im[p][k];
          const er = eRe[k], ei = eIm[k];
          // conj(X) * E
          const gr = step * (xr * er + xi * ei);
          const gi = step * (xr * ei - xi * er);
          fftRe[k] = gr;
          fftIm[k] = gi;
          if (k > 0 && k < B) {
            fftRe[Nfft - k] = gr;
            fftIm[Nfft - k] = -gi;
          }
        }

        if (params.pbfdafNoDiscard) {
          // Unconstrained update (causes circular wrap-around aliasing)
          for (let k = 0; k < K; k++) {
            W_re[p][k] += fftRe[k];
            W_im[p][k] += fftIm[k];
          }
        } else {
          // Overlap-save gradient constraint: IFFT -> zero second half -> FFT
          fftInPlaceFallback(fftRe, fftIm, true);
          for (let i = B; i < Nfft; i++) fftRe[i] = 0;
          fftIm.fill(0);
          fftInPlaceFallback(fftRe, fftIm, false);
          for (let k = 0; k < K; k++) {
            W_re[p][k] += fftRe[k];
            W_im[p][k] += fftIm[k];
          }
        }
      }
    }

    // Reconstruct time-domain estimated impulse response wHat[0..filterLen-1]
    const wHat = new Float64Array(params.filterLen);
    for (let p = 0; p < P; p++) {
      fftRe.fill(0);
      fftIm.fill(0);
      for (let k = 0; k < K; k++) {
        fftRe[k] = W_re[p][k];
        fftIm[k] = W_im[p][k];
        if (k > 0 && k < B) {
          fftRe[Nfft - k] = W_re[p][k];
          fftIm[Nfft - k] = -W_im[p][k];
        }
      }
      fftInPlaceFallback(fftRe, fftIm, true);
      for (let i = 0; i < B; i++) {
        const idx = p * B + i;
        if (idx < params.filterLen) wHat[idx] = fftRe[i];
      }
    }

    return { eOut, yHat, wHat, frozenFlag, frozenSamples, effectiveLen: L };
  }

  /**
   * Time-domain causal NLMS / IPNLMS on real recordings.
   */
  function runTimeDomainAec(xFeed, dMic, params, fs) {
    const N = xFeed.length;
    const L = params.filterLen;
    const w = new Float64Array(L);
    const gains = new Float64Array(L);
    const xBuf = new Float64Array(L);
    const eOut = new Float64Array(N);
    const yHat = new Float64Array(N);
    const frozenFlag = new Uint8Array(N);

    let meanX2 = 0, meanD2 = 0;
    for (let i = 0; i < N; i++) {
      meanX2 += xFeed[i] * xFeed[i];
      meanD2 += dMic[i] * dMic[i];
    }
    meanX2 = Math.max(meanX2 / Math.max(1, N), 1e-8);
    meanD2 = Math.max(meanD2 / Math.max(1, N), 1e-8);

    const regEps = meanX2 * L * 0.08;
    const xActiveMin = meanX2 * L * 0.03;
    const uniformGain = 0.5 / L;
    const propCoeff = 0.5;
    const gainFloor = 1e-4;

    const alphaEnv = 0.965;
    const alphaBase = 0.996;
    let pD = meanD2 * 0.1, pY = meanD2 * 0.01, rDY = 0.0, pX = meanX2 * 0.1, pErrBase = meanD2 * 0.2;
    let hangCount = 0;
    const hangSamples = Math.round(0.065 * fs);
    let locked = false;
    let lockCounter = 0;
    let frozenSamples = 0;

    let head = 0;
    let xEnergy = 0;
    for (let n = 0; n < N; n++) {
      const oldest = xBuf[head];
      const xNew = xFeed[n];
      xEnergy += xNew * xNew - oldest * oldest;
      if (xEnergy < 0) xEnergy = 0;
      xBuf[head] = xNew;

      let pred = 0;
      let idx = head;
      for (let l = 0; l < L; l++) {
        pred += w[l] * xBuf[idx];
        idx--;
        if (idx < 0) idx = L - 1;
      }

      const dVal = dMic[n];
      const err = dVal - pred;
      yHat[n] = pred;
      eOut[n] = err;

      pD = alphaEnv * pD + (1 - alphaEnv) * (dVal * dVal);
      pY = alphaEnv * pY + (1 - alphaEnv) * (pred * pred);
      rDY = alphaEnv * rDY + (1 - alphaEnv) * (dVal * pred);
      pX = alphaEnv * pX + (1 - alphaEnv) * (xNew * xNew);

      const ncc = (pD > 1e-9 && pY > 1e-9) ? (rDY / Math.sqrt(pD * pY)) : 0;
      if (!locked && n > 2400 && ncc > 0.68 && pY > 0.28 * pD) {
        lockCounter++;
        if (lockCounter > 300) locked = true;
      }

      let isFrozen = false;
      if (params.dtdEnabled) {
        let trigger = false;
        const nearOnly = (pX < meanX2 * 0.025 && pD > meanD2 * 0.12);
        if (locked) {
          if ((pD > meanD2 * 0.10 && ncc < 0.45 && pD > 1.85 * pY) ||
              (err * err > Math.max(meanD2 * 0.22, 14.0 * pErrBase) && pD > 1.55 * pY && ncc < 0.62) ||
              nearOnly) {
            trigger = true;
          }
        } else if (nearOnly) {
          trigger = true;
        }
        if (trigger) hangCount = hangSamples;
        if (hangCount > 0) {
          isFrozen = true;
          hangCount--;
        }
      }

      if (isFrozen) {
        frozenFlag[n] = 1;
        frozenSamples++;
      } else if (xEnergy >= xActiveMin) {
        pErrBase = alphaBase * pErrBase + (1 - alphaBase) * (err * err);
        if (params.algo === "nlms") {
          const step = (params.mu * err) / (xEnergy + regEps);
          let k = head;
          for (let l = 0; l < L; l++) {
            w[l] += step * xBuf[k];
            k--;
            if (k < 0) k = L - 1;
          }
        } else {
          let l1 = 0;
          for (let l = 0; l < L; l++) l1 += Math.abs(w[l]);
          const denomGain = 2.0 * l1 + gainFloor;
          let wEnergy = 0;
          let k = head;
          for (let l = 0; l < L; l++) {
            const g = uniformGain + propCoeff * Math.abs(w[l]) / denomGain;
            gains[l] = g;
            const xv = xBuf[k];
            wEnergy += g * xv * xv;
            k--;
            if (k < 0) k = L - 1;
          }
          const step = (params.mu * err) / (wEnergy + uniformGain * regEps);
          k = head;
          for (let l = 0; l < L; l++) {
            w[l] += step * gains[l] * xBuf[k];
            k--;
            if (k < 0) k = L - 1;
          }
        }
      }

      head++;
      if (head >= L) head = 0;
    }

    return { eOut, yHat, wHat: w, frozenFlag, frozenSamples, effectiveLen: L };
  }

  /**
   * Main real-recording AEC runner.
   * Accepts real signals { farEnd, mic, nkfOut (optional), sampleRate }.
   */
  function runAecSimulation(rawParams, realSignals) {
    const params = normalizeParams(rawParams);
    if (!realSignals || !realSignals.farEnd || !realSignals.mic) {
      throw new Error("Real paired farEnd & mic recordings are required.");
    }
    const fs = realSignals.sampleRate || FS;
    const maxN = Math.min(realSignals.farEnd.length, realSignals.mic.length, Math.round(10.0 * fs));
    const farRaw = new Float64Array(maxN);
    const micRaw = new Float64Array(maxN);
    for (let i = 0; i < maxN; i++) {
      farRaw[i] = realSignals.farEnd[i];
      micRaw[i] = realSignals.mic[i];
    }

    let nkfOut = null;
    if (realSignals.nkfOut && realSignals.nkfOut.length > 0) {
      nkfOut = new Float64Array(maxN);
      const copyN = Math.min(maxN, realSignals.nkfOut.length);
      for (let i = 0; i < copyN; i++) nkfOut[i] = realSignals.nkfOut[i];
    }

    // Estimate true hardware + acoustic bulk delay (can be negative on real drivers!),
    // leaving 32-sample (2 ms) causal pre-margin so the direct echo peak lands cleanly inside causal taps.
    const detectedLag = Number.isFinite(realSignals.bulkDelaySamples)
      ? realSignals.bulkDelaySamples
      : estimateBulkDelay(farRaw, micRaw, fs);
    const autoShift = detectedLag - 32;
    // Positive delayOffset shifts reference further ahead; negative pushes direct peak into non-causal zone
    const totalShift = autoShift - params.delayOffset;

    const xFeed = new Float64Array(maxN);
    for (let n = 0; n < maxN; n++) {
      const src = n - totalShift;
      xFeed[n] = (src >= 0 && src < maxN) ? farRaw[src] : 0.0;
    }

    // Optional nonlinear distortion mismatch demonstration on reference path
    if (params.clipEnabled && params.clipStrength > 1e-4) {
      const drive = 1.0 + 7.5 * params.clipStrength;
      let pRaw = 0, pClip = 0;
      for (let n = 0; n < maxN; n++) {
        const c = Math.tanh(drive * xFeed[n]) / drive;
        pRaw += xFeed[n] * xFeed[n];
        pClip += c * c;
        xFeed[n] = c;
      }
      const matchG = pClip > 1e-12 ? Math.sqrt(pRaw / pClip) : 1.0;
      for (let n = 0; n < maxN; n++) xFeed[n] *= matchG;
    }

    const coreRes = params.algo === "pbfdaf"
      ? runPbfdaf(xFeed, micRaw, params, fs)
      : runTimeDomainAec(xFeed, micRaw, params, fs);

    // Frame-by-frame ERLE (50 ms window, 25 ms hop)
    const winLen = Math.round(0.05 * fs);
    const hopLen = Math.round(0.025 * fs);
    const nFrames = Math.max(1, Math.floor((maxN - winLen) / hopLen) + 1);
    const times = new Float64Array(nFrames);
    const erleObs = new Float64Array(nFrames);
    const erleNkf = nkfOut ? new Float64Array(nFrames) : null;
    const frameFrozenRatio = new Float64Array(nFrames);

    const activeErles = [];
    const activeNkfErles = [];
    let sumDActive = 0, sumEActive = 0, sumNkfActive = 0;

    for (let f = 0; f < nFrames; f++) {
      const start = f * hopLen;
      const end = Math.min(maxN, start + winLen);
      times[f] = (start + 0.5 * (end - start)) / fs;
      let sumD = 0, sumE = 0, sumX = 0, sumNkf = 0, fz = 0;
      for (let i = start; i < end; i++) {
        sumD += micRaw[i] * micRaw[i];
        sumE += coreRes.eOut[i] * coreRes.eOut[i];
        sumX += xFeed[i] * xFeed[i];
        fz += coreRes.frozenFlag[i];
        if (nkfOut) sumNkf += nkfOut[i] * nkfOut[i];
      }
      const frameActive = (sumD > 1e-4 && sumX > 1e-4);
      const floor = 1e-9;
      const curErle = frameActive ? clamp(10 * Math.log10((sumD + floor) / (sumE + floor)), -10, 42) : 0;
      erleObs[f] = curErle;
      frameFrozenRatio[f] = fz / Math.max(1, end - start);
      if (frameActive && times[f] >= 0.35) {
        activeErles.push(curErle);
        sumDActive += sumD;
        sumEActive += sumE;
      }
      if (nkfOut) {
        const curNkf = frameActive ? clamp(10 * Math.log10((sumD + floor) / (sumNkf + floor)), -10, 42) : 0;
        erleNkf[f] = curNkf;
        if (frameActive && times[f] >= 0.35) {
          activeNkfErles.push(curNkf);
          sumNkfActive += sumNkf;
        }
      }
    }

    activeErles.sort((a, b) => a - b);
    const meanErleDb = sumDActive > 1e-9 ? clamp(10 * Math.log10((sumDActive + 1e-12) / (sumEActive + 1e-12)), -10, 45) : 0;
    const p90ErleDb = activeErles.length ? activeErles[Math.min(activeErles.length - 1, Math.floor(activeErles.length * 0.9))] : 0;
    const nkfMeanErleDb = (nkfOut && sumDActive > 1e-9)
      ? clamp(10 * Math.log10((sumDActive + 1e-12) / (sumNkfActive + 1e-12)), -10, 45)
      : null;

    // Locate dominant tap in estimated impulse response wHat
    let peakTapIdx = 0;
    let peakTapVal = 0;
    for (let l = 0; l < coreRes.wHat.length; l++) {
      const a = Math.abs(coreRes.wHat[l]);
      if (a > peakTapVal) { peakTapVal = a; peakTapIdx = l; }
    }

    const freezePct = clamp((coreRes.frozenSamples / Math.max(1, maxN)) * 100.0, 0, 100);

    let diagCode = "healthy";
    if (params.pbfdafNoDiscard && params.algo === "pbfdaf") {
      diagCode = "circular_aliasing";
    } else if (params.delayOffset < -20) {
      diagCode = "noncausal";
    } else if (params.clipEnabled && params.clipStrength >= 0.25) {
      diagCode = "nonlinear_clip";
    } else if (!params.dtdEnabled) {
      diagCode = "dt_no_freeze";
    } else if (params.filterLen <= 128 && meanErleDb < 6.0) {
      diagCode = "under_modeled";
    } else if (nkfOut) {
      diagCode = "nkf_compare";
    }

    // Shared gain across all tracks for honest A/B loudness comparison
    let globalPeak = 0;
    for (let i = 0; i < maxN; i++) {
      let m = Math.max(Math.abs(farRaw[i]), Math.abs(micRaw[i]), Math.abs(coreRes.eOut[i]));
      if (nkfOut) m = Math.max(m, Math.abs(nkfOut[i]));
      if (m > globalPeak) globalPeak = m;
    }
    const audioGain = globalPeak > 1e-9 ? (0.86 / globalPeak) : 1.0;

    return {
      params,
      sampleRate: fs,
      numSamples: maxN,
      durationSec: maxN / fs,
      hasNkfOut: Boolean(nkfOut),
      signals: {
        farEnd: farRaw,
        mic: micRaw,
        residual: coreRes.eOut,
        nkfOut: nkfOut
      },
      audioGain,
      curves: { times, erleObs, erleNkf, frameFrozenRatio },
      taps: {
        wHat: coreRes.wHat,
        peakTapIdx,
        peakTapMs: (peakTapIdx / fs) * 1000,
        detectedLagSamples: detectedLag,
        detectedLagMs: (detectedLag / fs) * 1000,
        autoShiftSamples: autoShift
      },
      metrics: {
        meanErleDb,
        p90ErleDb,
        nkfMeanErleDb,
        detectedLagSamples: detectedLag,
        detectedLagMs: (detectedLag / fs) * 1000,
        peakTapIdx,
        peakTapMs: (peakTapIdx / fs) * 1000,
        freezePct,
        diagCode
      }
    };
  }

  // ---------- 3. 双语文案词典 ----------
  const COPY = {
    zh: {
      eyebrow: "第 6 章 · 声学回声消除交互实验室（真实录音配对）",
      title: "AEC 真实录音回声消除、双讲冻结与神经模型对照",
      subtitle: "默认加载真实设备远端+近端麦配对录音（AEC-Challenge 双讲/单讲 与 NKF-AEC 官方论文移动双讲 Demo），实时运行多分区频域 PBFDAF / IPNLMS / NLMS 与因果 DTD 冻结，并在 NKF-AEC 样本下直接对比官方论文神经输出曲线与听感。",
      chapterLabel: "阅读第 6 章：声学回声消除 →",
      sourceCardTitle: "00 / 真实录音配对选择与数据源铭牌",
      clipLabel: "真实录音配对：",
      retryBtn: "重试加载",
      presetLabel: "教学预设",
      presetSep: "：",
      presets: [
        { id: "real_dt", label: "AEC-Challenge 真机双讲（PBFDAF + DTD）" },
        { id: "real_stfe", label: "AEC-Challenge 真机远端单讲" },
        { id: "real_nkf", label: "NKF-AEC 论文移动双讲（含神经输出对比）" },
        { id: "no_dtd", label: "关闭 DTD：观察双讲发散" },
        { id: "noncausal", label: "人为滞后 -48 样本：非因果截断" },
        { id: "pbfdaf_wrap", label: "破坏演示：PBFDAF 忘记丢前半块" }
      ],
      algoLabel: "线性自适应算法",
      algoPbfdaf: "PBFDAF（多分区频域重叠保留，推荐）",
      algoIpnlms: "IPNLMS（时域稀疏比例加速）",
      algoNlms: "NLMS（经典时域均匀步长）",
      muLabel: "步长 μ",
      lenLabel: "滤波器尾长 L",
      lenUnit: "抽头",
      delayLabel: "人为参考对齐偏差（叠加在自动粗对齐上）",
      delayNeg48: "-48 样本（-3.0 ms，非因果截断）",
      delayNeg20: "-20 样本（-1.25 ms，部分非因果）",
      delayZero: "0 样本（自动粗对齐基准）",
      delayPos32: "+32 样本（+2.0 ms，主峰后移）",
      dtdLabel: "因果双讲检测冻结（DTD）",
      dtdOn: "开启冻结",
      dtdOff: "关闭冻结",
      clipLabel: "附加非线性失配（tanh 软削波注入）",
      pbfdafBugLabel: "PBFDAF 破坏开关（循环混叠）",
      pbfdafBugOn: "忘记丢前半块（开启循环污染）",
      pbfdafBugOff: "正常重叠保留（线性卷积）",
      audioSection: "真实录音 A/B 实时试听（同增益 16-bit WAV，切换保持播放进度）",
      tracks: [
        { id: "farEnd", label: "远端播放参考 lpb x[n]" },
        { id: "mic", label: "麦克风实录混合 mic d[n]" },
        { id: "residual", label: "线性 AEC 残差输出 e[n]" },
        { id: "nkfOut", label: "NKF-AEC 官方论文神经输出" }
      ],
      audioTip: "提示：请先调低音量。在「麦克风实录」与「线性 AEC 残差」之间切换试听；切到 NKF-AEC 样本后，可进一步对比第 4 路「NKF-AEC 官方论文神经输出」。",
      metricMeanErle: "线性 AEC 活跃平均 ERLE",
      metricP90Erle: "线性 AEC 峰值 ERLE (P90)",
      metricLag: "自动检测往返延迟",
      metricPeakTap: "估计回声主峰位置",
      metricFreeze: "DTD 冻结时间占比",
      metricCompareNkf: "NKF-AEC 论文神经输出衰减",
      metricCompareLin: "当前算法 / 覆盖尾长",
      hintMean: "全活跃段能量抑制比",
      hintP90: "单讲稳态收敛深度",
      hintLag: "FFT 互相关粗对齐",
      hintPeak: "估得直达回声抽头",
      hintFreeze: "双讲保护触发比例",
      hintNkf: "官方论文 Demo 参考",
      hintLin: "真实房间路径建模窗口",
      chartErleTitle: "① 真实录音分帧 ERLE 收敛曲线（50 ms 窗）",
      chartErleSub: "蓝实线：当前线性 AEC 观测 ERLE；顶部浅橙条带为因果 DTD 冻结时段。切至 NKF-AEC 样本时同步叠加绿实线（官方论文神经卡尔曼滤波输出）。",
      chartTapsTitle: "② 估计的真实房间回声路径冲激响应 ŵ[ℓ]",
      chartTapsSub: "从真实配对录音收敛得到的线性滤波器抽头（含主反射峰标注）。真实房间无人工真值 h_true；负偏移时左端浅红区代表非因果盲区。",
      tapEndPrefix: "尾长 L=",
      chartWaveTitle: "③ 麦克风实录 d[n] vs. 线性 AEC 残差 e[n]（NKF 样本附论文输出轨）",
      chartWaveSub: "上轨为真机麦克风实录，下轨为线性 AEC 实时消回声输出（NKF-AEC 样本额外绘制第 3 轨官方神经输出）。播放时红色竖线同步指示当前时刻。",
      legendObsErle: "线性 AEC 观测 ERLE",
      legendNkfErle: "NKF-AEC 论文神经输出",
      legendFreeze: "DTD 冻结",
      legendWHat: "估计冲激响应 ŵ[ℓ]",
      legendPeakTap: "主回声峰",
      axisTime: "时间 (s)",
      axisErle: "ERLE (dB)",
      axisTap: "抽头索引 ℓ（样本）",
      waveMicTag: "麦克风实录 mic d[n]",
      waveResTag: "线性 AEC 残差 e[n]",
      waveNkfTag: "NKF-AEC 论文神经输出",
      diag: {
        healthy: "真实录音线性收敛正常：自动粗对齐锁定了真机往返延迟，线性滤波器有效压低了远端回声并在双讲期由 DTD 保护近端人声。可切换不同样本与算法（PBFDAF / IPNLMS / NLMS）对比差异。",
        nkf_compare: "NKF-AEC 论文对照模式：实录中说话人与终端存在移动与双讲非线性残差。观察图 ① 绿线与蓝线及试听第 4 路音频，可直观感受神经卡尔曼滤波（NKF）相比纯线性自适应滤波器在动态路径追踪与残余回声抑制上的优势。",
        dt_no_freeze: "已关闭 DTD 双讲冻结：在真机双讲段，近端人声会直接进入误差项拉偏滤波器权重，导致近端语音被错误抵消或双讲结束后回声反弹。",
        nonlinear_clip: "附加功放非线性失配：对参考信号注入 tanh 软削顶失真后，谐波分量无法被线性滤波器建模，ERLE 显著触顶回落。",
        noncausal: "非因果截断生效：人为滞后参考信号导致真实直达回声主峰滑入 ℓ < 0 的未来区，因果滤波器无法预测未到达的参考样本，回声消除明显失效。",
        circular_aliasing: "PBFDAF 循环混叠破坏：忘记丢弃重叠保留法的前半块并取消梯度投影约束，使 64 样本块尾循环折返污染块首，ERLE 急剧恶化并伴随明显块边界杂音。",
        under_modeled: "滤波尾长偏短：当前抽头数 L 仅覆盖较短房间反射尾，真实房间中后期混响回声未被建模而构成残余底噪。建议拉大 L 至 512～1024 抽头。"
      }
    },
    en: {
      eyebrow: "Chapter 6 · Acoustic Echo Cancellation Interactive Lab (Real Paired Recordings)",
      title: "Real-Audio AEC Convergence, Double-Talk Freeze & Neural Comparison",
      subtitle: "Loads real paired far-end + microphone recordings (AEC-Challenge double-talk/single-talk and the official NKF-AEC moving double-talk demo) to run partitioned-block PBFDAF / IPNLMS / NLMS and causal DTD freeze, with direct NKF-AEC neural output comparison.",
      chapterLabel: "Read Chapter 6: Acoustic Echo Cancellation →",
      sourceCardTitle: "00 / Real Paired Recording Selector & Provenance",
      clipLabel: "Real Recording Pair:",
      retryBtn: "Retry Load",
      presetLabel: "Teaching Presets",
      presetSep: ":",
      presets: [
        { id: "real_dt", label: "AEC-Challenge Real Double-Talk (PBFDAF + DTD)" },
        { id: "real_stfe", label: "AEC-Challenge Real Far-End Single-Talk" },
        { id: "real_nkf", label: "NKF-AEC Moving Double-Talk (+ Neural Ref)" },
        { id: "no_dtd", label: "DTD Off: Double-Talk Divergence" },
        { id: "noncausal", label: "-48 Sample Lag: Non-Causal Cut" },
        { id: "pbfdaf_wrap", label: "Breakage: PBFDAF Circular Aliasing" }
      ],
      algoLabel: "Linear Adaptive Algorithm",
      algoPbfdaf: "PBFDAF (Partitioned Freq-Domain, Recommended)",
      algoIpnlms: "IPNLMS (Time-Domain Proportionate)",
      algoNlms: "NLMS (Classic Time-Domain)",
      muLabel: "Step Size μ",
      lenLabel: "Filter Tail Length L",
      lenUnit: "taps",
      delayLabel: "Manual Reference Offset (on top of auto-align)",
      delayNeg48: "-48 samples (-3.0 ms, Non-causal cut)",
      delayNeg20: "-20 samples (-1.25 ms, Partial non-causal)",
      delayZero: "0 samples (Auto bulk-aligned)",
      delayPos32: "+32 samples (+2.0 ms, Delayed peak)",
      dtdLabel: "Causal Double-Talk Freeze (DTD)",
      dtdOn: "Freeze On",
      dtdOff: "Freeze Off",
      clipLabel: "Extra Nonlinear Mismatch (tanh Soft Clip)",
      pbfdafBugLabel: "PBFDAF Bug (Circular Aliasing)",
      pbfdafBugOn: "Skip Half-Block Discard (Corrupt)",
      pbfdafBugOff: "Normal Overlap-Save (Linear Conv)",
      audioSection: "Real-Audio A/B Listening (Shared-Gain 16-bit WAV, Preserves Playback Time)",
      tracks: [
        { id: "farEnd", label: "Far-End Loopback lpb x[n]" },
        { id: "mic", label: "Real Mic Capture mic d[n]" },
        { id: "residual", label: "Linear AEC Residual e[n]" },
        { id: "nkfOut", label: "NKF-AEC Official Neural Output" }
      ],
      audioTip: "Tip: lower volume first. Switch between Real Mic Capture and Linear AEC Residual; on the NKF-AEC clip, compare track 4 (Official Neural Output) directly.",
      metricMeanErle: "Linear AEC Active ERLE",
      metricP90Erle: "Linear AEC Peak ERLE (P90)",
      metricLag: "Auto-Detected Round-Trip Lag",
      metricPeakTap: "Est. Direct Echo Peak",
      metricFreeze: "DTD Freeze Coverage",
      metricCompareNkf: "NKF-AEC Neural Suppression",
      metricCompareLin: "Active Engine / Tail Span",
      hintMean: "Active-frame energy ratio",
      hintP90: "Steady single-talk depth",
      hintLag: "FFT cross-corr bulk align",
      hintPeak: "Dominant estimated tap",
      hintFreeze: "Double-talk protection",
      hintNkf: "Official paper demo output",
      hintLin: "Real room path span",
      chartErleTitle: "1 / Framewise ERLE Convergence on Real Audio (50 ms window)",
      chartErleSub: "Blue solid: linear AEC observed ERLE; top amber bar: causal DTD freeze. On NKF-AEC, green solid overlays the official Neural Kalman Filter output.",
      chartTapsTitle: "2 / Estimated Real Room Echo Impulse Response ŵ[ℓ]",
      chartTapsSub: "Converged linear filter taps estimated from the real recording pair (with direct peak marker; no synthetic h_true).",
      tapEndPrefix: "Tail L=",
      chartWaveTitle: "3 / Real Mic Capture d[n] vs. Linear AEC Residual e[n] (+ NKF Output)",
      chartWaveSub: "Top: real microphone capture; middle/bottom: linear AEC output (and 3rd lane for official NKF-AEC neural output when available).",
      legendObsErle: "Linear AEC ERLE",
      legendNkfErle: "NKF-AEC Neural Output",
      legendFreeze: "DTD Freeze",
      legendWHat: "Estimated Taps ŵ[ℓ]",
      legendPeakTap: "Main Echo Peak",
      axisTime: "Time (s)",
      axisErle: "ERLE (dB)",
      axisTap: "Tap Index ℓ (samples)",
      waveMicTag: "Real Mic d[n]",
      waveResTag: "Linear AEC e[n]",
      waveNkfTag: "NKF-AEC Neural Out",
      diag: {
        healthy: "Healthy linear tracking on real audio: auto bulk alignment locks onto device latency, PBFDAF/IPNLMS suppresses echo while DTD shields near-end speech during double-talk.",
        nkf_compare: "NKF-AEC paper comparison: moving speaker and residual nonlinearities challenge pure linear filters. Compare the green curve and track 4 against the blue linear residual to hear and see the neural Kalman gain.",
        dt_no_freeze: "DTD disabled: during real double-talk, near-end human voice enters the error signal and perturbs adaptive weights, causing speech distortion and echo bursts.",
        nonlinear_clip: "Nonlinear mismatch active: tanh distortion injects harmonics absent from the linear model, capping linear AEC ERLE.",
        noncausal: "Non-causal truncation: shifting the reference backward pushes the direct echo peak into ℓ < 0 where a causal FIR/PBFDAF filter cannot cancel it.",
        circular_aliasing: "PBFDAF circular aliasing bug: keeping the contaminated half-block and skipping gradient projection wraps block-tail samples into block starts (B=64), collapsing ERLE with audible block artifacts.",
        under_modeled: "Short tail length: L covers too little of the real room reverberation tail; raise L to 512–1024 taps for better room coverage."
      }
    }
  };

  const PRESETS = {
    real_dt:     { clip: "aec_dt",   algo: "pbfdaf", mu: 0.45, filterLen: 512, dtdEnabled: true,  clipEnabled: false, clipStrength: 0.65, delayOffset: 0,   pbfdafNoDiscard: false },
    real_stfe:   { clip: "aec_stfe", algo: "pbfdaf", mu: 0.50, filterLen: 512, dtdEnabled: true,  clipEnabled: false, clipStrength: 0.65, delayOffset: 0,   pbfdafNoDiscard: false },
    real_nkf:    { clip: "nkf_aec",  algo: "pbfdaf", mu: 0.45, filterLen: 512, dtdEnabled: true,  clipEnabled: false, clipStrength: 0.65, delayOffset: 0,   pbfdafNoDiscard: false },
    no_dtd:      { clip: "aec_dt",   algo: "pbfdaf", mu: 0.60, filterLen: 512, dtdEnabled: false, clipEnabled: false, clipStrength: 0.65, delayOffset: 0,   pbfdafNoDiscard: false },
    noncausal:   { clip: "aec_stfe", algo: "pbfdaf", mu: 0.45, filterLen: 512, dtdEnabled: true,  clipEnabled: false, clipStrength: 0.65, delayOffset: -48, pbfdafNoDiscard: false },
    pbfdaf_wrap: { clip: "aec_stfe", algo: "pbfdaf", mu: 0.45, filterLen: 512, dtdEnabled: true,  clipEnabled: false, clipStrength: 0.65, delayOffset: 0,   pbfdafNoDiscard: true  }
  };

  const PARAM_SCHEMA = {
    clip:      { type: "string",  default: "aec_dt" },
    algo:      { type: "string",  default: "pbfdaf", options: ["pbfdaf", "ipnlms", "nlms"] },
    mu:        { type: "number",  default: 0.45, min: 0.05, max: 1.00 },
    L:         { type: "number",  default: 512,  min: 64,   max: 1024, integer: true },
    dtd:       { type: "boolean", default: true },
    clipAmt:   { type: "number",  default: 0,    min: 0,    max: 1.00 },
    delay:     { type: "number",  default: 0,    min: -80,  max: 80,   integer: true },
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
.masp-aec-lab .aec-card.accent-ok { border-top-color: var(--ok); }
.masp-aec-lab .aec-source-head { display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; gap: 0.45rem 0.8rem; margin-bottom: 0.55rem; }
.masp-aec-lab .aec-source-row { display: flex; flex-wrap: wrap; align-items: center; gap: 0.55rem; margin-bottom: 0.55rem; }
.masp-aec-lab .aec-source-row select { flex: 1 1 280px; max-width: 480px; }
.masp-aec-lab .aec-plaque {
  padding: 0.58rem 0.82rem;
  border-radius: 0.4rem;
  background: #EEF4FA;
  border: 1px solid #CADBEB;
  border-left: 3.5px solid var(--a);
  font-size: 0.86rem;
  color: #1E242B;
  line-height: 1.52;
}
.masp-aec-lab .aec-plaque.is-err { background: #FDF2EE; border-color: #E7C6BA; border-left-color: var(--b); }
.masp-aec-lab .aec-badge {
  display: inline-flex; align-items: center; padding: 0.14rem 0.52rem; border-radius: 999px;
  background: #EFF6F4; border: 1px solid #B7D8D1; color: var(--ok);
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.77rem; font-weight: 680;
}
.masp-aec-lab .aec-badge.is-err { background: #FDF2EE; border-color: #E8C0B4; color: var(--b); }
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
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.14s ease;
}
.masp-aec-lab button.aec-btn:hover { border-color: var(--a); color: var(--a); }
.masp-aec-lab button.aec-btn[aria-pressed="true"] { background: var(--a); color: #FFFFFF; border-color: var(--a); font-weight: 700; }
.masp-aec-lab button.aec-btn.warn[aria-pressed="true"] { background: var(--b); border-color: var(--b); }
.masp-aec-lab button.aec-btn.ok[aria-pressed="true"] { background: var(--ok); border-color: var(--ok); }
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
  font-size: 0.83rem;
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
.masp-aec-lab .aec-kpi-val { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; font-size: 1.12rem; font-weight: 750; color: var(--ink); margin-top: 0.12rem; }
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
    const pad = { l: 46, r: 16, t: 36, b: 36 };
    const pw = w - pad.l - pad.r;
    const ph = h - pad.t - pad.b;

    ctx.fillStyle = "#FAF8F3";
    ctx.fillRect(0, 0, w, h);

    const dur = Math.max(0.5, sim.durationSec);
    const yMin = -5;
    const yMax = 38;
    const xMap = (sec) => pad.l + (sec / dur) * pw;
    const yMap = (db) => pad.t + ph - ((clamp(db, yMin, yMax) - yMin) / (yMax - yMin)) * ph;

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

    const xStep = dur > 6 ? 1.0 : 0.5;
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    for (let s = 0; s <= dur + 1e-6; s += xStep) {
      const xx = xMap(Math.min(s, dur));
      ctx.strokeStyle = "#EAE5DB";
      ctx.beginPath();
      ctx.moveTo(xx, pad.t);
      ctx.lineTo(xx, pad.t + ph);
      ctx.stroke();
      ctx.fillStyle = "#5A554D";
      ctx.fillText(s.toFixed(1), xx, pad.t + ph + 5);
    }

    const { times, erleObs, erleNkf, frameFrozenRatio } = sim.curves;
    for (let f = 0; f < times.length; f++) {
      if (frameFrozenRatio[f] > 0.35) {
        const x0 = xMap(Math.max(0, times[f] - 0.015));
        const x1 = xMap(Math.min(dur, times[f] + 0.015));
        ctx.fillStyle = "rgba(196, 123, 26, 0.85)";
        ctx.fillRect(x0, pad.t + 2, Math.max(2, x1 - x0), 5);
      }
    }

    // Optional NKF-AEC official neural output curve (green solid)
    if (erleNkf) {
      ctx.strokeStyle = "#237263";
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      for (let f = 0; f < times.length; f++) {
        const xx = xMap(times[f]);
        const yy = yMap(erleNkf[f]);
        if (f === 0) ctx.moveTo(xx, yy);
        else ctx.lineTo(xx, yy);
      }
      ctx.stroke();
    }

    // Linear AEC observed ERLE curve (blue solid)
    ctx.strokeStyle = "#1F5A92";
    ctx.lineWidth = 2.1;
    ctx.beginPath();
    for (let f = 0; f < times.length; f++) {
      const xx = xMap(times[f]);
      const yy = yMap(erleObs[f]);
      if (f === 0) ctx.moveTo(xx, yy);
      else ctx.lineTo(xx, yy);
    }
    ctx.stroke();

    if (playheadSec > 0 && playheadSec < dur) {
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

    // Legend
    ctx.font = "600 11px system-ui, sans-serif";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    let lx = pad.l;
    const ly = 15;
    ctx.strokeStyle = "#1F5A92";
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    ctx.moveTo(lx, ly);
    ctx.lineTo(lx + 15, ly);
    ctx.stroke();
    ctx.fillStyle = "#1C1E21";
    ctx.fillText(t.legendObsErle, lx + 19, ly);
    lx += ctx.measureText(t.legendObsErle).width + 30;

    if (erleNkf) {
      ctx.strokeStyle = "#237263";
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      ctx.moveTo(lx, ly);
      ctx.lineTo(lx + 15, ly);
      ctx.stroke();
      ctx.fillText(t.legendNkfErle, lx + 19, ly);
      lx += ctx.measureText(t.legendNkfErle).width + 30;
    }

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
    const targetH = 252;
    const { ctx, w, h } = setupHiDPICanvas(canvas, wrapW, targetH);
    const pad = { l: 44, r: 14, t: 34, b: 36 };
    const pw = w - pad.l - pad.r;
    const ph = h - pad.t - pad.b;

    ctx.fillStyle = "#FAF8F3";
    ctx.fillRect(0, 0, w, h);

    const wHat = sim.taps.wHat;
    const L = wHat.length;
    const showNonCausal = sim.params.delayOffset < 0;
    const ncWidth = showNonCausal ? Math.abs(sim.params.delayOffset) : 0;
    const xMin = showNonCausal ? -ncWidth : 0;
    const xMax = Math.max(L, 64);

    let yPeak = 0.05;
    for (let i = 0; i < L; i++) {
      const a = Math.abs(wHat[i]);
      if (a > yPeak) yPeak = a;
    }
    yPeak *= 1.18;

    const xMap = (idx) => pad.l + ((idx - xMin) / (xMax - xMin)) * pw;
    const yMap = (val) => pad.t + ph * 0.5 - (clamp(val, -yPeak, yPeak) / yPeak) * (ph * 0.45);

    if (showNonCausal) {
      const zeroX = xMap(0);
      ctx.fillStyle = "rgba(184, 74, 46, 0.12)";
      ctx.fillRect(pad.l, pad.t, zeroX - pad.l, ph);
      ctx.strokeStyle = "rgba(184, 74, 46, 0.7)";
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(zeroX, pad.t);
      ctx.lineTo(zeroX, pad.t + ph);
      ctx.stroke();
    }

    ctx.strokeStyle = "#C5BEB0";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(pad.l, yMap(0));
    ctx.lineTo(pad.l + pw, yMap(0));
    ctx.stroke();

    const stepTick = xMax > 600 ? 128 : (xMax > 256 ? 64 : 32);
    ctx.font = "10.5px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = "#5A554D";
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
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

    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    const yLbl = Number((yPeak * 0.8).toPrecision(2));
    for (const v of [-yLbl, 0, yLbl]) {
      ctx.fillText(v === 0 ? "0" : v.toFixed(2), pad.l - 5, yMap(v));
    }

    // Estimated wHat waveform
    ctx.strokeStyle = "#1F5A92";
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    for (let l = 0; l < L; l++) {
      const xx = xMap(l);
      const yy = yMap(wHat[l]);
      if (l === 0) ctx.moveTo(xx, yy);
      else ctx.lineTo(xx, yy);
    }
    ctx.stroke();

    // Dominant peak marker
    const pkX = xMap(sim.taps.peakTapIdx);
    const pkY = yMap(wHat[sim.taps.peakTapIdx]);
    ctx.save();
    ctx.strokeStyle = "#237263";
    ctx.setLineDash([3, 2]);
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(pkX, pad.t);
    ctx.lineTo(pkX, pad.t + ph);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = "#237263";
    ctx.beginPath();
    ctx.arc(pkX, pkY, 3.6, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    ctx.strokeStyle = "#C5BEB0";
    ctx.lineWidth = 1;
    ctx.strokeRect(pad.l, pad.t, pw, ph);

    // Legend & tail badge
    ctx.font = "600 11px system-ui, sans-serif";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    const ly = 15;
    ctx.strokeStyle = "#1F5A92";
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    ctx.moveTo(pad.l, ly);
    ctx.lineTo(pad.l + 14, ly);
    ctx.stroke();
    ctx.fillStyle = "#1C1E21";
    ctx.fillText(t.legendWHat, pad.l + 18, ly);
    const lx2 = pad.l + 18 + ctx.measureText(t.legendWHat).width + 18;
    ctx.fillStyle = "#237263";
    ctx.beginPath();
    ctx.arc(lx2 + 3, ly, 3.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#1C1E21";
    ctx.fillText(t.legendPeakTap + " (" + sim.taps.peakTapIdx + " / " + sim.taps.peakTapMs.toFixed(1) + " ms)", lx2 + 10, ly);

    ctx.fillStyle = "#5A554D";
    ctx.font = "11px system-ui, sans-serif";
    ctx.textAlign = "right";
    ctx.textBaseline = "bottom";
    ctx.fillText(t.axisTap + " · " + t.tapEndPrefix + L + " (" + ((L / sim.sampleRate) * 1000).toFixed(0) + " ms)", pad.l + pw, h - 4);
  }

  function drawWaveformChart(canvas, sim, t, playheadSec) {
    const wrapW = canvas.parentElement ? Math.max(280, canvas.parentElement.clientWidth - 12) : 820;
    const hasNkf = sim.hasNkfOut && sim.signals.nkfOut;
    const targetH = hasNkf ? 248 : 190;
    const { ctx, w, h } = setupHiDPICanvas(canvas, wrapW, targetH);
    const pad = { l: 46, r: 16, t: 12, b: 28 };
    const pw = w - pad.l - pad.r;
    const ph = h - pad.t - pad.b;
    const gap = 10;
    const laneCount = hasNkf ? 3 : 2;
    const laneH = (ph - gap * (laneCount - 1)) / laneCount;

    ctx.fillStyle = "#FAF8F3";
    ctx.fillRect(0, 0, w, h);

    const dur = Math.max(0.5, sim.durationSec);
    const xMap = (sec) => pad.l + (sec / dur) * pw;
    const N = sim.numSamples;
    const mic = sim.signals.mic;
    const res = sim.signals.residual;
    const nkf = sim.signals.nkfOut;

    let peak = 0.08;
    for (let i = 0; i < N; i += 4) {
      let a = Math.max(Math.abs(mic[i]), Math.abs(res[i]));
      if (hasNkf) a = Math.max(a, Math.abs(nkf[i]));
      if (a > peak) peak = a;
    }
    peak *= 1.08;

    function drawLane(sig, topY, color, label) {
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
        const i0 = Math.floor((col / cols) * N);
        const i1 = Math.max(i0 + 1, Math.floor(((col + 1) / cols) * N));
        let lo = 0, hi = 0;
        for (let i = i0; i < i1; i++) {
          const v = sig[i];
          if (v < lo) lo = v;
          if (v > hi) hi = v;
        }
        const yTop = midY - (hi / peak) * (laneH * 0.45);
        const yBot = midY - (lo / peak) * (laneH * 0.45);
        ctx.fillRect(pad.l + col, yTop, 1.15, Math.max(1.0, yBot - yTop));
      }

      ctx.strokeStyle = "#C5BEB0";
      ctx.strokeRect(pad.l, topY, pw, laneH);
      ctx.font = "650 11px system-ui, sans-serif";
      const tw = ctx.measureText(label).width + 12;
      ctx.fillStyle = "rgba(255, 255, 255, 0.92)";
      ctx.fillRect(pad.l + 5, topY + 4, tw, 17);
      ctx.fillStyle = color;
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      ctx.fillText(label, pad.l + 10, topY + 12.5);
    }

    drawLane(mic, pad.t, "#5A554D", t.waveMicTag);
    drawLane(res, pad.t + laneH + gap, "#1F5A92", t.waveResTag);
    if (hasNkf) {
      drawLane(nkf, pad.t + (laneH + gap) * 2, "#237263", t.waveNkfTag);
    }

    if (playheadSec > 0 && playheadSec < dur) {
      const px = xMap(playheadSec);
      ctx.strokeStyle = "#B84A2E";
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(px, pad.t);
      ctx.lineTo(px, pad.t + ph);
      ctx.stroke();
    }

    const xStep = dur > 6 ? 1.0 : 0.5;
    ctx.font = "11px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillStyle = "#5A554D";
    ctx.textBaseline = "top";
    for (let s = 0; s <= dur + 1e-6; s += xStep) {
      const ss = Math.min(s, dur);
      ctx.textAlign = Math.abs(ss - dur) < 0.08 ? "right" : "center";
      ctx.fillText(ss.toFixed(1) + "s", xMap(ss), pad.t + ph + 5);
    }
  }

  // ---------- 6. 标准挂载入口 window.MaspLabInit ----------
  function initAecLab(rootEl, opts) {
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

    const state = Object.assign({}, PRESETS.real_dt);
    if (typeof location !== "undefined") {
      const qs = new URLSearchParams(location.search);
      if (qs.get("clip")) state.clip = qs.get("clip");
      if (qs.get("algo") === "pbfdaf" || qs.get("algo") === "nlms" || qs.get("algo") === "ipnlms") state.algo = qs.get("algo");
      if (qs.has("mu")) state.mu = clamp(Number(qs.get("mu")), 0.05, 1.0);
      if (qs.has("L")) state.filterLen = Math.round(clamp(Number(qs.get("L")), 64, 1024));
      if (qs.has("dtd")) state.dtdEnabled = qs.get("dtd") !== "0" && qs.get("dtd") !== "false";
      if (qs.has("clipAmt")) {
        const c = Number(qs.get("clipAmt"));
        if (Number.isFinite(c)) {
          state.clipEnabled = c > 0;
          if (c > 0) state.clipStrength = clamp(c, 0.1, 1.0);
        }
      }
      if (qs.has("delay")) state.delayOffset = Math.round(clamp(Number(qs.get("delay")), -80, 80));
      if (qs.has("noDiscard")) state.pbfdafNoDiscard = qs.get("noDiscard") === "1" || qs.get("noDiscard") === "true";
    }

    let catalog = REAL_PAIR_FALLBACKS.slice();
    let realBundle = null;
    const loadedPairs = new Map();
    let currentPairData = null;
    let loadStatus = { kind: "loading", msgZh: "正在加载真实配对录音...", msgEn: "Loading real paired recordings..." };
    let loadSeq = 0;

    function detectPreset(st) {
      const ids = Object.keys(PRESETS);
      for (let i = 0; i < ids.length; i++) {
        const id = ids[i];
        const p = PRESETS[id];
        if (
          st.clip === p.clip &&
          st.algo === p.algo &&
          Math.abs(st.mu - p.mu) < 1e-3 &&
          st.filterLen === p.filterLen &&
          st.dtdEnabled === p.dtdEnabled &&
          st.clipEnabled === p.clipEnabled &&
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

    function getActiveClipMeta() {
      for (let i = 0; i < catalog.length; i++) {
        if (catalog[i].id === state.clip) return catalog[i];
      }
      return catalog[0];
    }

    function syncUrlState() {
      if (typeof history !== "undefined" && typeof location !== "undefined" && history.replaceState) {
        try {
          const url = new URL(location.href);
          url.searchParams.set("clip", state.clip);
          url.searchParams.set("algo", state.algo);
          url.searchParams.set("mu", state.mu.toFixed(2));
          url.searchParams.set("L", String(state.filterLen));
          url.searchParams.set("dtd", state.dtdEnabled ? "1" : "0");
          url.searchParams.set("clipAmt", state.clipEnabled ? state.clipStrength.toFixed(2) : "0");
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
          if (currentPairData) recompute(true);
          else updateSourcePlaque();
        },
        onCopyLink: function (btn) {
          syncUrlState();
          if (typeof ui.copyShareLink === "function") {
            ui.copyShareLink(btn, {
              clip: state.clip,
              algo: state.algo,
              mu: state.mu,
              L: state.filterLen,
              dtd: state.dtdEnabled,
              clipAmt: state.clipEnabled ? state.clipStrength : 0,
              delay: state.delayOffset,
              noDiscard: Boolean(state.pbfdafNoDiscard)
            }, PARAM_SCHEMA);
          }
        }
      });
      bodyContainer = shell.body;
    }

    let labRoot, elClipSelect, elRetryBtn, elBadge, elPlaque, elAlgo, elMu, elLen, elDelay, elDtd, elDtdText, elClip, elClipStr, elPbfdafBug, elPbfdafBugText, elAudio, cvErle, cvTaps, cvWave;
    let rafId = 0;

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

    function updateSourcePlaque() {
      if (!elPlaque || !elBadge) return;
      const meta = getActiveClipMeta();
      if (loadStatus.kind === "error") {
        elBadge.className = "aec-badge is-err";
        elBadge.textContent = lang === "en" ? "Real Audio Unavailable" : "真实录音未加载";
        elPlaque.className = "aec-plaque is-err";
        elPlaque.textContent = lang === "en" ? loadStatus.msgEn : loadStatus.msgZh;
        if (elRetryBtn) elRetryBtn.style.display = "inline-flex";
        return;
      }
      if (elRetryBtn) elRetryBtn.style.display = "none";
      if (loadStatus.kind === "loading") {
        elBadge.className = "aec-badge";
        elBadge.textContent = lang === "en" ? "Loading WAV Pair..." : "加载真实录音对...";
        elPlaque.className = "aec-plaque";
        elPlaque.textContent = lang === "en" ? loadStatus.msgEn : loadStatus.msgZh;
        return;
      }
      const dur = currentPairData ? (currentPairData.farEnd.length / currentPairData.sampleRate).toFixed(1) : "—";
      const hasNkf = Boolean(currentPairData && currentPairData.nkfOut);
      elBadge.className = "aec-badge";
      elBadge.textContent = lang === "en"
        ? ("Real Paired WAV · " + (hasNkf ? "3 tracks (incl. NKF)" : "2 tracks (lpb+mic)") + " · 16 kHz · " + dur + " s")
        : ("真实配对 WAV · " + (hasNkf ? "三轨含 NKF 神经参考" : "双轨 lpb+mic") + " · 16 kHz · " + dur + " s");
      elPlaque.className = "aec-plaque";
      const ds = meta.dataset || "Verified Real AEC Dataset";
      const lic = meta.license || "Open Research License";
      const note = lang === "en" ? (meta.noteEn || "") : (meta.noteZh || "");
      elPlaque.innerHTML =
        "<strong>" + escHtml(lang === "en" ? "Dataset: " : "真实数据源：") + "</strong>" + escHtml(ds) +
        " &nbsp;·&nbsp; <strong>" + escHtml(lang === "en" ? "License: " : "许可协议：") + "</strong>" + escHtml(lic) +
        (note ? "<br>" + escHtml(note) : "");
    }

    function loadTrack(trackKey, seekSec, autoPlay) {
      if (trackKey === "nkfOut" && (!currentSim || !currentSim.hasNkfOut)) {
        trackKey = "residual";
      }
      activeTrack = trackKey;
      qAll("[data-track]").forEach((btn) => {
        const isNkfBtn = btn.dataset.track === "nkfOut";
        if (isNkfBtn) {
          btn.style.display = (currentSim && currentSim.hasNkfOut) ? "inline-flex" : "none";
        }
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
      const keys = currentSim.hasNkfOut ? ["farEnd", "mic", "residual", "nkfOut"] : ["farEnd", "mic", "residual"];
      keys.forEach((key) => {
        const bytes = encodeWav16(currentSim.signals[key], currentSim.sampleRate, currentSim.audioGain);
        const blob = new Blob([bytes], { type: "audio/wav" });
        blobUrls[key] = URL.createObjectURL(blob);
      });
      loadTrack(activeTrack, prevTime, wasPlaying);
    }

    function syncControlsFromState() {
      if (!labRoot) return;
      const t = getCopy();
      if (elClipSelect) elClipSelect.value = state.clip;
      elAlgo.value = state.algo;
      elMu.value = state.mu.toFixed(2);
      q('[data-out="mu"]').textContent = state.mu.toFixed(2);
      elLen.value = String(state.filterLen);
      q('[data-out="filterLen"]').textContent = state.filterLen + " " + t.lenUnit + " (" + ((state.filterLen / FS) * 1000).toFixed(0) + " ms)";
      elDelay.value = String(state.delayOffset);
      elDtd.checked = state.dtdEnabled;
      elDtdText.textContent = state.dtdEnabled ? t.dtdOn : t.dtdOff;
      elClip.checked = state.clipEnabled;
      elClipStr.value = state.clipStrength.toFixed(2);
      elClipStr.disabled = !state.clipEnabled;
      q('[data-out="clipStrength"]').textContent = state.clipEnabled ? (Math.round(state.clipStrength * 100) + "%") : (lang === "en" ? "Off" : "关闭");
      if (elPbfdafBug) {
        elPbfdafBug.checked = Boolean(state.pbfdafNoDiscard);
        elPbfdafBug.disabled = state.algo !== "pbfdaf";
        elPbfdafBugText.textContent = state.pbfdafNoDiscard ? t.pbfdafBugOn : t.pbfdafBugOff;
      }
      updateSourcePlaque();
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
        el.className = "aec-kpi-val" + (cls ? (" " + cls) : "");
      };
      setKpi("mean", m.meanErleDb.toFixed(1) + " dB", m.meanErleDb >= 10 ? "good" : (m.meanErleDb < 4 ? "warn" : "info"));
      setKpi("p90", m.p90ErleDb.toFixed(1) + " dB", m.p90ErleDb >= 14 ? "good" : (m.p90ErleDb < 6 ? "warn" : "info"));
      setKpi("lag", m.detectedLagMs.toFixed(1) + " ms", "info");
      setKpi("peak", m.peakTapIdx + " (" + m.peakTapMs.toFixed(1) + " ms)", "info");
      setKpi("freeze", m.freezePct.toFixed(0) + "%", state.dtdEnabled ? "info" : "warn");

      const cmpLabel = q('[data-kpi-label="compare"]');
      const cmpHint = q('[data-kpi-hint="compare"]');
      if (currentSim.hasNkfOut && Number.isFinite(m.nkfMeanErleDb)) {
        const delta = m.nkfMeanErleDb - m.meanErleDb;
        if (cmpLabel) cmpLabel.textContent = t.metricCompareNkf;
        if (cmpHint) cmpHint.textContent = (delta >= 0 ? "+" : "") + delta.toFixed(1) + " dB vs. linear";
        setKpi("compare", m.nkfMeanErleDb.toFixed(1) + " dB", "good");
      } else {
        if (cmpLabel) cmpLabel.textContent = t.metricCompareLin;
        if (cmpHint) cmpHint.textContent = t.hintLin;
        setKpi("compare", state.algo.toUpperCase() + " · " + ((state.filterLen / FS) * 1000).toFixed(0) + " ms", "info");
      }

      const diagEl = q("[data-diag]");
      if (diagEl) {
        diagEl.textContent = t.diag[m.diagCode] || t.diag.healthy;
        diagEl.classList.toggle("is-warn", m.diagCode !== "healthy" && m.diagCode !== "nkf_compare");
      }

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
      if (!currentPairData) {
        notifyEmbedHeight();
        return;
      }
      currentSim = runAecSimulation(state, currentPairData);
      renderMetricsAndCharts();
      rebuildAudioBlobs(preserveAudio);
      syncUrlState();
      notifyEmbedHeight();
    }

    function resolvePairRoleUrls(entry, fallbackMeta) {
      const files = (entry && entry.files) ? entry.files : {};
      const roles = Object.keys(files);
      function findRole(regex) {
        for (let i = 0; i < roles.length; i++) {
          if (regex.test(roles[i])) return files[roles[i]];
        }
        return null;
      }
      const lpb = findRole(/^(?:lpb|far|farend|loopback|ref_far|reference|speaker)$/i) || (fallbackMeta && fallbackMeta.files.lpb) || null;
      const mic = findRole(/^(?:mic|near|nearend|mix|input|captured)$/i) || (fallbackMeta && fallbackMeta.files.mic) || null;
      const out = findRole(/^(?:out|nkf|neural|enhanced|ref_out|output)$/i) || (fallbackMeta && fallbackMeta.files.out) || null;
      return { lpb, mic, out };
    }

    function mergeManifestIntoCatalog(bundle) {
      if (!bundle) return;
      const list = bundle.getLabEntries("aec");
      const srcEntries = list.length ? list : bundle.allEntries.filter((e) =>
        (e.labs && e.labs.indexOf("aec") !== -1) ||
        (e.url && /aec_|nkf_aec/i.test(e.url)) ||
        (e.files && Object.values(e.files).some((u) => /aec_|nkf_aec/i.test(u)))
      );
      if (!srcEntries.length) return;

      const fbById = new Map();
      REAL_PAIR_FALLBACKS.forEach((f) => fbById.set(f.id, f));
      const merged = [];
      const seen = new Set();

      for (let i = 0; i < srcEntries.length; i++) {
        const e = srcEntries[i];
        const joinedUrls = [e.url || ""].concat(Object.values(e.files || {})).join(" ");
        let matchedFb = fbById.get(e.id) || null;
        if (!matchedFb) {
          if (/nkf_aec/i.test(joinedUrls)) matchedFb = fbById.get("nkf_aec");
          else if (/aec_stfe/i.test(joinedUrls)) matchedFb = fbById.get("aec_stfe");
          else if (/aec_dt/i.test(joinedUrls)) matchedFb = fbById.get("aec_dt");
        }
        const pairUrls = resolvePairRoleUrls(e, matchedFb);
        if (!pairUrls.lpb || !pairUrls.mic) continue;
        const id = matchedFb ? matchedFb.id : e.id;
        if (seen.has(id)) continue;
        seen.add(id);
        merged.push({
          id,
          manifestId: e.id,
          labelZh: e.labelZh || (matchedFb ? matchedFb.labelZh : id),
          labelEn: e.labelEn || (matchedFb ? matchedFb.labelEn : id),
          dataset: e.dataset || (matchedFb ? matchedFb.dataset : ""),
          license: e.license || (matchedFb ? matchedFb.license : ""),
          files: pairUrls,
          noteZh: (e.metadata && e.metadata.note_zh) || (matchedFb ? matchedFb.noteZh : ""),
          noteEn: (e.metadata && e.metadata.note_en) || (matchedFb ? matchedFb.noteEn : "")
        });
      }
      REAL_PAIR_FALLBACKS.forEach((fb) => {
        if (!seen.has(fb.id)) merged.push(fb);
      });
      if (merged.length) {
        catalog = merged;
        if (elClipSelect) {
          elClipSelect.innerHTML = catalog.map((c) =>
            `<option value="${escHtml(c.id)}">${escHtml(lang === "en" ? c.labelEn : c.labelZh)}</option>`
          ).join("");
          elClipSelect.value = state.clip;
        }
      }
    }

    async function loadSelectedRealPair() {
      const seq = ++loadSeq;
      const meta = getActiveClipMeta();
      if (!meta) return;

      if (loadedPairs.has(meta.id)) {
        currentPairData = loadedPairs.get(meta.id);
        loadStatus = { kind: "ready", msgZh: "", msgEn: "" };
        recompute(false);
        return;
      }

      loadStatus = {
        kind: "loading",
        msgZh: "正在加载本地真实配对 WAV：" + meta.files.lpb + " + " + meta.files.mic + (meta.files.out ? (" + " + meta.files.out) : "") + " ...",
        msgEn: "Loading local paired WAVs: " + meta.files.lpb + " + " + meta.files.mic + (meta.files.out ? (" + " + meta.files.out) : "") + " ..."
      };
      updateSourcePlaque();

      try {
        const loader = typeof dsp.loadRealMultiChannelWav === "function" ? dsp.loadRealMultiChannelWav : null;
        if (!loader) throw new Error("LabDSP.loadRealMultiChannelWav is not available");

        const tasks = [
          loader(meta.files.lpb, FS),
          loader(meta.files.mic, FS)
        ];
        if (meta.files.out) tasks.push(loader(meta.files.out, FS));
        const res = await Promise.all(tasks);
        if (seq !== loadSeq) return;

        const farCh = res[0].channels[0];
        const micCh = res[1].channels[0];
        const nkfCh = res[2] ? res[2].channels[0] : null;
        const bulkDelaySamples = estimateBulkDelay(farCh, micCh, FS);
        const pairData = {
          id: meta.id,
          sampleRate: FS,
          farEnd: farCh,
          mic: micCh,
          nkfOut: nkfCh,
          bulkDelaySamples
        };
        loadedPairs.set(meta.id, pairData);
        currentPairData = pairData;
        loadStatus = { kind: "ready", msgZh: "", msgEn: "" };
        recompute(false);
      } catch (err) {
        if (seq !== loadSeq) return;
        currentPairData = null;
        const isFileProto = typeof location !== "undefined" && location.protocol === "file:";
        loadStatus = {
          kind: "error",
          msgZh: isFileProto
            ? "当前处于 file:// 协议，浏览器禁止 fetch 读取本地 real_audio/ 真实配对录音。请在仓库根目录运行 .venv/bin/python scripts/serve_site.py 并通过本地 HTTP 服务打开本页。"
            : "未能读取真实录音配对（" + meta.files.lpb + "：" + String(err && err.message ? err.message : err) + "）。请确认 real_audio/ 文件完整并运行 .venv/bin/python scripts/serve_site.py 预览。",
          msgEn: isFileProto
            ? "Browser blocks fetch() for local real_audio/ WAV files under file://. Start the local server via `.venv/bin/python scripts/serve_site.py` and open over localhost."
            : "Failed to load real paired WAVs (" + meta.files.lpb + ": " + String(err && err.message ? err.message : err) + "). Verify real_audio/ assets and run `.venv/bin/python scripts/serve_site.py`."
        };
        updateSourcePlaque();
        notifyEmbedHeight();
      }
    }

    async function bootstrapRealAudio() {
      if (typeof dsp.loadRealAudioBundle === "function") {
        try {
          realBundle = await dsp.loadRealAudioBundle(MANIFEST_URL, { labId: "aec" });
          mergeManifestIntoCatalog(realBundle);
        } catch (_) {
          realBundle = null;
        }
      }
      await loadSelectedRealPair();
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
          <section class="aec-card accent-ok">
            <div class="aec-source-head">
              <h3 class="aec-chart-title" style="margin:0;">${escHtml(t.sourceCardTitle)}</h3>
              <span class="aec-badge" data-source-badge>—</span>
            </div>
            <div class="aec-source-row">
              <label for="aec-real-clip" style="font-weight:650;font-size:0.86rem;">${escHtml(t.clipLabel)}</label>
              <select id="aec-real-clip" data-ctrl="clip" aria-label="${escHtml(t.clipLabel)}">
                ${catalog.map((c) => `<option value="${escHtml(c.id)}">${escHtml(lang === "en" ? c.labelEn : c.labelZh)}</option>`).join("")}
              </select>
              <button type="button" class="aec-btn" data-retry style="display:none;">${escHtml(t.retryBtn)}</button>
            </div>
            <div class="aec-plaque" data-source-plaque></div>
          </section>

          <section class="aec-card">
            <div class="aec-presets" role="group" aria-label="${escHtml(t.presetLabel)}">
              <span class="aec-preset-tag">${escHtml(t.presetLabel + t.presetSep)}</span>
              ${t.presets.map((p) => `<button type="button" class="aec-btn${(p.id === "no_dtd" || p.id === "noncausal" || p.id === "pbfdaf_wrap") ? " warn" : (p.id === "real_nkf" ? " ok" : "")}" data-preset="${escHtml(p.id)}" aria-pressed="${p.id === activePreset ? "true" : "false"}">${escHtml(p.label)}</button>`).join("")}
            </div>

            <div class="aec-ctrl-grid">
              <div class="aec-ctrl">
                <div class="aec-ctrl-head"><span>${escHtml(t.algoLabel)}</span></div>
                <select data-ctrl="algo" aria-label="${escHtml(t.algoLabel)}">
                  <option value="pbfdaf">${escHtml(t.algoPbfdaf)}</option>
                  <option value="ipnlms">${escHtml(t.algoIpnlms)}</option>
                  <option value="nlms">${escHtml(t.algoNlms)}</option>
                </select>
              </div>

              <div class="aec-ctrl">
                <div class="aec-ctrl-head">
                  <span>${escHtml(t.muLabel)}</span>
                  <output class="aec-ctrl-val" data-out="mu"></output>
                </div>
                <input type="range" data-ctrl="mu" min="0.05" max="1.00" step="0.05">
              </div>

              <div class="aec-ctrl">
                <div class="aec-ctrl-head">
                  <span>${escHtml(t.lenLabel)}</span>
                  <output class="aec-ctrl-val" data-out="filterLen"></output>
                </div>
                <input type="range" data-ctrl="filterLen" min="64" max="1024" step="64">
              </div>

              <div class="aec-ctrl">
                <div class="aec-ctrl-head"><span>${escHtml(t.delayLabel)}</span></div>
                <select data-ctrl="delayOffset" aria-label="${escHtml(t.delayLabel)}">
                  <option value="0">${escHtml(t.delayZero)}</option>
                  <option value="-20">${escHtml(t.delayNeg20)}</option>
                  <option value="-48">${escHtml(t.delayNeg48)}</option>
                  <option value="32">${escHtml(t.delayPos32)}</option>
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
              <div class="aec-kpi"><div class="aec-kpi-label">${escHtml(t.metricMeanErle)}</div><div class="aec-kpi-val" data-kpi="mean">—</div><div class="aec-kpi-hint">${escHtml(t.hintMean)}</div></div>
              <div class="aec-kpi"><div class="aec-kpi-label">${escHtml(t.metricP90Erle)}</div><div class="aec-kpi-val" data-kpi="p90">—</div><div class="aec-kpi-hint">${escHtml(t.hintP90)}</div></div>
              <div class="aec-kpi"><div class="aec-kpi-label">${escHtml(t.metricLag)}</div><div class="aec-kpi-val" data-kpi="lag">—</div><div class="aec-kpi-hint">${escHtml(t.hintLag)}</div></div>
              <div class="aec-kpi"><div class="aec-kpi-label">${escHtml(t.metricPeakTap)}</div><div class="aec-kpi-val" data-kpi="peak">—</div><div class="aec-kpi-hint">${escHtml(t.hintPeak)}</div></div>
              <div class="aec-kpi"><div class="aec-kpi-label">${escHtml(t.metricFreeze)}</div><div class="aec-kpi-val" data-kpi="freeze">—</div><div class="aec-kpi-hint">${escHtml(t.hintFreeze)}</div></div>
              <div class="aec-kpi"><div class="aec-kpi-label" data-kpi-label="compare">${escHtml(t.metricCompareLin)}</div><div class="aec-kpi-val" data-kpi="compare">—</div><div class="aec-kpi-hint" data-kpi-hint="compare">${escHtml(t.hintLin)}</div></div>
            </div>
            <div class="aec-diag" data-diag></div>
          </section>

          <section class="aec-card">
            <h3 class="aec-chart-title">${escHtml(t.audioSection)}</h3>
            <div class="aec-audio-bar" role="group" aria-label="${escHtml(t.audioSection)}">
              ${t.tracks.map((tr) => `<button type="button" class="aec-btn${tr.id === "nkfOut" ? " ok" : ""}" data-track="${escHtml(tr.id)}" aria-pressed="${tr.id === activeTrack ? "true" : "false"}">${escHtml(tr.label)}</button>`).join("")}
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
      elClipSelect = q('[data-ctrl="clip"]');
      elRetryBtn = q("[data-retry]");
      elBadge = q("[data-source-badge]");
      elPlaque = q("[data-source-plaque]");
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

      if (elClipSelect) {
        elClipSelect.addEventListener("change", () => {
          state.clip = elClipSelect.value;
          activePreset = detectPreset(state);
          updatePresetHighlight();
          syncUrlState();
          loadSelectedRealPair();
        });
      }

      if (elRetryBtn) {
        elRetryBtn.addEventListener("click", () => {
          if (typeof dsp.clearRealAudioCache === "function") dsp.clearRealAudioCache();
          loadedPairs.clear();
          bootstrapRealAudio();
        });
      }

      qAll("[data-preset]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const pid = btn.dataset.preset;
          if (!PRESETS[pid]) return;
          const prevClip = state.clip;
          Object.assign(state, PRESETS[pid]);
          activePreset = pid;
          updatePresetHighlight();
          if (state.clip !== prevClip || !currentPairData) {
            loadSelectedRealPair();
          } else {
            recompute(true);
          }
        });
      });

      const onManualEdit = () => {
        activePreset = detectPreset(state);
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
    syncControlsFromState();
    bootstrapRealAudio();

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
    global.MaspAecLab = {
      init: initAecLab,
      runSimulation: runAecSimulation,
      estimateBulkDelay,
      REAL_PAIR_FALLBACKS,
      PRESETS,
      FS
    };
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      init: initAecLab,
      MaspLabInit: initAecLab,
      runSimulation: runAecSimulation,
      estimateBulkDelay,
      REAL_PAIR_FALLBACKS,
      PRESETS,
      FS
    };
  }
})(typeof window !== "undefined" ? window : globalThis);
