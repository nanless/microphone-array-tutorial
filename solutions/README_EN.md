# Standalone Solutions Volume & Audio Troubleshooting Library (Layer 3)

🌐 [简体中文](README.md) ｜ **English**

This library houses the standalone exercise solutions and symptom-based troubleshooting reference for *Microphone Array Signal Processing: From Fundamentals to Industrial Practice*. Main textbook chapters under `chapters_en/` keep problem statements and collapsible starting hints, while full derivations, numerical checks, and failure-boundary notes for all **360 canonical exercises (`E00-01`–`E17-13`)** live here so readers can think before checking full answers.

## Directory Layout

| Path | Contents |
|---|---|
| [`../solutions_en/exercises/ch00.md`](../solutions_en/exercises/ch00.md#e00-01) – [`../solutions_en/exercises/ch17.md`](../solutions_en/exercises/ch17.md#e17-01) | Complete solutions for all **360 exercises** across 18 chapters (uniform `**Solution.**` headings, back-links to problem statements, and verification commands) |
| [`../solutions_en/cheatsheets/symptom_troubleshooting.md`](../solutions_en/cheatsheets/symptom_troubleshooting.md) | **Audio Symptom Troubleshooting Cheatsheet**: reverse-lookup table from audible failures to physical root causes, clinic audio groups, micro-toys, browser labs, and textbook sections |
| [`exercises/ch00.md`](exercises/ch00.md#e00-01) – [`exercises/ch17.md`](exercises/ch17.md#e17-01) | Paired Simplified Chinese solutions covering the exact same 360 canonical exercise IDs |

## How to Use This Library

1. **Attempt before revealing**: Read the problem statement in `chapters_en/` and work through the algebra first. Open the inline hint box below the prompt if you need a non-spoiler starting point.
2. **Verify derivations and limits**: Follow the link to `solutions_en/exercises/chXX.md#eXX-YY` to check intermediate steps, dimensions, and limiting regimes.
3. **Recompute numerically**: Run the Python modules referenced in each chapter solution from the repository root (for example, `.venv/bin/python -m codes.chapters.ch00.chapter00_exercises`). See the [Exercises and Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md) for the complete runner index and batch verification commands.
4. **Diagnose by ear**: When lab or hardware recordings sound muffled, echoic, hollow, noisy, or unstable, open the [Audio Symptom Troubleshooting Cheatsheet](../solutions_en/cheatsheets/symptom_troubleshooting.md) to trace the root cause immediately.

## Index of All 18 Chapters (360 Exercises)

| Chapter | Exercise Range | Count | Standalone Solutions | Textbook Problems |
|---|---|---:|---|---|
| Chapter 0: Mathematical Foundations | `E00-01`–`E00-16` | 16 | [ch00.md](../solutions_en/exercises/ch00.md#e00-01) | [00_math-foundations.md](../chapters_en/00_math-foundations.md#e00-01) |
| Chapter 1: Problem Definition | `E01-01`–`E01-11` | 11 | [ch01.md](../solutions_en/exercises/ch01.md#e01-01) | [01_problem-definition.md](../chapters_en/01_problem-definition.md#e01-01) |
| Chapter 2: Basics & Signal Model | `E02-01`–`E02-20` | 20 | [ch02.md](../solutions_en/exercises/ch02.md#e02-01) | [02_basics-signal-model.md](../chapters_en/02_basics-signal-model.md#e02-01) |
| Chapter 3: Array Geometries | `E03-01`–`E03-18` | 18 | [ch03.md](../solutions_en/exercises/ch03.md#e03-01) | [03_array-geometry.md](../chapters_en/03_array-geometry.md#e03-01) |
| Chapter 4: Sound Source Localization (DOA) | `E04-01`–`E04-24` | 24 | [ch04.md](../solutions_en/exercises/ch04.md#e04-01) | [04_doa-estimation.md](../chapters_en/04_doa-estimation.md#e04-01) |
| Chapter 5: Beamforming | `E05-01`–`E05-20` | 20 | [ch05.md](../solutions_en/exercises/ch05.md#e05-01) | [05_beamforming.md](../chapters_en/05_beamforming.md#e05-01) |
| Chapter 6: Acoustic Echo Cancellation (AEC) | `E06-01`–`E06-32` | 32 | [ch06.md](../solutions_en/exercises/ch06.md#e06-01) | [06_aec.md](../chapters_en/06_aec.md#e06-01) |
| Chapter 7: Dereverberation (WPE) | `E07-01`–`E07-21` | 21 | [ch07.md](../solutions_en/exercises/ch07.md#e07-01) | [07_wpe-dereverberation.md](../chapters_en/07_wpe-dereverberation.md#e07-01) |
| Chapter 8: Speech Separation | `E08-01`–`E08-27` | 27 | [ch08.md](../solutions_en/exercises/ch08.md#e08-01) | [08_speech-separation.md](../chapters_en/08_speech-separation.md#e08-01) |
| Chapter 9: Source Tracking | `E09-01`–`E09-23` | 23 | [ch09.md](../solutions_en/exercises/ch09.md#e09-01) | [09_source-tracking.md](../chapters_en/09_source-tracking.md#e09-01) |
| Chapter 10: Engineering Practice | `E10-01`–`E10-28` | 28 | [ch10.md](../solutions_en/exercises/ch10.md#e10-01) | [10_engineering-practice.md](../chapters_en/10_engineering-practice.md#e10-01) |
| Chapter 11: Summary & Selection Guide | `E11-01`–`E11-22` | 22 | [ch11.md](../solutions_en/exercises/ch11.md#e11-01) | [11_selection-guide.md](../chapters_en/11_selection-guide.md#e11-01) |
| Chapter 12: Acoustic Imaging | `E12-01`–`E12-18` | 18 | [ch12.md](../solutions_en/exercises/ch12.md#e12-01) | [12_acoustic-imaging.md](../chapters_en/12_acoustic-imaging.md#e12-01) |
| Chapter 13: Distributed Enhancement | `E13-01`–`E13-21` | 21 | [ch13.md](../solutions_en/exercises/ch13.md#e13-01) | [13_distributed-enhancement.md](../chapters_en/13_distributed-enhancement.md#e13-01) |
| Chapter 14: Spatial & Wearable Arrays | `E14-01`–`E14-16` | 16 | [ch14.md](../solutions_en/exercises/ch14.md#e14-01) | [14_spatial-wearable-arrays.md](../chapters_en/14_spatial-wearable-arrays.md#e14-01) |
| Chapter 15: Conditional TSE & Diarization | `E15-01`–`E15-15` | 15 | [ch15.md](../solutions_en/exercises/ch15.md#e15-01) | [15_target-extraction-diarization.md](../chapters_en/15_target-extraction-diarization.md#e15-01) |
| Chapter 16 · Appendix A: Symbols & Math | `E16-01`–`E16-15` | 15 | [ch16.md](../solutions_en/exercises/ch16.md#e16-01) | [16_appendix-symbols-math.md](../chapters_en/16_appendix-symbols-math.md#e16-01) |
| Chapter 17 · Appendix B: Roadmap & Guide | `E17-01`–`E17-13` | 13 | [ch17.md](../solutions_en/exercises/ch17.md#e17-01) | [17_appendix-guide.md](../chapters_en/17_appendix-guide.md#e17-01) |
| **Total** | **`E00-01`–`E17-13`** | **360** | 18 solution files | 18 chapter files |
