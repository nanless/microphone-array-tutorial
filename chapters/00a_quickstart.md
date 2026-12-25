🌐 **简体中文** ｜ [English](../chapters_en/00a_quickstart.md)

> 入门前哨 · 前篇：[全书导读](00_overview.md) ｜ 后篇：[第 0 章 核心数学基础](00_math-foundations.md) ｜ [附录 C 进阶数学工具箱](18_appendix-advanced-math.md)

---

## 入门前哨：15 分钟动手上手与学习路线指南

刚读完[全书导读](00_overview.md)，准备翻开第 0 章数学基础前，不妨先花 15 分钟亲手跑一次阵列实验。初学者读多麦克风教材时最容易受挫，往往不是因为公式太难，而是在还没听见效果、也没跑通一行代码前，就先被成片的复数矩阵劝退了。

本篇专为本科生、研一新生与刚切入音频前端的工程师编写，不堆砌定理推导，只帮你办妥四件轻松的小事：零安装听懂四麦如何选方向、5 分钟搭好本地纯 NumPy 环境、用一段代码跑通两麦定位与降噪，并选定一条贴合自己时间预算的学习路线。

---

### 1. 零安装体验与 5 分钟本地环境配置

打开命令行之前，先花 3 分钟体验仓库自带的零安装浏览器互动实验室。它完全在本地网页里实时合成四麦信号，不需要配置 Python，也无需申请麦克风权限。可以[在线运行四麦实验室](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html)。下载仓库后也可离线打开 [`array-lab.html`](../assets/readme/lab/array-lab.html)，操作步骤见[实验说明](../assets/readme/lab/README.md)。

进入页面后，顺着下面两步边听边看采样点对齐动画，就能先摸清阵列处理的物理脉络：

1. **听出方向选择**：先听单支麦 `M1` 的原始拾音，再依次切换“对准左边 A”与“对准右边 B”。左边是持续的 `1000 / 3000 Hz` 乐音，右边是成对的 `3000 / 5000 Hz` 敲击音。对准 A 时，补齐到达时间差再取平均，实验中 B 的敲击音保留不到单麦功率的 `0.01%`。
2. **发现低频物理边界**：保持对准左边 A 不动，勾选“把右边 B 换成 `250 Hz` 低音”。麦克风位置和补偿时差一点没变，但右边低音又大声漏了出来，仍残留约 `82.1%` 的单麦功率。因为 `250 Hz` 波长太长，四麦总时差还不到五分之一个周期——这正是[第 5 章](05_beamforming.md)引入超指向与自适应波束的物理起点。

把仓库拉到本地后，只需认清下面 5 个核心目录，就能顺畅定位正文、代码与插图：

| 仓库目录 | 里面放了什么 | 初学者什么时候会打开它 |
|---|---|---|
| `chapters/` 与 `chapters_en/` | 中英双语教程正文与附录 | 日常阅读学习的主入口 |
| `codes/chapters/` | 按章组织的纯 NumPy 数值核、练习与音频 | 复算正文算例、运行练习与试听 WAV |
| `assets/readme/lab/` | 零安装浏览器四麦互动实验室与演示音频 | 零基础试听或课堂现场演示 |
| `figures/` 与 `figures_en/` | 全书编号插图的中英文高清 PNG | 单独查看大图细节或复核曲线坐标 |
| `scripts/` 与 `tests/` | 文本检查、站点与 PDF 构建脚本、回归测试 | 核验环境状态或检查自改代码是否破坏契约 |

接下来配置本地 Python 环境。入门实验和教学基线的数值计算使用 NumPy，在普通 CPU 上即可运行。根目录的 `requirements.txt` 固定了 NumPy、Matplotlib 和文档工具的版本。复现上游实现时，按对应实验的说明另建环境。

在 macOS 或 Linux 上，从仓库根目录先运行 `python3 --version`。如低于 3.12，下面第一条命令改用已安装的新版解释器，例如 `python3.13 -m venv .venv`。接着完成依赖安装和入门自检。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
```

在 Windows PowerShell 中执行这四条命令。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m codes.chapters.ch00.chapter00_exercises
```

最后一条命令成功时会打印包含 `schema_version` 与 `exercises` 的 JSON，并以退出码 `0` 结束。它运行第 0 章的 16 道基础数学题，用于确认本地解释器、NumPy 和教程模块可以配合运行。

