# AGENTS.md — 本仓库的长期协作规范

🌐 **简体中文** ｜ [English](AGENTS_EN.md)

> 每次修改本仓库前先通读本文件。本文件规定内容质量、数学与实验规范、工程边界及验证方式。
> 规则发生冲突时，按第 2.1 节的优先级处理，不要机械执行低优先级条款。

## 1. 项目定位与文件地图

### 1.1 教程定位与教学承诺

本项目是一套中英双语开源系统教材《麦克风阵列信号处理：从入门到工业实践》，服务于初学者、研究者与音频系统工程师。全书坚持经典物理 DSP 与截至 **2026-12-25** 的现代神经、扩散、流匹配及语音大模型（Speech LLM）前端并重，从数学与信号分析预备（第 0 章）与多麦物理直觉（第 1 章）出发，依次深入声源定位（DOA）、波束形成、声学回声消除（AEC）、盲去混响（WPE）、语音分离与声源追踪六大核心任务，再衔接实时工程实现、第 11 章九大工业终端五件套选型方案与验收、附录 B 66 项公开数据集与基准百科，以及声学成像、分布式无线阵列、空间可穿戴阵列和条件目标提取四篇扩展专题。

每章正文均同时交付四项内容：

1. **准确的定义与物理直觉**；
2. **不跳关键步骤的完整推导**；
3. **可纸笔复算并配有纯 NumPy 代码的数字算例**；
4. **明确的适用前提、物理失效边界与工程选型依据**。

导读后先以 15 分钟入门前哨（`00a_quickstart.md`）建立两麦直觉；完整的预备数学推导与 16 道基础练习集中在第 0 章（`00_math-foundations.md`），全局符号宪章（`N1–N10`）、中英术语词典与数值陷阱集中在附录 A（`16_appendix-symbols-math.md`），学习路线、排错表与综合练习集中在附录 B（`17_appendix-guide.md`），按需查阅的高阶数学工具集中在附录 C（`18_appendix-advanced-math.md`）。

全书采用四层物理分层架构，并与**便携三卷精装 PDF**（卷一基础与核心 / 卷二工程与专题 / 卷三独立习题全解与速查）一一对应：**Layer 1** 为主干正文（`chapters{,_en}/`），**Layer 2** 为进阶长推导与 18 张按章数学急救卡（`deep-dives{,_en}/`），**Layer 3** 为独立题解卷与听感排错速查卡（`solutions{,_en}/`，36 份双语分章题解统一使用独立 `\tag{S{c}-k}` 命名空间零跨卷撞号）以及根目录 `micro_toys/` 下的 **18 个纯 NumPy 教学微玩具**（含 `_real_audio.py` 与 `micro_toys/real_samples/` 8 个真实物理 WAV），**Layer 4** 为季度滚动更新的活体生态年鉴（`ecosystem/`，不入印刷卷）。

### 1.2 源文件与生成物分类表

修改前先判断文件属于**权威源文件**还是**衍生生成物**。生成物出现问题时，必须修改对应源文件或构建脚本并重新生成，不得直接手改 PNG、WAV、HTML、PDF 或清单 JSON。

