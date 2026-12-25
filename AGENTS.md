# AGENTS.md — 本仓库的长期协作规范

🌐 **简体中文** ｜ [English](AGENTS_EN.md)

> 每次修改本仓库前先通读本文件。本文件规定内容质量、数学与实验规范、工程边界及验证方式。
> 规则发生冲突时，按第 2.1 节的优先级处理，不要机械执行低优先级条款。

## 1. 项目定位与文件地图

### 1.1 教程定位与教学承诺

本项目是一套中英双语开源系统教材《麦克风阵列信号处理：从入门到工业实践》，服务于初学者、研究者与音频系统工程师。全书从数学与信号分析预备（第 0 章）与多麦物理直觉（第 1 章）出发，依次深入声源定位（DOA）、波束形成、声学回声消除（AEC）、盲去混响（WPE）、语音分离与声源追踪六大核心任务，再衔接实时工程实现、系统选型与验收，以及声学成像、分布式无线阵列、空间可穿戴阵列和条件目标提取四篇扩展专题。

每章正文均同时交付四项内容：

1. **准确的定义与物理直觉**；
2. **不跳关键步骤的完整推导**；
3. **可纸笔复算并配有纯 NumPy 代码的数字算例**；
4. **明确的适用前提、物理失效边界与工程选型依据**。

导读后先以 15 分钟入门前哨（`00a_quickstart.md`）建立两麦直觉；完整的预备数学推导与 16 道基础练习集中在第 0 章（`00_math-foundations.md`），全局符号总表、中英术语词典与数值陷阱集中在附录 A（`16_appendix-symbols-math.md`），学习路线、排错表与综合练习集中在附录 B（`17_appendix-guide.md`），按需查阅的高阶数学工具集中在附录 C（`18_appendix-advanced-math.md`）。

### 1.2 源文件与生成物分类表

修改前先判断文件属于**权威源文件**还是**衍生生成物**。生成物出现问题时，必须修改对应源文件或构建脚本并重新生成，不得直接手改 PNG、WAV、HTML、PDF 或清单 JSON。

