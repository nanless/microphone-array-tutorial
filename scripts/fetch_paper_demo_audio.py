#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fetch paired real input/output audio from official flagship paper demo pages.

Scrapes live audio URLs directly from 10+ verified academic paper demo pages
(including dynamic JS path extraction for Stream.FM and percent-encoding for
URGENT 2025 paths with spaces), downloads raw audio files alongside
16 kHz PCM16 WAV standardized copies (via ffmpeg), validates acoustic
integrity (non-empty, duration >= 1.0 s, soundfile-readable, non-silent,
non-pure-tone), and writes ``paper_demos_manifest.json`` with full provenance,
exact source URLs, SHA-256 digests, and license/attribution notes.

All downloaded assets live in an external cache directory (default:
``/tmp/masp_real_audio_cache_v3/paper_demos``) so external media never
pollutes the git repository.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request

import numpy as np
import soundfile as sf

DEFAULT_CACHE_DIR = Path("/tmp/masp_real_audio_cache_v3/paper_demos")
DEFAULT_FFMPEG = "/opt/homebrew/bin/ffmpeg"
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
MIN_DURATION_S = 1.0
MAX_PURE_TONE_ENERGY_RATIO = 0.90
MIN_RMS = 1e-5


DEMO_GROUPS: list[dict[str, object]] = [
    {
        "group_id": "01_spatialnet_reverb",
        "clinic_slot": "Ch05 G04-BF",
        "paper_title": "SpatialNet: Extensively Learning Spatial Information for Multichannel Joint Speech Separation, Denoising and Dereverberation",
        "authors_venue": "Changsheng Quan, Xiaofei Li (Westlake University; IEEE/ACM TASLP 2024)",
        "demo_page_url": "https://audio.westlake.edu.cn/Research/SpatialNet.htm",
        "parser_mode": "html_links",
        "sample_id": "Reverb_far_1",
        "sample_description": "Real-recorded far-field REVERB Challenge speech: unprocessed vs WPE vs WPE+BeamformIt vs SpatialNet-small/large.",
        "license_note": "Official academic paper demo audio (Westlake University Audio Lab); for educational/research evaluation with attribution; check original paper/REVERB Challenge terms before redistribution.",
        "attribution": "Changsheng Quan, Xiaofei Li (Audio Lab, Westlake University) — SpatialNet Demo Page",
        "tracks": [
            {
                "key": "input_unproc",
                "role": "input",
                "label": "Unprocessed real far-field REVERB mic",
                "match_suffix": "examples/SpatialNet/Reverb_far_1_unp.wav",
            },
            {
                "key": "baseline_wpe",
                "role": "baseline",
                "label": "WPE dereverberation baseline",
                "match_suffix": "examples/SpatialNet/Reverb_far_1_wpe.wav",
            },
            {
                "key": "baseline_wpe_bfit",
                "role": "baseline",
                "label": "WPE + BeamformIt baseline",
                "match_suffix": "examples/SpatialNet/Reverb_far_1_wpe_bfit.wav",
            },
            {
                "key": "output_spatialnet_small",
                "role": "output",
                "label": "SpatialNet-small output",
                "match_suffix": "examples/SpatialNet/Reverb_far_1_small.wav",
            },
            {
                "key": "output_spatialnet_large",
                "role": "output",
                "label": "SpatialNet-large output",
                "match_suffix": "examples/SpatialNet/Reverb_far_1_large.wav",
            },
        ],
    },
    {
        "group_id": "02_nbss_nbc2",
        "clinic_slot": "Ch05/Ch08 G04-BF",
        "paper_title": "Multi-channel Narrow-band Deep Speech Separation with Full-band Permutation Invariant Training (NBSS / NBC2)",
        "authors_venue": "Changsheng Quan, Xiaofei Li (Westlake University; ICASSP / IEEE/ACM TASLP)",
        "demo_page_url": "https://audio.westlake.edu.cn/Research/nbss.htm",
        "parser_mode": "html_links",
        "sample_id": "NBC2_0_Full",
        "sample_description": "8-channel full-overlap two-speaker mixture vs FaSNet-TAC baseline vs NBC2-large narrow-band separation output.",
        "license_note": "Official academic paper demo audio (Westlake University Audio Lab); for educational/research evaluation with attribution.",
        "attribution": "Changsheng Quan, Xiaofei Li (Audio Lab, Westlake University) — NBSS / NBC2 Demo Page",
        "tracks": [
            {
                "key": "input_mix",
                "role": "input",
                "label": "8-ch full-overlap mixture (ref mic)",
                "match_suffix": "examples/NBC2/0_mix_8_Full.wav",
            },
            {
                "key": "baseline_fasnet_tac",
                "role": "baseline",
                "label": "FaSNet-TAC speaker 1 output",
                "match_suffix": "examples/NBC2/0_spk1_p_2_Full_FaSNet-TAC.wav",
            },
            {
                "key": "output_nbc2_large",
                "role": "output",
                "label": "NBC2-large speaker 1 output",
                "match_suffix": "examples/NBC2/0_spk1_p_2_Full_NBC2-large.wav",
            },
        ],
    },
    {
        "group_id": "03_nkf_aec",
        "clinic_slot": "Ch06 G05-AEC",
        "paper_title": "Low-Complexity Acoustic Echo Cancellation with Neural Kalman Filtering (NKF, 5.3K params)",
        "authors_venue": "Fei Jiang et al. (ICASSP 2023)",
        "demo_page_url": "https://fjiang9.github.io/NKF-AEC/",
        "parser_mode": "html_links",
        "sample_id": "QG4-PpzI-EmU-Qzb-7pSow_doubletalk_with_movement",
        "sample_description": "Real ICASSP 2021 AEC-Challenge blind double-talk with movement (echo path change): mic + far-end lpb vs PNLMS / PFDKF / Meta-AF baselines vs NKF (5.3K) output. Note: official demo page provides classical adaptive-filter baselines (PNLMS/PFDKF/TFDKF) rather than WebRTC/Speex.",
        "license_note": "Official academic paper demo audio (NKF-AEC / AEC-Challenge blind test clips); for educational/research evaluation with attribution.",
        "attribution": "Fei Jiang et al. — NKF-AEC Official Demo Page (ICASSP 2023)",
        "tracks": [
            {
                "key": "input_mic",
                "role": "input",
                "label": "Real AEC-Challenge double-talk with movement mic",
                "match_suffix": "demo/test_wavs/blind_test_set_clean_doubletalk/QG4-PpzI-EmU-Qzb-7pSow_doubletalk_with_movement_mic.wav",
            },
            {
                "key": "input_lpb",
                "role": "reference_farend",
                "label": "Far-end loopback reference (lpb)",
                "match_suffix": "demo/test_wavs/blind_test_set_clean_doubletalk/QG4-PpzI-EmU-Qzb-7pSow_doubletalk_with_movement_lpb.wav",
            },
            {
                "key": "baseline_pnlms",
                "role": "baseline",
                "label": "Classical PNLMS adaptive filter baseline",
                "match_suffix": "demo/PNLMS/blind_test_set_clean_doubletalk/QG4-PpzI-EmU-Qzb-7pSow_doubletalk_with_movement.wav",
            },
            {
                "key": "baseline_pfdkf",
                "role": "baseline",
                "label": "Classical PFDKF Kalman filter baseline",
                "match_suffix": "demo/PFDKF/blind_test_set_clean_doubletalk/QG4-PpzI-EmU-Qzb-7pSow_doubletalk_with_movement.wav",
            },
            {
                "key": "baseline_meta_af",
                "role": "baseline",
                "label": "Meta-AF neural adaptive filter baseline",
                "match_suffix": "demo/Meta-AF/blind_test_set_clean_doubletalk/QG4-PpzI-EmU-Qzb-7pSow_doubletalk_with_movement.wav",
            },
            {
                "key": "output_nkf",
                "role": "output",
                "label": "NKF (5.3K params) output",
                "match_suffix": "demo/NKF/blind_test_set_clean_doubletalk/QG4-PpzI-EmU-Qzb-7pSow_doubletalk_with_movement.wav",
            },
        ],
    },
    {
        "group_id": "04_align_ulcnet",
        "clinic_slot": "Ch06 G05-AEC",
        "paper_title": "Align-ULCNet: Acoustic Echo Cancellation and Noise Reduction with Unaligned Far-End Signals",
        "authors_venue": "fhgainr / Align-ULCNet Authors (ICASSP / Interspeech AEC-Challenge)",
        "demo_page_url": "https://fhgainr.github.io/alignulcnet-aenr/",
        "parser_mode": "html_links",
        "sample_id": "3b096944-fb83-4580-9eda-c903895c3c81_doubletalk",
        "sample_description": "Real AEC-Challenge double-talk clip with nonlinear/large-delay echo: mic + lpb + linear AEC residual (err) vs ULCNet-AENR vs Align-ULCNet output.",
        "license_note": "Official academic paper demo audio (Align-ULCNet demo page); for educational/research evaluation with attribution.",
        "attribution": "Align-ULCNet Authors — Official Demo Page (fhgainr.github.io/alignulcnet-aenr)",
        "tracks": [
            {
                "key": "input_mic",
                "role": "input",
                "label": "Real double-talk microphone signal (mic)",
                "match_suffix": "DT/othersmp3/3b096944-fb83-4580-9eda-c903895c3c81_doubletalk_mic.mp3",
            },
            {
                "key": "input_lpb",
                "role": "reference_farend",
                "label": "Far-end loopback reference (lpb)",
                "match_suffix": "DT/othersmp3/3b096944-fb83-4580-9eda-c903895c3c81_doubletalk_lpb.mp3",
            },
            {
                "key": "baseline_linear_err",
                "role": "baseline",
                "label": "Linear AEC error signal (err)",
                "match_suffix": "DT/othersmp3/3b096944-fb83-4580-9eda-c903895c3c81_doubletalk_err.mp3",
            },
            {
                "key": "baseline_ulcnet",
                "role": "baseline",
                "label": "ULCNet-AENR baseline output",
                "match_suffix": "DT/ULCNet_AENRmp3/3b096944-fb83-4580-9eda-c903895c3c81_doubletalk_aires.mp3",
            },
            {
                "key": "output_align_ulcnet",
                "role": "output",
                "label": "Align-ULCNet output",
                "match_suffix": "DT/Align_ULCNetmp3/3b096944-fb83-4580-9eda-c903895c3c81_doubletalk_aires.mp3",
            },
        ],
    },
    {
        "group_id": "05_storm_sgmse_dereverb",
        "clinic_slot": "Ch07 G06-Dereverb",
        "paper_title": "StoRM: A Diffusion-Based Stochastic Regeneration Model for Speech Enhancement and Dereverberation (with SGMSE+ comparison)",
        "authors_venue": "Jean-Marie Lemercier, Julius Richter, Simon Welker, Timo Gerkmann (SP-UHH; IEEE/ACM TASLP 2023)",
        "demo_page_url": "https://uhh.de/inf-sp-storm",
        "parser_mode": "html_links",
        "sample_id": "440c020a203090",
        "sample_description": "Head-to-head dereverberation comparison on the same reverberant utterance: input vs predictive NCSN++ vs SGMSE+ diffusion vs StoRM stochastic regeneration vs clean reference.",
        "license_note": "Official academic paper demo audio (Signal Processing Group, Universität Hamburg); for educational/research evaluation with attribution.",
        "attribution": "Jean-Marie Lemercier, Julius Richter, Simon Welker, Timo Gerkmann (SP-UHH) — StoRM Official Demo Page",
        "tracks": [
            {
                "key": "input_reverb",
                "role": "input",
                "label": "Reverberant input speech",
                "match_suffix": "storm/derevdezipped/noisy/440c020a203090.mp3",
            },
            {
                "key": "baseline_ncsn",
                "role": "baseline",
                "label": "Predictive NCSN++ baseline",
                "match_suffix": "storm/derevdezipped/ncsn/440c020a203090.mp3",
            },
            {
                "key": "output_sgmse_plus",
                "role": "output",
                "label": "SGMSE+ score-based diffusion output",
                "match_suffix": "storm/derevdezipped/sgmse/440c020a203090.mp3",
            },
            {
                "key": "output_storm",
                "role": "output",
                "label": "StoRM stochastic regeneration output",
                "match_suffix": "storm/derevdezipped/storm/440c020a203090.mp3",
            },
            {
                "key": "ref_clean",
                "role": "reference_clean",
                "label": "Clean target speech",
                "match_suffix": "storm/derevdezipped/clean/440c020a203090.mp3",
            },
        ],
    },
    {
        "group_id": "06_sgmse_plus_page",
        "clinic_slot": "Ch07 G06-Dereverb",
        "paper_title": "Speech Enhancement and Dereverberation with Diffusion-Based Generative Models (SGMSE+)",
        "authors_venue": "Julius Richter, Simon Welker, Jean-Marie Lemercier, Bunlong Lay, Timo Gerkmann (SP-UHH; IEEE/ACM TASLP 2023)",
        "demo_page_url": "https://uhh.de/inf-sp-sgmse",
        "parser_mode": "html_links",
        "sample_id": "440c020k635",
        "sample_description": "Official SGMSE+ demo page dereverberation pair: reverberant input vs SGMSE+ enhanced vs clean reference.",
        "license_note": "Official academic paper demo audio (Signal Processing Group, Universität Hamburg); for educational/research evaluation with attribution.",
        "attribution": "Julius Richter, Simon Welker, Jean-Marie Lemercier, Bunlong Lay, Timo Gerkmann (SP-UHH) — SGMSE+ Official Demo Page",
        "tracks": [
            {
                "key": "input_reverb",
                "role": "input",
                "label": "Reverberant input speech",
                "match_suffix": "sgmse/dereverberation/reverb/440c020k635.mp3",
            },
            {
                "key": "output_sgmse_plus",
                "role": "output",
                "label": "SGMSE+ dereverberated output",
                "match_suffix": "sgmse/dereverberation/enhanced/440c020k635.mp3",
            },
            {
                "key": "ref_clean",
                "role": "reference_clean",
                "label": "Clean target speech",
                "match_suffix": "sgmse/dereverberation/clean/440c020k635.mp3",
            },
        ],
    },
    {
        "group_id": "07_streamfm_causal",
        "clinic_slot": "Ch07 G06-Dereverb",
        "paper_title": "Stream.FM: Real-Time Streamable Generative Speech Restoration with Flow Matching",
        "authors_venue": "Simon Welker, Bunlong Lay, M. Hillemann, Tal Peer, Timo Gerkmann (SP-UHH; IEEE TASLPRO 2026)",
        "demo_page_url": "https://sp-uhh.github.io/streamfm_examples/",
        "parser_mode": "streamfm_js",
        "sample_id": "1_p102_84",
        "sample_description": "Causal streamable flow-matching dereverberation (EARS-Reverb p102_84, JS-resolved): reverberant input vs Stream.FM (1-step / 5-step Euler) vs offline SGMSE+ 48 kHz baseline vs clean reference.",
        "license_note": "Official academic paper demo audio (Signal Processing Group, Universität Hamburg); for educational/research evaluation with attribution.",
        "attribution": "Simon Welker, Bunlong Lay, M. Hillemann, Tal Peer, Timo Gerkmann (SP-UHH) — Stream.FM Official Demo Page",
        "tracks": [
            {
                "key": "input_reverberant",
                "role": "input",
                "label": "Reverberant input (EARS-Reverb p102_84)",
                "match_suffix": "assets/audios/1_p102_84_reverberant.wav",
            },
            {
                "key": "output_streamfm_5xeuler",
                "role": "output",
                "label": "Causal Stream.FM (5x Euler) output",
                "match_suffix": "assets/audios/1_p102_84_stream_fm_5xeuler.wav",
            },
            {
                "key": "output_streamfm_1xeuler",
                "role": "output",
                "label": "Causal Stream.FM (1x Euler) output",
                "match_suffix": "assets/audios/1_p102_84_stream_fm_1xeuler.wav",
            },
            {
                "key": "baseline_sgmse_48k",
                "role": "baseline",
                "label": "Offline SGMSE+ (48 kHz) baseline",
                "match_suffix": "assets/audios/1_p102_84_sgmse_48_khz.wav",
            },
            {
                "key": "ref_clean",
                "role": "reference_clean",
                "label": "Clean target speech",
                "match_suffix": "assets/audios/1_p102_84_clean.wav",
            },
        ],
    },
    {
        "group_id": "08_arraydps_sep",
        "clinic_slot": "Ch08 G07-Sep",
        "paper_title": "ArrayDPS: Unsupervised Blind Speech Separation with a Diffusion Prior on Microphone Arrays",
        "authors_venue": "ArrayDPS Authors (IEEE/ACM TASLP / ICASSP)",
        "demo_page_url": "https://arraydps.github.io/ArrayDPSDemo/",
        "parser_mode": "html_links",
        "sample_id": "1015_446c0415_442c040c",
        "sample_description": "3-channel SMS-WSJ two-speaker separation: mixture vs classical AuxIVA baseline vs unsupervised ArrayDPS diffusion-prior separation vs clean speakers.",
        "license_note": "Official academic paper demo audio (ArrayDPS Demo Page); for educational/research evaluation with attribution.",
        "attribution": "ArrayDPS Authors — Official Demo Page (arraydps.github.io/ArrayDPSDemo)",
        "tracks": [
            {
                "key": "input_mixture",
                "role": "input",
                "label": "3-ch SMS-WSJ two-speaker mixture (ref mic)",
                "match_suffix": "demo_results/mixture/smswsj/1015_446c0415_442c040c.wav",
            },
            {
                "key": "baseline_iva_s1",
                "role": "baseline",
                "label": "Classical IVA baseline (speaker 1)",
                "match_suffix": "demo_results/IVA/3ch_smswsj/1015_446c0415_442c040c/s1.wav",
            },
            {
                "key": "baseline_iva_s2",
                "role": "baseline",
                "label": "Classical IVA baseline (speaker 2)",
                "match_suffix": "demo_results/IVA/3ch_smswsj/1015_446c0415_442c040c/s2.wav",
            },
            {
                "key": "output_arraydps_s1",
                "role": "output",
                "label": "ArrayDPS output (speaker 1, trial 0)",
                "match_suffix": "demo_results/arraydps/3ch_smswsj/1015_446c0415_442c040c/trial_0/s1.wav",
            },
            {
                "key": "output_arraydps_s2",
                "role": "output",
                "label": "ArrayDPS output (speaker 2, trial 0)",
                "match_suffix": "demo_results/arraydps/3ch_smswsj/1015_446c0415_442c040c/trial_0/s2.wav",
            },
            {
                "key": "ref_clean_s1",
                "role": "reference_clean",
                "label": "Clean reference (speaker 1)",
                "match_suffix": "demo_results/clean/smswsj/1015_446c0415_442c040c/s1.wav",
            },
            {
                "key": "ref_clean_s2",
                "role": "reference_clean",
                "label": "Clean reference (speaker 2)",
                "match_suffix": "demo_results/clean/smswsj/1015_446c0415_442c040c/s2.wav",
            },
        ],
    },
    {
        "group_id": "09_uni_arraydps_sep",
        "clinic_slot": "Ch08 G07-Sep",
        "paper_title": "Uni-ArrayDPS: Unified Generative Refinement for Multichannel Speech Enhancement and Separation",
        "authors_venue": "Uni-ArrayDPS Authors (IEEE/ACM TASLP)",
        "demo_page_url": "https://xzwy.github.io/Uni-ArrayDPS/",
        "parser_mode": "html_links",
        "sample_id": "taslp_sep_sample_0000",
        "sample_description": "Multichannel two-speaker separation refinement: mixture vs discriminative SpatialNet baseline vs Uni-ArrayDPS diffusion-refined outputs vs clean targets.",
        "license_note": "Official academic paper demo audio (Uni-ArrayDPS Demo Page); for educational/research evaluation with attribution.",
        "attribution": "Uni-ArrayDPS Authors — Official Demo Page (xzwy.github.io/Uni-ArrayDPS)",
        "tracks": [
            {
                "key": "input_mixture",
                "role": "input",
                "label": "Multichannel two-speaker mixture (ch0)",
                "match_suffix": "taslp_samples/separation/noisy/sample_0000_ch0.wav",
            },
            {
                "key": "baseline_spatialnet_s1",
                "role": "baseline",
                "label": "SpatialNet separation baseline (src1)",
                "match_suffix": "taslp_samples/separation/spatialnet/sample_0000_ch0.wav",
            },
            {
                "key": "baseline_spatialnet_s2",
                "role": "baseline",
                "label": "SpatialNet separation baseline (src2)",
                "match_suffix": "taslp_samples/separation/spatialnet/sample_0000_ch1.wav",
            },
            {
                "key": "output_uni_arraydps_s1",
                "role": "output",
                "label": "Uni-ArrayDPS refined output (src1)",
                "match_suffix": "taslp_samples/separation/spatialnet_refined_1/sample_0000_ch0.wav",
            },
            {
                "key": "output_uni_arraydps_s2",
                "role": "output",
                "label": "Uni-ArrayDPS refined output (src2)",
                "match_suffix": "taslp_samples/separation/spatialnet_refined_1/sample_0000_ch1.wav",
            },
            {
                "key": "ref_clean_s1",
                "role": "reference_clean",
                "label": "Clean target (src1)",
                "match_suffix": "taslp_samples/separation/clean/sample_0000_ch0.wav",
            },
            {
                "key": "ref_clean_s2",
                "role": "reference_clean",
                "label": "Clean target (src2)",
                "match_suffix": "taslp_samples/separation/clean/sample_0000_ch1.wav",
            },
        ],
    },
    {
        "group_id": "10_flowsep_audiosep",
        "clinic_slot": "Ch15/16 G12-CondTSE",
        "paper_title": "FlowSep: Language-Queried Sound Separation with Rectified Flow Matching (with AudioSep comparison)",
        "authors_venue": "Yi Yuan, Xubo Liu, Haohe Liu, Mark D. Plumbley, Wenwu Wang (Audio-AGI / University of Surrey; ICASSP 2025)",
        "demo_page_url": "https://audio-agi.github.io/FlowSep_demo/",
        "parser_mode": "html_links",
        "sample_id": "681591_1435070-hq-m-710644_15314137-hq",
        "sample_description": "Text-queried sound extraction (query: 'with the sound of the car horn, the car is speeding by'): mixture vs AudioSep baseline vs FlowSep rectified-flow output vs ground truth.",
        "license_note": "Official academic paper demo audio (Audio-AGI FlowSep Demo Page); for educational/research evaluation with attribution.",
        "attribution": "Audio-AGI / University of Surrey — FlowSep & AudioSep Official Demo Page",
        "tracks": [
            {
                "key": "input_mixture",
                "role": "input",
                "label": "Two-source audio mixture",
                "match_suffix": "demos/mix/681591_1435070-hq-m-710644_15314137-hq.wav",
            },
            {
                "key": "output_audiosep",
                "role": "baseline",
                "label": "AudioSep text-queried output",
                "match_suffix": "demos/AudioSep/681591_1435070-hq-m-710644_15314137-hq.wav",
            },
            {
                "key": "output_flowsep",
                "role": "output",
                "label": "FlowSep rectified-flow output",
                "match_suffix": "demos/FlowSep/681591_1435070-hq-m-710644_15314137-hq.wav",
            },
            {
                "key": "ref_ground_truth",
                "role": "reference_clean",
                "label": "Target ground-truth source",
                "match_suffix": "demos/ground_truth/681591_1435070-hq-m-710644_15314137-hq.wav",
            },
        ],
    },
    {
        "group_id": "11_eben_bone_inear",
        "clinic_slot": "Ch14/15 G11-Wearable",
        "paper_title": "EBEN: Extreme Bandwidth Extension Network Applied to Speech Signals Captured with Noise-Resilient Body-Conduction Microphones",
        "authors_venue": "Julien Hauret, Thomas Joubaud, Véronique Zimpfer, Éric Bavu (Cnam-LMSSC / ISL; IEEE/ACM TASLP 2023)",
        "demo_page_url": "https://jhauret.github.io/eben/",
        "parser_mode": "html_links",
        "sample_id": "008_and_85dB_real",
        "sample_description": "Body-conduction / in-ear microphone bandwidth extension: sample 008 (in-ear input vs EBEN offline & streaming enhanced vs air reference) plus real 85 dB ambient-noise in-ear vs air reference capture.",
        "license_note": "Official academic paper demo audio (Cnam-LMSSC / ISL EBEN Demo Page); for educational/research evaluation with attribution.",
        "attribution": "Julien Hauret, Thomas Joubaud, Véronique Zimpfer, Éric Bavu (Cnam-LMSSC / ISL) — EBEN Official Demo Page",
        "tracks": [
            {
                "key": "input_bone_inear",
                "role": "input",
                "label": "In-ear / body-conduction input (sample 008)",
                "match_suffix": "audios/008_inear.wav",
            },
            {
                "key": "output_eben",
                "role": "output",
                "label": "EBEN enhanced output (sample 008)",
                "match_suffix": "audios/008_eben.wav",
            },
            {
                "key": "output_eben_streaming",
                "role": "output",
                "label": "EBEN streaming causal output (sample 008)",
                "match_suffix": "audios/008_streaming.wav",
            },
            {
                "key": "ref_air",
                "role": "reference_clean",
                "label": "Air-conduction reference mic (sample 008)",
                "match_suffix": "audios/008_ref.wav",
            },
            {
                "key": "real_85db_inear",
                "role": "real_demo_input",
                "label": "Real 85 dB noise recording — in-ear mic",
                "match_suffix": "audios/inear_85dB.wav",
            },
            {
                "key": "real_85db_air_ref",
                "role": "real_demo_reference",
                "label": "Real 85 dB noise recording — external air mic",
                "match_suffix": "audios/ref_85dB.wav",
            },
        ],
    },
    {
        "group_id": "12_urgent25_distortions",
        "clinic_slot": "Ch10 G09-RobustSE",
        "paper_title": "INTERSPEECH 2025 URGENT Speech Enhancement Challenge Demo",
        "authors_venue": "Kohei Saijo, Wangyou Zhang et al. (URGENT 2025 Challenge Organizers)",
        "demo_page_url": "https://kohei0209.github.io/urgent25-demo/",
        "parser_mode": "html_links",
        "sample_id": "fileid_8",
        "sample_description": "Multi-distortion speech enhancement (additive noise SNR 6.1 dB + clipping + bandwidth limitation + MP3 codec): noisy input vs discriminative T1 vs hybrid T2 vs generative T13 vs clean reference.",
        "license_note": "Official INTERSPEECH 2025 URGENT Challenge demo audio; for educational/research evaluation with attribution.",
        "attribution": "URGENT 2025 Challenge Organizers (kohei0209.github.io/urgent25-demo)",
        "tracks": [
            {
                "key": "input_noisy",
                "role": "input",
                "label": "Degraded speech (noise 6.1 dB + clipping + BWE + MP3)",
                "match_suffix": "examples/fileid_8/audios_wav/T22 (noisy).wav",
            },
            {
                "key": "output_t1_discriminative",
                "role": "output",
                "label": "T1 discriminative system output",
                "match_suffix": "examples/fileid_8/audios_wav/T1 (discriminative).wav",
            },
            {
                "key": "output_t2_hybrid",
                "role": "output",
                "label": "T2 hybrid discriminative-generative output",
                "match_suffix": "examples/fileid_8/audios_wav/T2 (hybrid).wav",
            },
            {
                "key": "output_t13_generative",
                "role": "output",
                "label": "T13 generative system output",
                "match_suffix": "examples/fileid_8/audios_wav/T13 (generative).wav",
            },
            {
                "key": "ref_clean",
                "role": "reference_clean",
                "label": "Clean reference speech",
                "match_suffix": "examples/fileid_8/audios_wav/clean.wav",
            },
        ],
    },
    {
        "group_id": "13_ftjnf_mcnet_chime4",
        "clinic_slot": "Ch05/Ch14 G04-SpatialFilter",
        "paper_title": "FT-JNF & McNet: Multichannel Spatial Filtering on Real CHiME-4 Bus Noise",
        "authors_venue": "Kristina Tesch, Timo Gerkmann (FT-JNF, IEEE/ACM TASLP 2023); Yabo Yang, Changsheng Quan, Xiaofei Li (McNet, ICASSP 2023)",
        "demo_page_url": "https://audio.westlake.edu.cn/Research/McNet.htm",
        "parser_mode": "html_links",
        "sample_id": "F05_440C0202_BUS",
        "sample_description": "Multichannel CHiME-4 bus-noise spatial filtering pair: 6-ch noisy input vs FT-JNF offline vs FT-JNF online vs Oracle MVDR vs McNet online vs clean reference. (Official FT-JNF page uhh.de/inf-sp-jnf-demo hosts YouTube videos only; Sound Bubbles page soundbubble.cs.washington.edu hosts MP4 videos only; WestlakeU McNet demo provides direct paired FT-JNF WAV outputs.)",
        "license_note": "Official academic paper demo audio (Westlake University Audio Lab McNet Demo Page with FT-JNF comparison tracks); for educational/research evaluation with attribution.",
        "attribution": "Audio Lab, Westlake University (McNet Demo Page) & Kristina Tesch / Timo Gerkmann (FT-JNF baseline)",
        "tracks": [
            {
                "key": "input_noisy",
                "role": "input",
                "label": "6-ch CHiME-4 bus-noise input",
                "match_suffix": "examples/McNet/noisy/F05_440C0202_BUS.wav",
            },
            {
                "key": "output_ftjnf_offline",
                "role": "output",
                "label": "FT-JNF offline spatial filter output",
                "match_suffix": "examples/McNet/FTJNF_offline/F05_440C0202_BUS.wav",
            },
            {
                "key": "output_ftjnf_online",
                "role": "output",
                "label": "FT-JNF online causal spatial filter output",
                "match_suffix": "examples/McNet/FTJNF_online/F05_440C0202_BUS.wav",
            },
            {
                "key": "baseline_oracle_mvdr",
                "role": "baseline",
                "label": "Oracle MVDR beamformer baseline",
                "match_suffix": "examples/McNet/oracle_mvdr/F05_440C0202_BUS.wav",
            },
            {
                "key": "output_mcnet_online",
                "role": "output",
                "label": "McNet online multichannel output",
                "match_suffix": "examples/McNet/proposed_online/F05_440C0202_BUS.wav",
            },
            {
                "key": "ref_clean",
                "role": "reference_clean",
                "label": "Clean target speech",
                "match_suffix": "examples/McNet/clean/F05_440C0202_BUS.wav",
            },
        ],
    },
]

