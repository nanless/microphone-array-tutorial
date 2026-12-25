🌐 **简体中文** ｜ [English](../chapters_en/00a_quickstart.md)

> 入门前哨 · 前篇：[全书导读](00_overview.md) ｜ 后篇：[第 0 章 核心数学基础](00_math-foundations.md) ｜ [附录 C 进阶数学工具箱](18_appendix-advanced-math.md)

---

## 入门前哨：15 分钟动手上手与学习路线指南

读完[全书导读](00_overview.md)后，不必急着翻开第 0 章的数学推导。初学者读麦克风阵列教材容易受挫，往往不是因为公式太难，而是在还没听过真实对比、也没跑通第一个实验前，就先遇到成片的复数矩阵。

本篇面向本科生、研一新生与刚接触音频前端的工程师，不堆砌推导，只帮你完成四件具体的起步任务：零安装试听真实录音与浏览器交互实验、5 分钟搭好本地纯 NumPy 环境、用一条命令跑通两麦定位与降噪并看懂三类基本图形，再按时间预算选定后续学习路线。

---

### 1. 零安装体验与 5 分钟本地环境配置

打开终端前，先花 3 分钟用耳朵感受“多麦克风为什么比单麦克风更有效”。仓库自带 6 套零安装浏览器交互实验室，全部在网页内实时运算，无需配置 Python，也无需申请麦克风权限。建议从[在线四麦实验室](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html)起步（本地仓库离线打开 [`array-lab.html`](../assets/readme/lab/array-lab.html)，操作步骤见[实验说明](../assets/readme/lab/README.md)），顺着下面两步边听边看采样点对齐动画：

1. **听出方向选择**：先听单支麦 `M1` 的原始拾音，再切换“对准左边 A”与“对准右边 B”。左边是持续的 `1000 / 3000 Hz` 乐音，右边是成对的 `3000 / 5000 Hz` 敲击音。对准 A 时，补齐到达时间差再取平均，实验中 B 的敲击音残余功率不到单麦的 `0.01%`。
2. **发现低频物理边界**：保持对准左边 A 不动，勾选“把右边 B 换成 `250 Hz` 低音”。麦克风位置和补偿时差都没变，但右边低音又大声漏了出来，仍残留约 `82.1%` 的单麦功率。因为 `250 Hz` 波长太长，四麦总时差还不到五分之一个周期——这正是[第 5 章](05_beamforming.md)引入超指向与自适应波束的物理起点。

听完四麦对齐后，顺手打开[在线 DOA 定位与空间谱沙盒](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html)（本地 [`doa-lab.html`](../assets/readme/lab/doa-lab.html)），拖动声源方位滑块，观察两麦时差与空间谱主峰如何同步移动。随着阅读深入，你还可以随时打开其余 4 套专题交互实验室，全套 6 个实验室均支持在线直达与本地离线运行：

| 浏览器交互实验室 | 在线直达与本地文件 | 亲手体验的核心现象（对应章节） |
|---|---|---|
| 四麦波束形成实验室 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html) ｜ [`array-lab.html`](../assets/readme/lab/array-lab.html) | 时延对齐、方向选择与低频物理边界（[第 1、5 章](05_beamforming.md)） |
| DOA 声源定位沙盒 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html) ｜ [`doa-lab.html`](../assets/readme/lab/doa-lab.html) | 到达时差搜峰、空间谱主瓣宽度与前后镜像（[第 4 章](04_doa-estimation.md)） |
| 声学回声消除实验室 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/aec-lab.html) ｜ [`aec-lab.html`](../assets/readme/lab/aec-lab.html) | 远端播放回声收敛与双讲权重冻结（[第 6 章](06_aec.md)） |
| WPE 盲去混响实验室 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/wpe-lab.html) ｜ [`wpe-lab.html`](../assets/readme/lab/wpe-lab.html) | 保留早期直达声、削弱房间晚期混响拖尾（[第 7 章](07_wpe-dereverberation.md)） |
| 多目标声源追踪沙盒 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html) ｜ [`tracking-lab.html`](../assets/readme/lab/tracking-lab.html) | 含噪角度观测平滑与多人移动轨迹维持（[第 9 章](09_source-tracking.md)） |
| 端到端语音前端管线 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html) ｜ [`pipeline-lab.html`](../assets/readme/lab/pipeline-lab.html) | 串联回声消除、去混响、定位与波束形成（[第 10 章](10_engineering-practice.md)） |

