# 浏览器交互声学实验室

🌐 **简体中文** ｜ [English](README_EN.md)

[中文课程官网](https://nanless.github.io/microphone-array-tutorial/)

本目录收录《麦克风阵列信号处理：从入门到工业实践》配套的 **7 个零安装交互声学实验室**。全部实验室均为纯前端单文件 HTML，**不依赖外部真实音频文件、CDN 或麦克风权限**，可在线直接运行，也可下载到本地双击打开。其中 **6 个内置纯前端音频合成试听**（`array`、`aec`、`wpe`、`separation`、`pipeline` 均采用共享导出增益 16-bit WAV 避免响度误导，`doa` 采用 Web Audio 合成试听），`tracking-lab` 为纯可视化轨迹仿真；仅 `array-lab.html` 另附 3 段同核导出的静态 WAV（`single.wav`、`left.wav`、`right.wav`）。

---

## 先试听、先玩哪个实验室？（3 分钟上手路径）

如果你第一次接触麦克风阵列，建议按下面三步直接动手听声音、看破坏现象，再回到对应章节看推导：

1. **第一步（30 秒听懂“多麦为什么能挑着听”）**：打开 [`array-lab.html`](array-lab.html)，先调低音量，依次试听**单支麦 M1 → 对准左边 A → 对准右边 B**，再勾选“把右边 B 换成 250 Hz 低音”，直观感受高频轻易抵消、低频波长太长消不掉的物理边界。
2. **第二步（1 分钟玩转“破坏体验”开关）**：
   - 在 [`doa-lab.html`](doa-lab.html) 点**空间混叠栅瓣警报：$d > \lambda/2$**，看不仅传统 Bartlett、连超分辨 MUSIC 也会同步长出等高假峰；
   - 在 [`aec-lab.html`](aec-lab.html) 点**破坏演示：PBFDAF 忘记丢前半块**，亲耳听循环卷积折返带来的块周期失真；
   - 在 [`wpe-lab.html`](wpe-lab.html) 点**$\Delta=0$ 反例**，听直达元音如何被预测器误当混响一起抽空；
   - 在 [`separation-lab.html`](separation-lab.html) 拖动旋转角把圆胖“高斯钟”挤回单人“尖塔”，再一键切换听**男声低频 + 女声高频排列错乱怪音**与 **AuxIVA 包络对齐恢复**。
3. **第三步（1 分钟看清工程部署陷阱）**：在 [`tracking-lab.html`](tracking-lab.html) 点 **±179° 跨接缝惨案**看算术平均如何直接指反 180°；在 [`pipeline-lab.html`](pipeline-lab.html) 点 **假绿灯陷阱**并拖动 **SRO 晶振偏差（ppm）**，看 4 kHz 高频几秒内就会因晶振偏差反相归零。

---

## 7 大交互实验室总览

| 实验室文件 | 对应章节 | 主要可调参数与破坏演示 | 推荐观察与试听现象 |
| --- | --- | --- | --- |
| [`array-lab.html`](array-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html) | [入门前哨](../../../chapters/00a_quickstart.md)、[第 3 章](../../../chapters/03_array-geometry.md)、[第 5 章](../../../chapters/05_beamforming.md) | 4 麦拾音模式（单支麦 / 对准 A / 对准 B）、250 Hz 低音反例；连续沙盒含阵元数 $M \in [2,8]$、间距 $d \in [1.5,12.0]\,\mathrm{cm}$、频率 $f \in [500,8000]\,\mathrm{Hz}$、指向角 $\theta_0 \in [-75^\circ,75^\circ]$、对角加载 $\alpha_{\mathrm{dl}} \in [0.001,1.0]$ 及 3 组预设 | 4 麦时延对齐对高频与低频的抑制差异；DSB 与正则化 MVDR 的 $-3\,\mathrm{dB}$ 波束宽（HPBW）与白噪增益（WNG）权衡；$d > \lambda/2$ 时触发空间混叠与 $0\,\mathrm{dB}$ 栅瓣 |
| [`doa-lab.html`](doa-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html) | [第 4 章：声源定位](../../../chapters/04_doa-estimation.md) | 2D 声场可拖拽双源方位角 $\theta_1,\theta_2 \in [-80^\circ,80^\circ]$、第二声源开关、相干反射开关、$\mathrm{SNR} \in [-10,30]\,\mathrm{dB}$、阵元数 $M \in [2,8]$、估计源数 $\hat{K} \in [1,4]$、可调窄带频率 $f_0 \in [1,6]\,\mathrm{kHz}$ 与阵元间距 $d \in [2,12]\,\mathrm{cm}$、5 组预设（含**空间混叠栅瓣警报：$d > \lambda/2$**）及实时试听 | 宽带 GCC-PHAT、Bartlett/SRP 与 MUSIC 空间谱实时对比；近距双源超分辨；相干反射致 MUSIC 坍缩；$d > \lambda/2$ 时 Bartlett 与 MUSIC 同步长出等高假峰 |
| [`aec-lab.html`](aec-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/aec-lab.html) | [第 6 章：回声消除](../../../chapters/06_aec.md) | 自适应算法（NLMS / IPNLMS）、步长 $\mu \in [0.05,1.2]$、滤波器长度 $L \in [32,128]$、双讲检测（DTD）开关、扬声器削波失真开关与强度、参考时延偏移（`0 / -20 / +20` 样本）、**PBFDAF 忘记丢前半块（循环混叠污染）破坏开关**、5 组预设及 4 路共享增益 WAV 实时试听 | IPNLMS 稀疏路径收敛提速；关 DTD 双讲发散；功放削波压低 ERLE 上限；参考非因果滞后失效；忘记丢前半块导致的循环混叠块状杂音 |
| [`wpe-lab.html`](wpe-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/wpe-lab.html) | [第 7 章：盲去混响](../../../chapters/07_wpe-dereverberation.md) | 房间混响时间 $T_{60} \in [0.15,0.90]\,\mathrm{s}$、预测延迟保护间隔 $\Delta \in [0,6]$ 帧、预测抽头数 $K \in [1,10]$、迭代次数（1～3 次）、方差加权（WLS）开关、3 组预设（推荐 $\Delta=3$ / 反例 $\Delta=0$ / 过大 $\Delta=6$）及 3 路共享增益 WAV 实时试听 | $\Delta = 0$ 时直达元音被错误预测抵消（过消现象）；推荐保护间隔 $\Delta = 3$ 抹去晚期混响拖尾而保留语音音色；保护间隔过大时去混响能力减弱 |
| [`separation-lab.html`](separation-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/separation-lab.html)<br>源码：[`separation_lab.js`](../../../scripts/labs/separation_lab.js) | [第 8 章：盲源语音分离](../../../chapters/08_speech-separation.md) | **面板 A**：解混旋转角 $\theta \in [0^\circ,90^\circ]$ 滑块 + 一键对齐真解混角（`37°`）/ 最胖混合态（`82°`）；**面板 B**：一键切换**跨频排列错乱（男声低频+女声高频）**与 **AuxIVA 同起同落包络对齐恢复**，含 5 路共享增益 WebAudio 实时试听 | 混合语音直方图向高斯“胖钟”靠拢，旋转至真角瞬间挤回超高斯“尖塔”且超额峰度登顶；独立频点 ICA 引发的跨频串台怪音与 AuxIVA 球形包络对齐恢复 |
| [`tracking-lab.html`](tracking-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html) | [第 9 章：声源追踪](../../../chapters/09_source-tracking.md) | 运动模型（CV / Langevin / IMM）、数据关联（GNN 硬指派 vs JPDA 软权重）、观测噪声 $\sigma_\theta$、杂波密度、马氏门控 $\gamma$、过程噪声 $q$、时间步探针、点击画布注入野点、**粒子滤波重采样可视化开关**与 **±179° 跨接缝算术平均惨案 vs 圆周平均救场**一键对比 | 双人交叉身份切换（IDSW）与 OSPA 盲区；马氏门控过滤反射野点；IMM 在驻留与转向间切换；粒子权重退化与系统重采样；跨 $\pm 180^\circ$ 接缝时算术平均甩飞 180° vs 圆周平均稳健跟踪 |
| [`pipeline-lab.html`](pipeline-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html) | [第 10 章](../../../chapters/10_engineering-practice.md)、[第 11 章](../../../chapters/11_selection-guide.md)、[第 14 章](../../../chapters/14_spatial-wearable-arrays.md) | 4 类终端预设 + 一键 **假绿灯陷阱**预设、采样率/窗长 $N$/帧移 $H$、模块勾选、前瞻开关、单帧算力、**SRO 晶振偏差（`0–300 ppm`）滑块与 4 kHz 反相静音死亡倒计时 $t_{\mathrm{null}}=1/(2f\varepsilon)$**；通透延迟 $\tau$、泄漏比、反相极性、头追逆旋转与 16-bit WAV 试听 | 级联延迟瀑布图与按帧移 $H/f_s$ 计算的真实 RTF（对比误除窗长的假绿灯）；独立晶振数秒内致 4 kHz 反相归零；通透模式梳状滤波染色与头部逆旋转锚定 |

---

## 经典入门试听：四支麦，听哪边？（`array-lab.html`）

在 [`array-lab.html`](array-lab.html) 的上半部分，四支等间距麦克风从左到右排成一行（`M1`～`M4`）。左边声源 **A** 发出较长的双频乐音（`1000 / 3000 Hz`），右边声源 **B** 发出成对的短促敲击音（`3000 / 5000 Hz`）。先调低耳机或音箱音量，试听以下三段同增益单声道 WAV：

1. **[▶ 单支麦 M1 原始拾音](single.wav?raw=true)**：长音 A 与成对短音 B 全部清晰可闻（各占 100% 原始功率）。
2. **[▶ 延迟求和 · 对准左边 A](left.wav?raw=true)**：长音 A 完整保留（100%），右边短音 B 几乎消失（残余功率 `<0.01%`）。
3. **[▶ 延迟求和 · 对准右边 B](right.wav?raw=true)**：短音 B 完整保留（100%），左边长音 A 大幅变轻。

在 `16 kHz` 采样率下，相邻两采样点间隔 `62.5 μs`。左边声源 A 的同一个波峰依次在第 `0, 2, 4, 6` 个采样点到达 `M1, M2, M3, M4`。给先收到的 `M1, M2, M3` 分别人为补等 `6, 4, 2` 个采样点后，四路 A 全部精准对齐到第 `6` 格：

![M1、M2、M3 的到达点沿时间轴右移对齐到第 6 格；M4 本来就在第 6 格。](../delay-and-sum.svg)

对四路对齐波形取算术平均，目标 A 同相相加，功率保持 100% 无失真；反方向声源 B 原本按 `[6, 4, 2, 0]` 到达，套用同一组等待时间后被拉开到 `[12, 8, 4, 0]` 格，使 3 kHz 和 5 kHz 分量大幅相消。若勾选“把右边 B 换成 250 Hz 低音”，由于 250 Hz 单周期长达 `64` 个采样点，`12` 格时差不到五分之一个周期，四路低音仍近似同相，残留约 **82.1% 的单麦功率**。继续向下滚动到该页的连续方向图沙盒，可以进一步调节 $M, d, f, \theta_0, \alpha_{\mathrm{dl}}$ 观察主瓣宽度、白噪增益和 $d > \lambda/2$ 栅瓣。

---

## 构建与逐字节核验

本目录产物分两组管理，均支持只读逐字节复核：

1. **4 麦音频模型与首页静帧（`export-lab.mjs` 导出并核验 `../listening-room-still.svg`、`../cover/room-still.svg` 两张静帧 SVG 与 3 段 WAV）**：三段预生成 WAV（`single.wav`、`left.wav`、`right.wav`）与浏览器试听器共享 [`array-lab.html`](array-lab.html) 内嵌的 `<script id="lab-model">` 确定性数值核，共用单一固定导出增益。在仓库根目录运行：

```bash
# 重新导出两张静帧 SVG 与 3 段 WAV
node assets/readme/lab/export-lab.mjs

# 只读逐字节核验（不修改任何文件）
node assets/readme/lab/export-lab.mjs --check
```

2. **其余 6 大交互实验室打包与校验（[`scripts/labs/build_labs.py`](../../../scripts/labs/build_labs.py)）**：`doa-lab.html`、`aec-lab.html`、`wpe-lab.html`、`separation-lab.html`、`tracking-lab.html` 与 `pipeline-lab.html` 由 `scripts/labs/core/` 公共样式/DSP/UI 核心库及对应源码脚本（`scripts/labs/{doa,aec,wpe,separation,tracking,pipeline}_lab.js`，其中第 7 实验室 `separation-lab.html` 源自 [`scripts/labs/separation_lab.js`](../../../scripts/labs/separation_lab.js)）单文件打包生成；支持 `--lab <id>` 对单个实验室定向打包或核验，打包时同时自动核验全部 7 个实验室引用的主章节及附加章节（`extraChapters`）页面链接是否存在。重新生成或只读核验命令如下：

```bash
# 重新打包全部 6 个打包型实验室 HTML（加 --lab <id> 可定向打包单个实验室，如 --lab separation）
.venv/bin/python scripts/labs/build_labs.py

# 只读逐字节核验（不修改任何文件；同样支持 --lab <id>）
.venv/bin/python scripts/labs/build_labs.py --check
```

---

## 工程接入参考：URL 参数与 `iframe/postMessage` 协议

全部 7 个实验室共用同一套 URL 查询参数与跨帧消息协议，既可独立全屏打开，也可通过 `<iframe>` 嵌入教程网页：

- **语言切换（`?lang=zh` / `?lang=en`）**：默认中文，传入 `?lang=en` 直接以英文启动，例如 `separation-lab.html?lang=en`。
- **顶栏 7 实验室互切与章节直返**：非嵌入模式下，全部 7 个实验室顶栏内置同一套 7 实验室切换导航栏（当前页以 `aria-current="page"` 高亮，其余页使用同目录相对链接，并在英文态自动拼接 `?lang=en`）；各实验室同时提供对应章节直返链接（其中 `array-lab.html` 链接第 3、5 章，`pipeline-lab.html` 链接第 10、11、14 章）。
- **精简嵌入模式（`?embed=1`）**：隐藏独立顶栏（含 7 实验室互切导航）与页脚，收紧外边距并在标题右侧保留语言切换与“复制当前参数链接”按钮，例如 `doa-lab.html?embed=1&lang=zh`。
- **参数分享**：点击页面上的“复制当前参数链接”可生成携带当前滑块与开关状态的分享地址（自动移除 `embed=1`）。
- **跨帧 `postMessage` 协议**：
  - `masp:lab:resize`：实验室通过 `ResizeObserver` 向宿主页面上报 `{ type: "masp:lab:resize", labId, height }`，便于自适应调整 `<iframe>` 高度（`labId` 依次为 `array`、`doa`、`aec`、`wpe`、`separation`、`tracking`、`pipeline`）。
  - `masp:audio:play` 与 `masp:audio:pause`：全部 **6 个有声实验室（`array`、`doa`、`aec`、`wpe`、`separation`、`pipeline`）**均在开始播放时向宿主发送单份权威消息 `{ type: "masp:audio:play", labId }`，并监听宿主转发的 `{ type: "masp:audio:pause" }`（同时兼容连字符变体 `masp-audio-pause`）自动暂停自身播放，保证同一页面内多实验室音频互斥不串音。`tracking-lab` 为纯可视化轨迹仿真，无音频播放功能。
- **离线运行**：下载任意 `*-lab.html` 文件到本地，用现代浏览器直接双击即可运行。单独保存单个 HTML 时，顶部的课程链接指向线上发布站点；在完整仓库或课程 ZIP 中打开时，会自动指向本地页面。

继续阅读[第 5 章：波束形成](../../../chapters/05_beamforming.md)、[第 8 章：盲源语音分离](../../../chapters/08_speech-separation.md)或[返回教程主页](../../../README.md)。
