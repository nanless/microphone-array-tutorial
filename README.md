# 麦克风阵列信号处理 · 从入门到工业实践

🌐 **简体中文** ｜ [English](README_EN.md)

一套面向初学者、算法研究者与音频系统工程师的双语开源教程与可运行实验台。初次接触阵列时，可以先在浏览器里听四支麦克风怎样选择方向，再用 **15 分钟入门前哨**跑通两麦定位与降噪。第 0 章按关卡 1A、1B、2 补齐先修知识，附录 C 的关卡 3 可按需查阅。正文讲解**声源定位、波束形成、回声消除、盲去混响、语音分离与声源追踪**六大核心算法，进而落地到实时时钟同步、延迟预算、选型验收，以及**声学成像、分布式无线阵列、空间可穿戴阵列与条件目标提取**四篇前沿专题。

**[🚀 15 分钟快速上手](chapters/00a_quickstart.md)** · **[在线交互式课程站 →](https://nanless.github.io/microphone-array-tutorial/)** · **[▶ 零安装 4 麦实验室](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html)** · **[🔊 15 麦实录试听](https://nanless.github.io/microphone-array-tutorial/site/#course-cases)** · **[合订本 PDF](dist/microphone-array-tutorial.pdf)** · [全书导读目录](chapters/00_overview.md) · **[English Edition](README_EN.md)**

**16 章正文 · 3 篇附录 · 360 道可运行练习 · 126 张编号图** · **283 段配套 WAV 音频** · **129 项上游 Git 来源索引**（另附 [15 分钟入门前哨](chapters/00a_quickstart.md) 与按需进阶 [附录 C：数学工具箱](chapters/18_appendix-advanced-math.md)）

代码采用 MIT 许可，正文与插图采用 CC BY-NC-SA 4.0 许可。在[最新版发布页](https://github.com/nanless/microphone-array-tutorial/releases/latest)可下载网页 ZIP、合订本 PDF 和运行练习所需的源码压缩包。解压网页 ZIP 后，打开 `site/index.html` 即可离线阅读正文和试听。网页公式需要联网加载 MathJax，离线阅读公式可使用 ZIP 内的合订本 PDF。

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/readme/course-cover-still.svg">
  <img alt="麦克风阵列信号处理三步核心机制：左上方展示 −35° 目标语音 A 与 +30° 干扰 B 到达四麦线阵 M1 至 M4 的时间差；左下方展示四路错位波形经时延补偿与空频加权后合成增强输出；右侧极坐标波束方向图展示主瓣 0 dB 保真对准 A 并在 B 方向形成自适应空间零陷。" src="assets/readme/course-cover.svg">
</picture>

---

## 3 行命令本地跑通（无需 GPU）

如果还没有源码，从[最新版发布页](https://github.com/nanless/microphone-array-tutorial/releases/latest)下载 `Source code (zip)` 并解压。在包含 `requirements.txt` 的目录打开终端。

下面三行适用于 macOS 和 Linux。先运行 `python3 --version`，如低于 3.12，第一行改用已安装的新版解释器，例如 `python3.13`。Windows PowerShell 命令见[入门前哨](chapters/00a_quickstart.md)。

```bash
python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
.venv/bin/python -m unittest discover -s tests -p 'test_codes_ch00*.py' -v
```

第二行会打印第 0 章练习结果。第三行的测试输出以 `OK` 结束时，入门自检通过。跨平台检查和完整回归的运行条件见[测试说明](scripts/README.md#optional-verification)。

想继续跑跨章空间定位、波束形成、回声消除与追踪基线，可再运行：

```bash
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch02_05_baselines
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch06_09_baselines
```

---

## 为什么需要多支麦克风？六大核心问题一览

单支麦克风只能记录声压随时间的一维起伏，目标人声、旁向干扰、墙面混响和设备自身喇叭的回声全部叠在同一条波形里。多支同步麦克风提供到达时差和跨通道相位差，可用于定位和选向拾音。做声学回声消除时，设备还要从播放链路另行取得与录音同步的参考信号。

| 核心模块 | 解决什么实际痛点 | 依赖的物理线索与代表算法 | 交付输出与直达章节 |
| --- | --- | --- | --- |
| **声源定位（DOA）** | 说话人在哪个方向？多径反射下为何会指错？ | 麦间到达时差与子空间正交性：GCC-PHAT、SRP-PHAT、MUSIC、ESPRIT | 方位角或在几何允许时估计空间坐标 · [第 4 章](chapters/04_doa-estimation.md) |
| **波束形成（Beamforming）** | 怎样尽量保留目标方向的人声，同时压低其他方向的干扰？ | 按到达时差对齐信号（DSB）、按噪声统计优化权重（MVDR、LCMV 等）、在语音失真与残余噪声之间取舍（MWF） | 增强后的单路或双耳音频 · [第 5 章](chapters/05_beamforming.md) |
| **声学回声消除（AEC）** | 全双工通话中，怎样减弱设备自己播出的声音在麦克风里的回声？ | 同步播放参考回采与分块频域自适应：NLMS、PBFDAF、APA、FDKF、双讲冻结（**支持主干/进阶双轨选读**） | 播放回声减弱后的近端语音 · [第 6 章](chapters/06_aec.md) |
| **盲去混响（WPE）** | 没有干净参考信号时，怎样削弱房间多次反射拖尾？ | 跳过保护间隔 $\Delta$ 的多通道延迟线性预测与时变方差加权：离线/在线 WPE，另对比已知路径 MINT 逆滤波 | 压低晚期混响的清晰语音 · [第 7 章](chapters/07_wpe-dereverberation.md) |
| **语音分离（Separation）** | 多人同时抢话（鸡尾酒会问题）时怎样拆成独立音轨？ | 非高斯跨频共变、活动先验与时频掩码：IVA、ILRMA、GSS、PIT、连续流拼接 CSS | 分离后的多路说话人音轨 · [第 8 章](chapters/08_speech-separation.md) |
| **声源追踪（Tracking）** | 说话人边走边说、停顿静默时，怎样稳住自适应波束？ | 状态空间贝叶斯递推与数据关联：Kalman、粒子滤波、IMM、轨迹确认与退役状态机 | 连续平滑的角度轨迹与不确定度 · [第 9 章](chapters/09_source-tracking.md) |

---

## 本书的四个教学设计亮点

- **15 分钟快速上手 + 四级渐进数学阶梯**：先用[入门前哨](chapters/00a_quickstart.md)建立直觉并运行一个两麦定位与降噪示例；再按[第 0 章](chapters/00_math-foundations.md)的**关卡 1A（三维实向量与分贝）→ 关卡 1B（复相量与 STFT）→ 关卡 2（协方差、特征分解与最优滤波）**循序解锁主线章节，把三维刚体旋转、Khatri–Rao、凸/MM 优化与球谐函数等**关卡 3**高阶工具独立归档于[附录 C](chapters/18_appendix-advanced-math.md)按需查阅，入门零劝退。
- **39 张概念与难题可视化证明图（图 88～126）+ 不跳步推导**：全书 **126 张编号图**均由确定性脚本生成，其中图 88～126 专门把复相量旋转、导向矢量锥面、空间混叠栅瓣、MVDR 椭球相切、PBFDAF 分块重叠与 WPE 保护间隔画成一眼看懂的几何图示；正文硬核推导均采用“物理直觉 → 2 维手算小例 → 零跳步展开 → 图形核对 → 失效边界”五步拆解。
- **第 6 章双轨导览 + 283 段音频专讲“什么时候会失效”**：体量最大的[第 6 章（AEC）](chapters/06_aec.md)提供“核心主干 / `[★★ 进阶选读]`”双轨路线，首读即可直通落地；配套 **32 套清单、283 段 WAV**专门复现高频栅瓣、相干反射假峰、导向失配自消、低频噪声放大、AEC 双讲发散与 100 ppm 时钟频偏（SRO）等真实失效场景。
- **360 道纯 NumPy 复算 + 从仿真直通量产与开源生态**：六大任务都有可运行的 NumPy 教学基线和手算练习；[第 10 章](chapters/10_engineering-practice.md)与[第 11 章](chapters/11_selection-guide.md)核算端到端延迟、定点动态范围、MACs 与帕累托验收规格，并配 [6 篇源码研究手册](codes/chapters/ch00/research/README.md)对照 WebRTC AEC3、SpeexDSP 与 `nara_wpe` 等实现。[上游索引](codes/chapters/ch00/upstream/README.md)列出 129 项 Git 来源，包括仅登记来源的条目。

---

## 先听为快：两个无需安装环境的在线实验

1. **[15 麦真实混响房间定位与 MVDR 波束对比](https://nanless.github.io/microphone-array-tutorial/site/#course-cases)**。切换 A、B 的 SRP-PHAT 空间扫描图，比较 LOCATA 房间实录的定位估计和光学实测方向。A 的估计为 35°，实测为 34.4°。B 的估计为 16°，实测为 18.5°。再同步试听单麦原始录音、15 路延迟求和与 MVDR 加后滤波。在 300～3400 Hz 频带内，MVDR 加后滤波的总录音能量相对延迟求和在 B 单讲评分段低 **12.9 dB**，在 A 单讲评分段低 **1.5 dB**。
2. **[四支麦，听哪边？零安装浏览器波束实验室](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html)**（离线说明见 [`assets/readme/lab/`](assets/readme/lab/README.md)）：在网页中实时切换单麦、对准左边 A 与对准右边 B，再把右侧干扰一键切成 **250 Hz 低音**——保持对准 A，先听由 3 kHz 和 5 kHz 组成的 B，再听 250 Hz 的 B。相对单麦，前者保留 **不到 0.01%** 的能量，后者保留 **82.1%**。

---

## 全书结构与按背景选读路线

| 阶段 | 章节范围 | 核心内容 | 快速入口 |
| --- | --- | --- | --- |
| **热身与渐进底座** | 导读、入门前哨、第 0～3 章 | 15 分钟两麦动手热身、主线数学关卡 1A、1B、2、信噪比与双耳线索、远近场传播与 STFT 空间协方差、线/圆/球/稀疏阵几何极限 | [导读](chapters/00_overview.md) · [入门前哨](chapters/00a_quickstart.md) · [第 0 章数学](chapters/00_math-foundations.md) · [01](chapters/01_problem-definition.md) · [02](chapters/02_basics-signal-model.md) · [03](chapters/03_array-geometry.md) |
| **六大核心算法** | 第 4～9 章 | DOA 定位、固定/自适应/神经波束形成、双轨制线性与混合 AEC、WPE 去混响、盲分离/GSS/CSS 分离、多目标贝叶斯声源追踪 | [04 定位](chapters/04_doa-estimation.md) · [05 波束](chapters/05_beamforming.md) · [06 AEC](chapters/06_aec.md) · [07 WPE](chapters/07_wpe-dereverberation.md) · [08 分离](chapters/08_speech-separation.md) · [09 追踪](chapters/09_source-tracking.md) |
| **实时工程与选型** | 第 10～11 章 | 前端级联与参考取点、SRO 时钟同步、通道标定与坏麦降维、定点算力功耗预算、四类终端帕累托选型与可执行验收规格 | [10 工程实现](chapters/10_engineering-practice.md) · [11 选型与验收](chapters/11_selection-guide.md) · [在线工程面板](https://nanless.github.io/microphone-array-tutorial/site/#course-engineering) |
| **四篇前沿专题** | 第 12～15 章 | 工业声学相机反卷积成像（DAMAS/CLEAN-SC）、低带宽分布式无线协同（DANSE）、全景声与可穿戴微阵列、条件目标提取与多通道会议日志 | [12 声学成像](chapters/12_acoustic-imaging.md) · [13 分布式阵列](chapters/13_distributed-enhancement.md) · [14 可穿戴阵列](chapters/14_spatial-wearable-arrays.md) · [15 目标提取与日志](chapters/15_target-extraction-diarization.md) |
| **速查、排错与进阶工具箱** | 附录 A / B / C（第 16～18 篇） | 全局统一符号与公式速查、文献挑战赛地图与全链路排障树、关卡 3 进阶数学工具箱（$\mathrm{SO}(3)$ / Khatri–Rao / 凸优化 / 球谐函数） | [附录 A：符号公式](chapters/16_appendix-symbols-math.md) · [附录 B：排错练习](chapters/17_appendix-guide.md) · [附录 C：进阶数学](chapters/18_appendix-advanced-math.md) |

- **入门读者**。从[15 分钟入门前哨](chapters/00a_quickstart.md)和[四麦实验室](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html)开始。学完[关卡 1A](chapters/00_math-foundations.md#sec-0-1)就可以读[第 1 章](chapters/01_problem-definition.md)。再用[关卡 1B](chapters/00_math-foundations.md#sec-0-2)准备[第 2 章信号模型](chapters/02_basics-signal-model.md)和[第 3 章阵列几何](chapters/03_array-geometry.md)。学过[关卡 2](chapters/00_math-foundations.md#sec-0-3)后，进入[声源定位](chapters/04_doa-estimation.md)和[波束形成](chapters/05_beamforming.md)。
- **算法与科研读者**：从[第 0 章 §0.6 数学检索表](chapters/00_math-foundations.md#06-全书数学检索表与基础练习)与第 2 章统一记号切入，直奔第 4～9 章、第 12～15 章，遇到高阶推导按需跳转[附录 C](chapters/18_appendix-advanced-math.md)与[附录 B 文献地图](chapters/17_appendix-guide.md#172-领域地图教材会议期刊与挑战赛)。
- **音频硬件与嵌入式工程师**：直达[第 10 章工程实践](chapters/10_engineering-practice.md)、[第 11 章选型指南](chapters/11_selection-guide.md)、[附录 B 故障排查表](chapters/17_appendix-guide.md#174-常见问题与调试指南)与[工业部署源码手册](codes/chapters/ch00/research/03_industrial_deployment.md)。

---

## 仓库资源地图与许可

- **按章查找教学代码与 283 段音频清单**：[`codes/chapters/README.md`](codes/chapters/README.md)
- **算法覆盖矩阵（正文公式 ↔ 教学核 ↔ 测试 ↔ 上游实现）**：[`codes/chapters/ch00/COVERAGE.md`](codes/chapters/ch00/COVERAGE.md)
- **上游开源实现与工业部署研究手册（6 篇）**：[`codes/chapters/ch00/research/README.md`](codes/chapters/ch00/research/README.md)
- **上游锁表与离线源码获取说明**：[`codes/chapters/ch00/upstream/README.md`](codes/chapters/ch00/upstream/README.md)
- **126 张插图、静态课程站与标签化 A4 合订本 PDF 构建说明**：[`scripts/README.md`](scripts/README.md)
- **第三方代码、公开数据集署名与许可边界**：[`codes/chapters/ch00/THIRD_PARTY.md`](codes/chapters/ch00/THIRD_PARTY.md)
- **协作者规范与完整英文版**：[`AGENTS.md`](AGENTS.md) · [`README_EN.md`](README_EN.md) · [`chapters_en/`](chapters_en/00_overview.md) · [`dist/microphone-array-tutorial-en.pdf`](dist/microphone-array-tutorial-en.pdf)

本仓库原创软件代码与脚本采用 [MIT 许可证](LICENSE)，原创教材正文、研究手册与教学插图采用 [CC BY-NC-SA 4.0 许可证](LICENSE-DOCS)；随仓引用的第三方源码片段与公开声学数据集均严格保留各自原始许可条款。