合成音频适合孤立观察单一规律，真实房间里的混响与双人同时讲话则更贴近日常听感。仓库内置了来自公开 LOCATA 数据集的 4 段 15 麦真实房间录音（48 kHz、共用增益 4，数据署名与口径见[数据说明](../assets/readme/cases/locata/NOTICE.txt)与[电平对比图](../assets/readme/cases/locata/levels.svg)）。先调低耳机音量，按顺序对比下面四段音频：

| 试听顺序与音频文件 | 处理方式 | 实测听感与 300～3400 Hz 仅干扰段压制量 |
|---|---|---|
| 1. [单麦原始拾音 `before.wav`](../assets/readme/cases/locata/before.wav) | 第 7 麦原始参考通道 | 目标讲话者 A、旁向讲话者 B 与房间混响混在一起（基准 `0.00 dB`） |
| 2. [15 麦延迟求和 `after.wav`](../assets/readme/cases/locata/after.wav) | 对准 A 的离线延迟求和 | A 保持清晰，仅 B 讲话段相对单麦压低约 `8.96 dB` |
| 3. [15 麦加载 MVDR `mvdr.wav`](../assets/readme/cases/locata/mvdr.wav) | 自适应最小方差波束形成 | 利用干扰统计在 B 方向挖深零陷，仅 B 讲话段压低约 `16.38 dB` |
| 4. [全带 MVDR + 后滤波 `focus.wav`](../assets/readme/cases/locata/focus.wav) | 全带 MVDR 加 B 监听后滤波 | 离线几何辅助示例，仅 B 讲话段压低约 `21.90 dB`，同时目标略有衰减 |

上面的 15 麦 LOCATA 实录展示了在双人讲话房间里如何用空间零陷压制旁向干扰；如果希望用普通话人声直接听清“多麦为什么要先对齐时延再相加”，可以紧接着试听来自真实音频听诊室的 **G01 普通话 4 麦对齐对比**（16 kHz，源自公开 AISHELL-3 男声与真实房间噪声，三段共用同一导出增益，数据署名与许可见[听诊室数据说明](../assets/real_audio_clinic/NOTICE.txt)）：

| 试听顺序与音频文件（G01 · 同组共增益） | 实测 SNR | 2～6 kHz 目标高频变化 | 实测听感与物理对照 |
|---|---:|---:|---|
| 1. [单麦原始混合 `g01_single_mic.wav`](../assets/real_audio_clinic/audio/g01_single_mic.wav) | `+2.50 dB` | `0.00 dB`（基准） | 普通话男声混入稳态房间与宽带环境噪声，背景嘶声清晰可闻 |
| 2. [未对齐 4 麦直接相加 `g01_unaligned_4mic.wav`](../assets/real_audio_clinic/audio/g01_unaligned_4mic.wav) | `+6.63 dB` | **`-12.58 dB`** | 未补偿 $48^\circ$ 斜入射到达时差，底噪虽略降，2～6 kHz 齿音相位相消明显发闷 |
| 3. [精确对齐 4 麦相加 `g01_aligned_4mic.wav`](../assets/real_audio_clinic/audio/g01_aligned_4mic.wav) | **`+7.32 dB`** | `0.00 dB`（保真） | 补齐各路几何时延后再平均，高频咬字完整保真，整体信噪比净增 `+4.82 dB` |

把第 2 段与第 3 段来回切换，耳朵能立刻分辨两者的区别：仅看全带信噪比，未对齐直接相加似乎也抬高了，但 $2$～$6\ \mathrm{kHz}$ 目标高频却跌了 `12.58 dB`，听起来像隔着厚布说话；先对齐时延再平均，才能在压低环境底噪的同时保住人声清晰度。

把仓库拉到本地后，日常学习只需记住下面 4 个目录，就能顺畅定位正文、代码、试听素材与高清插图：

| 仓库目录 | 里面放了什么 | 初学者什么时候会打开它 |
|---|---|---|
| `chapters/` 与 `chapters_en/` | 中英双语教程正文与附录 | 日常阅读学习的主入口 |
| `codes/chapters/` | 按章组织的纯 NumPy 数值核、练习与音频 | 运行入门实验、复算算例与试听 WAV |
| `assets/readme/` 与 `assets/real_audio_clinic/` | 6 套浏览器交互实验室、LOCATA 与 G01 普通话听诊音频 | 零基础可视化试听或课堂现场演示 |
| `figures/` 与 `figures_en/` | 全书编号插图的中英文高清 PNG | 单独查看大图细节或复核曲线坐标 |

接下来用 5 分钟配好本地 Python 环境。全书入门实验和教学基线均基于纯 NumPy，在普通笔记本 CPU 上即可流畅运行。根目录的 `requirements.txt` 固定了 NumPy、Matplotlib 和文档工具的版本。

