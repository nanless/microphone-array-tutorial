🌐 **简体中文** ｜ [English](frontiers_EN.md)

> **Layer 4 活体生态年鉴（不入印刷卷）** ｜ [生态年鉴目录](README.md) ｜ [Layer 2 进阶深度手册](../deep-dives/README.md)
>
> **核验日期：2026-12-27** ｜ **更新机制：季度滚动更新（每年 Q1 / Q2 / Q3 / Q4 末核验并滚动修订，与印刷卷正文解耦）**

---

# 麦克风阵列活体生态年鉴：前沿动态、硬件 BOM、标准追踪与开源治理

本年鉴属于全书 **Layer 4 易变生态层（半衰期约 3～18 个月）**，**不进入正式印刷分卷**，专门承接随年份快速演化的四大活体资产：（1）2021–2027 学术前沿与挑战赛赛历（覆盖 CHiME-8 / 9 / 10、DCASE 与 AEC Challenge，含 AEC 与 WASN 专题）；（2）典型硬件料号、七类终端预算与美元 BOM 参考表；（3）ITU-T / ETSI / 行业认证 2026 最新标准版次追踪；（4）主流开源工具链与本仓 129 个 Git 上游仓及 2 个归档源的长期维护契约。

---

## 一、2024–2027 研究前沿与挑战赛赛历

### 1.1 国际挑战赛最新赛历（CHiME-8 / 9 / 10 与 DCASE 2023–2026）

