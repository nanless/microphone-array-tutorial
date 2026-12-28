# 工业音频部署与评测研究手册

🌐 **简体中文** ｜ [English](../research_en/03_industrial_deployment.md)

本手册衔接教材[第 10 章](../../../../chapters/10_engineering-practice.md)、[第 11 章](../../../../chapters/11_selection-guide.md)、[第 13 章](../../../../chapters/13_distributed-enhancement.md)与[附录 B](../../../../chapters/17_appendix-guide.md)，聚焦“算法走出离线仿真、进入连续实时音频系统”必须补齐的六层工程契约：设备回调与重采样、在线降噪与增益联动、嵌入式定点与推理运行时、客观评测与实机延迟、分布式网络同步，以及上线前验收核对。

> **适用范围与复现提示**：本手册沿用[研究手册入口](README.md)的四级证据徽章（`[已实跑核验]`、`[源码静态核查]`、`[原理与文献索引]`、`[外部数据与硬件]`），严格区分源码核查、受限原生接口实跑与目标整机声学验收。全部上游仓库的锁定提交号、稀疏检出范围与许可边界统一归档于 [`SOURCES.lock.json`](../SOURCES.lock.json)、[`SOURCE_STATUS.json`](../SOURCE_STATUS.json) 与 [`THIRD_PARTY.md`](../THIRD_PARTY.md)；共享只读核验约定与通用复现命令见[源码复现指南](04_source_reproduction.md)。

| 上游参考项目 | 锁定版本与许可 | 证据徽章 | 本篇核查的核心接口与主要边界 |
|---|---|---|---|
| PortAudio / ALSA / `libsndfile` | 19.7.0 / 1.2.2 · MIT / LGPL-2.1 | `[源码静态核查]` / `[已实跑核验]` | `frameCount` 与硬件时间戳、ALSA XRUN 错误码、`sf_readf_*` 帧/项口径 |
| PipeWire / WebRTC APM | 1.6.9 · MIT / BSD-3 | `[源码静态核查]` | 四条 AEC 路由流、`int16` 速率限制、`GetLinearAecOutput` 16 kHz 取点 |
| `libsamplerate` / `libsoxr` / STK | 0.2.2 / 0.1.3 / 锁定版 | `[已实跑核验]` | 互为倒数的重采样比率、尾部排空、`SOXR_VR` 渐变、STK `DelayL` 跨块状态 |
| SpeexDSP / WebRTC VAD & AGC2 / Silero | 锁定版 · BSD-3 / MIT | `[已实跑核验]` / `[源码静态核查]` | `mdf.c` 默认 8 kHz 与多通道异步缺陷、VAD 帧长门控、Silero 32 ms 状态隔离 |
| `libebur128` / RNNoise / DeepFilterNet | 1.2.6 / 锁定版 · MIT / BSD-3 | `[已实跑核验]` / `[源码静态核查]` | 采样间真峰值、RNNoise 未归一化浮点、DeepFilterNet 减延迟轴混淆与回调计数 |
| CMSIS-DSP & NN / TFLM / ORT / XMOS / SOF / ESP-SR | 锁定版 · Apache-2 / MIT / 厂商许可 | `[已实跑核验]` / `[源码静态核查]` | Q15 截位与 `pState` 长度、I/O Binding、`faster-enhancer.c`、XMOS ALT 保持 |
| `pystoi` / ViSQOL / DNSMOS / AECMOS / MeetEval | 锁定版 · MIT / Apache-2 | `[已实跑核验]` / `[源码静态核查]` | `pystoi` 哨兵与全零退化、AECMOS 首 20 s 截断、原生 `levenshtein.h` 严格重叠 |
| `WOLA_DANSE1.m` / `paderwasn` / RTP / Dante | 锁定版 · 协议规范 | `[源码静态核查]` / `[原理与文献索引]` | 外部权重滞后两帧、DWACD 切片门控、RFC 7273 双时钟与封包码率预算 |

---

## 1. 音频 I/O、回调缓冲与重采样（PortAudio / PipeWire / libsoxr / SRO 闭环）

连续实时音频链路的第一道关口位于驱动、文件 I/O 与采样率边界。任何一次未记录的丢样、错位播放参考或方向写反的重采样比率，都会在音频进入阵列算法之前破坏相位相干性。

### 1.1 PortAudio 回调、设备时间戳、ALSA PCM 与 libsndfile 协议

