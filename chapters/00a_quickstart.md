🌐 **简体中文** ｜ [English](../chapters_en/00a_quickstart.md)

> 入门前哨 · 前篇：[全书导读](00_overview.md) ｜ 后篇：[第 1 章 问题定义与双耳启示](01_problem-definition.md) ｜ [按需数学热身（第 0 章）](00_math-foundations.md)

---

## 入门前哨：15 分钟两麦动手营

读完[全书导读](00_overview.md)后，不必先去啃数学公式。初学者学麦克风阵列容易受挫，往往不是公式太难，而是在还没亲耳听过效果、也没跑通第一个两麦程序之前，就先被满页矩阵拦在了门口。

本篇只用 15 分钟带你做完三件具体的事：**先在浏览器里听懂多麦挑方向与真实人声对照**，**用尺子和小学生整数例子把两麦 `+3 dB` 原理一口气算透**，最后**只需安装 `numpy` 就复制跑通 15 行代码与 `toy01` 破坏实验**。跑完之后，你就可以跳过第 0 章的数学墙，直接进入[第 1 章](01_problem-definition.md)。

---

### 1. 先听为快：7 大零安装浏览器实验室与真实录音

打开终端之前，先花 3 分钟用耳朵感受“为什么多支麦克风能挑方向”。全书配套 **7 套零安装浏览器交互实验室**，全部在网页内离线实时运算，不需要安装 Python，也不需要麦克风权限。建议从[在线四麦实验室](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html)起步（本地离线打开 [`array-lab.html`](../assets/readme/lab/array-lab.html)，详细操作见[实验室说明](../assets/readme/lab/README.md)）：

1. **听出方向选择**：先听单支麦 `M1`，再切换“对准左边 A”与“对准右边 B”。左边是持续的 `1000 / 3000 Hz` 乐音，右边是成对的 `3000 / 5000 Hz` 敲击音。对准 A 时补齐时差再平均，B 的敲击音残余功率不到单麦的 `0.01%`。
2. **听出低频物理边界**：保持对准左边 A 不动，勾选“把右边 B 换成 `250 Hz` 低音”。麦克风位置和补偿时差都没变，但低音又大声漏了回来，仍残留约 `82.1%` 的单麦功率。因为 `250 Hz` 波长长达 `1.37 m`，四麦间距太短，各路波形还没错开多少就叠加在一起——这就是[第 5 章](05_beamforming.md)需要自适应与超指向波束的物理原因。

随着阅读推进，每学到一章都可以随时打开对应的交互实验室（支持在线直达与本地离线双击运行）：

| 浏览器交互实验室 | 在线直达与本地文件 | 亲手体验的核心现象（对应章节） |
|---|---|---|
| 四麦波束形成实验室 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html) ｜ [`array-lab.html`](../assets/readme/lab/array-lab.html) | 时延对齐、方向选择、低频边界与栅瓣（[第 1、3、5 章](05_beamforming.md)） |
| DOA 声源定位沙盒 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html) ｜ [`doa-lab.html`](../assets/readme/lab/doa-lab.html) | 到达时差搜峰、空间谱、相干坍缩与空间混叠（[第 4 章](04_doa-estimation.md)） |
| 声学回声消除实验室 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/aec-lab.html) ｜ [`aec-lab.html`](../assets/readme/lab/aec-lab.html) | 远端回声收敛、双讲冻结、功放削波与循环混叠（[第 6 章](06_aec.md)） |
| WPE 盲去混响实验室 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/wpe-lab.html) ｜ [`wpe-lab.html`](../assets/readme/lab/wpe-lab.html) | 保护间隔 $\Delta$ 与晚期混响拖尾削弱（[第 7 章](07_wpe-dereverberation.md)） |
| 盲源语音分离实验室 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/separation-lab.html) ｜ [`separation-lab.html`](../assets/readme/lab/separation-lab.html) | 高斯“胖钟”挤回单人“尖塔”与跨频排列错乱修复（[第 8 章](08_speech-separation.md)） |
| 多目标声源追踪沙盒 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html) ｜ [`tracking-lab.html`](../assets/readme/lab/tracking-lab.html) | 反射野点门控、粒子重采样与 $\pm 179^\circ$ 圆周平均（[第 9 章](09_source-tracking.md)） |
| 端到端语音前端管线 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html) ｜ [`pipeline-lab.html`](../assets/readme/lab/pipeline-lab.html) | 级联延迟、真实 RTF、晶振频偏倒计时与通透梳状滤波（[第 10、14 章](10_engineering-practice.md)） |