| 资产类别 | 权威路径与产物 | 作用 | 修改与核验规则 |
|---|---|---|---|
| **Layer 1 主干正文** | `chapters/*.md`、`chapters_en/*.md` | 导读、入门前哨、16 章正文（第 0～15 章，含 4 篇扩展专题）与 3 篇附录（共 21 篇；对应卷一与卷二） | 中英同步修改；核对跨章链接、标题层级与 `\tag` 一致性 |
| **Layer 2 进阶深度与急救** | `deep-dives/*.md`、`deep-dives_en/*.md` | 18 张按章数学急救卡（`math-toolbox.md`）与 AEC、DOA/波束、去混响/分离/追踪 3 份长推导专题手册 | 中英同步维护；正文按需链接直查，不反向堆入 Layer 1 |
| **Layer 3 题解与微玩具** | `solutions/`、`solutions_en/`、`micro_toys/`（含 `_real_audio.py` 与 `micro_toys/real_samples/`） | 360 道标准习题独立解答（36 份双语分章题解采用独立 `\tag{S{c}-k}` 命名空间，卷三）、听感排错速查卡，以及根目录 **18 个**自包含纯 NumPy 微玩具（`toy01`～`toy18`，配 8 个 16 kHz PCM16 真实物理 WAV / 1.81 MiB，全部支持真实 WAV 实跑、`--mode` / `--real-wav` / `--break` / `--student` / `--verify` / `--math-check` / `--en`） | 正文仅留题干与折叠思路提示；改微玩具后运行 `test_micro_toys*.py` 验证正指数约定、真实 WAV 实跑、算例与 `--en` 零 CJK；`real_samples/` 由 `prepare_v3_real_samples.py --check` 只读核验 |
| **Layer 4 活体生态年鉴** | `ecosystem/` | 季度滚动更新的挑战赛历、音频芯片料号、七类终端 BOM、2026 标准版次与开源库状态（不入印刷三卷） | 易变生态信息统一归口本目录，保持双语同步与版本日期标注 |
| **教学代码与练习核** | `codes/chapters/{ch00..ch15,appendix_a,appendix_b}/` | 共享数值核按首讲章节唯一归档；`ch00/` 含第 0 章数学核、跨章练习与全书索引 | 只改唯一真实实现，同步测试、`COVERAGE*.md` 与正文；详细索引见 [`codes/chapters/README.md`](codes/chapters/README.md) |
| **共享 I/O 原语与顶栏** | `codes/chapters/ch00/io_contracts.py`、`scripts/language_bars.py` | 父链与普通文件成员校验、严格有限 JSON、原子替换；维护 74 份（37 对）中英配对 `🌐` 顶栏 | 新增或改名配对文档后运行 `language_bars.py` 同步，勿手写顶栏；`io_contracts.py` 改动须更新绑定清单摘要 |
| **合成音频资产** | `codes/chapters/ch00/audio/MANIFEST.json`、各章 `audio/` 与 30 套独立 `*_audio/` | 主清单 27 组 109 WAV + 30 套独立合成 170 WAV（含 29 套常规 152 WAV 与第 30 套附录 B 房间仿真 18 WAV，及 `ch08/gss_audio/STATE.npz`），共 279 个合成 WAV | 同组共用显式导出增益，禁止手改单个 WAV；`--check` 严格只读重放；清单见 [`codes/chapters/README.md#audio-inventory`](codes/chapters/README.md#audio-inventory) |
| **真实录音与实机实测** | `codes/chapters/ch02/real_audio/`、`ch10/examples/macbook_audio_latency/`、`assets/readme/cases/locata/`、`assets/real_audio_clinic_v3/`、`assets/real_audio_clinic/`、`assets/readme/lab/real_audio/`、`micro_toys/real_samples/`、`scripts/fetch_real_audio_v3.py`、`scripts/fetch_paper_demo_audio.py`、`scripts/prepare_v3_real_samples.py`、`scripts/make_real_audio_clinic_v3.py`、`scripts/fetch_real_audio_sources.py` | DEMAND 10 s 摘录与派生（4 WAV，CC BY-SA 3.0）；MacBook Air 实测归档；LOCATA 首页 4 WAV（ODC-By 1.0）；**零 Oracle 真实音频听诊室 v3**：16 组（`G01`～`G15` 含 `G04-DOA`/`G04-BF`）66 条 16 kHz PCM16 真实 WAV + 66 张 `1200×510` WebP（13.02 MiB，0 Oracle / 0 合成 / 0 纯音），源自 12 类 39 项真实物理数据集与 13 组 67 条旗舰论文官方 Demo；实验室离线真实音频包（27 WAV / 23 条目 / 8.33 MiB）与微玩具真实样本包（8 WAV / 1.81 MiB）；保留既有 `assets/real_audio_clinic/`（12 组 53 段 WAV + 53 张 WebP，AISHELL-3 / LibriSpeech / OpenSLR SLR28 / SADIE II，20 缓存源中 17 已用 + 3 保留）向后兼容 | **`ch02/real_audio/` 严格锁定 8 个普通文件**，不得增删成员；`macbook_audio_latency/` 保持 `sha256.txt` 原字节不动；`assets/real_audio_clinic_v3/` 由 `make_real_audio_clinic_v3.py --check` 执行 AST 与反纯音只读核验；`lab/real_audio/` 与 `micro_toys/real_samples/` 由 `prepare_v3_real_samples.py --check` 核验；`assets/real_audio_clinic/` 由 `make_real_audio_clinic.py --check` 核验；署名与数据许可随站分发 |
| **房间仿真封存资产** | `codes/chapters/appendix_b/room_audio/` | 18 个白噪声房间 WAV（即上行 30 套独立合成中的第 30 套）、`ROOM_RESULTS.png`、`RESULTS.json` 与清单（严格 21 个普通成员） | 仅在隔离的 `pyroomacoustics==0.10.0` 环境输出到新目录后核验更新；常规验证用 `check_room_assets.py` 只读核查 |
| **上游锁表、研究与审计** | `codes/chapters/ch00/{SOURCES,ARCHIVE_SOURCES}.lock.json`、`*STATUS.json`、`source_snapshots/`、`research{,_en}/`、各章 `reports/` | 129 个 Git 源 + 2 个归档源的锁定索引、7 篇双语源码研究页（导读 + 6 篇手册）与接口审计报告 | 仅记录官方权威源与 40 位提交哈希；新审计仅写 `*_current.json`，**历史报告保持原字节不可覆盖**；详见 [`research/04_source_reproduction.md`](codes/chapters/ch00/research/04_source_reproduction.md) |
| **绘图脚本与编号插图** | `scripts/make_figures.py` + 14 个 `scripts/make_*_figures.py` + `v3_flowcharts_part1..4.py` + `v3_paper_redraws_part1..3.py` + `fetch_ccby_paper_figures.py`（共 23 个制图入口，配合 `plot_style.py`、`PAPER_FIGURES.lock.json`、`concept_figures_part1..3.py`、`pedagogy_figures_part1..4.py`、`v2_intuition_figures_part1..2.py`）、`make_figures_en.py` → `figures/`、`figures_en/`、35 份 `figure*.json` | 中英各 **304 张编号 PNG**（`fig01`～`fig87` 数值/实验图、`fig88`～`fig126` 概念图解、`fig127`～`fig180` 教学直觉图、`fig181`～`fig220` 2.0 直觉/机制图、`fig221`～`fig262` 42 张全书工程流程图、`fig263`～`fig292` 30 张原论文架构重绘图与 `fig293`～`fig304` 12 张 CC BY 4.0 原论文官方原图）+ 双语房间图（`fig_room_results_{zh,en}.png`）及 35 份绑定数值报告 | 修改绘图源后重绘并核验 `SourceScriptDigest`、`GeneratorInputs` 与中英图面；严禁手改 PNG；完整映射见 [`scripts/README.md`](scripts/README.md) |
| **首页、实验与本地公式** | `scripts/course_home{,_en}/`、`assets/readme/lab/`（含 `real_audio/`）、`scripts/labs/`、`scripts/site_assets/`、`scripts/i18n/{zh,en}.json`、`scripts/inline_layout.js`、`scripts/pdf_math.js`、`scripts/vendor/mathjax-3.2.2/` | 导出 `assets/readme/course-intro{,-en}.html` 与封面 SVG；**7 个离线真实音频浏览器交互实验室**（含 `separation-lab.html`，共享 `assets/readme/lab/real_audio/` 27 WAV / 23 条目 / 8.33 MiB 及 `lab_dsp.js` 零依赖多通道 WAV 解析器，另附 3 段 4 麦入门对比 WAV）；站点前端资源与双语词条（各 320 键）；PDF 公式排版脚本与离线 MathJax 3.2.2 + SRE 4.0.6 | 修改首页后运行 `export_portable.py` 同步导出；修改专题实验室后运行 `scripts/labs/build_labs.py` 打包并 `--check`（核验离线真实音频与零外链）；修改前端资源与 `i18n` 后运行 `frontend_check.py --ci --require-all`；`mathjax-3.2.2/` 保持原字节与 Apache-2.0 许可 |
| **构建器与发布门禁** | `scripts/build_{site,pdf}{,_en}.py`、`build_site_data.py`、`serve_site.py`、`fetch_real_audio_v3.py`、`fetch_paper_demo_audio.py`、`prepare_v3_real_samples.py`、`make_real_audio_clinic_v3.py`、`make_real_audio_clinic.py`、`publication_dependencies_en.py`、`quality_check{,_en}.py`、`frontend_check.py`、`style_lint.py`、`run_portable_ci.py`、`heading_aliases.py`、`chapter_identity.py` 等 | 编译中英静态站点与交互数据包、提供本地 HTTP `206` 预览、拉取与打包真实物理数据集/官方论文 Demo、构建并核验 16 组零 Oracle 听诊室 v3（及旧版 12 组听诊室）、编译 A4 便携三卷精装与合订本 PDF、运行双语发布与前端门禁、文风审计、跨平台 CI 并维护历史锚点 | 共享脚本改动会使站点与 PDF 源摘要同时失效，须同步重建；详见 [`scripts/README.md`](scripts/README.md) |
| **编译站点与三卷 PDF** | `site/**`、`site_en/**`、`site{,_en}/assets/`、`dist/combined*.html`、`dist/microphone-array-tutorial*.pdf` | 每语种 64 个静态 HTML（21 篇正文 + 8 兼容旧页 + 7 研究页 + 5 篇 `deep-dives/` + 20 篇 `solutions/` + 1 篇 `micro_toys/` + 2 篇 `ecosystem/`）、交互数据包（`audio_index.json` 35 清单 406 条音轨、`glossary_{zh,en}.json`、`search_index_{zh,en}.json` 及 `i18n_{zh,en}.js`）、staged 音频与双语 A4 三卷精装 PDF | 衍生生成物，禁止手改；三卷精装单卷强制 `< 25 MiB`（单册合订本 `< 50 MiB`），不在正文或文档中硬编码易变精确页数与体积 |
| **仓库入口与索引文档** | `README*.md`、`AGENTS*.md`、`scripts/README*.md`、`codes/chapters/README*.md`、`micro_toys/README*.md`、`COVERAGE*.md`、`THIRD_PARTY*.md`、`upstream/README*.md` | 读者入口、协作规范、覆盖矩阵、第三方许可与工具链说明 | 章节、练习、插图、实验室、微玩具或锁表总数变动时同步更新各处计数与链接 |

> **章号与历史 PDF 主题身份**：入门前哨（`00a_quickstart.md`）位于导读之后；第 0 章（`00_math-foundations.md`）使用 `E00` 与式 `(0-k)`；第 12～15 章为扩展专题 Ⅰ～Ⅳ（`E12`～`E15`）；第 16～18 章为附录 A/B/C（`E16`～`E17`、式 `(18-k)`）。为保持导读 `ch-0` 及已发布 PDF 命名目标稳定，`scripts/chapter_identity.py` 与 `chapter_numbering.json` 固定主题身份（第 0 章 `ch-18`、入门前哨 `ch-19`、附录 C `ch-20`、第 12～15 章 `ch-14`～`ch-17`、附录 A/B `ch-12`/`ch-13`），并生成 8 个旧路径兼容 HTML 页面与历史片段别名。

### 1.3 高频构建与核验命令

所有命令均在仓库根目录使用 `.venv` 执行：

```bash
# 1. 运行第 0 章数学基础、跨章基线、教学代码与 18 个微玩具单元测试
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
.venv/bin/python -m unittest discover -s tests -p 'test_codes*.py' -v
.venv/bin/python -m unittest discover -s tests -p 'test_micro_toys*.py' -v

# 2. 只读核验真实录音、房间封存资产、v3/旧版听诊室、离线真实音频包、7 实验室打包与离线首页导出
# （外部缓存存在时另可运行 fetch_real_audio_v3.py --check 与 fetch_paper_demo_audio.py --check）
.venv/bin/python codes/chapters/ch02/examples/prepare_real_recordings.py --check
.venv/bin/python -m codes.chapters.appendix_b.examples.check_room_assets
.venv/bin/python scripts/prepare_v3_real_samples.py --check
.venv/bin/python scripts/make_real_audio_clinic_v3.py --check
.venv/bin/python scripts/make_real_audio_clinic.py --check
.venv/bin/python scripts/labs/build_labs.py --check
node assets/readme/lab/export-lab.mjs --check
.venv/bin/python scripts/course_home/export_portable.py --check
.venv/bin/python scripts/course_home_en/export_portable.py --check

# 3. 按需重生插图（前 126 张英文图 + 原生双语图 127～180 + 2.0 原生双语图 181～220 + v3 工程流程图 221～262 + 论文重绘图 263～292 + CC BY 4.0 原论文官方图 293～304 与双语房间图；全部 23 个入口见 scripts/README.md）
.venv/bin/python scripts/make_figures.py
.venv/bin/python scripts/make_concept_figures.py
.venv/bin/python scripts/make_figures_en.py
.venv/bin/python scripts/make_pedagogy_figures.py --lang both
.venv/bin/python scripts/make_v2_intuition_figures.py --lang both
.venv/bin/python scripts/v3_flowcharts_part1.py --lang both   # 另含 part2..4（图 221～262）
.venv/bin/python scripts/v3_paper_redraws_part1.py --lang both # 另含 part2..3（图 263～292）
.venv/bin/python scripts/fetch_ccby_paper_figures.py --check  # 离线核验 CC BY 4.0 原论文图 293～304 与 PAPER_FIGURES.lock.json

# 4. 构建中英静态站点与便携三卷精装 PDF（按需加 --build-date YYYY-MM-DD；另支持 --volume {1,2,3,all} 与单册合订本）
.venv/bin/python scripts/build_site.py && .venv/bin/python scripts/build_site_en.py
.venv/bin/python scripts/build_pdf.py --volumes && .venv/bin/python scripts/build_pdf_en.py --volumes
.venv/bin/python scripts/build_pdf.py && .venv/bin/python scripts/build_pdf_en.py

# 5. 执行全量发布门禁、双语顶栏、前端校验与正文文风审计
.venv/bin/python scripts/language_bars.py --check
.venv/bin/python scripts/frontend_check.py --ci --require-all
.venv/bin/python scripts/quality_check.py
.venv/bin/python scripts/quality_check_en.py
.venv/bin/python scripts/style_lint.py --strict --layer1-audit
.venv/bin/python scripts/style_lint.py --en --strict --layer1-audit
```

只改文字时无需重画未变插图；改了绘图脚本须重绘并目视检查受影响 PNG；改了正文、导航或构建器须重建对应站点与 PDF。若本机缺少 Chrome、可选依赖或联网条件，如实记录未执行项及原因，不得宣称完整通过。

## 2. 规则优先级、授权与变更边界

### 2.1 规则优先级

以下三项是必须同时满足的**不可妥协硬约束**：

- **遵守系统安全与数据完整边界**：不执行越权或破坏性操作，不损毁用户已有改动与 Git 历史。
- **遵守任务范围与授权边界**：授权决定可以执行哪些动作，绝不意味着可以编造事实、公式、数字或出处。
- **保证事实与数学准确**：绝不为填表、补数字或迎合语气而写入已知错误或无依据的断言。

满足上述硬约束后，质量目标按以下严格顺位权衡：

1. **原始来源可靠与结果可复现**：关键结论写明条件与一手出处；仿真标明参数、符号约定与固定随机种子。
2. **读者可理解与自然教学叙事**：将概念、直觉、不跳步推导、手算算例与失效边界融合成平实连贯的人类教材叙述，不靠段末堆砌免责短句打断阅读。
3. **跨章一致与生成物同步**：术语、符号、编号、导航与编译站点/PDF 保持同步。
4. **版式与局部润色**：图表清晰、分段得当，但不以润色改变技术含义或替代事实核查。

### 2.2 授权、不确定性与变更控制

- **工作区与范围**：修改前先查 `git status` / `git diff`，绝不覆盖他人或用户的未提交改动；范围外发现的问题仅记录路径与行号，不越界改动；未经用户明确要求，不创建外部 Issue/PR 或执行 `git commit` / `git push`。
- **不确定性处理**：草稿与评审记录可标“待核实”，但发布版 Markdown、HTML、PDF 严禁出现 `TODO`、`待补`、`链接待补` 等占位符。证据不足时给出有界的审慎结论，不删缺陷记录、不弱化门禁。
- **交叉引用与锚点契约**：修改术语、公式、图号或题号后，按**语义内容**逐一核对定义处、引用处、符号表、图注与答案，不机械按偏移加减。已发布的 `sec-x-y` 与 `sec-N` 深链是公开契约：改号前登记旧锚主题，在 `scripts/heading_aliases.py` 保留历史别名并更新正文可见节号，同时确保所有 HTML/PDF `id` 唯一。

## 3. 分级流程与审校维度

### 3.1 按风险与影响半径分级

改动行数不是唯一标准——导向矢量中一个正负号的变化就会波及全书。

| 级别 | 适用场景 | 最低流程要求 |
|---|---|---|
| **小修** | 错别字、局部标点、断链修复，不改技术结论、公式、图或结构 | 核对上下文 → 最小改动 → 检查 diff 与链接 → 按需重建受影响页面 |
| **章节级** | 修改技术推导、算例、插图、术语或章内教学顺序 | 先审阅直接上下游 → 定计划并复核一手公式 → 独占写文件 → 重算、重绘、重建并抽查 |
| **全书级** | 调整全书结构、全局统一符号与文风、升级构建链或全量审校 | 先只读审计并汇总去重缺陷表 → 严格文件互斥并行修改 → 单点协调全量构建与逐项复验 |

### 3.2 缺陷分级与十项审校维度

缺陷记录统一使用字段：`ID | 文件与行/图 | 类别 | 严重度 | 证据 | 修改方案 | 负责人 | 状态 | 验证`。严重度分为 **P0（阻断发布：构建失败/缺核心资产/数据安全风险）**、**P1（严重：核心公式/数值/单位/出处/技术结论错误）**、**P2（主要：跳步推导/缺失效边界/断链）**、**P3（轻微：局部排版与措辞）**；状态仅取 `Identified / In Scope / Modified / Verified / Deferred / Out of Scope`（发布前不得留有未闭环的 P0/P1，未验收编译成品前不得标为 `Verified`）。

审校覆盖十个维度：① 完整性 ② 逻辑顺序（零先用后定义） ③ 推导深度 ④ 公式与数值复算 ⑤ 算例与失效边界 ⑥ 图表可读性 ⑦ 结构与书签导航 ⑧ 渲染与可复现性 ⑨ 可访问性（`lang`、`alt`、`<th scope="col">`、`/StructTreeRoot`、公式 `ActualText`） ⑩ 平实教材文风。

## 4. 证据分级、引用与指标口径

### 4.1 四级证据体系

| 级别 | 来源类型 | 适用范围 | 使用要求 |
|---|---|---|---|
| **A：一手证据** | 标准规范、原始论文、官方数据集手册、锁定提交源码 | 公式来源、标准限值、算法定义、基准成绩、软件行为 | 优先使用；精确到章节、公式、表图、版本或 40 位提交哈希 |
| **B：权威综述与教材** | 经典专著、同行评议综述、大学讲义 | 共识定义、历史脉络、物理直觉与分类法 | 适于阐述概念，不替代原始基准成绩表 |
| **C：项目与厂商文档** | 仓库 README、芯片手册、应用笔记 | 特定版本参数、API、厂商声明与复现步骤 | 仅支持该项目/型号在对应版本与核实日期下的结论 |
| **D：检索线索** | 搜索摘要、博客转述、论坛帖 | 仅用于定位关键词并回溯 A～C 级原文 | **禁止**直接作为技术依据或写入参考文献 |

预印本须明示为预印本；提及挑战赛（CHiME、DNS、AEC、LOCATA、DCASE、NOTSOFAR）须绑定届次、赛道与划分。引入近年新论文须通过**四项准入门槛**：说明（1）解决旧基线何种具体失效、（2）改了哪一步数学或架构、（3）依赖什么前提、（4）如何复核或用于选型；缺两项及以上不入主节标题。

### 4.2 性能数字八要素与测量口径

凡正文或表格给出性能指标，须齐备八项信息：① 数据集与真/合成属性；② 声学条件（$f_s$、阵元/通道数、参考角色、SNR/SER/$T_{60}$）；③ 算法配置（窗长、帧移、抽头、保护间隔 $\Delta$、因果/前瞻）；④ 指标精确定义、单位与优劣方向（区分 `SI-SDR` 与 `SI-SDRi`，区分百分点与相对下降——`20% → 15%` 是降 **5 个百分点**或相对降 **25%**）；⑤ 同条件基线；⑥ 统计聚合（均值/中位数/置信区间与试验次数 $N$、失败数及固定种子）；⑦ 算力与延迟语境（实时因子 `RTF` 严格按**新增帧移时长 $H/f_s$** 计算，不得除以窗长 $N/f_s$ 或乘通道数 $M$）；⑧ 精确出处。

多场景选型须先固定权重与失败处理；置信区间跨越硬门槛或缺少实机测量时判为**证据不足**。比较时明示传播时延、群延迟与标量增益是否对齐，AEC 区分线性残差与后置 NLP 输出，多目标追踪区分集合误差（OSPA/GOSPA）与身份切换（IDSW/MOTA）。

## 5. 公式、算例、插图与零跳步教学规范

### 5.1 公式八步核验与深度数学五步展开

每条核心公式均按八步核验：① 先写物理前提；② 锁定符号与坐标约定；③ 首现即定义维度、类型与单位；④ 展开全部非平凡中间代数步；⑤ 核验量纲、矩阵形状、厄米半正定与正则项单位；⑥ 查验退化极限（$M=1$、无噪、无混响、精确匹配）；⑦ 用最小手算例与 `core/` 代码交叉复算；⑧ 按章内严格单调 `\tag{c-k}` 编号并逐一核对交叉引用。多行展示公式置于顶层，不塞入 `>` 引用块；分贝区分功率比 $10\log_{10}$ 与等阻抗幅度比 $20\log_{10}$，保留 `dB SPL`、`dBFS`、`dBm` 参考后缀。

高阶或核心算法推导统一遵循**深度数学五步展开协议**：① 物理/几何直觉（$\le 120$ 字，零未定义符号）→ ② 极小 1D/2D 手算玩具例 → ③ 零跳步 `aligned` 推导 + 退化/量纲自检 → ④ 配套直观图示导读 → ⑤ 一句话可证伪失效边界。四类算例分为**锚点手算**（全输入、代入、中间量、取整、结论与失效边界）、**辅助算例**、**工程案例**与**反例/边界算例**。

### 5.2 插图与表格规范

所有编号插图由 `scripts/make_*_figures.py` 固定随机种子生成，并遵循六项铁律：

- **单图单概念与人眼尺度**：标清坐标轴名称与单位，数字按 2～3 位有效数字呈现（全精度留存 `reports/*.json`），绝不在 PNG 图面烘焙免责底注或审计术语。
- **灰度与成品字号**：颜色配合线型/标记保证灰度打印可辨；在 A4 正文宽（~165 mm，结论字号 $\ge 7\,\mathrm{pt}$）与网页宽（~860 px，$\ge 11\,\mathrm{CSS\ px}$）下核查可读性。
- **双语图面纯净门禁**：中文图（`figures/`）严禁夹杂未翻译英文说明，英文图（`figures_en/`）经 `make_figures_en.py` 与 `quality_check_en.py` 强制零残留 CJK 与全角字符。
- **框图保真与原生表格**：系统框图与代码数据流逐信号一致（不漏 AEC 回声闭环）；表格用原生 Markdown（禁用 `matplotlib.table()` 栅格表），标清单位与 `missing / N/A / not_run`，控制宽度避免 A4 裁切。

## 6. 文风宪章、四层物理分层与全书符号宪章

### 6.1 “朴实平和、清晰易懂”文风宪章

正文、README 与图注统一采用平实克制的学术教材口吻，称“本书”或“本教程”（禁用“本报告”），中文数值范围用全角“～”（不用 ASCII `~`），小数必带前导零（`0.5`，不用 `.5`）。每段修改前执行三步自查：**删除检查**（删掉“值得注意的是”等暖场词）、**指代检查**（把模糊的“这/它”换为具体信号或矩阵）、**具体化检查**（用可观测条件与动作替代“兜底/踩坑/翻车/喂给”等黑话与伪口语）。

严格清除以下反模式：

- **防御式免责刷屏与严厉训斥**：用平实的“需要注意/建议”替代“绝不能/切勿/严禁/务必”；每章至多在章首放一处克制的 `> **适用范围与复现提示**`，不在每节与每题末尾重复免责串。
- **跳步速通词与长文本墙**：避免“立得/即得/两行证明/显然/易得”；正文散文段目标 120～260 字，消除嵌套括号 `（…（…）…）` 与超长行内括号；单段引用 $\ge 4$ 篇论文时转为对比表加选型结论。
- **机翻腔与管道泄漏**：实验对照写“对照算例/对照组”（不生硬直译为“本控制/二维控制”），测试数据写“构造算例/测试序列”（不写“夹具”），接口规范写“接口规范/接口契约”（不写“静态合同/原模块合同”）；区分*空间混叠*、*无语音*与*有限非零区间*。

### 6.2 四层物理分层与信息防越层铁律

| 层级 | 物理目录 | 承载内容 | 禁止越层 |
|---|---|---|---|
| **Layer 1：核心教材主干** | `chapters/*.md`、`chapters_en/*.md` | 物理直觉、定义约定、零跳步推导、手算例、读图导引、物理失效边界与选型依据；每章最多 1 处克制提示框 | 严禁写入 40 位 Git SHA、`#sec-u-` 哈希、裸 Python 列表矩阵、内部研究编号、`PCG64`/`STATE.npz`/`test_codes_`、完整习题解答、易变芯片料号与重复免责串 |
| **Layer 2：进阶深度与源码实录** | `deep-dives{,_en}/*.md`、`codes/chapters/ch00/research{,_en}/*.md` | 18 张按章数学急救卡、3 份高阶长推导专题手册，以及第三方仓库文件行号、张量轴序差异、上游缺陷分析与实录 CLI 复现流程 | 不反向倒灌进 Layer 1 主干正文 |
| **Layer 3：独立题解、微玩具与机器契约** | `solutions{,_en}/`、根目录 `micro_toys/`（18 个微玩具与 `real_samples/`）、`MANIFEST.json`、`SOURCES.lock.json`、`reports/*.json`、`tests/` | 360 道标准习题完整解答（36 份双语分章题解独立 `\tag{S{c}-k}` 命名空间，卷三）、听感排错速查卡、18 个纯 NumPy 动手微玩具（支持真实 WAV 实跑），以及 SHA-256 摘要、整型 PCM 校验和与边界单测 | 机器契约与内部单测术语严禁泄漏至正文与图面 |
| **Layer 4：活体生态年鉴** | `ecosystem/` | 季度滚动更新的挑战赛历、音频芯片料号、七类终端 BOM、2026 标准版次与开源参考仓状态 | 不进入便携三卷精装印刷 PDF，不污染 Layer 1 恒久物理主干 |

### 6.3 全书统一数学符号宪章（`N1–N10`）与物理正指数硬约定

全书统一采用前向傅里叶核 $e^{-\mathrm{j}2\pi ft}$，麦 1 位于原点 $x=0$、麦 2 位于 $+x$ 半轴、正横 $+y$ 为 $0^\circ$、正角 $\theta>0^\circ$ 朝麦 2 顺时针旋转；故 $\theta>0^\circ$ 时麦 2 更近先到（$\tau_{21}=-d\sin\theta/c<0$），远场导向矢量恒为正指数 $a_m(f,\theta)=e^{-\mathrm{j}2\pi f\tau_{m1}}=e^{+\mathrm{j}2\pi f d(m-1)\sin\theta/c}$（`chapters/`、`codes/` 与 `micro_toys/` 全局一致）。

- **N1（阵元索引）**：全书默认 **1-based**（$m=1,\dots,M$，麦 1 为参考原点）；局部 0-based 显式改用 $i=0,\dots,M-1$ 并在公式前声明（不与 $m$ 混用）。
- **N2（时域噪声与协方差）**：连续信号用 $x(t)$，离散序列用 $x[n]$、$R[l]$；传感器噪声恒记 $v_m[n]$（禁用 `n_m[n]`）；阵列空间协方差统一记 $\mathbf{R}$ 族（底噪 $\mathbf{R}_{vv}$、总干扰加噪声 $\mathbf{R}_{nn}$、观测 $\mathbf{R}_{xx}$，有限快拍加帽 $\hat{\mathbf{R}}_{xx}$）；$\mathbf{C}$ 专指 LCMV 约束矩阵（$\mathbf{C}^H\vec{w}=\vec{f}$）。
- **N3（矩阵乘积）**：`\odot` 全局唯一表示 **Hadamard 逐元素积**；`\diamond` 全局唯一表示**按列 Khatri–Rao 积**；`\otimes` 表示 Kronecker 直积。
- **N4（残余噪声谱与时变方差）**：波束输出残余噪声谱估计统一记 $\hat{\lambda}_d$；STFT 局部语音时变方差统一记 $\sigma^2_{k,\ell}$。
- **N5（STFT 唯一下标与张量）**：数学公式唯一记为 $[k,\ell]$（频点 $k$ 在前、帧 $\ell$ 在后，避免复用采样下标 $n$）；代码默认维序 `(C, F, T)`，跨模块维序见附录 A `§16.1`。
- **N6（禁用裸 $\varepsilon$，五类小量分治）**：绝对对角加载记 $\varepsilon_{\mathrm{dl}}$（简记 $\varepsilon$，MINT 记 $\varepsilon_{\mathrm{MINT}}$）、相对对角加载记 $\alpha_{\mathrm{dl}}$、NLMS 保护常数记 $\varepsilon_{\mathrm{nlms}}$、SRO 相对频偏记 $\rho_{\mathrm{sro}}$、稳健波束导向误差球半径记 $\delta_{\mathrm{err}}$。
- **N7（角频率、相干与质点振速）**：连续频率 $f$（Hz），模拟角频率 $\omega=2\pi f$（rad/s），数字角频率 $\Omega_{\mathrm{d}}=2\pi f/f_s$（rad/sample）；双耳噪声幅度平方相干度记 $\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}}$；三维声学质点振速相量记 $\vec{v}_{\mathrm{p}}$（与单位方向向量 $\vec{u}$ 解耦）。
- **N8（球谐阶数与目标函数）**：球谐展开最高阶数全书统一记 $N_{\mathrm{sh}}$（共 $(N_{\mathrm{sh}}+1)^2$ 通道；$L$ 专留给扬声器数、滤波器抽头长或快拍数）；优化代价函数统一记花体 $\mathcal{J}$（与第一类柱贝塞尔函数 $J_n$ 解耦）。
- **N9（流形矩阵与 RTF 消歧）**：阵列导向流形矩阵统一记 $\mathbf{A}$；实时因子统一记 $\mathrm{RTF}_{\mathrm{cpu}}$（严格按处理耗时除以新增帧移时长 $H/f_s$ 计算），相对传递函数向量统一记 $\vec{h}_{\mathrm{rtf}}$。
- **N10（排版与复算约定）**：虚数单位用正体 `\mathrm{j}`，实转置用 `^\top`，共轭转置用 `^H`，期望用 `\mathbb{E}[\cdot]`，列向量用 `\vec a`，矩阵用 `\mathbf R`，文字下标用 `\mathrm{...}`（禁用 `\rm`）。仅用 `$` / `$$` 定界符（禁用 `\(...\)` / `\[...\]`），严禁反引号包裹公式、严禁公式内混入中文标点，章内 `\tag{c-k}` 从 `1` 严格连续递增，NumPy 共轭转置恒写 `A.conj().T`。

