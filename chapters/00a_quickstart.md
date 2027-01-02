🌐 **简体中文** ｜ [English](../chapters_en/00a_quickstart.md)

> 入门前哨 · 前篇：[全书导读](00_overview.md) ｜ 后篇：[第 1 章 问题定义与双耳启示](01_problem-definition.md) ｜ [核心数学热身（第 0 章）](00_math-foundations.md)

---

## 入门前哨：15 分钟两麦动手营

读完[全书导读](00_overview.md)后，最快的入门方式是先亲耳听见真实多麦录音的对齐前后差异，再用十几行代码亲手复现一次。本篇不重复[第 1 章](01_problem-definition.md)的硅麦器件链、完整分贝体系与双耳物理，而是集中用 15 分钟带你完成三件实操：

1. **真实多麦听诊**：对比 LOCATA Task 1 DICIT 真实 4 麦物理录音 **G01**（附波形与语谱图），并在 7 个离线真实音频交互实验室里切换真实多麦场景。
2. **两麦直觉速算**：用“$3.4\ \mathrm{cm} \approx 100\ \mu\mathrm{s}$”物理尺子与四行整数账弄懂亚采样对齐和 `+3.01 dB` 独立噪声减半。
3. **真实录音终端实跑**：只靠 `numpy` 跑通 15 行代码、`toy01 --mode real` 真实录音破坏实验与 GCC-PHAT 自动测角对齐。

---

### 1. 先听为快：LOCATA 4 麦物理实录 G01 与 7 个离线真实音频实验室

#### 真实物理 4 麦听诊（听诊室 G01 · LOCATA Task 1 DICIT 实录）

请先调低耳机音量。下面三段 16 kHz、3.23 秒音轨取自零 Oracle 真实音频听诊室 **G01**，源自真实房间 LOCATA Task 1 DICIT 阵列 4 通道物理录音，三段共用同一导出增益 `22.39`，采用 ODC-By-1.0 许可、零合成且零真值先验；完整校验指标见[实测指标清单](../assets/real_audio_clinic_v3/MANIFEST.json)与[数据溯源说明](../assets/real_audio_clinic_v3/NOTICE.txt)：

| 试听顺序与音频文件（G01 · LOCATA Task 1 真实 4 麦） | RMS / 峰值（dBFS） | 2～6 kHz 相对参考麦 1（mic0） | 实测听感与盲算法结果 |
|---|---:|---:|---|
| 1. [单麦原始物理直录 `g01_single_mic.wav`](../assets/real_audio_clinic_v3/audio/g01_single_mic.wav) | `-15.77 / -1.00` | `0.00 dB`（基准） | DICIT 参考通道单麦原录，保留真实直达声、房间混响与环境底噪（SRMR 清晰度 `13.85 dB`） |
| 2. [未对齐 4 麦直接相加 `g01_unaligned_4mic.wav`](../assets/real_audio_clinic_v3/audio/g01_unaligned_4mic.wav) | `-17.87 / -3.67` | **`-3.69 dB`** | 未做时延补偿直接相加 4 路物理麦，斜入射人声在 2～6 kHz 发生梳状相消，齿音明显发闷 |
| 3. [盲 GCC-PHAT 对齐 4 麦相加 `g01_aligned_4mic.wav`](../assets/real_audio_clinic_v3/audio/g01_aligned_4mic.wav) | `-17.56 / -2.32` | **`-1.20 dB`** | 仅凭观测盲估延迟 **`[0.0, 13.19, 26.86, 32.92]` 采样**并经 31 抽头加窗 Sinc 对齐，高频相对未对齐净挽回 `+2.49 dB` |

对照下方三张同步导出的波形与语谱图，盯住 `2～6 kHz` 高频亮纹的变化：未对齐相加后高频暗了一截（`-3.69 dB`），盲 GCC-PHAT 亚采样对齐后齿音谐波立刻重新浮现（恢复至 `-1.20 dB`）：

![G01 单麦原始物理直录（DICIT 参考通道）波形与语谱图](../assets/real_audio_clinic_v3/plots/g01_single_mic.webp)

![G01 未对齐 4 麦直接相加（高频梳状发闷，2–6 kHz -3.69 dB）波形与语谱图](../assets/real_audio_clinic_v3/plots/g01_unaligned_4mic.webp)

![G01 盲 GCC-PHAT 对齐 4 麦相加（延迟 0.0/13.19/26.86/32.92 采样，2–6 kHz 恢复至 -1.20 dB）波形与语谱图](../assets/real_audio_clinic_v3/plots/g01_aligned_4mic.webp)

