🌐 **简体中文** ｜ [English](../chapters_en/17_appendix-guide.md)

> **附录 B（第 17 章）· 学习路径、排错与综合练习** ｜ [首页导读](00_overview.md) ｜ 上一篇：[附录 A 符号表](16_appendix-symbols-math.md) ｜ 下一篇：[附录 C 进阶数学工具箱](18_appendix-advanced-math.md)

---

## 第 17 章 · 附录 B：学习路径、领域地图、排错、练习与复现

<a name="sec-17-1"></a>

### 17.1 研究生学习路径

如果你刚接触多麦克风阵列，请先按[全书导读](00_overview.md)与[15 分钟入门指南](00a_quickstart.md)中的四关卡路径（配图 128 全书学习路线图）跑通第 0～11 章核心主干；本节承接主线之后，面向研究生与研发工程师整理**进阶专题阅读、开源基线复现与真实多通道硬件实测的递进路线**。

在掌握第 1～11 章主线后，可按需查阅[附录 C 进阶数学工具箱](18_appendix-advanced-math.md)（关卡 3）解锁高阶推导，并结合下列经典文献与五步递进实验继续深入。**动手优先提示**：不必等把下方四类经典论文全部通读后再写代码；更顺手的节奏是先跑通第 5 条中的纯 NumPy 教学核与受控房间仿真，亲眼看到波形、波束图和误差变化后，再带着具体疑问回查对应论文。