## 7. 验证矩阵与发布门禁

| 改动类型 | 必做验证 | 通过标准 |
|---|---|---|
| 正文、术语与链接 | 通读上下文；运行 `style_lint.py --strict --layer1-audit`（中英）与 `language_bars.py --check` | 零硬门禁违规、零断链、零占位符、中英顶栏与标题/公式号一致 |
| 公式、手算与微玩具 | 独立复算；查量纲、正指数/共轭约定、退化极限与 `test_codes*.py` / `test_micro_toys*.py` | 中间步可复算，符号符合 N1–N10，与 `core/` 及 `micro_toys/` 数值吻合 |
| 绘图脚本 | 重绘受影响中英 PNG 并按成品宽度目视检查 | 确定性可复现，无裁切遮挡，中英图面语言纯净且 `SourceScriptDigest` 通过 |
| 站点与三卷 PDF | 重建 `site/`、`site_en/` 与便携三卷（`--volumes`）/合订本 PDF；运行 `frontend_check.py --ci --require-all`、`quality_check.py` 与 `quality_check_en.py` | 零报错退出，站内交互数据对称，三卷单卷 `< 25 MiB`（合订本 `< 50 MiB`）且打印缩尺 `0.7500`（`< 0.74` 阻断），书签、公式、表格与分页抽查通过 |
| 构建脚本与依赖 | 运行受影响构建及 `unittest discover` / `run_portable_ci.py` | 零意外文件变动与依赖漂移，测试期望独立于被测函数 |

