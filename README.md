# 麦克风阵列信号处理 · 从入门到工业实践

🌐 **简体中文** ｜ [English](README_EN.md)

一套面向初学者、算法研究者与音频系统工程师的双语开源教材与交互实验台。全书从两麦动手体验起步，**经典物理阵列 DSP 与截至 2026-12-25 的现代神经、扩散、流匹配及语音大模型（Speech LLM）前端并重**，系统讲透**声源定位、波束形成、回声消除、盲去混响、语音分离与声源追踪**六大核心算法，再延伸至实时工程落地、**第 11 章九大工业终端五件套选型方案**、**附录 B 66 项公开数据集与基准百科**，以及**声学成像、分布式无线阵列、空间可穿戴阵列与条件目标提取**四篇扩展专题。

**[🌐 在线交互教程站（可试听）](https://nanless.github.io/microphone-array-tutorial/site/)** ｜ **[🚀 15 分钟两麦动手营](chapters/00a_quickstart.md)** ｜ **[🧪 7 大浏览器交互实验室](assets/readme/lab/README.md)** ｜ **[📄 离线包与三卷 PDF（Releases）](https://github.com/nanless/microphone-array-tutorial/releases/latest)**

支持在线互动阅读与便携三卷精装 PDF（卷一基础与核心 / 卷二工程与专题 / 卷三独立习题全解与速查）。全仓包含 **16 章正文、3 篇附录、304 张编号插图（含 87 张数值/实验图、39 张概念图、54 张教学直觉图、40 张 2.0 直觉图、42 张全书工程流程图、30 张原论文架构重绘图与 12 张 CC BY 4.0 原论文官方原图）、360 道独立题解（36 份中英分章题解统一采用独立 `\tag{S{c}-k}` 命名空间零跨卷撞号）、406 条入站可试听音轨（含 16 组 66 轨零 Oracle 真实音频听诊室）、7 大离线真实音频浏览器实验室与 18 个纯 NumPy 微玩具**。

许可：[MIT 代码](LICENSE) · [CC BY-NC-SA 4.0 正文与插图](LICENSE-DOCS) ｜ 离线简介：[本地离线简介页](assets/readme/course-intro.html)

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/readme/course-cover-still.svg">
  <img alt="麦克风阵列信号处理三步核心机制：左上方展示 −35° 目标语音 A 与 +30° 干扰 B 到达四麦线阵 M1 至 M4 的时间差；左下方展示四路错位波形经时延补偿与空频加权后合成增强输出；右侧极坐标波束方向图展示主瓣 0 dB 保真对准 A 并在 B 方向形成自适应空间零陷。" src="assets/readme/course-cover.svg">
</picture>

---

## 新手 4 大直达入口（零门槛开跑）

不必先读完数学预备，按下面四个入口先听、先玩、先动手：

| 入口 | 适合先做什么 | 依赖门槛 | 直达链接 |
|---|---|---|---|
| **① 15 分钟两麦动手营** | 用 15 行纯 NumPy 代码复现两麦对齐 `+3 dB` 降噪，并用尺子心算时差与采样间隔 | 仅需 Python 与 `numpy` | [入门前哨（Markdown）](chapters/00a_quickstart.md) ｜ [在线阅读](https://nanless.github.io/microphone-array-tutorial/site/00a_quickstart.html) |
| **② 7 大浏览器交互实验室** | 网页内基于离线真实多麦 WAV（27 文件 / 23 场景 / 8.33 MiB）直接试听波束、定位、回声、去混响、分离、追踪与全链路，一键触发破坏现象 | 零安装、免麦克风权限 | [实验室总览](assets/readme/lab/README.md) ｜ [四麦实验室](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html) |
| **③ 18 个纯 NumPy 微玩具** | 覆盖全书经典与前沿算法的短脚本（`toy01`～`toy18` + `real_samples/` 8 个真实物理 WAV），全部支持真实录音实跑、`--break` 故障注入、`--student` 与 `--verify` | 仅需 Python 与 `numpy` | [微玩具清单（`micro_toys/`）](micro_toys/README.md) |
| **④ 16 组零 Oracle 真实音频听诊室 + 排错速查** | 16 组 66 轨真实物理录音与官方论文 Demo A/B 对照（13.02 MiB，0 Oracle / 0 合成 / 0 纯音），配合按听感反查物理根因的排错速查卡 | 零安装在线试听 | [v3 听诊室目录](assets/real_audio_clinic_v3/MANIFEST.json) ｜ [听感排错速查卡](solutions/cheatsheets/symptom_troubleshooting.md) |

### 3 行命令本地起手与快速验证（仅需 `numpy`，无需 GPU）

如果只做两麦动手营与 18 个微玩具，不需要安装整套出图与建站依赖，安装 `numpy` 后即可在仓库根目录直接跑通（含真实物理 WAV 模式）：

```bash
python3 -m pip install numpy
python3 micro_toys/toy01_two_mic_align.py
python3 micro_toys/toy01_two_mic_align.py --break wrong_sign
python3 micro_toys/toy01_two_mic_align.py --mode real
```

第二行实测两麦正确对齐后目标功率保持 `1.0000`、独立白噪功率减半至 `0.4972`，信噪比净增 `+3.03 dB`；第三行故意把对齐符号写反，延迟拉大至半周期反相，目标功率直接塌缩至 `0.0000`；第四行直接加载 `micro_toys/real_samples/` 中的真实物理多麦录音对比。需要运行全书 360 道练习、离线真实音频门禁或本地 HTTP `206` 预览站时，按[入门前哨](chapters/00a_quickstart.md)配置 `.venv` 虚拟环境与 `requirements.txt` 后执行：

```bash
.venv/bin/python -m unittest discover -s tests -p 'test_micro_toys*.py' -v
.venv/bin/python scripts/prepare_v3_real_samples.py --check
.venv/bin/python scripts/make_real_audio_clinic_v3.py --check
.venv/bin/python scripts/labs/build_labs.py --check
.venv/bin/python scripts/serve_site.py
```

---

## 零安装先听为快：7 大浏览器交互实验室

全部实验室均为零外网 CDN 依赖的本地 HTML 应用，统一从同级离线目录 [`assets/readme/lab/real_audio/`](assets/readme/lab/real_audio/MANIFEST.json)（27 个 16 kHz PCM16 真实多通道 WAV / 23 条场景配置 / 8.33 MiB）加载真实物理录音与官方论文 Demo 配对，在线直达或本地经 `serve_site.py` 启动 HTTP `206` 服务即可离线运行，页内支持中英切换（参数与嵌入协议见 [`assets/readme/lab/README.md`](assets/readme/lab/README.md)）：

| 交互实验室 | 可以亲手试什么 | 在线直达 | 本地离线文件 |
|---|---|---|---|
| **四麦波束实验室** | 切换单麦、对准 A 与对准 B，换 250 Hz 低音验证小孔径低频失效与 $d > \lambda/2$ 栅瓣 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html) | [`array-lab.html`](assets/readme/lab/array-lab.html) |
| **DOA 定位沙盒** | 对比 GCC-PHAT、Bartlett/SRP 与 MUSIC 空间谱，触发相干反射坍缩与空间混叠假峰 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html) | [`doa-lab.html`](assets/readme/lab/doa-lab.html) |
| **AEC 回声实验室** | 观察 NLMS/IPNLMS 收敛、双讲冻结、功放削波，以及 PBFDAF 忘记丢前半块的混叠杂音 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/aec-lab.html) | [`aec-lab.html`](assets/readme/lab/aec-lab.html) |
| **WPE 去混响实验室** | 调节混响时间与保护间隔 $\Delta$，试听 $\Delta=0$ 引起的直达元音自抵消反例 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/wpe-lab.html) | [`wpe-lab.html`](assets/readme/lab/wpe-lab.html) |
| **盲源语音分离实验室** | 拖动旋转角将混合高斯“胖钟”挤回单人“尖塔”，对比跨频排列错乱怪音与 AuxIVA 对齐恢复 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/separation-lab.html) | [`separation-lab.html`](assets/readme/lab/separation-lab.html) |
| **多目标追踪沙盒** | 切换 CV/Langevin/IMM 与 GNN/JPDA，体验粒子重采样与 $\pm 179^\circ$ 跨接缝算术平均惨案 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html) | [`tracking-lab.html`](assets/readme/lab/tracking-lab.html) |
| **全链路管线实验室** | 拆解级联延迟与真实 RTF，拖动晶振偏差观测 4 kHz 反相倒计时，试听通透梳状滤波 | [在线打开](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html) | [`pipeline-lab.html`](assets/readme/lab/pipeline-lab.html) |