**一步打开离线浏览器实验室切换真实 4 麦录音**：全书配套 **7 个离线真实音频交互实验室**（23 条场景、27 段 16 kHz 真实多麦 WAV 与旗舰论文官方 Demo，操作见[实验室说明](../assets/readme/lab/README.md)）。在仓库根目录启动本地 HTTP `206` 预览服务后，打开 `array-lab.html`，既可对比经典四麦几何高频抵消（`1000 / 3000 / 5000 Hz`）与 `250 Hz` 低音穿漏（残留约 `82.1%` 功率），也可直接把输入源切到内置真实 4 麦物理录音（`LOCATA Task 1`、`RealMAN` 车载或 `DEMAND` 会议室/车舱）拖动指向角听效果：

```bash
.venv/bin/python scripts/serve_site.py --open
# 启动后在浏览器打开 http://127.0.0.1:8000/assets/readme/lab/array-lab.html
```

| 浏览器交互实验室 | 在线直达与本地文件 | 真实多麦录音与核心体验（对应章节） |
|---|---|---|
| 四麦波束形成实验室 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html) ｜ [`array-lab.html`](../assets/readme/lab/array-lab.html) | LOCATA/RealMAN/DEMAND 4 麦真录对齐、低频边界与栅瓣（[第 1、3、5 章](05_beamforming.md)） |
| DOA 声源定位沙盒 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html) ｜ [`doa-lab.html`](../assets/readme/lab/doa-lab.html) | LOCATA/STARSS23/RealMAN 空间谱、相干坍缩与空间混叠（[第 4 章](04_doa-estimation.md)） |
| 声学回声消除实验室 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/aec-lab.html) ｜ [`aec-lab.html`](../assets/readme/lab/aec-lab.html) | AEC-Challenge 真机双讲与 NKF-AEC Demo、双讲冻结与循环混叠（[第 6 章](06_aec.md)） |
| WPE 盲去混响实验室 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/wpe-lab.html) ｜ [`wpe-lab.html`](../assets/readme/lab/wpe-lab.html) | SLR28 实测 RIR 与 StoRM/SGMSE+ Demo、保护间隔 $\Delta$ 边界（[第 7 章](07_wpe-dereverberation.md)） |
| 盲源语音分离实验室 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/separation-lab.html) ｜ [`separation-lab.html`](../assets/readme/lab/separation-lab.html) | LOCATA/STARSS23 重叠与 ArrayDPS Demo、峰度解混与排列修复（[第 8 章](08_speech-separation.md)） |
| 多目标声源追踪沙盒 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html) ｜ [`tracking-lab.html`](../assets/readme/lab/tracking-lab.html) | LOCATA Task 3/4/5 行走交叉与机器人转头、粒子重采样与圆周均值（[第 9 章](09_source-tracking.md)） |
| 端到端语音前端管线 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html) ｜ [`pipeline-lab.html`](../assets/readme/lab/pipeline-lab.html) | LibriWASN 异步手机 SRO、Vibravox 气骨导、真实 RTF 与通透梳状（[第 10、14 章](10_engineering-practice.md)） |

**基础对照/兼容轨道**：如需对照受控信噪比下的 4 麦普通话男声对比（16 kHz、同组共增益，[兼容数据说明](../assets/real_audio_clinic/NOTICE.txt)），可补充试听 [单麦原始混合 `g01_single_mic.wav`](../assets/real_audio_clinic/audio/g01_single_mic.wav)（`+2.50 dB`）→ [未对齐 4 麦相加 `g01_unaligned_4mic.wav`](../assets/real_audio_clinic/audio/g01_unaligned_4mic.wav)（2～6 kHz `-12.58 dB`）→ [对齐 4 麦相加 `g01_aligned_4mic.wav`](../assets/real_audio_clinic/audio/g01_aligned_4mic.wav)（`+7.32 dB`）；以及 48 kHz **LOCATA 15 麦双人实录**（[数据说明](../assets/readme/cases/locata/NOTICE.txt) · [`levels.svg`](../assets/readme/cases/locata/levels.svg)）：[单麦 `before.wav`](../assets/readme/cases/locata/before.wav) → [延迟求和 `after.wav`](../assets/readme/cases/locata/after.wav)（压低 `8.96 dB`）→ [加载 MVDR `mvdr.wav`](../assets/readme/cases/locata/mvdr.wav)（压低 `16.38 dB`）→ [MVDR+后滤波 `focus.wav`](../assets/readme/cases/locata/focus.wav)（压低 `21.90 dB`）。

