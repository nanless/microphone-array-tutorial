🌐 [简体中文](../deep-dives/README.md) ｜ **English**

> **Layer 2 Advanced Deep-Dives & Math Toolbox Index** | [Layer 4 Living Ecosystem Yearbook](../ecosystem/README_EN.md)

---

# Advanced Deep Dives & Mathematical Toolbox (`deep-dives_en/`)

This directory hosts **Layer 2** of *Microphone Array Signal Processing*: unified mathematical quick-reference cards, complete long-form derivations, advanced adaptive filter families, and multi-target statistical tracking theory. Main chapters keep a focused pedagogical flow, while this directory preserves every complete proof, counterexample, and engineering variant for on-demand lookup.

## Handbook Directory

| Handbook | Main Chapters | Scope and Usage |
|---|---|---|
| [Unified Mathematical Toolbox (`math-toolbox.md`)](math-toolbox.md) | Ch.01–Ch.15 | Chapter lookup table plus 18 four-stage cards (intuition, canonical equations, minimal hand check, collapsible proof) covering complex spectral theorem, Cholesky, SVD/TLS, Woodbury/Schur, Khatri–Rao, Wirtinger/LCMV/Frost, CRLB, Kalman Joseph, $\mathrm{SO}(3)$/SLERP, Bézout/polyphase, SOCP/SDP/MM, IS-NMF/Hungarian, and rigid-sphere harmonics |
| [Advanced AEC & PBFDKF (`aec-advanced-filters.md`)](aec-advanced-filters.md) | Ch.06 (requires Ch.09 Kalman) | Overlap-save adjoint projection proof, subband adaptive filtering (SAF), IPNLMS, APA, RLS, full four-step PBFDKF derivation and closed-form convergence bounds, WebRTC AEC3 main/shadow switching criteria vs SpeexDSP, and complex gradient derivations for NKF-AEC and Align-ULCNet |
| [Coarrays, Wideband/Sparse DOA, CRLB & Robust BF (`doa-bf-advanced.md`)](doa-bf-advanced.md) | Ch.03, Ch.04, Ch.05 | Nested/coprime difference coarrays, CSSM/RSS/WAVES/TOPS focusing, direct-path screens, SBL/FRIDA/ANM, neural SELD (including DCASE 2026 SAID), narrowband ULA and wideband Knapp–Carter CRLB, Cox KKT/SOCP/RCB/FIB, plus complete proofs of FBSS Vandermonde full rank and eigen-domain $O(M)$ WNG bisection strict monotonicity with RCB secular equivalence |
| [Advanced Dereverberation, Separation & Tracking (`separation-tracking-advanced.md`)](separation-tracking-advanced.md) | Ch.07, Ch.08, Ch.09 | MINT/CR inverse filtering and complex online RLS-WPE, MNMF/FastMNMF/TRINICON/OverIVA, cACGMM matrix perturbation, Itô SDE OU discretization, UKF fourth-order moments, GM-PHD/LMB/OSPA/GOSPA, Singer maneuvering model, one-step OOSM retrodiction with process noise, FISST PGFL update, and AuxIVA-IP/MDP plus FastMNMF2 BCD convergence theorems |

## Conventions

- **Unified Symbol Charter (`N1–N10`)**: All manuals enforce the global notation baseline (1-based sensors, noise $v_m[n]$, STFT $[k,\ell]$, Hadamard $\odot$, Khatri–Rao $\diamond$, Kronecker $\otimes$, absolute loading $\varepsilon_{\mathrm{dl}}$, relative loading $\alpha_{\mathrm{dl}}$, and steering error radius $\delta_{\mathrm{err}}$).
- **Explicit Prerequisites**: Section 6 (PBFDKF) of [Advanced AEC](aec-advanced-filters.md) explicitly builds on the Chapter 9 Kalman state-space framework and [Math Card M-11](math-toolbox.md#card-m11).
- **Separation from Layer 4**: Time-sensitive challenge calendars, commercial DSP/NPU part numbers, nine-terminal USD BOM ranges, 2026 standards, and open-source library trackers live in the [Layer 4 Living Ecosystem Yearbook](../ecosystem/frontiers_EN.md).
