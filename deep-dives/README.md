🌐 **简体中文** ｜ [English](../deep-dives_en/README.md)

> **Layer 2 进阶深度与数学急救手册总览** ｜ [Layer 4 活体生态年鉴](../ecosystem/README.md)

---

# 进阶深度与数学急救手册（`deep-dives/`）

本目录承载《麦克风阵列信号处理》**Layer 2 进阶深度与数学急救手册**，集中收录全书高阶数学推导、长证明、进阶自适应滤波路线与多目标统计追踪理论。主线教材保持清晰流畅的教学节奏，需要深入完整证明、边界反例或工程变体对照时，按下方目录即查即用。

## 手册索引

| 手册文件 | 对应主线章节 | 核心内容与使用场景 |
|---|---|---|
| [统一数学急救工具箱 (`math-toolbox.md`)](math-toolbox.md) | 全书 Ch.01–Ch.15 | 按章节反查的 18 张四段式数学急救卡（几何直觉 → 单义核心式 → $2\times 2$ 口算 → 折叠完整证明），覆盖复谱分解、Cholesky、SVD/TLS/微扰界、Woodbury/舒尔补、Khatri–Rao、Wirtinger/LCMV/Frost、复高斯/CRLB、卡尔曼 Joseph、$\mathrm{SO}(3)$/SLERP、Bézout/多相、SOCP/SDP/MM、IS-NMF/匈牙利与刚性球谐去零陷 |
| [声学回声消除进阶 (`aec-advanced-filters.md`)](aec-advanced-filters.md) | 第 6 章（前置第 9 章卡尔曼） | 重叠保存频域矩阵伴随投影完整证明、子带自适应滤波（SAF）、IPNLMS、仿射投影（APA）、递推最小二乘（RLS）、频域分块卡尔曼（PBFDKF）四步完整推导与 WebRTC AEC3 / SpeexDSP 变体对照 |
| [协同阵、宽带/稀疏 DOA、CRLB 与鲁棒波束 (`doa-bf-advanced.md`)](doa-bf-advanced.md) | 第 3、4、5 章 | 嵌套/互质差分协同阵与空间平滑、宽带聚焦（CSSM / RSS / WAVES / TOPS）与直达筛选、SBL / FRIDA / 原子范数（ANM）与神经 SELD、窄带 ULA 与宽带 Knapp–Carter CRLB，以及 Cox KKT / SOCP / RCB / 宽带 FIB |
| [去混响、分离与声源追踪进阶 (`separation-tracking-advanced.md`)](separation-tracking-advanced.md) | 第 7、8、9 章 | MINT/CR 多通道逆滤波与复数加权 RLS-WPE、MNMF/FastMNMF/TRINICON/OverIVA 与 cACGMM 矩阵微扰单调性、Itô 随机微分方程 OU 离散化、UKF 四阶矩与 GM-PHD / LMB / OSPA / GOSPA |

## 阅读约定

- **统一符号契约（`N1–N10`）**：全部手册严格遵循全书符号基准：阵元 1-based、加性噪声 $v_m[n]$、STFT 下标 $[k,\ell]$、Hadamard $\odot$ / Khatri–Rao $\diamond$ / Kronecker $\otimes$、绝对加载 $\varepsilon$ 与相对加载 $\alpha_{\mathrm{dl}}$。
- **前置关系显式标注**：[声学回声消除进阶](aec-advanced-filters.md) 第 6 节 PBFDKF 推导以第 9 章线性卡尔曼框架与 [数学急救卡 M-11](math-toolbox.md#card-m11) 为前置基础。
- **与 Layer 4 分离**：易变的学术赛历、硬件料号、美元 BOM 与 2026 标准版次统一收录于 [Layer 4 活体生态年鉴](../ecosystem/frontiers.md)。
