# Scripts：插图生成、课程站点与便携三卷/合订本 PDF 构建工具链

🌐 **简体中文** ｜ [English](README_EN.md)

**[← 返回项目主页](../README.md)** · **[全书导读目录](../chapters/00_overview.md)** · **[教学代码与音频索引](../codes/chapters/README.md)** · **[18 个教学微玩具](../micro_toys/README.md)** · **[便携三卷与合订本 PDF](../dist/microphone-array-tutorial.pdf)**

本目录集中存放全书 **304 张编号插图绘图器**（23 个制图入口，含原生双语教学图编排器 `make_pedagogy_figures.py`、原生双语直觉与机制图编排器 `make_v2_intuition_figures.py`、4 份全书工程流程图生成器 `v3_flowcharts_part1..4.py`、3 份原论文高清重绘器 `v3_paper_redraws_part1..3.py`、CC BY 4.0 原论文官方图抓取与双语装框器 `fetch_ccby_paper_figures.py` 及锁表 `PAPER_FIGURES.lock.json`、共享视觉库与 Gate A–E 视觉门禁 `plot_style.py`、双语房间图重绘器 `redraw_room_results.py` 与图 1～126 英文插图流水线 `make_figures_en.py`，另配双语房间图 `fig_room_results_{zh,en}.png` 共 305+305 张 PNG）、**中英文交互式课程站点与数据构建器（`build_site.py`、`build_site_en.py`、`build_site_data.py`、`serve_site.py`）**、**7 个离线真实音频浏览器交互声学实验室与 16 组零 Oracle 真实音频听诊室 v3 流水线（`labs/build_labs.py`、`fetch_real_audio_v3.py`、`fetch_paper_demo_audio.py`、`prepare_v3_real_samples.py`、`make_real_audio_clinic_v3.py`，并保留旧版 `fetch_real_audio_sources.py`、`make_real_audio_clinic.py`）**、**中英文标签化 A4 便携三卷精装与单册合订本 PDF 构建器（`build_pdf.py`、`build_pdf_en.py`）**，以及**全仓自动化质量门禁（`quality_check.py`、`quality_check_en.py`、`frontend_check.py`、`style_lint.py`、`run_portable_ci.py`）**。算法与工程教学代码位于 `codes/`，18 个纯 NumPy 入门与进阶微玩具位于根目录 `micro_toys/`；所有 Python 脚本均须从**仓库根目录**使用主 `.venv` 虚拟环境执行。

单章实验的真实实现按[第 0～15 章及第 16、17 章附录 A/B](../codes/chapters/README.md)分目录存放；共享目录 `codes/chapters/ch00/` 同时承载第 0 章数学基础数值核与 16 道练习、跨章练习、上游锁表与主音频总清单（旧 `codes.examples`、`codes.array_tutorial` 路径已移除）。音频生成器、房间仿真器与上游探针均绑定源路径与 SHA-256 摘要，修改源文件后须按各自清单规范重新生成并核验。运行耗时随 CPU、操作系统、Python/依赖版本与负载变化，记录耗时时应附运行环境与统计口径。

<a id="audio-regeneration"></a>

## 课程入口