1. **基础阅读**：Van Veen & Buckley, [*Beamforming: A Versatile Approach to Spatial Filtering*](https://doi.org/10.1109/53.665)，刊于 *IEEE ASSP Magazine*（1988）；Krim & Viberg, [*Two Decades of Array Signal Processing Research: The Parametric Approach*](https://doi.org/10.1109/79.526899)，刊于 *IEEE Signal Processing Magazine*（1996）。
2. **语音场景综述**：Kumatani、McDonough 与 Raj, [*Microphone Array Processing for Distant Speech Recognition: From Close-Talking Microphones to Far-Field Sensors*](https://doi.org/10.1109/MSP.2012.2205285)，刊于 *IEEE Signal Processing Magazine* 29(6):127–140（2012）；Gannot 等，*A Consolidated Perspective on Multimicrophone Speech Enhancement and Source Separation*，刊于 *IEEE/ACM TASLP*（2017）。Kumatani 等另有主标题相同、副标题为 *Towards Real-World Deployment* 的文章，检索时请连同副标题核对。
3. **奠基论文**：Capon（1969）；[Griffiths & Jim 的 GSC](https://doi.org/10.1109/TAP.1982.1142739)（1982）；[Schmidt 的 MUSIC](https://doi.org/10.1109/TAP.1986.1143830)（1986）；Roy & Kailath 的 ESPRIT（1989）；Allen & Berkley 的镜像声源法（1979）；[Nakatani 等的 WPE](https://doi.org/10.1109/TASL.2010.2052251)（2010）；[Pal & Vaidyanathan 的嵌套阵](https://doi.org/10.1109/TSP.2010.2049264)（2010）。阅读原文时，建议对照[附录 A §16.1](16_appendix-symbols-math.md#sec-16-1) 核对傅里叶符号、导向矢量共轭与归一化约定。
4. **回声消除与深度学习**：Hänsler & Schmidt, *Acoustic Echo and Noise Control*（Wiley，2004）配合 ICASSP AEC Challenge 综述；深度学习定位与分离方向可读 Chakrabarty 与 Habets（[*IEEE JSTSP* 2019](https://doi.org/10.1109/JSTSP.2019.2901664)）以及 Gu 等（*IEEE/ACM TASLP* 2023，DOI `10.1109/TASLP.2022.3229261`）。
5. **五步递进实验路线**：每次只引入一类新变量，把前一步的确定性输出留作下一步对照基线：
    1. **纯 NumPy 教学核验证**：运行[教学代码目录](../codes/chapters/README.md)中的纯 NumPy 算例与练习，逐项核对张量维序与退化边界；
    2. **受控房间仿真基线**：在隔离环境中用 `pyroomacoustics` 验证 DSB、MVDR、MUSIC 与 SRP-PHAT，固定并记录房间尺寸、阵元坐标与随机种子；
    3. **公开语料与版本锁基线**：围绕目标任务选定公开数据集与固定版本开源基线，分别核查源码、预训练权重和语料的许可与评分口径；
    4. **扩展专题按需深耕**：按业务方向切入四篇扩展专题——第 2、3、5 章后读[专题Ⅰ 声学成像](12_acoustic-imaging.md)；第 2、5、10 章后读[专题Ⅱ 分布式协同](13_distributed-enhancement.md)；第 1、2、5 章后读[专题Ⅲ 空间与可穿戴阵列](14_spatial-wearable-arrays.md)；第 5、8、9、10 章后读[专题Ⅳ 条件目标提取与日志](15_target-extraction-diarization.md)；
    5. **真实多通道硬件实测**：在目标板卡上实测端到端延迟、时钟同步与幅相标定；仿真指标不能代替真实硬件测量。

<a name="sec-17-2"></a>

### 17.2 领域地图：教材、会议、期刊与挑战赛

本节整理了本领域的经典教材与专著、公开数据集与基准、核心开源软件库、核心会议、主流期刊、公开挑战赛及技术演进脉络，供按需检索。

**教材、专著与权威综述**（教材与专著按阅读难度由浅入深排列，末行附两篇核心综述）：

| 书名 / 文献与作者 | 内容特点与阅读建议 |
|---|---|
| Benesty, Chen & Huang, *Microphone Array Signal Processing*（Springer，2008） | 篇幅精炼，系统覆盖阵列信号模型、声源定位、波束形成与多通道语音增强 |
| Loizou, *Speech Enhancement: Theory and Practice*（2nd ed., CRC Press，2013） | 语音增强领域经典教科书，系统覆盖谱减、统计估计、语音可懂度与客观评价体系 |
| Vary & Martin, *Digital Speech Transmission: Enhancement, Coding and Error Concealment*（Wiley，2006） | 经典数字语音传输与声学前端专著，详述噪声功率谱估计、语音增强与编解码协同 |
| Brandstein & Ward (eds.), *Microphone Arrays: Signal Processing Techniques and Applications*（Springer，2001） | 经典专题论文集，各章由对应子方向的奠基学者执笔 |
| Tashev, *Sound Capture and Processing: Practical Approaches*（Wiley，2009） | 从工程落地视角讨论声学拾音链路、器件非理想性与实时实现权衡 |
| Naylor & Gaubitch (eds.), *Speech Dereverberation*（Springer，2010） | 去混响领域奠基专著，系统覆盖房间声学逆滤波、MINT、谱增强与线性预测去混响，可配合第 7 章延伸阅读 |
| Doclo, Gannot, Moonen & Spriet, *Acoustic Beamforming for Hearing Aid Applications*，载于 *Handbook on Array Processing and Sensor Networks*（Wiley-IEEE Press，2010，Ch. 9） | 助听器与双耳多通道维纳滤波（MWF/SDW-MWF）及空间线索保持的经典专章，可配合[§5.5.1](05_beamforming.md#sec-5-5-1)与[专题Ⅲ §14.7](14_spatial-wearable-arrays.md#sec-14-7)阅读 |
| Johnson & Dudgeon, *Array Signal Processing: Concepts and Techniques*（Prentice Hall，1993） | 通用阵列信号处理经典教材，呈现雷达、声呐与声学阵列的同源理论 |
| Van Trees, *Optimum Array Processing: Part IV of Detection, Estimation, and Modulation Theory*（Wiley，2002） | 严密推导统计最优阵列处理与性能界，适合深入查阅数学细节 |
| Vincent, Virtanen & Gannot (eds.), *Audio Source Separation and Speech Enhancement*（Wiley，2018） | 现代音源分离与多通道语音增强方法的系统合集 |
| Rafaely, *Fundamentals of Spherical Array Processing*，Springer 第一版 2015 / 第二版 2019（DOI `10.1007/978-3-319-99561-8`） | 系统讲授球面阵列与球谐域波束形成，可配合 §5.8 与[扩展专题Ⅲ §14.2](14_spatial-wearable-arrays.md#sec-14-2) 延伸阅读 |
| Zotter & Frank, *Ambisonics: A Practical 3D Audio Theory for Recording, Studio Production, Sound Reinforcement, and Virtual Reality*（Springer，2019，开放获取） | 全面覆盖 ACN/SN3D 球谐编码、$\max\text{-}r_E$ 能量矢量扬声器解码、三维旋转与双耳渲染，可配合[扩展专题Ⅲ](14_spatial-wearable-arrays.md)延伸阅读 |
| 核心综述：Park 等，*A Review of Speaker Diarization: Recent Advances with Deep Learning*，*Computer Speech & Language* 72:101317（2022）；Žmolíková 等，*Neural Target Speech Extraction: An Overview*，*IEEE SPM* 40(3):8–29（2023） | 说话人日志（聚类、EEND、TS-VAD 与 DER 评测）及神经目标说话人提取（声纹、空间与视听线索条件化）的两篇权威综述，可配合[§8.6](08_speech-separation.md#sec-8-6) 与[扩展专题Ⅳ](15_target-extraction-diarization.md)阅读 |

**代表性公开数据集与基准**（实验选用前须独立核对各数据子集的最新授权协议与官方评分脚本）：

| 数据集 / 基准 | 通道与阵列几何 | 数据来源（实录 / 仿真） | 核心任务 | 许可与评测要点 |
|---|---|---|---|---|
| **WHAM! / WHAMR!** | 单 / 双通道 | WSJ0 干声 + 真实环境噪声（WHAMR! 叠加仿真混响） | 带噪与混响双人语音分离 | 噪声与混合脚本多为 CC BY-NC 4.0，底料 WSJ0 须另具 LDC 授权 |
| **LibriMix** | 单 / 多通道扩展 | LibriSpeech + WHAM! 噪声合成 | 通用多说话人分离与增强 | 开源友好（CC BY 4.0 / CC BY-NC 4.0），适合快速基线复现 |
| **DNS Challenge（ICASSP）** | 单通道为主（部分含多通道） | 多语种语音、实际噪声及房间脉冲响应 | 实时语音增强与个性化降噪 | 代码为 MIT，语料按原始子集授权。区分非盲开发集与盲测集。[官方许可](https://github.com/microsoft/DNS-Challenge#dataset-licenses) |
| **DEMAND** | 16 路同步麦克风 | 实录环境噪声 | 比较空间降噪与阵列组合 | CC BY-SA 3.0。[本书摘录与署名](../codes/chapters/ch02/real_audio/README.md) |
| **AEC Challenge（ICASSP）** | 单通道麦克风及远端回放参考 | 大规模众包真实设备录音 + 合成回声 | 全双工声学回声消除与双讲保真 | 代码为 MIT，语料须核对各来源条款。三路输入 AECMOS 无需干净近端参考。[官方许可](https://github.com/microsoft/AEC-Challenge#dataset-licenses) |
| **AMI Meeting Corpus** | 8 麦桌面圆阵 + 近讲头戴麦 + 视听 | 真实会议室多人自然交谈 | 远场多通道 ASR、分离与说话人日志 | CC BY 4.0，真实重叠会议核心基准，常报 sa-WER / cpWER / DER |
| **AliMeeting / AISHELL-4** | 8 麦圆阵（中文会议室） | 真实多人中文会议录音 | 中文远场多通道 ASR、重叠分离与日志 | CC BY-SA 4.0（配套基线代码多为 Apache-2.0，OpenSLR SLR111 / SLR119），覆盖高重叠比例 |
| **CHiME-3～8** | 平板阵列、Kinect、异构设备等 | 噪声环境实录、家庭晚宴及会议，部分赛道含仿真 | 远场多通道语音识别 | 各届采用各自的数据协议。[CHiME-8 Task 1 DASR](https://www.chimechallenge.org/challenges/chime8/task1/submission) 的 tcpWER 先按场景合并词数，再将四个场景等权平均 |
| **NOTSOFAR-1（CHiME-8 Task 2）** | 同一会议由多台设备录制，含单通道设备、七通道阵列及近讲参考 | 真实会议室 | 每次推理只使用一台设备：其单路音频（SC）或同一阵列的七路音频（MC）。近讲麦用于转写标注 | CC BY 4.0。按设备与会议定义会话，逐会话计算 tcpWER 再等权平均。[任务规则](https://www.chimechallenge.org/challenges/chime8/task2/rules) |
| **CHiME-9 MCoRec / ECHI** | MCoRec 用全景音视频；ECHI 用一台头戴设备的多通道音频 | 实录多人对话 | 会话转写与聚类 / 低延迟助听增强 | [MCoRec](https://www.chimechallenge.org/challenges/chime9/task1/rules) 逐人计算 $(\mathrm{WER}+1-F_1)/2$，其中 $F_1$ 衡量该说话人的会话分组，再对全部说话人平均。[ECHI](https://www.chimechallenge.org/challenges/chime9/task2/rules) 以三路增强语流之和的听测结果排名 |
| **LibriCSS** | 7 麦桌面圆阵 | 真实会议室重放 LibriSpeech 录音 | 连续语音分离（CSS，0～40% 重叠） | 评测脚本 MIT；音频基于 CC BY 4.0 的 LibriSpeech 重放（须另核官方下载包条款）；§8.6 与 VarArray 连续分离核心基准 |
| **SMS-WSJ** | 6 麦圆阵（8 kHz） | WSJ0/WSJ1 + 仿真混响与白噪 | 多通道混响说话人分离与增强 | 仿真脚本 MIT；底料 WSJ0/WSJ1 需 LDC 授权（§17.3 ArrayDPS 评测集） |
| **REVERB Challenge** | 1 / 2 / 8 麦圆阵 | 实测会议室 RIR 仿真 + 真实房间录音 | 单 / 多通道去混响与远场 ASR | 需注意底料 WSJCAM0 的数据授权边界 |
| **SPEAR / EasyCom** | 6 麦 AR 眼镜阵 + 头部姿态与视频 | 真实嘈杂餐厅对话实录 | 可穿戴头戴阵列语音增强与多模态目标提取 | CC BY-NC 4.0，EasyCom 原始多模态语料由 Meta 开源 |
| **Clarity Challenge（CEC / CPC）** | 双耳多麦助听器阵列 | 仿真家居多噪声场景 + 听障模型 | 助听器多麦增强与语音可懂度预测 | 官方研究许可；衔接[专题Ⅲ](14_spatial-wearable-arrays.md)可穿戴双耳场景 |
| **LOCATA** | 4/12/15/32 麦助听、桌面、球面与机器人阵 | 真实混响室内静止与移动说话人录音 | 多构型 DOA 估计与动态声源追踪 | ODC-By v1.0，配套高精度光学动作捕捉真值 |
| **Spatial-LibriSpeech** | 19 麦球阵与 FOA（650+ 小时） | 多房间真实建筑几何声学渲染 | 空间 DOA、$T_{60}$/DRR 估计与空间增强 | Apple 官方数据集自定义 `LICENSE`（底料 LibriSpeech 为 CC BY 4.0）；附几何与声学真值 |
| **SonicSet** | 动态双耳与多麦阵列渲染 | Matterport3D / Habitat-sim 移动声源仿真 | 移动声源 3D 空间音频理解与分离 | 配套 SonicSim 研究许可，面向真实建筑布局动态场景 |
| **Ego4D / Project Aria** | 多麦头戴眼镜阵 + 同步第一视角视频与 IMU | 真实日常第一视角多模态采集 | 第一视角声源定位、目标提取与交互理解 | 须签署官方研究数据许可协议，含真实头部转动与自语音场景 |
| **STARSS23（DCASE SELD）** | 同一 32 通道 Eigenmike 实录可表示为四通道 FOA 或 MIC，另含 360° 视频 | 真实室内多声事件 | 声事件定位、检测与距离估计 | FOA 是编码滤波得到的球谐分量；MIC 是从球面上选出的四个近似四面体阵元的信号。MIT 许可。[DCASE 2024 Task 3](https://dcase.community/challenge2024/task-audio-and-audiovisual-sound-event-localization-and-detection-with-source-distance-estimation) |
| **URGENT Challenge** | 单通道为主（跨多采样率与多退化） | 多语料混合实录与合成退化（混响/削波/带宽受限） | 通用语音增强（NeurIPS 2024 / Interspeech 2025 / ICASSP 2026） | 遵循各基础语料协议；CHiME-10 纳入通用增强联合赛道 |

**核心开源软件与工具库**（部署前须独立核对最新源码许可与预训练模型权重协议）：

| 开源库 | 许可证 | 核心能力与适用章节 | 版本与维护边界 |
|---|---|---|---|
| `pyroomacoustics` | MIT | 镜像法/射线追踪房间仿真与基础 DOA/波束（§2.4、§4、题 16） | PyPI `v0.10.1`；本仓房间资产锁定 `v0.10.0` |
| `Acoular` | BSD-3-Clause | 声学成像 CSM、DAS、CLEAN-SC、DAMAS 与标定（[专题Ⅰ](12_acoustic-imaging.md)） | PyPI `v26.08`（按年份编号发布） |
| `doatools` | MIT | 阵列流形、差分共阵（DA/SS）、MUSIC/ESPRIT 与稀疏 DOA（§3.3、§4） | Python 活跃库；调用前核对输入校验 |
| `nara_wpe` | MIT | NumPy/PyTorch 多通道 WPE 盲去混响参考实现（§7） | 帕德博恩大学开源参考实现 |
| `pyfar` | MIT | 指数扫频、正则化反卷积、声学滤波与 SOFA 生态（§2.4） | PyPI `v0.8.1` |
| `pb_bss` | MIT | cACGMM、MVDR、GEV、BAN 等统计空间混合工具（§5.9、§8.4） | 帕德博恩大学开源参考库 |
| `ESPnet` | Apache-2.0 | 端到端语音识别与 `espnet_enh` 多通道分离/CSS/GSS（§8、§17.3） | 含 TF-GridNet 与 CHiME 基线；权重许可另核 |
| `SpeechBrain` | Apache-2.0 | PyTorch 语音增强、分离、声纹与识别综合工具包（§8、§15） | 活跃社区；预训练模型协议单独核对 |
| `pyannote.audio` | MIT（源码） | 神经说话人日志、VAD 与声纹流水线（[专题Ⅳ](15_target-extraction-diarization.md)、§17.3） | `v4.1.0`；HF 权重多为 CC BY 4.0 或门控商业条款 |
| `libmysofa` | BSD-3-Clause | AES69 SOFA HRTF 轻量化 C 读取与方向插值库（§1.2.3、[专题Ⅲ](14_spatial-wearable-arrays.md)） | `v1.3.5`；本仓已核验插值契约 |
| WebRTC AEC3 | BSD-3-Clause + 专利许可 | 工业级实时 AEC3、NS 与 AGC C++ 管线（§6.8） | `webrtc-audio-processing` v1.x/v2.x 持续维护；勿与停更的旧 `py-webrtcvad` 混淆（轻量 VAD 可选 `Silero VAD` MIT） |

**核心会议**：ICASSP（信号处理旗舰年会）、Interspeech（语音科学旗舰年会）、WASPAA（音频与声学信号处理研讨会，每两年一届）、IWAENC（声学信号增强国际研讨会）、HSCMA（免提语音通信与麦克风阵列研讨会）、DCASE Workshop（声事件检测与声学场景分析）。

**主流期刊**：[IEEE Transactions on Audio, Speech and Language Processing](https://signalprocessingsociety.org/publications-resources/ieee-transactions-audio-speech-and-language-processing)（现缩写 TASLPRO，本领域核心期刊）、*IEEE JSTSP*（信号处理专题特刊）、*JASA*（美国声学学会会刊）、*Speech Communication*。

**公开挑战赛**是了解真实场景难点与标准评测口径的重要窗口。

CHiME 系列长期聚焦远场、多说话人与多通道语音处理。[CHiME-9](https://www.chimechallenge.org/challenges/chime9/) 设置了 MCoRec（*Multi-Modal Context-aware Recognition*，多模态上下文感知多会话转写与会话聚类）和 ECHI（低延迟助听对话增强）两项任务；[CHiME-10 官方任务页](https://www.chimechallenge.org/challenges/chime10/index)公布了 ECHI-2、URGENT 与 SG-TSE（*Smart-Glasses Target Speech Extraction*，智能眼镜目标语音提取）三项任务，[官方日程页](https://www.chimechallenge.org/challenges/chime10/dates)计划于 2027 年 2 月 4 日开放数据与基线，提交窗口暂定为 2027 年 8～9 月（上述信息核实于 2026 年 11 月 11 日，参赛前请以官网最新通知为准）。

DCASE 2026 的系统提交已于 2026 年 6 月 15 日截止，并于同年 7 月 1 日公布结果；其中 Task 3 转向语义声学成像（Semantic Acoustic Imaging SELD），与 DCASE 2024 Task 3 的声源距离估计任务设定不同（核实于 2026 年 10 月 5 日，详见 [DCASE 2026 官方主页](https://dcase.community/challenge2026/)、[提交说明](https://dcase.community/challenge2026/submission)与[结果公告](https://dcase.community/articles/dcase2026-challenge-results-published)）。

需要留意的是，[DCASE 2026 Task 3](https://dcase.community/challenge2026/task-semantic-acoustic-imaging-for-sound-event-localization-and-detection-from-spatial-audio-and-audiovisual-scenes) 要求同时输出声事件类别与空间能量分布，并按官方图像匹配及相关性指标打分。本书第 12 章的 DAS、DAMAS 或 CMF 虽能给出给定传播模型下的空间功率图，但本身不包含声事件分类器或赛事输出封装；若将其用作前端基线对照，应分别汇报物理成像误差与下游语义评测得分，不能拿功率图颜色或第 12 章的内部残差指标替代赛事总分。

其他代表性评测还包括 REVERB 去混响评测、ICASSP DNS/AEC Challenge，以及已结项的 [SPEAR Challenge 2023](https://signalprocessingsociety.org/publications-resources/data-challenges/speech-enhancement-augmented-reality-spear-challenge-2023)。SPEAR 采用 6 通道头戴设备研究增强现实（AR）场景的语音增强（头戴式双耳信号匹配 BSM/MagLS 与双耳相干度保持原理见[扩展专题Ⅲ §14.5～§14.7](14_spatial-wearable-arrays.md#sec-14-5)），引用时应注明其特定年份、佩戴几何与评测条件，不宜外推为持续更新的通用榜单。

**技术演进脉络**（麦克风阵列处理很大程度上是从雷达、声呐与地震阵列向宽带房间语音迁移并不断融合统计学习的历史）：

| 年代 | 代表性里程碑 |
|---|---|
| 1940～1960 年代 | 雷达与声呐阵列处理奠基（Bartlett 常规波束扫描） |
| 1969 | Capon 提出最小方差无失真谱估计（最初面向地震台阵） |
| 1972 | Frost 提出时域线性约束自适应波束形成 |
| 1979～1982 | Allen & Berkley 提出矩形房间镜像声源法；Griffiths & Jim 提出广义旁瓣相消器（GSC） |
| 1985 | Flanagan 等研制出可数字转向的大孔径会议室麦克风阵列 |
| 1986～1989 | MUSIC（1986）与 ESPRIT（1989）利用子空间正交性估计波达方向；实际分辨力仍受孔径、信噪比、快拍数与流形失配制约 |
| 1990 年代 | Elko 系统化差分麦克风阵列设计，逐步进入助听器与桌面会议终端 |
| 2001～2008 | Brandstein & Ward、Benesty 等专著相继出版，语音阵列信号处理知识体系成型 |
| 2010 | Nakatani 等提出 WPE 盲去混响；Pal & Vaidyanathan 提出嵌套阵（Nested Array） |
| 2011 | 首届 CHiME 挑战赛举办，远场语音识别与增强形成公开基准 |
| 2014 | Amazon Echo 等智能音箱普及消费级多麦远场交互（具体阵元数与构型随硬件代次演进） |
| 2015～2018 | CHiME-3/4/5 推动时频掩码辅助统计波束形成与导引源分离（GSS）成为强基线 |
| 2019～2024 | 深度学习声源定位与追踪（如 Shimada 等 ICASSP 2021 的 ACCDOA 活动与方向联合表示）、全神经多通道前端兴起；CHiME-7/8 引入预训练大模型后端；DCASE 2024 Task 3 基于 STARSS23 数据集评测声源距离估计 |
| 2025～2026 | CHiME-9 聚焦多会话 MCoRec 与低延迟助听 ECHI，2026 年 7 月发布 CHiME-10 三项新任务；DCASE 2026 Task 3 转向语义声学成像并公布评测结果 |

查阅文献时注意，[DCASE 2024 Task 3 官方说明](https://dcase.community/challenge2024/task-audio-and-audiovisual-sound-event-localization-and-detection-with-source-distance-estimation)使用的开发集与评测集名称固定为 STARSS23，数据集后缀年份不随挑战赛举办年份更改。

<a name="sec-17-3"></a>

### 17.3 研究前沿速览（2024—）

本节把前文经典阵列模型与 2024 年以来的九个代表性前沿方向衔接起来。每个方向均按“**干什么用 / 对应哪章 / 适用前提**”三句速览，帮助读者快速判断哪些值得深入；本教程对外部神经系统仅核查方法边界与静态接口，未在本地下载权重或跑分，全部锁定版本提交、分支差异、复现参数与复杂许可条款统一归档在[外部源码锁定清单](../codes/chapters/ch00/SOURCES.lock.json)、[源码复现研究手册](../codes/chapters/ch00/research/04_source_reproduction.md#appendix-b-reproduction)与[语音分离研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md)。

| 研究方向 | 核心问题 | 代表方法 / 基准 | 对应正文 |
|---|---|---|---|
| **方向一：预训练模型后端** | 远场混响叠讲下单一识别器易失效 | Whisper、WavLM + GSS（CHiME-7/8） | [§5.9](05_beamforming.md#sec-5-9)、[§8.4](08_speech-separation.md#sec-8-4) |
| **方向二：阵列无关系统** | 跨异构设备与未知阵型部署 | CHiME-8 DASR（ESPnet / NeMo 基线） | [§8.6](08_speech-separation.md#sec-8-6)、[§11.4](11_selection-guide.md#sec-11-4) |
| **方向三：目标说话人提取** | 多人混合中只提取指定目标说话人 | TEA-PSE、CIENet、SonicSieve | [§6.5](06_aec.md#sec-6-5)、[§15.1～§15.3](15_target-extraction-diarization.md#sec-15-1) |
| **方向四：生成式语音增强** | 极低信噪比下判别式滤波易发闷残噪 | SGMSE+、StoRM、FlowSep | [§5.9](05_beamforming.md#sec-5-9)、[§10.5](10_engineering-practice.md#sec-10-5) |
| **方向五：复数谱映射骨干** | 线性盲分离受限于统计独立假设 | TF-GridNet、TF-Locoformer | [§8.3](08_speech-separation.md#sec-8-3)、[§8.6](08_speech-separation.md#sec-8-6) |
| **方向六：几何无关会议前端** | 真实长会议缺少预设三维阵元坐标 | Kamo 等（*CSL* 2026）日志 + EV/$C_{50}$ 选麦 | [§7.3](07_wpe-dereverberation.md#sec-7-3)、[§15.5](15_target-extraction-diarization.md#sec-15-5) |
| **方向七：CHiME-9 与条件大模型** | 全景多会话转写与 20 ms 助听增强 | MCoRec、ECHI、DiCoW | [§14.7](14_spatial-wearable-arrays.md#sec-14-7)、[§15.7](15_target-extraction-diarization.md#sec-15-7) |
| **方向八：扩散先验盲分离** | 无阵型、无成对标签的多麦无监督分离 | ArrayDPS（ICML 2025） | [§8.3](08_speech-separation.md#sec-8-3) |
| **方向九：语音/空间大模型前端** | 全双工对话与空间听觉的离散词元输入 | Moshi、Qwen2-Audio、Mimi / DAC | [§6.1](06_aec.md#sec-6-1)、[§10.3](10_engineering-practice.md#sec-10-3) |

**按算力与目标的新手切入建议**：若你面向端侧低算力设备或工程落地，建议优先从**方向三（目标提取）**与**方向九（大模型前端与观测加回）**切入，先夯实第 5、6、10 章的线性波束与 AEC；若你在单张 GPU 上开展远场会议转写或研究复现，优先从**方向一（预训练后端 + GSS）**、**方向二（阵列无关）**、**方向六（几何无关前端）**与**方向七（CHiME-9 / DiCoW）**上手；若拥有充足多卡算力并探索前沿离线算法，再进一步钻研**方向五（复谱映射骨干）**、**方向四（生成式增强）**与**方向八（扩散先验盲分离）**。

#### 研究方向一：预训练模型用作远场识别后端

- **干什么用**：先靠前端空间波束把房间混响和多人串音洗干净，再交给见识过海量语音的预训练识别大模型转写文字；具体做法是把 Whisper、WavLM 等模型接在经典导引源分离（GSS）与统计波束之后，兼顾强语言先验与前端空间抗混响能力（参见 [CHiME-7/8 综述，arXiv:2507.18161](https://arxiv.org/abs/2507.18161)）。
- **对应哪章**：衔接 [§5.9](05_beamforming.md#sec-5-9) 掩码统计波束与 [§8.4](08_speech-separation.md#sec-8-4) 导引源分离。
- **适用前提**：评测表明大模型后端与物理前端互补而非互相替代；对比不同系统时需固定识别解码器、日志来源与文本规范化规则。

#### 研究方向二：阵列无关系统

- **干什么用**：不用提前量好麦克风摆放尺寸或写死通道数量，让一套系统直接通吃会议桌圆阵、平板和未知阵型设备；它在跨设备会议录音上统一完成说话人日志、多通道增强与远场识别（见 Cornell 等 [CHiME-8 DASR 任务报告](https://www.isca-archive.org/chime_2024/cornell24_chime.pdf)及 ESPnet / NeMo 官方基线）。
- **对应哪章**：衔接 [§8.6](08_speech-separation.md#sec-8-6) 连续分离与 [§11.4](11_selection-guide.md#sec-11-4) 跨场景选型。
- **适用前提**：该报告重在定义跨设备任务与两条参考基线，跨硬件泛化力受训练语料覆盖、时钟同步状态与官方评分脚本共同约束。

#### 研究方向三：目标说话人提取

- **干什么用**：只给模型提供一条描述目标的提示线索（几秒声纹、嘴唇画面或方向），从一群人里单把那一位目标的声音抠出来；代表架构包括 [TEA-PSE](https://doi.org/10.1109/ICASSP43922.2022.9747765) / [3.0](https://arxiv.org/abs/2303.07704)、跨注意力逐帧关联的 [CIENet](https://arxiv.org/abs/2402.17146)，以及在有线耳机线控麦加装 3D 打印被动微结构的 [SonicSieve](https://arxiv.org/abs/2504.10793v3)（CHI 2026）。
- **对应哪章**：FiLM 调制、目标沉默双态损失与近场距离气泡推导见[专题Ⅳ §15.1～§15.3](15_target-extraction-diarization.md#sec-15-1)；引入回声参考的个性化 AEC 见 [§6.5](06_aec.md#sec-6-5)。
- **适用前提**：跨版本网络结构不可混谈；依赖被动微结构的方向提取需要对应物理壳体与匹配训练数据，无法靠纯软件在普通耳机上复现。

#### 研究方向四：生成式语音增强与推理加速

- **干什么用**：传统判别式降噪像用橡皮擦抹噪点，信噪比太低时容易把人声一起擦闷；生成式方法改用扩散先验（按干净语音分布逐步去噪重绘）或流匹配，在复数 STFT 或隐空间采样重建自然人声，代表作有 [SGMSE+](https://github.com/sp-uhh/sgmse)、判别粗估加扩散细化的 [StoRM](https://github.com/sp-uhh/storm)（*IEEE/ACM TASLP* 2023）与文本查询流匹配 [FlowSep](https://doi.org/10.1109/ICASSP49660.2025.10890129)（ICASSP 2025）。
- **对应哪章**：与 [§5.9](05_beamforming.md#sec-5-9) 解析波束和 [§10.5](10_engineering-practice.md#sec-10-5) 评测指标对照。
- **适用前提**：极低信噪比下存在“音素幻觉”风险——模型可能把强噪声脑补成听起来清晰却完全说错的字音，评测须同时查内容一致性与下游 WER；多通道扩展需核对采样步数、前瞻延迟与跨麦相位自洽，参考脚本采样器及静音归一化细节见[源码复现手册](../codes/chapters/ch00/research/04_source_reproduction.md#appendix-b-reproduction)。

#### 研究方向五：TF-GridNet 与复数谱映射骨干

- **干什么用**：把多麦复数频谱看成一张二维网格，让网络沿着频率轴、时间轴与全频带轮流做自注意力扫描，端到端直接回归各目标源的实部与虚部频谱以突破线性盲分离瓶颈；代表作为 [TF-GridNet](https://doi.org/10.1109/TASLP.2023.3304482)（ICASSP / *TASLP* 2023）与去掉循环层、改用卷积前馈的 [TF-Locoformer](https://arxiv.org/abs/2408.03440)（IWAENC 2024）。
- **对应哪章**：衔接 [§8.3](08_speech-separation.md#sec-8-3) 卷积混合模型与 [§8.6](08_speech-separation.md#sec-8-6) 神经多通道分离。
- **适用前提**：对比前须区分单通道无混响会议版与多通道带噪混响期刊版，并锁定通道数、STFT 窗移与方差归一化开关；结构与复谱契约核查见[语音分离研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#tflocoformer)。

#### 研究方向六：几何无关前端的期刊研究

- **干什么用**：面向真实长会议里没有预设三维阵元坐标的场景，先靠日志判断谁在说话，再自动挑出信号最干净的几只麦来做去混响和分离；具体串联局部日志、全局声纹聚类与目标说话人活动检测（TS-VAD），以主特征值（EV）和 $C_{50}$ 选麦并级联 WPE、GSS 与空间预测多通道维纳滤波（Kamo 等，[*CSL* 2026](https://arxiv.org/html/2502.09859v2)）。
- **对应哪章**：融合 [§7.3](07_wpe-dereverberation.md#sec-7-3) 多通道 WPE、[§8.4](08_speech-separation.md#sec-8-4) GSS 与 [§15.5](15_target-extraction-diarization.md#sec-15-5) TS-VAD。
- **适用前提**：“几何无关”只免除了预先标定三维坐标，仍要求参与融合的通道采样时钟同步，并不能自动免疫跨设备时钟漂移或剧烈声学域失配。

#### 研究方向七：CHiME-9 与大模型后端

- **干什么用**：一条路线用全景音视频同时记录多桌对话，另一条把延迟压到 $20\ \mathrm{ms}$ 以内做助听增强，同时探索让识别大模型直接读懂日志标签出字——[CHiME-9](https://www.chimechallenge.org/challenges/chime9/index) 的 MCoRec 面向全景多会话转写，ECHI 面向低延迟流式助听；代表模型 [DiCoW](https://doi.org/10.1016/j.csl.2025.101841)（*CSL* 2026）直接把日志活动掩码注入 Whisper 编码器端到端输出目标说话人文本，跳过中间波形分离。
- **对应哪章**：流式低延迟助听衔接[专题Ⅲ §14.7](14_spatial-wearable-arrays.md#sec-14-7)，条件转写与级联链路对比见[专题Ⅳ §15.7](15_target-extraction-diarization.md#sec-15-7)。
- **适用前提**：两项赛事延迟与模态口径不同，榜单不可混排；DiCoW 属离线转写架构，不能充当 $20\ \mathrm{ms}$ 助听前端，其多版本分支入口与代码/权重分层许可详见[源码复现手册](../codes/chapters/ch00/research/04_source_reproduction.md#appendix-b-reproduction)。

#### 研究方向八：扩散先验用于无监督盲分离

- **干什么用**：既不用量阵列几何，也不用准备成对干净训练标签，而是借预训练单说话人扩散模型充当“人声常识裁判”，在后验采样中边反推相对房间冲激响应边把多人多麦混音拆开（[ArrayDPS](https://proceedings.mlr.press/v267/xu25f.html)，ICML 2025）。
- **对应哪章**：直接对照 [§8.3](08_speech-separation.md#sec-8-3) AuxIVA 独立向量分析。
- **适用前提**：输出目标为参考麦处的混响源像而非干声，仍要求已知说话人数、通道同步与线性混合，且显存与 400 步采样开销仅适于离线研究；开源实现的帧移差异与评测准则（Mean / Max / ML）核查见[语音分离研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md)。

#### 研究方向九：全双工语音大模型（Audio-LLM / Speech-to-Speech）与空间听觉大模型（Spatial-LLM）时代的前端定位

- **干什么用**：新一代语音大模型先通过神经编解码器把连续波形压成离散音频词元（类似把声音编码成一串“音频文字”）再直接听和说；前端要为全双工对话模型（如 [Moshi](https://kyutai.org/assets/pdfs/Moshi.pdf)）、多模态音频理解模型（如 [Qwen2-Audio](https://qwenlm.github.io/blog/qwen2-audio/)）及离散音频编解码器（[Mimi](https://kyutai.org/assets/pdfs/Moshi.pdf#page=10)、[EnCodec](https://arxiv.org/abs/2210.13438)、[DAC](https://arxiv.org/abs/2306.06546)）提供干净、低失真且保留必要空间线索的输入。
- **对应哪章**：线性回声消除见[第 6 章](06_aec.md#sec-6-1)，时钟校准与观测加回见 [§10.2～§10.3](10_engineering-practice.md#sec-10-2)，近场分辨见 [§15.3～§15.4](15_target-extraction-diarization.md#sec-15-3)。
- **适用前提**：免提场景单靠混合波形无法唯一拆解扬声器回声，仍需接入数字播放参考做线性 AEC；前端谱形或相位改动会改变离散词元序列，必要时按比例混回部分原始拾音（观测加回）缓解伪影，并在同批录音上对照观测加回版本核查 WER、打断起音与空间方位。

#### 专题：神经网络前端的泛化失配与四类对策

实验室固定阵列与仿真房间里调优的神经前端，迁移到陌生阵型、真实混响或新后端时常出现性能滑坡，即**泛化失配**。其根源集中在三类变化：

1. **阵列物理失配**：阵元几何、通道数、幅相公差或时钟同步与训练集不一致，使依赖固定通道序的权重网络失效（见 §5.9）。
2. **声学环境失配**：真实房间混响尾长、非平稳噪声或拾音距离超出训练分布，掩码误差污染空间协方差并削弱 MVDR 抑制。
3. **任务与数据域失配**：仿真忽略外壳衍射与频响起伏，或面向听感训练的增强网络直接串接 ASR 前端引入音素失真。

工程上通常组合四类对策缓解：第一，**多拓扑增广与少量目标硬件微调**，拓宽跨通道幅相分布；第二，**解耦中间统计与解析波束**，让网络预测掩码或活动度，由 MVDR / GSS 执行可解释空间滤波（见 §5.9、§8.4）；第三，**置换对称架构与随机丢通道正则**，在结构上适配变麦数输入；第四，**上机标定与置信度回退**，低信噪比或协方差病态时平滑切回稳健解析波束。

跨设备神经前端的经典积木是**变换—平均—拼接（TAC）**（Luo 等，[ICASSP 2020](https://arxiv.org/html/1910.14104v3)）及其与 Conformer 结合的 **VarArray**（Yoshioka 等，[ICASSP 2022](https://doi.org/10.1109/ICASSP43922.2022.9746876)）。TAC 的跨通道均值满足**置换不变性**，拼回后的逐通道输出满足**置换等变性**；但支持变麦数不等于增减通道后数值恒定——哪怕只复制一路通道，也会改写全局均值权重并改变全部输出（手算与补零掩码陷阱见 [E17-09](#e17-09)）。

<a name="sec-17-4"></a>

### 17.4 常见问题与调试指南

工程联调中常遇到“代码跑通无报错，听感或指标却全面退化”。面对级联多麦链路，最有效的纪律是**上游优先排障**：先核查硬件削波、极性与时钟同步，再逐级向下排查 AEC、WPE、DOA 与波束参数，因为下游算子无法挽救上游已经造成的物理失真。

下面用 [E17-13](#e17-13) 中的免提全链路能量账直观说明为何不能颠倒顺序（完整推导见章末 [E17-13](#e17-13)）：设参考麦目标语音功率 $P_{\mathrm{tar}}=1.0$，初始总干扰 $P_{\mathrm{dist}}^{(0)}=10.51$，其中远端回声独占 $10.0$（占 $95.15\%$）、晚期混响 $0.50$、传感器底噪 $0.01$，基准信干噪比 $\mathrm{SINR}=-10.22\ \mathrm{dB}$。

| 排障路径 | 残余回声 | 残余混响 | 底噪 | 输出 SINR（dB） | 关键诊断启示 |
|---|---:|---:|---:|---:|---|
| 原始单麦输入 | 10.0000 | 0.5000 | 0.0100 | −10.22 | 远端回声占总干扰 $95.15\%$ |
| 错误：跳过 AEC，仅调 WPE + 双麦波束 | 10.0000 | 0.0500 | 0.0050 | −10.02 | 混响压至 $1/10$，总 SINR 仅涨 $0.19\ \mathrm{dB}$ |
| 正确第 1 级：先修好 20 dB 线性 AEC | 0.1000 | 0.5000 | 0.0100 | +2.15 | 单步跃升 $+12.36\ \mathrm{dB}$，混响转为主矛盾 |
| 正确第 2～3 级：再串 MIMO-WPE + 四麦 MVDR | 0.0250 | 0.0250 | 0.0025 | +12.80 | 较错误路径净高 **$22.82\ \mathrm{dB}$** |

顺着这条能量账本，图 178 将麦克风阵列系统的排障流程固化为全书统一的**六级上游优先决策树**：

![图178 麦克风阵列系统六级上游优先排障决策树](../figures/fig178_upstream_first_troubleshooting.png)

读图 178 时按“**从上到下逐关过筛，遇红箭头立刻横跳处置**”两步操作：左侧 01～06 六个圆角方框为主干诊断关卡，每个框内标出了本关必查的物理量或日志指标；只有确认当前关通过（沿绿色“正常 ↓”箭头下行），才进入下一级算法模块；一旦异常，立刻按右侧对应红箭头指向的处置动作闭环修复后再复测。

下面按图 178 的六级顺位展开十二类高频故障的定位与修复细则：

**第 1 级 · 硬件 / ADC 削波、极性反相与声学密封**

一分钟量化自检——**绿线**：各通道峰值 $\le -1\ \mathrm{dBFS}$、直流偏置趋近零且近场同源零滞后互相关为正；**红线**：出现满幅平顶削波、单通道反相负相关或低频腔体漏气串音。

1. **PDM / TDM 数字阵列满幅尖啸、直流饱和或声道错位** → 依次排查总线时序与偏置：① PDM 麦 `L/R` 选通脚接反或上下时钟边沿错配引起双路混叠；② TDM 帧同步（`FSYNC`）极性、字长（16/24/32 bit）或时隙错位 1 bit 导致符号位翻转爆音；③ 采集首级漏加高通去直流滤波器引起偏置漂移与定点饱和；同步确认峰值留足余量（低于 $-1\ \mathrm{dBFS}$）并核对零滞后麦间互相关极性（详见 §10.2）。
2. **MEMS 差分阵 / 超指向低频完全失去指向性** → 优先排查整机结构中的**硅麦声学密封垫圈是否漏气**。差分阵与低频超指向依赖相邻拾音口之间微小的气压相位差；一旦防尘网或橡胶垫圈密封不严造成内腔声学短路串音，低频相位差瞬间拉平，波束零陷消失且自噪声剧烈放大（详见 §5.3、§10.2）。

**第 2 级 · SRO 时钟漂移、驱动丢块与参考时延对齐**

一分钟量化自检——**绿线**：跨设备相对采样率偏移 $|\mathrm{SRO}| < 5\ \mathrm{ppm}$、驱动 `xrun` 丢块计数为 $0$ 且 STFT 重叠窗积和恒定；**红线**：$|\mathrm{SRO}| \ge 5\ \mathrm{ppm}$ 导致长时相位持续漂移、出现丢块跳变或逆变换音量周期起伏。

3. **多麦录音各通道逐渐错位** → 先区分恒定初始触发时差、偶发驱动丢帧与跨晶振采样率偏移（SRO）。单机多麦应由同一硬件主时钟统一驱动同步采样；多台无共享时钟设备须持续估计相对采样率偏差并施加分数延迟重采样。PDM 与 TDM 仅是板级串行传输协议，不能自动消除独立设备间的晶振漂移（详见 §10.2）。
4. **实时 AEC 在静止房间突然出现短促回声** → 对照驱动 `xrun` 日志、帧计数与队列水位。若一侧丢块后样本紧排，参考与采集的相对延迟会跳变一个块长；若填零维持采样时间轴，则排查短时无效数据造成的自适应异常（见 [§10.2.1](10_engineering-practice.md#sec-10-2-1) 与 [§6.4](06_aec.md#sec-6-4)）。
5. **STFT 逆变换后音量周期起伏** → 检查合成端是否逐样点除以分析窗与合成窗的重叠乘积和。周期 Hann 双窗在 $50\%$ 重叠（$H=N/2$）下稳态窗积和落在 $[0.5,1]$，当 $N$ 被 $4$ 整除时固定增益峰谷差约 $6.02\ \mathrm{dB}$；改用周期平方根 Hann 配 $H=N/2$，或周期 Hann 配 $H=N/4$ 即可实现恒定重建（详见 [§0.2.4](00_math-foundations.md#sec-0-2-4) 与 §2.5）。

**第 3 级 · AEC 线性收敛与非线性残余**

一分钟量化自检——**绿线**：远端单讲稳态线性 $\mathrm{ERLE}$ 达到 $10$～$15\ \mathrm{dB}$ 以上且参考与采集块时延偏差 $\le 2\ \mathrm{ms}$；**红线**：单讲 $\mathrm{ERLE} < 10\ \mathrm{dB}$、块时延漂移超 $2\ \mathrm{ms}$ 或微型扬声器发生非线性削波。

6. **AEC 残余回声较大或双讲发散** → 按信号流顺序核查：数字参考取点是否漏掉系统音效或后级 EQ、参考与采集块时延是否对齐、扬声器是否发生非线性饱和削波，以及自适应滤波器抽头总长是否覆盖主要回声尾长。若线性段已收敛而残余仍带明显远端谐波失真，再调整[非线性残余抑制（RES/NLP）工作点](06_aec.md#sec-6-5)或评估学习型 AEC；WebRTC AEC3 架构排查对照 [§6.8](06_aec.md#sec-6-8)。

**第 4 级 · WPE 保护间隔与早反保护**

一分钟量化自检——**绿线**：保护延迟时长 $\Delta H/f_s$ 落在 $20$～$50\ \mathrm{ms}$（约 $\Delta=2$～$6$ 帧，避开早期反射）且静音帧功率下界 $\varepsilon > 0$；**红线**：$\Delta$ 过小伤及直达与早反、或静音段底噪突然抬升。

7. **去混响后直达语音发闷、辅音削弱或静音段底噪突然抬升** → 首先核查预测保护延迟 $\Delta$ 是否过小（例如 $\Delta=1$ 会连带抵消有益早期反射，见图 23 与题 11）；其次核查时变功率估计的正则下界 $\varepsilon$，防止静音帧病态求逆引起首字或暂停段底噪冲高；最后确认帧长、抽头阶数 $K$ 与迭代轮数匹配房间混响尾长（详见 §7.2、§7.3）。

**第 5 级 · DOA、阵元标定与导向失配**

一分钟量化自检——**绿线**：快拍数满足未中心化 $L \ge M$、中心化减均值 $L > M$（工程建议 $L \ge 2M$）、协方差条件数受控且主峰稳定落在物理有效角域；**红线**：未中心化 $L < M$ 或中心化 $L \le M$ 导致协方差奇异、镜像假峰压过主峰或实测通道相位误差超 $\pi/8$。

8. **MUSIC 没有峰或峰位剧烈抖动** → 先查样本协方差矩阵秩与二范数条件数：未中心化二阶矩在快拍数 $L<M$ 时必然奇异，减均值中心化后在 $L\le M$ 时必然奇异；再核对源数 $K$ 与噪声子空间特征值台阶，并排查强墙面镜面反射与直达声相干。前后向空间平滑仅适用于具备平移不变子阵的规则几何（如 ULA），且会折损孔径（详见 §2.5、§4.6）。
9. **GCC-PHAT 峰位在离散时延格点间跳变** → 常见原因是缺少亚采样时延细化或互相关网格过粗，也可能是强反射峰压过直达峰（图 13）。图 12 采用 16 倍频域互谱补零插值，工程上可按算力选用时域插值或频域加权相位斜率拟合（详见 §4.2）。
10. **SRP-PHAT 出现镜像假峰** → 区分三类根源，不要一概归咎于阵元间距过大：① **几何不可辨识**：ULA 存在前后/锥面歧义，平面阵存在上下半球镜像，拓宽带宽无法消除（§3.1）；② **空间混叠**：联立核对最高频率、麦距与转向角，超过半波长后仍需定量验算当前角是否生出可见栅瓣（§2.6 与题 2）；③ **多径反射**：结合墙面几何与遮挡判断虚源峰，仅在具备真实安装先验时才收窄扫描角域。
11. **仿真很好、实测很差** → 采用控制变量法在仿真中逐项注入阵元位置公差、幅相失配、外壳散射、频响起伏、SRO 与扬声器非线性，定位主导退化项。物理毫米容差应由最高工作频率允许的相位误差上限（如 $\pi/12$ 或 $\pi/8$）反推，并在多方位多距离点复核标定结果。

**第 6 级 · 波束对角加载与后置降噪**

一分钟量化自检——**绿线**：目标方向无明显失真且白噪声增益 $\mathrm{WNG} \ge 0\ \mathrm{dB}$（超指向低频段经对角加载托底不发散）；**红线**：$\mathrm{WNG} < 0\ \mathrm{dB}$ 伴随明显底噪嘶嘶声或目标语音自相消发闷。

12. **波束输出目标失真或超指向底噪暴涨** → 若目标发闷失真，先查 DOA、相对传递函数（RTF）与幅相标定是否自洽，再排查目标语音是否泄漏进噪声协方差导致目标相消，强混响室内应核查是否需把平面波导向切换为早期反射 RTF（§5.4、§5.9）。若超指向输出底噪很大，重点核查白噪声增益（WNG）与弥散相干矩阵条件数，改用迹相对对角加载 $\alpha_{\mathrm{dl}}$ 或显式 WNG 下限约束，并调优后置谱平滑系数控制音乐噪声（§5.3、§5.4）。

对于后半部章节涉及的多源分离、动态追踪及四篇扩展专题，按下面这张专题扩展速查表继续定位：

| 模块与任务 | 典型异常现象 | 优先排查项与物理边界 | 对应章节 |
|---|---|---|---|
| 语音分离（GSS / CSS / IVA） | 单块内分离尚可，跨块拼接处说话人串槽、极性反转或音量跳变 | CSS 依次查块间排列对齐、重叠窗极性与幅度尺度（图 71）；AuxIVA 查跨频排列对齐；掩码波束查目标泄漏污染干扰协方差 | §8.3～§8.6 |
| 多声源追踪 | 轨迹滞后走动说话人、短暂停顿断轨换 ID 或粒子坍缩 | 区分关联门控过严与过程噪声过小；核查航迹龄期是否混用观测可用龄期与物理状态龄期（图 72）；查粒子 $N_{\mathrm{eff}}$ 重采样率与边界反射 | §9.2～§9.4 |
| 声学成像（DAS / DAMAS / CMF） | 空间谱主瓣宽、旁瓣伪峰密或反卷积源强与声压级不符 | 先绘频带阵列 PSF 查分辨率极限；查相干反射是否破坏 CSM 独立假设；核查对角剥离半正定性并区分峰值与区域积分（图 62～64、75） | §12.3～§12.10 |
| 分布式阵列协同增强 | 多节点融合信噪比反低于单节点，或随时间出现梳状失真 | 首查跨节点 SRO 与块起始时差破坏相干性；再查无线丢包缺口窗混入陈旧统计量；DANSE 核对广播后缓存权重即时重组（图 65～67） | §13.5～§13.15 |
| 空间采集与可穿戴阵列（FOA / BSM / 抗风 / 通透） | 开球高频塌陷、眼镜高频空洞、背景缩进头中、风噪暴涨或通透金属声 | 查开球 $\kappa R=\pi$ 零陷；高频切 BSM-MagLS 放开绝对相位；调 BMVDR 混合系数 $\beta$ 复原双耳相干度；低频相干度检风噪切入耳内麦融合；查通透电声时差（等幅同相 $100\,\mu\mathrm{s}$ 首零点 $\ge 5\,\mathrm{kHz}$） | [§14.2～§14.10](14_spatial-wearable-arrays.md#sec-14-2) |
| 条件目标提取与多人日志（TSE / 距离气泡 / TS-VAD / 视听） | 目标沉默漏旁人声、单人擦音发闷、小孔径气泡底噪大、DER 卡在 $25\%$ 以上或视听吞词首 | 启用式(15-6)双态静音损失与式(15-8)零重叠旁路；核验 $r_F=2D^2/\lambda$ 防 $\mathrm{WNG}\propto d^4$ 塌缩；升至多标签 TS-VAD 与式(15-27)排他 GSS 掩码；补偿摄像头滞后 $\Delta t_{\mathrm{av}}$ 并加遮挡回退 | [§15.2～§15.6](15_target-extraction-diarization.md#sec-15-2) |

<a name="sec-17-5"></a>

### 17.5 核心公式速查卡

本节**专管声学物理与多麦阵列算法公式速查**，按章节脉络汇总第 1～15 章的核心表达式与成立边界；纯数学恒等式、分贝量纲、复矩阵求导与 NumPy/SciPy 数值陷阱集中归口在[附录 A §16.3](16_appendix-symbols-math.md#sec-16-3)与[第 0 章](00_math-foundations.md)，两处各司其职、互不重复。各项完整前提以对应正文为准。

| 公式 | 含义与关键成立边界 | 章节 |
|---|---|---|
| $10\log_{10}M$ | 目标导向等模长、无失真归一化且各通道为独立等功率白噪声时，$M$ 元 DSB 的白噪声增益（WNG，单位 dB）；阵元含不等增益时不可直接套用 | §1、§5.2 |
| $r_F=2D^2/\lambda$ | Fraunhofer 远场球面波相位曲率检验尺度，并非远近场硬截断分界；套用平面波流形前仍须联立核查 $r\gg D$、球面扩散幅度差及容许相位误差 | §2.2、[§15.3](15_target-extraction-diarization.md#sec-15-3) |
| $T_{60} = 0.161V/A$ | 赛宾（Sabine）混响时间经验公式（均匀弱吸声近似扩散声场） | §2.4 |
| $d_c = 0.057\sqrt{Q_{\mathrm{dir}}V/T_{60}}$ | 临界距离：直达声与混响声能量相等处；$Q_{\mathrm{dir}}$ 为声源指向因子，$Q_{\mathrm{dir}}=1$ 时退化为全向点源形式 | §2.4 |
| $\vec{x} = \vec{a}(\theta)s + \vec{v}$ | 远场窄带单源阵列接收信号模型 | §2.3 |
| $\hat{\mathbf{R}}_{xx} = \frac{1}{L}\sum_{\ell=1}^L \vec{x}_\ell\vec{x}_\ell^H$ | 未中心化的样本空间二阶矩（阵列处理文献常统称样本空间协方差矩阵） | §2.5 |
| $d < \lambda/2$ | 均匀线阵（ULA）在整个闭可视角域 $[-90^\circ,+90^\circ]$ 内消除端点周期歧义的充分条件；$d=\lambda/2$ 时两端射方向 $\pm 90^\circ$ 相位完全重合 | §2.6 |
| $\mathrm{HPBW}\approx\dfrac{0.886\lambda}{Md\cos\theta_0}$；$\mathrm{DI}=10\log_{10}\dfrac{\lvert B(\Omega_0)\rvert^2}{\frac{1}{4\pi}\int_{4\pi}\lvert B(\Omega)\rvert^2\mathrm{d}\Omega}$；$\mathrm{WNG}=\dfrac{\lvert\vec w^H\vec a(\theta_0)\rvert^2}{\|\vec w\|_2^2}$ | 主瓣半功率全宽（ULA 窄主瓣远离端射近似）、全空间球面平均指向性指数与白噪声增益，见式(2-11)～式(2-13) | §2.6 |
| $\mathrm{CRLB}(\theta)=\dfrac{6}{L_{\mathrm{snap}}\,\mathrm{SNR}\,M(M^2-1)\eta^2(\theta)}$，<br>$\eta(\theta)=\dfrac{2\pi d}{\lambda}\cos\theta$ | 单源窄带远场、确定性未知源、圆对称复高斯白噪声下 ULA 方位角无偏估计的局部方差下界（式(4-30)，$L_{\mathrm{snap}}$ 为独立快拍数，不检查全局混叠） | §2.6、§4.8 |
| $R_{ij}=\sum_{k=1}^K P_k e^{\mathrm{j}\kappa(\vec r_i-\vec r_j)^\top\vec u_k}+\sigma_v^2\delta_{ij}$；$\hat r[\ell]=\dfrac{1}{N_\ell}\sum_{p_i-p_j=\ell}\hat R_{ij}$ | 稀疏阵差分协同阵（滞后 $\ell=p_i-p_j$，重数 $N_\ell$）二阶统计虚拟孔径扩展（式(3-10)）；须满足不相关源、准平稳及通道幅相一致 | §3.3、E03-07 |
| $\hat\theta = \arcsin(c\hat\tau_{12}/d)$ | 双麦远场时延差到前半平面方位角主值的映射；本书约定 $\tau_{12}=t_1-t_2$ 并由 $X_1X_2^*$ 互相关峰估计，消解前后镜像歧义需额外基线 | §2.1、§4.2 |
| $R_{12}(\tau)=\int_{-\infty}^{\infty}\Phi(f)G_{12}(f)e^{\mathrm{j}2\pi f\tau}\mathrm{d}f$ | 广义互相关（GCC）时延谱（互谱 $G_{12}(f)=X_1(f)X_2^*(f)$），$\Phi(f)=1/\lvert G_{12}(f)\rvert$ 时对应 PHAT 加权 | §4.2 |
| $\hat{\vec p}=\arg\max_{\vec r}\sum_{(i,j)}R_{ij}^{\mathrm{PHAT}}\bigl(\tau_{ij}(\vec r)\bigr)$ | 可控响应功率（SRP-PHAT）多麦对空间网格投票定位 | §4.3 |
| $P_C(\theta)=1/\bigl(\vec{a}^H(\theta)\hat{\mathbf{R}}_{xx}^{-1}\vec{a}(\theta)\bigr)$ | Capon 最小方差空间谱 | §4.5 |
| $P_{\mathrm{MU}}(\theta)=\|\mathbf E_n^H\vec a\|_2^{-2}$ | MUSIC 噪声子空间正交伪谱 | §4.6 |
| $\vec{w}_{\mathrm{DSB}} = \vec{a}/M$ | 单位模长导向矢量（$\vec a^H\vec a=M$）下的延迟求和权重；一般幅度流形下的无失真匹配滤波权重为 $\vec a/(\vec a^H\vec a)$ | §5.2 |
| $\lvert B(\theta)\rvert=\lvert\sin(M\psi/2)/[M\sin(\psi/2)]\rvert$ | 等权 ULA 归一化阵因子，空间相位差 $\psi=2\pi d(\sin\theta-\sin\theta_0)/\lambda$ | §5.2 |
| $\vec w_{\mathrm{SD}}=\dfrac{\mathbf{\Gamma}^{-1}\vec a}{\vec a^H\mathbf{\Gamma}^{-1}\vec a}$ | 超指向波束权重：无失真约束下最小化各向同性弥散噪声（相干矩阵 $\mathbf{\Gamma}$）输出功率 | §5.3 |
| $\vec w_{\mathrm{MVDR}}=\dfrac{\mathbf R_{nn}^{-1}\vec a}{\vec a^H\mathbf R_{nn}^{-1}\vec a}$ | 最小方差无失真响应（MVDR）波束权重 | §5.4 |
| $\vec w_{\mathrm{LCMV}}=\mathbf R^{-1}\mathbf C(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1}\vec f$ | 线性约束最小方差波束（式(5-11)）：$\mathbf C^H\vec w=\vec f$ 指定响应 $g_k=\vec w^H\vec c_k$ 须取共轭 $f_k=g_k^*$ | §5.5 |
| $\vec w_{\mathrm{SDW}}=(\mathbf R_{ss}+\mu\mathbf R_{nn})^{-1}\mathbf R_{ss}\vec e_r$ | 语音失真加权多通道维纳滤波（式(5-13)）：$\mu>0$ 调节降噪与失真折中，估计参考通道 $r$ 的目标声像 | [§5.5.1](05_beamforming.md#sec-5-5-1) |
| $y_{\mathrm{GSC}}=\vec w_q^H\vec x-\vec w_a^H\mathbf B^H\vec x$ | 广义旁瓣相消器（GSC）用固定无失真支路 $d=\vec w_q^H\vec x$ 减去阻塞自适应支路 $y=\vec w_a^H\mathbf B^H\vec x$（$\mathbf B^H\vec a=\vec 0$）；收敛时等价于对应 LCMV | §5.6 |
| $\hat{\vec w}[n+1]=\hat{\vec w}[n]+\mu\dfrac{e[n]\vec x[n]}{\|\vec x[n]\|_2^2+\varepsilon}$ | NLMS 自适应回声抵消更新（式(6-3)，$e[n]=d[n]-\hat{\vec w}^\top[n]\vec x[n]$）；理想无噪收缩需 $0<\mu<2$，小能量帧由 $\varepsilon>0$ 保护 | §6.1 |
| $\mathrm{ERLE}=10\log_{10}(E_y/E_e)$ | 远端单讲窗口 $\mathcal W$ 内的纯回声功率衰减（式(6-35)，$E_y$ 为纯回声能量，$E_e$ 为残余回声能量） | [§6.9](06_aec.md#sec-6-9) |
| WPE 预测模型，见式(7-1) | 用带保护间隔 $\Delta$ 的过去频域帧线性预测晚期混响；完整表达式在表后展开 | §7.1 |
| $\mathcal L_{\mathrm{PIT}}=\min_{\pi\in\mathcal S_N}\sum_{n=1}^N \mathcal L(\hat s_n,s_{\pi(n)})$ | 置换不变训练（PIT）损失（式(8-5)）；掩码统计波束按软掩码 $\gamma_{ft}$ 加权累加估计 $\mathbf R_{\mathrm{tar}}(f),\mathbf R_{\mathrm{int}}(f)$（式(8-23)） | §8.1、§8.4 |
| $\hat{\vec s}_t^-=\mathbf F\hat{\vec s}_{t-1},\ \mathbf P_t^-=\mathbf F\mathbf P_{t-1}\mathbf F^\top+\mathbf Q$；$\mathbf K_t=\mathbf P_t^-\mathbf H^\top(\mathbf H\mathbf P_t^-\mathbf H^\top+\mathbf R)^{-1}$；$\hat{\vec s}_t=\hat{\vec s}_t^-+\mathbf K_t\vec\nu_t,\ \mathbf P_t=(\mathbf I-\mathbf K_t\mathbf H)\mathbf P_t^-$ | 卡尔曼滤波（KF）五步递推（式(9-3)～式(9-7)）；圆周方位角新息 $\vec\nu_t$ 须先角度折叠，有限精度下宜采用 Joseph 对称更新 | §9.2 |
| PHD 强度递推，见式(9-35)、式(9-36) | 概率假设密度（PHD）多目标强度函数的预测与贝叶斯更新；完整积分式在表后展开 | §9.3 |
| $\varepsilon=\dfrac{f_d-f_s}{f_s},\ \Delta t(T)\approx\varepsilon T$；<br>$L_{\mathrm{e2e}}=\max_p(L_{p,\mathrm{look}}+L_{p,\mathrm{buf}}$<br>$+L_{p,\mathrm{comp}}+L_{p,\mathrm{sched}}+L_{p,\mathrm{decode}})$ | 异步设备相对采样率偏移：式(10-5)，设备率 $f_d=f_s(1+\varepsilon)$ 引发相位旋转 $2\pi f\varepsilon T$；五项关键路径端到端延迟见式(10-2) | §10.1、§10.2 |
| $\mathrm{SI\text{-}SDR}=10\log_{10}\dfrac{\|\alpha\vec s\|_2^2}{\|\vec e_\perp\|_2^2}$；<br>$e_{\mathrm{mix}}=\sum_j\omega_j e_j,\ S=\max_j e_j$；<br>$R=\max_{\vec\omega\in\mathcal W}\sum_j\omega_j e_j$ | 尺度不变信号失真比，式(8-25)中 $\alpha=\langle\hat{\vec s},\vec s\rangle/\|\vec s\|_2^2$；多场景选型分层均值 $e_{\mathrm{mix}}$、区间最坏风险 $R$ 与逐场景风险 $S$（式(11-10)～(11-11)） | §8.5、§10.5、§11.5 |
| $b_i=\vec{w}_i^H\hat{\mathbf{R}}\vec{w}_i$，$\vec{b}=\mathbf{P}\vec{q}+\vec{b}_n$（$\vec{q}\ge\vec{0}$）；CMF：$\min_{\vec q\ge 0}\|\hat{\mathbf R}-\mathbf A\operatorname{diag}(\vec q)\mathbf A^H\|_F^2$ | 互谱矩阵（CSM）扫描功率图、不相关源点扩散正向模型（DAMAS / NNLS）及 CMF 直接拟合目标（式(12-17)，空间功率图不等于增强音频波形） | §12.3～§12.5、§12.7 |
| 单路（$Q=1$）：$z_u=\vec f_u^H\vec x_u,\ \hat d_u=\vec f_u^H\vec x_u+\vec g_u^H\vec z_{-u}$；一般 $Q$ 维：$\vec z_u=\mathbf F_u^H\vec x_u,\ \tilde{\vec x}_u=\mathbf T_u^H\vec x$ | 分布式节点 DANSE 局部压缩广播与接收融合（式(13-7)、式(13-12)）；逼近集中式维纳解须满足同步采样、无丢包缺口及连通拓扑 | §13.5、§13.9 |
| $\psi=1-\dfrac{\|\bar{\vec I}_a\|_2}{c\bar E}$，$\psi\in[0,1]$ | FOA 时间平均有功声强 $\bar{\vec I}_a=\mathbb{E}[\vec I_a]$ 与平均声能密度 $\bar E=\mathbb{E}[E]$ 定义的 DirAC 扩散度；多同频反向源干涉会出现 $\psi\to 1$ 幻象扩散 | [§14.4](14_spatial-wearable-arrays.md#sec-14-4) |
| $\vec w_e^{(t+1)}=\mathbf A^{-1}\mathbf H\mathbf W_\Omega(\vec m_e\odot e^{-\mathrm{j}\vec\phi^{(t)}})$，<br>$\phi_q^{(t+1)}=\angle(\vec w_e^{(t+1)H}\vec h(\Omega_q))$；<br>$f_m=\dfrac{2m+1}{2\tau_{\mathrm{proc}}}$（$m=0,1,\ldots$） | BSM-MagLS 高频交替投影释放绝对相位消除幅度零陷（式(14-18)，低频仍须保 ITD）；主动通透同极性叠加的周期梳状陷波频率（式(14-27)） | [§14.6](14_spatial-wearable-arrays.md#sec-14-6)、[§14.10](14_spatial-wearable-arrays.md#sec-14-10) |
| $\mathcal L_{\mathrm{dual}}=-\mathrm{SI\text{-}SDR}(\hat{\vec s},\vec s_{\mathrm{ref}})$（发声）或 $10\log_{10}\!\bigl(1+\|\hat{\vec s}\|_2^2/E_{\mathrm{floor}}\bigr)$（沉默）；$\mathrm{WNG}=\dfrac{8}{3}\sin^2(\phi_1/2)$ | 双态损失解决目标沉默段 SI-SDR 的 $0/0$ 奇异（式(15-6)）；三麦近场距离气泡白噪声增益（式(15-17)，$\phi_1$ 为球面波曲率滞后，微孔径下 $\mathrm{WNG}\propto d^4$） | [§15.2](15_target-extraction-diarization.md#sec-15-2)、[§15.3](15_target-extraction-diarization.md#sec-15-3) |
| $\mathrm{DER}=\dfrac{\sum_t(E_{\mathrm{miss}}+E_{\mathrm{FA}}+E_{\mathrm{conf}}^{(\pi^\star)})}{\sum_t N_{\mathrm{ref}}(t)}$；$m_{c,\ell}^{\mathrm{tar}}=\gamma_{c,\ell}\prod_{j\ne c}(1-\gamma_{j,\ell})$ | 说话人日志误差率（须有正的参考说话人总时长，虚警高时可超过 $100\%$；DER 定义见式(15-23)，单标签重叠漏检下界见式(15-24)）与简化 GSS 的目标独讲权重（式(15-27)）。后者降低双讲帧对目标协方差的影响。给定观测后活动相互独立时，可把乘积解释为联合概率。 | [§15.4](15_target-extraction-diarization.md#sec-15-4)、[§15.5](15_target-extraction-diarization.md#sec-15-5) |

上表中两组带多维求和或积分号的表达式单独在下方展开，以便在窄屏与印刷版面看清共轭及积分变量；此处沿用原章节记号，不重复赋予附录公式编号。

**WPE 预测模型，见式(7-1)**：沿用第 7 章的频域局部记号，此处 $f$ 表示离散 STFT 频点索引（区别于按 Hz 计的连续物理频率 $f$）；$X(n,f)$ 为第 $n$ 帧第 $f$ 频点的观测复谱，求和项利用保护延迟 $\Delta$ 帧之前的 $K$ 帧历史观测线性预测晚期混响，残差 $E(n,f)$ 期望保留直达声与早期反射（多通道向量化形式见 [§7.3](07_wpe-dereverberation.md#sec-7-3)）：

$$
X(n,f)=E(n,f)+\sum_{k=\Delta}^{\Delta+K-1}G^*(k,f)X(n-k,f).
$$

**PHD 预测与更新，见式(9-35)、式(9-36)**：多声源随机有限集追踪不直接枚举目标排列，而是在状态空间上演化非负强度函数（一阶矩密度）。记留存强度 $s_t(\vec{\xi})=p_S(\vec{\xi})D_{t-1}(\vec{\xi})$、预测先验强度 $D_t^-(\vec{x})=D_{t\vert t-1}(\vec{x})$、检出强度 $u_t(\vec{x})=p_D(\vec{x})D_t^-(\vec{x})$，预测步与更新步分别写为：

$$\begin{gathered}
D_{t\vert t-1}(\vec{x})=\gamma_t(\vec{x})
+\int f_t(\vec{x}\mid\vec{\xi})\,s_t(\vec{\xi})\,\mathrm{d}\vec{\xi},
\end{gathered}$$

$$\begin{gathered}
\eta_t(\vec{z})=\kappa_t(\vec{z})
+\int g_t(\vec{z}\mid\vec{\xi})\,u_t(\vec{\xi})\,\mathrm{d}\vec{\xi},\\
D_t(\vec{x})=[1-p_D(\vec{x})]\,D_t^-(\vec{x})
+\sum_{\vec{z}\in Z_t}
\frac{g_t(\vec{z}\mid\vec{x})\,u_t(\vec{x})}{\eta_t(\vec{z})}.
\end{gathered}$$

上述两式中，状态向量 $\vec{x}$、积分哑元 $\vec{\xi}$ 与观测 $\vec{z}$ 在一维方位角情形下退化为标量，积分遍及整个状态空间。预测步里，$D_{t-1}(\vec{\xi})$ 为上一帧后验强度，$p_S(\vec{\xi})$ 为存活概率，$f_t(\vec{x}\mid\vec{\xi})$ 为马尔可夫转移密度，$\gamma_t(\vec{x})$ 为新生目标强度。

更新步里，$D_t^-(\vec{x})$ 接收当前帧观测集合 $Z_t$ 的修正，$p_D(\vec{x})$ 为检测概率，$g_t(\vec{z}\mid\vec{x})$ 为单目标观测似然，$\kappa_t(\vec{z})$ 为虚警杂波强度。注意分母积分号内的 $p_D(\vec{\xi})$ 随状态而变，仅在全空间为常数时才能提到积分号外；强度函数对某区域积分代表该区域内的**期望目标个数**，而非单目标存在概率（§9.3）。

**单状态格数值手算示例**。将连续状态空间退化为单个离散状态格以便心算验证：设上一帧该格后验强度为 $0.6$，存活概率 $p_S=0.9$ 且状态转移完全留在本格，本帧新生强度 $\gamma_t=0.26$，则预测先验强度为 $D_{t\vert t-1}=0.26+0.9\times0.6=0.8$。

再设本帧收到单条观测 $Z_t=\{z_1\}$，该格检测概率 $p_D=0.75$、观测似然 $g_t(z_1\mid x)=0.5$，同量纲杂波强度 $\kappa_t(z_1)=0.1$。代入更新式：漏检留存项为 $(1-0.75)\times0.8=0.2$；似然分子为 $0.75\times 0.5\times 0.8=0.3$，分母 $\eta_t(z_1)=0.1+0.3=0.4$，更新项为 $0.3/0.4=0.75$；相加得后验强度 $D_t=0.2+0.75=0.95$。它代表该格后验期望目标数为 $0.95$，不能解读为“观测 $z_1$ 有 $95\%$ 的概率源自真目标”。

<a name="sec-17-6"></a>

### 17.6 思考与练习

本节分为两部分：**第一部分（`17.6.1`～`17.6.6`）**按章节脉络编排 17 道跨章综合思考、推导与动手实验题（题 1～17），**第二部分（`17.6.7`～`17.6.8` 及 `E17-03`～`E17-13`）**集中提供 13 道配套脚本的定量核验与反例练习（`E17-01`～`E17-13`）。下表按全书**四关卡学习进度**分组索引，学完对应关卡即可按需刷题：

| 对应数学与知识关卡 | 推荐题号 | 核心训练目标 |
|---|---|---|
| **关卡 1A–1B（基础物理与阵列几何）** | 题 1～4；[E17-01](#e17-01)、[E17-02](#e17-02)、[E17-04](#e17-04)、[E17-05](#e17-05) | 双耳直觉、赛宾混响、阵列孔径、峰值归一化、分数延迟滚降与单频 SRP 打分 |
| **关卡 2A–2B（定位、波束与回声消除）** | 题 5～10；[E17-03](#e17-03)、[E17-06](#e17-06)、[E17-08](#e17-08) | GCC/MUSIC 分辨率、MPDR 导向失配加载、PBFDAF 循环混叠、房间截窗与群延迟 |
| **关卡 2C（去混响、分离、追踪与工程落地）** | 题 11～16；[E17-10](#e17-10)、[E17-11](#e17-11)、[E17-12](#e17-12)、[E17-13](#e17-13) | WPE 保护间隔、PIT/CSS、粒子滤波、实时延迟预算、房间仿真、DRR/$T_{60}$ 边界与全链路排障 |
| **关卡 3（前沿扩展与公开系统审计）** | 题 17；[E17-07](#e17-07)、[E17-09](#e17-09)（专题习题见 `E12`～`E15`） | 会议系统架构对照、复现证据分级、TAC 通道等变与变长补零掩码契约 |

> **适用范围与复现提示**：改写 `scripts/` 绘图函数做参数对比实验（题 4～6、8、11、13）时，建议把脚本复制到个人实验目录中运行，并将新图、图注及数据输出到独立路径，避免覆盖仓库出版插图或各章基线报告；第 16 题如需重跑房间镜像仿真，请在隔离虚拟环境中安装 `pyroomacoustics==0.10.0`。正文各章的稳定编号计算题（形如 `E01-01`）另汇于[练习与音频实验手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)，建议先纸笔推导再运行对应脚本核对。

动手题对应的绘图入口函数速查如下：

| 函数名 | 绘制内容 | 对应题号 |
|---|---|---|
| `fig_geometries` | 常见阵列几何拓扑布局 | 题 4 |
| `fig_gcc_phat` | GCC-PHAT 互相关时延估计原理 | 题 5 |
| `fig_doa_spectrum` | Bartlett、Capon 与 MUSIC 空间谱对比 | 题 6 |
| `fig_wng_di` | 超指向波束的 WNG–DI 频域权衡 | 题 8 |
| `fig_wpe` | WPE 线性预测去混响前后对比 | 题 11 |
| `fig_tracking` | 粒子滤波动态方位追踪 | 题 13 |

<a name="sec-17-6-1"></a>

#### 17.6.1 基础与几何：第 1～3 章的题 1～4

**第 1 章（问题定义）**

1. 思考题：为什么“双耳拾音 + 自由转头”通常比头部静止不动更容易消除前后方向混淆？

    **提示**：即使头部静止，人耳获得的也并非仅仅两个标量，双耳时间差（ITD）、双耳声级差（ILD）与头相关传递函数（HRTF）耳廓谱凹陷均随频率变化；但在前—后镜像方向上，静态线索仍可能十分接近。一旦佩戴者主动微微转头，前方声源与后方声源对应的双耳时延差会朝相反方向连续变化，结合头部运动姿态即可打破静态几何对称性（可联系[第 1 章](01_problem-definition.md)双耳线索小节与 §3.1 的几何可辨识性分析）。

**第 2 章（基础）**

2. 手算：考虑间距 $d=3$ cm 的 3 元均匀线阵（ULA），远场窄带声源从 $\theta_0=45^\circ$ 入射，工作频率 $f=2$ kHz。试写出阵列导向矢量，并判断该频率下是否满足全视场无混叠条件；若频率升高至 6 kHz，结果又如何？

    **参考答案**：声速取 $c=343$ m/s。当 $f=2$ kHz 时，波长 $\lambda=c/f=17.15$ cm，相邻阵元相位差 $\psi=\frac{2\pi d}{\lambda}\sin 45^\circ\approx0.777$ rad，故导向矢量 $\vec a=[1,e^{\mathrm{j}0.777},e^{\mathrm{j}1.554}]^\top$（正方位角声源先到达 $+x$ 半轴后续阵元，对应超前的正相位）。此时 $d=3\ \mathrm{cm}<\lambda/2=8.575\ \mathrm{cm}$，严格满足全视场无空间混叠条件。

    当频率升至 6 kHz 时，波长缩短为 $\lambda\approx5.72$ cm，$d>\lambda/2$，不再具备全视场无混叠保证。但具体到转向角 $\theta_0=45^\circ$，阵因子周期重现条件 $\sin\theta=\sin 45^\circ\pm\lambda/d\approx 0.707\pm 1.906$ 的两个非零阶解均落在 $[-1,1]$ 之外，实空间内并未出现等高栅瓣。这说明“突破半波长充分条件”与“当前转向角是否已出现可见栅瓣”需分开验算。

3. 用赛宾公式估算你所在房间的混响时间 $T_{60}$ 与临界距离 $d_c$，并判断距离说话人 3 m 处属于直达声占优区还是混响声占优区。

    **参考示例**：以长 5 m、宽 4 m、高 2.8 m 的客厅为例，容积 $V=56\ \mathrm{m^3}$，总表面积 $S=2(20+14+11.2)=90.4\ \mathrm{m^2}$。取均匀平均吸声系数 $\bar\alpha=0.2$，则等效吸声面积 $A=\bar\alpha S=18.08\ \mathrm{m^2}$，赛宾公式给出 $T_{60}=0.161V/A\approx0.499$ s。

    若将声源近似为全向辐射（$Q_{\mathrm{dir}}=1$），代入 $d_c=0.057\sqrt{Q_{\mathrm{dir}}V/T_{60}}$ 得临界距离约 $0.604$ m。3 m 拾音距离远超临界距离，在扩散场假设下已深入混响占优区（指向因子 $Q_{\mathrm{dir}}>1$ 时临界距离按 $\sqrt{Q_{\mathrm{dir}}}$ 放大）。真实居室含家具局部强吸声与遮挡，手算值仅作量级参考。

**第 3 章（几何）**

4. 阅读 `fig_geometries` 生成图 8(e) 的代码：原图为圆周 6 麦加圆心 1 麦（共 7 麦）。保持圆心麦与外环半径 $r$ 不变，将外环改为均匀分布的 7 麦（共 8 麦）。思考：圆心处的这只麦克风为阵列带来了什么新信息？

    **提示**：圆心麦既提供了与方位无关的自然参考点，又在差分共阵中新增 7 条由圆心指向外环的径向短基线。注意“圆心到外环各阵元几何距离相等”并不意味着任意入射平面波在圆心与外环上同相位。固定外环半径 $r$ 时，原 6 麦外环最大孔径为对径 $2r$；改为奇数 7 麦外环后，最远两麦相隔三段圆弧，最大孔径变为 $2r\sin(3\pi/7)\approx1.950r$，新增圆心麦并不增大外径跨度（详见[§3.1](03_array-geometry.md#sec-3-1)）。

<a name="sec-17-6-2"></a>

#### 17.6.2 定位与波束：第 4、5 章的题 5～8

**第 4 章（定位）**

5. 图 12 对应的 `fig_gcc_phat` 目前仅绘出 PHAT 加权互相关曲线，未叠画未加权的普通互相关。请固定同一对观测信号 $x_1,x_2$，对照图 28 或 §4.2 补算普通互相关并在相同搜索窗内比较主峰；随后逐步增大加性噪声功率，记录随机种子、源频谱形态、噪声方差、FFT 点数、亚采样插值倍率与时延误差。对比时应保持相同插值倍率，不宜拿整数格普通互相关直接对比 16 倍频域补零的 PHAT，也不必预设固定“崩溃阈值”。

    **提示**：PHAT 归一化抹平了幅度谱起伏，在宽带高信噪比下能把相关峰显著锐化为窄脉冲，但在极低信噪比子带也会把纯噪声相位放大到与语音频带同等权重；孰优孰劣取决于源频谱平坦度、有色噪声分布与早期反射结构（若考察多径反射，需另行构造并记录 RIR）。

6. 在个人副本的 `fig_doa_spectrum()` 中，将两个等功率独立声源的方位角间距从原图的 $50^\circ$（$-20^\circ$ 与 $+30^\circ$）依次缩小到 $15^\circ$ 和 $8^\circ$，观察 Bartlett、Capon 与 MUSIC 三条空间谱主峰从双峰分离到合并的过程。实验前先定好两源方位角与中心转向角，记录单麦输入信噪比（原设为 20 dB）、快拍数（400 帧）、先验源数（$K=2$）及双峰分辨判据。

    **比较基准**：对 8 元半波长间距 ULA，正横方向（$\theta_0=0^\circ$）常规波束的半功率全宽（HPBW）约为 $0.886\lambda/(Md)$ rad，折合约 $12.7^\circ$；按首尾物理跨度 $D=3.5\lambda$ 估算瑞利尺度 $\lambda/D$ rad 约为 $16.4^\circ$。当双源中心偏离正横方向时，主瓣在角度域按 $1/\cos\theta_0$ 展宽，因此不能把 $12.7^\circ$ 当作全角域恒定常数。

    双峰能否分开同时受快拍数、信噪比、两源相干度、对角加载量与寻峰判据制约；MUSIC 在理想独立源与精确流形下能突破常规瑞利限，但遇到强相干反射或阵元幅相失配时同样会发生谱峰融合或偏移。

**第 5 章（波束形成）**

7. 手算（导向失配与对角加载实战）：承接[第 5 章 E05-08](05_beamforming.md#e05-08) 未加载 MPDR 目标自消算例并考察对角加载的补救效果。设两麦阵列真实目标导向 $\vec a_{\mathrm{true}}=[1,1]^\top$，目标功率 $\phi_s=10$，白噪声协方差 $\mathbf R_{nn}=\mathbf I_2$（单麦输入 SNR $+10\ \mathrm{dB}$），总观测协方差 $\mathbf R_{xx}=10\vec a_{\mathrm{true}}\vec a_{\mathrm{true}}^H+\mathbf I_2=\begin{bmatrix}11&10\\10&11\end{bmatrix}$。因相位标定误差，波束器假定导向 $\vec a_{\mathrm{est}}=[1,\mathrm{j}]^\top$（$90^\circ$ 失配）。按加载 MPDR 公式 $\vec w_\varepsilon=\mathbf R_\varepsilon^{-1}\vec a_{\mathrm{est}}/(\vec a_{\mathrm{est}}^H\mathbf R_\varepsilon^{-1}\vec a_{\mathrm{est}})$，其中 $\mathbf R_\varepsilon=\mathbf R_{xx}+\varepsilon\mathbf I_2$，分别手算 $\varepsilon=0$ 与 $\varepsilon=10$ 时的权重、真实目标功率响应 $\lvert\vec w_\varepsilon^H\vec a_{\mathrm{true}}\rvert^2$、$\|\vec w_\varepsilon\|_2^2$ 与输出 SNR。

    **参考答案**：记加载后对角元 $a=11+\varepsilon$，则 $\mathbf R_\varepsilon=\begin{bmatrix}a&10\\10&a\end{bmatrix}$。二阶伴随矩阵右乘假定导向矢量得 $\operatorname{adj}(\mathbf R_\varepsilon)\vec a_{\mathrm{est}}=[a-10\mathrm{j},\ -10+a\mathrm{j}]^\top$，归一化分母为 $(a-10\mathrm{j})+(-\mathrm{j})(-10+a\mathrm{j})=2a$，行列式因子约去后得：

    $$\begin{aligned}
    \vec w_\varepsilon&=\frac{1}{2a}\begin{bmatrix}a-10\mathrm{j}\\-10+a\mathrm{j}\end{bmatrix},\qquad
    \vec w_\varepsilon^H\vec a_{\mathrm{true}}=\frac{a-10}{2a}(1-\mathrm{j}),\\
    \mathrm{SNR}_{\mathrm{out}}&=\frac{10\lvert\vec w_\varepsilon^H\vec a_{\mathrm{true}}\rvert^2}{\|\vec w_\varepsilon\|_2^2}
    =\frac{10(a-10)^2}{a^2+100}.
    \end{aligned}$$

    - **未加载（$\varepsilon=0,\ a=11$）**：$\vec w_0=\frac{1}{22}[11-10\mathrm{j},\ -10+11\mathrm{j}]^\top$，真实目标功率增益骤降至 $\frac{1}{242}\approx -23.84\ \mathrm{dB}$（强目标被压入零陷），$\|\vec w_0\|_2^2=\frac{221}{242}\approx 0.913$，输出 SNR 从 $+10\ \mathrm{dB}$ 骤降至 $\frac{10}{221}\approx -13.44\ \mathrm{dB}$。
    - **对角加载（$\varepsilon=10,\ a=21$）**：$\vec w_{10}=\frac{1}{42}[21-10\mathrm{j},\ -10+21\mathrm{j}]^\top$，真实目标功率增益回升 $+15.21\ \mathrm{dB}$ 至 $\frac{121}{882}\approx -8.63\ \mathrm{dB}$，$\|\vec w_{10}\|_2^2=\frac{541}{882}\approx 0.613$，输出 SNR 回升 $+16.94\ \mathrm{dB}$ 至 $\frac{1210}{541}\approx +3.50\ \mathrm{dB}$。随 $\varepsilon\to\infty$，权重平滑退化为失配 DSB $\vec a_{\mathrm{est}}/2$，输出 SNR 趋近 $+10\ \mathrm{dB}$。高信噪比下直接对含目标的 $\mathbf R_{xx}$ 求逆而不加对角加载，轻微失配即可诱发严重目标自相消（详见 §5.4 与 [E05-08](05_beamforming.md#e05-08)）。

8. 图 15 对应的 `fig_wng_di()` 展示了六麦均匀圆阵在**对角加载后**的 WNG 与 DI 曲线，未画出未加载原始解与相干矩阵条件数。请保持六麦圆阵拓扑，将半径从 4 cm 分别改为 2 cm 和 8 cm，在同一频率网格上补算弥散噪声相干矩阵 $\mathbf{\Gamma}$ 的二范数条件数，并在矩阵可逆的频点补画未加载超指向解，记录加载量、奇异频点及对应 WNG/DI（奇异时直接记录不可逆，不要用伪逆冒充原解）。

    **解释重点**：记波数 $\kappa=2\pi f/c$，阵元间距 $d$。低频段 $\kappa d\ll 1$ 时各阵元声场几乎同相，$\mathbf{\Gamma}$ 趋近全 1 秩一奇异阵，条件数急剧恶化；未加载超指向解为挤出指向性被迫赋予巨大正负相消权重，导致 WNG 跌入负分贝深谷并剧烈放大底噪与标定误差。拉大孔径虽改善低频条件数，却提前了高频空间混叠起点，需在工作频带两端统筹权衡。

<a name="sec-17-6-3"></a>

#### 17.6.3 增强、分离与追踪：第 6～9 章的题 9～13

**第 6 章（AEC）**

9. 手算（PBFDAF 两分区重叠保存：受约束与无约束循环梯度混叠对比，对应 §6.2.1～§6.2.2 与图 34）：为与 FFT 点数 $N_{\mathrm{FFT}}$ 明确区分，本题将 §6.2.1 中的单分区块长 $N$ 记为 $B$（即 $B\leftrightarrow N$、$N_{\mathrm{FFT}}=2B$）。设块长 $B=2$、$N_{\mathrm{FFT}}=2B=4$、分区数 $P=2$（总抽头 $L=4$）。真实回声路径 $h=[1,0,0,0]$，远端单讲参考 $x=[1,1,0,0]$（两块新输入 $b_0=[1,1]$、$b_1=[0,0]$，负时刻历史 $b_{-1}=[0,0]$），纯回声 $d_0=[1,1]$、$d_1=[0,0]$。权重初值为零，按式(6-7)未归一化块梯度更新 $\Delta W_{p,m}=\mu E_m\odot X_{m-p}^*$（$\mu=0.5$，$E_m=\operatorname{FFT}_4([0,0,e_m])$）。逐块手算 $m=0,1$ 两块下**受约束 PBFDAF**（将后 $B=2$ 个抽头置零再变回频域）与**无约束 PBFDAF** 的时域权重、预测输出 $\hat y_1$ 与块误差能量 $\|e_1\|_2^2$。

    **参考答案**：

    - **第 $m=0$ 块（暴露循环梯度泄漏）**：重叠输入窗 $u_0=[0,0,1,1]$，四点正变换 $X_0=[2,-1+\mathrm{j},0,-1-\mathrm{j}]$，$X_{-1}=\vec 0$。初始预测 $\hat y_0=[0,0]$，误差 $e_0=[1,1]$，$E_0=\operatorname{FFT}_4([0,0,1,1])=X_0$。候选增量 $\Delta W_{0,0}=0.5\,E_0\odot X_0^*=[2,1,0,1]$，逆变换得候选抽头 $\tilde w_{0,1}=[1,0.5,0,0.5]$（第 $p=1$ 分区保持全零）。可见循环相关把混叠权重 **$0.5$** 漏进了非法抽头 $r=3$：
        - **受约束 PBFDAF** 将 $r=2,3$ 置零，得 $w_{0,1}^{\mathrm{con}}=[1,0.5,0,0]$、$w_{1,1}^{\mathrm{con}}=[0,0,0,0]$；
        - **无约束 PBFDAF** 保留全部四点，得 $w_{0,1}^{\mathrm{unc}}=[1,0.5,0,0.5]$、$w_{1,1}^{\mathrm{unc}}=[0,0,0,0]$。
    - **第 $m=1$ 块（非法抽头污染有效输出）**：重叠窗 $u_1=[1,1,0,0]$，正变换 $X_1=[2,1-\mathrm{j},0,1+\mathrm{j}]$，真值 $d_1=[0,0]$，且 $W_{1,1}=\vec 0$：
        - **受约束 PBFDAF**：循环卷积 $q_1^{\mathrm{con}}=\operatorname{IFFT}_4(W_{0,1}^{\mathrm{con}}\odot X_1)=[1,1.5,0.5,0]$，丢弃前两点得 $\hat y_1^{\mathrm{con}}=[0.5,0]$，与精确线性卷积严丝合缝，误差 $e_1^{\mathrm{con}}=[-0.5,0]$（能量 $0.25$）。用 $E_1^{\mathrm{con}}=[-0.5,0.5,-0.5,0.5]$ 更新并投影清零后，得 $w_{0,2}^{\mathrm{con}}=[1,0.25,0,0]$ 与 $w_{1,2}^{\mathrm{con}}=[-0.25,0,0,0]$，彻底剥离了循环泄漏。
        - **无约束 PBFDAF**：非法抽头 $w_{0,1}^{\mathrm{unc}}[3]=0.5$ 把 $u_1[0]=1$ 循环卷回至 $r=3$，使 $q_1^{\mathrm{unc}}=[1.5,1.5,0.5,0.5]$，有效输出变为 $\hat y_1^{\mathrm{unc}}=[0.5,0.5]$——在 $n=3$ 凭空制造出 $0.5$ 伪回声，块误差能量翻倍至 $0.50$；随后无约束更新把泄漏扩散至两分区：$w_{0,2}^{\mathrm{unc}}=[1,0.25,-0.5,0.25]$、$w_{1,2}^{\mathrm{unc}}=[-0.5,-0.25,0,-0.25]$。

    PBFDAF 频域逐点相乘对应时域循环互相关；只有坚持预测端丢弃前 $B$ 点、更新端将后 $B$ 点非法抽头清零（图 34 两处裁剪缺一不可），才能保持线性卷积等价性与稳定收敛。

10. 论述题：为什么大多数带动态声源追踪的多麦前端都把多通道独立 AEC 放在自适应波束形成之前（AEC-first），而不是波束形成之后（BF-first）？工程上是否存在例外场景？

    **思路提示**：若自适应波束权重 $\vec{w}(t)$ 随说话人走动或噪声场实时变化，置于波束后端的单路 AEC 所面对的等效回声路径 $h_{\mathrm{eff}}(t)=\vec{w}^H(t)\vec{h}(t)$ 会变成快速跳变的时变系统，导致自适应滤波器频繁失锁。反之，若系统采用权重固定的静态波束阵列，或专门构建联合空间—回声状态空间模型，BF-first 在低算力硬件上依然可行，只是路径跳变补偿与双讲检测需重新设计。

**第 7 章（去混响）**

11. 借助 `fig_wpe` 的合成模型做参数敏感性实验：将 **RIR 指数包络的名义衰减参数**从 0.6 s 分别改为 0.3 s 和 1.0 s，再将保护延迟 `prediction_delay` 从 6 改为 1，其余保持 `prediction_order=10`、`iters=3`。原脚本生成的 RIR 仅截断保留 0.8 s，卷积后的波形又裁剪为 1.4 s，因此名义 1.0 s 的长尾会受到明显双侧截断（该参数并非重新测得的 $T_{60}$）。逐组记录尾长参数、裁剪区间、种子、输入输出 DRR、静音段残余能量占比与有声段谱失真，仅就该有限截断模型分析规律。

    **提示**：仓库 `wpe_past_frames` 接口要求 `delay>=1`，传入 `delay=0` 会触发参数异常。在 8 ms 帧移下，`delay=6` 从 48 ms 前的历史帧起算晚期混响预测，而 `delay=1` 从 8 ms 前就开始消除相关性，极易把直达声拖尾与有益早期反射一并削弱。

**第 8 章（语音分离）**

12. 手算与系统设计题：

    1. 某双输出语音分离网络对两条参考干净语音计算出的逐对损失矩阵为 $\begin{bmatrix}1.2&0.3\\0.4&1.5\end{bmatrix}$，求置换不变训练（PIT）选出的最优输出—参考对应关系及最小总损失。
    2. 在某一频点观测到两帧双通道快拍 $\vec{x}_1=[1,1]^\top$ 与 $\vec{x}_2=[1,-1]^\top$，已知目标时频掩码序列 $\gamma=[0.75,0.25]$，求归一化掩码加权的目标空间协方差矩阵与互补掩码空间协方差矩阵。
    3. 若将该短片段分离模型部署到长达数十分钟的连续多人会议转写场景，系统层面至少还需补齐哪三类工程机制？

    **参考答案**：

    1. 恒等排列总损失为 $1.2+1.5=2.7$；交叉排列（输出 1 配参考 2、输出 2 配参考 1）总损失为 $0.3+0.4=0.7$，故 PIT 选中交叉排列，最小损失和为 $0.7$。
    2. 目标掩码之和与互补掩码 $1-\gamma=[0.25,0.75]$ 之和均为 $1$。代入加权外积得目标协方差 $\mathbf R_{\mathrm{tar}}=0.75\vec x_1\vec x_1^H+0.25\vec x_2\vec x_2^H=\begin{bmatrix}1&0.5\\0.5&1\end{bmatrix}$，互补协方差 $\mathbf R_{\mathrm{int}}=0.25\vec x_1\vec x_1^H+0.75\vec x_2\vec x_2^H=\begin{bmatrix}1&-0.5\\-0.5&1\end{bmatrix}$。在多说话人叠加环境噪声场景下，互补掩码聚合的是“除当前目标外的一切干扰与背景”，不能简称为纯环境底噪。
    3. 迈向连续长会议录音时，至少需要补齐三类机制：① 滑动分块窗长、步长与双侧上下文缓冲；② 相邻重叠块间的输出流排列对齐、极性校正与平滑拼接（CSS）；③ 面向可变说话人数的输出槽动态回收与全局说话人身份聚类。

**第 9 章（追踪）**

13. 打开 `fig_tracking`，按下列对照方案考察大观测噪声下的粒子滤波行为：

    - **当前出版基线**：$N=200$ 个粒子、观测噪声标准差 $7^\circ$、“高斯真目标 + 均匀杂波”混合似然（杂波权重 $0.1$）、第 48～57 帧连续缺测、$0^\circ$～$120^\circ$ 有界扇区镜面反射边界，以及 $N_{\mathrm{eff}}<N/2$ 时触发系统重采样；
    - **待改实验变量**：将合成量测生成器的噪声标准差与滤波器参数 `particle_filter_doa(..., observation_std=...)` **同步**从 $7^\circ$ 调大至 $20^\circ$，依次在 $N=200,500,1000$ 下运行；
    - **受控不变量**：杂波权重、缺测区间、反射边界与 $N/2$ 重采样门限均与基线一致；
    - **记录指标**：全段 RMSE、重采样前 `n_eff` 最小值与中位数、触发重采样总帧数、触碰反射边界粒子占比 `reflection_fraction` 最大值/中位数及 $\ge 5\%$ 帧数，并单独统计第 48～57 帧缺测区间 RMSE。

    **提示**：原图 21(b) 绘制的是更新后、重采样前的 `n_eff` 曲线，主图用橙色竖线标重采样帧、紫色叉号标反射占比 $\ge 5\%$ 的帧。注意把合成观测端与滤波器端标准差同步改为 $20^\circ$（只改一端就成了方差失配实验），在同一条观测序列与独立随机流下评估增大 $N$ 能否降低估计方差。

<a name="sec-17-6-4"></a>

#### 17.6.4 工程预算与方案选型：题 14～15

**第 10 章（工程实现）**

14. 思考题：某 6 麦智能音箱立项指标规定“用户说完唤醒词尾音到设备发出提示音的端到端响应延迟 < 300 ms”。请对照 §10.1 的延迟拆解账本与关键路径公式分配各环节毫秒预算，并指出三处最值得优先压缩的瓶颈。

    **提示**：按信号流逐段列清算法前瞻、采集与帧移块缓冲、最坏帧计算耗时、线程调度排队以及唤醒词确认/播报启动延迟。把 STFT 窗长从 32 ms 缩到 16 ms 只省去了凑齐单帧的部分等待，不会让整条 300 ms 链路减半；流式 WPE 与两级唤醒仲裁须以目标芯片实测关键路径为准。

    动手核验：运行 `.venv/bin/python -m codes.chapters.ch10.examples.ch10_engineering_baselines`，把串行调度模拟器中两个原本耗时 18 ms 的突发重负载帧逐步调大，观察并记录超期次数（`deadline_misses`）、待处理队列水位峰值（`queue_high_water`）与缓冲溢出丢帧数。该单线程确定性记账脚本用于厘清排队因果，不能替代上板压测。

**第 11 章（选型）**

15. 思考题：针对“乘用车四音区分布式 4 麦 + 怠速与高速强低频发动机/胎噪 + 免唤醒词全双工连续对话”场景撰写一份前端技术选型方案，分别论证阵列几何布局、音区定位、空间波束与多路回声消除的取舍依据。

    **提示**：用 [§11.1 的六个问题](11_selection-guide.md#sec-11-1)补齐约束。先核对跨车厢模块的采样率偏移，再用白噪声增益和实测振动噪声评估低频波束。多声道 AEC 的数字参考取在混音、均衡和已知数字限幅之后、DAC 或模拟功放之前。若增加功放端电压或电流反馈，应单独标定它的延迟和增益，仍要实测扬声器失真。最后确定常开与按需处理的功耗分配（[§10.4](10_engineering-practice.md#sec-10-4)、[§11.4](11_selection-guide.md#sec-11-4)）。

此外，四篇扩展专题各自配有完整的确定性数值与合成音频练习集：[扩展专题Ⅰ](12_acoustic-imaging.md#sec-12-13)（`E12-01`～`E12-18`）、[扩展专题Ⅱ](13_distributed-enhancement.md#sec-13-16)（`E13-01`～`E13-21`）、[扩展专题Ⅲ](14_spatial-wearable-arrays.md#sec-14-11)（`E14-01`～`E14-16`）与[扩展专题Ⅳ](15_target-extraction-diarization.md#sec-15-9)（`E15-01`～`E15-15`），入口模块依次为 `codes.chapters.ch12`～`ch15` 下的 `chapter12_exercises`～`chapter15_exercises`。

<a name="sec-17-6-5"></a>

#### 17.6.5 房间仿真：第 16 题的输入、测量和结果

16. **确定性房间仿真：声源距离、直达混响能量比（DRR）与定位误差对照**。借助锁定版本的 `pyroomacoustics==0.10.0` 生成目标混响时间 $T_{60}=0.6$ s 的矩形房间冲激响应（RIR），再调用本书的 SRP-PHAT 教学核估计单声源方位角。动手前可在仓库主环境执行两条只读命令：

    - `.venv/bin/python -m codes.chapters.appendix_b.examples.room_srp_exercise --check`：仅校验预设房间几何与赛宾配置，输出 `geometry_checked_only`，无需安装 `pyroomacoustics`；
    - `.venv/bin/python -m codes.chapters.appendix_b.examples.check_room_assets`：只读核验 `room_audio/` 下全部 21 个已归档资产（18 份 WAV、清单、结果报告与结果图）的成员完整性、格式与 SHA256 摘要。

**第 16 题：几何输入与镜像声学模型**

仿真空间设定为长 $12$ m、宽 $10$ m、高 $6$ m 的长方体封闭房间。阵列中心置于 $(6,5,3)$ m，四只全向麦克风位于 $z=3$ m 平面内，相对中心偏移为 $(\pm0.03,\pm0.03)$ m（边长 $6$ cm 正方形阵）。声速 $c=343$ m/s，采样率 $f_s=16$ kHz；水平方位角以 $+y$ 为 $0^\circ$，顺时针偏向 $+x$ 为正。

六个测试声源均与阵列等高（$z=3$ m）：前四个为对称固定点，在距离 $1$ m 与 $2.5$ m 处各取方位 $-30^\circ$ 和 $+30^\circ$；后两个由固定种子 `20260924` 的确定性伪随机数流在距离 1～2.5 m、方位 $-60^\circ$～$+60^\circ$ 内均匀抽取。每个位置使用独立固定种子的 1 s 零均值白高斯噪声作干声激励，不叠底噪；六个点同处一个均匀吸声合成房间内，不等同于六间真实物理房间的独立抽样。

墙面吸声系数遵循 `pyroomacoustics` 0.10.0 的 `inverse_sabine` 公式：房间体积 $V=12\times10\times6=720\ \mathrm{m^3}$，六面总表面积 $S=2(12\cdot10+12\cdot6+10\cdot6)=504\ \mathrm{m^2}$，代入 $c=343\ \mathrm{m/s}$ 与目标 $T_{60}=0.6\ \mathrm{s}$，反解出统一能量吸收系数 $\alpha$：

$$
\alpha=\frac{24\ln(10)V}{cST_{60}}
=\frac{24\ln(10)\cdot720}{343\cdot504\cdot0.6}
\approx0.38360.\tag{17-1}
$$

最大反射阶数按镜像覆盖半径准则确定：对长宽高两两计算面内尺度 $ab/\sqrt{a^2+b^2}$ 并取最小值——在几何上，直角边为 $a,b$ 的直角三角形面积既等于 $\frac{1}{2}ab$ 又等于 $\frac{1}{2}\sqrt{a^2+b^2}\,h$，因此 $h=ab/\sqrt{a^2+b^2}$ 正好是斜边上的高，代表镜像网格沿对角线方向每增一阶推进的最短垂直步长。本房间最小项来自 $10$ m 与 $6$ m 两边，即 $60/\sqrt{136}\approx5.145$ m。将未舍入精确值代入上取整公式（临界整数附近不要提前截断中间小数），得到镜像阶数 $\lceil343\cdot0.6/(60/\sqrt{136})-1\rceil=40$。

仿真关闭随机微扰、混合射线追踪与空气吸收，实际阶数写入结果报告。需要留意，式(17-1)的 $\alpha$ 与“$0.6$ s”仅是镜像法输入参数，实际合成 RIR 的衰减快慢仍须从输出波形重新测量（锁定版本信息见[外部源码锁定清单](../codes/chapters/ch00/SOURCES.lock.json)）。

**第 16 题：运行指令与三项物理指标口径**

若需亲自重跑房间仿真，可在独立虚拟环境中安装 `pyroomacoustics==0.10.0` 与 `matplotlib`，并在仓库根目录运行 `python -m codes.chapters.appendix_b.examples.room_srp_exercise --run --plot /tmp/room_srp_exercise.png`。`--run` 向标准输出打印六个源位的完整 JSON 指标，绘图选项将四麦 DRR 中位数、$T_{20}$ 法混响时间中位数与 SRP-PHAT 方位绝对误差绘成三栏对照图。

定位评估的数据截取口径尤为关键：脚本将 1 s 干声与四麦完整 RIR 线性卷积后，**仅截取每通道开头的 $[0,16000)$ 采样点**送入 SRP-PHAT（与整段 WAV 扫描的差异见 [E17-08](#e17-08)）。STFT 采用 512 点周期 Hann 窗、128 点帧移与 `center=True`，提取 300～2000 Hz 频带并在 $-80^\circ$～$+80^\circ$ 按 $1^\circ$ 步长做一维远场扫描。正方形四麦阵最大对角孔径 $0.06\sqrt{2}\approx0.0849$ m 小于 $2$ kHz 半波长 $0.08575$ m，排除了分析频带内的空间混叠。

为消除分数延迟与高通滤波边界偏差，脚本在相同几何、长度与默认 10 Hz 零相位高通下生成两条序列：墙面吸收率为 $\alpha$ 的完整响应 $h_{\mathrm{full}}[n]$，以及保持 40 阶框架但吸收率设为 $1$ 的纯直达响应 $h_{\mathrm{direct}}[n]$。两者相减剥离纯反射响应 $h_{\mathrm{reverb}}[n]$，分别累加平方能量 $E_{\mathrm{direct}}=\sum_n h_{\mathrm{direct}}[n]^2$ 与 $E_{\mathrm{reverb}}=\sum_n h_{\mathrm{reverb}}[n]^2$，即可定义单麦 DRR：

$$\begin{aligned}
\mathrm{DRR}&=10\log_{10}\!\left(
\frac{E_{\mathrm{direct}}}{E_{\mathrm{reverb}}}\right).
\end{aligned}\tag{17-2}$$

当直达声与反射声能量相等时 $\mathrm{DRR}=0$ dB，反射越微弱则 DRR 正值越大。之所以不直接用零阶极短序列后补零去减完整序列，是因为不同序列长度经 `pyroomacoustics` 内置零相位高通滤波时会产生不一致的边界振铃（锁定版源码细节记于[外部源码锁定清单](../codes/chapters/ch00/SOURCES.lock.json)）。汇总四麦指标时，先按式(17-2)算每麦 dB 值再取中位数，不要与“合并四麦能量再取对数”混用（见 [E17-04](#e17-04)）。

**混响时间 $T_{20}$ 外推口径**。对每只麦克风的完整 RIR 计算 Schroeder 倒向能量积分曲线（$t=0$ 归一为 $0$ dB），截取首次跌破 $-5$ dB 至 $-25$ dB 衰减段作线性最小二乘拟合。记斜率 $\beta<0$（dB/s），按该斜率下降 $60$ dB 所需的外推混响时间为 $-60/\beta$；其中“20”指拟合衰减区间，$-20/\beta$ 仅是下降 $20$ dB 的历时（截断与底噪边界见 [E17-12](#e17-12)）。

以“固定近左”（距离 $1$ m、方位 $-30^\circ$）第 1 号麦为例验算：直达能量 $E_{\mathrm{direct}}\approx0.96774$、反射能量 $E_{\mathrm{reverb}}\approx0.24448$，式(17-2)给出单麦 $\mathrm{DRR}\approx5.975$ dB，四麦中位数 $5.755\ \mathrm{dB}$；同通道在 $-5$～$-25$ dB 区间斜率 $\beta\approx-109.682$ dB/s，外推混响时间 $-60/(-109.682)\approx0.547$ s（正文展示代表性有效数字）。

**第 16 题：六个位置的汇总结果与图形导读**

基线数据在锁定隔离环境（`pyroomacoustics==0.10.0`、40 阶镜像、固定 RIR 构建线程数为 2）下生成并归档；固定线程数用于避免 `float32` 累加顺序随线程分块漂移。[机器可读结果报告](../codes/chapters/appendix_b/room_audio/RESULTS.json)记录了环境参数与源码摘要。

下表汇报六个源位的汇总指标：$T_{20}$ 法外推混响时间与 DRR 均取四麦中位数，保留三位小数，六个源位 SRP 输出依次为 $[-29,29,-32,32,-40,3]^\circ$，复算差值请读取 JSON 双精度原值：

| 声源位置 | 距离 (m) | 真方位 (°) | $T_{20}$ 法混响时间 (s) | DRR (dB) | SRP 方位 (°) | 绝对误差 (°) |
|---|---:|---:|---:|---:|---:|---:|
| 固定近左 | 1.000 | −30.000 | 0.546 | 5.755 | −29 | 1.000 |
| 固定近右 | 1.000 | +30.000 | 0.546 | 5.755 | +29 | 1.000 |
| 固定远左 | 2.500 | −30.000 | 0.553 | −2.113 | −32 | 2.000 |
| 固定远右 | 2.500 | +30.000 | 0.553 | −2.113 | +32 | 2.000 |
| 种子位置 1 | 1.099 | −41.244 | 0.555 | 4.866 | −40 | 1.244 |
| 种子位置 2 | 1.973 | +2.396 | 0.563 | −0.003 | +3 | 0.604 |

![本题六个声源位置的房间仿真 2×2 综合结果图：俯视几何布局、四麦 DRR 中位数、T20 外推混响时间与前 1 秒 SRP-PHAT 方位绝对误差](../codes/chapters/appendix_b/room_audio/ROOM_RESULTS.png)

该图与锁定版本的 `pyroomacoustics 0.10.0` 房间音频资产共同归档，采用 $2\times 2$ 四栏排版并以可读编号 `1 Near L`～`6 Seed 2` 依次对应上表六个源位，各栏中英标注对照如下：

| 面板位置 | 图面英文标题 | 中文含义与读图重点 |
|---|---|---|
| 左上 `(a)` | `Top-Down Sound-Field Geometry (1:1 Scale)` | $12\times 10\ \mathrm{m}$ 房间（$z=3.0\ \mathrm{m}$）等比例俯视图，中心为 4 麦正方形阵，标注 $r=1.0/2.5\ \mathrm{m}$ 距离弧与 1～6 号声源 |
| 右上 `(b)` | `Direct-to-Reverberant Ratio (with 4-Mic Range)` | 四麦 DRR 中位数与极差误差棒；标注出 6 号源（$1.97\ \mathrm{m}$）处 $\mathrm{DRR}\approx -0.003\ \mathrm{dB}$，接近直达与混响能量相等的临界点 |
| 左下 `(c)` | `Measured T20 Decay vs 0.6 s Sabine Input` | 四麦实测 $T_{20}$ 外推混响时间（$0.546$～$0.563\ \mathrm{s}$）全部低于红色虚线标出的 $0.6\ \mathrm{s}$ 赛宾建模输入 |
| 右下 `(d)` | `First-1 s SRP-PHAT DOA Error (1° Grid)` | $1^\circ$ 扫描网格下的前 1 s 方位绝对误差；特别标出 6 号源虽在 $1.97\ \mathrm{m}$ 远端，因贴近正横且取整偏置小，误差反仅 $0.60^\circ$ |

**第 16 题：镜像阶数收敛性抽检、配套音频与结论边界**

默认脚本对“固定近左”补算了 32 阶镜像并与 40 阶对照：四麦 $T_{20}$ 法混响时间中位数相差约 $2.08\times10^{-6}$ s，DRR 中位数相差约 $7.55\times10^{-7}$ dB，远低于预设的 $0.02$ s 与 $0.5$ dB 容差。若需全面核查 48 阶下六个源位的细部变化，可在隔离环境附加 `--max-order 48` 重跑并比对 `RESULTS.json`。

配套 18 份 PCM16 WAV（每位置含单声道干声源、四麦完整房间输出与四麦纯直达输出）归档于 `codes/chapters/appendix_b/room_audio/`，公共增益与 SHA256 记录于[房间音频清单](../codes/chapters/appendix_b/room_audio/MANIFEST.json)，逐组试听入口见[练习与音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md#201-六位置镜像源房间仿真与-srp-phat独立清单-18-wav关联-e17-03e17-08综合题-16)第 20.1 节。全部文件共用单一导出增益，保留实际传播时延和相对电平。六份干声各为 $1$ s，十二份四麦输出保留完整线性卷积长度。复算上表的 SRP 方位时，取完整房间输出每通道索引满足 $0\le n<16000$ 的采样点（$1$ s）。试听白噪声前请调低音量。

解读上表结论时不宜过度外推：在 $\pm30^\circ$ 对称方向上，距离从 $1$ m 拉远至 $2.5$ m 时 DRR 下降、误差由 $1^\circ$ 升至 $2^\circ$，但这同时改变了墙面反射几何与独立随机噪声样本，既不能单独归因于距离单因素，也未纳入通道失配、环境加性噪声与三维俯仰角。

<a name="sec-17-6-6"></a>

#### 17.6.6 公开系统复核：题 17

17. **（研究拓展）**精读一篇 CHiME-8 远场多说话人识别参赛系统技术报告（可从 §17.3 文献入口选取），按作者实际部署的数据流绘制完整前端框图，并与第 10 章图 22（前端参考总链路；分离支路见第 8 章图 37）做模块化对照。

    绘制时逐一核实声源定位、说话人分割、GSS/统计波束、单路后滤波与预训练 ASR 后端是否存在及先后次序（不要预设高分系统采用同一模板），并指出其跨阵列泛化能力主要源于多几何训练语料，还是依赖后端解析空间聚类模块。

以下进入本节**第二部分（定量核验与反例练习 `E17-01`～`E17-13`）**：`E17-01` 与 `E17-02` 剖析音频归一化与分数延迟失真，`E17-03`～`E17-06`、`E17-08`、`E17-10`～`E17-12` 核验房间声学与混响指标边界，`E17-07`、`E17-09`、`E17-13` 聚焦复现证据分级、TAC 对称性与全链路排障；`E17-03`～`E17-13` 由 `.venv/bin/python -m codes.chapters.appendix_b.appendix_b_experiments` 一键复核。

<a name="sec-17-6-7"></a>

#### 17.6.7 补充计算：试听归一化

<a id="e17-01"></a>

**E17-01：试听峰值归一化会掩盖什么物理量？** 本题与[第 1 章 E01-02](01_problem-definition.md#e01-02) 互为呼应：`E01-02` 说明同步等比缩放不改变信噪比，本题则从 WAV 导出视角检验逐文件峰值归一化如何抹除物理衰减。设两段四点手算序列 $a=[0,0.4,-0.4,0]$ 与 $b=[0,0.2,-0.2,0]$，求两者相对电平差，并对比“共同乘固定增益 $2$”与“各自除以自身绝对峰值”两种导出方式的差异。

**参考答案**：序列 $b$ 的幅度恰为 $a$ 的一半，故 $b$ 比 $a$ 低 $20\log_{10}2\approx6.0206$ dB。若共同乘固定常数 $2$，输出峰值分别为 $0.8$ 与 $0.4$，原有的 $6.0206$ dB 衰减关系完好保留；反之，若各自除以自身峰值独立归一化，两者都变成 $[0,1,-1,0]$，差值归零，真实的幅度衰减被人为抹平。

运行 `.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_engineering` 中的 `E17-01` 即可复核（素材见[练习与音频实验手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)）。评测 AEC 残余电平或 AGC 稳态行为时，不要对处理前后音频各自峰值归一化后再断言音量未变；若主观听测需拉齐响度比较音色，应保留原始未归一化评分文件，另存一套听测副本。

![图30 相关噪声、极性错误和病态求逆的合成音频反例](../figures/fig30_audio_counterexamples.png)

图 30 基于 16 kHz、PCM16 合成对照文件（组内共用导出增益，种子 `20260923`，总长 2 s），13 份素材见[音频实验手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)第 6.1、8.1 与 19.1 节，**从上到下**展示三类典型退化：

- **子图 (a) 噪声相关性对平均降噪的制约**：两通道目标已时延对齐，噪声标准差均为 $0.07$。两路噪声独立时，双麦等权平均使输出噪声 RMS 按预期下降；两路混入同一条完全相关复制噪声时，平均操作毫无抑制作用。
- **子图 (b) 麦克风极性接反引发的目标相消**：两路目标增益为 $+1$ 与 $-0.9$（截取 500～510 ms 展示）。未修正反相直接相加平均，目标幅度被相消至 $0.05$ 倍；修正极性后再平均，幅度恢复至 $0.95$ 倍。
- **子图 (c) 病态混合矩阵直接求逆的噪声放大**：对比条件数分别为 $3$ 与 $199$ 的两个已知混合矩阵，在相同底噪标准差 $0.003$ 下直接求逆并与参考源逐样本相减统计误差 RMS，可见病态矩阵求逆将微弱底噪急剧放大（柱高对应单次固定种子实现值，三个子图物理设定各异，不可跨图横向排名）。

<a name="sec-17-6-8"></a>

#### 17.6.8 分数延迟：时延对了，幅度为何仍会变

<a id="e17-02"></a>

**E17-02：连续两次半采样线性插值能否代替一次整采样纯延迟？** 本题与[第 2 章 E02-20](02_basics-signal-model.md#e02-20) 互补：`E02-20` 剖析单次半采样插值对波束与零陷的影响，本题进一步推导级联两次半采样延迟的频响并核验 PCM16 读回。在 $f_s=16$ kHz 下，输入由等幅（$0.18$）的 $500$ Hz 与 $6000$ Hz 正弦叠加而成。试用两点线性插值分别实现“一次半采样延迟”与“级联两次半采样延迟”，计算两频点的输出幅度比与分贝衰减，判断级联两次半采样插值能否等价于理想整一采样纯延迟。

**参考答案**：

**第一步：建立离散线性插值滤波器的频率响应**。设目标小数延迟为 $\alpha\in[0,1]$ 个采样周期，两点因果线性插值取当前样本与上一时刻样本的凸组合：$y[n]=(1-\alpha)x[n]+\alpha x[n-1]$。例如 $\alpha=0.5$ 时，相邻样本 $0.2$ 与 $0.6$ 的输出为中点 $0.4$，相当于拿直线近似弯曲的带限波形，经典分析见 J. O. Smith III [Linear Interpolation 图 4.1～4.2](https://ccrma.stanford.edu/~jos/pasp/Fractional_Delay_Filtering_Linear.html)。

将复指数 $x[n]=e^{\mathrm{j}\Omega_{\mathrm{d}} n}$（数字角频率 $\Omega_{\mathrm{d}}=2\pi f/f_s$）代入差分方程，有 $y[n]=(1-\alpha)e^{\mathrm{j}\Omega_{\mathrm{d}} n}+\alpha e^{\mathrm{j}\Omega_{\mathrm{d}}(n-1)}$，提取公因子 $e^{\mathrm{j}\Omega_{\mathrm{d}} n}$ 得到离散时间频率响应：

$$\begin{aligned}
H_\alpha(e^{\mathrm{j}\Omega_{\mathrm{d}}})
&=(1-\alpha)+\alpha e^{-\mathrm{j}\Omega_{\mathrm{d}}},\\
y[n]&=H_\alpha(e^{\mathrm{j}\Omega_{\mathrm{d}}})e^{\mathrm{j}\Omega_{\mathrm{d}} n}.
\end{aligned}\tag{17-3}$$

将 $H_\alpha(e^{\mathrm{j}\Omega_{\mathrm{d}}})$ 乘以其复共轭，得 $(1-\alpha)^2+\alpha^2+2\alpha(1-\alpha)\cos\Omega_{\mathrm{d}}$；利用 $\cos\Omega_{\mathrm{d}}=1-2\sin^2(\Omega_{\mathrm{d}}/2)$ 化简，得到功率增益：

$$
\lvert H_\alpha(e^{\mathrm{j}\Omega_{\mathrm{d}}})\rvert^2
=1-4\alpha(1-\alpha)\sin^2(\Omega_{\mathrm{d}}/2).\tag{17-4}
$$

式(17-4)表明：仅在整数延迟端点 $\alpha\in\{0,1\}$ 或直流 $\Omega_{\mathrm{d}}=0$ 处幅度平方恒为 $1$；只要 $0<\alpha<1$ 且频率非零，就有 $\lvert H_\alpha(e^{\mathrm{j}\Omega_{\mathrm{d}}})\rvert^2<1$，即线性插值天然带有随频率加剧的低通滚降（这是离散二抽头滤波器的精确频响，不要套用连续三角核的 $\mathrm{sinc}^2$ 公式）。

**一般非对称分数延迟还会同时引入相位（群延迟）偏差**。取 $\alpha=1/4$、$f=f_s/4$（$\Omega_{\mathrm{d}}=\pi/2$）代入式(17-3)：$H_{1/4}(e^{\mathrm{j}\pi/2})=(3-\mathrm{j})/4$，模长 $\sqrt{10}/4\approx0.7906$，相移 $-\arctan(1/3)\approx-0.3218$ rad，偏离理想目标相移 $-\pi/8\approx-0.3927$ rad。下文半采样点 $\alpha=1/2$ 相位无偏差纯属系数 $[1/2,1/2]$ 对称的特例，不能推广到一般小数延迟。

**第二步：聚焦半采样延迟 $\alpha=1/2$ 与两次级联**。令 $\alpha=1/2$ 代入式(17-3)，提取半采样相移 $e^{-\mathrm{j}\Omega_{\mathrm{d}}/2}$ 后，首尾相量合并为实余弦；级联两次则将频响平方：

$$\begin{aligned}
H_{1/2}(e^{\mathrm{j}\Omega_{\mathrm{d}}})
&=e^{-\mathrm{j}\Omega_{\mathrm{d}}/2}\cos(\Omega_{\mathrm{d}}/2),\\
H_{1/2}^2(e^{\mathrm{j}\Omega_{\mathrm{d}}})
&=e^{-\mathrm{j}\Omega_{\mathrm{d}}}\cos^2(\Omega_{\mathrm{d}}/2).
\end{aligned}\tag{17-5}$$

在基带 $0\le f<f_s/2$ 内，$\cos(\Omega_{\mathrm{d}}/2)>0$，单次与两次级联的相移分别精确对应 $0.5$ 与 $1$ 个采样延迟。但理想整延迟 $z^{-1}$ 的全频带幅度恒为 $1$，而两次级联的幅度额外乘了 $\cos^2(\Omega_{\mathrm{d}}/2)$（奈奎斯特频率处彻底归零）。代入 $500$ Hz 与 $6000$ Hz 计算幅度比与分贝增益：

| 正弦频率 $f$ | 半角 $\Omega_{\mathrm{d}}/2=\pi f/f_s$ | 单次幅度比 $\cos(\Omega_{\mathrm{d}}/2)$ | 两次级联幅度比 $\cos^2(\Omega_{\mathrm{d}}/2)$ | 单次幅度增益 | 两次级联幅度增益 |
|---|---|---|---|---|---|
| 500 Hz | $\pi/32$ | 0.995185 | 0.990393 | −0.04 dB | −0.08 dB |
| 6000 Hz | $3\pi/8$ | 0.382683 | 0.146447 | −8.34 dB | −16.69 dB |

乘回初幅 $0.18$ 可见：$6000$ Hz 高频经单次插值后仅剩约 $0.068883$，级联两次后萎缩至约 $0.026360$（衰减 $16.69$ dB），不能仅凭 $500$ Hz 处的 $-0.08$ dB 推断高频无损。从时域冲激响应看更直观：$[1/2,1/2]$ 自卷积得到 $[1/4,1/2,1/4]$，中心虽在 $n=1$，波形已不再是理想纯延迟脉冲 $[0,1,0]$。

![图36 线性分数延迟的解析幅度与PCM测量](../figures/fig36_interpolation_error.png)

图 36 将解析推导与 PCM16 实测上下对照：**上栏**子图 (a) 用实线与虚线绘出式(17-5)解析曲线，空心圆与方块为导出 PCM 的单次与两次级联实测幅度比；**下栏**子图 (b) 换算为分贝衰减并以纹理区分单次与两次级联（2 s 双音序列，首尾 20 ms 斜坡，四文件共用导出增益 1）。

**音频读回核验方法与选型启示**。核验[四个插值对照 WAV 文件](../codes/chapters/ch00/research/05_exercises_and_audio.md#52-一采样对齐误差与线性分数延迟失真主清单-8-wav关联-e01-05e02-20e17-02)时，仅截取平稳中段 $[1600,30400)$（$N=28800$ 点，避开初态与淡入淡出）。该窗口恰含 $500$ Hz 的 $900$ 个整数周期与 $6000$ Hz 的 $10800$ 个整数周期，可用单频 DFT 内积 $\frac{2}{N}|\sum_n x[n]e^{-\mathrm{j}2\pi fn/f_s}|$ 提取两频幅度，再除以理想参考幅度。

运行 `.venv/bin/python -m codes.chapters.appendix_b.interpolation_exercise` 可对比解析值与 PCM16 读回值。在时域波束或重采样中选用分数延迟滤波器时，应面向最高工作频率核查幅度滚降、群延迟平坦度与内部历史状态（C++ 实时库 STK `DelayL` 的接口核验与状态清零反例见[工业实现研究手册的 STK DelayL 专题](../codes/chapters/ch00/research/03_industrial_deployment.md#i29stkdelayl)）。

<a id="e17-03"></a>

#### E17-03：六个位置中，距离越远就一定越难定位吗？

**输入与核查口径**。直接读取第 16 题已归档的六行汇总表与[双精度原始报告](../codes/chapters/appendix_b/room_audio/RESULTS.json)（不重跑房间仿真）：先在固定方位 $-30^\circ$ 与 $+30^\circ$ 对比 $1$ m 近点与 $2.5$ m 远点的 DRR 与方位绝对误差，再联合审视两个随机种子源位，考察“距离拉远是否必然导致定位误差单调增大”。

**参考答案**：先看对称固定方向：左右近点 DRR 展示值均为 $5.755$ dB，远点均为 $-2.113$ dB。直接拿三位小数相减得 $-7.868$ dB，而读 JSON 双精度原值先相减再四舍五入，两侧均为 $\Delta\mathrm{DRR}=-7.869$ dB，方位绝对误差由 $1.000^\circ$ 增至 $2.000^\circ$。

需要注意两层耦合：一方面，左右两侧处于同一镜像对称空房间，并非两间独立房间重复验证；另一方面，六个源位各自采用独立种子的白噪声，并未复用同一干声波形，因此这 $1.000^\circ$ 差值同时叠加了波形波动与墙面反射几何变化，不能简单归因为“纯距离因果效应”。

再看随机源位：“种子位置 1”距阵列 $1.099$ m，方位绝对误差为 $1.244^\circ$；更远的“种子位置 2”（$1.973$ m，DRR 约 $0$ dB）误差反倒只有 $0.604^\circ$（真值 $+2.396^\circ$ 更近正横且距网格 $+3^\circ$ 量化偏置更小）。这组反例打破了“误差随距离严格单调递增”的直觉预设；运行[附录 B 逐步实验](../codes/chapters/appendix_b/appendix_b_experiments.py)的 `E17-03` 可复核未舍入差值。

<a id="e17-04"></a>

#### E17-04：四麦 DRR 的中位数能用合并能量代替吗？

构造四麦直达与反射 RIR 能量对 $(E_{\mathrm d},E_{\mathrm r})$ 依次为 $(1,1)$、$(4,1)$、$(1,4)$ 与 $(4,1)$，分别按“逐麦取中位数”与“合并总能量再取比值”计算 DRR；再取短序列 $h_{\mathrm d}=[1,0]$、$h_{\mathrm r}=[0,1/2]$ 与激励 $x=[1,1]$，验证总卷积输出能量为何不等于直达输出能量与反射输出能量之和。

**参考答案**：

**第一步：对比“逐麦取中位数”与“合并总能量再取比值”**。代入式(17-2)逐麦计算：

| 麦克风编号 | 直达能量 $E_{\mathrm d}$ | 反射能量 $E_{\mathrm r}$ | 单麦 DRR（dB） |
|---|---:|---:|---:|
| 1 | 1 | 1 | $0$ |
| 2 | 4 | 1 | $10\log_{10}4\approx6.0206$ |
| 3 | 1 | 4 | $10\log_{10}(1/4)\approx-6.0206$ |
| 4 | 4 | 1 | $10\log_{10}4\approx6.0206$ |

将四个分贝值升序排为 $[-6.0206,\ 0,\ 6.0206,\ 6.0206]$，中间两项均值给出四麦 DRR 中位数 $(0+6.0206)/2\approx3.0103$ dB。若先合并总能量得 $\sum E_{\mathrm d}=10$、$\sum E_{\mathrm r}=7$，再求比值则只有 $10\log_{10}(10/7)\approx1.5490$ dB。前者反映典型单通道信道（抗离群值），后者受高能量阵元主导；第 16 题报表采用“逐麦 DRR 中位数”，复算时不要用合并能量比顶替。

**第二步：区分“脉冲响应能量和”与“卷积输出波形总能量”**。分别做完整线性卷积得直达输出 $y_{\mathrm d}=[1,1,0]$（能量 $2$）与反射输出 $y_{\mathrm r}=[0,1/2,1/2]$（能量 $1/2$），总波形 $y_{\mathrm d}+y_{\mathrm r}=[1,3/2,1/2]$ 的平方和为：

$$
\|y_{\mathrm d}+y_{\mathrm r}\|^2
=\|y_{\mathrm d}\|^2+\|y_{\mathrm r}\|^2
+2\langle y_{\mathrm d},y_{\mathrm r}\rangle
=2+\tfrac12+1=\tfrac72.
$$

多出的交叉内积项 $2\langle y_{\mathrm d},y_{\mathrm r}\rangle=1$ 来自直达与反射在 $n=1$ 处同相叠加，说明一般激励下总输出能量不等于两分量输出能量之和（运行[逐步实验](../codes/chapters/appendix_b/appendix_b_experiments.py) `E17-04` 复核）。

<a id="e17-05"></a>

#### E17-05：一对麦、一个频点如何给 SRP 候选方向打分？

沿用 §4.2 的互谱共轭约定 $X_1(f)X_2^*(f)$ 与时延差定义 $\tau_{12}=t_1-t_2$：设两只全向麦沿 $x$ 轴相距 $d=0.04$ m，声速 $c=343$ m/s，频率 $f=1000$ Hz，远场平面波从真方位 $\theta_{\mathrm{true}}=+30^\circ$ 入射。计算真实相对时延 $\tau_{12}$ 与 PHAT 归一化互谱相位，并核对候选扫描角 $-30^\circ, 0^\circ, +30^\circ$ 的单频实部打分。

**参考答案**：水平角从正横方向 $+y$ 偏向 $+x$（第 2 麦一侧）记为正。真方位 $+30^\circ$ 的平面波先到达第 2 麦、后到达第 1 麦，故 $t_1>t_2$，相对时延 $\tau_{12}=d\sin 30^\circ/c=0.020/343\ \mathrm{s}$（约 $58.3090\ \mu\mathrm{s}$）。

在 $f=1000$ Hz 下，理想无噪 PHAT 归一化互谱的相位为 $-\phi$，其中 $\phi=2\pi f\tau_{12}\approx0.366366$ rad。记候选方向相位 $\psi(\theta)=2\pi fd\sin\theta/c$，单麦对单频实部打分为 $s(\theta)=\cos[\psi(\theta)-\phi]$，代入三个候选角：

| 候选扫描方向 $\theta$ | 候选补偿时延 $\tau(\theta)$ | 补偿后净余相位 | 单频点实部分数 $s(\theta)$ |
|---|---|---|---:|
| $-30^\circ$ | $-\tau_{12}$ | $-2\phi$ | $\cos(2\phi)\approx0.743349$ |
| $0^\circ$ | $0$ | $-\phi$ | $\cos\phi\approx0.933635$ |
| $+30^\circ$ | $+\tau_{12}$ | $0$ | $1$ |

当扫描角命中真方位 $+30^\circ$ 时，补偿相移 $+\phi$ 抵消观测相位 $-\phi$，分数达到上限 $1$（若互换第 1、2 麦编号，观测共轭相位与补偿时延须同步反号）。单频存在周期相位歧义，单基线也无法消解圆锥面歧义，因此第 16 题综合了四麦 6 个麦对与 300～2000 Hz 全频点联合投票（`E17-05` 复核）。

<a id="e17-06"></a>

#### E17-06：房间 WAV 的共同增益和峰时延各说明什么？

只读解析[房间音频清单](../codes/chapters/appendix_b/room_audio/MANIFEST.json)中“固定近左”源位的三份 16 kHz PCM16 文件（单声道 16000 帧干声、四声道 38497 帧完整响应与纯直达响应），分别回答：（1）为何共用同一导出增益，三份文件峰值仍各不相同？（2）源—麦互相关峰的滞后点数能否直接乘声速换算距离？

**参考答案**：

**第一问**：清单记录量化前的双精度最大绝对幅度依次为 $4.11995$、$5.15997$ 与 $4.05164$。为防 18 份文件溢出 $[-1,1)$，导出器统一乘全局常数 $g\approx0.151697$，缩放后三者峰值变为 $0.624984$、$0.782752$ 与 $0.614621$。峰值不同正说明**保留了真实多径叠加与距离衰减比例**，但瞬时峰值比不能替代平方能量比（DRR）。

**第二问**：由清单坐标算得声源到第 1 麦欧氏距离为 $1.011811$ m，自由传播时延为 $1.011811\times16000/343\approx47.198$ 点；然而干声与纯直达 PCM 做互相关，四通道主峰滞后落在 $+87,+89,+85,+86$ 点，比纯声学传播多出约 $40$ 点。

原因在于 `pyroomacoustics` 默认采用 $81$ 抽头对称分数延迟滤波器，引入了 $(81-1)/2=40$ 点固定群延迟。四麦算相对时差时该公共群延迟会抵消，但拿单路绝对滞后 $87$ 点乘 $c/f_s$ 会误算出 $1.865$ m（`E17-06` 复核）。

<a id="e17-07"></a>

#### E17-07：看见开源代码就算复现论文了吗？

在撰写技术调研或实验报告时，给定三档不同深度的核查证据包 A、B、C（见下表），请界定各自允许写出的最高结论口径，并说明为何不能跳过前置阶段。

**参考答案**：证据包 **A** 仅核实论文仓库链接、完整提交哈希与许可证，未在本地拉取；证据包 **B** 在 A 的基础上校验提交、编译通过并用短序列跑通单入口，未跑论文测试集与官方评分器；证据包 **C** 进一步合规取得权重与测试集，对齐预处理、划分与官方评分器并保存基线对照：

| 证据层级 | 锁定作者源码版本与许可 | 本地编译及短序列入口跑通 | 对齐权重、测试集、评分器与基线 | 报告中允许写出的最高结论口径 |
|---|---|---|---|---|
| 证据包 A | 是 | 否 | 否 | 已定位并核实固定版本源码入口；无本地构建或运行证据 |
| 证据包 B | 是 | 是 | 否 | 指定代码入口在所记录软硬件条件下可运行；无论文指标复现证据 |
| 证据包 C | 是 | 是 | 是 | 可定量汇报本次实测与原论文表格的真实偏差；仅当偏差落在预设容差内方可称复现原结论 |

源码可读、单函数跑通与复现论文榜单分属三个独立台阶，且源码许可（如 Apache-2.0）并不自动覆盖模型权重或评测语料的商用授权（`E17-07` 复核）。

<a id="e17-08"></a>

#### E17-08：前 1 秒与整段 PCM 作 SRP，为何不是同一结果？

针对第 16 题已归档的六份四通道完整房间输出 `*_full.wav`，在相同 STFT（512 点周期 Hann 窗、128 点帧移、`center=True`）与 300～2000 Hz 频带下，分别用接收时轴的前 $16000$ 点（前 1 s）和整段 WAV 执行 SRP-PHAT 定位，分析为何五个位置的峰值方位发生系统性偏移。

**参考答案**：先核验[房间音频清单](../codes/chapters/appendix_b/room_audio/MANIFEST.json)的 SHA256 与 16 kHz PCM16 格式，再除以 $32768$ 解码回浮点波形。短窗组先裁剪 PCM，再计算居中 STFT。短窗最后两帧越过裁剪点的部分以零填充，整段组对应两帧则使用实际采样。

以“固定近左”为例，截取前 $16000$ 点得峰值方位 $-29^\circ$（归一化分数 $0.843335$），扫过整段 $38497$ 点后漂移至 $-35^\circ$（分数降至 $0.460251$，该分数为余弦对齐均值而非后验概率），相差 $-6^\circ$：

| 声源位置 | 完整 WAV 帧数 | 前 1 秒 SRP 方位 | 整段 SRP 方位 | 后者减前者 |
|---|---:|---:|---:|---:|
| 固定近左 | 38497 | $-29^\circ$ | $-35^\circ$ | $-6^\circ$ |
| 固定近右 | 38497 | $+29^\circ$ | $+35^\circ$ | $+6^\circ$ |
| 固定远左 | 38532 | $-32^\circ$ | $-41^\circ$ | $-9^\circ$ |
| 固定远右 | 38532 | $+32^\circ$ | $+39^\circ$ | $+7^\circ$ |
| 种子位置 1 | 38507 | $-40^\circ$ | $-47^\circ$ | $-7^\circ$ |
| 种子位置 2 | 38478 | $+3^\circ$ | $+3^\circ$ | $0^\circ$ |

上表由[逐步实验 `E17-08`](../codes/chapters/appendix_b/appendix_b_experiments.py) 从**量化后 PCM** 独立读回重算，与第 16 题 `RESULTS.json` 的双精度前 1 秒峰值角度完全一致。

整段扫描时，六处源位中有五处的方位偏移 $6^\circ$～$9^\circ$。干声激励在源端 $1$ s 时结束。传播时延使最后一小段直达声也落在接收端 $1$ s 之后，后续还有混响拖尾。

在每个麦克风对上，PHAT 只给超过幅度门限的时频点保留单位模长的相位，未通过的点记为零。通过门限的反射时频点仍会影响峰值，零值帧也可能拉低全段平均分数。实际语音定位中，可用语音活动检测（VAD）辅助选择累加空间谱的区间。

<a id="e17-09"></a>

#### E17-09：TAC 的平均不变，逐通道输出为何只是等变？

考察单帧内 $M$ 条通道的标量特征 $x_m\ (m=1,\ldots,M)$。按照变换—平均—拼接（TAC，[原论文 §2.1](https://arxiv.org/html/1910.14104v3)）的数据流：各通道共享逐通道映射 $P$，跨通道算术平均后经共享全局映射 $R$，再与本通道特征拼接送入共享映射 $S$ 并加回残差 $x_m$：

$$
 u_m=P(x_m),\quad \bar u=\frac1M\sum_{m=1}^M u_m,\quad
 o_m=x_m+S\bigl([u_m,R(\bar u)]\bigr).\tag{17-6}
$$

取线性映射 $P(x)=2x$、$R(z)=z$、$S([u,v])=u+v$。针对基准输入 $x=[1,3]$，依次手算“原顺序”“交换两通道”“仅复制首通道为三通道”及“整体等倍复制为四通道”四种情形的均值与输出，并说明变长批次补零时的掩码陷阱。

**参考答案**：对基准输入 $x=[1,3]$，变换特征 $u=[2,6]$，均值 $\bar u=(2+6)/2=4$，故 $o_1=1+2+4=7$、$o_2=3+6+4=13$：

| 输入通道序列 | 变换后全局均值 $\bar u$ | 逐通道最终输出 $o$ |
|---|---|---|
| 基准双通道 $[1,3]$ | $4$ | $[7,13]$ |
| 置换通道顺序 $[3,1]$ | $4$ | $[13,7]$ |
| 单侧复制首通道 $[1,1,3]$ | $10/3$ | $[19/3,19/3,37/3]$ |
| 等倍复制全通道 $[1,3,1,3]$ | $4$ | $[7,13,7,13]$ |

对照上表可辨析三条性质：① 交换顺序不改变求和与分母 $M$，全局均值 $\bar u=4$ **置换不变**，而逐通道残差与 $P,S$ 绑定，输出 $[13,7]$ 随输入同步换位，即**置换等变**；② 仅复制第 1 路使其权重从 $1/2$ 增至 $2/3$，改写全部输出；③ 整组等倍复制分子分母同乘 $2$，均值保持不变（`E17-09` 复核）。

**变长批次补零与源码契约陷阱**。批处理不同麦数时，将双麦 $[1,3]$ 末尾补零成 $[1,3,0]$ 须配有效通道掩码仅对真实通道求均值（仍得 $4$）；漏加掩码会跌落至 $8/3$。若对补零张量随机置换为 $[0,3,1]$，掩码也须同步置换，而不能硬编码前缀切片 `[:num_mic]`。

在[作者源码静态核查报告](../codes/chapters/appendix_b/reports/tac_contracts_current.json)中可见，锁定版 FaSNet 正是按前缀切片 `[:num_mic]` 取有效通道且外层固定第 0 通道作输出参考——局部子模块置换等变，并不自动使整套系统对任意补零重排免疫。

<a id="e17-10"></a>

#### E17-10：共同缩放不会改变 DRR，为什么直接平方会算错？

在数学定义上，将实数直达分量 $h_{\mathrm d}[n]$ 与反射分量 $h_{\mathrm r}[n]$ 同步乘以任意非零常数 $c\ne 0$ 不会改变式(17-2)的 DRR。试推导能避免浮点平方上溢/下溢的对数分解公式，并以短序列 $h_{\mathrm d}=[1,0]$、$h_{\mathrm r}=[0,1/2]$ 及 $2\ \mathrm{s}$ 指数衰减序列验算极端缩放下的数值稳定性。

**参考答案**：双精度浮点数的正常数值范围约为 $10^{-308}$～$10^{308}$，因此幅度超过约 $10^{154}$ 直接平方会上溢为 `inf`，低于约 $10^{-154}$ 直接平方会下溢为 `0.0`，进而出现 `0.0 / 0.0 = nan`。

为此，先提取两条非零序列各自的峰值尺度 $s_{\mathrm d}=\max_n\lvert h_{\mathrm d}[n]\rvert>0$、$s_{\mathrm r}=\max_n\lvert h_{\mathrm r}[n]\rvert>0$，再计算归一化平方和 $q_{\mathrm d}=\sum_n(h_{\mathrm d}[n]/s_{\mathrm d})^2\ge 1$ 与 $q_{\mathrm r}=\sum_n(h_{\mathrm r}[n]/s_{\mathrm r})^2\ge 1$，将式(17-2)改写为：

$$\begin{aligned}
\mathrm{DRR}&=20(\log_{10}s_{\mathrm d}-\log_{10}s_{\mathrm r})\\
&\quad+10(\log_{10}q_{\mathrm d}-\log_{10}q_{\mathrm r}).
\end{aligned}\tag{17-7}$$

式(17-7)把数量级跨度提前拆到 $20\log_{10}s$ 线性相减，不再直接构造极端平方比（某一路全零时，[房间指标核](../codes/chapters/appendix_b/core/room_metrics.py)显式抛出零能量异常）。

- **极端缩放与跨量级比值**：对 $h_{\mathrm d}=[1,0]$、$h_{\mathrm r}=[0,1/2]$（真值 $\mathrm{DRR}=10\log_{10}4\approx6.0206\ \mathrm{dB}$），即便同步缩放至超过双精度平方极限的 $10^{\pm 160}$ 以上，式(17-7)仍稳定输出 $6.0206\ \mathrm{dB}$；单点幅度为 $10^{160}$ 与 $10^{-160}$ 时，即使能量比 $10^{640}$ 远超双精度上限，仍精确给出 $6400\ \mathrm{dB}$。
- **Schroeder 倒向曲线的尺度不变性**：同理，算相对衰减曲线 $10\log_{10}(E[n]/E[0])$ 前先除以峰值 $\max_n\lvert h[n]\rvert$，使 $f_s=16000\ \mathrm{Hz}$ 下的 $32000$ 点指数序列在任意极端共同缩放下外推 $T_{60}$ 严格重合（运行[逐步实验](../codes/chapters/appendix_b/appendix_b_experiments.py) `E17-10` 复核）。
- **加法吸收边界**：需区分“后处理平方溢出”与“加法吸收丢位”——若直达幅度 $1$ 与反射幅度 $10^{-20}$ 在存入浮点前已相加，尾数已被舍入吸收为 $1.0$，事后任何对数公式都无法恢复。

<a id="e17-11"></a>

#### E17-11：两个同 DRR 的短 RIR，频响与实际 PCM 输出还一样吗？

取两条长度为 $3$ 的实数因果 RIR：直达分量同为 $h_{\mathrm d}=[1,0,0]$，反射分量分别为同号双反射 $h_{\mathrm r}^{(A)}=[0,\tfrac12,\tfrac12]$ 与反号双反射 $h_{\mathrm r}^{(B)}=[0,\tfrac12,-\tfrac12]$，完整响应 $h^{(i)}=h_{\mathrm d}+h_{\mathrm r}^{(i)}$。

（1）求两者的信道 DRR，并对比直流（$\Omega_{\mathrm d}=0$）与奈奎斯特（$\Omega_{\mathrm d}=\pi$）处的频率响应；（2）将两条信道与 $16\ \mathrm{kHz}$、$32000$ 点（$2\ \mathrm{s}$，首尾 $20\ \mathrm{ms}$ 斜坡）的 $2000$ + $4000\ \mathrm{Hz}$ 等幅（$0.1$）双音干声线性卷积，在稳态内窗 $[1600,30400)$（$N=28800$ 点）对比解析反射误差与五份 PCM16 合成音频的读回误差。

**参考答案**：

**第一步：等 DRR 短 RIR 的端点频响分化。** 两条反射序列能量均为 $1/2$，直达能量为 $1$，信道 DRR 同为 $10\log_{10}2\approx 3.0103\ \mathrm{dB}$。

写出反射频响 $H_{\mathrm r}^{(A)}(e^{\mathrm{j}\Omega_{\mathrm d}})=0.5(e^{-\mathrm{j}\Omega_{\mathrm d}}+e^{-\mathrm{j}2\Omega_{\mathrm d}})$ 与 $H_{\mathrm r}^{(B)}(e^{\mathrm{j}\Omega_{\mathrm d}})=0.5(e^{-\mathrm{j}\Omega_{\mathrm d}}-e^{-\mathrm{j}2\Omega_{\mathrm d}})$，代入端点得：

| 短 RIR 编号 | 反射频响 $H_{\mathrm r}(e^{\mathrm{j}0})$ | 反射频响 $H_{\mathrm r}(e^{\mathrm{j}\pi})$ | 完整频响 $H(e^{\mathrm{j}0})$ | 完整频响 $H(e^{\mathrm{j}\pi})$ |
|---|---:|---:|---:|---:|
| A：双反射同号 | $1$ | $0$ | $2$ | $1$ |
| B：第二反射反号 | $0$ | $-1$ | $1$ | $0$ |

由帕塞瓦尔定理，反射总能量相等仅锁定了 $|H_{\mathrm r}(e^{\mathrm{j}\Omega_{\mathrm d}})|^2$ 在 $[-\pi,\pi]$ 的积分均值，并不限制高低频分布：信道 A 反射集中在低频（直流相长至 $2$），信道 B 将反射推向高频（折叠频率相消归零）。对有色激励 $X(e^{\mathrm{j}\Omega_{\mathrm d}})$，反射输出总能量服从频域加权积分：

$$\begin{aligned}
E_{y_{\mathrm r}}&=\frac{1}{2\pi}\int_{-\pi}^{\pi}
|X(e^{\mathrm{j}\Omega_{\mathrm{d}}})|^2\\
&\quad\cdot|H_{\mathrm r}(e^{\mathrm{j}\Omega_{\mathrm{d}}})|^2
\,\mathrm{d}\Omega_{\mathrm{d}}.
\end{aligned}\tag{17-8}$$

**第二步：双音平稳窗解析手算与 PCM16 读回对照。** 在 $f_s=16\ \mathrm{kHz}$ 下，$2000$ 与 $4000\ \mathrm{Hz}$ 对应 $\Omega_{\mathrm{d},1}=\pi/4$ 与 $\Omega_{\mathrm{d},2}=\pi/2$。平稳窗内两频含整数周期且正交，单频功率 $0.1^2/2=0.005$（参考总功率 $0.01$）。

两条反射核的功率增益为 $|H_{\mathrm r}^{(A)}|^2=\cos^2(\Omega_{\mathrm d}/2)$ 与 $|H_{\mathrm r}^{(B)}|^2=\sin^2(\Omega_{\mathrm d}/2)$。解析值与五份 $32002$ 点 PCM16 合成音频（共同导出增益 $1$，整数账本见[同 DRR 频谱响应音频清单](../codes/chapters/appendix_b/response_audio/MANIFEST.json)）对照如下：

| 反射信道类型 | $2000\ \mathrm{Hz}$ / $4000\ \mathrm{Hz}$ 反射增益平方 | 解析 MSE | 实际 PCM MSE | 解析 NMSE | 实际 PCM NMSE |
|---|---|---:|---:|---:|---:|
| A：同号双反射 | $\frac{2+\sqrt2}{4}\approx 0.854$ ／ $0.500$ | 0.006768 | 0.006768 | 0.676777 | 0.676769 |
| B：异号双反射 | $\frac{2-\sqrt2}{4}\approx 0.146$ ／ $0.500$ | 0.003232 | 0.003232 | 0.323223 | 0.323154 |

尽管两信道 DRR 标量同为 $3.0103\ \mathrm{dB}$，实际反射干扰功率相差逾两倍；PCM16 读回的极微尾数差异仅源于 16 位定点量化。复算运行 `appendix_b_experiments` 中的 `E17-11`，只读资产校验运行 `.venv/bin/python -m codes.chapters.appendix_b.examples.generate_response_audio --check`。

![图61 同DRR短RIR的解析频响与同源输出误差](../figures/fig61_equal_drr_response.png)

观察图 61 的三栏对照：左栏 (a) 用棒状图画出反射 A（蓝圆）与反射 B（橙方）的时域抽头极性；中栏 (b) 分组对比功率增益 $|H_{\mathrm r}|^2$，$4000\ \mathrm{Hz}$ 同为 $0.500$，$2000\ \mathrm{Hz}$ 处 A 为 $0.854$、B 仅 $0.146$；右栏 (c) 以绿色柱绘制解析反射功率比（$0.677$ 对 $0.323$），叠加白色菱形标记实际 PCM 读回 NMSE，两者高度重合。调低音量后可依次试听以下五份音频：

- [同源双频参考音频](../codes/chapters/appendix_b/response_audio/response_source.wav)
- [信道 A 纯反射分量](../codes/chapters/appendix_b/response_audio/response_reflection_a.wav)
- [信道 B 纯反射分量](../codes/chapters/appendix_b/response_audio/response_reflection_b.wav)
- [信道 A 完整接收输出](../codes/chapters/appendix_b/response_audio/response_full_a.wav)
- [信道 B 完整接收输出](../codes/chapters/appendix_b/response_audio/response_full_b.wav)

<a id="e17-12"></a>

#### E17-12：T20 斜率外推、时间条件化与截断尾长为何会改变 T60？

（1）**基础斜率定义与大时间戳条件化**：设无噪 Schroeder 倒向曲线在 $t=[0.05,\ 0.15,\ 0.25]\ \mathrm{s}$ 处穿过 $[-5,\ -15,\ -25]\ \mathrm{dB}$，求下降 $20$ dB 的历时与 $T_{20}$ 法混响时间；若采集时间戳带极大基准偏移 $t=[10^{16},\ 10^{16}+2,\ 10^{16}+4]\ \mathrm{s}$，如何通过无量纲条件化避免病态正规方程？

（2）**有限截断尾长的系统性偏短**：本题将[第 10 章 E10-22](10_engineering-practice.md#e10-22) 的四点截断算例推广至 $16\ \mathrm{kHz}$、$0.6\ \mathrm{s}$ 真实尺度 RIR。设无噪单指数衰减冲激响应的无限长名义混响时间为 $T_\infty=0.6\ \mathrm{s}$，分别截取 $N=3200$（$0.2\ \mathrm{s}$）、$N=9600$（$0.6\ \mathrm{s}$）与 $N=32000$（$2.0\ \mathrm{s}$）点，推导截断对外推 $T_{60}$ 的影响，并分析加性底噪带来的反向偏置。

**参考答案**：

**第一部分：T20 外推定义与时间戳无量纲条件化**。对 $t=[0.05,\ 0.15,\ 0.25]\ \mathrm{s}$、$d=[-5,\ -15,\ -25]\ \mathrm{dB}$，三点共线且斜率为 $\beta=(-25+5)/(0.25-0.05)=-100\ \mathrm{dB/s}$，下降 $20\ \mathrm{dB}$ 历时 $\Delta t_{20}=0.20\ \mathrm{s}$。按 $T_{20}$ 法沿同一斜率外推至 $60\ \mathrm{dB}$，得混响时间 $T_{20}=-60/\beta=3\Delta t_{20}=0.60\ \mathrm{s}$（整体平移时间原点不改变斜率）。

当长时采集带极大绝对偏移 $t_0\gg\Delta t$ 时，直接用原始时间列 $[1, t_i]$ 求解正规方程会出现有效数字相消。拟合前先平移原点并按跨度无量纲化：

$$
\begin{aligned}
 t_0&=t_{\min},\qquad \Delta t=t_{\max}-t_{\min}>0,\\
 z_i&=\frac{t_i-t_0}{\Delta t},\qquad d_i=\alpha+\beta_z z_i,\\
 \beta&=\beta_z/\Delta t,\qquad T_{60}=-60\Delta t/\beta_z.
\end{aligned}\tag{17-9}
$$

将 $t=[10^{16},\ 10^{16}+2,\ 10^{16}+4]\ \mathrm{s}$ 代入式(17-9)得 $t_0=10^{16}$、$\Delta t=4$ 与无量纲坐标 $z=[0,1/2,1]$。回归斜率 $\beta_z=(-25+5)/(1-0)=-20$，折算物理斜率 $\beta=-20/4=-5\ \mathrm{dB/s}$，下降 $20$ dB 历时 $4\ \mathrm{s}$，外推 $T_{60}=12\ \mathrm{s}$。

经此无量纲条件化，即使时间跨度极大或极小也能稳定还原斜率（仓库 `t20_from_edc_points` 约定输入单位为秒，毫秒日志须先除以 $1000$）。

**第二部分：有限截断指数尾的闭式推导与回归偏差**。令无限长指数序列经 $T_\infty f_s$ 点后幅度衰减至 $10^{-3}$（能量衰减 $60\ \mathrm{dB}$），单步能量公比 $q=10^{-1/1600}\approx 0.99856192$：

$$
\begin{aligned}
 h_\infty[n]&=10^{-3n/(T_\infty f_s)},\qquad n\ge0,\\
 q&=10^{-6/(T_\infty f_s)},\qquad
 \lvert h_\infty[n]\rvert^2=q^n.
\end{aligned}\tag{17-10}
$$

对仅保存前 $N$ 点的截断记录，有限等比级数给出闭式倒向相对能量曲线：

$$
\begin{aligned}
 E_N[n]&=\sum_{k=n}^{N-1}q^k=\frac{q^n-q^N}{1-q},\\
 R_N[n]&=\frac{E_N[n]}{E_N[0]}=\frac{q^n-q^N}{1-q^N},\\
 d_N[n]&=10\log_{10}R_N[n],\qquad 0\le n<N.
\end{aligned}\tag{17-11}
$$

相比无限长直线 $d_\infty[n]=10\log_{10}(q^n)$，式(17-11)在分子分母同时减去缺失尾部的 $q^N$，使曲线随 $n\to N$ 加速下弯。取 $N=3200$ 的中点 $n=1600$，将 $q^{1600}=0.1$ 与 $q^{3200}=0.01$ 代入式(17-11)：

$$
\begin{aligned}
 R_{3200}[1600]&=\frac{0.1-0.01}{1-0.01}=\frac1{11},\\
 d_{3200}[1600]&=-10\log_{10}11\approx-10.4139\ \mathrm{dB}.
\end{aligned}\tag{17-12}
$$

同一时刻在无限长记录中为 $-10\ \mathrm{dB}$，丢失 $0.2\ \mathrm{s}$ 后尾声便提前多跌约 $0.414\ \mathrm{dB}$。按[房间指标核](../codes/chapters/appendix_b/core/room_metrics.py) `measured_t60_from_t20` 在首个 $\le -5\ \mathrm{dB}$ 至首个 $\le -25\ \mathrm{dB}$ 索引区间作最小二乘拟合：

$$
 \beta=\frac{\sum_i(t_i-\bar t)(d_i-\bar d)}
              {\sum_i(t_i-\bar t)^2}.\tag{17-13}
$$

三档保存长度的拟合结果如下，下表保留 5 位有效数字，完整双精度由[逐步实验 `E17-12`](../codes/chapters/appendix_b/appendix_b_experiments.py)复核：

| 保存点数 $N$ | 名义时长（s） | 纳入拟合的整数索引区间 | 最小二乘斜率 $\beta$（dB/s） | 拟合 20 dB 历时（s） | 外推 $T_{60}$（s） |
|---|---:|---|---:|---:|---:|
| 3200 | 0.2 | 786～3011 | −130.11 | 0.15372 | 0.46116 |
| 9600 | 0.6 | 800～4000 | −100.01 | 0.19999 | 0.59997 |
| 32000 | 2.0 | 800～4000 | −100.00 | 0.20000 | 0.60000 |

仅保存 $0.2\ \mathrm{s}$ 时，截断下弯将 $T_{60}$ 严重低估为约 $0.4612\ \mathrm{s}$；整体乘常数在比值中约消，[E17-10](#e17-10) 的缩放只能防溢出，无法找回缺失尾声。

**延伸辨析：加性测量底噪下的反向偏置**。与无噪截断相反，平稳白噪声（方差 $\sigma^2$）使倒向能量期望变为 $E_N[n]+(N-n)\sigma^2$。以 $N=32000$ 为例，即便总噪声仅占信号能量 $1\%$，原本 $-25\ \mathrm{dB}$ 的 $n=4000$ 处也会被抬高至：

$$
10\log_{10}\frac{10^{-2.5}+0.01(1-4000/32000)}{1+0.01}
\approx -19.28\ \mathrm{dB}.
$$

因此实测 $T_{60}$ 需同时保证记录尾长充足且 $[-5,-25]\ \mathrm{dB}$ 段远高于底噪拐点（噪声扣除与截断补偿见 [JASA 带噪 RIR 估计研究表 II](https://doi.org/10.1121/1.4943547)）。

<a id="e17-13"></a>

#### E17-13：全链路级联故障归因与优先级排障核算

在免提终端与会议前端中，音频链路通常串联“硬件时钟同步 $\to$ 线性 AEC $\to$ MIMO-WPE $\to$ MVDR 波束 $\to$ 日志与分离”。

设参考麦目标语音功率 $P_{\mathrm{tar}} = 1.0$，混入三类不相关干扰：远端回声 $P_{\mathrm{echo}}^{(0)} = 10.0$（$\mathrm{SER}=-10.00\ \mathrm{dB}$）、晚期混响 $P_{\mathrm{rev}}^{(0)} = 0.50$（$\mathrm{DRR}=+3.01\ \mathrm{dB}$）与传感器底噪 $P_v^{(0)} = 0.01$（$\mathrm{SNR}=+20.00\ \mathrm{dB}$）。第 $s$ 级总干扰与输出信干噪比为：

$$\begin{aligned}
P_{\mathrm{dist}}^{(s)}
&=P_{\mathrm{echo}}^{(s)}+P_{\mathrm{rev}}^{(s)}
+P_{v}^{(s)},\\
\mathrm{SINR}_{\mathrm{dB}}^{(s)}
&=10\log_{10}\!\left(
\frac{P_{\mathrm{tar}}}{P_{\mathrm{dist}}^{(s)}}\right).
\end{aligned}\tag{17-14}$$

求：（1）对比“上游 AEC 失锁（$\mathrm{ERLE}=0\ \mathrm{dB}$）且扬声器近目标方向时，仅调下游 WPE（混响保留比 $0.20$）与双麦 MVDR（混响与底噪因子 $0.50$）”与“按上游优先修复 AEC（$\mathrm{ERLE}=20\ \mathrm{dB}$），再经 MIMO-WPE（保留比 $0.20$）与四麦 MVDR（全干扰因子 $0.25$）”的逐级 $\mathrm{SINR}_{\mathrm{dB}}$；（2）当遥测同时给出 `sro_ppm = 80`、`overlap_speech_ratio = 0.24` 和 `der_percent = 32` 时，按六条规则确定首查模块。

**参考答案**：

**第一步：逐级功率账本手算对比**。原始单麦总干扰功率为 $P_{\mathrm{dist}}^{(0)} = 10.0 + 0.50 + 0.01 = 10.51$（远端回声占 $95.15\%$），基准信干噪比为 $10\log_{10}(1 / 10.51) \approx -10.22\ \mathrm{dB}$。两条排障路径对照如下（核验见[级联诊断核](../codes/chapters/appendix_b/core/diagnostic_roadmap.py)与 `E17-13`）：

| 排障阶段 | 残余回声 $P_{\mathrm{echo}}$ | 残余混响 $P_{\mathrm{rev}}$ | 传感器噪声 $P_v$ | 总干扰 $P_{\mathrm{dist}}$ | 输出 SINR（dB） |
|---|---:|---:|---:|---:|---:|
| 原始单麦输入 | 10.0000 | 0.5000 | 0.0100 | 10.5100 | −10.22 |
| 错误路径：仅调下游 WPE+双麦波束 | 10.0000 | 0.0500 | 0.0050 | 10.0550 | −10.02 |
| 正确第 1 级：修复线性 AEC（20 dB） | 0.1000 | 0.5000 | 0.0100 | 0.6100 | +2.15 |
| 正确第 2 级：级联 MIMO-WPE | 0.1000 | 0.1000 | 0.0100 | 0.2100 | +6.78 |
| 正确第 3 级：级联四麦 MVDR | 0.0250 | 0.0250 | 0.0025 | 0.0525 | +12.80 |

第一条路径中，WPE 与双麦波束把混响压至原十分之一、底噪减半，但回声仍为 $10$，总干扰只从 $10.51$ 降至 $10.055$，SINR 仅微升 $0.19\ \mathrm{dB}$。

第二条路径先计入 $20\ \mathrm{dB}$ 的 AEC 衰减，SINR 跃升 $12.36\ \mathrm{dB}$ 至 $+2.15\ \mathrm{dB}$；此时混响占残余干扰的 $82.0\%$，再串 MIMO-WPE 与四麦 MVDR 后最终 SINR 达 $10\log_{10}(400/21)\approx +12.80\ \mathrm{dB}$，比错误路径高出约 $22.82\ \mathrm{dB}$。

**第二步：本题的六级上游优先排障顺序**。说明一下它与 §17.4 主干排障树的关系：两者同源，均遵循“硬件与时钟在先、线性消除居中、高阶日志分离在后”的上游优先原则；不同之处在于，§17.4 面向通用多麦联调给出六级物理主干流程，而本节六条规则是将其中可量化的线上指标（并纳入可穿戴通透延迟与风噪遥测）编排成的**遥测诊断规则队列**。给定遥测同时触发时钟检查（`sro_ppm = 80 > 5`）和重叠段检查（重叠占比 `0.24 > 0.10`，`der_percent = 32 > 20`）。按上游优先顺序先查时钟；若无规则触发且记录缺项，则判为测量不足：

1. **硬件采样时钟与总线同步（§10.2、§13.15）**：SRO 引起的跨节点相位偏移随频率与时长累积；本题 $80\ \mathrm{ppm}$ 超过 $5\ \mathrm{ppm}$ 阈值，首查项为 `clock_sro_drift`，核对主时钟或连续重采样状态后再评估协方差与 IPD 相干性；
2. **主动通透电声延迟预算（§14.10）**：按 $100\ \mu\mathrm{s}$ 预算核对电子声相对直达声的时差与幅相；等幅同相相差 $2000\ \mu\mathrm{s}$ 时首个零点落在 $250\ \mathrm{Hz}$，需调支路时差/幅相而非加后置增益；
3. **微孔径湍流风噪过载（§14.8、§14.9）**：低频相干度低于 $0.25$ 且电平高于 $-15\ \mathrm{dB}$ 时提示查风噪，先核低频波形与削波，再评估高通或耳内麦融合；
4. **线性 AEC 参考回采与块时延对齐（§6.1、§6.4、§6.9）**：远端活动占比 $>0.10$ 且单讲 $\mathrm{ERLE}<10\ \mathrm{dB}$，或参考时延偏差绝对值 $>2\ \mathrm{ms}$ 时，核查回采点、对齐与扬声器削波；
5. **MIMO-WPE 保护延迟与尾长配置（§7.2、§7.6）**：$T_{60}>0.40\ \mathrm{s}$ 且满足 $\mathrm{DRR}<0\ \mathrm{dB}$ 或 $\Delta<2$ 帧时提示查 WPE，将帧数换算时长后对照早期反射评估保护间隔与阶数；
6. **多人重叠日志与排他掩码门控（§8.4、§15.5）**：重叠占比 $>0.10$ 且 $\mathrm{DER}>20\%$ 时提示查日志与分离级，对照单标签与多标签空谱 TS-VAD 及式(15-27)排他 GSS 掩码在同一协议下评估升级收益。

<a name="sec-17-7"></a>

### 17.7 复现说明

先按[入门前哨](00a_quickstart.md)配置 Python 虚拟环境，再从仓库根目录按需运行下表中的教学复现命令。Windows PowerShell 下将 `.venv/bin/python` 替换为 `.\.venv\Scripts\python.exe`。

| 任务分组 | 代表性教学模块入口 | 覆盖范围与补充入口 |
|---|---|---|
| **1. 核心数学与跨章基线** | `.venv/bin/python -m codes.chapters.ch00.chapter00_exercises`<br>`.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch02_05_baselines`<br>`.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch06_09_baselines` | 核验第 0 章数学基础与第 2～9 章定位、波束、AEC、WPE、分离与追踪核心基线 |
| **2. 工程基线与附录 B 实验** | `.venv/bin/python -m codes.chapters.ch10.examples.ch10_engineering_baselines`<br>`.venv/bin/python -m codes.chapters.appendix_b.appendix_b_experiments` | 核验第 10 章工程状态机、跨章边界与附录 B `E17-03`～`E17-13`；各章入口见[教学代码目录](../codes/chapters/README.md) |
| **3. 房间资产与教学单测** | `.venv/bin/python -m codes.chapters.appendix_b.examples.check_room_assets`<br>`.venv/bin/python -m unittest discover -s tests` | 只读核验第 16 题房间资产并运行教学单测套件；可选依赖与跳过项说明见[脚本与验证手册](../scripts/README.md#optional-verification) |

常用跨章教学模块的分工如下：

- **第 10 章工程基线（`ch10_engineering_baselines`）**：涵盖 SRO 线性重采样、带迟滞与尾音保持的 VAD、峰值保护 AGC、定长环形缓冲、非抢占帧排队模拟与 `Q1.15` 饱和量化。纯 NumPy 教学模块用于厘清状态机与记账逻辑，量产部署应替换为带抗混叠多相滤波的重采样器与目标芯片实测。
- **附录 B 逐步实验（`appendix_b_experiments`）**：复核 `E17-03`～`E17-13` 的手算中间值与只读 PCM 摘要核验。模块不重跑第 16 题的 `pyroomacoustics` 镜像仿真，重跑请按第 16 题说明在隔离环境中执行并对照[房间仿真结果报告](../codes/chapters/appendix_b/room_audio/RESULTS.json)。
- **状态时钟与工程边界练习**：[状态与时间练习模块](../codes/chapters/ch00/cross_chapter/tracking_time_exercises.py)及配套单测核验 `E09-07`～`E09-08`、`E10-15` 与 `E11-08`；[工程边界练习模块](../codes/chapters/ch00/cross_chapter/engineering_boundary_exercises.py)辨析 `E10-16`～`E10-17` 实时截止时间轴与 `E11-09` 配对检验。

若开展真实硬件或公开评测复现，可查阅[工业实现研究手册](../codes/chapters/ch00/research/03_industrial_deployment.md)切入采集路由、重采样、定点固件或端侧推理，并区分“源码已拉取”“本地已编译”与“目标板已实测”三级状态。复现多说话人会议转写时须锁定预处理与文本规范化版本，例如 [CHiME-8 官方评分工具 `chime-utils`](https://github.com/chimechallenge/chime-utils) 定义了 SegLST 格式与 cpWER/tcpWER 口径（锁定提交记于[外部源码锁定清单](../codes/chapters/ch00/SOURCES.lock.json)），正式跑分前建议先用短算例核实评分行为。

全书插图重绘、音频只读核验、双语静态站点与 PDF 编译以及便携持续集成校验等维护流程，统一归口至[构建脚本与绘图映射说明](../scripts/README.md)与[源码复现研究手册](../codes/chapters/ch00/research/04_source_reproduction.md)，本节不再重复罗列运维构建命令。

全仓库核心教学代码仅依赖 `numpy`，绘图代码仅依赖 `numpy` 与 `matplotlib` 并统一锁定随机种子，在相同软件版本与输入参数下可确定性复现。各章节源码映射、练习覆盖矩阵与外部开源许可证边界集中维护在[教学代码目录](../codes/chapters/README.md)、[练习覆盖索引](../codes/chapters/ch00/COVERAGE.md)与[外部源码锁定清单](../codes/chapters/ch00/SOURCES.lock.json)。

---

> 📄 本篇信息：编号图 4 张（图30、图36、图61、图178），另有房间题结果图 ｜ [回首页](00_overview.md)
