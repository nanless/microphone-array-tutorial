🌐 **简体中文** ｜ [English](frontiers_EN.md)

> **Layer 4 活体生态年鉴（不入印刷卷）** ｜ [生态年鉴目录](README.md) ｜ [Layer 2 进阶深度手册](../deep-dives/README.md)
>
> **核验日期：2026-12-25** ｜ **更新机制：季度滚动更新（每年 Q1 / Q2 / Q3 / Q4 末核验并滚动修订，与印刷卷正文解耦）**

---

# 麦克风阵列活体生态年鉴：前沿动态、硬件 BOM、标准追踪与开源治理

本年鉴属于全书 **Layer 4 易变生态层（半衰期约 3～18 个月）**，**不进入正式印刷分卷**，专门承接随年份快速演化的四大活体资产：第一，国际挑战赛历与前沿动态，覆盖 DCASE、CHiME、URGENT、Clarity、AEC Challenge 与 Full-Duplex-Bench，并设 AEC 与 WASN 专题；第二，商用音频 DSP / NPU 芯片料号、九大工业终端预算与美元 BOM 典型区间；第三，3GPP IVAS / TS 26.131–132、Teams Rooms v5.0+、ITU-T 与 ETSI 2026 标准版次追踪；第四，核心开源工具库矩阵及本仓 129 个 Git 上游仓与 2 个归档源的长期维护契约。

---

## 一、2024–2027 研究前沿与挑战赛赛历

### 1.1 国际挑战赛最新赛历与基线（DCASE / CHiME / URGENT / Clarity / AEC）

