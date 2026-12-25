# 麦克风阵列信号处理 · 从入门到工业实践

🌐 **简体中文** ｜ [English](README_EN.md)

一套面向初学者、算法研究者与音频系统工程师的双语开源教材与可运行实验台。全书从两麦动手体验与穿插式数学预备（第 0 章）起步，系统讲透**声源定位、波束形成、回声消除、盲去混响、语音分离与声源追踪**六大核心算法，再延伸至实时工程实现、终端选型验收，以及**声学成像、分布式无线阵列、空间可穿戴阵列与条件目标提取**四篇扩展专题。

**[🌐 在线交互教程站（可试听）](https://nanless.github.io/microphone-array-tutorial/site/)** ｜ **[🎧 6 大零安装互动实验室](https://nanless.github.io/microphone-array-tutorial/site/#course-labs)** ｜ **[🚀 15 分钟入门实验](https://nanless.github.io/microphone-array-tutorial/site/00a_quickstart.html)**（[Markdown](chapters/00a_quickstart.md)） ｜ **[📄 在线阅读 PDF（34.82 MiB · 1,667 页）](https://nanless.github.io/microphone-array-tutorial/dist/microphone-array-tutorial.pdf)**

**16 章正文 · 3 篇附录 · 360 道可运行练习 · 180 张编号图** · **340 条可试听音频（含 12 组真实人声听诊室）· 6 大浏览器实验室 · 129 个开源参考实现**

许可：[MIT 代码](LICENSE) · [CC BY-NC-SA 4.0 正文与插图](LICENSE-DOCS) ｜ 离线阅读：[最新 Release 离线包与 PDF](https://github.com/nanless/microphone-array-tutorial/releases/latest) · [本地离线简介页](assets/readme/course-intro.html)

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/readme/course-cover-still.svg">
  <img alt="麦克风阵列信号处理三步核心机制：左上方展示 −35° 目标语音 A 与 +30° 干扰 B 到达四麦线阵 M1 至 M4 的时间差；左下方展示四路错位波形经时延补偿与空频加权后合成增强输出；右侧极坐标波束方向图展示主瓣 0 dB 保真对准 A 并在 B 方向形成自适应空间零陷。" src="assets/readme/course-cover.svg">
</picture>

### 初次打开怎么体验？（3 步 10 分钟）

1. **先用耳朵听（2 分钟，零安装）**：打开[四麦波束实验室](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html)，切换单麦、对准 A 与对准 B，再把干扰切到 250 Hz 低音，直接听出小孔径阵列在低频为何难以抑噪。
2. **再听真实人声与房间实录（3 分钟，零安装）**：在[真实音频听诊室](https://nanless.github.io/microphone-array-tutorial/site/00a_quickstart.html#audio-real-audio-clinic)和 [LOCATA 15 麦实录](https://nanless.github.io/microphone-array-tutorial/site/#course-cases)里切换 A/B 音轨，对比定位、波束、回声消除与去混响的真实听感。
3. **最后跑通两麦代码（5 分钟，仅需 CPU）**：按下方 3 行命令运行两麦定位与降噪脚本，或在[15 分钟入门实验](https://nanless.github.io/microphone-array-tutorial/site/00a_quickstart.html)里跟着复现完整公式与数字结果。

---

## 3 行命令本地跑通（无需 GPU）

先确认本机 `python3 --version` 不低于 3.12（若默认版本偏低，第一行改用 `python3.13` 等已安装的新版解释器；Windows PowerShell 命令见[入门前哨](chapters/00a_quickstart.md)）。在仓库根目录运行：

```bash
python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch02_05_baselines
```

第二行输出两麦对照表：GCC-PHAT 测得来波方向 `+30.16°`（理论 `+30.00°`）、时延 `+58.59 μs`（理论 `+58.31 μs`），对齐平均后信噪比净增 `+3.02 dB`（贴近两麦 `+3.01 dB` 理论上限）；第三行打印第 2～5 章 STFT、定位与波束核心基线指标。

- **继续探索（题库、进阶基线与本地预览站）**：可追加运行第 0 章题表、第 6～9 章基线，或在本地启动支持音频拖动的交互站：

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises --list
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch06_09_baselines
.venv/bin/python scripts/serve_site.py --open
```

- **统一命令行用法**：全书各章练习脚本统一支持 `--list` 查看题表、`--exercise <ID>` 运行单题、`--en` 切换英文输出与 `--json` 导出结构化结果；两麦入门脚本还支持 `--angle`、`--spacing-cm`、`--snr-db` 调参与 `--save-dir <目录>` 导出试听音频（完整入口清单见 [`codes/chapters/README.md`](codes/chapters/README.md)）。
- **交互静态站（在线与本地同款）**：内置离线 MathJax 3.2.2 公式渲染、`⌘K` / `Ctrl+K` 全站检索、核心/完整轨道切换、正文悬浮符号释义，以及 340 条音频的同步 A/B 试听。

---

## 零安装先听为快：6 大浏览器实验室

全部实验室均在浏览器内直接运行，无需安装 Python，也不申请麦克风权限。克隆仓库后可在本地双击对应 HTML 离线打开，页内支持中英切换（或加 `?lang=en` 切至英文；详细参数见 [`assets/readme/lab/README.md`](assets/readme/lab/README.md)）：

| 交互实验室 | 可以亲手试什么 | 在线直达 | 本地双击运行（需克隆） |
| --- | --- | --- | --- |
| **四麦波束实验室** | 切换单麦、对准 A 与对准 B，把干扰改为 250 Hz 低音验证小孔径低频失效（高频残余 `< 0.01%`，250 Hz 残余 `82.1%`） | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html) | `assets/readme/lab/array-lab.html` |
| **DOA 定位沙盒** | 对比 GCC-PHAT、Bartlett/SRP 与 MUSIC 空间谱，观察多径反射与相干声源造成的假峰与坍缩 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html) | `assets/readme/lab/doa-lab.html` |
| **AEC 回声实验室** | 对比自适应收敛曲线、双讲冻结开关与功放削波失真，听懂回声漏网与双讲啃字的成因 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/aec-lab.html) | `assets/readme/lab/aec-lab.html` |
| **WPE 去混响实验室** | 调节混响时间、保护间隔 $\Delta$ 与预测阶数，观察 $\Delta$ 过小引发的目标语音自抵消 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/wpe-lab.html) | `assets/readme/lab/wpe-lab.html` |
| **多目标追踪沙盒** | 切换 CV 卡尔曼 / Langevin / IMM 运动模型与 GNN / JPDA 数据关联，点击画布注入反射野点，观察马氏门控与双人交叉身份切换 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html) | `assets/readme/lab/tracking-lab.html` |
| **全链路管线实验室** | 拆解级联延迟与实时因子（RTF）预算，试听耳机通透模式 2 ms 延迟引发的梳状滤波声染 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html) | `assets/readme/lab/pipeline-lab.html` |

---

## 真实音频听诊室与实录对比

### 真实音频听诊室（12 组 53 段真实人声与声学场景）

基于 AISHELL-3、LibriSpeech、OpenSLR SLR28 与 SADIE II 公开语料构建，可直接在网页端同步对比处理前后的真实听感（本地音频与许可说明见 [`assets/real_audio_clinic/`](assets/real_audio_clinic/) 与 [`NOTICE.txt`](assets/real_audio_clinic/NOTICE.txt)）：

- **快速直达试听**：[入门方位与降噪听诊](https://nanless.github.io/microphone-array-tutorial/site/00a_quickstart.html#audio-real-audio-clinic) · [回声消除（AEC）听诊](https://nanless.github.io/microphone-array-tutorial/site/06_aec.html#audio-real-audio-clinic) · [去混响（WPE）听诊](https://nanless.github.io/microphone-array-tutorial/site/07_wpe-dereverberation.html#audio-real-audio-clinic) · [实时工程听诊](https://nanless.github.io/microphone-array-tutorial/site/10_engineering-practice.html#audio-real-audio-clinic) · [全站 340 条音频总览](https://nanless.github.io/microphone-array-tutorial/site/#audio-assets)

### 真实多麦录音实测对比

- **[LOCATA 15 麦真实房间实录](https://nanless.github.io/microphone-array-tutorial/site/#course-cases)**（电平图见 [`levels.svg`](assets/readme/cases/locata/levels.svg)）：在真实混响房间双人交替讲话录音中，SRP-PHAT 估计说话人 A 为 `35°`（光学实测 `34.4°`）、说话人 B 为 `16°`（实测 `18.5°`）；300～3400 Hz 频带内，MVDR 加后滤波的总录音能量相对延迟求和在 B 单讲评分段低 **12.9 dB**、在 A 单讲评分段低 **1.5 dB**。
- **[DEMAND 16 麦自然环境实录](https://nanless.github.io/microphone-array-tutorial/site/02_basics-signal-model.html#audio-real-demand)**（说明见 [`codes/chapters/ch02/real_audio/README.md`](codes/chapters/ch02/real_audio/README.md)）：收录 10 秒 16 通道户外河流噪声及单麦、双麦、16 麦等权平均对比，直观检验空间相关性如何限制平均降噪收益。
- **可控失效边界合成库**：全书另配 279 段可精确复算的合成试听音轨（覆盖栅瓣、极性反相、双讲发散与 `100 ppm` 时钟漂移等典型失效边界），均可在[全站音频总览](https://nanless.github.io/microphone-array-tutorial/site/#audio-assets)在线试听，本地按章索引见 [`codes/chapters/README.md`](codes/chapters/README.md)。

---

## 为什么需要多支麦克风？六大核心问题一览

单支麦克风只记录一维声压起伏，目标人声、旁向干扰、墙面混响与设备外放混在同一条波形里。多支同步麦克风引入到达时间差与跨通道相位差，借此可以定位方向并选向拾音；做声学回声消除时，还需从播放链路回采与录音同步的参考信号。

| 核心模块 | 解决什么实际问题 | 物理线索与代表算法 | 输出与直达章节 |
| --- | --- | --- | --- |
| **声源定位（DOA）** | 说话人在哪个方向？反射为何会导致指错？ | 麦间到达时差与子空间正交性：GCC-PHAT、SRP-PHAT、MUSIC、ESPRIT | 方位角或空间坐标（不输出音频） · [第 4 章](chapters/04_doa-estimation.md) |
| **波束形成（Beamforming）** | 怎样尽量保住目标人声、压低其他方向干扰？ | 时延对齐（DSB）、噪声统计最优权重（MVDR/LCMV）、失真与抑噪权衡（MWF） | 增强后的单声道或双耳音频 · [第 5 章](chapters/05_beamforming.md) |
| **声学回声消除（AEC）** | 全双工通话时，怎样减除设备自己播出的回声？ | 同步播放参考与分区块频域自适应：NLMS、PBFDAF、APA、FDKF、双讲冻结 | 回声减弱后的近端语音 · [第 6 章](chapters/06_aec.md) |
| **盲去混响（WPE）** | 没有干净参考时，怎样削弱室内多次反射拖尾？ | 跳过保护间隔 $\Delta$ 的延迟线性预测与时变方差加权：离线/在线 WPE | 压低晚期混响的清晰语音 · [第 7 章](chapters/07_wpe-dereverberation.md) |
| **语音分离（Separation）** | 多人同时抢话时，怎样拆成各自独立的音轨？ | 跨频非高斯统计、活动先验与时频掩码：IVA、ILRMA、GSS、PIT、CSS | 分离后的多路说话人音轨 · [第 8 章](chapters/08_speech-separation.md) |
| **声源追踪（Tracking）** | 说话人边走边说或短暂停顿时，怎样稳住指向？ | 贝叶斯状态空间滤波与数据关联：Kalman、粒子滤波、IMM、轨迹状态机 | 平滑连续的角度轨迹与不确定度 · [第 9 章](chapters/09_source-tracking.md) |

---

## 全书结构、三档阅读制度与四类读者路线

全书正文采用统一的三档阅读标记，便于首遍通读聚焦主线：**无标小节**为核心主干（首遍必读）；**`[★★ 进阶选读]`**为算法变体与深化推导（首遍可跳过）；**`[★★★ 专题深化]`**依赖[附录 C](chapters/18_appendix-advanced-math.md)高阶数学工具（按需查阅）。

| 阶段 | 章节范围 | 核心内容 | 快速入口 |
| --- | --- | --- | --- |
| **入门与数学底座** | 导读、入门前哨、第 0～3 章 | 15 分钟两麦动手热身、5 站穿插式数学预备（关卡 1A/1B/2A/2B/2C）、分贝与双耳线索、声学传播与 STFT 空间协方差、六类阵列几何与混叠 | [导读](chapters/00_overview.md) · [入门前哨](chapters/00a_quickstart.md) · [第 0 章数学](chapters/00_math-foundations.md) · [01 问题定义](chapters/01_problem-definition.md) · [02 信号模型](chapters/02_basics-signal-model.md) · [03 阵列几何](chapters/03_array-geometry.md) |
| **六大核心算法** | 第 4～9 章 | DOA 定位、固定/自适应/掩码波束、主干与进阶双轨 AEC、WPE 去混响、盲分离/GSS/CSS 语音分离、多目标贝叶斯声源追踪 | [04 定位](chapters/04_doa-estimation.md) · [05 波束](chapters/05_beamforming.md) · [06 AEC](chapters/06_aec.md) · [07 WPE](chapters/07_wpe-dereverberation.md) · [08 分离](chapters/08_speech-separation.md) · [09 追踪](chapters/09_source-tracking.md) |
| **实时工程与选型** | 第 10～11 章 | 前端权威级联与参考取点、SRO 时钟同步与定点范围、坏麦降维、延迟算力功耗预算、四类终端帕累托选型与验收规格 | [10 工程实现](chapters/10_engineering-practice.md) · [11 选型与验收](chapters/11_selection-guide.md) |
| **四篇扩展专题** | 第 12～15 章 | 工业声学相机反卷积成像、低带宽分布式无线协同（DANSE）、全景声与可穿戴微阵列、条件目标提取与多人会议日志 | [12 声学成像](chapters/12_acoustic-imaging.md) · [13 分布式阵列](chapters/13_distributed-enhancement.md) · [14 可穿戴阵列](chapters/14_spatial-wearable-arrays.md) · [15 目标提取与日志](chapters/15_target-extraction-diarization.md) |
| **速查、排错与工具箱** | 附录 A / B / C（第 16～18 篇） | 全局统一符号与中英术语词典、文献挑战赛与工程排错表、关卡 3 进阶数学工具箱（$\mathrm{SO}(3)$ / Khatri–Rao / 凸优化 / 球谐） | [附录 A：符号术语](chapters/16_appendix-symbols-math.md) · [附录 B：排错练习](chapters/17_appendix-guide.md) · [附录 C：进阶数学](chapters/18_appendix-advanced-math.md) |

- **零基础入门读者**：先试玩[四麦波束实验室](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html)并完成[入门前哨](chapters/00a_quickstart.md)，再按[关卡 1A（§0.1）](chapters/00_math-foundations.md#sec-0-1)→[第 1 章](chapters/01_problem-definition.md)→[关卡 1B（§0.2）](chapters/00_math-foundations.md#sec-0-2)→[第 2～3 章](chapters/02_basics-signal-model.md)→[关卡 2（§0.3～§0.5）](chapters/00_math-foundations.md#sec-0-3)→[第 4～9 章核心主干](chapters/04_doa-estimation.md)循序推进。
- **算法与科研读者**：从[第 0 章 §0.6 数学检索表](chapters/00_math-foundations.md#sec-0-6)和[第 2 章信号模型](chapters/02_basics-signal-model.md)切入，精读第 4～9 章全轨与第 12～15 章，遇到高阶矩阵或球谐推导直查[附录 C](chapters/18_appendix-advanced-math.md)与[附录 B 文献地图](chapters/17_appendix-guide.md#sec-17-2)。
- **嵌入式与实时音频工程师**：先看[在线工程专题总览](https://nanless.github.io/microphone-array-tutorial/site/#course-engineering)，再直达[第 6 章核心主干](chapters/06_aec.md)、[第 10 章实时工程](chapters/10_engineering-practice.md)、[附录 B 工程排错表](chapters/17_appendix-guide.md#sec-17-4)及[工业部署源码研究手册](codes/chapters/ch00/research/03_industrial_deployment.md)。
- **系统架构与产品选型负责人**：先看[第 11 章选型与验收](chapters/11_selection-guide.md)锁定延迟、孔径、算力与认证硬约束，再回查[第 3 章阵列几何](chapters/03_array-geometry.md)、[第 5 章波束权衡](chapters/05_beamforming.md)与对应终端扩展专题（第 12～15 章）。

---

## 仓库资源地图与许可

- **全书轻导读与插图地图**：[`chapters/00_overview.md`](chapters/00_overview.md)
- **按章代码入口与配套音频清单**：[`codes/chapters/README.md`](codes/chapters/README.md)
- **真实音频听诊室（12 组 53 段真实音频）**：[`assets/real_audio_clinic/`](assets/real_audio_clinic/)（清单 [`MANIFEST.json`](assets/real_audio_clinic/MANIFEST.json) · 来源与许可 [`NOTICE.txt`](assets/real_audio_clinic/NOTICE.txt)）
- **算法覆盖矩阵（公式 ↔ 代码 ↔ 测试 ↔ 上游）**：[`codes/chapters/ch00/COVERAGE.md`](codes/chapters/ch00/COVERAGE.md)
- **上游开源实现与工业部署研究手册（6 篇）**：[`codes/chapters/ch00/research/README.md`](codes/chapters/ch00/research/README.md)
- **上游锁表与离线源码说明**：[`codes/chapters/ch00/upstream/README.md`](codes/chapters/ch00/upstream/README.md)
- **插图生成、静态站点与 PDF 构建手册**：[`scripts/README.md`](scripts/README.md)
- **第三方代码与公开数据集署名**：[`codes/chapters/ch00/THIRD_PARTY.md`](codes/chapters/ch00/THIRD_PARTY.md)
- **协作者规范与完整英文版**：[`AGENTS.md`](AGENTS.md) · [`README_EN.md`](README_EN.md) · [`chapters_en/`](chapters_en/00_overview.md) · [`dist/microphone-array-tutorial-en.pdf`](dist/microphone-array-tutorial-en.pdf)

本仓库原创软件代码与脚本采用 [MIT 许可证](LICENSE)，原创教材正文、研究手册与教学插图采用 [CC BY-NC-SA 4.0 许可证](LICENSE-DOCS)；引用的第三方源码片段与公开声学数据集均保留各自原始许可条款。

---

<details>
<summary><strong>开发者验证与构建（单元测试、门禁检查与站点/PDF 重建）</strong></summary>

以下命令面向维护者与贡献者，在仓库根目录使用 `.venv` 执行（完整跨平台与可选验证条件见 [`scripts/README.md`](scripts/README.md#optional-verification)）：

```bash
# 1. 运行第 0 章及全仓教学代码单元测试
.venv/bin/python -m unittest discover -s tests -p 'test_codes_ch00*.py' -v
.venv/bin/python -m unittest discover -s tests -p 'test_codes*.py' -v

# 2. 核验双语顶栏、前端与实验室资产、听诊室、正文文风及全量发布门禁
.venv/bin/python scripts/language_bars.py --check
.venv/bin/python scripts/frontend_check.py --ci --require-all
.venv/bin/python scripts/labs/build_labs.py --check
.venv/bin/python scripts/make_real_audio_clinic.py --check
.venv/bin/python scripts/style_lint.py --strict --layer1-audit
.venv/bin/python scripts/style_lint.py --en --strict --layer1-audit
.venv/bin/python scripts/quality_check.py
.venv/bin/python scripts/quality_check_en.py

# 3. 重建中英文静态站点与标签化 A4 合订本 PDF
.venv/bin/python scripts/build_site.py && .venv/bin/python scripts/build_site_en.py
.venv/bin/python scripts/build_pdf.py && .venv/bin/python scripts/build_pdf_en.py
```

</details>
