/*!
 * MASP Interactive Lab — Chapter 9: Multi-Target Source Tracking, Mahalanobis Gating & Crossing IDSW
 * Zero external dependencies; compatible with window.LabDSP / window.LabUI if present.
 * Standard entry: window.MaspLabInit(rootEl, opts)
 */
(function (global) {
  'use strict';

  var STYLE_ID = 'masp-tracking-lab-css';

  // ---------------------------------------------------------------------------
  // Utility & HTML Escaping (compatible with window.LabUI)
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
    var d = ((deg + 180) % 360 + 360) % 360 - 180;
    return d;
  }

  function angleDiffDeg(a, b) {
    return wrapAngleDeg(a - b);
  }

  // Deterministic PRNG (Mulberry32) + Box-Muller Gaussian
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
    // A * B^T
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
    // Ensure positive semi-definiteness: p01^2 <= p00 * p11 * (1 - eps)
    var maxOff = Math.sqrt(p00 * p11) * 0.999;
    p01 = clamp(isFiniteNum(p01) ? p01 : 0, -maxOff, maxOff);
    return [p00, p01, p01, p11];
  }

  function buildMotionModel(modelType, dt, qAcc) {
    var q = Math.max(0.5, qAcc);
    if (modelType === 'langevin') {
      // Ward, Lehmann & Williamson (2003), Ch.9 Eq. (9-14)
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
      // Stationary / strong damping mode for IMM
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
    // Constant Velocity (CV)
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
    // Joseph-form stabilized 2x2 update for H = [1, 0]
    var I_KH = [1.0 - K0, 0.0, -K1, 1.0];
    var tmp = mat2MulT(mat2Mul(I_KH, PPred), I_KH);
    var KRK = [K0 * K0 * R, K0 * K1 * R, K1 * K0 * R, K1 * K1 * R];
    var PPost = mat2SymClamp(mat2Add(tmp, KRK));
    var nis = (nu * nu) / S;
    var likelihood = Math.exp(-0.5 * Math.min(nis, 60.0)) / Math.sqrt(2.0 * Math.PI * S);
    return { x: xPost, P: PPost, nu: nu, S: S, nis: nis, K: [K0, K1], likelihood: Math.max(1e-15, likelihood) };
  }

  // Moment-matching Gaussian mixture reduction (Lemma 9-1, Eq. 9-18)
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
    var initP = [9.0, 0.0, 0.0, 36.0];
    if (filterType === 'imm') {
      return {
        id: id,
        filterType: 'imm',
        mu: [0.45, 0.55], // [dwell, cv_maneuver]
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

  // Update track with weighted soft measurements: [{z, beta}], plus miss weight beta0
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
        // Pure coasting: preserve predicted mode probabilities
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

    // Single-model CV / Langevin update (handles both GNN hard and JPDA soft)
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
  // Scenario Generators (Deterministic Ground Truth + Measurements)
  // ---------------------------------------------------------------------------
  var DT = 0.1;
  var NUM_STEPS = 101; // 0.0s .. 10.0s

  function generateScenarioTruth(scenarioId) {
    var times = [];
    var truths = []; // array of target descriptors
    var dropoutWindows = []; // [{tStart, tEnd, targetIndex}]

    for (var k = 0; k < NUM_STEPS; k++) {
      times.push(Number((k * DT).toFixed(2)));
    }

    if (scenarioId === 'dual_crossing') {
      var tA = [];
      var tB = [];
      for (var i = 0; i < NUM_STEPS; i++) {
        var t = times[i];
        // Smooth opposing trajectories crossing at t = 5.0 s around 0 deg
        var thetaA = -54.0 + 10.8 * t + 3.2 * Math.sin(0.55 * t);
        var thetaB = 54.0 - 10.8 * t - 2.6 * Math.sin(0.55 * t);
        tA.push({ theta: thetaA, active: true });
        tB.push({ theta: thetaB, active: true });
      }
      truths.push({
        id: 'A',
        initTheta: tA[0].theta,
        initVel: (tA[1].theta - tA[0].theta) / DT,
        frames: tA
      });
      truths.push({
        id: 'B',
        initTheta: tB[0].theta,
        initVel: (tB[1].theta - tB[0].theta) / DT,
        frames: tB
      });
    } else if (scenarioId === 'dropout_coast') {
      // Target moves -48 -> +16 deg over 0..4.0s, pauses/silences 4.0..5.5s (1.5s dropout),
      // then resumes from +18 -> +44 deg over 5.5..10.0s
      var tC = [];
      for (var j = 0; j < NUM_STEPS; j++) {
        var tc = times[j];
        var angle;
        var active = true;
        if (tc <= 4.0) {
          angle = -48.0 + 16.0 * tc;
        } else if (tc < 5.5) {
          // Physically slows and stops during speech pause
          var u = tc - 4.0;
          angle = 16.0 + 3.5 * (1.0 - Math.exp(-2.2 * u));
          active = false;
        } else {
          var u2 = tc - 5.5;
          angle = 19.37 + 5.8 * u2;
        }
        tC.push({ theta: angle, active: active });
      }
      truths.push({
        id: 'A',
        initTheta: tC[0].theta,
        initVel: 16.0,
        frames: tC
      });
      dropoutWindows.push({ tStart: 4.0, tEnd: 5.5, targetIndex: 0 });
    } else {
      // 'single_reflect': single speaker moving, pausing, reversing with wall reflections
      var tS = [];
      for (var m = 0; m < NUM_STEPS; m++) {
        var ts = times[m];
        var ang;
        if (ts < 3.5) {
          ang = -52.0 + 26.0 * ts; // -52 -> +39
        } else if (ts < 5.0) {
          // Brief pause near whiteboard
          ang = 39.0 + 2.0 * Math.sin(Math.PI * (ts - 3.5) / 1.5);
        } else {
          ang = 39.0 - 14.5 * (ts - 5.0); // +39 -> -33.5
        }
        tS.push({ theta: ang, active: true });
      }
      truths.push({
        id: 'A',
        initTheta: tS[0].theta,
        initVel: 26.0,
        frames: tS
      });
    }

    return { times: times, truths: truths, dropoutWindows: dropoutWindows };
  }

  function generateMeasurements(scenarioId, base, params, customOutliers) {
    var rng = createRng((params.seed || 2026) * 97 + (scenarioId === 'dual_crossing' ? 17 : scenarioId === 'dropout_coast' ? 31 : 7));
    var sigma = clamp(params.sigmaTheta, 1.0, 15.0);
    var clutterRate = clamp(params.clutterDensity, 0.0, 2.5); // expected clutter detections per frame
    var framesObs = [];

    for (var k = 0; k < NUM_STEPS; k++) {
      var t = base.times[k];
      var obsList = [];

      // True target measurements
      for (var ti = 0; ti < base.truths.length; ti++) {
        var tr = base.truths[ti];
        var f = tr.frames[k];
        if (!f.active) continue;

        // Small detection miss chance outside dropout (except crossing frames where we keep clean observability)
        var noise = rng.randn() * sigma;
        // In dual_crossing, inject a realistic acoustic crossing ambiguity around t = 4.9..5.2s
        if (scenarioId === 'dual_crossing' && Math.abs(t - 5.0) <= 0.16) {
          // Slight symmetric pull that exposes GNN hard-assignment ambiguity when sigma >= 2.5
          var pull = (ti === 0 ? -1.0 : 1.0) * Math.min(3.8, 0.65 * sigma);
          noise = pull + rng.randn() * (0.45 * sigma);
        }
        var z = clamp(f.theta + noise, -89.5, 89.5);
        obsList.push({
          z: z,
          isClutter: false,
          isCustom: false,
          truthId: tr.id
        });
      }

      // Deterministic wall-reflection bursts for single_reflect so the effect is vivid
      if (scenarioId === 'single_reflect' && clutterRate > 0.05) {
        if ((k >= 16 && k <= 24 && k % 2 === 0) || (k >= 62 && k <= 72 && k % 2 === 0)) {
          var srcTheta = base.truths[0].frames[k].theta;
          // Mirror reflection across side wall at +72 or -72 deg
          var mirrorZ = clamp(-srcTheta * 0.85 + (k < 40 ? 22 : -18) + rng.randn() * 3.0, -86, 86);
          if (Math.abs(mirrorZ - srcTheta) > 16) {
            obsList.push({ z: mirrorZ, isClutter: true, isCustom: false, isReflection: true, truthId: null });
          }
        }
      }

      // Poisson random clutter
      var L = Math.exp(-clutterRate);
      var p = 1.0;
      var nClutter = 0;
      while (nClutter < 6) {
        p *= rng.next();
        if (p <= L) break;
        nClutter++;
      }
      for (var c = 0; c < nClutter; c++) {
        var cz = -86.0 + 172.0 * rng.next();
        obsList.push({ z: cz, isClutter: true, isCustom: false, truthId: null });
      }

      // User-clicked custom reflection outliers assigned to nearest frame
      if (customOutliers && customOutliers.length > 0) {
        for (var u = 0; u < customOutliers.length; u++) {
          if (customOutliers[u].frameIdx === k) {
            obsList.push({
              z: clamp(customOutliers[u].theta, -89, 89),
              isClutter: true,
              isCustom: true,
              truthId: null
            });
          }
        }
      }

      // Deliberately reverse observation arrival order near crossing to stress GNN tie/swap
      if (scenarioId === 'dual_crossing' && k >= 49 && k <= 52 && obsList.length >= 2) {
        var tmp = obsList[0];
        obsList[0] = obsList[1];
        obsList[1] = tmp;
      }

      framesObs.push(obsList);
    }

    return framesObs;
  }

  // ---------------------------------------------------------------------------
  // Data Association: GNN (Global Nearest Neighbor) & JPDA (Soft Marginal Weights)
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

    // Exact minimum augmented cost for T <= 2
    // Cost of assigning track i to obs j is nisMat[i][j] (if <= gamma), or miss cost = gamma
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
      // Enumerate all pairs (a0, a1) in {-1, 0..M-1}^2 with a0 !== a1 when both >= 0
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

    // Detection probability & spatial clutter density per degree
    var Pd = 0.90;
    var Pg = 0.98;
    var lambdaC = Math.max(0.002, (clutterDensity + 0.15) / 180.0);

    // Enumerate valid joint association events A = (a_0, ..., a_{T-1}), a_i in {-1} U gatedIdx[i]
    var events = [];
    if (T === 1) {
      var opts0 = [-1].concat(gatedIdx[0]);
      for (var k0 = 0; k0 < opts0.length; k0++) {
        events.push([opts0[k0]]);
      }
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
    for (var e3 = 0; e3 < events.length; e3++) {
      eventProbs[e3] /= sumW;
    }

    // Marginalize per track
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

  // ---------------------------------------------------------------------------
  // Metrics: OSPA (Eq. 9-37), RMSE, IDSW, Gate Rejection Rate
  // ---------------------------------------------------------------------------
  function computeFrameOSPA(truthAngles, estAngles, cutoffC) {
    var m = truthAngles.length;
    var n = estAngles.length;
    if (m === 0 && n === 0) return 0.0;
    if (m === 0 || n === 0) return cutoffC;

    // For m, n <= 2, exact optimal assignment
    var nMax = Math.max(m, n);
    var p = 2;
    var bestSum = Infinity;

    if (m === 1 && n === 1) {
      var d = Math.min(cutoffC, Math.abs(angleDiffDeg(truthAngles[0], estAngles[0])));
      bestSum = d * d;
    } else if (m === 2 && n === 2) {
      var d00 = Math.min(cutoffC, Math.abs(angleDiffDeg(truthAngles[0], estAngles[0])));
      var d11 = Math.min(cutoffC, Math.abs(angleDiffDeg(truthAngles[1], estAngles[1])));
      var d01 = Math.min(cutoffC, Math.abs(angleDiffDeg(truthAngles[0], estAngles[1])));
      var d10 = Math.min(cutoffC, Math.abs(angleDiffDeg(truthAngles[1], estAngles[0])));
      bestSum = Math.min(d00 * d00 + d11 * d11, d01 * d01 + d10 * d10);
    } else {
      // One has 1, other has 2
      var small = m < n ? truthAngles : estAngles;
      var big = m < n ? estAngles : truthAngles;
      var da = Math.min(cutoffC, Math.abs(angleDiffDeg(small[0], big[0])));
      var db = Math.min(cutoffC, Math.abs(angleDiffDeg(small[0], big[1])));
      bestSum = Math.min(da * da, db * db) + cutoffC * cutoffC;
    }

    return Math.pow(bestSum / nMax, 1.0 / p);
  }

  // ---------------------------------------------------------------------------
  // Full Simulation Runner
  // ---------------------------------------------------------------------------
  function runSimulation(params, customOutliers) {
    var scenarioId = params.scenario || 'dual_crossing';
    var filterType = params.filterType || 'cv';
    var assocType = params.assocType || 'gnn';
    var sigmaTheta = clamp(Number(params.sigmaTheta) || 4.0, 1.0, 15.0);
    var gamma = clamp(Number(params.gamma) || 9.0, 1.5, 16.0);
    var qAcc = clamp(Number(params.processNoise) || 12.0, 2.0, 45.0);
    var clutterDensity = clamp(Number(params.clutterDensity) || 0.45, 0.0, 2.5);
    var R = sigmaTheta * sigmaTheta;

    var base = generateScenarioTruth(scenarioId);
    var framesObs = generateMeasurements(scenarioId, base, {
      sigmaTheta: sigmaTheta,
      clutterDensity: clutterDensity,
      seed: params.seed || 2026
    }, customOutliers || []);

    var tracks = [];
    for (var ti = 0; ti < base.truths.length; ti++) {
      var tr = base.truths[ti];
      tracks.push(createTrack(tr.id, tr.initTheta, tr.initVel, filterType));
    }

    var history = [];
    var sqErrSum = 0.0;
    var sqErrCount = 0;
    var ospaSum = 0.0;
    var ospaCount = 0;
    var totalClutter = 0;
    var rejectedClutter = 0;
    var totalTrueObs = 0;
    var rejectedTrueObs = 0;
    var totalObsAll = 0;
    var rejectedObsAll = 0;

    // Track-to-truth identity matching for IDSW detection
    var prevAssignedTruth = new Array(tracks.length).fill(null);
    var idswEvents = []; // [{frameIdx, t, trackIdx, theta, fromId, toId}]

    for (var k = 0; k < NUM_STEPS; k++) {
      var t = base.times[k];
      var obsList = framesObs[k];

      if (k > 0) {
        for (var p = 0; p < tracks.length; p++) {
          predictTrack(tracks[p], DT, qAcc);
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

      // Snapshot pre-update predictions for Mahalanobis ellipse inspector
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

      // Perform track update
      for (var u = 0; u < tracks.length; u++) {
        var tw = assoc.trackWeights[u];
        updateTrackWeighted(tracks[u], tw.weightedObs, tw.beta0, R);
      }

      // Gating statistics
      var obsRecords = [];
      for (var j = 0; j < obsList.length; j++) {
        var o = obsList[j];
        var inGate = assoc.obsInAnyGate[j];
        var minNis = Infinity;
        for (var iN = 0; iN < tracks.length; iN++) {
          if (assoc.nisMat[iN][j] < minNis) minNis = assoc.nisMat[iN][j];
        }
        totalObsAll++;
        if (!inGate) rejectedObsAll++;
        if (o.isClutter) {
          totalClutter++;
          if (!inGate) rejectedClutter++;
        } else {
          totalTrueObs++;
          if (!inGate) rejectedTrueObs++;
        }
        obsRecords.push({
          z: o.z,
          isClutter: o.isClutter,
          isCustom: o.isCustom,
          isReflection: !!o.isReflection,
          inGate: inGate,
          accepted: assoc.obsAccepted[j],
          minNis: minNis
        });
      }

      // Compute frame metrics (active truths vs track estimates)
      var truthAngles = [];
      var truthIds = [];
      for (var ti2 = 0; ti2 < base.truths.length; ti2++) {
        truthAngles.push(base.truths[ti2].frames[k].theta);
        truthIds.push(base.truths[ti2].id);
      }
      var estAngles = tracks.map(function (tr) { return tr.x[0]; });
      var frameOspa = computeFrameOSPA(truthAngles, estAngles, 20.0);
      ospaSum += frameOspa;
      ospaCount++;

      // Optimal 1-to-1 match between estimated tracks and truths for IDSW & RMSE
      var matchedTruthIdx = new Array(tracks.length).fill(-1);
      if (tracks.length === 1 && truthAngles.length === 1) {
        matchedTruthIdx[0] = 0;
        var err0 = angleDiffDeg(estAngles[0], truthAngles[0]);
        sqErrSum += err0 * err0;
        sqErrCount++;
      } else if (tracks.length === 2 && truthAngles.length === 2) {
        var e00 = Math.abs(angleDiffDeg(estAngles[0], truthAngles[0]));
        var e11 = Math.abs(angleDiffDeg(estAngles[1], truthAngles[1]));
        var e01 = Math.abs(angleDiffDeg(estAngles[0], truthAngles[1]));
        var e10 = Math.abs(angleDiffDeg(estAngles[1], truthAngles[0]));
        // Only update identity attribution when truths are separated (> 3.5 deg) to avoid crossing jitter false counts
        var truthSep = Math.abs(angleDiffDeg(truthAngles[0], truthAngles[1]));
        if (e00 * e00 + e11 * e11 <= e01 * e01 + e10 * e10) {
          matchedTruthIdx = [0, 1];
        } else {
          matchedTruthIdx = [1, 0];
        }
        // RMSE against own original track identity (exposes IDSW penalty!)
        sqErrSum += e00 * e00 + e11 * e11;
        sqErrCount += 2;

        if (truthSep > 3.5) {
          for (var tk = 0; tk < 2; tk++) {
            var curId = truthIds[matchedTruthIdx[tk]];
            if (prevAssignedTruth[tk] !== null && prevAssignedTruth[tk] !== curId) {
              idswEvents.push({
                frameIdx: k,
                t: t,
                trackIdx: tk,
                theta: estAngles[tk],
                fromId: prevAssignedTruth[tk],
                toId: curId
              });
            }
            prevAssignedTruth[tk] = curId;
          }
        }
      }

      history.push({
        k: k,
        t: t,
        truths: base.truths.map(function (tr) {
          return { id: tr.id, theta: tr.frames[k].theta, active: tr.frames[k].active };
        }),
        estimates: tracks.map(function (tr, idx) {
          return {
            id: tr.id,
            theta: tr.x[0],
            vel: tr.x[1],
            sigmaTheta: Math.sqrt(Math.max(1e-6, tr.P[0])),
            P: tr.P.slice(),
            mu: tr.mu ? tr.mu.slice() : null,
            matchedTruthId: matchedTruthIdx[idx] >= 0 ? truthIds[matchedTruthIdx[idx]] : tr.id
          };
        }),
        preds: predSnapshots,
        observations: obsRecords,
        ospa: frameOspa
      });
    }

    var rmse = sqErrCount > 0 ? Math.sqrt(sqErrSum / sqErrCount) : 0.0;
    var meanOspa = ospaCount > 0 ? ospaSum / ospaCount : 0.0;
    var clutterRejectRate = totalClutter > 0 ? (100.0 * rejectedClutter / totalClutter) : 0.0;
    var allRejectRate = totalObsAll > 0 ? (100.0 * rejectedObsAll / totalObsAll) : 0.0;

    return {
      scenario: scenarioId,
      params: {
        sigmaTheta: sigmaTheta,
        gamma: gamma,
        processNoise: qAcc,
        clutterDensity: clutterDensity,
        filterType: filterType,
        assocType: assocType
      },
      times: base.times,
      dropoutWindows: base.dropoutWindows,
      history: history,
      idswEvents: idswEvents,
      metrics: {
        rmseDeg: rmse,
        ospaDeg: meanOspa,
        idswCount: idswEvents.length,
        clutterRejectRate: clutterRejectRate,
        allRejectRate: allRejectRate,
        totalClutter: totalClutter,
        rejectedClutter: rejectedClutter,
        totalTrueObs: totalTrueObs,
        rejectedTrueObs: rejectedTrueObs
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
      '.trk-presets{display:flex;flex-wrap:wrap;gap:7px;margin-bottom:12px;}',
      '.trk-btn{min-height:34px;padding:5px 12px;border-radius:6px;border:1px solid var(--t-line2);background:var(--t-panel);color:var(--t-ink);font:inherit;font-size:13px;font-weight:600;cursor:pointer;transition:background .14s,border-color .14s,color .14s;}',
      '.trk-btn:hover{border-color:var(--t-blue);color:var(--t-blue);}',
      '.trk-btn[aria-pressed="true"],.trk-btn.active{background:var(--t-blue);border-color:var(--t-blue);color:#FFFFFF;}',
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
      kicker: '第 9 章 · 多目标声源追踪互动实验室',
      title: '多目标声源追踪、马氏门控与交叉 IDSW 仿真画布',
      sub: '点击主画布任意位置可注入临时反射野点；对比 CV / 阻尼 Langevin / IMM 与 GNN / JPDA 在野点、交叉与静默滑行下的真实行为。',
      presets: [
        { id: 'single_reflect', label: '① 单源折返 + 强反射野点' },
        { id: 'dual_crossing', label: '② 双源迎面交叉（观察 GNN IDSW）' },
        { id: 'dropout_coast', label: '③ 中途静默 1.5 s 滑行与重捕获' }
      ],
      sigmaLabel: '观测噪声 σ_θ',
      clutterLabel: '杂波 / 反射密度 λ',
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
      mainTitle: '角度–时间轨迹与 ±2σ 不确定度带',
      mainHint: '左键点击画布注入反射野点 · 拖动右侧时间探针检查任意帧门控截面',
      ellipseTitle: '单帧马氏门控椭圆 (θ, dθ/dt)',
      ellipseHint: '椭圆内为可信预测门限，落于门外的反射点会被直接拒收',
      probeLabel: '检查时刻 t',
      btnClearOutliers: '清除自定义野点',
      btnReseed: '换一组随机噪声',
      kpiRmse: '轨道 RMSE',
      kpiOspa: 'OSPA 集合距离',
      ospaSub: '不看标签的集合位置误差 (c=20°)',
      kpiIdsw: 'IDSW 身份交换',
      kpiRej: '杂波门控拒收率',
      legTruth: '真值轨迹（虚线）',
      legEstA: '轨迹 A（实线 + ±2σ）',
      legEstB: '轨迹 B（实线 + ±2σ）',
      legObs: '门内观测点',
      legRej: '门外被拒野点 (×)',
      legCustom: '手动注入野点 (◆)',
      legIdsw: 'IDSW 身份交换点',
      axisTime: '时间 t (s)',
      axisAngle: '方位角 θ (°)',
      axisVel: '角速度 dθ/dt (°/s)',
      dropoutTag: '静默 1.5 s（无观测）',
      noClutter: '无杂波样本',
      trueMissed: '真值误拒',
      btnTogglePf: '粒子滤波重采样可视化',
      btnToggleSeam: '④ ±179° 跨接缝惨案：算术平均 vs 圆周平均',
      pfTitle: '粒子滤波（PF）权重退化 vs 系统重采样快照',
      pfHint: '上行：加权更新后仅少数粒子扛起权重（退化）；下行：系统重采样复制高权粒子并淘汰死粒子',
      seamTitle: '±179° 跨接缝算术平均惨案 vs 圆周平均救场',
      seamHint: '拖动真值中心角跨过 ±180° 接缝：红箭头（算术平均）瞬间甩飞 180°，绿箭头（圆周平均 atan2）稳稳命中',
      seamCenterLabel: '观测簇真值中心角',
      btnSeam180: '一键切到 ±179° 接缝惨案',
      seamArithLabel: '直接算术平均（错误！）',
      seamCircLabel: '圆周平均 atan2(Σsin, Σcos)'
    },
    en: {
      kicker: 'Chapter 9 · Multi-Target Source Tracking Interactive Lab',
      title: 'Multi-Target Tracking, Mahalanobis Gating & Crossing IDSW Canvas',
      sub: 'Click anywhere on the main canvas to inject a reflection outlier; compare CV / Langevin / IMM and GNN / JPDA under clutter, crossing, and 1.5 s speech dropout.',
      presets: [
        { id: 'single_reflect', label: '1. Single Turnaround + Strong Reflections' },
        { id: 'dual_crossing', label: '2. Dual Crossing (GNN IDSW)' },
        { id: 'dropout_coast', label: '3. 1.5 s Dropout Coast & Re-capture' }
      ],
      sigmaLabel: 'Measurement Noise σ_θ',
      clutterLabel: 'Clutter / Reflection Rate λ',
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
      mainTitle: 'Angle–Time Trajectories & ±2σ Uncertainty Bands',
      mainHint: 'Click canvas to inject reflection outlier · Scrub frame probe on right to inspect gating ellipse',
      ellipseTitle: 'Mahalanobis Gate Ellipse (θ, dθ/dt)',
      ellipseHint: 'Points inside the gate update the track; outliers outside are rejected',
      probeLabel: 'Inspect time t',
      btnClearOutliers: 'Clear Custom Outliers',
      btnReseed: 'New Noise Seed',
      kpiRmse: 'Track RMSE',
      kpiOspa: 'OSPA Distance',
      ospaSub: 'Unlabeled set error (c=20°)',
      kpiIdsw: 'ID Switches (IDSW)',
      kpiRej: 'Clutter Gate Rejection',
      legTruth: 'Ground truth (dashed)',
      legEstA: 'Track A (solid + ±2σ)',
      legEstB: 'Track B (solid + ±2σ)',
      legObs: 'Gated observation',
      legRej: 'Rejected outlier (×)',
      legCustom: 'User outlier (◆)',
      legIdsw: 'IDSW event',
      axisTime: 'Time t (s)',
      axisAngle: 'Azimuth θ (°)',
      axisVel: 'Angular Rate dθ/dt (°/s)',
      dropoutTag: '1.5 s Silence (No obs)',
      noClutter: 'No clutter',
      trueMissed: 'True missed',
      btnTogglePf: 'Particle Filter Resampling View',
      btnToggleSeam: '4. ±179° Seam Disaster: Arithmetic vs Circular Mean',
      pfTitle: 'Particle Filter Weight Degeneracy vs Systematic Resampling',
      pfHint: 'Top: after likelihood update most particles fade out (degeneracy); Bottom: systematic resampling duplicates strong particles',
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

    function xOfT(t) { return pad.l + (t / 10.0) * pw; }
    function yOfDeg(deg) { return pad.t + ((90.0 - clamp(deg, -90, 90)) / 180.0) * ph; }

    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = '#FCFBF8';
    ctx.fillRect(0, 0, W, H);

    // Dropout silence region shading
    for (var d = 0; d < sim.dropoutWindows.length; d++) {
      var dw = sim.dropoutWindows[d];
      var x1 = xOfT(dw.tStart);
      var x2 = xOfT(dw.tEnd);
      ctx.fillStyle = 'rgba(138, 130, 117, 0.14)';
      ctx.fillRect(x1, pad.t, x2 - x1, ph);
      ctx.strokeStyle = 'rgba(138, 130, 117, 0.45)';
      ctx.setLineDash([4, 3]);
      ctx.beginPath();
      ctx.moveTo(x1, pad.t); ctx.lineTo(x1, pad.t + ph);
      ctx.moveTo(x2, pad.t); ctx.lineTo(x2, pad.t + ph);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = '#5A554D';
      ctx.font = '600 11px system-ui, -apple-system, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(tStr.dropoutTag, 0.5 * (x1 + x2), pad.t + 14);
    }

    // Grid lines
    ctx.strokeStyle = '#E8E3D9';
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
    for (var ti = 0; ti <= 10; ti += 2) {
      var xx = xOfT(ti);
      ctx.beginPath();
      ctx.moveTo(xx, pad.t);
      ctx.lineTo(xx, pad.t + ph);
      ctx.stroke();
      ctx.fillText(ti + 's', xx, pad.t + ph + 5);
    }

    // Zero line emphasis
    ctx.strokeStyle = '#D4CEC1';
    ctx.beginPath();
    ctx.moveTo(pad.l, yOfDeg(0));
    ctx.lineTo(pad.l + pw, yOfDeg(0));
    ctx.stroke();

    // Probe time vertical cursor
    var probeT = sim.times[clamp(probeIdx, 0, sim.times.length - 1)];
    var px = xOfT(probeT);
    ctx.strokeStyle = 'rgba(106, 76, 147, 0.55)';
    ctx.lineWidth = 1.5;
    ctx.setLineDash([3, 3]);
    ctx.beginPath();
    ctx.moveTo(px, pad.t);
    ctx.lineTo(px, pad.t + ph);
    ctx.stroke();
    ctx.setLineDash([]);

    var trackColors = ['#1F5A92', '#237263'];
    var trackBands = ['rgba(31, 90, 146, 0.16)', 'rgba(35, 114, 99, 0.16)'];
    var nTracks = sim.history[0].estimates.length;

    // 1) Draw ±2sigma uncertainty bands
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

    // 2) Draw ground truth dashed trajectories
    for (var tr2 = 0; tr2 < sim.history[0].truths.length; tr2++) {
      ctx.strokeStyle = '#3B3D42';
      ctx.lineWidth = 1.6;
      ctx.setLineDash([5, 4]);
      ctx.beginPath();
      for (var kt = 0; kt < sim.history.length; kt++) {
        var th = sim.history[kt].truths[tr2].theta;
        var xt = xOfT(sim.history[kt].t);
        var yt = yOfDeg(th);
        if (kt === 0) ctx.moveTo(xt, yt);
        else ctx.lineTo(xt, yt);
      }
      ctx.stroke();
      ctx.setLineDash([]);
    }

    // 3) Draw observations (gated dots vs rejected red crosses vs user diamonds)
    for (var ko = 0; ko < sim.history.length; ko++) {
      var hFrame = sim.history[ko];
      var xo = xOfT(hFrame.t);
      for (var jo = 0; jo < hFrame.observations.length; jo++) {
        var obs = hFrame.observations[jo];
        var yo = yOfDeg(obs.z);
        if (obs.isCustom) {
          // User-injected outlier: amber/red diamond + optional red X if rejected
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
          // Rejected outlier: red cross
          ctx.strokeStyle = '#B84A2E';
          ctx.lineWidth = 1.5;
          ctx.beginPath();
          ctx.moveTo(xo - 3.5, yo - 3.5); ctx.lineTo(xo + 3.5, yo + 3.5);
          ctx.moveTo(xo + 3.5, yo - 3.5); ctx.lineTo(xo - 3.5, yo + 3.5);
          ctx.stroke();
        } else {
          // Gated observation dot
          ctx.fillStyle = obs.isClutter ? 'rgba(181, 116, 26, 0.78)' : 'rgba(60, 68, 78, 0.58)';
          ctx.beginPath();
          ctx.arc(xo, yo, obs.isClutter ? 3.2 : 2.6, 0, Math.PI * 2);
          ctx.fill();
        }
      }
    }

    // 4) Draw filtered solid track lines
    var endBadges = [];
    for (var tr3 = 0; tr3 < nTracks; tr3++) {
      ctx.strokeStyle = trackColors[tr3 % 2];
      ctx.lineWidth = 2.4;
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

    // 5) Highlight IDSW markers vividly
    var drawnIdswSlots = {};
    for (var s = 0; s < sim.idswEvents.length; s++) {
      var ev = sim.idswEvents[s];
      var sx = xOfT(ev.t);
      var sy = yOfDeg(ev.theta);
      ctx.fillStyle = '#B84A2E';
      ctx.beginPath();
      ctx.arc(sx, sy, 5.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#FFFFFF';
      ctx.lineWidth = 1.6;
      ctx.stroke();

      var bucket = Math.round(ev.t * 2);
      if (!drawnIdswSlots[bucket]) {
        drawnIdswSlots[bucket] = true;
        var labelY = sy > pad.t + 36 ? sy - 16 : sy + 20;
        var tagText = 'IDSW ' + ev.fromId + '→' + ev.toId;
        ctx.font = '700 10.5px ui-monospace, SFMono-Regular, Menlo, monospace';
        var tw = ctx.measureText(tagText).width + 10;
        var bx = clamp(sx - tw * 0.5, pad.l + 2, pad.l + pw - tw - 2);
        ctx.fillStyle = '#B84A2E';
        ctx.fillRect(bx, labelY - 9, tw, 17);
        ctx.fillStyle = '#FFFFFF';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(tagText, bx + tw * 0.5, labelY);
      }
    }

    // Axis titles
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

    // Return coordinate mapper for click-to-inject outlier
    return {
      pad: pad,
      pw: pw,
      ph: ph,
      tOfX: function (x) { return clamp(((x - pad.l) / pw) * 10.0, 0, 10); },
      degOfY: function (y) { return clamp(90.0 - ((y - pad.t) / ph) * 180.0, -89, 89); }
    };
  }

  function drawMahalanobisEllipse(canvas, sim, probeIdx, tStr) {
    var setup = setupHiDPICanvas(canvas);
    var ctx = setup.ctx, W = setup.w, H = setup.h;
    var pad = { l: 48, r: 14, t: 18, b: 30 };
    var pw = W - pad.l - pad.r;
    var ph = H - pad.t - pad.b;

    var frame = sim.history[clamp(probeIdx, 0, sim.history.length - 1)];
    var gamma = sim.params.gamma;

    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = '#FCFBF8';
    ctx.fillRect(0, 0, W, H);

    // Center view around mean of tracks at this frame
    var cTheta = 0, cVel = 0;
    for (var i = 0; i < frame.preds.length; i++) {
      cTheta += frame.preds[i].xPred[0];
      cVel += frame.preds[i].xPred[1];
    }
    cTheta /= frame.preds.length;
    cVel /= frame.preds.length;

    var spanTheta = 36.0; // +/- 36 deg window
    var spanVel = 36.0;   // +/- 36 deg/s window
    function xOfTh(th) { return pad.l + ((th - (cTheta - spanTheta)) / (2 * spanTheta)) * pw; }
    function yOfVl(vl) { return pad.t + (((cVel + spanVel) - vl) / (2 * spanVel)) * ph; }

    // Grid
    ctx.strokeStyle = '#ECE7DD';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(pad.l, yOfVl(cVel)); ctx.lineTo(pad.l + pw, yOfVl(cVel));
    ctx.moveTo(xOfTh(cTheta), pad.t); ctx.lineTo(xOfTh(cTheta), pad.t + ph);
    ctx.stroke();

    var colors = ['#1F5A92', '#237263'];
    var fills = ['rgba(31, 90, 146, 0.14)', 'rgba(35, 114, 99, 0.14)'];

    // Draw each track's 1D innovation gate band + 2D state covariance ellipse (scaled by sqrt(gamma))
    for (var ti = 0; ti < frame.preds.length; ti++) {
      var pr = frame.preds[ti];
      var th0 = pr.xPred[0];
      var vl0 = pr.xPred[1];
      var P = pr.PPred;

      // 1D Mahalanobis gate strip in angle space [th0 - sqrt(gamma*S), th0 + sqrt(gamma*S)]
      var gL = clamp(xOfTh(th0 - pr.gateHalfWidth), pad.l, pad.l + pw);
      var gR = clamp(xOfTh(th0 + pr.gateHalfWidth), pad.l, pad.l + pw);
      ctx.fillStyle = fills[ti % 2];
      ctx.fillRect(gL, pad.t, Math.max(1, gR - gL), ph);

      // 2x2 eigen-decomposition of P for state covariance ellipse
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

      // Predicted center dot
      ctx.fillStyle = colors[ti % 2];
      ctx.beginPath();
      ctx.arc(clamp(xOfTh(th0), pad.l, pad.l + pw), clamp(yOfVl(vl0), pad.t, pad.t + ph), 3.6, 0, Math.PI * 2);
      ctx.fill();
    }

    // Plot current frame observations as vertical dashed lines (angle-only measurement z)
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

      // Marker at top
      ctx.fillStyle = obs.inGate ? '#237263' : '#B84A2E';
      ctx.beginPath();
      ctx.arc(ox, pad.t + 8, 3.3, 0, Math.PI * 2);
      ctx.fill();
    }

    // Ticks & axis labels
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

    // Pick closest gated observation if present; else use track 0 estimate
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
    var likStd = Math.max(1.8, sim.params.sigmaTheta * 0.72);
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

    // Systematic resampling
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
      // Small roughening jitter so duplicated children remain visually distinct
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

    // Observation vertical marker
    var ox = xOf(snap.obsZ);
    ctx.strokeStyle = '#237263';
    ctx.lineWidth = 1.6;
    ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.moveTo(ox, pad.t);
    ctx.lineTo(ox, pad.t + ph);
    ctx.stroke();
    ctx.setLineDash([]);

    // Parent -> child resampling lineage lines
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

    // Horizontal baselines
    ctx.strokeStyle = '#DDD7CB';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(pad.l, yTopBase); ctx.lineTo(pad.l + pw, yTopBase);
    ctx.moveTo(pad.l, yBotBase); ctx.lineTo(pad.l + pw, yBotBase);
    ctx.stroke();

    // Top row: Before resampling (stems + circles scaled by weight)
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

    // Bottom row: After systematic resampling (uniform weights 1/Np)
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

    // Row captions & Neff badge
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

    // Axis frame & angle ticks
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

    // Angle convention: 0 deg = UP (front), +90 = RIGHT, ±180 = DOWN (seam!)
    function ptAt(deg, radius) {
      var rad = (deg * Math.PI) / 180.0;
      return { x: cx + radius * Math.sin(rad), y: cy - radius * Math.cos(rad) };
    }

    // Outer circle & crosshairs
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

    // Seam cut warning line at ±180° (bottom)
    ctx.strokeStyle = '#B84A2E';
    ctx.lineWidth = 1.6;
    ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx, cy + R + 10);
    ctx.stroke();
    ctx.setLineDash([]);

    // Cardinal labels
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

    // Sample points on circumference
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

      // Arrowhead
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

  // ---------------------------------------------------------------------------
  // Diagnostic Explanation Text
  // ---------------------------------------------------------------------------
  function buildInsightText(sim, isEn) {
    var m = sim.metrics;
    var p = sim.params;
    if (isEn) {
      if (sim.scenario === 'dual_crossing') {
        if (m.idswCount > 0) {
          return 'Crossing IDSW detected (' + m.idswCount + '×): OSPA remains low (' + m.ospaDeg.toFixed(2) + '°) because unlabeled positions stay close to truth, while track-labeled RMSE jumps to ' + m.rmseDeg.toFixed(2) + '°. Try switching GNN → JPDA Soft or tightening σ_θ.';
        }
        return 'No IDSW under current settings (' + p.assocType.toUpperCase() + ' + ' + p.filterType.toUpperCase() + '). Notice how JPDA widens the ±2σ uncertainty band honestly across the crossing zone instead of overconfidently snapping to a single hypothesis.';
      }
      if (sim.scenario === 'dropout_coast') {
        return p.filterType === 'cv'
          ? 'During the 1.5 s silence (t = 4.0–5.5 s), Constant-Velocity coasting drifts past the stopped speaker by inertia; switch to Damped Langevin or IMM to brake smoothly and re-capture cleanly.'
          : 'With ' + p.filterType.toUpperCase() + ', angular velocity damps during the 1.5 s silence while the ±2σ band expands to prepare for reliable re-capture at t = 5.5 s.';
      }
      return 'Mahalanobis gate γ = ' + p.gamma.toFixed(1) + ' rejected ' + m.rejectedClutter + '/' + m.totalClutter + ' reflection/clutter points (' + m.clutterRejectRate.toFixed(0) + '%), with ' + m.rejectedTrueObs + ' true observations missed. Click the plot near or far from the track to test gating in real time.';
    }

    if (sim.scenario === 'dual_crossing') {
      if (m.idswCount > 0) {
        return '已触发交叉身份交换（IDSW ' + m.idswCount + ' 次）：注意无标签 OSPA 仅为 ' + m.ospaDeg.toFixed(2) + '°（集合位置几乎重合），但按原轨道标签核算的 RMSE 跃升至 ' + m.rmseDeg.toFixed(2) + '°——这正是第 9 章强调“OSPA 必须与 IDSW 联用”的经典陷阱。可切换「JPDA 软权重」观察交叉区不确定度带如何诚实展宽并抑制硬跳变。';
      }
      return '当前配置（' + (p.assocType === 'jpda' ? 'JPDA 软权重' : 'GNN 硬指派') + ' + ' + p.filterType.toUpperCase() + '）平稳度过交叉区（IDSW = 0，RMSE = ' + m.rmseDeg.toFixed(2) + '°）。可切回「GNN 硬指派」或略微增大观测噪声 σ_θ 复现经典交叉互换。';
    }
    if (sim.scenario === 'dropout_coast') {
      if (p.filterType === 'cv') {
        return '在 t = 4.0～5.5 s 的 1.5 s 静默无观测区，CV 匀速模型因速度惯性继续向前冲出停步说话人的真实方位（RMSE = ' + m.rmseDeg.toFixed(2) + '°）。切换至「阻尼 Langevin」或「IMM 切换」，可直观看到速度按 e^(-βh) 自然刹停并在 5.5 s 重新开口时稳健重捕获。';
      }
      return '当前「' + (p.filterType === 'imm' ? 'IMM 交互多模型' : '阻尼 Langevin') + '」在 1.5 s 静默期内自动衰减速度惯性，并同步放宽 ±2σ 不确定度门限，在 t = 5.5 s 重新开口时顺利重捕获目标（RMSE = ' + m.rmseDeg.toFixed(2) + '°）。';
    }
    return '马氏门控阈值 γ = ' + p.gamma.toFixed(1) + ' 共拒收杂波与反射野点 ' + m.rejectedClutter + '/' + m.totalClutter + ' 个（拒收率 ' + m.clutterRejectRate.toFixed(0) + '%），真值误拒 ' + m.rejectedTrueObs + ' 次。点击轨迹附近或远离轨迹的画布区域，可实时体验“落入门内拉偏轨迹 vs 落于门外红叉拒收”。';
  }

  // ---------------------------------------------------------------------------
  // Lab Schema & Mount Entry
  // ---------------------------------------------------------------------------
  var LAB_ID = 'tracking';
  var PARAM_SCHEMA = {
    scenario: { type: 'string', default: 'dual_crossing', options: ['single_reflect', 'dual_crossing', 'dropout_coast'] },
    sigmaTheta: { type: 'number', default: 4.5, min: 1.0, max: 15.0 },
    clutterDensity: { type: 'number', default: 0.30, min: 0.0, max: 2.0 },
    gamma: { type: 'number', default: 9.0, min: 1.5, max: 16.0 },
    processNoise: { type: 'number', default: 10.0, min: 2.0, max: 40.0 },
    filterType: { type: 'string', default: 'cv', options: ['cv', 'langevin', 'imm'] },
    assocType: { type: 'string', default: 'gnn', options: ['gnn', 'jpda'] },
    seed: { type: 'number', default: 2026, min: 1, max: 99991, integer: true },
    probeIdx: { type: 'number', default: 50, min: 0, max: NUM_STEPS - 1, integer: true },
    pf: { type: 'boolean', default: false },
    seam: { type: 'boolean', default: false },
    seamCenter: { type: 'number', default: 180, min: -180, max: 180, integer: true }
  };

  function initTrackingLab(rootEl, opts) {
    if (!rootEl) return null;
    injectStyles();

    var UI = global.LabUI || null;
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
      single_reflect: { sigmaTheta: 3.5, clutterDensity: 0.70, gamma: 9.0, processNoise: 14.0, filterType: 'imm', assocType: 'gnn', probeIdx: 20 },
      dual_crossing: { sigmaTheta: 4.5, clutterDensity: 0.30, gamma: 9.0, processNoise: 10.0, filterType: 'cv', assocType: 'gnn', probeIdx: 50 },
      dropout_coast: { sigmaTheta: 3.0, clutterDensity: 0.25, gamma: 9.0, processNoise: 12.0, filterType: 'cv', assocType: 'gnn', probeIdx: 55 }
    };

    var urlSearch = (typeof location !== 'undefined' && location.search)
      ? new URLSearchParams(location.search)
      : null;
    var parsedParams = (UI && typeof UI.readParams === 'function')
      ? UI.readParams(PARAM_SCHEMA)
      : null;

    var initialScenario = options.scenario
      || (parsedParams ? parsedParams.scenario : null)
      || 'dual_crossing';
    if (!presetDefaults[initialScenario]) initialScenario = 'dual_crossing';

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

    // Apply any explicit URL parameter overrides on top of the scenario preset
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
    var lastMapper = null;
    var lastSim = null;

    function qs(sel) { return bodyContainer.querySelector(sel); }
    function qsa(sel) { return bodyContainer.querySelectorAll(sel); }

    function syncUrlAndHeight() {
      if (UI && typeof UI.writeParams === 'function') {
        UI.writeParams(state, PARAM_SCHEMA);
      }
      if (UI && typeof UI.notifyHeight === 'function') {
        UI.notifyHeight(false);
      }
    }

    function syncControlUI() {
      qs('[data-in="sigma"]').value = state.sigmaTheta;
      qs('[data-in="clutter"]').value = state.clutterDensity;
      qs('[data-in="gamma"]').value = state.gamma;
      qs('[data-in="q"]').value = state.processNoise;
      qs('[data-in="probe"]').value = state.probeIdx;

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
      syncControlUI();
      lastSim = runSimulation(state, state.customOutliers);
      var m = lastSim.metrics;

      qs('[data-out="rmse"]').textContent = m.rmseDeg.toFixed(2) + '°';
      qs('[data-out="rmse-sub"]').textContent = state.filterType.toUpperCase() + ' · ' + state.assocType.toUpperCase();
      qs('[data-out="ospa"]').textContent = m.ospaDeg.toFixed(2) + '°';
      qs('[data-out="idsw"]').textContent = String(m.idswCount);
      qs('[data-out="idsw-sub"]').textContent = m.idswCount > 0
        ? (isEn ? 'Identity swapped!' : '发生跨轨身份交换')
        : (isEn ? 'Identity preserved' : '轨迹身份保持连续');
      qs('[data-out="rej"]').textContent = m.totalClutter > 0 ? m.clutterRejectRate.toFixed(0) + '%' : '—';
      qs('[data-out="rej-sub"]').textContent = m.totalClutter > 0
        ? (m.rejectedClutter + '/' + m.totalClutter + ' · ' + tStr.trueMissed + ' ' + m.rejectedTrueObs)
        : tStr.noClutter;

      var idswCard = qs('[data-kpi="idsw"]');
      idswCard.classList.toggle('warn', m.idswCount > 0);
      idswCard.classList.toggle('ok', m.idswCount === 0);

      var rmseCard = qs('[data-kpi="rmse"]');
      rmseCard.classList.toggle('warn', m.rmseDeg > 12.0);
      rmseCard.classList.toggle('ok', m.rmseDeg <= 5.0);

      qs('[data-out="insight"]').textContent = buildInsightText(lastSim, isEn);
      updateProbeOnly();
      if (writeUrl !== false) {
        syncUrlAndHeight();
      } else if (UI && typeof UI.notifyHeight === 'function') {
        UI.notifyHeight(false);
      }
    }

    function mountBody() {
      var presetBtnsHtml = tStr.presets.map(function (pr) {
        return '<button type="button" class="trk-btn" data-preset="' + escHtml(pr.id) + '" aria-pressed="' + (state.scenario === pr.id ? 'true' : 'false') + '">' + escHtml(pr.label) + '</button>';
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
        '  <div class="trk-presets" role="group" aria-label="presets">' + presetBtnsHtml +
        '<button type="button" class="trk-btn" data-action="toggle-pf" aria-pressed="' + (state.pf ? 'true' : 'false') + '">' + escHtml(tStr.btnTogglePf) + '</button>' +
        '<button type="button" class="trk-btn danger" data-action="toggle-seam" aria-pressed="' + (state.seam ? 'true' : 'false') + '">' + escHtml(tStr.btnToggleSeam) + '</button>' +
        '</div>',
        '  <div class="trk-controls">',
        '    <div class="trk-sliders-row">',
        '      <div class="trk-ctrl">',
        '        <div class="trk-ctrl-head"><span>' + escHtml(tStr.sigmaLabel).replace('σ_θ', 'σ<sub>θ</sub>') + '</span><span class="trk-val" data-out="sigma"></span></div>',
        '        <input type="range" data-in="sigma" min="1" max="15" step="0.5" value="' + escHtml(state.sigmaTheta) + '">',
        '      </div>',
        '      <div class="trk-ctrl">',
        '        <div class="trk-ctrl-head"><span>' + escHtml(tStr.clutterLabel) + '</span><span class="trk-val" data-out="clutter"></span></div>',
        '        <input type="range" data-in="clutter" min="0" max="2.0" step="0.05" value="' + escHtml(state.clutterDensity) + '">',
        '      </div>',
        '      <div class="trk-ctrl">',
        '        <div class="trk-ctrl-head"><span>' + escHtml(tStr.gammaLabel) + '</span><span class="trk-val" data-out="gamma"></span></div>',
        '        <input type="range" data-in="gamma" min="1.5" max="16.0" step="0.5" value="' + escHtml(state.gamma) + '">',
        '      </div>',
        '      <div class="trk-ctrl">',
        '        <div class="trk-ctrl-head"><span>' + escHtml(tStr.qLabel) + '</span><span class="trk-val" data-out="q"></span></div>',
        '        <input type="range" data-in="q" min="2" max="40" step="1" value="' + escHtml(state.processNoise) + '">',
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
        '      <div class="trk-toolbar">',
        '        <button type="button" class="trk-btn secondary danger" data-action="clear-outliers">' + escHtml(tStr.btnClearOutliers) + ' (<span data-out="outlier-count">0</span>)</button>',
        '        <button type="button" class="trk-btn secondary" data-action="reseed">' + escHtml(tStr.btnReseed) + '</button>',
        '      </div>',
        '      <div class="trk-legend">',
        '        <span class="trk-leg-item"><span class="trk-swatch" style="border-top:2px dashed #3B3D42;height:0;"></span>' + escHtml(tStr.legTruth) + '</span>',
        '        <span class="trk-leg-item"><span class="trk-swatch" style="background:#1F5A92;"></span>' + escHtml(tStr.legEstA) + '</span>',
        '        <span class="trk-leg-item"><span class="trk-swatch" style="background:#237263;"></span>' + escHtml(tStr.legEstB) + '</span>',
        '        <span class="trk-leg-item"><span class="trk-dot" style="background:rgba(60,68,78,0.65);"></span>' + escHtml(tStr.legObs) + '</span>',
        '        <span class="trk-leg-item"><span style="color:#B84A2E;font-weight:700;">×</span>' + escHtml(tStr.legRej) + '</span>',
        '        <span class="trk-leg-item"><span style="color:#D97706;font-weight:700;">◆</span>' + escHtml(tStr.legCustom) + '</span>',
        '        <span class="trk-leg-item"><span class="trk-dot" style="background:#B84A2E;"></span>' + escHtml(tStr.legIdsw) + '</span>',
        '      </div>',
        '    </div>',
        '    <div class="trk-card">',
        '      <div class="trk-metrics">',
        '        <div class="trk-kpi" data-kpi="rmse"><div class="trk-kpi-label">' + escHtml(tStr.kpiRmse) + '</div><div class="trk-kpi-num" data-out="rmse">—</div><div class="trk-kpi-sub" data-out="rmse-sub"></div></div>',
        '        <div class="trk-kpi" data-kpi="ospa"><div class="trk-kpi-label">' + escHtml(tStr.kpiOspa) + '</div><div class="trk-kpi-num" data-out="ospa">—</div><div class="trk-kpi-sub">' + escHtml(tStr.ospaSub) + '</div></div>',
        '        <div class="trk-kpi" data-kpi="idsw"><div class="trk-kpi-label">' + escHtml(tStr.kpiIdsw) + '</div><div class="trk-kpi-num" data-out="idsw">—</div><div class="trk-kpi-sub" data-out="idsw-sub"></div></div>',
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
        '        <input type="range" data-in="probe" min="0" max="' + (NUM_STEPS - 1) + '" step="1" value="' + escHtml(state.probeIdx) + '">',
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

      // Event Bindings (strictly addEventListener, zero inline onclick)
      qsa('[data-preset]').forEach(function (btn) {
        btn.addEventListener('click', function () {
          var pid = btn.getAttribute('data-preset');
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
          recomputeAndRender(true);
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

      // Click main canvas to inject reflection outlier and jump probe to that frame
      mainCanvas.addEventListener('click', function (ev) {
        if (!lastMapper) return;
        var rect = mainCanvas.getBoundingClientRect();
        var cx = ev.clientX - rect.left;
        var cy = ev.clientY - rect.top;
        if (cx < lastMapper.pad.l || cx > lastMapper.pad.l + lastMapper.pw ||
            cy < lastMapper.pad.t || cy > lastMapper.pad.t + lastMapper.ph) {
          return;
        }
        var tClick = lastMapper.tOfX(cx);
        var degClick = lastMapper.degOfY(cy);
        var frameIdx = clamp(Math.round(tClick / DT), 0, NUM_STEPS - 1);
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
          recomputeAndRender(false);
        },
        onCopyLink: function (btn) {
          UI.copyShareLink(btn, state, PARAM_SCHEMA);
        }
      });
      bodyContainer = shell.body;
    }

    var onResize = function () { updateProbeOnly(); };
    if (typeof global.addEventListener === 'function') {
      global.addEventListener('resize', onResize);
    }

    mountBody();
    recomputeAndRender(false);

    return {
      destroy: function () {
        if (typeof global.removeEventListener === 'function') {
          global.removeEventListener('resize', onResize);
        }
      },
      getState: function () { return Object.assign({}, state); },
      getLastResult: function () { return lastSim; }
    };
  }

  // Auto-mount standalone HTML host (<div id="lab-root" data-lab-id="tracking">)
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

  // Register standard entry and named registry
  global.MaspLabs = global.MaspLabs || {};
  global.MaspLabs.tracking = initTrackingLab;
  global.MaspLabInit = initTrackingLab;

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
      init: initTrackingLab,
      MaspLabInit: initTrackingLab,
      PARAM_SCHEMA: PARAM_SCHEMA,
      runSimulation: runSimulation,
      computeFrameOSPA: computeFrameOSPA,
      escHtml: escHtml
    };
  }
})(typeof window !== 'undefined' ? window : globalThis);
