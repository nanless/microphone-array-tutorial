# 空间处理与声源追踪：算法、实现与工程契约

🌐 **简体中文** ｜ [English](../research_en/01_spatial_and_tracking.md)

本手册按教材章节顺序梳理**第 1～5 章与第 9 章**的核心开源实现、接口约定、实跑核验与静态缺陷边界。第 0 章跨库数值陷阱以及第 12 章声学成像（`Acoular` 与作者 `damas.py`）、第 13 章分布式阵列、第 14 章空间与可穿戴阵列、第 15 章条件目标提取与日志，已独立归入[数值核验陷阱与前沿专题手册](06_frontier_and_verification.md)。

> **适用范围与复现提示**：阅读外部源码前，建议先运行本书纯 NumPy 基线 [`ch02_05_baselines.py`](../cross_chapter/ch02_05_baselines.py) 与 [`ch06_09_baselines.py`](../cross_chapter/ch06_09_baselines.py)，确认时延正负号、导向共轭与角度零点。本手册默认多通道复谱轴序为 `M × F × T`（通道 × 频点 × 帧），阵元坐标为 `M × D`。`pyroomacoustics` 采用 `D × M` 坐标布局，适配层仅转置坐标维而不改变通道次序。全部上游固定提交号、核实日期与完整许可条款见 [SOURCES.lock.json](../SOURCES.lock.json)、[SOURCE_STATUS.json](../SOURCE_STATUS.json) 与 [THIRD_PARTY.md](../THIRD_PARTY.md)。

## 核心参考库与证据层级总览

下表汇总本篇高频涉及的上游开源仓库与核验深度，徽章定义见[手册入口](README.md)：

| 上游项目 | 固定版本与许可 | 核验徽章 | 本篇核查的核心接口与主要边界 |
|---|---|---|---|
| `libmysofa` | v1.3.5 · BSD-3-Clause | `[已实跑核验]` | `loudness.c` 公共缩放与全零退化；`interpolate.c` 公共延迟中点减半缺陷 |
| `pyroomacoustics` | v0.10.0 · MIT | `[已实跑核验]` | `ModeVector`、`rt60_eyring`、`SRP` 近场未传递、`CSSM/WAVES/TOPS` 索引错位、`rake` 切片异常 |
| `pyfar` | v0.8.1 · MIT | `[已实跑核验]` | `exponential_sweep_time` 淡出与 `deconvolve` 默认全局正则项 |
| `doatools` | 固定提交 · MIT | `[已实跑核验]` | `NestedArray`/`CoPrimeArray`、DA/SS、`crb_det`、`aic/mdl`、`RootMUSIC1D`、`Esprit1D` 重叠视图加权偏差 |
| `smpphat` | 固定提交 · GPL-3.0 | `[已实跑核验]` | 重复基线合并与 `roundf` 转无符号整型未定义行为（含隔离补丁对照） |
| `SBL` / `RobustSBL` | 固定提交 · GPL-3.0 / MIT | `[已实跑核验]` / `[源码静态核查]` | `SBL` 五工况复现与 `M × G × F` 轴序；`RobustSBL` 鲁棒损失与 `Ilocs` 返回值 |
| `pb_bss` / `ESPnet` | 固定提交 · MIT / Apache-2.0 | `[已实跑核验]` / `[源码静态核查]` | GEV/BAN/RTF/Souden/LCMV/MWF 13 函数实跑、`phase_correction` 3D 轴缺陷、MERL 选列缺陷 |
| `SOF` / `BTK2.0` / `openMHA` | 固定提交 · BSD-3 / MIT / AGPL-3 | `[源码静态核查]` | SOF `sinc` 与 WNG 分母缺陷；BTK 子带 GSC 与后滤 `0/0`；openMHA 双耳固定权重表 |
| `SAF` / `sfa` / `Politis` | 固定提交 · ISC+GPLv2 / MIT / BSD-3 | `[已实跑核验]` / `[源码静态核查]` | HRIR `estimateITDs`、球谐径向补偿与 NumPy 2 兼容、`tracker3d_step` 空帧与低 ESS 分支 |
| `FilterPy` / `Stone Soup` | 固定提交 · MIT | `[已实跑核验]` | IMM 旧权重融合与 `update(None)`、EKF `predict_update` 预预测雅可比、GM-PHD 缩减权重均摊与截断 |
| `ODAS` / `LOCATA` / `ESP-SR` | 固定提交 · MIT / ODC-BY+BSD / Espressif | `[已实跑核验]` / `[源码静态核查]` | ODAS `kalman2kalman` 球面投影；LOCATA 坐标系与 `measures.m` 索引差异；ESP-SR VAD 冻结与 planar 布局 |

---

<a id="part-1-binaural"></a>

## 第一部分 · 第 1 章：双耳线索、HRTF 与 SOFA 接口

对应[第 1 章](../../../../chapters/01_problem-definition.md)。本部分区分三类性质不同的量：头部几何模型给出的理论时差、心理声学实验测得的听觉辨别阈值，以及软件库从脉冲响应或录音中实际算出的数值。

### 1.1 双耳时差（ITD）、声级差（ILD）与方向相关频谱

按正文“右减左”约定，同一频率两耳响应幅度均非零时，双耳声级差定义为 $\mathrm{ILD} = 20\log_{10}(\lvert H_R\rvert/\lvert H_L\rvert)$，单位为 dB。当左右幅度为 $1$ 与 $0.5$ 时，ILD 约为 $-6.02\ \mathrm{dB}$，交换两耳变为 $+6.02\ \mathrm{dB}$；两耳同乘非零公共增益时比值不变。

头相关传递函数（HRTF）及其时域对应物头相关脉冲响应（HRIR）同时编码了左右耳幅度、相位与耳廓方向谱谷。ITD 与 ILD 是由同一对响应提取的摘要量，而非相互独立的第三种传感器。方向谱形不能从未知声音中无条件读出，因为耳边频谱同时混叠了声源自身频谱与传播滤波响应。

第 1 章刚性球 Woodworth 算例取头半径 $0.0875\ \mathrm{m}$、声速 $343\ \mathrm{m/s}$。正前方偏 $1^\circ$ 时理论 ITD 为 $8.9045\ \mu\mathrm{s}$，正侧面为 $655.8154\ \mu\mathrm{s}$；在 $16\ \mathrm{kHz}$ 网格（$62.5\ \mu\mathrm{s}$/点）下分别折合 $0.1425$ 与 $10.4930$ 个采样点。

