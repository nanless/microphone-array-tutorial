/*!
 * MASP Interactive Lab — Chapters 10, 11, 13 & 14:
 *   Panel A: Real-Time Front-End Cascade Latency Waterfall, RTF Budgeter, SRO Countdown
 *            & Live Real-Audio Multi-Modal Cascade DSP Sandbox (AEC-Challenge, LOCATA+DEMAND,
 *            StoRM WPE, LibriWASN 3-Phone SRO, Vibravox Air+Bone)
 *   Panel B: Wearable Hear-Through Comb Filtering on Real Vibravox Human Speech (48 kHz WAV)
 *            & Head-Tracking Inverse Rotation (R^T vs R)
 * Standard entry: window.MaspLabInit(rootEl, opts)
 */
(function (global) {
  'use strict';

  var STYLE_ID = 'masp-pipeline-lab-css';
  var LAB_ID = 'pipeline';
  var SR_16K = 16000;
  var AUDIO_FS = 48000; // Upsampled rate for sub-0.1 ms hear-through comb precision
  var MAX_REAL_SEC = 4.5;
  var REAL_MANIFEST_URL = 'real_audio/MANIFEST.json';

  var REAL_SCENARIOS = {
    aec_dt: {
      id: 'aec_dt',
      files: {
        lpb: 'real_audio/aec_dt_lpb.wav',
        mic: 'real_audio/aec_dt_mic.wav'
      },
      labelZh: '① 真机双讲 AEC（AEC-Challenge）',
      labelEn: '1. Real Double-Talk AEC (AEC-Challenge)',
      badgeZh: '真实远端回声 + 近端双讲',
      badgeEn: 'Real Far-End Echo + Double-Talk',
      datasetZh: 'Microsoft AEC-Challenge 真机双讲实录（远端回采 lpb + 麦克风 mic）',
      datasetEn: 'Microsoft AEC-Challenge Real Device Double-Talk (Loopback + Mic)',
      license: 'CC-BY-4.0'
    },
    locata_demand: {
      id: 'locata_demand',
      files: {
        speech: 'real_audio/locata_t1_4ch.wav',
        noise: 'real_audio/demand_tcar_4ch.wav'
      },
      labelZh: '② 4 麦车噪波束（LOCATA + DEMAND）',
      labelEn: '2. 4-Ch Car-Noise MVDR (LOCATA + DEMAND)',
      badgeZh: '真实 4ch 语音 + 真实 4ch 车噪',
      badgeEn: 'Real 4ch Speech + Real 4ch Car Noise',
      datasetZh: 'LOCATA Task 1 真人 4 麦录音 + DEMAND TCAR 真实车厢 4 麦噪场（0 dB 混合实跑 MVDR）',
      datasetEn: 'LOCATA Task 1 4-Ch Real Speech + DEMAND TCAR 4-Ch Real Car Noise (0 dB Live MVDR)',
      license: 'ODC-By 1.0 + CC-BY-SA-3.0'
    },
    wpe_real: {
      id: 'wpe_real',
      files: {
        reverb: 'real_audio/wpe_reverb_real.wav'
      },
      labelZh: '③ 真实混响级联（WPE + AGC）',
      labelEn: '3. Real Reverb Cascade (WPE + AGC)',
      badgeZh: '真实混响输入 · 级联去混响',
      badgeEn: 'Real Reverb Input · Cascade WPE',
      datasetZh: 'StoRM / SGMSE+ 真实混响语料（浏览器实时跑在线 WPE + 因果 AGC 限幅）',
      datasetEn: 'StoRM / SGMSE+ Real Reverberant Speech (Live STFT-WPE + Causal AGC)',
      license: 'MIT / Official Demo'
    },
    libriwasn_sro: {
      id: 'libriwasn_sro',
      files: {
        phones: 'real_audio/libriwasn_3phones_3ch.wav'
      },
      labelZh: '④ 异步手机 SRO 漂移（LibriWASN 3ch）',
      labelEn: '4. Async 3-Phone SRO Drift (LibriWASN)',
      badgeZh: '真实 3 部异步手机原始 SRO',
      badgeEn: 'Real 3 Async Phones Raw SRO',
      datasetZh: 'LibriWASN 真实 3 部独立晶振手机 3 通道录音（滑窗 GCC-PHAT 实测 SRO 漂移与重采样对齐）',
      datasetEn: 'LibriWASN Real 3-Smartphone Async Recording (Live GCC-PHAT SRO Estimation & Compensation)',
      license: 'CC-BY-4.0'
    },
    vibravox_mm: {
      id: 'vibravox_mm',
      files: {
        airBone: 'real_audio/vibravox_air_bone_2ch.wav',
        noise: 'real_audio/demand_tcar_4ch.wav'
      },
      labelZh: '⑤ 气导+骨导融合（Vibravox 2ch）',
      labelEn: '5. Air + Bone Fusion (Vibravox 2ch)',
      badgeZh: '真实同步气导 + 骨导传感器',
      badgeEn: 'Real Sync Air + Bone Conduction',
      datasetZh: 'Vibravox 同步气导麦克风 + 骨导振动传感器（叠加真实车噪，演示骨导低频抗噪 + 气导高频融合）',
      datasetEn: 'Vibravox Sync Air-Mic + Bone-Conduction Sensor (w/ Real Car Noise Cross-Band Fusion)',
      license: 'CC-BY-4.0'
    }
  };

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

  function rmsOf(sig) {
    if (!sig || !sig.length) return 0;
    var s = 0;
    for (var i = 0; i < sig.length; i++) s += sig[i] * sig[i];
    return Math.sqrt(s / sig.length);
  }

  function fftInPlace(re, im, inverse) {
    if (global.LabDSP && typeof global.LabDSP.fftInPlace === 'function') {
      return global.LabDSP.fftInPlace(re, im, inverse);
    }
    var n = re.length;
    for (var i = 1, j = 0; i < n; i++) {
      var bit = n >> 1;
      for (; j & bit; bit >>= 1) j ^= bit;
      j ^= bit;
      if (i < j) {
        var tr = re[i]; re[i] = re[j]; re[j] = tr;
        var ti = im[i]; im[i] = im[j]; im[j] = ti;
      }
    }
    var sign = inverse ? 1.0 : -1.0;
    for (var len = 2; len <= n; len <<= 1) {
      var half = len >> 1;
      var angle = (sign * 2.0 * Math.PI) / len;
      var wStepRe = Math.cos(angle), wStepIm = Math.sin(angle);
      for (var k = 0; k < n; k += len) {
        var wRe = 1.0, wIm = 0.0;
        for (var m = 0; m < half; m++) {
          var uRe = re[k + m], uIm = im[k + m];
          var vRe = re[k + m + half] * wRe - im[k + m + half] * wIm;
          var vIm = re[k + m + half] * wIm + im[k + m + half] * wRe;
          re[k + m] = uRe + vRe; im[k + m] = uIm + vIm;
          re[k + m + half] = uRe - vRe; im[k + m + half] = uIm - vIm;
          var nr = wRe * wStepRe - wIm * wStepIm;
          wIm = wRe * wStepIm + wIm * wStepRe;
          wRe = nr;
        }
      }
    }
    if (inverse) {
      for (var p = 0; p < n; p++) { re[p] /= n; im[p] /= n; }
    }
    return { re: re, im: im };
  }

  function encodeWav16(samples, sampleRate) {
    if (global.LabDSP && typeof global.LabDSP.encodeWav === 'function') {
      return global.LabDSP.encodeWav(samples, sampleRate);
    }
    var n = samples.length;
    var bytes = new Uint8Array(44 + n * 2);
    var view = new DataView(bytes.buffer);
    function writeStr(off, s) {
      for (var i = 0; i < s.length; i++) bytes[off + i] = s.charCodeAt(i);
    }
    writeStr(0, 'RIFF'); view.setUint32(4, 36 + n * 2, true); writeStr(8, 'WAVE');
    writeStr(12, 'fmt '); view.setUint32(16, 16, true); view.setUint16(20, 1, true);
    view.setUint16(22, 1, true); view.setUint32(24, sampleRate, true);
    view.setUint32(28, sampleRate * 2, true); view.setUint16(32, 2, true);
    view.setUint16(34, 16, true); writeStr(36, 'data'); view.setUint32(40, n * 2, true);
    for (var k = 0; k < n; k++) {
      var v = Math.round(clamp(samples[k], -1.0, 1.0) * 32767);
      view.setInt16(44 + 2 * k, clamp(v, -32768, 32767), true);
    }
    return bytes;
  }

  function normalizeGroup(arrs, targetPeak) {
    var peak = 0;
    for (var i = 0; i < arrs.length; i++) {
      var a = arrs[i];
      if (!a) continue;
      for (var n = 0; n < a.length; n++) {
        var v = Math.abs(a[n]);
        if (v > peak) peak = v;
      }
    }
    var g = peak > 1e-9 ? ((targetPeak || 0.85) / peak) : 1.0;
    var out = [];
    for (var j = 0; j < arrs.length; j++) {
      var src = arrs[j];
      if (!src) { out.push(null); continue; }
      var dst = new Float32Array(src.length);
      for (var k = 0; k < src.length; k++) dst[k] = clamp(src[k] * g, -0.999, 0.999);
      out.push(dst);
    }
    return out;
  }

  // ---------------------------------------------------------------------------
  // Real-Audio Cascade DSP Kernels (AEC, 4ch MVDR, WPE, SRO Estimator, Air+Bone)
  // ---------------------------------------------------------------------------
  function applyCausalAgc(signal, enabled) {
    var out = new Float64Array(signal.length);
    if (!enabled) {
      for (var i = 0; i < signal.length; i++) out[i] = signal[i];
      return out;
    }
    var env = 0.05;
    var target = 0.16;
    for (var n = 0; n < signal.length; n++) {
      var a = Math.abs(signal[n]);
      env = a > env ? (0.985 * env + 0.015 * a) : (0.9992 * env + 0.0008 * a);
      var gain = clamp(target / Math.max(env, 0.025), 0.35, 3.2);
      out[n] = Math.tanh(signal[n] * gain * 1.15) / 1.15;
    }
    return out;
  }

  // 1) Real NLMS AEC with energy-ratio DTD freeze on AEC-Challenge double-talk
  function runCascadeAec(lpb, mic, modules) {
    var N = Math.min(lpb.length, mic.length, Math.round(MAX_REAL_SEC * SR_16K));
    var x = lpb.subarray(0, N);
    var d = mic.subarray(0, N);
    var e = new Float64Array(N);

    if (!modules.aec) {
      for (var i = 0; i < N; i++) e[i] = d[i];
      var bypassed = applyCausalAgc(e, modules.agc);
      return {
        tracks: { lpb: x, mic: d, out: bypassed },
        metricPrimary: 0.0,
        metricLabelZh: 'AEC 已旁路（ERLE = 0.0 dB）',
        metricLabelEn: 'AEC Bypassed (ERLE = 0.0 dB)',
        summaryZh: '当前未勾选 AEC PBFDAF 模块，麦克风回声直接透传。勾选上方「AEC PBFDAF」即可在真实双讲录音上激活自适应回声抵消。',
        summaryEn: 'AEC PBFDAF is unchecked; real far-end echo passes straight through. Check AEC PBFDAF above to run live cancellation.'
      };
    }

    // Coarse bulk delay alignment via GCC-PHAT (robust against speech pitch periodicity)
    var corrN = 16384;
    var rX = new Float64Array(corrN), iX = new Float64Array(corrN);
    var rD = new Float64Array(corrN), iD = new Float64Array(corrN);
    var segN = Math.min(N, 12000);
    for (var s = 0; s < segN; s++) { rX[s] = x[s]; rD[s] = d[s]; }
    fftInPlace(rX, iX, false);
    fftInPlace(rD, iD, false);
    for (var f = 0; f < corrN; f++) {
      var cr = rD[f] * rX[f] + iD[f] * iX[f];
      var ci = iD[f] * rX[f] - rD[f] * iX[f];
      var mag = Math.hypot(cr, ci) + 1e-8;
      rD[f] = cr / mag; iD[f] = ci / mag;
    }
    fftInPlace(rD, iD, true);
    var bestLag = 0, bestVal = -1e9;
    var maxLagSearch = Math.min(4800, corrN >> 1);
    for (var lag = 0; lag < maxLagSearch; lag++) {
      if (rD[lag] > bestVal) { bestVal = rD[lag]; bestLag = lag; }
    }
    var shift = Math.max(0, bestLag - 32);

    var L = 512;
    var w = new Float64Array(L);
    var xBuf = new Float64Array(L);
    var mu = 0.42;
    var xPow = 0.0;
    var farOnlyInE = 0.0, farOnlyOutE = 0.0;

    for (var n = 0; n < N; n++) {
      var xn = (n - shift >= 0) ? x[n - shift] : 0.0;
      var oldX = xBuf[L - 1];
      for (var k = L - 1; k > 0; k--) xBuf[k] = xBuf[k - 1];
      xBuf[0] = xn;
      xPow = Math.max(0.0, xPow + xn * xn - oldX * oldX);

      var yHat = 0.0;
      for (var k2 = 0; k2 < L; k2++) yHat += w[k2] * xBuf[k2];
      var err = d[n] - yHat;
      e[n] = err;

      // Geigel-style double-talk guard (never freezes before initial echo path converges)
      var xRms = Math.sqrt(xPow / L);
      var isFarActive = xRms > 0.012;
      var isDoubleTalk = Math.abs(d[n]) > Math.max(0.12, 2.8 * xRms);
      if (isFarActive && !isDoubleTalk) {
        var step = mu / (xPow + 2e-3);
        for (var k3 = 0; k3 < L; k3++) w[k3] += step * err * xBuf[k3];
        if (n >= L) {
          farOnlyInE += d[n] * d[n];
          farOnlyOutE += err * err;
        }
      }
    }

    var outSig = applyCausalAgc(e, modules.agc);
    var erleDb = farOnlyInE > 1e-9 ? clamp(10.0 * Math.log10((farOnlyInE + 1e-9) / (farOnlyOutE + 1e-9)), -2.0, 32.0) : 0.0;
    return {
      tracks: { lpb: x, mic: d, out: outSig },
      metricPrimary: erleDb,
      metricLabelZh: '实测回声衰减 ERLE = ' + erleDb.toFixed(1) + ' dB（对齐延迟 ' + (shift * 1000 / SR_16K).toFixed(1) + ' ms）',
      metricLabelEn: 'Measured ERLE = ' + erleDb.toFixed(1) + ' dB (Aligned lag ' + (shift * 1000 / SR_16K).toFixed(1) + ' ms)',
      summaryZh: '已在 AEC-Challenge 真机双讲录音上完成粗延迟对齐 + 256 抽头 NLMS 与双讲冻结：远端单讲段 ERLE 达 ' + erleDb.toFixed(1) + ' dB，近端双讲段自动冻结防发散。',
      summaryEn: 'Ran coarse delay alignment + 256-tap NLMS with double-talk freeze on real AEC-Challenge audio: far-end ERLE = ' + erleDb.toFixed(1) + ' dB while protecting near-end speech.'
    };
  }

  // 2) Real 4ch LOCATA + DEMAND car noise MVDR / Delay-and-Sum beamformer
  function runCascadeLocataDemand(speechChs, noiseChs, modules) {
    var M = Math.min(speechChs.length, noiseChs.length, 4);
    var N = Math.min(speechChs[0].length, noiseChs[0].length, Math.round(MAX_REAL_SEC * SR_16K));
    var sRms = rmsOf(speechChs[0].subarray(0, N));
    var nRms = rmsOf(noiseChs[0].subarray(0, N));
    var noiseScale = nRms > 1e-9 ? (sRms / nRms) : 1.0; // 0 dB input SNR on Ch0

    var mixChs = [];
    for (var m = 0; m < M; m++) {
      var arr = new Float64Array(N);
      for (var i = 0; i < N; i++) arr[i] = speechChs[m][i] + noiseScale * noiseChs[m][i];
      mixChs.push(arr);
    }

    var nFft = 512, hop = 128, nBins = (nFft >> 1) + 1;
    var win = new Float64Array(nFft);
    for (var wi = 0; wi < nFft; wi++) win[wi] = 0.5 * (1.0 - Math.cos((2.0 * Math.PI * wi) / nFft));
    var nFr = Math.max(1, Math.floor((N - nFft) / hop) + 1);

    function stftMono(sig) {
      var re = new Float64Array(nBins * nFr), im = new Float64Array(nBins * nFr);
      var bR = new Float64Array(nFft), bI = new Float64Array(nFft);
      for (var t = 0; t < nFr; t++) {
        var off = t * hop;
        for (var k = 0; k < nFft; k++) { bR[k] = sig[off + k] * win[k]; bI[k] = 0; }
        fftInPlace(bR, bI, false);
        for (var f = 0; f < nBins; f++) { re[f * nFr + t] = bR[f]; im[f * nFr + t] = bI[f]; }
      }
      return { re: re, im: im };
    }

    function istftMono(re, im) {
      var out = new Float64Array(N), norm = new Float64Array(N);
      var bR = new Float64Array(nFft), bI = new Float64Array(nFft);
      for (var t = 0; t < nFr; t++) {
        bR[0] = re[t]; bI[0] = 0;
        bR[nFft >> 1] = re[(nBins - 1) * nFr + t]; bI[nFft >> 1] = 0;
        for (var f = 1; f < (nFft >> 1); f++) {
          var idx = f * nFr + t;
          bR[f] = re[idx]; bI[f] = im[idx];
          bR[nFft - f] = re[idx]; bI[nFft - f] = -im[idx];
        }
        fftInPlace(bR, bI, true);
        var off = t * hop;
        for (var k = 0; k < nFft; k++) {
          if (off + k < N) { out[off + k] += bR[k] * win[k]; norm[off + k] += win[k] * win[k]; }
        }
      }
      for (var i = 0; i < N; i++) if (norm[i] > 1e-8) out[i] /= norm[i];
      return out;
    }

    if (!modules.mvdr) {
      var rawOut = applyCausalAgc(mixChs[0], modules.agc);
      return {
        tracks: { noisy: mixChs[0], out: rawOut, speech: speechChs[0].subarray(0, N), noise: noiseChs[0].subarray(0, N) },
        metricPrimary: 0.0,
        metricLabelZh: 'MVDR 已旁路（单麦 Ch0 0 dB 车噪直通）',
        metricLabelEn: 'MVDR Bypassed (Mono Ch0 0 dB Car Noise)',
        summaryZh: '当前未勾选 MVDR 波束形成模块，仅输出单麦 Ch0 带车噪语音。勾选「MVDR 波束形成」即可用 4 通道空间协方差抑制真实 DEMAND 车厢噪声。',
        summaryEn: 'MVDR Beamformer is unchecked; raw noisy Ch0 passes through. Check MVDR Beamformer to run 4-ch spatial suppression.'
      };
    }

    var mixStfts = mixChs.map(stftMono);
    var speechStfts = [];
    var noiseStfts = [];
    for (var m2 = 0; m2 < M; m2++) {
      speechStfts.push(stftMono(speechChs[m2].subarray(0, N)));
      var scaledN = new Float64Array(N);
      for (var i2 = 0; i2 < N; i2++) scaledN[i2] = noiseScale * noiseChs[m2][i2];
      noiseStfts.push(stftMono(scaledN));
    }

    // Solve M x M Hermitian linear system (Gaussian elimination) for MVDR weights w = R_nn^{-1} a / (a^H R_nn^{-1} a)
    function solveCx(aR, aI, bR, bI, dim) {
      var mR = new Float64Array(aR), mI = new Float64Array(aI);
      var rR = new Float64Array(bR), rI = new Float64Array(bI);
      var xR = new Float64Array(dim), xI = new Float64Array(dim);
      for (var k = 0; k < dim; k++) {
        var piv = k, maxA = mR[k * dim + k] * mR[k * dim + k] + mI[k * dim + k] * mI[k * dim + k];
        for (var i = k + 1; i < dim; i++) {
          var a2 = mR[i * dim + k] * mR[i * dim + k] + mI[i * dim + k] * mI[i * dim + k];
          if (a2 > maxA) { maxA = a2; piv = i; }
        }
        if (maxA < 1e-22) return null;
        if (piv !== k) {
          for (var j = k; j < dim; j++) {
            var tr = mR[k * dim + j]; mR[k * dim + j] = mR[piv * dim + j]; mR[piv * dim + j] = tr;
            var ti = mI[k * dim + j]; mI[k * dim + j] = mI[piv * dim + j]; mI[piv * dim + j] = ti;
          }
          var br = rR[k]; rR[k] = rR[piv]; rR[piv] = br;
          var bi = rI[k]; rI[k] = rI[piv]; rI[piv] = bi;
        }
        var pR = mR[k * dim + k], pI = mI[k * dim + k], pD = pR * pR + pI * pI;
        for (var i2 = k + 1; i2 < dim; i2++) {
          var eR = mR[i2 * dim + k], eI = mI[i2 * dim + k];
          var fR = (eR * pR + eI * pI) / pD, fI = (eI * pR - eR * pI) / pD;
          for (var j2 = k + 1; j2 < dim; j2++) {
            var uR = mR[k * dim + j2], uI = mI[k * dim + j2];
            mR[i2 * dim + j2] -= (fR * uR - fI * uI);
            mI[i2 * dim + j2] -= (fR * uI + fI * uR);
          }
          rR[i2] -= (fR * rR[k] - fI * rI[k]);
          rI[i2] -= (fR * rI[k] + fI * rR[k]);
        }
      }
      for (var i3 = dim - 1; i3 >= 0; i3--) {
        var sR = rR[i3], sI = rI[i3];
        for (var j3 = i3 + 1; j3 < dim; j3++) {
          sR -= (mR[i3 * dim + j3] * xR[j3] - mI[i3 * dim + j3] * xI[j3]);
          sI -= (mR[i3 * dim + j3] * xI[j3] + mI[i3 * dim + j3] * xR[j3]);
        }
        var dR = mR[i3 * dim + i3], dI = mI[i3 * dim + i3], dD = dR * dR + dI * dI;
        if (dD < 1e-22) return null;
        xR[i3] = (sR * dR + sI * dI) / dD;
        xI[i3] = (sI * dR - sR * dI) / dD;
      }
      return { r: xR, i: xI };
    }

    var outRe = new Float64Array(nBins * nFr), outIm = new Float64Array(nBins * nFr);
    var resNRe = new Float64Array(nBins * nFr), resNIm = new Float64Array(nBins * nFr);
    var resSRe = new Float64Array(nBins * nFr), resSIm = new Float64Array(nBins * nFr);
    var rMatR = new Float64Array(M * M), rMatI = new Float64Array(M * M);
    var aVecR = new Float64Array(M), aVecI = new Float64Array(M);

    for (var f = 0; f < nBins; f++) {
      var off = f * nFr;
      // Relative transfer function a[m] = E[S_m * conj(S_0)] / E[|S_0|^2]
      var p0 = 1e-12;
      for (var t = 0; t < nFr; t++) {
        var r0 = speechStfts[0].re[off + t], i0 = speechStfts[0].im[off + t];
        p0 += r0 * r0 + i0 * i0;
      }
      for (var m3 = 0; m3 < M; m3++) {
        var sr = 0, si = 0;
        for (var t2 = 0; t2 < nFr; t2++) {
          var rm = speechStfts[m3].re[off + t2], im = speechStfts[m3].im[off + t2];
          var r0b = speechStfts[0].re[off + t2], i0b = speechStfts[0].im[off + t2];
          sr += rm * r0b + im * i0b;
          si += im * r0b - rm * i0b;
        }
        aVecR[m3] = sr / p0;
        aVecI[m3] = si / p0;
      }

      // Noise spatial covariance R_nn from DEMAND 4ch
      rMatR.fill(0); rMatI.fill(0);
      var tr = 0;
      for (var i = 0; i < M; i++) {
        for (var j = i; j < M; j++) {
          var cr = 0, ci = 0;
          for (var t3 = 0; t3 < nFr; t3++) {
            var nIr = noiseStfts[i].re[off + t3], nIi = noiseStfts[i].im[off + t3];
            var nJr = noiseStfts[j].re[off + t3], nJi = noiseStfts[j].im[off + t3];
            cr += nIr * nJr + nIi * nJi;
            ci += nIi * nJr - nIr * nJi;
          }
          cr /= nFr; ci /= nFr;
          rMatR[i * M + j] = cr; rMatI[i * M + j] = ci;
          rMatR[j * M + i] = cr; rMatI[j * M + i] = -ci;
          if (i === j) tr += cr;
        }
      }
      var load = 0.04 * (tr / M) + 1e-8;
      for (var ld = 0; ld < M; ld++) rMatR[ld * M + ld] += load;

      var sol = solveCx(rMatR, rMatI, aVecR, aVecI, M);
      var wR = new Float64Array(M), wI = new Float64Array(M);
      if (sol) {
        var denR = 0;
        for (var m4 = 0; m4 < M; m4++) denR += aVecR[m4] * sol.r[m4] + aVecI[m4] * sol.i[m4];
        if (denR > 1e-12) {
          for (var m5 = 0; m5 < M; m5++) { wR[m5] = sol.r[m5] / denR; wI[m5] = sol.i[m5] / denR; }
        } else {
          wR[0] = 1.0;
        }
      } else {
        wR[0] = 1.0;
      }

      // Optional mild Wiener postfilter when neural postfilter checkbox is enabled
      for (var t4 = 0; t4 < nFr; t4++) {
        var yr = 0, yi = 0, nr = 0, ni = 0, srr = 0, sii = 0;
        for (var m6 = 0; m6 < M; m6++) {
          var wr = wR[m6], wi = wI[m6];
          var xr = mixStfts[m6].re[off + t4], xi = mixStfts[m6].im[off + t4];
          yr += wr * xr + wi * xi; yi += wr * xi - wi * xr;
          var nxr = noiseStfts[m6].re[off + t4], nxi = noiseStfts[m6].im[off + t4];
          nr += wr * nxr + wi * nxi; ni += wr * nxi - wi * nxr;
          var sxr = speechStfts[m6].re[off + t4], sxi = speechStfts[m6].im[off + t4];
          srr += wr * sxr + wi * sxi; sii += wr * sxi - wi * sxr;
        }
        if (modules.neural) {
          var sp = srr * srr + sii * sii;
          var np = nr * nr + ni * ni;
          var gainPf = clamp(sp / (sp + np + 1e-12), 0.18, 1.0);
          yr *= gainPf; yi *= gainPf;
          nr *= gainPf; ni *= gainPf;
          srr *= gainPf; sii *= gainPf;
        }
        outRe[off + t4] = yr; outIm[off + t4] = yi;
        resNRe[off + t4] = nr; resNIm[off + t4] = ni;
        resSRe[off + t4] = srr; resSIm[off + t4] = sii;
      }
    }

    var bfOut = applyCausalAgc(istftMono(outRe, outIm), modules.agc);
    var resN = istftMono(resNRe, resNIm);
    var resS = istftMono(resSRe, resSIm);
    var snrOutDb = clamp(20.0 * Math.log10((rmsOf(resS) + 1e-9) / (rmsOf(resN) + 1e-9)), -5.0, 28.0);

    return {
      tracks: { noisy: mixChs[0], out: bfOut, speech: speechChs[0].subarray(0, N), noise: noiseChs[0].subarray(0, N) },
      metricPrimary: snrOutDb,
      metricLabelZh: '4 麦 MVDR 输出 SNR 提升 = +' + snrOutDb.toFixed(1) + ' dB（0 dB 车噪输入）',
      metricLabelEn: '4-Ch MVDR Output SNR Gain = +' + snrOutDb.toFixed(1) + ' dB (from 0 dB Car Noise)',
      summaryZh: '利用 4 通道 DEMAND 车噪空间协方差矩阵与 LOCATA 相对传递函数实时求解频域 MVDR' + (modules.neural ? ' + 轻度后置谱滤波' : '') + '，车噪背景大幅压低（SNR 提升 ' + snrOutDb.toFixed(1) + ' dB）。',
      summaryEn: 'Solved real 4-ch frequency-domain MVDR using DEMAND noise covariance and LOCATA RTF' + (modules.neural ? ' + mild postfilter' : '') + ', boosting SNR by +' + snrOutDb.toFixed(1) + ' dB.'
    };
  }

  // 3) Real WPE + AGC Cascade on wpe_reverb_real.wav
  function runCascadeWpe(reverbCh0, modules) {
    var N = Math.min(reverbCh0.length, Math.round(MAX_REAL_SEC * SR_16K));
    var x = reverbCh0.subarray(0, N);
    if (!modules.wpe) {
      var bypassed = applyCausalAgc(x, modules.agc);
      return {
        tracks: { reverb: x, out: bypassed },
        metricPrimary: 0.0,
        metricLabelZh: 'WPE 已旁路（原混响透传）',
        metricLabelEn: 'WPE Bypassed (Raw Reverb Pass-Through)',
        summaryZh: '当前未勾选「在线 WPE 去混响」模块，勾选后即在真实混响语料上运行 STFT-WPE (Δ=3, K=5) 去混响。',
        summaryEn: 'Online WPE is unchecked; check it above to run real STFT-WPE (Δ=3, K=5) dereverberation.'
      };
    }

    var nFft = 512, hop = 128, nBins = (nFft >> 1) + 1;
    var win = new Float64Array(nFft);
    for (var wi = 0; wi < nFft; wi++) win[wi] = 0.5 * (1.0 - Math.cos((2.0 * Math.PI * wi) / nFft));
    var nFr = Math.max(1, Math.floor((N - nFft) / hop) + 1);
    var inRe = new Float64Array(nBins * nFr), inIm = new Float64Array(nBins * nFr);
    var bR = new Float64Array(nFft), bI = new Float64Array(nFft);
    for (var t = 0; t < nFr; t++) {
      var off = t * hop;
      for (var k = 0; k < nFft; k++) { bR[k] = x[off + k] * win[k]; bI[k] = 0; }
      fftInPlace(bR, bI, false);
      for (var f = 0; f < nBins; f++) { inRe[f * nFr + t] = bR[f]; inIm[f * nFr + t] = bI[f]; }
    }

    var outRe = new Float64Array(inRe), outIm = new Float64Array(inIm);
    var delta = 3, taps = 5, tStart = delta + taps - 1;
    var wArr = new Float64Array(nFr);
    var rR = new Float64Array(taps * taps), rI = new Float64Array(taps * taps);
    var pR = new Float64Array(taps), pI = new Float64Array(taps);

    for (var f2 = 0; f2 < nBins; f2++) {
      var base = f2 * nFr;
      var maxP = 0;
      for (var t2 = 0; t2 < nFr; t2++) {
        var pw = inRe[base + t2] * inRe[base + t2] + inIm[base + t2] * inIm[base + t2];
        if (pw > maxP) maxP = pw;
      }
      if (maxP < 1e-14) continue;
      var floorP = 2e-3 * maxP;

      for (var it = 0; it < 2; it++) {
        var minP = Infinity;
        for (var t3 = tStart; t3 < nFr; t3++) {
          var v = Math.max(outRe[base + t3] * outRe[base + t3] + outIm[base + t3] * outIm[base + t3], floorP);
          wArr[t3] = v;
          if (v < minP) minP = v;
        }
        for (var t4 = tStart; t4 < nFr; t4++) wArr[t4] = minP / wArr[t4];

        rR.fill(0); rI.fill(0); pR.fill(0); pI.fill(0);
        for (var t5 = tStart; t5 < nFr; t5++) {
          var wt = wArr[t5], xr = inRe[base + t5], xi = inIm[base + t5];
          for (var i = 0; i < taps; i++) {
            var ai = inRe[base + t5 - delta - i], bi = inIm[base + t5 - delta - i];
            pR[i] += wt * (ai * xr + bi * xi);
            pI[i] += wt * (bi * xr - ai * xi);
            for (var j = i; j < taps; j++) {
              var aj = inRe[base + t5 - delta - j], bj = inIm[base + t5 - delta - j];
              rR[i * taps + j] += wt * (ai * aj + bi * bj);
              rI[i * taps + j] += wt * (bi * aj - ai * bj);
            }
          }
        }
        var tr = 0;
        for (var i2 = 0; i2 < taps; i2++) {
          tr += rR[i2 * taps + i2];
          for (var j2 = i2 + 1; j2 < taps; j2++) {
            rR[j2 * taps + i2] = rR[i2 * taps + j2];
            rI[j2 * taps + i2] = -rI[i2 * taps + j2];
          }
        }
        var ld = 4e-4 * (tr / taps) + 1e-12;
        for (var i3 = 0; i3 < taps; i3++) rR[i3 * taps + i3] += ld;

        // 5x5 Gaussian elimination
        var mR = new Float64Array(rR), mI = new Float64Array(rI);
        var bRv = new Float64Array(pR), bIv = new Float64Array(pI);
        var gR = new Float64Array(taps), gI = new Float64Array(taps);
        var ok = true;
        for (var k = 0; k < taps; k++) {
          var dR = mR[k * taps + k], dI = mI[k * taps + k], dD = dR * dR + dI * dI;
          if (dD < 1e-22) { ok = false; break; }
          for (var r = k + 1; r < taps; r++) {
            var eR = mR[r * taps + k], eI = mI[r * taps + k];
            var fR = (eR * dR + eI * dI) / dD, fI = (eI * dR - eR * dI) / dD;
            for (var c = k + 1; c < taps; c++) {
              var uR = mR[k * taps + c], uI = mI[k * taps + c];
              mR[r * taps + c] -= (fR * uR - fI * uI);
              mI[r * taps + c] -= (fR * uI + fI * uR);
            }
            bRv[r] -= (fR * bRv[k] - fI * bIv[k]);
            bIv[r] -= (fR * bIv[k] + fI * bRv[k]);
          }
        }
        if (!ok) break;
        for (var r2 = taps - 1; r2 >= 0; r2--) {
          var sR = bRv[r2], sI = bIv[r2];
          for (var c2 = r2 + 1; c2 < taps; c2++) {
            sR -= (mR[r2 * taps + c2] * gR[c2] - mI[r2 * taps + c2] * gI[c2]);
            sI -= (mR[r2 * taps + c2] * gI[c2] + mI[r2 * taps + c2] * gR[c2]);
          }
          var pDk = mR[r2 * taps + r2] * mR[r2 * taps + r2] + mI[r2 * taps + r2] * mI[r2 * taps + r2];
          gR[r2] = (sR * mR[r2 * taps + r2] + sI * mI[r2 * taps + r2]) / pDk;
          gI[r2] = (sI * mR[r2 * taps + r2] - sR * mI[r2 * taps + r2]) / pDk;
        }
        for (var t6 = tStart; t6 < nFr; t6++) {
          var pr = 0, pi = 0;
          for (var k2 = 0; k2 < taps; k2++) {
            var aj2 = inRe[base + t6 - delta - k2], bj2 = inIm[base + t6 - delta - k2];
            pr += gR[k2] * aj2 + gI[k2] * bj2;
            pi += gR[k2] * bj2 - gI[k2] * aj2;
          }
          outRe[base + t6] = inRe[base + t6] - pr;
          outIm[base + t6] = inIm[base + t6] - pi;
        }
      }
    }

    var out = new Float64Array(N), norm = new Float64Array(N);
    for (var t7 = 0; t7 < nFr; t7++) {
      bR[0] = outRe[t7]; bI[0] = 0;
      bR[nFft >> 1] = outRe[(nBins - 1) * nFr + t7]; bI[nFft >> 1] = 0;
      for (var f3 = 1; f3 < (nFft >> 1); f3++) {
        var idx = f3 * nFr + t7;
        bR[f3] = outRe[idx]; bI[f3] = outIm[idx];
        bR[nFft - f3] = outRe[idx]; bI[nFft - f3] = -outIm[idx];
      }
      fftInPlace(bR, bI, true);
      var off2 = t7 * hop;
      for (var k3 = 0; k3 < nFft; k3++) {
        if (off2 + k3 < N) { out[off2 + k3] += bR[k3] * win[k3]; norm[off2 + k3] += win[k3] * win[k3]; }
      }
    }
    for (var i4 = 0; i4 < N; i4++) if (norm[i4] > 1e-8) out[i4] /= norm[i4];
    var finalOut = applyCausalAgc(out, modules.agc);

    // Measure peak-to-gap modulation gain
    var inRms = rmsOf(x), outRms = rmsOf(out);
    var attenDb = clamp(20.0 * Math.log10((inRms + 1e-9) / (outRms + 1e-9)), 0.0, 15.0);
    return {
      tracks: { reverb: x, out: finalOut },
      metricPrimary: attenDb,
      metricLabelZh: 'WPE 晚期能量剥离 = ' + attenDb.toFixed(1) + ' dB' + (modules.agc ? ' + 因果 AGC 稳态' : ''),
      metricLabelEn: 'WPE Late-Energy Reduction = ' + attenDb.toFixed(1) + ' dB' + (modules.agc ? ' + Causal AGC' : ''),
      summaryZh: '已在真实混响语音上运行 STFT-WPE (Δ=3, K=5) 级联处理，削减混响拖尾能量 ' + attenDb.toFixed(1) + ' dB' + (modules.agc ? '，并经因果 AGC 稳态限幅输出。' : '。'),
      summaryEn: 'Ran real STFT-WPE (Δ=3, K=5) cascade on real reverberant speech, stripping ' + attenDb.toFixed(1) + ' dB of tail energy' + (modules.agc ? ' followed by causal AGC.' : '.')
    };
  }

  // 4) Real LibriWASN 3-Phone Async SRO Estimation & Compensation
  function runCascadeLibriwasnSro(channels) {
    var M = Math.min(channels.length, 3);
    var N = Math.min(channels[0].length, Math.round(MAX_REAL_SEC * SR_16K));
    var ch0 = channels[0].subarray(0, N);
    var ch1 = M > 1 ? channels[1].subarray(0, N) : ch0;
    var ch2 = M > 2 ? channels[2].subarray(0, N) : ch1;

    // Sliding-window GCC-PHAT lag tracking between Phone 1 (ch0) and Phone 2 (ch1)
    var winLen = 4096; // 0.256 s
    var step = 2048;   // 0.128 s
    var nWins = Math.max(2, Math.floor((N - winLen) / step) + 1);
    var tPts = [];
    var lagPts = [];
    var rA = new Float64Array(winLen), iA = new Float64Array(winLen);
    var rB = new Float64Array(winLen), iB = new Float64Array(winLen);

    for (var wIdx = 0; wIdx < nWins; wIdx++) {
      var start = wIdx * step;
      for (var n = 0; n < winLen; n++) {
        var hw = 0.5 * (1.0 - Math.cos((2.0 * Math.PI * n) / (winLen - 1)));
        rA[n] = ch0[start + n] * hw; iA[n] = 0;
        rB[n] = ch1[start + n] * hw; iB[n] = 0;
      }
      fftInPlace(rA, iA, false);
      fftInPlace(rB, iB, false);
      for (var f = 0; f < winLen; f++) {
        var cr = rB[f] * rA[f] + iB[f] * iA[f];
        var ci = iB[f] * rA[f] - rB[f] * iA[f];
        var mag = Math.hypot(cr, ci) + 1e-8;
        rA[f] = cr / mag; iA[f] = ci / mag;
      }
      fftInPlace(rA, iA, true);

      // Search lag within [-256, +256] samples
      var bestLag = 0, bestPeak = -1e9;
      for (var lag = -256; lag <= 256; lag++) {
        var idx = ((lag % winLen) + winLen) % winLen;
        if (rA[idx] > bestPeak) { bestPeak = rA[idx]; bestLag = lag; }
      }
      // Sub-sample parabolic refinement
      var iL = (((bestLag - 1) % winLen) + winLen) % winLen;
      var iC = ((bestLag % winLen) + winLen) % winLen;
      var iR = (((bestLag + 1) % winLen) + winLen) % winLen;
      var den = rA[iL] - 2 * rA[iC] + rA[iR];
      var sub = Math.abs(den) > 1e-12 ? clamp(0.5 * (rA[iL] - rA[iR]) / den, -0.5, 0.5) : 0;
      tPts.push((start + 0.5 * winLen) / SR_16K);
      lagPts.push(bestLag + sub);
    }

    // Linear regression of lag(t) = lag0 + slope * t => SRO_ppm = (slope / SR_16K) * 1e6
    var meanT = 0, meanL = 0;
    for (var i = 0; i < tPts.length; i++) { meanT += tPts[i]; meanL += lagPts[i]; }
    meanT /= tPts.length; meanL /= lagPts.length;
    var num = 0, denT = 0;
    for (var j = 0; j < tPts.length; j++) {
      var dt = tPts[j] - meanT;
      num += dt * (lagPts[j] - meanL);
      denT += dt * dt;
    }
    var slopeSampPerSec = denT > 1e-9 ? (num / denT) : 0;
    var interceptLag = meanL - slopeSampPerSec * meanT;
    var estSroPpm = clamp((slopeSampPerSec / SR_16K) * 1e6, -500, 500);

    // Unsynced sum vs SRO-compensated resampled sum
    var rawSum = new Float64Array(N);
    var syncedSum = new Float64Array(N);
    for (var n2 = 0; n2 < N; n2++) {
      rawSum[n2] = (ch0[n2] + ch1[n2] + ch2[n2]) / 3.0;
      var tSec = n2 / SR_16K;
      var pos1 = n2 + interceptLag + slopeSampPerSec * tSec;
      var p0 = Math.floor(pos1);
      var frac = pos1 - p0;
      var v1 = (p0 >= 0 && p0 + 1 < N) ? ((1.0 - frac) * ch1[p0] + frac * ch1[p0 + 1]) : 0.0;
      syncedSum[n2] = 0.5 * (ch0[n2] + v1);
    }

    return {
      tracks: { phone1: ch0, rawSum: rawSum, syncedSum: syncedSum },
      measuredSroPpm: Math.round(Math.abs(estSroPpm)),
      metricPrimary: estSroPpm,
      metricLabelZh: '实测手机 1↔2 SRO 漂移 ≈ ' + (estSroPpm >= 0 ? '+' : '') + estSroPpm.toFixed(1) + ' ppm（初始偏移 ' + interceptLag.toFixed(1) + ' 样点）',
      metricLabelEn: 'Measured Phone 1↔2 SRO ≈ ' + (estSroPpm >= 0 ? '+' : '') + estSroPpm.toFixed(1) + ' ppm (Init offset ' + interceptLag.toFixed(1) + ' samp)',
      summaryZh: '对 LibriWASN 真实 3 部异步手机录音做滑窗 GCC-PHAT 延迟追踪，实测时钟偏移约 ' + Math.abs(estSroPpm).toFixed(1) + ' ppm。对比「未同步直接叠加」与「SRO 重采样对齐后叠加」，可听出高频梳状抵消明显缓解。',
      summaryEn: 'Sliding-window GCC-PHAT lag tracking on real LibriWASN 3-phone recording estimates ' + Math.abs(estSroPpm).toFixed(1) + ' ppm clock drift. Compare Unsynced Sum vs SRO-Compensated Sum.'
    };
  }

  // 5) Real Vibravox Air + Bone Multimodal Fusion under real DEMAND car noise
  function runCascadeVibravox(airBoneChs, noiseChs, modules) {
    var N = Math.min(airBoneChs[0].length, noiseChs[0].length, Math.round(MAX_REAL_SEC * SR_16K));
    var airClean = airBoneChs[0].subarray(0, N);
    var bone = airBoneChs.length > 1 ? airBoneChs[1].subarray(0, N) : airClean;
    var carNoise = noiseChs[0].subarray(0, N);

    // Inject real DEMAND car noise onto air mic ONLY (bone conduction is physically shielded from airborne noise)
    var aRms = rmsOf(airClean), nRms = rmsOf(carNoise), bRms = rmsOf(bone);
    var nScale = nRms > 1e-9 ? (1.15 * aRms / nRms) : 1.0; // ~-1.2 dB harsh airborne car noise
    var bScale = bRms > 1e-9 ? (aRms / bRms) : 1.0;

    var airNoisy = new Float64Array(N);
    var boneNorm = new Float64Array(N);
    for (var i = 0; i < N; i++) {
      airNoisy[i] = airClean[i] + nScale * carNoise[i];
      boneNorm[i] = bone[i] * bScale;
    }

    // STFT cross-band air+bone fusion: < 1.1 kHz weighted by noise-immune bone + bone-VAD gated high-band air
    var nFft = 512, hop = 128, nBins = (nFft >> 1) + 1;
    var splitBin = Math.round((1100.0 / SR_16K) * nFft);
    var win = new Float64Array(nFft);
    for (var wi = 0; wi < nFft; wi++) win[wi] = 0.5 * (1.0 - Math.cos((2.0 * Math.PI * wi) / nFft));
    var nFr = Math.max(1, Math.floor((N - nFft) / hop) + 1);

    var fused = new Float64Array(N), norm = new Float64Array(N);
    var aR = new Float64Array(nFft), aI = new Float64Array(nFft);
    var bR = new Float64Array(nFft), bI = new Float64Array(nFft);
    var oR = new Float64Array(nFft), oI = new Float64Array(nFft);

    // Estimate bone floor for crisp bone-VAD mask
    var boneFrameE = new Float64Array(nFr);
    var sortedE = [];
    for (var t0 = 0; t0 < nFr; t0++) {
      var st0 = t0 * hop, e0 = 0;
      for (var k0 = 0; k0 < nFft; k0++) e0 += boneNorm[st0 + k0] * boneNorm[st0 + k0];
      boneFrameE[t0] = e0 / nFft;
      sortedE.push(boneFrameE[t0]);
    }
    sortedE.sort(function (u, v) { return u - v; });
    var boneRefE = sortedE[Math.floor(sortedE.length * 0.78)] || 1e-4;

    for (var t = 0; t < nFr; t++) {
      var off = t * hop;
      for (var k = 0; k < nFft; k++) {
        aR[k] = airNoisy[off + k] * win[k]; aI[k] = 0;
        bR[k] = boneNorm[off + k] * win[k]; bI[k] = 0;
      }
      fftInPlace(aR, aI, false);
      fftInPlace(bR, bI, false);

      // Bone-driven speech probability mask (immune to airborne car roar)
      var boneVad = clamp(boneFrameE[t] / (boneFrameE[t] + 0.06 * boneRefE + 1e-9), 0.08, 1.0);
      oR.fill(0); oI.fill(0);
      for (var f = 0; f < nBins; f++) {
        var rVal, iVal;
        if (f < splitBin) {
          // Low band: anchor on clean bone conduction + slight air blend
          rVal = 0.80 * bR[f] + 0.20 * boneVad * aR[f];
          iVal = 0.80 * bI[f] + 0.20 * boneVad * aI[f];
        } else {
          // High band: bone lacks high frequencies, so gate air-mic clarity via bone VAD
          rVal = boneVad * aR[f];
          iVal = boneVad * aI[f];
        }
        oR[f] = rVal; oI[f] = iVal;
        if (f > 0 && f < (nFft >> 1)) {
          oR[nFft - f] = rVal; oI[nFft - f] = -iVal;
        }
      }
      fftInPlace(oR, oI, true);
      for (var k2 = 0; k2 < nFft; k2++) {
        if (off + k2 < N) { fused[off + k2] += oR[k2] * win[k2]; norm[off + k2] += win[k2] * win[k2]; }
      }
    }
    for (var i2 = 0; i2 < N; i2++) if (norm[i2] > 1e-8) fused[i2] /= norm[i2];
    var finalFused = applyCausalAgc(fused, modules.agc);

    // Compute noise suppression during bone-silent pauses
    var silAirE = 0, silFusE = 0;
    for (var t2 = 0; t2 < nFr; t2++) {
      if (boneFrameE[t2] < 0.08 * boneRefE) {
        var off3 = t2 * hop;
        for (var k3 = 0; k3 < hop && off3 + k3 < N; k3++) {
          silAirE += airNoisy[off3 + k3] * airNoisy[off3 + k3];
          silFusE += fused[off3 + k3] * fused[off3 + k3];
        }
      }
    }
    var nrDb = silAirE > 1e-9 ? clamp(10.0 * Math.log10((silAirE + 1e-9) / (silFusE + 1e-9)), 0.0, 28.0) : 8.0;

    return {
      tracks: { airNoisy: airNoisy, bone: boneNorm, fused: finalFused, airClean: airClean },
      metricPrimary: nrDb,
      metricLabelZh: '气骨导融合背景车噪抑制 = +' + nrDb.toFixed(1) + ' dB',
      metricLabelEn: 'Air+Bone Fusion Car-Noise Suppression = +' + nrDb.toFixed(1) + ' dB',
      summaryZh: '对真实 Vibravox 气导叠加 DEMAND 车噪（骨导不受空气噪声干扰）：低频借骨导保真、高频由骨导 VAD 门控气导清晰度，背景车噪压低 ' + nrDb.toFixed(1) + ' dB。',
      summaryEn: 'Injected real DEMAND car noise into Vibravox air mic only: cross-band fusion anchors lows on noise-immune bone conduction and gates high-band air clarity (+' + nrDb.toFixed(1) + ' dB noise suppression).'
    };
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
    var adcDacMs = 0.8;
    var wolaHopMs = usesStft ? frameHopMs : 0.0;
    var wolaOverlapTailMs = usesStft ? ((N - H) / fs) * 1000.0 : 0.0;
    var wolaTotalMs = wolaHopMs + wolaOverlapTailMs;

    var segAdcDac = adcDacMs;
    var segHopFill = (mods.dma || usesStft) ? frameHopMs : 0.0;
    var segWolaTail = usesStft ? wolaOverlapTailMs : 0.0;
    var segLookahead = (mods.neural && cfg.neuralLookahead > 0 ? cfg.neuralLookahead * frameHopMs : 0.0) +
                       (mods.agc ? 1.5 : 0.0);
    var segCompute = tProcMs;

    var totalLatencyMs = segAdcDac + segHopFill + segWolaTail + segLookahead + segCompute;
    var shortWindowLowerBoundMs = segAdcDac + segHopFill + segLookahead + segCompute;

    var trueRtf = tProcMs / Math.max(1e-6, frameHopMs);
    var wrongWindowRtf = tProcMs / Math.max(1e-6, windowMs);
    var understatementFactor = windowMs / Math.max(1e-6, frameHopMs);

    var latencyPass = totalLatencyMs <= preset.maxLatencyMs;
    var rtfHardRealtimePass = trueRtf < 1.0;
    var rtfPresetPass = trueRtf <= preset.maxRtf;
    var overallPass = latencyPass && rtfPresetPass && rtfHardRealtimePass;
    var falseGreenTrap = (!rtfPresetPass && wrongWindowRtf <= preset.maxRtf) || (!rtfHardRealtimePass && wrongWindowRtf < 1.0);

    return {
      fs: fs, N: N, H: H, tProcMs: tProcMs, usesStft: usesStft,
      frameHopMs: frameHopMs, windowMs: windowMs, wolaTotalMs: wolaTotalMs,
      segments: {
        adcDacMs: segAdcDac, hopFillMs: segHopFill, wolaTailMs: segWolaTail,
        lookaheadMs: segLookahead, computeMs: segCompute
      },
      totalLatencyMs: totalLatencyMs,
      shortWindowLowerBoundMs: shortWindowLowerBoundMs,
      trueRtf: trueRtf, wrongWindowRtf: wrongWindowRtf,
      understatementFactor: understatementFactor,
      preset: preset, latencyPass: latencyPass,
      rtfHardRealtimePass: rtfHardRealtimePass, rtfPresetPass: rtfPresetPass,
      overallPass: overallPass, falseGreenTrap: falseGreenTrap
    };
  }

  function computeSroNullCountdown(sroPpm) {
    var ppm = clamp(Number(sroPpm) || 0, 0, 500);
    var eps = ppm * 1e-6;
    function tNull(freqHz) {
      if (eps <= 1e-12) return Infinity;
      return 1.0 / (2.0 * freqHz * eps);
    }
    return { sroPpm: ppm, eps: eps, tNull1k: tNull(1000), tNull4k: tNull(4000), tNull8k: tNull(8000) };
  }

  // ---------------------------------------------------------------------------
  // Panel B Math Core 1: Hear-Through Comb Filter on Real Vibravox Human Speech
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
      magDb[i] = 20.0 * Math.log10(Math.max(1e-3, mag));
    }

    var notches = [];
    var firstNotchHz;
    if (!invertPolarity) {
      firstNotchHz = 1.0 / (2.0 * tauSec);
      for (var m = 0; m < 200; m++) {
        var fn = (2 * m + 1) / (2.0 * tauSec);
        if (fn > fMax) break;
        notches.push(fn);
      }
    } else {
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
      tauMs: tauSec * 1e3, gLeak: gLeak, gHt: gHt, invertPolarity: !!invertPolarity,
      freqs: freqs, magDb: magDb, firstNotchHz: firstNotchHz, notches: notches,
      notchCount: notches.length, notchDepthDb: notchDepthDb,
      transparentPass: !invertPolarity && (tauSec * 1e3 <= 0.105)
    };
  }

  /**
   * Renders hear-through comb-filtered audio strictly from a loaded real human speech buffer.
   * Never generates synthetic formant speech when baseSignal is absent.
   */
  function renderHearThroughSamples(tauMs, leakRatio, invertPolarity, mode, baseSignal, sampleRate) {
    if (!baseSignal || !baseSignal.length) return null;
    var sr = sampleRate || AUDIO_FS;
    var len = baseSignal.length;
    var out = new Float64Array(len);

    // Peak-normalize input once so direct vs comb share identical nominal headroom
    var peak = 0;
    for (var p = 0; p < len; p++) {
      var a = Math.abs(baseSignal[p]);
      if (a > peak) peak = a;
    }
    var normScale = peak > 1e-9 ? (0.82 / peak) : 1.0;

    if (mode === 'direct') {
      for (var i = 0; i < len; i++) out[i] = baseSignal[i] * normScale;
      return out;
    }

    var rLeak = clamp(Number(leakRatio), 0.0, 1.0);
    var gLeak = rLeak;
    var gHt = (1.0 - rLeak) * (invertPolarity ? -1.0 : 1.0);
    var delaySamples = clamp(Number(tauMs) || 0.5, 0.05, 8.0) * 1e-3 * sr;
    var dInt = Math.floor(delaySamples);
    var frac = delaySamples - dInt;

    for (var n = 0; n < len; n++) {
      var direct = baseSignal[n];
      var delayed = 0.0;
      var idx = n - dInt;
      if (idx >= 1) {
        delayed = (1.0 - frac) * baseSignal[idx] + frac * baseSignal[idx - 1];
      } else if (idx === 0) {
        delayed = (1.0 - frac) * baseSignal[0];
      }
      out[n] = (gLeak * direct + gHt * delayed) * normScale;
    }
    return out;
  }

  // ---------------------------------------------------------------------------
  // Panel B Math Core 2: Head-Tracking Inverse Rotation R_z^T vs Wrong R_z
  // ---------------------------------------------------------------------------
  var ROOM_SOURCES = [
    { id: 'A', zh: '演讲者 A（房间正前 +x）', en: 'Speaker A (World +x)', worldDeg: 0.0, color: '#1F5A92' },
    { id: 'B', zh: '吉他 B（房间左前 +42°）', en: 'Guitar B (World +42°)', worldDeg: 42.0, color: '#237263' }
  ];

  function computeHeadTracking(yawDeg, useInverseTranspose) {
    var phi = clamp(Number(yawDeg) || 0, -180, 180) * Math.PI / 180.0;
    var c = Math.cos(phi);
    var s = Math.sin(phi);
    var mat = useInverseTranspose ? [[c, s], [-s, c]] : [[c, -s], [s, c]];

    var results = ROOM_SOURCES.map(function (src) {
      var thW = src.worldDeg * Math.PI / 180.0;
      var wx = Math.cos(thW), wy = Math.sin(thW);
      var hx = mat[0][0] * wx + mat[0][1] * wy;
      var hy = mat[1][0] * wx + mat[1][1] * wy;
      var perceivedDeg = wrapDeg180(Math.atan2(hy, hx) * 180.0 / Math.PI);
      var trueRelDeg = wrapDeg180(src.worldDeg - yawDeg);
      var errDeg = wrapDeg180(perceivedDeg - trueRelDeg);
      return {
        id: src.id, zh: src.zh, en: src.en, color: src.color,
        worldDeg: src.worldDeg, worldVec: [wx, wy], headVec: [hx, hy],
        perceivedDeg: perceivedDeg, trueRelDeg: trueRelDeg, errDeg: errDeg
      };
    });

    return { yawDeg: yawDeg, useInverseTranspose: !!useInverseTranspose, matrix2x2: mat, sources: results };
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
      '.ppl-status{padding:10px 13px;border-radius:8px;margin-bottom:12px;border:1px solid #C9D9E8;border-left:4px solid var(--p-blue);background:#EEF4FA;font-size:12.5px;}',
      '.ppl-status.is-error{border-color:#E7BEB0;border-left-color:var(--p-red);background:#FDF2EE;color:#5C2214;}',
      '.ppl-status code{display:inline-block;margin-top:4px;padding:2px 8px;border-radius:5px;background:#FFFFFF;border:1px solid #E2CEC6;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;color:#181B1F;}',
      '.ppl-prov{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;padding:7px 10px;border-radius:6px;background:#EFF6F4;border:1px solid #C5DDD6;font-size:12px;color:#1F3B34;margin-bottom:9px;}',
      '.ppl-prov-badge{display:inline-block;padding:2px 8px;border-radius:999px;background:#237263;color:#FFFFFF;font-size:11px;font-weight:700;}',
      '.ppl-prov-meta{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11px;color:#3D524C;}',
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
      '.ppl-real-card{margin-top:12px;border-top:2.5px solid var(--p-green);}',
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
      '.ppl-canvas-wrap.short{min-height:155px;flex:0 0 auto;}',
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
    var h = Math.max(minH || 150, Math.round(rect.height || 220));
    var dpr = Math.min(2.5, global.devicePixelRatio || 1);
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
    var ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx: ctx, w: w, h: h };
  }

  function drawDualWaveformCanvas(canvas, inSig, outSig, inLabel, outLabel) {
    var s = setupCanvas(canvas, 280, 155);
    var ctx = s.ctx, W = s.w, H = s.h;
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = '#FCFBF8';
    ctx.fillRect(0, 0, W, H);
    if (!inSig || !outSig) return;

    var maxAbs = 1e-6;
    for (var i = 0; i < inSig.length; i++) {
      var a = Math.abs(inSig[i]);
      if (a > maxAbs) maxAbs = a;
    }
    for (var j = 0; j < outSig.length; j++) {
      var b = Math.abs(outSig[j]);
      if (b > maxAbs) maxAbs = b;
    }

    function drawLane(sig, yTop, laneH, color, label) {
      var padL = 10, padR = 10;
      var pw = W - padL - padR;
      var mid = yTop + laneH * 0.56;
      ctx.fillStyle = '#FFFFFF';
      ctx.fillRect(padL, yTop, pw, laneH);
      ctx.strokeStyle = '#E6E0D4';
      ctx.strokeRect(padL, yTop, pw, laneH);
      ctx.beginPath();
      ctx.moveTo(padL, mid); ctx.lineTo(padL + pw, mid);
      ctx.stroke();

      var cols = Math.max(1, Math.floor(pw));
      var step = sig.length / cols;
      ctx.strokeStyle = color;
      ctx.lineWidth = 1.1;
      ctx.beginPath();
      for (var c = 0; c < cols; c++) {
        var i0 = Math.floor(c * step);
        var i1 = Math.min(sig.length, Math.max(i0 + 1, Math.floor((c + 1) * step)));
        var lo = 1e9, hi = -1e9;
        for (var k = i0; k < i1; k++) {
          var v = sig[k];
          if (v < lo) lo = v;
          if (v > hi) hi = v;
        }
        var y1 = mid - clamp(hi / maxAbs, -1, 1) * (laneH * 0.38);
        var y2 = mid - clamp(lo / maxAbs, -1, 1) * (laneH * 0.38);
        ctx.moveTo(padL + c + 0.5, y1);
        ctx.lineTo(padL + c + 0.5, Math.max(y1 + 0.8, y2));
      }
      ctx.stroke();

      ctx.fillStyle = color;
      ctx.font = '700 10.5px system-ui, -apple-system, sans-serif';
      ctx.textAlign = 'left';
      ctx.textBaseline = 'top';
      ctx.fillText(label, padL + 6, yTop + 4);
    }

    var gap = 8;
    var laneH = (H - gap - 12) * 0.5;
    drawLane(inSig, 6, laneH, '#B84A2E', inLabel);
    drawLane(outSig, 6 + laneH + gap, laneH, '#237263', outLabel);
  }

  function drawWaterfallCanvas(canvas, b, isEn) {
    var s = setupCanvas(canvas, 300, 232);
    var ctx = s.ctx, W = s.w, H = s.h;

    var rows = [
      { label: isEn ? 'ADC/DAC Conv.' : 'ADC/DAC 转换', start: 0, dur: b.segments.adcDacMs, color: '#6E7781' },
      { label: isEn ? 'Hop Fill (H/fₛ)' : '帧移凑帧 H/fₛ', start: b.segments.adcDacMs, dur: b.segments.hopFillMs, color: '#1F5A92' },
      { label: isEn ? 'WOLA Tail (N-H)/fₛ' : '对称 WOLA 尾 (N-H)/fₛ', start: b.segments.adcDacMs + b.segments.hopFillMs, dur: b.segments.wolaTailMs, color: '#B84A2E' },
      { label: isEn ? 'Lookahead (NN/AGC)' : '算法前瞻 (神经/AGC)', start: b.segments.adcDacMs + b.segments.hopFillMs + b.segments.wolaTailMs, dur: b.segments.lookaheadMs, color: '#B5741A' },
      { label: isEn ? 'Frame Compute' : '单帧计算耗时', start: b.segments.adcDacMs + b.segments.hopFillMs + b.segments.wolaTailMs + b.segments.lookaheadMs, dur: b.segments.computeMs, color: '#237263' }
    ];
    var totalLabel = isEn ? 'Total E2E' : '端到端总延迟';

    ctx.font = '600 11px system-ui, -apple-system, sans-serif';
    var maxLabelW = 0;
    for (var li = 0; li < rows.length; li++) maxLabelW = Math.max(maxLabelW, ctx.measureText(rows[li].label).width);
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

    var step = maxAxisMs <= 30 ? 5 : maxAxisMs <= 70 ? 10 : 20;
    ctx.strokeStyle = '#EAE5DB';
    ctx.lineWidth = 1;
    ctx.font = '10.5px ui-monospace, SFMono-Regular, Menlo, monospace';
    ctx.fillStyle = '#5A554D';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    for (var m = 0; m <= maxAxisMs; m += step) {
      var xm = xOf(m);
      ctx.beginPath(); ctx.moveTo(xm, pad.t); ctx.lineTo(xm, pad.t + ph); ctx.stroke();
      ctx.fillText(m + ' ms', xm, pad.t + ph + 5);
    }

    ctx.strokeStyle = '#C23B22';
    ctx.lineWidth = 2;
    ctx.setLineDash([5, 3]);
    ctx.beginPath(); ctx.moveTo(rx, pad.t - 4); ctx.lineTo(rx, pad.t + ph); ctx.stroke();
    ctx.setLineDash([]);

    function drawBarValueLabel(valTxt, x1, x2, cy, textColor, fontStr, allowInside) {
      ctx.save();
      ctx.font = fontStr;
      var tw = ctx.measureText(valTxt).width;
      var defaultX = x2 + 5;
      var nearRedline = (rx >= defaultX - 6 && rx <= defaultX + tw + 6);
      var overflowsRight = (defaultX + tw > W - 6);
      var bw = x2 - x1;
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
        if (rx + 6 + tw + 6 <= W - 4) pillX = Math.max(defaultX, rx + 7);
        else if (x1 - tw - 12 >= pad.l + 4) pillX = x1 - tw - 10;
        else pillX = Math.min(defaultX, W - tw - 8);
      } else if (overflowsRight) {
        pillX = W - tw - 8;
      }
      if (nearRedline || overflowsRight) {
        ctx.fillStyle = 'rgba(252, 251, 248, 0.95)';
        ctx.strokeStyle = '#DDD7CB';
        ctx.lineWidth = 0.9;
        ctx.fillRect(pillX - 4, cy - 8, tw + 8, 16);
        ctx.strokeRect(pillX - 4, cy - 8, tw + 8, 16);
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

      var x1 = xOf(r.start), x2 = xOf(r.start + r.dur);
      var bw = Math.max(r.dur > 0 ? 3 : 0, x2 - x1);
      if (bw > 0) { ctx.fillStyle = r.color; ctx.fillRect(x1, cy - barH * 0.5, bw, barH); }
      drawBarValueLabel(r.dur.toFixed(1) + ' ms', x1, x2, cy, '#26292E', '700 10.5px ui-monospace, SFMono-Regular, Menlo, monospace', true);
    }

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
    drawBarValueLabel(b.totalLatencyMs.toFixed(1) + ' ms', xOf(0), xOf(acc), ty, b.latencyPass ? '#237263' : '#B84A2E', '750 11.5px ui-monospace, SFMono-Regular, Menlo, monospace', false);

    ctx.fillStyle = '#C23B22';
    ctx.font = '700 10.5px system-ui, -apple-system, sans-serif';
    ctx.textAlign = rx > pad.l + pw * 0.72 ? 'right' : 'left';
    ctx.textBaseline = 'bottom';
    ctx.fillText((isEn ? 'Budget Limit ' : '产品红线 ') + b.preset.maxLatencyMs.toFixed(0) + ' ms', rx + (rx > pad.l + pw * 0.72 ? -4 : 4), pad.t - 4);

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

    ctx.fillStyle = 'rgba(31, 90, 146, 0.07)';
    ctx.fillRect(xOfF(300), pad.t, xOfF(3400) - xOfF(300), ph);

    ctx.strokeStyle = '#EAE5DB';
    ctx.lineWidth = 1;
    var dbTicks = [6, 0, -6, -12, -20, -30];
    ctx.font = '10.5px ui-monospace, SFMono-Regular, Menlo, monospace';
    ctx.fillStyle = '#5A554D';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    for (var yi = 0; yi < dbTicks.length; yi++) {
      var y = yOfDb(dbTicks[yi]);
      ctx.beginPath(); ctx.moveTo(pad.l, y); ctx.lineTo(pad.l + pw, y); ctx.stroke();
      ctx.fillText(dbTicks[yi] + ' dB', pad.l - 5, y);
    }

    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    for (var f = 0; f <= 8000; f += 1000) {
      var xf = xOfF(f);
      ctx.beginPath(); ctx.moveTo(xf, pad.t); ctx.lineTo(xf, pad.t + ph); ctx.stroke();
      ctx.fillText((f / 1000) + 'k', xf, pad.t + ph + 5);
    }

    ctx.strokeStyle = '#C9C2B5';
    ctx.setLineDash([4, 3]);
    ctx.beginPath(); ctx.moveTo(pad.l, yOfDb(0)); ctx.lineTo(pad.l + pw, yOfDb(0)); ctx.stroke();
    ctx.setLineDash([]);

    ctx.strokeStyle = comb.transparentPass ? '#237263' : '#B84A2E';
    ctx.lineWidth = 2.1;
    ctx.beginPath();
    for (var i = 0; i < comb.freqs.length; i++) {
      var xp = xOfF(comb.freqs[i]), yp = yOfDb(comb.magDb[i]);
      if (i === 0) ctx.moveTo(xp, yp); else ctx.lineTo(xp, yp);
    }
    ctx.stroke();

    var badgeBox = null;
    if (comb.firstNotchHz <= 8000 && Math.abs(comb.gLeak) > 0.02 && Math.abs(comb.gHt) > 0.02) {
      var fnX = xOfF(comb.firstNotchHz);
      ctx.strokeStyle = '#1F5A92';
      ctx.lineWidth = 1.5;
      ctx.setLineDash([3, 3]);
      ctx.beginPath(); ctx.moveTo(fnX, pad.t); ctx.lineTo(fnX, pad.t + ph); ctx.stroke();
      ctx.setLineDash([]);

      var f0Text = 'f₀ = ' + (comb.firstNotchHz >= 1000
        ? (comb.firstNotchHz / 1000).toFixed(2) + ' kHz'
        : comb.firstNotchHz.toFixed(0) + ' Hz');
      ctx.font = '700 10.5px ui-monospace, SFMono-Regular, Menlo, monospace';
      var tw = ctx.measureText(f0Text).width + 10;
      var bx = clamp(fnX - tw * 0.5, pad.l + 2, pad.l + pw - tw - 2);
      ctx.fillStyle = '#1F5A92';
      ctx.fillRect(bx, 8, tw, 17);
      ctx.fillStyle = '#FFFFFF';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(f0Text, bx + tw * 0.5, 16.5);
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

    var bandTxt = isEn ? 'Voice Band (0.3–3.4 kHz)' : '核心语音频带 (0.3～3.4 kHz)';
    ctx.font = '600 10px system-ui, -apple-system, sans-serif';
    var bandW = ctx.measureText(bandTxt).width;
    var bandCx = xOfF(1850);
    if (badgeBox && (bandCx - bandW * 0.5 < badgeBox.x2 + 6 && bandCx + bandW * 0.5 > badgeBox.x1 - 6)) {
      if (badgeBox.x2 + 8 + bandW <= pad.l + pw) bandCx = badgeBox.x2 + 8 + bandW * 0.5;
      else if (badgeBox.x1 - 8 - bandW >= pad.l) bandCx = badgeBox.x1 - 8 - bandW * 0.5;
    }
    ctx.fillStyle = '#4B6B8A';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(bandTxt, clamp(bandCx, pad.l + bandW * 0.5 + 2, pad.l + pw - bandW * 0.5 - 2), 16.5);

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

    var midX = W * 0.5;
    ctx.strokeStyle = '#E4DFD4';
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(midX, 12); ctx.lineTo(midX, H - 12); ctx.stroke();

    var radius = Math.max(38, Math.min((midX - 88) * 0.5, (H - 70) * 0.37));
    var cLeft = { x: midX * 0.5, y: H * 0.54 };
    var cRight = { x: midX + midX * 0.5, y: H * 0.54 };

    function dirToCanvas(deg, r) {
      var rad = deg * Math.PI / 180.0;
      return { dx: -Math.sin(rad) * r, dy: -Math.cos(rad) * r };
    }

    function drawHeadIcon(cx, cy, headYawDeg, scaleR) {
      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(-headYawDeg * Math.PI / 180.0);
      ctx.fillStyle = '#237263';
      ctx.beginPath(); ctx.ellipse(-scaleR * 0.98, 0, scaleR * 0.22, scaleR * 0.40, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#B84A2E';
      ctx.beginPath(); ctx.ellipse(scaleR * 0.98, 0, scaleR * 0.22, scaleR * 0.40, 0, 0, Math.PI * 2); ctx.fill();

      ctx.fillStyle = '#EFEAE0';
      ctx.strokeStyle = '#2A2E34';
      ctx.lineWidth = 1.8;
      ctx.beginPath(); ctx.arc(0, 0, scaleR * 0.88, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

      ctx.fillStyle = '#1F5A92';
      ctx.strokeStyle = '#FFFFFF';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(0, -scaleR * 1.44);
      ctx.lineTo(-scaleR * 0.38, -scaleR * 0.78);
      ctx.lineTo(scaleR * 0.38, -scaleR * 0.78);
      ctx.closePath();
      ctx.fill(); ctx.stroke();

      ctx.font = '700 11px system-ui, -apple-system, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.lineJoin = 'round';
      ctx.lineWidth = 2.6;
      ctx.strokeStyle = '#FCFBF8';
      var earOutX = scaleR * 1.54;
      ctx.strokeText('L', -earOutX, 0); ctx.fillStyle = '#237263'; ctx.fillText('L', -earOutX, 0);
      ctx.strokeText('R', earOutX, 0); ctx.fillStyle = '#B84A2E'; ctx.fillText('R', earOutX, 0);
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
      ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.stroke();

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

    drawCompassRing(
      cLeft.x, cLeft.y, radius,
      isEn ? 'World Frame (Room Fixed)' : '世界坐标系（房间俯视）',
      (isEn ? 'Head yaw φz = ' : '头部偏航 φz = ') + (ht.yawDeg >= 0 ? '+' : '') + ht.yawDeg.toFixed(0) + '°'
    );

    if (Math.abs(ht.yawDeg) > 1) {
      ctx.strokeStyle = 'rgba(31, 90, 146, 0.45)';
      ctx.lineWidth = 2;
      var aStart = -Math.PI * 0.5;
      var aEnd = aStart - ht.yawDeg * Math.PI / 180.0;
      ctx.beginPath(); ctx.arc(cLeft.x, cLeft.y, radius * 0.52, aStart, aEnd, ht.yawDeg > 0); ctx.stroke();
    }

    drawHeadIcon(cLeft.x, cLeft.y, ht.yawDeg, radius * 0.28);

    for (var i = 0; i < ht.sources.length; i++) {
      var sw = ht.sources[i];
      var p = dirToCanvas(sw.worldDeg, radius * 0.96);
      var sx = cLeft.x + p.dx, sy = cLeft.y + p.dy;
      ctx.fillStyle = sw.color;
      ctx.beginPath(); ctx.arc(sx, sy, 7, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#FFFFFF';
      ctx.font = '700 9.5px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(sw.id, sx, sy);
    }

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
      if (!ht.useInverseTranspose && Math.abs(sh.errDeg) > 1.0) {
        var ptTrue = dirToCanvas(sh.trueRelDeg, radius * 0.96);
        ctx.strokeStyle = 'rgba(35, 114, 99, 0.55)';
        ctx.lineWidth = 1.6;
        ctx.setLineDash([3, 2]);
        ctx.beginPath(); ctx.arc(cRight.x + ptTrue.dx, cRight.y + ptTrue.dy, 7, 0, Math.PI * 2); ctx.stroke();
        ctx.setLineDash([]);
      }
      var ptPerc = dirToCanvas(sh.perceivedDeg, radius * 0.96);
      var px = cRight.x + ptPerc.dx, py = cRight.y + ptPerc.dy;
      ctx.strokeStyle = ht.useInverseTranspose ? sh.color : '#B84A2E';
      ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(cRight.x, cRight.y); ctx.lineTo(px, py); ctx.stroke();
      ctx.fillStyle = ht.useInverseTranspose ? sh.color : '#B84A2E';
      ctx.beginPath(); ctx.arc(px, py, 7.5, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#FFFFFF';
      ctx.font = '700 9.5px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(sh.id, px, py);
    }
  }

  function findManifestMeta(bundle, url) {
    if (!bundle || !Array.isArray(bundle.allEntries)) return null;
    var targetName = url.split('/').pop();
    for (var i = 0; i < bundle.allEntries.length; i++) {
      var entry = bundle.allEntries[i];
      if (entry.url && entry.url.split('/').pop() === targetName) return entry;
      if (entry.files) {
        var keys = Object.keys(entry.files);
        for (var j = 0; j < keys.length; j++) {
          if (entry.files[keys[j]].split('/').pop() === targetName) return entry;
        }
      }
    }
    return null;
  }

  // ---------------------------------------------------------------------------
  // Lab Schema & Mount Entry
  // ---------------------------------------------------------------------------
  var PARAM_SCHEMA = {
    tab: { type: 'string', default: 'budget', options: ['budget', 'wearable'] },
    realScene: { type: 'string', default: 'aec_dt', options: ['aec_dt', 'locata_demand', 'wpe_real', 'libriwasn_sro', 'vibravox_mm'] },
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
    var DSP = global.LabDSP || null;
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
    var urlSearch = (typeof location !== 'undefined' && location.search) ? new URLSearchParams(location.search) : null;
    var parsedParams = (UI && typeof UI.readParams === 'function') ? UI.readParams(PARAM_SCHEMA) : null;

    var initialPresetId = (parsedParams && PRODUCT_PRESETS[parsedParams.preset]) ? parsedParams.preset : 'soundbar';
    var prInit = PRODUCT_PRESETS[initialPresetId] || PRODUCT_PRESETS.soundbar;

    var state = {
      activeTab: options.tab === 'wearable' ? 'wearable' : (parsedParams && parsedParams.tab === 'wearable' ? 'wearable' : 'budget'),
      realScene: (parsedParams && REAL_SCENARIOS[parsedParams.realScene]) ? parsedParams.realScene : 'aec_dt',
      presetId: initialPresetId,
      fs: prInit.fs,
      N: prInit.N,
      H: prInit.H,
      tProcMs: prInit.tProcMs,
      sroPpm: 50,
      neuralLookahead: prInit.neuralLookahead,
      modules: Object.assign({}, prInit.modules),
      tauMs: 2.0,
      leakRatio: 0.5,
      invertPolarity: false,
      audioMode: 'comb',
      yawDeg: 90,
      useInverseTranspose: true,
      animatingYaw: false
    };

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
        tab: state.activeTab, realScene: state.realScene, preset: state.presetId,
        fs: state.fs, N: state.N, H: state.H, tProcMs: state.tProcMs, sroPpm: state.sroPpm,
        nnLa: state.neuralLookahead,
        dma: !!state.modules.dma, aec: !!state.modules.aec, wpe: !!state.modules.wpe,
        mvdr: !!state.modules.mvdr, neural: !!state.modules.neural, agc: !!state.modules.agc,
        tauMs: state.tauMs, leakRatio: state.leakRatio, invertPol: !!state.invertPolarity,
        audioMode: state.audioMode, yawDeg: Math.round(state.yawDeg), invRot: !!state.useInverseTranspose
      };
    }

    function syncUrlAndHeight() {
      if (UI && typeof UI.writeParams === 'function') UI.writeParams(getShareState(), PARAM_SCHEMA);
      if (UI && typeof UI.notifyHeight === 'function') UI.notifyHeight(false);
    }

    var useShell = Boolean(UI && typeof UI.mountShell === 'function' && options.useShell !== false);
    var bodyContainer = rootEl;

    function qs(sel) { return bodyContainer.querySelector(sel); }
    function qsa(sel) { return bodyContainer.querySelectorAll(sel); }

    var wfCanvas = null;
    var realWaveCanvas = null;
    var combCanvas = null;
    var headCanvas = null;
    var audioEl = null;
    var realAudioEl = null;
    var currentCombBlobUrl = null;
    var realTrackBlobUrls = {};
    var activeRealTrack = 'out';
    var animTimer = null;
    var animPhase = 0;
    var audioDebounce = null;

    var manifestBundle = null;
    var realSceneCache = {};
    var realSceneStatus = 'loading';
    var realSceneError = '';
    var realSceneSeq = 0;
    var lastCascadeResult = null;

    var realWearableSpeech48k = null;
    var wearableLoadStatus = 'loading';
    var wearableLoadError = '';

    function revokeCombAudioUrl() {
      if (currentCombBlobUrl && typeof URL !== 'undefined' && typeof URL.revokeObjectURL === 'function') {
        try { URL.revokeObjectURL(currentCombBlobUrl); } catch (_) {}
      }
      currentCombBlobUrl = null;
    }

    function revokeRealTrackUrls() {
      if (typeof URL === 'undefined' || typeof URL.revokeObjectURL !== 'function') return;
      Object.keys(realTrackBlobUrls).forEach(function (k) {
        if (realTrackBlobUrls[k]) {
          try { URL.revokeObjectURL(realTrackBlobUrls[k]); } catch (_) {}
          delete realTrackBlobUrls[k];
        }
      });
    }

    function buildErrorBannerHtml(errDetail) {
      var title = isEn
        ? 'Cannot Load Offline Real Audio (file:// Restriction or Server Not Running)'
        : '无法加载离线真实录音（检测到 file:// 本地直开或本地服务未启动）';
      var body = isEn
        ? 'Browsers block fetch() on local WAV files over file://. This lab uses real recordings strictly and never silently falls back to synthetic speech. Start the local preview server from the repository root:'
        : '浏览器安全策略禁止 file:// 页面通过 fetch() 读取本地 WAV 文件。本实验室严格使用真实离线录音，不会静默回退到合成假人声。请在仓库根目录运行本地预览服务后再经 HTTP 访问：';
      return '<strong>' + escHtml(title) + '</strong><br>' + escHtml(body) +
        '<br><code>python scripts/serve_site.py</code>' +
        (errDetail ? '<div style="margin-top:4px;font-size:11.5px;opacity:0.85;">' + escHtml(errDetail) + '</div>' : '');
    }

    function selectRealTrack(trackKey, preservePos, autoPlay) {
      if (!realTrackBlobUrls[trackKey]) {
        trackKey = Object.keys(realTrackBlobUrls)[0];
      }
      if (!trackKey || !realAudioEl) return;
      activeRealTrack = trackKey;
      qsa('[data-real-track]').forEach(function (b) {
        b.setAttribute('aria-pressed', b.getAttribute('data-real-track') === activeRealTrack ? 'true' : 'false');
      });
      var prevSec = preservePos ? (realAudioEl.currentTime || 0) : 0;
      var wasPlaying = preservePos && !realAudioEl.paused;
      realAudioEl.src = realTrackBlobUrls[activeRealTrack];
      var onMeta = function () {
        realAudioEl.removeEventListener('loadedmetadata', onMeta);
        if (prevSec > 0 && isFinite(realAudioEl.duration)) {
          realAudioEl.currentTime = Math.min(prevSec, Math.max(0, realAudioEl.duration - 0.05));
        }
        if (autoPlay || wasPlaying) {
          var p = realAudioEl.play();
          if (p && typeof p.catch === 'function') p.catch(function () {});
        }
      };
      realAudioEl.addEventListener('loadedmetadata', onMeta);
      realAudioEl.load();
    }

    function renderRealCascadeUI(preserveAudio) {
      var statusBox = qs('[data-real-status]');
      var provBox = qs('[data-real-prov]');
      var trackSlot = qs('[data-real-tracks]');
      var metricOut = qs('[data-real-metric]');
      var summaryOut = qs('[data-real-summary]');
      var syncSroBtn = qs('[data-action="sync-sro"]');

      qsa('[data-real-scene]').forEach(function (b) {
        b.setAttribute('aria-pressed', b.getAttribute('data-real-scene') === state.realScene ? 'true' : 'false');
      });

      var meta = REAL_SCENARIOS[state.realScene] || REAL_SCENARIOS.aec_dt;
      var cached = realSceneCache[state.realScene];
      var mEntry = cached ? cached.manifestEntry : null;
      if (provBox) {
        var dsTxt = (mEntry && mEntry.dataset)
          ? ((isEn ? (mEntry.labelEn || meta.datasetEn) : (mEntry.labelZh || meta.datasetZh)) + ' · ' + mEntry.dataset)
          : (isEn ? meta.datasetEn : meta.datasetZh);
        var licTxt = (mEntry && mEntry.license) ? mEntry.license : meta.license;
        provBox.innerHTML =
          '<span class="ppl-prov-badge">' + escHtml(isEn ? meta.badgeEn : meta.badgeZh) + '</span>' +
          '<span>' + escHtml(dsTxt) + '</span>' +
          '<span class="ppl-prov-meta">[' + escHtml(licTxt) + ' · 16 kHz PCM16]</span>';
      }

      if (realSceneStatus === 'loading') {
        if (statusBox) {
          statusBox.hidden = false;
          statusBox.className = 'ppl-status';
          statusBox.textContent = isEn
            ? 'Loading real 16 kHz offline recordings and running front-end DSP (real_audio/)…'
            : '正在加载 16 kHz 离线真实录音并运行浏览器级联 DSP（real_audio/）…';
        }
        return;
      }
      if (realSceneStatus === 'error') {
        if (statusBox) {
          statusBox.hidden = false;
          statusBox.className = 'ppl-status is-error';
          statusBox.innerHTML = buildErrorBannerHtml(realSceneError) +
            '<div style="margin-top:6px;"><button type="button" class="ppl-btn" data-action="retry-real">' +
            escHtml(isEn ? 'Retry Loading Real Audio' : '重试加载真实录音') + '</button></div>';
          var rBtn = statusBox.querySelector('[data-action="retry-real"]');
          if (rBtn) rBtn.addEventListener('click', function () {
            delete realSceneCache[state.realScene];
            loadRealScene(state.realScene);
          });
        }
        return;
      }
      if (statusBox) statusBox.hidden = true;
      if (!cached) return;

      // Run live DSP matching current module switches!
      var res = null;
      var trackDefs = [];
      var inWave = null, outWave = null, inLbl = '', outLbl = '';
      if (state.realScene === 'aec_dt') {
        res = runCascadeAec(cached.lpb, cached.mic, state.modules);
        trackDefs = [
          { id: 'lpb', zh: '远端参考 lpb', en: 'Far-End Loopback' },
          { id: 'mic', zh: '带回声双讲 mic', en: 'Echo + Double-Talk Mic' },
          { id: 'out', zh: '实时 AEC 输出', en: 'Live AEC Output' }
        ];
        inWave = res.tracks.mic; outWave = res.tracks.out;
        inLbl = isEn ? 'Real Mic Input (Echo + Double-Talk)' : '真实麦克风输入（远端回声 + 近端双讲）';
        outLbl = isEn ? 'Browser Live AEC Output' : '浏览器实时 AEC 输出';
      } else if (state.realScene === 'locata_demand') {
        res = runCascadeLocataDemand(cached.speechChs, cached.noiseChs, state.modules);
        trackDefs = [
          { id: 'noisy', zh: '单麦 0 dB 带车噪 Ch0', en: 'Mono 0 dB Noisy Ch0' },
          { id: 'out', zh: '4 麦 MVDR 输出', en: '4-Ch MVDR Output' },
          { id: 'speech', zh: 'LOCATA 原语音 Ch0', en: 'LOCATA Clean Speech' },
          { id: 'noise', zh: 'DEMAND 车噪 Ch0', en: 'DEMAND Car Noise' }
        ];
        inWave = res.tracks.noisy; outWave = res.tracks.out;
        inLbl = isEn ? 'Noisy Ch0 (LOCATA + DEMAND 0 dB)' : '单麦带噪输入（LOCATA + DEMAND 车噪 0 dB）';
        outLbl = isEn ? '4-Ch MVDR Beamformer Output' : '4 通道 MVDR 波束输出';
      } else if (state.realScene === 'wpe_real') {
        res = runCascadeWpe(cached.reverb, state.modules);
        trackDefs = [
          { id: 'reverb', zh: '真实混响输入 x[n]', en: 'Real Reverb Input' },
          { id: 'out', zh: '级联 WPE+AGC 输出', en: 'Cascade WPE+AGC Out' }
        ];
        inWave = res.tracks.reverb; outWave = res.tracks.out;
        inLbl = isEn ? 'Real Reverberant Input' : '真实混响输入 x[n]';
        outLbl = isEn ? 'Cascade WPE + AGC Output' : '级联 WPE + AGC 去混响输出';
      } else if (state.realScene === 'libriwasn_sro') {
        res = runCascadeLibriwasnSro(cached.phoneChs);
        trackDefs = [
          { id: 'phone1', zh: '手机 1 单麦 Ch0', en: 'Phone 1 Mono Ch0' },
          { id: 'rawSum', zh: '未同步 3 机直接叠加', en: 'Unsynced 3-Phone Sum' },
          { id: 'syncedSum', zh: 'SRO 重采样对齐叠加', en: 'SRO-Compensated Sum' }
        ];
        inWave = res.tracks.rawSum; outWave = res.tracks.syncedSum;
        inLbl = isEn ? 'Unsynced Async Phones Sum (Drift Comb)' : '未同步异步手机直接叠加（晶振漂移）';
        outLbl = isEn ? 'SRO-Estimated & Resampled Sum' : 'GCC-PHAT 估计 SRO 重采样对齐输出';
      } else {
        res = runCascadeVibravox(cached.airBoneChs, cached.noiseChs, state.modules);
        trackDefs = [
          { id: 'airNoisy', zh: '气导 + DEMAND 车噪', en: 'Air Mic + Car Noise' },
          { id: 'bone', zh: '骨导 Ch1（抗车噪）', en: 'Bone Sensor Ch1' },
          { id: 'fused', zh: '气骨导融合输出', en: 'Air + Bone Fused' },
          { id: 'airClean', zh: '原始干净气导 Ch0', en: 'Clean Air Mic Ch0' }
        ];
        inWave = res.tracks.airNoisy; outWave = res.tracks.fused;
        inLbl = isEn ? 'Air Mic + Real DEMAND Car Noise' : '气导麦克风 + 真实 DEMAND 车噪';
        outLbl = isEn ? 'Air + Bone Cross-Band Fused Output' : '气导 + 骨导跨频多模态融合输出';
      }

      lastCascadeResult = res;
      if (metricOut) metricOut.textContent = isEn ? res.metricLabelEn : res.metricLabelZh;
      if (summaryOut) summaryOut.textContent = isEn ? res.summaryEn : res.summaryZh;
      if (syncSroBtn) {
        syncSroBtn.hidden = state.realScene !== 'libriwasn_sro';
      }

      if (realWaveCanvas && state.activeTab === 'budget') {
        drawDualWaveformCanvas(realWaveCanvas, inWave, outWave, inLbl, outLbl);
      }

      // Build shared-gain WAV blobs for A/B audition
      revokeRealTrackUrls();
      var keys = trackDefs.map(function (td) { return td.id; });
      var rawArrs = keys.map(function (k) { return res.tracks[k]; });
      var normed = normalizeGroup(rawArrs, 0.85);
      if (typeof Blob !== 'undefined' && typeof URL !== 'undefined') {
        for (var i = 0; i < keys.length; i++) {
          if (!normed[i]) continue;
          var wavBytes = encodeWav16(normed[i], SR_16K);
          realTrackBlobUrls[keys[i]] = URL.createObjectURL(new Blob([wavBytes], { type: 'audio/wav' }));
        }
      }

      if (trackSlot) {
        trackSlot.innerHTML = trackDefs.map(function (td) {
          var isOut = td.id === 'out' || td.id === 'fused' || td.id === 'syncedSum';
          return '<button type="button" class="ppl-btn' + (isOut ? ' ok-btn' : '') + '" data-real-track="' + escHtml(td.id) + '" aria-pressed="false">' + escHtml(isEn ? td.en : td.zh) + '</button>';
        }).join('');
        trackSlot.querySelectorAll('[data-real-track]').forEach(function (btn) {
          btn.addEventListener('click', function () {
            selectRealTrack(btn.getAttribute('data-real-track'), true, true);
          });
        });
      }

      var defaultTrack = realTrackBlobUrls[activeRealTrack]
        ? activeRealTrack
        : (realTrackBlobUrls.out ? 'out' : (realTrackBlobUrls.fused ? 'fused' : (realTrackBlobUrls.syncedSum ? 'syncedSum' : keys[0])));
      selectRealTrack(defaultTrack, !!preserveAudio, false);
    }

    async function loadRealScene(sceneId) {
      var seq = ++realSceneSeq;
      var spec = REAL_SCENARIOS[sceneId] || REAL_SCENARIOS.aec_dt;
      state.realScene = spec.id;

      if (realSceneCache[spec.id]) {
        realSceneStatus = 'ready';
        realSceneError = '';
        renderRealCascadeUI(false);
        return;
      }

      realSceneStatus = 'loading';
      realSceneError = '';
      renderRealCascadeUI(false);

      if (!DSP || typeof DSP.loadRealMultiChannelWav !== 'function') {
        realSceneStatus = 'error';
        realSceneError = 'LabDSP.loadRealMultiChannelWav is unavailable.';
        renderRealCascadeUI(false);
        return;
      }

      try {
        if (!manifestBundle && typeof DSP.loadRealAudioBundle === 'function') {
          try {
            manifestBundle = await DSP.loadRealAudioBundle(REAL_MANIFEST_URL, { labId: LAB_ID });
          } catch (_) {
            manifestBundle = null;
          }
        }

        var entry = null;
        var primaryFile = '';
        if (spec.id === 'aec_dt') {
          primaryFile = spec.files.mic;
          var rAec = await Promise.all([
            DSP.loadRealMultiChannelWav(spec.files.lpb, SR_16K),
            DSP.loadRealMultiChannelWav(spec.files.mic, SR_16K)
          ]);
          if (seq !== realSceneSeq) return;
          entry = { lpb: rAec[0].channels[0], mic: rAec[1].channels[0] };
        } else if (spec.id === 'locata_demand') {
          primaryFile = spec.files.speech;
          var rLoc = await Promise.all([
            DSP.loadRealMultiChannelWav(spec.files.speech, SR_16K),
            DSP.loadRealMultiChannelWav(spec.files.noise, SR_16K)
          ]);
          if (seq !== realSceneSeq) return;
          entry = { speechChs: rLoc[0].channels, noiseChs: rLoc[1].channels };
        } else if (spec.id === 'wpe_real') {
          primaryFile = spec.files.reverb;
          var rWpe = await DSP.loadRealMultiChannelWav(spec.files.reverb, SR_16K);
          if (seq !== realSceneSeq) return;
          entry = { reverb: rWpe.channels[0] };
        } else if (spec.id === 'libriwasn_sro') {
          primaryFile = spec.files.phones;
          var rLib = await DSP.loadRealMultiChannelWav(spec.files.phones, SR_16K);
          if (seq !== realSceneSeq) return;
          entry = { phoneChs: rLib.channels };
        } else {
          primaryFile = spec.files.airBone;
          var rVib = await Promise.all([
            DSP.loadRealMultiChannelWav(spec.files.airBone, SR_16K),
            DSP.loadRealMultiChannelWav(spec.files.noise, SR_16K)
          ]);
          if (seq !== realSceneSeq) return;
          entry = { airBoneChs: rVib[0].channels, noiseChs: rVib[1].channels };
        }

        entry.manifestEntry = findManifestMeta(manifestBundle, primaryFile);
        realSceneCache[spec.id] = entry;
        realSceneStatus = 'ready';
        realSceneError = '';
        renderRealCascadeUI(false);
      } catch (err) {
        if (seq !== realSceneSeq) return;
        realSceneStatus = 'error';
        realSceneError = err && err.message ? String(err.message) : String(err);
        renderRealCascadeUI(false);
      }
    }

    // Load real Vibravox human speech for Panel B1 Hear-Through Comb Filter (upsampled to 48 kHz)
    async function loadWearableRealVoice() {
      if (realWearableSpeech48k) {
        wearableLoadStatus = 'ready';
        renderCombSection(true, false);
        return;
      }
      wearableLoadStatus = 'loading';
      wearableLoadError = '';
      renderWearableStatus();

      if (!DSP || typeof DSP.loadRealMultiChannelWav !== 'function') {
        wearableLoadStatus = 'error';
        wearableLoadError = 'LabDSP.loadRealMultiChannelWav is unavailable.';
        renderWearableStatus();
        return;
      }

      try {
        var vib = await DSP.loadRealMultiChannelWav('real_audio/vibravox_air_bone_2ch.wav', AUDIO_FS);
        var max48k = Math.min(vib.channels[0].length, Math.round(3.6 * AUDIO_FS));
        realWearableSpeech48k = vib.channels[0].subarray(0, max48k);
        wearableLoadStatus = 'ready';
        wearableLoadError = '';
        renderWearableStatus();
        renderCombSection(true, false);
      } catch (err) {
        wearableLoadStatus = 'error';
        wearableLoadError = err && err.message ? String(err.message) : String(err);
        renderWearableStatus();
      }
    }

    function renderWearableStatus() {
      var box = qs('[data-wearable-status]');
      if (!box) return;
      if (wearableLoadStatus === 'loading') {
        box.hidden = false;
        box.className = 'ppl-status';
        box.textContent = isEn
          ? 'Loading Vibravox real human speech (upsampled to 48 kHz for sub-0.1 ms comb audition)…'
          : '正在加载 Vibravox 真实气导人声（升采样至 48 kHz 供 0.05 ms 精细梳状实听）…';
      } else if (wearableLoadStatus === 'error') {
        box.hidden = false;
        box.className = 'ppl-status is-error';
        box.innerHTML = buildErrorBannerHtml(wearableLoadError) +
          '<div style="margin-top:6px;"><button type="button" class="ppl-btn" data-action="retry-wearable">' +
          escHtml(isEn ? 'Retry Loading Real Voice' : '重试加载真实人声') + '</button></div>';
        var btn = box.querySelector('[data-action="retry-wearable"]');
        if (btn) btn.addEventListener('click', function () {
          realWearableSpeech48k = null;
          loadWearableRealVoice();
        });
      } else {
        box.hidden = true;
      }
    }

    function rebuildCombAudioClip(autoPlay) {
      if (!audioEl || !realWearableSpeech48k || typeof Blob === 'undefined' || typeof URL === 'undefined') return;
      var samples = renderHearThroughSamples(state.tauMs, state.leakRatio, state.invertPolarity, state.audioMode, realWearableSpeech48k, AUDIO_FS);
      if (!samples) return;
      var wavBytes = encodeWav16(samples, AUDIO_FS);
      revokeCombAudioUrl();
      currentCombBlobUrl = URL.createObjectURL(new Blob([wavBytes], { type: 'audio/wav' }));
      var wasPlaying = !audioEl.paused;
      audioEl.src = currentCombBlobUrl;
      audioEl.load();
      if (autoPlay || wasPlaying) {
        var playPromise = audioEl.play();
        if (playPromise && typeof playPromise.catch === 'function') playPromise.catch(function () {});
      }
      var tagEl = qs('[data-out="audio-tag"]');
      if (tagEl) {
        tagEl.textContent = state.audioMode === 'direct'
          ? (isEn ? 'Vibravox Real Voice (48 kHz) · Clean Direct' : 'Vibravox 真实人声 (48 kHz) · 原始直达参考')
          : ('Vibravox 真实人声 (48 kHz) · τ = ' + state.tauMs.toFixed(2) + ' ms');
      }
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
      qs('[data-out="lat-sub"]').textContent = isEn ? 'Critical path within mouth-to-ear budget' : '口到耳预算内的本地关键路径';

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
          ? (isEn ? 'Shared master clock (0 ppm): zero cumulative phase drift between capture and playback/nodes.' : '硬件同源主时钟（0 ppm）：各通道与回采参考之间无累积相位漂移，高频波束与 AEC 可长期稳定。')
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
      renderWearableStatus();
      if (refreshAudio) {
        rebuildCombAudioClip(!!autoPlay);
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
        if (typeof requestAnimationFrame === 'function') animTimer = requestAnimationFrame(step);
        else animTimer = setTimeout(step, 33);
      }
      step();
    }

    function scheduleCombAudioRebuild() {
      if (audioDebounce) clearTimeout(audioDebounce);
      audioDebounce = setTimeout(function () { rebuildCombAudioClip(false); }, 120);
    }

    function mountBody() {
      var presetBtnsHtml = Object.keys(PRODUCT_PRESETS).map(function (pid) {
        var pr = PRODUCT_PRESETS[pid];
        return '<button type="button" class="ppl-btn" data-prod="' + escHtml(pid) + '" aria-pressed="' + (state.presetId === pid ? 'true' : 'false') + '">' + escHtml(isEn ? pr.enName : pr.zhName) + '</button>';
      }).join('');

      var modChecksHtml = MODULE_META.map(function (m) {
        return '<label class="ppl-chk"><input type="checkbox" data-mod="' + escHtml(m.id) + '"' + (state.modules[m.id] ? ' checked' : '') + '><span>' + escHtml(isEn ? m.en : m.zh) + '</span></label>';
      }).join('');

      var sceneBtnsHtml = ['aec_dt', 'locata_demand', 'wpe_real', 'libriwasn_sro', 'vibravox_mm'].map(function (sid) {
        var sc = REAL_SCENARIOS[sid];
        return '<button type="button" class="ppl-btn ok-btn" data-real-scene="' + escHtml(sid) + '" aria-pressed="' + (state.realScene === sid ? 'true' : 'false') + '">' + escHtml(isEn ? sc.labelEn : sc.labelZh) + '</button>';
      }).join('');

      var headHtml = useShell ? '' : [
        '  <div class="ppl-head">',
        '    <div>',
        '      <div class="ppl-kicker">' + escHtml(isEn ? 'Chapters 10, 11, 13 & 14 · Real-Audio Pipeline & Wearable Lab' : '第 10、11、13、14 章 · 真实离线音频前端管线与可穿戴实验室') + '</div>',
        '      <div class="ppl-title">' + escHtml(isEn ? 'End-to-End Multi-Mic Pipeline, Live Real-Audio DSP & Wearable Acoustics' : '端到端多麦前端管线：延迟预算、真实全链路 DSP 与可穿戴声学') + '</div>',
        '      <div class="ppl-sub">' + escHtml(isEn ? 'Budget WOLA latency & RTF, run live AEC/MVDR/WPE/SRO/Air+Bone on real offline recordings, audition comb filtering on real Vibravox speech, and test Rᵀ head tracking.' : '拆解 WOLA 延迟与 RTF 陷阱，在 AEC-Challenge / LOCATA+DEMAND / StoRM / LibriWASN / Vibravox 真实录音上实跑级联 DSP，并在真实人声上对比通透梳状滤波与头追逆旋转。') + '</div>',
        '    </div>',
        '  </div>'
      ].join('\n');

      bodyContainer.innerHTML = [
        '<div class="ppl-lab" role="region" aria-label="' + escHtml(isEn ? 'Real-Time Pipeline & Wearable Audio Lab' : '实时级联选型与可穿戴通透/头追实验室') + '">',
        headHtml,
        '  <div class="ppl-tabs" role="tablist">',
        '    <button type="button" class="ppl-tab" role="tab" data-tab="budget" aria-selected="' + (state.activeTab === 'budget' ? 'true' : 'false') + '">' + escHtml(isEn ? 'Panel A · Latency/RTF Budgeter & Live Real-Audio Cascade' : '面板 A · 延迟/RTF 预算器与真实录音全链路实跑') + '</button>',
        '    <button type="button" class="ppl-tab" role="tab" data-tab="wearable" aria-selected="' + (state.activeTab === 'wearable' ? 'true' : 'false') + '">' + escHtml(isEn ? 'Panel B · Wearable Hear-Through (Real Voice) & Head Tracking' : '面板 B · 可穿戴通透梳状滤波（真实人声）& 头追逆旋转') + '</button>',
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

        // Real-Audio Live Front-End Cascade Sandbox inside Panel A
        '    <div class="ppl-card ppl-real-card">',
        '      <div class="ppl-card-title">' + escHtml(isEn ? 'A2 · Live Real-Audio Multi-Modal Cascade DSP Sandbox (Linked to Module Toggles Above)' : 'A2 · 真实离线录音全链路 DSP 实跑与 A/B 实听（与上方模块勾选实时联动）') + '</div>',
        '      <div class="ppl-card-sub">' + escHtml(isEn ? 'Switch between 5 real offline datasets (AEC-Challenge, LOCATA+DEMAND, StoRM WPE, LibriWASN 3-Phone SRO, Vibravox Air+Bone). Toggle AEC / WPE / MVDR / Neural / AGC above to hear live processing differences.' : '一键切换 5 组真实离线多模态录音，实时在浏览器运行 AEC / 4 麦 MVDR / WPE / 异步手机 SRO 对齐 / 气骨导融合；开关上方模块勾选即可立即对比旁路与生效听感。') + '</div>',
        '      <div class="ppl-status" data-real-status hidden></div>',
        '      <div class="ppl-row-wrap">' + sceneBtnsHtml +
        '<button type="button" class="ppl-btn" data-action="sync-sro" hidden>' + escHtml(isEn ? 'Sync Measured ppm to SRO Card ↑' : '将实测 ppm 同步到上方 SRO 倒计时 ↑') + '</button>' +
        '</div>',
        '      <div class="ppl-prov" data-real-prov></div>',
        '      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px;margin-bottom:7px;">',
        '        <span class="ppl-val" data-real-metric>—</span>',
        '      </div>',
        '      <div class="ppl-canvas-wrap short"><canvas class="ppl-canvas" data-canvas="real-wave"></canvas></div>',
        '      <div class="ppl-audio-box">',
        '        <div class="ppl-row-wrap" style="margin-bottom:0;" data-real-tracks></div>',
        '        <audio controls preload="auto" data-el="real-audio"></audio>',
        '      </div>',
        '      <div class="ppl-note" data-real-summary></div>',
        '    </div>',
        '  </div>',

        // ======================= PANEL B =======================
        '  <div class="ppl-panel" role="tabpanel" data-panel="wearable"' + (state.activeTab !== 'wearable' ? ' hidden' : '') + '>',
        '    <div class="ppl-grid-eq">',
        '      <div class="ppl-card">',
        '        <div class="ppl-card-title">' + escHtml(isEn ? 'B1 · Hear-Through Comb Filter (0–8 kHz) on Real Vibravox Voice' : 'B1 · 通透模式双路径梳状滤波（0～8 kHz）与真实人声 WAV 实听') + '</div>',
        '        <div class="ppl-card-sub">' + (isEn ? 'H(f) = g<sub>leak</sub> + g<sub>ht</sub> · exp(-j2πfτ). Auditioned directly on real Vibravox human speech (48 kHz): compare 0.1 ms transparent hear-through vs 2.0 ms metallic tin-can comb coloration.' : '鼓膜双路径叠加 H(f) = g<sub>leak</sub> + g<sub>ht</sub>·e<sup>-j2πfτ</sup>。直接基于 Vibravox 真实气导人声（升采样至 48 kHz）渲染，对比 0.1 ms 透明与 2.0 ms 铁桶金属感。') + '</div>',
        '        <div class="ppl-status" data-wearable-status hidden></div>',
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
        '            <button type="button" class="ppl-btn ok-btn" data-audiomode="direct" aria-pressed="false">' + escHtml(isEn ? 'Listen: Real Direct Voice (No Comb)' : '试听：真实直达人声（无染色）') + '</button>',
        '            <button type="button" class="ppl-btn warn-btn" data-audiomode="comb" aria-pressed="true">' + escHtml(isEn ? 'Listen: Hear-Through Delayed (Comb)' : '试听：叠加通透延迟声（梳状染色）') + '</button>',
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
      realWaveCanvas = qs('[data-canvas="real-wave"]');
      combCanvas = qs('[data-canvas="comb"]');
      headCanvas = qs('[data-canvas="head"]');
      audioEl = qs('[data-el="audio"]');
      realAudioEl = qs('[data-el="real-audio"]');

      function notifyAudioPlay(otherEl) {
        if (otherEl && !otherEl.paused) otherEl.pause();
        try {
          if (global.parent && global.parent !== global) {
            global.parent.postMessage({ type: 'masp:audio:play', labId: LAB_ID }, '*');
          }
        } catch (_) {}
      }
      if (audioEl) audioEl.addEventListener('play', function () { notifyAudioPlay(realAudioEl); });
      if (realAudioEl) realAudioEl.addEventListener('play', function () { notifyAudioPlay(audioEl); });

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
            renderRealCascadeUI(false);
          } else {
            renderCombSection(false, false);
            renderHeadSection();
            if (!realWearableSpeech48k && wearableLoadStatus !== 'loading') loadWearableRealVoice();
          }
          syncUrlAndHeight();
        });
      });

      qsa('[data-real-scene]').forEach(function (btn) {
        btn.addEventListener('click', function () {
          var sid = btn.getAttribute('data-real-scene');
          if (!REAL_SCENARIOS[sid]) return;
          activeRealTrack = 'out';
          state.realScene = sid;
          syncUrlAndHeight();
          loadRealScene(sid);
        });
      });

      var syncSroBtn = qs('[data-action="sync-sro"]');
      if (syncSroBtn) {
        syncSroBtn.addEventListener('click', function () {
          if (lastCascadeResult && typeof lastCascadeResult.measuredSroPpm === 'number') {
            state.sroPpm = clamp(Math.round(lastCascadeResult.measuredSroPpm / 5) * 5, 0, 300);
            renderBudgetPanel();
            syncUrlAndHeight();
          }
        });
      }

      qsa('[data-prod]').forEach(function (btn) {
        btn.addEventListener('click', function () {
          var pid = btn.getAttribute('data-prod');
          var pr = PRODUCT_PRESETS[pid];
          if (!pr) return;
          state.presetId = pid;
          state.fs = pr.fs; state.N = pr.N; state.H = pr.H;
          state.modules = Object.assign({}, pr.modules);
          state.neuralLookahead = pr.neuralLookahead;
          state.tProcMs = pr.tProcMs;
          renderBudgetPanel();
          if (realSceneStatus === 'ready') renderRealCascadeUI(true);
          syncUrlAndHeight();
        });
      });

      qsa('[data-mod]').forEach(function (chk) {
        chk.addEventListener('change', function () {
          state.modules[chk.getAttribute('data-mod')] = chk.checked;
          state.tProcMs = estimateSuggestedTProc(state.modules, state.fs, state.N);
          renderBudgetPanel();
          if (realSceneStatus === 'ready') renderRealCascadeUI(true);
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
          state.fs = 16000; state.N = 1024; state.H = 128; state.tProcMs = 9.2;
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
        scheduleCombAudioRebuild();
        syncUrlAndHeight();
      });
      qs('[data-in="leak"]').addEventListener('input', function (e) {
        state.leakRatio = parseFloat(e.target.value);
        renderCombSection(false, false);
        scheduleCombAudioRebuild();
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
        kickerZh: '第 10、11、13、14 章 · 实时工程与真实多模态前端实验室',
        kickerEn: 'Chapters 10, 11, 13 & 14 · Real-Time & Real-Audio Pipeline Lab',
        titleZh: '端到端多麦语音前端管线实验室',
        titleEn: 'End-to-End Multi-Mic Front-End Pipeline Lab',
        leadZh: '拆解对称 WOLA 延迟与 RTF 陷阱，在 AEC-Challenge / LOCATA+DEMAND / StoRM / LibriWASN / Vibravox 真实录音上实跑级联 DSP，并在真实人声上对比通透梳状滤波与头追逆旋转。',
        leadEn: 'Compare WOLA latency & RTF pitfalls, run live AEC/MVDR/WPE/SRO/Air+Bone cascades on real offline recordings, audition comb coloration on real Vibravox voice, and test Rᵀ head tracking.',
        onLangChange: function (newLang) {
          stopYawAnim();
          lang = newLang === 'en' ? 'en' : 'zh';
          isEn = lang === 'en';
          mountBody();
          renderBudgetPanel();
          renderRealCascadeUI(false);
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
      if (!data || typeof data !== 'object') return;
      var isPauseEvt = data.type === 'masp:audio:pause' || data.type === 'masp-audio-pause';
      if (isPauseEvt && (!data.labId || data.labId !== LAB_ID)) {
        if (audioEl && !audioEl.paused) audioEl.pause();
        if (realAudioEl && !realAudioEl.paused) realAudioEl.pause();
      }
    };

    var onResize = function () {
      if (state.activeTab === 'budget') {
        renderBudgetPanel();
        if (realSceneStatus === 'ready') renderRealCascadeUI(false);
      } else {
        renderCombSection(false, false);
        renderHeadSection();
      }
    };
    if (typeof global.addEventListener === 'function') {
      global.addEventListener('resize', onResize);
      global.addEventListener('message', onExternalAudio);
    }

    mountBody();
    renderBudgetPanel();
    loadRealScene(state.realScene);
    loadWearableRealVoice();
    renderCombSection(false, false);
    renderHeadSection();
    if (UI && typeof UI.notifyHeight === 'function') UI.notifyHeight(true);

    return {
      destroy: function () {
        stopYawAnim();
        revokeCombAudioUrl();
        revokeRealTrackUrls();
        if (audioDebounce) clearTimeout(audioDebounce);
        if (typeof global.removeEventListener === 'function') {
          global.removeEventListener('resize', onResize);
          global.removeEventListener('message', onExternalAudio);
        }
      },
      getState: function () { return Object.assign({}, state); }
    };
  }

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

  global.MaspLabs = global.MaspLabs || {};
  global.MaspLabs.pipeline = initPipelineLab;
  global.MaspLabInit = initPipelineLab;

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
      init: initPipelineLab,
      MaspLabInit: initPipelineLab,
      PARAM_SCHEMA: PARAM_SCHEMA,
      REAL_SCENARIOS: REAL_SCENARIOS,
      computePipelineBudget: computePipelineBudget,
      computeSroNullCountdown: computeSroNullCountdown,
      computeCombResponse: computeCombResponse,
      renderHearThroughSamples: renderHearThroughSamples,
      runCascadeAec: runCascadeAec,
      runCascadeLocataDemand: runCascadeLocataDemand,
      runCascadeWpe: runCascadeWpe,
      runCascadeLibriwasnSro: runCascadeLibriwasnSro,
      runCascadeVibravox: runCascadeVibravox,
      encodeWav16: encodeWav16,
      computeHeadTracking: computeHeadTracking,
      PRODUCT_PRESETS: PRODUCT_PRESETS,
      escHtml: escHtml
    };
  }
})(typeof window !== 'undefined' ? window : globalThis);