| 挑战赛与届次 | 核心赛道与硬件设置 | 评测指标与代表基线口径 | 关键状态与核验要点（截至 2026-12-25） |
|---|---|---|---|
| **DCASE Task 3（2023–2026）** | 2023 [STARSS23](https://dcase.community/challenge2023/task-sound-event-localization-and-detection-evaluated-in-real-spatial-sound-scenes)（方向）；2024 [3D SELD+SDE](https://dcase.community/challenge2024/task-audio-and-audiovisual-sound-event-localization-and-detection-with-source-distance-estimation)（增距离）；2025 [Stereo-SELD](https://dcase.community/challenge2025/task-stereo-sound-event-localization-and-detection-in-regular-video-content)（2 麦立体声 + $100^\circ$ 视频 + 画内/画外）；2026 [SAI-SELD / STAIRS26](https://dcase.community/challenge2026/task-semantic-acoustic-imaging-for-sound-event-localization-and-detection-from-spatial-audio-and-audiovisual-scenes)（4 麦重构 $360^\circ\times 180^\circ$ 语义声图） | 2024 冠军 USTC NERC-SLIP（[`2501.10755`](https://arxiv.org/abs/2501.10755)）与 SELD-Mamba（[`2408.05057`](https://arxiv.org/abs/2408.05057)）；2025 代表 USTC-NERCSLIP（[`2507.12042`](https://arxiv.org/abs/2507.12042)）与 CLAP+OWL-ViT（[`2509.06598`](https://arxiv.org/abs/2509.06598)）；2026 Track A 第 1 名 **SAID**（[`2609.31492`](https://arxiv.org/abs/2609.31492)，Macro mAP `0.1080`、Macro Pearson $r=0.3962$） | [DCASE 2026](https://dcase.community/challenge2026/) 已于 2026-06-15 截稿并于 2026-07-01 [公布结果](https://dcase.community/articles/dcase2026-challenge-results-published)；STAIRS26 标志 SELD 与声学成像正式合流 |
| **CHiME-8（2024）** | Task 1 DASR（跨 4 库异构阵）；Task 2 [NOTSOFAR-1](https://www.chimechallenge.org/challenges/chime8/task2/rules)（单设备单麦 SC 或 7 麦 MC，[`2401.08887`](https://arxiv.org/abs/2401.08887)）；Task 3 MMCSG（Aria 眼镜） | 统一采用 [tcpWER](https://www.chimechallenge.org/challenges/chime8/task1/submission)（5 s collar）；DASR 冠军 STCON Eval Macro `20.24% / 19.86%`（[`2410.13411`](https://arxiv.org/abs/2410.13411)）；NOTSOFAR-1 多通道 USTC-NERCSLIP 达 `10.8%`～`22.2%`（基线 `41.4%`，[`2409.02041`](https://arxiv.org/abs/2409.02041)） | 已结项；持续作为阵列无关远场会议转写核心公开基准 |
| **CHiME-9（2025–2026）** | Task 1 [MCoRec](https://www.chimechallenge.org/challenges/chime9/task1/rules)（单室 8 人 4 组并行 $360^\circ$ 视听，[`2510.23276`](https://arxiv.org/abs/2510.23276)）；Task 2 [ECHI](https://www.chimechallenge.org/challenges/chime9/task2/rules)（Aria 7 麦眼镜 + 4 麦助听器真实餐厅 29 h，**$\le 20\ \mathrm{ms}$ 因果低延迟**） | MCoRec 逐人算 $(\mathrm{WER}+1-F_1)/2$；ECHI 官方基线为因果多通道 TF-GridNet（[`2609.26306`](https://arxiv.org/abs/2609.26306)），联合 STOI / PESQ / HASPI 与人工听测排名 | 已结项；两赛道延迟与模态口径截然不同，榜单不可混排 |
| **CHiME-10（2026–2027）** | [官方任务页](https://www.chimechallenge.org/challenges/chime10/index)设三项任务：ECHI-2（多模态眼镜辅听）、URGENT 通用增强联合赛道、SG-TSE（智能眼镜目标提取） | 分任务执行低延迟听测、多退化通用增强与穿戴式目标提取 | [官方日程页](https://www.chimechallenge.org/challenges/chime10/dates)计划 2027-02-04 开放数据与基线，提交窗口暂定 2027 年 8～9 月 |
| **URGENT（2024–2026）** | 跨 $8$～$48\ \mathrm{kHz}$ 通用语音增强：2024（[`2406.04660`](https://arxiv.org/abs/2406.04660) / [`2506.01611`](https://arxiv.org/abs/2506.01611)）→ **2025** 扩至 7 类退化 × 5 语种 × 60k h（[`2505.23212`](https://arxiv.org/abs/2505.23212)）→ 2026 拆 Track 1 通用 SE 与 Track 2 SQA（Uni-VERSA，[`2601.13531`](https://arxiv.org/abs/2601.13531)） | 13+ 项复合排名，涵盖 PESQ / POLQA / ESTOI / SI-SDR / WER、DNSMOS / UTMOS 与人工 MOS；证实判别保真最优、判别+流匹配混合听感占优、纯生成存在语种音素幻觉 | URGENT 2025 已结项；2026 与 CHiME-10 合流进入统一多退化评测周期 |
| **Clarity CEC / CPC（2021–2025）** | 双耳 6 麦 BTE 助听器增强（CEC1–3）与可懂度预测（CPC），**硬性因果延迟 $\le 5\ \mathrm{ms}$**；CEC3 接入真实 HOA RIR 与实测头动录音 | 以 **HASPI v2 / HASQI v2 / MBSTOI** 与听障盲测计分；CEC2 冠军 WavLab E009（5 ms 因果 TF-GridNet）将 HASPI 由 ~`0.25` 推至 `0.85`～`0.966`（[`2302.07928`](https://arxiv.org/abs/2302.07928) / [`2311.14490`](https://arxiv.org/abs/2311.14490)） | CEC3 三轨数据于 Zenodo 以 CC BY 4.0 开放；持续作为 $\le 5\ \mathrm{ms}$ 助听器黄金基准 |
| **ICASSP AEC-Challenge & Full-Duplex-Bench** | Microsoft AEC Challenge（2021–2023，48 kHz、$>10000$ 真机、$\le 20\ \mathrm{ms}$）与 **Full-Duplex-Bench**（v1/v1.5，全双工语音大模型插话打断） | AEC 联合 P.808 MOS / AECMOS / WAcc；Full-Duplex-Bench 量化停止延迟、Yield vs Keep 分类与重叠语义保持（详见 [§1.3](#sec-aec-frontiers)） | 2021–2023 AEC 赛已结项；Full-Duplex-Bench 已成全双工语音大模型前端核心标尺 |

### 1.2 九大前沿研究方向速览（2024–2027）

| 前沿方向 | 核心痛点与技术动作 | 代表方法 / 基准 | 关键前提与失效边界 |
|---|---|---|---|
| **1. 预训练大模型后端** | 以 GSS / 统计波束洗净远场混响叠讲，再接 Whisper / WavLM 识别后端（[CHiME-7/8 综述](https://arxiv.org/abs/2507.18161)） | Whisper / WavLM + GSS、MOVER（[`2508.05055`](https://arxiv.org/abs/2508.05055)） | 前端与大模型互补而非替代；对比须锁定解码器、日志与文本归一化 |
| **2. 阵列无关系统** | 不写死阵元坐标与通道数，统一处理异构多设备会议（[CHiME-8 DASR](https://www.isca-archive.org/chime_2024/cornell24_chime.pdf)） | ESPnet / NeMo 基线、TAC / [VarArray](https://doi.org/10.1109/ICASSP43922.2022.9746876)、FlexIO（[`2510.21485`](https://arxiv.org/abs/2510.21485)） | 跨设备泛化仍受时钟同步与训练语料覆盖制约；复制通道会改变 TAC 均值权重 |
| **3. 目标说话人提取（TSE）** | 凭声纹、唇动、距离气泡或被动微结构提取单一目标，支持多线索组合 | [TEA-PSE 3.0](https://arxiv.org/abs/2303.07704)、[CIENet](https://arxiv.org/abs/2402.17146)、[SonicSieve](https://arxiv.org/abs/2504.10793v3)、[Falcon](https://arxiv.org/abs/2610.32749)（0.5M 流式 AV-TSE） | 物理微结构依赖配套壳体与匹配数据，纯软件无法复现；视觉遮挡需动量或声纹兜底回退 |
| **4. 生成式语音增强与去混响** | 用扩散、薛定谔桥或流匹配在复数 STFT / 隐空间重建自然语音，攻克 1–5 步因果实时瓶颈 | [SGMSE+](https://github.com/sp-uhh/sgmse)、[StoRM](https://github.com/sp-uhh/storm)、[Stream.FM](https://arxiv.org/abs/2512.19442)（24～48 ms）、[MeanFlowSE](https://arxiv.org/abs/2509.14858)（1-NFE） | 极低 SNR 存在音素幻觉（DNSMOS 升高但 WER 变差），须同步核验词错率 |
| **5. 复数谱映射与线性状态骨干** | 在多麦复谱上做频—时—全带交替扫描或因果 Mamba 线性状态递推 | [TF-GridNet](https://doi.org/10.1109/TASLP.2023.3304482)、[TF-Locoformer](https://arxiv.org/abs/2408.03440)、[OnlineSpatialNet](https://arxiv.org/abs/2403.07675) | 对比须严格区分单麦无混响版与多麦混响版，并锁定窗移与方差归一化 |
| **6. 几何无关会议前端与现代日志** | 无预设三维坐标下，用剪枝大模型日志或流式日志配 EV/$C_{50}$ 选麦再级联 WPE/GSS | Kamo 等（[*CSL* 2026](https://arxiv.org/html/2502.09859v2)）、[DiariZen](https://arxiv.org/abs/2506.18623)、[Streaming Sortformer](https://arxiv.org/abs/2507.18446) | 仅免除三维坐标标定，仍要求参与融合通道的采样时钟同步 |
| **7. 条件大模型转写与助听** | 将日志活动掩码直接注入 Whisper 编码器端到端输出目标文本，或冲刺 $20\ \mathrm{ms}$ 头戴助听 | [DiCoW](https://doi.org/10.1016/j.csl.2025.101841)（*CSL* 2026）、[SE-DiCoW](https://arxiv.org/abs/2601.19194)、CHiME-9 ECHI | DiCoW 属离线转写架构，不能替代 $20\ \mathrm{ms}$ 助听流式前端 |
| **8. 扩散先验无监督盲分离** | 无需阵型与成对干净标签，借预训练单说话人扩散先验联合反推 RIR 与源像 | [ArrayDPS](https://proceedings.mlr.press/v267/xu25f.html)（ICML 2025）、[Uni-ArrayDPS](https://arxiv.org/abs/2603.24810)（2026） | 输出参考麦混响源像，要求已知源数与通道同步，多步采样仅适离线研究 |
| **9. 全双工与空间大模型前端** | 为离散音频词元模型提供干净、低失真且保留副语言与空间线索的波形输入 | [Moshi](https://kyutai.org/assets/pdfs/Moshi.pdf)（Mimi）、[Qwen3-Omni](https://arxiv.org/abs/2509.17765)、[StepAudio 3](https://arxiv.org/abs/2609.14005)、[EnCodec](https://arxiv.org/abs/2210.13438)、[DAC](https://arxiv.org/abs/2306.06546) | 免提全双工仍需硬件同源线性 AEC3；过激降噪会改写离散词元分布，常配观测加回 |

**神经网络前端泛化失配四类工程对策**：针对阵列物理失配、混响分布偏移与任务域失配，生产链路普遍组合：（1）多拓扑增广加少量目标整机微调；（2）解耦神经掩码预测与解析 MVDR/GSS 滤波；（3）置换对称结构（TAC）配随机丢通道正则；（4）上机标定与低置信度平滑回退至稳健解析波束。针对第 6 章的 AEC 与全双工打断实证谱系，见下方 [§1.3](#sec-aec-frontiers)；针对第 13 章的分布式无线阵列 WASN 前沿（含非迭代两趟树求解 `TI-dMWF`、`TI-DANSE+` 与 `F-DASF`），见下方 [§1.4](#sec-wasn-frontiers)。

<a name="sec-aec-frontiers"></a>

### 1.3 声学回声消除（AEC）与全双工打断实证前沿（2021–2026）

自 2021 年微软发起四届 AEC Challenge 起，工业与学术评估已从单讲纯线性 ERLE 全面转向**真实终端非线性失真、强双讲自然度、自动主观打分 AECMOS 与下游 ASR / 全双工打断联合验收**。下两表汇总截至 2026-12-25 经实网核验的赛事基准与代表架构谱系。

**表 1.3a：Microsoft AEC Challenge（2021–2023）、AECMOS 与全双工打断基准**

| 基准 / 指标 | 权威文献与口径 | 数据与延迟约束 | 核心评测与代表结论 |
|---|---|---|---|
| **ICASSP 2021 AEC Challenge** | Sridhar 等（[`arXiv:2009.04972`](https://arxiv.org/abs/2009.04972)） | $16\ \mathrm{kHz}$，$>2500$ 台真实设备录音 + 合成集 | 实证单靠 ERLE / PESQ 与人类 P.808 MOS 相关性极低；冠军为 PercepNet-AEC |
| **Interspeech 2021 AEC Challenge** | Cutler 等（*Proc. INTERSPEECH 2021*, pp. 4748–4752） | $16\ \mathrm{kHz}$，扩至 $>5000$ 台真实设备 | 强化复杂背景噪、强混响与跨终端泛化评估，沿用 P.808 主观听测 |
| **ICASSP 2022 AEC Challenge** | Cutler 等（[`arXiv:2202.13290`](https://arxiv.org/abs/2202.13290)） | 升级至 $48\ \mathrm{kHz}$ 全频带，$>10000$ 台真实设备 | 纳入移动端强非线性与 **ASR WAcc**，按 P.808 MOS + AECMOS + WAcc 联合排名 |
| **ICASSP 2023 AEC Challenge** | Cutler 等（[`arXiv:2309.12553`](https://arxiv.org/abs/2309.12553)，*IEEE OJSP*） | $48\ \mathrm{kHz}$，算法加缓冲总延迟 $\le 20\ \mathrm{ms}$ | 分 Track 1 通用与 Track 2 个性化（15～25 s 注册）；ByteAudio-18 双冠，DeepVQE-S 获 `0.821` |
| **AECMOS** | Purin 等（[`arXiv:2110.03010`](https://arxiv.org/abs/2110.03010)，ICASSP 2022） | 无参考三路 `(lpb, mic, enh)` Conv+GRU 打分器 | 区分 Echo MOS 与 Other/Deg MOS；官方 ONNX 覆盖 $16\ \mathrm{kHz}$（513 频点）与 $48\ \mathrm{kHz}$（1537 频点） |
| **Full-Duplex-Bench** | Lin 等（[`arXiv:2503.04721`](https://arxiv.org/abs/2503.04721)，ASRU 2025；v1.5 [`2507.23159`](https://arxiv.org/abs/2507.23159)） | 全双工语音大模型重叠对话与插话基准 | 量化停止延迟、抢话让权（Yield）与背书保持（Keep）分类准确率及重叠态语义保持 |

**表 1.3b：2021–2026 神经与混合 AEC 代表架构谱系（全核验流式规格）**

| 代表方法 | 文献与来源 | 核心技术机制 | 延迟、体量与实测算力口径 | 适用边界与注意 |
|---|---|---|---|---|
| **DTLN-aec** | Westhausen & Meyer（[`arXiv:2010.14337`](https://arxiv.org/abs/2010.14337)，ICASSP 2021；MIT [`breizhn/DTLN-aec`](https://github.com/breizhn/DTLN-aec)） | STFT 幅度掩蔽 + 可学习时域 Conv1D 编码双级因果 LSTM | $16\ \mathrm{kHz}$ 32 ms 窗 / 8 ms 移；1.8M / 3.9M / 10.4M 参数；512 版单帧 0.97 ms（i5-6600K） | 开箱即用纯神经基线；缺显式延迟跟踪，大未知延迟下易退化 |
| **PercepNet-AEC** | Valin 等（[`arXiv:2102.05245`](https://arxiv.org/abs/2102.05245)，ICASSP 2021 冠军） | 线性 AEC 前端 + ERB 临界带 Conv/GRU 后滤 + 基音梳状滤波 | 10 ms 帧移（算法延迟 $\le 40\ \mathrm{ms}$）；单核 x86 CPU 占约 4%～5.5%（均值约 5.2%） | 线性打底配感知临界带后滤，有效抑制逐频点音乐噪声 |
| **NKF** | Yang & Jiang 等（[`arXiv:2207.11388`](https://arxiv.org/abs/2207.11388)；[`fjiang9/NKF-AEC`](https://github.com/fjiang9/NKF-AEC)）；综述 Seidel 等（[`arXiv:2501.16367`](https://arxiv.org/abs/2501.16367)，*IEEE SPM* 2025） | 逐频共享复数 GRU（KGNet，$L=4$，18 隐单元）隐式追踪协方差并直接输出复卡尔曼增益 | $16\ \mathrm{kHz}$ 64 ms 窗 / 16 ms 移；仅 **5.3K** 参数，单核 CPU **RTF = 0.09** | 路径突变与双讲重收敛兼顾；强非线性削波仍须级联轻量 RES |
| **Meta-AF** | Casebeer 等，[`arXiv:2204.11942`](https://arxiv.org/abs/2204.11942)（*TASLP* 2023）；[`adobe-research/MetaAF`](https://github.com/adobe-research/MetaAF) | 保留线性 PBFDAF 物理结构，用 TBPTT 元学习跨频共享 fGRU 在线更新律 | 取决于底层 PBFDAF 块移（典型 8～16 ms）；轻量跨频优化器 | 统一覆盖 AEC / WPE / 波束形成，且支持无干净标签自监督训练 |
| **Align-CRUSE** | Indenbom & Ristea 等（[`arXiv:2208.11308`](https://arxiv.org/abs/2208.11308)，ICASSP 2023） | 在轻量 CRUSE U-Net 内置交叉注意力软对齐，替代脆弱外部互相关延迟搜索 | $16\ \mathrm{kHz}$ 20 ms 窗 / 10 ms 移，总算法延迟 **20 ms** | 对未知大延迟与延迟抖动鲁棒，但内部无可查物理抽头 |
| **DeepVQE / DeepVQE-S** | Indenbom 等（[`arXiv:2306.03177`](https://arxiv.org/abs/2306.03177)，Interspeech 2023） | 单网联合 AEC+NS+DR：Cross-Attention `AlignBlock`（支持至 1 s 滞后）+ $3\times 3$ 因果复数卷积掩码 CCM | 20 ms 延迟；Full 7.5M（3.66 ms/帧），**DeepVQE-S 仅 0.59M（0.14 ms/帧，RTF ≈ 0.014）** | 已部署于 Microsoft Teams，在 ICASSP 2023 盲测取得 `0.821` 综合分 |
| **pAEC / E3Net** | Eskimez & Yoshioka 等（[`arXiv:2211.02773`](https://arxiv.org/abs/2211.02773)，ICASSP 2023） | 将冻结 128 维目标声纹（映射至 768 维）与远端参考共同注入 4 层因果 LSTM 联合去回声与旁人干扰 | 20 ms 窗 / 10 ms 移（延迟 $\le 20\ \mathrm{ms}$）；单模型免去 PSE+AEC 级联双倍缓冲 | 声纹低置信或未注册区须平滑回退常规 AEC，防误砍主讲人 |
| **Align-ULCNet** | Shetu & Habets 等（[`arXiv:2410.13620`](https://arxiv.org/abs/2410.13620)，Fraunhofer IIS，CC BY 4.0） | 线性/卡尔曼前端 + 双分支编码 + 潜空间交叉注意力时间对齐（TA）+ 通道采样特征重排（C-SamFR） | 仅 **0.69M 参数 / 100 MMACs**；严格因果低延迟流式 | 混合版实测 EMOS Echo ≈ 4.60、Noise ≈ 4.77，适嵌入式端侧 |
| **EchoFree** | X. Li 等（[`arXiv:2508.06271`](https://arxiv.org/abs/2508.06271)，2025） | 线性自适应前端 + Bark 感知频带轻量 U-Net 后滤 + 两阶段自监督特征蒸馏 | 仅 **278K 参数 / 30 MMACs**，严格因果端侧流式 | 以极小算力逼近轻型端侧 AECMOS 表现 |
| **约束递归混合 VS-TF NLMS** | H. Zhang、M. Yu、D. Yu 等（[`arXiv:2610.09655`](https://arxiv.org/abs/2610.09655)，IWAENC 2026） | 多输出轻量网联合控制变步长/变转移因子 NLMS 与后置增强，用滤波输出上界约束稳定递归联训 | 仅 **约 253K 参数**，端到端流式混合架构 | 破解自适应滤波与神经网络递归联训易梯度爆炸发散的痛点 |

**全双工语音大模型打断工程要点**：外放场景下，全双工语音大模型（如 [Moshi](https://arxiv.org/abs/2410.00037)、[Freeze-Omni](https://arxiv.org/abs/2411.00774)）极易因微量泄漏回声误触发“自打断死循环”。生产链路普遍采用“客户端 WebRTC AEC3 或轻量移动全双工 AEC（[`arXiv:2508.07561`](https://arxiv.org/abs/2508.07561)）+ 声学 VAD + 语义轮次检测”分层协同，并注意单用 DNSMOS 无法识别清晰的漏出回声，回归验收须配齐 AECMOS 与下游 ASR WER。

<a name="sec-wasn-frontiers"></a>

### 1.4 分布式无线阵列（WASN）与自组织多设备前沿（2021–2026）

2021–2026 年的分布式无线声学传感器网络（WASN）演进聚焦三条主线：一是任意连通图与树形拓扑上的无损、提速与非迭代分布式滤波；二是面向真实硬件晶振漂移的在线盲采样率偏移同步——代表工作包括 `DWACD`（[`arXiv:2110.12820`](https://arxiv.org/abs/2110.12820)）与真实异步语料 `LibriWASN`（[`arXiv:2308.10682`](https://arxiv.org/abs/2308.10682)，实测硬件 SRO 跨越 $-40$～$+416\ \mathrm{ppm}$）；三是阵列几何无关神经分离与低比特率压缩协作。

| 代表工作 | 文献与发表状态 | 核心机制与通信/计算特性 | 适用前提与边界 |
|---|---|---|---|
| **`TI-dMWF`** | 2026 预印本（[`arXiv:2607.05561`](https://arxiv.org/abs/2607.05561)，*预印本*） | 面向任意无环树拓扑的**非迭代两趟树求解**分布式多通道维纳滤波，免去多轮迭代收敛等待 | 严格依赖 Remark 1 二分源模型：每个声源须被全网共同观测或仅局部可见于单一节点；部分子集可见源不满足原最优性证明 |
| **`TI-DANSE+`** | Didier 等，[`arXiv:2506.02797`](https://arxiv.org/abs/2506.02797)（*IEEE TSIPN* 2026），DOI [`10.1109/TSIPN.2026.3674663`](https://doi.org/10.1109/TSIPN.2026.3674663) | 更新节点保留各邻接树分支的部分和而非混为单一总和（局部维数 $M_u+\lvert\mathcal N_u\rvert Q$），不增加树边 $2(U-1)Q$ 通信流量即大幅加速收敛，并规范广播改版后的协方差坐标切换；配套含 `TI-GEVD-DANSE`（[`2407.14172`](https://arxiv.org/abs/2407.14172)）与 `SRO-DANSE`（[`2211.02489`](https://arxiv.org/abs/2211.02489)） | 需维护树形路由与广播版本号；换根或断边时须隔离新旧统计坐标 |
| **`F-DASF`** | Musluoglu & Bertrand，[`arXiv:2309.06278`](https://arxiv.org/abs/2309.06278)（*IEEE TSIPN* 2025），DOI [`10.1109/TSIPN.2025.3546462`](https://doi.org/10.1109/TSIPN.2025.3546462) | 承接通用树形压缩框架 `DASF`（[`2208.08867`](https://arxiv.org/abs/2208.08867) / [`2208.09088`](https://arxiv.org/abs/2208.09088)，*IEEE TSP* 2023），将 Dinkelbach 分数更新与节点轮转交错，把 Max-SNR / GEVD 分数目标化为低算力凸二次子问题 | 要求节点局部压缩维数大于有效约束数，并满足规范性收敛条件 |
| **`FlexIO`** | Masuyama、Saijo、Delcroix 等（[`arXiv:2510.21485`](https://arxiv.org/abs/2510.21485)，MERL，ICASSP 2026） | 通过阵列无关跨通道通信层与 Prompt 输出路由，单模型同时支持可变输入麦数（$1$～$5+$ 麦）与可变输出说话人数（$1$～$3+$ 人）；同期路线含 `UniArray`（[`2503.05110`](https://arxiv.org/abs/2503.05110)）与 `OnlineSpatialNet`（[`2403.07675`](https://arxiv.org/abs/2403.07675)） | 跨设备集中推理仍受帧对齐抖动制约，异步场景须前置 SRO/STO 同步 |
| **`MN-TANGO`** | Benslimane & Serizel 等（[`arXiv:2607.08645`](https://arxiv.org/abs/2607.08645)，2026；流式 `RT-Tango` [`2607.01834`](https://arxiv.org/abs/2607.01834)） | 量化分布式双耳增强：验证下游线性空间滤波可吸收上游神经掩码器的量化误差，结合 INT8 量化与 ERB 压缩实现 **4.65 MMAC/s** 算力与 **0.177 MB** 体积 | 适用于低功耗助听器与 BLE 节点；节点间仍须维持空间协方差帧同步 |
| **`Compressed BSS`** | A. Weiss（[`arXiv:2611.23024`](https://arxiv.org/abs/2611.23024)，*IEEE TSP* 2026） | 面向低码率有损压缩混合的分布式盲源分离，给出可辨识条件、高斯率失真 CRLB 干扰信号比下界及抖动量化协方差/累积量去偏算法 | 需显式建模量化噪声方差（如抖动量化），盲目套用感知语音编解码器会破坏线性相位 |

**分布式协同选型边界**：波形级相干降噪优先选用线性压缩框架（`TI-DANSE+` / `F-DASF` / `TI-dMWF`）并前置 `DWACD` 闭环同步；极低功耗双耳链路可采用 `MN-TANGO` 一类“量化神经掩码 + 空间滤波”混合形态；跨房间真实异构会议转写则宜采用 `CHiME-8 DASR`（[`arXiv:2407.16447`](https://arxiv.org/abs/2407.16447)）与 `MOVER`（[`arXiv:2508.05055`](https://arxiv.org/abs/2508.05055)）的设备选择 + 日志引导分离流水线。

---

## 二、典型硬件料号、总线规格与美元 BOM 参考表

> **价格与料号时效声明（核验日期：2026-12-25）**：下列器件型号与美元 BOM 拆解用于展示结构性成本比例与硬件选型硬约束（按消费电子十万级出货量级估算），不构成实时供应商报价；量产立项前须按当季代理商报价与整机实测复核。

### 2.1 代表性电声器件、总线与 DSP 生态参考

| 器件 / 生态类别 | 代表料号或参考平台 | 关键工程参数（一手规格书口径） | 选型边界与常见问题 |
|---|---|---|---|
| **高 AOP / 高 SNR MEMS 麦克风** | Infineon IM73A135（XENSIV）；TDK [MMICT4078-00-908](https://product.tdk.com/en/search/sw_piezo/mic/mems-mic/info?part_no=MMICT4078-00-908)；Knowles SPM0687LR5H-1；ADI [ADMP411（AN-1328）](https://www.analog.com/en/resources/app-notes/an-1328.html) | IM73A135：$73\ \mathrm{dB(A)}$ SNR / $135\ \mathrm{dB\ SPL}$ AOP / IP57；MMICT4078：$135\ \mathrm{dB\ SPL}$ @ $10\%\ \mathrm{THD}$ / $130\ \mathrm{dB\ SPL}$ @ $1\%\ \mathrm{THD}$；SPM0687：$70\ \mathrm{dB}$ SNR / $130\ \mathrm{dB}$ AOP | 横向对比须对齐 THD 门限与 A 计权口径；模拟振膜削波无法靠 24 位数字 DSP 修复 |
| **音频前端确定性协处理器** | **XMOS XU316（xcore.ai）** | XS3 双 Tile 共 $16$ 个确定性逻辑核；全片 $1\ \mathrm{MiB}$ 单周期 SRAM；最高 $3200\ \mathrm{MIPS}$、双 256-bit VPU（8-bit 峰值 $51.2\ \mathrm{GMACC/s}$） | 软件定义零抖动 PDM/I²S/TDM/UAC2；适合音箱、全向麦与具身机器人硬实时采集及 AEC |
| **授权 DSP IP 与车规/会议 DSP** | **Cadence Tensilica HiFi 5 / HiFi 5s**；**ADI SHARC+（ADSP-21569）**；**Qualcomm SA8295P（双 Hexagon）** | HiFi 5s 支持 2～8 核 SMP、每周期 $32\times(8\times 16)$ MAC；SHARC+ 32/40-bit 浮点配硬件 FFT/FIR 加速器；SA8295P 5 nm 座舱 SoC 运行 QNX 实时域 | 选型需同步核对 TCM SRAM 容量、RTOS 硬实时隔离与对应 NNLib/ExecuTorch 工具链 |
| **超低功耗蓝牙与穿戴音频 SoC** | **恒玄 BES2700 / BES2800（6 nm）**；**Qualcomm QCC5181（S5 Gen 2）/ S7 / S7 Pro（eNPU 3）**；Apple H2 | BES2800 集成双 Cortex-M55 + 双核 BECO NPU + 硬件 ANC（$<50\ \mu\mathrm{s}$）；QCC5181 配双 240 MHz Kalimba DSP；S7 Pro 支持 XPAN 微功耗 Wi-Fi | 严控片内 SRAM 1～4 MiB 与功耗红线（TWS 5～20 mW、AI 眼镜 20～60 mW），防止算力热降频 |
| **具身机器人与声学相机主控** | **NVIDIA Jetson Orin**（+ ROS 2 / TensorRT）；**Xilinx Zynq SoC-FPGA**（PL + PS） | Orin 适合隔离核跑 ODAS/Ego-Noise 与 GPU 跑 AV-TSE；Zynq PL 端硬件同步扇出 64～124 路高速 PDM 并在硬件完成 CSM 累加 | 机器人主控需配 PTPv2 / 硬件脉冲（$\pm 0.1\ \mathrm{ms}$）同步音频与 IMU/舵机，防 VLA 抢占音频实时核 |
| **车载与长距同步音频总线** | **ADI A²B（[AD2426 / AD2427 / AD2428W](https://www.analog.com/media/en/technical-documentation/data-sheets/ad2426-ad2427-ad2428.pdf#page=4) / AD2433 / AD2437）**；AES67 / Dante（PTPv2） | A²B 两线 UTP 菊花链 $50\ \mathrm{Mbps}$（32 上 + 32 下 24-bit/48 kHz），AD2428W 节点距 $\le 15\ \mathrm{m}$、AD2437 达 $30\ \mathrm{m}$，确定性延迟约 $50$～$62\ \mu\mathrm{s}$/跳 | 同一 A²B 域锁定时无相对 SRO；接入蓝牙/USB/跨 ECU 以太网流仍须前置 ASRC |
| **板级数字总线** | PDM / I²S / TDM8 / **MIPI SoundWire v1.2 & I3S（SWI3S）** / USB UAC2 | PDM 双麦复用单线（$1.024$～$3.072\ \mathrm{MHz}$）；SWI3S 最高 $76\ \mathrm{Mbps}$ 行传输；48 kHz TDM8（32-bit）位时钟 $12.288\ \mathrm{MHz}$ | 区分 SoundWire 物理规范与 DisCo 配置；PDM 须补偿半周期边沿偏斜；UAC2 跨主机易生 SRO |
| **端侧定点库与超轻量流式运行时** | [ARM CMSIS-DSP](https://github.com/ARM-software/CMSIS-DSP) / CMSIS-NN、ExecuTorch、[ONNX Runtime](https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html)、[`faster-enhancer.c`](https://arxiv.org/abs/2607.25350v1)、[GTCRN](https://arxiv.org/abs/2308.15165) | GTCRN 仅 48.2K 参数 / 70.5 KiB 显式状态；`faster-enhancer.c` 无依赖 C11 W8A8 动态量化（565 KiB 权重 + 432 KiB 零 malloc 状态，M2 单核 RTF `0.069`） | 勿将 `torch.stft`/`Complex64` 打入 ONNX 图；语音宽动态范围优先 W8A16 或每帧动态 W8A8 + fp16 状态 |

### 2.2 九大工业终端硬约束包络与美元 BOM 典型区间

| 产品形态（九大工业方案） | 阵列与总线 | 算力、功耗与热预算 | 延迟红线 | 核心合规与验收基准 |
|---|---|---|---|---|
| **1. 智能音箱** | 4～7 麦顶置圆/线阵 + 低频校准麦（PDM/I²S/TDM + 功放同源回采） | XMOS XU316 / ARM+DSP；音频前端 $0.3$～$1.5\ \mathrm{W}$（整机 $1$～$5\ \mathrm{W}$） | 前端流式 $16$～$36\ \mathrm{ms}$；唤醒 $<200$～$300\ \mathrm{ms}$ | 误触发率 $\le 0.05$～$0.1$ 次/h、强 Barge-in ERLE、ITU-T P.340 / P.835 |
| **2. 会议室 Video Bar 与吊顶阵** | Bar：6～12 麦非均匀嵌套线阵（TDM/UAC2）；吊顶：$>100$ MEMS 二维阵（Dante/AES67 + PoE+ + PTPv2） | SHARC+ / FPGA + 宿主机 DSP；$5$～$25\ \mathrm{W}$ | 本地前端 $15$～$35\ \mathrm{ms}$（Bar p99 $\le 29\ \mathrm{ms}$）；端到端 $<150\ \mathrm{ms}$ | **Microsoft Teams Rooms v5.0+**（`TCLw ≥ 46 dB`、P.340 Cat 1）、Zoom Rooms、ETSI TS 103 224 |
| **3. 智能手机三模式** | 3～4 麦分布（底/顶/听筒/后摄 Zoom，$14$～$16\ \mathrm{cm}$ 孔径），接 MIPI SoundWire v1.2 / I3S 与 SmartPA I/V Sense | 主 SoC 音频 DSP（Hexagon / HiFi 5）；音频前端 $50$～$150\ \mathrm{mW}$ | 通话上行 $10$～$20\ \mathrm{ms}$（整链 $<30$～$50\ \mathrm{ms}$）；录像声画同步 $<20\ \mathrm{ms}$ | **3GPP TS 26.131 / 26.132（Rel-18/19）**、ETSI TS 103 224（`3QUEST`）、VoNR 入网与 SAR |
| **4. 智能座舱多音区与 ICC** | 4～8 麦顶棚/头枕/A 柱阵 + 12～24 路扬声器分区参考（**ADI A²B** 同步域） | ADI SHARC+ 21569 / Qualcomm SA8295P（QNX 实时域）；$2$～$8\ \mathrm{W}$ | **ICC $\Delta_{\mathrm{Rx}} < 15\ \mathrm{ms}$**（量产 $7$～$12\ \mathrm{ms}$）；ASR 链 $25$～$35\ \mathrm{ms}$ | **ITU-T P.1100 / P.1110 / P.1140 / P.1150**（$\mathrm{MOS}_{\mathrm{LE}}\ge 1.75$）、AEC-Q100（车规芯片可靠性） |
| **5. TWS 耳机与 AI 智能眼镜** | TWS：2 外麦（10～14 mm）+ 内麦 + 骨导 VPU；眼镜：5 麦（含鼻梁近嘴麦）+ 开放扬声器（ERL $\approx -5\ \mathrm{dB}$） | Apple H2 / QCC5181 / S7 Pro / BES2700–2800；单耳 $5$～$20\ \mathrm{mW}$、眼镜 $20$～$60\ \mathrm{mW}$ | ANC/通透 $\le 50$～$100\ \mu\mathrm{s}$；通话上行 $15$～$30\ \mathrm{ms}$ | 蓝牙 HFP SWB / LE Audio LC3、3GPP 耳机通话条款、ETSI 强风洞、温升与 SAR |
| **6. 医疗与 OTC 助听器** | 单耳 2～3 麦端射（7～12 mm）+ 双耳 4～6 麦协同（PDM + NFMI 10.6 MHz + BLE Audio LC3） | 助听专用 ASIC/DSP + 过采样 WOLA 硬核；整机 $1$～$3\ \mathrm{mW}$、续航 $16$～$24\ \mathrm{h}$ | **端到端总延迟 $2$～$5\ \mathrm{ms}$**（Clarity $\le 5\ \mathrm{ms}$；ECHI $\le 20\ \mathrm{ms}$） | Clarity CEC（HASPI/HASQI v2）、IEC 60118 / 60601-2-66、FDA 21 CFR 800.30、ANSI S3.22 |
| **7. 工业声学相机与超声 IoT** | 相机：64～124 麦 Vogel/Underbrink 螺旋阵（并行 PDM）；IoT：1～4 麦超声 MEMS | 相机：Xilinx Zynq SoC-FPGA（$5$～$15\ \mathrm{W}$）；IoT：常开 $10$～$200\ \mu\mathrm{W}$ + 休眠 MCU | 相机 $25$～$60\ \mathrm{fps}$（$<40\ \mathrm{ms}$）；IoT 休眠唤醒 $50$～$200\ \mathrm{ms}$ | BTU / MIRACLE / FAN-01 定量误差、动态范围、IP54/IP67、IEC 61000 / ATEX |
| **8. 具身智能 / 人形机器人头部阵** | 头部 4～6 麦曲面/准线环阵（如 Unitree G1 4 麦 20 mm / G1+ 6 麦）或机械臂 16 麦（PDM → XU316 → USB/Eth + **PTP ±0.1 ms 同步 IMU/舵机**） | XMOS XU316 协处理器 + **NVIDIA Jetson Orin** ROS 2 实时隔离核；音频前端 $1$～$3\ \mathrm{W}$ | 纯音频前端 $15$～$30\ \mathrm{ms}$；惯性—声学动态 DOA $<50\ \mathrm{ms}$ | 强自噪声（$-10$～$-20\ \mathrm{dB}$ SNR，DREGON / [RoboHEARD](https://arxiv.org/abs/2612.40614)）、GHRTF 散射校准（[`2401.03286`](https://arxiv.org/abs/2401.03286)）、动阵坐标补偿（[`2401.02386`](https://arxiv.org/abs/2401.02386)） |
| **9. 全双工实时语音大模型硬件网关** | 桌面/音箱 4～6 麦环/线阵（同源功放回环 Ref，目标 ERL $\ge 6$～$15\ \mathrm{dB}$）+ WebRTC（UDP + Opus 20 ms） | 端侧 AEC3 + TEN-VAD（306 KiB，RTF $<0.015$）+ Smart Turn v3（端侧 $<100\ \mathrm{MiB}$、前端 $0.3$～$1.5\ \mathrm{W}$）；云/边 Omni LLM 另计 | 本地前端 $22$～$36\ \mathrm{ms}$；本地止音 $<20\ \mathrm{ms}$；**端到端口到口首包 $200$～$350\ \mathrm{ms}$** | **Full-Duplex-Bench v1/v1.5**（Stop Latency、Yield/Keep 准确率）、ITU-T P.340 Cat 1、AECMOS、1 h 连续播报零自打断 |

**六类代表工业/消费终端音频前端美元 BOM 典型区间**（十万级出货量级教学估算；产线终检 EOL 治具、认证费与 NRE 另计）：

| 音频前端 BOM 科目 | 6 麦智能音箱 | 8 麦会议条形机 | 3～4 麦智能手机 | 单耳 3 麦 TWS | 6 麦机器人头部前端 | 6 麦全双工 LLM 网关前端 |
|---|---:|---:|---:|---:|---:|---:|
| MEMS 麦 + 骨导/内麦 | \$1.8–\$3.0 | \$3.2–\$5.6 | \$1.2–\$2.2 | \$1.5–\$2.8 | \$3.5–\$6.5（高 AOP） | \$2.4–\$4.5（高 AOP） |
| 编解码 / 多路 ADC / 同步接口 | \$1.2–\$2.2 | \$2.5–\$4.5 | 复用主 SoC/Codec | 集成于蓝牙 SoC | \$2.0–\$4.0（含回环 Ref） | \$1.8–\$3.5（含同源 Ref） |
| 声学结构（硅胶悬吊/FPC/ePTFE） | \$0.6–\$1.2 | \$1.5–\$3.0 | \$0.5–\$1.1 | \$0.4–\$0.9 | \$2.5–\$5.5（双层隔振） | \$1.2–\$2.5（背腔脱耦） |
| 前端算力分摊（DSP / 协处理器） | \$1.5–\$3.0 | \$5.0–\$12.0 | 复用主 SoC/DSP | \$2.0–\$4.0（整 SoC） | \$4.0–\$8.0（XU316 级） | \$3.5–\$7.5（XU316/DSP） |
| **前端音频子系统 BOM 合计** | **\$5.1–\$9.4** | **\$12.2–\$25.1** | **\$1.7–\$3.3**（不含主 SoC） | **\$3.9–\$7.7** | **\$12.0–\$24.0**（不含 Orin） | **\$8.9–\$18.0**（不含云端算力） |

---

## 三、ITU-T 与行业声学评测标准 2026 版次追踪

> **核验日期：2026-12-25**。正式产品合规签收前，建议前往 3GPP、ITU-T 与 ETSI 官网核对目标地区的最新生效条款编号与测量条件。

| 标准编号 | 当前追踪版次 / 状态 | 核心适用范围与工程要点 | 常见误用警示 |
|---|---|---|---|
| **3GPP IVAS（TS 26.253 / 26.254 & TS 26.249）** | **Rel-18（IVAS 沉浸语音）& Rel-19（TS 26.249 分离渲染）** | 5G-A 沉浸式语音与空间音频编解码：支持 MASA（24 非均匀带 + 60-bin CLDFB）、FOA/HOA、4 种双耳渲染器及 Rel-19 端边分离渲染 | 不可混用单声道 EVS 通话口径与 IVAS 空间双耳渲染质量验收 |
| **3GPP TS 26.131 / TS 26.132** | **Rel-18 / Rel-19 现行生效** | 5G VoNR 手机与终端手持（HFRP）/免提（HHF）电声入网规范：考核 `SLR`/`RLR`、`STMR`、`TCLw`、双讲衰减及 Rel-18/19 强化的 IMS 包抖动与时钟漂移 | 仅测离线录音不核验 IMS 实时抖动与收发时钟偏斜会遗漏入网项 |
| **Microsoft Teams Rooms Audio Spec** | **v5.0+（2026 现行认证基准）** | 会议室整机/组合认证（HEAD acoustics / TÜV 实测）：深度映射 P.340 Cat 1（$A_{H,S,\mathrm{dt}}\le 3\ \mathrm{dB}$）、宽带 `TCLw ≥ 46 dB`、POLQA、3～5 m 拾音均匀度与硬件静音遥测同步 | USB 接主机未正确上报硬件 AEC 能力会触发双重 AEC 叠加吞字 |
| **ITU-T P.340** | [07/2026 预发布版](https://www.itu.int/rec/T-REC-P.340-202607-P)（历史常用 [05/2000](https://www.itu.int/rec/T-REC-P.340-200005-S)） | 免提终端传输特性与双讲全双工分级（Type 1/2a/2b/2c/3，收发衰减 + $\mathrm{TELR}_{\mathrm{dt}}$）；承接已撤销 [G.167](https://www.itu.int/rec/T-REC-G.167) | 单讲 ERLE 高不能替代双讲衰减与 $\mathrm{TELR}_{\mathrm{dt}}$ 联合分档 |
| **ITU-T G.168** | [现行生效](https://www.itu.int/rec/T-REC-G.168) | 数字网络回声消除器（电信网混合电路阻抗失配） | 不等同于房间声学回声消除规范 |
| **ITU-T P.835 & P.566** | [P.835（07/2026 现行版）](https://www.itu.int/rec/T-REC-P.835-202607-I/en)；[P.566（07/2026 版）](https://www.itu.int/rec/T-REC-P.566/en) | P.835 三维主观听测（独立评 `SIG`/`BAK`/`OVRL`）；P.566 单端无参考客观语音质量预测 | `DNSMOS` 与 P.566 仅适研发回归筛选，不能替代 P.835 真人签收 |
| **ITU-T P.862 / P.863** | **[P.862（PESQ）已于 2024-01-05 废止](https://www.itu.int/rec/T-REC-P.862/en)**；由 [P.863（POLQA）](https://www.itu.int/rec/T-REC-P.863/en) 接替 | 全参考客观语音质量评估（窄带至全频带） | PESQ 仅作旧文献复现；POLQA 内置时间对齐，不能替代硬件延迟实测 |
| **ITU-T P.808 / P.804 / P.831 / P.832** | 现行生效（[P.804](https://www.itu.int/rec/T-REC-P.804/en)、[P.831](https://www.itu.int/rec/T-REC-P.831/en)、[P.832](https://www.itu.int/rec/T-REC-P.832/en)） | P.808 众包听测质控（黄金题与陷阱题）；P.804 支撑 [SigMOS](https://github.com/microsoft/SIG-Challenge/tree/main/ICASSP2024/sigmos)；P.832 免提主观评估 | 自动化回归须防生成式音素幻觉与单声道下混抹除空间线索 |
| **ITU-T P.1100 / P.1110 / P.1140 / P.1150** | 车载语音标准族（如 [P.1110](https://www.itu.int/rec/T-REC-P.1110-201703-S)） | P.1100/1110/1120 窄/宽/超宽带免提（`TCLw ≥ 46`～`50 dB`）；P.1140 紧急 eCall；**P.1150 车内通信 ICC（$\Delta_{\mathrm{Rx}} < 15\ \mathrm{ms}$、$\mathrm{MOS}_{\mathrm{LE}}\ge 1.75$）** | ICC 闭环啸叫增益裕度（$\ge 6\ \mathrm{dB}$）须与附加强化延迟同步核验 |
| **ETSI TS 103 224 / TS 103 106 & MPEG 空间音频** | ETSI 现行生效；ISO/IEC 23008-3:2026（MPEG-H 第 4 版）；23090-4:2025/2026（MPEG-I 6DoF） | **ETSI TS 103 224** 8 扬声器空间背景噪声声场复现、TS 103 106 `3QUEST`（`S/N/G-MOS`）；ITU-T P.501 CSS 与 P.57/P.58 HATS；MPEG-I 6DoF 遮挡/衍射渲染 | 实验室工装校准与空间声场复现口径须写入验收规格书 |

---

## 四、开源工具链与上游 129 仓维护契约

### 4.1 核心开源音频与阵列工具库速查

| 开源库 | 源码许可 | 核心功能与对应任务 | 版本与维护注意（核验日期：2026-12-25） |
|---|---|---|---|
| **ESPnet2** | Apache-2.0 | 端到端语音增强、分离、CHiME-7/8/9 基线、TF-GridNet / TF-Locoformer 与 URGENT 参考栈 | 配方更新快；源码许可与 Hugging Face 预训练权重协议须分开核验 |
| **WeSep** | Apache-2.0 | 解耦可组合目标说话人提取框架（2024 / 2026，[`2607.27436`](https://arxiv.org/abs/2607.27436)），统一声纹/空间/视觉/文本线索 | 适合对比固定声纹与帧级跨注意力/多线索融合；核对采样率与注册帧对齐 |
| **SpeechBrain** | Apache-2.0 | 模块化语音增强、分离、声纹（ECAPA-TDNN）与多任务教学/实验平台 | 注意区分 v1.x 接口变化与第三方预训练权重条款 |
| **`pyannote.audio` 4.x** | MIT（源码） | 神经说话人日志、VAD 与声纹流水线（含 `v4.1.0` / `community-1` 生态） | 预训练模型权重多为 CC BY 4.0 或门控条款；高重叠会议可对照 `DiariZen` |
| **ODAS** | MIT | 开源嵌入式多麦定位、正二十面体 SRP-PHAT、3 态追踪与 DGSS 分离（[`2103.03954`](https://arxiv.org/abs/2103.03954)） | 纯 C 低延迟，广泛用于 ReSpeaker 与机器人头部阵；需配置精确三维麦坐标 |
| **SAF（Spatial Audio Framework）** | GPLv3 / ISC（模块分轨） | C 语言球谐阵列、双耳渲染、MagLS 与 `saf_tracker`（RBMCDA 实时多源追踪） | 商业集成前需核对选启模块的 GPLv3 与 ISC 许可边界 |
| **`nara_wpe`** | MIT | NumPy / PyTorch 多通道离线与在线 WPE 去混响参考实现 | `v0.0.11` 离线与在线同名 `delay` 实读帧号相差 $1$～$2$ 帧 |
| **`faster-enhancer.c`** | MIT | 无外部依赖 C11 + 6 档手写 SIMD（NEON/DOTPROD/I8MM/AVX2）48 kHz W8A8 流式增强运行时（[`2607.25350v1`](https://arxiv.org/abs/2607.25350v1)） | 须与 SNU 原模型论文 [FastEnhancer（`2509.21867`）](https://arxiv.org/abs/2509.21867) 分口径对比 RTF（M2 单核 `0.069`） |
| **MeetEval** | MIT | 会议多说话人评测统一工具链（`fgnt/meeteval`，[`2307.11394`](https://arxiv.org/abs/2307.11394) / [`2508.02112`](https://arxiv.org/abs/2508.02112)） | 统一 CHiME-7/8 与 NOTSOFAR-1 的 cpWER / tcpWER / ORC-WER 时间窗与对齐口径 |
| **Acoular** | BSD-3-Clause | 声学成像 CSM、DAS、CLEAN-SC、DAMAS、VRA 与标定（配套 `AcouPipe` / `SpectAcoular`） | PyPI `v26.x`（如 `v26.08`，按年份编号发布）；原生适配 FAN-01 等风洞/风机 HDF5 |
| `pyroomacoustics` / `doatools` | MIT | 镜像法/射线追踪房间仿真（`v0.10.1`；本仓封存资产锁 `v0.10.0`）；阵列流形、协同阵与稀疏 DOA | 调用 `doatools` 前核对坐标轴序与方位零点；仿真模型迁入真录须防 Sim-to-Real 退化 |
| `pyfar` / `libmysofa` / `pb_bss` / `paderwasn` | MIT / BSD-3-Clause | 扫频与 SOFA 生态（`pyfar v0.8.1`、`libmysofa v1.3.5`）、cACGMM/GSS 与异步 WASN 同步（DWACD） | 接入前核对 AES69 SOFA 坐标系与插值契约；异步多设备先做 SRO 同步 |
| WebRTC AEC3 / `TEN-VAD` / Silero VAD / `gtcrn` | BSD-3-Clause / Apache-2.0 / MIT | 工业实时 AEC3、306 KiB 超轻声学 VAD（`TEN-VAD`）与 48.2K 轻量流式增强（`gtcrn`） | 勿与已停更旧 `py-webrtcvad` 混淆；全双工外放场景需联用硬件回环参考与 Echo Guard |

### 4.2 上游 129 个 Git 仓与 2 个归档源的季度治理策略

本仓库通过严格只读锁定清单管理外部学术与工业代码参考，截至 **2026-12-25** 涵盖 **129 个 Git 上游仓库**与 **2 个非 Git 归档源**。前者登记于 [`codes/chapters/ch00/SOURCES.lock.json`](../codes/chapters/ch00/SOURCES.lock.json)，基线核验日期 `2026-11-17`，配 32 条稀疏排除规则以剔除 LFS/模型权重/大音频；后者登记于 [`codes/chapters/ch00/ARCHIVE_SOURCES.lock.json`](../codes/chapters/ch00/ARCHIVE_SOURCES.lock.json)。

**季度滚动更新策略（Quarterly Rolling Update Policy）**：

1. **季度核验节奏（Q1 / Q2 / Q3 / Q4 末）**：每季度末仅在 Layer 4 年鉴与锁表范围内执行一次增量巡检——复查 DCASE / CHiME / URGENT / Clarity / Full-Duplex-Bench 赛事日程状态、3GPP / ITU-T / ETSI 预发布标准转正状态、主流开源库（如 `nara_wpe`、`Acoular`、`pyannote.audio` 与 `MeetEval`）的破坏性 API 变更以及典型硬件停产/替代料号，**不反向改写已冻结的印刷卷核心推导正文**；
2. **只读核验与不覆写历史报告**：上游仓状态核验坚持离线验证，新审计结果统一写入 `*_current.json`，保持既有历史审计报告原字节不动，不将源码拉取等同于数值复现通过；
3. **代码、权重与数据三轨分离许可**：新增或升级上游条目时，分别核对源码许可证、预训练权重条款与基准数据集协议，并在本年鉴顶部刷新 `核验日期`。