在 macOS 或 Linux 上，从仓库根目录先运行 `python3 --version`。若版本低于 3.12，第一条命令改用已安装的新版解释器，例如 `python3.13 -m venv .venv`。接着执行以下四条命令完成安装与自检：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
```

在 Windows PowerShell 中执行以下四条命令：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m codes.chapters.ch00.chapter00_exercises
```

最后一条命令默认打印第 0 章 16 道基础数学题的摘要表格（追加 `--json` 可输出包含 `schema_version` 与 `exercises` 的严格 JSON），并以退出码 `0` 结束，用于确认本地解释器、NumPy 和教程模块已配合就绪。

首次配置若遇到报错，按下面四行速查排查即可：

| 常见现象 | 常见原因 | 一步解决办法 |
|---|---|---|
| `python3: command not found` | 系统命令名为 `python` 或未加入路径 | 先运行 `python --version` 确认版本不低于 `3.12`，再建环境 |
| `No module named 'codes'` | 在 `chapters/` 或 `codes/` 子目录内执行了命令 | 用 `cd` 回到包含 `requirements.txt` 的仓库根目录再运行 |
| 依赖下载缓慢或超时 | 默认源跨境连接较慢 | 为 `pip install` 临时追加 `-i https://pypi.tuna.tsinghua.edu.cn/simple` |
| 运行后找不到已装包 | 调用了系统全局 `python` 而非虚拟环境 | 始终显式运行 `.venv/bin/python`（Windows 为 `.\.venv\Scripts\python.exe`） |

---

### 2. 15 分钟第一个阵列实验：两麦延时求和与 GCC-PHAT

环境就绪后，用一台“虚拟两麦阵列”亲手走通空间信号处理最核心的两步：**先估计声源方向，再对齐相加降噪**。先对照图 127 看清物理几何、时差搜峰与对齐降噪收益三步链路，窄屏设备可[打开图 127 原图](../figures/fig127_two_mic_quickstart_intuition.png)：

![图127：两麦平面波到达时差、GCC-PHAT 搜峰与延迟求和降噪](../figures/fig127_two_mic_quickstart_intuition.png)

顺着 `(a) → (b) → (c)` 读图 127：左图 `(a)` 画出 $+30^\circ$ 平面波先到 `M2`，再多走橙线段 $d\sin\theta = 2.0\ \mathrm{cm}$ 到 `M1`，对应时差 $\tau_{12} = +58.3\ \mu\mathrm{s}$；右上 `(b)` 中 GCC-PHAT（蓝实线）白化幅值后在 `+58.6 μs` 处比普通互相关（灰虚线）收出更尖的峰；右下 `(c)` 里两单麦约 `6.0 dB`（`5.99` 与 `5.98 dB`），对齐平均升至 `8.94 dB` 贴近 `+3.01 dB` 理论线，高于未对齐的 `8.80 dB`。留意两组频谱口径的差异：图 127 采用低频占优的语音型频谱来突显 GCC-PHAT 相对普通互相关的白化锐化优势，因此全带 SNR 仅差 `0.14 dB`（未对齐导致的高频发闷实感见第 1 节 G01 实录），而下方一键脚本默认使用全带平坦宽带源，对应终端表中的 `+6.02 → +9.04 dB`。

- **几何与采样**：两支全向麦克风沿 $x$ 轴对称摆放，第 1 麦在左（$x_1 = -2\ \mathrm{cm}$），第 2 麦在右（$x_2 = +2\ \mathrm{cm}$），间距 $d = 4\ \mathrm{cm}$（$0.04\ \mathrm{m}$）；采样率 $f_s = 16\ \mathrm{kHz}$（相邻两点间隔 $62.5\ \mu\mathrm{s}$），室温声速 $c = 343\ \mathrm{m/s}$。
- **角度与真实时差**：水平方位角 $\theta$ 从正前方（$+y$ 轴）向 $+x$ 轴顺时针为正。正前方来波（$\theta = 0^\circ$）同时到达两麦，到达时间差 $\tau_{12} = t_1 - t_2 = 0\ \mu\mathrm{s}$；斜向来波（$\theta = 30^\circ$）先到第 2 麦、多走 $d\sin 30^\circ = 2\ \mathrm{cm}$ 才到第 1 麦。
- **信号与噪声**：合成一段 $2\ \mathrm{s}$（$32000$ 点）宽带零均值目标声源，并在两通道分别叠加互不相关的高斯白噪声，使单麦输入**信噪比（Signal-to-Noise Ratio，SNR）**约等于 $6\ \mathrm{dB}$。