`[源码静态核查]` **PortAudio 回调边界与时间戳**。锁定 19.7.0 版本的 [`include/portaudio.h`](https://github.com/PortAudio/portaudio/blob/3f7bee79a65327d2e0965e8a74299723ed6f072d/include/portaudio.h)（MIT）与[官方回调规范](https://portaudio.com/docs/v19-doxydocs/writing_a_callback.html)明确约束：回调线程不应执行动态内存分配、锁竞争、磁盘写入、阻塞 Python 推理或同步日志。日志中须成套保存 host API、设备标识、采样率、样本格式、通道数、协商延迟与回调块长。

接入 PortAudio 时须核对四条契约：

- **`frameCount` 与 RTF 分母**：`frameCount` 表示每通道时间样本数，不可乘以通道数。开启 `paFramesPerBufferUnspecified` 时块长可变；处理耗时须除以本次新增音频时长 `frameCount / sampleRate`，重叠 STFT 按帧移而非分析窗长计算预算。
- **溢出状态位与丢样数**：`paInputOverflow` 仅报告输入发生丢弃，固定块模式下丢弃位置可落在块内，可变块模式下位于首样本之前。若无硬件计数器佐证，应记为“发生不连续、丢样数未知”，避免填零后继续假定 AEC 或重采样状态完整。
- **三类硬件时间戳**：[`PaStreamCallbackTimeInfo`](https://files.portaudio.com/docs/v19-doxydocs/structPaStreamCallbackTimeInfo.html) 分别记录输入首样本 ADC 时刻 `inputBufferAdcTime`、回调启动时刻 `currentTime` 与输出首样本 DAC 时刻 `outputBufferDacTime`。仅当二者同属一个时钟域且已知对应样本映射时，端点差才等于往返延迟；若工作线程多缓冲一块，必须同步修正样本偏移（手算例见[第 10 章 E10-17](../../../../chapters/10_engineering-practice.md#e10-17)）。
- **设备热插拔**：USB 阵列重连后应重新核验物理通道顺序，不能仅按旧设备索引恢复。

`[源码静态核查]` **ALSA PCM 状态机与恢复**。Linux 底层可对照 `alsa-lib` 的 `src/pcm/pcm.c` 与 [`test/pcm.c`](https://github.com/alsa-project/alsa-lib/blob/f84cd4ced7b36fddb8e4ee24404cf7c091d27020/test/pcm.c)（LGPL-2.1）。[官方 PCM 文档](https://www.alsa-project.org/alsa-doc/alsa-lib/pcm.html)明确区分不同错误码：`-EPIPE` 为播放下溢或采集上溢（XRUN），`-ESTRPIPE` 对应系统挂起，`-ENODEV` 表示设备移除，部分回声参考子设备在关联播放未启动时会返回 `-ENODATA`。

规格表须固定 `period_size`、`buffer_size`、`avail_min`、`start_threshold`、交织布局与单调时间戳模式。遇到负返回值不能盲目统一调用恢复函数；重新 `snd_pcm_prepare()` 只能重启 DMA 而不会补回已丢失的历史样本，必须同步通知 AEC、重采样器与追踪器重置或重对齐。

`[已实跑核验]` **`libsndfile` 帧数、幅度归一与短读**。锁定 `libsndfile` 1.2.2（LGPL-2.1-or-later，[`src/sndfile.c`](https://github.com/libsndfile/libsndfile/blob/b9103bd48b6c8fb517ae737fe3baee0c718b804c/src/sndfile.c)）按[官方 API](https://libsndfile.github.io/libsndfile/api.html) 区分多声道时间帧函数 `sf_readf_*` 与标量项函数 `sf_read_*`。例如双通道读取 160 帧时，`sf_readf_float(..., 160)` 需 320 个浮点空间，对应 `sf_read_float(..., 320)`。读到文件尾出现短读时，仅可将实际返回长度视作有效音频，避免把尾部补零区送入协方差统计。

本仓库通过[隔离原生构建脚本](../../ch10/examples/run_industrial_interfaces.py)与 [`industrial_interfaces.c`](../../ch10/examples/industrial_interfaces.c) 在 macOS arm64 静态编译测试了 16 kHz、7 帧、2 通道 PCM16 端点读写，并关闭了外部压缩编解码器。测试向量按每行一帧写入如下七组含极值与正负号的码字：

```text
-32768      0
     0  32767
 16384 -16384
     1     -1
 12345 -23456
     0   1000
 32767 -32768
```

重开文件后，每次请求 3 帧的 `sf_readf_short` 返回 `3, 3, 1, 0`（累计 7 帧），每次请求 6 项的 `sf_read_short` 返回 `6, 6, 2, 0`（累计 14 项），14 个码字逐项吻合。归一化 `sf_readf_double` 精确等于整数除以 32768，正满幅为 `0.999969482421875` 而非 `1.0`。结果经 Python 标准库 `wave` 独立解码复核，摘要存档于 [`industrial_interfaces.json`](../../ch10/reports/industrial_interfaces.json)。

### 1.2 PipeWire 四条 AEC 流与 WebRTC APM 直接接入

`[源码静态核查]` **PipeWire 四流拓扑**。[PipeWire 1.6.9 `module-echo-cancel` 文档](https://docs.pipewire.org/page_module_echo_cancel.html)与锁定源码 [`src/modules/module-echo-cancel.c`](https://github.com/PipeWire/pipewire/blob/62316ae8cf659ca8e5f1ee866ae743d2438d47a4/src/modules/module-echo-cancel.c)（MIT）将链路拆为四条流：物理麦克风 `capture`、暴露给应用的虚拟 `source`、接收应用音频的虚拟 `sink` 以及物理扬声器 `playback`。凡需消除的系统播放声（通话、提示音、媒体）都必须经过参考路由，切换默认输出设备后需重新检查图连接与 `monitor.mode`。

核查锁定 `meson.build` 与 [`spa/plugins/aec/aec-webrtc.cpp`](https://github.com/PipeWire/pipewire/blob/62316ae8cf659ca8e5f1ee866ae743d2438d47a4/spa/plugins/aec/aec-webrtc.cpp) 可见两项常见偏差：其一，编译期按宿主机环境动态链接 `webrtc-audio-processing-2`、`-1` 或旧版库，与本书锁定的 WebRTC 提交并非同一版本；其二，该后端默认启用高通与降噪、关闭 AGC，并以 `(num_blocks - 1) * 10` ms 作为名义流延迟送入 APM，而非直接读取硬件 DAC/ADC 时间戳。若系统层与应用层同时开启 AEC，会改变残差统计并加重近端损伤，部署时须做单套与双套对照。

`[源码静态核查]` **WebRTC APM 直接接入契约**。应用直接嵌入锁定版 WebRTC APM（BSD-3-Clause，[`api/audio/audio_processing.h`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/api/audio/audio_processing.h)）时，须按固定顺序驱动约 10 ms 帧：先向 `ProcessReverseStream()` 送入播放参考帧，再以硬件缓冲时间调用 `set_stream_delay_ms()`，最后调用 `ProcessStream()`。

- **采样率与布局**：`int16` 交织接口仅支持 `8, 16, 32, 48` kHz（`NativeRate`），且要求采集输入/输出与反向参考流同速；`44.1` kHz 整数 PCM 须先重采样或改用分通道 `float` 接口。
- **流延迟截断与线性取点**：[`audio_processing_impl.cc`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/audio_processing_impl.cc) 会将超出 `0～500` ms 的 `set_stream_delay_ms()` 截断并返回警告，须记录入参、返回码与读回值。开启 `export_linear_aec_output = true` 后，`GetLinearAecOutput()` 导出固定 16 kHz（每 10 ms 共 160 点）线性残差，不可直接按 48 kHz 拼接。
- **播放音量通知**：`CreatePlayoutVolumeChange()` 仅传递未归一化整数并在捕获侧传播 `gain_change` 标记，[`refined_filter_update_gain.cc` 第 52 行](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/aec3/refined_filter_update_gain.cc#52)的对应分支仍为 `TODO` 且配合 ERLE 状态重置，并非自动重标定滤波器。AEC3 内部结构与参考取点规则详见[回声研究手册](02_aec_wpe_separation.md#aec)及[第 6 章 §6.8](../../../../chapters/06_aec.md#sec-6-8)。

### 1.3 libsamplerate 与 libsoxr 有状态重采样及 SRO 闭环

对比 `libsamplerate` 与 `libsoxr` 时，首要核对**比率方向**：前者定义 `src_ratio = 输出采样率 / 输入采样率`，后者 `soxr_set_io_ratio` 定义 `输入采样率 / 输出采样率`，二者恰好互为倒数。按本书 SRO 约定，设备时钟偏快 `+100` ppm 时，`libsamplerate` 传入 `1/1.0001 ≈ 0.99990001`，而 `libsoxr` 传入 `1.0001`，写反会使漂移加倍。

#### libsamplerate 两段已知时钟漂移实跑

`[已实跑核验]` 锁定 `libsamplerate` 0.2.2（BSD-2-Clause，[`src/samplerate.c`](https://github.com/libsndfile/libsamplerate/blob/0844c208f683527c08ea8a80acc13b398aa9c8bf/src/samplerate.c)）按[官方 Full API](https://libsndfile.github.io/libsamplerate/api_full.html) 运行：调用方须跨块保持同一 `SRC_STATE`，保留未消费的输入余量，并在末块置 `end_of_input = 1` 后持续排空至不再产出帧。逐次更新 `SRC_DATA.src_ratio` 会在线性过渡中平滑切换比率，而 `src_set_ratio()` 会立即阶跃生效。

本仓库通过 [`run_libsamplerate_sro.py`](../../ch10/examples/run_libsamplerate_sro.py) 在临时目录静态编译锁定 C 库并实跑 10 s 单通道合成脉冲：参考时钟 16 kHz，设备前 5 s 快 `+100` ppm（`16001.6` Hz）、后 5 s 快 `+150` ppm（`16002.4` Hz），共 `160020` 帧，脉冲位于参考时刻 `1, 3, 4, 6, 8, 9` s。采用 `SRC_SINC_MEDIUM_QUALITY`、257 帧输入块与 64 帧输出缓冲，两组均按已知真值比率执行并排空尾部：

| 对照 | 输出总帧数 | 六个脉冲相对参考时间的峰值采样点偏移（帧） | 1～9 s 偏移增量（帧） | 部分消费调用 | 输入取尽后补出帧数 |
|---|---:|---|---:|---:|---:|
| 不校正，比例 1 | 160 020 | 2，5，6，10，15，18 | 16 | 1 875 | 84 |
| 按已知时钟更新比例 | 159 999 | 0，0，0，0，0，0 | 0 | 1 874 | 127 |

两组累计消耗均为精确 `160020` 帧；校正组总帧数比 `160000` 少 1 帧，仅验证已知比率下的脉冲对齐，不替代盲 SRO 估计与阻带抗混叠测试。

配套纯 NumPy 闭环脚本 [`sro_closed_loop_demo.py`](../../ch10/sro_closed_loop_demo.py) 复用[统一 `estimate_sro_ppm` 核](../../ch10/core/engineering.py)，生成 12 s 解析波形与精确合成时间戳：参考 `2000` Hz、设备 `2000.3` Hz（`+150` ppm）、初始偏移 `+2` ms，并在物理设备索引 `12000` 删去 1 个样本。程序先检测时间戳倍距恢复物理索引，再仅拟合缺样前锚点，精确反解 `150` ppm 与 `2` ms（缺口处参考索引 `12002, 12003` 标为无效）：

| 参考样本区间 | 有效校正样本数 | 未校正 MSE | 校正后 MSE |
|---|---:|---:|---:|
| 5 000～10 999（缺样前） | 6 000 | 0.02869 | 0.000002773 |
| 13 000～21 999（缺样后） | 9 000 | 0.02131 | 0.000002477 |

需要区分两类硬件时钟事实：第一，在 macOS 主机只读枚举 CoreAudio 时，内置麦克风与扬声器共享同一非零 `kAudioDevicePropertyClockDomain`，按 [Apple 时钟域文档](https://developer.apple.com/documentation/coreaudio/audiohardwareclock/clockdomain) 属于硬件同步，不能充当两个独立异步晶振；第二，WebRTC AEC3 的 [`render_delay_controller.cc`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/aec3/render_delay_controller.cc) 虽提供 `HasClockdrift()`，但检测延迟漂移或重置路径并不等于完成异步重采样闭环。

#### libsoxr 固定比率、可变比率渐变与输出延迟

`[已实跑核验]` 锁定 `libsoxr` 0.1.3 采用 LGPL-2.1-or-later 许可，核心入口为 [`src/soxr.h`](https://github.com/chirlu/soxr/blob/945b592b70470e29f917f4de89b4281fbbd540c0/src/soxr.h) 与 [`examples/5-variable-rate.c`](https://github.com/chirlu/soxr/blob/945b592b70470e29f917f4de89b4281fbbd540c0/examples/5-variable-rate.c)。接入时需注意三项接口差异：其一，`soxr_create` 默认 HQ 而 `soxr_oneshot` 默认 LQ，整段与分块对照须显式统一质量与抖动；其二，排空尾部必须传 `in = NULL`（仅将输入长度置 0 不触发排空）；其三，`SOXR_VR` 可变比率模式下 `slew_len` 按**输出样本数**计，`soxr_delay()` 亦返回输出样本数而非毫秒。

本仓库在 macOS arm64 静态构建并运行两组原生 C 探针，详细结果存档于 [`industrial_interfaces.json`](../../ch10/reports/industrial_interfaces.json)。第一组测试固定 48→16 kHz 分块一致性（1 s 双通道 `float64`：左路 12000 帧放 0.5 脉冲、右路 1 kHz 正弦，输出缓冲 113 帧）：

| 输入供给方式 | 排空前输出帧数 | 排空补出帧数 | 总输出帧数 | 相对整段的最大绝对差 |
|---|---:|---:|---:|---:|
| 整段 | 15 471 | 529 | 16 000 | 0 |
| 127 帧块 | 15 659 | 341 | 16 000 | 0 |
| 509 帧块 | 15 622 | 378 | 16 000 | 0 |

三组排空后 `soxr_delay()` 均为 `0`，脉冲精确落在输出帧 `4000`，右路内区 `[320, 15680)` 与解析正弦最大差约 `6.84e-8`。反例在输入帧 `24000` 未排空即调用 `soxr_clear`，最终仅 `15566` 帧（丢失 `434` 帧，直接对齐差 `0.07669`）。

第二组测试两段已知时钟 `SOXR_VR` 渐变：名义 48 kHz 输入前 5 s 为 `+100` ppm（`48004.8` Hz）、后 5 s 为 `+150` ppm（`48007.2` Hz），共 `480060` 帧，输出参考 16 kHz。按最大比率 `3.00045` 初始化并在输出帧 `80000` 处触发第二次 `soxr_set_io_ratio`：

| 输出帧 80000 处的比率更新方式 | 排空后输出帧数 | 1 s 标记 | 5 s 标记 | 9 s 标记 | 相对 1 s 的漂移变化 |
|---|---:|---:|---:|---:|---:|
| 保持旧比率 `3.0003` | 160 004 | 16 002 | 80 002 | 144 005 | +3 帧 |
| 立即切换（`slew_len = 0`） | 160 000 | 16 002 | 80 002 | 144 002 | 0 帧 |
| 160 输出帧渐变（10 ms） | 160 000 | 16 002 | 80 002 | 144 002 | 0 帧 |
| 320 输出帧渐变（20 ms） | 160 000 | 16 002 | 80 002 | 144 002 | 0 帧 |

160 帧渐变下整段与 127 帧输入块逐点差为 `0`；相对立即切换，160/320 帧渐变的最大波形差为 `0.000624623` / `0.001245994`（与理论输入相位差 `0.012` / `0.024` 帧量级一致）。还需留意：排空产出 0 帧后，固定比率路径 `soxr_delay()` 读 `0`，而 `SOXR_VR` 路径仍读 `100` 输出样本，日志应将“调用已无输出”与该读数分开记录。

可离线复跑两条重采样与闭环实验：

```bash
.venv/bin/python codes/chapters/ch10/examples/run_libsamplerate_sro.py
.venv/bin/python codes/chapters/ch10/sro_closed_loop_demo.py
```

<a id="i29stkdelayl"></a>

### 1.4 STK DelayL 分数延迟、幅度滚降与跨块状态

`[已实跑核验]` C++ 音频库 STK（MIT-STK，[`DelayL`](https://github.com/thestk/stk/tree/6aacd357d76250bb7da2b1ddf675651828784bbc)）提供线性插值分数延迟线。阅读与移植时重点核对读写指针顺序与状态寿命：

| 阅读位置 | 要核对的变量/步骤 | 独立判据 |
|---|---|---|
| `DelayL.h::setDelay` | 读指针追随写指针，单位为采样 | 延迟 0 / 0.5 / 1 分别对应当前值、相邻平均、前一个值 |
| `DelayL.h::tick/nextOut` | 先写后读、插值权重、指针回绕 | 逐样本与独立二抽头 FIR 一致 |
| `Filter.h::clear` | 历史状态归零，不是正常块边界操作 | 连续状态分 37 点调用应相同；逐块 `clear` 作为反例 |

本仓库 [`stk_delay_probe.cpp`](../../ch10/examples/stk_delay_probe.cpp) 与 [`run_stk_delay_probe.py`](../../ch10/examples/run_stk_delay_probe.py) 在临时目录编译未改动的 `Stk.cpp` 与 `DelayL.cpp`，输入 512 点、16 kHz、`500 / 6000` Hz 双音（各幅值 0.18）。在 Darwin arm64（C++17 `-O2`，默认 `double`）下，延迟 `0 / 0.5 / 1` 以及保留状态的 37 点分块相对独立二抽头 FIR 最大绝对误差均为 `0`；每块前调用 `clear()` 的反例产生 `0.1519102855` 最大误差，报告存档于 [`stk_delay.json`](../../ch10/reports/stk_delay.json) 与 [`stk_delay_current.json`](../../ch10/reports/stk_delay_current.json)。

分数延迟必须同时核验幅度滚降：6000 Hz 信号在 16 kHz 采样率下经一次半采样线性插值，幅度衰减至约 `0.382683`，级联两次虽累积 1 采样相位延迟，幅度却跌至 `0.146447`（完整推导与图 36 见[附录 B E17-02](../../../../chapters/17_appendix-guide.md#e17-02)）。

---

## 2. 噪声、语音活动与增益

第 10 章[功率谱减手算（§10.3.2）](../../../../chapters/10_engineering-practice.md#sec-10-3-2)与 [`noise_suppression.py`](../../ch10/core/noise_suppression.py) 以固定噪声模板建立教学基线；进入连续通话或远场拾音后，噪声估计、语音活动检测（VAD）、降噪引擎与增益控制必须共享清晰的状态与时间轴约定。

### 2.1 在线噪声跟踪（MCRA）与 SpeexDSP 预处理及回声缓冲

`[原理与文献索引]` / `[已实跑核验]` **MCRA 软递归与 SpeexDSP 硬标记**。Cohen 与 Berdugo（[IEEE SPL 2002 §II～III](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Jan2002.pdf)）提出的最小值控制递归平均（MCRA）直接调节噪声功率估计的更新步长：给定语音存在概率 $p_t \in [0, 1]$ 与底噪平滑系数 $\alpha_d$，时变系数为 $\widetilde{\alpha}_t = \alpha_d + (1 - \alpha_d)p_t$。以 $\alpha_d = 0.8$、旧噪声功率 2、当前观测功率 10 为例，$p_t = 0$ 时更新为 `3.6`，$p_t = 0.9$ 时放缓至 `2.16`（多帧手算见 [E10-21](../../../../chapters/10_engineering-practice.md#e10-21)，完整 IMCRA 两轮机制见[空间研究手册](01_spatial_and_tracking.md#mcra-postfilter)）。

实际 C 工程实现常采用简化变体。锁定 SpeexDSP 的 `preprocess.c` 在 $0.4 S > S_{\min}$ 时置逐频点硬标记，`preproc_noise_update` 仅在无标记**或当前功率低于旧噪声**时更新。第 6 节受限原生 C 核验确认其可在带标记时继续向下跟踪噪声跌落，但不等同于完整的软概率 MCRA/IMCRA。

`[源码静态核查]` **SpeexDSP 重采样、MDF 回声消除与预处理器绑定**。SpeexDSP 采用 BSD-3-Clause 许可，核心回声入口为 [`include/speex/speex_echo.h`](https://gitlab.xiph.org/xiph/speexdsp/-/blob/8e29a256ef0235ebbe7fcb8417b5ac7731eb8307/include/speex/speex_echo.h) 与 [`libspeexdsp/mdf.c`](https://gitlab.xiph.org/xiph/speexdsp/-/blob/8e29a256ef0235ebbe7fcb8417b5ac7731eb8307/libspeexdsp/mdf.c)。其中 `SpeexResamplerState` 与 `SpeexEchoState` 相互独立，开启 AEC 不会自动补偿播放与采集间的采样率偏移。接入时需避开四处常见陷阱：

1. **默认 8000 Hz 采样率**：`speex_echo_state_init()` 默认将采样率设为 `8000` Hz；处理 16 kHz 输入必须显式调用 `SPEEX_ECHO_SET_SAMPLING_RATE` 并用 `GET` 读回核对。
2. **同步与异步缓冲差异**：`speex_echo_cancellation()` 要求应用交付已对齐的配对帧；`speex_echo_playback()` / `speex_echo_capture()` 内置约两帧缓冲，在首次采集前可能丢弃播放帧，参考欠载时直接旁路麦克风原音并告警。
3. **多通道异步接口缺陷**：静态审读锁定 [`mdf.c` 第 687～733 行](https://gitlab.xiph.org/xiph/speexdsp/-/blob/8e29a256ef0235ebbe7fcb8417b5ac7731eb8307/libspeexdsp/mdf.c#L687-733)发现，同步路径正确按 `i*K+speak`、`i*C+chan` 索引多通道交织帧，而异步 `speex_echo_playback()` 与欠载回退路径均只复制 `frame_size` 个标量而漏乘通道数，且 `SPEEX_ECHO_GET_IMPULSE_RESPONSE` 标注多通道未实现。多通道场景应由应用维护完整交织队列并调用同步接口，且以各通道不同索引的脉冲校验通道映射。
4. **残余抑制绑定**：AUMDF 通过连续学习率处理双讲，若需非线性残余抑制须经 `SPEEX_PREPROCESS_SET_ECHO_STATE` 将回声状态绑定到预处理器，评测时应同时留档线性 MDF 与预处理后两处取点（真实配对单通道运行结果见[回声研究手册](02_aec_wpe_separation.md#aec)）。

<a id="webrtc-silero-libebur128"></a>

### 2.2 WebRTC 传统 VAD、AGC2、Silero VAD 与 libebur128 响度真峰值

`[源码静态核查]` **WebRTC 传统 GMM VAD 与 AGC2**。锁定版 [`webrtc_vad.h`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/common_audio/vad/include/webrtc_vad.h) 实现经典 6 子带 GMM 判决（不同于 APM 内较新的神经概率估计器），仅接收单声道有符号 `int16` 与经 `WebRtcVad_ValidRateAndFrameLength` 校验的 8/16/32/48 kHz × 10/20/30 ms 帧；归一化浮点 `[-1, 1]` 必须显式缩放、舍入并饱和后再转 `int16`，且需注明取点是原始首麦还是波束输出。

[`gain_controller2.h`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/gain_controller2.h) 与 `agc2/` 组合固定数字增益、自适应语音电平估计与前瞻限幅。部署须区分数字增益与 ADC 之前的模拟 PGA 音量（后者变动会改写 AEC 回声路径），并在同输出语音响度下评估底噪抬升，避免把正常增益放大误判为降噪失效。

`[源码静态核查]` **Silero VAD 块长与会话状态**。锁定 [`snakers4/silero-vad`](https://github.com/snakers4/silero-vad/blob/60b7ffa243625ebdc1070275a29f18c87843786a/src/silero_vad/utils_vad.py)（MIT 代码，模型资产另核）的 `OnnxWrapper` 严格要求 32 ms 输入块：16 kHz 为 `512` 点、8 kHz 为 `256` 点。其内部携带循环隐状态与上下文，同一会话不可逐块清零，多路并发不可共用实例。高采样率（如 48 kHz）应先做抗混叠重采样而非依赖步进抽点；10 ms 驱动回调需经缓冲攒满 512 点再推理，并将概率写回对应的 32 ms 采集区间。

`[已实跑核验]` **`libebur128` 积分响度与采样间真峰值**。锁定 `libebur128` 1.2.6（MIT，[`ebur128/ebur128.h`](https://github.com/jiixyj/libebur128/blob/67b33abe1558160ed76ada1322329b0e9e058b02/ebur128/ebur128.h)）依据 [ITU-R BS.1770-5](https://www.itu.int/rec/R-REC-BS.1770-5-202311-I) 实现响度与真峰值测量。[EBU R 128-2023](https://tech.ebu.ch/docs/r/r128.pdf) 的 `-23` LUFS 与 `-1` dBTP 面向广播节目交付，不应直接照搬为通话或 ASR 前端的 AGC 目标；且 `ebur128_add_frames_*` 按每通道帧数计数，四路原始麦阵不可套用环绕声默认通道映射，单路增强输出应显式设为 `CENTER`。

本仓库原生 C 实跑（[`industrial_interfaces.json`](../../ch10/reports/industrial_interfaces.json)）验证了三项边界：

1. **幅度缩放与状态一致**：48 kHz、10 s、1 kHz 单声道正弦在幅度 `0.1` 与 `0.05` 下积分响度分别为 `-23.00360` LUFS 与 `-29.02420` LUFS，差值 `-6.020599913` LU 精确吻合 $20\log_{10}(0.5)$，且 127 帧分块与整段输入差为 `0` LU；全静音返回 `-inf` 时须记录为 `null` 并保留 `negative_infinity_no_gated_energy` 原因，不可填 `0` 参与平均。
2. **采样间真峰值构造反例**：48 kHz、10 s、12 kHz、初相 $\pi/4$、幅度 `0.95` 的正弦（首尾各 100 ms 升降余弦淡入淡出）稳定区离散样本恒为 $0.95/\sqrt{2} = 0.6717514421$（`-3.45583` dBFS），连续波峰则达 `0.95`（`-0.44553` dBFS）。`libebur128` 内置 49 抽头 4 倍多相插值器（[`ebur128.c` 第 119～174 行](https://github.com/jiixyj/libebur128/blob/67b33abe1558160ed76ada1322329b0e9e058b02/ebur128/ebur128.c#L119-L174)）返回样本峰 `0.671751442206`、真峰估计 `0.946371197701`（`-0.47877` dBTP，高出样本峰 `2.97706` dB），整段与 127 帧分块逐位一致。
3. **硬起振过冲**：若取消 100 ms 淡入，同组 49 抽头滤波器在起始瞬态会冲至约 `0.96139`，反而超过稳态解析幅度 `0.95`。

<a id="rnnoise-stream-contract"></a>

### 2.3 轻量流式降噪引擎：RNNoise、DeepFilterNet 与 FastEnhancer

`[源码静态核查]` / `[已实跑核验]` 三类主流轻量神经或混合降噪库在流式接入上各具典型接口陷阱：

- **RNNoise（幅度尺度与首尾样本）**：锁定 `xiph/rnnoise`（BSD-3-Clause，[`src/denoise.h`](https://github.com/xiph/rnnoise/blob/70f1d256acd4b34a572f999a05c87bf00b67730d/src/denoise.h)）每步 480 点、分析窗 960 点（48 kHz 对应 10 ms 帧移，接入应动态调用 `rnnoise_get_frame_size()`）。关键陷阱在于 [`examples/rnnoise_demo.c`](https://github.com/xiph/rnnoise/blob/70f1d256acd4b34a572f999a05c87bf00b67730d/examples/rnnoise_demo.c) 将有符号 `short` 直接强转为 `float` 而**未除以 32768**；接入 PortAudio 的 `[-1, 1]` 浮点流时必须显式乘以 `32768.0f` 并在出口还原限幅。此外，示例首帧仅预热不写出、末尾不足 480 点直接丢弃（3 帧 1440 点仅写出 960 点），且 [`include/rnnoise.h`](https://github.com/xiph/rnnoise/blob/70f1d256acd4b34a572f999a05c87bf00b67730d/include/rnnoise.h) 要求自定义 `RNNModel` 及其底层缓冲晚于引用它的 `DenoiseState` 释放。
- **DeepFilterNet（LADSPA 阻塞等待、轴混淆与回调计数）**：锁定 [`Rikorose/DeepFilterNet`](https://github.com/Rikorose/DeepFilterNet/tree/d375b2d8309e0935d165700c91da9de862a99c31/ladspa)（Apache-2.0 / MIT，48 kHz）无额外前瞻模型仍有 20 ms 最小 STFT 延迟。审读 [`ladspa/src/lib.rs`](https://github.com/Rikorose/DeepFilterNet/blob/d375b2d8309e0935d165700c91da9de862a99c31/ladspa/src/lib.rs#L213-L224) 发现三处关键边界：① `run()` 加锁轮询并在输出不足时 `thread::sleep`，不满足硬实时回调约束，且 `proc_delay` 达 1 s 样本时会触发 `panic`；② 第 461～479 行减延迟分支对按通道排列的队列执行 `o_q.iter_mut().take(self.frame_size)`，每通道仅 `pop_front` 1 个样本却把 `proc_delay` 减去整个 `frame_size`（独立 Python 队列算例验证 2 通道 960 样本执行后每通道余 959 样本而状态计数跌至 480）；③ 第 461～488 行检查 `t_proc_change > 10 * sr / frame_size`（48 kHz、480 帧移时阈值为 1000），却按**每次宿主回调加 1** 而非累加 `sample_count`，使从初值 0 到第 1002 次回调推进的音频时长随宿主块长剧烈变化：

| 固定宿主块长（点） | 1000 次回调推进的音频（s） | 从初值 0 到第 1002 次回调的音频（s） |
|---:|---:|---:|
| 128 | 2.666667 | 2.672000 |
| 480 | 10.000000 | 10.020000 |
| 1024 | 21.333333 | 21.376000 |

- **FastEnhancer（显式流式缓存与 RTF 填充偏差）**：锁定 [`aask1357/fastenhancer`](https://github.com/aask1357/fastenhancer/blob/f85223bd546b27f39dc0744e0310dcd246f750a4/scripts/test_onnx.py)（MIT，[ICASSP 2026 `PaperNum=3646`](https://www.cmsworkshops.com/ICASSP2026/view_paper.php?PaperNum=3646&bare=1)）在 `export_onnx.py` 与 `test_onnx.py` 中显式传递 `wav_in`、STFT/iSTFT 缓存与 `cache_in_*`。默认配置为 16 kHz、`n_fft = 512`、`hop_size = 256`，仓库同时包含 `noncausal` 变体，移植前须核清因果结构。[`test_onnx.py` 第 42～51 行](https://github.com/aask1357/fastenhancer/blob/f85223bd546b27f39dc0744e0310dcd246f750a4/scripts/test_onnx.py#L42-L51)将尾部补零排空帧计入 RTF 分母：1000 点输入调用 5 次得打印分母 1280 点，模拟耗时 10 ms 时打印 `0.125`，而按新增源音频时长定义应为 $0.01 / (1000 / 16000) = 0.16$（详见[第 10 章 §10.4](../../../../chapters/10_engineering-practice.md#sec-10-4)）。该模型无播放参考，不可归类为 AEC 或 WPE。

---

## 3. 嵌入式定点、边缘推理与专用阵列 DSP（CMSIS-DSP / TFLite Micro / ONNX Runtime / XMOS / ESP-SR）

算法移植到 MCU、专用音频 DSP 或端侧 NPU 时，算术取整语义、缓冲布局、内存池隔离与厂商许可边界往往比浮点理论公式更早暴露问题。

### 3.1 定点与块浮点核：CMSIS-DSP `Q15` FIR 与 `lib_xcore_math`

`[已实跑核验]` **ARM CMSIS-DSP `Q15` FIR**。锁定 [`arm_fir_q15.c`](https://github.com/ARM-software/CMSIS-DSP/blob/83a2d7bc98c81b4bbe4a6f48b1f2ecf179868a0b/Source/FilteringFunctions/arm_fir_q15.c) 与 [`arm_fir_init_q15.c`](https://github.com/ARM-software/CMSIS-DSP/blob/83a2d7bc98c81b4bbe4a6f48b1f2ecf179868a0b/Source/FilteringFunctions/arm_fir_init_q15.c)（Apache-2.0）将 `1.15` 乘积累加到 64 位 `q63_t`，再算术右移 15 位并饱和到 `[-32768, 32767]`。因为本书教学 `q15_dot` 采用最近偶数舍入，“Q15”本身不足以唯一确定数值结果，必须同时固定舍入方式、抽头序与编译宏：

- **抽头与状态缓冲约束**：`arm_fir_init_q15` 要求 `numTaps` 为不少于 4 的偶数，系数按**时间逆序**存放；标量 C 路径要求 `pState` 至少为 `numTaps + blockSize - 1` 项，开启 `ARM_MATH_LOOPUNROLL` 须增至 `numTaps + blockSize`，Helium 向量路径还要求系数按 8 的倍数补零。
- **标量 C11 实跑复核**：本仓库编译未改动的两个原 C 翻译单元（见第 6 节表），对因果响应 `[0.5, 0.5, 0, 0]` 与输入 `[1, 0, -1, 0, 1]` 测得输出 `[0, 0, -1, -1, 0]`（正半 LSB 截为 `0`、负半 LSB 下移为 `-1`），并验证了 `-32768 × -32768` 饱和到 `32767` 以及整段与 `2+1+4` 分块一致性。

`[源码静态核查]` **`lib_xcore_math` 块浮点（BFP）**。XMOS `lib_voice` 的 [`lib_build_info.cmake`](https://github.com/xmos/lib_voice/blob/c9f1a9bf95cd88c7950adf4bf631c217f900ad25/lib_voice/lib_build_info.cmake) 显式锁定 `lib_xcore_math` v3.0.0（XMOS Public Licence v1，要求 XTC Tools 15.3.1）。块浮点以整数尾数数组配一个共享指数表示实值，例如尾数 `[-16384, 8192]` 配指数 `-15` 代表 `[-0.5, 0.25]`；位余量（headroom）衡量溢出前可左移位数，动态右移防溢出会牺牲低位精度。移植核查须区分 `src/arch/ref/` 参考 C 与 XS3 汇编路径、FFT 查找表模式，并在实机测量周期而非依赖主机仿真。

### 3.2 专用阵列 DSP 与固件框架：XMOS `lib_voice`、SOF 与 ESP-SR

`[源码静态核查]` **XMOS `lib_voice` 固件管线**。`xmos/fwk_voice` 已迁移至 [`xmos/lib_voice`](https://github.com/xmos/lib_voice) v1.1.0（XMOS Public Licence v1，商用限定 XMOS 芯片）。源码按 `aec/`、`adec/`（自动延迟估计与控制）、`ic/`（干扰消除）、`vnr/`、`ns/`、`agc/` 与 `stage1/` 组织：

- **ALT 分支的参考静音保持计数**：锁定 [`stage1.h`](https://github.com/xmos/lib_voice/blob/c9f1a9bf95cd88c7950adf4bf631c217f900ad25/lib_voice/api/stage1/stage1.h) 默认 `ALT_ARCH_MODE = 0`。仅启用 ALT 模式时，[`stage1.c` 第 49 行](https://github.com/xmos/lib_voice/blob/c9f1a9bf95cd88c7950adf4bf631c217f900ad25/lib_voice/src/stage1/stage1.c#L49) 在 16 kHz / 240 步长下以 $16000\times 3/240 = 200$ 帧为上限，且先判 `count > limit` 再递增，因此从归零起连续 **201** 个无参考帧仍保持 AEC，第 **202** 帧才旁路。
- **帧移与分析窗及元数据**：`ic_defines.h` 定义 `IC_FRAME_ADVANCE = 240`（15 ms 步长）与 `IC_FRAME_LENGTH = 512`（32 ms 分析窗）；VNR、AEC 残差与增益状态作为跨级元数据随音频同步流转，单独移植 NS 或 AGC 时必须重建上游元数据契约。

`[源码静态核查]` **Sound Open Firmware（SOF）TDFB 与 SRC**。SOF 以 BSD-3-Clause 为主并在 `LICENCE` 说明混合文件声明，其在 [`src/audio/tdfb/tdfb_generic.c`](https://github.com/thesofproject/sof/blob/b6c6a05d52536313fe8e8752b1c4e069b1cc4002/src/audio/tdfb/tdfb_generic.c) 中实现离线系数的固定时域滤波求和波束，不等同于在线自适应 MVDR。另注意 [`src/audio/src/`](https://github.com/thesofproject/sof/tree/b6c6a05d52536313fe8e8752b1c4e069b1cc4002/src/audio/src) 指固件采样率转换（Sample Rate Conversion）模块，新增 SRC 拓扑节点会改变群延迟与通带边缘。

第 5 章[`audit_sof_tdfb_design.py`](../../ch05/examples/audit_sof_tdfb_design.py) 与[`sof_tdfb_design_current.json`](../../ch05/reports/sof_tdfb_design_current.json) 已静态记录离线 MATLAB 设计脚本 `sof_bf_design.m` 的三处问题：归一化 `sinc` 自变量约定、WNG 分母变量失配，以及可选方位仿真循环中重置 `nmi` 导致仅保留末方位。从理想频响到 S16/S24/S32 固件输出还需单独核对系数量化、累加饱和与输出位图（详见[空间研究手册 §5.1](01_spatial_and_tracking.md#sec-5-1)）。

`[源码静态核查]` **乐鑫 ESP-SR 嵌入式阵列接口**。锁定 [ESP-SR](https://github.com/espressif/esp-sr/tree/76581015af7075681814627a5bb03d2f3f328f8a) v2.5.5 面向 ESP32-P4/S31 平台的 2～8 麦阵列；公开头文件标注 Apache-2.0，预编译库 `libesp_audio_processor.a` 受 Espressif 根许可约束。

接入 ESP-SR 需核对三项接口契约：每块 128 点（16 kHz 下 8 ms）要求按通道连续的 **planar** 布局而非交织 PCM；方位角自 $+x$ 逆时针 $0\text{～}350^\circ$（步长 $10^\circ$，与本书宽侧角满足 $\theta = 90^\circ - \varphi$）；`VAD = 0` 时冻结更新并返回上一帧旧角度、异常返回 `-1`，接入追踪器前须过滤冻结帧（详细接口分析见[空间研究手册](01_spatial_and_tracking.md#dp-rtf-espsr)）。

<a id="faster-enhancer-runtime"></a>

### 3.3 边缘推理运行时：CMSIS-NN、TFLite Micro、ONNX Runtime 与 faster-enhancer.c

`[源码静态核查]` **MCU 推理核（CMSIS-NN 与 TFLite Micro）**。`ARM-software/CMSIS-NN`（Apache-2.0）为 Cortex-M 提供与 TensorFlow Lite Micro（TFLM）参考核对齐的 `int8`/`int16` 算子，部署须同步锁定前端 STFT、梅尔与对数量化尺度以及 scratch 字节上限。

[`tensorflow/tflite-micro`](https://github.com/tensorflow/tflite-micro/blob/9f638f18154dff868e7053572f089be845b2fbdf/tensorflow/lite/micro/docs/memory_management.md)（Apache-2.0）采用调用方预分配的连续 `tensor_arena`，划分为复用 `head`、临时区与持久 `tail`。`.tflite` 模型文件体积不代表运行内存上限，DMA 音频环缓与线程栈通常位于 arena 之外，需用 `RecordingMicroInterpreter` 实测高水位并验证缩小 arena 时的显式失败路径。

`[源码静态核查]` **ONNX Runtime 线程与 I/O Binding**。锁定 [`microsoft/onnxruntime`](https://github.com/microsoft/onnxruntime/blob/48795e0281bcaa6b3b63b28af5e078b4c41e995f/include/onnxruntime/core/session/onnxruntime_c_api.h)（MIT）在[线程调优文档](https://onnxruntime.ai/docs/performance/tune-performance/threading.html)中区分算子内 `intra_op_num_threads` 与图间并行，多路并发模型需实测线程竞争与自旋功耗。在 GPU/NPU 执行提供程序下，[I/O Binding](https://onnxruntime.ai/docs/performance/tune-performance/iobinding.html) 可将流式模型的跨块循环缓存留在设备内存，减少主机往返复制，但仍须按以下 C API 契约核对：

| 接口 | 需要核对的对象 | 不能省略的条件 |
|---|---|---|
| `CreateIoBinding`、`BindInput` | 模型输入名、`OrtValue`、所在设备 | 数值类型、形状和设备必须匹配；外部缓冲在使用期间保持有效 |
| `BindOutput` | 已知形状的预分配输出 | 模型输出尺寸必须适合已分配空间，不把上一块旧值当成新输出 |
| `BindOutputToDevice` | 仅指定设备的动态形状输出 | 输出形状事前未知时让会话分配；不能由此宣称每块没有分配 |
| `RunWithBinding` | 一组输入、输出及运行选项 | 固定执行提供程序及 CPU 回退范围，保留模型的连续缓存 |
| `SynchronizeBoundInputs`、`SynchronizeBoundOutputs` | 不同执行流或外部缓冲之间的完成顺序 | 固定版注释说明行为依赖后端，某些后端为空操作，不能当作统一 GPU 计时器 |

`[源码静态核查]` **专用量化 C 运行时：`faster-enhancer.c`**。Kim 的 [2026-07-28 预印本](https://arxiv.org/html/2607.25350v1)及其独立 MIT 移植 [`kdrkdrkdr/faster-enhancer.c`](https://github.com/kdrkdrkdr/faster-enhancer.c/tree/7d78dab11bca854fb200426c621a96d7b37a2983) 面向 48 kHz FastEnhancer-Medium 配置，与 FastEnhancer 原作者无隶属关系，本仓稀疏源码选集不含权重与音频。其核心改造是将固定形状算子改写为 C11/SIMD 内核：

- **量化防溢出与单实例边界**：激活 `int8` 限制在对称 `[-127, 127]`，使两乘积之和上限为 $2 \times 127^2 = 32258 < 32767$（`INT16_MAX`），跨阶段状态保留半精度；每步 320 点（48 kHz 下 6.67 ms）、704 点 STFT 对齐延迟 14.67 ms。当前实现为单全局单线程实例且无标量 C 回退，暂不可直接用于多会话并发或无 SIMD 微控制器。
- **对象寿命与按帧节奏计时**：审读 [`include/fe.h`](https://github.com/kdrkdrkdr/faster-enhancer.c/blob/7d78dab11bca854fb200426c621a96d7b37a2983/include/fe.h#L45-L67)、[`src/fe_pipeline.c`](https://github.com/kdrkdrkdr/faster-enhancer.c/blob/7d78dab11bca854fb200426c621a96d7b37a2983/src/fe_pipeline.c#L71-L108) 与 [`tests/fe_run_file.c`](https://github.com/kdrkdrkdr/faster-enhancer.c/blob/7d78dab11bca854fb200426c621a96d7b37a2983/tests/fe_run_file.c#L271-L309) 可见：① 浮点权重与偏置直接引用调用方的原始权重 blob，该内存须存活至 `fe_free()`，初始化成功前调用 `fe_run()` 会保留旧输出缓冲而非写零，换模型须先释放；② `fe_init()` 先执行 128 静音帧预热再清流状态，计算峰值内存时须同时计入原始 blob 与派生缓冲；③ 节奏模式打印的 `elapsed/audio_s` 含帧间等待（即使计算极快也接近 1），必须与逐帧服务耗时 `ft[t]` 及其高分位数分开统计。

---

## 4. 客观评测、延迟预算与本机实测归档（PESQ/ViSQOL/STOI/DNSMOS/AECMOS & MacBook Air 实测）

任何客观指标都有明确的采样率、通道混合、静音门控与时间对齐前提；将其与硬件延迟和真实词错率混为一谈，是音频工程回归中最常见的误判源。

### 4.1 语音质量与可懂度接口：PESQ/POLQA、ViSQOL、pystoi、DNSMOS 与 AECMOS

下表对比五类常用评分工具的输入契约与关键盲区（标准背景见[第 10 章 §10.5](../../../../chapters/10_engineering-practice.md#sec-10-5)）：

| 评分工具 | 参考模式与证据徽章 | 采样率与通道契约 | 核心接口边界与常见陷阱 |
|---|---|---|---|
| PESQ (P.862) / POLQA (P.863) | 全参考 · `[原理与文献索引]` | 窄带至全频带，单声道 | ITU-T 已于 2024-01-05 正式撤销 P.862，新合规报告应选用 P.863；内置时间对齐会削弱固定时移敏感度，不能替代硬件延迟测量 |
| [ViSQOL v3](https://github.com/google/visqol/blob/38d0b0163e441047d4429bf07ad09e5b9031d02c/README.md) | 全参考 · `[源码静态核查]` | `audio` 48 kHz / `speech` 16 kHz，多声道下混单声道 | `model/` 含 `.tflite` 与 `.txt` LIBSVM 模型权重；Bazel 依赖 TensorFlow 2.11；[QoMEX 2020 原文](https://arxiv.org/pdf/2004.09584)建议 3～10 s 片段且含细粒度重对齐，面向编解码失真，需与 WER 及主观听测互证 |
| [`pystoi`](https://github.com/mpariente/pystoi/blob/74872b000753a7a42ff51aa0868af8c82c7f9053/pystoi/stoi.py) 0.4.1 | 全参考 · `[已实跑核验]` | 等长 1D，内部转 10 kHz | `STOI` 与 `ESTOI` 不可混列；去静音后不足 30 帧返回失败哨兵 `1e-5`；长全零输入无警告返回有限值（详见下表） |
| [DNSMOS](https://github.com/microsoft/DNS-Challenge/tree/591184a9fcb2cbdec02520fed81a32bbbf9d73ff/DNSMOS) | 无参考 · `[源码静态核查]` | 16 kHz 单声道 ONNX | 须严格区分 P.808、P.835（`SIG/BAK/OVRL`）与个性化 `pDNSMOS`；不可删除失败片段只报成功子集均值 |
| [AECMOS](https://github.com/microsoft/AEC-Challenge/blob/6c633d0a9d2a143a0e364899b91b06f127315b18/AECMOS/AECMOS_local/aecmos.py#L60-L81) | 三路参考 · `[源码静态核查]` | `librosa.load` 默认混单声道并重采样 | 三路取共同最短长度，**仅评前 20 s**；Interspeech 2021 / ICASSP 2022 盲测须按官方规则先在原时间轴同步裁剪远端单讲与双讲段 |

`[已实跑核验]` **`pystoi` 异常、哨兵与全零退化实跑**。在独立 SciPy 隔离环境中对固定版 `pystoi.stoi` 执行 12 次原接口调用（10 kHz、`float64` 等长自比较），完整日志存档于 [`industrial_upstream_interfaces.json`](../../ch10/reports/industrial_upstream_interfaces.json)，清晰揭示三种全零退化行为：

| 全零输入长度 | 普通 STOI 返回 | ESTOI 返回 | 工程记录要求 |
|---|---|---|---|
| 256 点 | `AxisError` 异常 | `AxisError` 异常 | 保留失败分母，不得静默丢弃 |
| 1024 点 | `RuntimeWarning` + `1e-5` 哨兵 | `RuntimeWarning` + `1e-5` 哨兵 | 识别失败哨兵，不可当作极低可懂度入均值 |
| 10000 点 | 有限 `0.0`（无警告） | 随随机抖动变化的有限值（无警告） | 标为 `finite_zero_energy_invalid`，不可当有效分 |

其中 10000 点全零 ESTOI 因内部 `row_col_normalize` 注入浮点量级随机抖动，在不同全局种子下分别返回 `0.00856519` 与 `-0.000209994`；非退化高斯随机序列自比较在两种模式下均精确返回 `1.0`。

<a id="meeting-scoring-audit"></a>

### 4.2 多人会议评分与原生 C++ 词编辑核契约（CHiME-8 / MeetEval）

`[已实跑核验]` / `[源码静态核查]` 锁定 [`chimechallenge/chime-utils`](https://github.com/chimechallenge/chime-utils/blob/152882404f572d40769ef02bf91c5a9a9cfc9c78/README.md#scoring)（MIT）与底层 [`fgnt/meeteval`](https://github.com/fgnt/meeteval/blob/6e3dc81284f2d6928f7ef9e620fd3b6906daa429/meeteval/wer/wer/di_cp.py)（MIT）统一使用 `SegLST` 清单描述会话、说话人、起止时间与文本。[MeetEval 原论文](https://arxiv.org/pdf/2307.11394)与 [2025 续篇](https://arxiv.org/html/2508.02112v1)明确区分不同指标：

- **指标分工与槽位陷阱**：全书多人 WER 规范定义统一见[第 10 章 §10.5 式 (10-21)](../../../../chapters/10_engineering-practice.md#sec-10-5)。`cpWER` 在整场寻找参考与假设说话人的全局排列；`ORC-WER` 将完整参考话段分配到输出流（禁止事后拆碎参考话段降分，见[第 11 章 E11-16](../../../../chapters/11_selection-guide.md#e11-16)）；`MIMO-WER` 允许不同参考说话人交错重排；`DI-cpWER` 仅作归属诊断，不宜用于正式排名。若两槽 CSS 无损输出三人对话 `a c` 与 `b`，其 `ORC-WER = 0`，直接当身份送入 `cpWER` 却产生 `2/3` 错误率。
- **CHiME 包装层控制流**：[`chime_utils/scoring/meeteval.py`](https://github.com/chimechallenge/chime-utils/blob/152882404f572d40769ef02bf91c5a9a9cfc9c78/chime_utils/scoring/meeteval.py) 对各场景 WER 取宏平均而非总词数微平均；`ignore_missing = False` 遇首场景缺文件会抛 `UnboundLocalError`，遇次场景缺文件则会沿用上一场景字典；规范化循环 `if words == words` 仅执行一次即退出。诊断脚本 [`audit_meeting_scoring_interfaces.py`](../../ch11/examples/audit_meeting_scoring_interfaces.py) 如实保留上述结果及缺少 `cy_levenshtein` Cython 扩展时的导入失败（见[`meeting_scoring_interfaces_current.json`](../../ch11/reports/meeting_scoring_interfaces_current.json)）。

**缺失会话守卫**。实调 [`apply_multi_file`](https://github.com/fgnt/meeteval/blob/6e3dc81284f2d6928f7ef9e620fd3b6906daa429/meeteval/io/seglst.py#L565) 核验五项会话集合边界：系统在困难会话输出静音时须显式写出空转写，不可靠删除文件缩小统计分母。

| 输入边界 | 固定分发函数 `apply_multi_file` 的行为 |
|---|---|
| 10 个参考会话缺 1 个假设（10%） | 返回全部 10 项；缺失假设补空 `SegLST` 并记录警告 |
| 2 个参考会话缺 1 个假设（50% > 0.1） | 超过默认缺失比例阈值 `0.1`，抛出 `ValueError` |
| 假设含参考中不存在的会话 | 默认抛出异常 |
| 上一情况但显式 `partial=True` | 仅处理参考会话交集，记录丢弃范围的警告 |
| 参考集合为空 | 抛出异常 |

<a id="meeting-kernel-contracts"></a>

#### 原生 C++ 词编辑核（levenshtein.h）的 13 组确定性契约

`[已实跑核验]` 锁定 [`levenshtein.h` 的 `overlaps`](https://github.com/fgnt/meeteval/blob/6e3dc81284f2d6928f7ef9e620fd3b6906daa429/meeteval/wer/matching/levenshtein.h#L94) 采用两条严格不等式 `a_begin < b_end && b_begin < a_end`：正时长区间仅端点相接（如 `[0, 1]` 与 `[1, 2]`）不重叠，而落在参考区间内部的零时长点时间戳（如 `[1.5, 1.5]` 位于 `[0, 3]` 内）满足重叠。[`time_constrained.py`](https://github.com/fgnt/meeteval/blob/6e3dc81284f2d6928f7ef9e620fd3b6906daa429/meeteval/wer/wer/time_constrained.py#L75-L102) 按字符数切分参考词区间，并将假设词收缩至中点（例如 `abc b` 在 0～4 s 切为参考 `[0, 3]`、`[3, 4]` 与假设点 `1.5`、`3.5`），避免假设拉长词区间套利（与[第 11 章 E11-17](../../../../chapters/11_selection-guide.md#e11-17) 互补）。

[`audit_meeting_kernel_contracts.py`](../../ch11/examples/audit_meeting_kernel_contracts.py) 直接包含未改动 `levenshtein.h` 并在临时目录原生编译执行 13 组确定性测试（插入、删除与替换代价均为 1），结果归档于 [`meeting_kernel_contracts_current.json`](../../ch11/reports/meeting_kernel_contracts_current.json)：

| 已分词输入与时间关系 | 普通错误数 | 固定时间核错误数 |
|---|---:|---:|
| 同词、完全分离 | 0 | 2 |
| 同词、仅端点相接（`[0, 1]` vs `[1, 2]`） | 0 | 2 |
| 同词、严格正重叠 | 0 | 0 |
| 异词、严格正重叠 | 1 | 1 |
| 异词、完全分离 | 1 | 2 |
| 空参考、假设两词 | 2 | 2 |
| 参考两词、空假设 | 2 | 2 |
| 双空 | 0 | 0 |
| 同两词、两段时间均完全分离 | 0 | 4 |
| 同词参考 `[0, 3]`，假设点 `1.5` 在内部 | 0 | 0 |
| 同词参考 `[0, 3]`，假设点 `0` 在左端点 | 0 | 2 |
| 同词参考 `[0, 3]`，假设点 `3` 在右端点 | 0 | 2 |
| 两词参考 `[0, 3]`、`[3, 4]`，同词假设点 `1.5`、`3.5` | 0 | 0 |

离线复跑命令（默认向标准输出打印 JSON，显式传 `--report` 时写入当前报告）：

```bash
.venv/bin/python -B -m codes.chapters.ch11.examples.audit_meeting_kernel_contracts \
  --report codes/chapters/ch11/reports/meeting_kernel_contracts_current.json
```

### 4.3 块长解耦、延迟预算与 MacBook Air 本机音频延迟实测归档

**异构块长解耦与教学预算联调**。多模块块长不同无需等待最小公倍数大块：16 kHz 下 10 ms 采集（160 点）、15 ms 处理（240 点）与 32 ms VAD（512 点）的最小公倍数为 7680 点（480 ms）。采用连续环形队列按各消费者需求就绪即调用，并记录每段决策对应的左闭右开采样区间，可把等待压缩至单模块步长级（字节、排队、VAD 预卷与统计门限练习见[第 10 章 §10.4.3](../../../../chapters/10_engineering-practice.md#sec-10-4-3)、[§10.8](../../../../chapters/10_engineering-practice.md#sec-10-8) 与[练习与音频手册](05_exercises_and_audio.md)）。

`[外部数据与硬件]` **MacBook Air 内置音频延迟实测归档**。为把软件延迟预算落到真实主机，本仓库在 [`ch10/examples/macbook_audio_latency/`](../../ch10/examples/macbook_audio_latency/README.md) 完整封存了 2026-11-12 的实机测量源码、回调日志与 SHA-256 清单。测试平台为 MacBook Air（Mac17,3，macOS 26.6.1），采用 Core Audio / PortAudio 19.7.0-devel 48 kHz 单麦双扬双工流。探测信号为 20 ms、900～4500 Hz 线性扫频，以归一化互相关（NCC）检出声学回采峰（无输出对照最大峰 `0.109`，有声首峰最低 `0.659`）：

| 测试项目与条件 | 有效测次 | 声学回采中位数（流内范围） | 回调时间戳估计中位数 | 关键工程观察 |
|---|---:|---:|---:|---|
| 128 点双工流声学回采 | 20 | 106.31 ms（106.31～106.31 ms） | — | 单条流极稳；另开 128 点流首峰为 105.60 ms，重开流起始配对可漂移 |
| 480 点双工流声学回采 | 20 | 115.73 ms（115.73～115.73 ms） | — | 块长由 2.67 ms 增至 10 ms，总回采中位数增加 9.42 ms |
| 同流转发：程序插入 60 ms 缓冲 | 16 | 165.60 ms（两次回采间隔） | 73.58 ms（ADC→DAC） | 含额外一程扬声器→麦克风传播与主机缓冲 |
| 同流转发：程序插入 100 ms 缓冲 | 16 | 205.60 ms（两次回采间隔） | 113.58 ms（ADC→DAC） | 16 对差值为 40.00～40.02 ms（时间戳差 40.00 ms）；15,314 次回调零状态标志 |

上述实测仅覆盖本机单麦短时负载，未外推至多麦同步或满载尾延迟。完整实验边界、只读校验脚本 `shasum -a 256 -c sha256.txt && python3 verify_timestamps.py` 与复跑命令，均载于 [MacBook Air 音频延迟实测说明](../../ch10/examples/macbook_audio_latency/README.md)。

---

<a id="distributed-network-deployment"></a>

## 5. 分布式无线阵列与时钟同步部署

多设备无线声学传感器网络（WASN）在单机阵列基础上叠加了三项新约束：节点间交换何种压缩信号、滤波器何时跨节点刷新，以及不同晶振的样本如何对齐到同一时间轴。算法推导详见[第 13 章](../../../../chapters/13_distributed-enhancement.md)，源码契约与复现脚本另见[前沿专题手册](06_frontier_and_verification.md#ch13-distributed)与[复现指南 §5.2](04_source_reproduction.md#distributed-reproduction)。

### 5.1 DANSE 与 `WOLA_DANSE1.m` 协同协议及拓扑/低秩扩展

`[源码静态核查]` / `[原理与文献索引]` 阅读 Bertrand & Moonen 2010 年两篇奠基论文（[Part I 顺序更新](https://homes.esat.kuleuven.be/~abertran/reports/09-65.pdf)与 [Part II 同时/异步更新](https://homes.esat.kuleuven.be/~abertran/reports/09-178.pdf)）时，须先统一两套符号：

| 物理含义 | DANSE Part I / II 原文 | 本书第 13 章 |
|---|---|---|
| 节点总数 | $J$ | $U$ |
| 每节点压缩广播维数 | $K$ | $Q$ |
| 共同潜在目标声源维数 | $Q$ | $S$ |

顺序收敛依赖精确满秩二阶统计与满秩目标变换 $\mathbf B_u$，且广播仅线性组合本地原始观测，不二次转发已融合远端信号。同时更新 $rS\text{-DANSE}^+$ 定理要求递减步长 $\alpha_i \to 0$ 且 $\sum \alpha_i = \infty$，工程常取的固定混合系数 `0.5 / 0.7` 属于经验松弛；参数异步更新仍以底层采样时钟同步为前提。

审读锁定作者脚本 [`WOLA_DANSE1.m` v1.4](https://github.com/AlexanderBertrandLab/Old_Code/blob/a24b73fcd2dc028659535d07bb08068b06108616/WOLA_DANSE1.m) 与[`upstream_distributed_contracts_current.json`](../../ch13/reports/upstream_distributed_contracts_current.json) 可总结四项控制流契约：

- **默认配置差异**：脚本无默认 `fs`，默认 `L = 512 * fs / 16000`、`mu = 1`、`alpha = 0.7` 且开启同时模式，不同于 [IWAENC 2010 论文](https://homes.esat.kuleuven.be/~abertran/reports/IWAENC10.pdf)实验配置（32 kHz、`mu = 5`、`alpha = 0.5`）。
- **外部广播滞后两帧**：每帧先用当前 `Wext` 广播，再向旧目标平滑，最后计算新目标，因此新目标权重在**第二个后续广播帧**才影响外发消息。
- **token 作用域与窗尾**：顺序 token 模式仅门控外部目标刷新，本地 `Wint` 仍逐帧更新；原文件未做对称 Hann 逐点 COLA 校正与尾部排空。
- **求逆与特征分解**：源码使用无加载 `inv` 与普通 `eig`，不等同于噪声白化 GEVD。

面向大规模拓扑、低秩噪声统计与采样率漂移，六类主要扩展方法各有明确适用前提：

| 扩展方法与原文 | 核心改动 | 成立前提与部署边界 |
|---|---|---|
| [TI-DANSE](https://homes.esat.kuleuven.be/~abertran/reports/15-87.pdf)（TSIPN 2017） | 树上融合 $\mathbf P_u = \mathbf W_{uu}\mathbf G_u^{-1}$ 并减去自身贡献，本地维数恒为 $M_u + Q$ | 需连通树、可逆变换与同样本精确求和；输出最优与参数坐标收敛须分开检查 |
| [GEVD-DANSE](https://ftp.esat.kuleuven.be/SISTA/abertran/reports/GEVD_DS_TSP2016.pdf)（TSP 2016） | 对 $(\mathbf R_{yy}, \mathbf R_{nn})$ 做噪声度量 GEVD，施加增益 $1 - 1/\lambda$ | 保留秩低于真实目标维数时收敛至低秩 GEVD 解而非全秩 LMMSE |
| [TI-GEVD-DANSE](https://ftp.esat.kuleuven.be/sista/pdidier/eusipco2024/eusipco24_pdidier_submission_v1.pdf)（EUSIPCO 2024） | 在树融合中引入局部 GEVD 与共同坐标规范化，抑制滤波器尺度漂移 | 同一变换须同步作用于协方差与滤波器；本书白化例沿用 2016 原文 $\lambda - 1$ |
| [TI-DANSE+](https://arxiv.org/html/2506.02797v2)（2025/2026 预印本） | 更新根保留各邻居分支部分和，并分析跨广播版本协方差重置 | 广播矩阵变更会改变接收坐标：可逆变换可按[第 13 章 E13-18](../../../../chapters/13_distributed-enhancement.md#e13-18) 同步转换旧协方差，否则须重置 |
| [SRO-DANSE](https://arxiv.org/html/2211.02489v2)（OJSP 2023） | 经跨帧相干漂移估计 SRO，联合分数相位与整数滑移及卷积 WOLA 近似 | 假设节点/声源静止与稳定 SRO，卷积近似仍具分析帧延迟 |
| [DWACD](https://ris.uni-paderborn.de/download/33807/48990/gburrek_icassp22.pdf)（ICASSP 2022） | 以短时活动窗双窗互谱追踪移动说话人场景下的晶振 SRO | 须将初始声学传播/启动错位（STO）与晶振漂移（SRO）分开建模 |

### 5.2 网络时钟协议（RTP / RFC 7273 / PTP / Dante）与有效负载预算

`[原理与文献索引]` **网络时间戳分层与硬件同步边界**。部署跨节点相干增强时，必须分清网卡到达时间、首样本 ADC 采样时间与预定播放时间三个测点：

- **RTP 与 RTCP（[RFC 3550 §5.1 / §6.4.1](https://www.rfc-editor.org/rfc/rfc3550.html#section-5.1)）**：RTP 序号逐包递增，媒体时间戳起点随机，跨节点裸时间戳不可直接相减，必须依赖 RTCP 发送报告中的 `(NTP, RTP)` 映射；RFC 3550 到达间隔抖动反映网络排队抖动，不可直接当作 ADC 晶振 ppm；序号缺口亦须结合包载荷与时间戳反推精确丢样数。
- **双时钟分离（[RFC 7273 §4～6](https://www.rfc-editor.org/rfc/rfc7273.html)）**：协议严格区分参考时钟 `ts-refclk` 与媒体采样时钟 `mediaclk`。操作系统墙钟经 PTP/IEEE 1588 校准，并不自动证明异步 USB/I2S 音频 ADC 晶振已硬件锁定至同一主钟。
- **Dante / AES67 平台边界**：Audinate 官方[时钟页](https://dev.audinate.com/GA/dante-controller/userguide/webhelp/content/clock_synchronization.htm)与[延迟页](https://dev.audinate.com/GA/dante-controller/userguide/webhelp/content/latency.htm)说明专用硬件通过 PTPv1（启用 AES67/RTP 时并用 PTPv2）与锁相环或外部字时钟锁定采样，接收延迟取 `max(tx, rx)`；而 Dante Virtual Soundcard 依赖宿主机时钟且需更大缓冲，无线 Wi-Fi UDP 节点更不具备该硬件同步契约。

**SRO 漂移尺度、包迹重放与有效负载预算**。以 16 kHz、100 ppm 晶振差为例，每秒多出 1.6 个样本，仅 **0.625 s** 即积累 1 个整样本偏移，而积累一个 512 点整帧移需约 320 s，不应把整帧周期当作忽略 SRO 的安全窗。公开三手机 LibriWASN 实录与 DUST 跨地点丢包重放归档于 [`dwacd_libriwasn.json`](../../ch13/reports/dwacd_libriwasn.json) 与 [`dust_and_local_udp.json`](../../ch13/reports/dust_and_local_udp.json)。

链路规划应先算纯有效负载再叠加协议头。下面以 4 节点 $U=4$、每节点 $M_u=3$ 麦、广播 $Q=1$ 路、16 kHz PCM16 为基准列出预算，完整算式见 [E13-09](../../../../chapters/13_distributed-enhancement.md#e13-09) 与 [E13-16](../../../../chapters/13_distributed-enhancement.md#e13-16)：

| 传输形式与拓扑 | 活跃流 / 边数 | 理论码率 | 关键工程开销与约束 |
|---|---:|---:|---|
| 单节点原始 3 麦 vs 压缩 1 路 PCM16 | 3 / 1 | 768 / 256 kbit/s | 换用 `float32` 码率翻倍 |
| 4 节点逐接收者单播（PCM16） | $U(U-1) = 12$ | 3.072 Mbit/s | 随 $U^2$ 增长，无线共享信道极易拥塞 |
| 4 节点原生广播/组播（PCM16） | $U = 4$ | 1.024 Mbit/s | 依赖链路层一次发送多点接收能力 |
| 4 节点树融合定向边（TI-DANSE） | $2(U-1) = 6$ | 1.536 Mbit/s | 另加 $Q \times Q$ `complex64` 矩阵更新（每次 $8Q^2$ B） |
| 单路 STFT `complex64`（512 FFT / 256 hop） | 1 | 1.028 Mbit/s | $257 \times 8 \times 62.5 = 128500$ B/s，为同路 PCM16 的 4 倍 |
| 单路 10 ms PCM16 + RTP/UDP/IPv4 | 1（100 包/s） | 288 kbit/s | 320 B 载荷 + 12 B RTP + 8 B UDP + 20 B IPv4 = 360 B（+12.5%），未含二层与重传 |

---

## 6. 工业部署验收核对表与跨章接口边界

将开源原型推向产品验收时，须把“已静态阅读源码”“已运行受限原生契约”与“已通过整机声学及实时验收”分层留档，避免跨层外推。

<a id="industrial-upstream-audit"></a>
<a id="industrial-controlled-contracts"></a>

### 6.1 五项固定源码契约与受限原生核验汇总

`[已实跑核验]` 本仓库通过 [`audit_industrial_contracts.py`](../../ch10/examples/audit_industrial_contracts.py) 与 [`audit_industrial_upstream_interfaces.py`](../../ch10/examples/audit_industrial_upstream_interfaces.py) 在隔离临时目录内对锁定上游工作树执行受限原生编译与 AST 契约核查。每次执行前后均核验 `origin`、完整提交、工作树洁净与许可证摘要，并输出严格有限 JSON 至 [`industrial_contracts_current.json`](../../ch10/reports/industrial_contracts_current.json) 与 [`industrial_upstream_interfaces_current.json`](../../ch10/reports/industrial_upstream_interfaces_current.json)，同时完整保留历史首跑报告：

| 固定对象 | 实际执行与输入 | 独立核对结果 | 代替项和未执行范围 |
|---|---|---|---|
| CMSIS-DSP Q15 FIR | 两个原 C 翻译单元、四抽头；半 LSB、负满幅、非对称整段 / 2+1+4 点分块 | 半 LSB 输出 `[0, 0, -1, -1, 0]`，饱和为 32767；逆序系数与逐项整数卷积一致 | 最小类型/结构头、受限 `__SSAT`；未运行 ARM 优化内核或板上周期 |
| SpeexDSP 噪声助手 | 原四函数 body 和原 `arch.h` 浮点宏；两个频点、上升/下降功率及最小值重启 | 硬标记 `[0, 1]`；噪声 `[2, 2]→[3, 2]→[2.5, 1.75]`；两最小值状态分别核对 | 自写驱动，未运行完整预处理器、FFT 或原 MCRA/IMCRA |
| WebRTC VAD 入口 | 原合法性及 Process 两个 body；四采样率 × 10/20/30 ms、六不合法输入 | 12 组合法；44.1 kHz、15 ms、空句柄、未初始化、空音频、0 长度均返回 −1；四路各调用 3 次 | 四 CalcVad 仅计数替身，最小初始化结构；不是实际语音判断或误报率 |
| RNNoise 演示程序 | 原完整 demo 主程序；1440、1457、479 及 0 点原始 PCM | 输出 960、960、0、0 点；首帧不写、尾 17 点不送；送入 float 的首值 1000 而非 1000/32768 | create/process/destroy 身份替身；未编译原增强核心、加载模型或测试其生命周期 |
| FastEnhancer 包装器 | 原 main AST；1000、16000、256、1 及 0 点，显式保存接收适配器 | 固定 256 点调用、cache 连续；先裁 256 点再取原长度；1000 点原打印分母 1280 | 加载、会话、计时、进度和保存均列替身；没有 ORT 模型推理或真实耗时 |

其中 Speex 算例（`beta = 0.25`、`beta_1 = 0.75`）确认 $0.4 \times 10 = 4$ 恰好等于最小值 4 时不置标记，最小值 `3.99` 时置标记，随后功率 `1 < 2` 在带标记下仍将第二频点拉低至 `1.75`，双最小值由 `[5, 7]` / 暂存 `[6, 4]` 加 `[3, 8]` 推得 `[3, 7]` / `[3, 4]` 并经重启 `[9, 2]` 推得 `[3, 2]` / `[9, 2]`。FastEnhancer 包装器中 0 点输入仍触发 1 次填充调用并打印 `0.625`，按新增源音频时长定义的真实 RTF 则记为 `null`。

离线复跑命令如下：涉及 `pystoi` 的脚本使用指向独立 SciPy 环境的可移植变量 `$PRA_VENV`，配套离线单元测试套件入口见[复现指南 §1](04_source_reproduction.md)：

```bash
.venv/bin/python -B -m codes.chapters.ch10.examples.audit_industrial_contracts \
  --report codes/chapters/ch10/reports/industrial_contracts_current.json
PYTHONDONTWRITEBYTECODE=1 "$PRA_VENV/bin/python" \
  codes/chapters/ch10/examples/audit_industrial_upstream_interfaces.py \
  --report codes/chapters/ch10/reports/industrial_upstream_interfaces_current.json
```

<a id="industrial-current-interface-contracts"></a>

### 6.2 当前复验边界、RTF 口径与上线前验收核对表

**源码预检范围与实际编译输入分离**。当前四份复验报告分别对应 [`industrial_contracts_current.json`](../../ch10/reports/industrial_contracts_current.json)、[`industrial_upstream_interfaces_current.json`](../../ch10/reports/industrial_upstream_interfaces_current.json)、[`industrial_interfaces_current.json`](../../ch10/reports/industrial_interfaces_current.json) 与 [`stk_delay_current.json`](../../ch10/reports/stk_delay_current.json)。报告将“预检候选成员”与“实际编译器 `.d` 依赖”严格分栏：三库原生构建预检 `137 / 19 / 362` 个普通文件，实际编译产生 `104` 份 `.d` 依赖、`149` 个上游输入、`2` 个构建生成头与 `190` 个系统头；STK 预检 `212` 个成员而仅编译 `2` 个上游 `.cpp` 实现。

对于 `libsoxr` 中未参与编译的符号链接与 `libsamplerate` 中行尾不同的 Win32 `.def` 导出文件，报告均单列排除原因；一旦 `.d` 依赖触及未核验文件即直接失败。稀疏选集存在差异（如 WebRTC `selection_mismatch`）亦如实保留，不以局部接口通过掩盖整体状态。

**实时因子（RTF）双口径区分**。累计 `rtf` 定义为声明窗口内纯处理耗时总和除以新增源音频时长总和，须与单帧服务耗时比 `frame_service_rtf` 及高分位数（P99 / P99.9 / 最大值）分开上报；若分子包含按帧节奏等待（pacing sleep），必须显式标注，不可与纯计算耗时混排。

**工业部署上线前六项验收核对表**（统计门禁与产品形态选型详见[第 10 章 §10.7](../../../../chapters/10_engineering-practice.md#sec-10-7) 与[第 11 章 §11.5](../../../../chapters/11_selection-guide.md#sec-11-5)）：

1. **采集与时钟域**：固定 host API、块长、通道次序与硬件时钟域；独立测量冷启动、热插拔、XRUN 恢复与多小时跨晶振漂移，禁止用空沙箱设备列表或同域内建设备代替异步测试。
2. **参考取点与 AEC 闭环**：确认所有系统播放均经过参考路径、模拟 PGA 不在参考之后随意跳变、未发生 OS 与应用双重 AEC 叠加，并分开留档线性残差与非线性抑制后输出。
3. **幅度尺度与跨块状态**：核清 `[-1, 1]` 浮点与 `int16` 标度（如 RNNoise 与 WebRTC VAD），验证整段与非整除分块一致性、会话级隐状态隔离、异常清零反例以及 EOF 尾部排空。
4. **定点精度与内存水位**：在目标芯片与编译宏下复核 Q15/BFP 截位与饱和、TFLM `tensor_arena` 高水位、ONNX Runtime CPU 回退节点及权重 blob 驻留内存峰值。
5. **实机延迟与节奏压力**：以硬件声学或电气环回校验端到端延迟，按真实帧周期注入节奏压力并同时记录逾期帧数、温控降频与功耗，而非仅看离线吞吐平均 RTF。
6. **客观评分与分母完整**：锁定评分模型摘要、裁剪区间、文本规范化幂等性与 `STOI/MeetEval` 失败哨兵，确保静音或失败会话保留在总分母中并与下游 ASR 及主观听测互证。