首次配置若遇到小报错，直接按下面四行速查排查即可：

| 常见现象 | 常见原因 | 一步解决办法 |
|---|---|---|
| `python3: command not found` | 系统命令名为 `python` 或未加入路径 | 先运行 `python --version` 确认版本不低于 `3.12`，再建环境 |
| `No module named 'codes'` | 在 `chapters/` 或 `codes/` 子目录内执行了命令 | 用 `cd` 回到包含 `requirements.txt` 的仓库根目录再运行 |
| 依赖下载缓慢或超时 | 默认源跨境连接较慢 | 为 `pip install` 临时追加 `-i https://pypi.tuna.tsinghua.edu.cn/simple` |
| 运行后找不到已装包 | 调用了系统全局 `python` 而非虚拟环境 | 始终显式运行 `.venv/bin/python`（Windows 为 `.\.venv\Scripts\python.exe`） |

第 0 章自检通过后，就可以运行下面的两麦实验。

---

### 2. 15 分钟第一个阵列实验：两麦延时求和与 GCC-PHAT

下面我们用一段纯 NumPy 代码，从零搭起一台“虚拟两麦阵列”，一次走通空间信号处理最核心的两步：**先估计声源方向，再对齐相加降噪**。

先看清物理几何，让后面打印出来的每一个数字都能心算对上：

```text
                      +y (正前方 broadside, theta = 0 deg)
                       ^
                       |        /  声源方向 theta = +30 deg
                       |      /    (先到达 M2, 再多走 d*sin30° = 2 cm 到 M1)
                       |    /
        M1 (x = 0) ----+---- M2 (x = 4 cm) ---> +x
               |<--- d = 4 cm --->|
```

- **几何与采样**：两支全向麦克风沿 $x$ 轴摆放，间距 $d = 4\ \mathrm{cm}$（$0.04\ \mathrm{m}$）；采样率 $f_s = 16\ \mathrm{kHz}$（相邻两点间隔 $62.5\ \mu\mathrm{s}$），室温声速 $c = 343\ \mathrm{m/s}$。
- **角度与真实时差**：水平方位角 $\theta$ 从正前方（$+y$ 轴）向 $+x$ 轴顺时针为正。正前方来波（$\theta = 0^\circ$）同时到达两麦，到达时间差 $\tau_{12} = t_1 - t_2 = 0\ \mu\mathrm{s}$；斜向来波（$\theta = 30^\circ$）先到第 2 麦、多走 $d\sin 30^\circ = 2\ \mathrm{cm}$ 才到第 1 麦。
- **信号与噪声**：合成一段 $2\ \mathrm{s}$（$32000$ 点）宽带零均值目标声源，并在两通道分别叠加互不相关的高斯白噪声，使单麦输入**信噪比（Signal-to-Noise Ratio，SNR）**约等于 $6\ \mathrm{dB}$。

动手跑代码前，先用两步纸笔心算预判程序应该打印什么数字。第一步算 $30^\circ$ 时的理论到达时差（单位：$\mathrm{m} / (\mathrm{m/s}) = \mathrm{s}$）：

$$
\tau_{12} = \frac{d\sin\theta}{c} = \frac{0.04 \times \sin 30^\circ}{343.0} = \frac{0.02}{343.0} \approx 58.31\ \mu\mathrm{s}.
$$

第二步算对齐后等权平均的理论噪声下降量。目标信号在两通道完全对齐，平均后功率保持 $100\%$；两路方差同为 $\sigma^2$ 且互不相关的白噪声乘以权重 $1/2$ 再相加，输出噪声方差变为 $(1/2)^2\sigma^2 + (1/2)^2\sigma^2 = \frac{1}{2}\sigma^2$，因此功率意义下的理论 SNR 增量为：

$$
G_{\mathrm{DSB}} = 10\log_{10}\!\left(\frac{1}{1/2}\right) = 10\log_{10}(2) \approx +3.01\ \mathrm{dB}.
$$

下面程序依次运行两个经典模块：第一步用**广义互相关相位变换（Generalized Cross-Correlation with Phase Transform，GCC-PHAT）**从含噪双通道里盲估到达时差 $\hat{\tau}_{12}$ 与方向角 $\hat{\theta}$；第二步用**延迟求和波束形成（Delay-and-Sum Beamforming，DSB）**把第 1 麦提前回拨 $-\hat{\tau}_{12}$ 与第 2 麦对齐再取平均，测算输出端 SNR 提升了多少分贝。

