/*!
 * MASP Interactive Lab — Chapter 9: Multi-Target Source Tracking, Real LOCATA 4ch SRP-PHAT,
 * Mahalanobis Gating, JPDA/GNN, Particle Filter Resampling & ±179° Wrap-Seam Demo.
 * Loads real 16 kHz 4-channel offline LOCATA recordings via LabDSP.loadRealMultiChannelWav.
 * Standard entry: window.MaspLabInit(rootEl, opts)
 */
(function (global) {
  'use strict';

  var STYLE_ID = 'masp-tracking-lab-css';
  var LAB_ID = 'tracking';
  var SR = 16000;
  var SPEED_OF_SOUND = 343.0;
  var DT = 0.1; // 100 ms frame step (10 Hz tracking rate)
  var SRP_NFFT = 1024;
  var SRP_SPACING_M = 0.05; // 5 cm compact 4-mic linear baseline
  var MAX_REAL_SEC = 10.0;
  var REAL_MANIFEST_URL = 'real_audio/MANIFEST.json';

  var REAL_SAMPLES = {
    locata_t3: {
      id: 'locata_t3',
      file: 'real_audio/locata_t3_moving_4ch.wav',
      numTracks: 1,
      labelZh: '① LOCATA Task 3 · 真人行走（4ch 实录）',
      labelEn: '1. LOCATA Task 3 · Moving Human Speaker (4ch Real)',
      badgeZh: '真实 4 通道单人行走录音',
      badgeEn: 'Real 4-Ch Moving Speaker',
      datasetZh: 'IEEE LOCATA Challenge Task 3（单人步行移动说话，4 麦实录）',
      datasetEn: 'IEEE LOCATA Challenge Task 3 (Single Moving Human Speaker, 4-Ch Real)',
      license: 'ODC-By 1.0'
    },
    locata_t4: {
      id: 'locata_t4',
      file: 'real_audio/locata_t4_crossing_4ch.wav',
      numTracks: 2,
      labelZh: '② LOCATA Task 4 · 双人交叉（4ch 实录）',
      labelEn: '2. LOCATA Task 4 · Dual Crossing Speakers (4ch Real)',
      badgeZh: '真实 4 通道双人交叉录音',
      badgeEn: 'Real 4-Ch Dual Crossing',
      datasetZh: 'IEEE LOCATA Challenge Task 4（双人移动交叉说话，4 麦实录 · 对比 GNN vs JPDA）',
      datasetEn: 'IEEE LOCATA Challenge Task 4 (Two Moving/Crossing Speakers, 4-Ch Real · GNN vs JPDA)',
      license: 'ODC-By 1.0'
    },
    locata_t5: {
      id: 'locata_t5',
      file: 'real_audio/locata_t5_robot_4ch.wav',
      numTracks: 1,
      labelZh: '③ LOCATA Task 5 · 机器人自转（4ch 实录）',
      labelEn: '3. LOCATA Task 5 · Rotating Robot Array (4ch Real)',
      badgeZh: '真实 4 通道机器人平台自转',
      badgeEn: 'Real 4-Ch Rotating Robot',
      datasetZh: 'IEEE LOCATA Challenge Task 5（移动机器人麦克风阵列自转，相对方位快速变化）',
      datasetEn: 'IEEE LOCATA Challenge Task 5 (Rotating Robot Microphone Array, Fast Relative Azimuth)',
      license: 'ODC-By 1.0'
    }
  };

  // ---------------------------------------------------------------------------
  // Utility & HTML Escaping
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

  function isFiniteNum(v) {
    return typeof v === 'number' && isFinite(v);
  }

  function wrapAngleDeg(deg) {
    return ((deg + 180) % 360 + 360) % 360 - 180;
  }

  function angleDiffDeg(a, b) {
    return wrapAngleDeg(a - b);
  }

  function createRng(seed) {
    var s = (seed >>> 0) || 1;
    function next() {
      s = (s + 0x6D2B79F5) >>> 0;
      var t = Math.imul(s ^ (s >>> 15), 1 | s);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    }
    function randn() {
      var u1 = Math.max(1e-12, next());
      var u2 = next();
      return Math.sqrt(-2.0 * Math.log(u1)) * Math.cos(2.0 * Math.PI * u2);
    }
    return { next: next, randn: randn };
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
      var wStepRe = Math.cos(angle);
      var wStepIm = Math.sin(angle);
      for (var k = 0; k < n; k += len) {
        var wRe = 1.0, wIm = 0.0;
        for (var m = 0; m < half; m++) {
          var uRe = re[k + m], uIm = im[k + m];
          var vRe = re[k + m + half] * wRe - im[k + m + half] * wIm;
          var vIm = re[k + m + half] * wIm + im[k + m + half] * wRe;
          re[k + m] = uRe + vRe;
          im[k + m] = uIm + vIm;
          re[k + m + half] = uRe - vRe;
          im[k + m + half] = uIm - vIm;
          var nr = wRe * wStepRe - wIm * wStepIm;
          wIm = wRe * wStepIm + wIm * wStepRe;
          wRe = nr;
        }
      }
    }
    if (inverse) {
      for (var p = 0; p < n; p++) {
        re[p] /= n;
        im[p] /= n;
      }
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
    function ws(off, s) { for (var i = 0; i < s.length; i++) bytes[off + i] = s.charCodeAt(i); }
    ws(0, 'RIFF'); view.setUint32(4, 36 + n * 2, true); ws(8, 'WAVE');
    ws(12, 'fmt '); view.setUint32(16, 16, true); view.setUint16(20, 1, true);
    view.setUint16(22, 1, true); view.setUint32(24, sampleRate, true);
    view.setUint32(28, sampleRate * 2, true); view.setUint16(32, 2, true);
    view.setUint16(34, 16, true); ws(36, 'data'); view.setUint32(40, n * 2, true);
    for (var i = 0; i < n; i++) {
      var q = Math.round(clamp(samples[i], -1, 1) * 32767);
      view.setInt16(44 + i * 2, clamp(q, -32768, 32767), true);
    }
    return bytes;
  }

  // ---------------------------------------------------------------------------
  // Real 4-Channel Broadband Frame-by-Frame SRP-PHAT Front-End
  // ---------------------------------------------------------------------------
  var SRP_ANGLES = (function () {
    var arr = [];
    for (var deg = -90; deg <= 90; deg += 2) arr.push(deg);
    return arr; // 91 angles
  })();

  var SRP_HANN = (function () {
    var w = new Float64Array(SRP_NFFT);
    for (var i = 0; i < SRP_NFFT; i++) {
      w[i] = 0.5 * (1.0 - Math.cos((2.0 * Math.PI * i) / (SRP_NFFT - 1)));
    }
    return w;
  })();

  /**
   * Computes frame-by-frame broadband SRP-PHAT spatial spectrum and real DOA peaks
   * directly from a real multi-channel 16 kHz LOCATA WAV recording.
   */
  function extractRealSrpPhatFrames(channels, sampleRate, numTracks) {
    var sr = sampleRate || SR;
    var M = Math.min(channels.length, 4);
    var maxSamples = Math.min(channels[0].length, Math.round(MAX_REAL_SEC * sr));
    var hopSamples = Math.round(DT * sr);
    var nSteps = Math.max(10, Math.floor((maxSamples - SRP_NFFT) / hopSamples) + 1);
    var durationSec = (nSteps - 1) * DT;

    // 4-mic linear positions centered at 0
    var posX = [];
    for (var m = 0; m < M; m++) posX.push((m - 0.5 * (M - 1)) * SRP_SPACING_M);

    var pairs = [];
    for (var a = 0; a < M; a++) {
      for (var b = a + 1; b < M; b++) {
        pairs.push({ a: a, b: b, dx: posX[a] - posX[b] });
      }
    }

    var nAng = SRP_ANGLES.length;
    var sinTable = new Float64Array(nAng);
    for (var ai = 0; ai < nAng; ai++) sinTable[ai] = Math.sin((SRP_ANGLES[ai] * Math.PI) / 180.0);

    var fLowBin = Math.max(1, Math.round((300.0 / sr) * SRP_NFFT));
    var fHighBin = Math.min((SRP_NFFT >> 1) - 1, Math.round((4000.0 / sr) * SRP_NFFT));

    // Pre-pass: compute per-frame RMS to derive adaptive speech activity (VAD) threshold
    var frameRms = new Float64Array(nSteps);
    var rmsList = [];
    for (var k0 = 0; k0 < nSteps; k0++) {
      var st0 = k0 * hopSamples;
      var sumE = 0;
      for (var i0 = 0; i0 < SRP_NFFT; i0++) {
        var v0 = channels[0][st0 + i0];
        sumE += v0 * v0;
      }
      var r = Math.sqrt(sumE / SRP_NFFT);
      frameRms[k0] = r;
      rmsList.push(r);
    }
    rmsList.sort(function (x, y) { return x - y; });
    var medRms = rmsList[Math.floor(rmsList.length * 0.55)] || 1e-4;
    var p15Rms = rmsList[Math.floor(rmsList.length * 0.15)] || 1e-5;
    var vadThresh = Math.max(1e-4, Math.min(medRms * 0.30, p15Rms * 2.4 + 1e-4));

    var specRe = [];
    var specIm = [];
    for (var mc = 0; mc < M; mc++) {
      specRe.push(new Float64Array(SRP_NFFT));
      specIm.push(new Float64Array(SRP_NFFT));
    }
    var gccRe = new Float64Array(SRP_NFFT);
    var gccIm = new Float64Array(SRP_NFFT);

    var times = [];
    var srpMaps = [];
    var rawFramesObs = [];
    var dropoutWindows = [];
    var inDropout = false;
    var dropStart = 0;

    for (var k = 0; k < nSteps; k++) {
      var t = Number((k * DT).toFixed(2));
      times.push(t);
      var offset = k * hopSamples;
      var active = frameRms[k] >= vadThresh;

      if (!active && !inDropout) {
        inDropout = true;
        dropStart = t;
      } else if (active && inDropout) {
        if (t - dropStart >= 0.35) {
          dropoutWindows.push({ tStart: dropStart, tEnd: t });
        }
        inDropout = false;
      }

      // FFT each channel
      for (var m2 = 0; m2 < M; m2++) {
        var rBuf = specRe[m2];
        var iBuf = specIm[m2];
        var ch = channels[m2];
        for (var n = 0; n < SRP_NFFT; n++) {
          rBuf[n] = ch[offset + n] * SRP_HANN[n];
          iBuf[n] = 0.0;
        }
        fftInPlace(rBuf, iBuf, false);
      }

      var srp = new Float32Array(nAng);
      for (var p = 0; p < pairs.length; p++) {
        var pa = pairs[p].a;
        var pb = pairs[p].b;
        var dx = pairs[p].dx;
        var ra = specRe[pa], ia = specIm[pa];
        var rb = specRe[pb], ib = specIm[pb];

        gccRe.fill(0.0);
        gccIm.fill(0.0);
        for (var f = fLowBin; f <= fHighBin; f++) {
          var cr = ra[f] * rb[f] + ia[f] * ib[f];
          var ci = ia[f] * rb[f] - ra[f] * ib[f];
          var mag = Math.hypot(cr, ci) + 1e-8;
          var wr = cr / mag;
          var wi = ci / mag;
          gccRe[f] = wr;
          gccIm[f] = wi;
          gccRe[SRP_NFFT - f] = wr;
          gccIm[SRP_NFFT - f] = -wi;
        }
        fftInPlace(gccRe, gccIm, true);

        for (var aIdx = 0; aIdx < nAng; aIdx++) {
          var lagSamples = (-dx * sinTable[aIdx] / SPEED_OF_SOUND) * sr;
          var lagInt = Math.floor(lagSamples);
          var frac = lagSamples - lagInt;
          var idx0 = ((lagInt % SRP_NFFT) + SRP_NFFT) % SRP_NFFT;
          var idx1 = (idx0 + 1) % SRP_NFFT;
          srp[aIdx] += (1.0 - frac) * gccRe[idx0] + frac * gccRe[idx1];
        }
      }

      // Normalize SRP map to [0, 1] for heatmap visualization
      var minS = Infinity, maxS = -Infinity;
      for (var s1 = 0; s1 < nAng; s1++) {
        if (srp[s1] < minS) minS = srp[s1];
        if (srp[s1] > maxS) maxS = srp[s1];
      }
      var normMap = new Float32Array(nAng);
      var span = Math.max(1e-6, maxS - minS);
      for (var s2 = 0; s2 < nAng; s2++) {
        normMap[s2] = (srp[s2] - minS) / span;
      }
      srpMaps.push(normMap);

      // Peak picking for real DOA detections (only on voice-active frames)
      var dets = [];
      if (active) {
        var candidates = [];
        for (var idx = 1; idx < nAng - 1; idx++) {
          if (srp[idx] >= srp[idx - 1] && srp[idx] >= srp[idx + 1]) {
            // Parabolic sub-bin interpolation
            var yL = srp[idx - 1], yC = srp[idx], yR = srp[idx + 1];
            var den = (yL - 2 * yC + yR);
            var delta = Math.abs(den) > 1e-12 ? clamp(0.5 * (yL - yR) / den, -0.5, 0.5) : 0;
            candidates.push({
              deg: clamp(SRP_ANGLES[idx] + delta * 2.0, -89.0, 89.0),
              score: normMap[idx]
            });
          }
        }
        if (candidates.length === 0) {
          var bestI = 0;
          for (var bi = 1; bi < nAng; bi++) if (srp[bi] > srp[bestI]) bestI = bi;
          candidates.push({ deg: SRP_ANGLES[bestI], score: normMap[bestI] });
        }
        candidates.sort(function (u, v) { return v.score - u.score; });

        var maxPeaks = numTracks >= 2 ? 3 : 2;
        var minSepDeg = 14.0;
        for (var ci = 0; ci < candidates.length && dets.length < maxPeaks; ci++) {
          var cand = candidates[ci];
          if (dets.length > 0 && cand.score < (numTracks >= 2 ? 0.58 : 0.72)) break;
          var tooClose = false;
          for (var di = 0; di < dets.length; di++) {
            if (Math.abs(cand.deg - dets[di].z) < minSepDeg) {
              tooClose = true;
              break;
            }
          }
          if (!tooClose) {
            dets.push({
              z: cand.deg,
              score: cand.score,
              isClutter: dets.length >= numTracks,
              isCustom: false,
              isSrpReal: true
            });
          }
        }
      }
      rawFramesObs.push(dets);
    }

    if (inDropout && durationSec - dropStart >= 0.35) {
      dropoutWindows.push({ tStart: dropStart, tEnd: durationSec });
    }

    // Determine real initial track angle(s) from the earliest strong active SRP-PHAT frames
    var initTracks = [];
    var firstAng = 0.0;
    for (var fi = 0; fi < rawFramesObs.length; fi++) {
      if (rawFramesObs[fi].length > 0) {
        firstAng = rawFramesObs[fi][0].z;
        break;
      }
    }
    initTracks.push({ id: 'A', initTheta: firstAng, initVel: 0.0 });

    if (numTracks >= 2) {
      var secondAng = clamp(-firstAng, -60, 60);
      for (var fi2 = 0; fi2 < Math.min(25, rawFramesObs.length); fi2++) {
        for (var oi = 0; oi < rawFramesObs[fi2].length; oi++) {
          if (Math.abs(rawFramesObs[fi2][oi].z - firstAng) >= 18.0) {
            secondAng = rawFramesObs[fi2][oi].z;
            fi2 = 9999;
            break;
          }
        }
      }
      initTracks.push({ id: 'B', initTheta: secondAng, initVel: 0.0 });
    }

    return {
      times: times,
      nSteps: nSteps,
      durationSec: durationSec,
      srpMaps: srpMaps,
      rawFramesObs: rawFramesObs,
      dropoutWindows: dropoutWindows,
      initTracks: initTracks
    };
  }

  // ---------------------------------------------------------------------------
  // 2x2 Matrix & Linear Algebra Core for Angle-Velocity Tracking
  // State vector x = [theta_deg, omega_deg_s]^T, H = [1, 0]
  // ---------------------------------------------------------------------------
  function mat2Mul(A, B) {
    return [
      A[0] * B[0] + A[1] * B[2],
      A[0] * B[1] + A[1] * B[3],
      A[2] * B[0] + A[3] * B[2],
      A[2] * B[1] + A[3] * B[3]
    ];
  }

  function mat2MulT(A, B) {
    return [
      A[0] * B[0] + A[1] * B[1],
      A[0] * B[2] + A[1] * B[3],
      A[2] * B[0] + A[3] * B[1],
      A[2] * B[2] + A[3] * B[3]
    ];
  }

  function mat2Add(A, B) {
    return [A[0] + B[0], A[1] + B[1], A[2] + B[2], A[3] + B[3]];
  }

  function mat2SymClamp(P) {
    var p01 = 0.5 * (P[1] + P[2]);
    var p00 = Math.max(1e-4, isFiniteNum(P[0]) ? P[0] : 1.0);
    var p11 = Math.max(1e-4, isFiniteNum(P[3]) ? P[3] : 1.0);
    var maxOff = Math.sqrt(p00 * p11) * 0.999;
    p01 = clamp(isFiniteNum(p01) ? p01 : 0, -maxOff, maxOff);
    return [p00, p01, p01, p11];
  }

  function buildMotionModel(modelType, dt, qAcc) {
    var q = Math.max(0.5, qAcc);
    if (modelType === 'langevin') {
      var beta = 1.25;
      var a = Math.exp(-beta * dt);
      var vBar = Math.max(6.0, 1.35 * q);
      var b2 = vBar * vBar * (1.0 - a * a);
      var F = [1.0, (1.0 - a) / beta, 0.0, a];
      var Q = [
        0.25 * dt * dt * b2 + 0.04 * dt * q * q * 0.02,
        0.5 * dt * b2,
        0.5 * dt * b2,
        b2 + 1e-3
      ];
      return { F: F, Q: mat2SymClamp(Q) };
    }
    if (modelType === 'dwell') {
      var betaD = 3.8;
      var aD = Math.exp(-betaD * dt);
      var vBarD = Math.max(1.8, 0.25 * q);
      var b2D = vBarD * vBarD * (1.0 - aD * aD);
      var FD = [1.0, (1.0 - aD) / betaD, 0.0, aD];
      var QD = [
        0.25 * dt * dt * b2D + 0.02,
        0.5 * dt * b2D,
        0.5 * dt * b2D,
        b2D + 1e-3
      ];
      return { F: FD, Q: mat2SymClamp(QD) };
    }
    var q2 = q * q;
    var Fcv = [1.0, dt, 0.0, 1.0];
    var Qcv = [
      q2 * (dt * dt * dt) / 3.0 + 0.01,
      q2 * (dt * dt) / 2.0,
      q2 * (dt * dt) / 2.0,
      q2 * dt + 0.01
    ];
    return { F: Fcv, Q: mat2SymClamp(Qcv) };
  }

  function kfPredict(state, P, F, Q) {
    var xPred = [
      F[0] * state[0] + F[1] * state[1],
      F[2] * state[0] + F[3] * state[1]
    ];
    var FP = mat2Mul(F, P);
    var PPred = mat2SymClamp(mat2Add(mat2MulT(FP, F), Q));
    return { x: xPred, P: PPred };
  }

  function kfUpdateScalar(xPred, PPred, z, R) {
    var nu = angleDiffDeg(z, xPred[0]);
    var S = Math.max(1e-4, PPred[0] + R);
    var K0 = PPred[0] / S;
    var K1 = PPred[2] / S;
    var xPost = [xPred[0] + K0 * nu, xPred[1] + K1 * nu];
    var I_KH = [1.0 - K0, 0.0, -K1, 1.0];
    var tmp = mat2MulT(mat2Mul(I_KH, PPred), I_KH);
    var KRK = [K0 * K0 * R, K0 * K1 * R, K1 * K0 * R, K1 * K1 * R];
    var PPost = mat2SymClamp(mat2Add(tmp, KRK));
    var nis = (nu * nu) / S;
    var likelihood = Math.exp(-0.5 * Math.min(nis, 60.0)) / Math.sqrt(2.0 * Math.PI * S);
    return { x: xPost, P: PPost, nu: nu, S: S, nis: nis, K: [K0, K1], likelihood: Math.max(1e-15, likelihood) };
  }

  function momentMatch(weights, means, covs) {
    var wSum = 0;
    for (var i = 0; i < weights.length; i++) wSum += weights[i];
    if (wSum <= 1e-15) {
      return { x: means[0].slice(), P: mat2SymClamp(covs[0]) };
    }
    var mx = 0, mv = 0;
    for (var j = 0; j < weights.length; j++) {
      var w = weights[j] / wSum;
      mx += w * means[j][0];
      mv += w * means[j][1];
    }
    var p00 = 0, p01 = 0, p11 = 0;
    for (var k = 0; k < weights.length; k++) {
      var wk = weights[k] / wSum;
      var dx = means[k][0] - mx;
      var dv = means[k][1] - mv;
      p00 += wk * (covs[k][0] + dx * dx);
      p01 += wk * (covs[k][1] + dx * dv);
      p11 += wk * (covs[k][3] + dv * dv);
    }
    return { x: [mx, mv], P: mat2SymClamp([p00, p01, p01, p11]) };
  }

  // ---------------------------------------------------------------------------
  // Track Filter Wrapper: CV / Langevin / IMM
  // ---------------------------------------------------------------------------
  function createTrack(id, initTheta, initVel, filterType) {
    var initP = [25.0, 0.0, 0.0, 49.0];
    if (filterType === 'imm') {
      return {
        id: id,
        filterType: 'imm',
        mu: [0.45, 0.55],
        modes: [
          { type: 'dwell', x: [initTheta, initVel], P: initP.slice() },
          { type: 'cv', x: [initTheta, initVel], P: initP.slice() }
        ],
        x: [initTheta, initVel],
        P: initP.slice()
      };
    }
    return {
      id: id,
      filterType: filterType,
      x: [initTheta, initVel],
      P: initP.slice()
    };
  }

  var IMM_TRANS = [
    [0.92, 0.08],
    [0.10, 0.90]
  ];

  function predictTrack(track, dt, qAcc) {
    if (track.filterType === 'imm') {
      var mu = track.mu;
      var c = [
        IMM_TRANS[0][0] * mu[0] + IMM_TRANS[1][0] * mu[1],
        IMM_TRANS[0][1] * mu[0] + IMM_TRANS[1][1] * mu[1]
      ];
      c[0] = Math.max(1e-9, c[0]);
      c[1] = Math.max(1e-9, c[1]);

      var mixed = [];
      for (var j = 0; j < 2; j++) {
        var w0 = (IMM_TRANS[0][j] * mu[0]) / c[j];
        var w1 = (IMM_TRANS[1][j] * mu[1]) / c[j];
        mixed.push(momentMatch(
          [w0, w1],
          [track.modes[0].x, track.modes[1].x],
          [track.modes[0].P, track.modes[1].P]
        ));
      }

      var m0 = buildMotionModel('dwell', dt, qAcc);
      var m1 = buildMotionModel('cv', dt, qAcc * 1.35);
      var p0 = kfPredict(mixed[0].x, mixed[0].P, m0.F, m0.Q);
      var p1 = kfPredict(mixed[1].x, mixed[1].P, m1.F, m1.Q);
      track.predModes = [p0, p1];
      track.predC = c;

      var fusedPred = momentMatch(c, [p0.x, p1.x], [p0.P, p1.P]);
      track.xPred = fusedPred.x;
      track.PPred = fusedPred.P;
      return;
    }

    var mdl = buildMotionModel(track.filterType, dt, qAcc);
    var pred = kfPredict(track.x, track.P, mdl.F, mdl.Q);
    track.xPred = pred.x;
    track.PPred = pred.P;
  }

  function updateTrackWeighted(track, weightedObs, beta0, R) {
    if (track.filterType === 'imm') {
      var modePosts = [];
      var modeLikes = [1.0, 1.0];

      for (var m = 0; m < 2; m++) {
        var pm = track.predModes[m];
        var compWeights = [];
        var compMeans = [];
        var compCovs = [];
        var avgLike = 0;

        if (beta0 > 1e-12) {
          compWeights.push(beta0);
          compMeans.push(pm.x);
          compCovs.push(pm.P);
          avgLike += beta0 * (1.0 / Math.sqrt(2.0 * Math.PI * (pm.P[0] + R)));
        }
        for (var k = 0; k < weightedObs.length; k++) {
          var item = weightedObs[k];
          if (item.beta <= 1e-12) continue;
          var upd = kfUpdateScalar(pm.x, pm.P, item.z, R);
          compWeights.push(item.beta);
          compMeans.push(upd.x);
          compCovs.push(upd.P);
          avgLike += item.beta * upd.likelihood;
        }
        var postM = momentMatch(compWeights, compMeans, compCovs);
        modePosts.push(postM);
        modeLikes[m] = Math.max(1e-15, avgLike);
      }

      if (weightedObs.length === 0) {
        track.mu = [track.predC[0], track.predC[1]];
      } else {
        var u0 = track.predC[0] * modeLikes[0];
        var u1 = track.predC[1] * modeLikes[1];
        var uSum = u0 + u1;
        track.mu = uSum > 1e-18 ? [clamp(u0 / uSum, 0.03, 0.97), clamp(u1 / uSum, 0.03, 0.97)] : [0.5, 0.5];
      }
      track.modes[0].x = modePosts[0].x;
      track.modes[0].P = modePosts[0].P;
      track.modes[1].x = modePosts[1].x;
      track.modes[1].P = modePosts[1].P;

      var fused = momentMatch(track.mu, [modePosts[0].x, modePosts[1].x], [modePosts[0].P, modePosts[1].P]);
      track.x = fused.x;
      track.P = fused.P;
      return;
    }

    var cw = [];
    var cm = [];
    var cc = [];
    if (beta0 > 1e-12) {
      cw.push(beta0);
      cm.push(track.xPred);
      cc.push(track.PPred);
    }
    for (var j = 0; j < weightedObs.length; j++) {
      var wo = weightedObs[j];
      if (wo.beta <= 1e-12) continue;
      var u = kfUpdateScalar(track.xPred, track.PPred, wo.z, R);
      cw.push(wo.beta);
      cm.push(u.x);
      cc.push(u.P);
    }
    var merged = momentMatch(cw, cm, cc);
    track.x = merged.x;
    track.P = merged.P;
  }

  // ---------------------------------------------------------------------------
  // Data Association: GNN & JPDA
  // ---------------------------------------------------------------------------
  function associateGNN(tracks, obsList, R, gamma) {
    var T = tracks.length;
    var M = obsList.length;
    var nisMat = [];
    var SArr = [];
    for (var i = 0; i < T; i++) {
      var Si = Math.max(1e-4, tracks[i].PPred[0] + R);
      SArr.push(Si);
      var row = [];
      for (var j = 0; j < M; j++) {
        var nu = angleDiffDeg(obsList[j].z, tracks[i].xPred[0]);
        row.push((nu * nu) / Si);
      }
      nisMat.push(row);
    }

    var bestAssign = new Array(T).fill(-1);
    var bestCost = T * gamma + 1e-9;

    if (T === 1) {
      for (var j1 = 0; j1 < M; j1++) {
        if (nisMat[0][j1] <= gamma && nisMat[0][j1] < bestCost) {
          bestCost = nisMat[0][j1];
          bestAssign[0] = j1;
        }
      }
    } else if (T === 2) {
      for (var a0 = -1; a0 < M; a0++) {
        var c0 = a0 === -1 ? gamma : nisMat[0][a0];
        if (a0 !== -1 && c0 > gamma) continue;
        for (var a1 = -1; a1 < M; a1++) {
          if (a0 !== -1 && a1 === a0) continue;
          var c1 = a1 === -1 ? gamma : nisMat[1][a1];
          if (a1 !== -1 && c1 > gamma) continue;
          var total = c0 + c1;
          if (total < bestCost - 1e-12) {
            bestCost = total;
            bestAssign = [a0, a1];
          }
        }
      }
    }

    var trackWeights = [];
    var obsAccepted = new Array(M).fill(false);
    var obsInAnyGate = new Array(M).fill(false);
    for (var jCheck = 0; jCheck < M; jCheck++) {
      for (var iCheck = 0; iCheck < T; iCheck++) {
        if (nisMat[iCheck][jCheck] <= gamma) obsInAnyGate[jCheck] = true;
      }
    }

    for (var tIdx = 0; tIdx < T; tIdx++) {
      var chosen = bestAssign[tIdx];
      if (chosen >= 0) {
        obsAccepted[chosen] = true;
        trackWeights.push({ weightedObs: [{ z: obsList[chosen].z, beta: 1.0, obsIdx: chosen }], beta0: 0.0 });
      } else {
        trackWeights.push({ weightedObs: [], beta0: 1.0 });
      }
    }

    return {
      trackWeights: trackWeights,
      nisMat: nisMat,
      SArr: SArr,
      obsAccepted: obsAccepted,
      obsInAnyGate: obsInAnyGate
    };
  }

  function associateJPDA(tracks, obsList, R, gamma, clutterDensity) {
    var T = tracks.length;
    var M = obsList.length;
    var nisMat = [];
    var SArr = [];
    var gatedIdx = [];
    var obsInAnyGate = new Array(M).fill(false);

    for (var i = 0; i < T; i++) {
      var Si = Math.max(1e-4, tracks[i].PPred[0] + R);
      SArr.push(Si);
      var row = [];
      var gList = [];
      for (var j = 0; j < M; j++) {
        var nu = angleDiffDeg(obsList[j].z, tracks[i].xPred[0]);
        var d2 = (nu * nu) / Si;
        row.push(d2);
        if (d2 <= gamma) {
          gList.push(j);
          obsInAnyGate[j] = true;
        }
      }
      nisMat.push(row);
      gatedIdx.push(gList);
    }

    var Pd = 0.90;
    var Pg = 0.98;
    var lambdaC = Math.max(0.002, (clutterDensity + 0.15) / 180.0);

    var events = [];
    if (T === 1) {
      var opts0 = [-1].concat(gatedIdx[0]);
      for (var k0 = 0; k0 < opts0.length; k0++) events.push([opts0[k0]]);
    } else if (T === 2) {
      var o0 = [-1].concat(gatedIdx[0]);
      var o1 = [-1].concat(gatedIdx[1]);
      for (var p0 = 0; p0 < o0.length; p0++) {
        for (var p1 = 0; p1 < o1.length; p1++) {
          if (o0[p0] !== -1 && o0[p0] === o1[p1]) continue;
          events.push([o0[p0], o1[p1]]);
        }
      }
    }

    var eventProbs = [];
    var maxLogW = -Infinity;
    var logWeights = [];

    for (var e = 0; e < events.length; e++) {
      var ev = events[e];
      var logW = 0.0;
      for (var ti = 0; ti < T; ti++) {
        var aj = ev[ti];
        if (aj === -1) {
          logW += Math.log(Math.max(1e-6, (1.0 - Pd * Pg) * lambdaC));
        } else {
          var Si2 = SArr[ti];
          var d2Val = nisMat[ti][aj];
          var logLik = -0.5 * Math.log(2.0 * Math.PI * Si2) - 0.5 * d2Val;
          logW += Math.log(Pd) + logLik;
        }
      }
      logWeights.push(logW);
      if (logW > maxLogW) maxLogW = logW;
    }

    var sumW = 0;
    for (var e2 = 0; e2 < events.length; e2++) {
      var w = Math.exp(Math.max(-60, logWeights[e2] - maxLogW));
      eventProbs.push(w);
      sumW += w;
    }
    if (sumW <= 1e-18) sumW = 1.0;
    for (var e3 = 0; e3 < events.length; e3++) eventProbs[e3] /= sumW;

    var trackWeights = [];
    var obsAccepted = new Array(M).fill(false);

    for (var tr = 0; tr < T; tr++) {
      var betaMiss = 0.0;
      var obsBetaMap = {};
      for (var e4 = 0; e4 < events.length; e4++) {
        var assigned = events[e4][tr];
        var prob = eventProbs[e4];
        if (assigned === -1) {
          betaMiss += prob;
        } else {
          obsBetaMap[assigned] = (obsBetaMap[assigned] || 0) + prob;
        }
      }
      var weightedObs = [];
      var keys = Object.keys(obsBetaMap);
      for (var ki = 0; ki < keys.length; ki++) {
        var obsIdx = Number(keys[ki]);
        var bVal = obsBetaMap[obsIdx];
        if (bVal > 1e-4) {
          weightedObs.push({ z: obsList[obsIdx].z, beta: bVal, obsIdx: obsIdx });
          if (bVal > 0.15) obsAccepted[obsIdx] = true;
        }
      }
      trackWeights.push({ weightedObs: weightedObs, beta0: betaMiss });
    }

    return {
      trackWeights: trackWeights,
      nisMat: nisMat,
      SArr: SArr,
      obsAccepted: obsAccepted,
      obsInAnyGate: obsInAnyGate
    };
  }

  function computeFrameOSPA(refAngles, estAngles, cutoffC) {
    var m = refAngles.length;
    var n = estAngles.length;
    if (m === 0 && n === 0) return 0.0;
    if (m === 0 || n === 0) return cutoffC;
    var nMax = Math.max(m, n);
    var p = 2;
    var bestSum = Infinity;
    if (m === 1 && n === 1) {
      var d = Math.min(cutoffC, Math.abs(angleDiffDeg(refAngles[0], estAngles[0])));
      bestSum = d * d;
    } else if (m === 2 && n === 2) {
      var d00 = Math.min(cutoffC, Math.abs(angleDiffDeg(refAngles[0], estAngles[0])));
      var d11 = Math.min(cutoffC, Math.abs(angleDiffDeg(refAngles[1], estAngles[1])));
      var d01 = Math.min(cutoffC, Math.abs(angleDiffDeg(refAngles[0], estAngles[1])));
      var d10 = Math.min(cutoffC, Math.abs(angleDiffDeg(refAngles[1], estAngles[0])));
      bestSum = Math.min(d00 * d00 + d11 * d11, d01 * d01 + d10 * d10);
    } else {
      var small = m < n ? refAngles : estAngles;
      var big = m < n ? estAngles : refAngles;
      var da = Math.min(cutoffC, Math.abs(angleDiffDeg(small[0], big[0])));
      var db = Math.min(cutoffC, Math.abs(angleDiffDeg(small[0], big[1])));
      bestSum = Math.min(da * da, db * db) + cutoffC * cutoffC;
    }
    return Math.pow(bestSum / nMax, 1.0 / p);
  }

  // ---------------------------------------------------------------------------
  // Full Real-Audio Tracking Runner (SRP-PHAT -> Kalman/Langevin/IMM + GNN/JPDA)
  // ---------------------------------------------------------------------------
  function runTrackingOnRealSrp(realSrp, params, customOutliers) {
    if (!realSrp || !realSrp.nSteps) return null;
    var scenarioId = params.scenario || 'locata_t3';
    var filterType = params.filterType || 'imm';
    var assocType = params.assocType || 'jpda';
    var sigmaTheta = clamp(Number(params.sigmaTheta) || 6.0, 1.0, 18.0);
    var gamma = clamp(Number(params.gamma) || 9.0, 1.5, 20.0);
    var qAcc = clamp(Number(params.processNoise) || 14.0, 2.0, 45.0);
    var clutterDensity = clamp(Number(params.clutterDensity) || 0.0, 0.0, 2.0);
    var R = sigmaTheta * sigmaTheta;
    var rng = createRng((params.seed || 2026) * 97 + 13);

    var tracks = [];
    for (var ti = 0; ti < realSrp.initTracks.length; ti++) {
      var it = realSrp.initTracks[ti];
      tracks.push(createTrack(it.id, it.initTheta, it.initVel, filterType));
    }

    var history = [];
    var innovSqSum = 0.0;
    var innovCount = 0;
    var ospaSum = 0.0;
    var ospaCount = 0;
    var totalObsAll = 0;
    var rejectedObsAll = 0;
    var totalSrpDets = 0;
    var acceptedSrpDets = 0;
    var totalExtraClutter = 0;
    var rejectedExtraClutter = 0;
    var idswEvents = [];
    var prevTrackOrderSign = null;

    for (var k = 0; k < realSrp.nSteps; k++) {
      var t = realSrp.times[k];
      var obsList = [];
      var realDets = realSrp.rawFramesObs[k] || [];
      for (var rd = 0; rd < realDets.length; rd++) {
        obsList.push({
          z: realDets[rd].z,
          score: realDets[rd].score,
          isClutter: false,
          isCustom: false,
          isSrpReal: true
        });
      }

      // Optional extra stress-test clutter (default 0.0 => 100% pure real SRP-PHAT detections)
      if (clutterDensity > 0.001) {
        var L = Math.exp(-clutterDensity);
        var p = 1.0;
        var nClutter = 0;
        while (nClutter < 5) {
          p *= rng.next();
          if (p <= L) break;
          nClutter++;
        }
        for (var c = 0; c < nClutter; c++) {
          obsList.push({
            z: -86.0 + 172.0 * rng.next(),
            score: 0.4,
            isClutter: true,
            isCustom: false,
            isSrpReal: false
          });
        }
      }

      // User-clicked reflection outliers
      if (customOutliers && customOutliers.length > 0) {
        for (var u = 0; u < customOutliers.length; u++) {
          if (customOutliers[u].frameIdx === k) {
            obsList.push({
              z: clamp(customOutliers[u].theta, -89, 89),
              score: 0.5,
              isClutter: true,
              isCustom: true,
              isSrpReal: false
            });
          }
        }
      }

      if (k > 0) {
        for (var pr = 0; pr < tracks.length; pr++) {
          predictTrack(tracks[pr], DT, qAcc);
        }
      } else {
        for (var p0 = 0; p0 < tracks.length; p0++) {
          tracks[p0].xPred = tracks[p0].x.slice();
          tracks[p0].PPred = tracks[p0].P.slice();
          if (tracks[p0].filterType === 'imm') {
            tracks[p0].predModes = [
              { x: tracks[p0].modes[0].x.slice(), P: tracks[p0].modes[0].P.slice() },
              { x: tracks[p0].modes[1].x.slice(), P: tracks[p0].modes[1].P.slice() }
            ];
            tracks[p0].predC = tracks[p0].mu.slice();
          }
        }
      }

      var assoc = assocType === 'jpda'
        ? associateJPDA(tracks, obsList, R, gamma, clutterDensity)
        : associateGNN(tracks, obsList, R, gamma);

      var predSnapshots = tracks.map(function (tr, idx) {
        return {
          id: tr.id,
          xPred: tr.xPred.slice(),
          PPred: tr.PPred.slice(),
          S: assoc.SArr[idx],
          gateHalfWidth: Math.sqrt(gamma * assoc.SArr[idx]),
          weights: assoc.trackWeights[idx]
        };
      });

      for (var uIdx = 0; uIdx < tracks.length; uIdx++) {
        var tw = assoc.trackWeights[uIdx];
        for (var wj = 0; wj < tw.weightedObs.length; wj++) {
          var nu = angleDiffDeg(tw.weightedObs[wj].z, tracks[uIdx].xPred[0]);
          innovSqSum += tw.weightedObs[wj].beta * nu * nu;
          innovCount += tw.weightedObs[wj].beta;
        }
        updateTrackWeighted(tracks[uIdx], tw.weightedObs, tw.beta0, R);
      }

      var obsRecords = [];
      var realAnglesForOspa = [];
      for (var j = 0; j < obsList.length; j++) {
        var o = obsList[j];
        var inGate = assoc.obsInAnyGate[j];
        var minNis = Infinity;
        for (var iN = 0; iN < tracks.length; iN++) {
          if (assoc.nisMat[iN][j] < minNis) minNis = assoc.nisMat[iN][j];
        }
        totalObsAll++;
        if (!inGate) rejectedObsAll++;
        if (o.isSrpReal) {
          totalSrpDets++;
          if (inGate) acceptedSrpDets++;
          if (realAnglesForOspa.length < tracks.length) realAnglesForOspa.push(o.z);
        } else {
          totalExtraClutter++;
          if (!inGate) rejectedExtraClutter++;
        }
        obsRecords.push({
          z: o.z,
          isClutter: o.isClutter,
          isCustom: o.isCustom,
          isSrpReal: o.isSrpReal,
          inGate: inGate,
          accepted: assoc.obsAccepted[j],
          minNis: minNis
        });
      }

      var estAngles = tracks.map(function (tr) { return tr.x[0]; });
      if (realAnglesForOspa.length > 0) {
        ospaSum += computeFrameOSPA(realAnglesForOspa, estAngles, 25.0);
        ospaCount++;
      }

      // Crossing / order flip event detection for 2-track real recording (LOCATA Task 4)
      if (tracks.length === 2) {
        var diffAB = estAngles[0] - estAngles[1];
        if (Math.abs(diffAB) > 6.0) {
          var curSign = diffAB >= 0 ? 1 : -1;
          if (prevTrackOrderSign !== null && curSign !== prevTrackOrderSign) {
            idswEvents.push({
              frameIdx: k,
              t: t,
              theta: 0.5 * (estAngles[0] + estAngles[1]),
              fromId: 'A',
              toId: 'B'
            });
          }
          prevTrackOrderSign = curSign;
        }
      }

      history.push({
        k: k,
        t: t,
        estimates: tracks.map(function (tr) {
          return {
            id: tr.id,
            theta: tr.x[0],
            vel: tr.x[1],
            sigmaTheta: Math.sqrt(Math.max(1e-6, tr.P[0])),
            P: tr.P.slice(),
            mu: tr.mu ? tr.mu.slice() : null
          };
        }),
        preds: predSnapshots,
        observations: obsRecords
      });
    }

    var innovRms = innovCount > 0 ? Math.sqrt(innovSqSum / innovCount) : 0.0;
    var meanOspa = ospaCount > 0 ? ospaSum / ospaCount : 0.0;
    var allRejectRate = totalObsAll > 0 ? (100.0 * rejectedObsAll / totalObsAll) : 0.0;
    var srpLockRate = totalSrpDets > 0 ? (100.0 * acceptedSrpDets / totalSrpDets) : 0.0;

    return {
      scenario: scenarioId,
      durationSec: realSrp.durationSec,
      nSteps: realSrp.nSteps,
      srpMaps: realSrp.srpMaps,
      params: {
        sigmaTheta: sigmaTheta,
        gamma: gamma,
        processNoise: qAcc,
        clutterDensity: clutterDensity,
        filterType: filterType,
        assocType: assocType
      },
      times: realSrp.times,
      dropoutWindows: realSrp.dropoutWindows,
      history: history,
      idswEvents: idswEvents,
      metrics: {
        innovRmsDeg: innovRms,
        ospaDeg: meanOspa,
        crossingCount: idswEvents.length,
        allRejectRate: allRejectRate,
        srpLockRate: srpLockRate,
        totalObsAll: totalObsAll,
        rejectedObsAll: rejectedObsAll,
        totalSrpDets: totalSrpDets,
        acceptedSrpDets: acceptedSrpDets,
        totalExtraClutter: totalExtraClutter,
        rejectedExtraClutter: rejectedExtraClutter
      }
    };
  }

  // ---------------------------------------------------------------------------
  // Scoped CSS Injection
  // ---------------------------------------------------------------------------
  function injectStyles() {
    if (typeof document === 'undefined' || document.getElementById(STYLE_ID)) return;
    var css = [
      '.trk-lab{--t-bg:#F6F4EF;--t-panel:#FFFFFF;--t-soft:#FAF8F3;--t-ink:#1C1E21;--t-muted:#5A554D;--t-line:#DDD7CB;--t-line2:#C5BEB0;--t-blue:#1F5A92;--t-red:#B84A2E;--t-green:#237263;--t-amber:#B5741A;--t-purple:#6A4C93;font-family:system-ui,-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:var(--t-ink);background:var(--t-bg);border:1px solid var(--t-line);border-top:3px solid #262A30;border-radius:10px;padding:16px 18px;box-sizing:border-box;line-height:1.55;}',
      '.trk-lab *,.trk-lab *::before,.trk-lab *::after{box-sizing:border-box;}',
      '.trk-header{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-start;gap:10px 16px;padding-bottom:12px;margin-bottom:14px;border-bottom:1px solid var(--t-line);}',
      '.trk-kicker{font-size:11px;font-weight:750;letter-spacing:.08em;text-transform:uppercase;color:var(--t-red);margin-bottom:2px;}',
      '.trk-title{font-size:19px;font-weight:750;color:#14171A;letter-spacing:-.015em;}',
      '.trk-sub{font-size:13px;color:var(--t-muted);margin-top:3px;}',
      '.trk-status{padding:11px 14px;border-radius:8px;margin-bottom:12px;border:1px solid #C9D9E8;border-left:4px solid var(--t-blue);background:#EEF4FA;font-size:13px;}',
      '.trk-status.is-error{border-color:#E7BEB0;border-left-color:var(--t-red);background:#FDF2EE;color:#5C2214;}',
      '.trk-status code{display:inline-block;margin-top:5px;padding:3px 8px;border-radius:5px;background:#FFFFFF;border:1px solid #E2CEC6;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12.5px;color:#181B1F;}',
      '.trk-prov{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;padding:7px 11px;border-radius:7px;background:#EFF6F4;border:1px solid #C5DDD6;font-size:12.5px;color:#1F3B34;margin-bottom:12px;}',
      '.trk-prov-badge{display:inline-block;padding:2px 9px;border-radius:999px;background:#237263;color:#FFFFFF;font-size:11.5px;font-weight:700;}',
      '.trk-prov-meta{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11.5px;color:#3D524C;}',
      '.trk-presets{display:flex;flex-wrap:wrap;gap:7px;margin-bottom:10px;}',
      '.trk-btn{min-height:34px;padding:5px 12px;border-radius:6px;border:1px solid var(--t-line2);background:var(--t-panel);color:var(--t-ink);font:inherit;font-size:13px;font-weight:600;cursor:pointer;transition:background .14s,border-color .14s,color .14s;}',
      '.trk-btn:hover{border-color:var(--t-blue);color:var(--t-blue);}',
      '.trk-btn[aria-pressed="true"],.trk-btn.active{background:var(--t-blue);border-color:var(--t-blue);color:#FFFFFF;}',
      '.trk-btn.ok[aria-pressed="true"]{background:var(--t-green);border-color:var(--t-green);color:#FFFFFF;}',
      '.trk-btn.secondary{background:var(--t-soft);font-size:12px;min-height:30px;padding:4px 10px;}',
      '.trk-btn.danger:hover{border-color:var(--t-red);color:var(--t-red);}',
      '.trk-controls{background:var(--t-panel);border:1px solid var(--t-line);border-radius:8px;padding:12px 14px;margin-bottom:12px;}',
      '.trk-sliders-row{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px 14px;align-items:end;}',
      '.trk-modes-row{display:grid;grid-template-columns:1.5fr 1fr;gap:10px 14px;margin-top:10px;padding-top:10px;border-top:1px solid #ECE7DD;align-items:end;}',
      '.trk-ctrl{display:flex;flex-direction:column;gap:4px;min-width:0;}',
      '.trk-ctrl-head{display:flex;justify-content:space-between;align-items:flex-end;gap:6px;min-height:2.5em;font-size:12.5px;font-weight:620;color:#26292E;line-height:1.25;}',
      '.trk-modes-row .trk-ctrl-head{min-height:0;}',
      '.trk-ctrl-head sub{font-size:0.78em;line-height:0;}',
      '.trk-val{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12.5px;font-weight:700;color:var(--t-blue);font-variant-numeric:tabular-nums;white-space:nowrap;flex-shrink:0;}',
      '.trk-lab input[type="range"]{width:100%;accent-color:var(--t-blue);cursor:pointer;margin:2px 0;}',
      '.trk-seg{display:flex;gap:5px;flex-wrap:nowrap;}',
      '.trk-seg .trk-btn{flex:1 1 auto;min-height:30px;padding:3px 8px;font-size:12px;text-align:center;white-space:nowrap;}',
      '.trk-stage{display:grid;grid-template-columns:minmax(0,1.72fr) minmax(260px,0.95fr);gap:12px;align-items:stretch;}',
      '.trk-card{background:var(--t-panel);border:1px solid var(--t-line);border-radius:8px;padding:11px 13px;display:flex;flex-direction:column;min-width:0;}',
      '.trk-card-head{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px;margin-bottom:8px;}',
      '.trk-card-title{font-size:13.5px;font-weight:700;color:#181B1F;}',
      '.trk-hint{font-size:11.5px;color:var(--t-muted);}',
      '.trk-canvas-wrap{position:relative;width:100%;flex:1 1 auto;min-height:310px;}',
      '.trk-canvas-wrap.small{min-height:205px;flex:0 0 auto;}',
      '.trk-canvas{display:block;width:100%;height:100%;border-radius:6px;border:1px solid #E4DFD4;background:#FCFBF8;cursor:crosshair;}',
      '.trk-audio-strip{margin-top:9px;padding:8px 10px;border-radius:7px;background:var(--t-soft);border:1px solid var(--t-line);display:flex;flex-direction:column;gap:5px;}',
      '.trk-audio-strip audio{width:100%;display:block;height:36px;}',
      '.trk-metrics{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-bottom:10px;}',
      '.trk-kpi{background:var(--t-soft);border:1px solid var(--t-line);border-radius:7px;padding:8px 10px;}',
      '.trk-kpi-label{font-size:11px;color:var(--t-muted);font-weight:600;}',
      '.trk-kpi-num{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:17px;font-weight:750;color:#14171A;font-variant-numeric:tabular-nums;margin-top:1px;}',
      '.trk-kpi-sub{font-size:11px;color:var(--t-muted);margin-top:2px;}',
      '.trk-kpi.warn{border-color:#E5B8A8;background:#FDF5F2;}',
      '.trk-kpi.warn .trk-kpi-num{color:var(--t-red);}',
      '.trk-kpi.ok{border-color:#B7D7CF;background:#F2F8F6;}',
      '.trk-kpi.ok .trk-kpi-num{color:var(--t-green);}',
      '.trk-legend{display:flex;flex-wrap:wrap;gap:8px 14px;font-size:11.5px;color:#3C3A36;margin-top:8px;padding-top:7px;border-top:1px solid #ECE7DD;}',
      '.trk-leg-item{display:inline-flex;align-items:center;gap:5px;}',
      '.trk-swatch{display:inline-block;width:14px;height:3px;border-radius:2px;}',
      '.trk-dot{display:inline-block;width:8px;height:8px;border-radius:50%;}',
      '.trk-note{margin-top:10px;padding:9px 12px;border-radius:7px;background:#F4F6F4;border:1px solid #D8E0DC;border-left:3.5px solid var(--t-green);font-size:12.5px;color:#22262A;}',
      '.trk-toolbar{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-top:8px;}',
      '.trk-extra-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:12px;margin-top:12px;}',
      '.trk-extra-card{background:var(--t-panel);border:1px solid var(--t-line);border-top:2.5px solid var(--t-blue);border-radius:8px;padding:11px 13px;display:flex;flex-direction:column;gap:8px;}',
      '.trk-extra-card.warn-top{border-top-color:var(--t-red);}',
      '.trk-extra-card[hidden]{display:none !important;}',
      '.trk-seam-stats{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;}',
      '.trk-seam-box{background:var(--t-soft);border:1px solid var(--t-line);border-radius:6px;padding:7px 9px;}',
      '.trk-seam-box.bad{background:#FDF5F2;border-color:#E5B8A8;}',
      '.trk-seam-box.good{background:#F2F8F6;border-color:#B7D7CF;}',
      '.trk-seam-box .k{font-size:11px;color:var(--t-muted);font-weight:600;}',
      '.trk-seam-box .v{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:15px;font-weight:750;margin-top:2px;}',
      '.trk-probe-row{display:flex;align-items:center;gap:8px;margin-top:7px;font-size:12px;color:var(--t-muted);}',
      '.trk-probe-row span{white-space:nowrap;flex:0 0 auto;}',
      '.trk-probe-row input[type="range"]{flex:1 1 auto;width:auto;min-width:0;}',
      '@media (max-width:920px){.trk-stage{grid-template-columns:1fr;}}',
      '@media (max-width:780px){.trk-sliders-row{grid-template-columns:repeat(2,minmax(0,1fr));}.trk-modes-row{grid-template-columns:1fr;}.trk-seg{flex-wrap:wrap;}}'
    ].join('\n');
    var style = document.createElement('style');
    style.id = STYLE_ID;
    style.textContent = css;
    document.head.appendChild(style);
  }

  // ---------------------------------------------------------------------------
  // Bilingual Text Table
  // ---------------------------------------------------------------------------
  var TEXT = {
    zh: {
      kicker: '第 9 章 · 多目标声源追踪互动实验室（真实 LOCATA 4 麦实录）',
      title: '真实 4 麦 SRP-PHAT 声源追踪、马氏门控与交叉 IDSW 画布',
      sub: '浏览器直接对真实 LOCATA 4 通道离线录音逐帧计算宽带 SRP-PHAT 空间谱峰值，再输入 CV / 阻尼 Langevin / IMM 与 GNN / JPDA 追踪；点击主画布可实时注入反射野点。',
      loadingMsg: '正在加载 LOCATA 4 通道 16 kHz 真实录音并计算逐帧 SRP-PHAT 空间谱（real_audio/）…',
      fileOriginTitle: '无法加载离线 LOCATA 真实录音（检测到 file:// 本地直开或本地服务未启动）',
      fileOriginBody: '浏览器禁止 file:// 页面通过 fetch() 读取本地 WAV 文件。本实验室严格在真实 4 麦录音上运行 SRP-PHAT 追踪，不会静默回退到伪造轨迹。请在仓库根目录启动本地预览服务后再经 HTTP 访问：',
      retryBtn: '重试加载 LOCATA 录音',
      sigmaLabel: '滤波器观测噪声 σ_θ',
      clutterLabel: '附加压测杂波 λ',
      gammaLabel: '马氏门控阈值 γ (NIS)',
      qLabel: '运动过程噪声 q',
      filterLabel: '运动与滤波模型',
      assocLabel: '数据关联方式',
      filters: [
        { id: 'cv', label: 'CV 卡尔曼' },
        { id: 'langevin', label: '阻尼 Langevin' },
        { id: 'imm', label: 'IMM 切换' }
      ],
      assocs: [
        { id: 'gnn', label: 'GNN 硬指派' },
        { id: 'jpda', label: 'JPDA 软权重' }
      ],
      mainTitle: '真实 SRP-PHAT 热力脊 + 滤波轨迹与 ±2σ 不确定度带',
      mainHint: '左键点击画布注入反射野点 · 播放录音或拖动探针同步检查每帧马氏门控',
      audioLabel: '真实 LOCATA 4 麦同步回放（Ch0 参考通道，播放时紫色探针实时联动）',
      ellipseTitle: '单帧马氏门控椭圆 (θ, dθ/dt)',
      ellipseHint: '椭圆内为可信预测门限，落于门外的反射野点会被直接拒收',
      probeLabel: '检查时刻 t',
      btnClearOutliers: '清除自定义野点',
      btnReseed: '刷新压测杂波',
      kpiInnov: '新息跟踪残差 RMS',
      kpiOspa: 'OSPA 集合距离',
      ospaSub: '滤波轨道 vs 真实 SRP 峰值 (c=25°)',
      kpiCross: '轨道交叉 / 互换',
      kpiRej: '门控拒收率',
      legHeat: '真实 SRP-PHAT 热力脊',
      legEstA: '轨迹 A（实线 + ±2σ）',
      legEstB: '轨迹 B（实线 + ±2σ）',
      legObs: '门内真实 SRP 峰值',
      legRej: '门外被拒野点 (×)',
      legCustom: '手动注入野点 (◆)',
      legIdsw: '交叉 / 顺序翻转点',
      axisTime: '时间 t (s)',
      axisAngle: '方位角 θ (°)',
      axisVel: '角速度 dθ/dt (°/s)',
      dropoutTag: '真实静默停顿',
      btnTogglePf: '粒子滤波重采样可视化',
      btnToggleSeam: '④ ±179° 跨接缝惨案：算术平均 vs 圆周平均',
      pfTitle: '粒子滤波（PF）权重退化 vs 系统重采样快照',
      pfHint: '上行：真实 SRP 似然更新后权重退化；下行：系统重采样复制高权粒子并淘汰死粒子',
      seamTitle: '±179° 跨接缝算术平均惨案 vs 圆周平均救场',
      seamHint: '拖动真值中心角跨过 ±180° 接缝：红箭头（算术平均）瞬间甩飞 180°，绿箭头（圆周平均 atan2）稳稳命中',
      seamCenterLabel: '观测簇真值中心角',
      btnSeam180: '一键切到 ±179° 接缝惨案',
      seamArithLabel: '直接算术平均（错误！）',
      seamCircLabel: '圆周平均 atan2(Σsin, Σcos)'
    },
    en: {
      kicker: 'Chapter 9 · Multi-Target Source Tracking Lab (Real LOCATA 4-Ch Audio)',
      title: 'Real 4-Ch SRP-PHAT Tracking, Mahalanobis Gating & Crossing Canvas',
      sub: 'Computes frame-by-frame broadband SRP-PHAT peaks directly from real 4-channel offline LOCATA recordings, feeding CV / Langevin / IMM and GNN / JPDA trackers; click canvas to inject reflection outliers.',
      loadingMsg: 'Loading real 4-ch 16 kHz LOCATA audio and computing frame-by-frame SRP-PHAT (real_audio/)…',
      fileOriginTitle: 'Cannot Load Offline LOCATA Real Audio (file:// Restriction or Server Not Running)',
      fileOriginBody: 'Browsers block fetch() on local WAV files over file://. This lab strictly tracks real 4-ch LOCATA audio and never falls back to fake synthetic tracks. Start the local server from the repo root:',
      retryBtn: 'Retry Loading LOCATA Audio',
      sigmaLabel: 'Filter Meas. Noise σ_θ',
      clutterLabel: 'Extra Stress Clutter λ',
      gammaLabel: 'Mahalanobis Gate γ (NIS)',
      qLabel: 'Process Noise q',
      filterLabel: 'Motion Filter',
      assocLabel: 'Data Association',
      filters: [
        { id: 'cv', label: 'CV Kalman' },
        { id: 'langevin', label: 'Damped Langevin' },
        { id: 'imm', label: 'IMM Switching' }
      ],
      assocs: [
        { id: 'gnn', label: 'GNN Hard' },
        { id: 'jpda', label: 'JPDA Soft' }
      ],
      mainTitle: 'Real SRP-PHAT Energy Ridge + Filtered Tracks & ±2σ Bands',
      mainHint: 'Click canvas to inject reflection outlier · Play audio or scrub probe to inspect frame gating',
      audioLabel: 'Real LOCATA 4-Ch Synchronized Playback (Ch0 Reference, Synced Time Probe)',
      ellipseTitle: 'Mahalanobis Gate Ellipse (θ, dθ/dt)',
      ellipseHint: 'Points inside the gate update the track; reflection outliers outside are rejected',
      probeLabel: 'Inspect time t',
      btnClearOutliers: 'Clear Custom Outliers',
      btnReseed: 'Reseed Stress Clutter',
      kpiInnov: 'Innovation RMS',
      kpiOspa: 'OSPA Set Distance',
      ospaSub: 'Tracks vs Real SRP Peaks (c=25°)',
      kpiCross: 'Track Crossings',
      kpiRej: 'Gate Rejection Rate',
      legHeat: 'Real SRP-PHAT Ridge',
      legEstA: 'Track A (solid + ±2σ)',
      legEstB: 'Track B (solid + ±2σ)',
      legObs: 'Gated Real SRP Peak',
      legRej: 'Rejected Outlier (×)',
      legCustom: 'User Outlier (◆)',
      legIdsw: 'Crossing / Flip',
      axisTime: 'Time t (s)',
      axisAngle: 'Azimuth θ (°)',
      axisVel: 'Angular Rate dθ/dt (°/s)',
      dropoutTag: 'Real Speech Pause',
      btnTogglePf: 'Particle Filter Resampling View',
      btnToggleSeam: '4. ±179° Seam Disaster: Arithmetic vs Circular Mean',
      pfTitle: 'Particle Filter Weight Degeneracy vs Systematic Resampling',
      pfHint: 'Top: weight degeneracy after real SRP likelihood update; Bottom: systematic resampling duplicates strong particles',
      seamTitle: '±179° Wrap-Seam Disaster: Arithmetic Mean vs Circular Mean',
      seamHint: 'Drag cluster center across ±180°: red arithmetic mean flips backward by 180°, while green circular mean (atan2) stays locked',
      seamCenterLabel: 'Cluster True Center Angle',
      btnSeam180: 'Jump to ±179° Seam Disaster',
      seamArithLabel: 'Arithmetic Mean (Broken!)',
      seamCircLabel: 'Circular Mean atan2(Σsin, Σcos)'
    }
  };

  // ---------------------------------------------------------------------------
  // Canvas Rendering Helpers
  // ---------------------------------------------------------------------------
  function setupHiDPICanvas(canvas) {
    var rect = canvas.getBoundingClientRect();
    var w = Math.max(240, Math.round(rect.width || 600));
    var h = Math.max(180, Math.round(rect.height || 320));
    var dpr = Math.min(2.5, (global.devicePixelRatio || 1));
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
    var ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx: ctx, w: w, h: h };
  }

  function drawMainTrajectory(canvas, sim, probeIdx, tStr) {
    var setup = setupHiDPICanvas(canvas);
    var ctx = setup.ctx, W = setup.w, H = setup.h;
    var pad = { l: 60, r: 34, t: 18, b: 34 };
    var pw = W - pad.l - pad.r;
    var ph = H - pad.t - pad.b;

    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = '#FCFBF8';
    ctx.fillRect(0, 0, W, H);

    if (!sim || !sim.history.length) return null;
    var maxT = Math.max(0.5, sim.durationSec || 5.0);
    function xOfT(t) { return pad.l + (t / maxT) * pw; }
    function yOfDeg(deg) { return pad.t + ((90.0 - clamp(deg, -90, 90)) / 180.0) * ph; }

    // 0) Real SRP-PHAT background energy ridge heatmap (warm amber-blue subtle tint)
    if (sim.srpMaps && sim.srpMaps.length > 0 && typeof document !== 'undefined') {
      var nK = sim.srpMaps.length;
      var nA = SRP_ANGLES.length;
      var off = document.createElement('canvas');
      off.width = nK;
      off.height = nA;
      var octx = off.getContext('2d');
      var img = octx.createImageData(nK, nA);
      var data = img.data;
      for (var k0 = 0; k0 < nK; k0++) {
        var row = sim.srpMaps[k0];
        for (var a0 = 0; a0 < nA; a0++) {
          var v = Math.pow(clamp(row[a0], 0, 1), 2.2);
          var rY = nA - 1 - a0; // +90 deg at top
          var pIdx = (rY * nK + k0) * 4;
          data[pIdx]     = Math.round(252 - v * 36);
          data[pIdx + 1] = Math.round(251 - v * 72);
          data[pIdx + 2] = Math.round(248 - v * 128);
          data[pIdx + 3] = Math.round(v * 145);
        }
      }
      octx.putImageData(img, 0, 0);
      ctx.save();
      ctx.imageSmoothingEnabled = true;
      ctx.drawImage(off, pad.l, pad.t, pw, ph);
      ctx.restore();
    }

    // Real voice-activity pause windows
    for (var d = 0; d < sim.dropoutWindows.length; d++) {
      var dw = sim.dropoutWindows[d];
      var x1 = xOfT(dw.tStart);
      var x2 = xOfT(dw.tEnd);
      ctx.fillStyle = 'rgba(138, 130, 117, 0.14)';
      ctx.fillRect(x1, pad.t, Math.max(2, x2 - x1), ph);
      if (x2 - x1 > 44) {
        ctx.fillStyle = '#5A554D';
        ctx.font = '600 10px system-ui, -apple-system, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText(tStr.dropoutTag, 0.5 * (x1 + x2), pad.t + 12);
      }
    }

    // Grid lines
    ctx.strokeStyle = 'rgba(215, 208, 196, 0.72)';
    ctx.lineWidth = 1;
    var yTicks = [-90, -60, -30, 0, 30, 60, 90];
    ctx.font = '11px ui-monospace, SFMono-Regular, Menlo, monospace';
    ctx.fillStyle = '#5A554D';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    for (var yi = 0; yi < yTicks.length; yi++) {
      var yy = yOfDeg(yTicks[yi]);
      ctx.beginPath();
      ctx.moveTo(pad.l, yy);
      ctx.lineTo(pad.l + pw, yy);
      ctx.stroke();
      ctx.fillText(yTicks[yi] + '°', pad.l - 6, yy);
    }

    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    var tStep = maxT > 6 ? 2 : 1;
    for (var ti = 0; ti <= maxT + 1e-6; ti += tStep) {
      var xx = xOfT(ti);
      ctx.beginPath();
      ctx.moveTo(xx, pad.t);
      ctx.lineTo(xx, pad.t + ph);
      ctx.stroke();
      ctx.fillText(ti.toFixed(0) + 's', xx, pad.t + ph + 5);
    }

    ctx.strokeStyle = '#CFC8BA';
    ctx.beginPath();
    ctx.moveTo(pad.l, yOfDeg(0));
    ctx.lineTo(pad.l + pw, yOfDeg(0));
    ctx.stroke();

    // Probe time vertical cursor
    var probeT = sim.times[clamp(probeIdx, 0, sim.times.length - 1)];
    var px = xOfT(probeT);
    ctx.strokeStyle = 'rgba(106, 76, 147, 0.75)';
    ctx.lineWidth = 1.8;
    ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.moveTo(px, pad.t);
    ctx.lineTo(px, pad.t + ph);
    ctx.stroke();
    ctx.setLineDash([]);

    var trackColors = ['#1F5A92', '#237263'];
    var trackBands = ['rgba(31, 90, 146, 0.17)', 'rgba(35, 114, 99, 0.17)'];
    var nTracks = sim.history[0].estimates.length;

    // 1) ±2sigma uncertainty bands
    for (var tr = 0; tr < nTracks; tr++) {
      ctx.fillStyle = trackBands[tr % 2];
      ctx.beginPath();
      for (var k = 0; k < sim.history.length; k++) {
        var est = sim.history[k].estimates[tr];
        var xk = xOfT(sim.history[k].t);
        var yu = yOfDeg(est.theta + 2.0 * est.sigmaTheta);
        if (k === 0) ctx.moveTo(xk, yu);
        else ctx.lineTo(xk, yu);
      }
      for (var k2 = sim.history.length - 1; k2 >= 0; k2--) {
        var est2 = sim.history[k2].estimates[tr];
        var xk2 = xOfT(sim.history[k2].t);
        var yl = yOfDeg(est2.theta - 2.0 * est2.sigmaTheta);
        ctx.lineTo(xk2, yl);
      }
      ctx.closePath();
      ctx.fill();
    }

    // 2) Observations (real SRP-PHAT peaks vs rejected outliers vs user diamonds)
    for (var ko = 0; ko < sim.history.length; ko++) {
      var hFrame = sim.history[ko];
      var xo = xOfT(hFrame.t);
      for (var jo = 0; jo < hFrame.observations.length; jo++) {
        var obs = hFrame.observations[jo];
        var yo = yOfDeg(obs.z);
        if (obs.isCustom) {
          ctx.save();
          ctx.translate(xo, yo);
          ctx.rotate(Math.PI / 4);
          ctx.fillStyle = obs.inGate ? '#D97706' : '#B84A2E';
          ctx.fillRect(-4, -4, 8, 8);
          ctx.strokeStyle = '#FFFFFF';
          ctx.lineWidth = 1.2;
          ctx.strokeRect(-4, -4, 8, 8);
          ctx.restore();
          if (!obs.inGate) {
            ctx.strokeStyle = '#B84A2E';
            ctx.lineWidth = 1.6;
            ctx.beginPath();
            ctx.moveTo(xo - 6, yo - 6); ctx.lineTo(xo + 6, yo + 6);
            ctx.moveTo(xo + 6, yo - 6); ctx.lineTo(xo - 6, yo + 6);
            ctx.stroke();
          }
        } else if (!obs.inGate) {
          ctx.strokeStyle = '#B84A2E';
          ctx.lineWidth = 1.5;
          ctx.beginPath();
          ctx.moveTo(xo - 3.5, yo - 3.5); ctx.lineTo(xo + 3.5, yo + 3.5);
          ctx.moveTo(xo + 3.5, yo - 3.5); ctx.lineTo(xo - 3.5, yo + 3.5);
          ctx.stroke();
        } else {
          ctx.fillStyle = obs.isSrpReal ? 'rgba(30, 38, 48, 0.72)' : 'rgba(181, 116, 26, 0.80)';
          ctx.beginPath();
          ctx.arc(xo, yo, obs.isSrpReal ? 2.8 : 3.2, 0, Math.PI * 2);
          ctx.fill();
        }
      }
    }

    // 3) Filtered solid track lines
    var endBadges = [];
    for (var tr3 = 0; tr3 < nTracks; tr3++) {
      ctx.strokeStyle = trackColors[tr3 % 2];
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      for (var ke = 0; ke < sim.history.length; ke++) {
        var ePt = sim.history[ke].estimates[tr3];
        var xe = xOfT(sim.history[ke].t);
        var ye = yOfDeg(ePt.theta);
        if (ke === 0) ctx.moveTo(xe, ye);
        else ctx.lineTo(xe, ye);
      }
      ctx.stroke();

      var lastEst = sim.history[sim.history.length - 1].estimates[tr3];
      endBadges.push({
        text: 'T-' + lastEst.id,
        color: trackColors[tr3 % 2],
        y: clamp(yOfDeg(lastEst.theta), pad.t + 10, pad.t + ph - 10)
      });
    }
    if (endBadges.length === 2 && Math.abs(endBadges[0].y - endBadges[1].y) < 14) {
      var midB = 0.5 * (endBadges[0].y + endBadges[1].y);
      if (endBadges[0].y <= endBadges[1].y) {
        endBadges[0].y = clamp(midB - 8, pad.t + 10, pad.t + ph - 24);
        endBadges[1].y = clamp(midB + 8, pad.t + 24, pad.t + ph - 10);
      } else {
        endBadges[1].y = clamp(midB - 8, pad.t + 10, pad.t + ph - 24);
        endBadges[0].y = clamp(midB + 8, pad.t + 24, pad.t + ph - 10);
      }
    }
    ctx.font = '700 11px system-ui, -apple-system, sans-serif';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    for (var bi = 0; bi < endBadges.length; bi++) {
      ctx.fillStyle = endBadges[bi].color;
      ctx.fillText(endBadges[bi].text, pad.l + pw + 5, endBadges[bi].y);
    }

    // 4) Crossing markers
    var drawnSlots = {};
    for (var s = 0; s < sim.idswEvents.length; s++) {
      var ev = sim.idswEvents[s];
      var sx = xOfT(ev.t);
      var sy = yOfDeg(ev.theta);
      ctx.fillStyle = '#B84A2E';
      ctx.beginPath();
      ctx.arc(sx, sy, 5.2, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#FFFFFF';
      ctx.lineWidth = 1.5;
      ctx.stroke();

      var bucket = Math.round(ev.t * 2);
      if (!drawnSlots[bucket]) {
        drawnSlots[bucket] = true;
        var labelY = sy > pad.t + 36 ? sy - 16 : sy + 20;
        var tagText = 'CROSS';
        ctx.font = '700 10px ui-monospace, SFMono-Regular, Menlo, monospace';
        var tw = ctx.measureText(tagText).width + 8;
        var bx = clamp(sx - tw * 0.5, pad.l + 2, pad.l + pw - tw - 2);
        ctx.fillStyle = '#B84A2E';
        ctx.fillRect(bx, labelY - 8, tw, 16);
        ctx.fillStyle = '#FFFFFF';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(tagText, bx + tw * 0.5, labelY);
      }
    }

    ctx.fillStyle = '#4B4842';
    ctx.font = '600 11.5px system-ui, -apple-system, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'bottom';
    ctx.fillText(tStr.axisTime, pad.l + pw * 0.5, H - 3);

    ctx.save();
    ctx.translate(6, pad.t + ph * 0.5);
    ctx.rotate(-Math.PI / 2);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    ctx.fillText(tStr.axisAngle, 0, 0);
    ctx.restore();

    return {
      pad: pad,
      pw: pw,
      ph: ph,
      tOfX: function (x) { return clamp(((x - pad.l) / pw) * maxT, 0, maxT); },
      degOfY: function (y) { return clamp(90.0 - ((y - pad.t) / ph) * 180.0, -89, 89); }
    };
  }

  function drawMahalanobisEllipse(canvas, sim, probeIdx, tStr) {
    var setup = setupHiDPICanvas(canvas);
    var ctx = setup.ctx, W = setup.w, H = setup.h;
    var pad = { l: 48, r: 14, t: 18, b: 30 };
    var pw = W - pad.l - pad.r;
    var ph = H - pad.t - pad.b;

    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = '#FCFBF8';
    ctx.fillRect(0, 0, W, H);
    if (!sim || !sim.history.length) return;

    var frame = sim.history[clamp(probeIdx, 0, sim.history.length - 1)];
    var gamma = sim.params.gamma;

    var cTheta = 0, cVel = 0;
    for (var i = 0; i < frame.preds.length; i++) {
      cTheta += frame.preds[i].xPred[0];
      cVel += frame.preds[i].xPred[1];
    }
    cTheta /= frame.preds.length;
    cVel /= frame.preds.length;

    var spanTheta = 40.0;
    var spanVel = 40.0;
    function xOfTh(th) { return pad.l + ((th - (cTheta - spanTheta)) / (2 * spanTheta)) * pw; }
    function yOfVl(vl) { return pad.t + (((cVel + spanVel) - vl) / (2 * spanVel)) * ph; }

    ctx.strokeStyle = '#ECE7DD';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(pad.l, yOfVl(cVel)); ctx.lineTo(pad.l + pw, yOfVl(cVel));
    ctx.moveTo(xOfTh(cTheta), pad.t); ctx.lineTo(xOfTh(cTheta), pad.t + ph);
    ctx.stroke();

    var colors = ['#1F5A92', '#237263'];
    var fills = ['rgba(31, 90, 146, 0.14)', 'rgba(35, 114, 99, 0.14)'];

    for (var ti = 0; ti < frame.preds.length; ti++) {
      var pr = frame.preds[ti];
      var th0 = pr.xPred[0];
      var vl0 = pr.xPred[1];
      var P = pr.PPred;

      var gL = clamp(xOfTh(th0 - pr.gateHalfWidth), pad.l, pad.l + pw);
      var gR = clamp(xOfTh(th0 + pr.gateHalfWidth), pad.l, pad.l + pw);
      ctx.fillStyle = fills[ti % 2];
      ctx.fillRect(gL, pad.t, Math.max(1, gR - gL), ph);

      var trP = P[0] + P[3];
      var diffP = P[0] - P[3];
      var disc = Math.sqrt(Math.max(0, diffP * diffP + 4 * P[1] * P[1]));
      var lam1 = Math.max(1e-4, 0.5 * (trP + disc));
      var lam2 = Math.max(1e-4, 0.5 * (trP - disc));
      var phi = 0.5 * Math.atan2(2 * P[1], diffP);
      var scale = Math.sqrt(gamma);

      ctx.strokeStyle = colors[ti % 2];
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      for (var a = 0; a <= 48; a++) {
        var ang = (a / 48) * Math.PI * 2;
        var u = scale * Math.sqrt(lam1) * Math.cos(ang);
        var v = scale * Math.sqrt(lam2) * Math.sin(ang);
        var dTh = u * Math.cos(phi) - v * Math.sin(phi);
        var dVl = u * Math.sin(phi) + v * Math.cos(phi);
        var ex = clamp(xOfTh(th0 + dTh), pad.l, pad.l + pw);
        var ey = clamp(yOfVl(vl0 + dVl), pad.t, pad.t + ph);
        if (a === 0) ctx.moveTo(ex, ey);
        else ctx.lineTo(ex, ey);
      }
      ctx.closePath();
      ctx.stroke();

      ctx.fillStyle = colors[ti % 2];
      ctx.beginPath();
      ctx.arc(clamp(xOfTh(th0), pad.l, pad.l + pw), clamp(yOfVl(vl0), pad.t, pad.t + ph), 3.6, 0, Math.PI * 2);
      ctx.fill();
    }

    for (var j = 0; j < frame.observations.length; j++) {
      var obs = frame.observations[j];
      var ox = xOfTh(obs.z);
      if (ox < pad.l - 2 || ox > pad.l + pw + 2) continue;
      ctx.strokeStyle = obs.inGate ? '#237263' : '#B84A2E';
      ctx.lineWidth = obs.isCustom ? 2.0 : 1.3;
      ctx.setLineDash([4, 3]);
      ctx.beginPath();
      ctx.moveTo(ox, pad.t);
      ctx.lineTo(ox, pad.t + ph);
      ctx.stroke();
      ctx.setLineDash([]);

      ctx.fillStyle = obs.inGate ? '#237263' : '#B84A2E';
      ctx.beginPath();
      ctx.arc(ox, pad.t + 8, 3.3, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.strokeStyle = '#D4CEC1';
    ctx.lineWidth = 1;
    ctx.strokeRect(pad.l, pad.t, pw, ph);

    ctx.fillStyle = '#5A554D';
    ctx.font = '10.5px ui-monospace, SFMono-Regular, Menlo, monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    ctx.fillText((cTheta - spanTheta).toFixed(0) + '°', pad.l + 10, pad.t + ph + 4);
    ctx.fillText(cTheta.toFixed(0) + '°', pad.l + pw * 0.5, pad.t + ph + 4);
    ctx.fillText((cTheta + spanTheta).toFixed(0) + '°', pad.l + pw - 10, pad.t + ph + 4);

    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    ctx.fillText((cVel + spanVel).toFixed(0), pad.l - 4, pad.t + 8);
    ctx.fillText(cVel.toFixed(0), pad.l - 4, pad.t + ph * 0.5);
    ctx.fillText((cVel - spanVel).toFixed(0), pad.l - 4, pad.t + ph - 8);

    ctx.fillStyle = '#4B4842';
    ctx.font = '600 10.5px system-ui, -apple-system, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'bottom';
    ctx.fillText(tStr.axisAngle + '  (t = ' + frame.t.toFixed(1) + ' s)', pad.l + pw * 0.5, H - 1);

    ctx.save();
    ctx.translate(5, pad.t + ph * 0.5);
    ctx.rotate(-Math.PI / 2);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    ctx.fillText(tStr.axisVel, 0, 0);
    ctx.restore();
  }

  // ---------------------------------------------------------------------------
  // Particle Filter Weight Degeneracy & Systematic Resampling Visualizer
  // ---------------------------------------------------------------------------
  function computeParticleSnapshot(sim, probeIdx, seed) {
    var k = clamp(probeIdx, 0, sim.history.length - 1);
    var frame = sim.history[k];
    var pred0 = frame.preds[0];
    var priorMean = pred0 ? pred0.xPred[0] : 0;
    var priorStd = Math.max(4.5, pred0 ? Math.sqrt(pred0.PPred[0]) * 1.45 : 8.0);

    var obsZ = frame.estimates[0] ? frame.estimates[0].theta : priorMean;
    var bestDist = Infinity;
    for (var j = 0; j < frame.observations.length; j++) {
      var o = frame.observations[j];
      if (!o.inGate) continue;
      var d = Math.abs(angleDiffDeg(o.z, priorMean));
      if (d < bestDist) {
        bestDist = d;
        obsZ = o.z;
      }
    }

    var Np = 36;
    var rng = createRng((seed || 2026) + k * 7919);
    var particles = [];
    var likStd = Math.max(2.0, sim.params.sigmaTheta * 0.72);
    var wSum = 0;
    for (var i = 0; i < Np; i++) {
      var th = priorMean + priorStd * rng.randn();
      var diff = angleDiffDeg(th, obsZ);
      var w = Math.exp(-0.5 * (diff * diff) / (likStd * likStd)) + 1e-6;
      particles.push({ theta: th, w: w });
      wSum += w;
    }
    var wSqSum = 0;
    for (var i2 = 0; i2 < Np; i2++) {
      particles[i2].w /= wSum;
      wSqSum += particles[i2].w * particles[i2].w;
    }
    var nEff = 1.0 / Math.max(wSqSum, 1e-12);

    var cdf = new Float64Array(Np);
    var acc = 0;
    for (var c = 0; c < Np; c++) {
      acc += particles[c].w;
      cdf[c] = acc;
    }
    cdf[Np - 1] = 1.0;

    var resampled = [];
    var u0 = rng.next() / Np;
    var idx = 0;
    for (var m = 0; m < Np; m++) {
      var u = u0 + m / Np;
      while (idx < Np - 1 && u > cdf[idx]) idx++;
      var jitter = 0.35 * rng.randn();
      resampled.push({ parentIdx: idx, theta: particles[idx].theta + jitter, w: 1.0 / Np });
    }

    return {
      t: frame.t,
      priorMean: priorMean,
      obsZ: obsZ,
      particles: particles,
      resampled: resampled,
      nEff: nEff,
      Np: Np
    };
  }

  function drawParticleCanvas(canvas, snap, isEn) {
    var setup = setupHiDPICanvas(canvas);
    var ctx = setup.ctx, W = setup.w, H = setup.h;
    var pad = { l: 18, r: 18, t: 24, b: 28 };
    var pw = W - pad.l - pad.r;
    var ph = H - pad.t - pad.b;

    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = '#FFFFFF';
    ctx.fillRect(pad.l, pad.t, pw, ph);

    var minTh = snap.priorMean - 26;
    var maxTh = snap.priorMean + 26;
    for (var i = 0; i < snap.particles.length; i++) {
      minTh = Math.min(minTh, snap.particles[i].theta - 3);
      maxTh = Math.max(maxTh, snap.particles[i].theta + 3);
    }
    minTh = Math.min(minTh, snap.obsZ - 6);
    maxTh = Math.max(maxTh, snap.obsZ + 6);
    function xOf(th) { return pad.l + ((th - minTh) / Math.max(1e-6, maxTh - minTh)) * pw; }

    var yTopBase = pad.t + ph * 0.44;
    var yBotBase = pad.t + ph * 0.88;

    var ox = xOf(snap.obsZ);
    ctx.strokeStyle = '#237263';
    ctx.lineWidth = 1.6;
    ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.moveTo(ox, pad.t);
    ctx.lineTo(ox, pad.t + ph);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.strokeStyle = 'rgba(31, 90, 146, 0.22)';
    ctx.lineWidth = 1;
    for (var m = 0; m < snap.resampled.length; m++) {
      var child = snap.resampled[m];
      var parent = snap.particles[child.parentIdx];
      ctx.beginPath();
      ctx.moveTo(xOf(parent.theta), yTopBase + 2);
      ctx.lineTo(xOf(child.theta), yBotBase - 8);
      ctx.stroke();
    }

    ctx.strokeStyle = '#DDD7CB';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(pad.l, yTopBase); ctx.lineTo(pad.l + pw, yTopBase);
    ctx.moveTo(pad.l, yBotBase); ctx.lineTo(pad.l + pw, yBotBase);
    ctx.stroke();

    var maxW = 0;
    for (var i2 = 0; i2 < snap.particles.length; i2++) {
      if (snap.particles[i2].w > maxW) maxW = snap.particles[i2].w;
    }
    var maxStemH = ph * 0.34;
    for (var i3 = 0; i3 < snap.particles.length; i3++) {
      var pt = snap.particles[i3];
      var px = xOf(pt.theta);
      var normW = pt.w / Math.max(maxW, 1e-9);
      var stemH = Math.max(2, normW * maxStemH);
      var strong = pt.w >= (1.0 / snap.Np);
      ctx.strokeStyle = strong ? '#B84A2E' : 'rgba(130, 124, 114, 0.45)';
      ctx.lineWidth = strong ? 2.0 : 1.0;
      ctx.beginPath();
      ctx.moveTo(px, yTopBase);
      ctx.lineTo(px, yTopBase - stemH);
      ctx.stroke();

      ctx.fillStyle = strong ? '#B84A2E' : 'rgba(130, 124, 114, 0.45)';
      ctx.beginPath();
      ctx.arc(px, yTopBase - stemH, strong ? (2.5 + 3.8 * normW) : 2.1, 0, Math.PI * 2);
      ctx.fill();
    }

    var uniStemH = maxStemH * 0.36;
    for (var m2 = 0; m2 < snap.resampled.length; m2++) {
      var rc = snap.resampled[m2];
      var cx = xOf(rc.theta);
      ctx.strokeStyle = '#1F5A92';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(cx, yBotBase);
      ctx.lineTo(cx, yBotBase - uniStemH);
      ctx.stroke();

      ctx.fillStyle = '#1F5A92';
      ctx.beginPath();
      ctx.arc(cx, yBotBase - uniStemH, 3.0, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.font = '700 10.5px system-ui, -apple-system, "PingFang SC", sans-serif';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'top';
    ctx.fillStyle = '#B84A2E';
    ctx.fillText(
      isEn
        ? ('Before Resampling: N_eff = ' + snap.nEff.toFixed(1) + ' / ' + snap.Np + ' (Degenerate)')
        : ('重采样前：有效粒子 N_eff = ' + snap.nEff.toFixed(1) + ' / ' + snap.Np + '（严重退化）'),
      pad.l + 6,
      pad.t + 4
    );
    ctx.fillStyle = '#1F5A92';
    ctx.fillText(
      isEn
        ? ('After Systematic Resampling: N_eff = ' + snap.Np + ' / ' + snap.Np + ' (Equal 1/N)')
        : ('系统重采样后：全部恢复等权 1/' + snap.Np + '（高权复制，死粒子淘汰）'),
      pad.l + 6,
      yTopBase + 8
    );

    ctx.fillStyle = '#237263';
    ctx.textAlign = 'right';
    ctx.fillText('z = ' + snap.obsZ.toFixed(1) + '° (t=' + snap.t.toFixed(1) + 's)', pad.l + pw - 6, pad.t + 4);

    ctx.strokeStyle = '#D4CEC1';
    ctx.lineWidth = 1;
    ctx.strokeRect(pad.l, pad.t, pw, ph);
    ctx.fillStyle = '#5A554D';
    ctx.font = '10px ui-monospace, SFMono-Regular, Menlo, monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    ctx.fillText(minTh.toFixed(0) + '°', pad.l + 14, pad.t + ph + 4);
    ctx.fillText(((minTh + maxTh) * 0.5).toFixed(0) + '°', pad.l + pw * 0.5, pad.t + ph + 4);
    ctx.fillText(maxTh.toFixed(0) + '°', pad.l + pw - 14, pad.t + ph + 4);
  }

  // ---------------------------------------------------------------------------
  // ±179° Wrap-Seam Disaster: Arithmetic Mean vs Circular Mean Compass Demo
  // ---------------------------------------------------------------------------
  function computeSeamStats(centerDeg) {
    var offsets = [-4.0, -2.2, -1.0, 1.0, 2.5, 4.2];
    var samples = offsets.map(function (d) { return wrapAngleDeg(centerDeg + d); });
    var sumA = 0, sumSin = 0, sumCos = 0;
    for (var i = 0; i < samples.length; i++) {
      sumA += samples[i];
      var rad = (samples[i] * Math.PI) / 180.0;
      sumSin += Math.sin(rad);
      sumCos += Math.cos(rad);
    }
    var arithDeg = sumA / samples.length;
    var circDeg = (Math.atan2(sumSin, sumCos) * 180.0) / Math.PI;
    var arithErr = Math.abs(angleDiffDeg(arithDeg, centerDeg));
    var circErr = Math.abs(angleDiffDeg(circDeg, centerDeg));
    return {
      centerDeg: wrapAngleDeg(centerDeg),
      samples: samples,
      arithDeg: arithDeg,
      circDeg: circDeg,
      arithErr: arithErr,
      circErr: circErr
    };
  }

  function drawSeamCompassCanvas(canvas, stats, isEn) {
    var setup = setupHiDPICanvas(canvas);
    var ctx = setup.ctx, W = setup.w, H = setup.h;
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = '#FFFFFF';
    ctx.fillRect(0, 0, W, H);

    var cx = W * 0.5;
    var cy = H * 0.52;
    var R = Math.min(W * 0.34, H * 0.37);

    function ptAt(deg, radius) {
      var rad = (deg * Math.PI) / 180.0;
      return { x: cx + radius * Math.sin(rad), y: cy - radius * Math.cos(rad) };
    }

    ctx.strokeStyle = '#DDD7CB';
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    ctx.arc(cx, cy, R, 0, Math.PI * 2);
    ctx.stroke();

    ctx.strokeStyle = '#ECE7DD';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(cx - R, cy); ctx.lineTo(cx + R, cy);
    ctx.moveTo(cx, cy - R); ctx.lineTo(cx, cy + R);
    ctx.stroke();

    ctx.strokeStyle = '#B84A2E';
    ctx.lineWidth = 1.6;
    ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx, cy + R + 10);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.fillStyle = '#5A554D';
    ctx.font = '700 10.5px ui-monospace, SFMono-Regular, Menlo, monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'bottom';
    ctx.fillText(isEn ? '0° (Front)' : '0°（正前）', cx, cy - R - 5);
    ctx.textBaseline = 'top';
    ctx.fillStyle = '#B84A2E';
    ctx.fillText(isEn ? '±180° Seam' : '±180° 接缝', cx, cy + R + 12);
    ctx.fillStyle = '#5A554D';
    ctx.textBaseline = 'middle';
    ctx.textAlign = 'left';
    ctx.fillText('+90°', cx + R + 6, cy);
    ctx.textAlign = 'right';
    ctx.fillText('-90°', cx - R - 6, cy);

    for (var i = 0; i < stats.samples.length; i++) {
      var p = ptAt(stats.samples[i], R);
      ctx.fillStyle = '#1F5A92';
      ctx.beginPath();
      ctx.arc(p.x, p.y, 4.4, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#FFFFFF';
      ctx.lineWidth = 1.3;
      ctx.stroke();
    }

    function drawArrow(deg, len, color, label) {
      var tip = ptAt(deg, len);
      var rad = (deg * Math.PI) / 180.0;
      ctx.save();
      ctx.strokeStyle = color;
      ctx.fillStyle = color;
      ctx.lineWidth = 3.0;
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.lineTo(tip.x, tip.y);
      ctx.stroke();

      var ah = 9;
      var ux = Math.sin(rad), uy = -Math.cos(rad);
      var px = -uy, py = ux;
      ctx.beginPath();
      ctx.moveTo(tip.x, tip.y);
      ctx.lineTo(tip.x - ah * ux + 4.5 * px, tip.y - ah * uy + 4.5 * py);
      ctx.lineTo(tip.x - ah * ux - 4.5 * px, tip.y - ah * uy - 4.5 * py);
      ctx.closePath();
      ctx.fill();

      if (label) {
        var lp = ptAt(deg, len * 0.56);
        ctx.font = '700 10px system-ui, -apple-system, "PingFang SC", sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        var tw = ctx.measureText(label).width + 8;
        ctx.fillStyle = 'rgba(255,255,255,0.92)';
        ctx.fillRect(lp.x - tw * 0.5, lp.y - 8, tw, 16);
        ctx.strokeStyle = color;
        ctx.lineWidth = 1;
        ctx.strokeRect(lp.x - tw * 0.5, lp.y - 8, tw, 16);
        ctx.fillStyle = color;
        ctx.fillText(label, lp.x, lp.y + 0.5);
      }
      ctx.restore();
    }

    drawArrow(stats.arithDeg, R * 0.86, '#B84A2E', isEn ? 'Arith' : '算术');
    drawArrow(stats.circDeg, R * 0.94, '#237263', isEn ? 'Circ' : '圆周');
  }

  function buildInsightText(sim, isEn) {
    if (!sim) return '';
    var m = sim.metrics;
    var p = sim.params;
    if (isEn) {
      if (sim.scenario === 'locata_t4') {
        return 'LOCATA Task 4 real 4-ch dual crossing: SRP-PHAT extracted ' + m.totalSrpDets + ' real detections (' + m.srpLockRate.toFixed(0) + '% locked inside gate γ=' + p.gamma.toFixed(1) + '). Compare GNN Hard vs JPDA Soft—JPDA widens the ±2σ band honestly when both human speakers cross.';
      }
      if (sim.scenario === 'locata_t5') {
        return 'LOCATA Task 5 real 4-ch rotating robot array: continuous platform yaw sweeps the relative source azimuth rapidly. Increase process noise q or switch to IMM/CV to avoid lag while keeping Mahalanobis gate γ rejecting wall reflections.';
      }
      return 'LOCATA Task 3 real 4-ch walking speaker: SRP-PHAT detected ' + m.totalSrpDets + ' active voice peaks (' + m.srpLockRate.toFixed(0) + '% gated). Notice how the filter coasts across real speech pauses and rejects wall reflections / user-clicked outliers outside γ=' + p.gamma.toFixed(1) + '.';
    }
    if (sim.scenario === 'locata_t4') {
      return 'LOCATA Task 4 真实 4 麦双人交叉：宽带 SRP-PHAT 共提取 ' + m.totalSrpDets + ' 个真实方位峰值（门控锁定率 ' + m.srpLockRate.toFixed(0) + '%，新息残差 ' + m.innovRmsDeg.toFixed(1) + '°）。切换「GNN 硬指派」与「JPDA 软权重」，观察双人近距离交错时不确定度带如何诚实展宽并抑制硬跳变。';
    }
    if (sim.scenario === 'locata_t5') {
      return 'LOCATA Task 5 真实 4 麦机器人自转：载体连续旋转带来高角速度变化（共捕获 ' + m.totalSrpDets + ' 个真实 SRP 峰值，门控拒收率 ' + m.allRejectRate.toFixed(0) + '%）。增大过程噪声 q 或切换「IMM 切换 / CV 卡尔曼」可显著减小拐弯滞后。';
    }
    return 'LOCATA Task 3 真实 4 麦行人移动：逐帧 SRP-PHAT 在真实混响房间中提取 ' + m.totalSrpDets + ' 个峰值（门控锁定率 ' + m.srpLockRate.toFixed(0) + '%）。说话停顿期自动进入滑行外推并展宽 ±2σ 门限，重新开口即稳健重捕获；点击画布任意位置可注入额外反射野点测试门控。';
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
    scenario: { type: 'string', default: 'locata_t3', options: ['locata_t3', 'locata_t4', 'locata_t5'] },
    sigmaTheta: { type: 'number', default: 6.0, min: 1.0, max: 18.0 },
    clutterDensity: { type: 'number', default: 0.0, min: 0.0, max: 2.0 },
    gamma: { type: 'number', default: 9.0, min: 1.5, max: 20.0 },
    processNoise: { type: 'number', default: 14.0, min: 2.0, max: 45.0 },
    filterType: { type: 'string', default: 'imm', options: ['cv', 'langevin', 'imm'] },
    assocType: { type: 'string', default: 'jpda', options: ['gnn', 'jpda'] },
    seed: { type: 'number', default: 2026, min: 1, max: 99991, integer: true },
    probeIdx: { type: 'number', default: 20, min: 0, max: 120, integer: true },
    pf: { type: 'boolean', default: false },
    seam: { type: 'boolean', default: false },
    seamCenter: { type: 'number', default: 180, min: -180, max: 180, integer: true }
  };

  function initTrackingLab(rootEl, opts) {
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
    var tStr = TEXT[lang] || TEXT.zh;

    var presetDefaults = {
      locata_t3: { sigmaTheta: 6.0, clutterDensity: 0.0, gamma: 9.0, processNoise: 12.0, filterType: 'imm', assocType: 'gnn', probeIdx: 18 },
      locata_t4: { sigmaTheta: 7.0, clutterDensity: 0.0, gamma: 10.0, processNoise: 14.0, filterType: 'langevin', assocType: 'jpda', probeIdx: 24 },
      locata_t5: { sigmaTheta: 6.5, clutterDensity: 0.0, gamma: 11.0, processNoise: 22.0, filterType: 'imm', assocType: 'gnn', probeIdx: 20 }
    };

    var urlSearch = (typeof location !== 'undefined' && location.search)
      ? new URLSearchParams(location.search)
      : null;
    var parsedParams = (UI && typeof UI.readParams === 'function')
      ? UI.readParams(PARAM_SCHEMA)
      : null;

    var initialScenario = options.scenario
      || (parsedParams ? parsedParams.scenario : null)
      || 'locata_t3';
    if (!REAL_SAMPLES[initialScenario]) initialScenario = 'locata_t3';

    var def = presetDefaults[initialScenario];
    var state = {
      scenario: initialScenario,
      sigmaTheta: def.sigmaTheta,
      clutterDensity: def.clutterDensity,
      gamma: def.gamma,
      processNoise: def.processNoise,
      filterType: def.filterType,
      assocType: def.assocType,
      seed: 2026,
      probeIdx: def.probeIdx,
      pf: false,
      seam: false,
      seamCenter: 180,
      customOutliers: []
    };

    if (urlSearch && parsedParams) {
      var schemaKeys = Object.keys(PARAM_SCHEMA);
      for (var sk = 0; sk < schemaKeys.length; sk++) {
        var key = schemaKeys[sk];
        if (key !== 'scenario' && urlSearch.has(key)) {
          state[key] = parsedParams[key];
        }
      }
    }

    var useShell = Boolean(UI && typeof UI.mountShell === 'function' && options.useShell !== false);
    var bodyContainer = rootEl;

    var mainCanvas = null;
    var ellCanvas = null;
    var pfCanvas = null;
    var seamCanvas = null;
    var audioEl = null;
    var lastMapper = null;
    var lastSim = null;
    var manifestBundle = null;
    var loadStatus = 'loading';
    var loadErrorMsg = '';
    var loadSeq = 0;
    var loadedCache = {};
    var currentAudioUrl = null;
    var rafId = 0;

    function qs(sel) { return bodyContainer.querySelector(sel); }
    function qsa(sel) { return bodyContainer.querySelectorAll(sel); }

    function revokeAudioUrl() {
      if (currentAudioUrl && typeof URL !== 'undefined' && typeof URL.revokeObjectURL === 'function') {
        try { URL.revokeObjectURL(currentAudioUrl); } catch (_) {}
      }
      currentAudioUrl = null;
    }

    function syncUrlAndHeight() {
      if (UI && typeof UI.writeParams === 'function') {
        UI.writeParams(state, PARAM_SCHEMA);
      }
      if (UI && typeof UI.notifyHeight === 'function') {
        UI.notifyHeight(false);
      }
    }

    function renderStatusBanner() {
      var box = qs('[data-status-box]');
      if (!box) return;
      if (loadStatus === 'loading') {
        box.hidden = false;
        box.className = 'trk-status';
        box.textContent = tStr.loadingMsg;
      } else if (loadStatus === 'error') {
        box.hidden = false;
        box.className = 'trk-status is-error';
        box.innerHTML =
          '<strong>' + escHtml(tStr.fileOriginTitle) + '</strong><br>' +
          escHtml(tStr.fileOriginBody) + '<br>' +
          '<code>python scripts/serve_site.py</code>' +
          (loadErrorMsg ? '<div style="margin-top:5px;font-size:11.5px;opacity:0.85;">' + escHtml(loadErrorMsg) + '</div>' : '') +
          '<div style="margin-top:7px;"><button type="button" class="trk-btn secondary" data-action="retry-load">' + escHtml(tStr.retryBtn) + '</button></div>';
        var retry = box.querySelector('[data-action="retry-load"]');
        if (retry) {
          retry.addEventListener('click', function () {
            delete loadedCache[state.scenario];
            loadRealScenario(state.scenario);
          });
        }
      } else {
        box.hidden = true;
        box.textContent = '';
      }
      if (UI && typeof UI.notifyHeight === 'function') UI.notifyHeight(true);
    }

    function renderProvenance() {
      var prov = qs('[data-provenance]');
      if (!prov) return;
      var meta = REAL_SAMPLES[state.scenario] || REAL_SAMPLES.locata_t3;
      var loaded = loadedCache[state.scenario];
      var mEntry = loaded ? loaded.manifestEntry : null;
      var datasetTxt = (mEntry && mEntry.dataset)
        ? ((isEn ? (mEntry.labelEn || meta.datasetEn) : (mEntry.labelZh || meta.datasetZh)) + ' · ' + mEntry.dataset)
        : (isEn ? meta.datasetEn : meta.datasetZh);
      var licTxt = (mEntry && mEntry.license) ? mEntry.license : meta.license;
      var techInfo = loaded
        ? (loaded.numChannels + ' ch · ' + (loaded.sampleRate / 1000).toFixed(0) + ' kHz · ' + loaded.srp.durationSec.toFixed(1) + ' s (' + loaded.srp.nSteps + ' fr @ 10 Hz)')
        : '4 ch · 16 kHz PCM16';
      prov.innerHTML =
        '<span class="trk-prov-badge">' + escHtml(isEn ? meta.badgeEn : meta.badgeZh) + '</span>' +
        '<span>' + escHtml(datasetTxt) + '</span>' +
        '<span class="trk-prov-meta">[' + escHtml(licTxt) + ' · ' + escHtml(techInfo) + ']</span>';
    }

    function syncControlUI() {
      var maxProbe = lastSim ? Math.max(0, lastSim.nSteps - 1) : 60;
      state.probeIdx = clamp(state.probeIdx, 0, maxProbe);
      var probeEl = qs('[data-in="probe"]');
      if (probeEl) {
        probeEl.max = String(maxProbe);
        probeEl.value = String(state.probeIdx);
      }

      qs('[data-in="sigma"]').value = state.sigmaTheta;
      qs('[data-in="clutter"]').value = state.clutterDensity;
      qs('[data-in="gamma"]').value = state.gamma;
      qs('[data-in="q"]').value = state.processNoise;

      qs('[data-out="sigma"]').textContent = state.sigmaTheta.toFixed(1) + '°';
      qs('[data-out="clutter"]').textContent = state.clutterDensity.toFixed(2) + (isEn ? ' /frame' : ' /帧');
      qs('[data-out="gamma"]').textContent = state.gamma.toFixed(1) + ' (≈' + Math.sqrt(state.gamma).toFixed(1) + 'σ)';
      qs('[data-out="q"]').textContent = state.processNoise.toFixed(0) + ' °/s²';
      qs('[data-out="outlier-count"]').textContent = String(state.customOutliers.length);

      qsa('[data-preset]').forEach(function (b) {
        b.setAttribute('aria-pressed', b.getAttribute('data-preset') === state.scenario ? 'true' : 'false');
      });
      qsa('[data-filter]').forEach(function (b) {
        b.setAttribute('aria-pressed', b.getAttribute('data-filter') === state.filterType ? 'true' : 'false');
      });
      qsa('[data-assoc]').forEach(function (b) {
        b.setAttribute('aria-pressed', b.getAttribute('data-assoc') === state.assocType ? 'true' : 'false');
      });
      var pfBtn = qs('[data-action="toggle-pf"]');
      if (pfBtn) pfBtn.setAttribute('aria-pressed', state.pf ? 'true' : 'false');
      var seamBtn = qs('[data-action="toggle-seam"]');
      if (seamBtn) seamBtn.setAttribute('aria-pressed', state.seam ? 'true' : 'false');
      var pfCard = qs('[data-card="pf"]');
      if (pfCard) pfCard.hidden = !state.pf;
      var seamCard = qs('[data-card="seam"]');
      if (seamCard) seamCard.hidden = !state.seam;
      var seamIn = qs('[data-in="seam-center"]');
      if (seamIn) seamIn.value = String(state.seamCenter);
      var seamOut = qs('[data-out="seam-center"]');
      if (seamOut) seamOut.textContent = (state.seamCenter > 0 ? '+' : '') + state.seamCenter + '°';
      renderProvenance();
    }

    function renderSeamCard() {
      if (!state.seam || !seamCanvas) return;
      var stats = computeSeamStats(state.seamCenter);
      drawSeamCompassCanvas(seamCanvas, stats, isEn);
      qs('[data-out="seam-arith"]').textContent =
        (stats.arithDeg >= 0 ? '+' : '') + stats.arithDeg.toFixed(1) + '° (' + (isEn ? 'Err ' : '误差 ') + stats.arithErr.toFixed(1) + '°)';
      qs('[data-out="seam-circ"]').textContent =
        (stats.circDeg >= 0 ? '+' : '') + stats.circDeg.toFixed(1) + '° (' + (isEn ? 'Err ' : '误差 ') + stats.circErr.toFixed(1) + '°)';
      var arithBox = qs('[data-seam-box="arith"]');
      if (arithBox) arithBox.classList.toggle('bad', stats.arithErr > 30);
    }

    function updateProbeOnly() {
      if (!lastSim || !mainCanvas || !ellCanvas) return;
      var fr = lastSim.history[clamp(state.probeIdx, 0, lastSim.history.length - 1)];
      var pr0 = fr.preds[0];
      qs('[data-out="probe-readout"]').textContent =
        't=' + fr.t.toFixed(1) + 's | ±' + pr0.gateHalfWidth.toFixed(1) + '°';
      lastMapper = drawMainTrajectory(mainCanvas, lastSim, state.probeIdx, tStr);
      drawMahalanobisEllipse(ellCanvas, lastSim, state.probeIdx, tStr);
      if (state.pf && pfCanvas) {
        var snap = computeParticleSnapshot(lastSim, state.probeIdx, state.seed);
        drawParticleCanvas(pfCanvas, snap, isEn);
      }
      renderSeamCard();
    }

    function recomputeAndRender(writeUrl) {
      var loaded = loadedCache[state.scenario];
      if (!loaded) {
        syncControlUI();
        renderStatusBanner();
        return;
      }
      lastSim = runTrackingOnRealSrp(loaded.srp, state, state.customOutliers);
      syncControlUI();
      renderStatusBanner();

      var m = lastSim.metrics;
      qs('[data-out="rmse"]').textContent = m.innovRmsDeg.toFixed(2) + '°';
      qs('[data-out="rmse-sub"]').textContent = state.filterType.toUpperCase() + ' · ' + state.assocType.toUpperCase();
      qs('[data-out="ospa"]').textContent = m.ospaDeg.toFixed(2) + '°';
      qs('[data-out="idsw"]').textContent = String(m.crossingCount);
      qs('[data-out="idsw-sub"]').textContent = lastSim.history[0].estimates.length === 2
        ? (m.crossingCount > 0 ? (isEn ? 'Track order crossed' : '双轨发生交叉/翻序') : (isEn ? 'Tracks separated' : '双轨保持分离'))
        : (isEn ? 'Single-track lock' : '单目标连续跟踪');
      qs('[data-out="rej"]').textContent = m.totalObsAll > 0 ? m.allRejectRate.toFixed(0) + '%' : '—';
      qs('[data-out="rej-sub"]').textContent = m.rejectedObsAll + '/' + m.totalObsAll + (isEn ? ' rejected' : ' 拒收');

      var idswCard = qs('[data-kpi="idsw"]');
      idswCard.classList.toggle('warn', m.crossingCount > 0);
      idswCard.classList.toggle('ok', m.crossingCount === 0);

      var rmseCard = qs('[data-kpi="rmse"]');
      rmseCard.classList.toggle('warn', m.innovRmsDeg > 14.0);
      rmseCard.classList.toggle('ok', m.innovRmsDeg <= 8.0);

      qs('[data-out="insight"]').textContent = buildInsightText(lastSim, isEn);
      updateProbeOnly();
      if (writeUrl !== false) {
        syncUrlAndHeight();
      } else if (UI && typeof UI.notifyHeight === 'function') {
        UI.notifyHeight(false);
      }
    }

    function loadAudioIntoPlayer(ch0, sr) {
      if (!audioEl || typeof Blob === 'undefined' || typeof URL === 'undefined') return;
      revokeAudioUrl();
      var maxN = Math.min(ch0.length, Math.round(MAX_REAL_SEC * sr));
      var slice = ch0.subarray(0, maxN);
      var peak = 0;
      for (var i = 0; i < slice.length; i++) {
        var a = Math.abs(slice[i]);
        if (a > peak) peak = a;
      }
      var scaled = new Float32Array(slice.length);
      var gain = peak > 1e-9 ? (0.85 / peak) : 1.0;
      for (var j = 0; j < slice.length; j++) scaled[j] = slice[j] * gain;
      var wavBytes = encodeWav16(scaled, sr);
      currentAudioUrl = URL.createObjectURL(new Blob([wavBytes], { type: 'audio/wav' }));
      audioEl.src = currentAudioUrl;
      audioEl.load();
    }

    async function loadRealScenario(scenarioId) {
      var seq = ++loadSeq;
      var spec = REAL_SAMPLES[scenarioId] || REAL_SAMPLES.locata_t3;
      state.scenario = spec.id;

      if (loadedCache[spec.id]) {
        loadStatus = 'ready';
        loadErrorMsg = '';
        loadAudioIntoPlayer(loadedCache[spec.id].ch0, loadedCache[spec.id].sampleRate);
        recomputeAndRender(false);
        return;
      }

      loadStatus = 'loading';
      loadErrorMsg = '';
      syncControlUI();
      renderStatusBanner();

      if (!DSP || typeof DSP.loadRealMultiChannelWav !== 'function') {
        loadStatus = 'error';
        loadErrorMsg = 'LabDSP.loadRealMultiChannelWav is unavailable.';
        renderStatusBanner();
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
        var wav = await DSP.loadRealMultiChannelWav(spec.file, SR);
        if (seq !== loadSeq) return;

        var srp = extractRealSrpPhatFrames(wav.channels, wav.sampleRate, spec.numTracks);
        loadedCache[spec.id] = {
          srp: srp,
          ch0: wav.channels[0],
          numChannels: wav.numChannels,
          sampleRate: wav.sampleRate,
          manifestEntry: findManifestMeta(manifestBundle, spec.file)
        };
        loadStatus = 'ready';
        loadErrorMsg = '';
        loadAudioIntoPlayer(wav.channels[0], wav.sampleRate);
        recomputeAndRender(false);
      } catch (err) {
        if (seq !== loadSeq) return;
        loadStatus = 'error';
        loadErrorMsg = err && err.message ? String(err.message) : String(err);
        lastSim = null;
        renderStatusBanner();
      }
    }

    function tickAudioProbe() {
      if (!audioEl || audioEl.paused || audioEl.ended) {
        rafId = 0;
        return;
      }
      if (lastSim) {
        var idx = clamp(Math.round(audioEl.currentTime / DT), 0, lastSim.nSteps - 1);
        if (idx !== state.probeIdx) {
          state.probeIdx = idx;
          var probeEl = qs('[data-in="probe"]');
          if (probeEl) probeEl.value = String(idx);
          updateProbeOnly();
        }
      }
      if (typeof global.requestAnimationFrame === 'function') {
        rafId = global.requestAnimationFrame(tickAudioProbe);
      }
    }

    function mountBody() {
      var sampleIds = ['locata_t3', 'locata_t4', 'locata_t5'];
      var presetBtnsHtml = sampleIds.map(function (sid) {
        var s = REAL_SAMPLES[sid];
        return '<button type="button" class="trk-btn ok" data-preset="' + escHtml(sid) + '" aria-pressed="' + (state.scenario === sid ? 'true' : 'false') + '">' + escHtml(isEn ? s.labelEn : s.labelZh) + '</button>';
      }).join('');

      var filterBtnsHtml = tStr.filters.map(function (fl) {
        return '<button type="button" class="trk-btn" data-filter="' + escHtml(fl.id) + '" aria-pressed="' + (state.filterType === fl.id ? 'true' : 'false') + '">' + escHtml(fl.label) + '</button>';
      }).join('');

      var assocBtnsHtml = tStr.assocs.map(function (as) {
        return '<button type="button" class="trk-btn" data-assoc="' + escHtml(as.id) + '" aria-pressed="' + (state.assocType === as.id ? 'true' : 'false') + '">' + escHtml(as.label) + '</button>';
      }).join('');

      var headerHtml = useShell ? '' : [
        '  <div class="trk-header">',
        '    <div>',
        '      <div class="trk-kicker">' + escHtml(tStr.kicker) + '</div>',
        '      <div class="trk-title">' + escHtml(tStr.title) + '</div>',
        '      <div class="trk-sub">' + escHtml(tStr.sub) + '</div>',
        '    </div>',
        '  </div>'
      ].join('\n');

      bodyContainer.innerHTML = [
        '<div class="trk-lab" role="region" aria-label="' + escHtml(tStr.title) + '">',
        headerHtml,
        '  <div class="trk-status" data-status-box hidden></div>',
        '  <div class="trk-presets" role="group" aria-label="real-recordings">' + presetBtnsHtml +
        '<button type="button" class="trk-btn" data-action="toggle-pf" aria-pressed="' + (state.pf ? 'true' : 'false') + '">' + escHtml(tStr.btnTogglePf) + '</button>' +
        '<button type="button" class="trk-btn danger" data-action="toggle-seam" aria-pressed="' + (state.seam ? 'true' : 'false') + '">' + escHtml(tStr.btnToggleSeam) + '</button>' +
        '</div>',
        '  <div class="trk-prov" data-provenance></div>',
        '  <div class="trk-controls">',
        '    <div class="trk-sliders-row">',
        '      <div class="trk-ctrl">',
        '        <div class="trk-ctrl-head"><span>' + escHtml(tStr.sigmaLabel).replace('σ_θ', 'σ<sub>θ</sub>') + '</span><span class="trk-val" data-out="sigma"></span></div>',
        '        <input type="range" data-in="sigma" min="1" max="18" step="0.5" value="' + escHtml(state.sigmaTheta) + '">',
        '      </div>',
        '      <div class="trk-ctrl">',
        '        <div class="trk-ctrl-head"><span>' + escHtml(tStr.clutterLabel) + '</span><span class="trk-val" data-out="clutter"></span></div>',
        '        <input type="range" data-in="clutter" min="0" max="2.0" step="0.05" value="' + escHtml(state.clutterDensity) + '">',
        '      </div>',
        '      <div class="trk-ctrl">',
        '        <div class="trk-ctrl-head"><span>' + escHtml(tStr.gammaLabel) + '</span><span class="trk-val" data-out="gamma"></span></div>',
        '        <input type="range" data-in="gamma" min="1.5" max="20.0" step="0.5" value="' + escHtml(state.gamma) + '">',
        '      </div>',
        '      <div class="trk-ctrl">',
        '        <div class="trk-ctrl-head"><span>' + escHtml(tStr.qLabel) + '</span><span class="trk-val" data-out="q"></span></div>',
        '        <input type="range" data-in="q" min="2" max="45" step="1" value="' + escHtml(state.processNoise) + '">',
        '      </div>',
        '    </div>',
        '    <div class="trk-modes-row">',
        '      <div class="trk-ctrl">',
        '        <div class="trk-ctrl-head"><span>' + escHtml(tStr.filterLabel) + '</span></div>',
        '        <div class="trk-seg" role="group">' + filterBtnsHtml + '</div>',
        '      </div>',
        '      <div class="trk-ctrl">',
        '        <div class="trk-ctrl-head"><span>' + escHtml(tStr.assocLabel) + '</span></div>',
        '        <div class="trk-seg" role="group">' + assocBtnsHtml + '</div>',
        '      </div>',
        '    </div>',
        '  </div>',
        '  <div class="trk-stage">',
        '    <div class="trk-card">',
        '      <div class="trk-card-head">',
        '        <div class="trk-card-title">' + escHtml(tStr.mainTitle) + '</div>',
        '        <div class="trk-hint">' + escHtml(tStr.mainHint) + '</div>',
        '      </div>',
        '      <div class="trk-canvas-wrap"><canvas class="trk-canvas" data-canvas="main"></canvas></div>',
        '      <div class="trk-audio-strip">',
        '        <div class="trk-hint" style="font-weight:600;color:#26292E;">' + escHtml(tStr.audioLabel) + '</div>',
        '        <audio controls preload="auto" data-el="audio"></audio>',
        '      </div>',
        '      <div class="trk-toolbar">',
        '        <button type="button" class="trk-btn secondary danger" data-action="clear-outliers">' + escHtml(tStr.btnClearOutliers) + ' (<span data-out="outlier-count">0</span>)</button>',
        '        <button type="button" class="trk-btn secondary" data-action="reseed">' + escHtml(tStr.btnReseed) + '</button>',
        '      </div>',
        '      <div class="trk-legend">',
        '        <span class="trk-leg-item"><span class="trk-swatch" style="background:linear-gradient(90deg,#F5E4C3,#D69D52);height:8px;"></span>' + escHtml(tStr.legHeat) + '</span>',
        '        <span class="trk-leg-item"><span class="trk-swatch" style="background:#1F5A92;"></span>' + escHtml(tStr.legEstA) + '</span>',
        '        <span class="trk-leg-item"><span class="trk-swatch" style="background:#237263;"></span>' + escHtml(tStr.legEstB) + '</span>',
        '        <span class="trk-leg-item"><span class="trk-dot" style="background:rgba(30,38,48,0.75);"></span>' + escHtml(tStr.legObs) + '</span>',
        '        <span class="trk-leg-item"><span style="color:#B84A2E;font-weight:700;">×</span>' + escHtml(tStr.legRej) + '</span>',
        '        <span class="trk-leg-item"><span style="color:#D97706;font-weight:700;">◆</span>' + escHtml(tStr.legCustom) + '</span>',
        '        <span class="trk-leg-item"><span class="trk-dot" style="background:#B84A2E;"></span>' + escHtml(tStr.legIdsw) + '</span>',
        '      </div>',
        '    </div>',
        '    <div class="trk-card">',
        '      <div class="trk-metrics">',
        '        <div class="trk-kpi" data-kpi="rmse"><div class="trk-kpi-label">' + escHtml(tStr.kpiInnov) + '</div><div class="trk-kpi-num" data-out="rmse">—</div><div class="trk-kpi-sub" data-out="rmse-sub"></div></div>',
        '        <div class="trk-kpi" data-kpi="ospa"><div class="trk-kpi-label">' + escHtml(tStr.kpiOspa) + '</div><div class="trk-kpi-num" data-out="ospa">—</div><div class="trk-kpi-sub">' + escHtml(tStr.ospaSub) + '</div></div>',
        '        <div class="trk-kpi" data-kpi="idsw"><div class="trk-kpi-label">' + escHtml(tStr.kpiCross) + '</div><div class="trk-kpi-num" data-out="idsw">—</div><div class="trk-kpi-sub" data-out="idsw-sub"></div></div>',
        '        <div class="trk-kpi" data-kpi="rej"><div class="trk-kpi-label">' + escHtml(tStr.kpiRej) + '</div><div class="trk-kpi-num" data-out="rej">—</div><div class="trk-kpi-sub" data-out="rej-sub"></div></div>',
        '      </div>',
        '      <div class="trk-card-head" style="margin-bottom:3px;">',
        '        <div class="trk-card-title">' + escHtml(tStr.ellipseTitle) + '</div>',
        '        <div class="trk-val" data-out="probe-readout"></div>',
        '      </div>',
        '      <div class="trk-hint" style="margin-bottom:6px;">' + escHtml(tStr.ellipseHint) + '</div>',
        '      <div class="trk-canvas-wrap small"><canvas class="trk-canvas" data-canvas="ellipse"></canvas></div>',
        '      <div class="trk-probe-row">',
        '        <span>' + escHtml(tStr.probeLabel) + '</span>',
        '        <input type="range" data-in="probe" min="0" max="100" step="1" value="' + escHtml(state.probeIdx) + '">',
        '      </div>',
        '    </div>',
        '  </div>',
        '  <div class="trk-note" data-out="insight"></div>',
        '  <div class="trk-extra-grid">',
        '    <div class="trk-extra-card" data-card="pf"' + (state.pf ? '' : ' hidden') + '>',
        '      <div class="trk-card-head">',
        '        <div class="trk-card-title">' + escHtml(tStr.pfTitle) + '</div>',
        '      </div>',
        '      <div class="trk-hint">' + escHtml(tStr.pfHint) + '</div>',
        '      <div class="trk-canvas-wrap small"><canvas class="trk-canvas" data-canvas="pf"></canvas></div>',
        '    </div>',
        '    <div class="trk-extra-card warn-top" data-card="seam"' + (state.seam ? '' : ' hidden') + '>',
        '      <div class="trk-card-head">',
        '        <div class="trk-card-title">' + escHtml(tStr.seamTitle) + '</div>',
        '        <button type="button" class="trk-btn secondary danger" data-action="seam-180">' + escHtml(tStr.btnSeam180) + '</button>',
        '      </div>',
        '      <div class="trk-hint">' + escHtml(tStr.seamHint) + '</div>',
        '      <div class="trk-ctrl">',
        '        <div class="trk-ctrl-head"><span>' + escHtml(tStr.seamCenterLabel) + '</span><span class="trk-val" data-out="seam-center"></span></div>',
        '        <input type="range" data-in="seam-center" min="-180" max="180" step="1" value="' + escHtml(state.seamCenter) + '">',
        '      </div>',
        '      <div class="trk-seam-stats">',
        '        <div class="trk-seam-box bad" data-seam-box="arith"><div class="k">' + escHtml(tStr.seamArithLabel) + '</div><div class="v" data-out="seam-arith">—</div></div>',
        '        <div class="trk-seam-box good"><div class="k">' + escHtml(tStr.seamCircLabel) + '</div><div class="v" data-out="seam-circ">—</div></div>',
        '      </div>',
        '      <div class="trk-canvas-wrap small"><canvas class="trk-canvas" data-canvas="seam"></canvas></div>',
        '    </div>',
        '  </div>',
        '</div>'
      ].join('\n');

      mainCanvas = qs('[data-canvas="main"]');
      ellCanvas = qs('[data-canvas="ellipse"]');
      pfCanvas = qs('[data-canvas="pf"]');
      seamCanvas = qs('[data-canvas="seam"]');
      audioEl = qs('[data-el="audio"]');

      if (audioEl) {
        audioEl.addEventListener('play', function () {
          try {
            if (global.parent && global.parent !== global) {
              global.parent.postMessage({ type: 'masp:audio:play', labId: LAB_ID }, '*');
            }
          } catch (_) {}
          if (!rafId && typeof global.requestAnimationFrame === 'function') {
            rafId = global.requestAnimationFrame(tickAudioProbe);
          }
        });
        audioEl.addEventListener('pause', function () {
          if (rafId && typeof global.cancelAnimationFrame === 'function') {
            global.cancelAnimationFrame(rafId);
            rafId = 0;
          }
        });
        audioEl.addEventListener('seeked', function () {
          if (lastSim) {
            state.probeIdx = clamp(Math.round(audioEl.currentTime / DT), 0, lastSim.nSteps - 1);
            var probeEl = qs('[data-in="probe"]');
            if (probeEl) probeEl.value = String(state.probeIdx);
            updateProbeOnly();
          }
        });
      }

      qsa('[data-preset]').forEach(function (btn) {
        btn.addEventListener('click', function () {
          var pid = btn.getAttribute('data-preset');
          if (!REAL_SAMPLES[pid]) return;
          state.scenario = pid;
          state.customOutliers = [];
          var d = presetDefaults[pid];
          if (d) {
            state.sigmaTheta = d.sigmaTheta;
            state.clutterDensity = d.clutterDensity;
            state.gamma = d.gamma;
            state.processNoise = d.processNoise;
            state.filterType = d.filterType;
            state.assocType = d.assocType;
            state.probeIdx = d.probeIdx;
          }
          syncUrlAndHeight();
          loadRealScenario(pid);
        });
      });

      qsa('[data-filter]').forEach(function (btn) {
        btn.addEventListener('click', function () {
          state.filterType = btn.getAttribute('data-filter');
          recomputeAndRender(true);
        });
      });

      qsa('[data-assoc]').forEach(function (btn) {
        btn.addEventListener('click', function () {
          state.assocType = btn.getAttribute('data-assoc');
          recomputeAndRender(true);
        });
      });

      qs('[data-in="sigma"]').addEventListener('input', function (e) {
        state.sigmaTheta = parseFloat(e.target.value);
        recomputeAndRender(true);
      });
      qs('[data-in="clutter"]').addEventListener('input', function (e) {
        state.clutterDensity = parseFloat(e.target.value);
        recomputeAndRender(true);
      });
      qs('[data-in="gamma"]').addEventListener('input', function (e) {
        state.gamma = parseFloat(e.target.value);
        recomputeAndRender(true);
      });
      qs('[data-in="q"]').addEventListener('input', function (e) {
        state.processNoise = parseFloat(e.target.value);
        recomputeAndRender(true);
      });
      qs('[data-in="probe"]').addEventListener('input', function (e) {
        state.probeIdx = parseInt(e.target.value, 10) || 0;
        updateProbeOnly();
        syncUrlAndHeight();
      });

      qs('[data-action="clear-outliers"]').addEventListener('click', function () {
        state.customOutliers = [];
        recomputeAndRender(true);
      });
      qs('[data-action="reseed"]').addEventListener('click', function () {
        state.seed = (state.seed + 137) % 99991;
        recomputeAndRender(true);
      });
      qs('[data-action="toggle-pf"]').addEventListener('click', function () {
        state.pf = !state.pf;
        syncControlUI();
        updateProbeOnly();
        syncUrlAndHeight();
      });
      qs('[data-action="toggle-seam"]').addEventListener('click', function () {
        state.seam = !state.seam;
        if (state.seam) state.seamCenter = 180;
        syncControlUI();
        renderSeamCard();
        syncUrlAndHeight();
      });
      qs('[data-action="seam-180"]').addEventListener('click', function () {
        state.seamCenter = 180;
        syncControlUI();
        renderSeamCard();
        syncUrlAndHeight();
      });
      qs('[data-in="seam-center"]').addEventListener('input', function (e) {
        state.seamCenter = parseInt(e.target.value, 10) || 0;
        syncControlUI();
        renderSeamCard();
        syncUrlAndHeight();
      });

      mainCanvas.addEventListener('click', function (ev) {
        if (!lastMapper || !lastSim) return;
        var rect = mainCanvas.getBoundingClientRect();
        var cx = ev.clientX - rect.left;
        var cy = ev.clientY - rect.top;
        if (cx < lastMapper.pad.l || cx > lastMapper.pad.l + lastMapper.pw ||
            cy < lastMapper.pad.t || cy > lastMapper.pad.t + lastMapper.ph) {
          return;
        }
        var tClick = lastMapper.tOfX(cx);
        var degClick = lastMapper.degOfY(cy);
        var frameIdx = clamp(Math.round(tClick / DT), 0, lastSim.nSteps - 1);
        state.customOutliers.push({ frameIdx: frameIdx, theta: degClick });
        state.probeIdx = frameIdx;
        recomputeAndRender(true);
      });
    }

    if (useShell) {
      var shell = UI.mountShell(rootEl, {
        labId: LAB_ID,
        chapterPage: '09_source-tracking.html',
        chapterLabelZh: '阅读第 9 章：多目标声源追踪 →',
        chapterLabelEn: 'Read Chapter 9: Multi-Target Source Tracking →',
        kickerZh: TEXT.zh.kicker,
        kickerEn: TEXT.en.kicker,
        titleZh: TEXT.zh.title,
        titleEn: TEXT.en.title,
        leadZh: TEXT.zh.sub,
        leadEn: TEXT.en.sub,
        onLangChange: function (newLang) {
          lang = newLang === 'en' ? 'en' : 'zh';
          isEn = lang === 'en';
          tStr = TEXT[lang] || TEXT.zh;
          mountBody();
          if (loadStatus === 'ready' && loadedCache[state.scenario]) {
            loadAudioIntoPlayer(loadedCache[state.scenario].ch0, loadedCache[state.scenario].sampleRate);
            recomputeAndRender(false);
          } else {
            syncControlUI();
            renderStatusBanner();
          }
        },
        onCopyLink: function (btn) {
          UI.copyShareLink(btn, state, PARAM_SCHEMA);
        }
      });
      bodyContainer = shell.body;
    }

    var onExternalAudio = function (ev) {
      var data = ev && ev.data;
      if (!data || typeof data !== 'object' || !audioEl) return;
      var isPauseEvt = data.type === 'masp:audio:pause' || data.type === 'masp-audio-pause';
      if (isPauseEvt && (!data.labId || data.labId !== LAB_ID)) {
        if (!audioEl.paused) audioEl.pause();
      }
    };

    var onResize = function () { updateProbeOnly(); };
    if (typeof global.addEventListener === 'function') {
      global.addEventListener('resize', onResize);
      global.addEventListener('message', onExternalAudio);
    }

    mountBody();
    loadRealScenario(state.scenario);

    return {
      destroy: function () {
        revokeAudioUrl();
        if (rafId && typeof global.cancelAnimationFrame === 'function') global.cancelAnimationFrame(rafId);
        if (typeof global.removeEventListener === 'function') {
          global.removeEventListener('resize', onResize);
          global.removeEventListener('message', onExternalAudio);
        }
      },
      getState: function () { return Object.assign({}, state); },
      getLastResult: function () { return lastSim; }
    };
  }

  function autoMount() {
    if (typeof document === 'undefined') return;
    var el = document.getElementById('lab-root');
    if (!el || el.dataset.maspMounted === '1') return;
    if (el.dataset.labId && el.dataset.labId !== LAB_ID) return;
    el.dataset.maspMounted = '1';
    initTrackingLab(el, {});
  }
  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', autoMount);
    } else {
      autoMount();
    }
  }

  global.MaspLabs = global.MaspLabs || {};
  global.MaspLabs.tracking = initTrackingLab;
  global.MaspLabInit = initTrackingLab;

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
      init: initTrackingLab,
      MaspLabInit: initTrackingLab,
      PARAM_SCHEMA: PARAM_SCHEMA,
      REAL_SAMPLES: REAL_SAMPLES,
      extractRealSrpPhatFrames: extractRealSrpPhatFrames,
      runSimulation: runTrackingOnRealSrp,
      runTrackingOnRealSrp: runTrackingOnRealSrp,
      computeFrameOSPA: computeFrameOSPA,
      escHtml: escHtml
    };
  }
})(typeof window !== 'undefined' ? window : globalThis);