---

## 真实音频听诊室与实录对比

- **零 Oracle 真实音频听诊室 v3（16 组 66 轨，13.02 MiB）**：覆盖 `G01`～`G15`（含 `G04-DOA`/`G04-BF` 与扩展 `G13`～`G15`），由 66 条 16 kHz PCM16 真实 WAV 与 66 张 `1200×510` 波形语谱图 WebP 组成，全部源自 12 类真实物理多麦数据集与 13 组旗舰论文官方 Demo，经 AST 与反纯音门禁强制保证 **0 Oracle / 0 合成 / 0 纯音**（目录 [`assets/real_audio_clinic_v3/`](assets/real_audio_clinic_v3/MANIFEST.json)，归属与许可见 [`NOTICE.txt`](assets/real_audio_clinic_v3/NOTICE.txt)）；同时保留既有 [`assets/real_audio_clinic/`](assets/real_audio_clinic/MANIFEST.json)（12 组 53 段，基于 AISHELL-3、LibriSpeech、OpenSLR SLR28 与 SADIE II）向后兼容。在线直达：[入门对齐听诊](https://nanless.github.io/microphone-array-tutorial/site/00a_quickstart.html#audio-real-audio-clinic) · [AEC 回声听诊](https://nanless.github.io/microphone-array-tutorial/site/06_aec.html#audio-real-audio-clinic) · [WPE 去混响听诊](https://nanless.github.io/microphone-array-tutorial/site/07_wpe-dereverberation.html#audio-real-audio-clinic) · [实时工程听诊](https://nanless.github.io/microphone-array-tutorial/site/10_engineering-practice.html#audio-real-audio-clinic)。
- **听感排错速查卡**：实测遇到发闷、回声返啸、元音变薄、男女声串音、周期变哑或位置跳变 180° 时，直达[听感排错速查卡](solutions/cheatsheets/symptom_troubleshooting.md)，按耳朵听到的坏现象一键反查物理根因与复现玩具。
- **真实多麦录音与合成边界库**：包含 [LOCATA 15 麦真实房间实录](https://nanless.github.io/microphone-array-tutorial/site/#course-cases)（电平图见 [`levels.svg`](assets/readme/cases/locata/levels.svg)）、[DEMAND 16 麦自然环境实录](https://nanless.github.io/microphone-array-tutorial/site/02_basics-signal-model.html#audio-real-demand)与 279 段可控边界合成音轨，站点交互索引（`audio_index.json`）共收录 **35 套清单、406 条入站音轨**，完整目录汇总于[全书导读音频总览](chapters/00_overview.md#audio-assets)。

---

## 四层知识架构与阅读入口

为避免数学推导、习题答案、易变硬件料号把初学者拦在门外，全书采用**四层分离架构**，并与三卷便携 PDF 一一对应：

| 知识层级 | 目录入口 | 承载内容 | 阅读建议 |
|---|---|---|---|
| **Layer 1 · 核心教材主干** | [`chapters/`](chapters/00_overview.md) | 导读、入门前哨、按需数学热身（第 0 章）、第 1～15 章正文（含第 11 章九大工业终端五件套方案）与附录 A/B/C（含附录 B 66 项公开数据集与基准百科；对应卷一与卷二） | 零基础从[入门前哨](chapters/00a_quickstart.md)直入[第 1 章](chapters/01_problem-definition.md)，[第 11 章](chapters/11_selection-guide.md)作压轴总选型 |
| **Layer 2 · 进阶深度与数学急救** | [`deep-dives/README.md`](deep-dives/README.md) | 18 张按章反查数学急救卡（`math-toolbox.md`）与 AEC、DOA/波束、去混响/分离/追踪三份长推导专题手册 | 首遍阅读可跳过；正文遇到完整证明或高阶变体时按链接直查 |
| **Layer 3 · 独立题解卷与微玩具** | [`solutions/README.md`](solutions/README.md) · [`micro_toys/README.md`](micro_toys/README.md) | 全部 360 道标准习题独立解答（36 份双语分章题解使用独立 `\tag{S{c}-k}` 命名空间，卷三）、[听感排错速查卡](solutions/cheatsheets/symptom_troubleshooting.md)与 18 个纯 NumPy 微玩具（含 8 个真实物理 WAV） | 正文仅留题干与折叠思路提示，先独立推导或跑微玩具再核对题解 |
| **Layer 4 · 活体生态年鉴** | [`ecosystem/README.md`](ecosystem/README.md) | 季度滚动更新的挑战赛历、芯片料号、终端 BOM、2026 标准版次与 129 个开源参考仓维护契约（不入印刷卷） | 调研最新赛历、硬件选型与开源库版本时按需查阅 |

全书 **3 条定制学习路径**（周末直觉速通约 6 小时 / 核心算法工程师约 4 周 / 前沿研究与全书通读）、21 篇文档总表与 304 张插图地图统一维护在[全书导读（`chapters/00_overview.md`）](chapters/00_overview.md)，避免多处路线表口径分叉。

---

## 扩展资源与维护指引

- **教学代码、微玩具与音频索引**：[`micro_toys/README.md`](micro_toys/README.md) · [`codes/chapters/README.md`](codes/chapters/README.md) · [`codes/chapters/ch00/COVERAGE.md`](codes/chapters/ch00/COVERAGE.md)
- **开源实现研究、前沿年鉴与许可署名**：[`deep-dives/README.md`](deep-dives/README.md) · [`solutions/README.md`](solutions/README.md) · [`ecosystem/README.md`](ecosystem/README.md) · [`codes/chapters/ch00/research/README.md`](codes/chapters/ch00/research/README.md) · [`codes/chapters/ch00/THIRD_PARTY.md`](codes/chapters/ch00/THIRD_PARTY.md)
- **维护者构建链、门禁与英文版**：站点/PDF 编译与校验手册见 [`scripts/README.md`](scripts/README.md)，协作规范见 [`AGENTS.md`](AGENTS.md)，完整英文版入口见 [`README_EN.md`](README_EN.md) 与 [`chapters_en/00_overview.md`](chapters_en/00_overview.md)。

本仓库原创软件代码与脚本采用 [MIT 许可证](LICENSE)，原创教材正文、进阶手册、题解与原创教学插图（`fig01`～`fig292`）采用 [CC BY-NC-SA 4.0 许可证](LICENSE-DOCS)；引用的第三方源码片段、12 组 CC BY 4.0 原论文官方原图（`fig293`～`fig304`，见 `scripts/PAPER_FIGURES.lock.json` 与 `THIRD_PARTY.md`）与公开声学数据集均保留各自原始许可条款。