当前发布的合订目录基线为：PDF 的 21 个章级、184 个节级、704 个子节级书签，共 909 个大纲项。当前完整构建的核心结构基线由构建器与门禁脚本显式锁定：**304+304 张双语编号 PNG**（含 `fig01`–`fig87` 数值/实验图、`fig88`–`fig126` 概念图、`fig127`–`fig180` 教学直觉图、`fig181`–`fig220` 2.0 直觉图、`fig221`–`fig262` 42 张工程流程图、`fig263`–`fig292` 30 张原论文重绘图与 `fig293`–`fig304` 12 张 CC BY 4.0 原论文官方原图）+ **双语房间图**（`fig_room_results_zh.png` / `fig_room_results_en.png`）、**7 个离线真实音频浏览器交互实验室**（含 `separation-lab` 与 `assets/readme/lab/real_audio/` 27 WAV / 23 条目 / 8.33 MiB）、**18 个纯 NumPy 微玩具**（`micro_toys/`，含 `_real_audio.py` 与 `real_samples/` 8 WAV / 1.81 MiB）、**16 组 66 轨零 Oracle 真实音频听诊室 v3**（`assets/real_audio_clinic_v3/`，13.02 MiB，保留旧版 `assets/real_audio_clinic/` 12 组 53 段兼容），以及**每语种 64 个静态站点 HTML**（21 篇主干正文 + 8 个旧路径兼容页 + 7 个研究页 + 5 篇 `deep-dives/` + 20 篇 `solutions/` + 1 篇 `micro_toys/` 索引 + 2 篇 `ecosystem/`）。中英站内交互数据保持对称：`i18n/{zh,en}.json` 各 **320** 条叶子键、`audio_index.json` 各 **35 套清单 / 406 条音轨**，`glossary_{zh,en}.json`（含 `N1–N10` 符号宪章）与 `search_index_{zh,en}.json` 由构建器实时生成并由门禁核验双语对称；36 份双语分章题解统一使用独立 `\tag{S{c}-k}` 命名空间，与正文 `\tag{c-k}` 隔离零撞号。双语 PDF（含 `--volumes` 便携三卷精装：卷一基础与核心 / 卷二工程与专题 / 卷三独立习题全解与速查，单卷严格 `< 25 MiB`；按需单册合订本 `< 50 MiB`）正常名义打印缩尺基准为 **`0.7500`**（`< 0.74` 阻断）；精确页数、字节体积与语义公式数以当次构建日志和门禁实测为准，禁止在正文或本规范中硬编码。门禁绝不从待检产物反推期望值；PDF 书签须通过 HTML 标题 `id` 对应的命名目标核验页码与坐标，同时检查空页/近空白页、正文缩放比与公式 `ActualText` 绑定。