AUXILIARY_PAGE_CHECKS: list[dict[str, str]] = [
    {
        "id": "ftjnf_official_uhh",
        "name": "FT-JNF Official Demo (SP-UHH)",
        "url": "http://uhh.de/inf-sp-jnf-demo",
    },
    {
        "id": "sound_bubbles_uw",
        "name": "Sound Bubbles Official Demo (UW)",
        "url": "https://soundbubble.cs.washington.edu/",
    },
]


def _encode_url_path(url: str) -> str:
    """Percent-encode spaces and unsafe path chars while preserving valid URI parts."""
    parts = urllib.parse.urlsplit(url)
    # First unquote to avoid double-encoding, then re-quote safely
    clean_path = urllib.parse.quote(urllib.parse.unquote(parts.path), safe="/:@!$&'()*+,;=-._~")
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, clean_path, parts.query, parts.fragment))


def _http_get(url: str, *, timeout: int = 45, retries: int = 3) -> tuple[str, bytes]:
    encoded_url = _encode_url_path(url)
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(encoded_url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.geturl(), resp.read()
        except Exception as exc:
            last_err = exc
            if attempt < retries:
                print(f"[retry {attempt}/{retries}] {encoded_url}: {exc}", flush=True)
    assert last_err is not None
    raise last_err


def _extract_audio_urls_from_page(final_url: str, html: str, parser_mode: str) -> list[str]:
    """Parse live demo page HTML/JS and return resolved absolute audio URLs."""
    raw_rels: list[str] = []
    if parser_mode == "html_links":
        raw_rels.extend(
            re.findall(r"""(?:src|href)\s*=\s*['"]([^'"]+\.(?:wav|mp3|flac|ogg|m4a))['"]""", html, re.I)
        )
        if not raw_rels:
            raw_rels.extend(
                re.findall(r"""['"]([^'"\n<>]+\.(?:wav|mp3|flac))['"]""", html, re.I)
            )
    elif parser_mode == "streamfm_js":
        # Stream.FM builds paths via: "assets/audios/<idx>_" + selectedAudio + "_" + variant + ".wav"
        select_options: dict[str, list[str]] = {}
        for m in re.finditer(r"""<select[^>]*id=['"]audioSelect(\d+)['"][^>]*>(.*?)</select>""", html, re.S):
            idx = m.group(1)
            select_options[idx] = re.findall(r"""<option[^>]*value=['"]([^'"]+)['"]""", m.group(2))
        for m in re.finditer(r"""let\s+variants(\d+)\s*=\s*(\[[^\]]+\])""", html):
            idx = m.group(1)
            variants = re.findall(r"""['"]([^'"]+)['"]""", m.group(2))
            for sample in select_options.get(idx, []):
                for variant in variants:
                    raw_rels.append(f"assets/audios/{idx}_{sample}_{variant}.wav")
    else:
        raise ValueError(f"Unsupported parser_mode: {parser_mode}")

    resolved: list[str] = []
    seen: set[str] = set()
    for rel in raw_rels:
        abs_url = _encode_url_path(urllib.parse.urljoin(final_url, rel.strip()))
        if abs_url not in seen:
            seen.add(abs_url)
            resolved.append(abs_url)
    return resolved


def _match_track_url(discovered_urls: list[str], match_suffix: str) -> str:
    """Match a target track suffix against live scraped URLs (handling %20 encoding)."""
    norm_suffix = urllib.parse.unquote(match_suffix).lstrip("./")
    for u in discovered_urls:
        unquoted = urllib.parse.unquote(u)
        if unquoted.endswith(norm_suffix):
            return u
    raise RuntimeError(
        f"Expected audio suffix {match_suffix!r} was not found among {len(discovered_urls)} "
        f"live scraped audio URLs (sample: {discovered_urls[:3]})"
    )


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _transcode_to_wav16k(ffmpeg_bin: str, raw_path: Path, wav16k_path: Path) -> None:
    wav16k_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = wav16k_path.with_suffix(".tmp.wav")
    cmd = [
        ffmpeg_bin,
        "-y",
        "-v",
        "error",
        "-i",
        str(raw_path),
        "-ar",
        "16000",
        "-c:a",
        "pcm_s16le",
        str(tmp_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        if tmp_path.exists():
            tmp_path.unlink()
        raise RuntimeError(f"ffmpeg failed for {raw_path}: {proc.stderr.strip()}")
    os.replace(tmp_path, wav16k_path)


def _analyze_wav16k(path: Path) -> dict[str, object]:
    """Validate audio readability, PCM16 16 kHz format, duration >= 1 s, and non-pure-tone."""
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"Missing or empty WAV file: {path}")
    info = sf.info(str(path))
    if int(info.samplerate) != 16000:
        raise ValueError(f"Expected 16000 Hz sample rate in {path}, got {info.samplerate}")
    if info.subtype != "PCM_16":
        raise ValueError(f"Expected PCM_16 subtype in {path}, got {info.subtype}")
    duration_s = float(info.duration)
    if duration_s < MIN_DURATION_S:
        raise ValueError(f"Audio too short ({duration_s:.3f} s < {MIN_DURATION_S} s): {path}")

    data, sr = sf.read(str(path), dtype="float64", always_2d=True)
    if not np.all(np.isfinite(data)):
        raise ValueError(f"Non-finite samples detected in {path}")
    mono = data.mean(axis=1)
    rms = float(np.sqrt(np.mean(mono * mono)))
    peak = float(np.max(np.abs(mono)))
    if rms < MIN_RMS:
        raise ValueError(f"Near-silent audio (RMS={rms:.2e}) in {path}")

    # Pure-tone guard: verify energy is not concentrated in a single narrowband sinusoid
    x = mono - float(np.mean(mono))
    n = min(len(x), sr * 8)
    win = np.hanning(n)
    spec = np.abs(np.fft.rfft(x[:n] * win)) ** 2
    freqs = np.fft.rfftfreq(n, d=1.0 / sr)
    # Exclude DC (< 20 Hz)
    valid = freqs >= 20.0
    spec_v = spec[valid]
    freqs_v = freqs[valid]
    total_energy = float(np.sum(spec_v)) + 1e-30
    peak_idx = int(np.argmax(spec_v))
    peak_freq = float(freqs_v[peak_idx])
    tone_band = np.abs(freqs_v - peak_freq) <= 15.0
    top_tone_ratio = float(np.sum(spec_v[tone_band]) / total_energy)
    if top_tone_ratio >= MAX_PURE_TONE_ENERGY_RATIO:
        raise ValueError(
            f"Audio appears to be a pure tone (peak={peak_freq:.1f} Hz, "
            f"energy_ratio={top_tone_ratio:.3f} >= {MAX_PURE_TONE_ENERGY_RATIO}): {path}"
        )

    return {
        "sample_rate": int(sr),
        "channels": int(info.channels),
        "frames": int(info.frames),
        "subtype": str(info.subtype),
        "duration_s": round(duration_s, 4),
        "rms": round(rms, 6),
        "peak": round(peak, 6),
        "peak_freq_hz": round(peak_freq, 1),
        "top_tone_energy_ratio": round(top_tone_ratio, 4),
        "non_pure_tone": True,
    }


def _inspect_auxiliary_pages() -> list[dict[str, object]]:
    results: list[dict[str, object]] = []
    for item in AUXILIARY_PAGE_CHECKS:
        rec: dict[str, object] = {
            "id": item["id"],
            "name": item["name"],
            "requested_url": item["url"],
        }
        try:
            final_url, raw = _http_get(item["url"], timeout=25, retries=2)
            html = raw.decode("utf-8", errors="replace")
            audio_links = sorted(
                set(re.findall(r"""(?:src|href)\s*=\s*['"]([^'"]+\.(?:wav|mp3|flac|ogg|m4a))['"]""", html, re.I))
            )
            video_links = sorted(
                set(re.findall(r"""(?:src|href)\s*=\s*['"]([^'"]+\.(?:mp4|webm))['"]""", html, re.I))
            )
            youtube_refs = sorted(
                set(re.findall(r"""https?://(?:www\.)?(?:youtube\.com|youtu\.be)/[^'"\s<>]+""", html, re.I))
            )
            rec.update(
                {
                    "http_ok": True,
                    "final_url": final_url,
                    "direct_audio_count": len(audio_links),
                    "direct_video_count": len(video_links),
                    "youtube_embed_count": len(youtube_refs),
                    "sample_videos": video_links[:6],
                    "note": (
                        "No direct standalone WAV/MP3 <audio> links found on page; "
                        f"hosts {len(video_links)} MP4/WebM and {len(youtube_refs)} YouTube embeds."
                    ),
                }
            )
        except Exception as exc:
            rec.update({"http_ok": False, "error": str(exc)})
        results.append(rec)
    return results


def _probe_raw_info(raw_path: Path) -> dict[str, object]:
    """Read raw audio container metadata via soundfile (fallback to ffprobe-free info if mp3)."""
    try:
        info = sf.info(str(raw_path))
        return {
            "raw_format": str(info.format),
            "raw_subtype": str(info.subtype),
            "raw_sample_rate": int(info.samplerate),
            "raw_channels": int(info.channels),
            "raw_duration_s": round(float(info.duration), 4),
        }
    except Exception:
        return {
            "raw_format": raw_path.suffix.lstrip(".").upper(),
            "raw_subtype": "UNKNOWN",
            "raw_sample_rate": None,
            "raw_channels": None,
            "raw_duration_s": None,
        }


def fetch_all(
    cache_dir: Path,
    *,
    ffmpeg_bin: str = DEFAULT_FFMPEG,
    check_only: bool = False,
    force: bool = False,
) -> dict[str, object]:
    manifest_path = cache_dir / "paper_demos_manifest.json"

    if check_only:
        if not manifest_path.is_file():
            raise FileNotFoundError(f"Missing manifest: {manifest_path}")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        groups_by_id = {g["group_id"]: g for g in manifest.get("groups", [])}
        verified_tracks = 0
        for gspec in DEMO_GROUPS:
            gid = str(gspec["group_id"])
            if gid not in groups_by_id:
                raise KeyError(f"Missing group in manifest: {gid}")
            grec = groups_by_id[gid]
            tracks_by_key = {t["key"]: t for t in grec.get("tracks", [])}
            for tspec in gspec["tracks"]:  # type: ignore[index]
                tkey = str(tspec["key"])
                if tkey not in tracks_by_key:
                    raise KeyError(f"Missing track {gid}/{tkey} in manifest")
                trec = tracks_by_key[tkey]
                raw_path = cache_dir / str(trec["raw_relpath"])
                wav_path = cache_dir / str(trec["wav16k_relpath"])
                if not raw_path.is_file() or raw_path.stat().st_size == 0:
                    raise FileNotFoundError(f"Missing or empty raw file: {raw_path}")
                if not wav_path.is_file() or wav_path.stat().st_size == 0:
                    raise FileNotFoundError(f"Missing or empty wav16k file: {wav_path}")
                if _sha256_file(raw_path) != trec["raw_sha256"]:
                    raise ValueError(f"RAW SHA-256 mismatch for {raw_path}")
                if _sha256_file(wav_path) != trec["wav16k_sha256"]:
                    raise ValueError(f"WAV16K SHA-256 mismatch for {wav_path}")
                _analyze_wav16k(wav_path)
                verified_tracks += 1
        if verified_tracks != int(manifest.get("total_tracks", -1)):
            raise ValueError(
                f"Track count mismatch: verified {verified_tracks}, manifest says {manifest.get('total_tracks')}"
            )
        return manifest

    if not Path(ffmpeg_bin).is_file():
        fallback = shutil.which("ffmpeg")
        if not fallback:
            raise FileNotFoundError(f"ffmpeg not found at {ffmpeg_bin} or in PATH")
        ffmpeg_bin = fallback

    cache_dir.mkdir(parents=True, exist_ok=True)

    # Phase 1: Scrape live demo pages concurrently
    def _scrape_group(gspec: dict[str, object]) -> tuple[str, str, list[str]]:
        gid = str(gspec["group_id"])
        page_url = str(gspec["demo_page_url"])
        final_url, raw_html = _http_get(page_url, timeout=35)
        html = raw_html.decode("utf-8", errors="replace")
        urls = _extract_audio_urls_from_page(final_url, html, str(gspec["parser_mode"]))
        return gid, final_url, urls

    print(f"[scrape] Scraping {len(DEMO_GROUPS)} official paper demo pages...", flush=True)
    scraped: dict[str, tuple[str, list[str]]] = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        for gid, final_url, urls in ex.map(_scrape_group, DEMO_GROUPS):
            scraped[gid] = (final_url, urls)
            print(f"  [ok] {gid}: {len(urls)} live audio URLs discovered on {final_url}", flush=True)

    # Also check auxiliary video-only pages (FT-JNF official UHH page & Sound Bubbles UW page)
    aux_checks = _inspect_auxiliary_pages()
    for a in aux_checks:
        print(
            f"  [aux] {a['id']}: http_ok={a.get('http_ok')} "
            f"audio={a.get('direct_audio_count', 0)} video={a.get('direct_video_count', 0)} "
            f"yt={a.get('youtube_embed_count', 0)}",
            flush=True,
        )

    # Phase 2: Resolve exact paired URLs and download + transcode
    download_jobs: list[tuple[dict[str, object], dict[str, object], str, Path, Path]] = []
    for gspec in DEMO_GROUPS:
        gid = str(gspec["group_id"])
        _, urls = scraped[gid]
        for tspec in gspec["tracks"]:  # type: ignore[index]
            source_url = _match_track_url(urls, str(tspec["match_suffix"]))
            ext = Path(urllib.parse.urlsplit(source_url).path).suffix.lower() or ".wav"
            raw_path = cache_dir / "raw" / gid / f"{tspec['key']}{ext}"
            wav_path = cache_dir / "wav16k" / gid / f"{tspec['key']}.wav"
            download_jobs.append((gspec, tspec, source_url, raw_path, wav_path))

    def _fetch_and_prepare(
        job: tuple[dict[str, object], dict[str, object], str, Path, Path]
    ) -> tuple[str, str, dict[str, object]]:
        gspec, tspec, source_url, raw_path, wav_path = job
        gid = str(gspec["group_id"])
        tkey = str(tspec["key"])
        raw_path.parent.mkdir(parents=True, exist_ok=True)
        wav_path.parent.mkdir(parents=True, exist_ok=True)

        if force or not raw_path.is_file() or raw_path.stat().st_size == 0:
            final_audio_url, data = _http_get(source_url, timeout=60)
            if len(data) == 0:
                raise RuntimeError(f"Downloaded 0 bytes from {source_url}")
            tmp_raw = raw_path.with_suffix(raw_path.suffix + ".tmp")
            tmp_raw.write_bytes(data)
            os.replace(tmp_raw, raw_path)
            status = "downloaded"
        else:
            final_audio_url = source_url
            status = "cached"

        if force or not wav_path.is_file() or wav_path.stat().st_size == 0:
            _transcode_to_wav16k(ffmpeg_bin, raw_path, wav_path)

        raw_info = _probe_raw_info(raw_path)
        wav_stats = _analyze_wav16k(wav_path)
        rec: dict[str, object] = {
            "key": tkey,
            "role": tspec["role"],
            "label": tspec["label"],
            "source_url": source_url,
            "resolved_audio_url": final_audio_url,
            "fetch_status": status,
            "raw_relpath": str(raw_path.relative_to(cache_dir)),
            "raw_bytes": int(raw_path.stat().st_size),
            "raw_sha256": _sha256_file(raw_path),
            **raw_info,
            "wav16k_relpath": str(wav_path.relative_to(cache_dir)),
            "wav16k_bytes": int(wav_path.stat().st_size),
            "wav16k_sha256": _sha256_file(wav_path),
            "wav16k_sample_rate": wav_stats["sample_rate"],
            "wav16k_channels": wav_stats["channels"],
            "wav16k_frames": wav_stats["frames"],
            "wav16k_subtype": wav_stats["subtype"],
            "duration_s": wav_stats["duration_s"],
            "rms": wav_stats["rms"],
            "peak": wav_stats["peak"],
            "peak_freq_hz": wav_stats["peak_freq_hz"],
            "top_tone_energy_ratio": wav_stats["top_tone_energy_ratio"],
            "non_pure_tone": wav_stats["non_pure_tone"],
        }
        return gid, tkey, rec

    print(f"[fetch] Downloading & standardizing {len(download_jobs)} paired audio tracks...", flush=True)
    track_results: dict[tuple[str, str], dict[str, object]] = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        for gid, tkey, rec in ex.map(_fetch_and_prepare, download_jobs):
            track_results[(gid, tkey)] = rec
            print(
                f"  [{rec['fetch_status']}] {gid}/{tkey}: "
                f"{rec['duration_s']}s | raw={rec['raw_sample_rate']}Hz/{rec['raw_channels']}ch "
                f"({rec['raw_bytes']} B) -> wav16k={rec['wav16k_bytes']} B",
                flush=True,
            )

    # Assemble deterministic manifest
    groups_out: list[dict[str, object]] = []
    total_raw_bytes = 0
    total_wav16k_bytes = 0
    total_tracks = 0
    for gspec in DEMO_GROUPS:
        gid = str(gspec["group_id"])
        final_page_url, urls = scraped[gid]
        tracks_out: list[dict[str, object]] = []
        for tspec in gspec["tracks"]:  # type: ignore[index]
            trec = track_results[(gid, str(tspec["key"]))]
            tracks_out.append(trec)
            total_raw_bytes += int(trec["raw_bytes"])
            total_wav16k_bytes += int(trec["wav16k_bytes"])
            total_tracks += 1
        groups_out.append(
            {
                "group_id": gid,
                "clinic_slot": gspec["clinic_slot"],
                "paper_title": gspec["paper_title"],
                "authors_venue": gspec["authors_venue"],
                "demo_page_url": gspec["demo_page_url"],
                "resolved_demo_page_url": final_page_url,
                "live_page_audio_count": len(urls),
                "sample_id": gspec["sample_id"],
                "sample_description": gspec["sample_description"],
                "license_note": gspec["license_note"],
                "attribution": gspec["attribution"],
                "track_count": len(tracks_out),
                "tracks": tracks_out,
            }
        )

    manifest: dict[str, object] = {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "cache_dir": str(cache_dir),
        "ffmpeg_bin": ffmpeg_bin,
        "group_count": len(groups_out),
        "total_tracks": total_tracks,
        "total_raw_bytes": total_raw_bytes,
        "total_wav16k_bytes": total_wav16k_bytes,
        "total_bytes": total_raw_bytes + total_wav16k_bytes,
        "auxiliary_page_checks": aux_checks,
        "groups": groups_out,
    }

    tmp_m = manifest_path.with_suffix(".json.tmp")
    tmp_m.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp_m, manifest_path)
    print(
        f"[done] Saved {len(groups_out)} demo groups ({total_tracks} paired tracks; "
        f"raw={total_raw_bytes / 1048576:.2f} MiB, wav16k={total_wav16k_bytes / 1048576:.2f} MiB) "
        f"and manifest to {manifest_path}",
        flush=True,
    )
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=DEFAULT_CACHE_DIR,
        help=f"External output cache directory (default: {DEFAULT_CACHE_DIR})",
    )
    parser.add_argument(
        "--ffmpeg",
        type=str,
        default=DEFAULT_FFMPEG,
        help=f"Path to ffmpeg binary (default: {DEFAULT_FFMPEG})",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Offline idempotent check of manifest, SHA-256 digests, duration >= 1.0s, PCM16 16kHz, and non-pure-tone.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-download and re-transcode all files even if already cached.",
    )
    args = parser.parse_args(argv)
    manifest = fetch_all(
        args.cache_dir,
        ffmpeg_bin=args.ffmpeg,
        check_only=args.check,
        force=args.force,
    )
    if args.check:
        print(
            f"[ok] Verified {manifest['group_count']} groups / {manifest['total_tracks']} paired tracks "
            f"in {args.cache_dir} (all SHA-256, 16kHz PCM16, duration>=1.0s, non-pure-tone PASS)"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