将下面代码复制保存为 `first_array_lab.py`，在仓库根目录执行 `.venv/bin/python first_array_lab.py`。Windows PowerShell 中用 `.\.venv\Scripts\python.exe first_array_lab.py`。

```python
import numpy as np

fs, n, d, c, up = 16000, 32000, 0.04, 343.0, 16
rng = np.random.default_rng(2026)

def delay(x, tau):
    m = len(x)
    freqs = np.fft.rfftfreq(m, 1.0 / fs)
    ph = np.exp(-2j * np.pi * freqs * tau)
    if m % 2 == 0:
        ph[-1] = ph[-1].real
    return np.fft.irfft(np.fft.rfft(x) * ph, n=m)

S = np.fft.rfft(rng.standard_normal(n)); S[0] = S[-1] = 0.0
s = np.fft.irfft(S, n); s /= np.std(s)
v1, v2 = 0.5 * rng.standard_normal(n), 0.5 * rng.standard_normal(n)

for deg in (0.0, 30.0):
    tau = d * np.sin(np.deg2rad(deg)) / c
    s1, s2 = delay(s, tau), s
    x1, x2 = s1 + v1, s2 + v2
    n_fft = 2 * n
    G = np.fft.rfft(x1, n_fft) * np.fft.rfft(x2, n_fft).conj()
    H = G / (np.abs(G) + 1e-12)
    if up > 1:  # 扩展偶数长度的频谱时，原奈奎斯特频点会成对出现。
        H[-1] *= 0.5
    cc = up * np.fft.irfft(H, n_fft * up)
    k = int(np.floor((d / c) * fs * up))
    lags = np.arange(-k, k + 1)
    tau_hat = lags[np.argmax(cc[lags])] / (fs * up)
    deg_hat = np.rad2deg(np.arcsin(np.clip(c * tau_hat / d, -1.0, 1.0)))
    correction = -tau_hat
    y_sig = 0.5 * (delay(s1, correction) + s2)
    y_noi = 0.5 * (delay(v1, correction) + v2)
    target_db = 10 * np.log10(np.mean(y_sig**2) / np.mean(s2**2))
    snr_in = np.mean(s2**2) / (0.5 * (np.mean(v1**2) + np.mean(v2**2)))
    gain = 10 * np.log10((np.mean(y_sig**2) / np.mean(y_noi**2)) / snr_in)
    print(f"theta={deg:4.1f} deg | true={tau*1e6:5.2f} us | "
          f"GCC-PHAT={tau_hat*1e6:5.2f} us ({deg_hat:4.1f} deg) | "
          f"DSB gain={gain:+.2f} dB | target={target_db:.5f} dB")
```

在上述参数和随机种子下，程序打印以下结果。末列给出目标分量相对单麦的功率变化：

```text
theta= 0.0 deg | true= 0.00 us | GCC-PHAT= 0.00 us ( 0.0 deg) | DSB gain=+2.99 dB | target=0.00000 dB
theta=30.0 deg | true=58.31 us | GCC-PHAT=58.59 us (30.2 deg) | DSB gain=+3.02 dB | target=-0.00007 dB
```