从 [GitHub Pages 课程首页](https://nanless.github.io/microphone-array-tutorial/)可查看交互式波前示意、试听 15 麦 LOCATA 房间实录（单麦、延时相加与 MVDR 加后滤波对照），并按基础、算法、工程实践与前沿专题选课。[工业实践入口](https://nanless.github.io/microphone-array-tutorial/site/#course-engineering)直达链路拓扑、延迟/算力预算与验收章节。

推送站点或媒体更新到 `main` 后，[Pages 发布工作流](../.github/workflows/pages.yml)会在同一检出目录内运行 `run_portable_ci.py` 与导出核验，通过后再上传 `site/`、`site_en/`、插图、试听音频、内置离线 MathJax 3.2.2 与中英文 PDF。本地开发推荐用零依赖静态服务器启动预览（支持音频拖动所需的 HTTP `206 Partial Content` 与 Web Audio 同步 A/B 对比），也可直接打开 [`site/index.html`](../site/index.html) 或 [`site_en/index.html`](../site_en/index.html)，或从[最新版 Release](https://github.com/nanless/microphone-array-tutorial/releases/latest)下载离线网页 ZIP（内置离线 MathJax 3.2.2，无需联网加载公式引擎）：

```bash
.venv/bin/python scripts/serve_site.py                # http://127.0.0.1:8000/ -> /site/
.venv/bin/python scripts/serve_site.py --lang en --open  # 自动打开英文站 /site_en/
```

中英单文件课程简介内嵌了课程示意图、样式和交互脚本，下载对应 HTML 后即可离线使用这些功能。LOCATA 房间实录音频和电平图由课程网站提供，打开单文件时需要联网加载。离线试听请在完整仓库中通过 `serve_site.py` 或直接打开 `site/index.html`、`site_en/index.html`，并保留与站点配套的媒体目录。

中英文课程首页模板分别位于 [`course_home/`](course_home/) 与 [`course_home_en/`](course_home_en/)，双语共用的样式与交互脚本全部统一存放于 [`course_home/shared/`](course_home/shared/)（`home.css`、`home.js`），由 `course_home/export_portable.py`、`course_home_en/export_portable.py` 及 `build_site.py` 直接读取。修改模板、样式、词典或交互后从仓库根目录运行：

```bash
.venv/bin/python scripts/course_home/export_portable.py
.venv/bin/python scripts/course_home/export_portable.py --check
.venv/bin/python scripts/course_home_en/export_portable.py
.venv/bin/python scripts/course_home_en/export_portable.py --check
.venv/bin/python scripts/build_site.py
.venv/bin/python scripts/build_site_en.py
```

[LOCATA 试听与电平图](../assets/readme/cases/locata/NOTICE.txt)由 `scripts.course_home.prepare_locata` 生成：备齐 6 个已核摘要的原始成员和 `ffmpeg` 后，用 `.venv/bin/python -m scripts.course_home.prepare_locata /path/to/extracted --check` 只读重放（重生时先省略 `--check`，再核验并建站）。只改课程首页样式或交互不影响合订本 PDF；若修改了共享的 `build_site.py`，应同步按下方顺序重建 PDF。

<a id="site-and-pdf-build"></a>

## 完整重生成顺序

修改编号标题后，从仓库根目录运行 `.venv/bin/python scripts/chapter_anchors.py --write`，用 `--check` 可只读检查。GitHub 用 Markdown 里的显式锚点定位同页及跨章链接；自建站和合订本把目标挂在对应标题上。英文段落审校按可见词数计算，单个公式或代码段计一个阅读单位。超过 100 个阅读单位的段落，或超过 75 个单位的单句段落，会列入人工复核。

已有发布资产可直接核验和构建。若需从源码全量重生成，先运行主清单与 29 套独立数学合成音频生成器，再通过 23 个制图入口绘制 304 张编号图（含 87 张数值/实验图、39 张概念图、54 张教学直觉图、40 张 2.0 直觉图、42 张工程流程图、30 张原论文架构重绘图与 12 张 CC BY 4.0 原论文官方原图）并导出双语房间图 `fig_room_results_{zh,en}.png`、打包 6 个专题交互实验室（连同 4 麦入门 `array-lab.html` 共 7 个离线真实音频实验室），随后构建双语站点（每语种 64 个静态 HTML，建站过程会自动调用 `build_site_data.py` 生成检索、术语、音频与 320 键 `i18n` SSOT 词典包）与便携三卷精装/单册合订本 PDF，最后运行全套质量门禁。（第 30 套附录 B 房间仿真、DEMAND 真实录音、16 组零 Oracle 听诊室 v3、离线真实样本包与旧版 12 组听诊室采用下文独立隔离流程，避免覆盖已验房间资产或在离线环境下触发外部下载。）

```bash
.venv/bin/python -m codes.chapters.ch00.examples.generate_audio_samples  # 主 27 组，109 WAV
.venv/bin/python -m codes.chapters.ch01.examples.generate_binaural_cues  # 5 WAV：binaural_audio
.venv/bin/python -m codes.chapters.ch01.examples.generate_spectral_cues  # 4 WAV：spectral_audio
.venv/bin/python -m codes.chapters.ch02.examples.generate_stft_convolution  # 3 WAV：stft_audio
.venv/bin/python -m codes.chapters.ch02.examples.generate_sweep_audio  # 4 WAV：sweep_audio
.venv/bin/python -m codes.chapters.ch03.examples.generate_geometry_audio  # 3 WAV：geometry_audio
.venv/bin/python -m codes.chapters.ch03.examples.generate_baseline_audio  # 6 WAV：baseline_audio
.venv/bin/python -m codes.chapters.ch04.examples.generate_reflection_audio  # 4 WAV：reflection_audio
.venv/bin/python -m codes.chapters.ch04.examples.generate_focus_audio  # 4 WAV：focus_audio
.venv/bin/python -m codes.chapters.ch05.examples.generate_derivative_audio  # 4 WAV：derivative_audio
.venv/bin/python -m codes.chapters.ch05.examples.generate_phase_audio  # 3 WAV：phase_audio
.venv/bin/python -m codes.chapters.ch05.examples.binaural_beamforming_demo --write  # 4 WAV：binaural_beamforming_audio
.venv/bin/python -m codes.chapters.ch06.examples.generate_apa_audio  # 6 WAV：apa_audio
.venv/bin/python -m codes.chapters.ch06.examples.generate_reference_audio  # 6 WAV：reference_audio
.venv/bin/python -m codes.chapters.ch07.examples.generate_delay_audio  # 6 WAV：delay_audio
.venv/bin/python -m codes.chapters.ch07.examples.mint_teaching_demo  # 6 WAV：mint_audio
.venv/bin/python -m codes.chapters.ch08.examples.mask_representation_demo  # 6 WAV：mask_audio
.venv/bin/python -m codes.chapters.ch08.examples.generate_css_audio  # 4 WAV：css_audio
.venv/bin/python -m codes.chapters.ch08.examples.gss_teaching_demo  # 5 WAV：gss_audio
.venv/bin/python -m codes.chapters.ch09.examples.moving_source_audio  # 3 WAV：moving_audio
.venv/bin/python -m codes.chapters.ch09.examples.chapter09_tracking_audio  # 2 WAV：tracking_audio
.venv/bin/python -m codes.chapters.ch10.examples.generate_noise_mismatch  # 6 WAV：noise_audio
.venv/bin/python -m codes.chapters.ch10.examples.generate_channel_audio  # 6 WAV：channel_audio
.venv/bin/python -m codes.chapters.ch11.examples.generate_selection_audio  # 8 WAV：scenario_audio
.venv/bin/python -m codes.chapters.ch12.examples.generate_imaging_audio  # 5 WAV：imaging_audio
.venv/bin/python -m codes.chapters.ch13.examples.generate_distributed_audio  # 17 WAV：distributed_audio
.venv/bin/python -m codes.chapters.ch14.examples.generate_wearable_audio  # 6 WAV：wearable_audio
.venv/bin/python -m codes.chapters.ch15.examples.generate_tse_audio  # 6 WAV：tse_audio
.venv/bin/python -m codes.chapters.appendix_a.examples.generate_weighted_audio  # 5 WAV：weighted_audio
.venv/bin/python -m codes.chapters.appendix_b.examples.generate_response_audio  # 5 WAV：response_audio
.venv/bin/python scripts/make_figures.py  # 图 1～24、28～31、35～67、75
.venv/bin/python scripts/make_aec_figures.py  # 图 25～27、32～34
.venv/bin/python scripts/make_beamforming_figures.py  # 图 68
.venv/bin/python scripts/make_reference_figures.py  # 图 69
.venv/bin/python scripts/make_delay_figures.py  # 图 70
.venv/bin/python scripts/make_css_figures.py  # 图 71
.venv/bin/python scripts/make_tracking_figures.py  # 图 72
.venv/bin/python scripts/make_channel_figures.py  # 图 73
.venv/bin/python scripts/make_selection_figures.py  # 图 74
.venv/bin/python scripts/make_wearable_figures.py  # 图 76～79
.venv/bin/python scripts/make_tse_figures.py  # 图 80～83
.venv/bin/python scripts/make_math_figures.py  # 图 84～87
.venv/bin/python scripts/make_concept_figures.py  # 图 88～126（委托 concept_figures_part1/2/3.py）
.venv/bin/python scripts/make_pedagogy_figures.py --lang both  # 图 127～180（原生双语，委托 pedagogy_figures_part1..4.py）
.venv/bin/python scripts/make_v2_intuition_figures.py --lang both  # 图 181～220（2.0 原生双语，委托 v2_intuition_figures_part1..2.py）
.venv/bin/python scripts/v3_flowcharts_part1.py --lang both  # 图 221～231（全书工程流程图第 1 部分，原生双语）
.venv/bin/python scripts/v3_flowcharts_part2.py --lang both  # 图 232～242（全书工程流程图第 2 部分，原生双语）
.venv/bin/python scripts/v3_flowcharts_part3.py --lang both  # 图 243～253（全书工程流程图第 3 部分，原生双语）
.venv/bin/python scripts/v3_flowcharts_part4.py --lang both  # 图 254～262（全书工程流程图第 4 部分，原生双语）
.venv/bin/python scripts/v3_paper_redraws_part1.py --lang both  # 图 263～272（A3 原论文高清重绘第 1 部分，原生双语）
.venv/bin/python scripts/v3_paper_redraws_part2.py --lang both  # 图 273～282（A3 原论文高清重绘第 2 部分，原生双语）
.venv/bin/python scripts/v3_paper_redraws_part3.py --lang both  # 图 283～292（A3 原论文高清重绘第 3 部分，原生双语）
.venv/bin/python scripts/fetch_ccby_paper_figures.py --check  # 图 293～304（A1 CC BY 4.0 原论文官方原图只读校验；省略 --check 联网重拉）
.venv/bin/python scripts/redraw_room_results.py --export-bilingual  # 双语房间图 fig_room_results_{zh,en}.png
.venv/bin/python scripts/labs/build_labs.py  # 打包 6 个专题交互实验室 HTML（含 separation-lab.html）到 assets/readme/lab/
.venv/bin/python scripts/build_site.py  # 中文静态站 site/（64 HTML + site/assets/ 交互数据）
.venv/bin/python scripts/build_pdf.py --volumes --build-date 2026-10-05  # 中文便携三卷精装（vol1/vol2/vol3）
.venv/bin/python scripts/build_pdf.py --build-date 2026-10-05  # 中文单册合订本
.venv/bin/python scripts/make_figures_en.py  # 图 1～126 英文插图 figures_en/（与原生双语图 127～304 共 304 张编号图）
.venv/bin/python scripts/build_site_en.py  # 英文静态站 site_en/（64 HTML + site_en/assets/ 交互数据）
.venv/bin/python scripts/build_pdf_en.py --volumes --build-date 2026-10-05  # 英文便携三卷精装（vol1/vol2/vol3）
.venv/bin/python scripts/build_pdf_en.py --build-date 2026-10-05  # 英文单册合订本
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/language_bars.py --check
.venv/bin/python scripts/quality_check.py
.venv/bin/python scripts/quality_check_en.py
.venv/bin/python scripts/frontend_check.py --ci --require-all  # 5 项前端、320 键词典与 HTTP 206 质量门禁
.venv/bin/python scripts/labs/build_labs.py --check
.venv/bin/python scripts/prepare_v3_real_samples.py --check
.venv/bin/python scripts/make_real_audio_clinic_v3.py --check
.venv/bin/python scripts/make_real_audio_clinic.py --check
.venv/bin/python scripts/style_lint.py --strict  # 正文教学文风与默认 4 项严格审计（中文）
.venv/bin/python scripts/style_lint.py --en --strict  # 正文教学文风与默认 4 项严格审计（英文）
```

上述 `--build-date` 为显式封面日期示例，正式发布可按出版日指定或使用 `SOURCE_DATE_EPOCH`（跨环境字体与 Chrome 版本差异仍可能影响 PDF 字节）；Windows 平台将 `.venv/bin/python` 换为 `.\.venv\Scripts\python.exe`。使用 `--pdf-only` 时，构建器按现有合订 HTML 中的日期重建内存规范全文并逐字节校验后再打印；PDF 写入 `/SourceDigest`、`/HTMLInputSHA256` 与 `/BuildDate`，跨日 CI 均按 PDF 自身日期复算，构建期间若检测到源变化会立即终止发布。

全部 32 套教学音频清单（主清单 + 30 套独立合成 + DEMAND 实录）的样本数与边界见[代码音频目录](../codes/chapters/README.md#audio-inventory)；**16 组 66 轨零 Oracle 真实音频听诊室 v3** 位于 `assets/real_audio_clinic_v3/`（13.02 MiB），7 个实验室与 18 个微玩具的离线真实多通道 WAV 包分别位于 `assets/readme/lab/real_audio/`（27 WAV / 23 条目 / 8.33 MiB）与 `micro_toys/real_samples/`（8 WAV / 1.81 MiB），旧版 12 组 53 段真实音频听诊室保留于 `assets/real_audio_clinic/`。普通生成器均支持只读 `--check`；房间、真实数据、离线真实样本包与双代听诊室的只读核验使用：

```bash
.venv/bin/python -m codes.chapters.appendix_b.examples.check_room_assets
.venv/bin/python -m codes.chapters.ch02.examples.prepare_real_recordings --check
.venv/bin/python scripts/prepare_v3_real_samples.py --check
.venv/bin/python scripts/make_real_audio_clinic_v3.py --check
.venv/bin/python scripts/make_real_audio_clinic.py --check
```

若需从开放许可上游重拉 12 类 39 项真实物理多麦数据集与 13 组 67 条旗舰论文官方 Demo（落盘于仓库外缓存 `/tmp/masp_real_audio_cache_v3/{datasets,paper_demos}/`），并重建实验室/微玩具离线真实样本包及 16 组零 Oracle 听诊室 v3，按顺序执行：

```bash
.venv/bin/python scripts/fetch_real_audio_v3.py               # Range 拉取 12 类 39 项真实物理数据集到外部缓存
.venv/bin/python scripts/fetch_real_audio_v3.py --check       # 只读核验 39 项真实物理数据集缓存与反纯音断言
.venv/bin/python scripts/fetch_paper_demo_audio.py            # 拉取 13 组 67 条旗舰论文官方 Demo 配对音轨
.venv/bin/python scripts/fetch_paper_demo_audio.py --check    # 只读核验 67 条官方 Demo 缓存、SHA-256 与音频完整性
.venv/bin/python scripts/prepare_v3_real_samples.py           # 打包 lab/real_audio/ (27 WAV) 与 micro_toys/real_samples/ (8 WAV)
.venv/bin/python scripts/prepare_v3_real_samples.py --check   # 只读核验双离线包 SHA-256、体积预算与反纯音门禁
.venv/bin/python scripts/make_real_audio_clinic_v3.py         # 构建 16 组 66 WAV + 66 WebP 零 Oracle 听诊室 v3
.venv/bin/python scripts/make_real_audio_clinic_v3.py --check # AST 反作弊 + 反纯音 + 溯源与许可全量只读门禁
```

若需单独重建向后兼容的旧版 `assets/real_audio_clinic/`（12 组 53 段），先运行 `fetch_real_audio_sources.py` 将 20 个原始文件下载到仓库外缓存目录（默认 `/tmp/masp_real_audio_cache`；其中 17 项直接用于当前 12 组 53 段听诊音频，其余 3 项 `hrir_060`、`hrir_330`、`rir_medium_8ch` 为同批次缓存预留），再运行 `make_real_audio_clinic.py`：

```bash
.venv/bin/python scripts/fetch_real_audio_sources.py          # 拉取 20 个开放许可原始文件到外部缓存
.venv/bin/python scripts/fetch_real_audio_sources.py --check  # 只读核验外部缓存与摘要
.venv/bin/python scripts/make_real_audio_clinic.py            # 生成 12 组 53 段 WAV + WebP 波形语谱图
```

### 23 个制图脚本入口与 304 张编号图完整映射表

全书 304 张编号图由以下 23 个制图入口生成（覆盖 `fig01`～`fig87` 数值/实验图、`fig88`～`fig126` 概念图、`fig127`～`fig180` 教学直觉图、`fig181`～`fig220` 2.0 直觉图、`fig221`～`fig262` 42 张全书工程流程图、`fig263`～`fig292` 30 张 A3 类原论文高清重绘图与 `fig293`～`fig304` 12 张 A1 类 CC BY 4.0 原论文官方原图；共享 `plot_style.py` 暖纸背景、六色语义色盘与 Gate A–E 渲染级视觉门禁、固定随机种子并内嵌 `SourceScript` / `SourceScriptDigest` / `GeneratorInputs` 溯源元数据；另由 `redraw_room_results.py --export-bilingual` 从封存 `RESULTS.json` 导出双语房间图 `fig_room_results_{zh,en}.png`，中英各 305 张 PNG；其中 35 张图同步写出 `codes/chapters/**/reports/figure*.json` 数值核验报告）：

| 制图脚本 | 负责图号（张数） | 对应章节 | 依赖前置音频资产 | 输出 PNG 与数值报告 |
|---|---|---|---|---|
| `make_figures.py` | 图 1～24、28～31、35～67、75（62 张） | 导读、第 1～13 章、附录 A/B | 主 109 WAV 及 `stft`、`apa`、`mint`、`mask`、`tracking`、`noise`、`scenario`、`imaging`、`distributed`、`weighted`、`response` 清单 | `figures/fig01`～`fig24_*.png`、`fig28`～`fig31_*.png`、`fig35`～`fig67_*.png`、`fig75_imaging_objectives.png`；同步输出图 13、20、21、45、56、57、59～67、75 共 16 份 JSON 报告 |
| `make_aec_figures.py` | 图 25～27、32～34（6 张） | 第 6 章（回声消除） | 无外部 WAV（脚本内固定种子合成） | `figures/fig25`～`fig27_*.png`、`fig32`～`fig34_*.png` |
| `make_beamforming_figures.py` | 图 68（1 张） | 第 5 章（波束形成） | `ch05/phase_audio/`（3 WAV） | `figures/fig68_phase_reference.png`、`ch05/reports/figure68_phase_reference.json` |
| `make_reference_figures.py` | 图 69（1 张） | 第 6 章（回声消除） | `ch06/reference_audio/`（6 WAV） | `figures/fig69_reference_timing.png`、`ch06/reports/figure69_reference_timing.json` |
| `make_delay_figures.py` | 图 70（1 张） | 第 7 章（去混响） | `ch07/delay_audio/`（6 WAV） | `figures/fig70_prediction_delays.png`、`ch07/reports/figure70_prediction_delays.json` |
| `make_css_figures.py` | 图 71（1 张） | 第 8 章（语音分离） | `ch08/css_audio/`（4 WAV） | `figures/fig71_css_polarity_gain.png`、`ch08/reports/figure71_css_polarity_gain.json` |
| `make_tracking_figures.py` | 图 72（1 张） | 第 9 章（声源追踪） | `ch09/tracking_audio/`（2 WAV） | `figures/fig72_tracking_lifecycle.png`、`ch09/reports/figure72_tracking_lifecycle.json` |
| `make_channel_figures.py` | 图 73（1 张） | 第 10 章（工程实践） | `ch10/channel_audio/`（6 WAV） | `figures/fig73_channel_failure.png`、`ch10/reports/figure73_channel_failure.json` |
| `make_selection_figures.py` | 图 74（1 张） | 第 11 章（方案选型） | 无外部 WAV（调用第 5/11 章解析求解器） | `figures/fig74_selection_evidence.png`、`ch11/reports/figure74_selection_evidence.json` |
| `make_wearable_figures.py` | 图 76～79（4 张） | 第 14 章（空间与可穿戴阵列） | `ch14/wearable_audio/`（6 WAV） | `figures/fig76`～`fig79_*.png`、`ch14/reports/figure76`～`figure79_*.json`（4 份） |
| `make_tse_figures.py` | 图 80～83（4 张） | 第 15 章（目标提取与多通道日志） | `ch15/tse_audio/`（6 WAV） | `figures/fig80`～`fig83_*.png`、`ch15/reports/figure80`～`figure83_*.json`（4 份） |
| `make_math_figures.py` | 图 84～87（4 张） | 第 0 章（数学与信号基础）、附录 C | 无外部 WAV（调用 `ch00/core/chapter00_math.py`） | `figures/fig84`～`fig87_*.png`、`ch00/reports/figure84`～`figure87_*.json`（4 份） |
| `make_concept_figures.py`（委托 `concept_figures_part1.py`、`concept_figures_part2.py`、`concept_figures_part3.py`） | 图 88～126（39 张） | 第 0～15 章、附录 C（概念、几何与难题可视化证明） | 无外部 WAV（纯几何/解析绘图，零导入 `make_figures.py`） | `figures/fig88`～`fig126_*.png`（PNG 内嵌四份脚本完整 `GeneratorInputs` 摘要） |
| `make_pedagogy_figures.py`（委托 `pedagogy_figures_part1.py`、`pedagogy_figures_part2.py`、`pedagogy_figures_part3.py`、`pedagogy_figures_part4.py`） | 图 127～180（54 张：part1 图 127～140，part2 图 141～154，part3 图 155～168，part4 图 169～180） | 入门前哨、第 0～15 章、附录 A～C（教学直觉、机制拆解与排错图） | 无外部 WAV（解析模型与纯 NumPy 仿真；支持 `--part`、`--only`、`--lang zh\|en\|both`、`--check`、`--list`、`--no-collision-check`、`--no-strict`） | `figures/fig127`～`fig180_*.png` 与 `figures_en/fig127`～`fig180_*.png`（原生双语 256 色索引 PNG，强制文本碰撞/越界自检与英文零 CJK/全角门禁） |
| `make_v2_intuition_figures.py`（委托 `v2_intuition_figures_part1.py`、`v2_intuition_figures_part2.py`） | 图 181～220（40 张：part1 图 181～200，part2 图 201～220） | 导读、入门前哨、第 1～15 章、附录 B（2.0 直觉、物理机制与故障反例图） | 无外部 WAV（解析模型与纯 NumPy 仿真；支持 `--part`、`--only`、`--lang zh\|en\|both`、`--check`、`--list`、`--no-strict`） | `figures/fig181`～`fig220_*.png` 与 `figures_en/fig181`～`fig220_*.png`（原生双语 256 色索引 PNG，强制通过 Gate A–E 视觉门禁与英文零 CJK/全角门禁） |
| `v3_flowcharts_part1.py` | 图 221～231（11 张） | 第 1～5 章（全书工程流程图第 1 部分：MEMS 电平、HRTF、ISM/ESS、WOLA/CTF、MDS 标定、产线三门、DOA/SELD 与 MVDR/GSC/神经波束） | 无外部 WAV（原生双语矢量绘图；支持 `--lang zh\|en\|both`、`--only`、`--check`） | `figures/fig221`～`fig231_*.png` 与 `figures_en/fig221`～`fig231_*.png`（200 DPI、256 色索引 PNG，嵌入 `GeneratorInputs` 并强制通过 Gate A–E 与英文零 CJK 门禁） |
| `v3_flowcharts_part2.py` | 图 232～242（11 张） | 第 6～9 章（全书工程流程图第 2 部分：PBFDAF/PBFDKF、AEC3 状态机、神经 AEC、WPE/WPD、扩散/Stream.FM、AuxIVA/GSS/CSS 与多目标追踪/ODAS） | 无外部 WAV（原生双语矢量绘图；支持 `--lang zh\|en\|both`、`--only`、`--check`） | `figures/fig232`～`fig242_*.png` 与 `figures_en/fig232`～`fig242_*.png`（200 DPI、256 色索引 PNG，嵌入 `GeneratorInputs` 并通过 Gate A–E 与英文零 CJK 门禁） |
| `v3_flowcharts_part3.py` | 图 243～253（11 张） | 第 10～11 章（全书工程流程图第 3 部分：DMA/SPSC/SRO、ONNX W8A16、坏麦自愈、九大工业终端五件套架构与六道门总决策树） | 无外部 WAV（原生双语矢量绘图；支持 `--lang zh\|en\|both`、`--only`、`--check`） | `figures/fig243`～`fig253_*.png` 与 `figures_en/fig243`～`fig253_*.png`（200 DPI、256 色索引 PNG，嵌入 `GeneratorInputs` 并通过 Gate A–E 与英文零 CJK 门禁） |
| `v3_flowcharts_part4.py` | 图 254～262（9 张） | 第 12～15 章、附录 B（全书工程流程图第 4 部分：声学成像/ROSI、超声 SSB、DWACD/TI-DANSE/自组织手机、IVAS/MASA/ANC、四模态 TSE、日志/SE-DiCoW 与动态多通道训练仿真） | 无外部 WAV（原生双语矢量绘图；支持 `--lang zh\|en\|both`、`--only`、`--check`） | `figures/fig254`～`fig262_*.png` 与 `figures_en/fig254`～`fig262_*.png`（200 DPI、256 色索引 PNG，嵌入 `GeneratorInputs` 并通过 Gate A–E 与英文零 CJK 门禁） |
| `v3_paper_redraws_part1.py` | 图 263～272（10 张） | 第 1～5 章（A3 类原论文高清独立重绘第 1 部分：Kuhn/Woodworth ITD、ESS/CTF、刚性球/超嵌套阵、SELDnet/CST-Former/IPDnet2、FaSNet-TAC/FT-JNF/SpatialNet/RealMAN） | 无外部 WAV（纯 Matplotlib/NumPy 独立重绘；支持 `--lang zh\|en\|both`、`--only`、`--check`） | `figures/fig263`～`fig272_*.png` 与 `figures_en/fig263`～`fig272_*.png`（200 DPI、256 色索引 PNG，嵌入 `GeneratorInputs` 并通过 Gate A–E 与英文零 CJK 门禁） |
| `v3_paper_redraws_part2.py` | 图 273～282（10 张） | 第 6～9 章（A3 类原论文高清独立重绘第 2 部分：NKF-AEC/Meta-AF、DeepVQE、EchoFree、SGMSE+/StoRM、SB-VE/Stream.FM、Conv-TasNet/MossFormer2、TF-Locoformer/TIGER、ArrayDPS、icoDOA/Attn-DPF、ROAM-ASD/RoboHEARD） | 无外部 WAV（纯 Matplotlib/NumPy 独立重绘；支持 `--lang zh\|en\|both`、`--only`、`--check`、`--list`） | `figures/fig273`～`fig282_*.png` 与 `figures_en/fig273`～`fig282_*.png`（200 DPI、256 色索引 PNG，嵌入 `GeneratorInputs` 并通过 Gate A–E 与英文零 CJK 门禁） |
| `v3_paper_redraws_part3.py` | 图 283～292（10 张） | 第 10 章、第 12～15 章（A3 类原论文高清独立重绘第 3 部分：GTCRN/FastEnhancer、URGENT 2025 帕累托、DAMAS/FISTA-Net/SAID、VarArray/FlexIO、压缩 BSS、BSM-iMagLS/SPARO、EBEN/TRAMBA/VibOmni、Sound Bubbles/Falcon、DiariZen/Sortformer/DiCoW、全双工 Speech LLM） | 无外部 WAV（纯 Matplotlib/NumPy 独立重绘；支持 `--lang zh\|en\|both`、`--only`、`--check`、`--list`） | `figures/fig283`～`fig292_*.png` 与 `figures_en/fig283`～`fig292_*.png`（200 DPI、256 色索引 PNG，嵌入 `GeneratorInputs` 并通过 Gate A–E 与英文零 CJK 门禁） |
| `fetch_ccby_paper_figures.py`（配合锁表 `PAPER_FIGURES.lock.json`） | 图 293～304（12 组，覆盖 13 篇 arXiv 论文） | 第 3～11、12～15 章（A1 类 CC BY 4.0 原论文官方原图：LOCATA、SAID、MC TF-GridNet、Two-Stage TF-GridNet、DeFT-Mamba、AmbiDrop、Align-ULCNet、AEC 2023、DNS5、URGENT 2024、NOTSOFAR-1、pyannote/Sortformer） | 无外部 WAV（按需联网拉取官方 CC BY 4.0 arXiv 源码/PDF 至仓库外 `/tmp/masp_paper_src_cache_v3/`；`--check` 离线只读校验） | `figures/fig293`～`fig304_*.png`、`figures_en/fig293`～`fig304_*.png` 与锁表 `scripts/PAPER_FIGURES.lock.json`（保留上游 CC BY 4.0 许可与完整双语署名） |

另有两份共享绘图基础与专题重绘脚本位于本目录：

- `plot_style.py`：全书制图共享视觉规范与落盘模块，统一暖纸背景（`#FAF9F6`）、六色语义色盘、灰度安全线型/标记、标题前缀清理、标注框/步骤徽章、`save_book_figure`（原子 256 色索引 PNG 导出与 `PngInfo` 溯源元数据）以及 `check_figure_text_collisions` 承载的 **Gate A–E 渲染级视觉门禁**：**Gate A**（文本与色块边界溢出 `> 1.5 px`）、**Gate B**（非白底标注/图例与曲线、箭头、柱体、边框碰撞）、**Gate C**（轴区 `clip_on=True` 裁切 `> 2 px` 与图例-标题碰撞）、**Gate D**（字号层级与 A4 正文宽下限 $\ge 7.0\,\mathrm{pt}$ / 原始 $\ge 8.5\,\mathrm{pt}$）、**Gate E**（双语排版卫生：禁用裸 ASCII `->` 与多余双空格）。
- `redraw_room_results.py`：仅读取已封存的 `codes/chapters/appendix_b/room_audio/RESULTS.json` 重绘附录 B 房间仿真 2×2 教学图（不触碰 18 段封存 WAV，也不依赖 `pyroomacoustics`）；支持 `--export-bilingual` 只读输出双语成品图 `figures/fig_room_results_zh.png` 与 `figures_en/fig_room_results_en.png`（配合 `--check` 只读核验），常规调用输出至 `--output`（支持 `--lang zh|en`），仅显式传入 `--apply-sealed` 时才替换 `room_audio/ROOM_RESULTS.png` 并仅更新 `RESULTS.json` 中的 `assets.figure.sha256`。

### 站点、合订本、交互实验室与辅助核验脚本说明

| 脚本或目录 | 作用 | 输出 |
|---|---|---|
| `../codes/chapters/ch00/examples/generate_audio_samples.py` | 生成 27 组、109 段主清单合成音频；`--check` 只读核验现有资产 | 各章 `audio/*.wav` 与 `ch00/audio/MANIFEST.json` |
| `../codes/chapters/appendix_b/examples/room_srp_exercise.py` | `--check` 核几何与 Sabine 输入；`--run` 用 `pyroomacoustics==0.10.0` 实算六位置 RIR、$T_{60}$、DRR 与 SRP-PHAT（拒绝覆盖已有目录） | `appendix_b/room_audio/` 的 18 WAV、清单、`ROOM_RESULTS.png` 与 `RESULTS.json` |
| `../codes/chapters/ch08/examples/gss_teaching_demo.py`、`../codes/chapters/ch09/examples/moving_source_audio.py` | 分别生成受控 GSS 教学链与自由场连续移动双麦音频（纯合成） | `ch08/gss_audio/`（5 WAV + `STATE.npz`）；`ch09/moving_audio/`（3 WAV + 清单） |
| `../codes/chapters/ch02/examples/prepare_real_recordings.py` | 默认及 `--check` 离线只读；`--prepare` 从本地缓存重建；`--download` 显式下载约 99 MB 归档并重建 | `ch02/real_audio/`（4 WAV、清单、CC BY-SA 3.0 署名与许可） |
| `fetch_real_audio_v3.py` | 纯标准库 HTTP Range（ZIP64 / 非固实 RAR 前缀流式提取 / Parquet Thrift+Snappy / tar.gz / WAV 前缀）真实物理数据集拉取与 `--check` 门禁，覆盖 **12 类 39 项**真实多麦/单麦资产（LOCATA Tasks 1–5、DEMAND OMEETING/TCAR/DKITCHEN、STARSS23 FOA、LibriWASN 3 部异步手机原始 SRO、RealMAN 4 通道、Vibravox 同步气/骨/耳道、AEC-Challenge 双讲/远端单讲、SADIE II HRIR、Denk Hearpiece SOFA/MAT、SLR28+AISHELL-3+LibriSpeech、Pyramic 48 通道+FAN-01、DREGON 8 通道四旋翼；支持 `--cache-dir`、`--check`），逐文件校验有限浮点、RMS 与反纯音频谱展宽 | 外部缓存 `/tmp/masp_real_audio_cache_v3/datasets/` 与摘要清单（不写入 Git 仓库） |
| `fetch_paper_demo_audio.py` | 旗舰学术论文官方 Demo 音频采集与 `--check` 门禁，覆盖 **13 组 67 条**配对真实输入/输出音轨（SpatialNet、NBSS/NBC2、NKF-AEC、Align-ULCNet、StoRM、SGMSE+、Stream.FM、ArrayDPS、Uni-ArrayDPS、FlowSep/AudioSep、EBEN、URGENT 2025、FT-JNF/McNet；支持 `--cache-dir`、`--check`、`--ffmpeg`、`--force`），输出原始音频、16 kHz PCM16 统一副本与含源 URL/SHA-256/许可的 `paper_demos_manifest.json` | 外部缓存 `/tmp/masp_real_audio_cache_v3/paper_demos/` 与 `paper_demos_manifest.json`（不写入 Git 仓库） |
| `prepare_v3_real_samples.py` | 从外部 v3 缓存筛选并打包两套零合成、反纯音、带 SHA-256 校验的 16 kHz PCM16 离线真实音频包（支持 `--cache-dir`、`--check`）：7 实验室共享包（≤10 MiB 预算，实测 8.33 MiB）与 18 微玩具共享包（≤3 MiB 预算，实测 1.81 MiB） | `assets/readme/lab/real_audio/`（27 WAV / 23 条目 + `MANIFEST.json` + `NOTICE.txt`）与 `micro_toys/real_samples/`（8 WAV + `MANIFEST.json` + `NOTICE.txt`） |
| `make_real_audio_clinic_v3.py` | **16 组 66 轨零 Oracle 真实音频听诊室 v3** 构建与多维门禁引擎（支持 `--check`、`--dry-run`、`--groups`、`--cache-dir`、`--out-dir`、`--refresh-manifest`）：内置 16 组构建器 AST 反作弊门禁（零 Oracle 标识符、零 `np.clip` 假削波、零手造伪骨导/纯音合成）、波形反纯音谱展宽断言、外部 URL/DOI 溯源与 T1/T2 许可审计，输出暖纸 `1200×510` 双栏波形语谱图 WebP 与共享导出增益 WAV | `assets/real_audio_clinic_v3/`（16 组 `G01`～`G15` 含 `G04-DOA`/`G04-BF`，66 段 16 kHz PCM16 WAV + 66 张 WebP + `MANIFEST.json` + `NOTICE.txt`，共 13.02 MiB） |
| `fetch_real_audio_sources.py` | 按精确 URL 与 HTTP Range 从 AISHELL-3（Apache-2.0）、LibriSpeech `test-clean`（CC-BY-4.0）、OpenSLR SLR28 `RIRS_NOISES`（Apache-2.0）与 SADIE II D2/KU100（Apache-2.0）抓取 20 个原始真实语音/RIR/噪声/HRIR 到外部缓存目录（供旧版 12 组听诊室使用；默认 `/tmp/masp_real_audio_cache`，支持 `--cache-dir`、`--check`） | 外部缓存目录原始文件与摘要清单（不写入 Git 仓库） |
| `make_real_audio_clinic.py` | 旧版兼容 12 组 53 段真实音频听诊室构建与核验流水线（`--check` 只读核验；`--refresh-manifest` 仅在校验全部 53 段 WAV SHA-256 不变且 53 张 WebP 存在后刷新清单），复用各章纯 NumPy 核心核 | `assets/real_audio_clinic/`（53 段 16 kHz / 16-bit WAV、53 张 `1200×510` WebP、`MANIFEST.json`、`NOTICE.txt` 与双份许可全文） |
| `labs/build_labs.py`、`labs/core/`、`labs/{doa,aec,wpe,separation,tracking,pipeline}_lab.js` | 将 `labs/core/{lab_dsp.js,lab_style.css,lab_ui.js}` 与 6 个专题实验脚本（`doa`、`aec`、`wpe`、`separation`、`tracking`、`pipeline`）打包为零外网依赖单文件双语 HTML；`lab_dsp.js` 内置零依赖 RIFF/WAV 多通道解析器（PCM 8/16/24/32 + float32/64 + `WAVE_FORMAT_EXTENSIBLE`）、Hann-sinc 重采样与 `loadRealMultiChannelWav`/`loadRealAudioBundle` 离线相对路径加载器（严格拒绝外部音频 URL 与合成条目）；`build_labs.py --check` 逐字节核验打包产物并执行离线真实 WAV 与零外链校验；与同目录 `array-lab.html`（配套 `export-lab.mjs`）共同组成全书 **7 个离线真实音频浏览器交互实验室** | `assets/readme/lab/{doa,aec,wpe,separation,tracking,pipeline}-lab.html`（共享 `assets/readme/lab/real_audio/` 27 WAV / 23 条目 / 8.33 MiB） |
| `build_site.py` | 构建中文静态站（**64 个 HTML**）：21 篇 Layer 1 主干教程（导读 + 入门前哨 + 第 0～15 章 + 附录 A～C）+ 8 个旧路径兼容页 + 7 篇研究页 + 5 篇 `deep-dives/`（Layer 2 数学急救卡与长推导手册）+ 20 篇 `solutions/`（Layer 3 导读、18 份分章题解与听感排错速查卡）+ 1 篇 `micro_toys/` + 2 篇 `ecosystem/`（Layer 4 生态年鉴），按独立清单核验并复制媒体（含 `real_audio_clinic_v3/` 与 `lab/real_audio/`），导出 `site/assets/` 运行时与交互索引，使用随仓内置离线 MathJax 3.2.2 渲染公式 | `site/` 64 个网页、媒体副本与 `site/assets/` |
| `build_site_en.py` | 构建英文静态站（**64 个英文 HTML**，结构与中文站严格对称）：从 `chapters_en/`、`research_en/`、`deep-dives_en/`、`solutions_en/`、`micro_toys/` 与 `ecosystem/` 生成 64 页，引用 `../figures_en/`、使用随仓内置离线 MathJax 3.2.2、导出 `site_en/assets/` 并复用 `../site/`、`../assets/real_audio_clinic_v3/` 与 `../assets/real_audio_clinic/` 音频 | `site_en/` 64 个英文网页与 `site_en/assets/` |
| `build_site_data.py` | 纯标准库站点交互数据生成器（由 `build_site*.py` 自动调用，也可单独运行；支持 `--dry-run`、`--check`、`--root`、`--out-zh`、`--out-en`），导出兼容 `http://` 与零 CORS `file://` 的 JSON 及 `.js` 双格式索引；每语产出 **2,899** 条检索条目（6 类实体：`sec` 1,139 / `eq` 474 / `aud` 441 / `ex` 360 / `term` 276 / `fig` 209）、180 条术语与 86 个符号（7 大分类、10 条 `N1–N10` 符号宪章规则）、**35 份清单 406 条音频**（32 套教程清单 283 段 + LOCATA 4 段 + 旧版听诊室 53 段 + v3 零 Oracle 听诊室 66 段）及源自 **320 键 `i18n` SSOT** 的每语 98 个顶层键（94 条扁平兜底 UI 键 + 4 个嵌套命名空间） | `site/assets/` 与 `site_en/assets/` 下的 `search_index_{zh,en}`、`glossary_{zh,en}`、`audio_index` 与 `i18n_{zh,en}.js`（双站共 14 份 JSON/`.js`） |
| `serve_site.py` | 零第三方依赖的本地多线程静态预览服务器，完整支持 RFC 9110 §14.2 HTTP `206 Partial Content`、`416 Range Not Satisfiable` 与路径穿越 `403` 防护；默认从仓库根目录监听 `127.0.0.1:8000` 并跳转 `/site/`（支持 `--lang en`、`--bind`、`--port`、`--root`、`--open`、`--allow-dir-listing`、`--quiet`） | 本地 HTTP 预览服务 |
| `site_assets/` | 静态站共享前端运行时源码：`style.css`（暖纸三栏样式）、`app.js`（`MaspSafe`/`MaspSite` 核心运行时与阅读轨道/折叠/Lightbox）、`search.js`（`Cmd+K` 全站检索：全部 + 6 类实体共 7 个过滤标签）、`glossary.js`（术语悬浮卡片与 `Alt+C` 防撞抽屉）、`audio_compare.js`（Web Audio 同步 A/B 对比台、波形语谱图与单活互斥） | 建站时复制到 `site/assets/` 与 `site_en/assets/` |
| `i18n/zh.json`、`i18n/en.json` | 中英文界面文案单一事实源（SSOT，涵盖 `courseHome`、`siteUi`、`conventions`、`labs` 4 大分区、**320 条叶子键**） | 供课程首页、静态站点与交互组件读取 |
| `course_home/index.html`、`course_home_en/index.html`、`course_home/shared/`、`course_home/prepare_locata.py`、`course_home/export_portable.py`、`course_home_en/export_portable.py` | 中英文课程首页模板位于 `course_home/index.html` 与 `course_home_en/index.html`，共享样式与交互脚本统一存放于 `course_home/shared/{home.css,home.js}`；`course_home/prepare_locata.py` 生成 LOCATA 试听与电平图；两份导出脚本生成单文件课程简介（内嵌示意图、样式与脚本，LOCATA 音频与电平图在线加载；`--check` 只读逐字节比对） | `assets/readme/course-intro{,-en}.html`、`assets/readme/course-cover{,-still}.svg`（及 `assets/readme/cases/locata/`） |
| `build_pdf.py` | 构建中文标签化 A4 便携三卷精装与单册合订本：`--volumes`（或 `--volume {1,2,3,all}`）按三卷精装分别编译卷一（基础与核心）、卷二（实时工程、前沿专题与九大工业终端选型）、卷三（附录 A～C 与 360 题独立题解/速查，18 份中文分章题解采用独立 `\tag{S{c}-k}` 命名空间零跨卷撞号，单卷硬上限 `< 25 MiB`）；默认编译单册合订本（21 篇，`< 50 MiB`）；均通过 Chrome 无头打印并写入保留结构树的三级书签（另支持 `--html-only`、`--pdf-only`、`--no-bookmarks`、`--min-pages`、`--build-date`、`--out-dir`） | `dist/combined*.html` 与 `dist/microphone-array-tutorial{,-vol1,-vol2,-vol3}.pdf` |
| `build_pdf_en.py` | 构建英文标签化 A4 便携三卷精装与单册合订本：合并 `chapters_en/`（及卷三 `solutions_en/` 18 份采用独立 `\tag{S{c}-k}` 命名空间的英文分章题解）与 `figures_en/` 304 张编号图 + 英文房间图，支持 `--volumes`、`--volume {1,2,3,all}`、`--out-dir` 及与中文构建器对称的选项，写入三级书签、`en-US` 元数据与无损对象流压缩（单卷 `< 25 MiB`，合订本 `< 50 MiB`） | `dist/combined*-en.html`、`dist/combined_en.html` 与 `dist/microphone-array-tutorial{,-vol1,-vol2,-vol3}-en.pdf` |
| `make_figures_en.py` | 无损英文插图流水线：基于 `figure_en_translations.json` 重绘前 13 个入口的 126 张英文图（图 1～126），`--scripts` 与全量运行样式一致并检查零残留中文/全角字符；与原生双语图 127～304（`make_pedagogy_figures.py`、`make_v2_intuition_figures.py`、`v3_flowcharts_part1..4.py`、`v3_paper_redraws_part1..3.py`、`fetch_ccby_paper_figures.py`）共同构成全部 **304 张英文编号图**（另由 `redraw_room_results.py --export-bilingual` 生成 `fig_room_results_en.png`） | `figures_en/fig01`～`fig126_*.png`（126 张英文插图） |
| `plot_style.py`、`redraw_room_results.py` | 共享暖纸学术制图基础库（色盘、原子 256 色索引 PNG 与 Gate A–E 渲染级视觉门禁），以及仅读 `RESULTS.json` 重绘/导出双语房间图 `fig_room_results_{zh,en}.png` 的隔离工具 | 供制图脚本导入；`redraw_room_results.py --export-bilingual` 导出双语房间图 |
| `chapter_anchors.py` | 为编号标题同步显式 Markdown 锚点（`--write` 写入、`--check` 只读核验） | 正文标题锚点 |
| `build_markdown_helpers.py` | 共享 Markdown 数学与代码边界处理器，保护代码、HTML 与转义美元符并剔除顶栏 `🌐` 行 | 供构建器导入，无独立产物 |
| `publication_dependencies_en.py`、`pdf_input_identity.py` | 英文发布显式依赖策略，以及两语 PDF 共用的构建日期、源摘要与规范 HTML 字节校验 | 供构建器与门禁导入 |
| `figure_report_contracts.py`、`portable_figure_report_checks.py` | 固定 35 组图表报告身份，核报告字节与双语 PNG 绑定，并独立校验公式、PCM 整型与事件统计 | 只读错误清单 |
| `code_layout.py`、`heading_aliases.py`、`chapter_identity.py` | 主音频分章布局、语义节锚兼容别名（`legacy_sequential_anchors.json`）及稳定 PDF 主题身份（`chapter_numbering.json`） | 路径查询与兼容锚点 |
| `../codes/chapters/ch00/io_contracts.py` | 路径父链、精确成员、严格 JSON 与原子写盘公共原语 | 摘要绑定到各清单与报告 |
| `pdf_math.js`、`inline_layout.js` | 合订本/分卷公式 MathML→SRE 语义校验与双端共享的轻量行内排版保护脚本 | 嵌入 HTML 并计入源摘要 |
| `quality_check.py` | 中文与核心发布门禁：独立核对 21 篇教程、304 张编号图（图 1～304）+ 双语房间图、公式 `\tag`、语义链接、PNG 摘要与 `GeneratorInputs`、64 页静态站导航与 909 项三级 PDF 书签 | 通过/失败与复核提示 |
| `quality_check_en.py` | 英文版与双许可门禁：核验 `LICENSE`/`LICENSE-DOCS`、74 份双语顶栏（37 对）、中英标题与 `\tag` 一致性、304 张英文编号图 + 英文房间图、64 页 `site_en/` 与便携三卷（`< 25 MiB`/卷）及合订本（`< 50 MiB`）PDF 门禁 | 英文与双许可门禁报告 |
| `frontend_check.py` | 5 项前端与本地服务质量门禁（`--ci` 默认运行，支持 `--require-all`、`--browser`、`--json`）：核验 `i18n/{zh,en}.json` 320 键对称与英文零 CJK、`node --check` 全部前端与 6 个专题实验室 JS 语法、`site_assets/*.js` 离线与无裸 `onclick=` 卫生、`site{,_en}/assets/` 索引对称，以及拉起 `serve_site.py` 临时端口验证 HTTP `206`/`416`/`403`（加 `--browser` 可选运行 Playwright 零 JS 报错冒烟） | 分项 PASS/FAIL/SKIP 报告 |
| `style_lint.py` | 正文教学文风与管道泄漏只读审计：硬阻断 40 位 SHA、`#sec-u-` 哈希链、裸 Python 矩阵、内部研究编号、`PCG64`/`STATE.npz`/`test_codes_` 与机翻词，软提醒超长段、嵌套括号与跳步词；**默认自动开启 4 项严格审计**（`--layer1-audit` 防 Layer 2/3 文件名泄漏、`--symbol-audit` 核查 `N1–N10` 符号宪章与禁硬编码 PDF 页数、`--link-audit` 核查跨层深链锚点、`--citation-audit` 英文态默认开启外部引用只读审计），提供对应 `--no-layer1-audit`、`--no-symbol-audit`、`--no-link-audit`、`--no-citation-audit` 及一键 `--no-strict-audits` 排障开关；加 `--strict` 在任一软提醒或审计违规非零时返回非零退出码（另支持 `--verbose`、`--en`、`--figures-audit`、`--max-no-fig-gap N`） | 终端逐章检查清单 |
| `language_bars.py` | 同步全部 74 份中英配对文档（37 对）顶部 `🌐` 切换行（`--check` 只读漂移核验） | 74 份配对文档顶栏 |
| `run_portable_ci.py` | 跨平台 CI 入口：运行双语发布门禁、32 套音频成员摘要、35 份图表数值检查、360 题索引、基线与按环境筛选的单元测试 | 分层门禁与筛选测试结果 |

便携测试选择规则集中在 `run_portable_ci.py::test_selection_reasons`（由 [`test_review_portable_ci.py`](../tests/test_review_portable_ci.py) 核验）：缺少 `_downloads/` 时跳过上游缓存测试；非原始生成宿主（`Darwin`、`arm64`、`macOS-27.*`、Python `3.13.12`）时跳过宿主全量回放测试；非 Apple Silicon macOS 时另跳过浮点宿主敏感模块，同时始终纳入 `test_review_portable_ci`、`test_review_r4_portable_reports` 与 `test_review_r4_publication_en` 三个便携复核模块。`--simulate-portable` 会先更新合订 HTML 再运行筛选门禁，并非只读开关。[CI](../.github/workflows/ci.yml) 涵盖 `ubuntu-latest`、`macos-15`、`windows-latest`，[Pages](../.github/workflows/pages.yml) 的 `build` 作业核验并打包同一份检出，成功后由 `deploy` 作业部署该产物；两个作业均在 `ubuntu-latest` 上运行；35 份报告在便携环境下核验来源、JSON 字段、PNG 绑定与独立数值关系，而完整波形零 ULP 重放仍在原生成主机 `--check` 执行。

## 发布与验收说明

- **书签与命名目标**：合订本 PDF 顶层涵盖导读、入门前哨、16 章正文（第 0～15 章）与 3 篇附录（附录 A～C，共 21 篇），二级对应各章小节，三级纳入各章及附录的 `h4` 标题。所有书签与练习锚均指向由 HTML `id` 生成的精确 PDF 命名目标（含稳定旧别名），发布门禁逐项比对落页与页内坐标，避免同名目录项误跳。
- **离线 MathJax SVG 与公式无障碍标注**：合订本使用本地固定 MathJax 3.2.2 SVG 与 SRE 4.0.6 英文规则（[资源说明](vendor/mathjax-3.2.2/README.md)），为每个公式实例绑定 TeX 摘要、验证真实连接 SVG、生成非空结构说明并将结构节点从 `Figure` 提升为 `Formula`（未知宏、缺失公式、重复身份或无绘制均阻断发布）。本地 SRE 使用英文规则。中文公式里的自然语言标签在英文朗读说明中译出；未登记的汉字会阻断打印。共轭等符号的具体语义与整页朗读顺序仍需用辅助技术人工核查。
- **字号标定与防缩页门禁**：PDF 正文为 `16 px`、公式 `100%`（网页公式 `110%` 且宽公式独立横向滚动）。打印前先加载 `MathJax_Math-Regular.woff` 标定 `ex`（`0.442em`）并禁用合成粗斜体；打印后核查正文变换矩阵（CSS 像素到 PDF 点正常比例 `0.75`，低于 `0.74` 阻断发布以捕获宽表/宽式引发的整书缩小），竖图高度上限 `225 mm`。
- **PDF 可访问性边界**：Chrome 以 `--export-tagged-pdf` 导出结构树后，`pypdf` 完整克隆页面并补齐书签、`LBody`、标准角色映射、链接说明、页内焦点顺序与 XMP。仅在 `fontTools` 严格证明为无轮廓水平推进空格（`CID 0003`、`U+0020`）时才加 `Layout` 标记；少字页检查（120 字符启发阈值）仅计入经核验的 `Formula` `ActualText`。结构标签不替代屏幕阅读器实测或正式 PDF/UA 认证。
- **独立结构基线与双端研究页链接**：`quality_check.py` 独立核对 **21 篇级、184 节级与 704 子节级书签（共 909 项）**、**图 1～304**（+ 双语房间图 `fig_room_results_{zh,en}.png`）、PNG 绘图脚本摘要与页内导航；`build_site*.py` 与 `build_pdf*.py` 先在临时路径通过全套检查再替换正式产物，捕获异常时自动回滚（`--html-only` 后须继续打 PDF 再发布）。便携三卷精装单卷硬上限 `< 25 MiB`（单册合订本 `< 50 MiB`），正文与说明文档不硬编码易变的 PDF 精确页数或体积。网站研究页位于 `site/research/index.html` 与 `site_en/research/index.html`，指向 `.py` 或非站点 `.md` 的链接统一解析为仓库原文件 URL，全部 7 篇研究页（1 篇导读 + 6 篇专题手册）及 Layer 2～4 页面均纳入静态站点构建与核验。
- **前端交互与本地 HTTP 206 验收**：站点交互功能（`Cmd+K` 全站检索、术语悬浮卡片与 `Alt+C` 防撞抽屉、Web Audio 同步 A/B 对比台、**7 个浏览器交互实验室**）由 `frontend_check.py --ci --require-all` 执行 5 项静态、320 键 `i18n` 对称与本地 HTTP `206`/`416`/`403` 门禁；人工浏览器验收推荐通过 `serve_site.py` 启动本地服务，确保 WAV 拖动定位与 Web Audio 解码路径与线上一致。
- **高频构建避坑提示**：修改 `figure_en_translations.json` 后须全量重跑 `make_figures_en.py` 刷新图 1～126 共 126 张英文图的 `TranslationTableSHA256`（图 127～180 由 `make_pedagogy_figures.py --lang both`、图 181～220 由 `make_v2_intuition_figures.py --lang both`、图 221～262 由 `v3_flowcharts_part1..4.py --lang both`、图 263～292 由 `v3_paper_redraws_part1..3.py --lang both`、图 293～304 由 `fetch_ccby_paper_figures.py`、双语房间图由 `redraw_room_results.py --export-bilingual` 生成，均不依赖该翻译表）；合订本末篇 `18_appendix-advanced-math.md`（中英）末尾须保留普通 `<p>` 段落供挂接“全书完 / End of Monograph”；正文交叉引用不得指向旧顺序 `<span class="anchor-alias">` 别名以免 Chrome PDF 命名目标报坐标偏差；5 份 SHA 锁定上游审计脚本的 `ROOT / 'reviews'` 禁写根校验须保持原字节不动。

## 分章实验、音频与上游复算命令（按章顺序）

### 跨章与全书通用入口

全部 360 道练习均可由各章与跨章入口直接复算，常用命令如下：

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_spatial
.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_enhancement
.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_engineering
.venv/bin/python -m codes.chapters.ch00.cross_chapter.spatial_precision_exercises
.venv/bin/python -m codes.chapters.ch00.cross_chapter.enhancement_step_exercises
.venv/bin/python -m codes.chapters.ch00.cross_chapter.tracking_time_exercises
.venv/bin/python -m codes.chapters.ch00.cross_chapter.spatial_model_exercises
.venv/bin/python -m codes.chapters.ch00.cross_chapter.enhancement_structure_exercises
.venv/bin/python -m codes.chapters.ch00.cross_chapter.engineering_boundary_exercises
.venv/bin/python -m codes.chapters.appendix_b.interpolation_exercise
.venv/bin/python -m codes.chapters.ch10.examples.run_stk_delay_probe --report codes/chapters/ch10/reports/stk_delay_current.json
```

最后一条需本地 STK 源码缓存与 C++ 编译器，仅检查 `DelayL` 标量延迟组件；其余全部为纯 NumPy/标准库复算。图 36 从主清单 4 段 `interpolation` WAV 读回幅度（须先生成主 109 WAV 再绘图）；图 13 同步写出 `ch04/reports/figure13_gcc_reverb.json`（9 条件 × 150 次事件）；图 39 与图 21 分别读取 `ch09/tracking_audio/` 并写出 `ch09/reports/figure21_tracking.json`。改图练习请使用脚本副本或新输出目录，避免覆盖发布插图。

### 第 0 章：数学基础练习与图 84～87

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
.venv/bin/python scripts/make_math_figures.py
```

第一条只读复算 `E00-01`～`E00-16`（覆盖球面几何、$\mathrm{SO}(3)$ 旋转、复相量/COLA、投影/SVD/Woodbury、瑞利商/GEV/Khatri–Rao、Wirtinger/NNLS/MM、复高斯/CRLB/维纳/Kalman、匈牙利指派及 Bessel/Legendre/球谐函数），不生成新 WAV；第二条复用 `ch00/core/chapter00_math.py` 绘制图 84～87 及 `ch00/reports/figure84`～`figure87_*.json`（见[第 0 章数学练习](../codes/chapters/ch00/research/05_exercises_and_audio.md#math-foundations-exercises)）。

### 第 1 章练习：多麦平均、双耳线索和麦克风自噪声

在仓库根目录运行下面的 NumPy 练习。从跨章 JSON 输出中找出 `E01-01`～`E01-03`，核对[第 1 章基础练习](../chapters/01_problem-definition.md#sec-1-3)。这条命令无需联网，也无需读取已发布的音频。

```bash
.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_spatial
```

要输出 `E01-04`～`E01-11` 的完整 JSON，请在音频清单记录的原生成环境中运行下面的命令。它重算双耳和频谱两组音频的清单，并逐字节对比随仓库发布的 WAV。

```bash
.venv/bin/python -m codes.chapters.ch01.chapter01_experiments
```

在不满足原生成宿主判定条件（Apple Silicon、macOS 27 和 Python 3.13.12）的环境中，可运行第 1 章单元测试来核对数值结果、已发布 WAV 的摘要和 PCM 采样值。此时单测会跳过完整练习重放和直接启动脚本这两项，其余检查仍会执行。

```bash
.venv/bin/python -m unittest tests.test_codes_chapter01_experiments -v
```

### 第 2 章：有限窗卷积、数字扫频与固定源码审计

```bash
.venv/bin/python -m codes.chapters.ch02.chapter02_experiments
.venv/bin/python -m codes.chapters.ch02.examples.generate_stft_convolution --check
.venv/bin/python -m codes.chapters.ch02.examples.generate_sweep_audio --check
.venv/bin/python -m codes.chapters.ch02.examples.audit_upstream_models
```

第一条复算 `E02-09`～`E02-20`；第二条只读核验 `ch02/stft_audio/` 的 3 段 WAV 与 6 份生成源摘要。重绘图 45 时会写出 `ch02/reports/figure45_stft_convolution.json`。第三条只读重放 4 段数字扫频 WAV（32000 点激励、三组 32160 点响应，65536 点全长 IR 与 161 点真值支持分开评分）。第四条对本地已核的 PRA/Acoular/doatools/pyfar 原方法作限定调用（默认打印终端，加 `--report codes/chapters/ch02/reports/upstream_model_contracts.json` 写当前报告，不覆盖旧 `upstream_models.json`），详见[有限窗卷积](../codes/chapters/ch00/research/05_exercises_and_audio.md#finite-window-stft-audio)、[扫频反卷积](../codes/chapters/ch00/research/05_exercises_and_audio.md#sweep-deconvolution-audio)及[STFT 一致性练习 E02-18](../chapters/02_basics-signal-model.md#e02-18)。

### 第 3 章：几何消歧、基线标定与协同阵审计

```bash
.venv/bin/python -m codes.chapters.ch03.chapter03_experiments
.venv/bin/python -m codes.chapters.ch03.examples.generate_geometry_audio --check
.venv/bin/python -m codes.chapters.ch03.examples.generate_baseline_audio --check
.venv/bin/python -m codes.chapters.ch03.examples.audit_upstream_coarray --report codes/chapters/ch03/reports/upstream_coarray_contracts.json
```

章节入口复算 `E03-08`～`E03-18` 并读回 4 段 DMA WAV。`geometry_audio`（3 段 32 kHz WAV，4800:59200 稳态窗逐频拟合）验证指定方向对的多频可辨识性（图 46/47）；`baseline_audio`（6 段 WAV，27200 点稳态窗）在已知总时差小于 1 ms 主值范围内反求三维基线，门禁独立核验逐通道与总功率。`audit_upstream_coarray` 仅提取固定 `doatools` 原方法并保留原始输入报错。

### 第 4 章：宽带聚焦、相干反射与 DOA 诊断

```bash
.venv/bin/python -m codes.chapters.ch04.chapter04_experiments
.venv/bin/python -m codes.chapters.ch04.examples.generate_reflection_audio --check
.venv/bin/python -m codes.chapters.ch04.examples.generate_focus_audio --check
```

`focus_audio` 的 4 段 16 kHz、32024 点 WAV 在 2400:29600 稳态窗做 `cos`/`sin` 最小二乘拟合并跨 1 kHz/3 kHz 等权池化（图 48/49）；`reflection_audio` 的 4 段 WAV 验证同源相干反射假峰（虚拟 `0.1I` 噪声仅用于解析协方差，与无噪 PCM 分开）。`ch04.examples.audit_upstream_doa` 需固定 PRA/`doatools` 源码缓存与独立 `pyroomacoustics==0.10.0` 环境，而 `audit_said_compression` 仅审读 SAID 单文件压缩助手，不安装 PyTorch。

### 第 5 章：导数约束音频与上游波束审计

```bash
.venv/bin/python -m codes.chapters.ch05.chapter05_experiments
.venv/bin/python -m codes.chapters.ch05.examples.generate_derivative_audio --check
.venv/bin/python -m codes.chapters.ch05.examples.generate_phase_audio --check
.venv/bin/python -m codes.chapters.ch05.examples.binaural_beamforming_demo --check
```

`derivative_audio`（4 段 32002 点 WAV，8 份绑定源）在 2400:29600 稳态窗分开记录解析期望、浮点分量与实际 PCM 总误差（图 50/51）。[`audit_upstream_beamformers.py`](../codes/chapters/ch05/examples/audit_upstream_beamformers.py) 需 SciPy 与锁定 `pb_bss` 源码缓存，提取 13 个原函数执行 33 组限定输入（默认只读，加 `--report` 写入 [`upstream_beamformers_current.json`](../codes/chapters/ch05/reports/upstream_beamformers_current.json)，不改旧 `upstream_beamformers.json`）。

### 第 9～10 章：追踪生命周期、工程基线与工业接口

- **第 9 章（23 题）**：`E09-13`、`E09-15`、`E09-17` 输出解析报告 `ch09/reports/figure56_tracking_information.json`；`E09-18`～`E09-20` 与只读 `tracking_lifecycle_demo` 读回正式双声道 PCM 核验双时钟协议（图 72 绑定 12 份源、清单与 2 段 WAV）。[`audit_upstream_tracking_contracts.py`](../codes/chapters/ch09/examples/audit_upstream_tracking_contracts.py) 默认打印终端，按可用依赖分别运行原生 ODAS C、带计数替身的 SAF `step` 与隔离 FilterPy/Stone Soup 方法，不覆盖历史报告。
- **第 10 章（28 题）**：纯 NumPy 工程基线位于 `ch10/core/engineering.py`（回归测试：`.venv/bin/python -m unittest tests.test_codes_engineering -v`）。`E10-21`～`E10-24` 写出图 57 报告；`E10-25`（图 58）与 `E10-26`（图 73）分别通过 `generate_noise_mismatch --check` 与 `generate_channel_audio --check` 核验各自 6 段独立 WAV（累计遥测 RTF 与逐帧服务 RTF 独立命名）。`ch10.examples.audit_industrial_contracts` 默认只读运行 5 项限定工业接口。

### 第 11 章：系统选型、图 41/42/59/74 与音频对照

```bash
.venv/bin/python -m codes.chapters.ch11.chapter11_experiments
.venv/bin/python -m codes.chapters.ch11.examples.generate_selection_audio --check
```

`chapter11_experiments.py` 复算 `E11-10`～`E11-22`：图 41 绘制四候选表；图 42 核验主清单 4 段 FIR 音频后读回 PCM；图 59 读取 8 段双场景独立 WAV（共同增益 0.8 与 8 点尾）；图 74 同频比较四候选噪声功率、3D 扩散 DI、硬约束与未测设备延迟（详见[第 11 章](../chapters/11_selection-guide.md)与[选型音频对照](../codes/chapters/ch00/research/05_exercises_and_audio.md#selection-audio)）。

### 第 12 章（扩展专题Ⅰ）：声学成像与稳定章节身份

阅读顺序为导读 → 入门前哨（`00a_quickstart.md`） → 第 0 章 → 第 1～11 章 → 第 12～15 章（扩展专题Ⅰ～Ⅳ）→ 第 16～18 章（附录 A、B、C，其中附录 C 为 `18_appendix-advanced-math.md`）。源文件、公式、练习与包名全部采用当前章号；为兼容已发布的 PDF 内部深链，`chapter_identity.py` 与 `chapter_numbering.json` 保留稳定主题目标（入门前哨 `ch-19`、第 0 章 `ch-18`、成像 `ch-14`、分布式 `ch-15`、可穿戴 `ch-16`、目标提取 `ch-17`、附录 A `ch-12`、附录 B `ch-13`、附录 C `ch-20`）及 8 个旧路径兼容网页。

```bash
.venv/bin/python -m codes.chapters.ch12.chapter12_exercises
.venv/bin/python -m codes.chapters.ch12.examples.generate_imaging_audio --check
.venv/bin/python -m codes.chapters.ch12.examples.audit_upstream_imaging_contracts
```

第 12 章含 18 题只读复算与 5 段 24 kHz 独立 WAV（完整 4 点传播尾），对应图 62～64 与图 75（四份报告绑定当前 4 份真实源）。作者 DAMAS 原模块核验需 NumPy、SciPy 与 matplotlib，运行 `python -B -m codes.chapters.ch12.examples.audit_damas_author_contracts`（显式 `--report codes/chapters/ch12/reports/damas_author_contracts_current.json` 写当前报告，原零 CSM `NameError` 与未运行 MATLAB/MEX 如实保留；详见[声学成像练习核验要点](../codes/chapters/ch00/research/05_exercises_and_audio.md#imaging-exercises-audio)、[成像接口审计](../codes/chapters/ch00/research/06_frontier_and_verification.md#ch12-imaging)与[DAMAS 原源码核验](../codes/chapters/ch00/research/04_source_reproduction.md#imaging-author-source)）。

### 第 13 章（扩展专题Ⅱ）：分布式已知统计、17 段音频与上游审计

```bash
.venv/bin/python -m codes.chapters.ch13.chapter13_exercises
.venv/bin/python -m codes.chapters.ch13.examples.generate_distributed_audio --check
.venv/bin/python -m codes.chapters.ch13.examples.audit_upstream_distributed_contracts
```

21 题覆盖任务相关压缩、广播更新、退化输入、时钟漂移、丢包、树形消息与 GEVD。17 段独立 WAV（共同增益 1、9 份绑定源，首次生成去掉 `--check`）支撑图 65～67：图 65/67 读回整数 PCM 核对 `E/D`，图 66 分开记录广播改变后的当前有效权重与旧求解提案。原 MATLAB 仅作源码静态审读，`paderwasn` 仅运行 3 个 NumPy AST 助手（详见[分布式阵列练习与音频](../codes/chapters/ch00/research/05_exercises_and_audio.md#distributed-exercises-audio)）。

### 第 14～15 章（扩展专题Ⅲ与Ⅳ）：可穿戴空间阵列与条件目标提取

```bash
.venv/bin/python -m codes.chapters.ch14.chapter14_exercises
.venv/bin/python -m codes.chapters.ch14.examples.generate_wearable_audio --check
.venv/bin/python scripts/make_wearable_figures.py
.venv/bin/python -m codes.chapters.ch15.chapter15_exercises
.venv/bin/python -m codes.chapters.ch15.examples.generate_tse_audio --check
.venv/bin/python scripts/make_tse_figures.py
```

第 14 章 16 题与 6 段独立 WAV（6 份绑定源）同步产出图 76～79 与 4 份 JSON 报告；第 15 章 15 题与 6 段独立 WAV（6 份绑定源）同步产出图 80～83 与 4 份 JSON 报告（详见[第 14 章音频](../codes/chapters/ch00/research/05_exercises_and_audio.md#wearable-exercises-audio)和[第 15 章音频](../codes/chapters/ch00/research/05_exercises_and_audio.md#tse-exercises-audio)）。

### 附录 A（第 16 章）：符号基线、已知噪声加权与求解器审计

```bash
.venv/bin/python -m codes.chapters.appendix_a.appendix_a_experiments
.venv/bin/python -m codes.chapters.appendix_a.examples.generate_weighted_audio --check
.venv/bin/python -B -m codes.chapters.appendix_a.examples.audit_upstream_solver_contracts --report codes/chapters/appendix_a/reports/upstream_solver_contracts_current.json
```

`appendix_a_experiments` 复算 `E16-06`～`E16-15`（`E16-07` 先核 20 份主生成源再读 3 段脉冲 WAV，`E16-14` 核对 `weighted_audio/` 6 个成员与 28800 点稳态窗并由图 60 输出 `figure60_weighted_noise.json`，`E16-15` 求解完整相关噪声 GLS 与同步白化，见[加权降噪练习与音频](../codes/chapters/ch00/research/05_exercises_and_audio.md#weighted-noise-exercises)）。`audit_upstream_solver_contracts` 从已核原源码字节编译执行 `pb_bss` 模块（不读写 `.pyc`），记录原 4 例、4 组复数/批形状算例与 2 组 NumPy 对照，且仓内仅允许写入上述 `*_current.json`。

<a id="附录-b-房间仿真复算"></a>

### 附录 B（第 17 章）：房间仿真复算、同 DRR 对照与 TAC 审计

```bash
.venv/bin/python -m codes.chapters.appendix_b.appendix_b_experiments
.venv/bin/python -m codes.chapters.appendix_b.examples.generate_response_audio --check
.venv/bin/python -m codes.chapters.appendix_b.examples.check_room_assets
.venv/bin/python -m codes.chapters.appendix_b.examples.audit_tac_contracts
```

`appendix_b_experiments` 只读复算 `E17-03`～`E17-13`；`generate_response_audio --check` 核对 5 段同 DRR 音频与图 61 报告（见[同直达混响比音频](../codes/chapters/ch00/research/05_exercises_and_audio.md#equal-drr-audio)）；`check_room_assets` 核验 `room_audio/` 21 个普通成员与 18 段 PCM；`audit_tac_contracts` 检查 4 份固定 TAC 原文件的 10 项 AST 接口约束，零 PyTorch 执行。

若仅需基于已封存的 `RESULTS.json` 重绘或导出双语 2×2 房间教学图（不触碰 18 段封存 WAV，也无需安装 `pyroomacoustics`），可运行 `.venv/bin/python scripts/redraw_room_results.py --export-bilingual`（导出 `figures/fig_room_results_zh.png` 与 `figures_en/fig_room_results_en.png`，加 `--check` 只读核验；单图预览用 `--lang zh --output /tmp/room_results_preview.png`）。若需从头重算综合第 16 题的 6 位置房间仿真（需要 `pyroomacoustics==0.10.0`，版本见[官方 PyPI 页面](https://pypi.org/project/pyroomacoustics/0.10.0/)），请在临时隔离虚拟环境中输出到全新目录，不污染主 `.venv` 或覆盖随仓样本：

```bash
python3.13 -m venv /tmp/masp-room-pra
/tmp/masp-room-pra/bin/python -m pip install pyroomacoustics==0.10.0 matplotlib
PRA_NUM_THREADS=2 /tmp/masp-room-pra/bin/python -m codes.chapters.appendix_b.examples.room_srp_exercise --run --plot /tmp/masp-room-result.png --results /tmp/masp-room-results.json --audio-dir /tmp/masp-room-audio-new
```

运行后对比新清单与 `codes/chapters/appendix_b/room_audio/MANIFEST.json` 的 SHA-256 摘要，并记录 Python、NumPy、SciPy、`pyroomacoustics` 与线程数（跨平台字体可能改变 PNG 字节，应将 `RESULTS.json` 数值与 WAV 字节分开核对）。

<a id="optional-verification"></a>

## 主环境与隔离可选上游核验

主 `.venv` 按根目录 `requirements.txt` 固定 NumPy、matplotlib、Markdown、pypdf、Pillow 和 fonttools。首次运行可先做第 0 章自检（`.venv/bin/python -m unittest discover -s tests -p 'test_codes_ch00*.py' -v`）。跨平台发布检查可用 `.venv/bin/python scripts/run_portable_ci.py --simulate-portable`，它会更新合订 HTML 并按便携 CI 的规则筛选运行。

直接运行 `unittest discover` 时，若缺少 SciPy、`pyroomacoustics==0.10.0` 或已编译的单精度 FFTW 3.3.10，相应上游与房间核验会跳过。这部分共 15 个测试方法，报告中合计为 10 条跳过记录。逐字节或浮点宿主敏感的完整回放还受生成环境约束。部分测试仅在原生成宿主（Apple Silicon、macOS 27、Python 3.13.12）执行。返回码为 0 只表示已执行的测试通过，实际覆盖范围以测试输出为准。

如需在隔离环境实际执行全部 15 个可选上游与房间测试（前提：已按锁表拉取本地 `_downloads/` 源码缓存并具备 C 编译器），可运行：

```bash
python3.13 -m venv /tmp/masp-optional-checks
/tmp/masp-optional-checks/bin/python -m pip install numpy==2.5.3 scipy==1.18.1 matplotlib==3.11.2 pyroomacoustics==0.10.0
/tmp/masp-optional-checks/bin/python -B -m codes.chapters.ch04.examples.reproduce_smpphat_reference --download-fftw --work-dir /tmp/masp-fftw-reference --output /tmp/masp-smpphat-diagnosis.json
```

第三条命令从固定摘要归档编译单精度 FFTW 3.3.10 并运行未修改的原版 SMP-PHAT C 程序——其已知跨平台符号查表问题（`failed_portability`）会如预期返回退出码 2。核对 `/tmp/masp-smpphat-diagnosis.json` 中的构建身份后，复用同一验证前缀执行 15 个可选测试方法：

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests SMPPHAT_FFTW_PREFIX=/tmp/masp-fftw-reference/fftw-prefix-verified /tmp/masp-optional-checks/bin/python -m unittest test_codes_ch04_upstream_doa.OriginalExecutionTests test_codes_ch05_upstream_beamformers.OriginalExecutionTests test_codes_damas_author_contracts.AuthorOriginalCalls test_codes_room_assets.ActualRoomAssetsTests test_codes_room_srp_exercise.RoomSrpExerciseTest.test_actual_room_direct_component_and_audio_export_when_dependency_available test_codes_smpphat_reference.SMPPHATReferenceTests.test_optional_local_c_rerun -v
```

测试通过表示确定性地复现了已记录的上游行为（包括原版 SMP-PHAT 的退出码 2），并不意味着修改了上游源码、去除了主环境跳过标记或宣称原版 C 移植正确；详细边界见[来源复现手册](../codes/chapters/ch00/research/04_source_reproduction.md)。
