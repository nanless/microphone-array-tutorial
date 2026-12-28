/* P0 Interactive Lab: DOA Estimation & Spatial Spectrum Sandbox.
 * Compares GCC-PHAT, Bartlett/SRP, and MUSIC alongside covariance eigenvalues
 * on a uniform linear array with interactive 2D soundfield dragging.
 */
(function (root) {
  "use strict";

  const DSP = root.LabDSP;
  const UI = root.LabUI;

  const LAB_ID = "doa";
  const SR = 16000;
  const F0 = 3000.0; // Narrowband frequency for Bartlett / MUSIC (d/lambda = 0.394 < 0.5)
  const SPACING_M = 0.045; // 4.5 cm inter-mic spacing (zero grating lobes across [-80, 80] deg)
  const SNAPSHOTS = 200;
  const ANGLE_MIN = -80;
  const ANGLE_MAX = 80;
  const ANGLE_STEP = 0.5;

  const PARAM_SCHEMA = {
    theta1: { type: "number", default: -25, min: -80, max: 80 },
    s2On: { type: "boolean", default: false },
    theta2: { type: "number", default: 28, min: -80, max: 80 },
    coherent: { type: "boolean", default: false },
    snr: { type: "number", default: 18, min: -10, max: 30 },
    m: { type: "number", default: 6, min: 2, max: 8, integer: true },
    kHat: { type: "number", default: 1, min: 1, max: 4, integer: true },
    f0: { type: "number", default: 3000, min: 1000, max: 6000, integer: true },
    dCm: { type: "number", default: 4.5, min: 2.0, max: 12.0 }
  };

  const PRESETS = [
    {
      id: "single",
      labelZh: "单源精确定位",
      labelEn: "Single-Source Precision",
      values: { theta1: -25, s2On: false, theta2: 28, coherent: false, snr: 18, m: 6, kHat: 1, f0: 3000, dCm: 4.5 }
    },
    {
      id: "superres",
      labelZh: "近距双源超分辨",
      labelEn: "Close-Pair Super-Resolution",
      values: { theta1: -8, s2On: true, theta2: 8, coherent: false, snr: 20, m: 6, kHat: 2, f0: 3000, dCm: 4.5 }
    },
    {
      id: "coherent",
      labelZh: "相干反射致 MUSIC 坍缩",
      labelEn: "Coherent Reflection Collapse",
      values: { theta1: -24, s2On: true, theta2: 32, coherent: true, snr: 20, m: 6, kHat: 2, f0: 3000, dCm: 4.5 }
    },
    {
      id: "wrongk",
      labelZh: "错估源数 K",
      labelEn: "Mismatched Source Count K",
      values: { theta1: -28, s2On: true, theta2: 24, coherent: false, snr: 18, m: 6, kHat: 1, f0: 3000, dCm: 4.5 }
    },
    {
      id: "aliasing",
      labelZh: "空间混叠栅瓣警报：d > λ/2",
      labelEn: "Spatial Aliasing Grating Lobes (d > λ/2)",
      values: { theta1: -25, s2On: false, theta2: 28, coherent: false, snr: 20, m: 6, kHat: 1, f0: 4500, dCm: 9.0 }
    }
  ];

  // Prebuild angle scan grid (-80..80 in 0.5 deg steps = 321 points)
  const SCAN_DEGREES = [];
  const SCAN_RAD = [];
  for (let d = ANGLE_MIN; d <= ANGLE_MAX + 1e-9; d += ANGLE_STEP) {
    SCAN_DEGREES.push(d);
    SCAN_RAD.push((d * Math.PI) / 180);
  }

  // Pre-synthesize two distinct broadband speech-like dry waveforms (cached once)
  const DRY_GCC_LEN = 4096; // 0.256 s for fast real-time GCC-PHAT
  const DRY_AUDIO_SEC = 2.4;
  const DRY_S1_AUDIO = DSP.synthesizeSpeechLike(SR, DRY_AUDIO_SEC, {
    seed: 101,
    f0Base: 138,
    syllableRate: 3.1,
    formants: [[520, 80, 0.58], [1420, 115, 0.34], [2580, 175, 0.22]]
  });
  const DRY_S2_AUDIO = DSP.synthesizeSpeechLike(SR, DRY_AUDIO_SEC, {
    seed: 211,
    f0Base: 225,
    syllableRate: 4.3,
    formants: [[710, 95, 0.52], [1880, 130, 0.36], [3020, 210, 0.24]]
  });
  // Broadband speech-envelope signals (active across 200-5500 Hz) for crisp GCC-PHAT TDOA estimation
  function buildBroadbandSpeechBurst(seed, drySpeech) {
    const out = new Float64Array(DRY_GCC_LEN);
    const rng = DSP.mulberry32(seed);
    let lp = 0;
    for (let i = 0; i < DRY_GCC_LEN; i++) {
      const env = 0.35 + 0.65 * Math.min(1, Math.abs(drySpeech[i]) * 2.5);
      const w = DSP.randn(rng);
      lp = 0.52 * lp + 0.48 * w;
      out[i] = 0.65 * drySpeech[i] + 0.35 * env * lp;
    }
    return out;
  }
  const DRY_S1_GCC = buildBroadbandSpeechBurst(5101, DRY_S1_AUDIO.subarray(800, 800 + DRY_GCC_LEN));
  const DRY_S2_GCC = buildBroadbandSpeechBurst(6211, DRY_S2_AUDIO.subarray(1200, 1200 + DRY_GCC_LEN));

  /* ---------- Core DOA Mathematical Computation ---------- */
  function computeMdlSourceCount(eigenvaluesDesc, snapshots) {
    const M = eigenvaluesDesc.length;
    const logs = new Float64Array(M);
    for (let i = 0; i < M; i++) {
      logs[i] = Math.log(Math.max(eigenvaluesDesc[i], 1e-18));
    }
    let bestK = 0;
    let bestScore = Infinity;
    for (let k = 0; k < M; k++) {
      const tailLen = M - k;
      const head = logs[k];
      let expSum = 0;
      let logSum = 0;
      for (let i = k; i < M; i++) {
        const s = logs[i] - head;
        expSum += Math.exp(s);
        logSum += s;
      }
      const amLog = Math.log(expSum / tailLen);
      const gmLog = logSum / tailLen;
      const gap = Math.max(0, amLog - gmLog);
      const score = snapshots * tailLen * gap + 0.5 * k * (2 * M - k) * Math.log(snapshots);
      if (score < bestScore) {
        bestScore = score;
        bestK = k;
      }
    }
    return bestK;
  }

  function findPeaks(xs, ys, maxCount, minSepDeg, promDb) {
    const cands = [];
    const n = xs.length;
    for (let i = 1; i < n - 1; i++) {
      if (ys[i] >= ys[i - 1] && ys[i] >= ys[i + 1] && (ys[i] > ys[i - 1] || ys[i] > ys[i + 1])) {
        cands.push({ idx: i, x: xs[i], y: ys[i] });
      }
    }
    if (!cands.length) {
      let bestI = 0;
      for (let i = 1; i < n; i++) if (ys[i] > ys[bestI]) bestI = i;
      return [{ x: xs[bestI], y: ys[bestI] }];
    }
    cands.sort(function (a, b) { return b.y - a.y; });
    const topVal = cands[0].y;
    const picked = [];
    for (let i = 0; i < cands.length && picked.length < maxCount; i++) {
      const cand = cands[i];
      if (picked.length > 0 && promDb !== undefined && (topVal - cand.y) > promDb) continue;
      let tooClose = false;
      for (let j = 0; j < picked.length; j++) {
        if (Math.abs(cand.x - picked[j].x) < minSepDeg) {
          tooClose = true;
          break;
        }
      }
      if (!tooClose) {
        // Parabolic refinement around peak
        const k = cand.idx;
        let xRef = cand.x;
        if (k > 0 && k < n - 1) {
          const denom = ys[k - 1] - 2 * ys[k] + ys[k + 1];
          if (Math.abs(denom) > 1e-12) {
            const delta = UI.clamp(0.5 * (ys[k - 1] - ys[k + 1]) / denom, -0.5, 0.5);
            xRef = cand.x + delta * ANGLE_STEP;
          }
        }
        picked.push({ x: xRef, y: cand.y });
      }
    }
    return picked;
  }

  function computeGccPhatOuterPair(state, positions) {
    const M = state.m;
    const baseline = positions[M - 1].x - positions[0].x;
    const maxTau = baseline / DSP.SPEED_OF_SOUND;
    const N = DRY_GCC_LEN;

    const az1 = (state.theta1 * Math.PI) / 180;
    const delays1 = DSP.planeWaveDelays(positions, az1, { refIndex: 0 });
    const d1_0 = 0;
    const d1_end = delays1[M - 1] * SR;

    const x0 = new Float64Array(N);
    const xEnd = new Float64Array(N);

    // Shift signals by positive offset so negative delays stay inside buffer
    const baseShift = 18;
    const s1_m0 = DSP.fractionalDelay(DRY_S1_GCC, baseShift + d1_0);
    const s1_me = DSP.fractionalDelay(DRY_S1_GCC, baseShift + d1_end);
    for (let i = 0; i < N; i++) {
      x0[i] = s1_m0[i];
      xEnd[i] = s1_me[i];
    }

    if (state.s2On) {
      const az2 = (state.theta2 * Math.PI) / 180;
      const delays2 = DSP.planeWaveDelays(positions, az2, { refIndex: 0 });
      const d2_end = delays2[M - 1] * SR;
      if (state.coherent) {
        // Coherent mirror reflection: slightly delayed (6.5 ms) attenuated copy of source 1
        const reflDelaySamples = 0.0065 * SR;
        const reflGain = 0.85;
        const r_m0 = DSP.fractionalDelay(DRY_S1_GCC, baseShift + reflDelaySamples);
        const r_me = DSP.fractionalDelay(DRY_S1_GCC, baseShift + reflDelaySamples + d2_end);
        for (let i = 0; i < N; i++) {
          x0[i] += reflGain * r_m0[i];
          xEnd[i] += reflGain * r_me[i];
        }
      } else {
        const s2_m0 = DSP.fractionalDelay(DRY_S2_GCC, baseShift);
        const s2_me = DSP.fractionalDelay(DRY_S2_GCC, baseShift + d2_end);
        for (let i = 0; i < N; i++) {
          x0[i] += 0.85 * s2_m0[i];
          xEnd[i] += 0.85 * s2_me[i];
        }
      }
    }

    // Add spatially uncorrelated white Gaussian noise matching SNR relative to S1
    const s1Rms = DSP.rms(s1_m0);
    const noiseStd = s1Rms * Math.pow(10, -state.snr / 20);
    const rng = DSP.mulberry32(9103);
    for (let i = 0; i < N; i++) {
      x0[i] += noiseStd * DSP.randn(rng);
      xEnd[i] += noiseStd * DSP.randn(rng);
    }

    // FFT-based GCC-PHAT with 4x frequency-domain zero padding for smooth sub-sample lag curve
    const nfft = 8192;
    const interp = 4;
    const nfftInterp = nfft * interp;
    const X0 = DSP.rfft(x0, nfft);
    const XE = DSP.rfft(xEnd, nfft);

    const G_re = new Float64Array(nfftInterp);
    const G_im = new Float64Array(nfftInterp);
    let maxMag = 0;
    const mags = new Float64Array(nfft);
    const cRe = new Float64Array(nfft);
    const cIm = new Float64Array(nfft);
    for (let k = 0; k < nfft; k++) {
      const re = X0.re[k] * XE.re[k] + X0.im[k] * XE.im[k];
      const im = X0.im[k] * XE.re[k] - X0.re[k] * XE.im[k];
      const m = Math.hypot(re, im);
      cRe[k] = re;
      cIm[k] = im;
      mags[k] = m;
      if (m > maxMag) maxMag = m;
    }
    const floor = Math.max(0.015 * maxMag, 1e-18);
    // Band-limit regularized PHAT weighting to speech band (200 Hz .. 5600 Hz)
    const half = nfft >> 1;
    for (let k = 0; k <= half; k++) {
      const freq = (k * SR) / nfft;
      if (freq < 200 || freq > 5600) continue;
      const d = mags[k] + floor;
      const pr = cRe[k] / d;
      const pi = cIm[k] / d;
      G_re[k] = pr;
      G_im[k] = pi;
      if (k > 0 && k < half) {
        G_re[nfftInterp - k] = pr;
        G_im[nfftInterp - k] = -pi;
      }
    }

    DSP.fftInPlace(G_re, G_im, true);

    // Map scan angles theta -> lag tau = (baseline * sin(theta)) / c -> sample index in G_re
    const srInterp = SR * interp;
    const curve = new Float64Array(SCAN_DEGREES.length);
    let peakVal = -Infinity;
    for (let i = 0; i < SCAN_DEGREES.length; i++) {
      const tau = (baseline * Math.sin(SCAN_RAD[i])) / DSP.SPEED_OF_SOUND;
      const lagIdx = tau * srInterp;
      const i0 = Math.floor(lagIdx);
      const frac = lagIdx - i0;
      const idx0 = ((i0 % nfftInterp) + nfftInterp) % nfftInterp;
      const idx1 = (idx0 + 1) % nfftInterp;
      const val = G_re[idx0] * (1 - frac) + G_re[idx1] * frac;
      curve[i] = val;
      if (val > peakVal) peakVal = val;
    }
    // Normalize peak to 1.0 for clean reading, preserving negative sidelobes
    const scale = peakVal > 1e-9 ? 1.0 / peakVal : 1.0;
    for (let i = 0; i < curve.length; i++) curve[i] *= scale;

    const peaks = findPeaks(SCAN_DEGREES, curve, state.s2On ? 2 : 1, 7, 0.55);
    return {
      curve: curve,
      peaks: peaks,
      baseline: baseline,
      maxTauMs: maxTau * 1000
    };
  }

  function computeNarrowbandSubspace(state, positions) {
    const M = state.m;
    const f0 = Number.isFinite(state.f0) ? state.f0 : F0;
    const spacingM = Number.isFinite(state.dCm) ? (state.dCm / 100.0) : SPACING_M;
    const az1 = (state.theta1 * Math.PI) / 180;
    const a1 = DSP.steeringVector(positions, f0, az1, { refIndex: 0 });
    const az2 = (state.theta2 * Math.PI) / 180;
    const a2 = state.s2On ? DSP.steeringVector(positions, f0, az2, { refIndex: 0 }) : null;

    const noiseVar = Math.pow(10, -state.snr / 10);
    const noiseStd = Math.sqrt(noiseVar * 0.5);
    const rng = DSP.mulberry32(4049);

    const R_re = new Float64Array(M * M);
    const R_im = new Float64Array(M * M);
    const xRe = new Float64Array(M);
    const xIm = new Float64Array(M);

    const reflGain = 0.88;
    const reflCos = Math.cos(Math.PI / 3);
    const reflSin = Math.sin(Math.PI / 3);
    const s2Amp = 0.85;

    for (let t = 0; t < SNAPSHOTS; t++) {
      const s1Re = DSP.randn(rng) * Math.SQRT1_2;
      const s1Im = DSP.randn(rng) * Math.SQRT1_2;
      let s2Re = 0;
      let s2Im = 0;
      if (state.s2On) {
        if (state.coherent) {
          s2Re = reflGain * (s1Re * reflCos - s1Im * reflSin);
          s2Im = reflGain * (s1Re * reflSin + s1Im * reflCos);
        } else {
          s2Re = s2Amp * DSP.randn(rng) * Math.SQRT1_2;
          s2Im = s2Amp * DSP.randn(rng) * Math.SQRT1_2;
        }
      }
      for (let m = 0; m < M; m++) {
        let re = a1.re[m] * s1Re - a1.im[m] * s1Im + noiseStd * DSP.randn(rng);
        let im = a1.re[m] * s1Im + a1.im[m] * s1Re + noiseStd * DSP.randn(rng);
        if (a2) {
          re += a2.re[m] * s2Re - a2.im[m] * s2Im;
          im += a2.re[m] * s2Im + a2.im[m] * s2Re;
        }
        xRe[m] = re;
        xIm[m] = im;
      }
      for (let i = 0; i < M; i++) {
        for (let j = 0; j < M; j++) {
          R_re[i * M + j] += xRe[i] * xRe[j] + xIm[i] * xIm[j];
          R_im[i * M + j] += xIm[i] * xRe[j] - xRe[i] * xIm[j];
        }
      }
    }
    const invN = 1.0 / SNAPSHOTS;
    for (let idx = 0; idx < M * M; idx++) {
      R_re[idx] *= invN;
      R_im[idx] *= invN;
    }

    const eig = DSP.hermitianEigen(R_re, R_im, M);
    const kEff = Math.min(state.kHat, M - 1);
    const mdlK = computeMdlSourceCount(eig.values, SNAPSHOTS);

    // Precompute noise subspace projection P_n = U_n U_n^H
    const Pn_re = new Float64Array(M * M);
    const Pn_im = new Float64Array(M * M);
    for (let i = 0; i < M; i++) {
      for (let j = 0; j < M; j++) {
        let re = 0;
        let im = 0;
        for (let c = kEff; c < M; c++) {
          const uiRe = eig.vecRe[i * M + c];
          const uiIm = eig.vecIm[i * M + c];
          const ujRe = eig.vecRe[j * M + c];
          const ujIm = eig.vecIm[j * M + c];
          re += uiRe * ujRe + uiIm * ujIm;
          im += uiIm * ujRe - uiRe * ujIm;
        }
        Pn_re[i * M + j] = re;
        Pn_im[i * M + j] = im;
      }
    }

    const nAng = SCAN_DEGREES.length;
    const bartlettRaw = new Float64Array(nAng);
    const musicRaw = new Float64Array(nAng);
    let maxBart = 1e-15;
    let maxMusic = 1e-15;

    for (let idx = 0; idx < nAng; idx++) {
      const sv = DSP.steeringVector(positions, f0, SCAN_RAD[idx], { refIndex: 0 });
      const ar = sv.re;
      const ai = sv.im;

      // Bartlett: a^H R a
      let bSum = 0;
      let mDen = 0;
      for (let i = 0; i < M; i++) {
        let rRe = 0;
        let rIm = 0;
        let pRe = 0;
        let pIm = 0;
        for (let j = 0; j < M; j++) {
          const k = i * M + j;
          rRe += R_re[k] * ar[j] - R_im[k] * ai[j];
          rIm += R_re[k] * ai[j] + R_im[k] * ar[j];
          pRe += Pn_re[k] * ar[j] - Pn_im[k] * ai[j];
          pIm += Pn_re[k] * ai[j] + Pn_im[k] * ar[j];
        }
        bSum += ar[i] * rRe + ai[i] * rIm;
        mDen += ar[i] * pRe + ai[i] * pIm;
      }
      const bVal = Math.max(bSum / (M * M), 1e-15);
      const mVal = 1.0 / Math.max(mDen / M, 1e-12);
      bartlettRaw[idx] = bVal;
      musicRaw[idx] = mVal;
      if (bVal > maxBart) maxBart = bVal;
      if (mVal > maxMusic) maxMusic = mVal;
    }

    const bartlettDb = new Float64Array(nAng);
    const musicDb = new Float64Array(nAng);
    let musicMinDb = Infinity;
    let musicMaxDb = -Infinity;
    for (let i = 0; i < nAng; i++) {
      bartlettDb[i] = Math.max(-35, 10 * Math.log10(bartlettRaw[i] / maxBart));
      const absMusicDb = UI.clamp(10 * Math.log10(musicRaw[i]), 0, 40);
      musicDb[i] = absMusicDb;
      if (absMusicDb < musicMinDb) musicMinDb = absMusicDb;
      if (absMusicDb > musicMaxDb) musicMaxDb = absMusicDb;
    }

    const lambda = DSP.SPEED_OF_SOUND / f0;
    const dOverLambda = spacingM / lambda;
    const gratingLobes = [];
    if (dOverLambda > 0.5) {
      const srcAngles = state.s2On ? [state.theta1, state.theta2] : [state.theta1];
      for (let si = 0; si < srcAngles.length; si++) {
        const sVal = Math.sin((srcAngles[si] * Math.PI) / 180);
        for (let k = -4; k <= 4; k++) {
          if (k === 0) continue;
          const glSin = sVal + (k * lambda) / spacingM;
          if (glSin >= -0.985 && glSin <= 0.985) {
            const glDeg = (Math.asin(glSin) * 180) / Math.PI;
            if (glDeg >= ANGLE_MIN && glDeg <= ANGLE_MAX) {
              gratingLobes.push(glDeg);
            }
          }
        }
      }
    }

    const peakCap = (state.s2On ? 2 : 1) + gratingLobes.length;
    const bartPeaks = findPeaks(SCAN_DEGREES, bartlettDb, peakCap, 6, 12);
    const musicPeaks = findPeaks(SCAN_DEGREES, musicDb, Math.max(kEff, peakCap), 5, 18);

    const rayleighDeg = (0.89 * lambda / (M * spacingM)) * (180 / Math.PI);

    return {
      eigenvalues: eig.values,
      noiseVar: noiseVar,
      kEff: kEff,
      mdlK: mdlK,
      bartlettDb: bartlettDb,
      musicDb: musicDb,
      musicSpanDb: musicMaxDb - musicMinDb,
      bartPeaks: bartPeaks,
      musicPeaks: musicPeaks,
      rayleighDeg: rayleighDeg,
      f0: f0,
      spacingM: spacingM,
      lambda: lambda,
      dOverLambda: dOverLambda,
      gratingLobes: gratingLobes
    };
  }

  function evaluateErrors(peaks, state) {
    const trueAngles = state.s2On ? [state.theta1, state.theta2] : [state.theta1];
    if (!peaks.length) {
      return { primary: NaN, secondary: NaN, resolved: false, summaryZh: "无显著峰", summaryEn: "No peak" };
    }
    if (trueAngles.length === 1) {
      const err = Math.abs(peaks[0].x - trueAngles[0]);
      return {
        primary: peaks[0].x,
        err1: err,
        resolved: true,
        summaryZh: UI.fmtSigned(peaks[0].x, 1) + "°（误差 " + UI.fmt(err, 1) + "°）",
        summaryEn: UI.fmtSigned(peaks[0].x, 1) + "° (err " + UI.fmt(err, 1) + "°)"
      };
    }
    if (peaks.length < 2) {
      const eA = Math.abs(peaks[0].x - trueAngles[0]);
      const eB = Math.abs(peaks[0].x - trueAngles[1]);
      return {
        primary: peaks[0].x,
        err1: Math.min(eA, eB),
        resolved: false,
        summaryZh: "仅检出 1 峰：" + UI.fmtSigned(peaks[0].x, 1) + "°（未分辨）",
        summaryEn: "1 peak: " + UI.fmtSigned(peaks[0].x, 1) + "° (merged)"
      };
    }
    // Pair top-2 peaks to [theta1, theta2] with minimum total angular error
    const p0 = peaks[0].x;
    const p1 = peaks[1].x;
    const directCost = Math.abs(p0 - trueAngles[0]) + Math.abs(p1 - trueAngles[1]);
    const swapCost = Math.abs(p1 - trueAngles[0]) + Math.abs(p0 - trueAngles[1]);
    const est1 = directCost <= swapCost ? p0 : p1;
    const est2 = directCost <= swapCost ? p1 : p0;
    const err1 = Math.abs(est1 - trueAngles[0]);
    const err2 = Math.abs(est2 - trueAngles[1]);
    const maxErr = Math.max(err1, err2);
    return {
      primary: est1,
      secondary: est2,
      err1: err1,
      err2: err2,
      maxErr: maxErr,
      resolved: true,
      summaryZh: UI.fmtSigned(est1, 1) + "° / " + UI.fmtSigned(est2, 1) + "°（最大误差 " + UI.fmt(maxErr, 1) + "°）",
      summaryEn: UI.fmtSigned(est1, 1) + "° / " + UI.fmtSigned(est2, 1) + "° (max err " + UI.fmt(maxErr, 1) + "°)"
    };
  }

  /* ---------- Synthesize playable audio tracks for the current DOA scene ---------- */
  function buildSceneAudioTracks(state, positions, steerDeg) {
    const M = state.m;
    const N = DRY_S1_AUDIO.length;
    const az1 = (state.theta1 * Math.PI) / 180;
    const delays1 = DSP.planeWaveDelays(positions, az1, { refIndex: 0 });
    const az2 = (state.theta2 * Math.PI) / 180;
    const delays2 = state.s2On ? DSP.planeWaveDelays(positions, az2, { refIndex: 0 }) : null;

    const baseShift = 20;
    const channels = [];
    const s1Rms = DSP.rms(DRY_S1_AUDIO);
    const noiseStd = s1Rms * Math.pow(10, -state.snr / 20);
    const rng = DSP.mulberry32(7331);

    for (let m = 0; m < M; m++) {
      const sig = DSP.fractionalDelay(DRY_S1_AUDIO, baseShift + delays1[m] * SR, 6);
      if (state.s2On) {
        if (state.coherent) {
          const refl = DSP.fractionalDelay(DRY_S1_AUDIO, baseShift + 0.0065 * SR + delays2[m] * SR, 6);
          for (let i = 0; i < N; i++) sig[i] += 0.85 * refl[i];
        } else {
          const s2 = DSP.fractionalDelay(DRY_S2_AUDIO, baseShift + delays2[m] * SR, 6);
          for (let i = 0; i < N; i++) sig[i] += 0.85 * s2[i];
        }
      }
      for (let i = 0; i < N; i++) sig[i] += noiseStd * DSP.randn(rng);
      channels.push(sig);
    }

    // Delay-and-sum steered toward estimated DOA
    const steerRad = (steerDeg * Math.PI) / 180;
    const steerDelays = DSP.planeWaveDelays(positions, steerRad, { refIndex: 0 });
    let maxDelay = -Infinity;
    for (let m = 0; m < M; m++) if (steerDelays[m] > maxDelay) maxDelay = steerDelays[m];
    const dsb = new Float64Array(N);
    for (let m = 0; m < M; m++) {
      const compSamples = (maxDelay - steerDelays[m]) * SR;
      const aligned = DSP.fractionalDelay(channels[m], compSamples, 6);
      for (let i = 0; i < N; i++) dsb[i] += aligned[i] / M;
    }

    // Shared gain across all tracks so volume comparison stays honest
    let peak = 0;
    for (let i = 0; i < N; i++) {
      const a0 = Math.abs(channels[0][i]);
      const aE = Math.abs(channels[M - 1][i]);
      const aD = Math.abs(dsb[i]);
      if (a0 > peak) peak = a0;
      if (aE > peak) peak = aE;
      if (aD > peak) peak = aD;
    }
    const g = peak > 1e-9 ? 0.82 / peak : 1.0;
    const m1Out = new Float32Array(N);
    const mEndOut = new Float32Array(N);
    const dsbOut = new Float32Array(N);
    for (let i = 0; i < N; i++) {
      m1Out[i] = channels[0][i] * g;
      mEndOut[i] = channels[M - 1][i] * g;
      dsbOut[i] = dsb[i] * g;
    }

    return [
      { id: "m1", channels: [m1Out], sampleRate: SR },
      { id: "dsb", channels: [dsbOut], sampleRate: SR },
      { id: "stereo", channels: [m1Out, mEndOut], sampleRate: SR }
    ];
  }

  /* ---------- Interactive 2D Top-Down Soundfield Canvas ---------- */
  function drawSoundfield(canvas, state, result, dragState) {
    const info = UI.setupCanvas(canvas, 290);
    const ctx = info.ctx;
    const w = info.w;
    const h = info.h;
    const C = UI.COLORS;

    const cx = w * 0.5;
    const cy = h - 42;
    const maxR = Math.min(w * 0.44, h - 68);

    // Subtle paper fill
    ctx.fillStyle = C.white;
    ctx.fillRect(0, 0, w, h);

    // Angular sector grid (-80..80)
    const rings = [0.35, 0.68, 1.0];
    ctx.strokeStyle = C.grid;
    ctx.lineWidth = 1;
    for (let i = 0; i < rings.length; i++) {
      ctx.beginPath();
      ctx.arc(cx, cy, maxR * rings[i], Math.PI, Math.PI * 2);
      ctx.stroke();
    }

    const spokeDegs = [-80, -60, -40, -20, 0, 20, 40, 60, 80];
    ctx.font = "10.5px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    for (let i = 0; i < spokeDegs.length; i++) {
      const deg = spokeDegs[i];
      const rad = (deg * Math.PI) / 180;
      const sx = Math.sin(rad);
      const cyDir = -Math.cos(rad);
      ctx.strokeStyle = deg === 0 ? "#C9C2B4" : C.grid;
      ctx.lineWidth = deg === 0 ? 1.3 : 1;
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.lineTo(cx + maxR * sx, cy + maxR * cyDir);
      ctx.stroke();

      const lblR = maxR + 15;
      ctx.fillStyle = deg === 0 ? C.ink : C.muted;
      ctx.fillText((deg > 0 ? "+" : "") + deg + "°", cx + lblR * sx, cy + lblR * cyDir);
    }

    // Coherent mirror reflector wall visual cue
    if (state.s2On && state.coherent) {
      const r2 = (state.theta2 * Math.PI) / 180;
      const wx = cx + maxR * 0.94 * Math.sin(r2);
      const wy = cy - maxR * 0.94 * Math.cos(r2);
      const tx = Math.cos(r2) * 24;
      const ty = Math.sin(r2) * 24;
      ctx.save();
      ctx.strokeStyle = C.amber;
      ctx.lineWidth = 3.5;
      ctx.beginPath();
      ctx.moveTo(wx - tx, wy - ty);
      ctx.lineTo(wx + tx, wy + ty);
      ctx.stroke();
      ctx.restore();
    }

    // Estimated MUSIC DOA rays (teal dashed)
    const mPeaks = result.sub.musicPeaks;
    for (let i = 0; i < mPeaks.length; i++) {
      const rad = (mPeaks[i].x * Math.PI) / 180;
      ctx.save();
      ctx.strokeStyle = C.green;
      ctx.lineWidth = 1.8;
      ctx.setLineDash([5, 4]);
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.lineTo(cx + maxR * 0.98 * Math.sin(rad), cy - maxR * 0.98 * Math.cos(rad));
      ctx.stroke();
      ctx.restore();
    }

    // Source rays & draggable tokens
    const handles = [];
    const srcList = [
      { id: "s1", deg: state.theta1, color: C.blue, tag: "S1", rFrac: 0.78 }
    ];
    if (state.s2On) {
      srcList.push({
        id: "s2",
        deg: state.theta2,
        color: state.coherent ? C.amber : C.red,
        tag: state.coherent ? UI.pick("反射", "Refl") : "S2",
        rFrac: 0.78
      });
    }

    for (let i = 0; i < srcList.length; i++) {
      const s = srcList[i];
      const rad = (s.deg * Math.PI) / 180;
      const sx = cx + maxR * s.rFrac * Math.sin(rad);
      const sy = cy - maxR * s.rFrac * Math.cos(rad);
      handles.push({ id: s.id, x: sx, y: sy, r: 16 });

      // Propagating wavefront arcs
      ctx.save();
      ctx.strokeStyle = s.color;
      ctx.globalAlpha = 0.28;
      ctx.lineWidth = 1.4;
      const toArr = Math.atan2(cy - sy, cx - sx);
      for (let k = 1; k <= 3; k++) {
        ctx.beginPath();
        ctx.arc(sx, sy, 14 + k * 14, toArr - 0.55, toArr + 0.55);
        ctx.stroke();
      }
      ctx.restore();

      // Solid ray from source to array center
      ctx.save();
      ctx.strokeStyle = s.color;
      ctx.lineWidth = 2;
      if (s.id === "s2" && state.coherent) ctx.setLineDash([4, 3]);
      ctx.beginPath();
      ctx.moveTo(sx, sy);
      ctx.lineTo(cx, cy);
      ctx.stroke();
      ctx.restore();

      // Token circle
      const isHot = dragState.active === s.id;
      ctx.save();
      ctx.beginPath();
      ctx.arc(sx, sy, isHot ? 14.5 : 12.5, 0, Math.PI * 2);
      ctx.fillStyle = s.color;
      ctx.fill();
      ctx.lineWidth = isHot ? 3 : 2;
      ctx.strokeStyle = C.white;
      ctx.stroke();

      ctx.fillStyle = C.white;
      ctx.font = "700 10.5px ui-monospace, SFMono-Regular, Menlo, monospace";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(s.tag, sx, sy + 0.5);

      // Angle readout pill next to handle
      const pillTxt = UI.fmtSigned(s.deg, 1) + "°";
      ctx.font = "700 10px ui-monospace, SFMono-Regular, Menlo, monospace";
      const tw = ctx.measureText(pillTxt).width + 8;
      const py = sy - 22;
      ctx.fillStyle = "rgba(255,255,255,0.92)";
      ctx.strokeStyle = s.color;
      ctx.lineWidth = 1;
      ctx.fillRect(sx - tw / 2, py - 8, tw, 15);
      ctx.strokeRect(sx - tw / 2, py - 8, tw, 15);
      ctx.fillStyle = s.color;
      ctx.fillText(pillTxt, sx, py);
      ctx.restore();
    }

    // ULA bar & microphones at y = cy
    const M = state.m;
    const barHalf = Math.min(w * 0.28, Math.max(44, (M - 1) * 18));
    ctx.strokeStyle = C.graphite;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(cx - barHalf - 10, cy);
    ctx.lineTo(cx + barHalf + 10, cy);
    ctx.stroke();

    for (let m = 0; m < M; m++) {
      const frac = M === 1 ? 0 : (m / (M - 1)) * 2 - 1;
      const mx = cx + frac * barHalf;
      ctx.beginPath();
      ctx.arc(mx, cy, 5.2, 0, Math.PI * 2);
      ctx.fillStyle = C.graphite;
      ctx.fill();
      ctx.lineWidth = 1.5;
      ctx.strokeStyle = C.white;
      ctx.stroke();
      if (m === 0 || m === M - 1 || M <= 5) {
        ctx.fillStyle = C.muted;
        ctx.font = "600 9.5px ui-monospace, SFMono-Regular, Menlo, monospace";
        ctx.textAlign = "center";
        ctx.textBaseline = "top";
        ctx.fillText("M" + (m + 1), mx, cy + 8);
      }
    }

    // Bottom geometry caption inside canvas
    ctx.fillStyle = C.muted;
    ctx.font = "11px system-ui, -apple-system, 'PingFang SC', sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "bottom";
    const dCmVal = Number.isFinite(state.dCm) ? state.dCm : (SPACING_M * 100);
    const aperCm = UI.fmt((M - 1) * dCmVal, 1);
    ctx.fillText(
      UI.pick(
        "均匀线阵 M=" + M + "（间距 " + UI.fmt(dCmVal, 1) + " cm，总孔径 " + aperCm + " cm）· 可直接拖拽圆点改变来波方位",
        "ULA M=" + M + " (" + UI.fmt(dCmVal, 1) + " cm spacing, aperture " + aperCm + " cm) · Drag source dots directly"
      ),
      cx,
      h - 4
    );

    dragState.cx = cx;
    dragState.cy = cy;
    dragState.handles = handles;
  }

  /* ---------- Spectrum & Eigenvalue Charts ---------- */
  function drawSpectrumPlot(canvas, xs, ys, opts, state, peaks) {
    const info = UI.setupCanvas(canvas, 232);
    const ctx = info.ctx;
    const C = UI.COLORS;
    const padL = opts.padL !== undefined ? opts.padL : 62;
    const padT = opts.padT !== undefined ? opts.padT : 28;
    const box = { x: padL, y: padT, w: info.w - padL - 14, h: info.h - padT - 36 };

    UI.drawAxes(ctx, box, {
      xMin: ANGLE_MIN,
      xMax: ANGLE_MAX,
      yMin: opts.yMin,
      yMax: opts.yMax,
      xTicks: [-80, -60, -40, -20, 0, 20, 40, 60, 80],
      yTicks: opts.yTicks,
      xLabel: UI.pick("方位角 θ（度）", "Azimuth θ (deg)"),
      yLabel: opts.yLabel,
      xFormat: function (v) { return (v > 0 ? "+" : "") + v + "°"; }
    });

    // Ground truth vertical dashed lines (labels placed cleanly in top margin above plot box)
    const markers = [
      {
        angle: state.theta1,
        color: C.blue,
        label: "θ₁=" + UI.fmtSigned(state.theta1, 0) + "°"
      }
    ];
    if (state.s2On) {
      markers.push({
        angle: state.theta2,
        color: state.coherent ? C.amber : C.red,
        label: (state.coherent ? "R=" : "θ₂=") + UI.fmtSigned(state.theta2, 0) + "°"
      });
    }
    for (let i = 0; i < markers.length; i++) {
      UI.drawVerticalMarker(ctx, box, markers[i].angle, {
        xMin: ANGLE_MIN,
        xMax: ANGLE_MAX,
        color: markers[i].color,
        dash: [4, 3]
      });
    }

    // Highlight spatial-aliasing grating lobes (when passed by narrowband Bartlett/MUSIC)
    if (opts.gratingLobes && opts.gratingLobes.length) {
      for (let g = 0; g < opts.gratingLobes.length; g++) {
        UI.drawVerticalMarker(ctx, box, opts.gratingLobes[g], {
          xMin: ANGLE_MIN,
          xMax: ANGLE_MAX,
          color: C.red,
          dash: [2, 3],
          label: UI.pick("假峰 ", "GL ") + UI.fmtSigned(opts.gratingLobes[g], 0) + "°",
          position: "bottom",
          row: g % 2
        });
      }
    }

    UI.drawLineSeries(ctx, box, xs, ys, {
      xMin: ANGLE_MIN,
      xMax: ANGLE_MAX,
      yMin: opts.yMin,
      yMax: opts.yMax,
      color: opts.color,
      lineWidth: 2.2,
      fillAlpha: 0.11
    });

    // Highlight detected peaks as circles
    for (let i = 0; i < peaks.length; i++) {
      const px = UI.mapX(peaks[i].x, ANGLE_MIN, ANGLE_MAX, box);
      const py = UI.mapY(UI.clamp(peaks[i].y, opts.yMin, opts.yMax), opts.yMin, opts.yMax, box);
      ctx.save();
      ctx.beginPath();
      ctx.arc(px, py, 4.5, 0, Math.PI * 2);
      ctx.fillStyle = C.green;
      ctx.fill();
      ctx.lineWidth = 1.5;
      ctx.strokeStyle = C.white;
      ctx.stroke();
      ctx.restore();
    }

    // Draw ground-truth angle pills in top headroom (y = 5..21) so they never overlap peaks or curves
    ctx.save();
    ctx.font = "700 10.5px ui-monospace, SFMono-Regular, Menlo, monospace";
    const pillH = 16;
    const pillY = 5;
    const placed = [];
    for (let i = 0; i < markers.length; i++) {
      const m = markers[i];
      if (m.angle < ANGLE_MIN || m.angle > ANGLE_MAX) continue;
      const anchorX = UI.mapX(m.angle, ANGLE_MIN, ANGLE_MAX, box);
      const w = ctx.measureText(m.label).width + 10;
      const x = UI.clamp(anchorX - w / 2, box.x, box.x + box.w - w);
      placed.push({ anchorX: anchorX, x: x, w: w, color: m.color, label: m.label });
    }
    if (placed.length === 2) {
      placed.sort(function (a, b) { return a.anchorX - b.anchorX; });
      const gap = 6;
      const overlap = (placed[0].x + placed[0].w + gap) - placed[1].x;
      if (overlap > 0) {
        const mid = (placed[0].anchorX + placed[1].anchorX) * 0.5;
        let x0 = mid - gap * 0.5 - placed[0].w;
        let x1 = mid + gap * 0.5;
        if (x0 < box.x) {
          x0 = box.x;
          x1 = x0 + placed[0].w + gap;
        }
        if (x1 + placed[1].w > box.x + box.w) {
          x1 = box.x + box.w - placed[1].w;
          x0 = Math.max(box.x, x1 - gap - placed[0].w);
        }
        placed[0].x = x0;
        placed[1].x = x1;
      }
    }
    for (let i = 0; i < placed.length; i++) {
      const p = placed[i];
      const cxPill = p.x + p.w * 0.5;
      // Short leader stem from pill bottom to top edge of plot frame
      ctx.strokeStyle = p.color;
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(cxPill, pillY + pillH);
      ctx.lineTo(p.anchorX, box.y);
      ctx.stroke();

      ctx.fillStyle = "rgba(255,255,255,0.96)";
      ctx.strokeStyle = p.color;
      ctx.lineWidth = 1;
      ctx.fillRect(p.x, pillY, p.w, pillH);
      ctx.strokeRect(p.x, pillY, p.w, pillH);
      ctx.fillStyle = p.color;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(p.label, cxPill, pillY + pillH * 0.5 + 0.5);
    }
    ctx.restore();
  }

  function drawEigenPlot(canvas, state, sub) {
    const info = UI.setupCanvas(canvas, 232);
    const ctx = info.ctx;
    const C = UI.COLORS;
    const M = state.m;
    const vals = sub.eigenvalues;
    const valsDb = [];
    let maxDb = -40;
    let minDb = 0;
    for (let i = 0; i < M; i++) {
      const d = 10 * Math.log10(Math.max(vals[i], 1e-6));
      valsDb.push(d);
      if (d > maxDb) maxDb = d;
      if (d < minDb) minDb = d;
    }
    const noiseDb = 10 * Math.log10(Math.max(sub.noiseVar, 1e-6));
    const yMax = Math.ceil(Math.max(maxDb + 5, noiseDb + 8, 10) / 5) * 5;
    const yMin = Math.floor(Math.min(minDb - 5, noiseDb - 6, -25) / 5) * 5;

    const padL = 62;
    const padT = 32;
    const box = { x: padL, y: padT, w: info.w - padL - 14, h: info.h - padT - 36 };
    const yTicks = [];
    const step = (yMax - yMin) > 45 ? 15 : 10;
    for (let v = yMin; v <= yMax; v += step) yTicks.push(v);

    UI.drawAxes(ctx, box, {
      xMin: 0.5,
      xMax: M + 0.5,
      yMin: yMin,
      yMax: yMax,
      xTicks: [],
      yTicks: yTicks,
      xLabel: UI.pick("特征值序数 i（降序 λ₁ ≥ … ≥ λₘ）", "Eigenvalue index i (λ₁ ≥ … ≥ λₘ)"),
      yLabel: "dB"
    });

    // Noise floor horizontal dashed line
    const ny = UI.mapY(UI.clamp(noiseDb, yMin, yMax), yMin, yMax, box);
    ctx.save();
    ctx.strokeStyle = C.red;
    ctx.lineWidth = 1.4;
    ctx.setLineDash([5, 3]);
    ctx.beginPath();
    ctx.moveTo(box.x, ny);
    ctx.lineTo(box.x + box.w, ny);
    ctx.stroke();
    ctx.restore();

    // Eigenvalue bars & collision-free top value labels (avoiding noise-floor red line)
    const slotW = box.w / M;
    const barW = Math.min(36, slotW * 0.58);
    const SUB_DIGITS = ["₀", "₁", "₂", "₃", "₄", "₅", "₆", "₇", "₈", "₉"];
    ctx.font = "700 10px ui-monospace, SFMono-Regular, Menlo, monospace";
    for (let i = 0; i < M; i++) {
      const cx = box.x + (i + 0.5) * slotW;
      const topY = UI.mapY(UI.clamp(valsDb[i], yMin, yMax), yMin, yMax, box);
      const barH = box.y + box.h - topY;
      const isSig = i < sub.kEff;
      ctx.fillStyle = isSig ? C.blue : "#9B968C";
      ctx.fillRect(cx - barW / 2, topY, barW, barH);

      const valTxt = UI.fmt(valsDb[i], 1);
      const valW = ctx.measureText(valTxt).width;
      let valY = Math.max(box.y + 12, topY - 3);
      let insideBar = false;

      if (Math.abs(topY - ny) < 14) {
        const raisedY = Math.min(topY - 3, ny - 6);
        if (raisedY >= box.y + 12) {
          valY = raisedY;
        } else if (barH >= 18 && barW >= valW + 4) {
          insideBar = true;
          valY = Math.min(box.y + box.h - 4, topY + 13);
        }
      }

      ctx.textAlign = "center";
      if (insideBar) {
        ctx.fillStyle = "#FFFFFF";
        ctx.textBaseline = "bottom";
        ctx.fillText(valTxt, cx, valY);
      } else {
        if (Math.abs(topY - ny) < 14) {
          ctx.fillStyle = "rgba(255, 255, 255, 0.88)";
          ctx.fillRect(cx - valW / 2 - 2, valY - 11, valW + 4, 12);
        }
        ctx.fillStyle = C.ink;
        ctx.textBaseline = "bottom";
        ctx.fillText(valTxt, cx, valY);
      }

      const idxStr = String(i + 1).replace(/\d/g, function (d) { return SUB_DIGITS[Number(d)]; });
      ctx.fillStyle = isSig ? C.blueDeep : C.muted;
      ctx.textBaseline = "top";
      ctx.fillText("λ" + idxStr, cx, box.y + box.h + 5);
    }

    // Subspace split boundary line between kEff and kEff + 1
    if (sub.kEff > 0 && sub.kEff < M) {
      const splitX = box.x + sub.kEff * slotW;
      ctx.save();
      ctx.strokeStyle = C.graphite;
      ctx.lineWidth = 1.4;
      ctx.setLineDash([3, 3]);
      ctx.beginPath();
      ctx.moveTo(splitX, box.y);
      ctx.lineTo(splitX, box.y + box.h);
      ctx.stroke();
      ctx.restore();
    }

    // Noise floor badge anchored in the fixed top-right headroom strip above the plot box (zero bar/label overlap)
    ctx.save();
    ctx.font = "700 10px ui-monospace, SFMono-Regular, Menlo, monospace";
    const noisePrefix = "σ";
    const noiseSub = "v";
    const noiseTail = "² = " + UI.fmt(noiseDb, 1) + " dB";
    const wPre = ctx.measureText(noisePrefix).width;
    ctx.font = "700 7.5px ui-monospace, SFMono-Regular, Menlo, monospace";
    const wSub = ctx.measureText(noiseSub).width;
    ctx.font = "700 10px ui-monospace, SFMono-Regular, Menlo, monospace";
    const wTail = ctx.measureText(noiseTail).width;

    const swatchW = 14;
    const pillW = swatchW + 6 + wPre + wSub + wTail + 12;
    const pillH = 18;
    const pillX = Math.max(box.x, box.x + box.w - pillW);
    const pillY = 6;

    ctx.fillStyle = "rgba(253, 242, 238, 0.96)";
    ctx.strokeStyle = C.red;
    ctx.lineWidth = 1;
    ctx.fillRect(pillX, pillY, pillW, pillH);
    ctx.strokeRect(pillX, pillY, pillW, pillH);

    // Dashed red swatch inside pill
    const cyPill = pillY + pillH * 0.5;
    ctx.strokeStyle = C.red;
    ctx.lineWidth = 1.5;
    ctx.setLineDash([4, 2]);
    ctx.beginPath();
    ctx.moveTo(pillX + 5, cyPill);
    ctx.lineTo(pillX + 5 + swatchW, cyPill);
    ctx.stroke();
    ctx.setLineDash([]);

    let tx = pillX + 5 + swatchW + 5;
    ctx.fillStyle = C.red;
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.font = "700 10px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillText(noisePrefix, tx, cyPill + 0.5);
    tx += wPre;
    ctx.font = "700 7.5px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillText(noiseSub, tx, cyPill + 3.2);
    tx += wSub;
    ctx.font = "700 10px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillText(noiseTail, tx, cyPill + 0.5);
    ctx.restore();
  }

  /* ---------- Physical Diagnosis Message ---------- */
  function buildDiagnosis(state, result) {
    const kTrue = state.s2On ? 2 : 1;
    const sep = Math.abs(state.theta1 - state.theta2);
    const ray = result.sub.rayleighDeg;

    if (result.sub.dOverLambda > 0.5 && result.sub.gratingLobes && result.sub.gratingLobes.length > 0) {
      const glStr = result.sub.gratingLobes.map(function (a) { return UI.fmtSigned(a, 1) + "°"; }).join("、");
      return {
        tone: "is-b",
        zh: "空间混叠栅瓣警报（d/λ = " + UI.fmt(result.sub.dOverLambda, 2) + " > 0.5，d = " + UI.fmt(state.dCm, 1) + " cm，f₀ = " + (state.f0 / 1000).toFixed(1) + " kHz）：超过半波长空间采样定理后，真实方向与假方向（" + glStr + "）的窄带导向矢量相位完全重合。不仅传统 Bartlett，连超分辨 MUSIC 也会同步长出等高幽灵假峰；只有跨多频点叠加的宽带 GCC-PHAT 能避开单频栅瓣。",
        en: "Spatial aliasing alert (d/λ = " + UI.fmt(result.sub.dOverLambda, 2) + " > 0.5, d = " + UI.fmt(state.dCm, 1) + " cm, f₀ = " + (state.f0 / 1000).toFixed(1) + " kHz): beyond the half-wavelength spatial Nyquist limit, steering vectors repeat identically at " + glStr + ". Both Bartlett AND super-resolution MUSIC sprout equal-height ghost peaks, whereas broadband GCC-PHAT avoids single-frequency aliasing."
      };
    }
    if (state.kHat >= state.m) {
      return {
        tone: "is-b",
        zh: "当前设定源数 K̂=" + state.kHat + " 已达到或超过阵元数 M=" + state.m + "，噪声子空间维度 M−K̂≤0，MUSIC 无法构造正交投影；程序已自动封顶为 K_eff=" + result.sub.kEff + "。",
        en: "Selected K̂=" + state.kHat + " meets or exceeds M=" + state.m + ", leaving zero noise subspace; MUSIC is clamped to K_eff=" + result.sub.kEff + "."
      };
    }
    if (state.s2On && state.coherent) {
      return {
        tone: "is-warn",
        zh: "相干反射触发秩塌陷：声源 2 是声源 1 的相干镜面反射，两列导向矢量线性合并为单个方向向量，协方差矩阵信号秩从 2 塌缩为 1（见特征值柱状图：仅 λ₁ 显著高于噪声底 σ_v²，MDL 估计 K̂_MDL=" + result.sub.mdlK + "）。经典窄带 MUSIC 的子空间正交假设失效，空间谱发生严重偏移或坍塌；工程中需配合前后向空间平滑（FBSS）或宽带聚焦。",
        en: "Coherent reflection triggers rank collapse: source 2 is phase-locked to source 1, collapsing the signal subspace rank from 2 to 1 (only λ₁ rises above σ_v²; MDL estimates K̂_MDL=" + result.sub.mdlK + "). Classic narrowband MUSIC loses orthogonality and collapses; forward-backward spatial smoothing (FBSS) is required."
      };
    }
    if (state.s2On && state.kHat < kTrue) {
      return {
        tone: "is-b",
        zh: "源数低估（真实 K=2，设定 K̂=" + state.kHat + "）：第 2 个声源对应的强特征向量被错误划入噪声子空间 U_n，导致 MUSIC 伪谱分母在真实方向不再趋近于零，至少一个声源的尖峰被压扁或完全丢失。请对比右侧特征值谱（明显有 2 根柱子高出 σ_v²，MDL 建议 K̂_MDL=" + result.sub.mdlK + "）。",
        en: "Source count underestimated (true K=2, set K̂=" + state.kHat + "): the second source eigenvector leaks into the noise subspace U_n, flattening or erasing true MUSIC peaks. Compare with the eigenvalue chart (two bars clearly exceed σ_v²; MDL suggests K̂_MDL=" + result.sub.mdlK + ")."
      };
    }
    if (state.kHat > kTrue) {
      return {
        tone: "is-warn",
        zh: "源数过估（真实 K=" + kTrue + "，设定 K̂=" + state.kHat + "）：噪声子空间被压缩，部分噪声特征向量进入信号子空间，MUSIC 容易在无声源方位产生额外伪峰；实际系统应参考特征值拐点或 MDL 准则（当前 K̂_MDL=" + result.sub.mdlK + "）。",
        en: "Source count overestimated (true K=" + kTrue + ", set K̂=" + state.kHat + "): noise eigenvectors enter the signal subspace and can trigger spurious peaks. Use the eigenvalue knee or MDL (currently K̂_MDL=" + result.sub.mdlK + ")."
      };
    }
    if (state.s2On && sep < ray * 1.05) {
      return {
        tone: "is-ok",
        zh: "超分辨演示：两声源夹角 Δθ=" + UI.fmt(sep, 1) + "°，小于当前孔径的瑞利半功率波束宽度（约 " + UI.fmt(ray, 1) + "°）。传统 Bartlett/SRP 受孔径衍射极限限制把两源混成一个宽峰；而在足够信噪比与非相干前提下，MUSIC 利用噪声子空间正交性仍能把两个近距峰值清晰劈开。",
        en: "Super-resolution regime: source separation Δθ=" + UI.fmt(sep, 1) + "° is narrower than the Rayleigh beamwidth (~" + UI.fmt(ray, 1) + "°). Bartlett/SRP merges both targets into one broad lobe, whereas MUSIC exploits noise-subspace orthogonality to resolve both peaks."
      };
    }
    if (state.snr <= 0) {
      return {
        tone: "is-warn",
        zh: "低信噪比退化区（SNR=" + state.snr + " dB）：噪声基底逼近信号特征值，子空间边界变模糊，MUSIC 锐利优势迅速回落，甚至出现异常大误差；此时稳健的宽带 GCC-PHAT 与波束扫描往往更抗波动。",
        en: "Low-SNR threshold regime (SNR=" + state.snr + " dB): the noise floor approaches the signal eigenvalues, eroding MUSIC's subspace margin while broadband GCC-PHAT and Bartlett degrade more gracefully."
      };
    }
    return {
      tone: "is-ok",
      zh: "常规非相干定位区（M=" + state.m + "，SNR=" + state.snr + " dB）：特征值谱中前 " + kTrue + " 个主特征值明显高出噪声基底（MDL 建议 K̂_MDL=" + result.sub.mdlK + "），GCC-PHAT、Bartlett 与 MUSIC 均能稳定锁定真实方位。",
      en: "Well-conditioned incoherent regime (M=" + state.m + ", SNR=" + state.snr + " dB): the top " + kTrue + " eigenvalue(s) stand well above the noise floor (MDL suggests K̂_MDL=" + result.sub.mdlK + "), and GCC-PHAT, Bartlett, and MUSIC all lock accurately onto the true direction(s)."
    };
  }

  /* ---------- Mount & Wire Interactive UI ---------- */
  function mount() {
    const rootEl = document.getElementById("lab-root");
    if (!rootEl) return;

    UI.initEmbed(LAB_ID);
    const state = UI.readParams(PARAM_SCHEMA);
    if (state.coherent && !state.s2On) state.s2On = true;

    let activePreset = detectPreset(state);
    let audioDirty = true;
    const dragState = { active: null, cx: 0, cy: 0, handles: [] };

    const shell = UI.mountShell(rootEl, {
      labId: LAB_ID,
      chapterPage: "04_doa-estimation.html",
      chapterLabelZh: "阅读第 4 章：声源定位（DOA）推导 →",
      chapterLabelEn: "Read Chapter 4: DOA Estimation →",
      kickerZh: "第 4 章 · 交互式声学实验",
      kickerEn: "Chapter 4 · Interactive Acoustic Lab",
      titleZh: "DOA 声源定位与空间谱沙盒",
      titleEn: "DOA Estimation & Spatial Spectrum Sandbox",
      leadZh: "拖拽 2D 声场里的声源或调节下方参数，实时对比宽带 GCC-PHAT、经典波束扫描 Bartlett/SRP 与子空间超分辨 MUSIC 的空间谱、定位误差与协方差特征值分布。",
      leadEn: "Drag sources directly in the 2D soundfield or adjust the controls below to compare broadband GCC-PHAT, Bartlett/SRP, and MUSIC spatial spectra alongside sample-covariance eigenvalues.",
      onLangChange: function () {
        syncAllLabels();
        render(false);
      },
      onCopyLink: function (btn) {
        UI.copyShareLink(btn, state, PARAM_SCHEMA);
      }
    });

    // Preset bar
    const presetLabel = UI.el("span", { class: "lab-presets-label" });
    const presetBtns = {};
    const presetBar = UI.el("div", { class: "lab-presets" }, [presetLabel]);
    for (let i = 0; i < PRESETS.length; i++) {
      const p = PRESETS[i];
      const btn = UI.el("button", {
        type: "button",
        class: "lab-btn is-sm" + (p.id === "aliasing" ? " is-danger" : ""),
        "aria-pressed": "false",
        onClick: function () {
          Object.assign(state, p.values);
          activePreset = p.id;
          syncInputsFromState();
          UI.writeParams(state, PARAM_SCHEMA);
          audioDirty = true;
          render(true);
        }
      });
      presetBtns[p.id] = btn;
      presetBar.appendChild(btn);
    }
    shell.body.appendChild(presetBar);

    // Main top grid: Controls (left) + 2D Soundfield & KPIs (right)
    const ctrlTitle = UI.el("h2");
    const ctrlTag = UI.el("span", { class: "lab-tag is-a", text: "f₀ = 3 kHz · d = 4.5 cm" });

    function makeRangeControl(id, min, max, step, accentClass) {
      const lbl = UI.el("label", { for: id });
      const out = UI.el("output", { for: id });
      const input = UI.el("input", {
        id: id,
        type: "range",
        class: "lab-range" + (accentClass ? " " + accentClass : ""),
        min: String(min),
        max: String(max),
        step: String(step)
      });
      const ticks = UI.el("div", { class: "lab-control-ticks" }, [
        UI.el("span", { text: String(min) }),
        UI.el("span", { text: String(max) })
      ]);
      const wrap = UI.el("div", { class: "lab-control" }, [
        UI.el("div", { class: "lab-control-head" }, [lbl, out]),
        input,
        ticks
      ]);
      return { wrap: wrap, lbl: lbl, out: out, input: input, ticks: ticks };
    }

    const cTheta1 = makeRangeControl("ctrl-theta1", -80, 80, 1, "");
    const cTheta2 = makeRangeControl("ctrl-theta2", -80, 80, 1, "is-b");
    const cSnr = makeRangeControl("ctrl-snr", -10, 30, 1, "is-ok");
    const cM = makeRangeControl("ctrl-m", 2, 8, 1, "");
    const cKHat = makeRangeControl("ctrl-khat", 1, 4, 1, "is-warn");
    const cF0 = makeRangeControl("ctrl-f0", 1000, 6000, 100, "is-b");
    const cDCm = makeRangeControl("ctrl-d", 2.0, 12.0, 0.5, "is-b");

    const s2Check = UI.el("input", { id: "ctrl-s2on", type: "checkbox" });
    const s2Text = UI.el("span");
    const s2Toggle = UI.el("label", { class: "lab-toggle" }, [s2Check, s2Text]);

    const cohCheck = UI.el("input", { id: "ctrl-coherent", type: "checkbox" });
    const cohText = UI.el("span");
    const cohToggle = UI.el("label", { class: "lab-toggle" }, [cohCheck, cohText]);

    const ctrlCard = UI.el("section", { class: "lab-card accent-a" }, [
      UI.el("div", { class: "lab-card-head" }, [ctrlTitle, ctrlTag]),
      UI.el("div", { class: "lab-controls" }, [
        cTheta1.wrap,
        s2Toggle,
        cTheta2.wrap,
        cohToggle,
        cSnr.wrap,
        cM.wrap,
        cKHat.wrap,
        cF0.wrap,
        cDCm.wrap
      ])
    ]);

    // Right panel: 2D Soundfield + metrics + diagnosis
    const fieldTitle = UI.el("h2");
    const fieldTag = UI.el("span", { class: "lab-tag is-ok" });
    const fieldCanvas = UI.el("canvas");
    const fieldWrap = UI.el("div", { class: "lab-canvas-wrap is-interactive" }, [fieldCanvas]);

    const mGcc = makeMetricTile("is-a");
    const mBart = makeMetricTile("is-warn");
    const mMusic = makeMetricTile("is-ok");
    const mRank = makeMetricTile("is-b");
    const metricsGrid = UI.el("div", { class: "lab-metrics" }, [mGcc.el, mBart.el, mMusic.el, mRank.el]);
    const diagBox = UI.el("p", { class: "lab-note is-ok" });

    const fieldCard = UI.el("section", { class: "lab-card accent-ok" }, [
      UI.el("div", { class: "lab-card-head" }, [fieldTitle, fieldTag]),
      fieldWrap,
      metricsGrid,
      diagBox
    ]);

    shell.body.appendChild(UI.el("div", { class: "lab-grid-main" }, [ctrlCard, fieldCard]));

    // Spectra 2x2 grid: GCC-PHAT, Bartlett, MUSIC, Eigenvalues
    const gccCard = makeChartCard("accent-a");
    const bartCard = makeChartCard("accent-warn");
    const musicCard = makeChartCard("accent-ok");
    const eigCard = makeChartCard("accent-b");

    shell.body.appendChild(UI.el("div", { class: "lab-grid-2" }, [gccCard.card, bartCard.card]));
    shell.body.appendChild(UI.el("div", { class: "lab-grid-2" }, [musicCard.card, eigCard.card]));

    // Audio listening & Technical model card
    const audioTitle = UI.el("h2");
    const audioTag = UI.el("span", { class: "lab-tag", text: "16 kHz PCM · Web Audio" });
    const audioSub = UI.el("p", { class: "lab-sub" });
    const audioSlot = UI.el("div");

    const detailsSummary = UI.el("summary");
    const detailsP1 = UI.el("p");
    const detailsP2 = UI.el("p");
    const detailsEl = UI.el("details", { class: "lab-details" }, [detailsSummary, detailsP1, detailsP2]);
    detailsEl.addEventListener("toggle", function () { UI.notifyHeight(true); });

    const audioCard = UI.el("section", { class: "lab-card" }, [
      UI.el("div", { class: "lab-card-head" }, [audioTitle, audioTag]),
      audioSub,
      audioSlot,
      detailsEl
    ]);
    shell.body.appendChild(audioCard);

    // Web Audio player
    let latestResult = null;
    const trackDefs = [
      { id: "m1", labelZh: "单支麦原声（M1 混合）", labelEn: "Single Mic Raw (M1 Mix)" },
      { id: "dsb", labelZh: "对准主峰增强（延迟求和）", labelEn: "Steered to Peak (Delay-and-Sum)" },
      { id: "stereo", labelZh: "左右耳时差体验（左 M1 / 右端麦）", labelEn: "Stereo Arrival Lag (L: M1 / R: End Mic)" }
    ];
    let audioBar = null;
    const player = DSP.createAudioPlayer({
      labId: LAB_ID,
      loop: true,
      onStateChange: function (st) { if (audioBar) audioBar.sync(st); },
      onTimeUpdate: function (cur, dur) { if (audioBar) audioBar.updateTime(cur, dur); }
    });
    function ensureAudioFresh() {
      if (!audioDirty || !latestResult) return;
      const steer = Number.isFinite(latestResult.musicEval.primary)
        ? latestResult.musicEval.primary
        : state.theta1;
      const tracks = buildSceneAudioTracks(state, latestResult.positions, steer);
      player.setTracks(tracks);
      audioDirty = false;
    }
    audioBar = UI.mountAudioBar(audioSlot, player, trackDefs, {
      downloadPrefix: "doa-lab",
      beforePlay: ensureAudioFresh
    });

    function makeMetricTile(cls) {
      const label = UI.el("div", { class: "lab-metric-label" });
      const value = UI.el("div", { class: "lab-metric-value", text: "—" });
      const sub = UI.el("div", { class: "lab-metric-sub", text: "" });
      const node = UI.el("div", { class: "lab-metric " + cls }, [label, value, sub]);
      return { el: node, label: label, value: value, sub: sub };
    }

    function makeChartCard(accent) {
      const title = UI.el("h2");
      const tag = UI.el("span", { class: "lab-tag" });
      const sub = UI.el("p", { class: "lab-sub" });
      const canvas = UI.el("canvas");
      const wrap = UI.el("div", { class: "lab-canvas-wrap" }, [canvas]);
      const card = UI.el("section", { class: "lab-card " + accent }, [
        UI.el("div", { class: "lab-card-head" }, [title, tag]),
        sub,
        wrap
      ]);
      return { card: card, title: title, tag: tag, sub: sub, canvas: canvas };
    }

    function detectPreset(st) {
      for (let i = 0; i < PRESETS.length; i++) {
        const v = PRESETS[i].values;
        if (
          Math.abs(st.theta1 - v.theta1) < 0.5 &&
          st.s2On === v.s2On &&
          (!st.s2On || Math.abs(st.theta2 - v.theta2) < 0.5) &&
          st.coherent === v.coherent &&
          st.snr === v.snr &&
          st.m === v.m &&
          st.kHat === v.kHat &&
          Math.abs((st.f0 || F0) - v.f0) < 50 &&
          Math.abs((st.dCm || 4.5) - v.dCm) < 0.1
        ) {
          return PRESETS[i].id;
        }
      }
      return null;
    }

    function syncInputsFromState() {
      cTheta1.input.value = String(state.theta1);
      cTheta2.input.value = String(state.theta2);
      cTheta2.input.disabled = !state.s2On;
      cTheta2.wrap.style.opacity = state.s2On ? "1" : "0.52";
      s2Check.checked = state.s2On;
      s2Toggle.classList.toggle("is-checked", state.s2On);
      cohCheck.checked = state.coherent;
      cohToggle.classList.toggle("is-checked", state.coherent);
      cSnr.input.value = String(state.snr);
      cM.input.value = String(state.m);
      cKHat.input.value = String(state.kHat);
      cF0.input.value = String(state.f0);
      cDCm.input.value = String(state.dCm);

      cTheta1.out.textContent = UI.fmtSigned(state.theta1, 0) + "°";
      cTheta2.out.textContent = state.s2On ? UI.fmtSigned(state.theta2, 0) + "°" : UI.pick("已关闭", "Off");
      cSnr.out.textContent = UI.fmtSigned(state.snr, 0) + " dB";
      cM.out.textContent = state.m + UI.pick(" 支", " mics");
      cKHat.out.textContent = "K̂ = " + state.kHat;
      cF0.out.textContent = (state.f0 / 1000).toFixed(1) + " kHz";
      const ratio = (state.dCm / 100.0) / (DSP.SPEED_OF_SOUND / state.f0);
      cDCm.out.textContent = UI.fmt(state.dCm, 1) + " cm (d/λ=" + UI.fmt(ratio, 2) + ")";

      for (let i = 0; i < PRESETS.length; i++) {
        const id = PRESETS[i].id;
        presetBtns[id].setAttribute("aria-pressed", String(activePreset === id));
      }
    }

    function syncAllLabels() {
      presetLabel.textContent = UI.pick("教学预设场景：", "Presets:");
      for (let i = 0; i < PRESETS.length; i++) {
        const p = PRESETS[i];
        presetBtns[p.id].textContent = UI.pick(p.labelZh, p.labelEn);
      }
      ctrlTitle.textContent = UI.pick("01 / 声场与阵列参数", "01 / Scene & Array Controls");
      cTheta1.lbl.textContent = UI.pick("声源 1 方位角 θ₁", "Source 1 Azimuth θ₁");
      s2Text.textContent = UI.pick("启用第 2 个声源（或反射来波）", "Enable 2nd Source / Reflection");
      cTheta2.lbl.textContent = UI.pick("声源 2 / 反射方位角 θ₂", "Source 2 / Reflection θ₂");
      cohText.textContent = UI.pick("相干反射开关（模拟强镜面反射秩塌陷）", "Coherent Reflection (Rank Collapse)");
      cSnr.lbl.textContent = UI.pick("传感器信噪比 SNR", "Sensor SNR");
      cM.lbl.textContent = UI.pick("均匀线阵阵元数 M", "ULA Microphones M");
      cKHat.lbl.textContent = UI.pick("MUSIC 设定源数 K̂", "MUSIC Assumed Sources K̂");
      cF0.lbl.textContent = UI.pick("窄带分析频率 f₀", "Narrowband Freq f₀");
      cDCm.lbl.textContent = UI.pick("阵元间距 d（超过 λ/2 触发混叠）", "Mic Spacing d (> λ/2 = Aliasing)");

      fieldTitle.textContent = UI.pick("02 / 2D 俯视声场与定位汇总", "02 / 2D Top-Down Soundfield & Readout");
      mGcc.label.textContent = UI.pick("GCC-PHAT 估计", "GCC-PHAT Est.");
      mBart.label.textContent = UI.pick("Bartlett/SRP 估计", "Bartlett/SRP Est.");
      mMusic.label.textContent = UI.pick("MUSIC 估计", "MUSIC Est.");
      mRank.label.textContent = UI.pick("协方差特征值 / MDL", "Eigenvalues / MDL");

      gccCard.title.textContent = UI.pick("03 / GCC-PHAT 宽带互相关峰", "03 / Broadband GCC-PHAT Peak");
      bartCard.title.textContent = UI.pick("04 / Bartlett (SRP) 传统波束空间谱", "04 / Bartlett (SRP) Spatial Spectrum");
      musicCard.title.textContent = UI.pick("05 / MUSIC 子空间伪谱", "05 / MUSIC Subspace Pseudospectrum");
      eigCard.title.textContent = UI.pick("06 / 样本协方差特征值谱（相干塌陷透视）", "06 / Covariance Eigenvalues (Rank View)");

      audioTitle.textContent = UI.pick("07 / 阵列实时试听（可选）", "07 / Live Array Listening (Optional)");
      audioSub.textContent = UI.pick(
        "用当前方位、阵元数与信噪比即时合成宽带语音混合信号，可无缝切换单麦、对准主峰的延迟求和以及左右两端立体声（体验到达时差）。",
        "Synthesizes broadband speech mixtures for the active angles, M, and SNR. Switch seamlessly between M1, Delay-and-Sum steered to the peak, and L/R stereo endpoints."
      );
      detailsSummary.textContent = UI.pick("实验物理模型与复算口径说明", "Physical Model & Calculation Notes");
      detailsP1.textContent = UI.pick(
        "坐标与导向矢量沿用第 3 章约定：0° 为线阵法线方向（正前方），正角偏向 +x 右侧，阵元间距 d = 4.5 cm，声速 c = 343 m/s。Bartlett 与 MUSIC 在 f₀ = 3000 Hz（d/λ = 0.394 < 0.5，无栅瓣混叠）下采集 N = 200 独立快拍构造样本协方差矩阵 R̂，采用复厄米特雅可比分解求特征值与噪声子空间，并同步计算 Wax–Kailath MDL 源数估计。",
        "Coordinates follow Chapter 3: 0° is broadside (+y) and positive azimuth turns toward +x, with spacing d = 4.5 cm and c = 343 m/s. Bartlett and MUSIC form a 200-snapshot sample covariance at f₀ = 3000 Hz (d/λ = 0.394 < 0.5, grating-lobe free), compute Hermitian eigendecomposition via cyclic Jacobi, and evaluate Wax–Kailath MDL."
      );
      detailsP2.textContent = UI.pick(
        "GCC-PHAT 在 16 kHz 宽带多共振峰合成语音上，取最外侧阵元对 (M1, MM) 施加窗口化 sinc 分数延迟，经 4 倍频域零填充 IFFT 将物理时延 τ ∈ [−L/c, +L/c] 映射到方位角 θ = arcsin(cτ/L)。开启相干反射时，第二来波为源 1 的同相/固定相移镜面副本（幅值 0.88），直接触发窄带协方差矩阵秩塌陷。",
        "GCC-PHAT operates on 16 kHz broadband formant-synthesized speech across outer pair (M1, MM) with windowed-sinc fractional delays and 4x zero-padded PHAT IFFT mapped via θ = arcsin(cτ/L). Enabling coherent reflection locks source 2 as a 0.88-amplitude mirror copy of source 1, triggering narrowband covariance rank collapse."
      );
      audioBar.sync();
      syncInputsFromState();
    }

    function render(markAudioDirty) {
      if (markAudioDirty) audioDirty = true;
      const positions = DSP.ulaPositions(state.m, (state.dCm || 4.5) / 100.0);
      const gcc = computeGccPhatOuterPair(state, positions);
      const sub = computeNarrowbandSubspace(state, positions);
      const gccEval = evaluateErrors(gcc.peaks, state);
      const bartEval = evaluateErrors(sub.bartPeaks, state);
      const musicEval = evaluateErrors(sub.musicPeaks, state);

      const aliased = sub.dOverLambda > 0.5;
      ctrlTag.className = "lab-tag " + (aliased ? "is-b" : "is-a");
      ctrlTag.textContent = "f₀ = " + (sub.f0 / 1000).toFixed(1) + " kHz · d = " + UI.fmt(state.dCm, 1) + " cm · d/λ = " + UI.fmt(sub.dOverLambda, 2) + (aliased ? UI.pick(" ⚠混叠", " ⚠Alias") : "");

      latestResult = {
        positions: positions,
        gcc: gcc,
        sub: sub,
        gccEval: gccEval,
        bartEval: bartEval,
        musicEval: musicEval
      };

      // Update tags & KPIs
      fieldTag.textContent = UI.pick(
        "瑞利波束宽 ≈ " + UI.fmt(sub.rayleighDeg, 1) + "°",
        "Rayleigh BW ≈ " + UI.fmt(sub.rayleighDeg, 1) + "°"
      );

      mGcc.value.textContent = UI.fmtSigned(gccEval.primary, 1) + "°";
      mGcc.sub.textContent = UI.pick(gccEval.summaryZh, gccEval.summaryEn);

      mBart.value.textContent = UI.fmtSigned(bartEval.primary, 1) + "°";
      mBart.sub.textContent = UI.pick(bartEval.summaryZh, bartEval.summaryEn);

      mMusic.value.textContent = UI.fmtSigned(musicEval.primary, 1) + "°";
      mMusic.sub.textContent = UI.pick(musicEval.summaryZh, musicEval.summaryEn);

      const eigRatio = sub.eigenvalues.length > 1
        ? 10 * Math.log10(Math.max(sub.eigenvalues[0], 1e-12) / Math.max(sub.eigenvalues[1], 1e-12))
        : 0;
      mRank.value.textContent = "MDL K̂ = " + sub.mdlK;
      mRank.sub.innerHTML = "λ<sub>1</sub>/λ<sub>2</sub> = " + UI.fmt(eigRatio, 1) + " dB · K<sub>eff</sub>=" + sub.kEff;

      const diag = buildDiagnosis(state, latestResult);
      diagBox.className = "lab-note " + diag.tone;
      const diagText = UI.pick(diag.zh, diag.en)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/σ_v²/g, "σ<sub>v</sub>²")
        .replace(/K̂_MDL/g, "K̂<sub>MDL</sub>")
        .replace(/K_eff/g, "K<sub>eff</sub>")
        .replace(/U_n/g, "U<sub>n</sub>");
      diagBox.innerHTML = diagText;

      // Chart subtitles & tags
      gccCard.tag.textContent = UI.pick(
        "对 (M1, M" + state.m + ") · ±" + UI.fmt(gcc.maxTauMs, 2) + " ms",
        "Pair (M1, M" + state.m + ") · ±" + UI.fmt(gcc.maxTauMs, 2) + " ms"
      );
      gccCard.sub.textContent = UI.pick("峰值：", "Peaks: ") + UI.pick(gccEval.summaryZh, gccEval.summaryEn);

      bartCard.tag.textContent = "HPBW ≈ " + UI.fmt(sub.rayleighDeg, 1) + "°";
      bartCard.sub.textContent = UI.pick("峰值：", "Peaks: ") + UI.pick(bartEval.summaryZh, bartEval.summaryEn);

      musicCard.tag.innerHTML = "K<sub>eff</sub>=" + sub.kEff + " · ΔP=" + UI.fmt(sub.musicSpanDb, 1) + " dB";
      musicCard.sub.textContent = UI.pick("峰值：", "Peaks: ") + UI.pick(musicEval.summaryZh, musicEval.summaryEn);

      eigCard.tag.textContent = UI.pick(
        "蓝=信号子空间 · 灰=噪声子空间",
        "Blue=Signal · Gray=Noise Subspace"
      );
      eigCard.sub.innerHTML = UI.pick(
        "有几根蓝柱高出红线，阵列就数出几个独立方向的声音；相干反射会把两根压成一根。（真实 K=" + (state.s2On ? 2 : 1) + (state.coherent ? "，相干秩=1" : "") + " · MDL 估计 K̂<sub>MDL</sub>=" + sub.mdlK + "）",
        "Each blue bar rising above the red line counts one independent sound direction; coherent reflection collapses two bars into one. (True K=" + (state.s2On ? 2 : 1) + (state.coherent ? ", coherent rank=1" : "") + " · MDL K̂<sub>MDL</sub>=" + sub.mdlK + ")"
      );

      // Draw canvases
      drawSoundfield(fieldCanvas, state, latestResult, dragState);
      drawSpectrumPlot(
        gccCard.canvas,
        SCAN_DEGREES,
        gcc.curve,
        { yMin: -0.4, yMax: 1.15, yTicks: [-0.4, 0, 0.5, 1.0], yLabel: "R_PHAT", color: UI.COLORS.blue },
        state,
        gcc.peaks
      );
      drawSpectrumPlot(
        bartCard.canvas,
        SCAN_DEGREES,
        sub.bartlettDb,
        { yMin: -35, yMax: 4, yTicks: [-30, -20, -10, 0], yLabel: "dB", color: UI.COLORS.amber, gratingLobes: sub.gratingLobes },
        state,
        sub.bartPeaks
      );
      drawSpectrumPlot(
        musicCard.canvas,
        SCAN_DEGREES,
        sub.musicDb,
        { yMin: 0, yMax: 44, yTicks: [0, 10, 20, 30, 40], yLabel: "dB", color: UI.COLORS.green, gratingLobes: sub.gratingLobes },
        state,
        sub.musicPeaks
      );
      drawEigenPlot(eigCard.canvas, state, sub);

      // If audio is actively playing, refresh tracks smoothly
      if (player.getState().isPlaying) ensureAudioFresh();
      UI.notifyHeight(false);
    }

    function onParamChange() {
      activePreset = detectPreset(state);
      syncInputsFromState();
      UI.writeParams(state, PARAM_SCHEMA);
      render(true);
    }

    cTheta1.input.addEventListener("input", function () {
      state.theta1 = Number(cTheta1.input.value);
      onParamChange();
    });
    cTheta2.input.addEventListener("input", function () {
      state.theta2 = Number(cTheta2.input.value);
      onParamChange();
    });
    s2Check.addEventListener("change", function () {
      state.s2On = s2Check.checked;
      if (!state.s2On) state.coherent = false;
      onParamChange();
    });
    cohCheck.addEventListener("change", function () {
      state.coherent = cohCheck.checked;
      if (state.coherent && !state.s2On) state.s2On = true;
      onParamChange();
    });
    cSnr.input.addEventListener("input", function () {
      state.snr = Number(cSnr.input.value);
      onParamChange();
    });
    cM.input.addEventListener("input", function () {
      state.m = Math.round(Number(cM.input.value));
      onParamChange();
    });
    cKHat.input.addEventListener("input", function () {
      state.kHat = Math.round(Number(cKHat.input.value));
      onParamChange();
    });
    cF0.input.addEventListener("input", function () {
      state.f0 = Math.round(Number(cF0.input.value));
      onParamChange();
    });
    cDCm.input.addEventListener("input", function () {
      state.dCm = Number(cDCm.input.value);
      onParamChange();
    });

    // Interactive pointer dragging on 2D soundfield canvas
    function pointerPos(ev) {
      const rect = fieldCanvas.getBoundingClientRect();
      return { x: ev.clientX - rect.left, y: ev.clientY - rect.top };
    }

    function updateDraggedAngle(pt) {
      const dx = pt.x - dragState.cx;
      const dy = dragState.cy - pt.y;
      if (dy < 6 && Math.abs(dx) < 6) return;
      const deg = Math.round(UI.clamp((Math.atan2(dx, Math.max(6, dy)) * 180) / Math.PI, ANGLE_MIN, ANGLE_MAX));
      if (dragState.active === "s1") state.theta1 = deg;
      else if (dragState.active === "s2") state.theta2 = deg;
      onParamChange();
    }

    fieldCanvas.addEventListener("pointerdown", function (ev) {
      const pt = pointerPos(ev);
      let chosen = null;
      let bestDist = 26;
      for (let i = 0; i < dragState.handles.length; i++) {
        const h = dragState.handles[i];
        const dist = Math.hypot(pt.x - h.x, pt.y - h.y);
        if (dist < bestDist) {
          bestDist = dist;
          chosen = h.id;
        }
      }
      if (!chosen) return;
      dragState.active = chosen;
      fieldWrap.classList.add("is-dragging");
      if (fieldCanvas.setPointerCapture) fieldCanvas.setPointerCapture(ev.pointerId);
      updateDraggedAngle(pt);
    });

    fieldCanvas.addEventListener("pointermove", function (ev) {
      if (!dragState.active) return;
      updateDraggedAngle(pointerPos(ev));
    });

    function endDrag(ev) {
      if (!dragState.active) return;
      dragState.active = null;
      fieldWrap.classList.remove("is-dragging");
      if (fieldCanvas.releasePointerCapture && ev && ev.pointerId !== undefined) {
        try { fieldCanvas.releasePointerCapture(ev.pointerId); } catch (_e) {}
      }
      render(false);
    }

    fieldCanvas.addEventListener("pointerup", endDrag);
    fieldCanvas.addEventListener("pointercancel", endDrag);

    // Re-render canvases cleanly on window resize
    let redrawTimer = null;
    root.addEventListener("resize", function () {
      if (redrawTimer) clearTimeout(redrawTimer);
      redrawTimer = setTimeout(function () { render(false); }, 60);
    });

    syncAllLabels();
    render(true);
  }

  if (typeof document !== "undefined") {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", mount);
    } else {
      mount();
    }
  }

  // Export testable pure math helpers if loaded in Node
  root.DOALabCore = {
    computeGccPhatOuterPair: computeGccPhatOuterPair,
    computeNarrowbandSubspace: computeNarrowbandSubspace,
    computeMdlSourceCount: computeMdlSourceCount,
    evaluateErrors: evaluateErrors,
    PRESETS: PRESETS
  };
})(typeof window !== "undefined" ? window : globalThis);
