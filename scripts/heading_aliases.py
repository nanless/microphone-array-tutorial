"""历史标题锚：章节重排后仍指向原来的教学主题。

键是旧版发布过的片段，值是当前标题片段。改版前的序号别名由固定
清单保存；语义编号和无编号标题摘要的少量变化也在本文件登记。
"""

import json
from pathlib import Path

try:
    from scripts.chapter_identity import exercise_alias_records, historical_source, numbering_heading_aliases
except ModuleNotFoundError:
    from chapter_identity import exercise_alias_records, historical_source, numbering_heading_aliases


# 改版前发布过的 sec-N 指向当时第 N 个标题。新标题增删后不能把
# 它机械地重新指向当前第 N 个标题，故固定旧版逐标题映射。
HISTORICAL_SEQUENTIAL_IDS = json.loads(
    Path(__file__).with_name("legacy_sequential_anchors.json").read_text(encoding="utf-8")
)

HISTORICAL_SECTION_IDS = {
    "14_acoustic-imaging.md": {
        "sec-u-26f08c7b50": "sec-u-571e5e9650",  # 图 110 标题改为扫描域 NNLS
        "sec-u-6073af47a1": "sec-u-484b06fc29",  # Figure 110 title now names scan-domain NNLS
        "sec-u-c93fb52739": "sec-u-8378eb57b1",
        "sec-u-d6bcd65a94": "sec-u-8c3fd50486",  # 三次前向sweep -> 三次前向遍历
        "sec-u-cdd0dc66e7": "sec-u-9936ab612e",  # E12-06：控制 -> 基准对照
        "sec-u-f0f86235ee": "sec-12-13",         # old E12-02 pruned into prose
        "sec-u-1844251c9d": "sec-u-6afcc47205",  # old E12-03 -> E12-02
        "sec-u-ab20495b47": "sec-u-10593ce475",  # old E12-04 -> E12-03
        "sec-u-2fcef4767e": "sec-u-5f859559c9",  # old E12-05 -> E12-04
        "sec-u-9936ab612e": "sec-u-0295e9517e",  # old E12-06 -> E12-05
        "sec-u-e1197de104": "sec-u-fc79dc44f2",  # old E12-07 -> E12-06
        "sec-u-864e5d6a6f": "sec-12-13",         # old E12-08 pruned
        "sec-u-7731a0181a": "sec-u-25be8b6461",  # old E12-09 -> E12-07
        "sec-u-c1484bb4f1": "sec-u-b9276fe765",  # old E12-10 -> E12-08
        "sec-u-ce6e25be4f": "sec-u-95831eb566",  # old E12-11 -> E12-09
        "sec-u-f72f530d8f": "sec-u-fdc10bae1e",  # old E12-12 -> E12-10
        "sec-u-54ce6bf1ed": "sec-u-9b2b724fdf",  # old E12-13 -> E12-11
        "sec-u-c010f17b9c": "sec-u-df2535e30e",  # old E12-14 -> E12-12
        "sec-u-ca5815de33": "sec-u-65dbe997d4",  # old E12-15 -> E12-13
        "sec-u-3a315b135c": "sec-u-6454fae4c0",  # old E12-16 -> E12-14
        "sec-u-35150a13e5": "sec-u-cd2132f69a",  # old E12-17 -> E12-15
        "sec-u-21b3677ebd": "sec-u-25728c151b",  # old E12-18 -> E12-16
        "sec-u-8bfe28de86": "sec-u-abea44ba95",  # Complete Two-Grid Hand Calculation -> Complete Hand Calculation for Two Grid Points (EN)
        "sec-u-f6ba2c18b2": "sec-12-12",
        "sec-u-bb8a35f8e2": "sec-12-12",
        "sec-u-c85acd8ab0": "sec-12-12",
        "sec-u-aa3d2fb96c": "sec-12-12",
        "sec-u-4162fad5f8": "sec-12-12",
        "sec-u-17a46d009d": "sec-12-12",
        "sec-u-571e5e9650": "sec-12-8",          # v2.0: 扫描域 NNLS 与 CLEAN-SC 相干剥离并入 §12.8
        "sec-u-484b06fc29": "sec-12-8",          # v2.0: Scan-Domain NNLS and CLEAN-SC (EN) -> §12.8
        "sec-u-8378eb57b1": "sec-12-7",          # v2.0: 噪声与源量预算并入 §12.7 CMF
        "sec-u-8c3fd50486": "sec-12-5",          # v2.0: 三次前向遍历的中间数并入 §12.5
        "sec-u-abea44ba95": "sec-u-4202e509f8",  # v2.0: Complete Hand Calculation -> Anchor Worked Example (EN)
    },
    "15_distributed-enhancement.md": {
        "sec-82": "sec-13-17",                   # v1.1 references
        "sec-u-623a0e4b02": "sec-13-15",         # v1.1 audible mixture WAVs (EN)
        "sec-u-a0ae7367ac": "sec-u-5bb605a126",  # v1.1 E13-11 known SRO (EN)
        "sec-u-e2eb67a5ed": "sec-u-a140fa5661",  # E13-21 双窗互谱斜率控制 -> 双窗互谱斜率估计
        "sec-u-bcb2e316a4": "sec-u-e1c36cb19a",  # E13-21 Slope Control -> Slope Estimation (EN)
        "sec-u-d261d70382": "sec-u-89268d58ca",  # 作者MATLAB静态合同 -> 工程实现细节
        "sec-u-89268d58ca": "sec-u-7b11ea0af8",  # 工程实现细节 -> 在线流式实现的平滑延迟、窗归一化与门控对齐
        "sec-u-b345641c53": "sec-13-15",         # 可听控制 -> 可听对照音频 -> §13.15
        "sec-u-a6af0cfe91": "sec-13-15",
        "sec-u-35c5b6cc4d": "sec-13-15",
        "sec-u-da5ae5d202": "sec-13-15",
        "sec-u-143d21c707": "sec-13-15",
        "sec-u-96d55da66d": "sec-13-15",
        "sec-u-b8b4c7f65b": "sec-13-15",
        "sec-u-320ff7d3af": "sec-u-87bec6abd7",  # 采样率偏差控制 -> 采样率偏差补偿
        "sec-u-ae60fe614c": "sec-u-c8f4d1ccc4",  # E13-01 全角空格 -> 冒号
        "sec-u-d2277f09c0": "sec-u-b01a879a4a",  # E13-02
        "sec-u-990fd59df5": "sec-u-db8a2119c9",  # E13-03
        "sec-u-9493aad880": "sec-u-ada0f6befb",  # E13-04
        "sec-u-a123bcf090": "sec-u-275e8f69e6",  # E13-05
        "sec-u-b7dac779da": "sec-u-0f09bd925b",  # E13-06
        "sec-u-c8f4d1ccc4": "sec-13-16",         # old E13-01..06 folded into §13.16
        "sec-u-b01a879a4a": "sec-13-16",
        "sec-u-db8a2119c9": "sec-13-16",
        "sec-u-ada0f6befb": "sec-13-16",
        "sec-u-275e8f69e6": "sec-13-16",
        "sec-u-0f09bd925b": "sec-13-16",
        "sec-u-9bcc32b7fe": "sec-u-66bc517dc7",  # old E13-07 -> E13-01
        "sec-u-66bc517dc7": "sec-u-e712089bd9",
        "sec-u-40ecac23db": "sec-u-86e56e7136",  # old E13-08 -> E13-02
        "sec-u-86e56e7136": "sec-u-1339e48bd7",
        "sec-u-15a9194ba1": "sec-u-2a988d60f2",  # old E13-09 -> E13-03
        "sec-u-2a988d60f2": "sec-u-745773ac58",
        "sec-u-ecaa4b04e4": "sec-u-76c29b9e9a",  # old E13-10 -> E13-04
        "sec-u-76c29b9e9a": "sec-u-243b80151f",
        "sec-u-5159378837": "sec-u-8f41df6077",  # old E13-11 -> E13-05
        "sec-u-8f41df6077": "sec-u-16ab690f45",
        "sec-u-481fa3de3e": "sec-u-1ba11b3526",  # old E13-12 -> E13-06
        "sec-u-1ba11b3526": "sec-u-ee42fea78d",
        "sec-u-43c36175b8": "sec-u-55891f9c74",  # old E13-13 -> E13-07
        "sec-u-55891f9c74": "sec-u-01d67224fd",
        "sec-u-478a33071c": "sec-u-f54078f6df",  # old E13-14 -> E13-08
        "sec-u-f54078f6df": "sec-u-75575e4f83",
        "sec-u-4bad0eb87f": "sec-u-7cead60afd",  # old E13-15 -> E13-09
        "sec-u-7cead60afd": "sec-u-7ec15b4413",
        "sec-u-d6bfdb5b5e": "sec-u-9f6977a658",  # old E13-16 -> E13-10
        "sec-u-9f6977a658": "sec-u-7af8af3cc0",
        "sec-u-270f9db859": "sec-u-2ab25b15a4",  # old E13-17 -> E13-11
        "sec-u-2ab25b15a4": "sec-u-ce0e0d840a",
        "sec-u-4e97b65795": "sec-u-03e1ca65d2",  # old E13-18 -> E13-12
        "sec-u-03e1ca65d2": "sec-u-97a3c2617d",
        "sec-u-0c9a031714": "sec-u-87f37a1d30",  # old E13-19 -> E13-13
        "sec-u-87f37a1d30": "sec-u-826f17e30f",
        "sec-u-5bc0cc2c13": "sec-u-0dcd9a42fe",  # old E13-20 merged into E13-13
        "sec-u-0dcd9a42fe": "sec-u-826f17e30f",
        "sec-u-9e15aaffec": "sec-u-2b170d53fc",  # old E13-21 -> E13-14
        "sec-u-2b170d53fc": "sec-u-641c7c2c6a",
        "sec-u-4db262b2cd": "sec-u-0469bde73b",  # old E13-22 -> E13-15
        "sec-u-0469bde73b": "sec-u-3631413245",
        "sec-u-0b8e41071b": "sec-u-c7f8fcc136",  # old E13-23 -> E13-16
        "sec-u-c7f8fcc136": "sec-u-d07c497049",
        "sec-u-7e45f79bb0": "sec-u-f7034ff89c",  # old E13-24 -> E13-17
        "sec-u-f7034ff89c": "sec-u-63cbc678eb",
        "sec-u-632be6e3e5": "sec-u-13a2e4109a",  # old E13-25 -> E13-18
        "sec-u-13a2e4109a": "sec-u-c4927d5b7e",
        "sec-u-60abc8d82d": "sec-u-1979c49802",  # old E13-26 -> E13-19
        "sec-u-1979c49802": "sec-u-77723688f3",
        "sec-u-1f2fb8b5ba": "sec-u-8f5d54d722",  # old E13-27 -> E13-20
        "sec-u-8f5d54d722": "sec-u-45389cc58a",
        "sec-u-7b11ea0af8": "sec-13-13",         # v2.0: 在线流式平滑延迟并入 §13.13
        "sec-u-87bec6abd7": "sec-13-15",         # v2.0: 采样率偏差补偿并入 §13.15
    },
    "16_spatial-wearable-arrays.md": {
        "sec-u-82e576bd7f": "sec-u-bfe748c5ee",  # 锚点手算 14-3 图 82 -> 图 77
        "sec-u-2446522ba9": "sec-u-a6f7c64018",  # 锚点手算 14-4（下）图 84 -> 锚点手算 14-5 图 79
        "sec-u-75904574c2": "sec-u-de5ef8407e",  # 锚点手算 14-4（上）-> 锚点手算 14-4
        "sec-u-f3056f87a9": "sec-u-a6f7c64018",  # 锚点手算 14-4（下）-> 锚点手算 14-5
        "sec-u-569246093d": "sec-u-ea45bd472f",  # Worked Calculation 14-4 (Part A) -> 14-4 (EN)
        "sec-u-9718d71d6d": "sec-u-6ff7b7db1d",  # Worked Calculation 14-4 (Part B) -> 14-5 (EN)
        "sec-u-4d29765748": "sec-u-9f4b3966bf",  # old E14-05 -> 图 76 解读
        "sec-u-3bbb9fdf58": "sec-u-6b1501756c",  # old E14-06 -> E14-05
        "sec-u-998d17d4b8": "sec-u-c5f9a35654",  # old E14-07 -> E14-06
        "sec-u-7932ba5f44": "sec-u-c5f9a35654",  # old E14-08 -> E14-06
        "sec-u-2a0c89082a": "sec-u-b6d6b23c09",  # old E14-09 -> E14-07
        "sec-u-1772a2308a": "sec-u-e70b9483ab",  # old E14-10 -> 双耳 MVDR 共线坍缩
        "sec-u-e3dbfefc58": "sec-u-bfb7be7dca",  # old E14-11 -> E14-08
        "sec-u-4b9298cdaa": "sec-u-e47db953e2",  # old E14-12 -> E14-09
        "sec-u-6385bcdab7": "sec-u-b498770aad",  # old E14-13 -> E14-10
        "sec-u-6c58daa8de": "sec-u-40f9972c5d",  # old E14-14 -> E14-11
        "sec-u-d9fe9adc55": "sec-u-8463384ecc",  # old E14-15 -> E14-12
        "sec-u-5a34d829b8": "sec-u-4ed81e38ff",  # old E14-16 -> E14-13
        "sec-u-a2a77f50a2": "sec-u-52f6b499cb",  # old E14-17 -> E14-14
        "sec-u-d3076b1ca1": "sec-u-66209d9215",  # old E14-18 -> E14-15
        "sec-u-1e132e185f": "sec-u-318398f81f",  # 扩散度柯西—施瓦茨 -> 严格界证明
        "sec-u-ab1107bf82": "sec-14-11",
        "sec-u-7ced47e55a": "sec-14-11",
        "sec-u-537ea8a07e": "sec-14-11",         # v1.1 code and six WAVs (EN)
        "sec-u-318398f81f": "sec-14-4",          # v2.0: 扩散度严格界证明并入 §14.4
        "sec-u-8262e96115": "sec-14-4",          # v2.0: 锚点手算 14-1 并入 §14.4
        "sec-u-9f4b3966bf": "sec-14-4",          # v2.0: 图 76 解读与多源失效边界并入 §14.4（联动 e16-05）
        "sec-u-e2ef560f47": "sec-14-6",          # v2.0: 锚点手算 14-2 BSM-LS/MagLS 并入 §14.6
        "sec-u-e70b9483ab": "sec-14-7",          # v2.0: 双耳 MVDR 共线坍缩并入 §14.7（联动 e16-10）
        "sec-u-bfe748c5ee": "sec-14-7",          # v2.0: 锚点手算 14-3 扩散场耳间相干度并入 §14.7
        "sec-u-de5ef8407e": "sec-14-9",          # v2.0: 锚点手算 14-4 跨模态融合并入 §14.9
        "sec-u-ea45bd472f": "sec-14-9",          # v2.0: Worked Calculation 14-4 (EN) -> §14.9
        "sec-u-a6f7c64018": "sec-14-10",         # v2.0: 锚点手算 14-5 250 Hz 陷波并入 §14.10
        "sec-u-6ff7b7db1d": "sec-14-10",         # v2.0: Worked Calculation 14-5 (EN) -> §14.10
    },
    "17_target-extraction-diarization.md": {
        "sec-53": "sec-15-10",                   # v1.1 references
        "sec-54": "sec-u-e6aa774c20",            # v1.1 core literature
        "sec-u-7260e8bb52": "sec-15-9",          # old E15-01 pruned -> §15.9 本章练习
        "sec-u-38ee633dc9": "sec-u-481dce5595",  # old §15.8 合成波形 -> §15.3 二抽头因果实滤波器与合成音频试听验算
        "sec-u-7d99b8e90d": "sec-u-481dce5595",  # old §15.8 三层对比核验 -> §15.3 二抽头因果实滤波器与合成音频试听验算
        "sec-u-0e3688397c": "sec-u-09a1dedd88",  # old §15.8 Synth Waveforms -> §15.3 Two-Tap FIR (EN)
        "sec-u-ed233d37be": "sec-u-09a1dedd88",  # old §15.8 Three-Tier Verification -> §15.3 Two-Tap FIR (EN)
        "sec-15-11": "sec-15-10",                # old 15.11 原始资料与延伸阅读 -> 15.10
        "sec-u-477f784bc2": "sec-u-ad12f37af4",  # old E15-02 -> E15-01
        "sec-u-972638914c": "sec-u-2d3d839fde",  # old E15-03 -> E15-02
        "sec-u-dba20ea272": "sec-15-3",          # old E15-04 -> §15.3 近场球面波
        "sec-u-3219c8f9e8": "sec-u-c8721eee93",  # old E15-05 -> E15-03
        "sec-u-f8d6da3847": "sec-u-3f00ade651",  # old E15-06 -> E15-04
        "sec-u-c101fdacd3": "sec-u-81ff5862ba",  # old E15-07 -> E15-05
        "sec-u-cba35fb5e1": "sec-u-7fc253decf",  # old E15-08 -> E15-06
        "sec-u-babc01c78f": "sec-u-7492136e0e",  # old E15-09 -> E15-07
        "sec-u-98c35aede6": "sec-u-555b43ef15",  # old E15-10 -> E15-08
        "sec-u-f030237235": "sec-u-a724bb1ad5",  # old E15-11 -> E15-09
        "sec-u-76e2b3cbad": "sec-u-5cd392eb9e",  # old E15-12 -> E15-10
        "sec-u-5427085a40": "sec-15-6",          # old E15-13 -> §15.6 帧率异构
        "sec-u-fcb2ba8992": "sec-u-9e65f470a2",  # old E15-14 -> E15-11
        "sec-u-617b8246f6": "sec-15-6",          # old E15-15 -> §15.6 唇部遮挡
        "sec-u-22086f7ea6": "sec-u-3e004b09fa",  # old E15-16 -> E15-12
        "sec-u-c7cc19996d": "sec-u-a6a7f14956",  # old E15-17 -> E15-13
        "sec-u-6fb2bbba75": "sec-u-a423afa58c",  # old E15-18 -> E15-14
        "sec-u-5f567be7d9": "sec-15-2",          # v2.0: 锚点手算 15-1 并入 §15.2
        "sec-u-180e9089b7": "sec-15-3",          # v2.0: 锚点手算 15-2 并入 §15.3
        "sec-u-481dce5595": "sec-15-3",          # v2.0: 二抽头因果实滤波器并入 §15.3
        "sec-u-09a1dedd88": "sec-15-3",          # v2.0: Two-Tap Causal Real FIR (EN) -> §15.3
        "sec-u-dfc94cae66": "sec-15-4",          # v2.0: 锚点手算 15-3 并入 §15.4
        "sec-u-c419fd5563": "sec-15-6",          # v2.0: 锚点手算 15-4 并入 §15.6
    },
    "00_overview.md": {
        "sec-u-bf0d4d6877": "sec-u-ab77fa867d",  # 87张编号图在哪篇 -> 全书编号图总览（115张）
        "sec-u-1e73adb49e": "sec-u-2e45b0adf2",  # Where All 87 Numbered Figures Live -> Overview of Numbered Figures (EN)
        "sec-u-45eb1ba17e": "sec-u-bf0d4d6877",  # 92→87张图，同一插图地图
        "sec-u-d200046a3a": "sec-u-45eb1ba17e",  # 88→92张图，同一插图地图
        "sec-u-142ea3f046": "sec-u-a8458c949f",  # 18文件→19文件，同一文件地图
        "sec-u-bd5fecaa8e": "sec-u-d200046a3a",  # 80→88张图，同一插图地图
        "sec-u-461c9549d0": "sec-u-142ea3f046",  # 16文件→18文件，同一文件地图
        "sec-u-d12b48e159": "sec-u-bd5fecaa8e",  # 79→80张图，同一插图地图
        "sec-u-10c3704f3f": "sec-u-d12b48e159",  # 78→79张图，保留原插图地图主题
        "sec-u-f96924fd43": "sec-u-10c3704f3f",  # 77→78张图，同一插图地图
        "sec-u-8838edd879": "sec-u-f96924fd43",  # 76→77张图，仍是原插图地图
        "sec-u-55e537d650": "sec-u-8838edd879",  # 75→76张图，保留同一主题链
        "sec-u-dccee38a3d": "sec-u-55e537d650",  # 74→75张图，仍是原插图地图
        "sec-u-e445ebf98d": "sec-u-dccee38a3d",  # 73→74张图，仍是原插图地图
        "sec-u-726cf32300": "sec-u-e445ebf98d",  # 72→73张图，仍是同一插图地图
        "sec-u-dacd520d2c": "sec-u-726cf32300",  # 明示编号图，仍是同一插图地图
        "sec-u-2afd7c6509": "sec-u-461c9549d0",  # 15文件→16文件，同一文件地图
        "sec-u-9c77d218fe": "sec-u-dacd520d2c",  # 69图→72图，同一插图地图
        "sec-u-06e6cf7b78": "sec-u-2afd7c6509",  # 14文件→15文件，原文件地图
        "sec-u-ec3f837100": "sec-u-9c77d218fe",  # 66图→69图，仍是同一插图地图
        "sec-u-8657cda209": "sec-u-ec3f837100",  # 65 figure map keeps its original topic
        "sec-u-0d7a1562fa": "sec-u-ec3f837100",  # 64 张历史标题
        "sec-u-8a5dd76e40": "sec-u-ec3f837100",  # 63 张历史标题
        "sec-u-f19f47c7c1": "sec-u-ec3f837100",  # 61 张历史标题
        "sec-u-2b17484f3b": "sec-u-ec3f837100",  # 60 张历史标题
        "sec-u-cb1ede6c60": "sec-u-ec3f837100",  # 59 张历史标题
        "sec-u-5edae53c5f": "sec-u-ec3f837100",  # 58 张历史标题
        "sec-u-5c63f4d83e": "sec-u-ec3f837100",  # 56 张历史标题
        "sec-u-36fa20efde": "sec-u-ec3f837100",  # 54 张历史标题
        "sec-u-3ebc13ca5a": "sec-u-ec3f837100",  # 52 张历史标题
        "sec-u-1e72416790": "sec-u-ec3f837100",  # 50 张历史标题
        "sec-u-3a0278b879": "sec-u-ec3f837100",  # 49 张历史标题
        "sec-u-b7a71b077a": "sec-u-3937b1b94e",  # 路径 A：去掉无依据的周数
        "sec-u-efc5552983": "sec-u-f958564d39",  # 路径 B：去掉无依据的周数
        "sec-u-6ef8e18126": "sec-u-ec3f837100",  # 插图地图：40 张历史标题
        "sec-u-d538d6d0a5": "sec-u-ec3f837100",  # 41 张历史标题
        "sec-u-0943a9ed3c": "sec-u-ec3f837100",  # 43 张历史标题
        "sec-u-1e5d8a2bad": "sec-u-ec3f837100",  # 44 张历史标题
        "sec-u-d8fd1002de": "sec-u-ec3f837100",  # 45 张历史标题
        "sec-u-627ed3907e": "sec-u-ec3f837100",  # 47 张历史标题
        "sec-u-a8458c949f": "sec-u-1ab73f99c1",  # 19 文件 -> 21 文件，同一文件地图
        "sec-u-1ab73f99c1": "sec-u-99c98b0016",  # v2.0: 2. 21 个文件一览 -> 四层架构、三卷精装与 21 个正文文件一览
        "sec-u-1517d0bc4d": "sec-u-99c98b0016",  # v2.0 过渡标题 -> 现标题
        "sec-u-47f1558cdc": "sec-u-4217b590f1",  # 19 Files -> 21 Files (EN)
        "sec-u-4217b590f1": "sec-u-b43ceebaac",  # v2.0: 2. All 21 Files -> Four-Layer Architecture... (EN)
        "sec-u-2e45b0adf2": "sec-u-ec4b4f5a6d",  # v2.0: 6. Figure Map -> All 220 Numbered Figures (EN)
        "sec-u-7cf4370f22": "sec-u-f13f84c009",  # v2.0: 00a 入门前哨标题更新
        "sec-u-52e35b93a4": "sec-u-8d6f191cd0",  # v2.0: 00 按需数学热身标题更新
        "sec-u-6b8b888152": "sec-u-89a136260a",  # v2.0: 11 总结与选型指南（压轴总选型）
        "sec-u-d8087d6ad6": "sec-u-8441c9d9ab",  # v2.0: 4. 阅读顺序与按需补数学节奏
        "sec-u-f8c026c402": "sec-u-5eb35b2ee5",  # v2.0: 5. 全书唯一完整学习路径（三条定制路线）
        "sec-u-3937b1b94e": "sec-u-7bb6b83940",  # v2.0: 路径 A：周末直觉速通
        "sec-u-f958564d39": "sec-u-a21755ca6d",  # v2.0: 路径 B：核心算法工程师
        "sec-u-03c61e4770": "sec-u-97068d87e3",  # v2.0: 路径 C：前沿研究与全书精读
        "sec-u-6d43c0086f": "sec-u-1fe89a44bb",  # v2.0: 8. 动手复现与配套音频试听
    },
    "00_math-foundations.md": {
        "sec-47": "sec-u-dcf1eda498",            # v1.1 E00-05
        "sec-48": "sec-u-99480bb74a",            # v1.1 E00-06
        "sec-49": "sec-u-2fc63453a9",            # v1.1 E00-07
        "sec-50": "sec-u-b73da58296",            # v1.1 E00-08
        "sec-51": "sec-u-28b0487901",            # v1.1 E00-09
        "sec-52": "sec-u-d5ecffd9bd",            # v1.1 E00-10
        "sec-53": "sec-u-6c79a4d477",            # v1.1 E00-11
        "sec-54": "sec-u-e0b99deb37",            # v1.1 E00-12
        "sec-55": "sec-u-d310964756",            # v1.1 E00-13
        "sec-56": "sec-u-2a0f23b1bf",            # v1.1 E00-14
        "sec-57": "sec-u-1b2558ed77",            # v1.1 E00-15
        "sec-58": "sec-u-5bf6f42855",            # v1.1 E00-16
        "sec-0-1-3": "sec-0-6-1",  # SO(3) 迁至附录 C §18.1，本章指向 §0.6.1 依赖速查
        "sec-0-3-7": "sec-0-6-1",  # 原 §0.3.7 SO(3) 迁至附录 C §18.1
        "sec-0-6-4": "sec-0-5-1",  # 原多目标统计迁至附录 C §18.5，本章指向 §0.5.1
        "sec-0-6-5": "sec-0-5-1",  # 原统计门控迁至附录 C §18.5，本章指向 §0.5.1
        "sec-0-7": "sec-0-5-4",    # 原 §0.7 空间声场与特殊函数 -> §0.5.4 三维弥散场
        "sec-0-7-1": "sec-0-5-4",  # 原 §0.7.1 三维弥散场 -> §0.5.4
        "sec-0-7-2": "sec-0-5-4",  # 原 §0.7.2 球贝塞尔迁至附录 C §18.6，本章指向 §0.5.4
        "sec-0-7-3": "sec-0-5-4",  # 原 §0.7.3 Helmholtz 迁至附录 C §18.6，本章指向 §0.5.4
        "sec-0-7-4": "sec-0-5-4",  # 原 §0.7.4 球谐迁至附录 C §18.6，本章指向 §0.5.4
        "sec-0-8": "sec-0-6",      # 原 §0.8 全书数学检索表 -> §0.6
        "sec-0-8-1": "sec-0-6-1",  # 原 §0.8.1 数学依赖速查表 -> §0.6.1
        "sec-0-8-2": "sec-0-6-2",  # 原 §0.8.2 参考资料 -> §0.6.2
        "sec-0-9": "sec-0-6-3",    # 原 §0.9 数学基础练习 -> §0.6.3
    },
    "01_problem-definition.md": {
        "sec-u-81896116fa": "sec-u-5e074a7e92",  # 理想收益标题，原任务与收益主题
        "sec-u-5e074a7e92": "sec-1-1",           # 1.1 任务定义与理想阵列收益
        "sec-u-05ec932a34": "sec-u-c36b7ac16e",  # 客厅里的远场语音问题：标题改为远距离
        "sec-u-c36b7ac16e": "sec-1-1-1",         # 1.1.1 客厅里的远距离语音问题
        "sec-u-1d5f9c4fa9": "sec-1-2",           # 1.2 双耳听觉的三类定位线索
        "sec-u-f7a201edb9": "sec-1-3",           # 1.3 本章练习
    },
    "02_basics-signal-model.md": {
        "sec-2-6-8": "sec-2-6-7",  # 原 2.6.8 算例 2-2 -> 2.6.7 算例 2-1
        "sec-u-f7a201edb9": "sec-2-8",
        "sec-u-e19f270bd5": "sec-2-8",
    },
    "04_doa-estimation.md": {
        "sec-u-442f837dd2": "sec-u-5d3aebe0fb",  # MUSIC 旧标题
        "sec-u-5d3aebe0fb": "sec-u-cb730f7339",  # MUSIC、root-MUSIC 与前后向空间平滑
        "sec-u-cb730f7339": "sec-4-6-1",         # 4.6.1 MUSIC、root-MUSIC 与相干多径空间平滑
        "sec-u-6371ae9bfa": "sec-4-6-1",         # Narrowband Method 1: MUSIC (EN) -> 4.6.1
        "sec-u-8dda6571c9": "sec-u-e9bdae6530",  # ESPRIT 旧标题
        "sec-u-e9bdae6530": "sec-u-fd14b8a21b",  # ESPRIT（LS、TLS 与圆阵相位模式）
        "sec-u-fd14b8a21b": "sec-4-6-2",         # 4.6.2 旋转不变子空间法
        "sec-u-152ab9eaef": "sec-4-6-2",         # Narrowband Method 2: ESPRIT (EN) -> 4.6.2
        "sec-u-1e0973b8ca": "sec-u-eb21d54fe3",  # 算例 4-3 R -> R_{xx}
        "sec-4-1-1": "sec-4-6-5",                # 原 4.1.1 源数估计 -> 4.6.5
        "sec-u-08146bdaaf": "sec-u-6fc8fe5b4a",  # 宽带聚焦：CSSM、RSS、WAVES 与 TOPS
        "sec-u-6fc8fe5b4a": "sec-4-6-3",         # 4.6.3 宽带相干子空间聚焦
        "sec-u-94f6d0d29d": "sec-4-6-3",         # Wideband Focusing (EN) -> 4.6.3
        "sec-u-255da03f53": "sec-4-6-4",         # 4.6.4 强混响直达路径筛选
        "sec-u-2dff3df6bc": "sec-4-6-4",         # Direct-Path Evidence (EN) -> 4.6.4
        "sec-4-7-1": "sec-u-00305faff5",         # 近场模型失配
        "sec-4-7-2": "sec-u-374bae76e9",         # 可执行基线与外部实现
        "sec-u-374bae76e9": "sec-u-5e48a77123",  # 可执行基线与工程实现注意事项
        "sec-u-467e2bd676": "sec-4-8",           # 重复抽样 -> 4.8 定位算法总对比与分辨率边界
        "sec-4-10": "sec-u-58a3f5a5c9",          # 原 4.10 四麦亚采样时差并入 §4.2
        "sec-4-11": "sec-4-9",                   # 原 4.11 本章练习 -> 4.9
        "sec-u-7f113bf7d0": "sec-u-90e399b209",
        "sec-u-0b2917c85a": "sec-u-c4c65fe03b",
        "sec-u-142a9e5157": "sec-u-a3b57b8687",
        "sec-u-c7486918a6": "sec-u-f23a482c4a",
        "sec-u-58a3f5a5c9": "sec-u-becbc48f13",  # v2.0: 从时延峰到角度：亚采样插值与图 12 复算
        "sec-u-00305faff5": "sec-u-5e2f79facd",  # v2.0: 近场模型失配 -> GDOP 与近场逆距离参数化
        "sec-u-eb21d54fe3": "sec-u-1de7ae8b01",  # v2.0: 算例 4-3 符号规范化
        "sec-u-a3b57b8687": "sec-u-647c974b37",  # v2.0: 稀疏重构 -> 稀疏与无网格定位精要
        "sec-u-f23a482c4a": "sec-u-76cc4644b9",  # v2.0: Sparse and Gridless Localization Essentials (EN)
        "sec-u-5e48a77123": "sec-4-8",           # v2.0: 可执行基线与工程注意事项并入 §4.8
    },
    "05_beamforming.md": {
        "sec-u-fb93744989": "sec-5-5-1",  # 多通道维纳滤波与秩一目标模型 -> 5.5.1
        "sec-u-b11411e989": "sec-5-5-2",  # Frost 波束形成器：时域约束更新 -> 5.5.2
        "sec-4": "sec-5-4",               # v2.0 对调 5.3/5.4：原 5.3 超指向 -> 现 5.4
        "sec-5": "sec-5-4-1",             # v2.0 对调 5.3/5.4：原 5.3.1 差分麦克风 -> 现 5.4.1
        "sec-6": "sec-5-3",               # v2.0 对调 5.3/5.4：原 5.4 MVDR -> 现 5.3
        "sec-7": "sec-5-3-1",             # v2.0 对调 5.3/5.4：原 5.4.1 稳健波束形成 -> 现 5.3.1
        "sec-5-4-2": "sec-5-3-1",         # v2.0：原 5.4.2 宽带 FIB 并入 5.3.1
    },
    "03_array-geometry.md": {
        "sec-u-90dd8af98d": "sec-u-37ffe70bb9",  # v2.0: 3. 阵列几何形态 -> 3. 阵列几何形态与硬件校准
        "sec-u-5834a7d67e": "sec-3-3-1",
        "sec-u-20a0d88f74": "sec-3-3-2",
        "sec-u-d14b5899a5": "sec-3-3-3",
        "sec-u-1d1a0d7440": "sec-3-2-2",  # 算例 3-1 (原 3.1.2) -> 3.2.2
        "sec-3-1-2": "sec-3-2-2",         # v2.0 先 1D ULA 后 DMA 重排：原 3.1.2 -> 3.2.2
        "sec-3-1-3": "sec-3-2-3",         # v2.0 重排：原 3.1.3 -> 3.2.3
        "sec-3-1-4": "sec-3-2-1",         # v2.0 重排：原 3.1.4 -> 3.2.1
        "sec-u-83d5019885": "sec-3-2-1",  # 算例 3-2 (原 3.1.4) -> 3.2.1
        "sec-u-f7a201edb9": "sec-3-5",
        "sec-u-e19f270bd5": "sec-3-5",
    },
    "06_aec.md": {
        "sec-6-8-3": "sec-6-9-3",                # v1.1 fault diagnosis
        "sec-6-8-4": "sec-6-9-4",                # v1.1 code and implementation guide
        "sec-6-1-3": "sec-6-2",
        "sec-6-1-4": "sec-6-3",
        "sec-6-1-5": "sec-6-4",
        "sec-6-1-6": "sec-6-5",
        "sec-6-1-7": "sec-6-7",
        "sec-6-1-8": "sec-6-8",
        "sec-6-1-9": "sec-6-9",
        "sec-6-1-10": "sec-6-10",
        "sec-6-1-11": "sec-6-11",
        "sec-6-1-12": "sec-6-9-2",  # 原 6.11 测试覆盖 -> 6.9.2（避免与新主标题 sec-6-11 冲突）
        "sec-6-1-13": "sec-6-12",
        "sec-6-1-14": "sec-6-13",
        "sec-6-1-15": "sec-6-14",
        "sec-6-1-16": "sec-6-15",
        "sec-6-1-17": "sec-6-16",
        "sec-6-1-18": "sec-6-17",
        "sec-6-2-3": "sec-6-6-1",   # 子带 AEC -> 6.6.1
        "sec-6-2-4": "sec-6-6-2",   # IPNLMS -> 6.6.2
        "sec-6-2-5": "sec-6-6-3",   # APA -> 6.6.3
        "sec-6-2-6": "sec-6-6-4",   # RLS -> 6.6.4
        "sec-6-2-7": "sec-6-6-5",   # 卡尔曼/PBFDKF -> 6.6.5
        "sec-6-12": "sec-6-9-3",    # AEC 诊断方法与 NLP -> 6.9.3
        "sec-6-13": "sec-6-5-3",    # 个性化 AEC 合规 -> 6.5.3
        "sec-6-14": "sec-6-5-2",    # 研究方向 -> 6.5.2
        "sec-6-15": "sec-6-9-4",    # 可执行基线与开源边界 -> 6.9.4
        "sec-6-16": "sec-6-10",     # 常见误区与自测题 -> 6.10
        "sec-6-17": "sec-6-11",     # 延伸阅读 -> 6.11
        "sec-u-15fd0add02": "sec-u-920aee2313",  # 参考取点前移 -> 后移
        "sec-u-920aee2313": "sec-6-3",           # v2.0: Smart PA 参考取点并入 §6.3
        "sec-u-7e695b3bc6": "sec-u-154beeba17",  # E06-30：ANC/ICC -> ANC
        "sec-u-7a9713d205": "sec-u-1bfceb701f",  # E06-30: ANC/ICC -> ANC (EN)
    },
    "07_wpe-dereverberation.md": {
        "sec-u-7308b0aa68": "sec-u-d43628886f",  # v1.1 E07-19 PCM waveforms (EN)
        "sec-u-d43628886f": "sec-u-9b0a996c2d",  # v2.0 E07-19 title update (EN)
        "sec-7-1-1": "sec-7-8",
        "sec-7-1-2": "sec-7-9",
        "sec-7-1-3": "sec-7-10",
        "sec-u-fd7b3468de": "sec-u-ab96a1a78c",  # 三类前置方法及其条件 -> 前置路线深化
        "sec-u-ab96a1a78c": "sec-7-6",           # v2.0: 前置路线深化并入 §7.6
        "sec-u-a98ee8d082": "sec-u-5ab2b317f0",  # Three Precursor Methods -> Deep Dive on Precursor Routes (EN)
        "sec-u-5ab2b317f0": "sec-u-8e6ffa769f",  # v2.0: Classical Inverse Routes (EN)
        "sec-u-6b00570989": "sec-u-d485f47639",  # 路线选择与学习目标 -> 四条去混响路线与选型对照
        "sec-u-cbd81e2364": "sec-u-fb917b568b",  # Paradigm Selection -> Four Dereverberation Routes (EN)
        "sec-u-f3b6f4d31d": "sec-u-44bbeb5ae1",  # 功率更新、地板与完整一轮 -> 功率更新、地板与交替迭代闭环
        "sec-u-44bbeb5ae1": "sec-7-2",           # v2.0: 功率更新并入 §7.2
        "sec-u-0ac8158fe4": "sec-u-205862a203",  # Power Update -> Alternating IRLS Loop (EN)
        "sec-u-205862a203": "sec-7-2",           # v2.0: Power Update (EN) -> §7.2
        "sec-u-7e70c3b989": "sec-u-aad86d9ee9",  # 图20的配置、时间轴与两类指标 -> 图 20：单通道离线 WPE
        "sec-u-2cf1c52ce9": "sec-u-bfa7caf2e4",  # Configuration, Timeline of Figure 20 -> Figure 20 (EN)
        "sec-u-bfa7caf2e4": "sec-u-a9fa4d9913",  # v2.0: Figure 20 title update (EN)
        "sec-u-b312a6e275": "sec-u-41bc3f470a",  # 递推统计与先验输出 -> 递推统计、先验输出与三帧手算
        "sec-u-1b91267222": "sec-u-dfebf761bc",  # Recursive Statistics -> Recursive Statistics & Three-Frame Hand Example (EN)
        "sec-u-dfebf761bc": "sec-u-b338096714",  # v2.0: Recursive Statistics & Three-Frame Hand Check (EN)
        "sec-u-98dff12dd4": "sec-u-41bc3f470a",  # 三帧因果递推小例 -> 递推统计、先验输出与三帧手算
        "sec-u-f1f7c8fc61": "sec-u-dfebf761bc",  # Three-Frame Causal Recursion Example -> Three-Frame Hand Example (EN)
        "sec-u-03c75f8983": "sec-u-fa53192334",  # 数据与模型失配 -> 谐波自抵消与逆滤波噪声代价
        "sec-u-fa53192334": "sec-7-6",           # v2.0: 数据与模型失配并入 §7.6
        "sec-u-c505788df2": "sec-u-b2bba7ecfd",  # Data and Model Mismatches -> Harmonic Self-Cancellation (EN)
        "sec-u-b2bba7ecfd": "sec-u-8e6ffa769f",  # v2.0: Model Mismatch Boundaries (EN)
        "sec-u-8af9560f97": "sec-7-7",
        "sec-u-db315840cc": "sec-7-7",
    },
    "08_speech-separation.md": {
        **{f"sec-8-1-{index}": f"sec-8-{index + 2}"
           for index in range(1, 7)},
        "sec-u-c5f64d076f": "sec-u-7195cdda06",  # Benchmark Datasets (EN)
        "sec-u-7195cdda06": "sec-u-082fdbcb64",  # v2.0: Public Benchmarks Quick Reference (EN)
        "sec-u-033765bc26": "sec-u-2280f8610a",  # Chunking and Speaker Association (EN)
        "sec-u-2280f8610a": "sec-8-6",           # v2.0: Chunking and Speaker Association (EN) -> §8.6
        "sec-u-7f4e7e08b9": "sec-u-6cf484f771",  # Time-Frequency Masks and Deep Models (EN)
        "sec-u-6cf484f771": "sec-u-cd03083692",  # v2.0: Time-Frequency Mask Ceilings (EN)
        "sec-u-fa5741debb": "sec-u-bec53698e5",  # Specifying Target Sounds with Text Queries (EN)
        "sec-u-bec53698e5": "sec-u-06e210079c",  # v2.0: Preview of Conditional Extraction (EN)
        "sec-u-0659bbe9f2": "sec-u-aab8f154be",  # Local Runnable Modules and Fallbacks (EN)
        "sec-u-aab8f154be": "sec-8-7",           # v2.0: Local Runnable Modules (EN) -> §8.7
        "sec-u-3bddd6c4ce": "sec-u-0bb1c49b59",  # External Source Repositories (EN)
        "sec-u-0bb1c49b59": "sec-8-7",           # v2.0: External Source Repositories (EN) -> §8.7
        "sec-u-f020b2fd73": "sec-u-90aac667ad",  # E08-21 (EN)
        "sec-u-af3e1d317c": "sec-u-ee66378e10",  # E08-22 (EN)
        "sec-u-764b71f2ca": "sec-u-fef6478806",  # E08-23 (EN)
        "sec-u-fef6478806": "sec-u-3846ed627b",  # v2.0: E08-23 (EN)
        "sec-u-26a4fddd7c": "sec-u-1ff02ed2d0",  # E08-24 (EN)
        "sec-u-1ff02ed2d0": "sec-u-8614943529",  # v2.0: E08-24 (EN)
        "sec-u-77c63646fe": "sec-u-7bcbc03fe9",  # E08-26 (EN)
        "sec-u-a3d62e0a1d": "sec-u-37c45fa145",  # E08-27 (EN)
    },
    "09_source-tracking.md": {
        "sec-u-f7a201edb9": "sec-9-6",
        "sec-u-b51bd23596": "sec-u-4ef311a598",  # 新练习的实现边界 -> 练习实现说明与复现边界
        "sec-u-faa303803c": "sec-u-0357b0223c",  # Implementation Boundaries -> Implementation Notes (EN)
        "sec-u-9d29271e5a": "sec-u-4ef311a598",
        "sec-u-fd1491d61f": "sec-u-0357b0223c",
        "sec-u-60cf4cb927": "sec-u-3a07028035",  # 四个综合自测 -> 进阶概念自测
        "sec-u-9a3f215856": "sec-u-8b0a108730",  # Four Comprehensive Self-Check Problems -> Advanced Conceptual Self-Check Problems (EN)
    },
    "10_engineering-practice.md": {
        "sec-u-38edc89a29": "sec-u-f9e36547b8",  # 有状态重采样旧标题
        "sec-u-f9e36547b8": "sec-10-2",          # v2.0: 有状态重采样专题并入 §10.2
        "sec-u-a4719e76d5": "sec-u-7a1c8bc661",  # E10-02：两帧挂起 -> 两帧尾音保持
        "sec-10-9-1": "sec-10-6-1",              # 开源实现怎样用作工程对照
        "sec-10-8-1": "sec-10-6-1",              # 原 10.8.1 开源实现怎样用作工程对照 -> 10.6.1
        "sec-10-10": "sec-10-8",                 # 原 10.10 本章练习 -> 10.8
        "sec-10-12": "sec-10-9",                 # 本章小结 -> 10.9
        "sec-10-11": "sec-10-9",                 # 原 10.11 本章小结 -> 10.9
        "sec-u-6410c51167": "sec-u-053fe8fb13",  # E10-26 坏麦置零重算 MVDR
        "sec-u-58bc31716f": "sec-u-c2117cb5a5",  # E10-26 Dead Mic Subarray MVDR (EN)
    },
    "11_selection-guide.md": {
        "sec-u-ecf5494b60": "sec-u-cb1d9c444c",  # v2.0: 11. 总结与选型指南 -> 全场景阵列系统选型与验收压轴总指南
        "sec-u-65c140a10b": "sec-u-1cf1ad108e",  # E11-01旧题4标题
        "sec-u-1cf1ad108e": "sec-u-a08378b898",  # E11-01
        "sec-u-b2f4d38876": "sec-u-9348337294",  # E11-02
        "sec-u-994102bab0": "sec-u-c1060fa0f9",  # E11-03
        "sec-u-67b9b2107f": "sec-u-2499dabbff",  # E11-04
        "sec-u-b322947d6d": "sec-u-4284a6861e",  # E11-05
        "sec-u-7b9a84ce60": "sec-u-901b881949",  # E11-06
        "sec-u-a3b87b0c99": "sec-u-0ac305697e",  # E11-07
    },
    "12_appendix-symbols-math.md": {
        "sec-16-3-5": "sec-16-3",
        "sec-16-3-6": "sec-16-3",
        "sec-16-3-7": "sec-16-3",
        "sec-16-3-8": "sec-16-3-3",
        "sec-16-3-9": "sec-16-3-3",
        "sec-16-3-10": "sec-16-3-3",
        "sec-16-3-11": "sec-16-3-2",
        "sec-u-6ce2c569c7": "sec-16-4",          # old E16-07 pruned
        "sec-u-10a0b6ac2d": "sec-u-a2ed8e6072",  # old E16-08 -> E16-07
        "sec-u-e9ca3332f8": "sec-16-4",          # old E16-09 pruned
        "sec-u-723599188d": "sec-16-4",          # old E16-10 pruned
        "sec-u-d2443c8742": "sec-16-4",          # old E16-11 pruned
        "sec-u-058a6268ba": "sec-u-0b918e5d39",  # old E16-12 -> E16-08
        "sec-u-aebef34090": "sec-u-8fee69c59c",  # old E16-13 -> E16-09
        "sec-u-7bf1c7588b": "sec-u-1f33bf7dc5",  # old E16-14 -> E16-10
        "sec-u-a87d89ce6d": "sec-u-b7c6ebe600",  # old E16-15 merged into E16-14
        "sec-u-ff8521801e": "sec-u-ee4c3e8f61",  # old E16-16 -> E16-11
        "sec-u-7cb5badab0": "sec-u-76145f9ed0",  # old E16-17 -> E16-12
        "sec-u-401a933cc4": "sec-u-261df26518",  # old E16-18 -> E16-13
        "sec-u-0cf65b9988": "sec-u-b7c6ebe600",  # old E16-19 -> E16-14
        "sec-u-670d7ca59e": "sec-u-6f6ba9c2c8",  # old E16-20 -> E16-15
        "sec-u-0e76cc66ab": "sec-16-4",          # old E16-21 pruned
        "sec-u-c1e472a7cd": "sec-u-41074552da",  # MWF 参考目标与噪声权重极限 -> 波束形成与阵列度量
        "sec-u-1cca3f1d19": "sec-u-41074552da",  # MWF Reference Target & Noise Weight Limit (EN) -> Beamforming & Array Metrics
    },
    "13_appendix-guide.md": {
        "sec-u-b74f82c81d": "sec-u-36ad23ae3f",
        "sec-13-3-1": "sec-u-36ad23ae3f",
        "sec-u-36ad23ae3f": "sec-17-3",          # v2.0: 神经网络前端泛化失配专题并入 §17.3
        "sec-u-69adc71a3e": "sec-u-7db9df573f",  # old E17-05 merged into E17-12
        "sec-u-ddd1562ee5": "sec-u-459edf7e20",  # old E17-06 -> E17-05
        "sec-u-fd4c1380d6": "sec-u-032701b632",  # old E17-07 -> E17-06
        "sec-u-84c390b4b7": "sec-u-471e180f3e",  # old E17-08 -> E17-07
        "sec-u-290348b839": "sec-u-16608f4cde",  # old E17-09 -> E17-08
        "sec-u-5e2cfdc863": "sec-u-69a1412d8e",  # old E17-10 merged into E17-11
        "sec-u-852b50db5d": "sec-u-990d0e2aed",  # old E17-11 -> E17-09
        "sec-u-a41bfbbab5": "sec-u-fe30a89239",  # old E17-12 -> E17-10
        "sec-u-d44d703e08": "sec-u-7db9df573f",  # old E17-13 merged into E17-12
        "sec-u-a237f010d4": "sec-u-69a1412d8e",  # old E17-14 -> E17-11
        "sec-u-def2767fe6": "sec-u-7db9df573f",  # old E17-15 merged into E17-12
        "sec-u-3396687cce": "sec-u-e78e69cadc",  # old E17-16 -> E17-13
    },
    "01_spatial_and_tracking.md": {
        "sec-u-8b9c858ba6": "sec-u-3799f712f4",
        "sec-u-37b31460d5": "sec-u-29a552e820",
        "sec-u-edf4b8ff8e": "sec-u-29a552e820",
        "sec-u-e77feefd5d": "sec-u-44f8932823",
        "sec-u-3ee9a1ab52": "sec-2-1",
        "sec-u-48f1c42c46": "sec-2-2",
        "sec-u-3d6b2ce923": "sec-2-3",
        "sec-u-6a61e9b954": "sec-2-5",
        "sec-u-3c235c5743": "sec-4-4",
        "sec-u-762739c4a4": "sec-4-4",
        "sec-u-df9f7dd673": "sec-u-da2f30d0d8",
        "sec-u-4f17d81ab8": "sec-4-1",
        "sec-u-14096ab533": "sec-4-1",
        "sec-u-0d0023e53d": "sec-4-1",
        "sec-u-e6d3ae2d90": "sec-4-1",
        "sec-u-88bce88ff1": "sec-4-1",
        "sec-u-ae43274b28": "sec-4-3",
        "sec-u-c2e155aff6": "sec-4-3",
        "sec-u-b98bc1f6c5": "sec-4-3",
        "sec-u-a2ce258385": "sec-4-3",
        "sec-u-f81f3017be": "sec-4-4",
        "sec-u-cda6f81e9e": "sec-4-4",
        "sec-u-86835e9f15": "sec-4-4",
        "sec-u-d2ce7266a5": "sec-4-6",
        "sec-u-64527cd7d5": "sec-4-6",
        "sec-u-19e00c3ae6": "sec-4-6",
        "sec-u-4bad3720c3": "sec-4-6",
        "sec-u-7f517c9f60": "sec-u-26d5cf6d28",
        "sec-u-65a9c1d17e": "sec-5-1",
        "sec-u-7e24e6c4ae": "sec-5-2",
        "sec-u-7fcf5968cb": "sec-5-2",
        "sec-u-effbbfad1b": "sec-5-2",
        "sec-u-486ddf2576": "sec-5-5",
        "sec-u-fa408aa2da": "sec-5-5",
        "sec-u-8ba70cfd2d": "sec-5-5",
        "sec-u-c0a024e357": "sec-5-5",
        "sec-u-b6af7f4fc2": "sec-u-a16f6b51b4",
        "sec-u-835ddde3b3": "sec-u-a16f6b51b4",
        "sec-u-89e3de99ed": "sec-u-a16f6b51b4",
        "sec-u-1c1ba66f07": "sec-u-56e8c51a84",
        "sec-u-bf981c17a8": "sec-6-1",
        "sec-u-c96c7f9e8c": "sec-6-2",
        "sec-u-fedcbffad1": "sec-6-2",
        "sec-u-9edfa2c863": "sec-6-2",
        "sec-u-3b6c04b2a3": "sec-6-2",
        "sec-u-d9a8c79bf4": "sec-6-3",
        "sec-u-6cecb2857f": "sec-4-2",
        "sec-u-53d2c627e9": "sec-2-5",
        "sec-u-17e7aaa6b6": "sec-u-71f5ec061c",
        "sec-u-8e8254667a": "sec-6-1",
        "sec-u-e0bdc331bd": "sec-4-7",
        "sec-u-6b64e55480": "sec-4-7",
        "sec-u-17869a65d7": "sec-4-7",
        "sec-u-ba4afab0bf": "sec-4-7",
        "sec-u-6a2d446690": "sec-4-7",
        "sec-u-be3da7d4e5": "sec-5-3",
        "sec-u-a3f8971b9f": "sec-5-3",
        "sec-u-3b28883a77": "sec-5-3",
        "sec-u-305fd5299c": "sec-5-3",
        "sec-u-2973a53a28": "sec-5-6",
        "sec-u-c9572db077": "sec-5-6",
        "sec-u-0e0c8616fe": "sec-5-6",
        "sec-u-d08d24175d": "sec-5-6",
        "sec-u-b28005a110": "sec-6-4",
        "sec-u-03df0aa16c": "sec-6-4",
        "sec-u-1ca23edba5": "sec-4-5",
        "50-mcra由局部最小值控制噪声更新": "sec-5-6",
        "50-mcra-noise-updating-controlled-by-local-spectral-minima": "sec-5-6",
    },
    "02_aec_wpe_separation.md": {
        "sec-u-a50069874f": "sec-u-bc69826562",
        "sec-u-fa3258a616": "sec-u-153101696e",
        "sec-u-b4a8796399": "sec-1-1",
        "sec-u-1dd1670aa9": "sec-1-1",
        "sec-u-fda0188e9c": "sec-1-3",
        "sec-u-a93b05fa91": "sec-1-2",
        "sec-u-67006d2ebf": "sec-1-3",
        "sec-u-dd6f9a17f8": "sec-1-3",
        "sec-u-698f93a038": "sec-1-4",
        "sec-u-a845a457fb": "sec-1-2",
        "sec-u-302b8c0dd2": "sec-1-3",
        "sec-u-8e22a80704": "sec-1-5",
        "sec-u-1300690ea9": "sec-1-5",
        "sec-u-03aecac786": "sec-1-5",
        "sec-u-cba4234291": "sec-1-5",
        "sec-u-ea8dc82611": "sec-1-5",
        "sec-u-41a5bae884": "sec-1-5",
        "sec-u-60832f7073": "sec-1-5",
        "sec-u-6ee7786c31": "sec-1-3",
        "sec-u-f8107faa28": "sec-5-1",
        "sec-u-554a416873": "sec-1-5",
        "sec-u-414874cf76": "sec-u-4cdbc0db10",
        "sec-u-4efc4564fc": "sec-2-1",
        "sec-u-737de64b9e": "sec-2-1",
        "sec-u-49f4460e24": "sec-2-1",
        "sec-u-1555628bd8": "sec-2-2",
        "sec-u-1910126ff5": "sec-2-2",
        "sec-u-3798ef1cef": "sec-2-2",
        "sec-u-0a7d5009c5": "sec-2-3",
        "sec-u-087519cc0d": "sec-2-2",
        "sec-u-068ea4cacb": "sec-2-4",
        "sec-u-6d164d146e": "sec-2-4",
        "sec-u-841a085a72": "sec-5-2",
        "sec-u-c2af656433": "sec-u-f627e54c66",
        "sec-u-c80a69a466": "sec-3-1",
        "sec-u-0718656403": "sec-3-1",
        "sec-u-9634a3665c": "sec-3-1",
        "sec-u-33c6998620": "sec-3-2",
        "sec-u-9fcc8ba52d": "sec-3-2",
        "sec-u-fb1833f6e0": "sec-3-2",
        "sec-u-5e72f47863": "sec-3-2",
        "sec-u-3023cd7bdf": "sec-3-3",
        "sec-u-30dd276a58": "sec-3-3",
        "sec-u-46f9265e88": "sec-3-3",
        "sec-u-bf242c08f7": "sec-3-2",
        "sec-u-3c4b652a1b": "sec-4-5",
        "sec-u-464e031b0e": "sec-u-0c640580ef",
        "sec-u-41f098be4f": "sec-4-1",
        "sec-u-501df0dd9a": "sec-4-1",
        "sec-u-71d06ae060": "sec-4-1",
        "sec-u-155c6d756e": "sec-4-1",
        "sec-u-6a94688222": "sec-4-1",
        "sec-u-90cb49faf2": "sec-4-1",
        "sec-u-5f31c5058e": "sec-4-1",
        "sec-u-280b9bd42e": "sec-4-4",
        "sec-u-18f9e835f2": "sec-4-3",
        "sec-u-867bd32313": "sec-4-4",
        "sec-u-3b78d29bc2": "sec-4-4",
        "sec-u-6c5c43a9a1": "sec-4-4",
        "sec-u-cf0cca4e31": "sec-4-1",
        "sec-u-f2eaba4cb8": "sec-4-4",
        "sec-u-f3d761cfdb": "sec-4-2",
        "sec-u-a7c7a9ac23": "sec-4-4",
        "sec-u-35c49c683c": "sec-4-4",
        "sec-u-372b17bd11": "sec-4-4",
        "sec-u-0ca38e4c04": "sec-4-4",
        "sec-u-0b88c190da": "sec-4-4",
        "sec-u-512762f4a8": "sec-4-6",
        "a06-aec3-的延迟线性抵消残余抑制与舒适噪声": "sec-1-3",
    },
    "03_industrial_deployment.md": {
        "1-audio-capture-clocking-and-continuous-streams": "sec-u-03f1a5a96c",
        "1-采集时钟与连续流": "sec-u-03f1a5a96c",
        "2-noise-estimation-voice-activity-and-gain-control": "sec-u-35a3d281af",
        "2026-10-01-bounded-execution-of-five-pinned-source-contracts": "sec-6-1",
        "2026-10-01五项固定源码合同的受限执行": "sec-6-1",
        "3-dsp-固件与模块配合": "sec-u-3f58274fe9",
        "3-embedded-dsp-firmware-and-inter-module-control-coupling": "sec-u-3f58274fe9",
        "4-neural-inference-runtimes-and-memory-budgets": "sec-3-3",
        "4-模型运行时与资源": "sec-3-3",
        "5-evaluation-datasets-and-scorer-reproducibility": "sec-u-bc92b509e7",
        "5-数据与评分可复现性": "sec-u-bc92b509e7",
        "6-turning-upstream-repositories-into-executable-pipeline-experiments": "sec-4-3",
        "6-怎样把项目变成可执行实验": "sec-4-3",
        "7-independent-comparisons-of-resampling-loudness-scoring-file-io-and-block-floating-point-interfaces": "sec-u-03f1a5a96c",
        "7-重采样测量与数值接口的独立对照": "sec-u-03f1a5a96c",
        "8-distributed-node-observations-filter-updates-and-network-timelines": "sec-u-ce73cd7d4c",
        "8-分布式节点的观测更新与网络时间轴": "sec-u-ce73cd7d4c",
        "9-chapter-10-current-upstream-interface-re-verification-and-runtime-boundaries": "sec-6-2",
        "9-第10章当前原接口复验与运行边界": "sec-6-2",
        "architectural-changes-relative-to-general-purpose-inference-engines": "sec-3-3",
        "blocking-sleeps-and-latency-counter-quirks-in-the-pinned-ladspa-plugin": "sec-2-3",
        "chime-包装层的固定版本控制流边界": "sec-4-2",
        "control-flow-quirks-in-the-pinned-chime-scoring-wrapper": "sec-4-2",
        "executed-constructed-signal-with-inter-sample-true-peaks": "sec-2-2",
        "executed-on-original-python-api-exceptions-sentinels-and-finite-zero-input-scores": "sec-4-1",
        "executed-variable-ratio-resampling-and-slewing-under-two-stage-known-clock-drift": "sec-u-d6c724cc97",
        "execution-tiers-and-re-runnable-entry-points-for-the-meeting-scoring-audit": "sec-4-2",
        "from-stationary-noise-floors-to-controlled-online-noise-tracking": "sec-2-1",
        "headtail-sample-framing-and-model-object-lifetime": "sec-2-3",
        "i01-portaudio-callbacks-and-hardware-timestamps": "sec-1-1",
        "i01portaudio-回调与设备时间戳": "sec-1-1",
        "i02-alsa-pcm-state-machine-and-xrun-recovery": "sec-1-1",
        "i02alsa-pcm-状态与恢复": "sec-1-1",
        "i03-pipewires-four-aec-streams": "sec-1-2",
        "i03pipewire-的-aec-四条流": "sec-1-2",
        "i04-stateful-sample-rate-conversion-in-libsamplerate": "sec-u-d162cb1036",
        "i04libsamplerate-的有状态重采样": "sec-u-d162cb1036",
        "i05-speexdsp-streaming-resampler-and-echo-ring-buffers": "sec-2-1",
        "i05speexdsp-的流式转换与回声缓冲": "sec-2-1",
        "i06-webrtc-legacy-gmm-vad": "sec-2-2",
        "i06webrtc-传统-vad": "sec-2-2",
        "i07-webrtc-agc2": "sec-2-2",
        "i07webrtc-agc2": "sec-2-2",
        "i08-silero-vad-chunk-sizes-and-recurrent-state": "sec-2-2",
        "i08silero-vad-的块与状态": "sec-2-2",
        "i09-deepfilternet-end-to-end-execution-paths": "sec-2-3",
        "i09deepfilternet-的完整运行路径": "sec-2-3",
        "i10-xmos-libvoice-aec-and-delay-control": "sec-3-2",
        "i10xmos-libvoice-的-aec-与延迟控制": "sec-3-2",
        "i11-xmos-interference-canceller-ic-and-vnr-control-coupling": "sec-3-2",
        "i11xmos-ic-与-vnr-的控制关系": "sec-3-2",
        "i12-xmos-ns-agc-and-inter-stage-metadata-plumbing": "sec-3-2",
        "i12xmos-nsagc-与上游元数据": "sec-3-2",
        "i13-sound-open-firmware-sof-fixed-time-domain-beamforming-tdfb": "sec-3-2",
        "i13sof-的固定时域波束形成": "sec-3-2",
        "i14-sof-firmware-sample-rate-conversion-src-and-topology-routing": "sec-3-2",
        "i14sof-的采样率转换与拓扑": "sec-3-2",
        "i15-arm-cmsis-dsp-q15-fixed-point-fir": "sec-3-1",
        "i15cmsis-dsp-的-q15-fir": "sec-3-1",
        "i16-arm-cmsis-nn-quantized-kernels": "sec-3-3",
        "i16cmsis-nn-量化内核": "sec-3-3",
        "i17-tensorflow-lite-micro-tensorarena-and-audio-front-ends": "sec-3-3",
        "i17tensorflow-lite-micro-的内存与音频前端": "sec-3-3",
        "i18-onnx-runtime-threading-execution-providers-and-io-binding": "sec-3-3",
        "i18onnx-runtime-的线程提供程序与状态": "sec-3-3",
        "i19-local-dnsmos-prediction": "sec-4-1",
        "i19dnsmos-本地预测": "sec-4-1",
        "i20-aecmos-input-alignment-and-challenge-scoring-windows": "sec-4-1",
        "i20aecmos-的输入与评分区间": "sec-4-1",
        "i21-chime-8-data-preparation-text-normalization-and-multi-talker-meeting-scoring": "sec-4-2",
        "i21chime-8-数据准备文本规范化与会议评分": "sec-4-2",
        "i22-libsoxr-ratio-direction-slewing-and-output-delay": "sec-u-d6c724cc97",
        "i22libsoxr-的比率渐变与输出延迟": "sec-u-d6c724cc97",
        "i23-libebur128-integrated-loudness-and-true-peak": "sec-2-2",
        "i23libebur128-的响度与真峰值": "sec-2-2",
        "i24-pystoi-stoi-estoi-and-invalid-score-handling": "sec-4-1",
        "i24pystoi-的-stoiestoi-与无效评分": "sec-4-1",
        "i25-visqol-operating-modes-model-assets-and-bazel-dependencies": "sec-4-1",
        "i25visqol-的模式模型与构建依赖": "sec-4-1",
        "i26-libsndfile-frame-counts-amplitude-normalization-and-short-reads": "sec-1-1",
        "i26libsndfile-的帧数幅度转换与短读": "sec-1-1",
        "i27-libxcoremath-block-floating-point-and-reference-kernels": "sec-3-1",
        "i27libxcoremath-的块浮点与参考内核": "sec-3-1",
        "i28-fastenhancer-explicit-streaming-caches-and-single-channel-denoising": "sec-2-3",
        "i28fastenhancer-的显式流式状态与单通道降噪": "sec-2-3",
        "i29-stk-delayl-fractional-delay-magnitude-attenuation-and-cross-block-state": "sec-1-4",
        "i29stk-delayl-的分数延迟幅度误差与跨块状态": "sec-1-4",
        "i30-rnnoise-amplitude-scaling-frame-state-and-demo-headtail-framing": "sec-2-3",
        "i30rnnoise-的幅度单位帧状态与演示程序首尾": "sec-2-3",
        "i31-faster-enhancerc-custom-quantized-c-runtime-and-real-time-pacing": "sec-3-3",
        "i31faster-enhancerc-的专用量化运行时与节奏测试": "sec-3-3",
        "i32-execution-scope-of-the-pinned-industrial-interface-diagnostics": "sec-6-1",
        "i32固定工业接口诊断的执行范围": "sec-6-1",
        "i33-signal-model-and-convergence-guarantees-of-original-danse": "sec-5-1",
        "i33原始danse的模型与收敛保证": "sec-5-1",
        "i34-filter-update-ordering-and-paper-hyperparameters-in-wola-danse-source-code": "sec-5-1",
        "i34wola源码的滤波时序与论文配置": "sec-5-1",
        "i35-what-tree-topologies-low-rank-gevd-statistics-and-sro-compensation-each-change": "sec-5-1",
        "i35拓扑低秩统计与采样率补偿分别改变什么": "sec-5-1",
        "i36-rtp-timestamps-reference-clocks-and-dante-platform-boundaries": "sec-5-2",
        "i36rtp时间戳参考时钟与dante的适用范围": "sec-5-2",
        "i37-compute-payload-bitrates-first-before-budgeting-link-bandwidth": "sec-5-2",
        "i37先算有效负载再讨论链路带宽": "sec-5-2",
        "industrial-audio-implementation-from-capture-and-state-management-to-deployment-and-scoring": "sec-u-5b1890d8c8",
        "licensing-sparse-source-selection-and-reproduction-gaps": "sec-3-3",
        "missing-sessions-must-never-vanish-silently-from-corpus-denominators": "sec-4-2",
        "native-execution-contract-for-the-original-c-word-edit-alignment-kernels": "sec-u-7f46378259",
        "output-stream-slots-vs-speaker-identities-govern-which-wer-metric-applies": "sec-4-2",
        "sec-u-0117f1f4ae": "sec-4-1",
        "sec-u-02c31a65f7": "sec-3-3",
        "sec-u-046a9ce6d1": "sec-2-3",
        "sec-u-063bc4c63b": "sec-1-4",
        "sec-u-08a6a9e17d": "sec-6-1",
        "sec-u-091929f58a": "sec-5-1",
        "sec-u-0c2074e6e4": "sec-4-3",
        "sec-u-0c72d1d47f": "sec-2-3",
        "sec-u-0e5555c0dc": "sec-6-1",
        "sec-u-0e9e8ec292": "sec-2-3",
        "sec-u-0ed8042851": "sec-3-3",
        "sec-u-0fb6d35ae8": "sec-5-1",
        "sec-u-11ef533e43": "sec-u-d6c724cc97",
        "sec-u-1336ddbb4b": "sec-2-1",
        "sec-u-150ad75236": "sec-2-1",
        "sec-u-171d6da09f": "sec-2-3",
        "sec-u-173f061431": "sec-2-3",
        "sec-u-17cde473cf": "sec-2-2",
        "sec-u-190a5c307c": "sec-2-2",
        "sec-u-1bbe2193f4": "sec-3-2",
        "sec-u-1e3f98c2ea": "sec-2-3",
        "sec-u-246c3fcf5d": "sec-3-2",
        "sec-u-254bec95cc": "sec-3-2",
        "sec-u-2e4e51b507": "sec-3-3",
        "sec-u-2ec090dace": "sec-1-1",
        "sec-u-309f4bf9c4": "sec-2-3",
        "sec-u-31bcc3776a": "sec-u-bc92b509e7",
        "sec-u-32e86cc0d6": "sec-5-2",
        "sec-u-33a72c7ffb": "sec-5-2",
        "sec-u-346906cda5": "sec-3-1",
        "sec-u-3623551091": "sec-3-3",
        "sec-u-38c15d97a1": "sec-4-1",
        "sec-u-39d396e1a1": "sec-1-1",
        "sec-u-3a58b159ae": "sec-1-1",
        "sec-u-3b047d8366": "sec-3-2",
        "sec-u-3b3d8bde5a": "sec-3-3",
        "sec-u-3bc5e8b519": "sec-2-2",
        "sec-u-3caa3d03bc": "sec-u-ce73cd7d4c",
        "sec-u-3dc17a0572": "sec-4-1",
        "sec-u-4192923f5a": "sec-2-3",
        "sec-u-4356f689a9": "sec-3-1",
        "sec-u-46d6951108": "sec-2-2",
        "sec-u-5022078f41": "sec-2-2",
        "sec-u-51fda8b0b9": "sec-u-d6c724cc97",
        "sec-u-557705c341": "sec-4-1",
        "sec-u-56a16361da": "sec-3-3",
        "sec-u-56fdf18927": "sec-5-1",
        "sec-u-57d568ccd0": "sec-2-1",
        "sec-u-58a2986e0d": "sec-2-1",
        "sec-u-5a055256de": "sec-4-1",
        "sec-u-5b85258f0c": "sec-4-2",
        "sec-u-6099ca8f7a": "sec-2-2",
        "sec-u-610e98fdc6": "sec-4-1",
        "sec-u-623d5b4e44": "sec-3-3",
        "sec-u-627767ab3c": "sec-1-1",
        "sec-u-62830032b8": "sec-4-3",
        "sec-u-65aef5b188": "sec-1-1",
        "sec-u-68c49637a1": "sec-6-2",
        "sec-u-6cc2644b4f": "sec-6-2",
        "sec-u-7371fbfb85": "sec-u-d162cb1036",
        "sec-u-7a14227615": "sec-3-2",
        "sec-u-7c40160c4c": "sec-3-3",
        "sec-u-7e58b6ad87": "sec-3-3",
        "sec-u-80835555b0": "sec-3-2",
        "sec-u-80a34e847d": "sec-3-3",
        "sec-u-8533b24d85": "sec-5-1",
        "sec-u-858e7feb3c": "sec-1-1",
        "sec-u-8b0f4e9e71": "sec-u-d162cb1036",
        "sec-u-8b8032afe7": "sec-u-35a3d281af",
        "sec-u-8ce6511f97": "sec-6-1",
        "sec-u-8dba4aa6c5": "sec-u-bc92b509e7",
        "sec-u-8e0e56db4b": "sec-u-d6c724cc97",
        "sec-u-8e8a99af45": "sec-u-7f46378259",
        "sec-u-8fb4eb2356": "sec-3-3",
        "sec-u-94b56138a3": "sec-u-03f1a5a96c",
        "sec-u-98192a0072": "sec-3-2",
        "sec-u-9a17ca2059": "sec-4-1",
        "sec-u-9ce3fbcc77": "sec-u-7f46378259",
        "sec-u-9dcb4f43fe": "sec-2-3",
        "sec-u-9e167eb936": "sec-4-2",
        "sec-u-9e268d57ad": "sec-u-3f58274fe9",
        "sec-u-a321f83a4b": "sec-4-2",
        "sec-u-a8dd91f647": "sec-2-3",
        "sec-u-adb309f584": "sec-1-2",
        "sec-u-ae498c9777": "sec-2-2",
        "sec-u-b1a4a4acde": "sec-6-1",
        "sec-u-b21a0a553b": "sec-2-3",
        "sec-u-b4f622ff75": "sec-4-2",
        "sec-u-b66df54064": "sec-u-5b1890d8c8",
        "sec-u-b73874ddcd": "sec-2-2",
        "sec-u-b96df2cfe1": "sec-3-3",
        "sec-u-bdfe7c3c4d": "sec-3-3",
        "sec-u-c14add5e0a": "sec-u-3f58274fe9",
        "sec-u-c1ab5bb9a4": "sec-5-2",
        "sec-u-c1fb808251": "sec-4-1",
        "sec-u-c1fcaf5d32": "sec-4-2",
        "sec-u-c304862438": "sec-4-1",
        "sec-u-c4c210f2a6": "sec-4-2",
        "sec-u-c5eff06988": "sec-4-2",
        "sec-u-c6f2f4370c": "sec-u-d6c724cc97",
        "sec-u-c834e7ed2f": "sec-u-ce73cd7d4c",
        "sec-u-c9173010b1": "sec-5-2",
        "sec-u-c91bbf25e4": "sec-3-1",
        "sec-u-c950a8a0bf": "sec-4-1",
        "sec-u-cc488404cc": "sec-3-2",
        "sec-u-d15a5b493f": "sec-2-3",
        "sec-u-d1edc87d16": "sec-u-5b1890d8c8",
        "sec-u-d38dabb8c2": "sec-4-2",
        "sec-u-d4ce5ef2cc": "sec-3-2",
        "sec-u-d57a1c186a": "sec-3-3",
        "sec-u-d79a5350f7": "sec-4-2",
        "sec-u-da4ca81f61": "sec-2-2",
        "sec-u-da79aee241": "sec-2-3",
        "sec-u-db7c929f68": "sec-4-2",
        "sec-u-dbbd10c9d3": "sec-3-3",
        "sec-u-dd0feef1ad": "sec-5-1",
        "sec-u-dfc3cf2e49": "sec-u-03f1a5a96c",
        "sec-u-e2b42c7089": "sec-3-1",
        "sec-u-e657b2cd4d": "sec-u-03f1a5a96c",
        "sec-u-e65f31b828": "sec-1-2",
        "sec-u-e8c2d0c446": "sec-4-2",
        "sec-u-eb23f6c806": "sec-3-2",
        "sec-u-edb8e5bcf6": "sec-4-2",
        "sec-u-eef8cfe146": "sec-2-3",
        "sec-u-f1f6990f01": "sec-5-1",
        "sec-u-f40728006e": "sec-3-3",
        "sec-u-f51b76c97c": "sec-1-4",
        "sec-u-f8c031e02a": "sec-2-2",
        "sec-u-ffac6d1f19": "sec-u-03f1a5a96c",
        "utterance-granularity-word-timestamps-and-diagnostic-metric-boundaries": "sec-4-2",
        "why-float-buffers-do-not-imply-unit-normalized-amplitude": "sec-2-3",
        "why-frame-deadline-pacing-differs-from-unpaced-file-throughput": "sec-3-3",
        "why-host-callback-counts-cannot-stand-in-for-model-hop-counts": "sec-2-3",
        "为什么按帧期限送数据": "sec-3-3",
        "从固定噪声功率到受控的在线更新": "sec-2-1",
        "原c词编辑核的独立执行合同": "sec-u-7f46378259",
        "原接口实跑异常哨兵与静音有限值": "sec-4-1",
        "宿主回调次数不能直接换成模型帧数": "sec-2-3",
        "工业音频实现从采集状态到部署和评分": "sec-u-5b1890d8c8",
        "已运行两段已知时钟下的可变比率与渐变": "sec-u-d6c724cc97",
        "已运行采样点之间出现峰值的构造信号": "sec-2-2",
        "浮点容器不代表归一化幅度": "sec-2-3",
        "相对通用推理器改变什么": "sec-3-3",
        "缺失会话不能随意从统计分母中消失": "sec-4-2",
        "许可源码选集和复现缺口": "sec-3-3",
        "诊断的执行层次与复算入口": "sec-4-2",
        "话段词时间与诊断指标的适用范围": "sec-4-2",
        "输出槽位与说话人身份决定评分口径": "sec-4-2",
        "锁定插件的等待与延迟状态边界": "sec-2-3",
        "首尾样本和模型生命周期": "sec-2-3",
    },
    "04_source_reproduction.md": {
        "sec-u-3b6143dc0a": "sec-5-2",
        "8-固定分布式源码静态合同原函数与完整算法": "sec-5-2",
        "sec-u-ce14b272d7": "sec-5-2",
        "原matlab静态合同与五项独立控制": "sec-5-2",
        "1-define-the-reproduction-target-first": "sec-u-c317881406",
        "1-先确定复现对象": "sec-u-c317881406",
        "10-two-source-entry-points-from-the-book-overview-synchronization-interfaces-and-meeting-scoring": "sec-4-1",
        "10-导读的两个来源入口同步接口与会议评分": "sec-4-1",
        "11-chapter-5-current-upstream-method-contracts-and-phase-controls": "sec-5-1",
        "11-第5章当前原方法合同与相位控制": "sec-5-1",
        "12-chapter-8-author-overiva-and-meco-sources-and-historical-provenance": "sec-u-8d0d8028ce",
        "12-第8章作者overiva与meco来源及历史状态": "sec-u-8d0d8028ce",
        "13-acoustic-imaging-upstream-implementations-pinned-author-code-and-current-reports": "sec-5-1",
        "13-成像原实现固定作者代码与当前报告": "sec-5-1",
        "131-the-21-plain-text-upstream-files-actually-fetched": "sec-5-1",
        "131-实际取得的21个原文本": "sec-5-1",
        "132-full-lockfile-verification-and-historical-provenance": "sec-5-1",
        "132-整表核验与历史身份": "sec-5-1",
        "133-bounded-original-upstream-methods-executed": "sec-5-1",
        "133-实际执行的限定原方法": "sec-5-1",
        "2-pinned-commits-and-local-worktrees": "sec-u-90a5418e92",
        "2-固定提交与本地文件": "sec-u-90a5418e92",
        "3-aligning-data-interfaces": "sec-u-dc4f3bc5ff",
        "3-对齐数据接口": "sec-u-dc4f3bc5ff",
        "4-designing-independent-experiments-by-algorithm-family": "sec-u-8d0d8028ce",
        "4-每类算法怎样做独立实验": "sec-u-8d0d8028ce",
        "5-required-fields-for-logging-reproduction-results": "sec-u-dc4f3bc5ff",
        "5-记录结果的必要字段": "sec-u-dc4f3bc5ff",
        "6-when-candidates-are-ready-for-hardware-comparison": "sec-u-b62a693ad3",
        "6-何时可以进入设备比较": "sec-u-b62a693ad3",
        "7-actual-interface-checks-on-pinned-fractional-delay-components": "sec-u-8d0d8028ce",
        "7-固定延迟组件的实际接口对照": "sec-u-8d0d8028ce",
        "8-pinned-distributed-source-code-source-audits-original-helpers-and-complete-algorithms": "sec-5-2",
        "8-固定分布式源码源码核查原函数与完整算法": "sec-5-2",
        "9-verifying-historical-reports-after-source-index-expansions": "sec-2-1",
        "9-来源索引扩充后怎样核验旧报告": "sec-2-1",
        "actual-behavior-of-three-original-functions-across-16-top-level-test-cases": "sec-5-2",
        "aec-and-dereverberation": "sec-u-8d0d8028ce",
        "aec-与去混响": "sec-u-8d0d8028ce",
        "appendix-a-least-squares-fallback-numerical-rank-and-physical-objectives": "sec-5-3",
        "appendix-b-aligning-research-tasks-and-revisions-before-reproducing": "sec-5-3",
        "arraydps-refine-bounded-research-index-for-single-target-enhancement": "sec-5-3",
        "arraydps-refine单目标增强的有限研究入口": "sec-5-3",
        "blind-source-separation-and-neural-systems": "sec-u-8d0d8028ce",
        "chapter-4-newly-indexed-sources-and-current-bounded-invocations": "sec-u-8d0d8028ce",
        "chapter-6-external-aec-interface-diagnostics": "sec-u-8d0d8028ce",
        "chapter-7-arrival-delay-controls-and-current-source-provenance": "sec-u-8d0d8028ce",
        "chapter-9-114-item-source-provenance-and-current-tracking-reports": "sec-u-8d0d8028ce",
        "effective-entry-points-auxiliary-assets-and-computational-boundaries": "sec-5-3",
        "engineering-interface-experiments-and-planned-scoring-checks": "sec-u-b62a693ad3",
        "executed-experiments-and-re-runnable-entry-points": "sec-u-b62a693ad3",
        "fetching-verification-and-current-ground-truth-status": "sec-4-1",
        "libricss-why-the-scoring-protocol-is-part-of-system-input": "sec-4-1",
        "libricss评分协议也是系统输入的一部分": "sec-4-1",
        "localization-and-beamforming": "sec-u-8d0d8028ce",
        "original-matlab-source-inspection-and-five-independent-controls": "sec-5-2",
        "re-running-audits-and-unexecuted-candidates": "sec-5-2",
        "sec-13-1": "sec-5-1",
        "sec-13-2": "sec-5-1",
        "sec-13-3": "sec-5-1",
        "sec-u-01cc15d183": "sec-u-8d0d8028ce",
        "sec-u-02d03cc4b3": "sec-u-8d0d8028ce",
        "sec-u-06e511c9b9": "sec-u-8d0d8028ce",
        "sec-u-06fdfaf820": "sec-5-2",
        "sec-u-097bd9a51f": "sec-5-2",
        "sec-u-0da64dca27": "sec-u-8d0d8028ce",
        "sec-u-0f9fac89c1": "sec-5-2",
        "sec-u-100a237927": "sec-u-8d0d8028ce",
        "sec-u-103bf11b8a": "sec-4-1",
        "sec-u-137c1dc16f": "sec-u-8d0d8028ce",
        "sec-u-16e8efe96b": "sec-5-3",
        "sec-u-1cd13055df": "sec-5-3",
        "sec-u-21f09af483": "sec-2-1",
        "sec-u-22b5d220d1": "sec-u-8d0d8028ce",
        "sec-u-2504480b2b": "sec-u-b62a693ad3",
        "sec-u-25b450b417": "sec-u-8d0d8028ce",
        "sec-u-282fb01ca8": "sec-5-2",
        "sec-u-2b42b23023": "sec-u-8d0d8028ce",
        "sec-u-2bee700b98": "sec-u-b62a693ad3",
        "sec-u-2dd95e0690": "sec-u-dc4f3bc5ff",
        "sec-u-315dc8eaeb": "sec-u-8d0d8028ce",
        "sec-u-320cf88280": "sec-5-3",
        "sec-u-3a3bbc0329": "sec-u-8d0d8028ce",
        "sec-u-3d107ac3d2": "sec-u-8d0d8028ce",
        "sec-u-3d34e59878": "sec-4-1",
        "sec-u-3ec1a7d79f": "sec-u-dc4f3bc5ff",
        "sec-u-46be873389": "sec-u-8d0d8028ce",
        "sec-u-4898b7d810": "sec-5-2",
        "sec-u-4b553369b8": "sec-u-c317881406",
        "sec-u-56cf8b0bbf": "sec-u-b62a693ad3",
        "sec-u-630cc32c87": "sec-u-c317881406",
        "sec-u-66773d1f94": "sec-5-2",
        "sec-u-678e07d1d5": "sec-u-8d0d8028ce",
        "sec-u-6882e0b4c8": "sec-5-3",
        "sec-u-6a43af803c": "sec-2-1",
        "sec-u-6d973a34e1": "sec-u-8d0d8028ce",
        "sec-u-7126697920": "sec-u-8d0d8028ce",
        "sec-u-743909f6f1": "sec-5-3",
        "sec-u-7f737f21e0": "sec-5-3",
        "sec-u-870d9e9055": "sec-5-2",
        "sec-u-88c5e110dd": "sec-u-b62a693ad3",
        "sec-u-8ae84a2099": "sec-u-dc4f3bc5ff",
        "sec-u-905f4e4a2f": "sec-u-b62a693ad3",
        "sec-u-95c8e317da": "sec-u-8d0d8028ce",
        "sec-u-96ac81c5a8": "sec-u-dc4f3bc5ff",
        "sec-u-98bd5ecb64": "sec-u-8d0d8028ce",
        "sec-u-9c3fc220b6": "sec-5-3",
        "sec-u-a04e37fd68": "sec-4-1",
        "sec-u-a5b86ddcfb": "sec-5-3",
        "sec-u-a91662f52c": "sec-5-1",
        "sec-u-aa7b3777d3": "sec-5-3",
        "sec-u-ac4d3025b1": "sec-u-b62a693ad3",
        "sec-u-af06dd4c7e": "sec-u-8d0d8028ce",
        "sec-u-b47696187e": "sec-5-1",
        "sec-u-b56c5cbc23": "sec-5-1",
        "sec-u-c1b1339ef2": "sec-u-8d0d8028ce",
        "sec-u-c3b689ad06": "sec-4-1",
        "sec-u-c6545a4faa": "sec-4-1",
        "sec-u-c7cc7cc8c3": "sec-5-3",
        "sec-u-c8f62b2f38": "sec-u-90a5418e92",
        "sec-u-d2ee44f04b": "sec-u-8d0d8028ce",
        "sec-u-d50665334b": "sec-4-1",
        "sec-u-dcf88e17a0": "sec-4-1",
        "sec-u-dfcb5e4ffd": "sec-u-90a5418e92",
        "sec-u-e6bb371bcc": "sec-u-8d0d8028ce",
        "sec-u-efb7c03a67": "sec-5-1",
        "sec-u-f318eaba50": "sec-4-1",
        "sec-u-fed06245fd": "sec-5-2",
        "source-tracking-and-engineering-pipelines": "sec-u-8d0d8028ce",
        "tac-author-source-shared-layer-structural-audit-vs-unexecuted-neural-network": "sec-5-3",
        "tac作者源共享结构核验与未执行原网络的界线": "sec-5-3",
        "wasn-separating-clock-drift-estimation-from-known-rate-resampling": "sec-4-1",
        "wasn先区分估计时钟与按已知时钟重采样": "sec-4-1",
        "三个原函数在16组顶层用例中的实际行为": "sec-5-2",
        "原matlab源码核查与五项独立对照": "sec-5-2",
        "复跑与尚未执行的候选": "sec-5-2",
        "定位与波束": "sec-u-8d0d8028ce",
        "工程接口实验与待扩展的评分检查": "sec-u-b62a693ad3",
        "已执行实验与可重跑入口": "sec-u-b62a693ad3",
        "有效入口额外资产与计算边界": "sec-5-3",
        "盲分离与神经系统": "sec-u-8d0d8028ce",
        "第4章新增来源与当前限定调用": "sec-u-8d0d8028ce",
        "第6章外部-aec-接口诊断": "sec-u-8d0d8028ce",
        "第7章到达延迟控制与当前来源身份": "sec-u-8d0d8028ce",
        "第9章114项来源身份与当前追踪报告": "sec-u-8d0d8028ce",
        "获取核验与当前真实状态": "sec-4-1",
        "跟踪与工程处理": "sec-u-8d0d8028ce",
        "附录-a最小二乘回退数值秩与物理目标": "sec-5-3",
        "附录-b先对齐研究方向的任务与版本": "sec-5-3",
    },
    "05_exercises_and_audio.md": {
        "sec-u-c3cb1966de": "sec-u-b92870fad3",
        "61-第16章空间声场与可穿戴阵列对照实验": "sec-u-b92870fad3",
        "sec-u-3d1374a482": "sec-u-316c4ad5ad",
        "62-第17章条件目标提取与近场距离气泡对照实验": "sec-u-316c4ad5ad",
        "461-e13-11平均不变与逐通道等变": "sec-16-2",
        "461-e15-11平均不变与逐通道等变": "sec-16-2",
        "462-e13-12共同幅度尺度与安全能量对数": "sec-16-2",
        "462-e15-12共同幅度尺度与安全能量对数": "sec-16-2",
        "463-e13-13先移时间原点再恢复斜率单位": "sec-16-2",
        "463-e15-13先移时间原点再恢复斜率单位": "sec-16-2",
        "464-e13-14相同rir能量比为何产生不同输出": "sec-16-2",
        "464-e15-14相同rir能量比为何产生不同输出": "sec-16-2",
        "466-e13-15跨过拟合阈值仍可能缺少衰减尾部": "sec-16-2",
        "466-e15-15跨过拟合阈值仍可能缺少衰减尾部": "sec-16-2",
        "471-十八题分别核对什么": "sec-15-1",
        "482-25题的输入答案与代码控制": "sec-16-1",
        "sec-u-461361f106": "sec-6-2",
        "sec-u-ed41d4e99e": "sec-7-2",
        "sec-u-935768b998": "sec-u-dd89f573bc",
        "sec-u-a6bff63869": "sec-u-9117d26eb1",
        "sec-u-a9711d02d4": "sec-u-9117d26eb1",
        "5-第-2-章声学传播与阵列信号模型e02-01e02-20-r01图-264592": "sec-u-9117d26eb1",
        "5-chapter-2-acoustic-propagation-and-array-signal-models-e02-01e02-20-r01-figs-26-45-92": "sec-u-9117d26eb1",
        "sec-u-1e766f61ee": "sec-u-9117d26eb1",
        "sec-u-3fb96712d8": "sec-u-9117d26eb1",
        "5-第-2-章声学传播与阵列信号模型e02-01e02-20-r01图-27364592": "sec-u-9117d26eb1",
        "5-chapter-2-acoustic-propagation-and-array-signal-models-e02-01e02-20-r01-figs-27-36-45-92": "sec-u-9117d26eb1",
        "sec-u-b3676f3cf7": "sec-u-a0fe58a685",
        "sec-u-e26d0dee13": "sec-u-a0fe58a685",
        "6-第-3-章麦克风阵列几何与标定e03-01e03-18图-79464793": "sec-u-a0fe58a685",
        "6-chapter-3-microphone-array-geometry-and-calibration-e03-01e03-18-figs-79-4647-93": "sec-u-a0fe58a685",
        "sec-u-f9ea4ae08b": "sec-u-dd89f573bc",
        "sec-u-970887c4d3": "sec-u-dd89f573bc",
        "7-第-4-章声源定位-doae04-01e04-24图-101348499495": "sec-u-dd89f573bc",
        "7-chapter-4-direction-of-arrival-doa-estimation-e04-01e04-24-figs-1013-4849-9495": "sec-u-dd89f573bc",
        "sec-u-09885fc35b": "sec-u-cd3770d05b",
        "sec-u-571d6d0d63": "sec-u-cd3770d05b",
        "8-第-5-章波束形成e05-01e05-20图-14165051689697": "sec-u-cd3770d05b",
        "8-chapter-5-beamforming-e05-01e05-20-figs-1416-5051-68-9697": "sec-u-cd3770d05b",
        "sec-u-53db7b7217": "sec-u-cd3770d05b",
        "sec-u-f5b5ce952a": "sec-u-cd3770d05b",
        "8-第-5-章波束形成e05-01e05-20图-15165051689697": "sec-u-cd3770d05b",
        "8-chapter-5-beamforming-e05-01e05-20-figs-1516-5051-68-9697": "sec-u-cd3770d05b",
        "sec-u-c44fdcedcb": "sec-u-9b95f07939",
        "sec-u-61ca2db5f6": "sec-u-9b95f07939",
        "9-第-6-章声学回声消除-aece06-01e06-32图-17192527313452536998124": "sec-u-9b95f07939",
        "9-chapter-6-acoustic-echo-cancellation-aec-e06-01e06-32-figs-1719-2527-3134-5253-69-98-124": "sec-u-9b95f07939",
        "sec-u-602186c476": "sec-u-113a2ece5b",
        "sec-u-40cc36b582": "sec-u-113a2ece5b",
        "10-第-7-章去混响与-wpee07-01e07-21图-20547099100": "sec-u-113a2ece5b",
        "10-chapter-7-dereverberation-and-wpe-e07-01e07-21-figs-20-54-70-99100": "sec-u-113a2ece5b",
        "sec-u-4648a8ba46": "sec-u-41bded7a46",
        "sec-u-9e98c1f4ac": "sec-u-41bded7a46",
        "11-第-8-章多通道语音分离e08-01e08-27图-2837385571101103": "sec-u-41bded7a46",
        "11-chapter-8-multi-channel-speech-separation-e08-01e08-27-figs-28-3738-55-71-101103": "sec-u-41bded7a46",
        "sec-u-a0ed094f6e": "sec-u-c94936eb98",
        "sec-u-46c3ce448e": "sec-u-c94936eb98",
        "13-第-10-章实时工程实现与故障恢复e10-01e10-28图-222435575873106107": "sec-u-c94936eb98",
        "13-chapter-10-real-time-engineering-and-fault-recovery-e10-01e10-28-figs-2224-35-5758-73-106107": "sec-u-c94936eb98",
        "sec-u-a18a1411ad": "sec-u-db09e65666",
        "sec-u-dbebd96f71": "sec-u-db09e65666",
        "14-第-11-章系统综合与选型决策e11-01e11-22图-40425974108": "sec-u-db09e65666",
        "14-chapter-11-system-integration-and-selection-decisions-e11-01e11-22-figs-4042-59-74-108": "sec-u-db09e65666",
        "sec-u-e85d12e96f": "sec-u-0567472462",
        "sec-u-e38b77e319": "sec-u-0567472462",
        "19-附录-a符号规范数值陷阱与加权最小二乘e16-01e16-15图-60": "sec-u-0567472462",
        "19-appendix-a-notation-numerical-pitfalls-and-weighted-least-squares-e16-01e16-15-fig-60": "sec-u-0567472462",
        "sec-u-1d7936abed": "sec-u-3ad2eb2972",
        "sec-u-3f1c46b98c": "sec-u-3ad2eb2972",
        "20-附录-b房间仿真通道聚合与综合实战e17-01e17-13-与综合题-117图-3661roomresults": "sec-u-3ad2eb2972",
        "20-appendix-b-room-simulation-channel-aggregation-and-capstone-e17-01e17-13-and-capstone-117-figs-36-61-roomresults": "sec-u-3ad2eb2972",
        "1-running-exercises-by-chapter": "sec-2-1",
        "1-按章节运行": "sec-2-1",
        "10-inverted-channel-polarity-and-target-self-cancellation": "sec-6-1",
        "10-极性接反与目标抵消": "sec-6-1",
        "11-matrix-invertibility-alone-does-not-prevent-severe-noise-amplification": "sec-19-1",
        "11-可逆矩阵也会放大噪声": "sec-19-1",
        "12-r01-spatial-cross-terms-in-a-real-16-mic-river-recording": "sec-5-1",
        "12-r01真实河流录音中的通道相关项": "sec-5-1",
        "13-memoryless-cubic-echo-residual-harmonics-despite-optimal-linear-fit": "sec-9-1",
        "13-非线性回声基频拟合正确仍有残差": "sec-9-1",
        "14-4-microphone-fractional-sample-time-delay-alignment": "sec-7-1",
        "14-四麦分数采样时差": "sec-7-1",
        "15-linear-a-priori-residuals-across-four-short-path-aec-algorithms": "sec-9-1",
        "15-同源短路径-aec-的线性残差": "sec-9-1",
        "16-2-band-haar-subband-cross-band-aliasing-audio": "sec-9-1",
        "16-两带-haar-的交叉项音频": "sec-9-1",
        "17-six-position-image-source-room-simulation-and-srp-phat-localization": "sec-20-1",
        "17-六位置房间响应与定位": "sec-20-1",
        "18-power-spectral-subtraction-spectral-floor-and-musical-noise-residuals": "sec-13-1",
        "18-功率谱减谱地板与残留": "sec-13-1",
        "19-activity-guided-gss-teaching-chain-five-standalone-wavs": "sec-11-2",
        "19-活动导引的-gss-教学链五个独立样本": "sec-11-2",
        "2-conventions-before-auditioning-synthetic-audio": "sec-u-2517930acc",
        "2-合成音频试听前的约定": "sec-u-2517930acc",
        "20-free-field-moving-source-three-standalone-wavs": "sec-12-1",
        "20-自由场移动声源三路独立样本": "sec-12-1",
        "21-clock-synchronization-drift-after-perfect-initial-alignment-100-ppm-sro": "sec-13-1",
        "21-起点对齐以后采样时钟仍会逐渐失步": "sec-13-1",
        "22-high-frequency-roll-off-of-2-tap-linear-fractional-delay-interpolation": "sec-5-2",
        "22-线性分数延迟的幅度失真": "sec-5-2",
        "23-1-sample-inter-channel-misalignment-on-a-clean-dual-tone-target": "sec-5-2",
        "23-相差一个采样的目标平均": "sec-5-2",
        "24-decoupling-reverberation-decay-time-t-from-direct-to-reverberant-ratio-drr": "sec-10-2",
        "24-分开比较衰减时间与直达混响比": "sec-10-2",
        "25-first-order-differential-microphone-array-dma-gain-mismatch-and-calibration": "sec-6-1",
        "25-双麦差分的增益失配与理想校正": "sec-6-1",
        "26-pure-tone-phase-ambiguity-vs-broadband-multi-frequency-disambiguation": "sec-7-1",
        "26-纯音的时差歧义与宽频相位约束": "sec-7-1",
        "27-generalized-sidelobe-canceler-gsc-target-leakage-and-adaptation-freeze": "sec-8-1",
        "27-gsc-目标泄漏与更新冻结": "sec-8-1",
        "271-instantaneous-gain-mismatch-mixture-model": "sec-8-1",
        "271-输入是瞬时混合不是传播阵列": "sec-8-1",
        "272-a-priori-output-before-nlms-weight-update": "sec-8-1",
        "272-先输出再更新": "sec-8-1",
        "273-comparing-float-ground-truth-against-readback-pcm": "sec-8-1",
        "273-分开核对数学真值与实际-pcm": "sec-8-1",
        "28-aec-loopback-reference-dropout-and-fir-history-contamination-tail": "sec-9-2",
        "28-aec-参考断流与历史尾": "sec-9-2",
        "281-live-loudspeaker-echo-vs-missing-software-reference": "sec-9-2",
        "281-播放仍在继续算法参考却缺了一段": "sec-9-2",
        "282-exact-true-weights-cannot-reconstruct-missing-reference-history": "sec-9-2",
        "282-正确权重不能补回未知的播放样本": "sec-9-2",
        "283-normalized-squared-error-across-three-windows": "sec-9-2",
        "283-使用实际-pcm-目标评分": "sec-9-2",
        "29-over-cancellation-of-a-predictable-periodic-target-in-blind-wpe": "sec-10-1",
        "29-wpe-可预测目标与已知路径逆": "sec-10-1",
        "291-periodic-source-and-exact-2-tap-comb-inverse": "sec-10-1",
        "291-固定输入与可以精确求逆的路径": "sec-10-1",
        "292-what-blind-offline-wpe-estimates": "sec-10-1",
        "292-实际-wpe-如何处理这个输入": "sec-10-1",
        "293-scoring-steady-state-target-attenuation-separately-from-tail-decay": "sec-10-1",
        "293-尾声减少与目标增益分开评分": "sec-10-1",
        "3-delay-alignment-and-equal-weight-averaging": "sec-4-1",
        "3-对齐与平均": "sec-4-1",
        "30-cross-block-output-slot-permutation-alignment-in-continuous-speech-separation-css": "sec-11-1",
        "30-跨块输出槽的重叠区排列关联": "sec-11-1",
        "301-input-setup-and-overlap-correlation-matrix": "sec-11-1",
        "301-输入与实际执行范围": "sec-11-1",
        "302-linear-crossfade-stitching-and-whole-clip-si-sdr": "sec-11-1",
        "302-拼接播放与评分": "sec-11-1",
        "303-explicit-abstention-under-ambiguous-overlaps": "sec-11-1",
        "303-不确定时拒绝猜测": "sec-11-1",
        "31-broadband-moving-source-retarded-time-tdoa-dropout-gating-and-kalman-tracking": "sec-12-2",
        "31-移动宽带源从传播时差到定位与缺测追踪": "sec-12-2",
        "311-continuous-multi-sine-source-emission-time-vs-receive-time": "sec-12-2",
        "311-连续源发射时刻与接收时刻": "sec-12-2",
        "312-frame-center-statetime-vs-frame-end-availability-time": "sec-12-2",
        "312-定位器看到什么状态属于哪个时刻": "sec-12-2",
        "313-pcm-与未量化指标分开计算": "sec-12-2",
        "313-separating-unquantized-float-vs-readback-pcm-tracking-rmse": "sec-12-2",
        "314-reproduction-commands-and-particle-support-guards": "sec-12-2",
        "314-如何复算与检查边界": "sec-12-2",
        "315-static-vs-moving-propagation-of-the-same-continuous-source": "sec-12-2",
        "315-同一连续源的静止与移动传播": "sec-12-2",
        "316-four-information-boundary-and-out-of-sequence-tracking-exercises": "sec-12-2",
        "316-四个信息与时序算例": "sec-12-2",
        "32-block-based-peak-agc-identical-time-constants-still-depend-on-block-size": "sec-13-1",
        "32-分块-agc时间常数相同输出仍可能不同": "sec-13-1",
        "321-algorithmic-block-buffering-latency-and-pre-step-gain-lookahead": "sec-13-1",
        "321-输出何时可用": "sec-13-1",
        "322-float-vs-readback-pcm-output-to-input-rms-ratios": "sec-13-1",
        "322-分开核算浮点和实际-pcm": "sec-13-1",
        "323-chapter-10-runner-and-numerical-boundary-guards": "sec-13-1",
        "323-练习与复算入口": "sec-13-1",
        "33-system-selection-trade-off-stronger-interference-attenuation-vs-target-high-frequency-loss": "sec-14-1",
        "33-选型取舍更安静的滤波器也可能损伤更多目标": "sec-14-1",
        "331-fixed-dual-tone-target-and-two-500-hz-normalized-moving-average-firs": "sec-14-1",
        "331-固定输入与两条因果处理链": "sec-14-1",
        "332-per-frequency-retention-vs-delay-aligned-overall-nmse": "sec-14-1",
        "332-频率保持与整体误差回答不同问题": "sec-14-1",
        "333-chapter-11-selection-exercises-and-bounded-wer-enumeration": "sec-14-1",
        "333-决策练习与独立验证": "sec-14-1",
        "34-appendix-a-why-cross-block-tails-cannot-be-dropped-in-blockwise-fft-convolution": "sec-19-1",
        "34-附录-a分块-fft-的尾部为什么不能消失": "sec-19-1",
        "341-exact-impulse-positions-and-modulo-512-wrap-around": "sec-19-1",
        "341-固定模型与边界位置": "sec-19-1",
        "342-reproduction-and-exponent-span-numerical-guards": "sec-19-1",
        "342-复算与代码边界": "sec-19-1",
        "35-binaural-interaural-time-difference-itd-level-difference-ild-and-tradingconflicting-cues": "sec-4-2",
        "35-双耳时间差声级差与相反线索": "sec-4-2",
        "36-chapter-2-finite-window-stft-convolution-second-order-cross-terms-and-window-normalization": "sec-5-3",
        "36-第二章有限窗卷积二阶交叉项与窗归一化": "sec-5-3",
        "361-e02-14-why-windowing-before-per-bin-multiplication-alters-linear-convolution": "sec-5-3",
        "361-e02-14先乘窗再卷积为什么会改变结果": "sec-5-3",
        "362-three-shared-source-wavs-and-readback-pcm-metrics-on-an-intermittent-burst-signal": "sec-5-3",
        "362-同一间歇源的三条试听与实际pcm计算": "sec-5-3",
        "363-e02-15-spatially-white-noise-alone-does-not-guarantee-additive-covariance-decomposition": "sec-5-3",
        "363-e02-15空间白噪声还缺一个条件": "sec-5-3",
        "364-e02-16-coherent-amplitude-gain-g-vs-incoherent-power-gain-u": "sec-5-3",
        "364-e02-16幅度校正与功率校正分开计算": "sec-5-3",
        "37-chapter-3-parameter-identifiability-near-coplanar-conditioning-and-multi-frequency-disambiguation": "sec-6-2",
        "37-第三章参数可辨识数值稳定与多频证据": "sec-6-2",
        "371-e03-13-errors-in-variables-attenuation-bias-when-reference-channel-carries-noise": "sec-6-2",
        "371-e03-13参考噪声进入分母": "sec-6-2",
        "372-e03-14-near-coplanar-3d-array-conditioning-without-strict-rank-collapse": "sec-6-2",
        "372-e03-14接近共面却没有降秩": "sec-6-2",
        "373-e03-15-eliminating-unknown-per-frequency-source-amplitude-across-a-6-mic-uca": "sec-6-2",
        "373-e03-15逐频消除公共源幅度": "sec-6-2",
        "374-three-standalone-32-khz-multi-frequency-geometry-wavs": "sec-16-2",
        "374-三份独立连续传播音频": "sec-16-2",
        "38-chapter-4-wideband-focusing-noise-coloring-aicmdl-gls-and-analytic-root-music": "sec-7-2",
        "38-第四章的聚焦源数与相关误差实验": "sec-7-2",
        "381-four-distinct-subspace-tdoa-exercises-e04-14-e04-17e04-19": "sec-7-2",
        "381-四道题怎样相互区别": "sec-7-2",
        "382-four-standalone-unitary-focusing-wavs": "sec-16-2",
        "382-四份独立聚焦音频": "sec-16-2",
        "383-generation-and-read-only-verification": "sec-7-2",
        "383-生成与只读检查": "sec-7-2",
        "39-chapter-5-derivative-mainlobe-constraints-norm-ball-robustness-souden-reference-mic-and-om-lsa-gain": "sec-8-2",
        "39-导数约束范数球复参考与概率增益": "sec-8-2",
        "391-e05-14-part-1-first-order-phase-flat-derivative-constraint-vs-noise-amplification": "sec-8-2",
        "391-e05-14一复响应的一阶平坦与噪声代价": "sec-8-2",
        "392-e05-13-exact-norm-ball-worst-case-magnitude-constraint": "sec-8-2",
        "392-e05-13真正优化的范数球幅度约束": "sec-8-2",
        "393-e05-11-which-reference-mic-spatial-image-does-souden-mvdr-preserve": "sec-8-2",
        "393-e05-11souden保留的是哪一路目标声像": "sec-8-2",
        "394-speech-post-filtering-speech-absence-prior-q-speech-presence-posterior-p_s-and-om-lsa-geometric-gain": "sec-8-2",
        "394-语音后滤波先验后验与几何组合不是同一个量": "sec-8-2",
        "395-e05-14-part-2-four-standalone-3-mic-derivative-constraint-wavs-and-readback-pcm-breakdown": "sec-8-2",
        "395-e05-14二同一三麦输入的实际pcm": "sec-8-2",
        "4-aec-与已知双讲冻结": "sec-9-1",
        "4-linear-aec-and-oracle-double-talk-freeze": "sec-9-1",
        "40-chapter-6-affine-projection-observation-windows-freeze-semantics-and-colored-reference-audio": "sec-9-2",
        "40-仿射投影的观测窗口冻结与有色参考": "sec-9-2",
        "41-chapter-7-cepstral-phase-loss-normal-equation-conditioning-and-sparse-mint-noise-trade-off": "sec-10-3",
        "41-第七章相位设计矩阵与已知路径逆的噪声代价": "sec-10-3",
        "42-representational-capacity-of-bounded-real-masks-unbounded-real-masks-and-complex-masks": "sec-11-3",
        "42-有界实掩码无界实掩码与复掩码的表示能力": "sec-11-3",
        "43-chapter-10-noise-statistics-mismatch-and-engineering-computational-conditions": "sec-13-2",
        "43-第十章噪声统计失配与工程计算条件": "sec-13-2",
        "431-four-independently-hand-verifiable-counterexamples": "sec-13-2",
        "431-四个可独立手算的反例": "sec-13-2",
        "432-six-audio-files-sharing-the-same-abrupt-noise-step": "sec-16-2",
        "432-同一噪声突变的六个音频": "sec-16-2",
        "433-separating-scoring-denominators-from-error-components": "sec-13-2",
        "433-分开评分分母与误差分量": "sec-13-2",
        "434-regeneration-and-read-only-verification": "sec-13-2",
        "434-重建与只读核验": "sec-13-2",
        "44-chapter-11-candidate-boundaries-and-two-target-scenarios": "sec-14-2",
        "44-第十一章候选边界与两个目标场景": "sec-14-2",
        "441-what-each-of-the-seven-decision-problems-establishes": "sec-14-2",
        "441-七个决策问题分别补足什么": "sec-14-2",
        "442-shared-candidate-definitions-and-export-gain-across-both-scenarios": "sec-14-2",
        "442-两场景共用候选定义和导出增益": "sec-14-2",
        "443-inspect-per-scenario-metrics-first-then-choose-an-aggregation-objective": "sec-14-2",
        "443-先看每个场景再选择汇总目标": "sec-14-2",
        "444-regeneration-verification-and-actual-execution-scope": "sec-14-2",
        "444-重建核验与实际运行范围": "sec-14-2",
        "45-appendix-a-known-noise-weights-and-solver-preconditions": "sec-19-2",
        "45-附录-a已知噪声权重与求解器前提": "sec-19-2",
        "451-calculation-steps-and-applicability-boundaries": "sec-19-2",
        "451-计算步骤与适用边界": "sec-19-2",
        "452-shared-target-two-noise-components-and-three-weightings": "sec-19-2",
        "452-同一目标两种噪声和三种权重": "sec-19-2",
        "453-analytic-expectations-float-components-and-readback-integer-pcm": "sec-19-2",
        "453-解析浮点分量与实际整数pcm": "sec-19-2",
        "454-regeneration-read-only-verification-and-upstream-solver-execution": "sec-19-2",
        "454-重建只读核验与原上游求解器": "sec-19-2",
        "46-appendix-b-channel-aggregation-numerical-scaling-and-equal-drr-outputs": "sec-20-2",
        "46-附录-b通道聚合数值尺度与同drr输出": "sec-20-2",
        "461-e17-09-mean-invariance-vs-per-channel-permutation-equivariance": "sec-16-2",
        "461-e17-09平均不变与逐通道等变": "sec-16-2",
        "462-e17-10-common-amplitude-scale-and-overflowunderflow-safe-log-energy-ratios": "sec-16-2",
        "462-e17-10共同幅度尺度与安全能量对数": "sec-16-2",
        "463-e17-12-part-1-shift-the-time-origin-before-fitting-then-rescale-slope-units": "sec-16-2",
        "463-e17-12一先移时间原点再恢复斜率单位": "sec-16-2",
        "464-e17-11-why-equal-rir-energy-ratios-produce-different-filtered-outputs": "sec-16-2",
        "464-e17-11相同rir能量比为何产生不同输出": "sec-16-2",
        "465-standalone-regeneration-read-only-verification-and-source-scope": "sec-20-2",
        "465-独立重建只读核验和来源范围": "sec-20-2",
        "466-e17-12-part-2-crossing-the--25-db-fit-bracket-does-not-guarantee-sufficient-decay-tail": "sec-16-2",
        "466-e17-12二跨过拟合阈值仍可能缺少衰减尾部": "sec-16-2",
        "47-frontier-topic-i-source-quantities-models-and-snapshot-audio-in-acoustic-imaging": "sec-u-e1b4f22332",
        "47-扩展专题ⅰ声学成像的源量模型与快拍音频": "sec-u-e1b4f22332",
        "471-18题分别核对什么": "sec-15-1",
        "471-what-each-of-the-18-exercises-verifies": "sec-15-1",
        "472-five-known-propagation-snapshot-wavs": "sec-15-2",
        "472-五份已知传播快拍wav": "sec-15-2",
        "473-scoring-window-complex-amplitude-extraction-and-units": "sec-15-2",
        "473-评分窗复幅度与单位": "sec-15-2",
        "474-regeneration-and-strict-read-only-verification": "sec-u-e1b4f22332",
        "474-重建与严格只读核验": "sec-u-e1b4f22332",
        "475-pinned-upstream-method-contracts": "sec-u-e1b4f22332",
        "475-固定上游的方法合同": "sec-u-e1b4f22332",
        "48-distributed-collaborative-enhancement-from-prescribed-targets-to-live-broadcast-states": "sec-u-e72f982a58",
        "48-分布式协同增强从指定目标到真实广播状态": "sec-u-e72f982a58",
        "481-clarify-what-each-node-estimates-first": "sec-u-e72f982a58",
        "481-先确定要估计什么": "sec-u-e72f982a58",
        "482-21题的输入答案与代码对照": "sec-16-1",
        "482-input-answer-and-code-map-across-all-21-exercises": "sec-16-1",
        "483-17份音频分别改变了什么": "sec-16-2",
        "483-what-each-of-the-17-audio-files-changes": "sec-16-2",
        "484-scoring-on-readback-integers-with-explicit-per-node-denominators": "sec-16-2",
        "484-用真实整数评分保留不同分母": "sec-16-2",
        "485-clock-drift-cross-power-terms-and-packet-gap-controls": "sec-u-e72f982a58",
        "485-时钟交叉功率与缺口控制": "sec-u-e72f982a58",
        "486-regeneration-read-only-replay-and-upstream-source-scope": "sec-u-e72f982a58",
        "486-重建只读回放与原源码范围": "sec-u-e72f982a58",
        "49-direction-dependent-spectra-how-identical-filters-yield-different-broadband-level-differences": "sec-4-3",
        "49-方向相关频谱同一响应怎样产生不同的全带声级差": "sec-4-3",
        "491-fix-the-bilateral-filters-first-then-tilt-the-source-spectrum": "sec-4-3",
        "491-先固定响应再改变源谱": "sec-4-3",
        "492-per-frequency-complex-ratio-vs-source-weighted-broadband-power": "sec-4-3",
        "492-逐频复比与全带功率使用不同权重": "sec-4-3",
        "493-recomputing-from-readback-pcm-integers-rather-than-analytic-powers": "sec-4-3",
        "493-从实际整数复算而不是用解析功率替代": "sec-4-3",
        "494-boundaries-entry-points-and-read-only-replay": "sec-4-3",
        "494-边界代码入口与只读回放": "sec-4-3",
        "5-offline-wpe-dereverberation-vs-predictable-target-distortion": "sec-10-1",
        "5-wpe-的预测与目标损伤": "sec-10-1",
        "50-chapter-2-estimating-an-acoustic-path-from-a-known-excitationhow-tails-and-quantization-affect-deconvolution": "sec-5-4",
        "50-第二章已知激励怎样估计路径尾部和量化怎样影响答案": "sec-5-4",
        "501-four-point-hand-calculation-and-support-length-priors": "sec-5-4",
        "501-四点手算与不同支持先验": "sec-5-4",
        "502-four-standalone-sweep-wavs-and-full-length-ir-scoring": "sec-5-4",
        "502-四份实际wav与完整ir评分": "sec-5-4",
        "503-source-code-and-read-only-verification": "sec-5-4",
        "503-源码与只读复算": "sec-5-4",
        "51-chapter-2-why-endpoint-valid-single-sided-spectra-can-still-be-stft-inconsistent": "sec-u-9117d26eb1",
        "51-第二章端点合法的谱为何还可能不一致": "sec-u-9117d26eb1",
        "52-e03-16-jointly-calibrating-sensor-baseline-and-fixed-inter-channel-electronic-delay-from-known-directions": "sec-6-2",
        "52-e03-16已知方向位置与固定通道时延": "sec-6-2",
        "521-four-direction-hand-calculation-and-co-elevation-rank-collapse": "sec-6-2",
        "521-四方向的手算与退化对照": "sec-6-2",
        "522-six-continuous-time-propagation-wavs": "sec-16-2",
        "522-六份连续传播合成音频": "sec-16-2",
        "53-e04-20-coherent-reflection-rank-1-phasor-outer-product-and-finite-spurious-music-peak": "sec-7-2",
        "53-e04-20相干反射的秩一和有限假峰": "sec-7-2",
        "531-relationship-across-the-four-wavs": "sec-7-2",
        "531-四个实际wav的关系": "sec-7-2",
        "532-from-total-phasor-to-spurious-angle-and-finite-pseudospectrum": "sec-7-2",
        "532-从相量到假方向逐层看统计量": "sec-7-2",
        "533-separating-readback-pcm-integers-from-float-expectations": "sec-7-2",
        "533-实际pcm整数与浮点分开": "sec-7-2",
        "534-execution-read-only-verification-and-boundaries": "sec-7-2",
        "534-运行只读核验与边界": "sec-7-2",
        "54-e04-21-why-the-leading-direct-path-ctf-ratio-differs-from-the-full-path-ratio": "sec-u-dd89f573bc",
        "54-e04-21首ctf比与整路径比为什么不同": "sec-u-dd89f573bc",
        "55-chapter-5-per-frequency-phase-gauge-waveform-reference-and-per-channel-pre-masking": "sec-8-3",
        "55-第5章逐频相位波形参考与通道掩码": "sec-8-3",
        "551-why-unit-modulus-per-bin-phase-factors-still-distort-time-domain-waveforms": "sec-8-3",
        "551-为什么非零复缩放仍会改变波形": "sec-8-3",
        "552-from-analytic-power-invariance-to-readback-pcm-integers": "sec-8-3",
        "552-从解析功率到实际pcm整数": "sec-8-3",
        "553-audio-playback-and-read-only-verification": "sec-8-3",
        "553-试听与只读复算": "sec-8-3",
        "554-why-per-channel-pre-masking-requires-re-checking-the-spatial-model": "sec-8-3",
        "554-通道掩码为什么要重新检查空间模型": "sec-8-3",
        "56-chapter-6-playback-volume-tap-point-and-historical-echo-tails": "sec-9-3",
        "56-第6章播放增益的位置与历史回声": "sec-9-3",
        "561-five-samples-current-playback-gain-does-not-commute-past-acoustic-convolution": "sec-9-3",
        "561-五个样本当前增益不能搬到卷积之后": "sec-9-3",
        "562-three-frames-zero-current-reference-does-not-mean-echo-has-vanished": "sec-9-3",
        "562-三帧参考静音不等于回声消失": "sec-9-3",
        "563-shared-conditions-across-the-six-continuous-wavs": "sec-16-2",
        "563-六份连续音频的共同条件": "sec-16-2",
        "564-three-scoring-windows-analytic-powers-vs-readback-pcm-integers": "sec-9-3",
        "564-三个评分窗解析值与实际pcm分别复算": "sec-9-3",
        "565-ten-activity-labels-across-the-readback-pcm-echo-tail": "sec-9-3",
        "565-实际pcm尾声的十个活动标签": "sec-9-3",
        "566-entry-points-generator-sources-and-industrial-interface-boundaries": "sec-9-3",
        "566-运行入口生成源与工业接口边界": "sec-9-3",
        "57-chapter-7-inter-channel-arrival-offsets-prediction-history-lags-and-power-decay-units": "sec-10-4",
        "57-第7章到达时间预测历史与功率单位": "sec-10-4",
        "571-four-integer-samples-aligning-emission-instants-before-linear-prediction": "sec-10-4",
        "571-先从四个整数样本检查时刻": "sec-10-4",
        "572-six-formal-pcm16-wavs-on-a-shared-receive-timeline": "sec-10-4",
        "572-同一接收时轴的六份正式pcm": "sec-10-4",
        "573-fixed-window-scalar-fit-power-denominators-and-integer-errors": "sec-10-4",
        "573-一次固定窗拟合再分别核功率和误差": "sec-10-4",
        "574-t60是功率60db不是幅度的倍率复用": "sec-10-4",
        "574-t_60-means-60-db-of-power-decaynever-reuse-the-amplitude-factor-as-a-variance-multiplier": "sec-10-4",
        "575-provenance-regeneration-and-read-only-verification": "sec-10-4",
        "575-真实来源重建与只读检查": "sec-10-4",
        "58-chapter-8-non-commuting-consistency-projections-overdetermined-background-orthogonality-and-continuous-gain-css-stitching": "sec-11-4",
        "58-第8章两个一致性次序过定背景与连续增益": "sec-11-4",
        "581-six-sample-hand-check-of-two-consistency-projection-orderings": "sec-11-4",
        "581-六点手算检查两个一致性操作": "sec-11-4",
        "582-pca-retains-dominant-energy-whereas-overiva-background-constraints-enforce-cross-covariance-orthogonality": "sec-11-4",
        "582-pca保留能量背景约束检查交叉量": "sec-11-4",
        "583-correct-slot-permutation-can-still-fail-without-continuous-complexscalar-gain-stitching": "sec-11-4",
        "583-连续输出排列已正确极性与增益仍可错误": "sec-11-4",
        "59-chapter-9-interacting-multiple-models-readback-pcm-track-lifecycle-and-directional-statistics-on-mathbbs2": "sec-12-2",
        "59-第9章模式密度实际pcm生命周期与球面方向": "sec-12-2",
        "591-step-by-step-two-mode-imm-filtering-across-consecutive-missed-detections": "sec-12-2",
        "591-两个模式与连续缺测的逐步计算": "sec-12-2",
        "592-lifecycle-events-and-two-age-conventions-on-the-shared-stereo-pcm": "sec-12-2",
        "592-同一实际双麦pcm的事件与两种龄期": "sec-12-2",
        "593-known-rig-rotation-and-conjugate-von-misesfisher-update-on-mathbbs2": "sec-12-2",
        "593-已知姿态与一次静态球面概率": "sec-12-2",
        "6-instantaneous-unmixing-with-a-known-matrix": "sec-11-1",
        "6-已知矩阵解混": "sec-11-1",
        "60-chapter-10-rebuilding-constraints-and-scoring-after-a-known-microphone-failure": "sec-13-3",
        "60-第10章已知坏麦后的约束与评分": "sec-13-3",
        "601-project-both-steering-and-covariance-onto-surviving-channels-before-re-solving": "sec-13-3",
        "601-先改观测坐标再重算权重": "sec-13-3",
        "602-six-shared-source-wavs-and-fixed-real-weights": "sec-16-2",
        "602-六份同源音频与固定权重": "sec-16-2",
        "603-equal-total-mse-can-mask-complete-target-cancellation": "sec-13-3",
        "603-相同总误差可能对应不同目标状态": "sec-13-3",
        "604-readback-pcm-integer-verification": "sec-13-3",
        "604-真实pcm整数复算": "sec-13-3",
        "61-chapter-14-spatial-sound-fields-and-wearable-array-controlled-experiments": "sec-u-b92870fad3",
        "61-第14章空间声场与可穿戴阵列对照实验": "sec-u-b92870fad3",
        "611-six-16-khz-mathematical-synthetic-control-wavs": "sec-16-2",
        "611-六份-16-khz-数学合成对照音频": "sec-16-2",
        "62-chapter-15-conditional-target-speech-extraction-and-near-field-acoustic-bubble-experiments": "sec-u-316c4ad5ad",
        "62-第15章条件目标提取与近场距离气泡对照实验": "sec-u-316c4ad5ad",
        "621-six-16-khz-near-field-spherical-wave-distance-bubble-control-wavs": "sec-16-2",
        "621-六份-16-khz-近场球面波距离气泡对照音频": "sec-16-2",
        "63-chapter-0-sixteen-mathematical-signal-analysis-foundation-exercises": "sec-u-c0203a81b6",
        "63-第0章十六道数学基础与信号分析预备练习": "sec-u-c0203a81b6",
        "7-hard-clipping-low-level-quantization-and-packet-dropouts": "sec-13-1",
        "7-失真低电平和丢帧": "sec-13-1",
        "8-constant-power-stereo-panning-vs-physical-wavefront-direction": "sec-12-1",
        "8-双声道声像与真实方向": "sec-12-1",
        "9-identical-correlated-noise-is-not-halved-by-multi-mic-averaging": "sec-8-1",
        "9-相关噪声不会因重复采样而减半": "sec-8-1",
        "sec-27-1": "sec-8-1",
        "sec-27-2": "sec-8-1",
        "sec-27-3": "sec-8-1",
        "sec-28-1": "sec-9-2",
        "sec-28-2": "sec-9-2",
        "sec-28-3": "sec-9-2",
        "sec-29-1": "sec-10-1",
        "sec-29-2": "sec-10-1",
        "sec-29-3": "sec-10-1",
        "sec-30-1": "sec-11-1",
        "sec-30-2": "sec-11-1",
        "sec-30-3": "sec-11-1",
        "sec-31-1": "sec-12-2",
        "sec-31-2": "sec-12-2",
        "sec-31-3": "sec-12-2",
        "sec-31-4": "sec-12-2",
        "sec-31-5": "sec-12-2",
        "sec-31-6": "sec-12-2",
        "sec-32-1": "sec-13-1",
        "sec-32-2": "sec-13-1",
        "sec-32-3": "sec-13-1",
        "sec-33-1": "sec-14-1",
        "sec-33-2": "sec-14-1",
        "sec-33-3": "sec-14-1",
        "sec-34-1": "sec-19-1",
        "sec-34-2": "sec-19-1",
        "sec-36-1": "sec-5-3",
        "sec-36-2": "sec-5-3",
        "sec-36-3": "sec-5-3",
        "sec-36-4": "sec-5-3",
        "sec-37-1": "sec-6-2",
        "sec-37-2": "sec-6-2",
        "sec-37-3": "sec-6-2",
        "sec-37-4": "sec-16-2",
        "sec-38-1": "sec-7-2",
        "sec-38-2": "sec-16-2",
        "sec-38-3": "sec-7-2",
        "sec-39-1": "sec-8-2",
        "sec-39-2": "sec-8-2",
        "sec-39-3": "sec-8-2",
        "sec-39-4": "sec-8-2",
        "sec-39-5": "sec-8-2",
        "sec-43-1": "sec-13-2",
        "sec-43-2": "sec-16-2",
        "sec-43-3": "sec-13-2",
        "sec-43-4": "sec-13-2",
        "sec-44-1": "sec-14-2",
        "sec-44-2": "sec-14-2",
        "sec-44-3": "sec-14-2",
        "sec-44-4": "sec-14-2",
        "sec-45-1": "sec-19-2",
        "sec-45-2": "sec-19-2",
        "sec-45-3": "sec-19-2",
        "sec-45-4": "sec-19-2",
        "sec-46-1": "sec-16-2",
        "sec-46-2": "sec-16-2",
        "sec-46-3": "sec-16-2",
        "sec-46-4": "sec-16-2",
        "sec-46-5": "sec-20-2",
        "sec-46-6": "sec-16-2",
        "sec-47-1": "sec-15-1",
        "sec-47-2": "sec-15-2",
        "sec-47-3": "sec-15-2",
        "sec-47-4": "sec-u-e1b4f22332",
        "sec-47-5": "sec-u-e1b4f22332",
        "sec-48-1": "sec-u-e72f982a58",
        "sec-48-2": "sec-16-1",
        "sec-48-3": "sec-16-2",
        "sec-48-4": "sec-16-2",
        "sec-48-5": "sec-u-e72f982a58",
        "sec-48-6": "sec-u-e72f982a58",
        "sec-49-1": "sec-4-3",
        "sec-49-2": "sec-4-3",
        "sec-49-3": "sec-4-3",
        "sec-49-4": "sec-4-3",
        "sec-50-1": "sec-5-4",
        "sec-50-2": "sec-5-4",
        "sec-50-3": "sec-5-4",
        "sec-52-1": "sec-6-2",
        "sec-52-2": "sec-16-2",
        "sec-53-1": "sec-7-2",
        "sec-53-2": "sec-7-2",
        "sec-53-3": "sec-7-2",
        "sec-53-4": "sec-7-2",
        "sec-55-1": "sec-8-3",
        "sec-55-2": "sec-8-3",
        "sec-55-3": "sec-8-3",
        "sec-55-4": "sec-8-3",
        "sec-56-1": "sec-9-3",
        "sec-56-2": "sec-9-3",
        "sec-56-3": "sec-16-2",
        "sec-56-4": "sec-9-3",
        "sec-56-5": "sec-9-3",
        "sec-56-6": "sec-9-3",
        "sec-57-1": "sec-10-4",
        "sec-57-2": "sec-10-4",
        "sec-57-3": "sec-10-4",
        "sec-57-4": "sec-10-4",
        "sec-57-5": "sec-10-4",
        "sec-58-1": "sec-11-4",
        "sec-58-2": "sec-11-4",
        "sec-58-3": "sec-11-4",
        "sec-59-1": "sec-12-2",
        "sec-59-2": "sec-12-2",
        "sec-59-3": "sec-12-2",
        "sec-60-1": "sec-13-3",
        "sec-60-2": "sec-16-2",
        "sec-60-3": "sec-13-3",
        "sec-60-4": "sec-13-3",
        "sec-61-1": "sec-16-2",
        "sec-62-1": "sec-16-2",
        "sec-u-00016df375": "sec-13-3",
        "sec-u-03e7c5bd4d": "sec-8-1",
        "sec-u-042e52c4d2": "sec-9-1",
        "sec-u-06516e455d": "sec-13-1",
        "sec-u-0697cc2c95": "sec-7-2",
        "sec-u-0703c10be1": "sec-u-e72f982a58",
        "sec-u-08633b42fc": "sec-2-1",
        "sec-u-09621c3ff5": "sec-13-1",
        "sec-u-09a225e053": "sec-u-dd89f573bc",
        "sec-u-0aec54b817": "sec-2-1",
        "sec-u-0cbdd9849c": "sec-11-1",
        "sec-u-0f3ea05cf9": "sec-9-1",
        "sec-u-10edb60bee": "sec-11-4",
        "sec-u-13a303a371": "sec-13-2",
        "sec-u-14f6d4b845": "sec-8-1",
        "sec-u-17bea56a5d": "sec-9-2",
        "sec-u-1958d3c7fa": "sec-10-1",
        "sec-u-1a9f917089": "sec-9-2",
        "sec-u-1cbc09b8a7": "sec-12-1",
        "sec-u-206574d472": "sec-u-e72f982a58",
        "sec-u-211c040008": "sec-u-9117d26eb1",
        "sec-u-2282bc19d4": "sec-13-1",
        "sec-u-25e4b13d5f": "sec-9-2",
        "sec-u-2769596ee0": "sec-u-2517930acc",
        "sec-u-27a1cb9b21": "sec-6-2",
        "sec-u-2a25966d71": "sec-5-4",
        "sec-u-2aaae2c854": "sec-12-1",
        "sec-u-2b205e00ab": "sec-9-1",
        "sec-u-2ea995bddb": "sec-20-1",
        "sec-u-35e527e105": "sec-11-2",
        "sec-u-362756e35c": "sec-8-3",
        "sec-u-36848845c9": "sec-8-3",
        "sec-u-369370d8f3": "sec-5-2",
        "sec-u-372c6e0b86": "sec-8-1",
        "sec-u-3b5c67a714": "sec-11-2",
        "sec-u-3e6c2f31f9": "sec-9-1",
        "sec-u-3e8ae63f39": "sec-4-1",
        "sec-u-418bd76934": "sec-11-1",
        "sec-u-4225084214": "sec-10-2",
        "sec-u-426c78e4cd": "sec-u-316c4ad5ad",
        "sec-u-4304f966ec": "sec-10-1",
        "sec-u-43f56440a9": "sec-u-c0203a81b6",
        "sec-u-45f1a7d705": "sec-13-1",
        "sec-u-48d416536d": "sec-12-1",
        "sec-u-4d7782b48d": "sec-u-b92870fad3",
        "sec-u-4d91af8b85": "sec-13-1",
        "sec-u-4e46236e66": "sec-6-1",
        "sec-u-50bb14a451": "sec-7-1",
        "sec-u-53c4cc9d0a": "sec-19-1",
        "sec-u-54c37ac1f5": "sec-9-1",
        "sec-u-54c9e757c5": "sec-11-3",
        "sec-u-55578a09c7": "sec-14-2",
        "sec-u-560a2e89d2": "sec-4-1",
        "sec-u-593023041f": "sec-10-4",
        "sec-u-5a370d68de": "sec-7-2",
        "sec-u-5c06f43bef": "sec-6-1",
        "sec-u-63fb28005f": "sec-6-2",
        "sec-u-66cc1801f7": "sec-12-2",
        "sec-u-6ad024aede": "sec-13-1",
        "sec-u-71261ef028": "sec-u-e1b4f22332",
        "sec-u-73df7321df": "sec-14-2",
        "sec-u-74856fabf5": "sec-5-1",
        "sec-u-75802f79f5": "sec-19-1",
        "sec-u-77474d2526": "sec-10-3",
        "sec-u-7b1cc84a5e": "sec-8-1",
        "sec-u-7ca555ca4b": "sec-7-1",
        "sec-u-7e5da8c0be": "sec-9-3",
        "sec-u-84983d8845": "sec-u-2517930acc",
        "sec-u-86c70e0c6d": "sec-10-1",
        "sec-u-88a7535bcf": "sec-9-3",
        "sec-u-89b1642f50": "sec-u-316c4ad5ad",
        "sec-u-8a60203aaa": "sec-7-2",
        "sec-u-8a845ea1d2": "sec-10-2",
        "sec-u-8adc471a24": "sec-11-1",
        "sec-u-8b2f231c10": "sec-7-2",
        "sec-u-8c1fe5ff94": "sec-13-1",
        "sec-u-8d58828b12": "sec-5-4",
        "sec-u-8f86247d85": "sec-9-2",
        "sec-u-8f9f3ecd6a": "sec-12-2",
        "sec-u-8fad1bbde4": "sec-10-3",
        "sec-u-8fe712dac0": "sec-10-3",
        "sec-u-9036df22eb": "sec-6-2",
        "sec-u-94bcdb96bb": "sec-u-b92870fad3",
        "sec-u-94e3970b09": "sec-14-1",
        "sec-u-95bfc75e52": "sec-10-3",
        "sec-u-96c52ca660": "sec-4-3",
        "sec-u-996a76d7bf": "sec-11-3",
        "sec-u-9d2c120492": "sec-5-3",
        "sec-u-9f0118155f": "sec-10-1",
        "sec-u-a0ab2e82f7": "sec-19-1",
        "sec-u-a1356ef541": "sec-10-4",
        "sec-u-a1fe918538": "sec-19-2",
        "sec-u-a1ffe26f4e": "sec-20-1",
        "sec-u-a361707370": "sec-13-3",
        "sec-u-a36a13fb4c": "sec-5-2",
        "sec-u-a3eaf6ae16": "sec-9-2",
        "sec-u-a63e81ff8a": "sec-7-1",
        "sec-u-a6996550c6": "sec-20-2",
        "sec-u-ac5756855d": "sec-12-1",
        "sec-u-aceea919f1": "sec-9-2",
        "sec-u-ae01d6f3b2": "sec-9-2",
        "sec-u-b060c0d5bb": "sec-9-1",
        "sec-u-b1ae7435b8": "sec-4-2",
        "sec-u-b2db2e1812": "sec-10-3",
        "sec-u-b41d17b2cd": "sec-9-1",
        "sec-u-b8ed441b40": "sec-u-9117d26eb1",
        "sec-u-bec5de0fb7": "sec-10-3",
        "sec-u-bf2854bb84": "sec-5-2",
        "sec-u-c34c0d36fc": "sec-8-2",
        "sec-u-c44a243661": "sec-20-2",
        "sec-u-c4be61285a": "sec-u-e1b4f22332",
        "sec-u-c87581f7fe": "sec-6-1",
        "sec-u-cc5e2a8bd7": "sec-u-c0203a81b6",
        "sec-u-cde623a629": "sec-11-4",
        "sec-u-cf4e5badf8": "sec-19-2",
        "sec-u-d52fa2b46b": "sec-11-1",
        "sec-u-d799a1a8ba": "sec-13-2",
        "sec-u-d8a4b181fd": "sec-4-2",
        "sec-u-d97e4ad7ef": "sec-12-2",
        "sec-u-d9868c73a8": "sec-9-1",
        "sec-u-dbd4139ab6": "sec-6-2",
        "sec-u-dd9f4f6095": "sec-u-dd89f573bc",
        "sec-u-e4f255b7ea": "sec-5-2",
        "sec-u-e5e54712a7": "sec-19-1",
        "sec-u-eb5a66336a": "sec-12-2",
        "sec-u-edfcd2c2a0": "sec-14-1",
        "sec-u-ef2104c778": "sec-9-2",
        "sec-u-f31d5a8c1b": "sec-5-1",
        "sec-u-f391ad95fb": "sec-4-3",
        "sec-u-f4b9d9df1e": "sec-8-2",
        "sec-u-f4e0150bac": "sec-7-1",
        "sec-u-faf7fa8cd2": "sec-6-1",
        "sec-u-fec12a1075": "sec-13-1",
        "sec-u-fecf7b1f40": "sec-5-3",
        "shared-4-tone-source-two-sparse-2-mic-scenes-and-three-inverse-weightings": "sec-10-3",
        "six-standalone-colored-reference-pcm16-wavs": "sec-9-2",
        "six-standalone-mint-pcm16-wavs-and-shared-2400-29600-scoring-window": "sec-10-3",
        "two-conditions-on-the-exact-same-colored-reference": "sec-9-2",
        "六个实际pcm与共同评分窗": "sec-10-3",
        "六个实际pcm样本": "sec-9-2",
        "同一源两场景和三组固定权重": "sec-10-3",
        "同输入的两个条件": "sec-9-2",
    },
}