运行命令前，先用两步纸笔心算预判结果。第一步算 $30^\circ$ 时的理论到达时差（单位：$\mathrm{m} / (\mathrm{m/s}) = \mathrm{s}$）：

$$
\tau_{12} = \frac{d\sin\theta}{c} = \frac{0.04 \times \sin 30^\circ}{343.0} = \frac{0.02}{343.0} \approx 58.31\ \mu\mathrm{s}.
$$

第二步算对齐后等权平均的理论噪声下降量。目标信号在两通道完全对齐，平均后功率保持 $100\%$；因为方差度量的是随机起伏的平方平均值，信号幅度乘以常数 $1/2$ 时，平方后的方差会乘以 $(1/2)^2 = 1/4$。两路方差同为 $\sigma^2$ 且互不相关的白噪声经此缩放再相加，交叉项平均为零，输出噪声方差变为 $(1/2)^2\sigma^2 + (1/2)^2\sigma^2 = \frac{1}{2}\sigma^2$，功率意义下的理论 SNR 增量为：

$$
G_{\mathrm{DSB}} = 10\log_{10}\!\left(\frac{1}{1/2}\right) = 10\log_{10}(2) \approx +3.01\ \mathrm{dB}.
$$

现在直接从仓库根目录运行内置的一键实验脚本，无需手动新建文件。Windows PowerShell 用户将 `.venv/bin/python` 换成 `.\.venv\Scripts\python.exe` 即可：

```bash
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic
```

普通笔记本 CPU 上完整命令端到端实测约 `0.4 s`（其中核心数值计算约 `30`～`140 ms`），终端会打印中英双语可选的实测对照表（加 `--en` 切换英文，加 `--save-dir <目录>` 可导出同增益单麦与对齐 WAV 试听）。默认参数（$\theta = +30^\circ$、$d = 4\ \mathrm{cm}$、设定单麦 SNR `6.0 dB`）下的实测输出如下：

```text
+-------------------+---------------------+-----------------------+----------------------------------+
| 观测指标          |   理论值 / 单麦输入 |          两麦实测输出 | 偏差 / 净收益                    |
+-------------------+---------------------+-----------------------+----------------------------------+
| 声源方向角 (DOA)  |             +30.00° |               +30.16° | 误差 +0.16°                      |
| 到达时间差 (TDOA) |           +58.31 μs |             +58.59 μs | 误差 +0.28 μs（格距 3.91 μs）    |
| 信噪比 (SNR)      |    +6.02 dB（单麦） |  +9.04 dB（双麦对齐） | 净增益 +3.02 dB（理论 +3.01 dB） |
| 目标分量保留度    | 100.00%（0.000 dB） | 100.00%（-0.0001 dB） | 目标同相叠加几乎无损             |
+-------------------+---------------------+-----------------------+----------------------------------+
```

这套实验背后的算法并不神秘，下面这 17 行纯 NumPy 代码抽自 `quickstart_two_mic` 的核心逻辑（不含造数据与指标统计），第一步用**广义互相关相位变换（GCC-PHAT）**从两路互谱的相位差里找时差峰，第二步用**延迟求和波束形成（DSB）**把晚到的第 1 麦提前回拨 $-\hat{\tau}_{12}$ 与第 2 麦对齐再取平均：

```python
import numpy as np

def delay(x, tau, fs=16000):                          # 频域相移实现亚采样时延
    f = np.fft.rfftfreq(len(x), 1.0 / fs)
    return np.fft.irfft(np.fft.rfft(x) * np.exp(-2j * np.pi * f * tau), n=len(x))

# 1) GCC-PHAT：互谱按幅值白化，仅保留相位差再补零反变换找时差峰
n_fft, up = 2 * len(x1), 16
G = np.fft.rfft(x1, n_fft) * np.fft.rfft(x2, n_fft).conj()
cc = np.fft.irfft(G / (np.abs(G) + 1e-12), n_fft * up)
k = int(np.floor((d / c) * fs * up))                  # 仅在物理范围 |tau| <= d/c 内搜峰
lags = np.arange(-k, k + 1)
tau_hat = lags[np.argmax(cc[lags])] / (fs * up)       # NumPy 负索引自动回绕至 IFFT 尾端
theta_hat = np.rad2deg(np.arcsin(np.clip(c * tau_hat / d, -1.0, 1.0)))

# 2) 延迟求和（DSB）：把晚到的第 1 麦提前回拨 -tau_hat 与第 2 麦对齐再平均
y = 0.5 * (delay(x1, -tau_hat, fs) + x2)
```

第一次读这 17 行时，下面四处最容易觉得像“黑盒”，用白话拆开就能一眼看懂：

