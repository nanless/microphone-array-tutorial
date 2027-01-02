# 多麦克风阵列信号处理教程 · 导读与导航

🌐 **简体中文** ｜ [English](../chapters_en/00_overview.md)

两支麦克风听到同一声响时，哪支先收到？测出到达时间差后，既可以判断声源方向，也可以把两路波形对齐相加来压低噪声。本书从这个日常直觉出发，一路讲到同时讲话、扬声器回声、房间混响，以及实时硬件的时钟、延迟与功耗边界。

- **零基础起步**：先试玩[7 大浏览器交互实验室](../assets/readme/lab/README.md)，再花 15 分钟跑通[入门前哨（`00a_quickstart.md`）](00a_quickstart.md)的两麦微代码，随后**直接进入[第 1 章](01_problem-definition.md)**（第 0 章数学页可按需随查，无需提前硬啃）。
- **按问题直达算法**：对照第 1 节分工表进入[定位](04_doa-estimation.md)、[波束形成](05_beamforming.md)、[回声消除](06_aec.md)、[去混响](07_wpe-dereverberation.md)、[语音分离](08_speech-separation.md)或[声源追踪](09_source-tracking.md)。
- **工程落地与排错**：直达[第 10 章实时工程](10_engineering-practice.md#sec-10-1)、[听感排错速查卡](../solutions/cheatsheets/symptom_troubleshooting.md)与压轴总选型[第 11 章](11_selection-guide.md)。

---

## 1. 这是一份什么样的教程

全书主线围绕一个日常场景展开：你站在 3 米外对智能音箱说话，房间里同时存在目标直达人声、墙面反射混响、音箱自身播出的回声，以及旁边电视或他人的定向干扰。先看图 181，一图看懂客厅声场与六大核心模块的职责分工（窄屏可[查看图 181 原图](../figures/fig181_living_room_pipeline_overview.png)）：

![图181：客厅复杂声场与麦克风阵列六大核心处理链路全景](../figures/fig181_living_room_pipeline_overview.png)

读图 181 时只需记住两点：上半区画出四种同时扑向 4 麦阵列的声波，下半区按教材章节顺序列出六大模块各自对付哪一个难题（实际工程里的级联先后与参考取点，例如必须先做 AEC 再做自适应波束，将在[第 10 章 §10.1](10_engineering-practice.md#sec-10-1)统一敲定）。下表把这六项任务的输入前提与交付输出区分开来：

| 任务 | 解决什么实际问题 | 交付输出与必需先验 |
|---|---|---|
| 声源定位（DOA） | 判断讲话声来自哪个方向 | 方向角或坐标估计（不输出音频波形） |
| 波束形成（Beamforming） | 定向拾取目标语音、压低旁向干扰 | 单声道或双耳增强音频（需目标方向或空间统计） |
| 声学回声消除（AEC） | 减除音箱自身外放耦合回麦克风的回声 | 残差音频（需接入同步的播放参考信号） |
| 去混响（WPE，加权预测误差法） | 削弱多次墙面反射造成的晚期混响拖尾 | 去尾后的音频（需同步核查目标语音保真） |
| 语音分离 | 把同时开口的多人语音拆成独立音轨 | 多路音轨或目标音轨（需处理跨块槽位对齐，避免说话人跳换通道） |
| 声源追踪 | 把含噪、间断的方向观测连成平滑轨迹 | 连续的方向与角速度状态（需统一时间戳） |

留意第三列的分工：定位与追踪输出的是角度和轨迹状态，波束形成、AEC、WPE 和分离输出的才是音频波形。

在翻开正文之前，初学者只需先学会看懂全书反复出现的三张基础图形。图 182 把同一句包含两个音节的人声同时摆进时域、频域和空域三张“透视卡”里，一眼就能看出它们各自回答什么问题（窄屏可[查看图 182 原图](../figures/fig182_beginner_three_views.png)）：

![图182：同一句人声的三张“透视卡”——波形图、语谱图与波束方向图](../figures/fig182_beginner_three_views.png)

**三步看懂全书基础图形**（对照图 182 `(a)`～`(c)`）：

1. **波形图（`(a)`，回答“何时响、多大声”）**：横轴是时间，纵轴是归一化声压幅值。图里两个隆起的包络就是两个音节；上下越宽代表越响，轮廓毛刺越密说明随机底噪越强，两支麦的波峰若左右错开就是到达时间差。
2. **语谱图（`(b)`，回答“有哪些音高与共振峰”）**：横轴是时间，纵轴是频率（下低音、上高音），亮色代表高能量。清晰人声呈现一条条横排谐波亮纹；音节结束后亮纹向右拖出模糊尾巴是房间混响，整片均匀浅底色是宽带背景噪声。
3. **波束方向图（`(c)`，回答“从哪边传来”）**：圆周代表来波方位角，半径代表阵列对该方向的增益。图 `(c)` 中绿线主瓣对准 `+30°`（归一化幅度 `1.0`），凹进去的深槽叫零陷，用来压制旁向干扰；注意下方约 `+150°` 还对称长出一个等大后瓣，这是直线阵列分不清前后镜像的直观表现，将在[第 3 章](03_array-geometry.md)详讲。

---

## 2. 四层架构、三卷精装与 21 个正文文件一览

为了把稳定原理、深度证明、习题答案和易变硬件行情物理隔离，本书采用**四层半衰期知识架构**，并支持在线互动阅读与便携三卷精装 PDF：

| 层级与卷册归属 | 仓库路径 | 承载内容与使用方式 |
|---|---|---|
| **Layer 1 · 核心教材主干（卷一、卷二；附录入卷三）** | `chapters/`（21 篇） | **卷一（基础原理与核心任务）**：导读、入门前哨、按需数学热身第 0 章与第 1～9 章核心算法，共 12 篇。<br>**卷二（实时工程、前沿专题与系统选型）**：按自然章序收录第 10 章实时工程、第 11 章总结与选型指南与第 12～15 章四篇扩展专题，共 6 篇；阅读时仍推荐学完扩展专题后压轴精读第 11 章。附录 A/B/C 共 3 篇归入卷三作为速查手册合印。 |
| **Layer 2 · 进阶深度与数学急救** | [`../deep-dives/README.md`](../deep-dives/README.md) | 18 张按章反查的数学急救卡（[`math-toolbox.md`](../deep-dives/math-toolbox.md#card-m01)）与 AEC、DOA/波束、去混响/分离/追踪三份长推导专题手册，按需直查不挡主线。 |
| **Layer 3 · 独立题解卷与排错（卷三）** | [`../solutions/README.md`](../solutions/README.md) | 卷三合印全部 **360 道标准题解**（`E00-01`～`E17-13`）与[附录 A](16_appendix-symbols-math.md)/[B](17_appendix-guide.md)/[C](18_appendix-advanced-math.md) 速查手册，并配套按坏声音反查根因的[听感排错速查卡](../solutions/cheatsheets/symptom_troubleshooting.md)；正文只保留题干与折叠切入提示。 |
| **Layer 4 · 活体生态年鉴（不入印刷卷）** | [`../ecosystem/README.md`](../ecosystem/README.md) | 季度滚动更新的学术赛历、芯片料号、七类终端 BOM、2026 标准版次与 129 个开源参考仓治理契约。 |

与文字教材配套的还有**三大互动动手组件**：**7 大零安装浏览器交互实验室**（[`../assets/readme/lab/README.md`](../assets/readme/lab/README.md)，含盲源语音分离实验室）、**12 个纯 NumPy 可破坏/填坑微玩具**（[`../micro_toys/README.md`](../micro_toys/README.md)），以及 **12 组 53 段真实人声听诊室**（[`../assets/real_audio_clinic/`](../assets/real_audio_clinic/)）。

全书正文采用统一的三档阅读制度：**无标小节**为核心主干（首遍必读）；**`[★★ 进阶选读]`**为算法变体与扩展推导（首遍可跳过）；**`[★★★ 专题深化]`**依赖[附录 C](18_appendix-advanced-math.md)高阶工具（按需查阅）。下表列出全部 21 篇正文文档：

| 编号 | 文件 | 难度与定位 | 建议学习重点 |
|---|---|---|---|
| 导读 | `00_overview.md`（本页） | 入门 | 客厅全景、三张读图透视卡、四层架构与唯一学习路径总表 |
| 入门前哨 | `00a_quickstart.md` | 入门 | 15 分钟两麦动手营、尺子心算、15 行纯 NumPy 代码与 `toy01` 破坏体验 |
| 第 0 章 | `00_math-foundations.md` | 按需查阅 | **非拦路墙**：4 张口算热身直觉卡、全书数学工具检索与 16 道基础练习 |
| 第 1 章 | `01_problem-definition.md` | 入门 | 远场任务、分贝与信噪比、四麦 `+6 dB` 收益、双耳定位线索 |
| 第 2 章 | `02_basics-signal-model.md` | 进阶 | 时延与导向矢量共轭内积、房间混响与 STFT、空间协方差与方向图 |
| 第 3 章 | `03_array-geometry.md` | 进阶 | 六类几何对比、空间混叠栅瓣、稀疏协同阵与阵列标定 |
| 第 4 章 | `04_doa-estimation.md` | 较难 | 时差与空间扫描、近场定位、子空间法、宽带聚焦与分辨界 |
| 第 5 章 | `05_beamforming.md` | 较难 | 延迟求和与超指向、MVDR/LCMV 与稳健加载、GSC 与掩码波束 |
| 第 6 章 | `06_aec.md` | 较难 | 核心主干轨（必读）与进阶长推导（深链至 `deep-dives/aec-advanced-filters.md`） |
| 第 7 章 | `07_wpe-dereverberation.md` | 进阶 | 延迟线性预测直觉、离线与在线递推 WPE、保护窗边界 |
| 第 8 章 | `08_speech-separation.md` | 较难 | 排列模糊与盲源分离、导引源分离（GSS）、深度掩码与流式拼接 |
| 第 9 章 | `09_source-tracking.md` | 较难 | 卡尔曼与粒子滤波、多目标数据关联、圆周平均与轨迹生命周期 |
| 第 10 章 | `10_engineering-practice.md` | 进阶 | 全链路级联、时钟同步与 SRO、定点范围、延迟算力功耗预算与评测 |
| 第 11 章 | `11_selection-guide.md` | 压轴总选型 | **推荐学完核心与专题后压轴精读**：硬约束漏斗、帕累托折中与可执行验收规格 |
| 第 12 章 | `12_acoustic-imaging.md` | 扩展专题Ⅰ | 工业声学相机、互谱矩阵、点扩散函数、DAMAS/CLEAN-SC 反卷积与计量校准 |
| 第 13 章 | `13_distributed-enhancement.md` | 扩展专题Ⅱ | 低带宽分布式无线协同（DANSE）、节点压缩广播、晶振频偏与丢包容错 |
| 第 14 章 | `14_spatial-wearable-arrays.md` | 扩展专题Ⅲ | 全景声声场、可穿戴双耳匹配、抗风跨模态融合与通透延迟梳状边界 |
| 第 15 章 | `15_target-extraction-diarization.md` | 扩展专题Ⅳ | 条件目标提取、近场距离气泡、多人会议日志与视听对齐 |
| 附录 A | `16_appendix-symbols-math.md` | 速查 | 全书统一符号总表、中英术语词典与常见数值陷阱练习 |
| 附录 B | `17_appendix-guide.md` | 速查 | 文献与挑战赛地图、工程排错表、核心公式速查卡与综合实战 |
| 附录 C | `18_appendix-advanced-math.md` | 进阶速查 | 关卡 3 进阶数学工具箱（$\mathrm{SO}(3)$、Z 域多相、凸优化、EM 与球谐） |

> **为什么推荐把[第 11 章《总结与选型指南》](11_selection-guide.md)作为压轴总选型？** 第 11 章横向汇总了核心算法（第 1～9 章）、实时硬件预算（第 10 章）与四类扩展终端专题（第 12～15 章）的指标折中与验收红线。学完核心与专题后再通读第 11 章，能把零散算法一次串成完整的产品规格书；当然，项目负责人与系统架构师也可以先浏览[§11.1～§11.2](11_selection-guide.md#sec-11-1)摸清约束红线，再按需回查各章。

---

## 3. 各篇内容与学习目标

### [00a · 入门前哨：15 分钟两麦动手营](00a_quickstart.md)

零门槛试听 7 大浏览器实验室与真实房间对比，用“$3.4\ \mathrm{cm} \approx 100\ \mu\mathrm{s}$”尺子心算和小学生整数例子弄懂两麦 `+3.01 dB` 降噪，复制 15 行纯 NumPy 代码亲手跑通并体验 `toy01` 反号相消破坏实验。

### [00 · 按需数学热身与全书工具索引](00_math-foundations.md)

不是第 1 章的拦路墙，零基础读者可直接跳过。正文仅保留 4 张口算友好的热身直觉卡（分贝与 `+3/+6 dB`、复相量与共轭内积、STFT 与空间相干、特征值与对称预白化），把全部长推导收口指向[统一数学急救工具箱](../deep-dives/math-toolbox.md#card-m01)与[附录 C](18_appendix-advanced-math.md)，并保留全部 16 道基础练习。

### [01 · 问题定义与双耳启示](01_problem-definition.md)

从客厅远场语音场景切入，建立功率、分贝、信噪比与麦克风物理特性的直觉，手算四支麦将独立底噪压低 `6 dB` 的过程。随后对照人类双耳的时间差、声级差与耳廓谱形，衔接多通道空间观测原理。

### [02 · 基础：声音到达阵列时发生了什么](02_basics-signal-model.md)

搭建全书通用的声学与数学模型：传播时延如何转为频域导向矢量（及共轭内积为何不能省）、墙面反射如何形成房间冲激响应（RIR）与混响，以及如何用 STFT 统计空间协方差并读懂波束方向图。

### [03 · 阵列几何形态](03_array-geometry.md)

对比线阵、圆阵、平面阵、球阵与稀疏协同阵，讲清孔径与波长分辨率、前后镜像模糊、空间混叠栅瓣与宽带消歧，以及阵元位置与通道时延标定。读完后，你能按产品结构筛选合理布局。

### [04 · 声源定位 DOA 估计](04_doa-estimation.md)

依次展开互相关时差估计、空间网格扫描、高分辨子空间法、宽带聚焦与数据驱动定位，并给出定位精度下界。读完后，你能按混响强度、声源数与算力选型，并解释多径假峰与相干坍缩成因。

### [05 · 波束形成 Beamforming](05_beamforming.md)

讲解延迟求和、小孔径超指向与差分、自适应零陷（MVDR/LCMV）、对角加载稳健化及掩码混合波束。读完后，你能推导核心波束权重，避免高信噪比 MPDR 偏角自消，并定量权衡白噪声增益与指向性指数。

### [06 · 声学回声消除 AEC](06_aec.md)

核心主干打通参考取点、分区块频域自适应滤波、双讲冻结、非线性失真上限与阵列级联；子带、APA 与频域卡尔曼长推导按需深链至[声学回声消除进阶手册](../deep-dives/aec-advanced-filters.md#sec-2-1)。读完后，你能规划回声路径并制定完整验收指标。

### [07 · 去混响 WPE](07_wpe-dereverberation.md)

讲解无干净参考条件下的加权预测误差（WPE）：跳过保护间隔预测并减去晚期混响拖尾，同时保护直达声与早期反射。读完后，你能掌握离线与在线递推更新及防谐波自抵消的调参边界。

### [08 · 语音分离](08_speech-separation.md)

梳理多人重叠语音的三条路线：统计盲源分离、基于活动先验的导引源分离（GSS）与深度掩码流式分离（CSS）。读完后，你能识别输出槽位排列模糊的根源，并处理长录音拼接时的翻转与跳变。

### [09 · 声源追踪 Source Tracking](09_source-tracking.md)

从卡尔曼滤波的“预测—门控—更新”闭环出发，延伸到粒子滤波、圆周角度平均、多目标关联与轨迹生命周期状态机。读完后，你能把含噪、间断的单帧方向观测平滑地反馈给自适应波束形成器。

### [10 · 工程实现、评测与产业实践](10_engineering-practice.md)

明确全书前端权威级联架构，逐项核算端到端延迟、时钟同步与采样率漂移（SRO）、定点动态范围、坏麦降维重构及算力功耗预算，并给出一致的客观与主观听测方案。

### [11 · 总结与选型指南（压轴总选型）](11_selection-guide.md)

面向产品落地的压轴决策手册：先用延迟、内存与功耗红线筛除不可行方案，再在抑噪、保真与稳健性前沿权衡。结合音箱、车载、会议室与可穿戴实例，帮助读者起草可量化验收的产品规格书。

### [12 · 扩展专题Ⅰ：声学成像与噪声源诊断](12_acoustic-imaging.md)

面向工业异响排查与气动声学测试（建议先读第 2、3、5 章），讲解从互谱矩阵到 DAMAS/CLEAN-SC 反卷积源强映射，并辨析传感器标定与声压/声功率计量换算。

### [13 · 扩展专题Ⅱ：分布式麦克风协同增强](13_distributed-enhancement.md)

面向带宽受限的多节点无线协同拾音（建议先读第 2、5、10 章），推导压缩广播等效集中式滤波的条件（DANSE），分析交替迭代收敛、链路量化、晶振频偏补偿与丢包回退。

### [14 · 扩展专题Ⅲ：空间声场采集、参数化编码与可穿戴阵列](14_spatial-wearable-arrays.md)

面向全景声录制、智能眼镜、耳机与助听器（建议先读第 1、2、5 章），覆盖一阶全景声编码旋转、不规则微阵列双耳匹配、抗风跨模态自语音融合及通透模式梳状滤波延迟边界。

### [15 · 扩展专题Ⅳ：条件目标说话人提取、多通道日志与远场多模态前端](15_target-extraction-diarization.md)

面向个人语音提取与多人重叠会议转写（建议先读第 2、5、8 章），讲解声纹、近场距离气泡、说话人日志与视听唇动融合，对比模块化级联与端到端多说话人架构取舍。

### [16 · 附录 A：符号、术语、数学](16_appendix-symbols-math.md)

全书统一的符号总表、中英术语词典与常见数值陷阱速查手册（附 15 道复算练习），日常阅读随手翻查即可。

### [17 · 附录 B：路径、地图、前沿、排错、练习、复现](17_appendix-guide.md)

汇总领域经典教材与挑战赛地图、按“现象—根因—定位—修复”组织的排错表、核心公式速查卡，以及 13 道综合代码实战题与插图复现说明。

### [18 · 附录 C：进阶数学工具箱（关卡 3 按需查阅）](18_appendix-advanced-math.md)

独立收录全书**关卡 3**高阶数学工具（§18.1～§18.6）：四套三维坐标系与 $\mathrm{SO}(3)$、Z 域多相、张量与舒尔补、凸优化/MM、EM/匈牙利指派及球谐函数，与[统一数学急救工具箱](../deep-dives/math-toolbox.md#card-m13)互补，供扩展专题按需直查。

---

## 4. 阅读顺序与按需补数学节奏

完成[入门前哨（`00a`）](00a_quickstart.md)的两麦实验后，**不必先把第 0 章从头啃完**。推荐采用“主线直行、遇阻即查”的四关卡轻快节奏：

1. **先直入第 1 章（按需扫一眼[§0.1](00_math-foundations.md#sec-0-1)）**：用 15 分钟两麦实验与分贝/方向角热身卡，直接通读[第 1 章](01_problem-definition.md)建立多麦增益与双耳直觉（想看全局产品约束可顺手翻[第 11 章 §11.1～§11.2](11_selection-guide.md#sec-11-1)）。
2. **第 2～3 章（按需翻[§0.2](00_math-foundations.md#sec-0-2)）**：遇到复相量、共轭内积、STFT 重建时，回头对照热身卡与图 84，顺畅拿下声学信号模型与阵列几何。
3. **第 4～10 章核心主干（按需翻[§0.3～§0.5](00_math-foundations.md#sec-0-3)与[数学急救工具箱](../deep-dives/math-toolbox.md#card-m01)）**：只读无标核心主干，每章搭配对应的浏览器实验室与纯 NumPy 微玩具，遇到 SVD、Woodbury、Wirtinger 或卡尔曼证明时直查工具箱卡片 `M-01`～`M-12`。
4. **扩展专题与压轴总选型（第 12～15 章 + 第 11 章）**：按产品方向选读第 12～15 章并按需查[附录 C](18_appendix-advanced-math.md)（关卡 3 工具 `M-13`～`M-18`），最后通读[第 11 章](11_selection-guide.md)完成跨方案帕累托权衡与验收规格收敛。

---

## 5. 全书唯一完整学习路径（三条定制路线）

全书的学习路线统一以本节与图 128 为唯一事实源，其余入口均指向此处。先看图 128 总览四道前置关卡与三条定制路线（窄屏可[查看图 128 原图](../figures/fig128_book_roadmap_tracks.png)）：

![图128：全书四道前置关卡与三条定制学习路线](../figures/fig128_book_roadmap_tracks.png)

读图 128 时上下对照看最省力：上半区四个圆角框从左到右标出四道按需数学关卡，依次为 `1A` 实数与直觉、`1B` 波形与时频、`02` 核心算法底座 2A–2C，以及虚线框标注的按需 `03` 专题箱；下半区把不同时间预算的读者明确分为以下三条可执行路线：

| 学习路线 | 适合读者与时间预算 | 精确阅读与动手顺序 | 完成后核心收获 |
|---|---|---|---|
| **路线 1：周末直觉速通** | 零基础跨行、产品经理、准备面试<br>**约 6 小时** | [入门前哨（`00a`）](00a_quickstart.md) ＋ [§0.1 热身卡](00_math-foundations.md#sec-0-1) → [第 1 章](01_problem-definition.md) → [第 11 章 §11.1～§11.2](11_selection-guide.md#sec-11-1) ＋ 试玩[四麦实验室](../assets/readme/lab/array-lab.html)与 [`toy01`](../micro_toys/toy01_two_mic_align.py) | 跳过大矩阵推导，建立分贝、多麦降噪、双耳线索与产品硬约束的清晰直觉 |
| **路线 2：核心算法工程师** | 在校课程、音频算法与嵌入式前端研发<br>**约 4 周** | 边读边查[§0.1～§0.5](00_math-foundations.md#sec-0-1)：[第 1～3 章](01_problem-definition.md) → [第 4～9 章无标核心主干](04_doa-estimation.md) → [第 10 章实时工程](10_engineering-practice.md) → 压轴精读[第 11 章](11_selection-guide.md)；配套 7 大实验室、`toy01`～`toy11` 与[听感排错速查卡](../solutions/cheatsheets/symptom_troubleshooting.md) | 贯通定位、波束、AEC、WPE、分离、追踪、时钟与延迟预算，能独立落地并排障 |
| **路线 3：前沿研究与全书精读** | 科研复现、声学相机/无线/穿戴专攻<br>**长期精读** | 路线 2 核心主线 ＋ [第 12～15 章四篇扩展专题](12_acoustic-imaging.md)（含 `toy12`）→ 压轴对标[第 11 章](11_selection-guide.md) ＋ 按需精读 [`deep-dives/`](../deep-dives/README.md) 与[附录 C](18_appendix-advanced-math.md) ＋ 对照[活体生态年鉴](../ecosystem/frontiers.md#sec-1-1)与[源码手册](../codes/chapters/ch00/research/README.md) | 掌握高阶矩阵与球谐工具、四类前沿专题、顶会评测口径与上游开源实现复现 |

### 路径 A：周末直觉速通（约 6 小时）

1. 先看本页图 181 与图 182，花 15 分钟跑通[入门前哨（`00a`）](00a_quickstart.md)的两麦微代码与 `toy01` 反号相消实验，并在浏览器试听[四麦波束实验室](../assets/readme/lab/array-lab.html)。
2. 扫一眼[第 0 章 §0.1](00_math-foundations.md#sec-0-1)的 `+3/+6 dB` 口算卡，直读[第 1 章](01_problem-definition.md)，手算 [E01-01](01_problem-definition.md#e01-01) 与 [E01-02](01_problem-definition.md#e01-02)（遇阻可对照[卷三题解](../solutions/exercises/ch01.md#e01-01)）。
3. 浏览[第 11 章 §11.1～§11.2](11_selection-guide.md#sec-11-1)的需求拆解与硬件约束漏斗，并收藏[听感排错速查卡](../solutions/cheatsheets/symptom_troubleshooting.md)备查。

### 路径 B：核心算法工程师（约 4 周）

1. **第 1 周（建模与几何）**：精读[第 1～3 章](01_problem-definition.md)，动手跑通 `toy01`～`toy03`，重点搞清导向矢量共轭内积、STFT 重建与空间混叠栅瓣。
2. **第 2 周（定位与波束）**：精读[第 4～5 章](04_doa-estimation.md)无标主干，配合 `doa-lab`、`array-lab` 与 `toy04`～`toy06`，亲手触发相干坍缩与高信噪比 MPDR 偏角自消。
3. **第 3 周（回声、去混响、分离与追踪）**：精读[第 6～9 章](06_aec.md)无标主干，配合 `aec-lab`、`wpe-lab`、`separation-lab`、`tracking-lab` 与 `toy07`～`toy10`，遇到长证明直查 [`deep-dives/`](../deep-dives/README.md)。
4. **第 4 周（实时落地与压轴选型）**：精读[第 10 章实时工程](10_engineering-practice.md)全篇（跑 `toy11` 与 `pipeline-lab`），演练[听感排错速查卡](../solutions/cheatsheets/symptom_troubleshooting.md)与[附录 B §17.4](17_appendix-guide.md#sec-17-4)，最后以[第 11 章](11_selection-guide.md)压轴完成选型与验收规格书。嵌入式工程师也可先读第 6 章主干、第 10 章与第 11 章，再回补第 3～5 章物理边界。

### 路径 C：前沿研究与全书精读（长期精读）

1. 在完成路线 2 基础上，按课题方向精读[第 12～15 章扩展专题](12_acoustic-imaging.md)（跑 `toy12`），并用[统一数学急救工具箱](../deep-dives/math-toolbox.md#card-m13)与[附录 C](18_appendix-advanced-math.md)补全 $\mathrm{SO}(3)$、凸优化、MM/EM、匈牙利指派与球谐推导。
2. 开展神经网络改进前，先用 `codes/chapters/` 固定纯 NumPy 解析基线，再按[第 10 章 §10.5～§10.6](10_engineering-practice.md#sec-10-5)对齐数据集划分、多麦输入与官方评测协议。
3. 借助[活体生态年鉴（`ecosystem/frontiers.md`）](../ecosystem/frontiers.md#sec-1-1)、[附录 B §17.2～§17.3](17_appendix-guide.md#sec-17-2)与 6 篇[源码研究手册](../codes/chapters/ch00/research/README.md)，跟进最新挑战赛、开源基线与硬件包络。

---

## 6. 插图地图：全书编号图总览

全书共配 **220 张脚本溯源编号插图**，涵盖经典数值与原理图 `图1`～`图126` 与原生双语教学直觉图 `图127`～`图220`，外加附录 B 房间仿真补充图 1 张。下表按 21 篇文档汇总主要插图范围与读图重点：

| 所在文档 | 主要编号图范围 | 图形主题与读图重点 |
|---|---|---|
| 导读 `00_overview.md` | 图29、图128、图181～182 | 客厅六大模块全景、波形/语谱/方向三图透视卡、三条路线总图、合成音频试听对比 |
| 入门前哨 `00a_quickstart.md` | 图127、图183 | 两麦对齐三步漫画、两麦时差几何/GCC-PHAT 搜峰与宽带对齐增益 |
| 第 0 章 `00_math-foundations.md` | 图84、图129、图131、图133 | 分贝与噪声平均、时延线性相位/补零卷积/COLA、对称预白化三步几何与弥散场空间相干 |
| 第 1 章 `01_problem-definition.md` | 图1、图90～91、图134～135、图184～185 | 双耳 ITD/ILD 与头影、客厅远场全景、语音频带、四麦 `+6 dB` 机理与混淆锥 |
| 第 2 章 `02_basics-signal-model.md` | 图2～7、图45、图92、图136～137、图186～187 | 路程差、近远场失配、导向矢量共轭三联、STFT/WOLA 瓦片与混响临界距离 |
| 第 3 章 `03_array-geometry.md` | 图8～10、图46～47、图93、图138～140、图188～191 | 六类几何、ULA 方向图解剖、空间混叠栅瓣与宽带多频投票、一阶差分极坐标、稀疏协同阵与硬件失配 |
| 第 4 章 `04_doa-estimation.md` | 图11～14、图28、图48～49、图94～95、图141～144、图192～195 | DOA 选型决策树、GCC-PHAT 时钟相量白化、Capon 扫描压干扰、MUSIC 空间平滑与分辨界 |
| 第 5 章 `05_beamforming.md` | 图15～17、图50～51、图68、图96～97、图145～146、图196～200 | DSB 表盘对齐、MVDR vs MPDR 偏角自消、WNG–DI 跷跷板、GSC 透视与波束家族路线 |
| 第 6 章 `06_aec.md` | 图18～19、图25～27、图31～34、图52～53、图69、图98、图124、图147～148、图201～205 | 房间四态闭环、PBFDAF 循环蛇、双讲发散、WebRTC 双滤波器与混合级联 RES |
| 第 7 章 `07_wpe-dereverberation.md` | 图20、图23、图54、图70、图99～100、图149～150、图206～208 | RIR 三段切分、OLS vs IRLS 跷跷板、MCLP 堆叠、在线 RLS-WPE、保护窗与神经去混响谱系 |
| 第 8 章 `08_speech-separation.md` | 图37～38、图55、图71、图101～103、图151～154、图209～211 | 排列模糊、ICA 尖塔/胖钟与四把锁、CGMM vs cACGMM 球面、GSS、CSS 与神经分离架构 |
| 第 9 章 `09_source-tracking.md` | 图21、图39、图56、图72、图104～105、图125、图155～157、图212～214 | 卡尔曼信任跷跷板、粒子滤波漫画与圆周罗盘、PHD 面积蛋糕、多目标关联与双时钟闭环 |
| 第 10 章 `10_engineering-practice.md` | 图22、图24、图35、图40、图57～58、图73、图106～107、图158～160、图215～216、图220 | 前端总框图（图22）、四层 WOLA、100 ppm SRO 倒计时、错误级联灾难、RTF 甘特与定点范围 |
| 第 11 章 `11_selection-guide.md` | 图41～42、图59、图74、图108、图161～162 | 选型决策树、多人会议 WER 口径、七类产品硬约束漏斗、帕累托前沿与证据核对 |
| 第 12 章 `12_acoustic-imaging.md` | 图62～64、图75、图109～110、图163～166、图217 | 声学相机流程、CSM 解剖、DAMAS/CLEAN-SC 剥洋葱、近场全息倏逝波与计量校准 |
| 第 13 章 `13_distributed-enhancement.md` | 图65～67、图111～112、图167～170 | WASN/DANSE 拓扑、节点压缩广播、交替收敛、三时钟同步与丢包容错 |
| 第 14 章 `14_spatial-wearable-arrays.md` | 图76～79、图113～114、图171～174、图218 | FOA 花瓣与双耳 BRIR、头追逆旋转、BSM-MagLS、抗风自语音融合与通透梳状滤波 |
| 第 15 章 `15_target-extraction-diarization.md` | 图80～83、图115、图126、图175～176、图219 | 多说话人架构、声纹嵌入与日志流水线、沉默保护、近场距离气泡与视听对齐 |
| 附录 A `16_appendix-symbols-math.md` | 图43～44、图60、图177 | 多通道 STFT 张量维序与 NumPy 陷阱、8 点 DFT 频点、线性与循环卷积边界、BLUE 加权 |
| 附录 B `17_appendix-guide.md` | 图30、图36、图61、图178 及房间仿真图 | 六阶排错决策树、典型失效对照、分数延迟滚降、同 DRR 频谱对比与六位置室内定位图 |
| 附录 C `18_appendix-advanced-math.md` | 图85～89、图116～123、图130、图132、图179～180 | 进阶数学几何与优化图集（配合 `deep-dives/math-toolbox.md` 与附录 C 按需查阅） |

---

## 7. 十处跨文档联系

阅读各章时，可以用下面十条主线把分散的概念连成整体：

1. **定位—追踪—波束闭环**：第 4 章估计单帧方向，第 9 章滤除野点平滑轨迹，第 5 章更新指向角（闭环接口见[§9.4](09_source-tracking.md#sec-9-4)与图 22）。
2. **模块级联与参考取点**：AEC、WPE、波束形成与分离的先后次序及参考取点，统一以[第 10 章 §10.1](10_engineering-practice.md#sec-10-1)与图 22 为准。
3. **导向矢量贯穿全书**：第 2 章由传播时延定义后，第 4 章定位、第 5 章波束、第 8 章导引分离与第 12 章成像均以此为空间基底。
4. **空间协方差与对角加载**：第 2 章引入样本协方差后，第 4、5、6、8 章反复求逆与分解；对角加载可稳住病态逆，但补不出几何缺失的维度（见[附录 A E16-03](16_appendix-symbols-math.md#e16-03)）。
5. **WNG 与 DI 的物理权衡**：第 1～2 章定义，第 5 章定量权衡，第 11 章落为选型约束，第 14～15 章延伸至穿戴风噪与近场气泡底噪。
6. **多模块协同应对混响**：第 2 章建 RIR 模型，第 4 章看相关峰展宽，第 5 章看弥散抑制上限，第 6 章覆盖长回声尾，第 7 章用 WPE 削弱晚期拖尾。
7. **时频掩码充当桥梁**：第 2 章引出时频稀疏性，第 5、8、15 章用网络或聚类软掩码统计协方差，连接深度学习与统计波束形成。
8. **波形相减与谱域相乘配合**：第 6 章凭播放参考做复波形相减，第 5 章后滤按功率统计做实增益调幅，第 8 章复掩码同时修正幅度与相位。
9. **硬件几何决定算法上限**：第 3 章的镜像模糊、孔径分辨率与空间混叠频率上限，直接划定定位、追踪与结构设计的物理边界。
10. **同步与标定双向核查**：第 10 章从时钟树和产线标定正向设计，[听感排错速查卡](../solutions/cheatsheets/symptom_troubleshooting.md)与[附录 B §17.4](17_appendix-guide.md#sec-17-4)从异常现象反向排查时钟漂移与通道失配。

---

## 8. 动手复现与配套音频试听

入门体验微玩具只需 Python 与 `numpy`，一行即可运行两麦对齐及破坏实验：

```bash
python3 micro_toys/toy01_two_mic_align.py
python3 micro_toys/toy01_two_mic_align.py --break wrong_sign
```

需要跑全书 360 道标准练习、跨章基线或启动本地交互预览站时，按[入门前哨的环境配置](00a_quickstart.md)建立 `.venv` 虚拟环境。在 Windows PowerShell 中只需把 `.venv/bin/python` 换为 `.\.venv\Scripts\python.exe`。在仓库根目录运行：

```bash
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch02_05_baselines
.venv/bin/python scripts/serve_site.py --open
```

全仓 38 个练习 CLI（连同 `quickstart_two_mic` 共 39 个支持 `--en` 的双语入口）统一提供 `--list`、`--exercise <ID>`、`--en` 与 `--json` 参数，覆盖全部 360 道练习（`E00-01`～`E17-13`），索引见[代码目录说明](../codes/chapters/README.md)。离线阅读支持便携三卷精装 PDF（卷一：基础原理与核心任务 / 卷二：实时工程、前沿专题与系统选型 / 卷三：独立习题全解与速查手册），可前往 [GitHub Releases · v2.1.0](https://github.com/nanless/microphone-array-tutorial/releases/tag/v2.1.0) 获取。

<a id="audio-assets"></a>

### 配套音频与试听总览

下表汇总全仓试听与互动实验入口。试听前请先调低音量；逐套清单参数见[代码目录说明](../codes/chapters/README.md)与[音频实验手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)：

| 试听与交互资源 | 规模 | 内容与直达入口 |
|---|---|---|
| **7 大零安装浏览器实验室** | 7 套独立互动页 | [四麦波束](../assets/readme/lab/array-lab.html) · [DOA 定位](../assets/readme/lab/doa-lab.html) · [AEC 回声](../assets/readme/lab/aec-lab.html) · [WPE 去混响](../assets/readme/lab/wpe-lab.html) · [盲源分离](../assets/readme/lab/separation-lab.html) · [多目标追踪](../assets/readme/lab/tracking-lab.html) · [端到端管线](../assets/readme/lab/pipeline-lab.html) |
| **12 个纯 NumPy 微玩具** | 12 套短脚本 | 覆盖全书 12 个核心机理与故障注入，索引见[`micro_toys/README.md`](../micro_toys/README.md) |
| **真实人声听诊与房间实录** | 4 段 LOCATA + 53 段真实人声听诊 WAV | LOCATA 15 麦双人讲话对比（[电平图](../assets/readme/cases/locata/levels.svg)）及真实音频听诊室 12 组对照（[数据说明](../assets/real_audio_clinic/NOTICE.txt) · [音频目录](../assets/real_audio_clinic/)） |
| **[主合成音频清单](../codes/chapters/ch00/audio/MANIFEST.json)** | 27 组、109 段 WAV | 覆盖下方图 29 对齐平均、AEC 双讲冻结、门控 GSC、WPE、极性反相与时钟漂移 |
| **分章专题合成音频** | 30 套、170 段 WAV | 按章覆盖双耳线索、扫频辨识、空间混叠、导数波束、APA、GSS、坏麦重构与四篇扩展专题 |
| **[DEMAND 真实环境录音](../codes/chapters/ch02/real_audio/MANIFEST.json)** | 4 段 WAV | 公开数据集 [DEMAND v1.0](https://zenodo.org/records/1227121) 16 麦河流场景 10 秒同步摘录及单麦、双麦、16 麦平均对比 |

<a id="demo-listening"></a>

#### 合成音频资产试听示例（图 29）

如果你想单独隔离一项算法机制，用耳朵直接听出处理前后的区别，可以先对照图 29 试听三组 16 kHz 受控合成音轨（窄屏可[查看图 29 原图](../figures/fig29_audio_examples.png)）：

![图29 合成音频的波形与分段能量](../figures/fig29_audio_examples.png)

看图 29 只需记住三色分工：**蓝色实线**是原始输入，**绿色点线**是理想目标，**橙色虚线**是算法输出——效果好不好，盯住橙线有没有贴回绿线即可。图 `(a)` 放大到 $8\ \mathrm{ms}$ 便于核对波峰对齐，图 `(b)` 与 `(c)` 拉远到 $2\ \mathrm{s}$ 全景响度包络，方便看清干扰压低与双讲保护：

- **（a）两麦对齐平均**：补偿 3 个采样点到达时差后取平均，橙线紧贴绿线、噪声毛刺变细。试听：[延迟参考](../codes/chapters/ch01/audio/spatial_reference.wav) ｜ [单麦输入](../codes/chapters/ch01/audio/spatial_mic1.wav) ｜ [对齐平均输出](../codes/chapters/ch01/audio/spatial_aligned.wav)。
- **（b）AEC 回声消除与双讲冻结**：前 $1.2\ \mathrm{s}$ 仅远端回声时迅速压低，进入 $1.2$～$1.8\ \mathrm{s}$ 双讲阴影区后立即暂停权重更新以保护近端人声。试听：[干净近端参考](../codes/chapters/ch06/audio/aec_near.wav) ｜ [麦克风混合](../codes/chapters/ch06/audio/aec_microphone.wav) ｜ [双讲冻结残差](../codes/chapters/ch06/audio/aec_frozen.wav)。
- **（c）门控 GSC 自适应波束**：在 $0$～$0.5\ \mathrm{s}$ 仅旁向干扰段学习零陷，进入 $0.6$～$2.0\ \mathrm{s}$ 目标说话段冻结更新避免误消目标（见[第 5 章 §5.6](05_beamforming.md#sec-5-6)）。试听：[目标参考](../codes/chapters/ch05/audio/gsc_reference.wav) ｜ [含干扰阵元输入](../codes/chapters/ch05/audio/gsc_array.wav) ｜ [门控 GSC 输出](../codes/chapters/ch05/audio/gsc_gate_frozen.wav)。

> **适用范围与复现提示**：图 29 配套音频采用确定性模型按同组统一增益导出，便于单独观察每项机制；真实房间声学效果请对比真实音频听诊室、LOCATA 15 麦实录与 DEMAND 16 麦自然环境录音。

---

## 9. 常见问题

**图片看不到怎么办？**

请保持仓库原有目录结构并在仓库内打开文档；插图使用相对路径，单独复制单个 Markdown 文件到其他目录会导致路径失效。

**必须先把第 0 章读完才能进第 1 章吗？**

不需要。第 0 章作为按需热身与导航页，零基础读者完成[入门前哨（`00a`）](00a_quickstart.md)后可直接进入[第 1 章](01_problem-definition.md)，正文遇到陌生数学工具时再按链接回查[第 0 章](00_math-foundations.md)或[统一数学急救工具箱](../deep-dives/math-toolbox.md#card-m01)。

**公式推导卡壳怎么办？**

先看对应配图、打开浏览器实验室或跑一遍该章的纯 NumPy 微玩具，把物理画面立起来再看代数步骤；符号查[附录 A](16_appendix-symbols-math.md)，完整证明查[`deep-dives/math-toolbox.md`](../deep-dives/math-toolbox.md#card-m01)，360 题答案查[`solutions/`](../solutions/README.md)。

**不同实验的指标数字能直接比高低吗？**

阵列孔径、麦克风数量、混响时间、输入信噪比或评价口径不同时，不能直接比较高低。横向对比算法时，需对齐同一测试集、同一多麦输入、同一预处理与同一打分脚本。

---

## 附录：下一步清单

- [ ] 看懂本页图 181 与图 182，在浏览器试玩[四麦波束实验室](../assets/readme/lab/array-lab.html)并完成[入门前哨（`00a`）](00a_quickstart.md)的两麦实验。
- [ ] 在终端跑通 `micro_toys/toy01_two_mic_align.py` 与 `--break wrong_sign`，直观体验对齐提噪与反号相消。
- [ ] 直接进入[第 1 章](01_problem-definition.md)，按需对照[第 0 章 §0.1](00_math-foundations.md#sec-0-1)热身卡，手算 [E01-01](01_problem-definition.md#e01-01) 与 [E01-02](01_problem-definition.md#e01-02)。
- [ ] 沿第 5 节选定的一条学习路线推进第 2～10 章核心主干，每章搭配对应浏览器实验室与微玩具。
- [ ] 按需选读第 12～15 章四篇扩展专题，并借助[第 11 章](11_selection-guide.md)压轴完成系统选型与验收规格书。
- [ ] 收藏[听感排错速查卡](../solutions/cheatsheets/symptom_troubleshooting.md)与[活体生态年鉴](../ecosystem/frontiers.md#sec-1-1)，在工程调机与调研前沿时随手查阅。

---

> 📄 本篇信息：配图 4 张（图 29、图 128、图 181、图 182） ｜ 下一篇：[入门前哨：15 分钟两麦动手营](00a_quickstart.md) ｜ [按需数学热身（第 0 章）](00_math-foundations.md) ｜ [第 1 章：问题定义](01_problem-definition.md)