合成实验室适合单独看规律，真实人声则能立刻检验耳朵的直觉。先调低耳机音量，对比真实音频听诊室的 **G01 普通话 4 麦对齐对比**（16 kHz，源自公开 AISHELL-3 与真实房间噪声，三段共用同一导出增益，数据署名与许可见[听诊室数据说明](../assets/real_audio_clinic/NOTICE.txt)）：

| 试听顺序与音频文件（G01 · 同组共增益） | 实测 SNR | 2～6 kHz 目标高频变化 | 实测听感与物理对照 |
|---|---:|---:|---|
| 1. [单麦原始混合 `g01_single_mic.wav`](../assets/real_audio_clinic/audio/g01_single_mic.wav) | `+2.50 dB` | `0.00 dB`（基准） | 普通话男声混入房间与宽带环境噪声，背景嘶声明显 |
| 2. [未对齐 4 麦直接相加 `g01_unaligned_4mic.wav`](../assets/real_audio_clinic/audio/g01_unaligned_4mic.wav) | `+6.63 dB` | **`-12.58 dB`** | 未补偿 $48^\circ$ 斜入射时差，2～6 kHz 齿音相消明显发闷 |
| 3. [精确对齐 4 麦相加 `g01_aligned_4mic.wav`](../assets/real_audio_clinic/audio/g01_aligned_4mic.wav) | **`+7.32 dB`** | `0.00 dB`（保真） | 补齐时延后再平均，高频咬字清晰保真，信噪比净增 `+4.82 dB` |

如果想听真实混响房间里 15 麦压制旁向干扰说话人的效果，也可以紧接着对比仓库内置的 **LOCATA 15 麦实录**（48 kHz、共用增益 4，数据口径与电平图见[数据说明](../assets/readme/cases/locata/NOTICE.txt)与 [`levels.svg`](../assets/readme/cases/locata/levels.svg)）：[单麦 `before.wav`](../assets/readme/cases/locata/before.wav) → [延迟求和 `after.wav`](../assets/readme/cases/locata/after.wav)（仅干扰段压低 `8.96 dB`）→ [加载 MVDR `mvdr.wav`](../assets/readme/cases/locata/mvdr.wav)（压低 `16.38 dB`）→ [MVDR+后滤波 `focus.wav`](../assets/readme/cases/locata/focus.wav)（压低 `21.90 dB`）。

---

### 2. 两麦对齐的尺子心算与小学生整数账

听完效果，现在用三格漫画把“两支麦为什么对齐相加就能降噪”看透。先看图 183（窄屏可[打开图 183 原图](../figures/fig183_two_mic_align_comic.png)）：

![图183：两麦延迟对齐降噪三步漫画——对齐人声、抵消噪声](../figures/fig183_two_mic_align_comic.png)

顺着图 183 的三步从左向右看：第 ① 格里，两路波形错开 `0.25 ms`（4 个采样点），波峰对不上，直接相加会互相削弱人声；第 ② 格里，把晚到的麦 2 往前拉齐 `0.25 ms`，人声波峰立刻严丝合缝，而两支麦各自的随机底噪依然各自乱跳；第 ③ 格里，把对齐后的两路取平均，人声同相完整保留，两路独立底噪互相抵消一半能量，信噪比立刻抬升约 `+3 dB`。

#### 尺子心算轨：`3.4 cm ≈ 100 μs` 与单采样间隔 `62.5 μs`

不用背复杂公式，脑子里记住一把物理尺子就能秒算任意阵列的时间差：室温下声速约 $c = 343\ \mathrm{m/s}$，换算成厘米和微秒就是**声音每跑 $3.43\ \mathrm{cm}$ 恰好花 $100\ \mu\mathrm{s}$**，工程上直接口记为：

$$
3.4\ \mathrm{cm} \approx 100\ \mu\mathrm{s}.
$$

再拿这把尺子对比常见 $16\ \mathrm{kHz}$ 语音录音的**单采样间隔**：每秒采 $16000$ 个点，相邻两个采样点之间相隔 $1 / 16000 = 62.5\ \mu\mathrm{s}$（声音刚好走过 $2.14\ \mathrm{cm}$）。

现在代入我们的两麦入门几何：两支麦相距 $d = 4\ \mathrm{cm}$，声音从右前方 $\theta = +30^\circ$ 传来。斜入射让声音先到右麦 $M_2$，多走一段水平投影路程 $d\sin 30^\circ = 4 \times 0.5 = 2.0\ \mathrm{cm}$ 才到左麦 $M_1$。套上“$3.4\ \mathrm{cm} \approx 100\ \mu\mathrm{s}$”尺子心算：$2.0\ \mathrm{cm}$ 略大于 $3.4\ \mathrm{cm}$ 的一半，时差约 $58\ \mu\mathrm{s}$（精确值 $\tau_{12} = 0.02 / 343 \approx 58.31\ \mu\mathrm{s}$）。