数值单元测试的期望值须来自手算、解析边界或独立实现，不得由被测函数自产自验；实数接口须在类型转换前拒绝复数输入，并覆盖溢出缩放、厄米半正定与加载正定区分、零能量、秩亏、全缺测及边界角度等退化情形。

## 8. 工程纪律、许可与资产契约

### 8.1 双重许可与上游供应链边界

- **双重许可**：本仓库原创代码、脚本与测试采用 **MIT 许可证**（[`LICENSE`](LICENSE)），原创正文、研究手册与原创教学插图（`fig01`～`fig292`）采用 **CC BY-NC-SA 4.0**（[`LICENSE-DOCS`](LICENSE-DOCS)）。第三方改编片段（`NumpyOnlineWPE011`、本地 `mathjax-3.2.2/`）、12 组 CC BY 4.0 原论文官方原图（`fig293`～`fig304`，锁定于 `scripts/PAPER_FIGURES.lock.json` 并在 `THIRD_PARTY.md` 逐一署名）、公开数据集（DEMAND CC BY-SA 3.0、LOCATA ODC-By 1.0，以及真实音频听诊室 `assets/real_audio_clinic/` 选用的 AISHELL-3 Apache-2.0、LibriSpeech CC BY 4.0、OpenSLR SLR28 Apache-2.0、SADIE II Apache-2.0）及 Git 忽略的 `_downloads/` 上游工作区**绝不重新许可**，严格保留各自原始条款。
- **环境与依赖**：主环境 `.venv` 仅固定 `requirements.txt`（`numpy`、`matplotlib`、`Markdown`、`pypdf`、`pillow`、`fonttools`）；可选依赖（`scipy`、`pyroomacoustics==0.10.0`、FFTW）一律装在隔离临时环境，不污染 `.venv`。前端语法与实验室导出校验依赖 Node.js（CI 固定 Node 20，用于 `frontend_check.py` 的 `node --check` 与 `assets/readme/lab/export-lab.mjs --check`）。正式 PDF 封面日期用 `--build-date YYYY-MM-DD` 或 `SOURCE_DATE_EPOCH` 固定。
- **上游锁表与审计边界**：`COVERAGE*.md` 中每个方法仅落入四种互斥状态之一（`本仓库可运行基线 / 外部参考实现 / 原理索引 / 明确排除`）。Git 上游在 `SOURCES.lock.json` 中固定官方 HTTPS、40 位提交与代码许可（32 条稀疏排除规则由 `fetch_upstreams.py` 执行），非 Git 归档独立记录于 `ARCHIVE_SOURCES.lock.json`；`--verify --report` 离线生成状态且如实保留 `source_selection_mismatch` 与本地修改失败，绝不手改通过或覆写 `_downloads/`。获取工具须清除外层 Git 环境变量，代码/权重/数据许可分开核对，审计报告写入 `*_current.json` 而不改写历史报告。