程序只在 $|\tau|\le d/c$ 内的离散时差格点中搜峰。按本例参数，端射对应 $116.62\ \mu\mathrm{s}$，最外侧可用格点是 $113.28\ \mu\mathrm{s}$（约 $76.3^\circ$）。端射附近，格点间的小幅时差变化会放大成角度变化。反正弦只返回前半平面内的角度。比如 $60^\circ$ 与 $120^\circ$ 的正弦相同，单对麦克风的时差无法区分这两个方向。前后镜像的几何原因见[第 3 章 §3.1](03_array-geometry.md#sec-3-1)。

先用符号核对一次结果：$30^\circ$ 时第 2 麦先收到声波，所以 $\hat{\tau}_{12}$ 为正。程序手上已有完整的离线记录，可以把较晚的第 1 麦提前。实时系统可以让较早的第 2 麦多等相同的时间，再把两路相加。非整数采样点的补偿方法见[第 2 章练习 E02-20](02_basics-signal-model.md#e02-20)。

如果你第一次见到 `rfft` 与 `irfft`，对照下面四行就能一眼看清整段代码的分工：

| 代码段 | 做的事情 | 新手读懂要点 |
|---|---|---|
| `delay(x, tau)` | 在周期延拓的记录上移动波形，时移可以是非整数采样点 | 直流保持原值。偶数长度记录的奈奎斯特频点只有一个，以实值余弦插值，乘以 $\cos(\pi f_s\tau)$ |
| `S / s / v1, v2` | 生成宽带目标与独立白噪声 | 目标的直流与奈奎斯特频点设为零，噪声标准差 `0.5` 对应约 `6 dB` SNR |
| `G / H / cc / tau_hat` | FFT GCC-PHAT 估计时差与角度 | 扩展频谱再做逆 FFT，把时差格距由 `62.5 us` 缩为 `3.91 us`。[第 4 章 §4.2](04_doa-estimation.md#sec-4-2)解释端点折半与幅度补偿 |
| `y_sig / y_noi / gain` | 延迟求和并核对 SNR 增益 | 分开追踪目标分量与噪声分量，避免被整体音量缩放误导 |

对着这两行输出，先收下全书最核心的三点直觉——为什么两支麦克风合起来就更有效？

1. **方向藏在时间差里，相位白化让时差峰更锐利**：在单路径无噪模型里，互谱 `G` 的相位随频率按 $-2\pi f\tau_{12}$ 变化。在幅值分母加一个很小的常数，可抑制接近零的频点，其余频点的权重接近相等。反变换时它们在真实时差附近同相叠加。本例估出 `0.00 us`（`0.0 deg`）与 `58.59 us`（`30.2 deg`），后者是离 `58.31 us` 最近的时差格点。
2. **对齐相加保目标、半噪声，两麦理论收益为 $+3.01\ \mathrm{dB}$**：按真实时差补偿时，两路目标完全对齐。用估计时差补偿时，$30^\circ$ 这组保留约 $99.9983\%$ 的目标功率，目标功率相对单麦约变化 $-0.00007\ \mathrm{dB}$；两路独立等方差白噪声相加再除以 $2$，总噪声功率减为原来的一半。本例 $32000$ 点有限长度样本实测 `+2.99 dB` 与 `+3.02 dB`，与 $+3.01\ \mathrm{dB}$ 理论极限仅差 $\pm 0.02\ \mathrm{dB}$ 的统计起伏。
3. **增益成立依赖“对齐”与“噪声不相关”两个前提**：把下表四种改动分别代入原脚本，观察哪些改变影响了时差估计，哪些改变影响了 SNR。

| 随手改一行代码 | 复跑实测结果 | 背后揭示的物理规律（对应章节） |
|---|---|---|
| $30^\circ$ 行把 `correction = -tau_hat` 改为 `correction = 0.0` | 目标功率跌 `-2.69 dB`，SNR 增益降为 `+0.30 dB` | 直接相加时，部分频率的目标相位相消（[E01-05](01_problem-definition.md#e01-05)） |
| 在循环前加 `v2 = v1` | $0^\circ$ 增益为 `+0.00 dB`；$30^\circ$ 估为 `25.8 deg`，增益为 `+2.12 dB` | 零时差直接平均保留相同的噪声。斜向目标的估计被相干噪声拉向零时差，对齐时移后仍有部分降噪（[第 5 章 §5.2](05_beamforming.md#sec-5-2)） |
| 把两路噪声的标准差都从 `0.5` 改为 `1.0`（约 `0 dB` 输入） | 仍估得 `58.59 us`（`30.2 deg`），增益仍为 `+3.02 dB` | 在目标已对齐且各路噪声标准差按同一比例变化时，理论增益由阵元数和噪声相关性确定（[第 1 章 §1.1.6](01_problem-definition.md#sec-1-1-6)） |
| 把麦间距 `d = 0.04` 改为 `0.08` | 真实时差翻倍为 `116.62 us`，估得 `117.19 us` | 增大麦距可以放大时差线索，也会降低出现空间混叠的频率（[第 3 章 §3.2.3](03_array-geometry.md#sec-3-2-3)） |

---

### 3. 三条定制学习路线（四关卡与附录 C 导航）

跑完第一个两麦实验后，不必急着从头到尾硬啃每一页数学。本书把前置数学明确分成两层：日常算法必需的 **关卡 1A → 关卡 1B → 关卡 2** 严格按线性顺序排在[第 0 章 核心数学基础](00_math-foundations.md)，没有任何前向跳跃；专题才会用到的 **关卡 3 工具**（四坐标系桥接、三维旋转、$z$ 域多相、协同阵张量、凸优化、EM 与球谐函数）则独立归口到[附录 C 进阶数学工具箱](18_appendix-advanced-math.md)，首遍入门可以直接跳过，用时再查。

先看清四道关卡与全书章节的一一解锁关系：

| 数学关卡 | 所在位置 | 核心工具 | 解锁的正文章节 |
|---|---|---|---|
| **关卡 1A** | [第 0 章 §0.1](00_math-foundations.md#sec-0-1) | 实向量、方向角、分贝与初等期望方差 | [第 1 章](01_problem-definition.md)、[第 11 章 §11.1～§11.2](11_selection-guide.md#sec-11-1) |
| **关卡 1B** | [第 0 章 §0.2](00_math-foundations.md#sec-0-2) | 球面近似、复相量、STFT 与复内积 | [第 2 章](02_basics-signal-model.md)、[第 3 章](03_array-geometry.md)主线 |
| **关卡 2** | [第 0 章 §0.3～§0.5](00_math-foundations.md#sec-0-3) | SVD、Woodbury、GEV、Wirtinger 与贝叶斯 | [第 4～11 章](04_doa-estimation.md)核心主干 |
| **关卡 3** | [附录 C](18_appendix-advanced-math.md) | 四坐标系、$\mathrm{SO}(3)$、凸优化、EM 与球谐 | [第 12～15 章](12_acoustic-imaging.md)扩展专题与 `[★★]` 进阶节 |

还不确定选哪条路？用下面三句话快速对号入座：

- **只有一个周末，想先建立全局直觉或准备面试** → 选**周末直觉速通**。
- **正在修音频课程，或准备落地麦克风阵列嵌入式前端** → 选**核心算法工程师主线**。
- **计划复现顶会论文，或深耕声学相机、分布式与可穿戴阵列** → 选**前沿研究与全书通读**。

| 学习路线 | 建议投入 | 精确阅读顺序 | 完成后收获 |
|---|---|---|---|
| **周末直觉速通** | 约 6 小时 | 本篇（`00a`）→ [第 0 章关卡 1A](00_math-foundations.md#sec-0-1) → [第 1 章](01_problem-definition.md) → [第 11 章 §11.1～§11.2](11_selection-guide.md#sec-11-1) | 建立分贝、多麦降噪、双耳线索与产品需求拆解的清晰直觉，不陷入大矩阵推导 |
| **核心算法工程师主线** | 约 4 周 | [关卡 1A](00_math-foundations.md#sec-0-1) → [第 1 章](01_problem-definition.md) → [关卡 1B](00_math-foundations.md#sec-0-2) → [第 2 章](02_basics-signal-model.md)、[第 3 章](03_array-geometry.md) → [关卡 2](00_math-foundations.md#sec-0-3) → [第 4～11 章](04_doa-estimation.md#sec-4-1)。第 6 章先读[核心主干](06_aec.md#sec-6-1)，再按需进入[进阶选读](06_aec.md#sec-6-5-3)。 | 贯通定位、波束、AEC、WPE、分离、追踪、实时硬件预算与系统验收规格 |
| **前沿研究与全书通读** | 长期精读 | 核心主线 ＋ [附录 C 进阶数学工具箱](18_appendix-advanced-math.md)（关卡 3 按需查阅）＋ [第 12～15 章扩展专题](12_acoustic-imaging.md) ＋ [源码研究手册](../codes/chapters/ch00/research/README.md) | 覆盖声学成像、分布式阵列、空间可穿戴、条件目标提取与第三方开源基线复现 |

无论走哪条路线，保持下面三步轻快节奏会学得最稳：

- **先看图和物理场景，再进推导**：每章开头先通览配图与小数字算例，弄清算法在解决什么矛盾，再顺着公式核对代数步骤；遇到生疏记号直接查[附录 A](16_appendix-symbols-math.md)。
- **先跑主干，再碰进阶**：核心主线里凡是标 `[★★]` 的进阶小节与[附录 C](18_appendix-advanced-math.md) 关卡 3 推导，第一遍通读完全可以跳过，等做到相关项目或课题时再按需回补。
- **把排错表留在手边**：实际写代码或调硬件遇到发散、延迟漂移与音质异常时，先翻[附录 B 故障排查表](17_appendix-guide.md#sec-17-4)，按“现象—根因—定位—修复”快速缩小排查范围。

---

### 4. 音频试听安全与全书代码/实验速查

全书配套 283 段试听音频与 360 道纯 NumPy 练习。关于听音安全与合成样本的定位，只需记住下面这一条统一提示，后续章节不再反复打断你的阅读：

> **适用范围与试听提示**：打开任意配套 `.wav` 文件前请先调低耳机或音箱音量，纯音、扫频和脉冲测试波形听感通常比日常语音更响。每组教学合成音频在组内采用统一的固定导出增益，让衰减与失真变化可以直接听出对比；它们用于单独隔离物理机理，与自然语音录音或工业榜单排名属于不同口径。想听室内双人讲话的波束形成效果，可试听 15 麦 LOCATA 房间实录。想听多麦平均对室外环境声的效果，可试听 16 麦 DEMAND 河岸录音。两组入口见[全书导读试听总览](00_overview.md#audio-assets)。

从仓库根目录复制下面所需的命令。完成第 0 章入门自检后，可以按主题运行基线，或在准备提交时运行跨平台检查。使用 Windows PowerShell 时，把每条命令写成一行，并将 `.venv/bin/python` 换成 `.\.venv\Scripts\python.exe`。

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
.venv/bin/python -m \
  codes.chapters.ch00.cross_chapter.ch02_05_baselines
.venv/bin/python -m \
  codes.chapters.ch00.cross_chapter.ch06_09_baselines
.venv/bin/python -m codes.chapters.ch12.chapter12_exercises
.venv/bin/python scripts/style_lint.py
.venv/bin/python scripts/run_portable_ci.py
```

| 命令顺序 | 模块范围 | 核验内容与用途 |
|---:|---|---|
| 1 | `ch00` 数学基础 | 复算第 0 章全部 16 道数学基础练习，核对几何、复相量、矩阵与贝叶斯算子 |
| 2 | `ch02–05` 空间基线 | 核对 STFT 重建、GCC-PHAT、Bartlett/Capon/MUSIC 与 DSB/MVDR/LCMV/GSC |
| 3 | `ch06–09` 增强与追踪 | 核对 AEC 收敛、WPE 去混响、PIT/SI-SDR 与卡尔曼/粒子滤波追踪 |
| 4 | `ch12–15` 扩展专题 | 复算声学成像题；将 `ch12` / `chapter12` 换为 `ch13`～`ch15` 运行其余三篇专题 |
| 5 | `style_lint.py` 文本体检 | 只读检查正文的段落长度、括号层级与清晰表达规范 |
| 6 | 跨平台回归 | 运行发布检查、跨章基线和当前环境可执行的单元测试，并列出跳过的测试模块 |

跨平台回归会重新生成用于检查的合订 HTML，并根据本机是否有上游源码缓存、是否满足原生成环境来筛选测试。需要逐项执行完整回归时，参照[脚本说明](../scripts/README.md)准备对应环境。

第一次运行跨章基线时，可以对照下列输出读懂关键指标。

- `GCC-PHAT tau12 (samples): 3.0` 表示第 1 麦比第 2 麦晚到 3 个采样点（在 $16\ \mathrm{kHz}$ 下为 $187.5\ \mu\mathrm{s}$）。
- `DSB target response` 与 `MVDR target response` 贴近 `1+0j`，说明目标方向无失真约束已经精确满足。
- `STFT round-trip maximum error` 落在 $10^{-15}$ 量级，说明分析—合成窗满足完全重建，误差只剩双精度浮点舍入。

完整的 360 题逐题映射、各章独立脚本与 32 份音频清单的只读校验开关，集中收录在[教学代码目录总索引](../codes/chapters/README.md)与[练习与音频实验手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。

现在环境已经跑通，你也亲手验证了第一台两麦阵列。按第 3 节选定的路线，点击进入[第 0 章关卡 1A](00_math-foundations.md#sec-0-1)，或直接翻开[第 1 章：问题定义与双耳启示](01_problem-definition.md)吧。

---

> 📄 本篇信息：配图 0 张 ｜ [回导读](00_overview.md)