1. **`delay` 为何用 FFT 拧相位做亚采样平移**：在 $16\ \mathrm{kHz}$ 下相邻采样点相隔 $62.5\ \mu\mathrm{s}$，$58.31\ \mu\mathrm{s}$ 还不到 $1$ 个整点，数组无法按小数下标直接挪动。先用 `rfft` 把波形拆成各频率正弦分量，再乘以纯相位旋转因子 `np.exp(-2j * np.pi * f * tau)` 精准拧过对应角度，最后用 `irfft` 拼回时域，就实现了任意小数采样点的平滑移动。
2. **`G / (np.abs(G) + 1e-12)` 白化为何只留相位差**：互谱 `G` 混杂了各频点音量高低与两麦相位差。除以自身幅值 `np.abs(G)`（分母加 `1e-12` 防止静音频点除零），会把所有频率的音量拉平到统一高度，只留下纯粹的相位差信息，反变换后才能在真实时差处收出尖峰。
3. **终端表 `格距 3.91 μs` 从何而来**：原始采样格距为 $62.5\ \mu\mathrm{s}$；反变换 `irfft(..., n_fft * up)` 设 `up = 16`，等价于在频谱高端补零插值，把时间轴细分成 $16$ 倍更密的网格，最小步长自然缩小为 $62.5 / 16 \approx 3.91\ \mu\mathrm{s}$。
4. **`cc[lags]` 为何能直接用负下标查负滞后**：离散傅里叶逆变换输出的是首尾相连的循环数组，非负滞后 $0, +1, \dots$ 排在开头，负滞后 $-1, -2, \dots$ 倒序排在数组尾端（对应第 0 章 §0.2.3 的模长卷绕布局）。NumPy 恰好约定负索引从数组尾端倒数读取，因此 `cc[lags]` 自动把负、正滞后按顺序拼成连续搜索窗。