留意这个令人吃惊的对比：**$58.31\ \mu\mathrm{s}$ 连 $16\ \mathrm{kHz}$ 下的 1 个采样间隔（$62.5\ \mu\mathrm{s}$）都不到！** 这就是为什么真实阵列不能只靠把数组挪 1 格来做整数对齐，而要用频域相移或插值实现**小数采样点（亚采样）**平移。

#### 小学生整数玩具例：为什么两路独立噪声平均后能量砍半（`+3.01 dB`）？

很多书直接写方差公式 $\operatorname{Var}(\frac{v_1+v_2}{2}) = \frac{1}{2}\sigma^2$，其实用小学算术就能亲手算明白。假设对齐后，两支麦收到的目标人声幅度在某时刻都是 **`+2`**，同时各自叠了一路独立随机白噪——等概率取 **`+2`** 或 **`-2`**（单麦噪声能量为 $(\pm 2)^2 = 4$）。把两路对齐平均 $y = (\text{麦1} + \text{麦2}) / 2$：

- **目标人声永远同相**：$(2 + 2) / 2 = 2$，幅度仍是 `2`，能量稳守 $2^2 = 4$（$100\%$ 无损保留）。
- **两路独立噪声有四种等概率组合**：
  - `(+2, +2)` → 平均 `+2`，输出噪声能量 $2^2 = 4$；
  - `(-2, -2)` → 平均 `-2`，输出噪声能量 $(-2)^2 = 4$；
  - `(+2, -2)` → 平均 `0`，输出噪声能量 $0$；
  - `(-2, +2)` → 平均 `0`，输出噪声能量 $0$。

四种等概率情况求平均，输出噪声能量为 $(4 + 4 + 0 + 0) / 4 = 2$——正好砍成单麦噪声能量 $4$ 的**一半**！目标能量不变、噪声能量减半，信噪比翻倍，换算成分贝就是：

$$
G_{\mathrm{DSB}} = 10\log_{10}(2) \approx +3.01\ \mathrm{dB}.
$$

这个整数例子也顺便把两个失效条件点穿了：如果两支麦的噪声总是同步同号（只出现 `(+2,+2)` 和 `(-2,-2)`，即**相关噪声**），平均能量仍是 `4`，`+3.01 dB` 收益瞬间归零；如果两麦人声没对齐甚至反相（`+2` 配 `-2`），被砍掉的就变成人声自己。

现在对照图 127 把整套“几何时差 → GCC-PHAT 搜峰 → 宽带对齐降噪”三步合成一张总览图（窄屏可[打开图 127 原图](../figures/fig127_two_mic_quickstart_intuition.png)）：

![图127：两麦平面波到达时差、GCC-PHAT 搜峰与延迟求和降噪](../figures/fig127_two_mic_quickstart_intuition.png)

顺着 `(a) → (b) → (c)` 核对图 127 的每一组数字：

- **左图 `(a)` 几何与时差**：标出 $d = 4\ \mathrm{cm}$ 两麦在 $+30^\circ$ 来波下的多走路程 $d\sin\theta = 2.0\ \mathrm{cm}$ 与时差 $\tau_{12} = +58.3\ \mu\mathrm{s}$。
- **右上 `(b)` GCC-PHAT 搜峰**：广义互相关相位变换（蓝实线）白化幅值后，比普通互相关（灰虚线）在 `+58.6 μs` 处收出更锐利的尖峰。
- **右下 `(c)` 宽带实测收益**：两单麦输入均为 `6.02 dB`，未对齐直接平均仅得 `6.32 dB`（高频相消抵消了大部分降噪收益）；精确对齐平均（DSB）跃升至 `9.04 dB`，净增 `+3.02 dB`，稳稳贴合 `+3.01 dB` 理论上限虚线。

---

### 3. 零负担上手：仅需 `numpy` 跑通 15 行微代码与 `toy01` 破坏实验

完成本篇动手营**不需要安装整套出图与建站依赖**，只要本机有 Python 3 与 `numpy` 就能在 1 分钟内跑通全部两麦实验和全书 12 个纯 NumPy 微玩具：

```bash
python3 -m pip install numpy
```

#### 第一步：复制 15 行自包含微代码到 Python 立即跑通