### 8.2 练习、音频、追踪与 TeX 源卫生

- **360 道稳定练习 ID 与 38 个双轨 CLI 契约**：严禁跨章移动或删改 `E00-01`～`E17-13` ID（分层统一原地标注）；新增练习不增加 388 行算法统计，导入模块不得触发实验、写盘或联网。状态型练习明示时间单位、块长、更新时刻与冻结语义；词元评分强制显式有序词元序列。全书 **38 个**全五模式双轨练习 CLI（35 个经 `run_chapter_cli` / `cli_summary` 统一封装 + 3 个扩展参数入口 `ch00.chapter00_exercises`、`ch04.doa_resolution_trials`、`ch15.chapter15_exercises`），连同 `ch00.quickstart_two_mic` 共 **39 个** `--en` 双语入口，均须保证 `--en` 与 `--list --en` 输出零 CJK 与全角字符、`--json` 严格有限序列化，且非 TTY 下默认打印简洁摘要表（`ch02_05_baselines` / `ch06_09_baselines` 另支持 `--json`）。
- **音频资产与实测锁定**：所有 283 段发布 WAV 按比较组共用显式导出增益，禁止逐文件峰值归一化；解析期望、浮点分量与读回 `PCM16` 整数指标（`E`、`D`、`E/D`）分栏记录；所有 `--check` 必须严格只读；HTML `<audio>` 禁用自动播放并提示调低音量。`codes/chapters/ch02/real_audio/` 严格维持 8 个普通成员；`codes/chapters/ch10/examples/macbook_audio_latency/` 保持 `sha256.txt` 原字节完整。
- **追踪时刻与圆周统计**：严格区分 `state_time`、`measurement_time` 与帧末数据可用时刻，防止重复外推；圆周残差卷绕至 $[-180^\circ, 180^\circ)$，合成长度归零时报无定义，粒子似然平移不复活零先验权重，混合方差计入分量均值间散布，区分 PHD 强度质量、基数分布与存在概率。
- **TeX 与 Markdown 源卫生**：替换字符串时防范宿主语言反斜杠转义（`\a`、`\t`、`\r`、`\b`）损坏 `\approx`、`\tau`、`\rho`、`\beta`；禁止正文出现除 `\n`、`\r`、`\t` 外的 C0/DEL 字符；无缩进 `$$` 展示公式块后的正文段落禁止误加 4 空格缩进（防止被解析为 `<pre><code>` 并跳过 MathJax）；围栏代码块与展示公式须顶格书写，避免列表内缩进围栏代码块让 `#` 注释逃逸成假 `<h1>`；LaTeX 矩阵或多行公式中 `\\` 换行后紧跟 `(` 时须加空格（写作 `\\ (`）避免误触发 `\(` 检查；浏览器视觉抽检须在每次滚动后等待布局与字体绘制完成。

