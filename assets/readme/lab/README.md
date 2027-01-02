# 浏览器交互声学实验室

🌐 **简体中文** ｜ [English](README_EN.md)

[中文课程官网](https://nanless.github.io/microphone-array-tutorial/)

本目录收录《麦克风阵列信号处理：从入门到工业实践》配套的 **7 个离线交互式声学实验室**（`array-lab.html`、`doa-lab.html`、`aec-lab.html`、`wpe-lab.html`、`separation-lab.html`、`tracking-lab.html`、`pipeline-lab.html`）。全部实验室均为零外网 CDN 依赖的本地 HTML 应用，核心加载器 [`scripts/labs/core/lab_dsp.js`](../../../scripts/labs/core/lab_dsp.js) 与打包门禁 [`scripts/labs/build_labs.py`](../../../scripts/labs/build_labs.py) 强制执行离线真实音频策略：严禁外部音频 URL、外网 CDN 或清单中的合成伪语音条目，全部 7 个实验室统一从同级离线目录 `assets/readme/lab/real_audio/`（清单 [`real_audio/MANIFEST.json`](real_audio/MANIFEST.json)，23 条场景配置、27 个 16 kHz PCM16 WAV 文件，约 8.27 MiB）加载真实多通道物理录音与旗舰论文官方 Demo 配对。

---

## 本地 HTTP 206 预览启动方式

为确保浏览器同源 `fetch()` 正常加载 `real_audio/MANIFEST.json` 与多通道真实 WAV，并支持 `<audio>` 进度条拖动所需的 **HTTP `206 Partial Content`** 字节范围请求，请勿使用 `file://` 直接打开；在仓库根目录启动自带零依赖静态服务 [`scripts/serve_site.py`](../../../scripts/serve_site.py)：

```bash
# 默认监听 http://127.0.0.1:8000/（根路径 302 跳转至 /site/）
.venv/bin/python scripts/serve_site.py

# 启动英文入口并自动打开浏览器，或自定义端口
.venv/bin/python scripts/serve_site.py --lang en --open
.venv/bin/python scripts/serve_site.py --bind 127.0.0.1 --port 8080
```

服务启动后，可在浏览器直接打开各实验室页面（英文界面追加 `?lang=en`）：

- `http://127.0.0.1:8000/assets/readme/lab/array-lab.html`
- `http://127.0.0.1:8000/assets/readme/lab/doa-lab.html`
- `http://127.0.0.1:8000/assets/readme/lab/aec-lab.html`
- `http://127.0.0.1:8000/assets/readme/lab/wpe-lab.html`
- `http://127.0.0.1:8000/assets/readme/lab/separation-lab.html`
- `http://127.0.0.1:8000/assets/readme/lab/tracking-lab.html`
- `http://127.0.0.1:8000/assets/readme/lab/pipeline-lab.html`

---

## 7 大实验室真实录音数据源与许可清单

全部 7 个实验室的离线音频资产位于 `assets/readme/lab/real_audio/`，包含 **23 条实验室场景配置、27 个去重 16 kHz 16-bit PCM WAV 文件**，覆盖 8 类公开许可真实物理录音语料与 3 组旗舰论文官方 Demo 实测配对，零合成伪语音、零外网 CDN 依赖。上游采集脚本见 [`scripts/fetch_real_audio_v3.py`](../../../scripts/fetch_real_audio_v3.py) 与 [`scripts/fetch_paper_demo_audio.py`](../../../scripts/fetch_paper_demo_audio.py)；逐文件 SHA-256、声道数、采样率、共享导出增益与归属见 [`real_audio/MANIFEST.json`](real_audio/MANIFEST.json) 与 [`real_audio/NOTICE.txt`](real_audio/NOTICE.txt)，全书第三方代码与数据集许可总表见 [`codes/chapters/ch00/THIRD_PARTY.md`](../../../codes/chapters/ch00/THIRD_PARTY.md)。

| 实验室文件 | 对应章节 | 离线真实物理录音（`real_audio/`） | 旗舰论文官方 Demo 配对 | 数据集 / Demo 许可 | 核心实验与破坏开关 |
| --- | --- | --- | --- | --- | --- |
| [`array-lab.html`](array-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html) | [入门前哨](../../../chapters/00a_quickstart.md)、[第 3 章](../../../chapters/03_array-geometry.md)、[第 5 章](../../../chapters/05_beamforming.md) | `locata_t1_4ch.wav`（LOCATA Task 1 4 麦）、`realman_static_4ch.wav`（RealMAN 车载中文 4 麦）、`demand_omeeting_4ch.wav` & `demand_tcar_4ch.wav`（DEMAND 会议室/车舱 4 麦）；另附 3 段同核 4 麦入门对比 WAV（`single.wav`、`left.wav`、`right.wav`） | — | ODC-By-1.0、CC-BY-4.0 | 4 麦时延对齐高/低频抑制对比；DSB 与正则化 MVDR 的 HPBW / WNG 权衡；$d > \lambda/2$ 空间混叠栅瓣 |
| [`doa-lab.html`](doa-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html) | [第 4 章：声源定位](../../../chapters/04_doa-estimation.md) | `locata_t1_4ch.wav`（Task 1 单源）、`locata_t2_4ch.wav`（Task 2 双静源重叠）、`starss23_foa_4ch.wav`（STARSS23 空间声景 FOA 4 通道）、`realman_static_4ch.wav`（RealMAN 4 麦） | — | ODC-By-1.0、MIT、CC-BY-4.0 | 宽带 GCC-PHAT、Bartlett/SRP 与 MUSIC 空间谱对比；相干反射秩坍缩；$d > \lambda/2$ 栅瓣警报 |
| [`aec-lab.html`](aec-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/aec-lab.html) | [第 6 章：回声消除](../../../chapters/06_aec.md) | Microsoft AEC-Challenge ICASSP 2022 真实双讲配对（`aec_dt_lpb.wav` + `aec_dt_mic.wav`）与真实远端单讲配对（`aec_stfe_lpb.wav` + `aec_stfe_mic.wav`） | **NKF-AEC**（ICASSP 2023，移动双讲 3 轨：`nkf_aec_lpb.wav` / `nkf_aec_mic.wav` / `nkf_aec_out.wav`） | MIT/AS-IS、学术 Demo 署名授权 | NLMS / IPNLMS 收敛对比；关 DTD 双讲发散；参考非因果偏移；PBFDAF 忘记丢前半块循环混叠破坏 |
| [`wpe-lab.html`](wpe-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/wpe-lab.html) | [第 7 章：盲去混响](../../../chapters/07_wpe-dereverberation.md) | `wpe_slr28_4ch.wav`（OpenSLR SLR28 实测大房间 4 麦 RIR × AISHELL-3 中文女声，`B_physical_measured_ir_render`） | **StoRM / SGMSE+**（IEEE/ACM TASLP 2023，同句 3 轨：`wpe_reverb_real.wav` / `wpe_storm_out.wav` / `wpe_clean_ref.wav`） | Apache-2.0、学术 Demo 署名授权 | 保护间隔 $\Delta = 0$ 直达元音过消反例、推荐 $\Delta = 3$ 保留音色去拖尾、WLS 方差加权对比 |
| [`separation-lab.html`](separation-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/separation-lab.html)<br>源码：[`separation_lab.js`](../../../scripts/labs/separation_lab.js) | [第 8 章：盲源语音分离](../../../chapters/08_speech-separation.md) | `locata_t2_4ch.wav`（LOCATA Task 2 双人重叠 4 麦）、`starss23_foa_4ch.wav`（STARSS23 多源重叠 FOA 4 通道） | **ArrayDPS**（3 麦双人分离 5 轨：`sep_mix_real.wav` / `sep_iva_s1..2.wav` / `sep_arraydps_s1..2.wav`） | ODC-By-1.0、MIT、学术 Demo 署名授权 | ICA 解混旋转角与超额峰度恢复；跨频排列错乱（男声低频 + 女声高频）vs AuxIVA 包络对齐恢复 |
| [`tracking-lab.html`](tracking-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html) | [第 9 章：声源追踪](../../../chapters/09_source-tracking.md) | `locata_t3_moving_4ch.wav`（Task 3 单人行走 4 麦）、`locata_t4_crossing_4ch.wav`（Task 4 双人交叉轨迹 4 麦）、`locata_t5_robot_4ch.wav`（Task 5 移动机器人头部自转阵列 4 麦） | — | ODC-By-1.0 | CV / Langevin / IMM 运动模型、GNN vs JPDA 交叉身份切换（IDSW）、马氏门控、粒子重采样与 $\pm 179^\circ$ 圆周均值对比 |
| [`pipeline-lab.html`](pipeline-lab.html)<br>[在线运行 →](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html) | [第 10 章](../../../chapters/10_engineering-practice.md)、[第 11 章](../../../chapters/11_selection-guide.md)、[第 14 章](../../../chapters/14_spatial-wearable-arrays.md) | `realman_static_4ch.wav`（RealMAN 车载 4 麦）、`libriwasn_3phones_3ch.wav`（LibriWASN 3 部异步手机原始 SRO 实录）、`vibravox_air_bone_2ch.wav`（Vibravox 同步气导 + 前额骨导 2 通道）、`demand_tcar_4ch.wav`（DEMAND 车舱 4 麦） | — | CC-BY-4.0 | 级联延迟瀑布图与按帧移 $H/f_s$ 计算的真实 RTF（对比假绿灯陷阱）；SRO 晶振偏差 `0–300 ppm` 与 4 kHz 反相静音倒计时；通透梳状滤波与头追逆旋转 |

> **归属与许可查阅入口**：实验室离线音频逐条出处、共享增益与 SHA-256 见 [`real_audio/NOTICE.txt`](real_audio/NOTICE.txt) 与 [`real_audio/MANIFEST.json`](real_audio/MANIFEST.json)；真实音频听诊室逐条溯源见 [`assets/real_audio_clinic/NOTICE.txt`](../../real_audio_clinic/NOTICE.txt)；全书第三方代码、数据集与论文 Demo 许可总表见 [`codes/chapters/ch00/THIRD_PARTY.md`](../../../codes/chapters/ch00/THIRD_PARTY.md)。

---

## 先试听、先玩哪个实验室？（3 分钟上手路径）

初次接触麦克风阵列时，可按以下三步直接听真实声音、体验破坏开关，再回到对应章节看数学推导：

1. **第一步（30 秒听懂“多麦为什么能挑着听”）**：打开 [`array-lab.html`](array-lab.html)，先调低音量，依次试听**单支麦 M1 → 对准左边 A → 对准右边 B**，再勾选“把右边 B 换成 250 Hz 低音”，直观感受高频轻易抵消、低频波长太长消不掉的物理边界。
2. **第二步（1 分钟体验核心“破坏开关”）**：
   - 在 [`doa-lab.html`](doa-lab.html) 点**空间混叠栅瓣警报：$d > \lambda/2$**，看 Bartlett 与 MUSIC 同步长出等高假峰；
   - 在 [`aec-lab.html`](aec-lab.html) 点**破坏演示：PBFDAF 忘记丢前半块**，亲耳听循环卷积折返带来的块周期失真，并对照真实双讲与 NKF-AEC 实测输出；
   - 在 [`wpe-lab.html`](wpe-lab.html) 点**$\Delta=0$ 反例**，听直达元音如何被预测器误当混响一起抽空，并与 StoRM / SGMSE+ 实测去混响效果对照；
   - 在 [`separation-lab.html`](separation-lab.html) 拖动旋转角把圆胖“高斯钟”挤回单人“尖塔”，再一键切换听**跨频排列错乱**与 **AuxIVA 包络对齐 / ArrayDPS** 对比。
3. **第三步（1 分钟看清工程部署陷阱）**：在 [`tracking-lab.html`](tracking-lab.html) 点 **$\pm 179^\circ$ 跨接缝惨案**看算术平均如何直接指反 180°；在 [`pipeline-lab.html`](pipeline-lab.html) 点 **假绿灯陷阱**并拖动 **SRO 晶振偏差（ppm）**，看 4 kHz 高频几秒内因异步晶振偏差反相归零。

---

## 经典入门试听：四支麦，听哪边？（`array-lab.html`）

在 [`array-lab.html`](array-lab.html) 的上半部分，四支等间距麦克风从左到右排成一行（`M1`～`M4`）。左边声源 **A** 发出较长的双频乐音（`1000 / 3000 Hz`），右边声源 **B** 发出成对的短促敲击音（`3000 / 5000 Hz`），用于零背景噪声下演示最基本的延迟对齐几何原理。先调低耳机或音箱音量，试听以下三段同增益单声道 WAV：

1. **[▶ 单支麦 M1 原始拾音](single.wav?raw=true)**：长音 A 与成对短音 B 全部清晰可闻（各占 100% 原始功率）。
2. **[▶ 延迟求和 · 对准左边 A](left.wav?raw=true)**：长音 A 完整保留（100%），右边短音 B 几乎消失（残余功率 `<0.01%`）。
3. **[▶ 延迟求和 · 对准右边 B](right.wav?raw=true)**：短音 B 完整保留（100%），左边长音 A 大幅变轻。

在 `16 kHz` 采样率下，相邻两采样点间隔 `62.5 μs`。左边声源 A 的同一个波峰依次在第 `0, 2, 4, 6` 个采样点到达 `M1, M2, M3, M4`。给先收到的 `M1, M2, M3` 分别人为补等 `6, 4, 2` 个采样点后，四路 A 全部精准对齐到第 `6` 格：

![M1、M2、M3 的到达点沿时间轴右移对齐到第 6 格；M4 本来就在第 6 格。](../delay-and-sum.svg)

对四路对齐波形取算术平均，目标 A 同相相加，功率保持 100% 无失真；反方向声源 B 原本按 `[6, 4, 2, 0]` 到达，套用同一组等待时间后被拉开到 `[12, 8, 4, 0]` 格，使 3 kHz 和 5 kHz 分量大幅相消。若勾选“把右边 B 换成 250 Hz 低音”，由于 250 Hz 单周期长达 `64` 个采样点，`12` 格时差不到五分之一个周期，四路低音仍近似同相，残留约 **82.1% 的单麦功率**。向下滚动到该页的连续方向图沙盒，可进一步调节 $M, d, f, \theta_0, \alpha_{\mathrm{dl}}$ 观察主瓣宽度、白噪增益和 $d > \lambda/2$ 栅瓣。

---

## 构建与逐字节核验

本目录产物分两组管理，均支持只读逐字节复核：

1. **4 麦几何演示核与首页静帧（`export-lab.mjs`）**：3 段入门演示 WAV（`single.wav`、`left.wav`、`right.wav`）与两张静帧 SVG（`../listening-room-still.svg`、`../cover/room-still.svg`）由 [`array-lab.html`](array-lab.html) 内嵌的 `<script id="lab-model">` 共用固定导出增益确定性生成。在仓库根目录运行：

```bash
# 重新导出两张静帧 SVG 与 3 段入门 WAV
node assets/readme/lab/export-lab.mjs

# 只读逐字节核验（不修改任何文件）
node assets/readme/lab/export-lab.mjs --check
```

2. **6 大打包型交互实验室与离线真实音频门禁（[`scripts/labs/build_labs.py`](../../../scripts/labs/build_labs.py)）**：`doa-lab.html`、`aec-lab.html`、`wpe-lab.html`、`separation-lab.html`、`tracking-lab.html` 与 `pipeline-lab.html` 由 `scripts/labs/core/`（含多通道真实 WAV 解析器 `loadRealMultiChannelWav()` 与清单加载器 `loadRealAudioBundle()`）及各实验室脚本单文件打包生成。每次打包与 `--check` 都会同时校验全部 7 个实验室的主章节与附加章节链接、拦截外网音频 URL/CDN，并在 `real_audio/` 存在时逐项核验 `real_audio/MANIFEST.json` 的 RIFF/WAVE 头、SHA-256、声道数、采样率、许可及零合成条目约束：

```bash
# 重新打包全部 6 个打包型实验室 HTML（加 --lab <id> 可定向打包单个实验室，如 --lab separation）
.venv/bin/python scripts/labs/build_labs.py

# 只读逐字节与离线音频门禁核验（不修改任何文件；同样支持 --lab <id>）
.venv/bin/python scripts/labs/build_labs.py --check
```

---

## 工程接入参考：URL 参数与 `iframe/postMessage` 协议

全部 7 个实验室共用同一套 URL 查询参数与跨帧消息协议，既可独立全屏运行，也可通过 `<iframe>` 嵌入教程网页：

- **语言切换（`?lang=zh` / `?lang=en`）**：默认中文，传入 `?lang=en` 直接以英文启动，例如 `separation-lab.html?lang=en`。
- **顶栏 7 实验室互切与章节直返**：非嵌入模式下，全部 7 个实验室顶栏内置同一套 7 实验室切换导航栏（当前页以 `aria-current="page"` 高亮，其余页使用同目录相对链接，并在英文态自动拼接 `?lang=en`）；各实验室同时提供对应章节直返链接（其中 `array-lab.html` 链接第 3、5 章，`pipeline-lab.html` 链接第 10、11、14 章）。
- **精简嵌入模式（`?embed=1`）**：隐藏独立顶栏与页脚，收紧外边距并在标题右侧保留语言切换与“复制当前参数链接”按钮，例如 `doa-lab.html?embed=1&lang=zh`。
- **参数分享**：点击“复制当前参数链接”生成携带当前滑块、开关与语言状态的分享地址（自动移除 `embed=1`）。
- **跨帧 `postMessage` 协议**：
  - `masp:lab:resize`：实验室通过 `ResizeObserver` 向宿主页面上报 `{ type: "masp:lab:resize", labId, height }`，便于自适应调整 `<iframe>` 高度（`labId` 依次为 `array`、`doa`、`aec`、`wpe`、`separation`、`tracking`、`pipeline`）。
  - `masp:audio:play` 与 `masp:audio:pause`：各实验室在开始播放音频时向宿主发送 `{ type: "masp:audio:play", labId }`，并监听宿主转发的 `{ type: "masp:audio:pause" }`（兼容 `masp-audio-pause`）自动暂停自身播放，保证同一页面内多实验室音频互斥不串音。

继续阅读[第 5 章：波束形成](../../../chapters/05_beamforming.md)、[第 8 章：盲源语音分离](../../../chapters/08_speech-separation.md)或[返回教程主页](../../../README.md)。
