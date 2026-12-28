/* Zero-dependency DSP & Web Audio core for interactive microphone array labs.
 * Exposes window.LabDSP (and globalThis.LabDSP for Node verification).
 */
(function (root) {
  "use strict";

  const SPEED_OF_SOUND = 343.0;

  /* ---------- Deterministic PRNG ---------- */
  function mulberry32(seed) {
    let a = (seed >>> 0) || 1;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function randn(rng) {
    let u = 0;
    let v = 0;
    while (u <= 1e-12) u = rng();
    v = rng();
    return Math.sqrt(-2.0 * Math.log(u)) * Math.cos(2.0 * Math.PI * v);
  }

  /* ---------- Complex arithmetic ---------- */
  function c(re, im) {
    return { re: re, im: im || 0 };
  }
  function cAdd(a, b) {
    return { re: a.re + b.re, im: a.im + b.im };
  }
  function cSub(a, b) {
    return { re: a.re - b.re, im: a.im - b.im };
  }
  function cMul(a, b) {
    return { re: a.re * b.re - a.im * b.im, im: a.re * b.im + a.im * b.re };
  }
  function cDiv(a, b) {
    const d = b.re * b.re + b.im * b.im;
    if (d === 0) return { re: 0, im: 0 };
    return { re: (a.re * b.re + a.im * b.im) / d, im: (a.im * b.re - a.re * b.im) / d };
  }
  function cConj(a) {
    return { re: a.re, im: -a.im };
  }
  function cAbs2(a) {
    return a.re * a.re + a.im * a.im;
  }
  function cAbs(a) {
    return Math.hypot(a.re, a.im);
  }
  function cArg(a) {
    return Math.atan2(a.im, a.re);
  }
  function cExp(theta) {
    return { re: Math.cos(theta), im: Math.sin(theta) };
  }
  function cScale(a, s) {
    return { re: a.re * s, im: a.im * s };
  }

  /* ---------- Radix-2 FFT / IFFT / Hann / STFT ---------- */
  function nextPow2(n) {
    let p = 1;
    while (p < n) p <<= 1;
    return p;
  }

  function fftInPlace(re, im, inverse) {
    const n = re.length;
    if ((n & (n - 1)) !== 0 || n === 0) {
      throw new Error("FFT length must be a positive power of 2");
    }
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
          const nextRe = wRe * wStepRe - wIm * wStepIm;
          wIm = wRe * wStepIm + wIm * wStepRe;
          wRe = nextRe;
        }
      }
    }
    if (inverse) {
      for (let i = 0; i < n; i++) {
        re[i] /= n;
        im[i] /= n;
      }
    }
    return { re: re, im: im };
  }

  function fft(reIn, imIn) {
    const n = nextPow2(reIn.length);
    const re = new Float64Array(n);
    const im = new Float64Array(n);
    re.set(reIn);
    if (imIn) im.set(imIn);
    return fftInPlace(re, im, false);
  }

  function ifft(reIn, imIn) {
    const n = nextPow2(reIn.length);
    const re = new Float64Array(n);
    const im = new Float64Array(n);
    re.set(reIn);
    if (imIn) im.set(imIn);
    return fftInPlace(re, im, true);
  }

  function rfft(signal, nfft) {
    const n = nextPow2(nfft || signal.length);
    const re = new Float64Array(n);
    const im = new Float64Array(n);
    const copyLen = Math.min(signal.length, n);
    for (let i = 0; i < copyLen; i++) re[i] = signal[i];
    return fftInPlace(re, im, false);
  }

  function hannWindow(length, symmetric) {
    const w = new Float64Array(length);
    if (length <= 1) {
      if (length === 1) w[0] = 1;
      return w;
    }
    const denom = symmetric ? length - 1 : length;
    for (let n = 0; n < length; n++) {
      w[n] = 0.5 * (1 - Math.cos((2 * Math.PI * n) / denom));
    }
    return w;
  }

  function stft(signal, opts) {
    const cfg = opts || {};
    const fftSize = nextPow2(cfg.fftSize || 512);
    const hopSize = cfg.hopSize || (fftSize >> 2);
    const win = cfg.window || hannWindow(fftSize, false);
    const numBins = (fftSize >> 1) + 1;
    const numFrames = signal.length >= fftSize
      ? Math.floor((signal.length - fftSize) / hopSize) + 1
      : 1;
    const framesRe = new Float64Array(numFrames * numBins);
    const framesIm = new Float64Array(numFrames * numBins);
    const magDb = new Float32Array(numFrames * numBins);
    const bufRe = new Float64Array(fftSize);
    const bufIm = new Float64Array(fftSize);
    let maxDb = -160;
    const norm = 2.0 / fftSize;

    for (let f = 0; f < numFrames; f++) {
      const start = f * hopSize;
      bufRe.fill(0);
      bufIm.fill(0);
      const lim = Math.min(fftSize, signal.length - start);
      for (let i = 0; i < lim; i++) {
        bufRe[i] = signal[start + i] * win[i];
      }
      fftInPlace(bufRe, bufIm, false);
      const offset = f * numBins;
      for (let k = 0; k < numBins; k++) {
        const re = bufRe[k];
        const im = bufIm[k];
        framesRe[offset + k] = re;
        framesIm[offset + k] = im;
        const mag = Math.hypot(re, im) * norm;
        const dbVal = 20 * Math.log10(Math.max(mag, 1e-8));
        magDb[offset + k] = dbVal;
        if (dbVal > maxDb) maxDb = dbVal;
      }
    }
    return {
      fftSize: fftSize,
      hopSize: hopSize,
      numFrames: numFrames,
      numBins: numBins,
      re: framesRe,
      im: framesIm,
      magDb: magDb,
      maxDb: maxDb
    };
  }

  /* ---------- Hermitian eigensolver (Cyclic Jacobi) ---------- */
  /**
   * Computes eigenvalues (descending) and orthonormal complex eigenvectors of an M x M
   * Hermitian matrix stored in row-major Float64Arrays (R_re, R_im).
   * Returns { values: Float64Array(M), vecRe: Float64Array(M*M), vecIm: Float64Array(M*M) }
   * where column j of vec (index r*M + j) is the eigenvector for values[j].
   */
  function hermitianEigen(R_re, R_im, M) {
    const A_re = new Float64Array(M * M);
    const A_im = new Float64Array(M * M);
    const V_re = new Float64Array(M * M);
    const V_im = new Float64Array(M * M);

    // Enforce exact Hermitian symmetry on a working copy
    let maxAbs = 0;
    for (let i = 0; i < M; i++) {
      V_re[i * M + i] = 1.0;
      const d = R_re[i * M + i];
      A_re[i * M + i] = d;
      A_im[i * M + i] = 0;
      if (Math.abs(d) > maxAbs) maxAbs = Math.abs(d);
      for (let j = i + 1; j < M; j++) {
        const re = 0.5 * (R_re[i * M + j] + R_re[j * M + i]);
        const im = 0.5 * (R_im[i * M + j] - R_im[j * M + i]);
        A_re[i * M + j] = re;
        A_im[i * M + j] = im;
        A_re[j * M + i] = re;
        A_im[j * M + i] = -im;
        const mag = Math.hypot(re, im);
        if (mag > maxAbs) maxAbs = mag;
      }
    }

    const tol = Math.max(1e-13 * maxAbs, 1e-18);
    const maxSweeps = 40;
    for (let sweep = 0; sweep < maxSweeps; sweep++) {
      let maxOff = 0;
      for (let p = 0; p < M - 1; p++) {
        for (let q = p + 1; q < M; q++) {
          const apqRe = A_re[p * M + q];
          const apqIm = A_im[p * M + q];
          const apqMag = Math.hypot(apqRe, apqIm);
          if (apqMag > maxOff) maxOff = apqMag;
          if (apqMag <= tol) continue;

          // Phase factor e^{j phi} = apq / |apq|
          const phRe = apqRe / apqMag;
          const phIm = apqIm / apqMag;
          const app = A_re[p * M + p];
          const aqq = A_re[q * M + q];
          const tau = (aqq - app) / (2.0 * apqMag);
          const t = tau >= 0
            ? 1.0 / (tau + Math.sqrt(1.0 + tau * tau))
            : -1.0 / (-tau + Math.sqrt(1.0 + tau * tau));
          const cos = 1.0 / Math.sqrt(1.0 + t * t);
          const sin = t * cos;

          // Unitary 2x2 rotation G acting on (p, q):
          // x_p' = cos*x_p - sin*conj(ph)*x_q
          // x_q' = sin*ph*x_p + cos*x_q
          // Apply A <- G^H A G (update rows p,q then cols p,q)
          const spRe = sin * phRe;
          const spIm = sin * phIm;

          for (let k = 0; k < M; k++) {
            if (k === p || k === q) continue;
            const akpRe = A_re[k * M + p];
            const akpIm = A_im[k * M + p];
            const akqRe = A_re[k * M + q];
            const akqIm = A_im[k * M + q];

            // A <- G^H A G where G = [[c, s*ph], [-s*conj(ph), c]]
            // new_kp = cos*akp - sin*conj(ph)*akq
            const nkpRe = cos * akpRe - (spRe * akqRe + spIm * akqIm);
            const nkpIm = cos * akpIm - (spRe * akqIm - spIm * akqRe);
            // new_kq = sin*ph*akp + cos*akq
            const nkqRe = (spRe * akpRe - spIm * akpIm) + cos * akqRe;
            const nkqIm = (spRe * akpIm + spIm * akpRe) + cos * akqIm;

            A_re[k * M + p] = nkpRe; A_im[k * M + p] = nkpIm;
            A_re[p * M + k] = nkpRe; A_im[p * M + k] = -nkpIm;
            A_re[k * M + q] = nkqRe; A_im[k * M + q] = nkqIm;
            A_re[q * M + k] = nkqRe; A_im[q * M + k] = -nkqIm;
          }

          A_re[p * M + p] = app - t * apqMag;
          A_im[p * M + p] = 0;
          A_re[q * M + q] = aqq + t * apqMag;
          A_im[q * M + q] = 0;
          A_re[p * M + q] = 0; A_im[p * M + q] = 0;
          A_re[q * M + p] = 0; A_im[q * M + p] = 0;

          // Accumulate eigenvectors V <- V G
          for (let k = 0; k < M; k++) {
            const vkpRe = V_re[k * M + p];
            const vkpIm = V_im[k * M + p];
            const vkqRe = V_re[k * M + q];
            const vkqIm = V_im[k * M + q];
            V_re[k * M + p] = cos * vkpRe - (spRe * vkqRe + spIm * vkqIm);
            V_im[k * M + p] = cos * vkpIm - (spRe * vkqIm - spIm * vkqRe);
            V_re[k * M + q] = (spRe * vkpRe - spIm * vkpIm) + cos * vkqRe;
            V_im[k * M + q] = (spRe * vkpIm + spIm * vkpRe) + cos * vkqIm;
          }
        }
      }
      if (maxOff <= tol) break;
    }

    // Sort eigenvalues descending
    const order = [];
    for (let i = 0; i < M; i++) order.push(i);
    order.sort(function (a, b) {
      return A_re[b * M + b] - A_re[a * M + a];
    });

    const values = new Float64Array(M);
    const vecRe = new Float64Array(M * M);
    const vecIm = new Float64Array(M * M);
    for (let j = 0; j < M; j++) {
      const src = order[j];
      values[j] = A_re[src * M + src];
      for (let r = 0; r < M; r++) {
        vecRe[r * M + j] = V_re[r * M + src];
        vecIm[r * M + j] = V_im[r * M + src];
      }
    }
    return { values: values, vecRe: vecRe, vecIm: vecIm };
  }

  /* ---------- Array geometry & basic acoustic helpers ---------- */
  function ulaPositions(M, spacingM) {
    const pos = [];
    const center = 0.5 * (M - 1);
    for (let m = 0; m < M; m++) {
      pos.push({ x: (m - center) * spacingM, y: 0 });
    }
    return pos;
  }

  function ucaPositions(M, radiusM) {
    const pos = [];
    for (let m = 0; m < M; m++) {
      const phi = (2 * Math.PI * m) / M;
      pos.push({ x: radiusM * Math.cos(phi), y: radiusM * Math.sin(phi) });
    }
    return pos;
  }

  /**
   * Matches ch03/core/geometry.py:
   * azimuth 0 is broadside (+y), positive azimuth turns toward +x.
   * unit = [sin(az), cos(az)], tau[m] = -dot(unit, pos[m] - pos[ref]) / c.
   */
  function planeWaveDelays(positions, azimuthRad, opts) {
    const cfg = opts || {};
    const refIndex = cfg.refIndex || 0;
    const cSound = cfg.soundSpeed || SPEED_OF_SOUND;
    const ux = Math.sin(azimuthRad);
    const uy = Math.cos(azimuthRad);
    const rx = positions[refIndex].x;
    const ry = positions[refIndex].y;
    const delays = new Float64Array(positions.length);
    for (let m = 0; m < positions.length; m++) {
      const dx = positions[m].x - rx;
      const dy = positions[m].y - ry;
      delays[m] = -(ux * dx + uy * dy) / cSound;
    }
    return delays;
  }

  function steeringVector(positions, freqHz, azimuthRad, opts) {
    const delays = planeWaveDelays(positions, azimuthRad, opts);
    const M = positions.length;
    const re = new Float64Array(M);
    const im = new Float64Array(M);
    const twoPiF = 2 * Math.PI * freqHz;
    for (let m = 0; m < M; m++) {
      const phase = -twoPiF * delays[m];
      re[m] = Math.cos(phase);
      im[m] = Math.sin(phase);
    }
    return { re: re, im: im, delays: delays };
  }

  /**
   * Windowed-sinc fractional delay: y[n] = x(n - delaySamples).
   */
  function fractionalDelay(signal, delaySamples, halfTaps) {
    const N = signal.length;
    const out = new Float64Array(N);
    const K = halfTaps || 8;
    const intDelay = Math.floor(delaySamples);
    const frac = delaySamples - intDelay;

    if (Math.abs(frac) < 1e-9) {
      for (let n = 0; n < N; n++) {
        const idx = n - intDelay;
        if (idx >= 0 && idx < N) out[n] = signal[idx];
      }
      return out;
    }

    const kernelLen = 2 * K + 1;
    const kernel = new Float64Array(kernelLen);
    let wSum = 0;
    for (let k = -K; k <= K; k++) {
      const x = k - frac;
      const sinc = Math.abs(x) < 1e-12 ? 1.0 : Math.sin(Math.PI * x) / (Math.PI * x);
      const win = 0.5 * (1 + Math.cos((Math.PI * x) / (K + 1)));
      const val = sinc * win;
      kernel[k + K] = val;
      wSum += val;
    }
    for (let i = 0; i < kernelLen; i++) kernel[i] /= wSum;

    for (let n = 0; n < N; n++) {
      const base = n - intDelay;
      let acc = 0;
      for (let k = -K; k <= K; k++) {
        const idx = base - k;
        if (idx >= 0 && idx < N) acc += signal[idx] * kernel[k + K];
      }
      out[n] = acc;
    }
    return out;
  }

  /**
   * Simple deterministic early-reflection + decaying late-tail room impulse response.
   */
  function simpleRoomIR(sampleRate, opts) {
    const cfg = opts || {};
    const rt60 = cfg.rt60 !== undefined ? cfg.rt60 : 0.35;
    const duration = cfg.duration !== undefined ? cfg.duration : Math.max(0.15, Math.min(rt60 * 1.2, 0.8));
    const N = Math.max(16, Math.round(duration * sampleRate));
    const ir = new Float64Array(N);
    ir[0] = 1.0;

    const reflections = cfg.earlyReflections || [
      { delayMs: 7.5, gain: 0.42 },
      { delayMs: 13.2, gain: -0.31 },
      { delayMs: 21.8, gain: 0.24 },
      { delayMs: 31.0, gain: -0.17 }
    ];
    for (let i = 0; i < reflections.length; i++) {
      const tap = Math.round((reflections[i].delayMs * 1e-3) * sampleRate);
      if (tap > 0 && tap < N) ir[tap] += reflections[i].gain;
    }

    if (rt60 > 0.05) {
      const rng = mulberry32(cfg.seed || 2026);
      const tailStart = Math.round(0.025 * sampleRate);
      const decay = Math.log(1e-3) / (rt60 * sampleRate);
      const tailGain = cfg.tailGain !== undefined ? cfg.tailGain : 0.12;
      for (let n = tailStart; n < N; n++) {
        ir[n] += tailGain * Math.exp(decay * (n - tailStart)) * randn(rng);
      }
    }
    return ir;
  }

  function convolve(signal, kernel) {
    const out = new Float64Array(signal.length);
    const M = kernel.length;
    for (let n = 0; n < signal.length; n++) {
      let acc = 0;
      const lim = Math.min(M, n + 1);
      for (let k = 0; k < lim; k++) acc += signal[n - k] * kernel[k];
      out[n] = acc;
    }
    return out;
  }

  /* ---------- Realistic multi-formant speech-like synthesizer + real WAV loader ---------- */
  function biquadResonator(input, sampleRate, freqHz, bwHz) {
    const N = input.length;
    const out = new Float64Array(N);
    const r = Math.exp((-Math.PI * bwHz) / sampleRate);
    const cosW = Math.cos((2 * Math.PI * freqHz) / sampleRate);
    const a1 = -2 * r * cosW;
    const a2 = r * r;
    const gain = 1 - r;
    let y1 = 0;
    let y2 = 0;
    for (let n = 0; n < N; n++) {
      const y = gain * input[n] - a1 * y1 - a2 * y2;
      y2 = y1;
      y1 = y;
      out[n] = y;
    }
    return out;
  }

  /**
   * Generates deterministic, speech-like formant bursts with pitch contour and fricatives.
   * Useful as zero-network fallback or dry source across DOA / AEC / WPE / Pipeline labs.
   */
  function synthesizeSpeechLike(sampleRate, durationSec, opts) {
    const cfg = opts || {};
    const N = Math.max(64, Math.round(durationSec * sampleRate));
    const rng = mulberry32(cfg.seed || 104729);
    const f0Base = cfg.f0Base || 145;
    const syllableRate = cfg.syllableRate || 3.4;
    const glottal = new Float64Array(N);
    const fric = new Float64Array(N);

    let phase = 0;
    let prevNoise = 0;
    for (let n = 0; n < N; n++) {
      const t = n / sampleRate;
      const cyc = (t * syllableRate) % 1.0;
      const env = cyc < 0.72
        ? Math.pow(Math.sin((Math.PI * cyc) / 0.72), 1.4)
        : 0.0;
      const f0 = f0Base * (1 + 0.14 * Math.sin(2 * Math.PI * 1.15 * t) + 0.05 * Math.cos(2 * Math.PI * 2.7 * t));
      phase += f0 / sampleRate;
      if (phase >= 1.0) phase -= 1.0;
      // Rich glottal-like sawtooth/pulse blend
      const pulse = Math.pow(1 - phase, 2.2) - 0.32 + 0.25 * Math.sin(2 * Math.PI * phase);
      glottal[n] = env * pulse;

      // High-passed consonant burst near syllable onset
      const rawN = randn(rng);
      const hp = rawN - 0.82 * prevNoise;
      prevNoise = rawN;
      const onset = cyc < 0.12 ? Math.sin((Math.PI * cyc) / 0.12) : 0;
      fric[n] = 0.26 * onset * hp;
    }

    const formants = cfg.formants || [
      [560, 85, 0.55],
      [1520, 120, 0.35],
      [2680, 180, 0.20]
    ];
    const out = new Float64Array(N);
    for (let f = 0; f < formants.length; f++) {
      const band = biquadResonator(glottal, sampleRate, formants[f][0], formants[f][1]);
      const w = formants[f][2];
      for (let n = 0; n < N; n++) out[n] += w * band[n];
    }
    for (let n = 0; n < N; n++) out[n] += fric[n];

    // Peak normalize to 0.72 for clean headroom
    let peak = 0;
    for (let n = 0; n < N; n++) {
      const a = Math.abs(out[n]);
      if (a > peak) peak = a;
    }
    const scale = peak > 1e-12 ? 0.72 / peak : 1.0;
    for (let n = 0; n < N; n++) out[n] *= scale;
    return out;
  }

  function resampleLinear(samples, srcRate, dstRate) {
    if (srcRate === dstRate) return new Float64Array(samples);
    const ratio = srcRate / dstRate;
    const outLen = Math.max(1, Math.round(samples.length / ratio));
    const out = new Float64Array(outLen);
    for (let i = 0; i < outLen; i++) {
      const pos = i * ratio;
      const i0 = Math.floor(pos);
      const i1 = Math.min(samples.length - 1, i0 + 1);
      const frac = pos - i0;
      out[i] = samples[i0] * (1 - frac) + samples[i1] * frac;
    }
    return out;
  }

  /**
   * Asynchronously fetches & decodes an external dry WAV file; returns Float64Array
   * at targetSampleRate, or null if unavailable (caller can use synthesizeSpeechLike fallback).
   */
  async function loadAudioUrl(url, targetSampleRate) {
    if (typeof fetch !== "function") return null;
    const AudioCtx = root.AudioContext || root.webkitAudioContext;
    if (!AudioCtx) return null;
    try {
      const resp = await fetch(url);
      if (!resp.ok) return null;
      const arr = await resp.arrayBuffer();
      const ctx = new AudioCtx();
      try {
        const decoded = await ctx.decodeAudioData(arr);
        const ch0 = decoded.getChannelData(0);
        const dstRate = targetSampleRate || decoded.sampleRate;
        return resampleLinear(ch0, decoded.sampleRate, dstRate);
      } finally {
        if (typeof ctx.close === "function") ctx.close().catch(function () {});
      }
    } catch (_err) {
      return null;
    }
  }

  function rms(signal) {
    if (!signal.length) return 0;
    let sum = 0;
    for (let i = 0; i < signal.length; i++) sum += signal[i] * signal[i];
    return Math.sqrt(sum / signal.length);
  }

  function db(powerRatio) {
    return 10 * Math.log10(Math.max(powerRatio, 1e-15));
  }

  /* ---------- 16-bit PCM WAV Encoder (Mono & Stereo) + Blob URL Registry ---------- */
  function encodeWav(channelsInput, sampleRate, opts) {
    const cfg = opts || {};
    const channels = Array.isArray(channelsInput) ? channelsInput : [channelsInput];
    const numChannels = channels.length;
    if (numChannels !== 1 && numChannels !== 2) {
      throw new Error("encodeWav supports 1 (mono) or 2 (stereo) channels");
    }
    const numSamples = channels[0].length;
    const gain = cfg.gain !== undefined ? cfg.gain : 1.0;
    const bytesPerSample = 2;
    const blockAlign = numChannels * bytesPerSample;
    const dataSize = numSamples * blockAlign;
    const bytes = new Uint8Array(44 + dataSize);
    const view = new DataView(bytes.buffer);

    function writeAscii(offset, str) {
      for (let i = 0; i < str.length; i++) bytes[offset + i] = str.charCodeAt(i);
    }

    writeAscii(0, "RIFF");
    view.setUint32(4, 36 + dataSize, true);
    writeAscii(8, "WAVE");
    writeAscii(12, "fmt ");
    view.setUint32(16, 16, true);
    view.setUint16(20, 1, true); // PCM
    view.setUint16(22, numChannels, true);
    view.setUint32(24, sampleRate, true);
    view.setUint32(28, sampleRate * blockAlign, true);
    view.setUint16(32, blockAlign, true);
    view.setUint16(34, 16, true);
    writeAscii(36, "data");
    view.setUint32(40, dataSize, true);

    let offset = 44;
    for (let n = 0; n < numSamples; n++) {
      for (let ch = 0; ch < numChannels; ch++) {
        const s = Math.round(channels[ch][n] * gain * 32767);
        view.setInt16(offset, Math.max(-32768, Math.min(32767, s)), true);
        offset += 2;
      }
    }
    return bytes;
  }

  function createBlobRegistry() {
    const urls = new Set();
    return {
      createWavUrl: function (channelsInput, sampleRate, opts) {
        const wavBytes = encodeWav(channelsInput, sampleRate, opts);
        const blob = new Blob([wavBytes], { type: "audio/wav" });
        const url = URL.createObjectURL(blob);
        urls.add(url);
        return url;
      },
      revoke: function (url) {
        if (urls.has(url)) {
          URL.revokeObjectURL(url);
          urls.delete(url);
        }
      },
      revokeAll: function () {
        urls.forEach(function (u) { URL.revokeObjectURL(u); });
        urls.clear();
      }
    };
  }

  /* ---------- Web Audio Real-Time Multi-Track Player + Cross-Iframe Mutex ---------- */
  function createAudioPlayer(opts) {
    const cfg = opts || {};
    const labId = cfg.labId || "lab";
    const onStateChange = typeof cfg.onStateChange === "function" ? cfg.onStateChange : function () {};
    const onTimeUpdate = typeof cfg.onTimeUpdate === "function" ? cfg.onTimeUpdate : function () {};

    let ctx = null;
    let sourceNode = null;
    let gainNode = null;
    let tracks = new Map();
    let activeTrackId = null;
    let isPlaying = false;
    let loop = cfg.loop !== undefined ? Boolean(cfg.loop) : true;
    let startCtxTime = 0;
    let pauseOffset = 0;
    let duration = 0;
    let rafId = null;

    function ensureContext() {
      if (!ctx) {
        const AudioCtx = root.AudioContext || root.webkitAudioContext;
        if (!AudioCtx) return null;
        ctx = new AudioCtx();
        gainNode = ctx.createGain();
        gainNode.gain.value = 0.85;
        gainNode.connect(ctx.destination);
      }
      if (ctx.state === "suspended" && typeof ctx.resume === "function") {
        ctx.resume().catch(function () {});
      }
      return ctx;
    }

    function buildBuffer(track) {
      const audioCtx = ensureContext();
      if (!audioCtx) return null;
      const chList = Array.isArray(track.channels) ? track.channels : [track.channels];
      const len = chList[0].length;
      const sr = track.sampleRate || 16000;
      const buf = audioCtx.createBuffer(chList.length, len, sr);
      for (let cIdx = 0; cIdx < chList.length; cIdx++) {
        const dest = buf.getChannelData(cIdx);
        const src = chList[cIdx];
        for (let i = 0; i < len; i++) {
          dest[i] = Math.max(-1, Math.min(1, src[i]));
        }
      }
      return buf;
    }

    function currentTime() {
      if (!duration) return 0;
      if (!isPlaying || !ctx) return Math.min(pauseOffset, duration);
      const elapsed = ctx.currentTime - startCtxTime;
      const pos = pauseOffset + elapsed;
      return loop ? (pos % duration) : Math.min(pos, duration);
    }

    function stopRaf() {
      if (rafId !== null && typeof cancelAnimationFrame === "function") {
        cancelAnimationFrame(rafId);
        rafId = null;
      }
    }

    function tick() {
      if (!isPlaying) return;
      onTimeUpdate(currentTime(), duration);
      if (typeof requestAnimationFrame === "function") {
        rafId = requestAnimationFrame(tick);
      }
    }

    function stopNode() {
      if (sourceNode) {
        sourceNode.onended = null;
        try { sourceNode.stop(); } catch (_e) {}
        try { sourceNode.disconnect(); } catch (_e) {}
        sourceNode = null;
      }
    }

    function notifyParentPlay() {
      try {
        if (root.parent && root.parent !== root) {
          root.parent.postMessage({ type: "masp:audio:play", labId: labId }, "*");
        }
      } catch (_e) {}
    }

    function startAt(offsetSec) {
      const track = tracks.get(activeTrackId);
      if (!track) return;
      const audioCtx = ensureContext();
      if (!audioCtx) return;
      if (!track.buffer) track.buffer = buildBuffer(track);
      if (!track.buffer) return;

      stopNode();
      duration = track.buffer.duration;
      const clamped = duration > 0 ? Math.max(0, Math.min(offsetSec, duration - 1e-4)) : 0;

      const node = audioCtx.createBufferSource();
      node.buffer = track.buffer;
      node.loop = loop;
      node.connect(gainNode);
      node.onended = function () {
        if (sourceNode === node && !loop) {
          isPlaying = false;
          pauseOffset = 0;
          sourceNode = null;
          stopRaf();
          onTimeUpdate(0, duration);
          onStateChange(getState());
        }
      };

      pauseOffset = clamped;
      startCtxTime = audioCtx.currentTime;
      node.start(0, clamped);
      sourceNode = node;
      isPlaying = true;
      notifyParentPlay();
      stopRaf();
      tick();
      onStateChange(getState());
    }

    function pause() {
      if (!isPlaying) return;
      pauseOffset = currentTime();
      isPlaying = false;
      stopNode();
      stopRaf();
      onTimeUpdate(pauseOffset, duration);
      onStateChange(getState());
    }

    function stop() {
      isPlaying = false;
      pauseOffset = 0;
      stopNode();
      stopRaf();
      onTimeUpdate(0, duration);
      onStateChange(getState());
    }

    function setTracks(trackList) {
      const wasPlaying = isPlaying;
      const prevTime = currentTime();
      tracks = new Map();
      for (let i = 0; i < trackList.length; i++) {
        const t = trackList[i];
        const chList = Array.isArray(t.channels) ? t.channels : [t.channels];
        tracks.set(t.id, {
          id: t.id,
          channels: chList,
          sampleRate: t.sampleRate || 16000,
          duration: chList[0].length / (t.sampleRate || 16000),
          buffer: null
        });
      }
      if (!activeTrackId || !tracks.has(activeTrackId)) {
        activeTrackId = trackList.length ? trackList[0].id : null;
      }
      const cur = tracks.get(activeTrackId);
      duration = cur ? cur.duration : 0;
      if (wasPlaying && cur) {
        startAt(duration > 0 ? prevTime % duration : 0);
      } else {
        pauseOffset = Math.min(prevTime, duration);
        onTimeUpdate(pauseOffset, duration);
        onStateChange(getState());
      }
    }

    function selectTrack(trackId) {
      if (!tracks.has(trackId) || trackId === activeTrackId) return;
      const offset = currentTime();
      activeTrackId = trackId;
      const cur = tracks.get(activeTrackId);
      duration = cur ? cur.duration : 0;
      if (isPlaying) {
        startAt(duration > 0 ? offset % duration : 0);
      } else {
        pauseOffset = Math.min(offset, duration);
        onTimeUpdate(pauseOffset, duration);
        onStateChange(getState());
      }
    }

    function play(trackId) {
      if (trackId && tracks.has(trackId)) activeTrackId = trackId;
      startAt(pauseOffset);
    }

    function togglePlay() {
      if (isPlaying) pause();
      else play();
    }

    function seek(sec) {
      const clamped = Math.max(0, Math.min(sec, duration));
      if (isPlaying) startAt(clamped);
      else {
        pauseOffset = clamped;
        onTimeUpdate(pauseOffset, duration);
      }
    }

    function setLoop(val) {
      loop = Boolean(val);
      if (sourceNode) sourceNode.loop = loop;
      onStateChange(getState());
    }

    function getWavBlob(trackId) {
      const t = tracks.get(trackId || activeTrackId);
      if (!t) return null;
      return new Blob([encodeWav(t.channels, t.sampleRate)], { type: "audio/wav" });
    }

    function getState() {
      return {
        labId: labId,
        activeTrackId: activeTrackId,
        isPlaying: isPlaying,
        loop: loop,
        currentTime: currentTime(),
        duration: duration
      };
    }

    function onWindowMessage(ev) {
      const data = ev && ev.data;
      if (!data || typeof data !== "object") return;
      if (data.type === "masp:audio:pause" || data.type === "masp-audio-pause") {
        if (!data.labId || data.labId !== labId) {
          pause();
        }
      }
    }

    if (typeof root.addEventListener === "function") {
      root.addEventListener("message", onWindowMessage);
    }

    function dispose() {
      stop();
      if (typeof root.removeEventListener === "function") {
        root.removeEventListener("message", onWindowMessage);
      }
      if (ctx && typeof ctx.close === "function") {
        ctx.close().catch(function () {});
        ctx = null;
      }
    }

    return {
      setTracks: setTracks,
      selectTrack: selectTrack,
      play: play,
      pause: pause,
      stop: stop,
      togglePlay: togglePlay,
      seek: seek,
      setLoop: setLoop,
      getWavBlob: getWavBlob,
      getState: getState,
      dispose: dispose
    };
  }

  root.LabDSP = {
    SPEED_OF_SOUND: SPEED_OF_SOUND,
    mulberry32: mulberry32,
    randn: randn,
    c: c,
    cAdd: cAdd,
    cSub: cSub,
    cMul: cMul,
    cDiv: cDiv,
    cConj: cConj,
    cAbs: cAbs,
    cAbs2: cAbs2,
    cArg: cArg,
    cExp: cExp,
    cScale: cScale,
    nextPow2: nextPow2,
    fftInPlace: fftInPlace,
    fft: fft,
    ifft: ifft,
    rfft: rfft,
    hannWindow: hannWindow,
    stft: stft,
    hermitianEigen: hermitianEigen,
    ulaPositions: ulaPositions,
    ucaPositions: ucaPositions,
    planeWaveDelays: planeWaveDelays,
    steeringVector: steeringVector,
    fractionalDelay: fractionalDelay,
    simpleRoomIR: simpleRoomIR,
    convolve: convolve,
    biquadResonator: biquadResonator,
    synthesizeSpeechLike: synthesizeSpeechLike,
    resampleLinear: resampleLinear,
    loadAudioUrl: loadAudioUrl,
    rms: rms,
    db: db,
    encodeWav: encodeWav,
    encodeWav16: encodeWav,
    createBlobRegistry: createBlobRegistry,
    createAudioPlayer: createAudioPlayer
  };
})(typeof window !== "undefined" ? window : globalThis);
