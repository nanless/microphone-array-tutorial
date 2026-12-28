/* Interactive Lab — Chapter 8: Blind Speech Separation (ICA Kurtosis Rotation & AuxIVA Permutation Alignment).
 * Panel A: 2x2 ICA rotation slider ("fat Gaussian bell squeezed back into a super-Gaussian spike") with
 *          real-time amplitude histogram vs Gaussian reference and excess-kurtosis scan curve.
 * Panel B: Cross-frequency permutation mismatch (male low-band + female high-band chimera) vs AuxIVA
 *          co-modulated envelope alignment, with subband block map, envelope sync curves, and WebAudio audition.
 * Standard entry: window.MaspLabInit(rootEl, opts)
 */
(function (root) {
  "use strict";

  const DSP = root.LabDSP;
  const UI = root.LabUI;

  const LAB_ID = "separation";
  const SR = 16000;
  const AUDIO_SEC = 3.0;
  const AUDIO_LEN = Math.round(SR * AUDIO_SEC);
  const TRUE_ANGLE_DEG = 37.0;
  const WORST_ANGLE_DEG = 82.0; // TRUE_ANGLE_DEG + 45 deg => equal-weight mix (most Gaussian)

  const PARAM_SCHEMA = {
    theta: { type: "number", default: 0.0, min: 0.0, max: 90.0 },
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
      labelZh: "③ 跨频排列错乱（高低频串台怪音）",
      labelEn: "3. Permutation Swap (Chimera Bug)",
      values: { theta: TRUE_ANGLE_DEG, permMode: "permuted", outCh: 1 },
      track: "perm1"
    },
    {
      id: "auxiva_ok",
      labelZh: "④ AuxIVA 包络对齐（双人归位）",
      labelEn: "4. AuxIVA Aligned (Clean Recovery)",
      values: { theta: TRUE_ANGLE_DEG, permMode: "aligned", outCh: 1 },
      track: "iva1"
    }
  ];

  /* =========================================================================
   * Panel A Math Core: Super-Gaussian Sparse Speech Sources & 2D ICA Rotation
   * ========================================================================= */
  function generateSparseSpeechSource(length, seed, f0Hz, bursts) {
    const rng = DSP.mulberry32(seed);
    const out = new Float64Array(length);
    let phase = 0;
    let lp = 0;
    for (let n = 0; n < length; n++) {
      const t = n / length; // normalized [0, 1)
      let env = 0.0;
      for (let b = 0; b < bursts.length; b++) {
        const d = (t - bursts[b].c) / bursts[b].w;
        if (Math.abs(d) < 3.5) {
          // Sharp Laplacian-like burst envelope creates strong speech-like sparsity
          env += bursts[b].a * Math.exp(-Math.abs(d) * 2.1);
        }
      }
      const fInst = f0Hz * (1.0 + 0.10 * Math.sin(2 * Math.PI * 3.0 * t));
      phase += fInst / 4000.0;
      if (phase >= 1.0) phase -= 1.0;
      const pulse = Math.pow(1.0 - phase, 3.0) - 0.25 + 0.45 * Math.sin(2 * Math.PI * phase) + 0.25 * Math.sin(4 * Math.PI * phase);
      const wn = DSP.randn(rng);
      lp = 0.55 * lp + 0.45 * wn;
      // Tiny background floor keeps near-zero peak realistic
      out[n] = env * (0.78 * pulse + 0.22 * lp) + 0.015 * wn;
    }
    return out;
  }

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

  function buildIcaDataset() {
    const N = 6000;
    const raw1 = generateSparseSpeechSource(N, 8101, 130, [
      { c: 0.14, w: 0.040, a: 1.30 },
      { c: 0.42, w: 0.036, a: 1.55 },
      { c: 0.71, w: 0.042, a: 1.25 },
      { c: 0.89, w: 0.030, a: 1.40 }
    ]);
    const raw2 = generateSparseSpeechSource(N, 8209, 235, [
      { c: 0.26, w: 0.035, a: 1.45 },
      { c: 0.55, w: 0.040, a: 1.35 },
      { c: 0.81, w: 0.033, a: 1.50 },
      { c: 0.06, w: 0.028, a: 1.15 }
    ]);

    // Standardize and Gram-Schmidt orthogonalize so whitened covariance is exactly I_2
    const s1 = standardizeZeroMeanUnitVar(raw1);
    const s2Tmp = standardizeZeroMeanUnitVar(raw2);
    let dot = 0;
    for (let i = 0; i < N; i++) dot += s1[i] * s2Tmp[i];
    dot /= N;
    const s2Orth = new Float64Array(N);
    for (let i = 0; i < N; i++) s2Orth[i] = s2Tmp[i] - dot * s1[i];
    const s2 = standardizeZeroMeanUnitVar(s2Orth);

    // Apply true orthogonal mixing rotation R(theta*)
    const rad = (TRUE_ANGLE_DEG * Math.PI) / 180;
    const c = Math.cos(rad);
    const s = Math.sin(rad);
    const z1 = new Float64Array(N);
    const z2 = new Float64Array(N);
    for (let i = 0; i < N; i++) {
      z1[i] = c * s1[i] + s * s2[i];
      z2[i] = -s * s1[i] + c * s2[i];
    }

    // Precompute excess kurtosis scan across [0, 90] deg in 1 deg steps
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

  const ICA_DATA = buildIcaDataset();

  function evaluateIcaRotation(thetaDeg) {
    const N = ICA_DATA.N;
    const rad = (thetaDeg * Math.PI) / 180;
    const ct = Math.cos(rad);
    const st = Math.sin(rad);
    const y1 = new Float64Array(N);

    let m2 = 0;
    let m4 = 0;
    for (let i = 0; i < N; i++) {
      const val = ct * ICA_DATA.z1[i] - st * ICA_DATA.z2[i];
      y1[i] = val;
      const v2 = val * val;
      m2 += v2;
      m4 += v2 * v2;
    }
    m2 /= N;
    m4 /= N;
    const excessKurt = m4 / Math.max(m2 * m2, 1e-12) - 3.0;

    // Effective mixing gains: y1 = cos(theta - theta*) * s1 - sin(theta - theta*) * s2
    const deltaRad = ((thetaDeg - TRUE_ANGLE_DEG) * Math.PI) / 180;
    const w1 = Math.cos(deltaRad);
    const w2 = -Math.sin(deltaRad);
    const p1 = w1 * w1;
    const p2 = w2 * w2;
    // Pick whichever single source dominates y1 (since ICA has sign/order ambiguity)
    const domPow = Math.max(p1, p2);
    const intPow = Math.min(p1, p2);
    const sirDb = intPow < 1e-6 ? 45.0 : Math.min(45.0, 10 * Math.log10(domPow / intPow));

    // Normalized amplitude histogram over [-4.2, +4.2], 49 bins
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
    const gaussPeak = 1.0 / Math.sqrt(2 * Math.PI); // 0.3989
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
   * Panel B Math Core: Band-Split Speech Synthesis & Permutation vs AuxIVA
   * ========================================================================= */
  function synthBandSplitSpeaker(opts) {
    const N = AUDIO_LEN;
    const rng = DSP.mulberry32(opts.seed);
    const glottal = new Float64Array(N);
    const fric = new Float64Array(N);
    const envCurve = new Float64Array(N);

    let phase = 0;
    let prevN = 0;
    for (let n = 0; n < N; n++) {
      const t = n / SR;
      let env = 0;
      for (let s = 0; s < opts.syllables.length; s++) {
        const sy = opts.syllables[s];
        if (t >= sy.t0 && t <= sy.t1) {
          const u = (t - sy.t0) / (sy.t1 - sy.t0);
          env = Math.max(env, Math.pow(Math.sin(Math.PI * u), 0.95));
        }
      }
      envCurve[n] = env;

      const f0 = opts.f0 * (1.0 + 0.11 * Math.sin(2 * Math.PI * opts.pitchRate * t + opts.phase0));
      phase += f0 / SR;
      if (phase >= 1.0) phase -= 1.0;

      // Rich voiced glottal excitation
      const saw = 2.0 * (1.0 - phase) - 1.0;
      const pulse = Math.pow(1.0 - phase, 2.4) - 0.29;
      glottal[n] = env * (0.62 * pulse + 0.38 * saw);

      // Consonant high-frequency burst synchronized to the exact same speaker envelope
      const wn = DSP.randn(rng);
      const hp = wn - 0.85 * prevN;
      prevN = wn;
      fric[n] = env * opts.fricGain * hp;
    }

    // Low band (< 1.1 kHz): fundamental + F1 resonators
    const low = new Float64Array(N);
    for (let i = 0; i < opts.lowFormants.length; i++) {
      const fm = opts.lowFormants[i];
      const band = DSP.biquadResonator(glottal, SR, fm[0], fm[1]);
      for (let n = 0; n < N; n++) low[n] += fm[2] * band[n];
    }

    // High band (> 1.1 kHz): F2 + F3 resonators + synchronized fricative energy
    const high = new Float64Array(N);
    for (let i = 0; i < opts.highFormants.length; i++) {
      const fm = opts.highFormants[i];
      const band = DSP.biquadResonator(glottal, SR, fm[0], fm[1]);
      for (let n = 0; n < N; n++) high[n] += fm[2] * band[n];
    }
    const fricBand = DSP.biquadResonator(fric, SR, opts.fricCenterHz, 650);
    for (let n = 0; n < N; n++) high[n] += 0.95 * fricBand[n];

    // Balance low & high band RMS cleanly so swapping bands is unmistakably audible
    const rLow = DSP.rms(low);
    const rHigh = DSP.rms(high);
    const scaleLow = rLow > 1e-9 ? (0.20 / rLow) : 1.0;
    const scaleHigh = rHigh > 1e-9 ? (0.16 / rHigh) : 1.0;
    for (let n = 0; n < N; n++) {
      low[n] *= scaleLow;
      high[n] *= scaleHigh;
    }
    return { low: low, high: high, env: envCurve };
  }

  function computeShortTimeEnvelope(sig, winSamples, hopSamples) {
    const nFrames = Math.floor((sig.length - winSamples) / hopSamples) + 1;
    const env = new Float64Array(nFrames);
    const times = new Float64Array(nFrames);
    let maxVal = 1e-9;
    for (let f = 0; f < nFrames; f++) {
      const start = f * hopSamples;
      let sum = 0;
      for (let i = 0; i < winSamples; i++) {
        const v = sig[start + i];
        sum += v * v;
      }
      const val = Math.sqrt(sum / winSamples);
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

  function buildPermutationDataset() {
    // Speaker A (Male, slow rhythmic cadence)
    const male = synthBandSplitSpeaker({
      seed: 8801,
      f0: 116,
      pitchRate: 1.2,
      phase0: 0.2,
      fricGain: 0.35,
      fricCenterHz: 2650,
      syllables: [
        { t0: 0.08, t1: 0.66 },
        { t0: 1.08, t1: 1.64 },
        { t0: 2.06, t1: 2.62 }
      ],
      lowFormants: [[240, 65, 0.95], [610, 95, 0.80]],
      highFormants: [[1480, 130, 0.85], [2480, 190, 0.65]]
    });

    // Speaker B (Female, interleaved brisk cadence)
    const female = synthBandSplitSpeaker({
      seed: 8802,
      f0: 252,
      pitchRate: 2.1,
      phase0: 1.5,
      fricGain: 0.48,
      fricCenterHz: 3550,
      syllables: [
        { t0: 0.56, t1: 1.04 },
        { t0: 1.54, t1: 2.02 },
        { t0: 2.48, t1: 2.92 }
      ],
      lowFormants: [[490, 80, 0.85], [880, 110, 0.90]],
      highFormants: [[2120, 160, 0.92], [3320, 230, 0.78]]
    });

    const iva1 = new Float64Array(AUDIO_LEN);  // Male Low + Male High (Clean Male)
    const iva2 = new Float64Array(AUDIO_LEN);  // Female Low + Female High (Clean Female)
    const perm1 = new Float64Array(AUDIO_LEN); // Male Low + Female High (Chimera!)
    const perm2 = new Float64Array(AUDIO_LEN); // Female Low + Male High (Chimera!)
    const mix = new Float64Array(AUDIO_LEN);

    for (let n = 0; n < AUDIO_LEN; n++) {
      iva1[n] = male.low[n] + male.high[n];
      iva2[n] = female.low[n] + female.high[n];
      perm1[n] = male.low[n] + female.high[n];
      perm2[n] = female.low[n] + male.high[n];
      mix[n] = 0.68 * (iva1[n] + iva2[n]);
    }

    // Shared export normalization gain across all 5 tracks for fair loudness comparison
    let peak = 0;
    const all = [mix, perm1, perm2, iva1, iva2];
    for (let t = 0; t < all.length; t++) {
      const arr = all[t];
      for (let n = 0; n < arr.length; n++) {
        const a = Math.abs(arr[n]);
        if (a > peak) peak = a;
      }
    }
    const g = peak > 1e-9 ? (0.82 / peak) : 1.0;
    for (let t = 0; t < all.length; t++) {
      const arr = all[t];
      for (let n = 0; n < arr.length; n++) arr[n] *= g;
    }

    // Compute short-time band envelopes (40 ms window, 16 ms hop)
    const win = Math.round(0.04 * SR);
    const hop = Math.round(0.016 * SR);
    const eMaleLow = computeShortTimeEnvelope(male.low, win, hop);
    const eMaleHigh = computeShortTimeEnvelope(male.high, win, hop);
    const eFemaleLow = computeShortTimeEnvelope(female.low, win, hop);
    const eFemaleHigh = computeShortTimeEnvelope(female.high, win, hop);

    // 8 frequency subbands for block visualization (3 low bands < 1.1 kHz, 5 high bands > 1.1 kHz)
    const subbands = [
      { label: "0.2–0.5k", isLow: true },
      { label: "0.5–0.8k", isLow: true },
      { label: "0.8–1.1k", isLow: true },
      { label: "1.1–1.6k", isLow: false },
      { label: "1.6–2.2k", isLow: false },
      { label: "2.2–2.9k", isLow: false },
      { label: "2.9–3.7k", isLow: false },
      { label: "3.7–4.8k", isLow: false }
    ];

    // Permuted assignment (independent bin-wise ICA swaps all high bands above 1.1 kHz)
    const permCh1 = ["A", "A", "A", "B", "B", "B", "B", "B"];
    const permCh2 = permCh1.map(function (owner) { return owner === "A" ? "B" : "A"; });
    const alignCh1 = ["A", "A", "A", "A", "A", "A", "A", "A"];
    const alignCh2 = ["B", "B", "B", "B", "B", "B", "B", "B"];

    return {
      tracks: [
        { id: "mix", channels: [mix], sampleRate: SR },
        { id: "perm1", channels: [perm1], sampleRate: SR },
        { id: "perm2", channels: [perm2], sampleRate: SR },
        { id: "iva1", channels: [iva1], sampleRate: SR },
        { id: "iva2", channels: [iva2], sampleRate: SR }
      ],
      times: eMaleLow.times,
      env: {
        maleLow: eMaleLow.env,
        maleHigh: eMaleHigh.env,
        femaleLow: eFemaleLow.env,
        femaleHigh: eFemaleHigh.env
      },
      corrAligned1: pearsonCorr(eMaleLow.env, eMaleHigh.env),
      corrAligned2: pearsonCorr(eFemaleLow.env, eFemaleHigh.env),
      corrPerm1: pearsonCorr(eMaleLow.env, eFemaleHigh.env),
      corrPerm2: pearsonCorr(eFemaleLow.env, eMaleHigh.env),
      subbands: subbands,
      assignments: {
        permuted: [permCh1, permCh2],
        aligned: [alignCh1, alignCh2]
      }
    };
  }

  const PERM_DATA = buildPermutationDataset();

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
      xLabel: UI.pick("归一化输出幅度 y₁(θ) / σ", "Normalized Output Amplitude y₁(θ) / σ"),
      yLabel: UI.pick("概率密度 p(y)", "Density p(y)"),
      title: UI.pick("幅度分布直方图 vs 高斯钟形参考", "Amplitude Histogram vs Gaussian Bell")
    });

    // Determine bar color based on separation quality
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

    // Standard Gaussian bell curve N(0, 1) dashed reference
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

    // Callout badge inside top-right
    ctx.save();
    const badgeTxt = isNearSpike
      ? UI.pick("尖刺冰锥 · 超高斯复原!", "Super-Gaussian Spike!")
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

  function drawKurtosisCanvas(canvas, icaRes) {
    const setup = UI.setupCanvas(canvas, 250);
    const ctx = setup.ctx;
    const w = setup.w;
    const h = setup.h;
    const C = UI.COLORS;
    const box = { x: 46, y: 26, w: w - 62, h: h - 62 };

    const yMin = -0.5;
    const yMax = Math.ceil((ICA_DATA.maxKurt + 1.2) / 2) * 2;
    const yTicks = [];
    const step = yMax > 10 ? 3 : 2;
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
      title: UI.pick("超额峰度扫描曲线（峰值 = 真实解混角）", "Excess Kurtosis Scan (Peak = True Unmixing)")
    });

    // Gaussian baseline Kurt = 0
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

    // Vertical markers for true unmixing angle and worst Gaussian-like mix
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

    // Kurtosis curve
    UI.drawLineSeries(ctx, box, ICA_DATA.scanDeg, ICA_DATA.scanKurt, {
      xMin: 0,
      xMax: 90,
      yMin: yMin,
      yMax: yMax,
      color: C.blue,
      lineWidth: 2.3,
      fillAlpha: 0.12
    });

    // Current slider dot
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

    // Label dot value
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
    const bands = PERM_DATA.subbands;
    const nBands = bands.length;
    const colW = pw / nBands;
    const rowGap = 14;
    const rowH = (ph - rowGap) / 2;

    ctx.fillStyle = C.white;
    ctx.fillRect(pad.l, pad.t, pw, ph);

    // Title
    ctx.fillStyle = C.ink;
    ctx.font = "700 12.5px system-ui, -apple-system, 'PingFang SC', sans-serif";
    ctx.textAlign = "left";
    ctx.textBaseline = "top";
    ctx.fillText(
      permMode === "aligned"
        ? UI.pick("AuxIVA 跨频对齐结果：整行纯色归属同一说话人", "AuxIVA Aligned: Every Frequency Bin Locked to One Speaker")
        : UI.pick("独立频点 ICA 排列错乱：高低频斑马拼盘（串台！）", "Independent-Bin ICA Permutation Swap: Low/High Chimera!"),
      pad.l,
      7
    );

    const rows = PERM_DATA.assignments[permMode];
    for (let r = 0; r < 2; r++) {
      const y = pad.t + r * (rowH + rowGap);
      const isSelected = (r + 1) === outCh;

      // Row highlight frame if active channel
      if (isSelected) {
        ctx.fillStyle = "rgba(31, 90, 146, 0.08)";
        ctx.fillRect(4, y - 3, w - 8, rowH + 6);
      }

      // Row label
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

        // Owner tag inside block
        ctx.fillStyle = "#FFFFFF";
        ctx.font = "700 11px system-ui, -apple-system, 'PingFang SC', sans-serif";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        const shortTag = owner === "A"
          ? UI.pick("男A", "M-A")
          : UI.pick("女B", "F-B");
        ctx.fillText(shortTag, x + bw * 0.5, y + rowH * 0.5);
      }
    }

    // Highlight split line at 1.1 kHz (between band 2 and band 3)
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

    // Frequency band tick labels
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

  function drawEnvelopeSyncCanvas(canvas, permMode, outCh) {
    const setup = UI.setupCanvas(canvas, 210);
    const ctx = setup.ctx;
    const w = setup.w;
    const h = setup.h;
    const C = UI.COLORS;
    const box = { x: 46, y: 26, w: w - 62, h: h - 56 };

    let lowEnv, highEnv, corr, lowTag, highTag;
    if (permMode === "aligned") {
      if (outCh === 1) {
        lowEnv = PERM_DATA.env.maleLow;
        highEnv = PERM_DATA.env.maleHigh;
        corr = PERM_DATA.corrAligned1;
        lowTag = UI.pick("低频：男声 A", "Low: Male A");
        highTag = UI.pick("高频：男声 A", "High: Male A");
      } else {
        lowEnv = PERM_DATA.env.femaleLow;
        highEnv = PERM_DATA.env.femaleHigh;
        corr = PERM_DATA.corrAligned2;
        lowTag = UI.pick("低频：女声 B", "Low: Female B");
        highTag = UI.pick("高频：女声 B", "High: Female B");
      }
    } else {
      if (outCh === 1) {
        lowEnv = PERM_DATA.env.maleLow;
        highEnv = PERM_DATA.env.femaleHigh;
        corr = PERM_DATA.corrPerm1;
        lowTag = UI.pick("低频：男声 A", "Low: Male A");
        highTag = UI.pick("高频：女声 B（串台！）", "High: Female B (Swapped!)");
      } else {
        lowEnv = PERM_DATA.env.femaleLow;
        highEnv = PERM_DATA.env.maleHigh;
        corr = PERM_DATA.corrPerm2;
        lowTag = UI.pick("低频：女声 B", "Low: Female B");
        highTag = UI.pick("高频：男声 A（串台！）", "High: Male A (Swapped!)");
      }
    }

    UI.drawAxes(ctx, box, {
      xMin: 0,
      xMax: AUDIO_SEC,
      yMin: 0,
      yMax: 1.15,
      xTicks: [0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0],
      yTicks: [0, 0.5, 1.0],
      xFormat: function (v) { return v.toFixed(1) + "s"; },
      xLabel: UI.pick("时间 t (s)", "Time t (s)"),
      yLabel: UI.pick("归一化包络", "Norm. Env."),
      title: UI.pick(
        "输出通道 " + outCh + " 高低频能量包络对比（AuxIVA 靠同起同落对齐）",
        "Output Ch " + outCh + " Low vs High Band Envelope Co-Modulation"
      )
    });

    // Low band solid blue, High band dashed red/green
    UI.drawLineSeries(ctx, box, PERM_DATA.times, lowEnv, {
      xMin: 0,
      xMax: AUDIO_SEC,
      yMin: 0,
      yMax: 1.15,
      color: C.blue,
      lineWidth: 2.3,
      fillAlpha: 0.14
    });
    UI.drawLineSeries(ctx, box, PERM_DATA.times, highEnv, {
      xMin: 0,
      xMax: AUDIO_SEC,
      yMin: 0,
      yMax: 1.15,
      color: permMode === "aligned" ? C.green : C.red,
      lineWidth: 2.1,
      dash: permMode === "aligned" ? [5, 3] : null,
      fillAlpha: permMode === "aligned" ? 0.08 : 0.14
    });

    // Top-right correlation pill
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
    let activePreset = detectPreset(state);

    const shell = UI.mountShell(rootEl, {
      labId: LAB_ID,
      chapterPage: "08_speech-separation.html",
      chapterLabelZh: "阅读第 8 章：盲源语音分离（ICA 与 AuxIVA）→",
      chapterLabelEn: "Read Chapter 8: Blind Speech Separation (ICA & AuxIVA) →",
      kickerZh: "第 8 章 · 盲源语音分离交互实验室",
      kickerEn: "Chapter 8 · Blind Speech Separation Interactive Lab",
      titleZh: "盲源分离：ICA 尖塔旋转与 AuxIVA 跨频排列对齐",
      titleEn: "Blind Source Separation: ICA Rotation & AuxIVA Permutation Alignment",
      leadZh: "面板 A 拖动旋转角体验 ICA 如何把混合后的“圆胖高斯钟”挤回单人语音的“尖刺冰锥”；面板 B 一键切换并试听跨频排列错乱（男声低频+女声高频串台怪音）与 AuxIVA 包络对齐恢复。",
      leadEn: "Panel A rotates a 2x2 unmixing angle to squeeze a Gaussian-like mixture back into a super-Gaussian speech spike; Panel B toggles and auditions cross-frequency permutation swaps versus AuxIVA co-modulated envelope alignment.",
      onLangChange: function () {
        syncAllLabels();
        renderAll();
      },
      onCopyLink: function (btn) {
        UI.copyShareLink(btn, state, PARAM_SCHEMA);
      }
    });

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
    const pATag = UI.el("span", { class: "lab-tag is-a", text: "θ* = 37.0° · 2×2 Whitened ICA" });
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

    /* ---------- PANEL B: Permutation Mismatch vs AuxIVA Alignment ---------- */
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

    // Multi-track WebAudio player with cross-iframe mutex
    const trackDefs = [
      { id: "mix", labelZh: "双人混合原声（未分离）", labelEn: "2-Speaker Mix (Raw)" },
      { id: "perm1", labelZh: "排列错乱 1（男低+女高怪音）", labelEn: "Permuted Ch1 (Male Low + Fem High)" },
      { id: "perm2", labelZh: "排列错乱 2（女低+男高怪音）", labelEn: "Permuted Ch2 (Fem Low + Male High)" },
      { id: "iva1", labelZh: "AuxIVA 对齐 1（完整男声）", labelEn: "AuxIVA Ch1 (Clean Male)" },
      { id: "iva2", labelZh: "AuxIVA 对齐 2（完整女声）", labelEn: "AuxIVA Ch2 (Clean Female)" }
    ];
    let audioBar = null;
    const player = DSP.createAudioPlayer({
      labId: LAB_ID,
      loop: true,
      onStateChange: function (st) { if (audioBar) audioBar.sync(st); },
      onTimeUpdate: function (cur, dur) { if (audioBar) audioBar.updateTime(cur, dur); }
    });
    player.setTracks(PERM_DATA.tracks);
    player.selectTrack(state.permMode === "aligned" ? (state.outCh === 1 ? "iva1" : "iva2") : (state.outCh === 1 ? "perm1" : "perm2"));

    audioBar = UI.mountAudioBar(audioSlot, player, trackDefs, {
      downloadPrefix: "separation-lab"
    });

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
    }

    function syncAllLabels() {
      presetLabel.textContent = UI.pick("教学预设：", "Presets:");
      for (let i = 0; i < PRESETS.length; i++) {
        presetBtns[PRESETS[i].id].textContent = UI.pick(PRESETS[i].labelZh, PRESETS[i].labelEn);
      }

      pATitle.textContent = UI.pick("面板 A · ICA“胖钟挤回尖塔”实时旋转实验室", "Panel A · ICA Rotation: Squeezing a Fat Bell Back into a Spike");
      pASub.textContent = UI.pick(
        "单人语音有很多停顿和突发重音，幅度分布呈瘦尖重尾的超高斯“尖塔”；两路混合后，中心极限定理会把直方图拉向圆胖的“高斯钟”。拖动旋转角 θ，寻找超额峰度最高点即可盲拆声源。",
        "Single-speaker speech has silences and sharp bursts, forming a tall super-Gaussian spike. Mixing two voices pushes the histogram toward a fat Gaussian bell; rotating θ to maximize excess kurtosis separates them blindly."
      );
      thetaLbl.textContent = UI.pick("解混旋转角 θ（0°～90°）", "Unmixing Rotation Angle θ (0°–90°)");
      btnSnapTrue.textContent = UI.pick("一键对齐真解混角（37.0° 尖塔峰值）", "Snap to True Angle (37.0° Spike)");
      btnSnapWorst.textContent = UI.pick("跳到最胖混合态（82.0° 高斯谷底）", "Jump to Fattest Mix (82.0°)");

      mAngle.label.textContent = UI.pick("当前解混角 θ", "Rotation Angle θ");
      mKurt.label.textContent = UI.pick("超额峰度 Kurt(y₁)", "Excess Kurtosis");
      mSir.label.textContent = UI.pick("分离纯度 SIR", "Separation SIR");
      mSpike.label.textContent = UI.pick("中心尖刺倍数", "Center Spike Ratio");

      pBTitle.textContent = UI.pick("面板 B · 跨频排列错乱 vs AuxIVA 包络对齐实验室", "Panel B · Cross-Frequency Permutation Swap vs AuxIVA Alignment");
      pBSub.textContent = UI.pick(
        "逐频点独立做 ICA 只保证每个频点分开了，却不知道谁是通道 1、谁是通道 2，导致低频男声与高频女声被硬拼在一起。AuxIVA 借助同一说话人跨频能量“同起同落”的球形先验，把全部频点归位。",
        "Bin-wise ICA separates each frequency independently without knowing speaker identity across bins, splicing male low-band with female high-band. AuxIVA couples all frequencies via a spherical co-modulated envelope prior."
      );
      btnPermuted.textContent = UI.pick("⚠ 排列错乱（男低+女高串台）", "⚠ Permuted (Low/High Swap)");
      btnAligned.textContent = UI.pick("✓ AuxIVA 包络对齐恢复", "✓ AuxIVA Envelope-Aligned");
      btnCh1.textContent = UI.pick("查看通道 1", "Inspect Ch 1");
      btnCh2.textContent = UI.pick("查看通道 2", "Inspect Ch 2");

      audioSub.textContent = UI.pick(
        "实时试听对比（共享导出增益 16 kHz WAV，单声互斥）：先听「排列错乱 1」感受低沉男声与清脆女声高频错拍串台，再切到「AuxIVA 对齐 1」听完整男声清晰归位。",
        "Live audition (shared-gain 16 kHz WAV, single-sound mutex): compare Permuted Ch1 (deep male lows spliced with female highs) against AuxIVA Ch1 (coherent full-band male speech)."
      );

      detailsSummary.textContent = UI.pick("实验数学模型与统计口径说明", "Mathematical Model & Statistical Notes");
      detailsP1.textContent = UI.pick(
        "面板 A 构造两路长度 N = 6000、严格零均值单位方差且正交的稀疏超高斯模拟语音源 s₁, s₂，以真实混合角 θ* = 37° 构造白化观测 z = R(θ*)s。旋转解混输出 y₁(θ) = cos(θ−θ*)s₁ − sin(θ−θ*)s₂，超额峰度按四阶累积量 Kurt(y) = E[y⁴]/(E[y²])² − 3 实时计算。",
        "Panel A generates two orthogonal unit-variance sparse super-Gaussian speech-like sources (N = 6000), mixed by R(θ*) at θ* = 37°. Rotating by θ yields y₁(θ) = cos(θ−θ*)s₁ − sin(θ−θ*)s₂, with excess kurtosis Kurt(y) = E[y⁴]/(E[y²])² − 3."
      );
      detailsP2.textContent = UI.pick(
        "面板 B 在 16 kHz 下合成错拍发声的低沉男声（f₀ ≈ 116 Hz）与明亮女声（f₀ ≈ 252 Hz），按 1.1 kHz 分为低频共振峰带与高频共振峰/清辅音带。排列错乱模式将两路高低频交叉拼接，跨频能量包络相关系数跌至负值；AuxIVA 球形先验联合优化整条频率矢量，使高低频包络相关系数回到 0.9 以上。",
        "Panel B synthesizes interleaved male (f₀ ≈ 116 Hz) and female (f₀ ≈ 252 Hz) speech split at 1.1 kHz. Cross-splicing bands drives the cross-band envelope correlation negative; AuxIVA's spherical prior aligns all bins so envelope correlation exceeds 0.9."
      );

      audioBar.sync();
      syncInputsFromState();
    }

    function renderPanelA() {
      const res = evaluateIcaRotation(state.theta);
      mAngle.value.textContent = UI.fmt(res.thetaDeg, 1) + "°";
      mAngle.sub.textContent = UI.pick(
        "距真角差 " + UI.fmt(Math.abs(res.thetaDeg - TRUE_ANGLE_DEG), 1) + "°",
        "Δθ = " + UI.fmt(Math.abs(res.thetaDeg - TRUE_ANGLE_DEG), 1) + "°"
      );

      mKurt.value.textContent = UI.fmt(res.excessKurt, 2);
      mKurt.sub.textContent = UI.pick("高斯参考 = 0.00", "Gaussian = 0.00");

      mSir.value.textContent = res.sirDb >= 40 ? "> 40 dB" : (UI.fmt(res.sirDb, 1) + " dB");
      mSir.sub.textContent = UI.pick("主成分：源 " + res.dominantSource, "Dominant: Src " + res.dominantSource);

      mSpike.value.textContent = UI.fmt(res.spikeRatio, 2) + "×";
      mSpike.sub.textContent = UI.pick("相对高斯峰顶 0.40", "vs Gaussian peak 0.40");

      if (res.sirDb >= 20) {
        icaDiag.className = "lab-note";
        icaDiag.textContent = UI.pick(
          "已锁定单人声源（θ ≈ " + UI.fmt(res.thetaDeg, 1) + "°，SIR = " + (res.sirDb >= 40 ? "> 40" : UI.fmt(res.sirDb, 1)) + " dB）：直方图在零点拔高成瘦削尖刺（高斯峰顶的 " + UI.fmt(res.spikeRatio, 2) + " 倍），超额峰度攀升至 " + UI.fmt(res.excessKurt, 2) + "，成功把“胖钟”挤回“尖塔”。",
          "Single speaker locked (θ ≈ " + UI.fmt(res.thetaDeg, 1) + "°, SIR = " + (res.sirDb >= 40 ? "> 40" : UI.fmt(res.sirDb, 1)) + " dB): the histogram sharpens to " + UI.fmt(res.spikeRatio, 2) + "× the Gaussian peak with excess kurtosis " + UI.fmt(res.excessKurt, 2) + "."
        );
      } else if (res.sirDb <= 4) {
        icaDiag.className = "lab-note is-b";
        icaDiag.textContent = UI.pick(
          "严重混合态（SIR = " + UI.fmt(res.sirDb, 1) + " dB）：两路独立语音近乎等权叠加，中心极限定理让直方图变圆胖、贴近黑色虚线高斯钟形，超额峰度掉到谷底（" + UI.fmt(res.excessKurt, 2) + "）。尝试把滑块拉向 37° 观察尖塔重新立起。",
          "Heavy mixture (SIR = " + UI.fmt(res.sirDb, 1) + " dB): nearly equal mixing pushes the histogram toward the dashed Gaussian bell, dropping excess kurtosis to " + UI.fmt(res.excessKurt, 2) + ". Drag θ toward 37° to recover the spike."
        );
      } else {
        icaDiag.className = "lab-note is-warn";
        icaDiag.textContent = UI.pick(
          "部分分离态（SIR = " + UI.fmt(res.sirDb, 1) + " dB，超额峰度 = " + UI.fmt(res.excessKurt, 2) + "）：仍残留明显另一说话人串扰，直方图介于高斯胖钟与尖刺冰锥之间。继续朝峰度扫描曲线的最高点（37.0°）微调即可彻底消去串扰。",
          "Partial separation (SIR = " + UI.fmt(res.sirDb, 1) + " dB, kurtosis = " + UI.fmt(res.excessKurt, 2) + "): crosstalk remains. Continue sliding θ toward the kurtosis peak at 37.0°."
        );
      }

      drawHistogramCanvas(histCanvas, res);
      drawKurtosisCanvas(kurtCanvas, res);
    }

    function renderPanelB() {
      const ok = state.permMode === "aligned";
      const corr = ok
        ? (state.outCh === 1 ? PERM_DATA.corrAligned1 : PERM_DATA.corrAligned2)
        : (state.outCh === 1 ? PERM_DATA.corrPerm1 : PERM_DATA.corrPerm2);

      pBTag.className = "lab-tag " + (ok ? "is-ok" : "is-b");
      pBTag.textContent = ok
        ? UI.pick("AuxIVA 已对齐 · r_env = " + UI.fmtSigned(corr, 2), "AuxIVA Aligned · r_env = " + UI.fmtSigned(corr, 2))
        : UI.pick("排列错乱 · r_env = " + UI.fmtSigned(corr, 2), "Permuted · r_env = " + UI.fmtSigned(corr, 2));

      permDiag.className = "lab-note " + (ok ? "" : "is-b");
      if (ok) {
        permDiag.textContent = UI.pick(
          "AuxIVA 包络对齐生效：通道 " + state.outCh + " 的低频带与高频带包络同起同落（相关系数 r_env = " + UI.fmtSigned(corr, 2) + "），全部 8 个子带整齐归属同一位说话人。点击播放「AuxIVA 对齐 " + state.outCh + "」即可听到自然连贯的完整单人声。",
          "AuxIVA alignment active: low- and high-band envelopes in Channel " + state.outCh + " rise and fall together (r_env = " + UI.fmtSigned(corr, 2) + "), locking all 8 subbands to one speaker. Play AuxIVA Ch " + state.outCh + " to hear coherent speech."
        );
      } else {
        permDiag.textContent = UI.pick(
          "跨频排列错乱警报：独立频点 ICA 把 1.1 kHz 以上的高频带错配给了另一位说话人（包络相关系数跌至 r_env = " + UI.fmtSigned(corr, 2) + "）。注意右图红线与蓝线此起彼伏——试听「排列错乱 " + state.outCh + "」，可以立刻听出低音与高音错拍串台的怪声！",
          "Permutation mismatch alert: independent-bin ICA swapped bands above 1.1 kHz to the opposite speaker (r_env = " + UI.fmtSigned(corr, 2) + "). Notice the out-of-sync envelopes and audition Permuted Ch " + state.outCh + " to hear the chimera artifact."
        );
      }

      drawSubbandBlocksCanvas(blocksCanvas, state.permMode, state.outCh);
      drawEnvelopeSyncCanvas(envCanvas, state.permMode, state.outCh);
    }

    function renderAll() {
      renderPanelA();
      renderPanelB();
      UI.notifyHeight(false);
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
    renderAll();

    return {
      id: LAB_ID,
      getState: function () { return Object.assign({}, state); },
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
    ICA_DATA: ICA_DATA,
    PERM_DATA: PERM_DATA,
    PRESETS: PRESETS,
    PARAM_SCHEMA: PARAM_SCHEMA,
    TRUE_ANGLE_DEG: TRUE_ANGLE_DEG
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      init: initSeparationLab,
      MaspLabInit: initSeparationLab,
      evaluateIcaRotation: evaluateIcaRotation,
      PRESETS: PRESETS,
      PARAM_SCHEMA: PARAM_SCHEMA
    };
  }
})(typeof window !== "undefined" ? window : globalThis);
