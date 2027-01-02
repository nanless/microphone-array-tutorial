/* P0 Interactive Lab: DOA Estimation & Spatial Spectrum Sandbox.
 * Defaults to real multi-channel recordings (LOCATA / RealMAN / STARSS23 / DEMAND)
 * loaded locally via LabDSP.loadRealAudioBundle('real_audio/MANIFEST.json'),
 * running broadband GCC-PHAT / SRP-PHAT and STFT covariance CBF / MVDR / MUSIC
 * with real 4-channel listening comparison. Also retains an explicit ideal
 * physical-geometry comparison mode for coherent-reflection / grating-lobe study.
 */
(function (root) {
  "use strict";

  const DSP = root.LabDSP;
  const UI = root.LabUI;

  const LAB_ID = "doa";
  const SR = 16000;
  const F0 = 2400.0;
  const SPACING_M = 0.045;
  const SNAPSHOTS = 200;
  const ANGLE_MIN = -80;
  const ANGLE_MAX = 80;
  const ANGLE_STEP = 0.5;
  const MANIFEST_URL = "real_audio/MANIFEST.json";

  // Verified local real multi-channel WAV catalog (fallback if MANIFEST.json omits lab grouping)
  const REAL_RECORDING_FALLBACKS = [
    {
      id: "locata_t1_4ch",
      url: "real_audio/locata_t1_4ch.wav",
      labelZh: "LOCATA Task 1 · DICIT 4 麦单静源实录",
      labelEn: "LOCATA Task 1 · DICIT 4-Mic Static Single Source",
      dataset: "LOCATA Challenge (Task 1, DICIT 4-mic linear sub-array)",
      license: "ODC-By 1.0",
      geometry: "ula",
      defaultDCm: 4.0,
      defaultKHat: 1,
      noteZh: "真实会议室单说话人静止实录（4 麦线阵子阵，真实混响与直达波）。",
      noteEn: "Real room recording of a single static speaker (4-mic linear sub-array with natural reverberation)."
    },
    {
      id: "locata_t2_4ch",
      url: "real_audio/locata_t2_4ch.wav",
      labelZh: "LOCATA Task 2 · DICIT 4 麦双静源实录",
      labelEn: "LOCATA Task 2 · DICIT 4-Mic Dual Static Sources",
      dataset: "LOCATA Challenge (Task 2, DICIT 4-mic linear sub-array)",
      license: "ODC-By 1.0",
      geometry: "ula",
      defaultDCm: 4.0,
      defaultKHat: 2,
      noteZh: "真实会议室双静源并发实录，建议设 K̂ = 2 对比 CBF/MVDR/MUSIC 的双峰分辨力。",
      noteEn: "Real room recording of two simultaneous static talkers; set K̂ = 2 to compare dual-peak resolution."
    },
    {
      id: "realman_static_4ch",
      url: "real_audio/realman_static_4ch.wav",
      labelZh: "RealMAN · 4 麦中文真实室内实录",
      labelEn: "RealMAN · 4-Mic Mandarin Real Indoor Recording",
      dataset: "RealMAN (Real Recorded and Annotated Microphone Array Dataset)",
      license: "CC BY 4.0",
      geometry: "ula",
      defaultDCm: 4.5,
      defaultKHat: 1,
      noteZh: "真实中文普通话 4 麦室内阵列实录，可听见真实房间混响下波束增强效果。",
      noteEn: "Real indoor Mandarin 4-mic array recording for live beamforming listening comparison."
    },
    {
      id: "starss23_foa_4ch",
      url: "real_audio/starss23_foa_4ch.wav",
      labelZh: "STARSS23 · FOA 四通道真实立体声场",
      labelEn: "STARSS23 · FOA 4-Ch Real Ambisonic Soundfield",
      dataset: "STARSS23 (Sony-TAu Realistic Spatial Soundscapes 2023)",
      license: "MIT / Non-Commercial Research",
      geometry: "foa",
      defaultDCm: 4.5,
      defaultKHat: 1,
      noteZh: "一阶 Ambisonics（FOA：W/Y/Z/X）真实立体声场，采用球谐导向矢量与声强谱分析。",
      noteEn: "First-Order Ambisonics (FOA: W/Y/Z/X) real soundfield analyzed via spherical-harmonic steering."
    },
    {
      id: "demand_omeeting_4ch",
      url: "real_audio/demand_omeeting_4ch.wav",
      labelZh: "DEMAND · 会议室 4 麦真实环境噪声",
      labelEn: "DEMAND · Office Meeting Room 4-Mic Real Noise",
      dataset: "DEMAND (Diverse Environments Multichannel Acoustic Noise Database)",
      license: "CC BY-SA 3.0",
      geometry: "ula",
      defaultDCm: 5.0,
      defaultKHat: 1,
      noteZh: "真实会议室多通道扩散噪声场，适合观察无主导点源时空间谱与特征值分布。",
      noteEn: "Real meeting-room multichannel diffuse noise showing flattened spectra and near-flat eigenvalues."
    },
    {
      id: "demand_tcar_4ch",
      url: "real_audio/demand_tcar_4ch.wav",
      labelZh: "DEMAND · 车内行驶 4 麦真实噪声",
      labelEn: "DEMAND · In-Car Driving 4-Mic Real Noise",
      dataset: "DEMAND (Diverse Environments Multichannel Acoustic Noise Database)",
      license: "CC BY-SA 3.0",
      geometry: "ula",
      defaultDCm: 5.0,
      defaultKHat: 1,
      noteZh: "真实行驶车厢 4 麦噪声实录，体现真实低频空间相干与非点源干扰特征。",
      noteEn: "Real in-vehicle 4-mic cabin noise illustrating low-frequency spatial coherence."
    }
  ];

  const PARAM_SCHEMA = {
    sourceMode: { type: "string", default: "real", options: ["real", "ideal"] },
    clip: { type: "string", default: "locata_t1_4ch" },
    winSec: { type: "number", default: -1, min: -1, max: 30 },
    theta1: { type: "number", default: -25, min: -80, max: 80 },
    s2On: { type: "boolean", default: false },
    theta2: { type: "number", default: 28, min: -80, max: 80 },
    coherent: { type: "boolean", default: false },
    snr: { type: "number", default: 18, min: -10, max: 30 },
    m: { type: "number", default: 6, min: 2, max: 8, integer: true },
    kHat: { type: "number", default: 1, min: 1, max: 4, integer: true },
    f0: { type: "number", default: 2400, min: 800, max: 6000, integer: true },
    dCm: { type: "number", default: 4.0, min: 2.0, max: 12.0 }
  };

  const PRESETS = [
    {
      id: "real_locata1",
      labelZh: "真实单源：LOCATA T1",
      labelEn: "Real Single: LOCATA T1",
      values: { sourceMode: "real", clip: "locata_t1_4ch", winSec: -1, kHat: 1, f0: 2400, dCm: 4.0 }
    },
    {
      id: "real_locata2",
      labelZh: "真实双源：LOCATA T2",
      labelEn: "Real Dual: LOCATA T2",
      values: { sourceMode: "real", clip: "locata_t2_4ch", winSec: -1, kHat: 2, f0: 2400, dCm: 4.0 }
    },
    {
      id: "real_mandarin",
      labelZh: "真实中文：RealMAN 4麦",
      labelEn: "Real Mandarin: RealMAN",
      values: { sourceMode: "real", clip: "realman_static_4ch", winSec: -1, kHat: 1, f0: 2400, dCm: 4.5 }
    },
    {
      id: "real_foa",
      labelZh: "真实声场：STARSS23 FOA",
      labelEn: "Real FOA: STARSS23",
      values: { sourceMode: "real", clip: "starss23_foa_4ch", winSec: -1, kHat: 1, f0: 2400, dCm: 4.5 }
    },
    {
      id: "superres",
      labelZh: "理论对照：近距超分辨",
      labelEn: "Ideal Model: Super-Resolution",
      values: { sourceMode: "ideal", theta1: -8, s2On: true, theta2: 8, coherent: false, snr: 20, m: 6, kHat: 2, f0: 3000, dCm: 4.5 }
    },
    {
      id: "coherent",
      labelZh: "理论对照：相干秩塌陷",
      labelEn: "Ideal Model: Coherent Collapse",
      values: { sourceMode: "ideal", theta1: -24, s2On: true, theta2: 32, coherent: true, snr: 20, m: 6, kHat: 2, f0: 3000, dCm: 4.5 }
    },
    {
      id: "aliasing",
      labelZh: "理论对照：栅瓣混叠 d > λ/2",
      labelEn: "Ideal Model: Grating Lobes (d > λ/2)",
      values: { sourceMode: "ideal", theta1: -25, s2On: false, theta2: 28, coherent: false, snr: 20, m: 6, kHat: 1, f0: 4500, dCm: 9.0 }
    }
  ];

  // Angle scan grid (-80..80 in 0.5 deg steps = 321 points)
  const SCAN_DEGREES = [];
  const SCAN_RAD = [];
  for (let d = ANGLE_MIN; d <= ANGLE_MAX + 1e-9; d += ANGLE_STEP) {
    SCAN_DEGREES.push(d);
    SCAN_RAD.push((d * Math.PI) / 180);
  }

  /* ---------- Pure Physical Broadband Impulse/Noise Probe for Ideal Geometry Mode Only ---------- */
  const IDEAL_GCC_LEN = 4096;
  const IDEAL_AUDIO_LEN = Math.round(1.6 * SR);

  function buildIdealBroadbandProbe(seed, length) {
    // Band-limited deterministic test burst (explicitly NOT speech) for pure physical geometry GCC-PHAT
    const out = new Float64Array(length);
    const rng = DSP.mulberry32(seed);
    let lp = 0;
    for (let i = 0; i < length; i++) {
      const t = i / SR;
      const cyc = (t * 2.5) % 1.0;
      const env = cyc < 0.65 ? Math.sin((Math.PI * cyc) / 0.65) : 0.08;
      const w = DSP.randn(rng);
      lp = 0.45 * lp + 0.55 * w;
      out[i] = 0.42 * env * lp;
    }
    return out;
  }

  let _idealProbe1 = null;
  let _idealProbe2 = null;
  function getIdealProbes() {
    if (!_idealProbe1) {
      _idealProbe1 = buildIdealBroadbandProbe(5101, IDEAL_AUDIO_LEN);
      _idealProbe2 = buildIdealBroadbandProbe(6211, IDEAL_AUDIO_LEN);
    }
    return { p1: _idealProbe1, p2: _idealProbe2 };
  }

  /* ---------- Shared Subspace / Peak / MDL Math ---------- */
  function computeMdlSourceCount(eigenvaluesDesc, snapshots) {
    const M = eigenvaluesDesc.length;
    const N = Math.max(8, snapshots);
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
      const score = N * tailLen * gap + 0.5 * k * (2 * M - k) * Math.log(N);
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

  function steeringVectorForMode(isFoa, positions, freqHz, azimuthRad) {
    if (isFoa) {
      // ACN/SN3D First-Order Ambisonics [W, Y, Z, X] with broadside +x front, +theta right (-y)
      const M = positions.length;
      const re = new Float64Array(M);
      const im = new Float64Array(M);
      const invSqrt2 = Math.SQRT1_2;
      if (M >= 1) re[0] = invSqrt2;
      if (M >= 2) re[1] = -Math.sin(azimuthRad) * invSqrt2;
      if (M >= 3) re[2] = 0.0;
      if (M >= 4) re[3] = Math.cos(azimuthRad) * invSqrt2;
      return { re: re, im: im };
    }
    return DSP.steeringVector(positions, freqHz, azimuthRad, { refIndex: 0 });
  }

  function evalSpectraFromEigen(eig, M, kEff, isFoa, positions, freqHz) {
    const vals = eig.values;
    const vecRe = eig.vecRe;
    const vecIm = eig.vecIm;
    let trace = 0;
    for (let i = 0; i < M; i++) trace += Math.max(0, vals[i]);
    const diagLoad = Math.max(0.03 * (trace / M), 1e-9);

    const nAng = SCAN_DEGREES.length;
    const cbfRaw = new Float64Array(nAng);
    const mvdrRaw = new Float64Array(nAng);
    const musicRaw = new Float64Array(nAng);

    for (let idx = 0; idx < nAng; idx++) {
      const sv = steeringVectorForMode(isFoa, positions, freqHz, SCAN_RAD[idx]);
      const ar = sv.re;
      const ai = sv.im;
      let aNorm2 = 0;
      for (let m = 0; m < M; m++) aNorm2 += ar[m] * ar[m] + ai[m] * ai[m];
      aNorm2 = Math.max(aNorm2, 1e-12);

      let cbfSum = 0;
      let mvdrDen = 0;
      let musicDen = 0;

      for (let c = 0; c < M; c++) {
        // proj = u_c^H a
        let pRe = 0;
        let pIm = 0;
        for (let r = 0; r < M; r++) {
          const ur = vecRe[r * M + c];
          const ui = vecIm[r * M + c];
          pRe += ur * ar[r] + ui * ai[r];
          pIm += ur * ai[r] - ui * ar[r];
        }
        const proj2 = pRe * pRe + pIm * pIm;
        const lam = Math.max(vals[c], 0);
        cbfSum += lam * proj2;
        mvdrDen += proj2 / (lam + diagLoad);
        if (c >= kEff) musicDen += proj2;
      }

      cbfRaw[idx] = Math.max(cbfSum / (aNorm2 * aNorm2), 1e-15);
      mvdrRaw[idx] = aNorm2 / Math.max(mvdrDen, 1e-15);
      musicRaw[idx] = aNorm2 / Math.max(musicDen, 1e-12);
    }

    return { cbfRaw: cbfRaw, mvdrRaw: mvdrRaw, musicRaw: musicRaw };
  }

  /* ---------- Real Multi-Channel WAV DOA Engine (GCC-PHAT, SRP-PHAT, CBF, MVDR, MUSIC) ---------- */
  function findMostActiveWindowStart(channels, sampleRate, winSec) {
    const N = channels[0].length;
    const winLen = Math.min(N, Math.round(winSec * sampleRate));
    if (N <= winLen) return 0;
    const step = Math.max(1, Math.round(0.1 * sampleRate));
    let bestStart = 0;
    let bestEnergy = -1;
    for (let s = 0; s + winLen <= N; s += step) {
      let e = 0;
      for (let i = s; i < s + winLen; i += 4) {
        const v = channels[0][i];
        e += v * v;
      }
      if (e > bestEnergy) {
        bestEnergy = e;
        bestStart = s;
      }
    }
    return bestStart / sampleRate;
  }

  function computeRealSrpAndGcc(segChannels, positions, sampleRate, isFoa, kHat) {
    const M = segChannels.length;
    const N = segChannels[0].length;
    const nAng = SCAN_DEGREES.length;

    if (isFoa) {
      // Broadband First-Order Ambisonics steered cardioid energy & active intensity
      const srpCurve = new Float64Array(nAng);
      const gccCurve = new Float64Array(nAng);
      const W = segChannels[0];
      const Y = M > 1 ? segChannels[1] : new Float32Array(N);
      const X = M > 3 ? segChannels[3] : (M > 2 ? segChannels[2] : new Float32Array(N));
      let eW = 0, eX = 0, eY = 0, cWX = 0, cWY = 0, cXY = 0;
      for (let n = 0; n < N; n++) {
        const w = W[n], x = X[n], y = Y[n];
        eW += w * w;
        eX += x * x;
        eY += y * y;
        cWX += w * x;
        cWY += w * y;
        cXY += x * y;
      }
      const normI = Math.max(Math.hypot(cWX, cWY), 1e-12);
      let srpMax = -Infinity;
      let srpMin = Infinity;
      for (let i = 0; i < nAng; i++) {
        const cosT = Math.cos(SCAN_RAD[i]);
        const sinT = Math.sin(SCAN_RAD[i]);
        // Supercardioid-like directional power: E[(W + cosT*X - sinT*Y)^2]
        const p = eW + cosT * cosT * eX + sinT * sinT * eY + 2 * cosT * cWX - 2 * sinT * cWY - 2 * cosT * sinT * cXY;
        srpCurve[i] = p;
        if (p > srpMax) srpMax = p;
        if (p < srpMin) srpMin = p;
        // Active intensity projection
        gccCurve[i] = (cosT * cWX - sinT * cWY) / normI;
      }
      const span = Math.max(srpMax - srpMin, 1e-12);
      for (let i = 0; i < nAng; i++) {
        srpCurve[i] = (srpCurve[i] - srpMin) / span;
      }
      const peaks = findPeaks(SCAN_DEGREES, srpCurve, Math.max(1, kHat), 10, 0.45);
      return {
        srpCurve: srpCurve,
        outerGccCurve: gccCurve,
        peaks: peaks,
        baseline: 0,
        maxTauMs: 0,
        numPairs: 1,
        isFoa: true
      };
    }

    // ULA real multi-channel SRP-PHAT across all M*(M-1)/2 pairs + outer pair GCC-PHAT
    const frameLen = 1024;
    const hop = 256;
    const interp = 4;
    const nfftInterp = frameLen * interp;
    const half = frameLen >> 1;
    const win = DSP.hannWindow(frameLen, false);
    const numFrames = N >= frameLen ? Math.floor((N - frameLen) / hop) + 1 : 1;

    // Precompute FFTs per channel per frame
    const specRe = new Array(M);
    const specIm = new Array(M);
    const bufRe = new Float64Array(frameLen);
    const bufIm = new Float64Array(frameLen);
    const binLen = half + 1;
    for (let m = 0; m < M; m++) {
      specRe[m] = new Float64Array(numFrames * binLen);
      specIm[m] = new Float64Array(numFrames * binLen);
      const sig = segChannels[m];
      for (let f = 0; f < numFrames; f++) {
        const start = f * hop;
        bufRe.fill(0);
        bufIm.fill(0);
        const lim = Math.min(frameLen, N - start);
        for (let i = 0; i < lim; i++) bufRe[i] = sig[start + i] * win[i];
        DSP.fftInPlace(bufRe, bufIm, false);
        const off = f * binLen;
        for (let k = 0; k <= half; k++) {
          specRe[m][off + k] = bufRe[k];
          specIm[m][off + k] = bufIm[k];
        }
      }
    }

    const srpCurve = new Float64Array(nAng);
    const outerGccCurve = new Float64Array(nAng);
    const G_re = new Float64Array(nfftInterp);
    const G_im = new Float64Array(nfftInterp);
    const srInterp = sampleRate * interp;
    let numPairs = 0;

    for (let p = 0; p < M - 1; p++) {
      for (let q = p + 1; q < M; q++) {
        numPairs++;
        G_re.fill(0);
        G_im.fill(0);
        // Frame-averaged cross-power spectrum
        const cRe = new Float64Array(binLen);
        const cIm = new Float64Array(binLen);
        let maxMag = 0;
        for (let k = 0; k <= half; k++) {
          let sr = 0, si = 0;
          for (let f = 0; f < numFrames; f++) {
            const idx = f * binLen + k;
            const pr = specRe[p][idx], pi = specIm[p][idx];
            const qr = specRe[q][idx], qi = specIm[q][idx];
            // X_p * conj(X_q)
            sr += pr * qr + pi * qi;
            si += pi * qr - pr * qi;
          }
          cRe[k] = sr;
          cIm[k] = si;
          const mag = Math.hypot(sr, si);
          if (mag > maxMag) maxMag = mag;
        }
        const floor = Math.max(0.02 * maxMag, 1e-18);
        for (let k = 0; k <= half; k++) {
          const freq = (k * sampleRate) / frameLen;
          if (freq < 220 || freq > 5600) continue;
          const mag = Math.hypot(cRe[k], cIm[k]) + floor;
          const pr = cRe[k] / mag;
          const pi = cIm[k] / mag;
          G_re[k] = pr;
          G_im[k] = pi;
          if (k > 0 && k < half) {
            G_re[nfftInterp - k] = pr;
            G_im[nfftInterp - k] = -pi;
          }
        }
        DSP.fftInPlace(G_re, G_im, true);

        const pairBase = positions[q].x - positions[p].x;
        const isOuter = (p === 0 && q === M - 1);
        for (let i = 0; i < nAng; i++) {
          const tau = (pairBase * Math.sin(SCAN_RAD[i])) / DSP.SPEED_OF_SOUND;
          const lagIdx = tau * srInterp;
          const i0 = Math.floor(lagIdx);
          const frac = lagIdx - i0;
          const idx0 = ((i0 % nfftInterp) + nfftInterp) % nfftInterp;
          const idx1 = (idx0 + 1) % nfftInterp;
          const val = G_re[idx0] * (1 - frac) + G_re[idx1] * frac;
          srpCurve[i] += val;
          if (isOuter) outerGccCurve[i] = val;
        }
      }
    }

    let srpPeak = -Infinity;
    let gccPeak = -Infinity;
    for (let i = 0; i < nAng; i++) {
      if (srpCurve[i] > srpPeak) srpPeak = srpCurve[i];
      if (outerGccCurve[i] > gccPeak) gccPeak = outerGccCurve[i];
    }
    const srpScale = srpPeak > 1e-9 ? 1.0 / srpPeak : 1.0;
    const gccScale = gccPeak > 1e-9 ? 1.0 / gccPeak : 1.0;
    for (let i = 0; i < nAng; i++) {
      srpCurve[i] *= srpScale;
      outerGccCurve[i] *= gccScale;
    }

    const baseline = positions[M - 1].x - positions[0].x;
    const peaks = findPeaks(SCAN_DEGREES, srpCurve, Math.max(1, kHat), 8, 0.55);
    return {
      srpCurve: srpCurve,
      outerGccCurve: outerGccCurve,
      peaks: peaks,
      baseline: baseline,
      maxTauMs: (baseline / DSP.SPEED_OF_SOUND) * 1000,
      numPairs: numPairs,
      isFoa: false
    };
  }

  function computeRealSubspace(segChannels, positions, sampleRate, state, isFoa) {
    const M = segChannels.length;
    const f0 = Number.isFinite(state.f0) ? state.f0 : F0;
    const spacingM = Number.isFinite(state.dCm) ? (state.dCm / 100.0) : SPACING_M;
    const fftSize = 512;
    const hopSize = 128;
    const stfts = [];
    for (let m = 0; m < M; m++) {
      stfts.push(DSP.stft(segChannels[m], { fftSize: fftSize, hopSize: hopSize }));
    }
    const numFrames = stfts[0].numFrames;
    const numBins = stfts[0].numBins;

    // Select active energy frames (top 70% or above -25 dB of max frame energy)
    const frameE = new Float64Array(numFrames);
    let maxFrameE = 0;
    for (let f = 0; f < numFrames; f++) {
      let e = 0;
      const off = f * numBins;
      for (let k = 6; k < numBins - 4; k++) {
        const re = stfts[0].re[off + k];
        const im = stfts[0].im[off + k];
        e += re * re + im * im;
      }
      frameE[f] = e;
      if (e > maxFrameE) maxFrameE = e;
    }
    const activeFrames = [];
    const eThr = maxFrameE * 0.005;
    for (let f = 0; f < numFrames; f++) {
      if (frameE[f] >= eThr) activeFrames.push(f);
    }
    if (activeFrames.length < 4) {
      activeFrames.length = 0;
      for (let f = 0; f < numFrames; f++) activeFrames.push(f);
    }

    const kCenter = UI.clamp(Math.round((f0 * fftSize) / sampleRate), 4, numBins - 5);
    const kMin = Math.max(4, kCenter - 3);
    const kMax = Math.min(numBins - 4, kCenter + 3);
    const kEff = Math.min(state.kHat, M - 1);

    const nAng = SCAN_DEGREES.length;
    const cbfAcc = new Float64Array(nAng);
    const mvdrAcc = new Float64Array(nAng);
    const musicAcc = new Float64Array(nAng);
    const eigAcc = new Float64Array(M);
    let weightSum = 0;

    const R_re = new Float64Array(M * M);
    const R_im = new Float64Array(M * M);
    const xRe = new Float64Array(M);
    const xIm = new Float64Array(M);

    for (let k = kMin; k <= kMax; k++) {
      R_re.fill(0);
      R_im.fill(0);
      for (let fi = 0; fi < activeFrames.length; fi++) {
        const f = activeFrames[fi];
        const idx = f * numBins + k;
        for (let m = 0; m < M; m++) {
          xRe[m] = stfts[m].re[idx];
          xIm[m] = stfts[m].im[idx];
        }
        for (let i = 0; i < M; i++) {
          for (let j = 0; j < M; j++) {
            R_re[i * M + j] += xRe[i] * xRe[j] + xIm[i] * xIm[j];
            R_im[i * M + j] += xIm[i] * xRe[j] - xRe[i] * xIm[j];
          }
        }
      }
      const invF = 1.0 / activeFrames.length;
      let tr = 0;
      for (let idx = 0; idx < M * M; idx++) {
        R_re[idx] *= invF;
        R_im[idx] *= invF;
      }
      for (let m = 0; m < M; m++) tr += R_re[m * M + m];
      const normScale = tr > 1e-18 ? (M / tr) : 1.0;
      for (let idx = 0; idx < M * M; idx++) {
        R_re[idx] *= normScale;
        R_im[idx] *= normScale;
      }

      const eig = DSP.hermitianEigen(R_re, R_im, M);
      const binWeight = Math.max(tr, 1e-12);
      weightSum += binWeight;
      for (let m = 0; m < M; m++) eigAcc[m] += binWeight * Math.max(eig.values[m], 1e-12);

      const freqHz = (k * sampleRate) / fftSize;
      const sp = evalSpectraFromEigen(eig, M, kEff, isFoa, positions, freqHz);
      for (let a = 0; a < nAng; a++) {
        cbfAcc[a] += binWeight * sp.cbfRaw[a];
        mvdrAcc[a] += binWeight * sp.mvdrRaw[a];
        musicAcc[a] += binWeight * sp.musicRaw[a];
      }
    }

    const invW = weightSum > 0 ? 1.0 / weightSum : 1.0;
    for (let m = 0; m < M; m++) eigAcc[m] *= invW;

    let maxCbf = 1e-15, maxMvdr = 1e-15;
    for (let a = 0; a < nAng; a++) {
      cbfAcc[a] *= invW;
      mvdrAcc[a] *= invW;
      musicAcc[a] *= invW;
      if (cbfAcc[a] > maxCbf) maxCbf = cbfAcc[a];
      if (mvdrAcc[a] > maxMvdr) maxMvdr = mvdrAcc[a];
    }

    const bartlettDb = new Float64Array(nAng);
    const mvdrDb = new Float64Array(nAng);
    const musicDb = new Float64Array(nAng);
    let musicMinDb = Infinity;
    let musicMaxDb = -Infinity;
    for (let a = 0; a < nAng; a++) {
      bartlettDb[a] = Math.max(-35, 10 * Math.log10(Math.max(cbfAcc[a] / maxCbf, 1e-6)));
      mvdrDb[a] = Math.max(-35, 10 * Math.log10(Math.max(mvdrAcc[a] / maxMvdr, 1e-6)));
      const mDb = UI.clamp(10 * Math.log10(Math.max(musicAcc[a], 1.0)), 0, 40);
      musicDb[a] = mDb;
      if (mDb < musicMinDb) musicMinDb = mDb;
      if (mDb > musicMaxDb) musicMaxDb = mDb;
    }

    const noiseFloorEst = eigAcc[M - 1];
    const mdlK = computeMdlSourceCount(eigAcc, Math.min(activeFrames.length, 60));
    const peakCap = Math.max(1, state.kHat);
    const bartPeaks = findPeaks(SCAN_DEGREES, bartlettDb, peakCap, 8, 10);
    const mvdrPeaks = findPeaks(SCAN_DEGREES, mvdrDb, peakCap, 7, 12);
    const musicPeaks = findPeaks(SCAN_DEGREES, musicDb, Math.max(kEff, peakCap), 7, 16);

    const lambda = DSP.SPEED_OF_SOUND / f0;
    const dOverLambda = isFoa ? 0 : (spacingM / lambda);
    const rayleighDeg = isFoa ? 65.0 : ((0.89 * lambda / (M * spacingM)) * (180 / Math.PI));

    return {
      eigenvalues: eigAcc,
      noiseVar: noiseFloorEst,
      kEff: kEff,
      mdlK: mdlK,
      bartlettDb: bartlettDb,
      mvdrDb: mvdrDb,
      musicDb: musicDb,
      musicSpanDb: musicMaxDb - musicMinDb,
      bartPeaks: bartPeaks,
      mvdrPeaks: mvdrPeaks,
      musicPeaks: musicPeaks,
      rayleighDeg: rayleighDeg,
      f0: f0,
      spacingM: spacingM,
      lambda: lambda,
      dOverLambda: dOverLambda,
      gratingLobes: [],
      activeFrameCount: activeFrames.length,
      isFoa: isFoa
    };
  }

  /* ---------- Build Playable Real-Audio Beamforming Comparison Tracks ---------- */
  function buildRealAudioTracks(wavPayload, positions, steerDeg, isFoa) {
    const M = wavPayload.channels.length;
    const sr = wavPayload.sampleRate;
    const maxSamples = Math.min(wavPayload.numFrames, Math.round(5.0 * sr));
    const chs = [];
    for (let m = 0; m < M; m++) chs.push(wavPayload.channels[m].subarray(0, maxSamples));

    const steerRad = (steerDeg * Math.PI) / 180;
    const dsb = new Float64Array(maxSamples);
    let stereoL = chs[0];
    let stereoR = chs[M - 1];

    if (isFoa) {
      const cosT = Math.cos(steerRad);
      const sinT = Math.sin(steerRad);
      const W = chs[0];
      const Y = M > 1 ? chs[1] : new Float32Array(maxSamples);
      const X = M > 3 ? chs[3] : (M > 2 ? chs[2] : new Float32Array(maxSamples));
      const leftFoa = new Float32Array(maxSamples);
      const rightFoa = new Float32Array(maxSamples);
      for (let i = 0; i < maxSamples; i++) {
        dsb[i] = 0.5 * W[i] + 0.5 * (cosT * X[i] - sinT * Y[i]);
        leftFoa[i] = 0.65 * W[i] + 0.55 * Y[i];
        rightFoa[i] = 0.65 * W[i] - 0.55 * Y[i];
      }
      stereoL = leftFoa;
      stereoR = rightFoa;
    } else {
      const steerDelays = DSP.planeWaveDelays(positions, steerRad, { refIndex: 0 });
      let maxDelay = -Infinity;
      for (let m = 0; m < M; m++) if (steerDelays[m] > maxDelay) maxDelay = steerDelays[m];
      for (let m = 0; m < M; m++) {
        const compSamples = (maxDelay - steerDelays[m]) * sr;
        const aligned = DSP.fractionalDelay(chs[m], compSamples, 6);
        for (let i = 0; i < maxSamples; i++) dsb[i] += aligned[i] / M;
      }
    }

    // Frequency-domain regularized MVDR beamforming on real 4-ch audio (FFT=512, hop=128)
    const fftSize = 512;
    const hop = 128;
    const numBins = (fftSize >> 1) + 1;
    const win = DSP.hannWindow(fftSize, false);
    const stfts = [];
    for (let m = 0; m < M; m++) stfts.push(DSP.stft(chs[m], { fftSize: fftSize, hopSize: hop, window: win }));
    const numFrames = stfts[0].numFrames;

    // Precompute MVDR weights per frequency bin via Hermitian eigendecomposition
    const wRe = new Float64Array(numBins * M);
    const wIm = new Float64Array(numBins * M);
    const R_re = new Float64Array(M * M);
    const R_im = new Float64Array(M * M);
    const xRe = new Float64Array(M);
    const xIm = new Float64Array(M);

    for (let k = 0; k < numBins; k++) {
      const freqHz = (k * sr) / fftSize;
      const sv = steeringVectorForMode(isFoa, positions, freqHz, steerRad);
      const ar = sv.re;
      const ai = sv.im;
      if (k === 0 || k === numBins - 1) {
        for (let m = 0; m < M; m++) {
          wRe[k * M + m] = ar[m] / M;
          wIm[k * M + m] = ai[m] / M;
        }
        continue;
      }
      R_re.fill(0);
      R_im.fill(0);
      for (let f = 0; f < numFrames; f++) {
        const idx = f * numBins + k;
        for (let m = 0; m < M; m++) {
          xRe[m] = stfts[m].re[idx];
          xIm[m] = stfts[m].im[idx];
        }
        for (let i = 0; i < M; i++) {
          for (let j = 0; j < M; j++) {
            R_re[i * M + j] += xRe[i] * xRe[j] + xIm[i] * xIm[j];
            R_im[i * M + j] += xIm[i] * xRe[j] - xRe[i] * xIm[j];
          }
        }
      }
      let tr = 0;
      for (let m = 0; m < M; m++) tr += R_re[m * M + m];
      const diag = Math.max(0.08 * (tr / M), 1e-9);
      const eig = DSP.hermitianEigen(R_re, R_im, M);

      // u = (R + diag I)^{-1} a = sum_c (u_c^H a / (lam_c + diag)) u_c
      const uRe = new Float64Array(M);
      const uIm = new Float64Array(M);
      for (let c = 0; c < M; c++) {
        let pRe = 0, pIm = 0;
        for (let r = 0; r < M; r++) {
          const vr = eig.vecRe[r * M + c];
          const vi = eig.vecIm[r * M + c];
          pRe += vr * ar[r] + vi * ai[r];
          pIm += vr * ai[r] - vi * ar[r];
        }
        const invLam = 1.0 / (Math.max(eig.values[c], 0) + diag);
        const sRe = pRe * invLam;
        const sIm = pIm * invLam;
        for (let r = 0; r < M; r++) {
          const vr = eig.vecRe[r * M + c];
          const vi = eig.vecIm[r * M + c];
          uRe[r] += vr * sRe - vi * sIm;
          uIm[r] += vr * sIm + vi * sRe;
        }
      }
      let denom = 0;
      for (let m = 0; m < M; m++) denom += ar[m] * uRe[m] + ai[m] * uIm[m];
      denom = Math.max(denom, 1e-12);
      for (let m = 0; m < M; m++) {
        wRe[k * M + m] = uRe[m] / denom;
        wIm[k * M + m] = uIm[m] / denom;
      }
    }

    // OLA synthesis
    const mvdr = new Float64Array(maxSamples);
    const olaNorm = new Float64Array(maxSamples);
    const bufRe = new Float64Array(fftSize);
    const bufIm = new Float64Array(fftSize);
    for (let f = 0; f < numFrames; f++) {
      bufRe.fill(0);
      bufIm.fill(0);
      for (let k = 0; k < numBins; k++) {
        const idx = f * numBins + k;
        let yRe = 0, yIm = 0;
        for (let m = 0; m < M; m++) {
          const xr = stfts[m].re[idx];
          const xi = stfts[m].im[idx];
          const wr = wRe[k * M + m];
          const wi = wIm[k * M + m];
          // w^H x = (wr - j wi)(xr + j xi)
          yRe += wr * xr + wi * xi;
          yIm += wr * xi - wi * xr;
        }
        bufRe[k] = yRe;
        bufIm[k] = yIm;
        if (k > 0 && k < numBins - 1) {
          bufRe[fftSize - k] = yRe;
          bufIm[fftSize - k] = -yIm;
        }
      }
      DSP.fftInPlace(bufRe, bufIm, true);
      const start = f * hop;
      const lim = Math.min(fftSize, maxSamples - start);
      for (let i = 0; i < lim; i++) {
        mvdr[start + i] += bufRe[i] * win[i];
        olaNorm[start + i] += win[i] * win[i];
      }
    }
    for (let i = 0; i < maxSamples; i++) {
      if (olaNorm[i] > 1e-6) mvdr[i] /= olaNorm[i];
    }

    // Shared peak normalization across all tracks for honest loudness comparison
    let peak = 0;
    for (let i = 0; i < maxSamples; i++) {
      const p = Math.max(Math.abs(chs[0][i]), Math.abs(dsb[i]), Math.abs(mvdr[i]), Math.abs(stereoL[i]), Math.abs(stereoR[i]));
      if (p > peak) peak = p;
    }
    const g = peak > 1e-9 ? 0.86 / peak : 1.0;

    const m1Out = new Float32Array(maxSamples);
    const dsbOut = new Float32Array(maxSamples);
    const mvdrOut = new Float32Array(maxSamples);
    const stLOut = new Float32Array(maxSamples);
    const stROut = new Float32Array(maxSamples);
    for (let i = 0; i < maxSamples; i++) {
      m1Out[i] = chs[0][i] * g;
      dsbOut[i] = dsb[i] * g;
      mvdrOut[i] = mvdr[i] * g;
      stLOut[i] = stereoL[i] * g;
      stROut[i] = stereoR[i] * g;
    }

    return [
      { id: "m1", channels: [m1Out], sampleRate: sr },
      { id: "dsb", channels: [dsbOut], sampleRate: sr },
      { id: "mvdr", channels: [mvdrOut], sampleRate: sr },
      { id: "stereo", channels: [stLOut, stROut], sampleRate: sr }
    ];
  }

  /* ---------- Ideal Physical Geometry Model (Optional Comparison Mode) ---------- */
  function computeGccPhatOuterPair(state, positions) {
    const M = state.m;
    const baseline = positions[M - 1].x - positions[0].x;
    const maxTau = baseline / DSP.SPEED_OF_SOUND;
    const N = IDEAL_GCC_LEN;
    const probes = getIdealProbes();
    const s1Src = probes.p1.subarray(0, N);
    const s2Src = probes.p2.subarray(0, N);

    const az1 = (state.theta1 * Math.PI) / 180;
    const delays1 = DSP.planeWaveDelays(positions, az1, { refIndex: 0 });
    const d1_end = delays1[M - 1] * SR;

    const x0 = new Float64Array(N);
    const xEnd = new Float64Array(N);
    const baseShift = 18;
    const s1_m0 = DSP.fractionalDelay(s1Src, baseShift);
    const s1_me = DSP.fractionalDelay(s1Src, baseShift + d1_end);
    for (let i = 0; i < N; i++) {
      x0[i] = s1_m0[i];
      xEnd[i] = s1_me[i];
    }

    if (state.s2On) {
      const az2 = (state.theta2 * Math.PI) / 180;
      const delays2 = DSP.planeWaveDelays(positions, az2, { refIndex: 0 });
      const d2_end = delays2[M - 1] * SR;
      if (state.coherent) {
        const reflDelaySamples = 0.0065 * SR;
        const r_m0 = DSP.fractionalDelay(s1Src, baseShift + reflDelaySamples);
        const r_me = DSP.fractionalDelay(s1Src, baseShift + reflDelaySamples + d2_end);
        for (let i = 0; i < N; i++) {
          x0[i] += 0.85 * r_m0[i];
          xEnd[i] += 0.85 * r_me[i];
        }
      } else {
        const s2_m0 = DSP.fractionalDelay(s2Src, baseShift);
        const s2_me = DSP.fractionalDelay(s2Src, baseShift + d2_end);
        for (let i = 0; i < N; i++) {
          x0[i] += 0.85 * s2_m0[i];
          xEnd[i] += 0.85 * s2_me[i];
        }
      }
    }

    const s1Rms = DSP.rms(s1_m0);
    const noiseStd = s1Rms * Math.pow(10, -state.snr / 20);
    const rng = DSP.mulberry32(9103);
    for (let i = 0; i < N; i++) {
      x0[i] += noiseStd * DSP.randn(rng);
      xEnd[i] += noiseStd * DSP.randn(rng);
    }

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
    const scale = peakVal > 1e-9 ? 1.0 / peakVal : 1.0;
    for (let i = 0; i < curve.length; i++) curve[i] *= scale;

    const peaks = findPeaks(SCAN_DEGREES, curve, state.s2On ? 2 : 1, 7, 0.55);
    return {
      curve: curve,
      srpCurve: curve,
      outerGccCurve: null,
      peaks: peaks,
      baseline: baseline,
      maxTauMs: maxTau * 1000,
      numPairs: 1,
      isFoa: false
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
    const sp = evalSpectraFromEigen(eig, M, kEff, false, positions, f0);

    const nAng = SCAN_DEGREES.length;
    let maxBart = 1e-15, maxMvdr = 1e-15;
    for (let i = 0; i < nAng; i++) {
      if (sp.cbfRaw[i] > maxBart) maxBart = sp.cbfRaw[i];
      if (sp.mvdrRaw[i] > maxMvdr) maxMvdr = sp.mvdrRaw[i];
    }

    const bartlettDb = new Float64Array(nAng);
    const mvdrDb = new Float64Array(nAng);
    const musicDb = new Float64Array(nAng);
    let musicMinDb = Infinity;
    let musicMaxDb = -Infinity;
    for (let i = 0; i < nAng; i++) {
      bartlettDb[i] = Math.max(-35, 10 * Math.log10(sp.cbfRaw[i] / maxBart));
      mvdrDb[i] = Math.max(-35, 10 * Math.log10(sp.mvdrRaw[i] / maxMvdr));
      const absMusicDb = UI.clamp(10 * Math.log10(sp.musicRaw[i]), 0, 40);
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
            if (glDeg >= ANGLE_MIN && glDeg <= ANGLE_MAX) gratingLobes.push(glDeg);
          }
        }
      }
    }

    const peakCap = (state.s2On ? 2 : 1) + gratingLobes.length;
    const bartPeaks = findPeaks(SCAN_DEGREES, bartlettDb, peakCap, 6, 12);
    const mvdrPeaks = findPeaks(SCAN_DEGREES, mvdrDb, peakCap, 6, 14);
    const musicPeaks = findPeaks(SCAN_DEGREES, musicDb, Math.max(kEff, peakCap), 5, 18);
    const rayleighDeg = (0.89 * lambda / (M * spacingM)) * (180 / Math.PI);

    return {
      eigenvalues: eig.values,
      noiseVar: noiseVar,
      kEff: kEff,
      mdlK: mdlK,
      bartlettDb: bartlettDb,
      mvdrDb: mvdrDb,
      musicDb: musicDb,
      musicSpanDb: musicMaxDb - musicMinDb,
      bartPeaks: bartPeaks,
      mvdrPeaks: mvdrPeaks,
      musicPeaks: musicPeaks,
      rayleighDeg: rayleighDeg,
      f0: f0,
      spacingM: spacingM,
      lambda: lambda,
      dOverLambda: dOverLambda,
      gratingLobes: gratingLobes,
      isFoa: false
    };
  }

  function evaluateErrors(peaks, state) {
    if (state.sourceMode === "real") {
      if (!peaks.length) {
        return { primary: NaN, resolved: false, summaryZh: "无显著峰", summaryEn: "No peak" };
      }
      if (peaks.length === 1) {
        return {
          primary: peaks[0].x,
          resolved: true,
          summaryZh: "主峰 " + UI.fmtSigned(peaks[0].x, 1) + "°",
          summaryEn: "Peak " + UI.fmtSigned(peaks[0].x, 1) + "°"
        };
      }
      return {
        primary: peaks[0].x,
        secondary: peaks[1].x,
        resolved: true,
        summaryZh: UI.fmtSigned(peaks[0].x, 1) + "° / " + UI.fmtSigned(peaks[1].x, 1) + "°",
        summaryEn: UI.fmtSigned(peaks[0].x, 1) + "° / " + UI.fmtSigned(peaks[1].x, 1) + "°"
      };
    }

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

  function buildIdealAudioTracks(state, positions, steerDeg) {
    const M = state.m;
    const probes = getIdealProbes();
    const N = IDEAL_AUDIO_LEN;
    const az1 = (state.theta1 * Math.PI) / 180;
    const delays1 = DSP.planeWaveDelays(positions, az1, { refIndex: 0 });
    const az2 = (state.theta2 * Math.PI) / 180;
    const delays2 = state.s2On ? DSP.planeWaveDelays(positions, az2, { refIndex: 0 }) : null;

    const baseShift = 20;
    const channels = [];
    const s1Rms = DSP.rms(probes.p1);
    const noiseStd = s1Rms * Math.pow(10, -state.snr / 20);
    const rng = DSP.mulberry32(7331);

    for (let m = 0; m < M; m++) {
      const sig = DSP.fractionalDelay(probes.p1, baseShift + delays1[m] * SR, 6);
      if (state.s2On) {
        if (state.coherent) {
          const refl = DSP.fractionalDelay(probes.p1, baseShift + 0.0065 * SR + delays2[m] * SR, 6);
          for (let i = 0; i < N; i++) sig[i] += 0.85 * refl[i];
        } else {
          const s2 = DSP.fractionalDelay(probes.p2, baseShift + delays2[m] * SR, 6);
          for (let i = 0; i < N; i++) sig[i] += 0.85 * s2[i];
        }
      }
      for (let i = 0; i < N; i++) sig[i] += noiseStd * DSP.randn(rng);
      channels.push(sig);
    }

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

    let peak = 0;
    for (let i = 0; i < N; i++) {
      const p = Math.max(Math.abs(channels[0][i]), Math.abs(channels[M - 1][i]), Math.abs(dsb[i]));
      if (p > peak) peak = p;
    }
    const g = peak > 1e-9 ? 0.78 / peak : 1.0;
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
      { id: "mvdr", channels: [dsbOut], sampleRate: SR },
      { id: "stereo", channels: [m1Out, mEndOut], sampleRate: SR }
    ];
  }

  /* ---------- Interactive 2D Soundfield Canvas ---------- */
  function drawSoundfield(canvas, state, result, dragState, recMeta) {
    const info = UI.setupCanvas(canvas, 290);
    const ctx = info.ctx;
    const w = info.w;
    const h = info.h;
    const C = UI.COLORS;

    const cx = w * 0.5;
    const cy = h - 42;
    const maxR = Math.min(w * 0.44, h - 68);

    ctx.fillStyle = C.white;
    ctx.fillRect(0, 0, w, h);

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

    const handles = [];

    if (state.sourceMode === "real") {
      // Real recording radar: show SRP-PHAT, MVDR, and MUSIC estimated arrival rays
      const rayGroups = [
        { peaks: result.gcc.peaks, color: C.blue, dash: [], tag: "SRP", rFrac: 0.90 },
        { peaks: result.sub.mvdrPeaks, color: C.red, dash: [6, 3], tag: "MVDR", rFrac: 0.78 },
        { peaks: result.sub.musicPeaks, color: C.green, dash: [3, 3], tag: "MUSIC", rFrac: 0.66 }
      ];
      for (let g = 0; g < rayGroups.length; g++) {
        const grp = rayGroups[g];
        for (let i = 0; i < grp.peaks.length; i++) {
          const deg = grp.peaks[i].x;
          const rad = (deg * Math.PI) / 180;
          const ex = cx + maxR * grp.rFrac * Math.sin(rad);
          const ey = cy - maxR * grp.rFrac * Math.cos(rad);
          ctx.save();
          ctx.strokeStyle = grp.color;
          ctx.lineWidth = i === 0 ? 2.2 : 1.5;
          if (grp.dash.length) ctx.setLineDash(grp.dash);
          ctx.beginPath();
          ctx.moveTo(cx, cy);
          ctx.lineTo(ex, ey);
          ctx.stroke();
          ctx.setLineDash([]);
          ctx.beginPath();
          ctx.arc(ex, ey, i === 0 ? 5.5 : 4.2, 0, Math.PI * 2);
          ctx.fillStyle = grp.color;
          ctx.fill();
          ctx.lineWidth = 1.5;
          ctx.strokeStyle = C.white;
          ctx.stroke();

          if (i === 0) {
            const pillTxt = grp.tag + " " + UI.fmtSigned(deg, 1) + "°";
            ctx.font = "700 9.5px ui-monospace, SFMono-Regular, Menlo, monospace";
            const tw = ctx.measureText(pillTxt).width + 8;
            const px = UI.clamp(ex - tw / 2, 4, w - tw - 4);
            const py = UI.clamp(ey - 18, 4, cy - 22);
            ctx.fillStyle = "rgba(255,255,255,0.94)";
            ctx.strokeStyle = grp.color;
            ctx.lineWidth = 1;
            ctx.fillRect(px, py, tw, 15);
            ctx.strokeRect(px, py, tw, 15);
            ctx.fillStyle = grp.color;
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.fillText(pillTxt, px + tw / 2, py + 7.5);
          }
          ctx.restore();
        }
      }
    } else {
      // Ideal physical geometry mode with draggable S1/S2 tokens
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

      const srcList = [{ id: "s1", deg: state.theta1, color: C.blue, tag: "S1", rFrac: 0.78 }];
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

        ctx.save();
        ctx.strokeStyle = s.color;
        ctx.lineWidth = 2;
        if (s.id === "s2" && state.coherent) ctx.setLineDash([4, 3]);
        ctx.beginPath();
        ctx.moveTo(sx, sy);
        ctx.lineTo(cx, cy);
        ctx.stroke();
        ctx.restore();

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
    }

    // Microphone array schematic at bottom
    const M = result.positions.length;
    const isFoa = Boolean(result.sub.isFoa);
    if (isFoa) {
      ctx.beginPath();
      ctx.arc(cx, cy, 10, 0, Math.PI * 2);
      ctx.fillStyle = C.graphite;
      ctx.fill();
      ctx.strokeStyle = C.white;
      ctx.lineWidth = 1.8;
      ctx.stroke();
      ctx.fillStyle = C.white;
      ctx.font = "700 8px ui-monospace, SFMono-Regular, Menlo, monospace";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText("FOA", cx, cy + 0.5);
    } else {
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
    }

    ctx.fillStyle = C.muted;
    ctx.font = "11px system-ui, -apple-system, 'PingFang SC', sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "bottom";
    const dCmVal = Number.isFinite(state.dCm) ? state.dCm : (SPACING_M * 100);
    const aperCm = UI.fmt((M - 1) * dCmVal, 1);
    if (state.sourceMode === "real") {
      const titleTxt = recMeta ? UI.pick(recMeta.labelZh, recMeta.labelEn) : "";
      ctx.fillText(
        isFoa
          ? UI.pick("真实 FOA 4 通道声场 · " + titleTxt, "Real 4-Ch FOA Soundfield · " + titleTxt)
          : UI.pick(
              "真实 " + M + " 麦实录（d=" + UI.fmt(dCmVal, 1) + " cm，孔径 " + aperCm + " cm）· 蓝=SRP-PHAT / 红=MVDR / 绿=MUSIC",
              "Real " + M + "-Mic Recording (d=" + UI.fmt(dCmVal, 1) + " cm, aperture " + aperCm + " cm) · Blue=SRP / Red=MVDR / Green=MUSIC"
            ),
        cx,
        h - 4
      );
    } else {
      ctx.fillText(
        UI.pick(
          "理想几何对照 M=" + M + "（间距 " + UI.fmt(dCmVal, 1) + " cm，总孔径 " + aperCm + " cm）· 可拖拽圆点改变来波方位",
          "Ideal Geometry M=" + M + " (" + UI.fmt(dCmVal, 1) + " cm spacing, aperture " + aperCm + " cm) · Drag source dots"
        ),
        cx,
        h - 4
      );
    }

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

    // Optional secondary comparison series (e.g. MVDR over Bartlett, or outer-pair GCC over SRP-PHAT)
    if (opts.secondaryYs) {
      UI.drawLineSeries(ctx, box, xs, opts.secondaryYs, {
        xMin: ANGLE_MIN,
        xMax: ANGLE_MAX,
        yMin: opts.yMin,
        yMax: opts.yMax,
        color: opts.secondaryColor || C.red,
        lineWidth: 1.9,
        dash: opts.secondaryDash || null,
        fillAlpha: 0
      });
    }

    // Ground truth vertical dashed lines (only in ideal geometry mode)
    const markers = [];
    if (state.sourceMode === "ideal") {
      markers.push({
        angle: state.theta1,
        color: C.blue,
        label: "θ₁=" + UI.fmtSigned(state.theta1, 0) + "°"
      });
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
    }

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

    // Top-right mini legend when plotting two curves
    if (opts.legendPrimary && opts.legendSecondary) {
      ctx.save();
      ctx.font = "650 10px system-ui, -apple-system, 'PingFang SC', sans-serif";
      const t1 = opts.legendPrimary;
      const t2 = opts.legendSecondary;
      const w1 = ctx.measureText(t1).width;
      const w2 = ctx.measureText(t2).width;
      const totalW = 16 + w1 + 14 + 16 + w2 + 8;
      let lx = Math.max(box.x, box.x + box.w - totalW);
      const ly = 13;
      ctx.strokeStyle = opts.color;
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      ctx.moveTo(lx, ly);
      ctx.lineTo(lx + 12, ly);
      ctx.stroke();
      ctx.fillStyle = C.ink;
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      ctx.fillText(t1, lx + 15, ly);
      lx += 16 + w1 + 12;

      ctx.strokeStyle = opts.secondaryColor || C.red;
      ctx.lineWidth = 1.9;
      if (opts.secondaryDash) ctx.setLineDash(opts.secondaryDash);
      ctx.beginPath();
      ctx.moveTo(lx, ly);
      ctx.lineTo(lx + 12, ly);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = C.ink;
      ctx.fillText(t2, lx + 15, ly);
      ctx.restore();
    }

    // Draw ground-truth angle pills in top headroom (ideal mode)
    if (markers.length) {
      ctx.save();
      ctx.font = "700 10.5px ui-monospace, SFMono-Regular, Menlo, monospace";
      const pillH = 16;
      const pillY = 5;
      const placed = [];
      for (let i = 0; i < markers.length; i++) {
        const m = markers[i];
        if (m.angle < ANGLE_MIN || m.angle > ANGLE_MAX) continue;
        const anchorX = UI.mapX(m.angle, ANGLE_MIN, ANGLE_MAX, box);
        const wPill = ctx.measureText(m.label).width + 10;
        const x = UI.clamp(anchorX - wPill / 2, box.x, box.x + box.w - wPill);
        placed.push({ anchorX: anchorX, x: x, w: wPill, color: m.color, label: m.label });
      }
      if (placed.length === 2) {
        placed.sort(function (a, b) { return a.anchorX - b.anchorX; });
        const gap = 6;
        const overlap = (placed[0].x + placed[0].w + gap) - placed[1].x;
        if (overlap > 0) {
          const mid = (placed[0].anchorX + placed[1].anchorX) * 0.5;
          let x0 = mid - gap * 0.5 - placed[0].w;
          let x1 = mid + gap * 0.5;
          if (x0 < box.x) { x0 = box.x; x1 = x0 + placed[0].w + gap; }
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
  }

  function drawEigenPlot(canvas, sub) {
    const info = UI.setupCanvas(canvas, 232);
    const ctx = info.ctx;
    const C = UI.COLORS;
    const vals = sub.eigenvalues;
    const M = vals.length;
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

    const slotW = box.w / M;
    const barW = Math.min(36, slotW * 0.58);
    const SUB_DIGITS = ["₀", "₁", "₂", "₃", "₄", "₅", "₆", "₇", "₈", "₉"];
    ctx.font = "700 10px ui-monospace, SFMono-Regular, Menlo, monospace";
    for (let i = 0; i < M; i++) {
      const cxBar = box.x + (i + 0.5) * slotW;
      const topY = UI.mapY(UI.clamp(valsDb[i], yMin, yMax), yMin, yMax, box);
      const barH = box.y + box.h - topY;
      const isSig = i < sub.kEff;
      ctx.fillStyle = isSig ? C.blue : "#9B968C";
      ctx.fillRect(cxBar - barW / 2, topY, barW, barH);

      const valTxt = UI.fmt(valsDb[i], 1);
      const valW = ctx.measureText(valTxt).width;
      let valY = Math.max(box.y + 12, topY - 3);
      let insideBar = false;
      if (Math.abs(topY - ny) < 14) {
        const raisedY = Math.min(topY - 3, ny - 6);
        if (raisedY >= box.y + 12) valY = raisedY;
        else if (barH >= 18 && barW >= valW + 4) {
          insideBar = true;
          valY = Math.min(box.y + box.h - 4, topY + 13);
        }
      }

      ctx.textAlign = "center";
      if (insideBar) {
        ctx.fillStyle = "#FFFFFF";
        ctx.textBaseline = "bottom";
        ctx.fillText(valTxt, cxBar, valY);
      } else {
        if (Math.abs(topY - ny) < 14) {
          ctx.fillStyle = "rgba(255, 255, 255, 0.88)";
          ctx.fillRect(cxBar - valW / 2 - 2, valY - 11, valW + 4, 12);
        }
        ctx.fillStyle = C.ink;
        ctx.textBaseline = "bottom";
        ctx.fillText(valTxt, cxBar, valY);
      }

      const idxStr = String(i + 1).replace(/\d/g, function (d) { return SUB_DIGITS[Number(d)]; });
      ctx.fillStyle = isSig ? C.blueDeep : C.muted;
      ctx.textBaseline = "top";
      ctx.fillText("λ" + idxStr, cxBar, box.y + box.h + 5);
    }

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

    ctx.save();
    ctx.font = "700 10px ui-monospace, SFMono-Regular, Menlo, monospace";
    const noiseLabel = UI.pick("基底 λₘ = ", "Floor λₘ = ") + UI.fmt(noiseDb, 1) + " dB";
    const pillW = ctx.measureText(noiseLabel).width + 26;
    const pillH = 18;
    const pillX = Math.max(box.x, box.x + box.w - pillW);
    const pillY = 6;
    ctx.fillStyle = "rgba(253, 242, 238, 0.96)";
    ctx.strokeStyle = C.red;
    ctx.lineWidth = 1;
    ctx.fillRect(pillX, pillY, pillW, pillH);
    ctx.strokeRect(pillX, pillY, pillW, pillH);

    const cyPill = pillY + pillH * 0.5;
    ctx.strokeStyle = C.red;
    ctx.lineWidth = 1.5;
    ctx.setLineDash([4, 2]);
    ctx.beginPath();
    ctx.moveTo(pillX + 5, cyPill);
    ctx.lineTo(pillX + 17, cyPill);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.fillStyle = C.red;
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillText(noiseLabel, pillX + 21, cyPill + 0.5);
    ctx.restore();
  }

  /* ---------- Physical Diagnosis Message ---------- */
  function buildDiagnosis(state, result, recMeta) {
    if (state.sourceMode === "real") {
      const srpP = result.gcc.peaks.length ? UI.fmtSigned(result.gcc.peaks[0].x, 1) + "°" : "—";
      const mvdrP = result.sub.mvdrPeaks.length ? UI.fmtSigned(result.sub.mvdrPeaks[0].x, 1) + "°" : "—";
      const musP = result.sub.musicPeaks.length ? UI.fmtSigned(result.sub.musicPeaks[0].x, 1) + "°" : "—";
      const eigGap = result.sub.eigenvalues.length > 1
        ? 10 * Math.log10(Math.max(result.sub.eigenvalues[0], 1e-12) / Math.max(result.sub.eigenvalues[result.sub.eigenvalues.length - 1], 1e-12))
        : 0;
      const isNoiseClip = recMeta && /demand/i.test(recMeta.id + " " + recMeta.dataset);
      if (isNoiseClip) {
        return {
          tone: "is-warn",
          zh: "真实扩散噪声实录（" + (recMeta ? recMeta.dataset : "DEMAND") + "）：无单一主导点声源，特征值跨度 λ₁/λₘ = " + UI.fmt(eigGap, 1) + " dB，空间谱趋于平缓且多算法峰位易受局部环境反射摆动，适合用于观察真实背景场特征。",
          en: "Real diffuse noise recording (" + (recMeta ? recMeta.dataset : "DEMAND") + "): without a dominant point source, eigenvalue spread is λ₁/λₘ = " + UI.fmt(eigGap, 1) + " dB and spatial spectra broaden naturally."
        };
      }
      if (result.sub.isFoa) {
        return {
          tone: "is-ok",
          zh: "真实 FOA 四通道立体声场（" + (recMeta ? recMeta.dataset : "STARSS23") + "）：球谐宽带声强主峰 " + srpP + "，MVDR 峰 " + mvdrP + "，MUSIC 峰 " + musP + "（MDL 估计 K̂_MDL=" + result.sub.mdlK + "，λ₁/λₘ=" + UI.fmt(eigGap, 1) + " dB）。可在下方直接试听全向 W 与定向波束增强差异。",
          en: "Real 4-Ch FOA soundfield (" + (recMeta ? recMeta.dataset : "STARSS23") + "): broadband intensity peak " + srpP + ", MVDR " + mvdrP + ", MUSIC " + musP + " (MDL K̂_MDL=" + result.sub.mdlK + ", λ₁/λₘ=" + UI.fmt(eigGap, 1) + " dB). Compare omnidirectional W vs. steered beamforming below."
        };
      }
      return {
        tone: "is-ok",
        zh: "真实 4 通道物理录音实测（" + (recMeta ? recMeta.dataset : "") + "）：" + result.gcc.numPairs + " 对麦汇总 SRP-PHAT 主峰 " + srpP + "，STFT 子带 MVDR 主峰 " + mvdrP + "，MUSIC 主峰 " + musP + "（有效活跃帧 " + result.sub.activeFrameCount + "，λ₁/λₘ = " + UI.fmt(eigGap, 1) + " dB，MDL 建议 K̂_MDL = " + result.sub.mdlK + "）。拖动时间窗滑块可观察真实语音停顿与声源切换。",
        en: "Real 4-channel physical recording (" + (recMeta ? recMeta.dataset : "") + "): " + result.gcc.numPairs + "-pair SRP-PHAT peak " + srpP + ", STFT MVDR " + mvdrP + ", MUSIC " + musP + " (" + result.sub.activeFrameCount + " active frames, λ₁/λₘ = " + UI.fmt(eigGap, 1) + " dB, MDL K̂_MDL = " + result.sub.mdlK + "). Drag the time-window slider to scan across utterances."
      };
    }

    // Ideal physical geometry comparison mode diagnosis
    const kTrue = state.s2On ? 2 : 1;
    const sep = Math.abs(state.theta1 - state.theta2);
    const ray = result.sub.rayleighDeg;

    if (result.sub.dOverLambda > 0.5 && result.sub.gratingLobes && result.sub.gratingLobes.length > 0) {
      const glStr = result.sub.gratingLobes.map(function (a) { return UI.fmtSigned(a, 1) + "°"; }).join("、");
      return {
        tone: "is-b",
        zh: "【理论几何对照】空间混叠栅瓣警报（d/λ = " + UI.fmt(result.sub.dOverLambda, 2) + " > 0.5，d = " + UI.fmt(state.dCm, 1) + " cm，f₀ = " + (state.f0 / 1000).toFixed(1) + " kHz）：超过半波长空间采样定理后，真实方向与假方向（" + glStr + "）的窄带导向矢量相位重合，CBF/MVDR/MUSIC 均同步出现幽灵假峰；宽带 GCC-PHAT 可避开单频栅瓣。",
        en: "[Ideal Geometry] Spatial aliasing alert (d/λ = " + UI.fmt(result.sub.dOverLambda, 2) + " > 0.5): beyond λ/2 spacing, steering vectors repeat at " + glStr + ", causing ghost peaks in CBF, MVDR, and MUSIC while broadband GCC-PHAT avoids single-frequency aliasing."
      };
    }
    if (state.s2On && state.coherent) {
      return {
        tone: "is-warn",
        zh: "【理论几何对照】相干反射触发秩塌陷：声源 2 与声源 1 锁相相干，协方差矩阵信号秩从 2 塌缩为 1（仅 λ₁ 高于基底，MDL 估计 K̂_MDL=" + result.sub.mdlK + "），经典窄带 MUSIC 伪谱严重偏移或坍缩；工程中需配合前后向空间平滑（FBSS）或宽带聚焦。",
        en: "[Ideal Geometry] Coherent reflection rank collapse: source 2 is phase-locked to source 1, collapsing signal rank from 2 to 1 (MDL K̂_MDL=" + result.sub.mdlK + ") and breaking classic MUSIC orthogonality."
      };
    }
    if (state.s2On && state.kHat < kTrue) {
      return {
        tone: "is-b",
        zh: "【理论几何对照】源数低估（真实 K=2，设定 K̂=" + state.kHat + "）：第 2 个声源的特征向量漏入噪声子空间 U_n，MUSIC 伪谱峰值被压扁或丢失（MDL 建议 K̂_MDL=" + result.sub.mdlK + "）。",
        en: "[Ideal Geometry] Underestimated source count (true K=2, set K̂=" + state.kHat + "): second source leaks into noise subspace U_n, flattening MUSIC peaks (MDL suggests K̂_MDL=" + result.sub.mdlK + ")."
      };
    }
    if (state.s2On && sep < ray * 1.05) {
      return {
        tone: "is-ok",
        zh: "【理论几何对照】超分辨演示：两声源夹角 Δθ=" + UI.fmt(sep, 1) + "° 小于瑞利波束宽（约 " + UI.fmt(ray, 1) + "°）。传统 CBF 把两源混成宽峰，而 MVDR 与 MUSIC 利用协方差结构与子空间正交性仍可清晰劈开双峰。",
        en: "[Ideal Geometry] Super-resolution regime: Δθ=" + UI.fmt(sep, 1) + "° < Rayleigh BW (~" + UI.fmt(ray, 1) + "°). CBF merges both sources while MVDR and MUSIC resolve both peaks."
      };
    }
    return {
      tone: "is-ok",
      zh: "【理论几何对照】非相干点源模型（M=" + state.m + "，SNR=" + state.snr + " dB）：用于直观验证公式边界；如需真实麦克风阵列物理数据，请切换上方音源回到「真实多通道录音」。",
      en: "[Ideal Geometry] Incoherent point-source model (M=" + state.m + ", SNR=" + state.snr + " dB) for theoretical boundary study. Switch back to Real Multi-Channel Recordings above for physical audio."
    };
  }

  /* ---------- Mount & Wire Interactive UI ---------- */
  function mount() {
    const rootEl = document.getElementById("lab-root");
    if (!rootEl) return;

    UI.initEmbed(LAB_ID);
    const state = UI.readParams(PARAM_SCHEMA);
    if (state.coherent && !state.s2On) state.s2On = true;

    let catalog = REAL_RECORDING_FALLBACKS.slice();
    let realBundle = null;
    let loadedWavs = new Map();
    let currentRealWav = null;
    let realLoadStatus = { kind: "loading", messageZh: "正在加载本地真实多通道 WAV...", messageEn: "Loading local real multi-channel WAV..." };
    let loadSeq = 0;

    let activePreset = detectPreset(state);
    let audioDirty = true;
    const dragState = { active: null, cx: 0, cy: 0, handles: [] };

    const shell = UI.mountShell(rootEl, {
      labId: LAB_ID,
      chapterPage: "04_doa-estimation.html",
      chapterLabelZh: "阅读第 4 章：声源定位（DOA）推导 →",
      chapterLabelEn: "Read Chapter 4: DOA Estimation →",
      kickerZh: "第 4 章 · 交互式声学实验（真实多通道录音驱动）",
      kickerEn: "Chapter 4 · Interactive Acoustic Lab (Real Multi-Channel Audio)",
      titleZh: "DOA 声源定位与空间谱沙盒",
      titleEn: "DOA Estimation & Spatial Spectrum Sandbox",
      leadZh: "默认加载本地真实 4 通道麦克风阵列录音（LOCATA / RealMAN / STARSS23 / DEMAND），直接运行宽带 GCC-PHAT / SRP-PHAT 与 STFT 协方差 CBF / MVDR / MUSIC 空间谱估计并实听波束增强对比；亦支持切换纯物理理想几何模型对照相干塌陷与栅瓣边界。",
      leadEn: "Loads real 4-channel microphone array recordings locally (LOCATA / RealMAN / STARSS23 / DEMAND) to run broadband GCC-PHAT / SRP-PHAT and STFT-covariance CBF / MVDR / MUSIC with live beamforming listening; also offers an explicit ideal-geometry comparison mode.",
      onLangChange: function () {
        syncAllLabels();
        render(false);
      },
      onCopyLink: function (btn) {
        UI.copyShareLink(btn, state, PARAM_SCHEMA);
      }
    });

    // Real Recording Selector & Provenance Plaque Card (top)
    const sourceCardTitle = UI.el("h2");
    const sourceModeTag = UI.el("span", { class: "lab-tag is-ok" });
    const modeBtnReal = UI.el("button", { type: "button", class: "lab-btn is-sm" });
    const modeBtnIdeal = UI.el("button", { type: "button", class: "lab-btn is-sm" });
    const modeSwitchRow = UI.el("div", { style: { display: "flex", flexWrap: "wrap", gap: "0.45rem", alignItems: "center", marginBottom: "0.6rem" } }, [
      modeBtnReal,
      modeBtnIdeal
    ]);

    const recSelectLabel = UI.el("label", { for: "ctrl-real-clip", style: { fontWeight: "650", fontSize: "0.86rem" } });
    const recSelect = UI.el("select", { id: "ctrl-real-clip", class: "lab-select", style: { flex: "1 1 280px", maxWidth: "460px" } });
    const retryBtn = UI.el("button", { type: "button", class: "lab-btn is-sm", style: { display: "none" } });
    const recRow = UI.el("div", { style: { display: "flex", flexWrap: "wrap", gap: "0.55rem", alignItems: "center", marginBottom: "0.55rem" } }, [
      recSelectLabel,
      recSelect,
      retryBtn
    ]);

    const plaqueBox = UI.el("div", { class: "lab-note is-a", style: { marginTop: "0.2rem" } });
    const sourceCard = UI.el("section", { class: "lab-card accent-ok" }, [
      UI.el("div", { class: "lab-card-head" }, [sourceCardTitle, sourceModeTag]),
      modeSwitchRow,
      recRow,
      plaqueBox
    ]);
    shell.body.appendChild(sourceCard);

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
          if (state.sourceMode === "real") {
            loadSelectedRealClip(false);
          } else {
            render(true);
          }
        }
      });
      presetBtns[p.id] = btn;
      presetBar.appendChild(btn);
    }
    shell.body.appendChild(presetBar);

    // Controls (left) + 2D Soundfield & KPIs (right)
    const ctrlTitle = UI.el("h2");
    const ctrlTag = UI.el("span", { class: "lab-tag is-a" });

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
      const tickMin = UI.el("span", { text: String(min) });
      const tickMax = UI.el("span", { text: String(max) });
      const ticks = UI.el("div", { class: "lab-control-ticks" }, [tickMin, tickMax]);
      const wrap = UI.el("div", { class: "lab-control" }, [
        UI.el("div", { class: "lab-control-head" }, [lbl, out]),
        input,
        ticks
      ]);
      return { wrap: wrap, lbl: lbl, out: out, input: input, ticks: ticks, tickMin: tickMin, tickMax: tickMax };
    }

    const cWinSec = makeRangeControl("ctrl-winsec", 0, 4, 0.1, "is-ok");
    const cTheta1 = makeRangeControl("ctrl-theta1", -80, 80, 1, "");
    const cTheta2 = makeRangeControl("ctrl-theta2", -80, 80, 1, "is-b");
    const cSnr = makeRangeControl("ctrl-snr", -10, 30, 1, "is-ok");
    const cM = makeRangeControl("ctrl-m", 2, 8, 1, "");
    const cKHat = makeRangeControl("ctrl-khat", 1, 4, 1, "is-warn");
    const cF0 = makeRangeControl("ctrl-f0", 800, 6000, 100, "is-b");
    const cDCm = makeRangeControl("ctrl-d", 2.0, 12.0, 0.5, "is-b");

    const s2Check = UI.el("input", { id: "ctrl-s2on", type: "checkbox" });
    const s2Text = UI.el("span");
    const s2Toggle = UI.el("label", { class: "lab-toggle" }, [s2Check, s2Text]);

    const cohCheck = UI.el("input", { id: "ctrl-coherent", type: "checkbox" });
    const cohText = UI.el("span");
    const cohToggle = UI.el("label", { class: "lab-toggle" }, [cohCheck, cohText]);

    const idealOnlyWrap = UI.el("div", { class: "lab-controls" }, [
      cTheta1.wrap,
      s2Toggle,
      cTheta2.wrap,
      cohToggle,
      cSnr.wrap,
      cM.wrap
    ]);

    const ctrlCard = UI.el("section", { class: "lab-card accent-a" }, [
      UI.el("div", { class: "lab-card-head" }, [ctrlTitle, ctrlTag]),
      UI.el("div", { class: "lab-controls" }, [
        cWinSec.wrap,
        idealOnlyWrap,
        cKHat.wrap,
        cF0.wrap,
        cDCm.wrap
      ])
    ]);

    // Right panel: 2D Soundfield + metrics + diagnosis
    const fieldTitle = UI.el("h2");
    const fieldTag = UI.el("span", { class: "lab-tag is-ok" });
    const fieldCanvas = UI.el("canvas");
    const fieldWrap = UI.el("div", { class: "lab-canvas-wrap" }, [fieldCanvas]);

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

    // Spectra 2x2 grid: SRP-PHAT/GCC-PHAT, CBF+MVDR, MUSIC, Eigenvalues
    const gccCard = makeChartCard("accent-a");
    const bartCard = makeChartCard("accent-warn");
    const musicCard = makeChartCard("accent-ok");
    const eigCard = makeChartCard("accent-b");

    shell.body.appendChild(UI.el("div", { class: "lab-grid-2" }, [gccCard.card, bartCard.card]));
    shell.body.appendChild(UI.el("div", { class: "lab-grid-2" }, [musicCard.card, eigCard.card]));

    // Audio listening & Technical model card
    const audioTitle = UI.el("h2");
    const audioTag = UI.el("span", { class: "lab-tag", text: "16 kHz Real WAV · Web Audio" });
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
      { id: "m1", labelZh: "原始单麦 M1（Ch1 原声）", labelEn: "Raw Single Mic (Ch1)" },
      { id: "dsb", labelZh: "对准主峰 DSB（延迟求和）", labelEn: "Steered DSB (Delay-and-Sum)" },
      { id: "mvdr", labelZh: "对准主峰 MVDR（频域正则化）", labelEn: "Steered MVDR (STFT Reg.)" },
      { id: "stereo", labelZh: "双端立体声原声（空间时差）", labelEn: "Stereo Endpoints (Spatial Lag)" }
    ];
    let audioBar = null;
    const player = DSP.createAudioPlayer({
      labId: LAB_ID,
      loop: true,
      onStateChange: function (st) { if (audioBar) audioBar.sync(st); },
      onTimeUpdate: function (cur, dur) { if (audioBar) audioBar.updateTime(cur, dur); }
    });

    function getActiveRecMeta() {
      for (let i = 0; i < catalog.length; i++) {
        if (catalog[i].id === state.clip) return catalog[i];
      }
      return catalog[0];
    }

    function ensureAudioFresh() {
      if (!audioDirty || !latestResult) return;
      const steer = Number.isFinite(latestResult.gccEval.primary)
        ? latestResult.gccEval.primary
        : (Number.isFinite(latestResult.musicEval.primary) ? latestResult.musicEval.primary : 0);
      if (state.sourceMode === "real" && currentRealWav) {
        const rec = getActiveRecMeta();
        const isFoa = Boolean(latestResult.sub.isFoa);
        const tracks = buildRealAudioTracks(currentRealWav, latestResult.positions, steer, isFoa, rec);
        player.setTracks(tracks);
        audioDirty = false;
      } else if (state.sourceMode === "ideal") {
        const tracks = buildIdealAudioTracks(state, latestResult.positions, steer);
        player.setTracks(tracks);
        audioDirty = false;
      }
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
        if (st.sourceMode !== v.sourceMode) continue;
        if (st.sourceMode === "real") {
          if (st.clip === v.clip && st.kHat === v.kHat) return PRESETS[i].id;
        } else {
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
      }
      return null;
    }

    function populateClipDropdown() {
      recSelect.textContent = "";
      for (let i = 0; i < catalog.length; i++) {
        const rec = catalog[i];
        const opt = UI.el("option", {
          value: rec.id,
          text: UI.pick(rec.labelZh, rec.labelEn)
        });
        recSelect.appendChild(opt);
      }
      if (!catalog.some(function (r) { return r.id === state.clip; })) {
        state.clip = catalog[0].id;
      }
      recSelect.value = state.clip;
    }

    function updatePlaque() {
      if (state.sourceMode === "ideal") {
        sourceModeTag.className = "lab-tag is-warn";
        sourceModeTag.textContent = UI.pick("纯物理理想几何对照模型", "Ideal Physical Geometry Model");
        recRow.style.display = "none";
        plaqueBox.className = "lab-note is-warn";
        plaqueBox.textContent = UI.pick(
          "当前为纯物理理想几何对照模式（复高斯快拍 + 宽带测试噪声脉冲，非真实人声录音），专门用于精确复现相干反射秩塌陷、错估源数 K̂ 与空间混叠栅瓣。点击上方「真实多通道录音」可随时回到真实 4 麦实录。",
          "Currently in Ideal Physical Geometry mode (complex Gaussian snapshots + broadband noise test burst, NOT real speech) to isolate coherent rank collapse, K̂ mismatch, and grating lobes. Click 'Real Multi-Channel Recordings' to return to physical array audio."
        );
        return;
      }

      recRow.style.display = "flex";
      const rec = getActiveRecMeta();
      if (realLoadStatus.kind === "error") {
        sourceModeTag.className = "lab-tag is-b";
        sourceModeTag.textContent = UI.pick("本地真实音频未加载", "Real Audio Unavailable");
        retryBtn.style.display = "inline-flex";
        plaqueBox.className = "lab-note is-b";
        plaqueBox.textContent = UI.pick(realLoadStatus.messageZh, realLoadStatus.messageEn);
        return;
      }
      retryBtn.style.display = "none";
      if (realLoadStatus.kind === "loading") {
        sourceModeTag.className = "lab-tag is-a";
        sourceModeTag.textContent = UI.pick("加载真实 WAV 中...", "Loading Real WAV...");
        plaqueBox.className = "lab-note is-a";
        plaqueBox.textContent = UI.pick(realLoadStatus.messageZh, realLoadStatus.messageEn);
        return;
      }

      sourceModeTag.className = "lab-tag is-ok";
      const chCount = currentRealWav ? currentRealWav.numChannels : 4;
      const srVal = currentRealWav ? currentRealWav.sampleRate : SR;
      const durVal = currentRealWav ? currentRealWav.durationSec : 0;
      sourceModeTag.textContent = UI.pick(
        "真实录音 · " + chCount + " 通道 · " + (srVal / 1000).toFixed(0) + " kHz · " + UI.fmt(durVal, 1) + " s",
        "Real Audio · " + chCount + " ch · " + (srVal / 1000).toFixed(0) + " kHz · " + UI.fmt(durVal, 1) + " s"
      );
      plaqueBox.className = "lab-note is-a";
      const ds = rec.dataset || "Verified Real Dataset";
      const lic = rec.license || "Open Research License";
      const desc = UI.pick(rec.noteZh || "", rec.noteEn || "");
      plaqueBox.innerHTML =
        "<strong>" + UI.escHtml(UI.pick("真实数据源：", "Dataset: ")) + "</strong>" + UI.escHtml(ds) +
        " &nbsp;·&nbsp; <strong>" + UI.escHtml(UI.pick("许可协议：", "License: ")) + "</strong>" + UI.escHtml(lic) +
        (desc ? "<br>" + UI.escHtml(desc) : "");
    }

    function syncInputsFromState() {
      const isReal = state.sourceMode === "real";
      modeBtnReal.setAttribute("aria-pressed", String(isReal));
      modeBtnIdeal.setAttribute("aria-pressed", String(!isReal));
      idealOnlyWrap.style.display = isReal ? "none" : "flex";
      cWinSec.wrap.style.display = isReal ? "flex" : "none";
      fieldWrap.classList.toggle("is-interactive", !isReal);

      if (currentRealWav && isReal) {
        const maxWin = Math.max(0, Number((currentRealWav.durationSec - 0.8).toFixed(1)));
        cWinSec.input.max = String(maxWin);
        cWinSec.tickMax.textContent = UI.fmt(maxWin, 1) + "s";
        const curWin = state.winSec >= 0 ? UI.clamp(state.winSec, 0, maxWin) : 0;
        cWinSec.input.value = String(curWin);
        cWinSec.out.textContent = UI.fmt(curWin, 1) + " s – " + UI.fmt(Math.min(currentRealWav.durationSec, curWin + 1.0), 1) + " s";
      } else {
        cWinSec.out.textContent = "0.0 s – 1.0 s";
      }

      const rec = getActiveRecMeta();
      const isFoa = isReal && rec && rec.geometry === "foa";
      cDCm.wrap.style.display = isFoa ? "none" : "flex";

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
      cKHat.input.max = String(isReal ? 3 : Math.max(1, state.m - 1));
      cKHat.tickMax.textContent = cKHat.input.max;
      if (state.kHat > Number(cKHat.input.max)) state.kHat = Number(cKHat.input.max);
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
      updatePlaque();
    }

    function syncAllLabels() {
      sourceCardTitle.textContent = UI.pick("00 / 真实多通道录音样本与来源铭牌", "00 / Real Multi-Channel Recording & Provenance");
      modeBtnReal.textContent = UI.pick("真实多通道录音（默认）", "Real Multi-Channel Audio (Default)");
      modeBtnIdeal.textContent = UI.pick("纯物理理想几何对照（非真实录音）", "Ideal Physical Geometry (Non-Real Model)");
      recSelectLabel.textContent = UI.pick("真实录音样本：", "Real Recording:");
      retryBtn.textContent = UI.pick("重试加载", "Retry Load");
      populateClipDropdown();

      presetLabel.textContent = UI.pick("快捷场景：", "Quick Scenes:");
      for (let i = 0; i < PRESETS.length; i++) {
        const p = PRESETS[i];
        presetBtns[p.id].textContent = UI.pick(p.labelZh, p.labelEn);
      }

      ctrlTitle.textContent = UI.pick("01 / 分析窗与阵列参数", "01 / Analysis Window & Array Controls");
      cWinSec.lbl.textContent = UI.pick("真实录音分析窗口起始时刻（1.0 s 滑窗）", "Recording Analysis Window Start (1.0 s)");
      cTheta1.lbl.textContent = UI.pick("声源 1 方位角 θ₁", "Source 1 Azimuth θ₁");
      s2Text.textContent = UI.pick("启用第 2 个声源（或反射来波）", "Enable 2nd Source / Reflection");
      cTheta2.lbl.textContent = UI.pick("声源 2 / 反射方位角 θ₂", "Source 2 / Reflection θ₂");
      cohText.textContent = UI.pick("相干反射开关（模拟强镜面反射秩塌陷）", "Coherent Reflection (Rank Collapse)");
      cSnr.lbl.textContent = UI.pick("传感器信噪比 SNR", "Sensor SNR");
      cM.lbl.textContent = UI.pick("均匀线阵阵元数 M", "ULA Microphones M");
      cKHat.lbl.textContent = UI.pick("MUSIC 设定源数 K̂", "MUSIC Assumed Sources K̂");
      cF0.lbl.textContent = UI.pick("STFT 窄带中心频率 f₀", "STFT Narrowband Center f₀");
      cDCm.lbl.textContent = UI.pick("阵列有效间距 d（超过 λ/2 触发混叠）", "Effective Mic Spacing d (> λ/2 = Aliasing)");

      fieldTitle.textContent = UI.pick("02 / 2D 俯视声场与多算法估计汇总", "02 / 2D Soundfield & Multi-Method Estimates");
      mGcc.label.textContent = UI.pick("SRP-PHAT / GCC 估计", "SRP-PHAT / GCC Est.");
      mBart.label.textContent = UI.pick("CBF / MVDR 估计", "CBF / MVDR Est.");
      mMusic.label.textContent = UI.pick("MUSIC 子空间估计", "MUSIC Subspace Est.");
      mRank.label.textContent = UI.pick("特征值跨度 / MDL", "Eigenvalues / MDL");

      gccCard.title.textContent = UI.pick("03 / 宽带 SRP-PHAT 与外侧麦对 GCC-PHAT", "03 / Broadband SRP-PHAT & Outer-Pair GCC-PHAT");
      bartCard.title.textContent = UI.pick("04 / 经典波束 CBF (Bartlett) vs. MVDR (Capon)", "04 / CBF (Bartlett) vs. MVDR (Capon) Spectrum");
      musicCard.title.textContent = UI.pick("05 / MUSIC 噪声子空间伪谱", "05 / MUSIC Noise-Subspace Pseudospectrum");
      eigCard.title.textContent = UI.pick("06 / 样本协方差特征值谱（信号秩透视）", "06 / Sample-Covariance Eigenvalues (Rank View)");

      audioTitle.textContent = UI.pick("07 / 真实 4 通道原声 vs. 波束增强实听对比", "07 / Real 4-Ch Raw vs. Steered Beamforming Listening");
      audioSub.textContent = UI.pick(
        "在当前加载的真实 4 通道 WAV 上直接对准主峰方位运行 DSB 与频域正则化 MVDR，四路音轨共用同一归一化增益以便诚实听辨。",
        "Runs Delay-and-Sum and STFT regularized MVDR directly on the loaded 4-channel WAV steered to the detected peak, with one shared gain across all tracks."
      );
      detailsSummary.textContent = UI.pick("真实多通道信号处理链路与复算口径说明", "Real Multi-Channel Processing & Calculation Notes");
      detailsP1.textContent = UI.pick(
        "真实录音模式默认经 LabDSP.loadRealAudioBundle('real_audio/MANIFEST.json') 离线读取 16 kHz PCM16 真实 4 通道录音。ULA 样本对所有 6 个麦对做分帧平均 PHAT 互相关累加得到 SRP-PHAT，并在中心频率 f₀ 附近 7 个 STFT 子带（512 点 FFT，128 点帧移）构造样本协方差矩阵 R̂，通过复厄米特雅可比分解同步计算 CBF、正则化 MVDR 与 MUSIC。",
        "Real-audio mode loads local 16 kHz PCM16 4-channel recordings via LabDSP.loadRealAudioBundle('real_audio/MANIFEST.json'). ULA clips sum frame-averaged PHAT correlations across all 6 mic pairs for SRP-PHAT and form STFT sample covariances (512-pt FFT, 128-pt hop) around f₀ for CBF, regularized MVDR, and MUSIC."
      );
      detailsP2.textContent = UI.pick(
        "STARSS23 FOA 样本采用一阶 Ambisonics（W/Y/Z/X）球谐导向矢量 [1, −sinθ, 0, cosθ]/√2 与声强矢量分析。切至「纯物理理想几何对照」时，仅用于演示相干反射秩塌陷与 d > λ/2 空间混叠栅瓣，不冒充真实录音。",
        "STARSS23 FOA recordings use First-Order Ambisonics (W/Y/Z/X) spherical-harmonic steering [1, −sinθ, 0, cosθ]/√2 and active intensity. The optional Ideal Physical Geometry mode is strictly labeled for theoretical coherent-collapse and grating-lobe study."
      );
      audioBar.sync();
      syncInputsFromState();
    }

    function render(markAudioDirty) {
      if (markAudioDirty) audioDirty = true;

      if (state.sourceMode === "real" && !currentRealWav) {
        updatePlaque();
        UI.notifyHeight(false);
        return;
      }

      const rec = getActiveRecMeta();
      let positions;
      let gcc;
      let sub;
      if (state.sourceMode === "real") {
        const M = currentRealWav.numChannels;
        const isFoa = Boolean(rec && rec.geometry === "foa");
        positions = DSP.ulaPositions(M, (state.dCm || 4.0) / 100.0);
        const winLen = Math.min(currentRealWav.numFrames, Math.round(1.0 * currentRealWav.sampleRate));
        const maxStart = Math.max(0, currentRealWav.numFrames - winLen);
        const startSample = Math.min(maxStart, Math.max(0, Math.round(Math.max(0, state.winSec) * currentRealWav.sampleRate)));
        const segCh = [];
        for (let m = 0; m < M; m++) {
          segCh.push(currentRealWav.channels[m].subarray(startSample, startSample + winLen));
        }
        gcc = computeRealSrpAndGcc(segCh, positions, currentRealWav.sampleRate, isFoa, state.kHat);
        sub = computeRealSubspace(segCh, positions, currentRealWav.sampleRate, state, isFoa);
      } else {
        positions = DSP.ulaPositions(state.m, (state.dCm || 4.5) / 100.0);
        gcc = computeGccPhatOuterPair(state, positions);
        sub = computeNarrowbandSubspace(state, positions);
      }

      const gccEval = evaluateErrors(gcc.peaks, state);
      const bartEval = evaluateErrors(sub.bartPeaks, state);
      const mvdrEval = evaluateErrors(sub.mvdrPeaks, state);
      const musicEval = evaluateErrors(sub.musicPeaks, state);

      const aliased = !sub.isFoa && sub.dOverLambda > 0.5;
      ctrlTag.className = "lab-tag " + (aliased ? "is-b" : "is-a");
      ctrlTag.textContent = sub.isFoa
        ? ("FOA · f₀ = " + (sub.f0 / 1000).toFixed(1) + " kHz")
        : ("f₀ = " + (sub.f0 / 1000).toFixed(1) + " kHz · d = " + UI.fmt(state.dCm, 1) + " cm · d/λ = " + UI.fmt(sub.dOverLambda, 2) + (aliased ? UI.pick(" ⚠混叠", " ⚠Alias") : ""));

      audioTag.textContent = state.sourceMode === "real"
        ? UI.pick("真实 4 麦 WAV · 同增益对比", "Real 4-Ch WAV · Shared Gain")
        : UI.pick("理想几何测试脉冲（非真实录音）", "Ideal Geometry Test Burst (Non-Real)");

      latestResult = {
        positions: positions,
        gcc: gcc,
        sub: sub,
        gccEval: gccEval,
        bartEval: bartEval,
        mvdrEval: mvdrEval,
        musicEval: musicEval
      };

      fieldTag.textContent = sub.isFoa
        ? UI.pick("一阶球谐 FOA", "1st-Order FOA")
        : UI.pick("瑞利波束宽 ≈ " + UI.fmt(sub.rayleighDeg, 1) + "°", "Rayleigh BW ≈ " + UI.fmt(sub.rayleighDeg, 1) + "°");

      mGcc.value.textContent = UI.fmtSigned(gccEval.primary, 1) + "°";
      mGcc.sub.textContent = UI.pick(gccEval.summaryZh, gccEval.summaryEn);

      mBart.value.textContent = UI.fmtSigned(mvdrEval.primary, 1) + "°";
      mBart.sub.textContent = "CBF " + UI.fmtSigned(bartEval.primary, 1) + "° · MVDR " + UI.fmtSigned(mvdrEval.primary, 1) + "°";

      mMusic.value.textContent = UI.fmtSigned(musicEval.primary, 1) + "°";
      mMusic.sub.textContent = UI.pick(musicEval.summaryZh, musicEval.summaryEn);

      const eigRatio = sub.eigenvalues.length > 1
        ? 10 * Math.log10(Math.max(sub.eigenvalues[0], 1e-12) / Math.max(sub.eigenvalues[1], 1e-12))
        : 0;
      mRank.value.textContent = "MDL K̂ = " + sub.mdlK;
      mRank.sub.innerHTML = "λ<sub>1</sub>/λ<sub>2</sub> = " + UI.fmt(eigRatio, 1) + " dB · K<sub>eff</sub>=" + sub.kEff;

      const diag = buildDiagnosis(state, latestResult, rec);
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

      gccCard.tag.textContent = gcc.isFoa
        ? UI.pick("FOA 声强 / 心形能量", "FOA Intensity / Cardioid")
        : UI.pick(gcc.numPairs + " 麦对汇总 · ±" + UI.fmt(gcc.maxTauMs, 2) + " ms", gcc.numPairs + " pairs · ±" + UI.fmt(gcc.maxTauMs, 2) + " ms");
      gccCard.sub.textContent = UI.pick("峰值：", "Peaks: ") + UI.pick(gccEval.summaryZh, gccEval.summaryEn);

      bartCard.tag.textContent = "CBF vs. MVDR · HPBW ≈ " + UI.fmt(sub.rayleighDeg, 1) + "°";
      bartCard.sub.textContent = "CBF: " + UI.pick(bartEval.summaryZh, bartEval.summaryEn) + "  |  MVDR: " + UI.pick(mvdrEval.summaryZh, mvdrEval.summaryEn);

      musicCard.tag.innerHTML = "K<sub>eff</sub>=" + sub.kEff + " · ΔP=" + UI.fmt(sub.musicSpanDb, 1) + " dB";
      musicCard.sub.textContent = UI.pick("峰值：", "Peaks: ") + UI.pick(musicEval.summaryZh, musicEval.summaryEn);

      eigCard.tag.textContent = UI.pick("蓝=信号子空间 · 灰=噪声子空间", "Blue=Signal · Gray=Noise Subspace");
      eigCard.sub.innerHTML = UI.pick(
        "主特征值高出基底越多，定向声源越清晰；扩散噪声或相干反射会压缩特征值落差。（当前 MDL K̂<sub>MDL</sub>=" + sub.mdlK + "）",
        "Taller blue bars indicate dominant directional sources; diffuse noise or coherence compresses eigenvalue spread. (MDL K̂<sub>MDL</sub>=" + sub.mdlK + ")"
      );

      drawSoundfield(fieldCanvas, state, latestResult, dragState, rec);
      drawSpectrumPlot(
        gccCard.canvas,
        SCAN_DEGREES,
        gcc.srpCurve || gcc.curve,
        {
          yMin: -0.4,
          yMax: 1.15,
          yTicks: [-0.4, 0, 0.5, 1.0],
          yLabel: gcc.isFoa ? "FOA" : "SRP-PHAT",
          color: UI.COLORS.blue,
          secondaryYs: gcc.outerGccCurve,
          secondaryColor: UI.COLORS.muted,
          secondaryDash: [4, 3],
          legendPrimary: gcc.isFoa ? UI.pick("超心形能量", "Cardioid Power") : "SRP-PHAT",
          legendSecondary: gcc.isFoa ? UI.pick("声强投影", "Intensity") : UI.pick("外侧对 GCC", "Outer GCC")
        },
        state,
        gcc.peaks
      );
      drawSpectrumPlot(
        bartCard.canvas,
        SCAN_DEGREES,
        sub.bartlettDb,
        {
          yMin: -35,
          yMax: 4,
          yTicks: [-30, -20, -10, 0],
          yLabel: "dB",
          color: UI.COLORS.amber,
          secondaryYs: sub.mvdrDb,
          secondaryColor: UI.COLORS.red,
          legendPrimary: "CBF (Bartlett)",
          legendSecondary: "MVDR (Capon)",
          gratingLobes: sub.gratingLobes
        },
        state,
        sub.mvdrPeaks
      );
      drawSpectrumPlot(
        musicCard.canvas,
        SCAN_DEGREES,
        sub.musicDb,
        {
          yMin: 0,
          yMax: 44,
          yTicks: [0, 10, 20, 30, 40],
          yLabel: "dB",
          color: UI.COLORS.green,
          gratingLobes: sub.gratingLobes
        },
        state,
        sub.musicPeaks
      );
      drawEigenPlot(eigCard.canvas, sub);

      if (player.getState().isPlaying) ensureAudioFresh();
      UI.notifyHeight(false);
    }

    function mergeManifestIntoCatalog(bundle) {
      if (!bundle) return;
      const list = bundle.getLabEntries("doa");
      const srcEntries = list.length ? list : bundle.allEntries.filter(function (e) {
        return (e.labs && (e.labs.indexOf("doa") !== -1 || e.labs.indexOf("array") !== -1)) ||
          (e.url && /locata_|realman_|starss23_|demand_/i.test(e.url));
      });
      if (!srcEntries.length) return;

      const byUrl = new Map();
      for (let i = 0; i < REAL_RECORDING_FALLBACKS.length; i++) {
        byUrl.set(REAL_RECORDING_FALLBACKS[i].url, REAL_RECORDING_FALLBACKS[i]);
      }

      const merged = [];
      const seenUrls = new Set();
      for (let i = 0; i < srcEntries.length; i++) {
        const e = srcEntries[i];
        if (!e.url) continue;
        const fb = byUrl.get(e.url) || null;
        const isFoa = /foa|starss/i.test(e.id + " " + e.url + " " + e.dataset);
        merged.push({
          id: fb ? fb.id : e.id,
          manifestId: e.id,
          url: e.url,
          labelZh: e.labelZh || (fb ? fb.labelZh : e.id),
          labelEn: e.labelEn || (fb ? fb.labelEn : e.id),
          dataset: e.dataset || (fb ? fb.dataset : ""),
          license: e.license || (fb ? fb.license : ""),
          attribution: e.attribution || "",
          geometry: (e.metadata && e.metadata.geometry) || (fb ? fb.geometry : (isFoa ? "foa" : "ula")),
          defaultDCm: (e.metadata && Number(e.metadata.spacing_cm)) || (fb ? fb.defaultDCm : 4.5),
          defaultKHat: (e.metadata && Number(e.metadata.num_sources)) || (fb ? fb.defaultKHat : 1),
          noteZh: (e.metadata && e.metadata.note_zh) || (fb ? fb.noteZh : ""),
          noteEn: (e.metadata && e.metadata.note_en) || (fb ? fb.noteEn : "")
        });
        seenUrls.add(e.url);
      }
      for (let i = 0; i < REAL_RECORDING_FALLBACKS.length; i++) {
        if (!seenUrls.has(REAL_RECORDING_FALLBACKS[i].url)) {
          merged.push(REAL_RECORDING_FALLBACKS[i]);
        }
      }
      catalog = merged;
      populateClipDropdown();
    }

    async function loadSelectedRealClip(keepWinSec) {
      const seq = ++loadSeq;
      const rec = getActiveRecMeta();
      if (!rec) return;

      if (loadedWavs.has(rec.url)) {
        currentRealWav = loadedWavs.get(rec.url);
        realLoadStatus = { kind: "ready", messageZh: "", messageEn: "" };
        if (!keepWinSec || state.winSec < 0 || state.winSec > Math.max(0, currentRealWav.durationSec - 0.8)) {
          state.winSec = Number(findMostActiveWindowStart(currentRealWav.channels, currentRealWav.sampleRate, 1.0).toFixed(1));
        }
        audioDirty = true;
        syncInputsFromState();
        render(true);
        return;
      }

      realLoadStatus = {
        kind: "loading",
        messageZh: "正在从本地读取真实多通道录音：" + rec.url + " ...",
        messageEn: "Loading real multi-channel recording from " + rec.url + " ..."
      };
      updatePlaque();

      try {
        let wav;
        if (realBundle && rec.manifestId) {
          const loaded = await realBundle.loadEntry(rec.manifestId, SR);
          wav = loaded.audio;
        } else {
          wav = await DSP.loadRealMultiChannelWav(rec.url, SR);
        }
        if (seq !== loadSeq) return;
        loadedWavs.set(rec.url, wav);
        currentRealWav = wav;
        realLoadStatus = { kind: "ready", messageZh: "", messageEn: "" };
        if (!keepWinSec || state.winSec < 0 || state.winSec > Math.max(0, wav.durationSec - 0.8)) {
          state.winSec = Number(findMostActiveWindowStart(wav.channels, wav.sampleRate, 1.0).toFixed(1));
        }
        audioDirty = true;
        syncInputsFromState();
        render(true);
      } catch (err) {
        if (seq !== loadSeq) return;
        currentRealWav = null;
        const isFileProto = typeof location !== "undefined" && location.protocol === "file:";
        realLoadStatus = {
          kind: "error",
          messageZh: isFileProto
            ? "浏览器当前在 file:// 协议下禁止 fetch 读取本地 real_audio/ 真实 WAV。请在仓库根目录启动本地预览服务：.venv/bin/python scripts/serve_site.py，再通过本地地址打开本页；或临时切换上方「纯物理理想几何对照」。"
            : "未能读取本地真实多通道录音（" + rec.url + "：" + String(err && err.message ? err.message : err) + "）。请确认 real_audio/ 资产已就绪并通过 .venv/bin/python scripts/serve_site.py 预览。",
          messageEn: isFileProto
            ? "Browser blocks fetch() for local real_audio/ WAV files under file://. Run `.venv/bin/python scripts/serve_site.py` from the repo root and open via localhost, or switch to the Ideal Physical Geometry mode above."
            : "Failed to load local real recording (" + rec.url + ": " + String(err && err.message ? err.message : err) + "). Verify real_audio/ assets and serve via `.venv/bin/python scripts/serve_site.py`."
        };
        updatePlaque();
        UI.notifyHeight(true);
      }
    }

    async function bootstrapRealBundle() {
      try {
        realBundle = await DSP.loadRealAudioBundle(MANIFEST_URL, { labId: "doa" });
        mergeManifestIntoCatalog(realBundle);
      } catch (_err) {
        // Fallback to direct verified relative paths when MANIFEST.json is unavailable
        realBundle = null;
      }
      if (state.sourceMode === "real") {
        await loadSelectedRealClip(state.winSec >= 0);
      } else {
        syncAllLabels();
        render(true);
      }
    }

    function onParamChange() {
      activePreset = detectPreset(state);
      syncInputsFromState();
      UI.writeParams(state, PARAM_SCHEMA);
      render(true);
    }

    // Event bindings
    modeBtnReal.addEventListener("click", function () {
      if (state.sourceMode === "real") return;
      state.sourceMode = "real";
      activePreset = detectPreset(state);
      syncInputsFromState();
      UI.writeParams(state, PARAM_SCHEMA);
      loadSelectedRealClip(false);
    });

    modeBtnIdeal.addEventListener("click", function () {
      if (state.sourceMode === "ideal") return;
      state.sourceMode = "ideal";
      activePreset = detectPreset(state);
      syncInputsFromState();
      UI.writeParams(state, PARAM_SCHEMA);
      render(true);
    });

    recSelect.addEventListener("change", function () {
      state.clip = recSelect.value;
      const rec = getActiveRecMeta();
      if (rec) {
        state.dCm = rec.defaultDCm || 4.5;
        state.kHat = rec.defaultKHat || 1;
      }
      state.winSec = -1;
      state.sourceMode = "real";
      activePreset = detectPreset(state);
      UI.writeParams(state, PARAM_SCHEMA);
      loadSelectedRealClip(false);
    });

    retryBtn.addEventListener("click", function () {
      DSP.clearRealAudioCache();
      loadedWavs.clear();
      bootstrapRealBundle();
    });

    cWinSec.input.addEventListener("input", function () {
      state.winSec = Number(cWinSec.input.value);
      syncInputsFromState();
      UI.writeParams(state, PARAM_SCHEMA);
      render(false);
    });
    cTheta1.input.addEventListener("input", function () { state.theta1 = Number(cTheta1.input.value); onParamChange(); });
    cTheta2.input.addEventListener("input", function () { state.theta2 = Number(cTheta2.input.value); onParamChange(); });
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
    cSnr.input.addEventListener("input", function () { state.snr = Number(cSnr.input.value); onParamChange(); });
    cM.input.addEventListener("input", function () { state.m = Math.round(Number(cM.input.value)); onParamChange(); });
    cKHat.input.addEventListener("input", function () { state.kHat = Math.round(Number(cKHat.input.value)); onParamChange(); });
    cF0.input.addEventListener("input", function () { state.f0 = Math.round(Number(cF0.input.value)); onParamChange(); });
    cDCm.input.addEventListener("input", function () { state.dCm = Number(cDCm.input.value); onParamChange(); });

    // Interactive pointer dragging (ideal geometry mode)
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
      if (state.sourceMode !== "ideal") return;
      const pt = pointerPos(ev);
      let chosen = null;
      let bestDist = 26;
      for (let i = 0; i < dragState.handles.length; i++) {
        const h = dragState.handles[i];
        const dist = Math.hypot(pt.x - h.x, pt.y - h.y);
        if (dist < bestDist) { bestDist = dist; chosen = h.id; }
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

    let redrawTimer = null;
    root.addEventListener("resize", function () {
      if (redrawTimer) clearTimeout(redrawTimer);
      redrawTimer = setTimeout(function () { render(false); }, 60);
    });

    syncAllLabels();
    bootstrapRealBundle();
  }

  if (typeof document !== "undefined") {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", mount);
    } else {
      mount();
    }
  }

  root.DOALabCore = {
    computeGccPhatOuterPair: computeGccPhatOuterPair,
    computeNarrowbandSubspace: computeNarrowbandSubspace,
    computeRealSrpAndGcc: computeRealSrpAndGcc,
    computeRealSubspace: computeRealSubspace,
    computeMdlSourceCount: computeMdlSourceCount,
    evaluateErrors: evaluateErrors,
    REAL_RECORDING_FALLBACKS: REAL_RECORDING_FALLBACKS,
    PRESETS: PRESETS
  };
})(typeof window !== "undefined" ? window : globalThis);