---

### 2. 两麦对齐的尺子心算与整数账直觉

听完真实 4 麦录音后，用图 183 三格漫画看清“先对齐再平均”为什么既能保住齿音、又能压低底噪（窄屏可[打开图 183 原图](../figures/fig183_two_mic_align_comic.png)）：

![图183：两麦延迟对齐降噪三步漫画——对齐人声、抵消噪声](../figures/fig183_two_mic_align_comic.png)

第 ① 格中两路波峰错开 `0.25 ms`（4 个采样点），直接相加会削弱高频人声；第 ② 格把晚到的麦 2 往前拉齐 `0.25 ms`，两路人声波峰锁齐，但各自独立的随机底噪仍互相错乱；第 ③ 格取平均后人声完整保留，独立噪声能量减半，信噪比提升约 `+3 dB`。

#### 一把物理尺子：`3.4 cm ≈ 100 μs` 对比单采样间隔 `62.5 μs`

室温下声速约 $c = 343\ \mathrm{m/s}$，换算成厘米与微秒就是工程上最好记的口算尺：

$$
3.4\ \mathrm{cm} \approx 100\ \mu\mathrm{s}.
$$

在常见 $16\ \mathrm{kHz}$ 录音下，相邻两个采样点相隔 $1/16000 = 62.5\ \mu\mathrm{s}$。拿两麦相距 $d = 4\ \mathrm{cm}$、来波 $\theta = +30^\circ$ 心算：声音先到右麦 $M_2$，多走 $d\sin 30^\circ = 2.0\ \mathrm{cm}$ 才到左麦 $M_1$，对应时差 $\tau_{12} = 0.02/343 \approx 58.31\ \mu\mathrm{s}$——**还不到 1 个采样点！** 所以真实系统（如刚才 G01 估出的 `[0.0, 13.19, 26.86, 32.92]` 采样）不能只靠整数平移数组，而要用频域相移或加窗 Sinc 插值完成**小数采样点对齐**。

#### 四行整数账：为什么独立噪声平均后能量减半（`+3.01 dB`）

设对齐后两麦人声幅度均为 `+2`，各自叠加独立噪声（等概率取 `+2` 或 `-2`，单麦噪声能量为 `4`）。取平均 $y = (\text{麦1} + \text{麦2}) / 2$：

- **同相人声**：$(2+2)/2 = 2$，能量稳守 $2^2 = 4$（无损）；
- **独立噪声四等概率组合**：`(+2,+2)` 与 `(-2,-2)` 平均后能量为 `4`，`(+2,-2)` 与 `(-2,+2)` 平均后恰好抵消为 `0`，四项均值 $(4+4+0+0)/4 = 2$，正好砍半。