下面这 15 行纯 NumPy 代码完全自包含、不缺任何变量，直接复制粘贴进 `python3` 交互窗口或存成任意 `.py` 文件运行，就能亲眼复现 `58.31 μs` 亚采样时延对齐与 `+3 dB` 信噪比提升：

```python
import numpy as np

rng = np.random.default_rng(7)
fs, c, d, theta = 16000, 343.0, 0.04, np.deg2rad(30.0)
tau = d * np.sin(theta) / c                          # 理论时差 +58.31 us
s = rng.standard_normal(32000)                       # 2 秒宽带目标信号
f = np.fft.rfftfreq(len(s), 1.0 / fs)
shift = lambda x, dt: np.fft.irfft(np.fft.rfft(x) * np.exp(-2j * np.pi * f * dt), n=len(x))
v1, v2 = 0.5 * rng.standard_normal(len(s)), 0.5 * rng.standard_normal(len(s))  # 单麦约 6 dB
x1, x2 = shift(s, tau) + v1, s + v2                  # 麦 1 晚到 tau，麦 2 先到
y = 0.5 * (shift(x1, -tau) + x2)                     # 麦 1 回拨 -tau 对齐再平均
snr = lambda sig, noi: 10 * np.log10(np.mean(sig**2) / np.mean(noi**2))
snr_in = snr(shift(s, tau), v1)
snr_out = snr(s, 0.5 * (shift(v1, -tau) + v2))
print(f"tau={tau*1e6:.2f} us | 单麦={snr_in:.2f} dB -> 对齐={snr_out:.2f} dB (净增 +{snr_out-snr_in:.2f} dB)")
```

实测终端会立即打印：

```text
tau=58.31 us | 单麦=5.98 dB -> 对齐=9.02 dB (净增 +3.04 dB)
```

其中唯一看起来像“魔法”的只有第 8 行 `shift`：因为 `58.31 μs` 还不到 1 个采样点，数组不能直接按整数下标移动，于是用 `rfft` 把波形拆成各频率正弦波，乘上纯相位旋转因子 `np.exp(-2j * np.pi * f * dt)` 精准拧过对应角度，再用 `irfft` 拼回时域，就完成了任意小数采样点的无损平移。

#### 第二步：运行 `toy01` 亲手“弄坏”两麦阵列

光跑通正常情况还不够，真正记住物理边界的方法是**故意把它弄坏**。在仓库根目录直接运行全书 12 个微玩具中的第 1 个脚本 [`micro_toys/toy01_two_mic_align.py`](../micro_toys/toy01_two_mic_align.py)：

```bash
python3 micro_toys/toy01_two_mic_align.py
python3 micro_toys/toy01_two_mic_align.py --break wrong_sign
python3 micro_toys/toy01_two_mic_align.py --break correlated_noise
```

三次运行的结果正好一一印证刚才的小学生整数账和图 183：

| 运行模式 | 目标功率 | 噪声功率 | 实测 SNR 净增益 | 现场物理诊断 |
|---|---:|---:|---:|---|
| 默认基线（`--mode baseline`） | `1.0000` | `0.4972` | **`+3.03 dB`** | 麦 2 左移 4 点与麦 1 对齐，人声保 `1×`，独立白噪砍半 |
| 反号破坏（`--break wrong_sign`） | **`0.0000`** | `0.4997` | **`-116.99 dB`** | 对齐符号写反，时差翻倍到 8 点（半周期 $180^\circ$），两路人声直接对消归零 |
| 相关噪声（`--break correlated_noise`） | `1.0000` | `0.9851` | **`+0.07 dB`** | 低频嗡声在两麦间几乎同相，平均消不掉相关噪声，`+3 dB` 增益消失 |

如果你想立刻检验自己是否吃透了这 2 行对齐代码，还可以运行挖空练习与一键自检（其余 11 个覆盖全书的微玩具清单见 [`micro_toys/README.md`](../micro_toys/README.md)）：

```bash
python3 micro_toys/toy01_two_mic_align.py --student
python3 micro_toys/toy01_two_mic_align.py --verify
```

#### 第三步：一键跑通带 GCC-PHAT 自动测角的两麦脚本

刚才的 15 行代码直接代入了已知时差 `tau`；真实场景里我们并不知道声源在哪，需要先用 **GCC-PHAT** 自动测出时差再对齐。在仓库根目录运行内置两麦实验模块即可看到完整结果（同样仅依赖 `numpy`）：

```bash
python3 -m codes.chapters.ch00.quickstart_two_mic
```

默认参数（$\theta = +30^\circ$、$d = 4\ \mathrm{cm}$、单麦 `6.0 dB`）下的实测对照表与图 127 完全一致：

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

