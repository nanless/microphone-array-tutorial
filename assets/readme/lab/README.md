# 浏览器交互声学实验室

🌐 **简体中文** ｜ [English](README_EN.md)

[中文课程官网](https://nanless.github.io/microphone-array-tutorial/)

本目录收录《麦克风阵列信号处理：从入门到工业实践》配套的 **6 个零安装交互声学实验室**。全部实验室均采用纯前端单文件 HTML 实现，**零外部真实音频依赖**（不依赖 `real_audio_clinic/`、DEMAND/LOCATA、外部 CDN 或麦克风权限），可直接在线运行，也可以下载到本地离线打开。其中 **5 个内置纯前端音频合成试听**（`array`、`aec`、`wpe` 采用同组共享导出增益 16-bit WAV，`doa` 采用 Web Audio 合成波形试听，`pipeline` 合成通透模式梳状滤波 16-bit WAV），`tracking-lab` 为纯可视化轨迹仿真；仅 `array-lab.html` 另附 3 段由同一核导出的静态 WAV（`single.wav`、`left.wav`、`right.wav`）。

---

## 6 大交互实验室总览

| 实验室文件 | 对应章节 | 主要可调物理参数 | 推荐观察现象 |
| --- | --- | --- | --- |
| [`array-lab.html`](array-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html) | [入门前哨](../../../chapters/00a_quickstart.md)、[第 3 章](../../../chapters/03_array-geometry.md)、[第 5 章](../../../chapters/05_beamforming.md) | 4 麦拾音模式（单麦 / 对准 A / 对准 B）、250 Hz 低音反例；连续沙盒含阵元数 $M \in [2,8]$、间距 $d \in [1.5,12.0]\,\mathrm{cm}$、频率 $f \in [500,8000]\,\mathrm{Hz}$、指向角 $\theta_0 \in [-75^\circ,75^\circ]$、对角加载 $\alpha_{\mathrm{dl}} \in [0.001,1.0]$ 及 3 组预设 | 4 麦时延对齐对高频与低频的抑制差异；DSB 与正则化 MVDR 的 $-3\,\mathrm{dB}$ 波束宽（HPBW）与白噪增益（WNG）权衡；$d > \lambda/2$ 时触发空间混叠与 $0\,\mathrm{dB}$ 栅瓣 |
| [`doa-lab.html`](doa-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html) | [第 4 章：声源定位](../../../chapters/04_doa-estimation.md) | 2D 声场可拖拽双源方位角 $\theta_1,\theta_2 \in [-80^\circ,80^\circ]$、第二声源开关、相干反射开关、信噪比 $\mathrm{SNR} \in [-10,30]\,\mathrm{dB}$、阵元数 $M \in [2,8]$、估计源数 $\hat{K} \in [1,4]$、4 组预设（单源精确定位 / 近距双源超分辨 / 相干反射致 MUSIC 坍缩 / 错估源数 $\hat{K}$）及可选语音类合成实时试听 | 宽带 GCC-PHAT、Bartlett/SRP 与 MUSIC 空间谱实时对比；近距双源超分辨；相干反射导致 MUSIC 特征谱坍缩；错估源数 $\hat{K}$ 引起伪峰或漏检 |
| [`aec-lab.html`](aec-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/aec-lab.html) | [第 6 章：回声消除](../../../chapters/06_aec.md) | 自适应算法（NLMS / IPNLMS）、步长 $\mu \in [0.05,1.2]$、滤波器长度 $L \in [32,128]$、双讲检测（DTD）开关、扬声器削波失真开关与强度、参考时延偏移 3 档离散值（`0 / -20 / +20` 采样点）、4 组预设（正常单讲+双讲冻结 / 关闭 DTD 双讲发散 / 功放削波 ERLE 触顶 / 参考延迟错位非因果截断）及共享增益 16-bit WAV 实时 A/B 试听 | IPNLMS 在稀疏脉冲响应上的收敛提速；关闭 DTD 后双讲区间滤波器发散；非线性削波压低 ERLE 上限；参考信号非因果超前导致的消除失效 |
| [`wpe-lab.html`](wpe-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/wpe-lab.html) | [第 7 章：盲去混响](../../../chapters/07_wpe-dereverberation.md) | 房间混响时间 $T_{60} \in [0.15,0.90]\,\mathrm{s}$、预测延迟保护间隔 $\Delta \in [0,6]$ 帧、预测抽头数 $K \in [1,10]$、迭代次数（1～3 次）、方差加权（WLS）开关、3 组预设（推荐 $\Delta=3$ / 反例 $\Delta=0$ / 过大 $\Delta=6$）及共享增益 16-bit WAV 实时 A/B 试听 | $\Delta = 0$ 时直达语音被错误预测抵消（过消现象）；推荐保护间隔 $\Delta = 3$ 抹去晚期混响拖尾而保留语音音色；保护间隔过大时去混响能力减弱 |
| [`tracking-lab.html`](tracking-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html) | [第 9 章：声源追踪](../../../chapters/09_source-tracking.md) | 运动模型（CV / Langevin / IMM）、数据关联器切换（GNN 硬指派 vs JPDA 软权重）、观测标准差 $\sigma_\theta \in [1^\circ,15^\circ]$、杂波密度（`0`～`2.0`）、马氏门控阈值 $\gamma \in [1.5,16.0]$、过程噪声 $q \in [2,40]$、时间步探针、3 组场景预设（单源折返+强反射野点 / 双源迎面交叉 / 1.5 s 静默滑行重捕获）及点击主画布注入自定义反射野点 | 双人交叉走动时的身份切换（IDSW）；马氏距离门控过滤杂波虚警；IMM 在静止驻留与快速转头两类状态间的模型概率切换 |
| [`pipeline-lab.html`](pipeline-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html) | [第 10 章](../../../chapters/10_engineering-practice.md)、[第 11 章](../../../chapters/11_selection-guide.md)、[第 14 章](../../../chapters/14_spatial-wearable-arrays.md) | 4 类终端预设（TWS 耳机 / 智能音箱 / 会议条形机 / 车载座舱）、离散采样率档位（`8/16/32/48 kHz`）、STFT 窗长 $N \in \{128,256,512,1024\}$ 与帧移 $H \in \{32,64,128,256,512\}$、级联模块勾选、神经网络前瞻开关、单帧算力耗时；通透模式时延 $\tau \in [0.05,8.00]\,\mathrm{ms}$、声学泄漏比、通透模式反相极性开关、头部偏航角及梳状滤波实时 WAV 试听 | 级联延迟瀑布图与按新增帧移 $H/f_s$ 计算的真实 RTF（对比常见误算口径）；可穿戴通透模式毫秒级延迟引起的梳状滤波陷波与头部逆旋转锚定 |

---

## 通用 URL 参数与嵌入协议

全部 6 个实验室共用同一套 URL 查询参数与跨帧消息协议，既可独立全屏打开，也可通过 `<iframe>` 嵌入教程网页：

- **语言切换（`?lang=zh` / `?lang=en`）**：默认中文，传入 `?lang=en` 直接以英文启动，例如 `array-lab.html?lang=en`。
- **顶栏 6 实验室互切与章节直返**：非嵌入模式下，全部 6 个实验室顶栏内置同一套 6 实验室切换导航栏（当前页以 `aria-current="page"` 高亮，其余页使用同目录相对链接，并在英文态自动拼接 `?lang=en`）；各实验室同时提供对应章节直返链接（其中 `array-lab.html` 链接第 3、5 章，`pipeline-lab.html` 链接第 10、11、14 章）。
- **精简嵌入模式（`?embed=1`）**：隐藏独立顶栏（含 6 实验室互切导航）与页脚，收紧外边距并在标题右侧保留语言切换与“复制当前参数链接”按钮，例如 `doa-lab.html?embed=1&lang=zh`。
- **参数分享**：点击页面上的“复制当前参数链接”可生成携带当前滑块与开关状态的分享地址（自动移除 `embed=1`）。
- **跨帧 `postMessage` 协议**：
  - `masp:lab:resize`：实验室通过 `ResizeObserver` 向宿主页面上报 `{ type: "masp:lab:resize", labId, height }`，便于自适应调整 `<iframe>` 高度（`labId` 依次为 `array`、`doa`、`aec`、`wpe`、`tracking`、`pipeline`）。
  - `masp:audio:play` 与 `masp:audio:pause`：全部 **5 个有声实验室（`array`、`doa`、`aec`、`wpe`、`pipeline`）**均在开始播放时向宿主发送单份权威消息 `{ type: "masp:audio:play", labId }`，并监听宿主转发的 `{ type: "masp:audio:pause" }`（同时兼容连字符变体 `masp-audio-pause`）自动暂停自身播放，保证同一页面内多实验室音频互斥不串音。`tracking-lab` 为纯可视化轨迹仿真，无音频播放功能。
- **离线运行**：下载任意 `*-lab.html` 文件到本地，用现代浏览器直接双击即可运行。单独保存单个 HTML 时，顶部的课程链接指向线上发布站点；在完整仓库或课程 ZIP 中打开时，会自动指向本地页面。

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

2. **其余 5 大交互实验室打包与校验（`scripts/labs/build_labs.py`）**：`doa-lab.html`、`aec-lab.html`、`wpe-lab.html`、`tracking-lab.html` 与 `pipeline-lab.html` 由 `scripts/labs/` 下的公共样式、DSP/UI 核心库及各实验脚本单文件打包生成；支持 `--lab <id>` 对单个实验室定向打包或核验，打包时同时自动核验全部 6 个实验室引用的主章节及附加章节（`extraChapters`）页面链接是否存在。重新生成或只读核验命令如下：

```bash
# 重新打包全部 5 个实验室 HTML（加 --lab <id> 可定向打包单个实验室，如 --lab doa）
.venv/bin/python scripts/labs/build_labs.py

# 只读逐字节核验（不修改任何文件；同样支持 --lab <id>）
.venv/bin/python scripts/labs/build_labs.py --check
```

继续阅读[第 5 章：波束形成](../../../chapters/05_beamforming.md)或[返回教程主页](../../../README.md)。
