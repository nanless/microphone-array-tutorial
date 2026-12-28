# 独立题解卷与听感排错速查库（Layer 3）

🌐 **简体中文** ｜ [English](README_EN.md)

本目录为《麦克风阵列信号处理：从入门到工业实践》的**独立题解与排错参考库**，与正文教材（`chapters/`）物理分离。正文各章末尾仅保留完整题干与折叠切入提示，所有 360 道标准习题（`E00-01`～`E17-13`）的完整推导、数值复算与边界讨论均收录于此，便于先独立思考再对照核验。

## 目录结构

| 路径 | 内容说明 |
|---|---|
| [`exercises/ch00.md`](exercises/ch00.md#e00-01) ～ [`exercises/ch17.md`](exercises/ch17.md#e17-01) | 全书 18 个含习题章节的 **360 道标准题解**（每题均附返回正文题干链接、完整步骤、公式与验证命令） |
| [`cheatsheets/symptom_troubleshooting.md`](cheatsheets/symptom_troubleshooting.md) | **听感排错速查卡**：按听感坏现象一键反查物理根因、实听听诊室、纯 NumPy 微玩具、浏览器实验室与对应章节 |
| [`README_EN.md`](README_EN.md) | 对应的英文独立题解与听感排错速查库（统一 `**Solution.**` 规范，与中文版 360 题逐一对齐） |

## 如何使用本题解库

1. **先做后查**：在正文章节（`chapters/`）读完题干后先自行推导或手算；遇阻时展开正文题干下方的思路提示卡片，获取 1 句核心切入点而不剧透最终数值。
2. **核对推导与边界**：通过正文链接直达 `exercises/chXX.md#eXX-YY`，逐行对照公式、量纲与退化极限。
3. **代码复算**：使用仓库根目录的 `.venv/bin/python` 运行题解中给出的复算脚本，例如 `.venv/bin/python -m codes.chapters.ch00.chapter00_exercises`；完整脚本索引与全量校验命令见[练习与音频实验手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。
4. **按听感排错**：调机或实测遇到发闷、回声返啸、双讲吞字、周期变哑、位置跳变等异常时，直接打开[听感排错速查卡](cheatsheets/symptom_troubleshooting.md)按现象反向定位。

## 全书 18 章 360 题索引

| 章节 | 题号范围 | 题数 | 独立题解 | 正文原题 |
|---|---|---:|---|---|
| 第 0 章：数学基础与信号分析预备 | `E00-01`～`E00-16` | 16 | [ch00.md](exercises/ch00.md#e00-01) | [00_math-foundations.md](../chapters/00_math-foundations.md#e00-01) |
| 第 1 章：问题定义 | `E01-01`～`E01-11` | 11 | [ch01.md](exercises/ch01.md#e01-01) | [01_problem-definition.md](../chapters/01_problem-definition.md#e01-01) |
| 第 2 章：基础与信号模型 | `E02-01`～`E02-20` | 20 | [ch02.md](exercises/ch02.md#e02-01) | [02_basics-signal-model.md](../chapters/02_basics-signal-model.md#e02-01) |
| 第 3 章：阵列几何形态 | `E03-01`～`E03-18` | 18 | [ch03.md](exercises/ch03.md#e03-01) | [03_array-geometry.md](../chapters/03_array-geometry.md#e03-01) |
| 第 4 章：声源定位（DOA） | `E04-01`～`E04-24` | 24 | [ch04.md](exercises/ch04.md#e04-01) | [04_doa-estimation.md](../chapters/04_doa-estimation.md#e04-01) |
| 第 5 章：波束形成 | `E05-01`～`E05-20` | 20 | [ch05.md](exercises/ch05.md#e05-01) | [05_beamforming.md](../chapters/05_beamforming.md#e05-01) |
| 第 6 章：声学回声消除（AEC） | `E06-01`～`E06-32` | 32 | [ch06.md](exercises/ch06.md#e06-01) | [06_aec.md](../chapters/06_aec.md#e06-01) |
| 第 7 章：去混响（WPE） | `E07-01`～`E07-21` | 21 | [ch07.md](exercises/ch07.md#e07-01) | [07_wpe-dereverberation.md](../chapters/07_wpe-dereverberation.md#e07-01) |
| 第 8 章：语音分离 | `E08-01`～`E08-27` | 27 | [ch08.md](exercises/ch08.md#e08-01) | [08_speech-separation.md](../chapters/08_speech-separation.md#e08-01) |
| 第 9 章：声源追踪 | `E09-01`～`E09-23` | 23 | [ch09.md](exercises/ch09.md#e09-01) | [09_source-tracking.md](../chapters/09_source-tracking.md#e09-01) |
| 第 10 章：工程实现与产业实践 | `E10-01`～`E10-28` | 28 | [ch10.md](exercises/ch10.md#e10-01) | [10_engineering-practice.md](../chapters/10_engineering-practice.md#e10-01) |
| 第 11 章：总结与选型指南 | `E11-01`～`E11-22` | 22 | [ch11.md](exercises/ch11.md#e11-01) | [11_selection-guide.md](../chapters/11_selection-guide.md#e11-01) |
| 第 12 章：声学成像与噪声源诊断 | `E12-01`～`E12-18` | 18 | [ch12.md](exercises/ch12.md#e12-01) | [12_acoustic-imaging.md](../chapters/12_acoustic-imaging.md#e12-01) |
| 第 13 章：分布式麦克风协同增强 | `E13-01`～`E13-21` | 21 | [ch13.md](exercises/ch13.md#e13-01) | [13_distributed-enhancement.md](../chapters/13_distributed-enhancement.md#e13-01) |
| 第 14 章：空间声场与可穿戴阵列 | `E14-01`～`E14-16` | 16 | [ch14.md](exercises/ch14.md#e14-01) | [14_spatial-wearable-arrays.md](../chapters/14_spatial-wearable-arrays.md#e14-01) |
| 第 15 章：条件目标提取与日志 | `E15-01`～`E15-15` | 15 | [ch15.md](exercises/ch15.md#e15-01) | [15_target-extraction-diarization.md](../chapters/15_target-extraction-diarization.md#e15-01) |
| 第 16 章 · 附录 A：符号与数学基础 | `E16-01`～`E16-15` | 15 | [ch16.md](exercises/ch16.md#e16-01) | [16_appendix-symbols-math.md](../chapters/16_appendix-symbols-math.md#e16-01) |
| 第 17 章 · 附录 B：路径、排错与复现 | `E17-01`～`E17-13` | 13 | [ch17.md](exercises/ch17.md#e17-01) | [17_appendix-guide.md](../chapters/17_appendix-guide.md#e17-01) |
| **合计** | **`E00-01`～`E17-13`** | **360** | 18 份独立题解 | 18 篇正文章节 |