无需改写代码，直接给同一条命令换参数试跑四组对照，就能摸清几个最关键的物理边界：

| 命令行试参（接在 `quickstart_two_mic` 后） | 实测结果 | 背后揭示的物理规律（对应章节） |
|---|---|---|
| `--angle 0` | 估得 `0.00 μs`（`+0.00°`），SNR 净增 `+2.99 dB` | 正前方零时差无需移位，两路独立白噪声平均功率减半（[第 1 章](01_problem-definition.md)） |
| `--angle 80` | 估得 `113.28 μs`（`+76.26°`，误差 `-3.74°`），增益 `+3.03 dB` | 靠近两侧端射方向时 $\sin\theta$ 曲线变平，微小格点误差被 $\arcsin$ 放大（[第 4 章](04_doa-estimation.md)） |
| `--spacing-cm 8` | 真实时差翻倍为 `116.62 μs`，估得 `117.19 μs`（`+30.16°`） | 增大麦距能放大时差线索，但也会降低空间混叠频率上限（[第 3 章](03_array-geometry.md)） |
| `--snr-db 0` | 输入 `+0.02 dB` → 输出 `+3.04 dB`，估得 `+30.16°` | 目标对齐且噪声独立时，即使 0 dB 低信噪比也能稳获约 `+3.01 dB` 增益（[第 1 章](01_problem-definition.md)） |

需要提醒一个直观的几何现象：**为什么 `--angle 80` 时角度误差突然变大？** 把两麦连线想象成水平尺，把声源方向想象成时钟指针：指针在 12 点（正前方 $0^\circ$）附近每偏 $1^\circ$，针尖的水平投影 $d\sin\theta$ 移动最快；转到 3 点或 9 点（两侧端射 $\pm 90^\circ$）附近时几乎水平，偏出好几度投影也几乎不动。反过来靠投影推角度，在端射区就会显著放大误差；并且 $\sin 60^\circ = \sin 120^\circ$，单对两麦天然分不清前后镜像。

---

### 4. 下一步去哪？与完整环境按需配置

全书唯一的完整学习路径总表（三条定制路线：周末直觉速通约 6 小时 / 核心算法工程师约 4 周 / 前沿研究与全书精读）统一维护在[全书导读第 5 节](00_overview.md)，避免多处路线表口径分叉。现在你已经跑通两麦代码并亲手触发了反号相消，**无需在第 0 章门口排队**，可以直接翻开[第 1 章：问题定义与双耳启示](01_problem-definition.md)，文中遇到分贝、复相量或矩阵工具时再随时回查[第 0 章按需数学热身](00_math-foundations.md)或[统一数学急救工具箱](../deep-dives/math-toolbox.md#card-m01)。

> **适用范围与试听提示**：打开任意配套 `.wav` 文件前请先调低耳机或音箱音量，纯音与脉冲波形听感通常比日常语音更响。每组合成音频与听诊对照均在组内使用同一固定导出增益，避免自动响度归一化掩盖真实的衰减与失真差异；全仓试听入口汇总于[全书导读音频总览](00_overview.md#audio-assets)，调机遇到异常听感可直接反查[听感排错速查卡](../solutions/cheatsheets/symptom_troubleshooting.md)。

<details class="tutorial-details" data-pdf="summary-ref" data-ref="完整开发与建站虚拟环境配置说明">
<summary>按需展开：运行全书 360 题跨章基线、本地预览站与完整 Python 虚拟环境配置</summary>

如果你后续不仅想跑 12 个微玩具，还要运行全书跨章基线、重绘 220 张插图或启动支持音频拖动的本地交互预览站，可在仓库根目录用 Python 3.12+ 创建独立虚拟环境。使用 Windows PowerShell 时，将下方 `.venv/bin/python` 替换为 `.\.venv\Scripts\python.exe`：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch02_05_baselines
.venv/bin/python scripts/serve_site.py --open
```

常见排查：提示 `No module named 'codes'` 请 `cd` 回到包含 `requirements.txt` 的仓库根目录；下载缓慢可在 `pip install` 后追加 `-i https://pypi.tuna.tsinghua.edu.cn/simple`。全仓 38 个练习脚本索引见[`codes/chapters/README.md`](../codes/chapters/README.md)。
</details>

---

> 📄 本篇信息：配图 2 张（图 127、图 183） ｜ [回导读](00_overview.md) ｜ [下一篇：第 1 章 问题定义](01_problem-definition.md) ｜ [按需数学热身（第 0 章）](00_math-foundations.md)