def historical_aliases(source_name: str, current_id: str) -> tuple[str, ...]:
    original_name = historical_source(source_name)
    renames = dict(HISTORICAL_SECTION_IDS.get(original_name, {}))
    renames.update(numbering_heading_aliases(source_name))
    aliases = {}
    for mapping in (renames, HISTORICAL_SEQUENTIAL_IDS.get(original_name, {})):
        for old_id, target in mapping.items():
            # Explicit renames override frozen sequential targets (e.g. swapped 5.3/5.4)
            # so a legacy sec-N cannot be emitted twice on two different headings.
            if mapping is not renames and old_id in renames:
                continue
            # The immutable original sequential map may name a subsequently
            # renamed semantic anchor. Follow that rename without rewriting
            # the old map or assigning its number to a different topic.
            visited = set()
            while target in renames:
                if target in visited:
                    raise ValueError(f"历史标题别名循环：{source_name}:{target}")
                visited.add(target)
                target = renames[target]
            if target == current_id:
                aliases[old_id] = None
    return tuple(aliases)


def site_heading_aliases(source_name: str, current_id: str) -> tuple[str, ...]:
    """Include the recorded heading destinations for exercises removed from the site."""
    aliases = historical_aliases(source_name, current_id)
    records = exercise_alias_records(source_name)
    legacy_ids: list[str] = []
    for candidate in (current_id, *aliases):
        record = records.get(candidate)
        if record is None or record["heading_id"] != candidate:
            continue
        legacy_ids.extend(record.get("legacy_ids", [record["original_id"]]))
    if not legacy_ids:
        return aliases
    return tuple(dict.fromkeys((*aliases, *legacy_ids)))


def has_historical_sequential_aliases(source_name: str) -> bool:
    return historical_source(source_name) in HISTORICAL_SEQUENTIAL_IDS