| 挑战赛与届次 | 核心赛道与硬件设置 | 评测指标口径 | 关键时间节点与状态（核验日期：2026-12-27） |
|---|---|---|---|
| **CHiME-8（2024）** | Task 1 DASR（异构多设备）；Task 2 [NOTSOFAR-1](https://www.chimechallenge.org/challenges/chime8/task2/rules)（单设备单麦 SC 或 7 麦 MC） | [tcpWER](https://www.chimechallenge.org/challenges/chime8/task1/submission)：Task 1 按场景合并词数再等权平均；Task 2 逐会话等权平均 | 已结项；持续作为阵列无关与会议远场识别核心公开基准 |
| **CHiME-9（2025）** | [MCoRec](https://www.chimechallenge.org/challenges/chime9/task1/rules)（全景音视频多会话转写与聚类）；[ECHI](https://www.chimechallenge.org/challenges/chime9/task2/rules)（头戴多麦 $20\ \mathrm{ms}$ 低延迟助听增强） | MCoRec 逐人算 $(\mathrm{WER}+1-F_1)/2$ 平均；ECHI 以三路增强语流听测排名 | 已结项；两赛道延迟与模态口径截然不同，榜单不可混排 |
| **CHiME-10（2026–2027）** | [官方任务页](https://www.chimechallenge.org/challenges/chime10/index)设三项任务：ECHI-2、URGENT 通用增强联合赛道、SG-TSE（智能眼镜目标语音提取） | 分任务执行低延迟听测、多退化通用增强与穿戴式目标提取 | [官方日程页](https://www.chimechallenge.org/challenges/chime10/dates)计划 2027-02-04 开放数据与基线，提交窗口暂定 2027 年 8～9 月 |
| **DCASE Task 3（2023–2026）** | 2023 [STARSS23](https://dcase.community/challenge2023/task-sound-event-localization-and-detection-evaluated-in-real-spatial-sound-scenes)（方向）；2024 [SELD+SDE](https://dcase.community/challenge2024/task-audio-and-audiovisual-sound-event-localization-and-detection-with-source-distance-estimation)（增距离）；2025 [立体声视频](https://dcase.community/challenge2025/task-stereo-sound-event-localization-and-detection-in-regular-video-content)；2026 [语义声学成像](https://dcase.community/challenge2026/task-semantic-acoustic-imaging-for-sound-event-localization-and-detection-from-spatial-audio-and-audiovisual-scenes) | 2026 要求 4 通道输入输出逐帧类别、置信度与稠密空间能量掩码，按官方图像匹配及相关性打分 | [DCASE 2026](https://dcase.community/challenge2026/) 已于 2026-06-15 截稿并于 2026-07-01 [公布结果](https://dcase.community/articles/dcase2026-challenge-results-published) |
| **SPEAR 2023 / URGENT** | [SPEAR 2023](https://signalprocessingsociety.org/publications-resources/data-challenges/speech-enhancement-augmented-reality-spear-challenge-2023)（6 麦 AR 头戴增强，已结项）；URGENT（NeurIPS 2024 / Interspeech 2025 / ICASSP 2026 跨退化通用增强） | SPEAR 绑定特定头戴几何与年份；URGENT 覆盖混响、削波与带宽受限 | SPEAR 属已结项静态基准；URGENT 2027 并入 CHiME-10 联合赛道 |

### 1.2 九大前沿研究方向速览（2024–2027）

| 前沿方向 | 核心痛点与技术动作 | 代表方法 / 基准 | 关键前提与失效边界 |
|---|---|---|---|
| **1. 预训练大模型后端** | 以 GSS / 统计波束洗净远场混响叠讲，再接 Whisper / WavLM 识别后端（[CHiME-7/8 综述](https://arxiv.org/abs/2507.18161)） | Whisper / WavLM + GSS | 前端与大模型互补而非替代；对比须锁定解码器、日志与文本归一化 |
| **2. 阵列无关系统** | 不写死阵元坐标与通道数，统一处理异构多设备会议（[CHiME-8 DASR](https://www.isca-archive.org/chime_2024/cornell24_chime.pdf)） | ESPnet / NeMo 基线、TAC / [VarArray](https://doi.org/10.1109/ICASSP43922.2022.9746876) | 跨设备泛化仍受时钟同步与训练语料覆盖制约；复制通道会改变 TAC 均值权重 |
| **3. 目标说话人提取（TSE）** | 凭声纹、唇动或方向线索提取单一目标，或引入被动声学微结构 | [TEA-PSE](https://doi.org/10.1109/ICASSP43922.2022.9747765) / [3.0](https://arxiv.org/abs/2303.07704)、[CIENet](https://arxiv.org/abs/2402.17146)、[SonicSieve](https://arxiv.org/abs/2504.10793v3) | 物理微结构依赖配套壳体与匹配数据，纯软件无法复现 |
| **4. 生成式语音增强** | 用扩散或流匹配在复数 STFT / 隐空间重建自然语音，突破极低 SNR 发闷瓶颈 | [SGMSE+](https://github.com/sp-uhh/sgmse)、[StoRM](https://github.com/sp-uhh/storm)、[FlowSep](https://doi.org/10.1109/ICASSP49660.2025.10890129) | 极低 SNR 存在“音素幻觉”（DNSMOS 升高但 WER 变差），须同步核验词错率 |
| **5. 复数谱映射骨干** | 在多麦复谱上做频—时—全带交替扫描，端到端回归实虚谱 | [TF-GridNet](https://doi.org/10.1109/TASLP.2023.3304482)、[TF-Locoformer](https://arxiv.org/abs/2408.03440) | 对比须严格区分单麦无混响版与多麦混响版，并锁定窗移与方差归一化 |
| **6. 几何无关会议前端** | 无预设三维坐标下，用局部日志 + 声纹 + TS-VAD 配合 EV/$C_{50}$ 选麦再级联 WPE/GSS | Kamo 等（[*CSL* 2026](https://arxiv.org/html/2502.09859v2)） | 仅免除三维坐标标定，仍要求参与融合通道的采样时钟同步 |
| **7. 条件大模型转写与助听** | 将日志活动掩码直接注入 Whisper 编码器端到端输出目标文本，或冲刺 $20\ \mathrm{ms}$ 头戴助听 | [DiCoW](https://doi.org/10.1016/j.csl.2025.101841)（*CSL* 2026）、CHiME-9 ECHI | DiCoW 属离线转写架构，不能替代 $20\ \mathrm{ms}$ 助听流式前端 |
| **8. 扩散先验无监督盲分离** | 无需阵型与成对干净标签，借预训练单说话人扩散先验联合反推 RIR 与源像 | [ArrayDPS](https://proceedings.mlr.press/v267/xu25f.html)（ICML 2025） | 输出参考麦混响源像，要求已知源数、通道同步，400 步采样仅适离线研究 |
| **9. 全双工与空间大模型前端** | 为离散音频词元模型提供干净、低失真且保留空间线索的波形输入 | [Moshi](https://kyutai.org/assets/pdfs/Moshi.pdf)（Mimi）、[Qwen2-Audio](https://qwenlm.github.io/blog/qwen2-audio/)、[EnCodec](https://arxiv.org/abs/2210.13438)、[DAC](https://arxiv.org/abs/2306.06546) | 免提全双工仍需数字播放参考做线性 AEC；谱形改动会改写离散词元，常配观测加回 |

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

> **价格与料号时效声明（核验日期：2026-12-27）**：下列器件型号与美元 BOM 拆解用于展示结构性成本比例与硬件选型硬约束（按消费电子十万级出货量级估算），不构成实时供应商报价；量产立项前须按当季代理商报价与整机实测复核。

### 2.1 代表性电声器件、总线与 DSP 生态参考

| 器件 / 生态类别 | 代表料号或参考平台 | 关键工程参数（一手规格书口径） | 选型边界与常见坑点 |
|---|---|---|---|
| **高 AOP MEMS 麦克风** | TDK [MMICT4078-00-908](https://product.tdk.com/en/search/sw_piezo/mic/mems-mic/info?part_no=MMICT4078-00-908)；ADI [ADMP411（AN-1328）](https://www.analog.com/en/resources/app-notes/an-1328.html) | MMICT4078：$135\ \mathrm{dB\ SPL}$ @ $10\%\ \mathrm{THD}$ / $130\ \mathrm{dB\ SPL}$ @ $1\%\ \mathrm{THD}$；ADMP411：$131\ \mathrm{dB\ SPL}$ @ $10\%\ \mathrm{THD}$ | 横向对比必须对齐 THD 门限与 A 计权口径；模拟削波无法靠 24 位数字 DSP 修复 |
| **车载音频同步总线** | ADI [AD2426 / AD2427 / AD2428W（A²B）](https://www.analog.com/media/en/technical-documentation/data-sheets/ad2426-ad2427-ad2428.pdf#page=4) | 两线双绞线菊花链；上下行各最多 $32$ 路；AD2428W 节点距 $\le 15\ \mathrm{m}$、全链 $\le 40\ \mathrm{m}$；$48\ \mathrm{kHz}$ 接口传输 $< 50\ \mu\mathrm{s}$ | 同一 A²B 域锁定时无相对 SRO；接入蓝牙/USB/跨 ECU 以太网流仍须前置 ASRC |
| **板级数字总线** | PDM / I²S / TDM8 / MIPI SoundWire / USB UAC2 | PDM 双麦复用单线（$1.024$～$3.072\ \mathrm{MHz}$）；$48\ \mathrm{kHz}$ TDM8（32-bit）位时钟 $12.288\ \mathrm{MHz}$ | 区分物理总线 SoundWire v1.3 与配置规范 DisCo v2.0；PDM 须补偿半周期边沿偏斜 |
| **定点与块浮点 DSP 库** | XMOS `lib_xcore_math`、ADI SHARC、Cadence HiFi、[ARM CMSIS-DSP](https://github.com/ARM-software/CMSIS-DSP) | BFP 块浮点共享指数保弱信号平方精度；CMSIS-DSP 定点 FIR 用 64 位累加器末尾右移截断 | 与最近偶数舍入差至多 $1\ \mathrm{LSB}$；`Q1.15` 直接平方在 $-48.2\ \mathrm{dBFS}$ 即下溢归零 |
| **端侧推理运行时** | [ONNX Runtime](https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html)、[TensorFlow Lite Micro](https://github.com/tensorflow/tflite-micro) | 支持动态/静态 PTQ、`W8A16` 混合精度及显式 `intra_op`/`inter_op` 线程控制 | `.tflite` 文件体积远小于真实 SRAM `tensor arena`；`INT8` 压缩 $4\times$ 不等于提速 $4\times$ |

### 2.2 七类产品形态硬约束包络与消费级美元 BOM 参考表

| 产品形态 | 阵列与总线 | 算力、功耗与热预算 | 延迟红线 | 核心合规与认证 |
|---|---|---|---|---|
| **智能音箱** | 2～6 麦圆阵/线阵（PDM/I²S/TDM） | 多核 SoC/DSP；$1$～$5\ \mathrm{W}$ 被动散热 | 唤醒 $<200$～$300\ \mathrm{ms}$；通话 $<150\ \mathrm{ms}$ | 误触发率 $\le 0.05$～$0.1$ 次/h、EMC |
| **会议条形机与吸顶阵** | 4～16 麦线阵/面阵（TDM/Dante/UAC） | 中高端 SoC/DSP+NPU；$5$～$25\ \mathrm{W}$ | 上行 DSP $20$～$40\ \mathrm{ms}$；端到端 $<150\ \mathrm{ms}$ | Teams Rooms（`TCLw`、ETSI TS 103 224、`3QUEST`）、Zoom Rooms |
| **智能座舱** | 4～16+ 麦顶棚与头枕阵（A²B 同步域） | 车规 DSP/座舱 SoC；音频子系统 $2$～$8\ \mathrm{W}$ | ICC $\Delta_{\mathrm{Rx}} < 15\ \mathrm{ms}$（量产 $4$～$10\ \mathrm{ms}$） | ITU-T P.1100～P.1150、车规芯片 AEC-Q100（可靠性标准，非回声消除） |
| **智能手机多麦** | 3～4 麦分布（底/顶/听筒/相机侧，约 $15\ \mathrm{cm}$ 机身孔径；模拟/PDM/SoundWire） | 复用手机主 SoC 与低功耗音频 DSP/NPU；音频子系统约 $120\ \mathrm{mW}$（$50$～$200\ \mathrm{mW}$） | 通话上行约 $40\ \mathrm{ms}$（$<30$～$50\ \mathrm{ms}$）；录像声画同步 $<20\ \mathrm{ms}$ | 3GPP / ITU-T 终端语音规范、运营商 VoLTE/VoNR 认证、SAR |
| **TWS 与智能眼镜** | 2～4 麦气导 + 内麦/骨导 VPU | 超低功耗蓝牙 SoC；单耳 $5$～$15\ \mathrm{mW}$、眼镜 $20$～$60\ \mathrm{mW}$ | 通透首陷波 $\ge 5\ \mathrm{kHz}$ 要求 $\le 100\ \mu\mathrm{s}$；通话 $<30$～$60\ \mathrm{ms}$ | 蓝牙 HFP / LE Audio、整机温升与 SAR |
| **医疗与 OTC 助听器** | 2～4 麦双耳无线协同（PDM + NFMI/BLE） | 助听专用 ASIC/DSP；$1$～$3\ \mathrm{mW}$、续航 $16$～$24\ \mathrm{h}$ | 本地直通预算 $5$～$10\ \mathrm{ms}$ | IEC 60601-2-66、FDA 21 CFR 800.30（2025 版，限 OTC 气导）、ANSI/CTA-2051、OSPL90 |
| **工业 IoT 边缘节点** | 1～4 麦或超声 MEMS（模拟/低速 PDM） | 常开 VAD 核（$10$～$200\ \mu\mathrm{W}$）+ 休眠 MCU/NPU（$10$～$100\ \mathrm{mW}$） | 事件唤醒 $50$～$200\ \mathrm{ms}$；续航 $1$～$5$ 年 | 工业 EMC（IEC 61000）、化工防爆（ATEX/IECEx） |

**四类主流消费/会议终端音频前端美元 BOM 参考拆解**（十万级出货量级教学估算；产线终检 EOL 治具、认证费与 NRE 另计）：

| 音频前端 BOM 科目 | 6 麦智能音箱 | 8 麦会议条形机 | 3～4 麦智能手机 | 单耳 3 麦 TWS 耳机 | 主要成本驱动因素 |
|---|---:|---:|---:|---:|---|
| MEMS 麦 + 骨导/内麦 | \$1.8–\$3.0 | \$3.2–\$5.6 | \$1.2–\$2.2 | \$1.5–\$2.8 | $66$～$69\ \mathrm{dB}$ 高 SNR 模拟/PDM 硅麦与 VPU 单价差 |
| 编解码 / 多路 ADC / TDM | \$1.2–\$2.2 | \$2.5–\$4.5 | 复用手机 SoC / Codec | 集成于蓝牙 SoC | 通道数、$105+\ \mathrm{dB}$ 动态范围与同步时钟 |
| 声学结构（FPC / 泡棉 / ePTFE） | \$0.6–\$1.2 | \$1.5–\$3.0 | \$0.5–\$1.1 | \$0.4–\$0.9 | 密封防漏、减震隔振与 IP68 防水膜 |
| 音频前端算力分摊（DSP / NPU） | \$1.5–\$3.0 | \$5.0–\$12.0 | 复用手机 SoC / DSP | \$2.0–\$4.0（整颗 SoC） | 是否承载神经分离/WPE 与认证余量 |
| **前端音频子系统 BOM 合计** | **\$5.1–\$9.4** | **\$12.2–\$25.1** | **\$1.7–\$3.3**（不含主 SoC） | **\$3.9–\$7.7** | 产线 $5$～$30\ \mathrm{s}$ 声学盒终检与认证费另列 |

---

## 三、ITU-T 与行业声学评测标准 2026 版次追踪

> **核验日期：2026-12-27**。正式产品合规签收前，务必前往 ITU-T / ETSI 官网核对目标地区的最新生效条款编号与测量条件。

| 标准编号 | 当前追踪版次 / 状态 | 核心适用范围与工程要点 | 常见误用警示 |
|---|---|---|---|
| **ITU-T P.340** | [07/2026 预发布版](https://www.itu.int/rec/T-REC-P.340-202607-P)（历史常用 [05/2000](https://www.itu.int/rec/T-REC-P.340-200005-S)） | 免提终端传输特性与双讲全双工分级（Type 1/2a/2b/2c/3，收发衰减 + $\mathrm{TELR}_{\mathrm{dt}}$）；承接已撤销 [G.167](https://www.itu.int/rec/T-REC-G.167) | 单讲 ERLE 高不能替代双讲衰减与 $\mathrm{TELR}_{\mathrm{dt}}$ 联合分档 |
| **ITU-T G.168** | [现行生效](https://www.itu.int/rec/T-REC-G.168) | 数字网络回声消除器（电信网混合电路阻抗失配） | 不等同于房间声学回声消除规范 |
| **ITU-T P.835** | [07/2026 现行版](https://www.itu.int/rec/T-REC-P.835-202607-I/en) | 三维主观听测方法（三次独立聆听分别评 `SIG`、`BAK`、`OVRL`） | `DNSMOS` 等自动化模型不能替代 P.835 真人签收 |
| **ITU-T P.566** | [07/2026 版](https://www.itu.int/rec/T-REC-P.566/en) | 单端无参考客观语音质量预测 | 仅适研发回归筛选，不可替代 P.835 / P.808 主观验收 |
| **ITU-T P.862 / P.863** | **[P.862（PESQ）已于 2024-01-05 废止](https://www.itu.int/rec/T-REC-P.862/en)**；由 [P.863（POLQA）](https://www.itu.int/rec/T-REC-P.863/en) 接替 | 全参考客观语音质量评估（窄带至全频带） | PESQ 仅作旧文献复现；POLQA 内置时间对齐，不能替代硬件延迟实测 |
| **ITU-T P.808 / P.804 / P.831 / P.832** | 现行生效（[P.804](https://www.itu.int/rec/T-REC-P.804/en)、[P.831](https://www.itu.int/rec/T-REC-P.831/en)、[P.832](https://www.itu.int/rec/T-REC-P.832/en)） | P.808 众包听测质控（黄金题与陷阱题）；P.804 支撑 [SigMOS](https://github.com/microsoft/SIG-Challenge/tree/main/ICASSP2024/sigmos)；P.832 免提主观评估 | 自动化回归须防生成式音素幻觉与单声道下混抹除空间线索 |
| **ITU-T P.1100–P.1150** | 车载语音标准族（如 [P.1110](https://www.itu.int/rec/T-REC-P.1110-201703-S)） | P.1100/1110/1120 窄/宽/超宽带免提；P.1130 子系统；P.1140 紧急 eCall；P.1150 车内通信 ICC（$\Delta_{\mathrm{Rx}} < 15\ \mathrm{ms}$） | ICC 闭环啸叫增益裕度（$\ge 6\ \mathrm{dB}$）须与附加强化延迟同步核验 |
| **ITU-T P.501 / P.57 / P.58 & ETSI** | 现行生效 | P.501 复合源信号 CSS（$350\ \mathrm{ms}$ 周期）；P.57/P.58 人工耳与 HATS 工装；ETSI TS 103 224 声场复现与 TS 103 106 `3QUEST` | 实验室工装校准与声场复现口径须写入验收规格书 |

---

## 四、开源工具链与上游 129 仓维护契约

### 4.1 核心开源音频与阵列工具库速查

| 开源库 | 源码许可 | 核心功能与对应任务 | 版本与维护注意（核验日期：2026-12-27） |
|---|---|---|---|
| `pyroomacoustics` | MIT | 镜像法/射线追踪房间仿真、STFT、DOA、波束与 BSS | PyPI `v0.10.1`；本仓封存房间资产锁定 `v0.10.0` |
| `Acoular` | BSD-3-Clause | 声学成像 CSM、DAS、CLEAN-SC、DAMAS 与标定 | PyPI `v26.08`（按年份编号发布） |
| `doatools` | MIT | 阵列流形、差分协同阵、MUSIC/ESPRIT 与稀疏 DOA | 活跃维护；调用前核对轴序与角度零点 |
| `nara_wpe` | MIT | NumPy/PyTorch 多通道 WPE 去混响参考实现 | `v0.0.11` 离线与在线同名 `delay` 实读帧号相差 $1$～$2$ 帧 |
| `pyfar` / `libmysofa` | MIT / BSD-3-Clause | 扫频反卷积与 SOFA 生态（`pyfar v0.8.1`）；轻量 C HRTF 读取（`libmysofa v1.3.5`） | 接入前核对 AES69 SOFA 坐标系与插值契约 |
| `pb_bss` / `ESPnet` / `SpeechBrain` | MIT / Apache-2.0 | 统计空间混合（cACGMM/GSS）、TF-GridNet、CHiME 基线与声纹 | 源码许可与预训练权重协议须分开核验 |
| `pyannote.audio` | MIT（源码） | 神经说话人日志、VAD 与声纹流水线 | `v4.1.0`；Hugging Face 权重多为 CC BY 4.0 或门控条款 |
| WebRTC AEC3 / SpeexDSP / Silero VAD | BSD-3-Clause / MIT | 工业实时 AEC3/AUMDF 与轻量 VAD | 勿与已停更旧 `py-webrtcvad` 混淆；商用须核查专利条款 |

### 4.2 上游 129 个 Git 仓与 2 个归档源的季度治理策略

本仓库通过严格只读锁定清单管理外部学术与工业代码参考，截至 **2026-12-27** 涵盖 **129 个 Git 上游仓库**与 **2 个非 Git 归档源**。前者登记于 [`codes/chapters/ch00/SOURCES.lock.json`](../codes/chapters/ch00/SOURCES.lock.json)，基线核验日期 `2026-11-17`，配 32 条稀疏排除规则以剔除 LFS/模型权重/大音频；后者登记于 [`codes/chapters/ch00/ARCHIVE_SOURCES.lock.json`](../codes/chapters/ch00/ARCHIVE_SOURCES.lock.json)。

**季度滚动更新策略（Quarterly Rolling Update Policy）**：

1. **季度核验节奏（Q1 / Q2 / Q3 / Q4 末）**：每季度末仅在 Layer 4 年鉴与锁表范围内执行一次增量巡检——复查 CHiME / DCASE 赛事日程状态、ITU-T / ETSI 预发布标准转正状态、主流开源库破坏性 API 变更（如 `nara_wpe`、`Acoular`、`pyroomacoustics`、`pyannote.audio`）以及典型硬件停产/替代料号，**不反向改写已冻结的印刷卷核心推导正文**；
2. **只读核验与不覆写历史报告**：上游仓状态核验坚持离线验证，新审计结果统一写入 `*_current.json`，保持既有历史审计报告原字节不动，绝不将源码拉取等同于数值复现通过；
3. **代码、权重与数据三轨分离许可**：新增或升级上游条目时，必须分别核对源码许可证、预训练权重条款与基准数据集协议，并在本年鉴顶部刷新 `核验日期`。