若去掉头部绕射改为自由场双麦，正侧面直线时差为 $0.175/343 \approx 510.2041\ \mu\mathrm{s}$。两套模型假设的差异见 [Aaronson & Hartmann (JASA 2014)](https://doi.org/10.1121/1.4861243)。

心理声学判别边界需严格区分指标定义。[Brughera、Dunai 与 Hartmann (2013)](https://riunet.upv.es/server/api/core/bitstreams/f65b9337-1b1e-4013-9020-8338ac77ad6b/content)（§II.A–C、图 1）在等声级同步包络纯音下测量两呈现区间之差 $\Delta\mathrm{ITD}$。最敏感听者在 $1400\ \mathrm{Hz}$ 仍得收敛阈值，在 $1450\ \mathrm{Hz}$ 不再收敛。该双区间差分阈值不能直接套用为单次自由场方位误差或高频调制包络定位极限。

工程选型应先锚定最终输出对象，再决定串联哪些模块：

| 实际问题 | 需要的输入与输出 | 第一项应核对的条件 |
|---|---|---|
| 会议摄像头追踪当前说话人 | 同步多路音频 $\to$ 方向候选、活动状态与连续轨迹 | 强反射峰是否被误立新轨；静音段如何保持或注销轨迹 |
| 远场语音送入识别器（ASR） | 多路音频与目标统计 $\to$ 增强音频 | 目标是否发生相消；综合核查词错率与语音失真 |
| 音箱边播边录 | 麦克风采集与播放参考 $\to$ 回声抵消音频 | 播放参考是否可获取、是否同源时钟同步 |
| 多人叠讲且全部保留 | 混合音频 $\to$ 多路输出流与各自活动段 | 跨时间说话人身份是否一致；单目标波束不等同于分离 |
| 耳机呈现虚拟空间方向 | 干声、目标方向与左右 HRIR $\to$ 双耳音频 | 坐标系方向、左右通道次序、个体差异与头动更新 |

在工具生态上，SOFA 官方 [Software and APIs](https://www.sofacoustics.org/mediawiki/index.php/Software_and_APIs) 页面列出了 C 读取库 `libmysofa`、空间混音工具 [IRCAM Panoramix](https://forum.ircam.fr/media/uploads/forumnet-legacy/2016/12/Panoramix-QuickStart2.pdf) 与双耳渲染工具包 [3D Tune-In](https://github.com/3DTune-In/3dti_AudioToolkit)，后两项在本手册归为 `[原理与文献索引]`。第 1 章教学基线 E01-01～E01-03 已用可复算反例表明：麦克风等权平均的 $+6.02\ \mathrm{dB}$ 增益依赖通道噪声互不相关，缺乏分量真值时不可凭总音量下降反推 SNR 改善。

### 1.2 SAF HRIR/HRTF 接口约定

`[源码静态核查]` [Spatial Audio Framework (SAF)](https://github.com/leomccormack/Spatial_Audio_Framework/blob/18fd5aba46e20787b51f28f7197a68506c965c07/framework/modules/saf_hrir/saf_hrir.h) 核心采用 ISC 许可，`saf_tracker` 等可选模块采用 GPLv2。其 `saf_hrir` 模块清晰体现了从完整脉冲响应到摘要线索的变换链：

| 源码入口 | 实际操作 | 与本章的关系及限制 |
|---|---|---|
| `framework/modules/saf_hrir/saf_hrir.c::estimateITDs` | 左右 HRIR 先经 750 Hz 二阶低通，再寻找互相关最大值，换算到秒并限幅 | 是特定带宽及峰值规则的时差估计，不是 Woodworth 几何公式或听觉神经模型 |
| 同文件 `HRIRs2HRTFs` | 对每个方向、每只耳朵作实数 FFT；FFT 长度不短于 HRIR 时补零，否则先截断 | 可以从 HRIR 检查频率响应；补零不增加测量信息，短 FFT 会丢失尾部 |
| 同文件 `interpHRTFs` | 可直接插值复数 HRTF；提供 ITD 时走幅度与时差相关的处理分支 | 插值规则会改变幅相；要分别测中间方向与原测量方向的误差 |
| `framework/modules/saf_hrir/saf_hrir.h` | 定义方向、左右耳、滤波器长度与输出布局 | 适配前先检查实际内存顺序，不能仅按二维数组外观猜左右声道 |

阅读 [`saf_hrir.c`](https://github.com/leomccormack/Spatial_Audio_Framework/blob/18fd5aba46e20787b51f28f7197a68506c965c07/framework/modules/saf_hrir/saf_hrir.c) 需留意两项数值细节。第一，`estimateITDs` 先在**全部**互相关滞后上搜最大值，随后才将结果限幅至约 $\pm 707.1\ \mu\mathrm{s}$；在强多径反射下，这与“仅在物理可行区间内搜峰”会给出不同结果。第二，峰值索引为整数且无亚采样插值，在 $48\ \mathrm{kHz}$ 下网格分辨率为 $20.83\ \mu\mathrm{s}$，无法直接验证 $9\ \mu\mathrm{s}$ 的微小时差。

**最小验证步骤**：先构造左右相同的冲激、交换左右的整数延迟冲激、接近限幅边界的时延以及全零输入，核对正负号、采样网格分辨率与退化输出，再接入实测 HRIR 数据集。

### 1.3 `libmysofa` 归一化与公共延迟插值核验

`[已实跑核验]` 空间定向声学格式（[SOFA](https://www.sofacoustics.org/mediawiki/index.php/Main_Page)）定义了 HRTF 与空间脉冲响应的标准交换容器，[libmysofa v1.3.5](https://github.com/hoene/libmysofa/blob/6cc5b15a73e9bd97810d03767082edda7f315881/README.md)（BSD-3-Clause）是主流 C 读取与插值实现。

**坐标与归一化约定**。`libmysofa` 采用 X 向前、Y 向左、Z 向上且方位角逆时针增加，与本书“$+y$ 向前、向 $+x$ 顺时针为正”正好镜像。在听者朝向一致的水平面上，本书右偏 $30^\circ$ 对应 SOFA $-30^\circ$ 或 $330^\circ$；读取具体文件时还须核对 `ListenerView`、`ListenerUp` 与接收器次序。接口层 `mysofa_open` 会自动执行归一化，`mysofa_open_no_norm` 保留原值。[`loudness.c`](https://github.com/hoene/libmysofa/blob/6cc5b15a73e9bd97810d03767082edda7f315881/src/hrtf/loudness.c)（第 30–55 行）先在球坐标中最小化 `c[0] + c[1]` 选参考方向（而非球面角距离），再以公共缩放因子乘遍整个 `DataIR` 数组，不会各自独立缩放左右耳。

直接编译未修改原始 `loudness.c`、`interpolate.c` 与 `tools.c` 的核验入口如下，结果见[归一化历史报告](../../ch01/reports/libmysofa_loudness.json)：

```bash
.venv/bin/python -m codes.chapters.ch01.examples.audit_libmysofa_loudness
.venv/bin/python -m codes.chapters.ch01.examples.audit_libmysofa_interpolation
```

在人工单方向结构（$M=1, C=3, R=2, N=1$）下实跑归一化核验，得到：

| 人工输入 [左, 右] | 独立计算的预期 | 实际调用结果 | 可以支持什么 |
|---|---|---|---|
| `[1, 0.5]` | 两耳能量和 $1^2+0.5^2=1.25$；公共因子 $\sqrt{2/1.25}\approx 1.264911$ | 因子约 1.264911；输出约 `[1.264911, 0.632456]`，能量和约 2、幅度比约 2 | 该输入下共同缩放保持右减左 ILD 约 $-6.02\ \mathrm{dB}$ |
| `[0, 0]` | 选定响应能量为零，公式涉及除零与无穷乘零 | 因子为正无穷，两耳输出都是 NaN | 确认该版本全零退化行为，并非有效归一化 |

**公共延迟中点减半缺陷与单位矛盾**。SOFA [GeneralFIR 规范](https://www.sofaconventions.org/mediawiki/index.php/GeneralFIR)将 `Data.Delay` 定义为采样点数，允许全方向共用一对延迟（`I, R` 布局）或逐方向存放（`M, R` 布局）。静态审读 [`easy.c`](https://github.com/hoene/libmysofa/blob/6cc5b15a73e9bd97810d03767082edda7f315881/src/hrtf/easy.c) 与 [`resample.c`](https://github.com/hoene/libmysofa/blob/6cc5b15a73e9bd97810d03767082edda7f315881/src/hrtf/resample.c) 发现 README 将浮点接口延迟标为“秒”，源码却直接返回未经采样率换算的 `Data.Delay` 数值；重采样时按新旧采样率比缩放，short 接口又乘以当前采样率。

进一步直接编译未修改 [`interpolate.c`](https://github.com/hoene/libmysofa/blob/6cc5b15a73e9bd97810d03767082edda7f315881/src/hrtf/interpolate.c) 实跑（结果见[插值报告](../../ch01/reports/libmysofa_interpolation.json)），在两点 $(-1,0,0)$、$(1,0,0)$ 分别给左右 IR 系数 `[2,4]`、`[4,6]` 并查询等距中点，定位出公共延迟布局的真实缺陷：

| 延迟值的存储方式与查询 | 独立数学预期：左右IR／延迟值 | 原函数实际结果 | 解释 |
|---|---|---|---|
| 公共 `[8,16]`，准确命中第一位置 | `[2,4]`／`[8,16]` | `[2,4]`／`[8,16]` | 距离为零时直接返回 |
| 公共 `[8,16]`，等距中点 | `[3,5]`／`[8,16]` | `[3,5]`／`[4,8]` | 公共延迟保持的不变量失败 |
| 公共 `[0,0]`，等距中点 | `[3,5]`／`[0,0]` | `[3,5]`／`[0,0]` | 零延迟会掩盖上述缺陷 |
| 每方向均 `[8,16]`，等距中点 | `[3,5]`／`[8,16]` | `[3,5]`／`[8,16]` | 改为逐方向布局后延迟保持 |
| 两方向 `[8,16]`/`[12,20]`，等距中点 | `[3,5]`／`[10,18]` | `[3,5]`／`[10,18]` | 逐方向分支累计邻点后正确平均 |

缺陷根源在于 `interpolate.c` 公共延迟分支先将最近点延迟乘以距离倒数，加入邻点时却只在逐方向布局下累算延迟，最终两种布局都除以总权重和。中点处两个权重均为 $1$，公共分支分子仅含单份 `[8,16]` 却被权重和 $2$ 除半。处理含非零公共 `Data.Delay` 的 SOFA 文件时，应将其显式展开为逐方向布局或外部接管延迟补偿。

---

<a id="part-2-signal-model"></a>

## 第二部分 · 第 2 章：信号模型、房间仿真、反卷积与 STFT

对应[第 2 章](../../../../chapters/02_basics-signal-model.md)。本部分聚焦传播导向矢量、声速与房间脉冲响应仿真、扫频反卷积、STFT 跨帧一致性，以及协方差与 CRB 接口的参数口径。本章原函数核验均可通过以下命令只读复跑，结果见[当前契约报告](../../ch02/reports/upstream_model_contracts.json)：

```bash
.venv/bin/python -m codes.chapters.ch02.examples.audit_upstream_models
```

### 2.1 远场与近场导向矢量及校准接口

`[已实跑核验]` 在自由场点声源模型中，设源到第 $m$ 麦的距离为 $r_m>0$。前向傅里叶变换采用负指数核时，以麦 1 为参考除去公共传播增益，相对传播响应为 $(r_1/r_m)\,e^{-\mathrm j 2\pi f (r_m - r_1)/c}$。对比两套常用开源库，其内部对象与本书导向矢量并不直接等价：

- **`pyroomacoustics` 0.10.0 `ModeVector`**：[`doa/doa.py`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/doa/doa.py) 的 `near` 分支虽计算欧氏距离，但最终只返回 `exp(+j*omega*dist/c)`，既采用相反相位符号，也省略了 $1/r$ 球面衰减。实跑核验取三麦 $[-0.1, 0, 0.1]\ \mathrm{m}$、近场源 $[0.2, 0, 0]\ \mathrm{m}$（距离 $[0.3, 0.2, 0.1]\ \mathrm{m}$）、$1\ \mathrm{kHz}$：原 `near` 相对中间麦输出相位 $[+104.96^\circ, 0^\circ, -104.96^\circ]$ 且幅度全为 $1$，而本书物理响应相位相反且幅度比为 $[2/3, 1, 2]$。
- **`Acoular` `transfer` 与 `steer_vector`**：[`fbeamform.py`](https://github.com/acoular/acoular/blob/13d3d7df74ac1a8135c7ec71da098cbbc03d8652/acoular/fbeamform.py) 的 `transfer(f)` 通过 [`fastFuncs.py`](https://github.com/acoular/acoular/blob/13d3d7df74ac1a8135c7ec71da098cbbc03d8652/acoular/fastFuncs.py)（相位先转 `float32`）按参考距离计算含 $1/r$ 与负指数的传播向量 $\vec a$，`steer_vector(f)` 再按 `steer_type` 转换为波束权重 $\vec w$。

在上述三麦小例（参考距离 $0.2\ \mathrm{m}$）上实跑核对，四种归一化对应的目标响应 $\vec w^H\vec a$ 与单位白噪声输出功率 $\|\vec w\|_2^2$ 严格不同：

| `steer_type` | 本小例目标响应 $\vec w^H\vec a$ | 权重平方范数 $\|\vec w\|_2^2$ | 物理归一化含义 |
|---|---:|---:|---|
| `classic` | $11/9 \approx 1.2222$ | $1/3$ | 仅相位对齐、等幅加权 |
| `inverse` | $1$ | $7/18 \approx 0.3889$ | 按单路传播倒数补偿，零失真但放大远麦噪声 |
| `true level` | $1$ | $9/49 \approx 0.1837$ | 匹配滤波归一，兼顾无失真源压与最小白噪 |
| `true location` | $7/(3\sqrt{3}) \approx 1.3472$ | $1/3$ | 单位范数导向归一，消除远近幅度偏置以定位峰位 |

从理想阵列过渡到真实设备时，Acoular [`calib.py`](https://github.com/acoular/acoular/blob/13d3d7df74ac1a8135c7ec71da098cbbc03d8652/acoular/calib.py) 的频域校准要求将系数展平为长度 `M*F` 的一维数组再逐行广播，且 XML 仅载入实数幅值因子（Pa/unit），不等同于方向复频响校准。HARKTOOL5 3.5.0 的 `harktoolcli-validtf.c` 调用 `withoutLoadingMatrix` 仅检验头结构，并不加载复谱相位。

设备实测与标定实验建议至少留档以下五类记录：

| 留档条件 | 应保存的核心内容 | 直接影响的物理量 |
|---|---|---|
| 几何与通道 | 米制坐标、通道排列与缺失通道标记 | 传播距离差与方位正负号 |
| 幅度校准 | 每通道灵敏度、单位与校准频带 | 数字功率能否换算为物理声压平方 $\mathrm{Pa}^2$ |
| 复响应校准 | 频点、方向网格、相位参考与测量方法 | 模型失配误差、主瓣宽度与零陷深度 |
| 采样同步 | 公共主时钟或漂移偏移估计、时间戳基准 | 固定 TDOA 与随时间漂移的本质区分 |
| 环境参数 | 声速、温湿度、气压与流场模型 | 传播时延尺度与均匀静止介质假设 |

<a id="speed-of-sound"></a>

### 2.2 声速模型与房间脉冲响应仿真

`[已实跑核验]` 教程入门推导采用近室温约值 $c = 343\ \mathrm{m/s}$；复现仿真或跨库比对时，必须明确记录实际采用的声速公式与 RIR 边界条件。

**简化声速经验式与气压忽略**。`pyroomacoustics` 0.10.0 [`parameters.py`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/parameters.py) 的 `calculate_speed_of_sound(t, h, p)` 实际计算 `331.4 + 0.6*t + 0.0124*h`，温度单位为 $^\circ\mathrm{C}$、相对湿度为 $0\text{～}100$，完全不使用气压参数 `p`。实跑 `(20°C, 0%, 101.325 kPa)` 返回 $343.4\ \mathrm{m/s}$，湿度改 `50%` 得 $344.02\ \mathrm{m/s}$，气压改 `80 kPa` 仍为 $344.02\ \mathrm{m/s}$。

若需高精度湿空气热力学声速与不确定度预算，可参考 [Gavioso 等 (JPCRD 2025)](https://doi.org/10.1063/5.0294663) 及其 [INRiM 原文](https://iris.inrim.it/retrieve/3fb286b8-b616-4d85-9c76-d08d22e41af2/Gavioso_et.pdf)。该研究的实验验证区间为 $284\text{～}301\ \mathrm{K}$、$99.5\text{～}100\ \mathrm{kPa}$、$30\%\text{～}60\%$ 相对湿度与 $400\text{～}700\ \mathrm{ppm}\ \mathrm{CO}_2$；作者 LabVIEW VI 源码为 `[源码静态核查]`（GPL-3.0）。正文远场 $\lambda/16$ 程差几何容限源自 [ETSI ETR 273-1-1 (§7.2.3.1)](https://www.etsi.org/deliver/etsi_etr/200_299/2730101/01_60/etr_2730101e01p.pdf)。

**镜像源材料参数与 RIR 高通边界**。[Allen & Berkley (1979)](https://users.umiacs.umd.edu/~ramanid/cmsc828d_audio/AllenBerkley79.pdf) 与 `pyroomacoustics` [`acoustics.py::inverse_sabine`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/acoustics.py) 严格区分**能量吸收系数** $\alpha$ 与**幅度反射因子** $\sqrt{1-\alpha}$。例如 $\alpha=0.36$ 对应单次幅度反射因子 $0.8$，二次反射能量保留 $0.64^2 = 0.4096$。

`pyroomacoustics` 0.10.0 默认对每条 RIR 施加 $10\ \mathrm{Hz}$ 零相位高通；分离直达与反射能量时须用相同长度与滤波边界。附录 B 六位置仿真 [`room_srp_exercise.py`](../../appendix_b/examples/room_srp_exercise.py) 通过构造全吸声同阶对照房间消除该边界差，测得 $T_{20}$ 外推 $T_{60}$ 为 $0.546\text{～}0.563\ \mathrm{s}$，低于反推设计值 $0.6\ \mathrm{s}$。

**`measure_rt60` 退化返回与 `rt60_eyring` 空气吸收符号缺陷**。[`experimental/rt60.py::measure_rt60`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/experimental/rt60.py) 默认 `decay_db=60`，计算 $T_{20}$ 时须显式传入 `decay_db=20`（Schroeder 尾积分理论源自 [Schroeder, 1965](https://doi.org/10.1121/1.1909343) 与 [Broch & Jensen, 1966](https://www.bksv.com/media/doc/TechnicalReview1966-4.pdf)）。实跑显示解析指数衰减准确返回 $0.6000\ \mathrm{s}$，而全零序列或 `[0, 0, 1]` 均返回有限值 `0.0 s` 并伴随警告，工程记录应把零值退化与有效测量分开。

更需警惕 [`acoustics.py::rt60_eyring`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/acoustics.py) 将分母写作 $S\ln(1-a) + 4mV$。由于 $0<a<1$ 时首项为负，增大正空气吸收系数 $m$ 反而先拉长混响时间再翻转为负值；同库 `room.py::rt60_theory` 逐墙累加倒数时还重复计入同一体积空气吸收项。在 $S=100\ \mathrm{m}^2, V=56\ \mathrm{m}^3, a=0.2, c=343\ \mathrm{m/s}$ 下的实跑对比如下：

| 空气吸收系数 $m$（$\mathrm{m}^{-1}$） | 原 `rt60_eyring` 返回（s） | 独立正吸收参考（s） | 异常机制说明 |
|---:|---:|---:|---|
| $0$ | $0.404330$ | $0.404330$ | 零空气吸收时吻合 |
| $0.001$ | $0.408430$ | $0.400312$ | 吸收增加，原返回值反常增大 |
| $0.01$ | $0.449448$ | $0.367445$ | 分母继续向零逼近 |
| $0.1$ | $-105.346349$ | $0.201778$ | 分母变号，返回无物理意义的负混响时间 |

### 2.3 STFT、WOLA 重构与跨帧一致性

`[源码静态核查]` 本书 [`spectral.py`](../../ch02/core/spectral.py) 固定单边复谱形状为 `M × F × L`。实信号单边谱下标 $0\le k\le \lfloor N/2\rfloor$ 对应物理频率 $f_k = k f_s / N$，而完整双边 DFT 后半段 $k > N/2$ 对应负频率 $(k-N)f_s/N$。工程实现必须将以下三项性质分开核对：

1. **完美重构（NOLA/COLA）不等同于逐点乘性卷积（MTF）**：[Avargel & Cohen (2007)](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/TASL_May2007.pdf) 证明有限窗 STFT 中的 LTI 滤波包含跨帧卷积与跨频带耦合。当路径延迟超过单帧窗长时，当前帧无输入却有输出，单时频点乘法无法表示该记忆。验证 MTF 误差时，应先在时域执行完整线性卷积，再用同一 STFT 生成参考谱。
2. **周期移位窗不等同于有限信号端点覆盖**：`pyroomacoustics` [`compute_synthesis_window`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/transform/stft.py) 按周期重叠平方和构造合成窗，但如 E02-03 所示，首点为零的 Hann 窗仍无法恢复未补边界的首采样点。SciPy 现行文档推荐以 `ShortTimeFFT` 替代旧式 [`stft`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.stft.html)，迁移时须同步对齐 `boundary`、`padded`、归一化与时间原点；[`periodogram`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.periodogram.html) 默认 `detrend='constant'` 会删去直流分量，且单边功率谱须将内部正频点能量加倍，DC 与偶数长 Nyquist 仅计一次。
3. **跨帧一致性投影**：即使满足 NOLA 且 DC 与 Nyquist 虚部为零，经算法修改后的复谱仍可能在重叠段对同一时域采样提出冲突值，理论见 [Griffin & Lim (1984)](https://dub.ucsd.edu/CATbox/Reader/GriffinLimMSTFT.pdf) 与 [Wisdom 等 (2018)](https://arxiv.org/pdf/1811.08521)。正文 [E02-18](../../../../chapters/02_basics-signal-model.md#e02-18) 通过 [`stft_consistency.py`](../../ch02/core/stft_consistency.py) 演示：在单边 rFFT 域复算全谱距离时，四点偶长窗的内部频点须施加权重 `[1, 2, 1]` 才能与完整 DFT 一致性误差严格相等。

**最小验证步骤**：对 STFT/iSTFT 链路依次输入单位脉冲、非零常量与长度不能整除帧移的随机序列，分别检查首尾端点、启动延迟、直流保留量与总能量守恒，不要仅用稳态正弦检验。

<a id="pyfar-deconvolution"></a>

### 2.4 ESS 扫频与受限频带反卷积：`pyfar`

`[已实跑核验]` 指数正弦扫频（ESS）通过扫频激励与匹配逆滤波将线性脉冲响应与谐波失真分离至不同时刻，理论依据见 [Farina (AES 108th, 2000)](https://angelofarina.it/Public/Papers/134-AES00.PDF)。[pyfar v0.8.1](https://github.com/pyfar/pyfar/tree/0bfe1e8b7d71ab83edd3ea3b5fab7b28761d114a)（MIT）提供通用扫频生成与正则频谱反演接口：

- **`exponential_sweep_time`**：[`signals/deterministic.py`](https://github.com/pyfar/pyfar/blob/0bfe1e8b7d71ab83edd3ea3b5fab7b28761d114a/pyfar/signals/deterministic.py) 默认末尾淡出长度为 $90$ 个样本。在 $16\ \mathrm{kHz}$ 下它对应 $5.625\ \mathrm{ms}$，而非文档按 $44.1/48\ \mathrm{kHz}$ 估算的约 $2\ \mathrm{ms}$。若显式传入 `sweep_rate`，函数会覆盖原有的 `n_samples` 重新计算时长。
- **`regularized_spectrum_inversion` 与 `deconvolve`**：[`dsp/dsp.py`](https://github.com/pyfar/pyfar/blob/0bfe1e8b7d71ab83edd3ea3b5fab7b28761d114a/pyfar/dsp/dsp.py) 按 $X^*/(\lvert X\rvert^2 + \epsilon)$ 构造逆滤波。注意 `deconvolve` 文档把 `frequency_range=None` 描述为绕过正则化，但固定源码实际将其替换为 `[0, f_s/2]`，并继续施加按最大谱模方缩放的默认 `regu_inside = 1e-10`。

对上述六个原函数体执行单声道实跑核验，得到两组可直接复算的判据：

1. **四点解析校验**：取激励 $[1, 1/2]$、路径 $[1, 0, 1/2]$ 与完整输出 $[1, 1/2, 1/2, 1/4]$，绝对正则 $\epsilon = 1/4$ 时，原单边估计谱精确等于 $[27/20, 5/12, 3/4]$，四抽头时域反演为 $[11/15, 3/20, 19/60, 3/20]$。该结果与正文 [E02-17](../../../../chapters/02_basics-signal-model.md#e02-17) 的逐频目标一致；它未施加三抽头有限支持约束，不能简单截断第四抽头冒充约束解。
2. **扫频默认正则偏差**：在 $8\ \mathrm{kHz}$、$1024$ 点、$100\text{～}3000\ \mathrm{Hz}$ 扫频经路径 $[0.8, 0, 0, 0.25]$（$2048$ 点 FFT）上，显式设零正则时完整 IR 最大误差约 $1.04\times 10^{-14}$，而默认 `frequency_range=None` 实际引入 $\epsilon \approx 2.2031\times 10^{-8}$，最大误差升至约 $9.01\times 10^{-5}$。正文 [E02-17](../../../../chapters/02_basics-signal-model.md#e02-17) 另用纯 NumPy 核 [`deconvolution.py`](../../ch02/core/deconvolution.py) 与四份合成扫频 WAV 分别统计 $65536$ 点全长支持外误差与 $161$ 点真值支持内误差。

### 2.5 空间协方差估计与 CRB 理论下界

`[已实跑核验]` 本书 [`covariance.py`](../../ch03/core/covariance.py) 计算的是未中心化空间二阶矩。跨库比对前须明确是否减去样本均值，以及分母采用 $L$ 还是 $L-1$。掩码加权估计按权重总和归一化，先除以最大权重以避免下溢，全零权重则明确拒绝；正文 E02-06 以 $10^{-4}, 1, 10^{4}$ 三种公共尺度核验尺度不变性。递推平滑须维护累计权重以消除零初始化偏置（见 E02-05、E02-07）；收缩估计 $(1-\rho)\hat{\mathbf R}+\rho\mu\mathbf I$（$\mu=\operatorname{tr}(\hat{\mathbf R})/M$）仅在原矩阵半正定且 $\mu>0$ 时抬升零特征值。

对于窄带定位精度理论下界，[doatools `performance/crb.py`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/performance/crb.py) 分别提供确定源 `crb_det_farfield_1d`、随机源 `crb_sto_farfield_1d` 与不相关随机源 `crb_stouc_farfield_1d`。接入时需核对三项参数定义：第一，`sigma` 表示噪声**方差**而非标准差；第二，`P` 必须为 $K\times K$ 二维矩阵，传入一维 `[10]` 会被原接口拒绝；第三，方差输出单位随角度输入为 $\mathrm{rad}^2$ 或 $\mathrm{deg}^2$ 变化。

在 $M=6$、阵元间距 $0.014\ \mathrm{m}$、波长 $0.343\ \mathrm{m}$、源矩 $P=10$、噪声方差 $\sigma=1$、$100$ 独立快拍上实跑 `crb_det_farfield_1d`，与第 4 章式(4-30) 闭式解在 $10^{-12}$ 相对容差内吻合：

| 入射方向（相对正横） | 原接口标准差换算（°） | 独立闭式解复核 |
|---|---:|---|
| $0^\circ$ | $1.19419384^\circ$ | $\mathrm{rad}^2$ 方差乘 $(180/\pi)^2$ 后与 $\mathrm{deg}^2$ 调用一致 |
| $60^\circ$ | $2.38838768^\circ$ | $\cos 60^\circ = 1/2$ 令方差增至正横 $4$ 倍、标准差增至 $2$ 倍 |

---

<a id="part-3-geometry"></a>
<a id="coarray"></a>

## 第三部分 · 第 3 章：阵列几何、差分协同阵与标定

对应[第 3 章](../../../../chapters/03_array-geometry.md)。本部分将稀疏阵列、虚拟协方差重建、几何秩与自标定接口集中归位。全部 `doatools` 协同阵与失配模型实跑核验可通过以下命令复跑，结果见[执行契约报告](../../ch03/reports/upstream_coarray_contracts.json)：

```bash
.venv/bin/python -m codes.chapters.ch03.examples.audit_upstream_coarray
.venv/bin/python -m codes.chapters.ch03.examples.self_calibration_demo
```

### 3.1 嵌套阵与互质阵坐标及连续差集

`[已实跑核验]` 固定 [doatools `model/arrays.py`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/model/arrays.py) 与 [`model/coarray.py::WeightFunction1D`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/model/coarray.py) 生成稀疏几何与有符号差分滞后权重。基础网格间距 `d0` 代表固定物理硬件间距，不可随频率改变。统一取 $d_0 = 0.02\ \mathrm{m}$ 实跑三种常见配置，其几何与差集区别如下：

| 调用与参数 | 以 `d0` 为单位的阵元索引 | 差异滞后总数 / 中心连续段 / 单侧虚拟维数 $M_v$ | 接入核对重点 |
|---|---|---|---|
| `NestedArray(3, 3, d0)` | `{0, 1, 2, 3, 7, 11}` | $23$ / $23$ / $12$ | 物理孔径 $11d_0$，无孔洞，与正文六麦例一致 |
| `CoPrimeArray(3, 4, d0, mode='m')` | `{0, 3, 6, 9, 4, 8}` | $17$ / $13$ / $7$ | 图 10 六麦基本互质阵；返回索引**未升序排列**，须保持通道对应 |
| `CoPrimeArray(3, 4, d0)` | `{0, 3, 6, 9, 4, 8, 12, 16, 20}` | $35$ / $29$ / $15$ | 默认 `mode='2m'` 为**九麦**扩展互质阵，不可混作六麦结果 |

阅读 `WeightFunction1D` 需留意两点。第一，`get_central_ula_size()` 从零向正方向寻找首个缺失整数，利用对称性返回含负半部的连续段总长 $2L+1$（单侧虚拟阵维数 $M_v=L+1$），不会对缺孔插值；早期 docstring 的端点描述与实际 `while` 循环差 $1$，应以源码逻辑为准。第二，六麦嵌套阵的 $36$ 个有序麦对共享 $6$ 支物理通道，不能把“$23$ 个滞后”误读为 $23$ 路独立录音或 $23$ 个可分辨声源。

### 3.2 直接增广（DA）与协同阵空间平滑（SS）

`[已实跑核验]` 在 [doatools `estimation/coarray.py::CoarrayACMBuilder1D`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/estimation/coarray.py) 中，同一差分滞后的物理协方差元素先求平均构成 $\vec z = [r[-L], \ldots, r[L]]^\top$，再分两条路径生成 $M_v \times M_v$ 虚拟矩阵，理论出处见 [Pal & Vaidyanathan (2010)](https://authors.library.caltech.edu/records/e8ge0-xc746)：

- **直接增广（`method='da'`）**：按列填入滞后子段形成 Toeplitz 阵 $\mathbf T$（$T_{ij} = r[i-j]$）。有限快拍下即使物理协方差半正定，$\mathbf T$ 仍可能出现负特征值。
- **空间平滑（默认 `method='ss'`）**：计算子段外积平均 $\mathbf R_{\mathrm{ss}} = M_v^{-1}\sum_q \vec z_q \vec z_q^H = \mathbf T\mathbf T^H / M_v$。每项外积半正定故结果恒半正定；输入共轭对称时特征值变为 $\mathbf T$ 特征值的平方除以 $M_v$，从而把负特征值翻正并可能改变排序。

两条分支的物理量纲截然不同。若麦克风谱单位为 $\mathrm{V}$，$\mathbf T$ 的量纲为 $\mathrm{V}^2$，$\mathbf R_{\mathrm{ss}}$ 的量纲为 $\mathrm{V}^4$；输入幅度乘 $2$ 时，DA 乘 $4$、SS 乘 $16$，因此不能将 $\mathbf R_{\mathrm{ss}}$ 当作新增物理通道的声功率直接与原始协方差相减。

在 [E03-07](../../../../chapters/03_array-geometry.md#e03-07)（位置 `{0, 1, 3}`、双源 $0^\circ/30^\circ$、白噪 $0.1$）与单快拍反例 $\vec x = [1, 0, 1]^\top$ 上实跑固定源码（在局部命名空间兼容 NumPy 2 已移除的 `np.float_`/`np.complex_`），逐元素误差均为 $0$。理想双源 DA 特征值为 $[0.1, 0.1, 4.1, 4.1]$、SS 为 $[0.0025, 0.0025, 4.2025, 4.2025]$；单快拍反例 DA 出现负特征值 $[-1/3, 2/3, 2/3, 5/3]$，SS 翻正为 $[1/36, 1/9, 1/9, 25/36]$，表明外积平滑不能凭空恢复不足快拍的真实源秩。

### 3.3 几何秩、无歧义方向域与前向失配模型

`[已实跑核验]` 阵列几何须区分**时延几何秩**与**单频相位唯一性**：共线基线仅定一维投影，平面阵存在法向镜像，三维非共面阵仍须核查相位绕回。[Tucker、Zhao、Ahmad 与 Potter (2022)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9757818/) 证明平面阵单侧无歧义要求最短非零歧义格点范数严格大于 $2$，规则六边形相邻间距 $d = \lambda/\sqrt{3}$ 时恰好相切产生歧义。该临界条件对应正文 $7.5\ \mathrm{cm}$ 环径例约 $5.28\ \mathrm{kHz}$ 的上限；作者 MATLAB 绘图仓 [Alias-free-Arrays](https://github.com/Zhao-Shen/Alias-free-Arrays/tree/4c80e169518d44f8333aac7f13c935286538f670) 未见代码许可，仅作 `[原理与文献索引]`。[E03-14](../../../../chapters/03_array-geometry.md#e03-14) 与 [E03-15](../../../../chapters/03_array-geometry.md#e03-15) 分别量化了近共面高条件数放大与多频联合消歧的边界。

前向失配模型与未知参数校准是相反方向的操作。[doatools `model/perturbations.py`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/model/perturbations.py) 仅将给定误差注入阵列流形，其中 `GainErrors` 逐通道乘 $1+g_m$、`PhaseErrors` 乘 $e^{\mathrm j\phi_m}$、`MutualCoupling` 左乘矩阵 $\mathbf C$。实跑固定源码暴露出五项输入校验缺陷：

| 原方法与测试输入 | 固定源码实际行为 | 工程接入边界 |
|---|---|---|
| `GainErrors([0.1, 0.2])`、`PhaseErrors([0.1, 0.2])` | 列表转数组写入拼错局部变量，后续仍读原列表 `ndim` 抛 `AttributeError` | 显式传入正确形状的 NumPy 数组 |
| `MutualCoupling` 传入 $2\times 3$ 非方阵 | 方阵校验误用 `and` 而静默放行非方阵 | 调用前独立断言耦合矩阵为 $M\times M$ 方阵 |
| `MutualCoupling` 传入一维数组 | 访问第二维长度时抛 `IndexError` | 入口层先验证 `ndim == 2` |
| `CoarrayACMBuilder1D` 传入 $3\times 4$ 矩阵 | [`ensure_covariance_size`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/estimation/core.py#L14) 重复检查行数，附加列被静默忽略 | 显式检查方阵维数与厄米半正定性 |
| `CoarrayACMBuilder1D` 传入 $3\times 2$ 矩阵 | 行数检查放行，后续向量索引抛 `IndexError` | 不以延迟索引异常代替入口维度校验 |

在未知参数估计侧，[E03-13](../../../../chapters/03_array-geometry.md#e03-13) 展示了参考通道含噪时普通最小二乘出现衰减偏置：真增益 $2$ 仅估得 $1.6$，残差平方和反而由 $4$ 降至 $3.2$。更深层的模型不唯一性见本仓库 [`self_calibration_demo.py`](../../ch03/examples/self_calibration_demo.py)（参考 [Tashev, 2004](https://www.microsoft.com/en-us/research/wp-content/uploads/2004/06/2004-ivantash-icme.pdf) 与 [Weiss & Friedlander, 1990](https://doi.org/10.1007/BF01201215)）。

对 ULA 将全部方向余弦同加偏移 $\delta$、同时给阵元相位乘 $e^{-\mathrm j\kappa m d \delta}$，所有观测复预测逐项不变。若给估计器引入外部相位锚但误设 $+5^\circ$，无噪残差仍低至 $10^{-28}$，正横真角却系统偏移约 $-6.84^\circ$。进行串扰逆补偿 $\mathbf C^{-1}$ 时，还须区分混合后加噪（病态 $\mathbf C$ 大幅放大噪声）与混合前同径噪声。

<a id="sec-39-10"></a>

### 3.4 同步 TDOA 自标定、实测流形与异步多阵列标定

`[源码静态核查]` 当麦克风与声源坐标均未知时，TDOA 自标定需额外求解未知发声时刻偏置 $o_j$，算法背景见 [Kuang 等 (ICASSP 2013)](https://www.lunduniversity.lu.se/lup/publication/e90f122e-669e-44c8-8da8-41fae8645aae) 与 [Zhayida 等 (2016)](https://arxiv.org/html/1610.02392)。审读作者 MATLAB 仓库 [StructureFromSound](https://github.com/kalleastrom/StructureFromSound/tree/9b7db79a489d347bed9a38bd38224e65c273660a)（GPL-3.0）的 [`calcresandjac.m`](https://github.com/kalleastrom/StructureFromSound/blob/9b7db79a489d347bed9a38bd38224e65c273660a/matlab/tdoa/calcresandjac.m)，其残差定义为 $e_{ij} = \|\vec x_i - \vec y_j\| + o_j - D_{ij}$。所有量均以米计，麦 1 为参考时理想偏置为 $o_j = -\|\vec x_1 - \vec y_j\|$，与该仓库部分注释所写符号相反。

静态核查同时记录了该仓库六项直接影响复现的源码障碍：`main.m` 硬编码作者本机路径；`sfs_system_v1` 内部重写声速为 $340\ \mathrm{m/s}$ 而非论文所写 $343\ \mathrm{m/s}$；`tdoa_offset_ransac` 仅抽取 7 麦 6 完整匹配列；`tdoa_offset` 依赖 `multipol` 且含交互调试点 `keyboard`；`bundletdoa.m` 对全部参数做阻尼更新，不自动消除整体刚体平移、旋转与镜像规范自由度；备用入口 `sfs_system_v2` 残留合并冲突标记。

对于实测阵列流形，[HARKTOOL5 3.5.0](https://www.hark.jp/document/tf/generating_transfer_functions/Generating_a_Transfer_Function_Using_HARKTOOL5.html)（HARK License v2.0，限定研发与学术用途）将时间伸展脉冲实测（`calctfrec.c`）与自由场几何生成（`calctfgeo.c`）分开；注意 `calctfgeo.c::writeNormalizeInfo` 忽略关闭归一化的选项并始终输出归一化值，比对实测与几何流形前必须先统一幅相参考。嵌入式固件配置示例可见 [Infineon AN240916](https://documentation.infineon.com/psocedge/docs/fqo1761931960980) 关联的 `cy_afe_configurator_settings.{c,h}`（仅这两份生成配置头标 Apache-2.0，核心算法库另按 EULA 授权）。

若外部方向已知而待定三维基线与固定通道延迟，[E03-16](../../../../chapters/03_array-geometry.md#e03-16) 证明同俯仰四方向虽使方向矩阵满秩，却因高度列与常数延迟列共线而无法解耦；教学核 [`baseline_calibration.py`](../../ch03/core/baseline_calibration.py) 在秩亏时拒绝求解。跨独立晶振设备的异步多阵列标定则进一步引入固定偏移与采样率漂移，三条代表路线对照如下：

| 原始路线 | 输入与额外前提 | 求解目标和关键改变 | 本书当前证据 |
|---|---|---|---|
| [Gburrek 等 2021，§1～2](https://link.springer.com/article/10.1186/s13636-021-00210-x) | 各节点已知阵内几何、阵内通道同步；粗同步关联同一源段，提供方向与声学距离估计（二维） | 联合恢复节点几何，以距离提供尺度；不要求跨节点精确 TDOA | `[原理与文献索引]` 已读原文，未运行系统 |
| [Wang 等 2024 预印本 v1，§II～III](https://arxiv.org/html/2405.19813v1) | 已知阵内几何与同步，跨阵列 TDOA/DOA 与声源运动里程计 | 联合估计节点位姿、固定偏移、速率漂移与源位；以雅可比秩判局部可辨识 | `[原理与文献索引]` 已读模型与秩条件 |
| [Zhang 等 2025 预印本 v1，§II～III](https://arxiv.org/html/2502.06195v1) | 时间 TDOA-S、空间 TDOA-M、DOA、里程计与已知事件间隔 | 利用同阵跨事件与同事件跨阵的时间项差异初始化后做加权非线性拟合 | `[源码静态核查]` 已核作者仓，无明确许可仅索引 |

静态审查 2025 路线作者仓 [Hybrid-TDOA-Multi-Calib](https://github.com/AISLAB-sustech/Hybrid-TDOA-Multi-Calib/tree/4cc21cb06b9f82f83cc90d65a418f2b100748254)（无明确代码许可，仅索引）发现：`SRP-PHAT-DOA.py` 对平面六麦环主动取 $z$ 绝对值强制上半球、并翻转 $y$ 轴；雅可比局部 DOA 取接收传播方向，与本书指源单位向量相反；仿真入口含拼写 `clc7`，声速在 SRP 配置中设 $346\ \mathrm{m/s}$、实录求解配置中设 $340\ \mathrm{m/s}$；`compute_error.m` 仅测单向量旋转夹角而非完整 $\mathrm{SO}(3)$ 测地误差。

---

<a id="part-4-doa"></a>

## 第四部分 · 第 4 章：声源定位（DOA）与声事件定位检测（SELD）

对应[第 4 章](../../../../chapters/04_doa-estimation.md)。本部分涵盖时延互相关与 SRP 加速、近场几何最小二乘、子空间方法与宽带聚焦、直达路径证据、稀疏贝叶斯定位以及 SELD / 语义声学成像接口。

本章纯 NumPy 实跑核验入口如下。若需复跑 `audit_upstream_doa.py`，请另在含同版本 `pyroomacoustics 0.10.0` 与 `SciPy` 的隔离环境中执行：

```bash
.venv/bin/python -m codes.chapters.ch04.examples.audit_said_compression
.venv/bin/python -m codes.chapters.ch04.examples.mdl_repeated_trials
```

### 4.1 GCC-PHAT、SRP-PHAT、分层搜索与 SMP-PHAT

`[已实跑核验]` 时延与可控响应功率类算法的实现差异主要集中在频域加权、近场接口连通性、分数标度及底层整型转换：

- **GCC 加权族**：CC、Roth、SCOT 与 PHAT（[Knapp & Carter, 1976](https://doi.org/10.1109/TASSP.1976.1162830)）改变了同一互谱的频率权重。在未平滑的单帧周期图中 $\sqrt{S_{11}S_{22}} = \lvert S_{12}\rvert$，导致 SCOT 与 PHAT 退化相同；跨实现比较前须统一谱平滑窗与分母地板。PHAT 归一化后频谱不再保持有限支撑，补零至 $2L-1$ 不再保证与线性互相关严格等价。
- **PRA `SRP` 近场未连通与分数标度差**：核查 `pyroomacoustics` 0.10.0 [`doa/doa.py`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/doa/doa.py) 与 [`doa/srp.py`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/doa/srp.py) 发现：`DOA.__init__` 构造 `ModeVector` 时漏传 `mode` 参数（始终退回默认 `'far'`），候选半径 `r` 也未进入 `GridCircle/GridSphere`。实跑传入双半径 `[0.2, 0.5]` 直接抛 `ValueError`；单半径 `[0.2]` 虽可构造，但候选点范数仍为 $1$ 且相位表与远场完全一致。此外，PRA 的 `SRP._process` 将各通道分别单位化并加方向无关常数 `T*M*F` 再除以 `T*F*P`，全部高于地板时等于本书 `srp_phat` 分数的 $2$ 倍加 $M/P$，绝对谱高与峰背比不可直接混比。
- **分层搜索与矩阵加速**：[ODAS `mod_ssl.c`](https://github.com/introlab/odas/blob/bcb845434495e293df3d48f1203b7a86e1852449/src/module/mod_ssl.c)（`[源码静态核查]`，[Grondin & Michaud, 2019](https://arxiv.org/abs/1812.00115)）先在粗球面选候选再局部细化，每检出一峰便置零邻域相关项以搜次峰；其 `pots` 分数乘以 `interpRate`，既非米制坐标也非概率。SVD-PHAT（[单源](https://arxiv.org/abs/1811.11785)、[多源](https://sls.csail.mit.edu/publications/2019/Grondin_Interspeech-2019.PDF)）通过截断 SRP 矩阵降维，[X-SRP](https://arxiv.org/html/2405.02991v2) 将互相关、麦对与搜索解耦，两者均归为 `[原理与文献索引]`。
- **SMP-PHAT 合并重复基线与未定义行为缺陷**：[SMP-PHAT](https://github.com/FrancoisGrondin/smpphat/blob/6fd33e6eb3251078a4cd9793dde909e2500265cc/src/system.c)（GPL-3.0，[Grondin 等, 2022](https://arxiv.org/abs/2203.14409v1)）在远场将基线向量相同的麦对互谱先求和再共享逆 FFT，相反向量先取共轭。需注意其 `CMakeLists.txt` 硬编码 `-msse3` 与 `-ffast-math`，`wav_construct` 仅支持标准 16-bit PCM，且源码合并容差 `1e-5` 与论文所写 `1e-4` 不同。

在 ARM64（FFTW 3.3.10 单精度）上直接编译调用未修改原 `system.c`，针对四麦菱形（半径 $0.032\ \mathrm{m}$、真角 $45^\circ$、$4\times$ 插值）暴露出真实跨平台缺陷：`system.c` 将可能为负的 `roundf` 结果**先转为 `unsigned int`** 再加中心偏移，触发 C 标准未定义行为。本机编译将全部负值截为 `0`，导致规则阵有 $66$ 项查表索引错位，SRP 与 SMP 最大差高达 $76.56$；两程序峰位恰巧仍落 $45^\circ$，若仅检验 argmax 将彻底漏掉该缺陷，详见[原版报告](../../ch04/reports/smpphat_reference.json)。

在临时隔离目录仅将这两处改为先转有符号整数（[隔离适配脚本](../../ch04/examples/reproduce_smpphat_portable_overlay.py)与[报告](../../ch04/reports/smpphat_portable_overlay.json)）后，规则菱形与 $0.5\ \mathrm{mm}$ 扰动阵相对独立 DFT 基线的最大绝对误差均降至 $1.8\times 10^{-5}$ 以内。

### 4.2 近场 TDOA 非线性最小二乘与可观测性

`[原理与文献索引]` 对应[第 4 章 §4.4](../../../../chapters/04_doa-estimation.md#sec-4-4)。两阶段近场定位将 TDOA 距离差残差按观测协方差加权求解三维坐标。[Chan & Ho (1994)](https://doi.org/10.1109/78.301830) 通过两阶段加权代数求解给出闭式初值，[Foy (1976)](https://doi.org/10.1109/TAES.1976.308294)（Taylor 展开迭代）则围绕当前位置线性化迭代更新，两者不应混称为一般最小二乘优化器。

实现时建议固定三项最小检查：第一，共用参考麦导致各通道 TDOA 观测误差相关，加权矩阵非对角；第二，用有限差分独立核对距离差雅可比矩阵，并将声源逐步移远观察径向条件数退化（收敛至有限距离不代表距离已可观测）；第三，采用多初值或粗网格初始化以识别镜像多解与边界解。

### 4.3 经典空间谱与子空间方法：Bartlett、Capon、MUSIC、`root-MUSIC` 与 ESPRIT

`[已实跑核验]` 经典谱峰与参数化子空间方法在跨库复现时需紧盯以下接口契约：

- **Bartlett / Capon 与 MUSIC 单位不可混比**：[Capon (1969)](https://epsc.wustl.edu/~ggeuler/reading/cam_noise_biblio/capon_1969-ieee-high-resolution_frequency-wavenumber_spectrum_analysis.pdf)（式 18）与 Bartlett 输出候选方向上的功率类量，而 MUSIC 是噪声子空间正交性伪谱，三者峰值高度量纲不同。`pyroomacoustics` [`doa/music.py`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/doa/music.py) 的 `NormMUSIC` 按逐频最大谱值归一化后再跨频聚合，既非噪声协方差预白化，也可能放大纯噪声频点权重。工业接口 [HARK `LocalizeMUSIC`](https://www.hark.jp/document/hark-document-en/subsec-LocalizeMUSIC.html)（`[源码静态核查]`）默认 `WINDOW_TYPE=FUTURE` 使用未来帧（须设 `PAST` 才因果），且方位角以机器人正前为 $0^\circ$、向左为正，GEVD/GSVD 与 SEVD 分支对噪声协方差的使用截然不同。
- **`doatools` `RootMUSIC1D` NumPy 2 兼容边界**：固定 [`estimation/music.py`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/estimation/music.py) 使用了 NumPy 2 已移除的 `np.complex_`，直接调用抛 `AttributeError`。在局部命名空间补回 `complex_ -> complex128` 别名后，对六元半波距 ULA（真角 $30^\circ$）恢复角度 $29.9999997^\circ$。
- **`doatools` `Esprit1D` 重叠视图原地加权偏差**：[Roy & Kailath (1989)](https://alumni.media.mit.edu/~aggelos/papers/roykailath89.pdf) 依赖严格平移不变子阵。固定 [`estimation/esprit.py`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/estimation/esprit.py) 存在两处问题：其一，实际默认 `formulation='ls'` 而 docstring 误写 TLS；其二，第 120–125 行切片 `Es1 = Es[:-displacement, :]` 与 `Es2 = Es[displacement:, :]` 共享内存视图，随后的原地行加权重复缩放重叠行，直接破坏移位不变关系。

在 8 元半波距 ULA、总体协方差 $\mathbf R = \mathbf A\mathbf A^H + 0.1\mathbf I$、真角 $-5^\circ, 10^\circ$ 上实跑未修改原包（[复现脚本](../../ch04/examples/reproduce_doatools_esprit.py)与[报告](../../ch04/reports/doatools_esprit_reference.json)）：

| 求解方式 | 原版 `row_weights='default'`（°） | 原版 `row_weights='none'`（°） | 独立复制后同加权（°） |
|---|---|---|---|
| LS | $-6.5085,\ 11.5278$（偏差 $\approx 1.53^\circ$） | $-5.0000,\ 10.0000$ | $-5.0000,\ 10.0000$ |
| TLS | $-6.4780,\ 11.4969$（偏差 $\approx 1.50^\circ$） | $-5.0000,\ 10.0000$ | $-5.0000,\ 10.0000$ |

四次原包调用均返回 `resolved=True`，但默认加权产生约 $1.5^\circ$ 系统偏差。接入该版本时显式设 `row_weights='none'`，或在加权前先复制子阵内存即可消除误差。

### 4.4 源数估计与宽带聚焦：AIC/MDL、空间平滑、CSSM、WAVES 与 TOPS

`[已实跑核验]` 子空间算法依赖正确的源数估计、去相干预处理与跨频聚合对齐：

- **AIC/MDL 常数口径与下溢边界**：[Wax & Kailath (1984)](https://doi.org/10.1109/ICASSP.1984.1172389) 与 [(1985)](https://doi.org/10.1109/TASSP.1985.1164557) 的 [doatools `source_number.py`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/estimation/source_number.py) 接口要求**升序**特征值：`aic` 内部评分等于本书去常数公式的一半，`mdl` 保留公共惩罚 $\frac{1}{2}\ln N$（不改变最优源数）。更关键的是，原 `ld_stat` 直接计算特征值乘积，在极小特征值尺度下会下溢并返回正无穷；本书 `doa.py::mdl_source_count` 改用平移对数和保持跨尺度稳定，详见 [E04-05](../../../../chapters/04_doa-estimation.md#e04-05) 与[第 0 章对数域防下溢](06_frontier_and_verification.md#ch00-verification)。
- **MDL 重复抽样对照（E04-06）**：运行 [`mdl_repeated_trials.py`](../../ch04/examples/mdl_repeated_trials.py)（4 麦半波距 ULA、$\pm 30^\circ$、每组 $200$ 次独立复高斯试验、固定随机种子）：$100$ 快拍独立双源 $200/200$ 选 $2$，降至 $16$ 快拍为 $163/200$；完全相干双源 $199/200$ 选 $1$（反映有效信号秩为 $1$）；有色纯噪声 $\operatorname{diag}(9,4,1,1)$ 时尽管无物理声源仍 $200/200$ 误报 $2$。
- **前后向空间平滑**：[doatools `preprocessing.py::spatial_smooth(R, l, fb)`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/estimation/preprocessing.py)（理论条件见 [Shan, Wax & Kailath, 1985](https://doi.org/10.1109/TASSP.1985.1164649)）的参数 `l` 是**子阵个数**而非子阵长度，输出维数为 `M - l + 1`。实跑确认浮点复矩阵与手算吻合，而整数矩阵输入因原地浮点写入抛类型错误。
- **PRA `CSSM`、`WAVES` 与 `TOPS` 实跑索引缺陷**：对 `pyroomacoustics` 0.10.0 三类宽带子空间方法执行原代码实跑核验，原理论出处分别为 [Wang & Kaveh (1985)](https://doi.org/10.1109/TASSP.1985.1164667)、[Di Claudio & Parisi (2001)](https://doi.org/10.1109/78.950774) 与 [Yoon, Kaplan & McClellan (2006)](https://doi.org/10.1109/TSP.2006.872581)，三者均暴露频点索引错位：

    - `cssm.py`（第 108、156 行）与 `waves.py`（第 104、148 行）剔除无效 `freq_bins` 后仍用循环下标 `j` 访问未经筛选的 `C_hat[j]`。人工剔除三频 `[10, 20, 30]` 首频后，CSSM 辅助方法返回 $\operatorname{diag}(13, 2, 2)$ 而非正确值 $\operatorname{diag}(25, 2, 2)$；WAVES 拼接矩阵首行返回 $[3/\sqrt{5}, 8/\sqrt{10}]$ 而非 $[8/\sqrt{10}, 15/\sqrt{17}]$。此外，非酉聚焦还会把白噪声变为 $\sigma^2 \mathbf T\mathbf T^H$，见 [E04-17](../../../../chapters/04_doa-estimation.md#e04-17) 与 [E04-18](../../../../chapters/04_doa-estimation.md#e04-18)。
    - `tops.py`（第 117、136 行）构造了真实 FFT bin 差，计算时却以列表下标 `k` 索引 `Phi[k]`。对三元非共线阵、bins `[10, 20, 30]`、参考 bin `20`、真角 $30^\circ$ 运行完整 `TOPS` 类，原实现峰位偏移至 **$49^\circ$**，而独立已知导向跨频正交投影在 $30^\circ$ 处残差小于 $10^{-12}$。

<a id="dp-rtf-espsr"></a>

### 4.5 直达路径筛选与工业 Capon 接口：DPD、DP-RTF 与 ESP-SR

`[源码静态核查]` 在混响环境中，单频高相干或秩一二阶矩无法排除同源相干反射，见 [E04-20](../../../../chapters/04_doa-estimation.md#e04-20)。直达占优检验（DPD：[Nadiri & Rafaely, 2014](https://doi.org/10.1109/TASLP.2014.2337846)；[Rafaely & Alhaiany, 2018](https://arxiv.org/html/2310.03688v1)）与直达相对传递函数（DP-RTF：[Li 等, 2016](https://doi.org/10.1109/TASLP.2016.2598319)）采取不同建模路径：

| 路线 | 处理的对象 | 新增的模型条件 | 本书实际范围 |
|---|---|---|---|
| 平滑后奇异值比 DPD | 球谐声场的局部空间统计 | 球阵编码、径向补偿、跨频同坐标与足够局部样本 | 原论文与后续作者说明；未实现完整 DPD |
| 声场指向性 DPD | 球谐系数对应的扫描声场 | 阶数、球谐声场模型、方向性度量和阈值 | 2018 作者替代方案；免去频率平滑与特征分解 |
| DP-RTF | 双通道 CTF 首系数比 | 跨帧卷积模型、首段直达假设、PSD 差分与噪声平稳性 | E04-21 复算人工帧 CTF 交叉关系与条件数 |
| 普通单频相干度/秩检查 | 麦克风总声场 | 单频二阶统计 | E04-20 证明单频秩一无法独立确认直达声 |

审读作者 MATLAB 实现 [Audio-WestlakeU/DP_RTF_SSL](https://github.com/Audio-WestlakeU/DP_RTF_SSL/tree/b83e6e672f8248a11feb326d44aef6a333cbc709)（无明确代码许可，仅静态审读）：`stft.m` 在 $16\ \mathrm{kHz}$ 下采用 $256$ 点（$16\ \mathrm{ms}$）Hamming 窗与 $64$ 点（$4\ \mathrm{ms}$）帧移；`DP_RTF.m` 统计段 $D=30$ 实际时长为 $120\ \mathrm{ms}$，源码注释误写作 `120 s`；默认 $T_{60}=400\ \mathrm{ms}$ 对应 $Q=20$（上限 $50$），每个频点至少需要 $2Q-1=39$ 个有效语音 PSD 段，不足时静默置零，调用方切莫把零特征误读为 $0^\circ$ 方向。

工业嵌入式参考接口见乐鑫 [ESP-SR DOA](https://github.com/espressif/esp-sr/tree/76581015af7075681814627a5bb03d2f3f328f8a)（v2.5.5，[官方文档](https://docs.espressif.com/projects/esp-sr/en/latest/esp32/direction_of_arrival/README.html)）。其公开头文件标注 Apache-2.0，而链接的预编译静态库 `libesp_audio_processor.a` 受 Espressif 根许可约束。接入时需核对两类核心契约：

- **布局、频格与坐标**：面向 ESP32-P4/S31（2～8 麦），每块 $128$ 点（$8\ \mathrm{ms}$ at $16\ \mathrm{kHz}$）要求按通道连续的 **planar** 布局，不可直接送入交织 WAV。默认 $256$ 点 FFT 物理频格为 $62.5\ \mathrm{Hz}$，配置扫描频率为 $1500\text{～}4500\ \mathrm{Hz}$ 步长 $100\ \mathrm{Hz}$（非 $62.5\ \mathrm{Hz}$ 整数倍），实际映射位于闭源库内。方位角自 $+x$ 逆时针 $0\text{～}350^\circ$（步长 $10^\circ$），与本书宽侧角换算为 $\theta = 90^\circ - \varphi$。
- **VAD 冻结与测试口径**：`VAD = 0` 时冻结自适应协方差更新并返回**上一帧旧角度**，错误返回 `-1`。接入第 9 章追踪器时须结合有效标志过滤，防止把冻结旧值重复当作新观测导致虚假置信收缩。源码 `test_doa_accuracy.cpp` 强制 `VAD=1` 测试 $12$ 方向 $\times 64$ 块（跳过前 $10$ 暖机块得 $648$ 有效块），最终断言仅检查 $768$ 次返回均无 `-1`，准确计数仅打印未断言。

### 4.6 稀疏重构与贝叶斯定位：FRIDA、组稀疏、SBL 与 RobustSBL

`[已实跑核验]` 稀疏与无网格方法对维度、噪声模型与求解器条件尤为敏感：

- **FRIDA**（`[源码静态核查]`）：`pyroomacoustics` [`doa/frida.py`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/doa/frida.py)（[Pan 等, 2017](https://doi.org/10.1109/ICASSP.2017.7952744)）针对二维平面非规则阵与不相关远场源，遇到 `dim==3` 直接报错；`signal_type='visibility'` 与 `'raw'` 统计意义不同，且构造函数默认 `n_rot=1` 与 docstring 所写 `10` 不一致。
- **组稀疏、L1-SVD 与原子范数**（`[源码静态核查]`）：[doatools `estimation/sparse.py`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/estimation/sparse.py) 的 `GroupSparseEstimator` 与 `SparseCovarianceMatching` 在选峰阶段仍需传入源数 `k`，正则参数 `l` 在三种优化形式下量纲不同；[`l1_svd(Y, k)`](https://github.com/morriswmz/doatools.py/blob/9469db201e0418aef6b97583ef54b6fec2769502/doatools/estimation/preprocessing.py) 仅返回 $M\times k$ 压缩观测而非方向。原子范数（[Tang 等, 2013](https://people.eecs.berkeley.edu/~brecht/papers/12.Tang.EtAl.ctscs.pdf)；[Yang & Xie, 2015](https://doi.org/10.1109/TSP.2015.2420541)）依托线谱 $\sin\theta$ 映射，仍受最小谱间隔约束。
- **多快拍多频 SBL 实跑核验**：作者 Python 核 [gerstoft/SBL `sbl.py`](https://github.com/gerstoft/SBL/blob/d4bba35e9b60907d3024473ba5a41046450baae0/SBL_MF_Python/sbl.py)（GPL-3.0，[Gerstoft 等, 2016](https://doi.org/10.1109/LSP.2016.2598550)）输入字典为 `M × G × F`、观测为 `M × L × F`，与本书 `M × F × T` 后两轴互换；噪声估计分母为 `M - Nsource`，要求已知源数与空间白噪声。

使用独立调用脚本 [`reproduce_sbl_reference.py`](../../ch04/examples/reproduce_sbl_reference.py) 在 4 麦半波距 ULA、$1\ \mathrm{kHz}$、$-80^\circ\text{～}80^\circ$（步长 $1^\circ$）、$200$ 快拍、上限 $1000$ 次更新下实跑五工况，完整输出见[SBL 报告](../../ch04/reports/sbl_reference.json)：

| 工况设定 | 真实方向（°） | SBL 峰方向（°） | 实际更新次数 | 停止原因 |
|---|---|---|---|---|
| 落格点、20 dB 白噪声 | $-30,\ 30$ | $-30,\ 30$ | $309$ | 满足更新阈值 |
| 离网格（均偏 $0.5^\circ$） | $-29.5,\ 30.5$ | $-30,\ 31$ | $168$ | 满足更新阈值，保留 $0.5^\circ$ 量化误差 |
| $-10\ \mathrm{dB}$ 低信噪比白噪声 | $-30,\ 30$ | $-21,\ 31$ | $1000$ | 达到迭代上限，未收敛 |
| 20 dB 空间有色噪声 $[0.9^{\lvert i-j\rvert}]$ | $-30,\ 30$ | $-30,\ 30$ | $259$ | 满足更新阈值 |
| 错设源数 `Nsource = 1` | $-30,\ 30$ | $30$ | $1000$ | 达到迭代上限，漏检一源 |

- **RobustSBL**（`[源码静态核查]`）：[NoiseLabUCSD/RobustSBL `SBL_v5p12.m`](https://github.com/NoiseLabUCSD/RobustSBL/blob/d746266a1336d4467f60b6f7b7e8b4695a01d26d/_common/SBL_v5p12.m)（MIT，[Mecklenbräuker 等, 2024](https://doi.org/10.1016/j.sigpro.2024.109461)）提供 Gauss、t、Huber 与 Tyler 四种异常快拍加权损失。其首个返回值是峰索引 `Ilocs` 而非头注残留所写的功率向量；实验脚本 `SingleMC_SNR_fixedDOA.m` 当前循环仅跑单个 SNR 点 `isnr=6`，直接执行不等于复现完整 SNR 曲线。

<a id="said-semantic-imaging"></a>

### 4.7 学习式定位、SELD 与语义声学成像

`[已实跑核验]` / `[源码静态核查]` 神经定位与 SELD 模型需严格区分输入特征、输出表示与挑战赛届次，避免跨体系混比：

| 路线 / 仓库 | 许可与证据层级 | 输入特征与阵列前提 | 输出表示与关键边界 |
|---|---|---|---|
| GCC / PHAT 图 / STFT 相位 CNN | `[原理与文献索引]` | [Xiao 2015](https://doi.org/10.1109/ICASSP.2015.7178484) GCC 向量；[Zhao 2021](https://www.apsipa.org/proceedings/2021/pdfs/0000974.pdf) 互质阵 PHAT 图；[Chakrabarty 2019](https://www.audiolabs-erlangen.de/resources/aps-w23/papers/sap_Chakrabarty2019.pdf) 相位图 | 三者特征维度与多标签容量不同，不可互换 |
| [icoDOA / Cross3D](https://github.com/DavidDiazGuerra/icoDOA) | AGPL-3.0 · `[源码静态核查]` | 二十面体网格或方位俯仰 SRP 图 | `CausConv1d/2d/3d` 不存跨调用状态，核长 $1$ 时 `:-pad` 产生空切片 |
| [FN-SSL / IPDnet](https://github.com/Audio-WestlakeU/FN-SSL/tree/76fcb281be92caf068c712dfb015e354f437260f/IPDnet) | 许可待厘清 · `[源码静态核查]` | 多通道 STFT 复谱（[Wang 等, 2024](https://doi.org/10.1109/TASLP.2024.3507560)） | 先预测直达声 IPD 再经几何字典解码；文件名拼作 `FixedAarryIPDnet.py` |
| ACCDOA / [DCASE2022 基线](https://github.com/sharathadavanne/seld-dcase2022) | 无明确许可 · `[源码静态核查]` | 4 通道 FOA 或 MIC（SALSA-lite，不可混用） | [Multi-ACCDOA](https://arxiv.org/abs/2110.07124) + ADPIT 允许多轨同类重叠，但不等于持久身份 ID；默认 `quick_test=True` |
| [DCASE2025 立体声 SELD](https://github.com/partha2409/DCASE2025_seld_baseline) | 无明确许可 · `[源码静态核查]` | 双声道常规视频音频（双向 GRU 非因果） | 每轨输出 $(x, y, \text{distance})$ 加画内外标志，第三维是距离而非 $z$ 方向 |
| [DCASE2026 Task 3](https://github.com/iranroman/DCASE2026_Task3_SAISELD_baseline) / [SAID](https://github.com/IN03X/SAID) | 无许可 / MIT+Apache（权重非商用） · `[已实跑核验]` | Eigenmike 指定 4 麦（`[6,10,26,22]`，48 kHz，2 s 片段） | 输出 $180\times 360$ 实例语义强度图与 13 类标签；16 查询槽位非并发人数保证 |

对 [SAID](https://arxiv.org/html/2609.31492v1) 后处理压缩单文件 `said/utils/compression.py` 执行纯 NumPy 实跑审计，详见[SAID 压缩报告](../../ch04/reports/said_compression.json)。该核验覆盖格式与体积约束契约，不含神经网络权重推理：

| 人工输入与约束 | 原方法实际输出 | 工程边界结论 |
|---|---|---|
| 高置信检测，能量 `[1, 0.5, 0.09, 0]` | 保留 `[1, 0.5]` 与检测元数据 | 相对峰值截断阈值为 $0.1$，不整条丢弃 |
| 低置信单点 `(359, 0, 1)` | 原点外加 8 个能量 $0.12$ 的边界支持点（横坐标绕回） | 边界点为后处理生成，非额外声学实测 |
| 两条检测小 JSON 目录压缩 | 285 字节增至 353 字节 | 极小输入加边界支持后反而增大体积 |
| 全零 / 非有限能量 | 抛 `ValueError` | 拒绝非法能量，不伪造有效检测 |
| 1 字节上限约束 | 逐级回退后抛 `RuntimeError` 且无临时目录残留 | 确认默认 20 MB 上限的失败清理路径 |

---

<a id="part-5-beamforming"></a>

## 第五部分 · 第 5 章：波束形成、球谐波束与后置滤波

对应[第 5 章](../../../../chapters/05_beamforming.md)。本部分整合了固定与自适应波束、SOF 固件离线设计诊断、`pb_bss` 与 `ESPnet` 掩码导引波束核验、原位于末节的 `openMHA` 双耳波束配置、球谐域波束及单/多通道后置滤波。

<a name="sec-5-1"></a>

### 5.1 固定波束、加载 MVDR 与 SOF 离线设计诊断

`[已实跑核验]` / `[源码静态核查]` 固定与加载波束的评估必须同时报告目标响应、白噪声增益（WNG）与未加载噪声协方差下的输出 SINR：

- **教学核与经典来源边界**：[E05-02](../../../../chapters/05_beamforming.md#e05-02) 表明有限干扰噪比 $\mathrm{INR}=1, 10, 100$ 下双麦 MVDR 真实零点偏离 $30^\circ$，依次落于 $44.82^\circ, 32.03^\circ, 30.21^\circ$，不能写成精确硬零陷。[`beamformer_common_input_demo.py`](../../ch05/beamformer_common_input_demo.py) 在 $10^\circ$ 指向失配下同输入对比 DSB、MVDR、相对加载 MVDR 与 LCMV。[Dolph (1946)](https://doi.org/10.1109/JRPROC.1946.225956) 面向等距同相线阵控制等波纹旁瓣与首零点主瓣宽度；SciPy [`chebwin`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.windows.chebwin.html) 最大值为 $1$ 而非权重和为 $1$，用作空间加权须按导向归一。[Kumatani 等 (IEEE SPM 2012)](https://doi.org/10.1109/MSP.2012.2205285) 对比的是 $32$ 麦球阵与 $64$ 麦长线阵，不同几何的结果不能直接排算法优劣。
- **SOF TDFB 离线设计脚本三项静态缺陷**：[SOF](https://github.com/thesofproject/sof/tree/b6c6a05d52536313fe8e8752b1c4e069b1cc4002/src/audio/tdfb)（BSD-3-Clause）运行时在 [`tdfb.c`](https://github.com/thesofproject/sof/blob/b6c6a05d52536313fe8e8752b1c4e069b1cc4002/src/audio/tdfb/tdfb.c#L511)、[`tdfb_direction.c`](https://github.com/thesofproject/sof/blob/b6c6a05d52536313fe8e8752b1c4e069b1cc4002/src/audio/tdfb/tdfb_direction.c#L539) 与 [`tdfb_ipc4.c`](https://github.com/thesofproject/sof/blob/b6c6a05d52536313fe8e8752b1c4e069b1cc4002/src/audio/tdfb/tdfb_ipc4.c#L124) 中实现了离线预存 FIR 系数查表、时差方向估计与 IPC 切换控制，并非在线求逆 MVDR。

静态审计其离线 MATLAB 设计脚本 `src/audio/tdfb/tune/sof_bf_design.m`（[审计脚本](../../ch05/examples/audit_sof_tdfb_design.py)与[报告](../../ch05/reports/sof_tdfb_design_current.json)）发现三处具体问题：第一，MATLAB `sinc(x) = sin(pi*x)/(pi*x)`，三维扩散场相干度应传 `2*f*d/c`，源码第 123 行却误传 `2*pi*f*d/c` 多乘一个 $\pi$；第二，WNG 循环第 271 行算出 `denom = w^H w`，第 272 行却误读上一 DI 循环末尾留下的 `denom2`；第三，可选仿真分支在方位循环内重置 `nmi` 导致仅保留末方位数据。此外，官方文档所写 512 频点 / Kaiser 窗与固定源码实际 1024 点 FFT / Hann 窗并不一致。

### 5.2 LCMV、Frost、GSC、稳健波束与 Acoustic Rake

`[已实跑核验]` 多约束与时域自适应波束需重点核查约束可行性、阻塞泄漏与上游切片类型：

- **LCMV 奇异约束静默回退**：在 `pb_bss` 实跑核验中，给 `get_lcmv_vector` 传入两条相同约束向量 `[1, 1]` 却要求响应 `[1, 0]`（数学无解），其 `stable_solve` 改走最小二乘返回有限权重 `[0.25, 0.25]`，实际响应 `[0.5, 0.5]`（约束残差 $1/\sqrt{2}$）；同族 `get_lcmv_vector_souden` 直接抛 `NotImplementedError`。调用 LCMV 后应始终独立复算 $\|\mathbf C^H\vec w - \vec f\|_2$。
- **Frost 与 BTK2.0 子带 GSC**（`[源码静态核查]`）：[Frost (1972)](https://doi.org/10.1109/PROC.1972.8817) 在宽带时域抽头上执行投影更新以修正数值漂移；本仓库教学核 `gsc.py::ScalarGSCNLMS` 演示单参考阻塞与已知活动冻结。[BTK2.0](https://github.com/kkumatani/distant_speech_recognition/blob/feff19ec8bcb770f6530fe280dc3ccafc2f5984a/btk20_src/lib/pybeamformer.py)（MIT，旧构建面向 Python 2.7 / SWIG 3 / GSL）提供 `SubbandGSCLMSBeamformer` 与 `SubbandGSCRLSBeamformer`，其示例声速常量为 `343740.0`（配套毫米坐标），前 $128$ 帧输出固定支路同时后台更新权重，每 $4096$ 帧衰减步长，并非时域 Frost 实现。
- **稳健 SOCP 与协方差重构**（`[原理与文献索引]`）：[Vorobyov 等 (2003)](https://users.aalto.fi/~vorobys1/RobBeamformer.pdf) 的球形误差集 SOCP 约束目标幅值下界但不直接控制宽带相位，误差半径覆盖零向量时无可行解；[Gu & Leshem (2012)](https://doi.org/10.1109/TSP.2012.2194289) 的非目标角区谱积分依赖流形与角区划分。
- **PRA `Acoustic Rake` 实跑切片失败**：`pyroomacoustics` 0.10.0 `beamforming.py` 对应 [Dokmanić 等 (2015)](https://arxiv.org/abs/1407.5514)；注意原实验专库 `TimeDomainAcousticRakeReceiver` 采用 CC BY-NC-SA 4.0，与 PRA 的 MIT 许可不同。其 `rake_perceptual_filters` 默认 `d_relax=0.035` s（docstring 误写 30 ms）且在有干扰时会原地修改调用方传入的噪声矩阵 `R_n`。实跑未修改原包（[审计脚本](../../ch05/examples/audit_beamformer_reference.py)与[报告](../../ch05/reports/beamformer_reference_current.json)）调用 `rake_distortionless_filters`（双麦、$8\ \mathrm{kHz}$、滤长 $32$）时，第 1373 行采用浮点除法 `/2` 生成浮点 `L`，第 1375 行切片直接抛 `TypeError` 失败。

<a id="beamformer-upstream-audit"></a>
<a id="per-channel-mask-evidence"></a>

### 5.3 掩码导引统计波束：GEV、BAN、PAN、RTF 与 SDW-MWF

`[已实跑核验]` 使用 [pb_bss 审计脚本](../../ch05/examples/audit_upstream_beamformers.py)（在含 SciPy 的隔离环境执行，[当前报告](../../ch05/reports/upstream_beamformers_current.json)）对 [pb_bss `beamformer.py`](https://github.com/fgnt/pb_bss/blob/10acc347fc9ea21e3d312806a0bd751d0d0af183/pb_bss/extraction/beamformer.py) 与 `solve.py` 的 **13 个未修改原函数、33 组确定性输入**完成实跑核验，并对照 [ESPnet `beamformer.py`](https://github.com/espnet/espnet/blob/be79590bb2ff26ffb01bc825c5f68cb9418b7f0d/espnet2/enh/layers/beamformer.py)（`[源码静态核查]`），梳理出工程部署最常踩坑的六条硬契约：

1. **GEV 与 BAN 同名不同尺度**：GEV 特征向量尺度与相位任意，[Warsitz & Haeb-Umbach (2007)](https://groups.uni-paderborn.de/nt/pubs/2006/WaHa06-2.pdf) 的 BAN 仅归一化幅值而不恢复目标相位。以 $\mathbf R_n = \mathbf I, \vec w = [1, 1]^\top$ 为例，乘 $-1$ 或 $\mathrm j$ 后 BAN 输出分别保留负号与 $\mathrm j$ 相位。静态核对还发现 `pb_bss` 的 `blind_analytic_normalization` 返回已缩放向量，而 `ESPnet` 同名函数返回实增益标量且分母多乘通道数平方 $C^2$（两通道单位向量下前者为 $1$、后者为 $1/4$）。
2. **`phase_correction` 三维批次轴缺陷**：`pb_bss` 第 517–560 行对相邻频率内积累乘相位修正时写死 `axis=0`。实跑三频符号 `(+,-,+)`: 二维 `F × C` 正确修正为 `(+,+,+)`，三维 `B × F × C` 却沿 batch 轴累乘返回 `(+,+,-)`，末频目标响应反号而权重范数毫无异常。若需锚定绝对参考相位，[Pfeifenberger 等 (Interspeech 2017)](https://www.isca-archive.org/interspeech_2017/pfeifenberger17_interspeech.pdf) 的相位感知归一化（PAN）在精确 GEV 方向 $\vec w \propto \mathbf R_n^{-1}\vec a$ 上乘 $C_{\mathrm{PAN}} = (\vec w^H \mathbf R_n \vec a)/(\vec w^H \mathbf R_n \vec w)$ 恢复单位响应；其 250 ms 居中窗含半窗前瞻，并非零延迟。
3. **掩码协方差数据类型与下限陷阱**：实跑 `get_power_spectral_density_matrix` 显示：整数掩码因原地除法抛类型错误；布尔掩码在 NumPy 2 下因移除 `np.asfarray` 抛 `AttributeError`；含负值掩码 `[2, -1]` 被静默接受并生成含负特征值的非有效矩阵 $\operatorname{diag}(2, -1)$；远低于原分母下限 $10^{-10}$ 的极小掩码会受地板压制，使结果严重偏离理论归一化均值。
4. **Souden 复共轭检验与 MERL 选列缺陷**：对应 [E05-11](../../../../chapters/05_beamforming.md#e05-11)，目标传递 $\vec b = [2, 1+\mathrm j]^\top$、$\mathbf R_s = 3\vec b\vec b^H$、$\mathbf R_n = \operatorname{diag}(2, 1)$ 时，`get_mvdr_vector_souden` 选参考 0 返回 `[0.5, 0.5+0.5j]`（保持 $\vec w^H\vec b = 2$），选参考 1 返回 `[0.25-0.25j, 0.5]`（保持 $1+\mathrm j$，显式验证复共轭因子），自动参考在 $\operatorname{diag}(1, 4)$ 下正确选通道 1。相反，相邻的 `get_mvdr_vector_merl` 对所有候选参考输出功率求和后再对标量取 `argmax`，导致**永远错选第 0 列**：实跑对 $\mathbf R_s = \operatorname{diag}(1, 4)$ 返回 `(0.2, 0)` 而非最优 `(0, 0.8)`。
5. **MWF、SDW-MWF 与秩一化简差异**：一般 SDW-MWF 求解 $(\mathbf R_s + \mu \mathbf R_n)\vec w = \mathbf R_s \vec e_{\mathrm{ref}}$；注意 `ESPnet` `get_mwf_vector` 中参数虽名 `psd_n`，实际要求传入**混合观测协方差**。`pb_bss` `get_wmwf_vector` 实现的是秩一化简 $\boldsymbol\Phi / (\mu + \operatorname{tr}\boldsymbol\Phi)$：在全秩 $\mathbf R_s = \operatorname{diag}(2, 1), \mathbf R_n = \mathbf I, \mu = 1$ 上实跑得 `[0.5, 0]`，与一般解 `[2/3, 0]` 不同；退化为秩一 $\mathbf R_s = \operatorname{diag}(2, 0)$ 时两者才一致。
6. **`stable_solve` 维度约定**：要求二维列矩阵右端，传入一维 NumPy 向量直接抛 `IndexError`。

2024～2026 年掩码导引波束的代表性扩展方向对照如下，均属 `[原理与文献索引]` 或 `[源码静态核查]`：

| 近年路线与出处 | 解决的核心痛点 | 关键约束与前提 |
|---|---|---|
| [ASA 注意力 SCM 聚合 (Interspeech 2024)](https://www.isca-archive.org/interspeech_2024/tammen24_interspeech.pdf) | 移动目标下固定递推平均滞后，结合 TAC 泛化通道数 | 整段注意力非因果；训练期采用理想掩码，评测期换网络掩码 |
| [iDeepPE (IEEE SPL 2025)](https://doi.org/10.1109/LSP.2025.3599455) | 将波束端语音概率与 PSD 传给后置 LSA 滤波联合估计 | 源码含非因果 BMC-MCRA，未见明确代码许可仅索引 |
| [联合学习 WNG 下限 MVDR (Interspeech 2026)](https://doi.org/10.21437/Interspeech.2026-2212) | 替代固定对角加载，可微层按频预测 WNG 门限 | 复掩码先生成噪声声像再求外积；仍依赖远场几何与方向 |
| [逐通道平方根掩码在线 SCM (2026 预印本)](https://arxiv.org/html/2607.26623v1) | 逐通道预加权再求最近 $P$ 帧外积平均（见 E05-12） | 半正定但不再保证保留原 RTF 与单源秩一结构；含分析帧延迟 |

### 5.4 双耳波束与 `openMHA` 工程配置

`[源码静态核查]` 双耳波束不仅需要降噪，还需保持目标与背景的耳间时间、声级与相干线索。正文 [E05-18～E05-20](../../../../chapters/05_beamforming.md#e05-18) 复用本书 MVDR/LCMV 数值核，分别检验两耳目标声像、干扰复比保持（[Hadad 等, 2016](https://sharongannot.group/wp-content/uploads/2021/04/2016030110.pdf)）与残余背景相干性（心理声学取舍见 [Gößling 等, 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7225838/)）。

工程对照实现为 [openMHA v4.18.1](https://github.com/HoerTech-gGmbH/openMHA/blob/0b9f087e514f9cc0a901fcde9db17de35f9ec438/examples/06-binaural-beamformer/beamformer.cfg)（AGPL-3.0）。其双耳波束示例接受 `[front-left, front-right, rear-left, rear-right]` 四路输入，采样率 $16\ \mathrm{kHz}$、每块 $160$ 点、分析窗 $320$ 点、FFT $512$ 点（$257$ 单边频点）。

权重分发与滤波拆分为两个插件：[`acSteer.cpp`](https://github.com/HoerTech-gGmbH/openMHA/blob/0b9f087e514f9cc0a901fcde9db17de35f9ec438/mha/plugins/acSteer/acSteer.cpp) 从预存权重表按角度分发左右两组权重，全表覆盖 $2$ 参考耳、$73$ 角度（$-180^\circ\text{～}+180^\circ$ 步长 $5^\circ$）、$4$ 通道与 $257$ 频点，共 $150088$ 个复系数；[`steerbf.cpp`](https://github.com/HoerTech-gGmbH/openMHA/blob/0b9f087e514f9cc0a901fcde9db17de35f9ec438/mha/plugins/steerbf/steerbf.cpp) 执行权重共轭与输入乘加输出左右双路。该执行路径为高速固定查表，不含实时矩阵求逆。面向听障语音增强的独立公开评测可关注 [CHiME-9 ECHI 任务](https://www.chimechallenge.org/challenges/chime9/task2/index)（`[外部数据与硬件]`）。

### 5.5 球谐域波束形成与空间功率图

`[源码静态核查]` 球面阵列处理（对应 §5.8）在跨库阅读时最易混淆三项约定：模态响应是否已乘 $4\pi \mathrm j^n$、刚性球 Hankel 函数种类（取决于时间相位符号）以及余纬角与仰角的区分。

- **`sound-field-analysis`（sfa，MIT）**：[`process.py::spatFT`](https://appliedacousticschalmers.github.io/sound_field_analysis-py/reference.html) 与 `gen.py::radial_filter` 实现球谐分解与默认 $40\ \mathrm{dB}$ 反正切软限制径向补偿。注意 `array_extrapolation(..., normalize=True)` 已含 `4*pi*i**n`，而 `bn_open_omni` 仅返回球 Bessel 函数；`bn_rigid_omni` 采用第二类球 Hankel 函数；`sph_harm` 采用余纬角。固定提交仍引用 NumPy 2 与 SciPy 1.18 已移除的 `np.NAN/PINF/NINF` 及 `scipy.special.sph_harm`，在现代环境需先适配。
- **Politis `Spherical-Array-Processing`（BSD-3-Clause，MATLAB）**：[`arraySHTfiltersTheory_softLim.m`](https://github.com/polarch/Spherical-Array-Processing) 与实测正则拟合依赖作者另两仓 [`getSH.m`](https://github.com/polarch/Spherical-Harmonic-Transform/blob/30ec1454ab654a0432eafd168da7bee72ecca3fc/getSH.m)（弧度制 `[azi, inclination]`）与 [`sphModalCoeffs.m`](https://github.com/polarch/Array-Response-Simulator/blob/1ebfb28296736c52691c63e1aa336a7bd0d6216b/sphModalCoeffs.m)，注意后者的 `directional` 分支头注把全向 `1` 与偶极 `0` 写反。其 `beamWeightsDolphChebyshev2Spherical` 旁瓣参数为**线性幅度比**而非 dB；`sphMVDR` 与 `sphLCMV` 接收 $(N+1)^2$ 维模态协方差，经过径向补偿后必须同步传播噪声协方差 $\mathbf B^{-1}\mathbf R_n\mathbf B^{-H}$，不能沿用阵元域白噪声假设。
- **SAF C/C++ 实现**：阅读顺序为 [`saf_sh.h`](https://github.com/leomccormack/Spatial_Audio_Framework) 到示例 `array2sh.c`（阵元编码）、`beamformer.c` 与 `powermap.c`（空间功率图）。其中 `beamformer.c` 先将 FuMa/SN3D 转为内部 ACN/N3D，再合成固定 cardioid、hypercardioid 或 max-$\vec r_E$ 虚拟麦并在转向时线性交叉淡化，要求严格 `BEAMFORMER_FRAME_SIZE` 块长，并非在线 MVDR。更深入的 FOA/Ambisonics 与可穿戴空间库（`spharpy`/`sofar`/`spaudiopy`）详见[第 14 章源码契约](06_frontier_and_verification.md#ch14-wearable)。

<a id="mcra-postfilter"></a>

### 5.6 单/多通道后置滤波与噪声估计算法

`[源码静态核查]` / `[原理与文献索引]` 对应[第 5 章 §5.7](../../../../chapters/05_beamforming.md#sec-5-7) 与[第 10 章](../../../../chapters/10_engineering-practice.md)。后置滤波须把**噪声谱跟踪**与**谱增益施加**拆开审视：

- **BTK 多通道 Zelinski / McCowan 后滤**：[`postfilter.h/.cc`](https://github.com/kkumatani/distant_speech_recognition/blob/feff19ec8bcb770f6530fe280dc3ccafc2f5984a/btk20_src/postfilter/postfilter.h)（原论文 [McCowan & Bourlard, IEEE TSAP 2003](https://doi.org/10.1109/TSA.2003.818212)）中，`ZelinskiPostFilter` 提供互谱实部（REAL）与复平均模（ABS）两分支；`McCowanPostFilter` 引入噪声相干度修正（默认阈值 $0.99$）。模型失配时互谱估计的目标 PSD 可能为负；若自谱与互谱同时为零，源码 `0/0` 先产生 NaN 且普通限幅比较无法将其夹回 `[1e-4, 1]`，接入时须加零分母旁路。
- **MCRA、IMCRA 与 OM-LSA**：[MCRA (Cohen & Berdugo, 2002)](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Jan2002.pdf) 由平滑谱与局部最小值的比值估计语音存在概率以门控噪声递推；[IMCRA (Cohen, 2003)](https://israelcohen.com/wp-content/uploads/2018/05/SAP_Sep2003.pdf) 改用两阶段平滑与最小值搜索抑制强语音泄漏并补偏差校正。[OM-LSA](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/IWAENC2006_Habets.pdf) 在对数谱幅度增益 $G_{H_1}$ 与无语音下限 $G_{\min}$ 间采用**几何加权** $G = G_{H_1}^p G_{\min}^{1-p}$。例如 $G_{H_1}=0.8, G_{\min}=0.1, p=0.5$ 时几何组合得 $\sqrt{0.08}\approx 0.283$，而非算术平均 $0.45$。注意 [Habets & Cohen (2006)](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/IWAENC2006_Habets.pdf) 进一步将 $G_{\min}$ 改为干扰相关形式并引入非因果先验 SNR，引用时勿与标准版混写。
- **WebRTC 工业降噪路径**：[WebRTC `modules/audio_processing/ns/`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/ns/) 通过 `QuantileNoiseEstimator`、`NoiseEstimator` 与 `SpeechProbabilityEstimator` 实现分位数噪声跟踪与语音概率控制。它提供完整的产品级状态机，但并非 MCRA/OM-LSA 的逐式复刻。

**最小验证步骤**：构造底噪平台从 $1$ 阶跃至 $4$ 并叠加持续窄带语音的合成功率序列，分别测量噪声跟踪响应时间、强语音段是否误抬底噪、突发噪声恢复时间以及全零谱的除零保护。

---

<a id="part-6-tracking"></a>
<a id="tracking-upstream-audit"></a>
<a id="tracking-contract-audit"></a>
<a id="tracking-model-lifecycle-sphere"></a>

## 第六部分 · 第 9 章：声源追踪、多目标关联与评测

对应[第 9 章](../../../../chapters/09_source-tracking.md)。本部分核验单目标滤波、随机有限集与多目标数据关联、ODAS 与 SAF 工程生命周期，以及 LOCATA 评测框架的静态差异。本章实跑审计入口为 `codes/chapters/ch09/examples/audit_tracking_upstream_interfaces.py` 与 `audit_upstream_tracking_contracts.py`（在含 SciPy 的隔离环境运行），结果分别保存于[接口报告](../../ch09/reports/tracking_upstream_interfaces_current.json)与[契约报告](../../ch09/reports/upstream_tracking_contracts_current.json)。

### 6.1 单目标滤波与 FilterPy 上游实跑诊断

`[已实跑核验]` 本书平面方位以 $+y$ 为 $0^\circ$、向 $+x$ 为正，位置观测映射为 `atan2(x - x0, y - y0)`，例如相对位置 $(1, 2)$ 对应 $26.565^\circ$；对接极角库 `atan2(y, x)` 时必须显式转换。时间协议上须区分状态有效时刻、发布时刻与波束消费时刻（[E09-08](../../../../chapters/09_source-tracking.md#sec-9-6)、[E09-15](../../../../chapters/09_source-tracking.md#e09-15)），相关观测不可当作独立证据重复更新（[E09-17](../../../../chapters/09_source-tracking.md#e09-17)）。

在隔离环境中实跑固定 [FilterPy](https://github.com/rlabbe/filterpy/blob/3b51149ebcff0401ff1e10bf08ffca7b6bbc4a33/filterpy/kalman/IMM.py)（MIT），定位到四项高频踩坑边界：

1. **过程噪声两函数物理量纲不同**：`Q_discrete_white_noise(dim=2, dt=0.5, var=2)` 将参数解释为分段恒定加速度方差，输出 $\begin{bmatrix}0.03125 & 0.125 \\ 0.125 & 0.5\end{bmatrix}$；`Q_continuous_white_noise(dim=2, dt=0.5, spectral_density=2)` 对连续白加速度谱密度积分，输出 $\begin{bmatrix}1/12 & 0.25 \\ 0.25 & 1\end{bmatrix}$（见 [E09-04](../../../../chapters/09_source-tracking.md#e09-04)）。固定增益 `GHKFilter` 加速度修正含 `2*k/dt**2`，对照 $\alpha\text{-}\beta\text{-}\gamma$ 教材公式时须对齐定义。
2. **`ExtendedKalmanFilter.predict_update()` 与 `predict(); update()` 不等价**：前者在**预测前**的旧状态处求观测雅可比，却把**预测后**状态送入观测函数，且缺少自定义角度残差钩子。在初值均值 $1$、方差 $1$、转移系数 $2$、观测 $h(x)=x^2, z=4$ 实跑核验：`predict(); update()` 得正确增益 $16/65 \approx 0.2462$、后验方差 $4/65 \approx 0.0615$，而 `predict_update()` 返回错误增益 $0.4706$、后验方差 $0.2353$；由于本例新息恰为零，仅看均值完全察觉不到错误。更严重的是，向 `predict_update(z=None)` 传入缺测会直接抛 `TypeError` 且已提前改写内部增益与新息方差，并非原子失败。角度跨界（$179^\circ$ 与 $-179^\circ$）须走分步 `update(residual=...)`。
3. **`IMMEstimator` 融合权滞后与缺测 `update(None)` 偏差**：[IMM 原论文 (Blom & Bar-Shalom, 1988)](https://doi.org/10.1109/9.1299) 要求用传播后的模式先验 $\bar{\vec c} = \vec\mu \mathbf M$ 融合总体矩。实跑零过程方差双标量模型（初值均 $0, 10$、模式概率 $0.75, 0.25$）显示：`predict()` 仍用旧 `mu` 融合，把本应保持不变的总体均值 $2.5$ / 方差 $20.5$ 算成 $2.3354$ / $19.6007$；调用 `update(None)` 时子 KF 将新息置零却沿用上次观测的新息方差算似然，使无观测时的模式概率从 $(0.8495, 0.1505)$ 误漂至 $(0.9040, 0.0960)$。正确做法见教学核 [`imm_teaching.py`](../../ch09/core/imm_teaching.py) 与 [E09-18](../../../../chapters/09_source-tracking.md#e09-18)，保留完整 $1/\sqrt{2\pi S_j}$ 高斯密度归一且缺测仅推进马尔可夫先验。
4. **UKF 权重与球面 vMF 更新**：[MerweScaledSigmaPoints](https://doi.org/10.1109/JPROC.2003.823141) 的均值权 `Wm` 与协方差权 `Wc` 可取负值，固定版在 `predict()` 加过程噪声后重新生成 sigma 点，实跑标准正态平方变换准确复现均值 $1$、方差 $2$。三维球面追踪见 [Traa & Smaragdis (2014)](https://www.mit.edu/~paris/pubs/traa-mlsp2014.pdf) 与教学核 [`spherical_tracking.py`](../../ch09/core/spherical_tracking.py)（E09-20）：右手绕 $+z$ 旋转 $+90^\circ$ 将本书方位 $30^\circ$ 映射至 $-60^\circ$；vMF 自然参数直接相加，先验浓度 $3$ 沿 $+y$、观测浓度 $4$ 沿 $+x$ 得后验浓度 $5$ 沿 $[0.8, 0.6, 0]^\top$，极点处方位无定义且面积微元含 $\cos\phi_{\mathrm{el}}$。

### 6.2 粒子滤波、数据关联与随机有限集：SIR、JPDA、GM-PHD、MHT 与 Vo 归档

`[已实跑核验]` / `[源码静态核查]` 多源场景下需把**状态滤波**、**观测关联**与**目标数管理**三层契约分开核验：

- **SIR 粒子滤波与对数域防下溢**：未重采样时旧权重必须持续乘入新似然（[E09-07](../../../../chapters/09_source-tracking.md#sec-9-6)），极小权重须在对数域用 log-sum-exp 维护以区分浮点显示下溢与数学零概率（[E09-12](../../../../chapters/09_source-tracking.md#e09-12)）。双峰对称后验的单一圆周均值可能落于两峰中间，需保留多峰或混合表示。辅助粒子滤波（APF，Pitt & Shephard 1999）构造提议权重而非自动剔除杂波。
- **GNN 交叉错配与 `Stone Soup` JPDA**：本仓库 [`tracking_crossing_dropout_demo.py`](../../ch09/tracking_crossing_dropout_demo.py) 构造了两轨 $40^\circ$ 交叉的确定性反例：两种一对一分配角残差平方和均为 $2\ \mathrm{deg}^2$，集合 OSPA 为 $0$，硬关联身份却全错（角误差升至 $1.68^\circ$，真值关联为 $0.32^\circ$）。审读 [Stone Soup](https://github.com/dstl/Stone-Soup/blob/8d1edeb07ef8505ed065cbef435cfb5e517d9bdc/docs/tutorials/08_JPDATutorial.py)（MIT，理论源 [Fortmann 等, 1983](https://doi.org/10.1109/JOE.1983.1145560)）可知：`PDAHypothesiser` 默认 $p_d=0.85, p_g=0.95$，漏检权重起点为 $1 - p_d p_g$；杂波密度须采用每弧度或每度单位。实跑提取的 `JPDA.isvalid` 在两轨三观测 16 组合中准确剔除 3 个重复占用观测的非法事件、保留 13 个合法事件；实际门控发生在假设器而非枚举循环注释处。
- **`Stone Soup` GM-PHD 缩减权重均摊与截断反例**：[Vo & Ma (2006)](https://www.ee.cuhk.edu.hk/~wkma/publications/gmphd_2col.pdf) 的 PHD 强度积分等于期望目标数（可大于 $1$）。提取运行固定 `GaussianMixtureReducer` 发现与直觉不同的实现契约：

| 缩减操作与输入权重 | 实际输出权重 | 工程影响说明 |
|---|---|---|
| 阈值 $0.2$ 剪枝 `[0.1, 0.4, 0.5]` | `[0.45, 0.55]` | 将被剪权重 $0.1$ **均摊**给幸存分量 |
| 阈值 $0.2$ 剪枝 `[0.1, 0.1]` | 空集合 `[]` | 全剪时返回空列表 |
| 截断至 $1$ 项 `[0.4, 0.6]` | `[1.0]` | 将截去质量补回保留分量 |
| 合并两项 `[0.8, 0.7]`（位置 $0, 1$） | `[1.0]`（均值 $7/15$，方差 $1.2489$） | 按原权矩匹配后把总权 $>1$ **硬截断为 $1$**，丢失 $0.5$ 期望人数 |

- **MHT 与 Vo 作者 RFS 归档（CPHD / LMB / GLMB）**：Stone Soup 另含基于 OR-Tools 滑窗多帧分配的 [`mht_example.py`](https://github.com/dstl/Stone-Soup/blob/8d1edeb07ef8505ed065cbef435cfb5e517d9bdc/docs/examples/dataassociation/mht_example.py)，默认滑窗长度为 3 且无出生消亡。CPHD 与带标签的 LMB/GLMB 可读 [Ba-Tuong Vo 工具包](https://ba-tuong.vo-au.com/codes.html)（仅限学术研究，归档摘要见 [ARCHIVE_SOURCES.lock.json](../ARCHIVE_SOURCES.lock.json)）；其 `_common/gaus_prune.m` 直接丢弃低权质量、`_common/gaus_cap.m` 按比例重缩放，与 Stone Soup 均摊规则不同。

### 6.3 工程追踪器、生命周期与 LOCATA 静态核验

`[已实跑核验]` / `[源码静态核查]` 追踪器进入真实声学系统时，时钟推进、低有效粒子退化与评测脚本细节直接决定可用性：

- **ODAS `kalman2kalman` 球面修正实跑**：[ODAS (Frontiers 2022)](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2022.854444/full) 的 `respeaker.cfg` 配置 $16\ \mathrm{kHz}$、$128$ 点帧移（$8\ \mathrm{ms}$）、`sst.mode="kalman"`；注销静默帧限 `N_inactive[nTracks-1]` 随当前轨数变化，$(150, 200, 250, 250)$ 帧对应 $1.2\text{～}2.0\ \mathrm{s}$，并非固定 $2\ \mathrm{s}$。直接编译调用原 `kalman2kalman.c` 实跑确认：`Q` 仅在三个速度对角填入 `sigmaQ^2` 而无 `dt` 连续积分；预测后把均值前三项归一至单位球面、速度投至切平面，但**协方差保持原线性预测未同步变换**。实跑输入 `[1,0,0,1,0,0]`、`I6`、`dt=0.5`、`sigmaQ=0.2` 后，均值归一为 `[1,0,0,0,0,0]`，而 `Pxx=1.25, Pxv=0.5, Pvv=1.04` 仍为线性结果。
- **SAF `tracker3d_step` 空观测与低 ESS 实跑**：[SAF `saf_tracker`](https://eurasip.org/Proceedings/Eusipco/Eusipco2021/pdfs/0000206.pdf)（GPL-2.0-or-later）基于 RBMCDA。保留原 `tracker3d_step` 函数体编译实跑揭示两项隐含契约：第一，空观测帧（`nObs=0`）**不执行预测**，仅累加 `incrementTime` 并继续返回旧状态，直到下次非空观测才一次性补做累计预测（两空帧后到观测触发 3 次累计预测）；第二，当有效粒子数 `Neff < Np/4` 时随机重采样 `resampstr` 已被注释，源码将全部粒子直接**复制为当前最大权重粒子**（4 粒子权重 `[0.1,0.1,0.1,0.7]` 全部克隆标签 404），输出也仅取最大权粒子而非混合矩。此外，权重平滑上限实为 `0.99`，头注误写 `0.999`。
- **生命周期整数时钟与 OSPA / GOSPA**：本仓库 [`lifecycle.py`](../../ch09/core/lifecycle.py) 与 [E09-19](../../../../chapters/09_source-tracking.md#e09-19) 采用 $1/32000\ \mathrm{s}$ 整数时钟严格分离“数据可用时刻龄期”与“状态龄期”（连续 3 有效帧确认、超 $200\ \mathrm{ms}$ 注销且旧 ID 不复用）。在集合距离上，[GOSPA (Rahmathullah 等, 2017)](https://arxiv.org/pdf/1601.05585v7) 在 $\alpha=2$ 时可分解为定位、漏检与虚警三项：对真值 $\{32^\circ\}$、估计 $\{30^\circ, 70^\circ\}$、截断 $10^\circ$、阶数 $1$，GOSPA 为 $2 + 5 = 7^\circ$，OSPA 为 $6^\circ$。Stone Soup `GOSPAMetric` 默认欧氏距离（方位角须传环绕距离）、`localisation/missed/false` 保留开根前值且 `switching_penalty` 默认为 `0`。近期神经追踪候选 [Neural-SRP (IEEE OJSP 2024)](https://doi.org/10.1109/OJSP.2023.3340057) 与滑窗排列不变训练 [sPIT (EUSIPCO 2023)](https://eurasip.org/Proceedings/Eusipco/Eusipco2023/pdfs/0000251.pdf) 均保留为 `[原理与文献索引]`。
- **LOCATA 官方工具包静态核查**：[LOCATA 论文](https://arxiv.org/pdf/1909.01008) 配套的 I/O 与评测仓库已按逐文件许可取得纯文本选集，未执行 MATLAB 或官方录音评分：

| 固定原来源 | 实际选集 | 文件许可及边界 |
|---|---|---|
| [sap_locata_io](https://github.com/cevers/sap_locata_io/tree/632468f49b13ca5a9f2f51c064d91183c06622fa) | 15 个 `.m` 文件，覆盖主入口与 MUSIC、STFT、CSV、真值、坐标助手 | 各原文件头声明 ODC-BY 1.0；不推广为整仓软件许可或录音数据授权 |
| [sap_locata_eval](https://github.com/cevers/sap_locata_eval/tree/2787cdabf21bc96453c0d4f3c66db9c9c9f40434) | 16 个文本文件，含 14 个作者 `.m` 及 `utils/munkres/` 源码与许可 | 作者文件声明 ODC-BY 1.0；`munkres` 两文件为 BSD-2-Clause，许可分别核对 |

逐行静态审读揭示六处对接时必须注意的代码行为差异：

| 原源码入口 | 固定语句与需核对的工程契约 |
|---|---|
| [`mycart2sph.m` (L56–59)](https://github.com/cevers/sap_locata_io/blob/632468f49b13ca5a9f2f51c064d91183c06622fa/utils/mycart2sph.m#L56-L59) | `el = acos(z/r)` 是自 $+z$ 计的**极角**；`az = atan2(y, x) - pi/2` 自 $+y$ 朝 $-x$ 增大，与本书方向相反 |
| [`MUSIC.m` (L103–119)](https://github.com/cevers/sap_locata_io/blob/632468f49b13ca5a9f2f51c064d91183c06622fa/utils/MUSIC.m#L103-L119) / [`stft.m` (L92–104)](https://github.com/cevers/sap_locata_io/blob/632468f49b13ca5a9f2f51c064d91183c06622fa/utils/stft.m#L92-L104) | 窗长 $0.03 f_s$、FFT 固定 $1024$；$48\ \mathrm{kHz}$ 时窗长 $1440 > 1024$，`fft(y, 1024, 1)` 截断有效窗且时间戳按 `NFFT/2` 偏移 |
| [`MUSIC.m` (L130–136, L226–249)](https://github.com/cevers/sap_locata_io/blob/632468f49b13ca5a9f2f51c064d91183c06622fa/utils/MUSIC.m#L130-L136) | 块时刻取首尾帧均值、离线插值可引用未来帧；`main.m` 仅计 MUSIC 耗时而非端到端可用延迟 |
| [`measures.m` (L152–194)](https://github.com/cevers/sap_locata_eval/blob/2787cdabf21bc96453c0d4f3c66db9c9c9f40434/functions/measures.m#L152-L194) | 关联代价遍历全部 `all_src_idx` 而非仅活动源，且将极角缓存 `error_el_ss` 误赋入方位代价 |
| [`measures.m` (L198–203)](https://github.com/cevers/sap_locata_eval/blob/2787cdabf21bc96453c0d4f3c66db9c9c9f40434/functions/measures.m#L198-L203) | OSPA 距离矩阵先经 `(:)` 拉平再送入外部 Hungarian 函数，调用前须确认接口维度 |
| [`measures.m` (L284–307)](https://github.com/cevers/sap_locata_eval/blob/2787cdabf21bc96453c0d4f3c66db9c9c9f40434/functions/measures.m#L284-L307) | 及时性计算 `find(this_miss, 1, 'first')` 取首个非零缺测项并按全局真值索引，对起始连续缺测 `[1, 1, 0]` 给出 $0$ 而非 $2$ |

### 6.4 跨章确定性核对、工程验收设计与固定版本上游缺陷总表

`[已实跑核验]` 本书提供四道纯 NumPy 跨章确定性核对题，运行 `.venv/bin/python -m codes.chapters.ch00.cross_chapter.spatial_model_exercises` 即可一键复算，将常见源码约定坑直接落成可纸笔核验的基准：

| 稳定 ID 与章节 | 核验的模型条件 | 独立基准结果 | 工程接入必保条件 |
|---|---|---|---|
| [E02-08](../../../../chapters/02_basics-signal-model.md#e02-08) | 实信号未缩放 FFT、无窗无去均值 | 覆盖 DC、Nyquist、内部频点、奇长与补零；频域加权均方与时域严格一致 | 奇偶端点分别加权；补零保留原统计长度 |
| [E04-11](../../../../chapters/04_doa-estimation.md#e04-11) | 已知有色噪声协方差、三元半波距阵 | 普通 / 仅白化协方差 / 完整白化 MUSIC 峰依次为 $29.1^\circ, -4.8^\circ, 0.0^\circ$ | 协方差与全部候选导向同步白化；行向量接口用 `dictionary @ whitener.T` 勿多取共轭 |
| [E05-04](../../../../chapters/05_beamforming.md#e05-04) | 二通道无失真响应、线性 WNG $\ge 1.6$ | 最小绝对加载 $\varepsilon = 9$、相对加载 $\alpha_{\mathrm{dl}} = 9/11$ | 区分加载量纲；用未加载协方差评估实际输出噪声 |
| [E16-05](../../../../chapters/16_appendix-symbols-math.md#e16-05) | 奇异 $\mathbf R = \operatorname{diag}(0, 1)$、$\vec a = [1, 1]^\top$ | 伪逆代逆得可行但非最优 $[0, 1]^\top$；真约束最优及加载极限为 $[1, 0]^\top$ | 先核目标导向与零空间关系，不机械以伪逆代逆 |

独立搭建空间处理与追踪验证台时，可按以下五组单变量对照实验逐步推进，每次仅改变一项因素并同步保存随机种子、源码版本与失败计数：

| 验证实验组 | 固定输入建议 | 单次改变项 | 必须记录与核查的输出 |
|---|---|---|---|
| 双源子空间 | 8 元 ULA、固定声速与解析协方差真值 | 独立/相干源、$16/256$ 快拍、源数错一位 | 估角误差、特征值谱、检峰数与失败标志 |
| 宽带频点索引 | 非连续频点 `[10, 20, 30]`、固定 FFT 长度 | 改变频点排列、参考频点、剔除首频点 | 频点与协方差配对一致性、跨频投影峰位 |
| 波束模型失配 | 同一目标/干扰/噪声协方差、冻结真值 | 通道相位偏差、对角加载、约束角偏差 | 真实目标响应、WNG、未加载输出噪声与 SINR |
| 球阵模态编码 | 已知平面波与固定球面采样点 | 阶数 $N$、低频频点、径向软限制、留出方向 | SH 系数重建误差、WNG 与旋转方向一致性 |
| 追踪关联与出生 | 两轨交叉、附加反射峰与静默区间 | 门控阈值、杂波强度、出生强度、剪枝阈值 | 目标数、ID 切换次数、OSPA/GOSPA 与删去质量 |

以下集中归档本篇在固定版本上游源码中核实的五项核心缺陷，便于工程选型与隔离打补丁时快速检索。本手册均保留上游原源码未做修改，且不据此否定原始论文算法本身：

| 缺陷编号 | 固定源码位置与现象 | 实跑 / 静态复核结论 |
|---|---|---|
| `SP-CSSM-01` | `pyroomacoustics/doa/cssm.py:108, 156` 剔除无效 `freq_bins` 后仍按 `C_hat[j]` 错位索引 | `[已实跑核验]` 辅助函数返回 $\operatorname{diag}(13,2,2)$，正确值为 $\operatorname{diag}(25,2,2)$ |
| `SP-WAVES-01` | `pyroomacoustics/doa/waves.py:104, 148` 同样剔除频点未同步筛选 `C_hat[j]` | `[已实跑核验]` 拼接首行返回 $[3/\sqrt{5}, 8/\sqrt{10}]$，与保留频点错位 |
| `SP-TOPS-01` | `pyroomacoustics/doa/tops.py:117, 136` 将频点列表下标 `k` 误作 FFT bin 编号索引 `Phi[k]` | `[已实跑核验]` 完整 TOPS 对 $30^\circ$ 真源输出 $49^\circ$ 偏峰 |
| `SP-FRIDA-01` | `pyroomacoustics/doa/frida.py` 文档写 `n_rot=10` 而构造函数默认为 `1` | `[源码静态核查]` 复现配置须显式传参并记录 |
| `SP-ESPRIT-01` | `doatools/estimation/esprit.py:120–125` 两移位子阵共享视图被原地行加权破坏 | `[已实跑核验]` 默认加权致约 $1.5^\circ$ 偏差；设 `row_weights='none'` 或先复制可消除 |

## 收录边界

本篇覆盖教程第 1～5 章与第 9 章的空间处理与声源追踪核心实现，不宣称穷尽该领域全部变体。未逐项收录的原子范数 SDP、完整最坏情形稳健波束以及近期神经定位模型，引用前仍需逐论文核对作者源码、权重与数据许可。

<a id="imaging-contract-audit"></a>
<a id="spatial-wearable-arrays"></a>

> **扩展专题迁移说明**：原归入本篇的**第 12 章声学成像**（`Acoular` 与 Chardon `damas.py`）以及**第 14 章空间声场与可穿戴阵列**（`spharpy`、`sofar`、`spaudiopy` 与 `gtcrn` 等五库），现已完整升级并迁至独立专题手册：
>
> - 声学成像原始方法与 `Acoular` / `damas.py` 实跑核验 $\to$ [前沿专题手册 · 第二部分（第 12 章声学成像）](06_frontier_and_verification.md#ch12-imaging)
> - 球谐采集、SOFA 与可穿戴端侧流式缓存契约 $\to$ [前沿专题手册 · 第四部分（第 14 章空间与可穿戴阵列）](06_frontier_and_verification.md#ch14-wearable)
> - 深度增强、WPE 与分离链路 $\to$ [回声、去混响与语音分离手册](02_aec_wpe_separation.md)
