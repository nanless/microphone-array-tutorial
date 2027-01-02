🌐 **简体中文** ｜ [English](../chapters_en/17_appendix-guide.md)

> **附录 B（第 17 章）· 数据集百科、动态仿真基建、排错与综合练习** ｜ [首页导读](00_overview.md) ｜ 上一篇：[附录 A 符号表](16_appendix-symbols-math.md) ｜ 下一篇：[附录 C 进阶数学工具箱](18_appendix-advanced-math.md)

---

## 第 17 章 · 附录 B：全领域数据集百科、仿真基建、排错与复现

<a name="sec-17-1"></a>

### 17.1 进阶学习与实验路线

全书按角色与数学关卡划分的完整学习路线图（三条阅读路径与四关卡路线图）统一维护在**[全书导读 `00_overview.md`](00_overview.md)**（全书唯一路线基准），此处不再重复铺陈。读完第 0～11 章核心主干后，可按需查阅[附录 C 高阶数学急救卡](18_appendix-advanced-math.md)与[Layer 2 数学工具箱手册](../deep-dives/math-toolbox.md#card-m01)，并结合下列经典奠基文献与五步实验纪律向研究复现和硬件落地推进。

**动手优先提示**：不必等把四类经典论文全部通读后再写代码；更高效的节奏是先跑通纯 NumPy 教学核与受控房间仿真，亲眼看到波形、波束图和误差变化后，再带着具体疑问回查对应论文。

1. **经典综述**：Van Veen & Buckley, [*Beamforming: A Versatile Approach to Spatial Filtering*](https://doi.org/10.1109/53.665)（*IEEE ASSP Magazine*，1988）；Krim & Viberg, [*Two Decades of Array Signal Processing Research*](https://doi.org/10.1109/79.526899)（*IEEE SPM*，1996）；Kumatani 等，[*Microphone Array Processing for Distant Speech Recognition*](https://doi.org/10.1109/MSP.2012.2205285)（*IEEE SPM*，2012）；Gannot 等，*A Consolidated Perspective on Multimicrophone Speech Enhancement and Source Separation*（*IEEE/ACM TASLP*，2017）。
2. **奠基论文**：Capon（1969）；[Griffiths & Jim 的 GSC](https://doi.org/10.1109/TAP.1982.1142739)（1982）；[Schmidt 的 MUSIC](https://doi.org/10.1109/TAP.1986.1143830)（1986）；Roy & Kailath 的 ESPRIT（1989）；Allen & Berkley 的镜像声源法（1979）；[Nakatani 等的 WPE](https://doi.org/10.1109/TASL.2010.2052251)（2010）；[Pal & Vaidyanathan 的嵌套阵](https://doi.org/10.1109/TSP.2010.2049264)（2010）。阅读原文时，建议对照[附录 A §16.1](16_appendix-symbols-math.md#sec-16-1) 核对傅里叶符号与共轭约定。
3. **回声消除与深度学习**：Hänsler & Schmidt, *Acoustic Echo and Noise Control*（Wiley，2004）；深度学习定位与分离方向可读 Chakrabarty 与 Habets（[*IEEE JSTSP* 2019](https://doi.org/10.1109/JSTSP.2019.2901664)）以及 Gu 等（*IEEE/ACM TASLP* 2023，DOI `10.1109/TASLP.2022.3229261`）。
4. **五步递进实验纪律**：每次只引入一类新变量，把前一步的确定性输出留作下一步对照基线——（1）纯 NumPy 教学核验证 →（2）隔离环境受控房间仿真 →（3）公开语料与版本锁基线 →（4）按业务方向选修第 12～15 章四篇扩展专题 →（5）目标硬件实测延迟、同步与幅相标定。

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

**全领域公开数据集与基准百科（8 大任务赛道，涵盖 58+ 核心语料与基准）**

开展算法复现或跨场景选型前，先按任务类型、阵列几何、真实度层级与授权边界锁定基准。下表体系覆盖全书 8 大任务赛道共 58 项以上公开数据集与基准，并统一使用三级许可分层标注，便于区分开放复用与门控限制：

- **T1（宽松开放）**：MIT、Apache-2.0、BSD-3-Clause、CC0、CC BY 4.0、ODC-By 1.0 或 CDLA-Permissive-1.0，署名即可自由研究与二次集成；
- **T2（署名传承）**：CC BY-SA 3.0 / 4.0，允许修改与再分发，但衍生发布须沿用兼容的相同方式共享条款；
- **T3（非商禁改或门控 DUA）**：含 NC/ND 条款、需 LDC 商业会员许可、或需官网/平台人工审批签署研究协议，使用前应单独核对原始条款。

**赛道 1：RIR、房间声学与混响基准**

| # | 数据集 / 基准 | 通道与阵型 | 真实 / 合成 | 采样率与规模 | 许可分层 | 典型陷阱与评测要点 |
|---|---|---|---|---|---|---|
| 1 | **[OpenSLR SLR26 / SLR28](https://www.openslr.org/28)** | 单麦及多麦（REVERB 8 麦圆阵、RWCP、AIR） | SLR26 纯仿真；SLR28 实测 RIR + 60,000 仿真 + MUSAN 噪 | 8 / 16 kHz；SLR28 约 1.2 GiB | **T1**（Apache-2.0） | 工业界默认 RIR 底座；混合训练时应区分真实子目录与仿真子目录 |
| 2 | **[BUT ReverbDB](https://arxiv.org/abs/1811.06795)** | 每室 31 麦（8 麦圆阵、线阵、单麦、双耳） | 纯真实实测（9 室，$T_{60}$ 0.59～1.85 s）+ 真室重播 | 16 / 48 kHz；1,426+ 真实 RIR（8.7 GB）+ 117 GB 重播 | **T1**（CC BY 4.0） | 无需 LDC 即可获取真室重播录音；测试划分须按物理房间隔离 |
| 3 | **[ACE Challenge](https://doi.org/10.5281/zenodo.6257551)** | 6 套异构阵（32 麦球阵、8/4 麦线阵、5 麦十字、3/2 麦） | 纯真实实测（7 室，$T_{60}$ 0.34～1.25 s + 真实环境噪） | 48 kHz；700 条 RIR（12 子包共 23.33 GB） | **T1**（CC BY 4.0） | 盲 $T_{60}$ 与 DRR 基准；可按阵列单包下载，避免一次拉满 |
| 4 | **REVERB Challenge** | 1 / 2 / 8 麦圆阵（$r=10\ \mathrm{cm}$） | 实测 RIR 仿真（0.25/0.5/0.7 s）+ MC-WSJ-AV 真录 | 16 kHz；SimData 11,521 句 + RealData 551 句 | **T1/T3**（RIR 开放，语音需 LDC） | RealData 无干声参考，仅宜用无参考 SRMR 与 ASR WER 评估 |
| 5 | **[dEchorate](https://arxiv.org/abs/2104.13168)** | 30 麦（6 组 5 元非均匀线阵）+ 4 声源 | 纯真实激光标定早反射 TOA（10～11 种可变吸声墙面） | 48 kHz / 32-bit；600～1,800 条精确标注 RIR | **T1**（CC BY 4.0 / MIT） | **大单包陷阱**：[Zenodo 单文件](https://doi.org/10.5281/zenodo.4626590)达 80 GB（约 74.5～78 GiB），切忌脚本整包盲拉 |
| 6 | **[OpenAIR](https://github.com/UoYWEAVER/OpenAirLib) & MIT IR Survey** | OpenAIR 4 麦 B-format/立体声/单麦；MIT 单麦 | 纯真实建筑与日常空间（$T_{60}$ 0.3 s 至 >10 s） | 44.1 / 48 / 96 kHz；OpenAIR 60+ 建筑、MIT 271 条 | **T1**（CC BY 4.0 / CC0） | 适合极端长尾压力测试；OpenAIR 原站点证书过期时改走 GitHub 镜像 |
| 7 | **[Arni](https://doi.org/10.5281/zenodo.6985104)** | 5 离散测点（另含 32 麦 Eigenmike 扩展） | 纯真实可变声学室（55 块可编程吸声板，$T_{60}$ 0.25～1.50 s） | 48 kHz；26,560～132,037 条实测 RIR（48.53 GB） | **T1**（CC BY 4.0） | 单室边界条件最密实测库；同房间高相关 RIR 不宜跨训测切分 |
| 8 | **[Motus](https://doi.org/10.5281/zenodo.4923187)** | 32 通道 Eigenmike em32（4 阶 HOA） | 纯真实可变家具房间（830 种家具布局，$T_{60}$ 0.50～1.50 s） | 48 kHz；3,320 条 HOA RIR（7 文件 60.70 GB） | **T1**（CC BY 4.0） | 球谐声场建模与 BRIR 渲染标杆；优先先下 68 MB 元数据表筛选 |
| 9 | **[EARS-Reverb](https://arxiv.org/abs/2406.06185)** | 单通道全带宽 | 半合成（100 h 消声人声 × 7 大实测 RIR 库聚合） | 48 kHz；100 h 语音 + 真实多库 RIR 测集 | **T1**（CC BY / MIT） | 干声参考下 SI-SDR 常为负，须并行报 50 ms 早反口径、SRMR 与 WER |

**赛道 2：DOA、3D SELD 与多目标追踪基准**

| # | 数据集 / 基准 | 通道与阵型 | 真实 / 合成 | 采样率与规模 | 许可分层 | 典型陷阱与评测要点 |
|---|---|---|---|---|---|---|
| 10 | **[LOCATA](https://doi.org/10.5281/zenodo.3630471)** | 4 套真机（15 麦 DICIT、32 麦球阵、12 麦机器人、4 麦 BTE） | 纯真实实录（Tasks 1–6，OptiTrack 毫米级真值） | 48 kHz；dev 5.92 GB + eval 12.44 GB | **T1**（ODC-By 1.0） | 是否计入静音帧可致 MAE 差 2～3 倍；注意协议为 ODC-By 而非 CC BY |
| 11 | **TNSSE（2020 / 2021）** | 4-ch FOA（ACN/SN3D）+ 4-ch 四面体 MIC | 实测 SRIR 卷积 NIGENS 干声（2021 增定向干扰） | 24 kHz；10 h Dev + 3.33 h Eval（12～14 类） | **T1/T3**（学术开源） | 2021 非目标定向干扰易抬高虚警，评测须区分位置绑定 $F_{20^\circ}$ |
| 12 | **[STARSS22 / STARSS23](https://doi.org/10.5281/zenodo.7880637)** | 4-ch FOA + 4-ch 四面体 MIC + 360° 视频（23） | 纯真实多房间实录（动捕方位、仰角与距离真值） | 24 kHz；STARSS23 >7 h Dev（15.50 GB）+ Eval | **T1**（MIT） | 实录时长偏少，训练常需配实测 SRIR 合成外挂防过拟合；区分 FOA 与 MIC |
| 13 | **[RealMAN](https://arxiv.org/abs/2406.19959)** | 32 麦复合阵（内嵌线/圆/面/3D 子阵） | 纯真实 32 场景实录（含 360° 鱼眼 3D 标注） | 48 kHz；228.2 h（83.7 h 语音 + 144.5 h 真实噪） | **T1**（CC BY 4.0） | 揭示强烈 Sim-to-Real 反转：纯仿真训练直测真录反致 CER 恶化 |
| 14 | **[DCASE 2025 Stereo-SELD](https://doi.org/10.5281/zenodo.15559774)** | 2-ch Mid/Side 立体声 + 100° 常规视频（10 fps） | 由 STARSS23 旋转裁剪派生的真实立体声视听数据 | 24 kHz；13 类，距离 0.05～7.5 m | **T1**（MIT） | 2 麦存在前后/上下镜像歧义，增设画内/画外（On/Off-screen）分类 |
| 15 | **[STAIRS26](https://doi.org/10.5281/zenodo.18171005)（[SAID](https://arxiv.org/abs/2609.31492)）** | 32 麦真值辐射图 → 4-ch 低通道输入 + 视频 | 纯真实扩展（DCASE 2026 Task 3 语义声学成像） | 24 kHz；约 7.5 h（27.35 GB），10 FPS 辐射图 | **T1**（MIT） | 4 麦超分反演 32 麦 $360^\circ\times 180^\circ$ 辐射图，按 Macro mAP 与 $r$ 评分 |
| 16 | **[L3DAS22 / L3DAS23](https://arxiv.org/abs/2202.10372)** | 双 FOA（8 通道 B-format，间距 20 cm）+ RGB 图 | 半合成（真实办公 Ambisonics RIR / SoundSpaces） | 16 / 32 kHz；约 94～100 h | **T1**（MIT / CC BY 4.0） | 双 FOA 仅距 20 cm，远距视差弱，不利纯几何三角测距 |
| 17 | **AV16.3** | 双 8 麦 UCA（16 通道，$r=10\ \mathrm{cm}$）+ 3 相机 | 纯真实会议室走动、交叉与重叠录制（精度 ~1.2 cm） | 16 kHz；43 段序列（约 1～2 h，25 fps） | **T3**（Idiap 学术 EULA） | 固定单室、16 kHz 老语料，宜作经典粒子滤波与音视频追踪基线 |
| 18 | **[CAV3D](https://arxiv.org/abs/2410.05964)** | 8 麦 UCA + 共置单目相机（15 fps） | 纯真实强混响会议室（含频繁遮挡与出画场景） | 96 kHz；20 条标定序列（15～80 s） | **T1/T3**（CC BY 4.0 / 申请） | 96 kHz 降采样前须核对与 15 fps 视频时间戳同步 |
| 19 | **SSLRL（真实多麦定位基准集）** | 4～8 麦桌面与室内实录多麦阵 | 真实室内语音定位录制与实测几何标注 | 16 / 48 kHz；多房间真实定位切片 | **T1/T3**（按原始发布条款） | 跨库对比时须先统一坐标系零点、活跃帧门限与圆周角折叠口径 |

**赛道 3：多麦增强、语音分离与长会议转写基准**

| # | 数据集 / 基准 | 通道与阵型 | 真实 / 合成 | 采样率与规模 | 许可分层 | 典型陷阱与评测要点 |
|---|---|---|---|---|---|---|
| 20 | **CHiME-3 / CHiME-4** | 6 麦平板边框非均匀面阵（前 5 后 1） | 真实户外（公交/咖啡厅/街道/路口）+ 仿真 | 16 kHz；Real 4,560 句 + Simu 7,138 训句 | **T3**（需 LDC WSJ0） | 背面第 2 麦易遮挡或故障，直接代入全通道 MVDR 易致性能下滑 |
| 21 | **CHiME-5 / CHiME-6** | 6 台 4 麦 Kinect（24 远场通道）+ 4 双耳近讲 | 纯真实家庭晚宴 4 人跨房间自然对话 | 16 kHz；40～50 h（20 场晚宴） | **T3**（学术注册） | CHiME-5 存在显著跨 Kinect 漂移与丢帧（CHiME-6 离线对齐），重叠 >15% |
| 22 | **[CHiME-7 / CHiME-8 DASR](https://arxiv.org/abs/2410.13411)** | 跨 3～4 库异构阵（Kinect、DiPCo、Mixer 6、NOTSOFAR） | 纯真实多库联合（评测规则不支持硬编码阵型） | 16 kHz；总计 150+ h 多场景会议与晚宴 | **T3**（依各子集协议） | 须用 Macro cpWER / tcpWER（5 s collar）与 `meeteval` 统一口径 |
| 23 | **[CHiME-9](https://arxiv.org/abs/2510.23276) / CHiME-10** | MCoRec 360° 音视频+麦阵；[ECHI](https://arxiv.org/abs/2609.26306) 7 麦眼镜+4 麦助听 | 纯真实高重叠鸡尾酒会与餐厅 4 人对话 | 16 / 48 kHz；ECHI 约 29 h（48～49 会话） | **T3**（人工审批门控 DUA） | **门控提示**：CHiME-9 ECHI 需人工审批，且要求 $\le 20\ \mathrm{ms}$ 因果延迟 |
| 24 | **[AMI Meeting Corpus](https://www.openslr.org/16)** | 8 麦桌面 UCA（$r=10\ \mathrm{cm}$）+ 头戴近讲 + 视频 | 纯真实职场模拟会议（4 人/场） | 16 kHz；约 100 h（171 场会议） | **T1**（CC BY 4.0） | 报 DER 须声明 `collar=0` 或 `0.25 s` 及是否计入重叠段 |
| 25 | **[AliMeeting](https://www.openslr.org/119)** | 8 麦远场圆阵 + 近讲头戴麦 | 纯真实中文高重叠会议（平均重叠 ~40%～42%） | 16 kHz；118.75 h（Train 104.75 / Eval 4 / Test 10） | **T2**（CC BY-SA 4.0） | 高重叠中文会议对传统单标签聚类极不友好，宜用 TS-VAD 或多标签日志 |
| 26 | **[AISHELL-3](https://huggingface.co/datasets/AISHELL/AISHELL-3) / AISHELL-4** | AISHELL-3 单麦；AISHELL-4 8 麦会议室圆阵 | AISHELL-3 消声室普通话；AISHELL-4 真实中文会议 | 44.1 kHz（85 h）/ 16 kHz（120 h，SLR111） | **T1/T2**（Apache-2.0 / CC BY-SA 4.0） | AISHELL-3 适合作为中文合成混音干声池；AISHELL-4 主攻中文会议转写 |
| 27 | **[LibriSpeech](https://www.openslr.org/12)** | 单麦近讲有声书朗读 | 真实朗读干声（`clean` / `other` 分档） | 16 kHz；约 960 h（SLR12） | **T1**（CC BY 4.0） | 英语仿真混音头号干声源；注意朗读体韵律与自然对话存在域差 |
| 28 | **LibriCSS** | 7 麦桌面圆阵（6 外 + 1 中，$r\approx 4.25\ \mathrm{cm}$） | 半真实会议室重播（0S/0L/OV10～OV40 六档） | 16 kHz；10 h（60 段 10 min 长录音） | **T1**（CC BY 4.0） | 跨论文对比 WER 须锁死同一 ASR 后端与连续切分口径 |
| 29 | **[NOTSOFAR-1](https://arxiv.org/abs/2401.08887)** | 7 麦圆阵 + 商业单麦设备 + 近讲参考 | 真实 30 间办公室短会议 + 1,000 h 实测 ATF 仿真 | 16 kHz；280～315 场 6 min 真实会议 | **T1**（CC BY 4.0 / MIT） | **版本陷阱**：早期 `dev-set-2` 曾经历样本纠偏撤回与切分修订，跑分须锁定正式发布版 |
| 30 | **[SMS-WSJ](https://arxiv.org/abs/2307.16516)** | 6 麦均匀圆阵（$r=10\ \mathrm{cm}$） | 纯仿真（镜像 RIR 0.2～0.5 s + 双人全重叠 + 白噪） | 8 / 16 kHz；33,561 训 / 982 验 / 1,332 测 | **T1/T3**（脚本 MIT，语音需 LDC） | 8 kHz 窄带全重叠仿真，无法直接外推至真实稀疏会议场景 |
| 31 | **[WSJ0-2mix / 3mix](https://arxiv.org/abs/2408.03440)** | 单通道（1-ch） | 纯仿真无噪无混响干声线性叠加 | 8 / 16 kHz；30 h 训 / 10 h 验 / 5 h 测 | **T3**（需 LDC WSJ0） | 榜单高度饱和；不要把动态混音（DM）分数与静态集分数混排 |
| 32 | **[LibriMix](https://arxiv.org/abs/2005.11262) / SparseLibriMix** | 单通道（可扩展多通道） | 半合成（LibriSpeech + WHAM! 噪；Sparse 含 0%～100% 重叠） | 8 / 16 kHz；train-360（212 h）+ train-100（58 h） | **T1/T3**（语音 T1，噪 CC BY-NC） | 区分 `mix_clean` 与 `mix_both`；全重叠训模型在 0% 段易把单人拆碎 |
| 33 | **WHAM! / WHAMR!** | 单通道 / 双耳 2-ch | 半合成（WSJ0 + 真实餐厅/咖啡厅噪；WHAMR! 加仿真混响） | 8 / 16 kHz；20k 训 / 5k 验 / 3k 测 | **T3**（噪 CC BY-NC，语音需 LDC） | WHAMR! 须明示参考目标为消声干声还是带混响直达声（可差 3～5 dB） |
| 34 | **[EchoSet](https://arxiv.org/abs/2410.01469)** | 单通道 | 含物体遮挡与真实材质反射的 3D 物理声学混响 + 噪 | 16 kHz；伴随 TIGER 发布的大规模混响分离集 | **T1**（随仓开源） | 较简单鞋盒房间更贴近非规则遮挡声学，适合轻量分离器压力测试 |
| 35 | **[DNS Challenge 1–5](https://arxiv.org/abs/2303.11510)** | 单通道为主（DNS4/5 含 2.5 min 注册个性化轨） | 动态合成 + 真实众包多设备录音盲测 | 16 / 48 kHz；数百～数千 h 语料与噪声 | **T1/T3**（代码 MIT，[子集各异](https://github.com/microsoft/DNS-Challenge#dataset-licenses)） | 实时硬红线 $\le 40\ \mathrm{ms}$；过度降噪虽拉高 BAK 却易伤害 WAcc |
| 36 | **[URGENT 2024](https://arxiv.org/abs/2406.04660) / [2025](https://arxiv.org/abs/2505.23212) / 2026** | 单通道主轨，跨 8～48 kHz 任意采样率 | 动态 7 类退化仿真 + 5 语种真录盲测 | 8～48 kHz；2024 约 2.5k h → 2025 约 60k h | **T1/T2**（Apache-2.0 / CC BY） | 13+ 项复合排名；纯生成模型 DNSMOS 高但易出现音素幻觉与 WER 恶化 |
| 37 | **[DEMAND](https://doi.org/10.5281/zenodo.1227121) & VoiceBank+DEMAND** | DEMAND 16 麦 4×4 阵；VB-DEMAND 单通道 | DEMAND 纯真实多通道噪；VB-DEMAND 半合成无混响 | 16 / 48 kHz；DEMAND >6 h（7.02 GB）；VB ~4 GB | **T1/T2**（CC BY 4.0 / BY-SA 3.0） | VB-DEMAND 测试集仅 2 人且无混响，仅宜作端侧入门对照；[本书摘录](../codes/chapters/ch02/real_audio/README.md) |
| 38 | **[DIHARD III / VoxConverse](https://arxiv.org/abs/2506.18623)** | 单通道（DIHARD 11 异质域；VoxConverse 野外视听） | 纯真实高难多人对话与访谈 | 16 kHz；DIHARD ~67 h；VoxConverse ~64～74 h | **T3/T1**（DIHARD LDC；Vox CC BY 4.0） | DIHARD III 强制 0 s collar 且评重叠；VoxConverse 片头音乐/掌声易致 FA |

**赛道 4：声学回声消除与非侵入式评测基准**

| # | 数据集 / 基准 | 通道与阵型 | 真实 / 合成 | 采样率与规模 | 许可分层 | 典型陷阱与评测要点 |
|---|---|---|---|---|---|---|
| 39 | **[Microsoft AEC Challenge](https://arxiv.org/abs/2309.12553)**（2021–2023） | 1 麦 + 1 路远端环回（含 pAEC 注册轨） | 真实众包 >10,000 台设备录音 + 10,000 条合成回声 | 16 / 48 kHz；数万条 STFE / DT / STNE 真机片段 | **T1/T3**（代码 MIT，[语料条款](https://github.com/microsoft/AEC-Challenge#dataset-licenses)） | 2023 延迟红线收紧至 $\le 20\ \mathrm{ms}$；真机含时变延迟跳变与扬声器削波 |
| 40 | **[AECMOS 评测集与模型](https://arxiv.org/abs/2110.03010)** | 三路输入（远端环回 + 麦克风 + 增强输出） | 基于真实众包 ITU-T P.808 人工打分训练与验证 | 16 / 48 kHz；无须干净近端参考 | **T1**（MIT 代码与 ONNX 评估模型） | 单看 ERLE 或 DNSMOS 会把“清晰漏回声”误评高分，须拆报 DT Echo 与 DT Deg |

**赛道 5：分布式异步无线阵列（WASN）基准**

| # | 数据集 / 基准 | 通道与阵型 | 真实 / 合成 | 采样率与规模 | 许可分层 | 典型陷阱与评测要点 |
|---|---|---|---|---|---|---|
| 41 | **[LibriWASN](https://arxiv.org/abs/2308.10682)** | 9 台异构异步设备共 29 通道（5 手机 + 4 多麦节点） | 真室重播（2 室 $T_{60}$ 0.2/0.8 s，真 SRO −40～+416 ppm） | 16 kHz 标称；约 20 h（[Zenodo 19 分卷](https://doi.org/10.5281/zenodo.7960972) 53.26 GB） | **T1**（CC BY 4.0） | 不补 SRO 直接做跨设备 MVDR 数秒内反相自消；支持按单分卷拉取 |
| 42 | **[DiPCo](https://doi.org/10.5281/zenodo.8122551) & Mixer 6 Speech** | DiPCo 5 台 7 麦圆阵（35 通道）；Mixer 6 14 异构通道 | 纯真实跨房间晚宴（DiPCo）与面试通话（Mixer 6） | 16 kHz；DiPCo 约 6 h；Mixer 6 约 80+ h | **T1/T3**（DiPCo CDLA-1.0；Mixer 6 LDC） | CHiME-7/8 异构多设备核心子集，需防节点间时钟漂移与通道强弱悬殊 |
| 43 | **ASN-UPB（CN-UPB / WASN）** | 多节点异步树莓派与无线声学传感网 | 真室录制与异步时钟同步基准 | 16 kHz；多房间异步节点同步测试集 | **T1**（学术开源） | 重点核验盲 SRO 估计（WACD/DWACD）在长时段的亚 ppm 跟踪稳定性 |

**赛道 6：空间声场、HRTF、可穿戴与助听基准**

| # | 数据集 / 基准 | 通道与阵型 | 真实 / 合成 | 采样率与规模 | 许可分层 | 典型陷阱与评测要点 |
|---|---|---|---|---|---|---|
| 44 | **[SADIE II](https://doi.org/10.5281/zenodo.12542676)** | 20 主体双耳 HRIR/BRIR（含 KU100 与 KEMAR，SOFA） | 纯真实消声室与混响室测量 | 44.1 / 48 / 96 kHz；全库 124.6 MB（单主体 0.71 MB） | **T1**（Apache-2.0） | 轻量化标准 SOFA 首选库；入库前须对齐 SOFA 方位角定义与本书坐标系 |
| 45 | **[HUTUBS](https://doi.org/10.14279/depositonce-8487)** | 96 主体 440/1730 方向（实测 + BEM + 3D 头网格） | 纯真实测量配高精度边界元仿真 | 44.1 kHz；96 受试者完整人头几何与 SOFA | **T1**（CC BY 4.0） | 个性化 HRTF 上采样与人体测量特征回归主力库 |
| 46 | **[SONICOM](https://doi.org/10.60887/pj6ung2un646z221) & CIPIC** | SONICOM >200 真人；CIPIC 45 真人（SOFA） | 纯真实消声室多机构标定测量 | 48 / 96 kHz（SONICOM）；44.1 kHz（CIPIC） | **T1**（CC BY 4.0 / 学术开放） | 拉取 SONICOM 须走官方 DOI，勿误抓外部同名会议论文 PDF 记录 |
| 47 | **[Denk Hearpiece](https://doi.org/10.5281/zenodo.3733190) & COAT** | 4 麦开放式耳内设备（87 方向 + 鼓膜/耳道传函） | 纯真实 25 人双耳多次重插测量 + KEMAR | 48 kHz；完整开放/闭塞耳道传函与反馈路径 | **T1/T2**（CC BY / BY-SA 4.0） | 刻画真实堵塞低频增益（10～25 dB）与通透梳状滤波，替代标量漏声模型 |
| 48 | **[Vibravox](https://arxiv.org/abs/2407.11828) & ABCS** | Vibravox 5 种体导 + 气导；ABCS 气导 + 骨导 2 通道 | 纯真实同步录制（Vibravox 含 3D HOA 噪；ABCS 普通话） | 48 kHz（188 人，38～45.5 h/传感器）；16 kHz（42 h） | **T1/T3**（Vibravox CC BY 4.0；ABCS 学术） | 体导信号在 >2 kHz 陡降，评测须区分跨模态融合与单骨导带宽扩展 |
| 49 | **[EasyCom](https://arxiv.org/abs/2107.04174) & SPEAR** | AR 眼镜 6 麦头戴阵 + 6-DoF 头姿 + 102° RGB | 纯真实嘈杂餐厅对话（SPEAR 附 TASCAR 仿真与设备 ATF） | 48 kHz / 32-bit；EasyCom 5.3～6.6 h；SPEAR ~102 GB | **T3/T1**（EasyCom CC BY-NC；工具 T1） | 高频转头与佩戴者自身近讲强干扰并存，头部散射流形先验不可省 |
| 50 | **[Project Aria AEA](https://arxiv.org/abs/2402.13349) & Ego4D** | 7 麦智能眼镜阵 + 眼动 + 6-DoF SLAM + RGB/IMU | 纯真实第一视角日常多模态录制 | 48 kHz；Aria AEA 143 段日常序列 | **T3**（官方研究协议） | 与 CHiME-8 MMCSG / CHiME-9 ECHI 同源硬件，含真实转头与自语音 |
| 51 | **[Clarity CEC1–3 / CPC](https://arxiv.org/abs/2311.14490)** | 双耳 6 麦 BTE 助听器（左 3 + 右 3）+ 听力图 | CEC1–2 仿真起居室；[CEC3](https://doi.org/10.5281/zenodo.17063943) 接入真实 HOA RIR 与真头动 | 32 / 44.1 kHz；数千场景（CEC3 三轨 20.3 GB） | **T1**（CEC3 CC BY 4.0） | **硬延迟红线 $\le 5\ \mathrm{ms}$ 严格因果**，常规 32 ms 帧长模型直接超标 |
| 52 | **Spatial-LibriSpeech & SonicSet** | 球阵、FOA 与动态双耳多麦渲染 | 建筑几何声学渲染与移动声源仿真 | 16 / 48 kHz；大规模几何与声学参数真值 | **T1/T3**（依官方数据协议） | 适合 $T_{60}$/DRR 预训练与 3D 移动源消融，落地前仍需真录微调 |

**赛道 7：工业声学成像与具身机器人自噪声基准**

| # | 数据集 / 基准 | 通道与阵型 | 真实 / 合成 | 采样率与规模 | 许可分层 | 典型陷阱与评测要点 |
|---|---|---|---|---|---|---|
| 53 | **[Pyramic](https://doi.org/10.5281/zenodo.1209563)** | 48 麦三维 MEMS 立体阵列 | 纯真实消声室 RIR 与室内多声源实录 | 48 kHz；48 通道同步实录与阵列标定 | **T1**（CC BY 4.0） | 检验高通道 MEMS 幅相一致性与宽带空间聚焦听诊 |
| 54 | **[MIRACLE](https://doi.org/10.14279/depositonce-20106)** | 64 麦 Vogel 黄金角螺旋平面阵（$1.5\times 1.5\ \mathrm{m}$） | 纯真实消声室 + 刚性反射板镜面反射实测 | 高精度机电标定；856,128 条实测冲激响应 | **T1**（DepositOnce 开放） | 检验神经声学成像 Sim-to-Real 迁移与反射假源剥离 |
| 55 | **[FAN-01 Axial Fan](https://doi.org/10.5281/zenodo.15113105)** | 多通道相控阵 HDF5（经 VRA-M 虚拟旋转去多普勒） | 纯真实轴流风机旋转气动声源实测 | 工业风洞采样；Acoular 标准旋转声源数据 | **T1**（BSD-3-Clause） | 适合直接对比旋转叶片尖端涡流 DAMAS 与 CLEAN-SC 定位 |
| 56 | **BTU / DLR / NASA / ONERA Array Benchmark** | `b0`–`b15` / B1–B12（64 麦螺旋阵）；DLR ATRA 231 麦 | 合成气动声学基准 + 真实风洞与飞越实测 | 48～51.2 kHz；15+ 合成与 6+ 真实风洞 HDF5 | **T1/T3**（[b11 免登直下](https://doi.org/10.14279/depositonce-8460)，余需申请） | 区域积分 SPL 对网格步长与对角剥离（DR）敏感，须标清积分口径 |
| 57 | **[IICA](https://doi.org/10.5281/zenodo.7551606) & SRIRACHA** | IICA 单通道超声/工业麦；SRIRACHA 可变吸声多麦 | 纯真实阀门/管道压缩空气微漏 + 液压机强噪 | 48 kHz / 32-bit（30 s/段工业泄漏） | **T3**（IICA 为 **CC BY-NC-ND 4.0**） | **许可陷阱**：IICA 禁止商业与衍生修改重分发，公开演示优先用 FAN-01/Pyramic |
| 58 | **DREGON & SPCup19** | 8 麦三维立方阵（8SoundSEE）刚性挂于四旋翼无人机 | 纯真实飞行悬停/机动录制（OptiTrack 3D 姿态） | 44.1 kHz；含纯旋翼自噪与真实飞行定位 | **T1/T3**（Inria 学术开放） | 极端非平稳旋翼自噪声低至 −15～−25 dB SNR，静态噪协方差易穿透 |
| 59 | **AIRA & AIRA-UAS** | 等边三角阵、3D 16 麦阵与无人机机载阵 | 纯真实消声室至嘈杂百货商场机器人听觉录音 | 16 / 48 kHz；多场景实时定位与增强录音 | **T1/T3**（学术公开） | 配合 ODAS / HARK 检验嘈杂商场下的机器人多源追踪鲁棒性 |
| 60 | **[RoboHEARD](https://arxiv.org/abs/2612.40614)** | 移动服务机器人本体多麦阵列 + 多视角相机 | 纯真实人机交互（含电机/风扇自噪与本体运动） | 多模态同步视听与 3D 追踪序列 | **T3**（依项目发布条款） | 联合评估本体自噪声下的多说话人 ASR WER 与动态 3D 追踪精度 |

**赛道 8：条件目标提取、视听多模态与全双工语音大模型基准**

| # | 数据集 / 基准 | 通道与阵型 | 真实 / 合成 | 采样率与规模 | 许可分层 | 典型陷阱与评测要点 |
|---|---|---|---|---|---|---|
| 61 | **[MISP 2021–2025](https://arxiv.org/abs/2505.13971)** | 远场 6 麦线阵 + 中场 2 麦 + 近场穿戴 + 多视角相机 | 纯真实中文家庭客厅看电视聊天与多人会议 | 16 kHz；120+ h（切 ~20 min 控时钟漂移） | **T3**（学术注册下载） | 涵盖 AVSD、AVSR、AVTSE 与 AVDR；须处理远场低像素唇部遮挡 |
| 62 | **[Sound Bubbles](https://doi.org/10.1038/s41928-024-01276-z) & [RealSSA](https://arxiv.org/abs/2610.32749)** | Sound Bubbles 6 麦耳机（1/1.5/2 m 半径）；RealSSA 视听 | 仿真与真机录制结合（RealSSA 含 1–5 近 + 10–15 远干扰） | 16 kHz；覆盖距控气泡与复杂多人 AV-TSE | **T1/T3**（Sound Bubbles CC0；RealSSA 学术） | 小孔径耳机下远距离分辨退化；RealSSA 克服简单双人视听过拟合 |
| 63 | **VoxCeleb2** | 单声道音轨 + 说话人面部视频 | 野外真实名人访谈与演讲（YouTube 采集） | 16 kHz；约 2,400 h、6,112 说话人、超 100 万条 | **T3**（学术研究许可） | 声纹注册与音视频 TSE 主力预训练底料；野外片段含掌声与背景音乐 |
| 64 | **LRS2 / LRS3** | 单声道音轨 + 唇部对齐视频（25 fps） | 真实电视广播与 TED 演讲视听语料 | 16 kHz；LRS2 ~224 h；LRS3 ~438 h | **T3**（学术签协议，不可免登直下） | 仅凭 LRS2-2Mix 双人干净混音易过拟合，落地前须叠加噪声与遮挡测试 |
| 65 | **[AudioCaps / AudioSet](https://arxiv.org/abs/2308.04437)** | 单声道/立体声通用环境音与事件 | 真实野外通用声音（AudioSet 527 类；AudioCaps 配文本） | 16 / 32 / 48 kHz；AudioSet ~5,800 h；AudioCaps ~51k 条 | **T1/T3**（标注 CC BY 4.0，原视频受平台限制） | 自然语言条件提取（AudioSep/FlowSep）主测基准；常报 SI-SDRi 与 SDRi |
| 66 | **[Full-Duplex-Bench](https://arxiv.org/abs/2503.04721)（[v1.5](https://arxiv.org/abs/2507.23159)）** | 全双工语音大模型实时双向音频流 | 交互式多轮打断、附和与静默停顿评测基准 | 16 / 24 kHz；覆盖抢话、附和与背景干扰 | **T1**（学术开源评测集） | 考核停止延迟（Stop Latency）、Yield/Keep 准确率与重叠态语义保持 |

**跨赛道选型速查：按阵列几何与因果延迟红线反查**

为便于从硬件约束反向锁定验证数据集，下表汇总阵列几何形态与因果延迟红线两套交叉视图：

| 维度与档位 | 典型物理 / 延迟边界 | 核心对应基准 | 关键评测指标与工程注意 |
|---|---|---|---|
| **线阵 / 嵌套线阵（ULA）** | 4～15 麦，间距 2～32 cm | CHiME-5/6、MISP、LOCATA（DICIT）、ACE、dEchorate、RealMAN | 注意 $180^\circ$ 前后镜像与端射主瓣展宽 |
| **桌面圆阵（UCA）** | 6～8 麦，$r=4.25$～$10\ \mathrm{cm}$ | SMS-WSJ、LibriCSS、NOTSOFAR-1、AMI、AliMeeting、REVERB、CAV3D | $360^\circ$ 无前后模糊，重点查高重叠连续分离 |
| **球阵与 FOA/HOA** | 4 麦四面体至 32 麦球阵 | LOCATA（Eigenmike）、STARSS22/23、STAIRS26、L3DAS、Motus、OpenAIR | 关注低频球谐求逆白噪放大与三维距离误差 |
| **大通道平面 / 螺旋阵** | 16～231 麦二维阵 | DEMAND、RealMAN、Pyramic、MIRACLE、FAN-01、BTU B1–B12 | 关注 PSF 旁瓣抑制、去对角与旋转多普勒解调 |
| **穿戴眼镜、助听与体导** | 4～7 麦头戴/耳背或体导 | EasyCom、SPEAR、Aria AEA、Clarity CEC、CHiME-9 ECHI、Vibravox、Hearpiece | 头部散射流形、堵塞效应与佩戴者自语音干扰 |
| **异步分布式与机器人** | 跨设备晶振或强自噪声 | LibriWASN、DiPCo、ASN-UPB、DREGON、AIRA、RoboHEARD | 必须实测盲 SRO 补偿或 −15 dB 级非平稳自噪 |
| **超低延迟档（$\le 5\ \mathrm{ms}$）** | 助听器开放耳道因果红线 | Clarity CEC1–3、Denk Hearpiece 通透评测 | 须采用 2～4 ms 过采样 WOLA 或短窗，报 HASPI/HASQI v2 |
| **实时通话档（10～40 ms）** | AEC $\le 20\ \mathrm{ms}$；ECHI $\le 20\ \mathrm{ms}$；DNS $\le 40\ \mathrm{ms}$ | AEC Challenge、CHiME-9 ECHI、DNS 1–5、Full-Duplex-Bench | 报 AECMOS、P.835、WAcc 与停止延迟，核查 OS 抖动 |
| **流式块处理档（32 ms～1 s）** | 有限前瞻流式分离与日志 | LibriCSS 流式轨、RealSSA、CHiME-8 MMCSG | 绘制延迟—性能帕累托前沿，防长流状态漂移与换号 |
| **离线会议与计量档** | 无因果约束，允许全句迭代 | CHiME-6/7/8 DASR、NOTSOFAR-1、AMI、AliMeeting、URGENT、BTU | 离线高分不宜不加标注直接充当端侧实时指标 |

**核心开源软件与工具库**（版本动态、API 变更与上游仓治理见[活体生态年鉴 §4.1](../ecosystem/frontiers.md#sec-4-1)）：

| 开源库 | 源码许可证 | 核心能力与对应章节 | 工程选型提示 |
|---|---|---|---|
| `pyroomacoustics` | MIT | 镜像法/射线追踪房间仿真与基础 DOA/波束（§2.4、§4、题 16） | 房间仿真原型首选；不代表目标板卡实时性 |
| `Acoular` | BSD-3-Clause | 声学成像 CSM、DAS、CLEAN-SC、DAMAS 与标定（[专题Ⅰ](12_acoustic-imaging.md)） | 调用前核对 `steer_type` 与灵敏度校准口径 |
| `doatools` | MIT | 阵列流形、差分共阵、MUSIC/ESPRIT 与稀疏 DOA（§3.3、§4） | 调用前核对坐标轴序与角度零点 |
| `nara_wpe` | MIT | NumPy/PyTorch 多通道 WPE 盲去混响参考实现（§7） | 注意离线与在线接口 `delay` 实读帧号差异 |
| `pyfar` / `libmysofa` | MIT / BSD-3-Clause | 扫频反卷积与 AES69 SOFA HRTF 轻量化读取（§2.4、[专题Ⅲ](14_spatial-wearable-arrays.md)） | 入库前先对齐 SOFA 与本书平面阵坐标系 |
| `pb_bss` / `ESPnet` / `SpeechBrain` | MIT / Apache-2.0 | 统计空间混合（cACGMM/GSS）、多通道分离与识别流水线（§5.9、§8、§15） | 源码许可与预训练权重协议须分开核查 |
| `pyannote.audio` | MIT（源码） | 神经说话人日志、VAD 与声纹流水线（[专题Ⅳ](15_target-extraction-diarization.md)） | 预训练权重多为 CC BY 4.0 或门控条款 |
| WebRTC AEC3 / Silero VAD | BSD-3-Clause / MIT | 工业级实时 AEC3/NS/AGC 与轻量 VAD（§6.8） | 区分现行维护版本与已停更的旧版 `py-webrtcvad` |

**核心会议**：ICASSP、Interspeech、WASPAA、IWAENC、HSCMA、DCASE Workshop。

**主流期刊**：*IEEE Transactions on Audio, Speech and Language Processing*（TASLP）、*IEEE JSTSP*、*JASA*、*Speech Communication*。

**公开挑战赛与技术演进脉络**：CHiME 系列长期聚焦远场多说话人与多通道语音识别，DCASE 聚焦声事件检测与空间定位，REVERB 与 ICASSP DNS/AEC 聚焦去混响、增强与全双工回声消除。关于近年赛事赛历（如 CHiME-9/10、DCASE 最新赛道与 URGENT 演进），请直接查阅按季度滚动维护的**[活体生态年鉴 §1.1](../ecosystem/frontiers.md#sec-1-1)**。下表梳理经典技术演进主干：

| 年代 | 代表性里程碑 |
|---|---|
| 1940～1960 年代 | 雷达与声呐阵列处理奠基（Bartlett 常规波束扫描） |
| 1969～1972 | Capon 最小方差无失真谱估计（1969）；Frost 时域线性约束自适应波束（1972） |
| 1979～1982 | Allen & Berkley 矩形房间镜像声源法（1979）；Griffiths & Jim 广义旁瓣相消器 GSC（1982） |
| 1986～1989 | MUSIC（1986）与 ESPRIT（1989）子空间超分辨测向；1990 年代 Elko 系统化差分阵列 |
| 2001～2010 | Brandstein & Ward、Benesty 等专著成型；Nakatani 等提出 WPE（2010）；Pal & Vaidyanathan 提出嵌套阵（2010） |
| 2011～2018 | 首届 CHiME 挑战赛（2011）；消费级多麦音箱普及（2014）；掩码统计波束与 GSS 成为远场强基线 |
| 2019 以来 | 深度学习定位、全神经复谱分离、条件目标提取、阵列无关前端与全双工语音大模型前端协同演进 |

<a name="sec-17-3"></a>

### 17.3 动态仿真训练基建、Sim-to-Real 鸿沟、评测陷阱与前沿导航

2024 年以来的九大前沿研究方向、CHiME / DCASE 赛历、开源库版本及硬件 BOM 追踪属于快变生态层（Layer 4），统一外置维护于 **[活体生态年鉴 §1.2](../ecosystem/frontiers.md#sec-1-2)**，深入复现边界见[源码复现研究手册](../codes/chapters/ch00/research/04_source_reproduction.md#appendix-b-reproduction)与[语音分离研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md)。本节聚焦三条长期稳定的训练与评测工程基础设施：动态在线多通道仿真流水线、Sim-to-Real 量化鸿沟与实录混合配方、以及评测十大常见陷阱，并在末尾保留置换对称原理以承接 [E17-09](#e17-09)。

**工业级动态在线混音与多通道 RIR 仿真流水线**

固定离线生成的小规模合成训练集极易让深度模型记住特定房间的早期反射指纹或固定说话人组合。工业界多通道前端训练普遍采用**动态在线混音（Dynamic Mixing）**：每个训练步即时抽取互不重叠的干声、实测或镜像法 RIR、多通道噪声与硬件退化扰动，同时严格按物理房间和说话人身份隔离训练、验证与测试划分。

```text
+--------------------+   +--------------------+   +--------------------+
| 干声池 (隔离切分)  |   | RIR 池 (实测+ISM)  |   | 噪声池 (弥散+定向) |
| 按说话人互斥划分   |   | 按物理房间互斥切分 |   | DEMAND/WHAM/真室噪 |
+---------+----------+   +---------+----------+   +---------+----------+
          |                        |                        |
          +------------+-----------+                        |
                       v                                    v
         +------------------------------------------------------+
         | 在线多通道卷积与双口径参考标签生成                   |
         |  - 主峰对齐: 记录直达波延迟, 扣减 FIR 群时延偏置     |
         |  - 双参考: 消声干声 s_dry vs 0~50 ms 早反 s_early    |
         +--------------------------+---------------------------+
                                    v
         +------------------------------------------------------+
         | 动态退化与硬件非理想注入 (按概率随机采样)            |
         |  - 随机 SNR / DRR   - 功放非线性削波与 AGC / DRC     |
         |  - 跨设备 SRO 漂移  - 通道幅相失配与随机坏麦置零     |
         +--------------------------+---------------------------+
                                    v
         +------------------------------------------------------+
         | 多拓扑随机抽样 + 通道置换增广 -> 训练批次张量        |
         +------------------------------------------------------+
```

构建上述流水线时需守住四项工程细则：第一，**严格互斥切分**，不仅说话人身份跨划分不重叠，物理房间（例如 BUT ReverbDB、ACE、Arni 的同室多测点）与噪声长录音文件也必须整室、整段归属同一划分；第二，**同步对齐直达峰**，卷积后须依据参考麦 RIR 主峰精确对齐监督标签，避免模型被迫耗费感受野去学习无意义的分数延迟偏移；第三，**显式注入非理想退化**，在实测或 `gpuRIR` 卷积后按比例叠加 $\pm 1\text{–}3\ \mathrm{dB}$ 幅度失配、$\pm 5^\circ\text{–}15^\circ$ 相位扰动、扬声器软削波、跨设备 SRO 频偏及单通道随机置零（模拟坏麦与手掌遮挡）；第四，**平衡多态样本比例**，在 AEC、TSE 与分离任务中保留足量单讲、双讲、零重叠与目标沉默样本，防止模型在静默段或单人段发散。

![图262：多通道实时动态仿真训练管线与硬件非理想注入流程](../figures/fig262_dynamic_multich_sim_training_flow.png)

图 262 梳理动态在线多通道仿真训练基建的完整数据流。互斥三源池经实时卷积叠加幅相失配、削波、SRO 漂移与坏麦扰动，生成 $s_{\mathrm{dry}}$ 与 $s_{\mathrm{early50}}$ 双口径标签并衔接真录微调。

**Sim-to-Real 量化鸿沟与实录混合配方准则**

按物理保真度可将多麦语料分为三个层级：**L1 纯真实实录**保留真实嘴部辐射、头动遮挡、阵元失配与扬声器非线性，但缺少样本级干声真值；**L2 半合成桥接层**依托真室重播或实测 RIR/ATF 卷积，典型代表有 LibriCSS、NOTSOFAR-1 千小时实测 ATF 与 EARS-Reverb；**L3 纯几何仿真**以鞋盒镜像法（ISM）为主，适合消融与冷启动预训练，但在阵元理想化、刚性平墙、点源假设、零非线性与零 SRO 五个环节存在显著失配。

[RealMAN（NeurIPS 2024）](https://arxiv.org/abs/2406.19959) 表 4 在同一套 32 麦真实阵列实录测试集上给出了极具警示意义的 Sim-to-Real 量化反转证据：

| 32 麦真录测试场景 | SpatialNet 训练数据来源 | SI-SDR（dB ↑） | WB-PESQ（↑） | DNSMOS-OVR（↑） | 中文 ASR CER（% ↓） | 工程诊断结论 |
|---|---|---:|---:|---:|---:|---|
| 真实静态说话人 | 未处理（原始单麦） | −9.8 | 1.15 | 1.51 | **19.9%** | 真实远场强噪原始基线 |
| 真实静态说话人 | 纯仿真数据训练 | **−2.6** | 1.38 | 1.89 | **26.5%** | 降噪分数上升，却因流形失配导致 CER 反向恶化 6.6 个百分点 |
| 真实静态说话人 | RealMAN 真实录音训练 | **+6.1** | **2.10** | **2.62** | **16.0%** | SI-SDR 较仿真训练净升 8.7 dB，CER 大幅下降 10.5 个百分点 |
| 真实动态移动说话人 | 仿真训练 vs 实录训练 | −2.7 vs **+3.8** | 1.30 vs **1.90** | 1.78 vs **2.52** | ~30.2% vs **21.5%** | 移动声源叠加真室散射时，纯仿真模型的性能断崖进一步扩大 |

据此可确立工业界通用的**两阶段混合训练配方**：阶段一以 L3 动态仿真（混入 20%～40% L2 实测 RIR 与真实多通道背景噪，并施加强阵元幅相与坏麦扰动）完成冷启动预训练，建立稳定的空间几何归纳偏置；阶段二切入 L1 真录或 L2 目标硬件实测 ATF 数据做低学习率微调，并保持一定比例的仿真防遗忘样本。在多阵型迁移任务中，优先结合几何无关前端与解析统计波束（如掩码估计解耦 MVDR/GSS），或保留低置信度平滑回退解析波束的通道。

**评测十大常见陷阱清单**

跨论文横向对比或开展内部版本验收时，下表十类评测失误最为频发，发布指标前建议逐条核销：

| 序号 | 常见评测陷阱 | 典型误导后果 | 规范自查与修复做法 |
|---:|---|---|---|
| 1 | **Oracle 掩码或理想真值混入主榜** | 借真实 DOA、理想干声 VAD 或 Oracle 噪协方差虚增 5～15 dB 增益 | 主结果严格零 Oracle 盲跑；Oracle 仅作理论上限单独标注 |
| 2 | **说话人、RIR 或噪声跨划分泄露** | 验证/测试虚高，上线换房间或换人即明显掉点 | 按说话人 ID、物理房间 ID 与原始长噪声文件三级严格互斥切分 |
| 3 | **去混响早反射与干声参考口径混用** | 保早去晚的 WPE 在干声口径下 SI-SDR 常为负，引发误判 | 并行汇报 $\mathrm{SI\text{-}SDR}_{\mathrm{dry}}$、$\mathrm{SI\text{-}SDR}_{\mathrm{early50}}$、无参考 SRMR 与 WER |
| 4 | **实时因子 RTF 误除窗长或乘通道数** | 把 $32\ \mathrm{ms}$ 窗长当分母使 RTF 看似缩半，掩盖真实超期丢帧 | RTF 严格按单次新增音频的**帧移时长 $H/f_s$** 计算，并附 p99 尾延迟 |
| 5 | **高 DNSMOS / BAK 掩盖 ASR WER 崩坏** | 过激降噪或生成式模型压低底噪却产生音素幻觉，识别字错率反升 | 客观增强分必须绑定下游冻结 ASR 的 WER/CER 或 WAcc 联合门控 |
| 6 | **单看 ERLE 或 DNSMOS 评估 AEC** | 清晰漏回声在单路 DNSMOS 中可能获高分，双讲剪切被单讲 ERLE 掩盖 | 采用三路 [AECMOS](https://arxiv.org/abs/2110.03010)（拆报 DT Echo/Deg）并配合 ITU-T P.340 双讲衰减 |
| 7 | **DER 混用 collar 口径或忽略重叠段** | `0.25 s` 宽容边与忽略重叠可让同一系统 DER 账面骤降一半 | 强制声明 `collar`（0 s 或 0.25 s）及是否评估重叠语音段 |
| 8 | **跨系统对比 WER 未锁定同一 ASR 与文本规范** | 把更强后端语言模型或标点清洗红利错记到前端阵列算法头上 | 固定同一 ASR 权重、解码参数与 [MeetEval](https://arxiv.org/abs/2307.11394) / `chime-utils` 规范化 |
| 9 | **混比动态混音（DM）分数或静音帧过滤口径** | 静态集与 DM 集直接排名，或 DOA 评测漏报静音帧筛选条件致 MAE 差 2～3 倍 | 同表对齐数据增广版本、重叠档位与活跃语音帧门限 |
| 10 | **离线非因果刷榜分数冒充端侧实时能力** | 双向全局注意力模型无法满足 5～20 ms 通话/助听红线却误导立项 | 明确标出算法前瞻、STFT 窗移总延迟、参数量与目标芯片实测 RTF |

**置换对称前端原理（承接 E17-09）**

除数据配方外，面向未知阵型的神经前端还依赖架构级对称约束。代表性跨设备积木 **变换—平均—拼接（TAC）**（Luo 等，[ICASSP 2020](https://arxiv.org/html/1910.14104v3)）使跨通道均值满足置换不变性、逐通道输出满足置换等变性，但增减或复制通道仍会改变均值权重（手算与变长补零掩码陷阱见 [E17-09](#e17-09)）。

<a name="sec-17-4"></a>

### 17.4 常见问题与调试指南

> **按耳朵听到的坏现象一键反查**：如果你手头正听着异常音频（声音发闷、回声返啸、1.25 秒周期变哑、铁桶梳状、水泡音、词首被切等），可直接打开 **[听感坏现象一键反查排错速查卡](../solutions/cheatsheets/symptom_troubleshooting.md)**，从 13 类听觉症状直达物理根因、听诊室与纯 NumPy 微玩具。

工程联调中常遇到“代码跑通无报错，听感或指标却全面退化”。面对级联多麦链路，最有效的纪律是**上游优先排障**：先核查硬件削波、极性与时钟同步，再逐级向下排查 AEC、WPE、DOA 与波束参数，因为下游算子无法挽救上游已经造成的物理失真。

下面用 [E17-13](#e17-13) 的免提全链路能量账直观说明为何不能颠倒顺序：设参考麦目标语音功率 $P_{\mathrm{tar}}=1.0$，初始总干扰 $10.5$（远端回声独占 $10.0$、晚期混响 $0.50$、底噪 $0.01$），基准 $\mathrm{SINR}=-10.2\ \mathrm{dB}$：

| 排障路径 | 残余回声 | 残余混响 | 底噪 | 输出 SINR（dB） | 关键诊断启示 |
|---|---:|---:|---:|---:|---|
| 原始单麦输入 | 10.0 | 0.50 | 0.010 | −10.2 | 远端回声占总干扰 $95\%$ |
| 错误：跳过 AEC，仅调 WPE + 双麦波束 | 10.0 | 0.05 | 0.005 | −10.0 | 混响压至 $1/10$，总 SINR 仅涨 $0.2\ \mathrm{dB}$ |
| 正确第 1 级：先修好 20 dB 线性 AEC | 0.10 | 0.50 | 0.010 | +2.2 | 单步跃升 $+12.4\ \mathrm{dB}$，混响转为主矛盾 |
| 正确第 2～3 级：再串 MIMO-WPE + 四麦 MVDR | 0.025 | 0.025 | 0.0025 | +12.8 | 较错误路径净高 **$22.8\ \mathrm{dB}$** |

顺着这条能量账本，图 178 将麦克风阵列系统的排障流程固化为全书统一的**六级上游优先决策树**：

![图178 麦克风阵列系统六级上游优先排障决策树](../figures/fig178_upstream_first_troubleshooting.png)

读图 178 时按“**从上到下逐关过筛，遇红箭头立刻横跳处置**”两步操作：左侧 01～06 六个关卡依次检查硬件/ADC 削波与极性反相、采样率漂移 SRO 与参考时延、AEC 线性收敛与非线性残余、WPE 保护间隔与早反保护、DOA 标定与导向失配、波束对角加载与后置降噪；确认当前关正常后才沿绿箭头下行，异常则按右侧红箭头闭环修复后再复测。

下面按图 178 的六级顺位展开十二类高频故障的定位与修复细则：

**第 1 级 · 硬件 / ADC 削波与极性反相**

一分钟自检——**绿线**：各通道峰值 $<-1\ \mathrm{dBFS}$、零滞后互相关为正且声腔垫圈密封完好；**红线**：满幅平顶削波、单通道反相负相关或低频腔体漏气串音。异常优先降 **PGA** 增益、校 TDM 极性与排查声学漏气。

1. **PDM / TDM 数字阵列满幅尖啸、直流饱和或声道错位** → 依次排查总线时序与偏置：① PDM 麦 `L/R` 选通脚接反或上下时钟边沿错配引起双路混叠；② TDM 帧同步（`FSYNC`）极性、字长（16/24/32 bit）或时隙错位 1 bit 导致符号位翻转爆音；③ 采集首级漏加高通去直流滤波器引起偏置漂移与定点饱和；同步降 **PGA** 增益留足余量（低于 $-1\ \mathrm{dBFS}$）并核对零滞后互相关极性（详见 §10.2）。
2. **MEMS 差分阵 / 超指向低频完全失去指向性** → 优先排查整机结构中的**硅麦声学密封垫圈是否漏气**。差分阵与低频超指向依赖相邻拾音口之间微小的气压相位差；一旦防尘网或橡胶垫圈密封不严造成内腔声学短路串音，低频相位差瞬间拉平，波束零陷消失且自噪声剧烈放大（详见 §5.4、§10.2）。

**第 2 级 · 采样率漂移 SRO 与参考时延**

一分钟自检——**绿线**：跨设备相对偏移 $|\rho_{\mathrm{sro}}| < 5\ \mathrm{ppm}$、驱动 `xrun` 丢块计数为 $0$ 且参考缓冲对齐；**红线**：麦间相位斜率持续漂移、出现 `xrun` 丢块跳变或逆变换音量周期起伏。异常优先切统一主时钟、启分数重采样与对齐参考缓冲。

3. **多麦录音各通道逐渐错位** → 先区分恒定初始触发时差、偶发驱动 `xrun` 丢帧与跨晶振采样率偏移（$\rho_{\mathrm{sro}}$）。单机多麦应由同一硬件主时钟统一驱动同步采样；多台无共享时钟设备须持续估计 $\rho_{\mathrm{sro}}$ 并施加分数延迟重采样。PDM 与 TDM 仅是板级串行传输协议，不能自动消除独立设备间的晶振漂移（详见 §10.2）。
4. **实时 AEC 在静止房间突然出现短促回声** → 对照驱动 `xrun` 日志、帧计数与队列水位。若一侧丢块后样本紧排，参考与采集的相对延迟会跳变一个块长；若填零维持采样时间轴，则排查短时无效数据造成的自适应异常（见 [§10.2.1](10_engineering-practice.md#sec-10-2-1) 与 [§6.4](06_aec.md#sec-6-4)）。
5. **STFT 逆变换后音量周期起伏** → 检查合成端是否逐样点除以分析窗与合成窗的重叠乘积和。周期 Hann 双窗在 $50\%$ 重叠（$H=N/2$）下稳态窗积和落在 $[0.5,1]$，当 $N$ 被 $4$ 整除时固定增益峰谷差约 $6.0\ \mathrm{dB}$；改用周期平方根 Hann 配 $H=N/2$，或周期 Hann 配 $H=N/4$ 即可实现恒定重建（详见 [§0.2.4](00_math-foundations.md#sec-0-2-4) 与 §2.5）。

**第 3 级 · AEC 线性收敛与非线性残余**

一分钟自检——**绿线**：远端单讲稳态线性 $\mathrm{ERLE}$ 达到 $10$～$15\ \mathrm{dB}$ 以上且参考与采集块时延偏差 $\le 2\ \mathrm{ms}$；**红线**：单讲 $\mathrm{ERLE} < 10\ \mathrm{dB}$、双讲发散或扬声器功放谐波削波。异常优先扩抽头盖回声尾、校参考取点与启用非线性 RES。

6. **AEC 残余回声较大或双讲发散** → 按信号流顺序核查：数字参考取点是否漏掉系统音效或后级 EQ、参考与采集块时延是否对齐、扬声器是否发生非线性饱和削波，以及自适应滤波器抽头总长是否覆盖主要回声尾长。若线性段已收敛而残余仍带明显远端谐波失真，再调整[非线性残余抑制（RES/NLP）工作点](06_aec.md#sec-6-5)或评估学习型 AEC；WebRTC AEC3 架构排查对照 [§6.8](06_aec.md#sec-6-8)。

**第 4 级 · WPE 保护间隔与早反保护**

一分钟自检——**绿线**：保护延迟时长 $\Delta H/f_s$ 落在 $20$～$50\ \mathrm{ms}$（约 $\Delta=2$～$6$ 帧，避开早期反射）且静音帧功率下界 $\varepsilon_{\mathrm{dl}} > 0$；**红线**：$\Delta$ 过小伤及直达声与辅音，或静音段底噪突然抬升。异常优先增大 $\Delta$ 保早反并设功率下界 $\varepsilon_{\mathrm{dl}}$ 防病态求逆。

7. **去混响后直达语音发闷、辅音削弱或静音段底噪突然抬升** → 首先核查预测保护延迟 $\Delta$ 是否过小（例如 $\Delta=1$ 会连带抵消有益早期反射，见图 23 与题 11）；其次核查时变功率估计的正则下界 $\varepsilon_{\mathrm{dl}}$，防止静音帧病态求逆引起首字或暂停段底噪冲高；最后确认帧长、抽头阶数 $K$ 与迭代轮数匹配房间混响尾长（详见 §7.2、§7.3）。

**第 5 级 · DOA 标定与导向失配**

一分钟自检——**绿线**：快拍数满足未中心化 $L \ge M$、中心化减均值 $L > M$（工程建议 $L \ge 2M$）、协方差条件数受控且主峰落在物理有效角域；**红线**：镜像假峰压过主峰、通道幅相误差超 $\pi/8$ 或阵元公差失配。异常优先重测幅相标定、分辨镜像混叠并核对相对传递函数 $\vec h_{\mathrm{rtf}}$。

8. **MUSIC 没有峰或峰位剧烈抖动** → 先查样本协方差矩阵秩与二范数条件数：未中心化二阶矩在快拍数 $L<M$ 时必然奇异，减均值中心化后在 $L\le M$ 时必然奇异；再核对源数 $K$ 与噪声子空间特征值台阶，并排查强墙面镜面反射与直达声相干。前后向空间平滑仅适用于具备平移不变子阵的规则几何（如 ULA），且会折损孔径（详见 §2.5、§4.6）。
9. **GCC-PHAT 峰位在离散时延格点间跳变** → 常见原因是缺少亚采样时延细化或互相关网格过粗，也可能是强反射峰压过直达峰（图 13）。图 12 采用 16 倍频域互谱补零插值，工程上可按算力选用时域插值或频域加权相位斜率拟合（详见 §4.2）。
10. **SRP-PHAT 出现镜像假峰** → 区分三类根源，不要一概归咎于阵元间距过大：① **几何不可辨识**：ULA 存在前后/锥面歧义，平面阵存在上下半球镜像，拓宽带宽无法消除（§3.1）；② **空间混叠**：联立核对最高频率、麦距与转向角，超过半波长后仍需定量验算当前角是否生出可见栅瓣（§2.6 与题 2）；③ **多径反射**：结合墙面几何与遮挡判断虚源峰，仅在具备真实安装先验时才收窄扫描角域。
11. **仿真很好、实测很差** → 采用控制变量法在仿真中逐项注入阵元位置公差、幅相失配、外壳散射、频响起伏、$\rho_{\mathrm{sro}}$ 与扬声器非线性，定位主导退化项。物理毫米容差应由最高工作频率允许的相位误差上限（如 $\pi/12$ 或 $\pi/8$）反推，并在多方位多距离点复核标定结果。

**第 6 级 · 波束对角加载与后置降噪**

一分钟自检——**绿线**：目标方向无明显失真且白噪声增益 $\mathrm{WNG} \ge 0\ \mathrm{dB}$；**红线**：目标自相消发闷、低频 $\mathrm{WNG} < 0\ \mathrm{dB}$ 伴随底噪暴涨或后置音乐噪声。异常优先改用迹相对加载 $\alpha_{\mathrm{dl}}$、净化 $\mathbf R_{nn}$ 与调优后置谱平滑系数。

12. **波束输出目标失真或超指向底噪暴涨** → 若目标发闷失真，先查 DOA、相对传递函数 $\vec h_{\mathrm{rtf}}$ 与幅相标定是否自洽，再排查目标语音是否泄漏进噪声协方差导致目标相消，强混响室内应核查是否需把平面波导向切换为早期反射 $\vec h_{\mathrm{rtf}}$（§5.3、§5.9）。若超指向输出底噪很大，重点核查 WNG 与弥散相干矩阵条件数，改用迹相对对角加载 $\alpha_{\mathrm{dl}}$ 或显式 WNG 下限约束，并调优后置谱平滑系数控制音乐噪声（§5.3、§5.4）。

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
| $\vec w_{\mathrm{SD}}=\dfrac{\mathbf{\Gamma}^{-1}\vec a}{\vec a^H\mathbf{\Gamma}^{-1}\vec a}$ | 超指向波束权重：无失真约束下最小化各向同性弥散噪声（相干矩阵 $\mathbf{\Gamma}$）输出功率 | §5.4 |
| $\vec w_{\mathrm{MVDR}}=\dfrac{\mathbf R_{nn}^{-1}\vec a}{\vec a^H\mathbf R_{nn}^{-1}\vec a}$ | 最小方差无失真响应（MVDR）波束权重 | §5.3 |
| $\vec w_{\mathrm{LCMV}}=\mathbf R^{-1}\mathbf C(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1}\vec f$ | 线性约束最小方差波束（式(5-11)）：$\mathbf C^H\vec w=\vec f$ 指定响应 $g_k=\vec w^H\vec c_k$ 须取共轭 $f_k=g_k^*$ | §5.5 |
| $\vec w_{\mathrm{SDW}}=(\mathbf R_{ss}+\mu\mathbf R_{nn})^{-1}\mathbf R_{ss}\vec e_r$ | 语音失真加权多通道维纳滤波（式(5-13)）：$\mu>0$ 调节降噪与失真折中，估计参考通道 $r$ 的目标声像 | [§5.5.1](05_beamforming.md#sec-5-5-1) |
| $y_{\mathrm{GSC}}=\vec w_q^H\vec x-\vec w_a^H\mathbf B^H\vec x$ | 广义旁瓣相消器（GSC）用固定无失真支路 $d=\vec w_q^H\vec x$ 减去阻塞自适应支路 $y=\vec w_a^H\mathbf B^H\vec x$（$\mathbf B^H\vec a=\vec 0$）；收敛时等价于对应 LCMV | §5.6 |
| $\hat{\vec w}[n+1]=\hat{\vec w}[n]+\mu\dfrac{e[n]\vec x[n]}{\|\vec x[n]\|_2^2+\varepsilon_{\mathrm{nlms}}}$ | NLMS 自适应回声抵消更新（式(6-3)，$e[n]=d[n]-\hat{\vec w}^\top[n]\vec x[n]$）；理想无噪收缩需 $0<\mu<2$，小能量帧由 $\varepsilon_{\mathrm{nlms}}>0$ 保护 | §6.1 |
| $\mathrm{ERLE}=10\log_{10}(E_y/E_e)$ | 远端单讲窗口 $\mathcal W$ 内的纯回声功率衰减（式(6-15)，$E_y$ 为纯回声能量，$E_e$ 为残余回声能量） | [§6.9](06_aec.md#sec-6-9) |
| WPE 预测模型，见式(7-1) | 用带保护间隔 $\Delta$ 的过去频域帧线性预测晚期混响；完整表达式在表后展开 | §7.1 |
| $\mathcal L_{\mathrm{PIT}}=\min_{\pi\in\mathcal S_K}\sum_{c=1}^K \mathcal L(\hat s_c,s_{\pi(c)})$ | 置换不变训练（PIT）损失（式(8-28)）；掩码统计波束按软掩码 $\gamma[k,\ell]$ 加权累加估计 $\mathbf R_{\mathrm{tar}}[k],\mathbf R_{\mathrm{int}}[k]$（式(8-22)） | §8.1、§8.4 |
| $\hat{\vec s}_t^-=\mathbf F\hat{\vec s}_{t-1},\ \mathbf P_t^-=\mathbf F\mathbf P_{t-1}\mathbf F^\top+\mathbf Q$；$\mathbf K_t=\mathbf P_t^-\mathbf H^\top(\mathbf H\mathbf P_t^-\mathbf H^\top+\mathbf R_{\mathrm{obs}})^{-1}$；$\hat{\vec s}_t=\hat{\vec s}_t^-+\mathbf K_t\vec\nu_t,\ \mathbf P_t=(\mathbf I-\mathbf K_t\mathbf H)\mathbf P_t^-$ | 卡尔曼滤波（KF）五步递推（式(9-3)～式(9-7)）；圆周方位角新息 $\vec\nu_t$ 须先角度折叠，有限精度下宜采用 Joseph 对称更新 | §9.2 |
| PHD 强度递推，见式(9-20) | 概率假设密度（PHD）多目标强度函数的预测与贝叶斯更新；完整积分式在表后展开，进阶推导见[分离与追踪进阶手册 §3.3](../deep-dives/separation-tracking-advanced.md#sec-3-3) | §9.3 |
| $\rho_{\mathrm{sro}}=\dfrac{f_d-f_s}{f_s},\ \Delta t(T)\approx\rho_{\mathrm{sro}} T$；<br>$L_{\mathrm{e2e}}=\max_p(L_{p,\mathrm{look}}+L_{p,\mathrm{buf}}$<br>$+L_{p,\mathrm{comp}}+L_{p,\mathrm{sched}}+L_{p,\mathrm{decode}})$ | 异步设备相对采样率偏移，对应式(10-5)，设备率 $f_d=f_s(1+\rho_{\mathrm{sro}})$，引发相位旋转 $2\pi f\rho_{\mathrm{sro}} T$；五项关键路径端到端延迟见式(10-2) | §10.1、§10.2 |
| $\mathrm{SI\text{-}SDR}=10\log_{10}\dfrac{\|\alpha\vec s\|_2^2}{\|\vec e_\perp\|_2^2}$；<br>$e_{\mathrm{mix}}=\sum_j\omega_j e_j,\ S=\max_j e_j$；<br>$R=\max_{\vec\omega\in\mathcal W}\sum_j\omega_j e_j$ | 尺度不变信号失真比，式(8-25)中 $\alpha=\langle\hat{\vec s},\vec s\rangle/\|\vec s\|_2^2$；多场景选型分层均值 $e_{\mathrm{mix}}$、区间最坏风险 $R$ 与逐场景风险 $S$（式(11-9)～(11-10)） | §8.5、§10.5、§11.5 |
| $b_i=\vec{w}_i^H\hat{\mathbf{R}}\vec{w}_i$，$\vec{b}=\mathbf{P}\vec{q}+\vec{b}_n$（$\vec{q}\ge\vec{0}$）；CMF：$\min_{\vec q\ge 0}\|\hat{\mathbf R}-\mathbf A\operatorname{diag}(\vec q)\mathbf A^H\|_F^2$ | 互谱矩阵（CSM）扫描功率图、不相关源点扩散正向模型（DAMAS / NNLS）及 CMF 直接拟合目标（式(12-17)，空间功率图不等于增强音频波形） | §12.3～§12.5、§12.7 |
| 单路（$Q=1$）：$z_u=\vec f_u^H\vec x_u,\ \hat d_u=\vec f_u^H\vec x_u+\vec g_u^H\vec z_{-u}$；一般 $Q$ 维：$\vec z_u=\mathbf F_u^H\vec x_u,\ \tilde{\vec x}_u=\mathbf T_u^H\vec x$ | 分布式节点 DANSE 局部压缩广播与接收融合（式(13-7)、式(13-12)）；逼近集中式维纳解须满足同步采样、无丢包缺口及连通拓扑 | §13.5、§13.9 |
| $\psi=1-\dfrac{\|\bar{\vec I}_a\|_2}{c\bar E}$，$\psi\in[0,1]$ | FOA 时间平均有功声强 $\bar{\vec I}_a=\mathbb{E}[\vec I_a]$ 与平均声能密度 $\bar E=\mathbb{E}[E]$ 定义的 DirAC 扩散度；多同频反向源干涉会出现 $\psi\to 1$ 幻象扩散 | [§14.4](14_spatial-wearable-arrays.md#sec-14-4) |
| $\vec w_e^{(t+1)}=\mathbf M_{\mathrm{reg}}^{-1}\mathbf A\mathbf W_\Omega(\vec m_e\odot e^{-\mathrm{j}\vec\phi^{(t)}})$，<br>$\phi_q^{(t+1)}=\angle(\vec w_e^{(t+1)H}\vec a(\Omega_q))$；<br>$f_m=\dfrac{2m+1}{2\tau_{\mathrm{proc}}}$（$m=0,1,\ldots$） | BSM-MagLS 高频交替投影释放绝对相位消除幅度零陷（式(14-18)，低频仍须保 ITD）；主动通透同极性叠加的周期梳状陷波频率（式(14-27)） | [§14.6](14_spatial-wearable-arrays.md#sec-14-6)、[§14.10](14_spatial-wearable-arrays.md#sec-14-10) |
| $\mathcal L_{\mathrm{dual}}=-\mathrm{SI\text{-}SDR}(\hat{\vec s},\vec s_{\mathrm{ref}})$（发声）或 $10\log_{10}\!\bigl(1+\|\hat{\vec s}\|_2^2/E_{\mathrm{floor}}\bigr)$（沉默）；$\mathrm{WNG}=\dfrac{8}{3}\sin^2(\phi_1/2)$ | 双态损失解决目标沉默段 SI-SDR 的 $0/0$ 奇异（式(15-6)）；三麦近场距离气泡白噪声增益（式(15-17)，$\phi_1$ 为球面波曲率滞后，微孔径下 $\mathrm{WNG}\propto d^4$） | [§15.2](15_target-extraction-diarization.md#sec-15-2)、[§15.3](15_target-extraction-diarization.md#sec-15-3) |
| $\mathrm{DER}=\dfrac{\sum_t(E_{\mathrm{miss}}+E_{\mathrm{FA}}+E_{\mathrm{conf}}^{(\pi^\star)})}{\sum_t N_{\mathrm{ref}}(t)}$；$m_{c,\ell}^{\mathrm{tar}}=\gamma_{c,\ell}\prod_{j\ne c}(1-\gamma_{j,\ell})$ | 说话人日志误差率（需正的参考总时长，虚警高时可超 $100\%$，见式(15-23)～(15-24)）与简化 GSS 的目标独讲权重（式(15-27)），降低双讲帧对目标协方差污染；条件独立时乘积即联合概率 | [§15.4](15_target-extraction-diarization.md#sec-15-4)、[§15.5](15_target-extraction-diarization.md#sec-15-5) |

上表中两组带多维求和或积分号的表达式单独在下方展开，以便在窄屏与印刷版面看清共轭及积分变量；此处沿用全书 `N1–N10` 统一记号，不重复赋予附录公式编号。

**WPE 预测模型（对应式(7-1)）**：按全书 STFT 唯一下标 $[k,\ell]$（频点 $k$、帧 $\ell$），求和项利用保护延迟 $\Delta$ 帧之前的 $K$ 帧历史观测线性预测晚期混响，残差 $E[k,\ell]$ 期望保留直达声与早期反射（多通道向量化形式见 [§7.3](07_wpe-dereverberation.md#sec-7-3)）：

$$
X[k,\ell]=E[k,\ell]+\sum_{\tau=\Delta}^{\Delta+K-1}G^*[k,\tau]X[k,\ell-\tau].
$$

**PHD 预测与更新，见式(9-20)**：多声源随机有限集追踪不直接枚举目标排列，而是在状态空间上演化非负强度函数（一阶矩密度）。记留存强度 $s_t(\vec{\xi})=p_S(\vec{\xi})D_{t-1}(\vec{\xi})$、预测先验强度 $D_t^-(\vec{x})=D_{t\vert t-1}(\vec{x})$、检出强度 $u_t(\vec{x})=p_D(\vec{x})D_t^-(\vec{x})$，预测步与更新步分别写为：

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

**1.** 思考题：为什么“双耳拾音 + 自由转头”通常比头部静止不动更容易消除前后方向混淆？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#comp-01">
<summary>查看思路提示与独立解答（卷三 · 综合题 1）</summary>

- **思考切入点**：比较头部微转时，前方声源与后方镜像声源引起的双耳到达时间差（ITD）变化符号是否相同。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#comp-01](../solutions/exercises/ch17.md#comp-01)
</details>

**第 2 章（基础）**

**2.** 手算：考虑间距 $d=3$ cm 的 3 元均匀线阵（ULA），远场窄带声源从 $\theta_0=45^\circ$ 入射，工作频率 $f=2$ kHz。试写出阵列导向矢量，并判断该频率下是否满足全视场无混叠条件；若频率升高至 6 kHz，结果又如何？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#comp-02">
<summary>查看思路提示与独立解答（卷三 · 综合题 2）</summary>

- **思考切入点**：先算出两频点波长并与 $d<\lambda/2$ 对照，再分别检验 $\sin\theta = \sin 45^\circ \pm \lambda/d$ 是否落入实空间 $[-1,1]$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#comp-02](../solutions/exercises/ch17.md#comp-02)
</details>

**3.** 用赛宾公式估算你所在房间的混响时间 $T_{60}$ 与临界距离 $d_c$，并判断距离说话人 3 m 处属于直达声占优区还是混响声占优区。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#comp-03">
<summary>查看思路提示与独立解答（卷三 · 综合题 3）</summary>

- **思考切入点**：先量出房间的容积 $V$ 与六面总表面积 $S$，估取平均吸声系数 $\bar\alpha$ 代入赛宾式与临界距离式，再将 $d_c$ 与 $3\ \mathrm{m}$ 比较。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#comp-03](../solutions/exercises/ch17.md#comp-03)
</details>

**第 3 章（几何）**

**4.** 阅读 `fig_geometries` 生成图 8(e) 的代码：原图为圆周 6 麦加圆心 1 麦（共 7 麦）。保持圆心麦与外环半径 $r$ 不变，将外环改为均匀分布的 7 麦（共 8 麦）。思考：圆心处的这只麦克风为阵列带来了什么新信息？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#comp-04">
<summary>查看思路提示与独立解答（卷三 · 综合题 4）</summary>

- **思考切入点**：分别从差分共阵中新增的径向短基线、平面波相位参考点以及奇数环最大对角孔径三个角度对比 6+1 与 7+1 构型。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#comp-04](../solutions/exercises/ch17.md#comp-04)
</details>

<a name="sec-17-6-2"></a>

#### 17.6.2 定位与波束：第 4、5 章的题 5～8

**第 4 章（定位）**

**5.** 图 12 对应的 `fig_gcc_phat` 目前仅绘出 PHAT 加权互相关曲线，未叠画未加权的普通互相关。请固定同一对观测信号 $x_1,x_2$，对照图 28 或 §4.2 补算普通互相关并在相同搜索窗内比较主峰；随后逐步增大加性噪声功率，记录随机种子、源频谱形态、噪声方差、FFT 点数、亚采样插值倍率与时延误差。对比时应保持相同插值倍率，不宜拿整数格普通互相关直接对比 16 倍频域补零的 PHAT，也不必预设固定“崩溃阈值”。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#comp-05">
<summary>查看思路提示与独立解答（卷三 · 综合题 5）</summary>

- **思考切入点**：关注 PHAT 单位幅值白化在宽带高信噪比频段与极低信噪比纯噪子带上的相反权重效应。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#comp-05](../solutions/exercises/ch17.md#comp-05)
</details>

**6.** 在个人副本的 `fig_doa_spectrum()` 中，将两个等功率独立声源的方位角间距从原图的 $50^\circ$（$-20^\circ$ 与 $+30^\circ$）依次缩小到 $15^\circ$ 和 $8^\circ$，观察 Bartlett、Capon 与 MUSIC 三条空间谱主峰从双峰分离到合并的过程。实验前先定好两源方位角与中心转向角，记录单麦输入信噪比（原设为 20 dB）、快拍数（400 帧）、先验源数（$K=2$）及双峰分辨判据。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#comp-06">
<summary>查看思路提示与独立解答（卷三 · 综合题 6）</summary>

- **思考切入点**：先用 8 元半波长 ULA 的常规 HPBW 与瑞利尺度作标尺（注意离正横按 $1/\cos\theta_0$ 展宽），再观察 Capon 与 MUSIC 何时突破该尺度。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#comp-06](../solutions/exercises/ch17.md#comp-06)
</details>

**第 5 章（波束形成）**

**7.** 手算（导向失配与对角加载实战）：承接[第 5 章 E05-08](05_beamforming.md#e05-08) 未加载 MPDR 目标自消算例并考察对角加载的补救效果。设两麦阵列真实目标导向 $\vec a_{\mathrm{true}}=[1,1]^\top$，目标功率 $\phi_s=10$，白噪声协方差 $\mathbf R_{nn}=\mathbf I_2$（单麦输入 SNR $+10\ \mathrm{dB}$），总观测协方差 $\mathbf R_{xx}=10\vec a_{\mathrm{true}}\vec a_{\mathrm{true}}^H+\mathbf I_2=\begin{bmatrix}11&10\\10&11\end{bmatrix}$。

因相位标定误差，波束器假定导向 $\vec a_{\mathrm{est}}=[1,\mathrm{j}]^\top$（$90^\circ$ 失配）。按加载 MPDR 公式 $\vec w_\varepsilon=\mathbf R_\varepsilon^{-1}\vec a_{\mathrm{est}}/(\vec a_{\mathrm{est}}^H\mathbf R_\varepsilon^{-1}\vec a_{\mathrm{est}})$，其中 $\mathbf R_\varepsilon=\mathbf R_{xx}+\varepsilon\mathbf I_2$。

请分别手算 $\varepsilon=0$ 与 $\varepsilon=10$ 时的权重、真实目标功率响应 $\lvert\vec w_\varepsilon^H\vec a_{\mathrm{true}}\rvert^2$、$\|\vec w_\varepsilon\|_2^2$ 与输出 SNR。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#comp-07">
<summary>查看思路提示与独立解答（卷三 · 综合题 7）</summary>

- **思考切入点**：记加载后对角元 $a=11+\varepsilon$，用 $2\times 2$ 伴随矩阵把 $\vec w_\varepsilon$ 与 $\mathrm{SNR}_{\mathrm{out}}$ 写成 $a$ 的闭式函数，再代入 $\varepsilon=0$ 与 $\varepsilon=10$ 对比。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#comp-07](../solutions/exercises/ch17.md#comp-07)
</details>

**8.** 图 15 对应的 `fig_wng_di()` 展示了六麦均匀圆阵在**对角加载后**的 WNG 与 DI 曲线，未画出未加载原始解与相干矩阵条件数。请保持六麦圆阵拓扑，将半径从 4 cm 分别改为 2 cm 和 8 cm，在同一频率网格上补算弥散噪声相干矩阵 $\mathbf{\Gamma}$ 的二范数条件数，并在矩阵可逆的频点补画未加载超指向解，记录加载量、奇异频点及对应 WNG/DI（奇异时直接记录不可逆，不要用伪逆冒充原解）。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#comp-08">
<summary>查看思路提示与独立解答（卷三 · 综合题 8）</summary>

- **思考切入点**：跟踪 $\kappa d\ll 1$ 低频段 $\mathbf\Gamma$ 趋近全 1 秩一奇异阵时条件数与未加载 WNG 的变化，并权衡增大半径带来的高频混叠前移。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#comp-08](../solutions/exercises/ch17.md#comp-08)
</details>

<a name="sec-17-6-3"></a>

#### 17.6.3 增强、分离与追踪：第 6～9 章的题 9～13

**第 6 章（AEC）**

**9.** 手算（PBFDAF 两分区重叠保存：受约束与无约束循环梯度混叠对比，对应 §6.2.1～§6.2.2 与图 34）：为与 FFT 点数 $N_{\mathrm{FFT}}$ 区分，本题将单分区块长记为 $B$（$N_{\mathrm{FFT}}=2B$）。设 $B=2$、$N_{\mathrm{FFT}}=4$、分区数 $P=2$（总抽头 $L=4$），真实回声路径 $h=[1,0,0,0]$，远端单讲参考 $x=[1,1,0,0]$（两块新输入 $b_0=[1,1]$、$b_1=[0,0]$，负时刻历史 $b_{-1}=[0,0]$），纯回声 $d_0=[1,1]$、$d_1=[0,0]$。

权重初值为零，按式(6-7)未归一化块梯度更新 $\Delta W_{p,m}=\mu E_m\odot X_{m-p}^*$（$\mu=0.5$，$E_m=\operatorname{FFT}_4([0,0,e_m])$）。逐块手算 $m=0,1$ 两块下**受约束 PBFDAF**（将后 $B=2$ 个抽头置零再变回频域）与**无约束 PBFDAF** 的时域权重、预测输出 $\hat y_1$ 与块误差能量 $\|e_1\|_2^2$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#comp-09">
<summary>查看思路提示与独立解答（卷三 · 综合题 9）</summary>

- **思考切入点**：先算出第 $m=0$ 块的 4 点频域梯度逆变换，观察非零混叠项如何落入后 $B=2$ 个非法抽头，再跟踪它对 $m=1$ 块预测输出的影响。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#comp-09](../solutions/exercises/ch17.md#comp-09)
</details>

**10.** 论述题：为什么大多数带动态声源追踪的多麦前端都把多通道独立 AEC 放在自适应波束形成之前（AEC-first），而不是波束形成之后（BF-first）？工程上是否存在例外场景？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#comp-10">
<summary>查看思路提示与独立解答（卷三 · 综合题 10）</summary>

- **思考切入点**：写出波束后端单路 AEC 所面对的等效回声路径 $h_{\mathrm{eff}}(t)=\vec w^H(t)\vec h(t)$，对比时变自适应权重与固定静态波束的差异。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#comp-10](../solutions/exercises/ch17.md#comp-10)
</details>

**第 7 章（去混响）**

**11.** 借助 `fig_wpe` 的合成模型做参数敏感性实验：将 **RIR 指数包络的名义衰减参数**从 0.6 s 分别改为 0.3 s 和 1.0 s，再将保护延迟 `prediction_delay` 从 6 改为 1，其余保持 `prediction_order=10`、`iters=3`。原脚本生成的 RIR 仅截断保留 0.8 s，卷积后的波形又裁剪为 1.4 s，因此名义 1.0 s 的长尾会受到明显双侧截断（该参数并非重新测得的 $T_{60}$）。逐组记录尾长参数、裁剪区间、种子、输入输出 DRR、静音段残余能量占比与有声段谱失真，仅就该有限截断模型分析规律。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#comp-11">
<summary>查看思路提示与独立解答（卷三 · 综合题 11）</summary>

- **思考切入点**：把 `prediction_delay` 折算成毫秒级物理时间（注意 8 ms 帧移与 `delay>=1` 契约），对比它与直达声/早期反射窗口的重叠关系。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#comp-11](../solutions/exercises/ch17.md#comp-11)
</details>

**第 8 章（语音分离）**

**12.** 手算与系统设计题：

1. 某双输出语音分离网络对两条参考干净语音计算出的逐对损失矩阵为 $\begin{bmatrix}1.2&0.3\\0.4&1.5\end{bmatrix}$，求置换不变训练（PIT）选出的最优输出—参考对应关系及最小总损失。
2. 在某一频点观测到两帧双通道快拍 $\vec{x}_1=[1,1]^\top$ 与 $\vec{x}_2=[1,-1]^\top$，已知目标时频掩码序列 $\gamma=[0.75,0.25]$，求归一化掩码加权的目标空间协方差矩阵与互补掩码空间协方差矩阵。
3. 若将该短片段分离模型部署到长达数十分钟的连续多人会议转写场景，系统层面至少还需补齐哪三类工程机制？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#comp-12">
<summary>查看思路提示与独立解答（卷三 · 综合题 12）</summary>

- **思考切入点**：依次枚举 $2!$ 种输出—参考排列、按 $\gamma$ 与 $1-\gamma$ 加权外积求两类协方差，再对照 §8.6 连续语音分离（CSS）盘点长音频拼接机制。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#comp-12](../solutions/exercises/ch17.md#comp-12)
</details>

**第 9 章（追踪）**

**13.** 打开 `fig_tracking`，按下列对照方案考察大观测噪声下的粒子滤波行为：

- **当前出版基线**：$N=200$ 个粒子、观测噪声标准差 $7^\circ$、“高斯真目标 + 均匀杂波”混合似然（杂波权重 $0.1$）、第 48～57 帧连续缺测、$0^\circ$～$120^\circ$ 有界扇区镜面反射边界，以及 $N_{\mathrm{eff}}<N/2$ 时触发系统重采样；
- **待改实验变量**：将合成量测生成器的噪声标准差与滤波器参数 `particle_filter_doa(..., observation_std=...)` **同步**从 $7^\circ$ 调大至 $20^\circ$，依次在 $N=200,500,1000$ 下运行；
- **受控不变量**：杂波权重、缺测区间、反射边界与 $N/2$ 重采样门限均与基线一致；
- **记录指标**：全段 RMSE、重采样前 `n_eff` 最小值与中位数、触发重采样总帧数、触碰反射边界粒子占比 `reflection_fraction` 最大值/中位数及 $\ge 5\%$ 帧数，并单独统计第 48～57 帧缺测区间 RMSE。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#comp-13">
<summary>查看思路提示与独立解答（卷三 · 综合题 13）</summary>

- **思考切入点**：务必同步改动量测生成端与滤波器端的标准差以避免方差失配，并在相同随机观测流上观察增大粒子数 $N$ 对有效粒子数和缺测段 RMSE 的影响。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#comp-13](../solutions/exercises/ch17.md#comp-13)
</details>

<a name="sec-17-6-4"></a>

#### 17.6.4 工程预算与方案选型：题 14～15

**第 10 章（工程实现）**

**14.** 思考题：某 6 麦智能音箱立项指标规定“用户说完唤醒词尾音到设备发出提示音的端到端响应延迟 < 300 ms”。请对照 §10.1 的延迟拆解账本与关键路径公式分配各环节毫秒预算，并指出三处最值得优先压缩的瓶颈。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#comp-14">
<summary>查看思路提示与独立解答（卷三 · 综合题 14）</summary>

- **思考切入点**：按式(10-2)把前瞻、采集缓冲、最坏帧计算、调度排队与唤醒确认五项逐段入账，并结合 `ch10_engineering_baselines` 观察重负载突发对队列水位与超期次数的影响。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#comp-14](../solutions/exercises/ch17.md#comp-14)
</details>

**第 11 章（选型）**

**15.** 思考题：针对“乘用车四音区分布式 4 麦 + 怠速与高速强低频发动机/胎噪 + 免唤醒词全双工连续对话”场景撰写一份前端技术选型方案，分别论证阵列几何布局、音区定位、空间波束与多路回声消除的取舍依据。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#comp-15">
<summary>查看思路提示与独立解答（卷三 · 综合题 15）</summary>

- **思考切入点**：先用 [§11.1 的六个问题](11_selection-guide.md#sec-11-1)锁定约束，再按时钟同步、低频 WNG、多路 AEC 数字参考取点及常开功耗四条主线逐项论证。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#comp-15](../solutions/exercises/ch17.md#comp-15)
</details>

此外，四篇扩展专题各自配有完整的确定性数值与合成音频练习集：[扩展专题Ⅰ](12_acoustic-imaging.md#sec-12-13)（`E12-01`～`E12-18`）、[扩展专题Ⅱ](13_distributed-enhancement.md#sec-13-16)（`E13-01`～`E13-21`）、[扩展专题Ⅲ](14_spatial-wearable-arrays.md#sec-14-11)（`E14-01`～`E14-16`）与[扩展专题Ⅳ](15_target-extraction-diarization.md#sec-15-9)（`E15-01`～`E15-15`），入口模块依次为 `codes.chapters.ch12`～`ch15` 下的 `chapter12_exercises`～`chapter15_exercises`。

<a name="sec-17-6-5"></a>

#### 17.6.5 房间仿真：第 16 题的输入、测量和结果

16. **确定性房间仿真：声源距离、直达混响能量比（DRR）与定位误差对照**。借助锁定版本的 `pyroomacoustics==0.10.0` 生成目标混响时间 $T_{60}=0.6$ s 的矩形房间冲激响应（RIR），再调用本书的 SRP-PHAT 教学核估计单声源方位角。动手前可在仓库主环境执行两条只读校验命令：

    - `.venv/bin/python -m codes.chapters.appendix_b.examples.room_srp_exercise --check`：仅校验预设房间几何与赛宾配置，无需安装 `pyroomacoustics`；
    - `.venv/bin/python -m codes.chapters.appendix_b.examples.check_room_assets`：只读核验 `codes/chapters/appendix_b/room_audio/` 下全部已归档仿真音频与记录的完整性与格式。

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

基线数据在锁定隔离环境（`pyroomacoustics==0.10.0`、40 阶镜像）下生成并归档，固定 RIR 构建线程数为 2 以避免单精度浮点累加顺序漂移。下表汇报六个源位的汇总指标（$T_{20}$ 外推混响时间与 DRR 均取四麦中位数），六个源位 SRP 输出依次为 $[-29,29,-32,32,-40,3]^\circ$：

| 声源位置 | 距离 (m) | 真方位 (°) | $T_{20}$ 法混响时间 (s) | DRR (dB) | SRP 方位 (°) | 绝对误差 (°) |
|---|---:|---:|---:|---:|---:|---:|
| 固定近左 | 1.00 | −30.0 | 0.546 | +5.76 | −29 | 1.00 |
| 固定近右 | 1.00 | +30.0 | 0.546 | +5.76 | +29 | 1.00 |
| 固定远左 | 2.50 | −30.0 | 0.553 | −2.11 | −32 | 2.00 |
| 固定远右 | 2.50 | +30.0 | 0.553 | −2.11 | +32 | 2.00 |
| 种子位置 1 | 1.10 | −41.2 | 0.555 | +4.87 | −40 | 1.24 |
| 种子位置 2 | 1.97 | +2.4 | 0.563 | −0.003 | +3 | 0.60 |

![固定鞋盒房间六位置声学仿真 2×2 综合结果图：俯视声场几何、四麦 DRR 中位数、波形实测混响时间与前 1 秒 SRP-PHAT 定位误差](../figures/fig_room_results_zh.png)

[查看原尺寸图](../figures/fig_room_results_zh.png)

上图以 $2\times 2$ 四栏纯中文视图直观呈现六个声源位的仿真结果（原封存英文复现记录与校验音频位于 `codes/chapters/appendix_b/room_audio/`）：

- **左上 (a) 俯视声场几何（1:1 比例局部放大）**：展示 $12\times 10\ \mathrm{m}$ 房间（$z=3.0\ \mathrm{m}$）中心 4 麦正方形阵、$r=1.0\ \mathrm{m}$ 与 $2.5\ \mathrm{m}$ 距离弧及 1～6 号声源相对位置；
- **右上 (b) 直达混响比 DRR（含四麦极差细须）**：清晰标出 6 号源（$1.97\ \mathrm{m}$）处 $\mathrm{DRR}\approx -0.003\ \mathrm{dB}$，恰好落在直达与混响能量持平的临界距离附近；
- **左下 (c) 波形实测混响时间 vs $0.6\ \mathrm{s}$ 赛宾输入**：六点实测 $T_{20}$ 外推值（$0.546$～$0.563\ \mathrm{s}$）均低于红色虚线标出的 $0.6\ \mathrm{s}$ 赛宾建模输入；
- **右下 (d) 前 1 s 窗口 SRP-PHAT 定位误差（$1^\circ$ 网格）**：特别标出 6 号源虽距阵 $1.97\ \mathrm{m}$，因贴近正横法线且 $1^\circ$ 网格取整偏置小，绝对误差反仅 $0.60^\circ$。

**第 16 题：镜像阶数收敛性抽检、配套音频与结论边界**

默认脚本对“固定近左”补算了 32 阶镜像并与 40 阶对照：四麦 $T_{20}$ 中位数与 DRR 中位数差值均远低于 $0.02\ \mathrm{s}$ 与 $0.5\ \mathrm{dB}$ 容差；如需复核 48 阶可在隔离环境附加 `--max-order 48` 重跑比对。

配套 18 份 PCM16 WAV（每位置含单声道干声源、四麦完整房间输出与四麦纯直达输出）归档于 `codes/chapters/appendix_b/room_audio/`，公共增益与 SHA256 记录于[房间音频清单](../codes/chapters/appendix_b/room_audio/MANIFEST.json)，逐组试听入口见[练习与音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md#201-六位置镜像源房间仿真与-srp-phat独立清单-18-wav关联-e17-03e17-08综合题-16)第 20.1 节。全部文件共用单一导出增益，保留实际传播时延和相对电平。六份干声各为 $1$ s，十二份四麦输出保留完整线性卷积长度。复算上表的 SRP 方位时，取完整房间输出每通道索引满足 $0\le n<16000$ 的采样点（$1$ s）。试听白噪声前请调低音量。

解读上表结论时不宜过度外推：在 $\pm30^\circ$ 对称方向上，距离从 $1$ m 拉远至 $2.5$ m 时 DRR 下降、误差由 $1^\circ$ 升至 $2^\circ$，但这同时改变了墙面反射几何与独立随机噪声样本，既不能单独归因于距离单因素，也未纳入通道失配、环境加性噪声与三维俯仰角。

<a name="sec-17-6-6"></a>

#### 17.6.6 公开系统复核：题 17

17. **（研究拓展）**精读一篇 CHiME-8 远场多说话人识别参赛系统技术报告（可从[活体生态年鉴 §1.1](../ecosystem/frontiers.md#sec-1-1) 挑战赛入口选取），按作者实际部署的数据流绘制完整前端框图，并与第 10 章图 22（前端参考总链路；分离支路见第 8 章图 37）做模块化对照。

    绘制时逐一核实声源定位、说话人分割、GSS/统计波束、单路后滤波与预训练 ASR 后端是否存在及先后次序（不要预设高分系统采用同一模板），并指出其跨阵列泛化能力主要源于多几何训练语料，还是依赖后端解析空间聚类模块。

以下进入本节**第二部分（定量核验与反例练习 `E17-01`～`E17-13`）**：`E17-01` 与 `E17-02` 剖析音频归一化与分数延迟失真，`E17-03`～`E17-06`、`E17-08`、`E17-10`～`E17-12` 核验房间声学与混响指标边界，`E17-07`、`E17-09`、`E17-13` 聚焦复现证据分级、TAC 对称性与全链路排障；`E17-03`～`E17-13` 由 `.venv/bin/python -m codes.chapters.appendix_b.appendix_b_experiments` 一键复核。

<a name="sec-17-6-7"></a>

#### 17.6.7 补充计算：试听归一化

<a id="e17-01"></a>

**E17-01：试听峰值归一化会掩盖什么物理量？** 本题与[第 1 章 E01-02](01_problem-definition.md#e01-02) 互为呼应：`E01-02` 说明同步等比缩放不改变信噪比，本题则从 WAV 导出视角检验逐文件峰值归一化如何抹除物理衰减。设两段四点手算序列 $a=[0,0.4,-0.4,0]$ 与 $b=[0,0.2,-0.2,0]$，求两者相对电平差，并对比“共同乘固定增益 $2$”与“各自除以自身绝对峰值”两种导出方式的差异。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#e17-01">
<summary>查看思路提示与独立解答（卷三 · E17-01）</summary>

- **思考切入点**：先分别计算共同定增益缩放与逐文件峰值归一化后的幅值比，核查相对 dB 衰减是否保持。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#e17-01](../solutions/exercises/ch17.md#e17-01)
</details>

![图30 相关噪声、极性错误和病态求逆的合成音频反例](../figures/fig30_audio_counterexamples.png)

图 30 基于 16 kHz、PCM16 合成对照文件（组内共用导出增益，种子 `20260923`，总长 2 s），13 份素材见[音频实验手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)第 6.1、8.1 与 19.1 节，**从上到下**展示三类典型退化：

- **子图 (a) 噪声相关性对平均降噪的制约**：两通道目标已时延对齐，噪声标准差均为 $0.07$。两路噪声独立时，双麦等权平均使输出噪声 RMS 按预期下降；两路混入同一条完全相关复制噪声时，平均操作毫无抑制作用。
- **子图 (b) 麦克风极性接反引发的目标相消**：两路目标增益为 $+1$ 与 $-0.9$（截取 500～510 ms 展示）。未修正反相直接相加平均，目标幅度被相消至 $0.05$ 倍；修正极性后再平均，幅度恢复至 $0.95$ 倍。
- **子图 (c) 病态混合矩阵直接求逆的噪声放大**：对比条件数分别为 $3$ 与 $199$ 的两个已知混合矩阵，在相同底噪标准差 $0.003$ 下直接求逆并与参考源逐样本相减统计误差 RMS，可见病态矩阵求逆将微弱底噪急剧放大（柱高对应单次固定种子实现值，三个子图物理设定各异，不可跨图横向排名）。

<a name="sec-17-6-8"></a>

#### 17.6.8 分数延迟：时延对了，幅度为何仍会变

<a id="e17-02"></a>

**E17-02：连续两次半采样线性插值能否代替一次整采样纯延迟？** 本题与[第 2 章 E02-20](02_basics-signal-model.md#e02-20) 互补：`E02-20` 剖析单次半采样插值对波束与零陷的影响，本题进一步推导级联两次半采样延迟的频响并核验 PCM16 读回。在 $f_s=16$ kHz 下，输入由等幅（$0.18$）的 $500$ Hz 与 $6000$ Hz 正弦叠加而成。试用两点线性插值分别实现“一次半采样延迟”与“级联两次半采样延迟”，计算两频点的输出幅度比与分贝衰减，判断级联两次半采样插值能否等价于理想整一采样纯延迟。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#e17-02">
<summary>查看思路提示与独立解答（卷三 · E17-02）</summary>

- **思考切入点**：先写出两点线性插值的频响 $H_\alpha(e^{\mathrm{j}\Omega_{\mathrm{d}}})$，再将半采样频响平方并与理想整采样纯延迟对照。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#e17-02](../solutions/exercises/ch17.md#e17-02)
</details>

<a id="e17-03"></a>

#### E17-03：六个位置中，距离越远就一定越难定位吗？

**输入与核查口径**。直接读取第 16 题已归档的六行汇总表与房间仿真双精度归档数据（不重跑房间仿真）：先在固定方位 $-30^\circ$ 与 $+30^\circ$ 对比 $1$ m 近点与 $2.5$ m 远点的 DRR 与方位绝对误差，再联合审视两个随机种子源位，考察“距离拉远是否必然导致定位误差单调增大”。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#e17-03">
<summary>查看思路提示与独立解答（卷三 · E17-03）</summary>

- **思考切入点**：先对比固定方位 $\pm 30^\circ$ 下 $1\ \mathrm{m}$ 与 $2.5\ \mathrm{m}$ 的 DRR 和误差变化，再把处于近正横的随机位 2（$1.97\ \mathrm{m}$）与 $1.00\ \mathrm{m}$ 固定近点并排对照，检验距离与误差是否单调。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#e17-03](../solutions/exercises/ch17.md#e17-03)
</details>

<a id="e17-04"></a>

#### E17-04：四麦 DRR 的中位数能用合并能量代替吗？

构造四麦直达与反射 RIR 能量对 $(E_{\mathrm d},E_{\mathrm r})$ 依次为 $(1,1)$、$(4,1)$、$(1,4)$ 与 $(4,1)$，分别按“逐麦取中位数”与“合并总能量再取比值”计算 DRR；再取短序列 $h_{\mathrm d}=[1,0]$、$h_{\mathrm r}=[0,1/2]$ 与激励 $x=[1,1]$，验证总卷积输出能量为何不等于直达输出能量与反射输出能量之和。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#e17-04">
<summary>查看思路提示与独立解答（卷三 · E17-04）</summary>

- **思考切入点**：分别计算逐麦比值 $\{1,4,1/4,4\}$ 的中位数与四麦合并总能量比 $10/7$，再展开 $\|x*h_{\mathrm d}+x*h_{\mathrm r}\|_2^2$ 检查交叉项 $2\langle x*h_{\mathrm d},x*h_{\mathrm r}\rangle$ 为何非零。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#e17-04](../solutions/exercises/ch17.md#e17-04)
</details>

<a id="e17-05"></a>

#### E17-05：一对麦、一个频点如何给 SRP 候选方向打分？

沿用 §4.2 的互谱共轭约定 $X_1(f)X_2^*(f)$ 与时延差定义 $\tau_{12}=t_1-t_2$：设两只全向麦沿 $x$ 轴相距 $d=0.04$ m，声速 $c=343$ m/s，频率 $f=1000$ Hz，远场平面波从真方位 $\theta_{\mathrm{true}}=+30^\circ$ 入射。计算真实相对时延 $\tau_{12}$ 与 PHAT 归一化互谱相位，并核对候选扫描角 $-30^\circ, 0^\circ, +30^\circ$ 的单频实部打分。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#e17-05">
<summary>查看思路提示与独立解答（卷三 · E17-05）</summary>

- **思考切入点**：先按 $+30^\circ$ 入射核对 $\tau_{12}=t_1-t_2$ 的正负号，再将候选扫描角 $-30^\circ,0^\circ,+30^\circ$ 的预测时延代入单频实部打分式 $\cos\bigl(2\pi f(\tau_{\mathrm{cand}}-\tau_{12})\bigr)$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#e17-05](../solutions/exercises/ch17.md#e17-05)
</details>

<a id="e17-06"></a>

#### E17-06：房间 WAV 的共同增益和峰时延各说明什么？

只读解析[房间音频清单](../codes/chapters/appendix_b/room_audio/MANIFEST.json)中“固定近左”源位的三份 16 kHz PCM16 文件（单声道 16000 帧干声、四声道 38497 帧完整响应与纯直达响应），分别回答：（1）为何共用同一导出增益，三份文件峰值仍各不相同？（2）源—麦互相关峰的滞后点数能否直接乘声速换算距离？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#e17-06">
<summary>查看思路提示与独立解答（卷三 · E17-06）</summary>

- **思考切入点**：分别从球面波 $1/r$ 衰减与房间反射叠加解释共同增益下的峰值差异，并计入 `pyroomacoustics` 分数延迟 FIR 滤波器的固有群延迟后再换算物理传播距离。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#e17-06](../solutions/exercises/ch17.md#e17-06)
</details>

<a id="e17-07"></a>

#### E17-07：看见开源代码就算复现论文了吗？

在撰写技术调研或实验报告时，给定三档不同深度的核查证据包 A、B、C（见下表），请界定各自允许写出的最高结论口径，并说明为何不能跳过前置阶段。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#e17-07">
<summary>查看思路提示与独立解答（卷三 · E17-07）</summary>

- **思考切入点**：严格按实际观测到的证据边界，将“源码结构审读”“本地冒烟运行”与“同语料同口径定量复现”三档结论逐级隔离。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#e17-07](../solutions/exercises/ch17.md#e17-07)
</details>

<a id="e17-08"></a>

#### E17-08：前 1 秒与整段 PCM 作 SRP，为何不是同一结果？

针对第 16 题已归档的六份四通道完整房间输出 `*_full.wav`，在相同 STFT（512 点周期 Hann 窗、128 点帧移、`center=True`）与 300～2000 Hz 频带下，分别用接收时轴的前 $16000$ 点（前 1 s）和整段 WAV 执行 SRP-PHAT 定位，分析为何五个位置的峰值方位发生系统性偏移。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#e17-08">
<summary>查看思路提示与独立解答（卷三 · E17-08）</summary>

- **思考切入点**：留意干声激励仅持续前 $1\ \mathrm{s}$，整段 WAV 后半部分全是无直达声的纯晚期混响尾音，对照 PHAT 等权汇总这些纯拖尾帧如何拉偏方位峰。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#e17-08](../solutions/exercises/ch17.md#e17-08)
</details>

<a id="e17-09"></a>

#### E17-09：TAC 的平均不变，逐通道输出为何只是等变？

考察单帧内 $M$ 条通道的标量特征 $x_m\ (m=1,\ldots,M)$。按照变换—平均—拼接（TAC，[原论文 §2.1](https://arxiv.org/html/1910.14104v3)）的数据流：各通道共享逐通道映射 $P$，跨通道算术平均后经共享全局映射 $R$，再与本通道特征拼接送入共享映射 $S$ 并加回残差 $x_m$：

$$
 u_m=P(x_m),\quad \bar u=\frac1M\sum_{m=1}^M u_m,\quad
 o_m=x_m+S\bigl([u_m,R(\bar u)]\bigr).\tag{17-3}
$$

取线性映射 $P(x)=2x$、$R(z)=z$、$S([u,v])=u+v$。针对基准输入 $x=[1,3]$，依次手算“原顺序”“交换两通道”“仅复制首通道为三通道”及“整体等倍复制为四通道”四种情形的均值与输出，并说明变长批次补零时的掩码陷阱。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#e17-09">
<summary>查看思路提示与独立解答（卷三 · E17-09）</summary>

- **思考切入点**：逐一跟踪无权算术平均 $\bar u$ 在通道置换、非等倍复制以及未掩码补零下的取值变化，对照各通道残差输出 $o_m$ 为何随之置换而非保持不变。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#e17-09](../solutions/exercises/ch17.md#e17-09)
</details>

<a id="e17-10"></a>

#### E17-10：共同缩放不会改变 DRR，为什么直接平方会算错？

在数学定义上，将实数直达分量 $h_{\mathrm d}[n]$ 与反射分量 $h_{\mathrm r}[n]$ 同步乘以任意非零常数 $c\ne 0$ 不会改变式(17-2)的 DRR。试推导能避免浮点平方上溢或下溢的对数尺度分解公式，并以短序列 $h_{\mathrm d}=[1,0]$、$h_{\mathrm r}=[0,1/2]$ 及 $2\ \mathrm{s}$ 指数衰减序列分析大动态范围共同缩放与浮点加法吸收下的数值稳定性边界。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#e17-10">
<summary>查看思路提示与独立解答（卷三 · E17-10）</summary>

- **思考切入点**：先分别提取 $h_{\mathrm d}$ 与 $h_{\mathrm r}$ 各自的最大绝对值把向量归一到 $[-1,1]$ 再求平方和，将缩放比例移到对数外侧相减以消除 `float64` 上溢、下溢与极小尾项吸收。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#e17-10](../solutions/exercises/ch17.md#e17-10)
</details>

<a id="e17-11"></a>

#### E17-11：两个同 DRR 的短 RIR，频响与实际 PCM 输出还一样吗？

取两条长度为 $3$ 的实数因果 RIR：直达分量同为 $h_{\mathrm d}=[1,0,0]$，反射分量分别为同号双反射 $h_{\mathrm r}^{(A)}=[0,\tfrac12,\tfrac12]$ 与反号双反射 $h_{\mathrm r}^{(B)}=[0,\tfrac12,-\tfrac12]$，完整响应 $h^{(i)}=h_{\mathrm d}+h_{\mathrm r}^{(i)}$。

（1）求两者的信道 DRR，并对比直流（$\Omega_{\mathrm d}=0$）与奈奎斯特（$\Omega_{\mathrm d}=\pi$）处的频率响应；（2）将两条信道与 $16\ \mathrm{kHz}$、$32000$ 点（$2\ \mathrm{s}$，首尾 $20\ \mathrm{ms}$ 斜坡）的 $2000$ + $4000\ \mathrm{Hz}$ 等幅（$0.1$）双音干声线性卷积，在稳态内窗 $[1600,30400)$（$N=28800$ 点）对比解析反射误差与五份 PCM16 合成音频的读回误差。

配套试听（随仓合成 PCM，按顺序对听）：

- [同源双频参考音频](../codes/chapters/appendix_b/response_audio/response_source.wav)
- [信道 A 纯反射分量](../codes/chapters/appendix_b/response_audio/response_reflection_a.wav)
- [信道 B 纯反射分量](../codes/chapters/appendix_b/response_audio/response_reflection_b.wav)
- [信道 A 完整接收输出](../codes/chapters/appendix_b/response_audio/response_full_a.wav)
- [信道 B 完整接收输出](../codes/chapters/appendix_b/response_audio/response_full_b.wav)

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/appendix_b/response_audio/MANIFEST.json)。


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#e17-11">
<summary>查看思路提示与独立解答（卷三 · E17-11）</summary>

- **思考切入点**：分别计算同号与反号双反射在直流、奈奎斯特以及 $2000\ \mathrm{Hz}$（$\pi/4$）和 $4000\ \mathrm{Hz}$（$\pi/2$）处的频响模长 $|H_{\mathrm r}(e^{\mathrm{j}\Omega_{\mathrm d}})|$，看清同 DRR 信道为何产生迥异的双音误差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#e17-11](../solutions/exercises/ch17.md#e17-11)
</details>

<a id="e17-12"></a>

#### E17-12：T20 斜率外推、时间条件化与截断尾长为何会改变 T60？

（1）**基础斜率定义与大时间戳条件化**：设无噪 Schroeder 倒向曲线在 $t=[0.05,\ 0.15,\ 0.25]\ \mathrm{s}$ 处穿过 $[-5,\ -15,\ -25]\ \mathrm{dB}$，求下降 $20$ dB 的历时与 $T_{20}$ 法混响时间；若采集时间戳带极大基准偏移 $t=[10^{16},\ 10^{16}+2,\ 10^{16}+4]\ \mathrm{s}$，如何通过无量纲条件化避免病态正规方程？

（2）**有限截断尾长的系统性偏短**：本题将[第 10 章 E10-22](10_engineering-practice.md#e10-22) 的四点截断算例推广至 $16\ \mathrm{kHz}$、$0.6\ \mathrm{s}$ 真实尺度 RIR。设无噪单指数衰减冲激响应的无限长名义混响时间为 $T_\infty=0.6\ \mathrm{s}$，分别截取 $N=3200$（$0.2\ \mathrm{s}$）、$N=9600$（$0.6\ \mathrm{s}$）与 $N=32000$（$2.0\ \mathrm{s}$）点，推导截断对外推 $T_{60}$ 的影响，并分析加性底噪带来的反向偏置。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#e17-12">
<summary>查看思路提示与独立解答（卷三 · E17-12）</summary>

- **思考切入点**：先对大偏移时间戳做零均值无量纲化再解线性回归，随后解析算出有限截断倒向积分 $\int_t^T e^{-2\gamma\tau}\mathrm{d}\tau$，观察临近尾端 $t\to T$ 的陡降拐弯如何拉短外推 $T_{60}$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#e17-12](../solutions/exercises/ch17.md#e17-12)
</details>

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
\end{aligned}\tag{17-4}$$

求：（1）对比“上游 AEC 失锁（$\mathrm{ERLE}=0\ \mathrm{dB}$）且扬声器近目标方向时，仅调下游 WPE（混响保留比 $0.20$）与双麦 MVDR（混响与底噪因子 $0.50$）”与“按上游优先修复 AEC（$\mathrm{ERLE}=20\ \mathrm{dB}$），再经 MIMO-WPE（保留比 $0.20$）与四麦 MVDR（全干扰因子 $0.25$）”的逐级 $\mathrm{SINR}_{\mathrm{dB}}$；（2）当遥测同时给出 `sro_ppm = 80`、`overlap_speech_ratio = 0.24` 和 `der_percent = 32` 时，按六条规则确定首查模块。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch17.md#e17-13">
<summary>查看思路提示与独立解答（卷三 · E17-13）</summary>

- **思考切入点**：按式(17-4)逐级追踪回声、晚期混响与底噪三项功率在两条排障路径下的衰减，再对照图 178 的六级排障顺序确定 `sro_ppm = 80` 对应的首查上游环节。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch17.md#e17-13](../solutions/exercises/ch17.md#e17-13)
</details>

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
- **附录 B 逐步实验（`appendix_b_experiments`）**：复核 `E17-03`～`E17-13` 的手算中间值与只读音频校验。模块不重跑第 16 题的 `pyroomacoustics` 镜像仿真，重跑请按第 16 题说明在隔离环境中执行并对照归档数据。
- **状态时钟与工程边界练习**：[状态与时间练习模块](../codes/chapters/ch00/cross_chapter/tracking_time_exercises.py)及配套单测核验 `E09-07`～`E09-08`、`E10-15` 与 `E11-08`；[工程边界练习模块](../codes/chapters/ch00/cross_chapter/engineering_boundary_exercises.py)辨析 `E10-16`～`E10-17` 实时截止时间轴与 `E11-09` 配对检验。

若开展真实硬件或公开评测复现，可查阅[工业实现研究手册](../codes/chapters/ch00/research/03_industrial_deployment.md)切入采集路由、重采样、定点固件或端侧推理，并区分“源码已拉取”“本地已编译”与“目标板已实测”三级状态。复现多说话人会议转写时须锁定预处理与文本规范化版本，例如 [CHiME-8 官方评分工具 `chime-utils`](https://github.com/chimechallenge/chime-utils) 定义了 SegLST 格式与 cpWER/tcpWER 口径（锁定提交记于[外部源码锁定清单](../codes/chapters/ch00/SOURCES.lock.json)），正式跑分前建议先用短算例核实评分行为。

全书插图重绘、音频只读核验、双语静态站点与 PDF 编译以及便携持续集成校验等维护流程，统一归口至[构建脚本与绘图映射说明](../scripts/README.md)与[源码复现研究手册](../codes/chapters/ch00/research/04_source_reproduction.md)，本节不再重复罗列运维构建命令。

全仓库核心教学代码仅依赖 `numpy`，绘图代码仅依赖 `numpy` 与 `matplotlib` 并统一锁定随机种子，在相同软件版本与输入参数下可确定性复现。各章节源码映射、练习覆盖矩阵与外部开源许可证边界集中维护在[教学代码目录](../codes/chapters/README.md)、[练习覆盖索引](../codes/chapters/ch00/COVERAGE.md)与[外部源码锁定清单](../codes/chapters/ch00/SOURCES.lock.json)。

**全书 16 组 66 轨零 Oracle 真实音频听诊室总索引与实践闭环**

除脚本复现外，全书配套构建了**16 组共 66 轨 16 kHz / 16-bit PCM 零 Oracle 真实音频听诊室**（零合成伪语音、同组共用显式导出增益），全部 66 条音频与频谱图的 SHA-256 校验值、盲测算法参数与上游数据集署名均归档于[真实音频听诊室总清单](../assets/real_audio_clinic_v3/MANIFEST.json)及[真实音频数据溯源与许可说明](../assets/real_audio_clinic_v3/NOTICE.txt)：

| 组号 | 所属章节 | 轨数 | 真实上游语料与许可 | 核心盲测实证结论 |
|---|---|---:|---|---|
| **G01** | 00a、01 | 3 | LOCATA DICIT 4 麦（ODC-By 1.0） | 未对齐直加高频 2～6 kHz 滚降 −3.69 dB；盲 GCC-PHAT + 31 抽头 Sinc 恢复至 −1.20 dB |
| **G02** | 01 | 4 | LibriSpeech × SADIE II KU100 HRIR（CC BY 4.0 / Apache-2.0） | 实测 HRIR 拆解 0.505 ms ITD 与 4.43 dB ILD，对比协同外化与线索冲突撕裂 |
| **G03** | 02、03 | 4 | LOCATA 相邻双麦（48 kHz 原录，ODC-By 1.0） | 单路极性反相致直达声暴跌 −8.41 dB；半采样线性插值 4～7.5 kHz 跌 −6.53 dB，Sinc 仅 −0.02 dB |
| **G04-DOA** | 04 | 4 | LOCATA / STARSS23 FOA / RealMAN（T1） | 真实室内单源/双源盲 SRP-PHAT 与 FBSS-MUSIC 测角，STARSS23 FOA 展示三维方位与仰角估计 |
| **G04-BF** | 05 | 5 | RealMAN + SpatialNet 官方 Demo（CC BY 4.0 / 署名） | 单麦 SRMR 13.42 dB → 盲 MCRA-MVDR 升至 14.05 dB；SpatialNet 实跑由 14.49 dB 升至 16.39 dB |
| **G05** | 06 | 5 | Microsoft AEC-Challenge + NKF / Align-ULCNet Demo（MIT / 署名） | 160 ms 盲 PBFDAF 关双讲保护 ERLE 仅 4.88 dB 发散；启盲 DTD+RES 跃升至 14.44 dB |
| **G06** | 07 | 5 | LibriSpeech × SLR28 REVERB RIR + StoRM/SGMSE+ Demo（T1） | 实证去混响双口径：$\Delta=3$ 盲 WPE 保音色且 SRMR 达 18.87 dB；$\Delta=1$ 伤早反跌至 17.48 dB |
| **G07** | 08 | 5 | LOCATA Task 2 双人重叠 + ArrayDPS 官方 Demo（T1） | 盲 AuxIVA-IP 分离双轨输出互相关压低至 0.077；ArrayDPS 扩散精修进一步提升清晰度 |
| **G08** | 09 | 5 | LOCATA Task 3/4/5 行走与机器人转阵（ODC-By 1.0） | 恒速卡尔曼三态追踪将逐帧 SRP 步进抖动从 5.2°/4.22°/6.09° 压低至 2.0°/1.79°/1.77° |
| **G09** | 10、11 | 4 | URGENT 2025 Demo + RealMAN + DEMAND（T1） | URGENT 增强使 SRMR 由 13.91 升至 18.88 dB；坏麦 Ch0 置零后盲 MSC（0.0 vs ~0.19）自动剔除自愈 |
| **G10** | 13 | 3 | LibriWASN 3 部真实异步手机（CC BY 4.0） | 盲 DWACD 精准测出 −285.67 / +124.94 ppm 晶振漂移，经同步后盲 GEVD-DANSE 消除梳状退化 |
| **G11** | 14 | 5 | Vibravox 气骨导真录 + EBEN 官方 Demo（CC BY 4.0 / MIT） | 真实骨导 2～6 kHz 相对衰减 −2.97 dB；EBEN 带宽扩展实现 +23.77 dB 高频恢复；对比 4 ms vs 32 ms WOLA |
| **G12** | 15 | 5 | FlowSep / AudioSep 官方 Demo + LOCATA 盲对照（T1） | 自然语言条件提取将混合 SRMR 1.59 dB 提升至 4.36 dB，并与零 Oracle 盲分离对照验证目标保真 |
| **G13** | 12 | 3 | Pyramic 48 麦 MEMS 真录（CC BY 4.0） | 去对角 CSM 16 麦盲空间聚焦在 1～6.5 kHz 取得 +11.22 dB 增益，经 2800 Hz Hilbert-SSB 外差可听化 |
| **G14** | 09、10、11 | 3 | DREGON 无人机 8 麦悬停真录（学术开放） | 旋翼转速漂移时静态噪协方差 MVDR 近乎失效（−0.05 dB）；盲时变协方差跟踪提升至 −0.95 dB 抑制 |
| **G15** | 06、10、11、15 | 3 | Microsoft AEC-Challenge 真实双讲（MIT） | 对比裸麦自打断、盲 AEC + OA 保真门控（活跃比 0.563）与过激硬门控切伤词首（活跃比跌至 0.374） |

上述 16 组真实音频听诊室与仓库内另两套互动实践资产共同构成全书四维实践闭环：

1. **7 个离线真实音频交互实验室**（[实验室总览与启动说明](../assets/readme/lab/README.md)）：涵盖 `array-lab`、`doa-lab`、`aec-lab`、`wpe-lab`、`separation-lab`、`tracking-lab` 与 `pipeline-lab`，内置 23 条真实录音场景配置与 27 个去重 16 kHz PCM 真实物理 WAV，支持实时拖动参数与开启故障破坏开关；
2. **18 个自包含纯 NumPy 教学微玩具**（[微玩具索引与运行说明](../micro_toys/README.md)）：覆盖 `toy01` 至 `toy18`，由两麦对齐、空间混叠、MVDR 自消、PBFDAF 混叠、WPE 保护延迟与圆周追踪，延伸至声学成像 CLEAN-SC、分布式 DANSE+SRO、可微 WNG-MVDR、uPIT/Graph-PIT、因果流式缓存与流匹配 ODE，均支持 `--break` 破坏实验与 `--verify` 自动核验。

读者可按“查第 17 章数据集百科定基准 → 听 16 组真实音频听诊室定病灶 → 在 7 个交互实验室调参观谱 → 跑 18 个纯 NumPy 微玩具验边界”的闭环路线，平滑衔接教材理论、真实录音实测与端侧工程落地。

---

> 📄 本篇信息：正文配图 3 张（图30、图178 及房间仿真中文结果图） ｜ [回首页](00_overview.md)