上面 17 行省略了偶数长度奈奎斯特频点对称处理，完整可复现实现已内置在 `codes.chapters.ch00.quickstart_two_mic` 模块中，频谱插值边界与非整数延迟的细节分别在[第 4 章 §4.2](04_doa-estimation.md#sec-4-2)与[第 2 章练习 E02-20](02_basics-signal-model.md#e02-20)展开。

先用符号核对一次方向：$30^\circ$ 时声波先到第 2 麦，所以 $\hat{\tau}_{12}$ 为正。离线实验握有整段录音，可以直接把较晚的第 1 麦提前；实时系统无法预知未来采样点，会把较早的第 2 麦延迟同样时间后再相加。

再留意一个初学者常困惑的几何边界：**为什么正前方定位很准，声音靠近阵列两侧端射方向时角度误差会突然变大？**

打一个生活中的比方：看一根固定长度 $d$ 的时钟指针，以 12 点为 $0^\circ$，观察针尖在水平轴上的横向投影 $d\sin\theta$。指针经过 **12 点**附近（对应正横 $\theta = 0^\circ$）时几乎竖直，每偏转 $1^\circ$，针尖的水平坐标移动最快；当指针转到逼近 **3 点或 9 点**（对应端射 $\theta = \pm 90^\circ$）时已近乎水平，再偏转几度，横向投影也几乎停在极限 $\pm d$ 附近不再变化。反过来，如果只靠测量针尖的水平投影来反推指针角度，在 3 点或 9 点附近量错一小格距离，算出来的角度就会偏出好几度。

两麦测角服从完全相同的正弦投影律：声程差对应的到达时差 $\tau_{12} = (d/c)\sin\theta$ 就是声波方向在两麦连线上的横向投影。在正前方 $\theta = 0^\circ$ 附近，$\sin\theta$ 随角度变化最陡，一点时差网格误差只折算为很小角度；逼近两侧端射方向 $|\theta| \to 90^\circ$ 时，$\sin\theta$ 曲线趋平，反推公式 $\hat{\theta} = \arcsin(c\hat{\tau}_{12}/d)$ 的斜率 $1/\sqrt{1-\sin^2\theta}$ 急剧增大。

用内置脚本把角度改为 `80°` 即可直接印证：真实时差 `114.85 μs` 只因离散格点落在最外侧合法值 `113.28 μs` 偏了 `-1.57 μs`，反推角度却直接掉到 `76.26°`、偏出 `-3.74°`。此外，反正弦只返回前半平面 $[-90^\circ, +90^\circ]$，$60^\circ$ 与 $120^\circ$ 正弦相同，单对两麦无法区分前后镜像，原因见[第 3 章 §3.1](03_array-geometry.md#sec-3-1)。

无需改写代码，直接给同一条命令换参数试跑四组对照，就能把阵列定位与降噪的物理规律一次看清：

| 命令行试参（接在 `quickstart_two_mic` 后） | 实测结果 | 背后揭示的物理规律（对应章节） |
|---|---|---|
| `--angle 0` | 估得 `0.00 μs`（`+0.00°`），SNR 净增 `+2.99 dB` | 正前方零时差无需移位，两路独立白噪声平均功率减半（[第 1 章 §1.1.6](01_problem-definition.md#sec-1-1-6)） |
| `--angle 80` | 估得 `113.28 μs`（`+76.26°`，误差 `-3.74°`），增益 `+3.03 dB` | 端射区 $\arcsin$ 放大角度误差，但对齐平均仍能压低独立噪声（[第 4 章 §4.2](04_doa-estimation.md#sec-4-2)） |
| `--spacing-cm 8` | 真实时差翻倍为 `116.62 μs`，估得 `117.19 μs`（`+30.16°`） | 增大麦距能放大时差线索，但也会降低空间混叠频率（[第 3 章 §3.2.3](03_array-geometry.md#sec-3-2-3)及图 93） |
| `--snr-db 0` | 输入 `+0.02 dB` → 输出 `+3.04 dB`，估得 `+30.16°` | 目标对齐且各路噪声等比放大时，两麦理论 SNR 增益仍稳定在 `+3.01 dB`（[第 1 章 §1.1.6](01_problem-definition.md#sec-1-1-6)） |

此外，两麦 `+3.01 dB` 的收益严格依赖“目标对齐”和“噪声不相关”两个前提：如果不补齐 $30^\circ$ 时差直接相加，高频目标会相位相消导致功率跌落（如第 1 节 G01 普通话 4 麦试听所示，定量推导见 [E01-05](01_problem-definition.md#e01-05)）；若两麦收到的是同一路高度相关的定向干扰噪声，简单平均无法把它压低一半，必须改用[第 5 章 §5.4](05_beamforming.md#sec-5-4)的自适应零陷波束形成。

**对照刚才的终端表与图 127 练手读图**：波形图、语谱图与波束方向图的基本定义见[全书导读第 1 节“三步看懂”](00_overview.md#demo-listening)，掌握这三步即可顺畅读懂全书 180 张编号插图。趁刚跑出两麦实测结果，可以立即做三项核对：先核对图 127 `(b)` 的 GCC-PHAT 尖峰是否落在终端表 `+58.59 μs` 附近，再对照图 127 `(c)` 的柱高与终端表 `+6.02 → +9.04 dB` 复查对齐降噪收益，最后顺手打开[全书导读图 29](00_overview.md#demo-listening)的波形包络与[DOA 定位沙盒](../assets/readme/lab/doa-lab.html)的方向图，把三类图一次练熟。

---

### 3. 三条定制学习路线（四关卡与附录 C 导航）

跑完第一个两麦实验后，不必从头到尾硬啃每一页数学。本书把前置数学分成两层：日常算法必需的 **关卡 1A → 关卡 1B → 关卡 2A → 关卡 2B → 关卡 2C** 严格按线性顺序排在[第 0 章 核心数学基础](00_math-foundations.md)，没有任何前向跳跃；专题才会用到的 **关卡 3 工具**（四坐标系桥接、三维旋转、$z$ 域多相、协同阵张量、凸优化、EM 与球谐函数）独立归口到[附录 C 进阶数学工具箱](18_appendix-advanced-math.md)，首遍入门可以直接跳过，用时再查。

先结合图 128 总览全书四道数学关卡与四类读者的对应路线，窄屏设备可[打开图 128 原图](../figures/fig128_book_roadmap_tracks.png)：

![图128：全书四关卡数学依赖与四类读者定制学习路线](../figures/fig128_book_roadmap_tracks.png)

读图 128 时上下对照看最省力：上半区实线框按从左到右的线性依赖排开第 0 章的三道核心关卡——`1A` 实数入门、`1B` 复变与时频以及细分为 `2A / 2B / 2C` 的核心算法底座，最右侧虚线框把附录 C 的关卡 `03` 独立标为按需查阅。下半区把读者按目标拆成零基础速通、算法研读、嵌入式工程与系统架构选型四类，并与上方关卡逐列对齐；下方两张表据此展开精确章节清单，并归并为三条可直接照表推进的路线，系统架构读者可在速通后直达第 11 章与分布式/可穿戴专题。

先看清各数学关卡与全书章节的一一解锁关系（与[全书导读第 4 节](00_overview.md)的 5 站穿插地图完全一致）：

| 数学关卡 | 所在位置 | 核心工具 | 解锁的正文章节 |
|---|---|---|---|
| **关卡 1A** | [第 0 章 §0.1](00_math-foundations.md#sec-0-1) | 实向量、方向角、分贝与初等期望方差 | [第 1 章](01_problem-definition.md)、[第 11 章 §11.1～§11.2](11_selection-guide.md#sec-11-1) |
| **关卡 1B** | [第 0 章 §0.2](00_math-foundations.md#sec-0-2) | 球面近似、复相量、STFT 与复内积 | [第 2 章](02_basics-signal-model.md)、[第 3 章](03_array-geometry.md)主线 |
| **关卡 2A** | [第 0 章 §0.3](00_math-foundations.md#sec-0-3) | 正交投影、预白化、SVD、Woodbury 与 GEV | [第 4 章（声源定位 DOA）](04_doa-estimation.md) |
| **关卡 2B** | [第 0 章 §0.4](00_math-foundations.md#sec-0-4) | Wirtinger 复梯度、MVDR/LCMV/Frost 与 GN–LM | [第 5 章（波束形成）](05_beamforming.md)、[第 6 章（AEC 主干）](06_aec.md) |
| **关卡 2C** | [第 0 章 §0.5](00_math-foundations.md#sec-0-5) | 复高斯、CRLB、维纳–卡尔曼与弥散场 | [第 7～11 章](07_wpe-dereverberation.md)主线 |
| **关卡 3** | [附录 C](18_appendix-advanced-math.md) | 四坐标系、$\mathrm{SO}(3)$、凸优化、EM 与球谐 | [第 12～15 章](12_acoustic-imaging.md)扩展专题与 `[★★★ 专题深化]` |

还不确定选哪条路？用下面三句话快速对号入座：

- **只有一个周末，想先建立全局直觉或准备面试** → 选**周末直觉速通**。
- **正在修音频课程，或准备落地麦克风阵列嵌入式前端** → 选**核心算法工程师主线**。
- **计划复现顶会论文，或深耕声学相机、分布式与可穿戴阵列** → 选**前沿研究与全书通读**。

| 学习路线 | 建议投入 | 精确阅读顺序 | 完成后收获 |
|---|---|---|---|
| **周末直觉速通** | 约 6 小时 | 本篇（`00a`）→ [第 0 章关卡 1A](00_math-foundations.md#sec-0-1) → [第 1 章](01_problem-definition.md) → [第 11 章 §11.1～§11.2](11_selection-guide.md#sec-11-1) | 建立分贝、多麦降噪、双耳线索与产品需求拆解的清晰直觉，不陷入大矩阵推导 |
| **核心算法工程师主线** | 约 4 周 | [关卡 1A](00_math-foundations.md#sec-0-1) → [第 1 章](01_problem-definition.md) → [关卡 1B](00_math-foundations.md#sec-0-2) → [第 2～3 章](02_basics-signal-model.md) → [关卡 2A](00_math-foundations.md#sec-0-3) → [第 4 章](04_doa-estimation.md) → [关卡 2B](00_math-foundations.md#sec-0-4) → [第 5～6 章](05_beamforming.md) → [关卡 2C](00_math-foundations.md#sec-0-5) → [第 7～11 章](07_wpe-dereverberation.md)。第 6 章先读[核心主干](06_aec.md#sec-6-1)，再按需进入[进阶选读](06_aec.md#sec-6-6)。 | 贯通定位、波束、AEC、WPE、分离、追踪、实时硬件预算与系统验收规格 |
| **前沿研究与全书通读** | 长期精读 | 核心主线 ＋ [附录 C 进阶数学工具箱](18_appendix-advanced-math.md)（关卡 3 按需查阅）＋ [第 12～15 章扩展专题](12_acoustic-imaging.md) ＋ [源码研究手册](../codes/chapters/ch00/research/README.md) | 覆盖声学成像、分布式阵列、空间可穿戴、条件目标提取与第三方开源基线复现 |

无论走哪条路线，保持下面三步轻快节奏会学得最稳：

- **先看图和物理场景，再进推导**：每章开头先通览配图、浏览器实验室与小数字算例，弄清算法在解决什么矛盾，再顺着公式核对代数步骤；遇到生疏记号直接查[附录 A](16_appendix-symbols-math.md)。
- **先跑主干，再碰进阶**：核心主线里凡是标 `[★★]` 的进阶小节与[附录 C](18_appendix-advanced-math.md) 关卡 3 推导，第一遍通读都可以跳过，等做到相关项目或课题时再按需回补。
- **把排错表留在手边**：实际写代码或调硬件遇到发散、延迟漂移与音质异常时，先翻[附录 B 故障排查表](17_appendix-guide.md#sec-17-4)，按“现象—根因—定位—修复”快速缩小排查范围。

---

### 4. 音频试听安全与全书代码/实验速查

全书配套 283 段教学合成与 DEMAND 环境音频（279 合成 + 4 DEMAND），另配 LOCATA 4 段真实房间实录与真实音频听诊室 12 组 53 段真实人声对照（全仓共 340 段 WAV），以及 360 道纯 NumPy 练习。关于听音安全与合成样本的定位，只需记住下面这一条统一提示，后续章节不再反复打断阅读：

> **适用范围与试听提示**：打开任意配套 `.wav` 文件前请先调低耳机或音箱音量，纯音、扫频和脉冲测试波形听感通常比日常语音更响。每组教学合成音频在组内采用统一的固定导出增益，让衰减与失真变化可以直接听出对比；它们用于单独隔离物理机理，与自然语音录音或工业榜单排名属于不同口径。真实房间双人讲话波束效果见本篇第 1 节的 15 麦 LOCATA 实录，室外环境多麦平均效果可试听 16 麦 DEMAND 河岸录音，入口汇总在[全书导读试听总览](00_overview.md#audio-assets)。

完成环境配置后，你可以按学习进度从仓库根目录复制下面 5 条常用实验命令，逐模块复算全书核心基线。使用 Windows PowerShell 时，将每条命令写成一行，并把 `.venv/bin/python` 换成 `.\.venv\Scripts\python.exe`。

```bash
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
.venv/bin/python -m \
  codes.chapters.ch00.cross_chapter.ch02_05_baselines
.venv/bin/python -m \
  codes.chapters.ch00.cross_chapter.ch06_09_baselines
.venv/bin/python -m codes.chapters.ch12.chapter12_exercises
```

| 命令顺序 | 模块范围 | 核验内容与学习用途 |
|---:|---|---|
| 1 | `ch00` 两麦入门 | 一键复现两麦 GCC-PHAT 定位与 DSB 降噪，支持自由调参与导出对比 WAV |
| 2 | `ch00` 数学基础 | 复算第 0 章全部 16 道数学基础练习，核对几何、复相量、矩阵与贝叶斯算子 |
| 3 | `ch02–05` 空间基线 | 核对 STFT 重建、GCC-PHAT、Bartlett/Capon/MUSIC 与 DSB/MVDR/LCMV/GSC |
| 4 | `ch06–09` 增强与追踪 | 核对 AEC 收敛、WPE 去混响、PIT/SI-SDR 与卡尔曼/粒子滤波追踪 |
| 5 | `ch12–15` 扩展专题 | 复算声学成像题；将 `ch12` / `chapter12` 换为 `ch13`～`ch15` 运行其余三篇专题 |

第一次运行跨章基线时，对照下面三项数字即可读懂输出是否正常：

- `GCC-PHAT tau12 (samples): 3.0` 表示第 1 麦比第 2 麦晚到 3 个采样点（在 $16\ \mathrm{kHz}$ 下为 $187.5\ \mu\mathrm{s}$）。
- `DSB target response` 与 `MVDR target response` 贴近复数 `1+0j`（实部为 $1$、虚部为 $0$，表示振幅倍率恰好为 $1$ 且相位偏移为 $0^\circ$），说明目标方向的语音既没被放大衰减也没被扭曲相位，无失真约束已经精确满足。
- `STFT round-trip maximum error` 落在 $10^{-15}$ 量级，说明分析—合成窗满足完全重建，误差只剩双精度浮点舍入。

完整的 360 题逐题映射、各章独立脚本与音频核验入口，集中收录在[教学代码目录总索引](../codes/chapters/README.md)与[练习与音频实验手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。如需离线整书阅读或浏览完整交互网页，可直接前往[仓库总入口](../README.md)、下载[中文合订本 PDF](../dist/microphone-array-tutorial.pdf)（或查看 [GitHub Releases](https://github.com/nanless/microphone-array-tutorial/releases/latest)），也可在根目录运行 `.venv/bin/python scripts/serve_site.py --open` 启动本地交互预览站。

现在环境已经跑通，你也亲手验证了第一台两麦阵列。按第 3 节选定的路线，点击进入[第 0 章关卡 1A](00_math-foundations.md#sec-0-1)，或直接翻开[第 1 章：问题定义与双耳启示](01_problem-definition.md)吧。

---

> 📄 本篇信息：配图 2 张 ｜ [回导读](00_overview.md) ｜ [仓库总入口](../README.md) ｜ [合订本 PDF](../dist/microphone-array-tutorial.pdf)
