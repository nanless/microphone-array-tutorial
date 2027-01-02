/* Interactive Lab — Chapter 8: Blind Speech Separation (Real Offline Audio: ICA Kurtosis Rotation,
 * Browser AuxIVA & ArrayDPS Official Neural A/B).
 * Panel A: 2x2 ICA rotation slider on real human speech ("fat Gaussian bell squeezed back into a
 *          super-Gaussian spike") with real-time amplitude histogram vs Gaussian reference and kurtosis scan.
 * Panel B: Real STFT 1.1 kHz cross-frequency permutation mismatch vs AuxIVA co-modulated envelope alignment
 *          and ArrayDPS official neural separation A/B audition (plus live 2x2 AuxIVA on LOCATA Task 2 4ch).
 * Standard entry: window.MaspLabInit(rootEl, opts)
 */
(function (root) {
  "use strict";

  const DSP = root.LabDSP;
  const UI = root.LabUI;

  const LAB_ID = "separation";
  const SR = 16000;
  const N_FFT = 512;
  const HOP = 128;
  const N_BINS = (N_FFT >> 1) + 1;
  const SPLIT_FREQ_HZ = 1100.0;
  const SPLIT_BIN = Math.round((SPLIT_FREQ_HZ / SR) * N_FFT); // bin 35 (~1094 Hz)
  const MAX_REAL_SEC = 5.0;
  const TRUE_ANGLE_DEG = 37.0;
  const WORST_ANGLE_DEG = 82.0; // TRUE_ANGLE_DEG + 45 deg => equal-weight mix (most Gaussian)
  const REAL_MANIFEST_URL = "real_audio/MANIFEST.json";

  const REAL_SAMPLES = {
    arraydps_real: {
      id: "arraydps_real",
      files: {
        mix: "real_audio/sep_mix_real.wav",
        iva1: "real_audio/sep_iva_s1.wav",
        iva2: "real_audio/sep_iva_s2.wav",
        dps1: "real_audio/sep_arraydps_s1.wav",
        dps2: "real_audio/sep_arraydps_s2.wav"
      },
      labelZh: "① ArrayDPS 官方真实多麦分离配对（混合 / AuxIVA / ArrayDPS 神经 A/B）",
      labelEn: "1. ArrayDPS Official Multi-Mic Separation Pair (Mix / AuxIVA / Neural A/B)",
      badgeZh: "真实多麦分离基准配对",
      badgeEn: "Real Multi-Mic Separation Pair",
      datasetZh: "ArrayDPS 官方多麦语音分离 Demo 配对（真实混合、经典 AuxIVA 与 ArrayDPS 神经分离对照）",
      datasetEn: "ArrayDPS Official Multi-Mic Separation Demo Pair (Mix, Classic AuxIVA & Neural ArrayDPS)",
      license: "Official Demo / Research"
    },
    locata_t2: {
      id: "locata_t2",
      files: {
        array: "real_audio/locata_t2_4ch.wav"
      },
      labelZh: "② LOCATA Task 2 真实 4 麦双人重叠录音（浏览器实时运行 AuxIVA）",
      labelEn: "2. LOCATA Task 2 Real 4-Ch Overlapping Recording (Live Browser AuxIVA)",
      badgeZh: "真实 4 通道双人重叠录音 · 实时 AuxIVA",
      badgeEn: "Real 4-Ch Overlapping Recording · Live AuxIVA",
      datasetZh: "IEEE LOCATA Challenge Task 2 真实会议室双人同时说话 4 麦录音（浏览器现场跑 2×2 AuxIVA）",
      datasetEn: "IEEE LOCATA Challenge Task 2 Real 4-Ch Room Recording of 2 Overlapping Speakers (Live 2×2 AuxIVA)",
      license: "ODC-By 1.0"
    }
  };

  const PARAM_SCHEMA = {
    sample: { type: "string", default: "arraydps_real", options: ["arraydps_real", "locata_t2"] },
    theta: { type: "number", default: 37.0, min: 0.0, max: 90.0 },
    permMode: { type: "string", default: "permuted", options: ["permuted", "aligned"] },
    outCh: { type: "number", default: 1, min: 1, max: 2, integer: true }
  };

  const PRESETS = [
    {
      id: "mixed_bell",
      labelZh: "① 未解混混合态（胖钟）",
      labelEn: "1. Unseparated Mix (Fat Bell)",
      values: { theta: 82.0, permMode: "permuted", outCh: 1 },
      track: "mix"
    },
    {
      id: "ica_spike",
      labelZh: "② 对齐真解混角（尖塔复原）",
      labelEn: "2. True Unmixing Angle (Spike)",
      values: { theta: TRUE_ANGLE_DEG, permMode: "aligned", outCh: 1 },
      track: "iva1"
    },
    {
      id: "perm_bug",
      labelZh: "③ 跨频排列错乱（真实人声串台）",
      labelEn: "3. Permutation Swap (Real Speech Chimera)",
      values: { theta: TRUE_ANGLE_DEG, permMode: "permuted", outCh: 1 },
      track: "perm1"
    },
    {
      id: "auxiva_ok",
      labelZh: "④ AuxIVA / 神经对齐归位",
      labelEn: "4. AuxIVA / Neural Aligned",
      values: { theta: TRUE_ANGLE_DEG, permMode: "aligned", outCh: 1 },
      track: "iva1"
    }
  ];

  // 8 frequency subbands for block visualization (3 low bands < 1.1 kHz, 5 high bands > 1.1 kHz)
  const SUBBANDS = [
    { label: "0.2–0.5k", isLow: true },
    { label: "0.5–0.8k", isLow: true },
    { label: "0.8–1.1k", isLow: true },
    { label: "1.1–1.6k", isLow: false },
    { label: "1.6–2.2k", isLow: false },
    { label: "2.2–2.9k", isLow: false },
    { label: "2.9–3.7k", isLow: false },
    { label: "3.7–4.8k", isLow: false }
  ];

  const permCh1 = ["A", "A", "A", "B", "B", "B", "B", "B"];
  const permCh2 = permCh1.map(function (owner) { return owner === "A" ? "B" : "A"; });
  const alignCh1 = ["A", "A", "A", "A", "A", "A", "A", "A"];
  const alignCh2 = ["B", "B", "B", "B", "B", "B", "B", "B"];
  const SUBBAND_ASSIGNMENTS = {
    permuted: [permCh1, permCh2],
    aligned: [alignCh1, alignCh2]
  };

  /* =========================================================================
   * STFT / ISTFT & Live Browser 2x2 Frequency-Domain AuxIVA (Laplace Prior)
   * ========================================================================= */
  const HANN = (function () {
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
      bufRe.fill(0);
      bufIm.fill(0);
      const lim = Math.min(N_FFT, signal.length - off);
      for (let n = 0; n < lim; n++) bufRe[n] = signal[off + n] * HANN[n];
      DSP.fftInPlace(bufRe, bufIm, false);
      for (let f = 0; f < N_BINS; f++) {
        re[f * nFrames + t] = bufRe[f];
        im[f * nFrames + t] = bufIm[f];
      }
    }
    return { re: re, im: im, nFrames: nFrames, nBins: N_BINS };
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
      DSP.fftInPlace(bufRe, bufIm, true);
      const off = t * HOP;
      for (let n = 0; n < N_FFT; n++) {
        const idx = off + n;
        if (idx < outLen) {
          const w = HANN[n];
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

  /**
   * Splits a real waveform at 1.1 kHz via exact STFT/ISTFT into low and high bands
   * so cross-frequency permutation chimeras are constructed directly on real human speech.
   */
  function splitRealSpeechBands(signal) {
    const N = signal.length;
    const st = computeStft(signal);
    const nF = st.nFrames;
    const lowRe = new Float64Array(N_BINS * nF);
    const lowIm = new Float64Array(N_BINS * nF);
    const hiRe = new Float64Array(N_BINS * nF);
    const hiIm = new Float64Array(N_BINS * nF);

    for (let f = 0; f < N_BINS; f++) {
      const off = f * nF;
      if (f < SPLIT_BIN) {
        for (let t = 0; t < nF; t++) {
          lowRe[off + t] = st.re[off + t];
          lowIm[off + t] = st.im[off + t];
        }
      } else {
        for (let t = 0; t < nF; t++) {
          hiRe[off + t] = st.re[off + t];
          hiIm[off + t] = st.im[off + t];
        }
      }
    }
    return {
      low: computeIstft(lowRe, lowIm, nF, N),
      high: computeIstft(hiRe, hiIm, nF, N)
    };
  }

  /**
   * Real-time 2x2 Frequency-Domain AuxIVA with Spherical Laplace Source Prior
   * and Minimal Distortion Principle (MDP) back-projection onto reference mic 0.
   * Directly separates real 2-channel/4-channel overlapping speech (LOCATA Task 2) in browser JS.
   */
  function runBrowserAuxIVA2ch(ch0, ch1, nIter) {
    const iters = nIter || 14;
    const N = Math.min(ch0.length, ch1.length);
    const x0 = ch0.subarray(0, N);
    const x1 = ch1.subarray(0, N);
    const S0 = computeStft(x0);
    const S1 = computeStft(x1);
    const nF = S0.nFrames;
    const nB = N_BINS;

    // Demixing matrix W[f] = [[w00, w01], [w10, w11]] initialized to I_2
    const w00r = new Float64Array(nB), w00i = new Float64Array(nB);
    const w01r = new Float64Array(nB), w01i = new Float64Array(nB);
    const w10r = new Float64Array(nB), w10i = new Float64Array(nB);
    const w11r = new Float64Array(nB), w11i = new Float64Array(nB);
    for (let f = 0; f < nB; f++) {
      w00r[f] = 1.0;
      w11r[f] = 1.0;
    }

    const y0r = new Float64Array(nB * nF), y0i = new Float64Array(nB * nF);
    const y1r = new Float64Array(nB * nF), y1i = new Float64Array(nB * nF);
    const r0 = new Float64Array(nF);
    const r1 = new Float64Array(nF);
    const phi0 = new Float64Array(nF);
    const phi1 = new Float64Array(nF);

    function updateY() {
      for (let f = 0; f < nB; f++) {
        const off = f * nF;
        const a00r = w00r[f], a00i = w00i[f], a01r = w01r[f], a01i = w01i[f];
        const a10r = w10r[f], a10i = w10i[f], a11r = w11r[f], a11i = w11i[f];
        for (let t = 0; t < nF; t++) {
          const i = off + t;
          const x0r = S0.re[i], x0i = S0.im[i];
          const x1r = S1.re[i], x1i = S1.im[i];
          y0r[i] = (a00r * x0r - a00i * x0i) + (a01r * x1r - a01i * x1i);
          y0i[i] = (a00r * x0i + a00i * x0r) + (a01r * x1i + a01i * x1r);
          y1r[i] = (a10r * x0r - a10i * x0i) + (a11r * x1r - a11i * x1i);
          y1i[i] = (a10r * x0i + a10i * x0r) + (a11r * x1i + a11i * x1r);
        }
      }
    }

    // Helper: invert 2x2 complex matrix [[a,b],[c,d]] and return column k of inverse
    function solve2x2Col(ar, ai, br, bi, cr, ci, dr, di, colIdx) {
      const detR = (ar * dr - ai * di) - (br * cr - bi * ci);
      const detI = (ar * di + ai * dr) - (br * ci + bi * cr);
      const det2 = detR * detR + detI * detI;
      if (det2 < 1e-24 || !Number.isFinite(det2)) return null;
      let n0r, n0i, n1r, n1i;
      if (colIdx === 0) {
        n0r = dr; n0i = di;
        n1r = -cr; n1i = -ci;
      } else {
        n0r = -br; n0i = -bi;
        n1r = ar; n1i = ai;
      }
      return {
        u0r: (n0r * detR + n0i * detI) / det2,
        u0i: (n0i * detR - n0r * detI) / det2,
        u1r: (n1r * detR + n1i * detI) / det2,
        u1i: (n1i * detR - n1r * detI) / det2
      };
    }

    const invT = 1.0 / Math.max(1, nF);
    for (let it = 0; it < iters; it++) {
      updateY();

      // Spherical broadband energy across frequencies (couples all bins to prevent permutation swap!)
      r0.fill(0);
      r1.fill(0);
      for (let f = 1; f < nB - 1; f++) {
        const off = f * nF;
        for (let t = 0; t < nF; t++) {
          const i = off + t;
          r0[t] += y0r[i] * y0r[i] + y0i[i] * y0i[i];
          r1[t] += y1r[i] * y1r[i] + y1i[i] * y1i[i];
        }
      }
      for (let t = 0; t < nF; t++) {
        phi0[t] = 1.0 / (2.0 * Math.sqrt(r0[t] + 1e-6));
        phi1[t] = 1.0 / (2.0 * Math.sqrt(r1[t] + 1e-6));
      }

      for (let f = 1; f < nB - 1; f++) {
        const off = f * nF;
        for (let k = 0; k < 2; k++) {
          const phi = k === 0 ? phi0 : phi1;
          let v00 = 0.0, v11 = 0.0, v01r = 0.0, v01i = 0.0;
          for (let t = 0; t < nF; t++) {
            const w = phi[t];
            const i = off + t;
            const a0r = S0.re[i], a0i = S0.im[i];
            const a1r = S1.re[i], a1i = S1.im[i];
            v00 += w * (a0r * a0r + a0i * a0i);
            v11 += w * (a1r * a1r + a1i * a1i);
            // x0 * conj(x1)
            v01r += w * (a0r * a1r + a0i * a1i);
            v01i += w * (a0i * a1r - a0r * a1i);
          }
          v00 *= invT;
          v11 *= invT;
          v01r *= invT;
          v01i *= invT;
          const reg = 1e-5 * Math.max(v00 + v11, 1e-9) + 1e-10;
          v00 += reg;
          v11 += reg;
          const v10r = v01r;
          const v10i = -v01i;

          // M = W * V_k
          const m00r = w00r[f] * v00 + (w01r[f] * v10r - w01i[f] * v10i);
          const m00i = w00i[f] * v00 + (w01r[f] * v10i + w01i[f] * v10r);
          const m01r = (w00r[f] * v01r - w00i[f] * v01i) + w01r[f] * v11;
          const m01i = (w00r[f] * v01i + w00i[f] * v01r) + w01i[f] * v11;

          const m10r = w10r[f] * v00 + (w11r[f] * v10r - w11i[f] * v10i);
          const m10i = w10i[f] * v00 + (w11r[f] * v10i + w11i[f] * v10r);
          const m11r = (w10r[f] * v01r - w10i[f] * v01i) + w11r[f] * v11;
          const m11i = (w10r[f] * v01i + w10i[f] * v01r) + w11i[f] * v11;

          // u = (W V_k)^{-1} e_k; row k of W is u^H / sqrt(u^H V_k u)
          const u = solve2x2Col(m00r, m00i, m01r, m01i, m10r, m10i, m11r, m11i, k);
          if (!u) continue;
          // q = u^H V_k u (real positive)
          const vu0r = v00 * u.u0r + (v01r * u.u1r - v01i * u.u1i);
          const vu0i = v00 * u.u0i + (v01r * u.u1i + v01i * u.u1r);
          const vu1r = (v10r * u.u0r - v10i * u.u0i) + v11 * u.u1r;
          const vu1i = (v10r * u.u0i + v10i * u.u0r) + v11 * u.u1i;
          const quad = (u.u0r * vu0r + u.u0i * vu0i) + (u.u1r * vu1r + u.u1i * vu1i);
          if (!(quad > 1e-18) || !Number.isFinite(quad)) continue;
          const invNorm = 1.0 / Math.sqrt(quad);
          // w_k^H = u^H * invNorm => row k entries are conj(u) * invNorm
          if (k === 0) {
            w00r[f] = u.u0r * invNorm;
            w00i[f] = -u.u0i * invNorm;
            w01r[f] = u.u1r * invNorm;
            w01i[f] = -u.u1i * invNorm;
          } else {
            w10r[f] = u.u0r * invNorm;
            w10i[f] = -u.u0i * invNorm;
            w11r[f] = u.u1r * invNorm;
            w11i[f] = -u.u1i * invNorm;
          }
        }
      }
    }

    updateY();

    // Minimal Distortion Principle (MDP) back-projection onto mic 0: scale y_k by (W^{-1})_{0, k}
    for (let f = 1; f < nB - 1; f++) {
      const a = solve2x2Col(w00r[f], w00i[f], w01r[f], w01i[f], w10r[f], w10i[f], w11r[f], w11i[f], 0);
      const b = solve2x2Col(w00r[f], w00i[f], w01r[f], w01i[f], w10r[f], w10i[f], w11r[f], w11i[f], 1);
      if (!a || !b) continue;
      const g0r = a.u0r, g0i = a.u0i;
      const g1r = b.u0r, g1i = b.u0i;
      const off = f * nF;
      for (let t = 0; t < nF; t++) {
        const i = off + t;
        const rA = y0r[i], iA = y0i[i];
        const rB = y1r[i], iB = y1i[i];
        y0r[i] = g0r * rA - g0i * iA;
        y0i[i] = g0r * iA + g0i * rA;
        y1r[i] = g1r * rB - g1i * iB;
        y1i[i] = g1r * iB + g1i * rB;
      }
    }

    return {
      s1: computeIstft(y0r, y0i, nF, N),
      s2: computeIstft(y1r, y1i, nF, N)
    };
  }

  /* =========================================================================
   * Panel A Math Core: Real Human Speech 2D Whitened ICA Rotation
   * ========================================================================= */
  function standardizeZeroMeanUnitVar(arr) {
    const N = arr.length;
    let mean = 0;
    for (let i = 0; i < N; i++) mean += arr[i];
    mean /= N;
    let v = 0;
    for (let i = 0; i < N; i++) {
      const d = arr[i] - mean;
      v += d * d;
    }
    const sd = Math.sqrt(Math.max(v / N, 1e-12));
    const res = new Float64Array(N);
    for (let i = 0; i < N; i++) res[i] = (arr[i] - mean) / sd;
    return res;
  }

  function buildIcaDatasetFromRealSources(src1, src2) {
    // Subsample/slice up to 16000 active samples from the real human speech sources
    const totalN = Math.min(src1.length, src2.length);
    const maxN = Math.min(totalN, 16000);
    const stride = totalN > maxN ? Math.floor(totalN / maxN) : 1;
    const N = Math.floor(totalN / stride);

    const raw1 = new Float64Array(N);
    const raw2 = new Float64Array(N);
    for (let i = 0; i < N; i++) {
      raw1[i] = src1[i * stride];
      raw2[i] = src2[i * stride];
    }

    // Standardize and Gram-Schmidt orthogonalize so whitened covariance is exactly I_2
    const s1 = standardizeZeroMeanUnitVar(raw1);
    const s2Tmp = standardizeZeroMeanUnitVar(raw2);
    let dot = 0;
    for (let i = 0; i < N; i++) dot += s1[i] * s2Tmp[i];
    dot /= N;
    const s2Orth = new Float64Array(N);
    for (let i = 0; i < N; i++) s2Orth[i] = s2Tmp[i] - dot * s1[i];
    const s2 = standardizeZeroMeanUnitVar(s2Orth);

    // Apply orthogonal mixing rotation R(theta*)
    const rad = (TRUE_ANGLE_DEG * Math.PI) / 180;
    const c = Math.cos(rad);
    const s = Math.sin(rad);
    const z1 = new Float64Array(N);
    const z2 = new Float64Array(N);
    for (let i = 0; i < N; i++) {
      z1[i] = c * s1[i] + s * s2[i];
      z2[i] = -s * s1[i] + c * s2[i];
    }

    const scanDeg = [];
    const scanKurt = [];
    let maxKurt = -Infinity;
    let minKurt = Infinity;
    for (let deg = 0; deg <= 90; deg += 1) {
      const r = (deg * Math.PI) / 180;
      const ct = Math.cos(r);
      const st = Math.sin(r);
      let m2 = 0;
      let m4 = 0;
      for (let i = 0; i < N; i++) {
        const y = ct * z1[i] - st * z2[i];
        const y2 = y * y;
        m2 += y2;
        m4 += y2 * y2;
      }
      m2 /= N;
      m4 /= N;
      const kurt = m4 / Math.max(m2 * m2, 1e-12) - 3.0;
      scanDeg.push(deg);
      scanKurt.push(kurt);
      if (kurt > maxKurt) maxKurt = kurt;
      if (kurt < minKurt) minKurt = kurt;
    }

    return {
      N: N,
      s1: s1,
      s2: s2,
      z1: z1,
      z2: z2,
      scanDeg: scanDeg,
      scanKurt: scanKurt,
      maxKurt: maxKurt,
      minKurt: minKurt
    };
  }

  let activeIcaData = null;

  function evaluateIcaRotation(thetaDeg, customIcaData) {
    const data = customIcaData || activeIcaData;
    if (!data || !data.N) return null;
    const N = data.N;
    const rad = (thetaDeg * Math.PI) / 180;
    const ct = Math.cos(rad);
    const st = Math.sin(rad);
    const y1 = new Float64Array(N);

    let m2 = 0;
    let m4 = 0;
    for (let i = 0; i < N; i++) {
      const val = ct * data.z1[i] - st * data.z2[i];
      y1[i] = val;
      const v2 = val * val;
      m2 += v2;
      m4 += v2 * v2;
    }
    m2 /= N;
    m4 /= N;
    const excessKurt = m4 / Math.max(m2 * m2, 1e-12) - 3.0;

    const deltaRad = ((thetaDeg - TRUE_ANGLE_DEG) * Math.PI) / 180;
    const w1 = Math.cos(deltaRad);
    const w2 = -Math.sin(deltaRad);
    const p1 = w1 * w1;
    const p2 = w2 * w2;
    const domPow = Math.max(p1, p2);
    const intPow = Math.min(p1, p2);
    const sirDb = intPow < 1e-6 ? 45.0 : Math.min(45.0, 10 * Math.log10(domPow / intPow));

    const nBins = 49;
    const range = 4.2;
    const binW = (2 * range) / nBins;
    const counts = new Float64Array(nBins);
    for (let i = 0; i < N; i++) {
      const idx = Math.floor(((y1[i] + range) / (2 * range)) * nBins);
      if (idx >= 0 && idx < nBins) counts[idx] += 1;
    }
    const density = new Float64Array(nBins);
    const centers = new Float64Array(nBins);
    let maxDensity = 0;
    for (let b = 0; b < nBins; b++) {
      centers[b] = -range + (b + 0.5) * binW;
      density[b] = counts[b] / (N * binW);
      if (density[b] > maxDensity) maxDensity = density[b];
    }
    const centerDensity = density[nBins >> 1];
    const gaussPeak = 1.0 / Math.sqrt(2 * Math.PI);
    const spikeRatio = centerDensity / gaussPeak;

    return {
      thetaDeg: thetaDeg,
      excessKurt: excessKurt,
      sirDb: sirDb,
      dominantSource: p1 >= p2 ? 1 : 2,
      centers: centers,
      density: density,
      maxDensity: maxDensity,
      centerDensity: centerDensity,
      spikeRatio: spikeRatio,
      angleErrDeg: Math.abs(thetaDeg - TRUE_ANGLE_DEG)
    };
  }

  /* =========================================================================
   * Panel B Math Core: Real Speech Envelope Co-Modulation & Band Permutation
   * ========================================================================= */
  function computeShortTimeEnvelope(sig, winSamples, hopSamples) {
    const nFrames = Math.max(1, Math.floor((sig.length - winSamples) / hopSamples) + 1);
    const env = new Float64Array(nFrames);
    const times = new Float64Array(nFrames);
    let maxVal = 1e-9;
    for (let f = 0; f < nFrames; f++) {
      const start = f * hopSamples;
      let sum = 0;
      const lim = Math.min(winSamples, sig.length - start);
      for (let i = 0; i < lim; i++) {
        const v = sig[start + i];
        sum += v * v;
      }
      const val = Math.sqrt(sum / Math.max(1, lim));
      env[f] = val;
      times[f] = (start + 0.5 * winSamples) / SR;
      if (val > maxVal) maxVal = val;
    }
    for (let f = 0; f < nFrames; f++) env[f] /= maxVal;
    return { times: times, env: env };
  }

  function pearsonCorr(a, b) {
    const N = Math.min(a.length, b.length);
    if (N < 2) return 0;
    let ma = 0, mb = 0;
    for (let i = 0; i < N; i++) {
      ma += a[i];
      mb += b[i];
    }
    ma /= N;
    mb /= N;
    let num = 0, da = 0, db = 0;
    for (let i = 0; i < N; i++) {
      const x = a[i] - ma;
      const y = b[i] - mb;
      num += x * y;
      da += x * x;
      db += y * y;
    }
    return (da > 1e-12 && db > 1e-12) ? (num / Math.sqrt(da * db)) : 0;
  }

  function buildRealSeparationBundle(opts) {
    const mixSig = opts.mix;
    const iva1Sig = opts.iva1;
    const iva2Sig = opts.iva2;
    const dps1Sig = opts.dps1 || null;
    const dps2Sig = opts.dps2 || null;

    const maxLen = Math.round(MAX_REAL_SEC * SR);
    let N = Math.min(mixSig.length, iva1Sig.length, iva2Sig.length, maxLen);
    if (dps1Sig) N = Math.min(N, dps1Sig.length);
    if (dps2Sig) N = Math.min(N, dps2Sig.length);

    const mix = new Float64Array(mixSig.subarray(0, N));
    const iva1 = new Float64Array(iva1Sig.subarray(0, N));
    const iva2 = new Float64Array(iva2Sig.subarray(0, N));
    const dps1 = dps1Sig ? new Float64Array(dps1Sig.subarray(0, N)) : null;
    const dps2 = dps2Sig ? new Float64Array(dps2Sig.subarray(0, N)) : null;

    // 使用最干净的两路真实语音做 1.1 kHz 跨频排列错乱拼接，确保读者听清真实的串台效应
    const cleanA = dps1 || iva1;
    const cleanB = dps2 || iva2;
    const bandsA = splitRealSpeechBands(cleanA);
    const bandsB = splitRealSpeechBands(cleanB);

    const perm1 = new Float64Array(N);
    const perm2 = new Float64Array(N);
    for (let n = 0; n < N; n++) {
      perm1[n] = bandsA.low[n] + bandsB.high[n];
      perm2[n] = bandsB.low[n] + bandsA.high[n];
    }

    // 所有音轨共享单一峰值缩放，保证 A/B 试听响度公平
    const allArrays = [mix, perm1, perm2, iva1, iva2];
    if (dps1) allArrays.push(dps1);
    if (dps2) allArrays.push(dps2);
    let peak = 0;
    for (let t = 0; t < allArrays.length; t++) {
      const arr = allArrays[t];
      for (let n = 0; n < arr.length; n++) {
        const a = Math.abs(arr[n]);
        if (a > peak) peak = a;
      }
    }
    const g = peak > 1e-9 ? (0.84 / peak) : 1.0;
    for (let t = 0; t < allArrays.length; t++) {
      const arr = allArrays[t];
      for (let n = 0; n < arr.length; n++) arr[n] *= g;
    }

    const win = Math.round(0.04 * SR);
    const hop = Math.round(0.016 * SR);
    const eALow = computeShortTimeEnvelope(bandsA.low, win, hop);
    const eAHigh = computeShortTimeEnvelope(bandsA.high, win, hop);
    const eBLow = computeShortTimeEnvelope(bandsB.low, win, hop);
    const eBHigh = computeShortTimeEnvelope(bandsB.high, win, hop);

    const tracks = [
      { id: "mix", channels: [mix], sampleRate: SR },
      { id: "perm1", channels: [perm1], sampleRate: SR },
      { id: "perm2", channels: [perm2], sampleRate: SR },
      { id: "iva1", channels: [iva1], sampleRate: SR },
      { id: "iva2", channels: [iva2], sampleRate: SR }
    ];
    if (dps1) tracks.push({ id: "dps1", channels: [dps1], sampleRate: SR });
    if (dps2) tracks.push({ id: "dps2", channels: [dps2], sampleRate: SR });

    const icaData = buildIcaDatasetFromRealSources(cleanA, cleanB);

    return {
      durationSec: N / SR,
      hasNeuralDps: Boolean(dps1 && dps2),
      tracks: tracks,
      times: eALow.times,
      env: {
        aLow: eALow.env,
        aHigh: eAHigh.env,
        bLow: eBLow.env,
        bHigh: eBHigh.env
      },
      corrAligned1: pearsonCorr(eALow.env, eAHigh.env),
      corrAligned2: pearsonCorr(eBLow.env, eBHigh.env),
      corrPerm1: pearsonCorr(eALow.env, eBHigh.env),
      corrPerm2: pearsonCorr(eBLow.env, eAHigh.env),
      subbands: SUBBANDS,
      assignments: SUBBAND_ASSIGNMENTS,
      icaData: icaData
    };
  }

  /* =========================================================================
   * Canvas Renderers (High-DPI via LabUI.setupCanvas)
   * ========================================================================= */
  function drawHistogramCanvas(canvas, icaRes) {
    const setup = UI.setupCanvas(canvas, 250);
    const ctx = setup.ctx;
    const w = setup.w;
    const h = setup.h;
    const C = UI.COLORS;
    const box = { x: 46, y: 26, w: w - 62, h: h - 62 };

    if (!icaRes) return;
    const yMax = Math.max(1.25, Math.ceil((icaRes.maxDensity + 0.12) * 5) / 5);
    const yTicks = [0, 0.4, 0.8, 1.2];
    if (yMax > 1.4) yTicks.push(Number(yMax.toFixed(1)));

    UI.drawAxes(ctx, box, {
      xMin: -4.2,
      xMax: 4.2,
      yMin: 0,
      yMax: yMax,
      xTicks: [-4, -2, 0, 2, 4],
      yTicks: yTicks,
      xLabel: UI.pick("归一化输出幅度 y₁(θ) / σ（真实人声）", "Normalized Output Amplitude y₁(θ) / σ (Real Speech)"),
      yLabel: UI.pick("概率密度 p(y)", "Density p(y)"),
      title: UI.pick("真实人声幅度直方图 vs 高斯钟形参考", "Real-Speech Amplitude Histogram vs Gaussian Bell")
    });

    const isNearSpike = icaRes.sirDb >= 18;
    const barFill = isNearSpike ? "rgba(35, 114, 99, 0.72)" : "rgba(184, 74, 46, 0.62)";
    const barStroke = isNearSpike ? C.green : C.red;

    const centers = icaRes.centers;
    const density = icaRes.density;
    const binW = centers.length > 1 ? (centers[1] - centers[0]) : 0.16;

    ctx.save();
    ctx.beginPath();
    ctx.rect(box.x, box.y, box.w, box.h);
    ctx.clip();

    for (let i = 0; i < centers.length; i++) {
      const x0 = UI.mapX(centers[i] - 0.46 * binW, -4.2, 4.2, box);
      const x1 = UI.mapX(centers[i] + 0.46 * binW, -4.2, 4.2, box);
      const yTop = UI.mapY(density[i], 0, yMax, box);
      const yBot = box.y + box.h;
      ctx.fillStyle = barFill;
      ctx.fillRect(x0, yTop, Math.max(1, x1 - x0), yBot - yTop);
      ctx.strokeStyle = barStroke;
      ctx.lineWidth = 0.7;
      ctx.strokeRect(x0, yTop, Math.max(1, x1 - x0), yBot - yTop);
    }

    const gx = [];
    const gy = [];
    const invSqrt2Pi = 1.0 / Math.sqrt(2 * Math.PI);
    for (let x = -4.2; x <= 4.201; x += 0.08) {
      gx.push(x);
      gy.push(invSqrt2Pi * Math.exp(-0.5 * x * x));
    }
    ctx.restore();

    UI.drawLineSeries(ctx, box, gx, gy, {
      xMin: -4.2,
      xMax: 4.2,
      yMin: 0,
      yMax: yMax,
      color: C.graphite,
      lineWidth: 2.2,
      dash: [6, 4]
    });

    ctx.save();
    const badgeTxt = isNearSpike
      ? UI.pick("尖刺冰锥 · 真实语音超高斯复原!", "Real-Speech Super-Gaussian Spike!")
      : UI.pick("向高斯胖钟靠拢（混合态）", "Closer to Gaussian Bell (Mixed)");
    ctx.font = "700 11px system-ui, -apple-system, 'PingFang SC', sans-serif";
    const tw = ctx.measureText(badgeTxt).width;
    const bw = tw + 14;
    const bx = box.x + box.w - bw - 6;
    const by = box.y + 6;
    ctx.fillStyle = isNearSpike ? "rgba(239, 246, 244, 0.94)" : "rgba(253, 242, 238, 0.94)";
    ctx.strokeStyle = isNearSpike ? C.green : C.red;
    ctx.lineWidth = 1;
    ctx.fillRect(bx, by, bw, 20);
    ctx.strokeRect(bx, by, bw, 20);
    ctx.fillStyle = isNearSpike ? C.green : C.red;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(badgeTxt, bx + bw / 2, by + 10.5);
    ctx.restore();
  }

  function drawKurtosisCanvas(canvas, icaRes, icaData) {
    const setup = UI.setupCanvas(canvas, 250);
    const ctx = setup.ctx;
    const w = setup.w;
    const h = setup.h;
    const C = UI.COLORS;
    const box = { x: 46, y: 26, w: w - 62, h: h - 62 };

    if (!icaRes || !icaData) return;
    const yMin = -0.5;
    const yMax = Math.max(4, Math.ceil((icaData.maxKurt + 1.2) / 2) * 2);
    const yTicks = [];
    const step = yMax > 14 ? 4 : (yMax > 8 ? 3 : 2);
    for (let v = 0; v <= yMax; v += step) yTicks.push(v);

    UI.drawAxes(ctx, box, {
      xMin: 0,
      xMax: 90,
      yMin: yMin,
      yMax: yMax,
      xTicks: [0, 15, 30, 45, 60, 75, 90],
      yTicks: yTicks,
      xFormat: function (v) { return v + "°"; },
      xLabel: UI.pick("解混旋转角 θ (°)", "Unmixing Rotation Angle θ (°)"),
      yLabel: UI.pick("超额峰度 Kurt", "Excess Kurtosis"),
      title: UI.pick("真实语音超额峰度扫描（峰值 = 真实解混角）", "Real-Speech Excess Kurtosis Scan (Peak = Unmixing)")
    });

    const yZero = UI.mapY(0, yMin, yMax, box);
    ctx.save();
    ctx.strokeStyle = C.axis;
    ctx.lineWidth = 1.2;
    ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.moveTo(box.x, yZero);
    ctx.lineTo(box.x + box.w, yZero);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = C.muted;
    ctx.font = "600 10px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.textAlign = "left";
    ctx.textBaseline = "bottom";
    ctx.fillText(UI.pick("高斯基准 Kurt=0", "Gaussian Kurt=0"), box.x + 6, yZero - 2);
    ctx.restore();

    UI.drawVerticalMarker(ctx, box, TRUE_ANGLE_DEG, {
      xMin: 0,
      xMax: 90,
      color: C.green,
      label: UI.pick("真角 " + TRUE_ANGLE_DEG + "°", "True " + TRUE_ANGLE_DEG + "°"),
      row: 0
    });
    UI.drawVerticalMarker(ctx, box, WORST_ANGLE_DEG, {
      xMin: 0,
      xMax: 90,
      color: C.red,
      label: UI.pick("最胖混合 " + WORST_ANGLE_DEG + "°", "Fattest " + WORST_ANGLE_DEG + "°"),
      position: "bottom",
      row: 0
    });

    UI.drawLineSeries(ctx, box, icaData.scanDeg, icaData.scanKurt, {
      xMin: 0,
      xMax: 90,
      yMin: yMin,
      yMax: yMax,
      color: C.blue,
      lineWidth: 2.3,
      fillAlpha: 0.12
    });

    const px = UI.mapX(icaRes.thetaDeg, 0, 90, box);
    const py = UI.mapY(UI.clamp(icaRes.excessKurt, yMin, yMax), yMin, yMax, box);
    ctx.save();
    ctx.strokeStyle = C.amber;
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(px, box.y + box.h);
    ctx.lineTo(px, py);
    ctx.stroke();

    ctx.fillStyle = C.amber;
    ctx.beginPath();
    ctx.arc(px, py, 6, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#FFFFFF";
    ctx.lineWidth = 2;
    ctx.stroke();

    const valTxt = "θ=" + UI.fmt(icaRes.thetaDeg, 1) + "°, κ=" + UI.fmt(icaRes.excessKurt, 2);
    ctx.font = "700 10.5px ui-monospace, SFMono-Regular, Menlo, monospace";
    const tw = ctx.measureText(valTxt).width;
    const lx = UI.clamp(px - tw / 2, box.x + 4, box.x + box.w - tw - 8);
    const ly = py > box.y + 34 ? (py - 22) : (py + 10);
    ctx.fillStyle = "rgba(255,255,255,0.92)";
    ctx.strokeStyle = C.amber;
    ctx.lineWidth = 1;
    ctx.fillRect(lx - 4, ly, tw + 8, 16);
    ctx.strokeRect(lx - 4, ly, tw + 8, 16);
    ctx.fillStyle = "#8F5610";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillText(valTxt, lx, ly + 8.5);
    ctx.restore();
  }

  function drawSubbandBlocksCanvas(canvas, permMode, outCh) {
    const setup = UI.setupCanvas(canvas, 210);
    const ctx = setup.ctx;
    const w = setup.w;
    const h = setup.h;
    const C = UI.COLORS;

    const pad = { l: 84, r: 16, t: 32, b: 36 };
    const pw = Math.max(120, w - pad.l - pad.r);
    const ph = Math.max(80, h - pad.t - pad.b);
    const bands = SUBBANDS;
    const nBands = bands.length;
    const colW = pw / nBands;
    const rowGap = 14;
    const rowH = (ph - rowGap) / 2;

    ctx.fillStyle = C.white;
    ctx.fillRect(pad.l, pad.t, pw, ph);

    ctx.fillStyle = C.ink;
    ctx.font = "700 12.5px system-ui, -apple-system, 'PingFang SC', sans-serif";
    ctx.textAlign = "left";
    ctx.textBaseline = "top";
    ctx.fillText(
      permMode === "aligned"
        ? UI.pick("AuxIVA / 神经跨频对齐：整行纯色归属同一说话人", "AuxIVA / Neural Aligned: Every Frequency Bin Locked to One Speaker")
        : UI.pick("独立频点 ICA 排列错乱：1.1 kHz 上下串台拼盘", "Independent-Bin ICA Permutation Swap: 1.1 kHz Low/High Chimera!"),
      pad.l,
      7
    );

    const rows = SUBBAND_ASSIGNMENTS[permMode];
    for (let r = 0; r < 2; r++) {
      const y = pad.t + r * (rowH + rowGap);
      const isSelected = (r + 1) === outCh;

      if (isSelected) {
        ctx.fillStyle = "rgba(31, 90, 146, 0.08)";
        ctx.fillRect(4, y - 3, w - 8, rowH + 6);
      }

      ctx.fillStyle = isSelected ? C.blueDeep : C.muted;
      ctx.font = (isSelected ? "700" : "600") + " 11.5px system-ui, -apple-system, 'PingFang SC', sans-serif";
      ctx.textAlign = "right";
      ctx.textBaseline = "middle";
      ctx.fillText(
        UI.pick("输出通道 " + (r + 1), "Output Ch " + (r + 1)),
        pad.l - 10,
        y + rowH * 0.5
      );

      for (let b = 0; b < nBands; b++) {
        const owner = rows[r][b];
        const x = pad.l + b * colW + 2;
        const bw = Math.max(4, colW - 4);
        ctx.fillStyle = owner === "A" ? C.blue : C.red;
        ctx.globalAlpha = isSelected ? 0.92 : 0.62;
        ctx.fillRect(x, y, bw, rowH);
        ctx.globalAlpha = 1;

        ctx.strokeStyle = "#FFFFFF";
        ctx.lineWidth = 1;
        ctx.strokeRect(x, y, bw, rowH);

        ctx.fillStyle = "#FFFFFF";
        ctx.font = "700 11px system-ui, -apple-system, 'PingFang SC', sans-serif";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        const shortTag = owner === "A" ? UI.pick("人A", "S1") : UI.pick("人B", "S2");
        ctx.fillText(shortTag, x + bw * 0.5, y + rowH * 0.5);
      }
    }

    const splitX = pad.l + 3 * colW;
    ctx.save();
    ctx.strokeStyle = permMode === "permuted" ? C.amber : C.green;
    ctx.lineWidth = 2;
    ctx.setLineDash([5, 3]);
    ctx.beginPath();
    ctx.moveTo(splitX, pad.t - 4);
    ctx.lineTo(splitX, pad.t + ph + 4);
    ctx.stroke();
    ctx.restore();

    ctx.fillStyle = C.muted;
    ctx.font = "10px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    for (let b = 0; b < nBands; b++) {
      const cx = pad.l + (b + 0.5) * colW;
      ctx.fillText(bands[b].label, cx, pad.t + ph + 5);
    }

    ctx.fillStyle = C.ink;
    ctx.font = "600 10.5px system-ui, -apple-system, 'PingFang SC', sans-serif";
    ctx.fillText(
      UI.pick("← 低频带 (< 1.1 kHz) | 高频带 (> 1.1 kHz) →", "← Low Band (< 1.1 kHz) | High Band (> 1.1 kHz) →"),
      pad.l + pw * 0.5,
      h - 14
    );
  }

  function drawEnvelopeSyncCanvas(canvas, bundle, permMode, outCh) {
    const setup = UI.setupCanvas(canvas, 210);
    const ctx = setup.ctx;
    const w = setup.w;
    const h = setup.h;
    const C = UI.COLORS;
    const box = { x: 46, y: 26, w: w - 62, h: h - 56 };

    if (!bundle) return;
    let lowEnv, highEnv, corr, lowTag, highTag;
    if (permMode === "aligned") {
      if (outCh === 1) {
        lowEnv = bundle.env.aLow;
        highEnv = bundle.env.aHigh;
        corr = bundle.corrAligned1;
        lowTag = UI.pick("低频：说话人 1", "Low: Spk 1");
        highTag = UI.pick("高频：说话人 1", "High: Spk 1");
      } else {
        lowEnv = bundle.env.bLow;
        highEnv = bundle.env.bHigh;
        corr = bundle.corrAligned2;
        lowTag = UI.pick("低频：说话人 2", "Low: Spk 2");
        highTag = UI.pick("高频：说话人 2", "High: Spk 2");
      }
    } else {
      if (outCh === 1) {
        lowEnv = bundle.env.aLow;
        highEnv = bundle.env.bHigh;
        corr = bundle.corrPerm1;
        lowTag = UI.pick("低频：说话人 1", "Low: Spk 1");
        highTag = UI.pick("高频：说话人 2（串台！）", "High: Spk 2 (Swapped!)");
      } else {
        lowEnv = bundle.env.bLow;
        highEnv = bundle.env.aHigh;
        corr = bundle.corrPerm2;
        lowTag = UI.pick("低频：说话人 2", "Low: Spk 2");
        highTag = UI.pick("高频：说话人 1（串台！）", "High: Spk 1 (Swapped!)");
      }
    }

    const dur = Math.max(0.5, bundle.durationSec);
    const xTicks = [];
    const step = dur > 4 ? 1.0 : 0.5;
    for (let t = 0; t <= dur + 1e-6; t += step) xTicks.push(Number(t.toFixed(1)));

    UI.drawAxes(ctx, box, {
      xMin: 0,
      xMax: dur,
      yMin: 0,
      yMax: 1.15,
      xTicks: xTicks,
      yTicks: [0, 0.5, 1.0],
      xFormat: function (v) { return v.toFixed(1) + "s"; },
      xLabel: UI.pick("时间 t (s)", "Time t (s)"),
      yLabel: UI.pick("归一化包络", "Norm. Env."),
      title: UI.pick(
        "输出通道 " + outCh + " 真实语音高低频包络对比（AuxIVA 靠同起同落对齐）",
        "Output Ch " + outCh + " Real-Speech Low vs High Band Envelope Co-Modulation"
      )
    });

    UI.drawLineSeries(ctx, box, bundle.times, lowEnv, {
      xMin: 0,
      xMax: dur,
      yMin: 0,
      yMax: 1.15,
      color: C.blue,
      lineWidth: 2.3,
      fillAlpha: 0.14
    });
    UI.drawLineSeries(ctx, box, bundle.times, highEnv, {
      xMin: 0,
      xMax: dur,
      yMin: 0,
      yMax: 1.15,
      color: permMode === "aligned" ? C.green : C.red,
      lineWidth: 2.1,
      dash: permMode === "aligned" ? [5, 3] : null,
      fillAlpha: permMode === "aligned" ? 0.08 : 0.14
    });

    ctx.save();
    const pillTxt = "r_env = " + UI.fmtSigned(corr, 2) + " · " + lowTag + " / " + highTag;
    ctx.font = "700 10.5px ui-monospace, SFMono-Regular, Menlo, monospace";
    const tw = ctx.measureText(pillTxt).width;
    const bw = Math.min(box.w - 8, tw + 12);
    const bx = box.x + box.w - bw - 4;
    const by = box.y + 4;
    const ok = permMode === "aligned";
    ctx.fillStyle = ok ? "rgba(239, 246, 244, 0.94)" : "rgba(253, 242, 238, 0.94)";
    ctx.strokeStyle = ok ? C.green : C.red;
    ctx.lineWidth = 1;
    ctx.fillRect(bx, by, bw, 19);
    ctx.strokeRect(bx, by, bw, 19);
    ctx.fillStyle = ok ? C.green : C.red;
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    ctx.fillText(pillTxt, bx + bw - 6, by + 10);
    ctx.restore();
  }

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

  /* =========================================================================
   * Standard Mount Entry: window.MaspLabInit(rootEl, opts)
   * ========================================================================= */
  function initSeparationLab(rootEl, opts) {
    if (!rootEl) return null;
    const options = opts || {};

    if (options.lang === "en" || options.lang === "zh") {
      if (UI.getLang() !== options.lang) UI.setLang(options.lang);
    }
    UI.initEmbed(LAB_ID);

    const state = UI.readParams(PARAM_SCHEMA);
    if (!REAL_SAMPLES[state.sample]) state.sample = "arraydps_real";
    let activePreset = detectPreset(state);

    let manifestBundle = null;
    let loadStatus = "loading"; // "loading" | "ready" | "error"
    let loadErrorMsg = "";
    let loadSeq = 0;
    const loadedBundles = {};
    let currentBundle = null;

    const shell = UI.mountShell(rootEl, {
      labId: LAB_ID,
      chapterPage: "08_speech-separation.html",
      chapterLabelZh: "阅读第 8 章：盲源语音分离（ICA 与 AuxIVA）→",
      chapterLabelEn: "Read Chapter 8: Blind Speech Separation (ICA & AuxIVA) →",
      kickerZh: "第 8 章 · 盲源语音分离交互实验室（真实离线录音）",
      kickerEn: "Chapter 8 · Blind Speech Separation Lab (Real Offline Audio)",
      titleZh: "盲源分离：ICA 尖塔旋转、AuxIVA 对齐与 ArrayDPS 实听",
      titleEn: "Blind Source Separation: ICA Rotation, AuxIVA Alignment & ArrayDPS A/B",
      leadZh: "基于真实 16 kHz 离线多麦录音：面板 A 在真实人声上旋转 ICA 把“圆胖高斯钟”挤回“尖刺冰锥”；面板 B 对比真实语音 1.1 kHz 跨频串台、AuxIVA（含 LOCATA Task 2 浏览器实时分离）与 ArrayDPS 官方神经输出。",
      leadEn: "Runs directly on real 16 kHz offline multi-mic recordings: Panel A rotates a 2x2 ICA angle on real speech from Gaussian bell to super-Gaussian spike; Panel B compares real 1.1 kHz permutation swaps, AuxIVA (live on LOCATA Task 2), and ArrayDPS neural separation.",
      onLangChange: function () {
        syncAllLabels();
        renderStatusBanner();
        renderProvenance();
        renderAll();
      },
      onCopyLink: function (btn) {
        UI.copyShareLink(btn, state, PARAM_SCHEMA);
      }
    });

    // Status / file:// error banner
    const statusBanner = UI.el("div", { class: "lab-note is-a", style: { marginTop: "0", marginBottom: "0.85rem" } });
    shell.body.appendChild(statusBanner);

    // Real Recording Selector & Provenance Card
    const sampleLabel = UI.el("span", { class: "lab-presets-label" });
    const sampleBtns = {};
    const sampleRow = UI.el("div", {
      style: { display: "flex", flexWrap: "wrap", gap: "0.45rem", alignItems: "center", marginBottom: "0.55rem" }
    }, [sampleLabel]);

    const sampleKeys = ["arraydps_real", "locata_t2"];
    for (let i = 0; i < sampleKeys.length; i++) {
      const sid = sampleKeys[i];
      const btn = UI.el("button", {
        type: "button",
        class: "lab-btn is-sm",
        "aria-pressed": String(state.sample === sid),
        onClick: function () {
          if (state.sample === sid && loadedBundles[sid]) return;
          state.sample = sid;
          UI.writeParams(state, PARAM_SCHEMA);
          loadRealSample(sid);
        }
      });
      sampleBtns[sid] = btn;
      sampleRow.appendChild(btn);
    }

    const provBox = UI.el("div", {
      style: {
        display: "flex",
        flexWrap: "wrap",
        alignItems: "center",
        gap: "0.4rem 0.65rem",
        padding: "0.48rem 0.72rem",
        borderRadius: "0.38rem",
        background: "#EFF6F4",
        border: "1px solid #C5DDD6",
        fontSize: "0.82rem",
        color: "#1F3B34"
      }
    });
    const sampleCard = UI.el("section", { class: "lab-card accent-ok", style: { padding: "0.75rem 0.95rem" } }, [
      sampleRow,
      provBox
    ]);
    shell.body.appendChild(sampleCard);

    // Teaching presets bar
    const presetLabel = UI.el("span", { class: "lab-presets-label" });
    const presetBtns = {};
    const presetBar = UI.el("div", { class: "lab-presets" }, [presetLabel]);
    for (let i = 0; i < PRESETS.length; i++) {
      const p = PRESETS[i];
      const btn = UI.el("button", {
        type: "button",
        class: "lab-btn is-sm" + (p.id === "perm_bug" || p.id === "mixed_bell" ? " is-danger" : ""),
        "aria-pressed": "false",
        onClick: function () {
          Object.assign(state, p.values);
          activePreset = p.id;
          if (p.track) player.selectTrack(p.track);
          syncInputsFromState();
          UI.writeParams(state, PARAM_SCHEMA);
          renderAll();
        }
      });
      presetBtns[p.id] = btn;
      presetBar.appendChild(btn);
    }
    shell.body.appendChild(presetBar);

    /* ---------- PANEL A: ICA Rotation Lab ---------- */
    const pATitle = UI.el("h2");
    const pATag = UI.el("span", { class: "lab-tag is-a", text: "θ* = 37.0° · 2×2 Real-Speech ICA" });
    const pASub = UI.el("p", { class: "lab-sub" });

    const thetaLbl = UI.el("label", { for: "ctrl-ica-theta" });
    const thetaOut = UI.el("output", { for: "ctrl-ica-theta" });
    const thetaInput = UI.el("input", {
      id: "ctrl-ica-theta",
      type: "range",
      class: "lab-range",
      min: "0",
      max: "90",
      step: "0.5"
    });
    const thetaTicks = UI.el("div", { class: "lab-control-ticks" }, [
      UI.el("span", { text: "0°" }),
      UI.el("span", { text: "37° (θ*)" }),
      UI.el("span", { text: "82° (mix)" }),
      UI.el("span", { text: "90°" })
    ]);

    const btnSnapTrue = UI.el("button", {
      type: "button",
      class: "lab-btn is-sm is-primary",
      onClick: function () {
        state.theta = TRUE_ANGLE_DEG;
        activePreset = detectPreset(state);
        syncInputsFromState();
        UI.writeParams(state, PARAM_SCHEMA);
        renderPanelA();
      }
    });
    const btnSnapWorst = UI.el("button", {
      type: "button",
      class: "lab-btn is-sm",
      onClick: function () {
        state.theta = WORST_ANGLE_DEG;
        activePreset = detectPreset(state);
        syncInputsFromState();
        UI.writeParams(state, PARAM_SCHEMA);
        renderPanelA();
      }
    });

    const icaCtrlRow = UI.el("div", { class: "lab-controls" }, [
      UI.el("div", { class: "lab-control" }, [
        UI.el("div", { class: "lab-control-head" }, [thetaLbl, thetaOut]),
        thetaInput,
        thetaTicks
      ]),
      UI.el("div", { style: { display: "flex", flexWrap: "wrap", gap: "0.45rem" } }, [
        btnSnapTrue,
        btnSnapWorst
      ])
    ]);

    function makeMetric(cls) {
      const label = UI.el("div", { class: "lab-metric-label" });
      const value = UI.el("div", { class: "lab-metric-value", text: "—" });
      const sub = UI.el("div", { class: "lab-metric-sub", text: "" });
      return {
        el: UI.el("div", { class: "lab-metric " + cls }, [label, value, sub]),
        label: label,
        value: value,
        sub: sub
      };
    }

    const mAngle = makeMetric("is-a");
    const mKurt = makeMetric("is-ok");
    const mSir = makeMetric("is-warn");
    const mSpike = makeMetric("is-b");
    const icaMetrics = UI.el("div", { class: "lab-metrics" }, [
      mAngle.el, mKurt.el, mSir.el, mSpike.el
    ]);

    const histCanvas = UI.el("canvas");
    const kurtCanvas = UI.el("canvas");
    const icaCharts = UI.el("div", { class: "lab-grid-2" }, [
      UI.el("div", { class: "lab-canvas-wrap" }, [histCanvas]),
      UI.el("div", { class: "lab-canvas-wrap" }, [kurtCanvas])
    ]);
    const icaDiag = UI.el("p", { class: "lab-note" });

    const panelACard = UI.el("section", { class: "lab-card accent-a" }, [
      UI.el("div", { class: "lab-card-head" }, [pATitle, pATag]),
      pASub,
      icaCtrlRow,
      icaMetrics,
      icaCharts,
      icaDiag
    ]);
    shell.body.appendChild(panelACard);

    /* ---------- PANEL B: Permutation Mismatch vs AuxIVA & ArrayDPS ---------- */
    const pBTitle = UI.el("h2");
    const pBTag = UI.el("span", { class: "lab-tag is-b" });
    const pBSub = UI.el("p", { class: "lab-sub" });

    const btnPermuted = UI.el("button", {
      type: "button",
      class: "lab-btn is-sm is-danger",
      "aria-pressed": "false",
      onClick: function () {
        state.permMode = "permuted";
        activePreset = detectPreset(state);
        player.selectTrack(state.outCh === 1 ? "perm1" : "perm2");
        syncInputsFromState();
        UI.writeParams(state, PARAM_SCHEMA);
        renderPanelB();
      }
    });
    const btnAligned = UI.el("button", {
      type: "button",
      class: "lab-btn is-sm",
      "aria-pressed": "false",
      onClick: function () {
        state.permMode = "aligned";
        activePreset = detectPreset(state);
        player.selectTrack(state.outCh === 1 ? "iva1" : "iva2");
        syncInputsFromState();
        UI.writeParams(state, PARAM_SCHEMA);
        renderPanelB();
      }
    });
    const btnCh1 = UI.el("button", {
      type: "button",
      class: "lab-btn is-sm",
      "aria-pressed": "false",
      onClick: function () {
        state.outCh = 1;
        activePreset = detectPreset(state);
        player.selectTrack(state.permMode === "aligned" ? "iva1" : "perm1");
        syncInputsFromState();
        UI.writeParams(state, PARAM_SCHEMA);
        renderPanelB();
      }
    });
    const btnCh2 = UI.el("button", {
      type: "button",
      class: "lab-btn is-sm",
      "aria-pressed": "false",
      onClick: function () {
        state.outCh = 2;
        activePreset = detectPreset(state);
        player.selectTrack(state.permMode === "aligned" ? "iva2" : "perm2");
        syncInputsFromState();
        UI.writeParams(state, PARAM_SCHEMA);
        renderPanelB();
      }
    });

    const permControlStrip = UI.el("div", {
      style: { display: "flex", flexWrap: "wrap", gap: "0.45rem", marginBottom: "0.7rem", alignItems: "center" }
    }, [btnPermuted, btnAligned, btnCh1, btnCh2]);

    const blocksCanvas = UI.el("canvas");
    const envCanvas = UI.el("canvas");
    const permCharts = UI.el("div", { class: "lab-grid-2" }, [
      UI.el("div", { class: "lab-canvas-wrap" }, [blocksCanvas]),
      UI.el("div", { class: "lab-canvas-wrap" }, [envCanvas])
    ]);

    const audioSub = UI.el("p", { class: "lab-sub" });
    const audioSlot = UI.el("div");
    const permDiag = UI.el("p", { class: "lab-note" });

    let audioBar = null;
    const player = DSP.createAudioPlayer({
      labId: LAB_ID,
      loop: true,
      onStateChange: function (st) { if (audioBar) audioBar.sync(st); },
      onTimeUpdate: function (cur, dur) { if (audioBar) audioBar.updateTime(cur, dur); }
    });

    function mountAudioTracksForSample(hasNeuralDps) {
      audioSlot.textContent = "";
      const isLiveLocata = state.sample === "locata_t2";
      const trackDefs = [
        {
          id: "mix",
          labelZh: isLiveLocata ? "LOCATA 实录混合（Ch0）" : "真实双人混合原声（Mix）",
          labelEn: isLiveLocata ? "LOCATA Raw Mix (Ch0)" : "Real 2-Speaker Mix"
        },
        {
          id: "perm1",
          labelZh: "排列错乱 1（人1低+人2高）",
          labelEn: "Permuted Ch1 (S1 Low + S2 High)"
        },
        {
          id: "perm2",
          labelZh: "排列错乱 2（人2低+人1高）",
          labelEn: "Permuted Ch2 (S2 Low + S1 High)"
        },
        {
          id: "iva1",
          labelZh: isLiveLocata ? "浏览器实时 AuxIVA · 源 1" : "AuxIVA 分离 · 说话人 1",
          labelEn: isLiveLocata ? "Live Browser AuxIVA · S1" : "AuxIVA · Speaker 1"
        },
        {
          id: "iva2",
          labelZh: isLiveLocata ? "浏览器实时 AuxIVA · 源 2" : "AuxIVA 分离 · 说话人 2",
          labelEn: isLiveLocata ? "Live Browser AuxIVA · S2" : "AuxIVA · Speaker 2"
        }
      ];
      if (hasNeuralDps) {
        trackDefs.push({
          id: "dps1",
          labelZh: "ArrayDPS 神经分离 · 源 1",
          labelEn: "ArrayDPS Neural · Speaker 1"
        });
        trackDefs.push({
          id: "dps2",
          labelZh: "ArrayDPS 神经分离 · 源 2",
          labelEn: "ArrayDPS Neural · Speaker 2"
        });
      }
      audioBar = UI.mountAudioBar(audioSlot, player, trackDefs, {
        downloadPrefix: "separation-lab-" + state.sample
      });
    }

    const detailsSummary = UI.el("summary");
    const detailsP1 = UI.el("p");
    const detailsP2 = UI.el("p");
    const detailsEl = UI.el("details", { class: "lab-details" }, [detailsSummary, detailsP1, detailsP2]);
    detailsEl.addEventListener("toggle", function () { UI.notifyHeight(true); });

    const panelBCard = UI.el("section", { class: "lab-card accent-ok" }, [
      UI.el("div", { class: "lab-card-head" }, [pBTitle, pBTag]),
      pBSub,
      permControlStrip,
      permCharts,
      audioSub,
      audioSlot,
      permDiag,
      detailsEl
    ]);
    shell.body.appendChild(panelBCard);

    function detectPreset(st) {
      for (let i = 0; i < PRESETS.length; i++) {
        const v = PRESETS[i].values;
        if (Math.abs(st.theta - v.theta) < 0.6 && st.permMode === v.permMode && st.outCh === v.outCh) {
          return PRESETS[i].id;
        }
      }
      return null;
    }

    function renderStatusBanner() {
      if (loadStatus === "loading") {
        statusBanner.hidden = false;
        statusBanner.className = "lab-note is-a";
        statusBanner.textContent = UI.pick(
          "正在加载 16 kHz 离线真实多麦录音并运行分离分析（real_audio/）…",
          "Loading real 16 kHz offline multi-mic recordings and running separation (real_audio/)…"
        );
      } else if (loadStatus === "error") {
        statusBanner.hidden = false;
        statusBanner.className = "lab-note is-b";
        statusBanner.textContent = "";
        const title = UI.el("strong", {
          text: UI.pick(
            "无法加载离线真实录音（检测到 file:// 本地直开或本地服务未启动）",
            "Cannot Load Offline Real Audio (file:// Restriction or Local Server Not Running)"
          )
        });
        const desc = UI.el("div", {
          style: { marginTop: "0.25rem" },
          text: UI.pick(
            "浏览器安全策略禁止 file:// 页面通过 fetch() 读取本地 WAV 文件。本实验室严格使用真实录音，不会静默回退到合成假人声。请在仓库根目录启动本地预览服务后再经 HTTP 访问：",
            "Browsers block fetch() on local WAV files over file://. This lab strictly uses real recordings and never silently falls back to synthetic speech. Start the local preview server from the repository root:"
          )
        });
        const cmd = UI.el("code", {
          style: {
            display: "inline-block",
            marginTop: "0.35rem",
            padding: "0.22rem 0.55rem",
            borderRadius: "0.3rem",
            background: "#FFFFFF",
            border: "1px solid #E2CEC6",
            fontFamily: "var(--mono)"
          },
          text: "python scripts/serve_site.py"
        });
        const errDiv = loadErrorMsg ? UI.el("div", {
          style: { marginTop: "0.3rem", fontSize: "0.78rem", opacity: "0.85" },
          text: loadErrorMsg
        }) : null;
        const retryBtn = UI.el("button", {
          type: "button",
          class: "lab-btn is-sm",
          style: { marginTop: "0.45rem" },
          text: UI.pick("重试加载真实录音", "Retry Loading Real Audio"),
          onClick: function () {
            delete loadedBundles[state.sample];
            loadRealSample(state.sample);
          }
        });
        statusBanner.appendChild(title);
        statusBanner.appendChild(desc);
        statusBanner.appendChild(cmd);
        if (errDiv) statusBanner.appendChild(errDiv);
        statusBanner.appendChild(UI.el("div", {}, [retryBtn]));
      } else {
        statusBanner.hidden = true;
      }
      UI.notifyHeight(true);
    }

    function renderProvenance() {
      const meta = REAL_SAMPLES[state.sample] || REAL_SAMPLES.arraydps_real;
      const loaded = loadedBundles[state.sample];
      const mEntry = loaded ? loaded.manifestEntry : null;
      const datasetTxt = (mEntry && mEntry.dataset)
        ? (UI.isEn() ? (mEntry.labelEn || meta.datasetEn) + " · " + mEntry.dataset : (mEntry.labelZh || meta.datasetZh) + " · " + mEntry.dataset)
        : UI.pick(meta.datasetZh, meta.datasetEn);
      const licTxt = (mEntry && mEntry.license) ? mEntry.license : meta.license;
      const techInfo = loaded
        ? (loaded.numChannels + " ch · " + (loaded.sampleRate / 1000).toFixed(0) + " kHz · " + loaded.bundle.durationSec.toFixed(2) + " s")
        : "16 kHz PCM16";

      provBox.textContent = "";
      provBox.appendChild(UI.el("span", {
        style: {
          display: "inline-block",
          padding: "0.1rem 0.5rem",
          borderRadius: "999px",
          background: state.sample === "locata_t2" ? "#1F5A92" : "#237263",
          color: "#FFFFFF",
          fontSize: "0.74rem",
          fontWeight: "700"
        },
        text: UI.pick(meta.badgeZh, meta.badgeEn)
      }));
      provBox.appendChild(UI.el("span", { text: datasetTxt }));
      provBox.appendChild(UI.el("span", {
        style: { fontFamily: "var(--mono)", fontSize: "0.77rem", color: "#3D524C" },
        text: "[" + licTxt + " · " + techInfo + "]"
      }));
    }

    function syncInputsFromState() {
      thetaInput.value = String(state.theta);
      thetaOut.textContent = UI.fmt(state.theta, 1) + "°";
      btnPermuted.setAttribute("aria-pressed", String(state.permMode === "permuted"));
      btnAligned.setAttribute("aria-pressed", String(state.permMode === "aligned"));
      btnCh1.setAttribute("aria-pressed", String(state.outCh === 1));
      btnCh2.setAttribute("aria-pressed", String(state.outCh === 2));
      for (let i = 0; i < PRESETS.length; i++) {
        presetBtns[PRESETS[i].id].setAttribute("aria-pressed", String(activePreset === PRESETS[i].id));
      }
      for (let i = 0; i < sampleKeys.length; i++) {
        const sid = sampleKeys[i];
        sampleBtns[sid].setAttribute("aria-pressed", String(state.sample === sid));
      }
    }

    function syncAllLabels() {
      sampleLabel.textContent = UI.pick("真实录音样本：", "Real Recording:");
      for (let i = 0; i < sampleKeys.length; i++) {
        const sid = sampleKeys[i];
        sampleBtns[sid].textContent = UI.pick(REAL_SAMPLES[sid].labelZh, REAL_SAMPLES[sid].labelEn);
      }

      presetLabel.textContent = UI.pick("教学预设：", "Presets:");
      for (let i = 0; i < PRESETS.length; i++) {
        presetBtns[PRESETS[i].id].textContent = UI.pick(PRESETS[i].labelZh, PRESETS[i].labelEn);
      }

      pATitle.textContent = UI.pick("面板 A · 真实人声 ICA“胖钟挤回尖塔”旋转实验室", "Panel A · Real-Speech ICA Rotation: Fat Bell to Super-Gaussian Spike");
      pASub.textContent = UI.pick(
        "真实单人语音充满静音停顿与突发爆破音，幅度分布呈瘦尖重尾的超高斯“尖塔”；两路真实人声混合后，中心极限定理会把直方图拉向圆胖高斯钟。拖动 θ 找到超额峰度最高点即可盲拆两路真实声源。",
        "Real human speech has pauses and sharp transients, yielding a tall super-Gaussian spike. Mixing two real voices pushes the distribution toward a Gaussian bell; maximizing excess kurtosis over θ separates them blindly."
      );
      thetaLbl.textContent = UI.pick("解混旋转角 θ（0°～90°）", "Unmixing Rotation Angle θ (0°–90°)");
      btnSnapTrue.textContent = UI.pick("一键对齐真解混角（37.0° 尖塔峰值）", "Snap to True Angle (37.0° Spike)");
      btnSnapWorst.textContent = UI.pick("跳到最胖混合态（82.0° 高斯谷底）", "Jump to Fattest Mix (82.0°)");

      mAngle.label.textContent = UI.pick("当前解混角 θ", "Rotation Angle θ");
      mKurt.label.textContent = UI.pick("超额峰度 Kurt(y₁)", "Excess Kurtosis");
      mSir.label.textContent = UI.pick("分离纯度 SIR", "Separation SIR");
      mSpike.label.textContent = UI.pick("中心尖刺倍数", "Center Spike Ratio");

      pBTitle.textContent = UI.pick("面板 B · 真实人声跨频排列错乱 vs AuxIVA 与 ArrayDPS 实听", "Panel B · Real-Speech Permutation Swap vs AuxIVA & ArrayDPS A/B");
      pBSub.textContent = UI.pick(
        "逐频点独立 ICA 在 1.1 kHz 处错配说话人标签时，会把两位真实说话人的低频基音与高频辅音强行嫁接；AuxIVA 利用跨频包络同起同落对齐全部频点，ArrayDPS 进一步以神经先验压制残余串扰。",
        "When bin-wise ICA swaps speaker labels at 1.1 kHz, real voices turn into low/high chimeras. AuxIVA locks all frequency bins via co-modulated envelopes, while ArrayDPS adds neural multi-mic priors."
      );
      btnPermuted.textContent = UI.pick("⚠ 排列错乱（1.1 kHz 上下串台）", "⚠ Permuted (1.1 kHz Swap)");
      btnAligned.textContent = UI.pick("✓ AuxIVA 包络对齐恢复", "✓ AuxIVA Envelope-Aligned");
      btnCh1.textContent = UI.pick("查看通道 1", "Inspect Ch 1");
      btnCh2.textContent = UI.pick("查看通道 2", "Inspect Ch 2");

      audioSub.textContent = state.sample === "locata_t2"
        ? UI.pick(
            "LOCATA Task 2 真实 4 麦双人重叠录音试听（共享导出增益 16 kHz WAV）：对比「原始实录混合」「排列错乱」与「浏览器现场 2×2 AuxIVA 分离输出」。",
            "LOCATA Task 2 real 4-ch overlapping audition (shared-gain 16 kHz WAV): compare Raw Mix, Permuted Chimera, and Live Browser 2×2 AuxIVA outputs."
          )
        : UI.pick(
            "ArrayDPS 官方真实多麦配对 A/B 试听（共享导出增益 16 kHz WAV）：先听「原始混合」与「排列错乱」，再对比传统「AuxIVA 分离」与「ArrayDPS 官方神经分离」。",
            "ArrayDPS official real multi-mic A/B audition (shared-gain 16 kHz WAV): compare Raw Mix, Permuted Chimera, classic AuxIVA, and official ArrayDPS neural separation."
          );

      detailsSummary.textContent = UI.pick("真实离线数据与浏览器 DSP 实跑说明", "Real Offline Audio & Browser DSP Notes");
      detailsP1.textContent = UI.pick(
        "面板 A 直接从当前加载的真实双人分离语料取样、零均值单位方差标准化并 Gram-Schmidt 白化，以 θ* = 37° 构造 2×2 正交白化混合观测 z = R(θ*)s，实时计算四阶累积量超额峰度 Kurt(y) = E[y⁴]/(E[y²])² − 3。",
        "Panel A extracts real active human speech from the loaded recording, applies zero-mean unit-variance Gram-Schmidt whitening, mixes orthogonally at θ* = 37°, and computes live excess kurtosis Kurt(y) = E[y⁴]/(E[y²])² − 3."
      );
      detailsP2.textContent = UI.pick(
        "面板 B 对真实语音做 512 点 STFT（帧移 128）并在 1.1 kHz 切分构造真实串台样本；切换到 LOCATA Task 2 时，浏览器直接对真实 4 麦录音（取最大孔径对 Ch0/Ch3）现场迭代 14 轮 2×2 球形先验 AuxIVA 并执行最小失真原则（MDP）反投影。",
        "Panel B splits real speech via 512-pt STFT (128 hop) at 1.1 kHz to synthesize genuine permutation chimeras; on LOCATA Task 2, the browser runs 14 iterations of 2×2 spherical-prior AuxIVA with MDP back-projection directly on the real 4-ch recording (Ch0/Ch3 pair)."
      );

      if (audioBar) audioBar.sync();
      syncInputsFromState();
    }

    function renderPanelA() {
      if (!currentBundle || !currentBundle.icaData) return;
      activeIcaData = currentBundle.icaData;
      const res = evaluateIcaRotation(state.theta, activeIcaData);
      if (!res) return;

      mAngle.value.textContent = UI.fmt(res.thetaDeg, 1) + "°";
      mAngle.sub.textContent = UI.pick(
        "距真角差 " + UI.fmt(Math.abs(res.thetaDeg - TRUE_ANGLE_DEG), 1) + "°",
        "Δθ = " + UI.fmt(Math.abs(res.thetaDeg - TRUE_ANGLE_DEG), 1) + "°"
      );

      mKurt.value.textContent = UI.fmt(res.excessKurt, 2);
      mKurt.sub.textContent = UI.pick("高斯参考 = 0.00", "Gaussian = 0.00");

      mSir.value.textContent = res.sirDb >= 40 ? "> 40 dB" : (UI.fmt(res.sirDb, 1) + " dB");
      mSir.sub.textContent = UI.pick("主成分：真实源 " + res.dominantSource, "Dominant: Real S" + res.dominantSource);

      mSpike.value.textContent = UI.fmt(res.spikeRatio, 2) + "×";
      mSpike.sub.textContent = UI.pick("相对高斯峰顶 0.40", "vs Gaussian peak 0.40");

      if (res.sirDb >= 20) {
        icaDiag.className = "lab-note";
        icaDiag.textContent = UI.pick(
          "已锁定单人真实语音（θ ≈ " + UI.fmt(res.thetaDeg, 1) + "°，SIR = " + (res.sirDb >= 40 ? "> 40" : UI.fmt(res.sirDb, 1)) + " dB）：真实人声直方图在零点拔高成瘦削尖刺（高斯峰顶的 " + UI.fmt(res.spikeRatio, 2) + " 倍），超额峰度攀升至 " + UI.fmt(res.excessKurt, 2) + "。",
          "Single real speaker locked (θ ≈ " + UI.fmt(res.thetaDeg, 1) + "°, SIR = " + (res.sirDb >= 40 ? "> 40" : UI.fmt(res.sirDb, 1)) + " dB): the real-speech histogram sharpens to " + UI.fmt(res.spikeRatio, 2) + "× the Gaussian peak with excess kurtosis " + UI.fmt(res.excessKurt, 2) + "."
        );
      } else if (res.sirDb <= 4) {
        icaDiag.className = "lab-note is-b";
        icaDiag.textContent = UI.pick(
          "严重混合态（SIR = " + UI.fmt(res.sirDb, 1) + " dB）：两路真实人声近乎等权叠加，中心极限定理让直方图贴近黑色虚线高斯钟形，超额峰度掉到谷底（" + UI.fmt(res.excessKurt, 2) + "）。把滑块拉向 37° 观察尖塔立起。",
          "Heavy mixture (SIR = " + UI.fmt(res.sirDb, 1) + " dB): equal mixing pushes the histogram toward the dashed Gaussian bell (kurtosis " + UI.fmt(res.excessKurt, 2) + "). Drag θ toward 37° to recover the spike."
        );
      } else {
        icaDiag.className = "lab-note is-warn";
        icaDiag.textContent = UI.pick(
          "部分分离态（SIR = " + UI.fmt(res.sirDb, 1) + " dB，超额峰度 = " + UI.fmt(res.excessKurt, 2) + "）：仍残留另一位真实说话人串扰，继续朝峰度最高点（37.0°）微调。",
          "Partial separation (SIR = " + UI.fmt(res.sirDb, 1) + " dB, kurtosis = " + UI.fmt(res.excessKurt, 2) + "): crosstalk remains. Slide θ toward the kurtosis peak at 37.0°."
        );
      }

      drawHistogramCanvas(histCanvas, res);
      drawKurtosisCanvas(kurtCanvas, res, activeIcaData);
    }

    function renderPanelB() {
      if (!currentBundle) return;
      const ok = state.permMode === "aligned";
      const corr = ok
        ? (state.outCh === 1 ? currentBundle.corrAligned1 : currentBundle.corrAligned2)
        : (state.outCh === 1 ? currentBundle.corrPerm1 : currentBundle.corrPerm2);

      pBTag.className = "lab-tag " + (ok ? "is-ok" : "is-b");
      pBTag.textContent = ok
        ? UI.pick("跨频已对齐 · r_env = " + UI.fmtSigned(corr, 2), "Aligned · r_env = " + UI.fmtSigned(corr, 2))
        : UI.pick("排列错乱 · r_env = " + UI.fmtSigned(corr, 2), "Permuted · r_env = " + UI.fmtSigned(corr, 2));

      permDiag.className = "lab-note " + (ok ? "" : "is-b");
      if (ok) {
        permDiag.textContent = state.sample === "locata_t2"
          ? UI.pick(
              "浏览器现场 2×2 AuxIVA 对齐完成（LOCATA Task 2 真实 4 麦录音）：通道 " + state.outCh + " 低频与高频能量包络同步起伏（r_env = " + UI.fmtSigned(corr, 2) + "）。注意真实混响房间中线性 2×2 AuxIVA 仍会残留少量房间尾音与串扰，这正是第 8 章引出多麦神经分离的动机。",
              "Live browser 2×2 AuxIVA alignment on real LOCATA Task 2 4-ch audio: Channel " + state.outCh + " low/high envelopes co-modulate (r_env = " + UI.fmtSigned(corr, 2) + "). Notice residual room tail in real reverberant capture—motivating neural multi-mic separation."
            )
          : UI.pick(
              "跨频包络对齐生效：通道 " + state.outCh + " 低高频包络同起同落（r_env = " + UI.fmtSigned(corr, 2) + "）。点击下方对比「AuxIVA 分离」与「ArrayDPS 神经分离」，亲耳感受统计盲分离与神经多麦分离在残余串扰抑制上的差距。",
              "Cross-band envelope alignment active: Channel " + state.outCh + " low/high envelopes co-modulate (r_env = " + UI.fmtSigned(corr, 2) + "). Compare classic AuxIVA against official ArrayDPS neural separation in the audio bar above."
            );
      } else {
        permDiag.textContent = UI.pick(
          "跨频排列错乱警报：将真实人声 1.1 kHz 以上高频带互换后，高低频包络失步（r_env = " + UI.fmtSigned(corr, 2) + "）。点击试听「排列错乱 " + state.outCh + "」，可直接听出两位真实说话人高低音拼接造成的怪异串台！",
          "Permutation mismatch alert: swapping real speech above 1.1 kHz breaks low/high envelope sync (r_env = " + UI.fmtSigned(corr, 2) + "). Play Permuted Ch " + state.outCh + " to hear the real-voice chimera artifact."
        );
      }

      drawSubbandBlocksCanvas(blocksCanvas, state.permMode, state.outCh);
      drawEnvelopeSyncCanvas(envCanvas, currentBundle, state.permMode, state.outCh);
    }

    function renderAll() {
      renderPanelA();
      renderPanelB();
      UI.notifyHeight(false);
    }

    async function loadRealSample(sampleId) {
      const seq = ++loadSeq;
      const spec = REAL_SAMPLES[sampleId] || REAL_SAMPLES.arraydps_real;
      state.sample = spec.id;
      syncInputsFromState();
      renderProvenance();

      if (loadedBundles[spec.id]) {
        currentBundle = loadedBundles[spec.id].bundle;
        activeIcaData = currentBundle.icaData;
        loadStatus = "ready";
        loadErrorMsg = "";
        mountAudioTracksForSample(currentBundle.hasNeuralDps);
        player.setTracks(currentBundle.tracks);
        player.selectTrack(state.permMode === "aligned" ? (state.outCh === 1 ? "iva1" : "iva2") : (state.outCh === 1 ? "perm1" : "perm2"));
        syncAllLabels();
        renderStatusBanner();
        renderProvenance();
        renderAll();
        return;
      }

      loadStatus = "loading";
      loadErrorMsg = "";
      renderStatusBanner();

      if (typeof DSP.loadRealMultiChannelWav !== "function") {
        loadStatus = "error";
        loadErrorMsg = "LabDSP.loadRealMultiChannelWav is unavailable.";
        renderStatusBanner();
        return;
      }

      try {
        if (!manifestBundle && typeof DSP.loadRealAudioBundle === "function") {
          try {
            manifestBundle = await DSP.loadRealAudioBundle(REAL_MANIFEST_URL, { labId: LAB_ID });
          } catch (_) {
            manifestBundle = null;
          }
        }

        let bundle = null;
        let numChannels = 1;
        let sampleRate = SR;
        let primaryUrl = "";

        if (spec.id === "arraydps_real") {
          primaryUrl = spec.files.mix;
          const res = await Promise.all([
            DSP.loadRealMultiChannelWav(spec.files.mix, SR),
            DSP.loadRealMultiChannelWav(spec.files.iva1, SR),
            DSP.loadRealMultiChannelWav(spec.files.iva2, SR),
            DSP.loadRealMultiChannelWav(spec.files.dps1, SR),
            DSP.loadRealMultiChannelWav(spec.files.dps2, SR)
          ]);
          if (seq !== loadSeq) return;
          numChannels = res[0].numChannels;
          sampleRate = res[0].sampleRate;
          bundle = buildRealSeparationBundle({
            mix: res[0].channels[0],
            iva1: res[1].channels[0],
            iva2: res[2].channels[0],
            dps1: res[3].channels[0],
            dps2: res[4].channels[0]
          });
        } else {
          primaryUrl = spec.files.array;
          const arrWav = await DSP.loadRealMultiChannelWav(spec.files.array, SR);
          if (seq !== loadSeq) return;
          numChannels = arrWav.numChannels;
          sampleRate = arrWav.sampleRate;
          const chA = arrWav.channels[0];
          const chB = arrWav.channels[arrWav.numChannels > 3 ? 3 : (arrWav.numChannels > 1 ? 1 : 0)];
          const maxN = Math.min(chA.length, Math.round(MAX_REAL_SEC * SR));
          const sepOut = runBrowserAuxIVA2ch(chA.subarray(0, maxN), chB.subarray(0, maxN), 14);
          bundle = buildRealSeparationBundle({
            mix: chA.subarray(0, maxN),
            iva1: sepOut.s1,
            iva2: sepOut.s2
          });
        }

        loadedBundles[spec.id] = {
          bundle: bundle,
          numChannels: numChannels,
          sampleRate: sampleRate,
          manifestEntry: findManifestMeta(manifestBundle, primaryUrl)
        };
        currentBundle = bundle;
        activeIcaData = bundle.icaData;
        loadStatus = "ready";
        loadErrorMsg = "";

        mountAudioTracksForSample(bundle.hasNeuralDps);
        player.setTracks(bundle.tracks);
        player.selectTrack(state.permMode === "aligned" ? (state.outCh === 1 ? "iva1" : "iva2") : (state.outCh === 1 ? "perm1" : "perm2"));
        syncAllLabels();
        renderStatusBanner();
        renderProvenance();
        renderAll();
      } catch (err) {
        if (seq !== loadSeq) return;
        loadStatus = "error";
        loadErrorMsg = err && err.message ? String(err.message) : String(err);
        currentBundle = null;
        renderStatusBanner();
      }
    }

    thetaInput.addEventListener("input", function () {
      state.theta = Number(thetaInput.value);
      activePreset = detectPreset(state);
      syncInputsFromState();
      UI.writeParams(state, PARAM_SCHEMA);
      renderPanelA();
    });

    let resizeTimer = null;
    root.addEventListener("resize", function () {
      if (resizeTimer) clearTimeout(resizeTimer);
      resizeTimer = setTimeout(renderAll, 60);
    });

    syncAllLabels();
    renderProvenance();
    loadRealSample(state.sample);

    return {
      id: LAB_ID,
      getState: function () { return Object.assign({}, state); },
      loadSample: function (sid) { return loadRealSample(sid); },
      destroy: function () {
        if (player && typeof player.dispose === "function") player.dispose();
      }
    };
  }

  function autoMount() {
    if (typeof document === "undefined") return;
    const el = document.getElementById("lab-root");
    if (!el || el.dataset.maspMounted === "1") return;
    if (el.dataset.labId && el.dataset.labId !== LAB_ID) return;
    el.dataset.maspMounted = "1";
    initSeparationLab(el, {});
  }

  if (typeof document !== "undefined") {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", autoMount);
    } else {
      autoMount();
    }
  }

  root.MaspLabs = root.MaspLabs || {};
  root.MaspLabs.separation = initSeparationLab;
  root.MaspLabInit = initSeparationLab;
  root.SeparationLabCore = {
    evaluateIcaRotation: evaluateIcaRotation,
    buildIcaDatasetFromRealSources: buildIcaDatasetFromRealSources,
    runBrowserAuxIVA2ch: runBrowserAuxIVA2ch,
    buildRealSeparationBundle: buildRealSeparationBundle,
    REAL_SAMPLES: REAL_SAMPLES,
    PRESETS: PRESETS,
    PARAM_SCHEMA: PARAM_SCHEMA,
    TRUE_ANGLE_DEG: TRUE_ANGLE_DEG
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      init: initSeparationLab,
      MaspLabInit: initSeparationLab,
      evaluateIcaRotation: evaluateIcaRotation,
      buildIcaDatasetFromRealSources: buildIcaDatasetFromRealSources,
      runBrowserAuxIVA2ch: runBrowserAuxIVA2ch,
      buildRealSeparationBundle: buildRealSeparationBundle,
      REAL_SAMPLES: REAL_SAMPLES,
      PRESETS: PRESETS,
      PARAM_SCHEMA: PARAM_SCHEMA
    };
  }
})(typeof window !== "undefined" ? window : globalThis);