### 8.3 新协作 Agent 接手红线（防“好心办坏事”）

- **读者定位与多轮收敛闭环**：全书面向仅具大学微积分、实线性代数与基础概率的本科生/研一初学者，坚持**由浅入深、越深越细**（复变函数及之后的高阶数学均须配本科复习、几何直觉、零跳步推导、手算例与失效边界，以自然教材叙事写出，禁用机械四段打分标签）；章节或全书级改动必须经**多轮独立只读对抗复查**并返工至 **`0 P0 / 0 P1`** 收敛，再跑 `style_lint.py --strict --layer1-audit`（中英）、`frontend_check.py --ci --require-all` 与 `run_portable_ci.py --simulate-portable`。
- **禁止改动 5 份 SHA 锁定审计脚本的 `ROOT / 'reviews'`**：虽然 `reviews/` 已删，但 `ch12/examples/audit_{upstream_imaging,damas_author}_contracts.py`、`ch13/examples/audit_upstream_distributed_contracts.py`、`appendix_a/examples/audit_upstream_solver_contracts.py` 与 `appendix_b/examples/audit_tac_contracts.py` 中的禁写根校验已绑定于提交的 `*_current.json` 脚本 SHA-256，切勿删改。
- **PDF 末章 `<p>`、正文禁链旧别名与非标题锚点 `titles` 登记**：合订本末篇 `18_appendix-advanced-math.md`（中英）在 `---` 与页脚前必须以普通 `<p>` 段落收尾，供 `build_pdf*.py` 挂载“全书完 / End of Monograph”；正文交叉链接禁止指向会落入内联 `<span class="anchor-alias">` 的旧顺序别名（如 `00_overview.md#sec-6`），否则 Chrome 打印 PDF 命名目标会因坐标偏差阻断构建。正文引用非标题、非练习 ID 的内部锚点（如图锚点或自定义卡片锚点）时，须在 `scripts/build_pdf.py` 与 `scripts/build_pdf_en.py` 的 `titles` 字典同步登记，且文案与源图 `alt` 或目标标题逐字一致。
- **PDF `0.7500` 打印缩尺与 `pdf_math.js` 防线**：超宽单行展示公式应拆分为多行 `aligned`；`build_pdf.py` 为 `>= 7` 列的宽表启用紧凑样式并在打印缩尺 `< 0.74` 时阻断构建（正常基准 `0.7500`）；`scripts/pdf_math.js` 须保持 `repeatTableHeaderMath` 在宽表检测之前执行，对超宽带 `\tag` 公式强制设置 `min-width: 0 !important`（覆写 MathJax 默认最小宽度）并用 `!important` 缩小字号，同时限制 `<pre>` 宽度以防撑大页面导致缩尺异常。
- **前端与离线零外链门禁**：改动 `scripts/i18n/*.json`、`scripts/site_assets/*`、`scripts/build_site_data.py`、`scripts/serve_site.py` 或 7 个浏览器实验室（含 `separation-lab`）后，必跑 `frontend_check.py --ci --require-all`、`scripts/labs/build_labs.py --check` 与 `node assets/readme/lab/export-lab.mjs --check`，保证语法校验、双语词条对齐与离线零外链。
- **英文图翻译表与体积预算**：改动 `scripts/figure_en_translations.json` 会令前 126 张英文图（图 1～126）的 `TranslationTableSHA256` 失效，须全量运行 `make_figures_en.py`（图 127～180 由 `make_pedagogy_figures.py --lang both`、图 181～220 由 `make_v2_intuition_figures.py --lang both`、图 221～262 由 `v3_flowcharts_part1..4.py --lang both`、图 263～292 由 `v3_paper_redraws_part1..3.py --lang both`、图 293～304 由 `fetch_ccby_paper_figures.py`、双语房间图 `fig_room_results_{zh,en}.png` 由 `redraw_room_results.py --export-bilingual` 原生双语生成，均不依赖该翻译表；同时保持概念图、教学图与 v3 插图 256 色量化，确保三卷精装单卷 `< 25 MiB`、单册合订本 `< 50 MiB`）。
- **结构变动原子同步与受限沙箱边界**：调整章数、节/子节数或研究页数时，须同步 `chapter_numbering.json`、`heading_aliases.py`、`chapter_anchors.py`、`build_{site,pdf}{,_en}.py`、`build_site_data.py`、`scripts/i18n/{zh,en}.json`、`publication_dependencies_en.py`、`quality_check{,_en}.py`、`AGENTS*.md` 书签基线、`README*.md` 统计句、`.github/workflows/pages.yml`、受影响单测及 `language_bars.py`。无本机 Chrome 权限的沙箱可完成正文、插图、站点、`build_pdf*.py --html-only` 与 `run_portable_ci.py --simulate-portable`，但最终 PDF 打印及稀疏页抽检须在具备本机 Chrome 权限的宿主环境执行。

## 9. 完工交付格式

完工汇报按以下顺位精炼呈现（未涉及项省略）：

1. **结果摘要**：2～3 句说明完成了什么及是否存在未决项；
2. **按主题汇总改动**：改动对象、原因与影响；
3. **文件清单**：可点击的源文件与生成物路径；
4. **验证结果**：实跑命令与通过/失败/未执行结果（不写笼统的“已测试”）；
5. **未验证项与风险**：缺少的工具或条件及复跑命令；
6. **一手来源**：仅在引入外部文献或标准时列出。