目标不变、噪声减半，信噪比翻倍为 $G_{\mathrm{DSB}} = 10\log_{10}(2) \approx +3.01\ \mathrm{dB}$；若两麦噪声同相相关（只出现同号组合）则增益归零，若人声时差写反则反被抵消。完整多麦分贝与功率推导留到[第 1 章](01_problem-definition.md)与[第 0 章 §0.1](00_math-foundations.md#sec-0-1)。图 127 把“几何时差 → GCC-PHAT 搜峰 → 宽带对齐增益”三步合成一张总览（窄屏可[打开图 127 原图](../figures/fig127_two_mic_quickstart_intuition.png)）：

![图127：两麦平面波到达时差、GCC-PHAT 搜峰与延迟求和降噪](../figures/fig127_two_mic_quickstart_intuition.png)

- **左图 `(a)`**：$d = 4\ \mathrm{cm}$ 两麦在 $+30^\circ$ 下的额外路程 $2.0\ \mathrm{cm}$ 与时差 $+58.3\ \mu\mathrm{s}$。
- **右上 `(b)`**：GCC-PHAT（蓝实线）白化幅值后在 `+58.6 μs` 处收出尖锐细峰，远胜普通互相关（灰虚线）。
- **右下 `(c)`**：单麦输入 `6.02 dB`，未对齐平均仅得 `6.32 dB`，对齐平均（DSB）升至 `9.04 dB`（净增 `+3.02 dB`，贴合 `+3.01 dB` 理论线）。

---

### 3. 零负担上手：仅需 `numpy` 跑通 15 行代码与 `toy01` 真实录音实跑

本篇终端实操仅依赖 Python 3 与 `numpy`（可直接运行全书 18 个纯 NumPy 微玩具）：

```bash
python3 -m pip install numpy
```

#### 第一步：15 行自包含微代码复现亚采样对齐

直接粘贴到 `python3` 运行，复现 `58.31 μs` 小数采样平移与 `+3 dB` 增益：

```python
import numpy as np

rng = np.random.default_rng(7)
fs, c, d, theta = 16000, 343.0, 0.04, np.deg2rad(30.0)
tau = d * np.sin(theta) / c                          # 理论时差 +58.31 us
s = rng.standard_normal(32000)                       # 2 秒宽带目标信号
f = np.fft.rfftfreq(len(s), 1.0 / fs)
shift = lambda x, dt: np.fft.irfft(np.fft.rfft(x) * np.exp(-2j * np.pi * f * dt), n=len(x))
v1, v2 = 0.5 * rng.standard_normal(len(s)), 0.5 * rng.standard_normal(len(s))  # 单麦约 6 dB
x1, x2 = shift(s, tau) + v1, s + v2                  # 麦 1 晚到 tau，麦 2 先到
y = 0.5 * (shift(x1, -tau) + x2)                     # 麦 1 回拨 -tau 对齐再平均
snr = lambda sig, noi: 10 * np.log10(np.mean(sig**2) / np.mean(noi**2))
snr_in = snr(shift(s, tau), v1)
snr_out = snr(s, 0.5 * (shift(v1, -tau) + v2))
print(f"tau={tau*1e6:.2f} us | 单麦={snr_in:.2f} dB -> 对齐={snr_out:.2f} dB (净增 +{snr_out-snr_in:.2f} dB)")
```

终端会打印 `tau=58.31 us | 单麦=5.98 dB -> 对齐=9.02 dB (净增 +3.04 dB)`。第 8 行 `shift` 用 `rfft` 把信号拆成各频率正弦分量，乘纯相位旋转 `np.exp(-2j * np.pi * f * dt)` 实现精确小数采样平移，再用 `irfft` 还原时域波形。

#### 第二步：在真实物理 WAV 上跑 `toy01` 并主动触发故障

在仓库根目录直接运行 [`micro_toys/toy01_two_mic_align.py`](../micro_toys/toy01_two_mic_align.py) 的真实录音模式与两类故障注入：

```bash
.venv/bin/python micro_toys/toy01_two_mic_align.py --mode real
.venv/bin/python micro_toys/toy01_two_mic_align.py --break wrong_sign
.venv/bin/python micro_toys/toy01_two_mic_align.py --break correlated_noise
```

`--mode real` 会自动命中 `micro_toys/real_samples/` 内的真实 16 kHz PCM16 语音（无需手动指定路径），四组实测对照如下：

| 运行模式 | 目标功率 | 噪声功率 | 实测 SNR 净增益 | 现场物理诊断 |
|---|---:|---:|---:|---|
| 真实录音（`--mode real`） | `1.0012` | `0.4972` | **`+3.04 dB`** | 自动加载 `micro_toys/real_samples/` 真实语音，对齐后目标保真、白噪减半（反号对照目标跌至 `0.5973`、增益跌至 `+0.77 dB`） |
| 合成基线（`--mode baseline`） | `1.0000` | `0.4972` | **`+3.03 dB`** | 麦 2 左移 4 点与麦 1 对齐，目标保 `1×`，独立白噪砍半 |
| 反号破坏（`--break wrong_sign`） | **`0.0000`** | `0.4997` | **`-116.99 dB`** | 对齐符号写反，时差翻倍至 8 点（半周期 $180^\circ$），两路单频目标直接对消归零 |
| 相关噪声（`--break correlated_noise`） | `1.0000` | `0.9851` | **`+0.07 dB`** | 低频嗡声在两麦间几乎同相，平均无法抵消相关噪声，`+3 dB` 增益消失 |

想亲手改写这 2 行对齐核并自动验收，可运行 `--student` 与 `--verify`。全书共 **18 个纯 NumPy 微玩具**，全部支持真实 WAV 实跑，索引见 [`micro_toys/README.md`](../micro_toys/README.md)：

```bash
.venv/bin/python micro_toys/toy01_two_mic_align.py --student
.venv/bin/python micro_toys/toy01_two_mic_align.py --verify
```

#### 第三步：一键跑通 GCC-PHAT 自动测角 + 亚采样对齐

真实场景里并不知道声源角度，需先用 **GCC-PHAT** 自动估计时差再对齐。运行内置模块即可验证图 127 全部数字（仅依赖 `numpy`）：

```bash
python3 -m codes.chapters.ch00.quickstart_two_mic
```

默认配置（$\theta = +30^\circ$、$d = 4\ \mathrm{cm}$、单麦 `6.0 dB`）实测估得时差 `+58.59 μs`（理论 `+58.31 μs`）、方向 `+30.16°`、双麦对齐输出 `+9.04 dB`（净增 `+3.02 dB`）。追加四组参数即可直接摸清几何边界：

| 命令行试参（接在 `quickstart_two_mic` 后） | 实测结果 | 背后揭示的物理规律（对应章节） |
|---|---|---|
| `--angle 0` | 估得 `0.00 μs`（`+0.00°`），SNR 净增 `+2.99 dB` | 正前方零时差无需移位，两路独立白噪平均功率减半（[第 1 章](01_problem-definition.md)） |
| `--angle 80` | 估得 `113.28 μs`（`+76.26°`，误差 `-3.74°`），增益 `+3.03 dB` | 靠近两侧端射方向时 $\sin\theta$ 变平，$\arcsin$ 放大微小格点误差（[第 4 章](04_doa-estimation.md)） |
| `--spacing-cm 8` | 真实时差翻倍为 `116.62 μs`，估得 `117.19 μs`（`+30.16°`） | 增大麦距放大时差线索，但同时拉低空间混叠频率上限（[第 3 章](03_array-geometry.md)） |
| `--snr-db 0` | 输入 `+0.02 dB` → 输出 `+3.04 dB`，估得 `+30.16°` | 目标对齐且噪声独立时，0 dB 低信噪比仍稳获约 `+3.01 dB` 增益（[第 1 章](01_problem-definition.md)） |

---

### 4. 衔接第 1 章与完整环境按需配置

跑完这 15 分钟真实多麦实验后，你已经用手和耳朵验证了两麦最底层的物理规律：**对齐保人声、反号毁人声、相关噪声消不掉、亚采样必须做**。接下来进入[第 1 章：问题定义与双耳启示](01_problem-definition.md)，将把这两麦直觉正式升级到真实物理世界：从声波经过硅麦（MEMS）声-电-数硬件链的失真与底噪讲起，完整展开 4 麦 `+6 dB` 收益与物理失效条件，再对照人类双耳的 ITD/ILD 与耳廓头影（HRTF）物理机制，为后续多通道声场建模打下根基。

阅读过程中遇到复相量、共轭内积、厄米协方差或 STFT 时，随时打开[第 0 章核心数学热身](00_math-foundations.md)或[统一数学急救工具箱](../deep-dives/math-toolbox.md#card-m01)随用随查；三条分轨学习路线统一维护在[全书导读第 5 节](00_overview.md)。

> **适用范围与试听提示**：播放任意配套 `.wav` 文件前请先调低耳机或音箱音量。真实音频听诊室与实验室每组对照均在组内使用同一固定导出增益，避免自动响度归一化掩盖真实衰减与失真；全仓入口见[全书导读音频总览](00_overview.md#audio-assets)，异常听感可反查[听感排错速查卡](../solutions/cheatsheets/symptom_troubleshooting.md)。

<details class="tutorial-details" data-pdf="summary-ref" data-ref="完整开发与建站虚拟环境配置说明">
<summary>按需展开：运行全书 360 题跨章基线、本地 HTTP 206 预览站与完整虚拟环境配置</summary>

如需运行全书跨章基线、18 个微玩具全套单测、重绘 220 张插图或启动支持离线真实音频与音频拖动的本地预览站，可在仓库根目录用 Python 3.12+ 创建独立虚拟环境。使用 Windows PowerShell 时，将下方 `.venv/bin/python` 替换为 `.\.venv\Scripts\python.exe`：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch02_05_baselines
.venv/bin/python scripts/serve_site.py --open
```

常见排查：提示 `No module named 'codes'` 请 `cd` 回到包含 `requirements.txt` 的仓库根目录；下载缓慢可在 `pip install` 后追加 `-i https://pypi.tuna.tsinghua.edu.cn/simple`。全仓 38 个练习脚本索引见[`codes/chapters/README.md`](../codes/chapters/README.md)。
</details>

---

> 📄 本篇信息：配图 2 张（图 127、图 183）及 G01 实录波形语谱图 3 张 ｜ [回导读](00_overview.md) ｜ [下一篇：第 1 章 问题定义](01_problem-definition.md) ｜ [核心数学热身（第 0 章）](00_math-foundations.md)