| 资产类别 | 权威路径与产物 | 作用 | 修改与核验规则 |
|---|---|---|---|
| **双语正文源** | `chapters/*.md`、`chapters_en/*.md` | 导读、入门前哨、16 章正文（第 0～15 章，含 4 篇扩展专题）与 3 篇附录（共 21 篇） | 中英同步修改；核对跨章链接、标题层级与 `\tag` 一致性 |
| **教学代码与练习核** | `codes/chapters/{ch00..ch15,appendix_a,appendix_b}/` | 共享数值核按首讲章节唯一归档；`ch00/` 含第 0 章数学核、跨章练习与全书索引 | 只改唯一真实实现，同步测试、`COVERAGE*.md` 与正文；详细索引见 [`codes/chapters/README.md`](codes/chapters/README.md) |
| **共享 I/O 原语与顶栏** | `codes/chapters/ch00/io_contracts.py`、`scripts/language_bars.py` | 父链与普通文件成员校验、严格有限 JSON、原子替换；维护 74 份（37 对）中英配对 `🌐` 顶栏 | 新增或改名配对文档后运行 `language_bars.py` 同步，勿手写顶栏；`io_contracts.py` 改动须更新绑定清单摘要 |
| **合成音频资产** | `codes/chapters/ch00/audio/MANIFEST.json`、各章 `audio/` 与 30 套独立 `*_audio/` | 主清单 27 组 109 WAV + 30 套独立合成 170 WAV（含 29 套常规 152 WAV 与第 30 套附录 B 房间仿真 18 WAV，及 `ch08/gss_audio/STATE.npz`），共 279 个合成 WAV | 同组共用显式导出增益，禁止手改单个 WAV；`--check` 严格只读重放；清单见 [`codes/chapters/README.md#audio-inventory`](codes/chapters/README.md#audio-inventory) |
| **真实录音与实机实测** | `codes/chapters/ch02/real_audio/`、`ch10/examples/macbook_audio_latency/`、`assets/readme/cases/locata/`、`assets/real_audio_clinic/`、`scripts/fetch_real_audio_sources.py` | DEMAND 10 s 摘录与派生（4 WAV，CC BY-SA 3.0）；MacBook Air 实测归档；LOCATA 首页 4 WAV（ODC-By 1.0）；真实音频听诊室 12 组 53 段 WAV + 53 张 WebP（AISHELL-3 / LibriSpeech / OpenSLR SLR28 / SADIE II，20 个外部缓存源中 17 已用 + 3 保留：`hrir_060` / `hrir_330` / `rir_medium_8ch`） | **`ch02/real_audio/` 严格锁定 8 个普通文件**，不得增删成员；`macbook_audio_latency/` 保持 `sha256.txt` 原字节不动；`assets/real_audio_clinic/` 由 `make_real_audio_clinic.py --check` 只读核验；署名与数据许可随站分发 |
| **房间仿真封存资产** | `codes/chapters/appendix_b/room_audio/` | 18 个白噪声房间 WAV（即上行 30 套独立合成中的第 30 套）、`ROOM_RESULTS.png`、`RESULTS.json` 与清单（严格 21 个普通成员） | 仅在隔离的 `pyroomacoustics==0.10.0` 环境输出到新目录后核验更新；常规验证用 `check_room_assets.py` 只读核查 |
| **上游锁表、研究与审计** | `codes/chapters/ch00/{SOURCES,ARCHIVE_SOURCES}.lock.json`、`*STATUS.json`、`source_snapshots/`、`research{,_en}/`、各章 `reports/` | 129 个 Git 源 + 2 个归档源的锁定索引、7 篇双语源码研究页（导读 + 6 篇手册）与接口审计报告 | 仅记录官方权威源与 40 位提交哈希；新审计仅写 `*_current.json`，**历史报告保持原字节不可覆盖**；详见 [`research/04_source_reproduction.md`](codes/chapters/ch00/research/04_source_reproduction.md) |
| **绘图脚本与编号插图** | `scripts/make_figures.py` + 13 个 `scripts/make_*_figures.py`（共 14 个制图入口，配合委托子模块 `plot_style.py`、`concept_figures_part1..3.py`、`pedagogy_figures_part1..4.py`）、`make_figures_en.py` → `figures/`、`figures_en/`、35 份 `figure*.json` | 中英各 180 张编号 PNG（含图 88～126 概念图解与图 127～180 教学直觉图）及 35 份绑定数值报告 | 修改绘图源后重绘并核验 `SourceScriptDigest` 与中英图面；严禁手改 PNG；完整映射见 [`scripts/README.md`](scripts/README.md) |
| **首页、实验与本地公式** | `scripts/course_home{,_en}/`、`assets/readme/lab/`、`scripts/labs/`、`scripts/site_assets/`、`scripts/i18n/{zh,en}.json`、`scripts/inline_layout.js`、`scripts/pdf_math.js`、`scripts/vendor/mathjax-3.2.2/` | 导出 `assets/readme/course-intro{,-en}.html` 与封面 SVG；6 个浏览器交互声学实验室（另附 3 段独立演示 WAV）；站点前端资源与双语词条（各 245 键）；PDF 公式排版脚本与离线 MathJax 3.2.2 + SRE 4.0.6 | 修改首页后运行 `export_portable.py` 同步导出；修改专题实验室后运行 `scripts/labs/build_labs.py` 打包并 `--check`；修改前端资源与 `i18n` 后运行 `frontend_check.py --ci --require-all`；`mathjax-3.2.2/` 保持原字节与 Apache-2.0 许可 |
| **构建器与发布门禁** | `scripts/build_{site,pdf}{,_en}.py`、`build_site_data.py`、`serve_site.py`、`make_real_audio_clinic.py`、`publication_dependencies_en.py`、`quality_check{,_en}.py`、`frontend_check.py`、`style_lint.py`、`run_portable_ci.py`、`heading_aliases.py`、`chapter_identity.py` 等 | 编译中英静态站点与交互数据包、提供本地 HTTP `206` 预览、构建并核验真实音频听诊室、编译 A4 标签化 PDF、运行双语发布与前端门禁、文风审计、跨平台 CI 并维护历史锚点 | 共享脚本改动会使站点与 PDF 源摘要同时失效，须同步重建；详见 [`scripts/README.md`](scripts/README.md) |
| **编译站点与合订本** | `site/**`、`site_en/**`、`site{,_en}/assets/`、`dist/combined*.html`、`dist/microphone-array-tutorial*.pdf` | 中英各 36 个 HTML（21 篇正文 + 8 兼容旧页 + 7 研究页）、交互数据包（`audio_index.json` 34 清单 340 条音轨、`glossary_{zh,en}.json` 79 符号 + 173 术语、`search_index_{zh,en}.json` 3,039 条及 `i18n_{zh,en}.js`）、staged 音频与双语 A4 PDF | 衍生生成物，禁止手改；两份 PDF 均强制 `< 50 MiB`（中文 34.82 MiB / 1,667 页、英文 35.30 MiB / 1,889 页） |
| **仓库入口与索引文档** | `README*.md`、`AGENTS*.md`、`scripts/README*.md`、`codes/chapters/README*.md`、`COVERAGE*.md`、`THIRD_PARTY*.md`、`upstream/README*.md` | 读者入口、协作规范、覆盖矩阵、第三方许可与工具链说明 | 章节、练习、插图或锁表总数变动时同步更新各处计数与链接 |

> **章号与历史 PDF 主题身份**：入门前哨（`00a_quickstart.md`）位于导读之后；第 0 章（`00_math-foundations.md`）使用 `E00` 与式 `(0-k)`；第 12～15 章为扩展专题 Ⅰ～Ⅳ（`E12`～`E15`）；第 16～18 章为附录 A/B/C（`E16`～`E17`、式 `(18-k)`）。为保持导读 `ch-0` 及已发布 PDF 命名目标稳定，`scripts/chapter_identity.py` 与 `chapter_numbering.json` 固定主题身份（第 0 章 `ch-18`、入门前哨 `ch-19`、附录 C `ch-20`、第 12～15 章 `ch-14`～`ch-17`、附录 A/B `ch-12`/`ch-13`），并生成 8 个旧路径兼容 HTML 页面与历史片段别名。

### 1.3 高频构建与核验命令

所有命令均在仓库根目录使用 `.venv` 执行：

```bash
# 1. 运行第 0 章数学基础与跨章基线、教学代码单元测试
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
.venv/bin/python -m unittest discover -s tests -p 'test_codes*.py' -v

# 2. 只读核验真实录音、房间封存资产、听诊室、实验室打包与离线首页导出
.venv/bin/python codes/chapters/ch02/examples/prepare_real_recordings.py --check
.venv/bin/python -m codes.chapters.appendix_b.examples.check_room_assets
.venv/bin/python scripts/make_real_audio_clinic.py --check
.venv/bin/python scripts/labs/build_labs.py --check
node assets/readme/lab/export-lab.mjs --check
.venv/bin/python scripts/course_home/export_portable.py --check
.venv/bin/python scripts/course_home_en/export_portable.py --check

# 3. 按需重生插图（主图、概念图、前 126 张英文图 + 原生双语教学图 127～180；全部 14 个入口见 scripts/README.md）
.venv/bin/python scripts/make_figures.py
.venv/bin/python scripts/make_concept_figures.py
.venv/bin/python scripts/make_figures_en.py
.venv/bin/python scripts/make_pedagogy_figures.py --lang both

# 4. 构建中英静态站点与标签化 A4 PDF（正式版加 --build-date YYYY-MM-DD）
.venv/bin/python scripts/build_site.py && .venv/bin/python scripts/build_site_en.py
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

## 6. 文风宪章、三层分流与全书符号基准

### 6.1 “朴实平和、清晰易懂”文风宪章

正文、README 与图注统一采用平实克制的学术教材口吻，称“本书”或“本教程”（禁用“本报告”），中文数值范围用全角“～”（不用 ASCII `~`），小数必带前导零（`0.5`，不用 `.5`）。每段修改前执行三步自查：**删除检查**（删掉“值得注意的是”等暖场词）、**指代检查**（把模糊的“这/它”换为具体信号或矩阵）、**具体化检查**（用可观测条件与动作替代“兜底/踩坑/翻车/喂给”等黑话与伪口语）。

严格清除以下反模式：

- **防御式免责刷屏与严厉训斥**：用平实的“需要注意/建议”替代“绝不能/切勿/严禁/务必”；每章至多在章首放一处克制的 `> **适用范围与复现提示**`，不在每节与每题末尾重复免责串。
- **跳步速通词与长文本墙**：避免“立得/即得/两行证明/显然/易得”；正文散文段目标 120～260 字，消除嵌套括号 `（…（…）…）` 与超长行内括号；单段引用 $\ge 4$ 篇论文时转为对比表加选型结论。
- **机翻腔与管道泄漏**：实验对照写“对照算例/对照组”（不生硬直译为“本控制/二维控制”），测试数据写“构造算例/测试序列”（不写“夹具”），接口规范写“接口规范/接口契约”（不写“静态合同/原模块合同”）；区分*空间混叠*、*无语音*与*有限非零区间*。

### 6.2 三层信息分流铁律

| 层级 | 位置 | 承载内容 | 禁止越层 |
|---|---|---|---|
| **Layer 1：教科书正文** | `chapters/*.md`、`chapters_en/*.md` | 物理直觉、定义约定、零跳步推导、手算例、读图导引、物理失效边界与选型依据；每章最多 1 处克制提示框 | 严禁写入 40 位 Git SHA、`#sec-u-` 哈希、裸 Python 列表矩阵、内部研究编号、`PCG64`/`STATE.npz`/`test_codes_`、极端 `float64` 指数测试与重复免责串 |
| **Layer 2：源码与实录手册** | `codes/chapters/ch00/research{,_en}/*.md` | 第三方仓库文件行号、张量轴序差异、上游缺陷分析、真实录音切片参数与完整 CLI 复现流程 | 不反向倒灌进教科书正文 |
| **Layer 3：机器契约与单测** | `MANIFEST.json`、`SOURCES.lock.json`、`reports/*.json`、`tests/` | SHA-256 摘要、整型 PCM 校验和、`source_selection_mismatch`、普通成员计数、溢出与退化单测 | 严禁泄漏至正文与图面 |

### 6.3 全书统一数学符号基准（`N1–N7`）

- **N1（阵元索引）**：全书默认 **1-based**（$m=1,\dots,M$）；仅几何级数、DFT、UCA 及第 3 章坐标/格点/协同阵允许显式声明 **0-based**（$m=0,\dots,M-1$）。
- **N2（时域噪声与协方差）**：连续信号用 $x(t)$，离散序列用 $x[n]$、$R[l]$；加性噪声恒记 $v_m[n]$（禁用 `n_m[n]`）；协方差严格区分传感器底噪 $\mathbf{R}_{vv}$ 与总干扰加噪声 $\mathbf{R}_{nn}$（有限快拍加帽 $\hat{\mathbf{R}}_{xx}$），并与标量互相关 $R_{x_1x_2}(\tau)$ 区分。
- **N3（矩阵乘积）**：`\odot` 全局唯一表示 **Hadamard 逐元素积**；`\diamond` 全局唯一表示**按列 Khatri–Rao 积**。
- **N4（残余噪声谱估计）**：统一记 $\hat{\lambda}_d$。
- **N5（STFT 下标）**：数学公式统一记 $[k,\ell]$ 或 $(k,\ell)$（避免复用采样下标 $n$）；代码张量维序记录于附录 A `§16.1`。
- **N6（对角加载）**：绝对对角加载统一记 $\varepsilon$；相对对角加载统一记 $\alpha_{\mathrm{dl}}$。
- **N7（频率与排版）**：连续频率 $f$（Hz），模拟角频率 $\omega=2\pi f$（rad/s），离散数字角频率 $\Omega_{\mathrm{d}}=2\pi f/f_s$（rad/sample）。虚数单位用正体 `\mathrm{j}`，实转置用 `^\top`，共轭转置用 `^H`，期望用 `\mathbb{E}[\cdot]`，列向量用 `\vec a`，矩阵用 `\mathbf R`，文字下标用 `\mathrm{...}`（禁用 `\rm`）。仅用 `$` / `$$` 定界符（禁用 `\(...\)` / `\[...\]`），严禁反引号包裹公式、严禁公式内混入中文标点，章内 `\tag{c-k}` 从 `1` 严格连续递增。

## 7. 验证矩阵与发布门禁

| 改动类型 | 必做验证 | 通过标准 |
|---|---|---|
| 正文、术语与链接 | 通读上下文；运行 `style_lint.py --strict --layer1-audit`（中英）与 `language_bars.py --check` | 零硬门禁违规、零断链、零占位符、中英顶栏与标题/公式号一致 |
| 公式与手算例 | 独立复算；查量纲、共轭、退化极限与对应单元测试 | 中间步可复算，符号符合 N1–N7，与 `core/` 数值吻合 |
| 绘图脚本 | 重绘受影响中英 PNG 并按成品宽度目视检查 | 确定性可复现，无裁切遮挡，中英图面语言纯净且 `SourceScriptDigest` 通过 |
| 站点与合订本 | 重建 `site/`、`site_en/` 与两份 PDF；运行 `frontend_check.py --ci --require-all`、`quality_check.py` 与 `quality_check_en.py` | 零报错退出，站内交互数据对称，两份 PDF `< 50 MiB` 且打印缩尺 `0.7500`（`< 0.74` 阻断），书签、公式、表格与分页抽查通过 |
| 构建脚本与依赖 | 运行受影响构建及 `unittest discover` / `run_portable_ci.py` | 零意外文件变动与依赖漂移，测试期望独立于被测函数 |

当前完整构建的独立发布基线由 `scripts/quality_check.py` 显式常量锁定：**180 张编号 PNG** + **1 张附录 B 房间补图**、**36 个站点页面**（21 个当前教程页 + 8 个旧路径兼容页 + 7 个研究页），以及 **PDF 的 21 个章级、178 个节级、861 个子节级书签，共 1060 个大纲项**。中英站内交互数据保持对称基数：`i18n/{zh,en}.json` 各 **245** 条叶子键、`audio_index.json` 各 **34 套清单 / 340 条音轨**、`glossary_{zh,en}.json` 各 **79 符号 + 173 术语**、`search_index_{zh,en}.json` 各 **3,039** 条（6 类实体 / 7 个过滤标签）。双语 PDF 正常名义打印缩尺基准为 **`0.7500`**（`< 0.74` 阻断；实测中文约 `0.7467`、英文 `0.7500`），当前发布规模为中文 `34.82 MiB / 1,667 页`（`43,040` 个语义公式）与英文 `35.30 MiB / 1,889 页`（`41,940` 个语义公式）。门禁绝不从待检产物反推期望值；PDF 书签须通过 HTML 标题 `id` 对应的命名目标核验页码与坐标，同时检查空页/近空白页、正文缩放比与公式 `ActualText` 绑定。

数值单元测试的期望值须来自手算、解析边界或独立实现，不得由被测函数自产自验；实数接口须在类型转换前拒绝复数输入，并覆盖溢出缩放、厄米半正定与加载正定区分、零能量、秩亏、全缺测及边界角度等退化情形。

## 8. 工程纪律、许可与资产契约

### 8.1 双重许可与上游供应链边界

- **双重许可**：本仓库原创代码、脚本与测试采用 **MIT 许可证**（[`LICENSE`](LICENSE)），原创正文、研究手册与教学插图采用 **CC BY-NC-SA 4.0**（[`LICENSE-DOCS`](LICENSE-DOCS)）。第三方改编片段（`NumpyOnlineWPE011`、本地 `mathjax-3.2.2/`）、公开数据集（DEMAND CC BY-SA 3.0、LOCATA ODC-By 1.0，以及真实音频听诊室 `assets/real_audio_clinic/` 选用的 AISHELL-3 Apache-2.0、LibriSpeech CC BY 4.0、OpenSLR SLR28 Apache-2.0、SADIE II Apache-2.0）及 Git 忽略的 `_downloads/` 上游工作区**绝不重新许可**，严格保留各自原始条款。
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
- **前端与离线零外链门禁**：改动 `scripts/i18n/*.json`、`scripts/site_assets/*`、`scripts/build_site_data.py`、`scripts/serve_site.py` 或 6 个浏览器实验室后，必跑 `frontend_check.py --ci --require-all`、`scripts/labs/build_labs.py --check` 与 `node assets/readme/lab/export-lab.mjs --check`，保证语法校验、双语词条对齐与离线零外链。
- **英文图翻译表与体积预算**：改动 `scripts/figure_en_translations.json` 会令前 126 张英文图（图 1～126）的 `TranslationTableSHA256` 失效，须全量运行 `make_figures_en.py`（图 127～180 由 `make_pedagogy_figures.py --lang both` 原生双语生成，不依赖该翻译表；同时保持概念图与教学图 256 色量化，确保双语 PDF 均 `< 50 MiB`）。
- **结构变动原子同步与受限沙箱边界**：调整章数、节/子节数或研究页数时，须同步 `chapter_numbering.json`、`heading_aliases.py`、`chapter_anchors.py`、`build_{site,pdf}{,_en}.py`、`build_site_data.py`、`scripts/i18n/{zh,en}.json`、`publication_dependencies_en.py`、`quality_check{,_en}.py`、`AGENTS*.md` 书签基线、`README*.md` 统计句、`.github/workflows/pages.yml`、受影响单测及 `language_bars.py`。无本机 Chrome 权限的沙箱可完成正文、插图、站点、`build_pdf*.py --html-only` 与 `run_portable_ci.py --simulate-portable`，但最终 PDF 打印及稀疏页抽检须在具备本机 Chrome 权限的宿主环境执行。

## 9. 完工交付格式

完工汇报按以下顺位精炼呈现（未涉及项省略）：

1. **结果摘要**：2～3 句说明完成了什么及是否存在未决项；
2. **按主题汇总改动**：改动对象、原因与影响；
3. **文件清单**：可点击的源文件与生成物路径；
4. **验证结果**：实跑命令与通过/失败/未执行结果（不写笼统的“已测试”）；
5. **未验证项与风险**：缺少的工具或条件及复跑命令；
6. **一手来源**：仅在引入外部文献或标准时列出。
