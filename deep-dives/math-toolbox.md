🌐 **简体中文** ｜ [English](../deep-dives_en/math-toolbox.md)

> **Layer 2 数学急救手册** ｜ [进阶深度手册总览](README.md) ｜ [Layer 4 活体生态年鉴](../ecosystem/frontiers.md)

---

# 统一数学急救工具箱（Unified Math Toolbox）

本手册将《麦克风阵列信号处理》全书的进阶数学证明与按需查阅工具统一合龙为一份反查手册，覆盖从复线性代数、矩阵微积分、凸与代理优化、统计推断与卡尔曼滤波，到三维刚体旋转、Z 域多速率与球谐特殊函数的完整理论底座。初学者在阅读第 1～15 章遇到推导卡点时，无需线性通读本手册，先通过下方**正文章节反查索引表**定位所需专题卡，按“**几何直觉 → 单义核心式 → 2×2 极简口算 → 折叠完整证明**”四步即查即用。

> **符号基准说明（`N1–N10`）**：本手册与全书符号表保持严格一致——阵元默认 1-based（$m=1,\dots,M$）；加性噪声记 $v_m[n]$，传感器底噪协方差记 $\mathbf R_{vv}$，总干扰加噪声协方差记 $\mathbf R_{nn}$；$\odot$ 唯一表示 Hadamard 逐元素积，$\diamond$ 唯一表示按列 Khatri–Rao 积，$\otimes$ 表示 Kronecker 直积；STFT 时频索引统一记 $[k,\ell]$；绝对对角加载记 $\varepsilon$（禁用裸变量与加载混符），相对加载系数记 $\alpha_{\mathrm{dl}}$；虚数单位正体 $\mathrm{j}$，实转置 $^\top$，共轭转置 $^H$，列向量 $\vec a$，矩阵 $\mathbf R$。

---

## 一、正文章节反查索引表（Ch.01–Ch.15）

| 正文章节 | 核心算法与物理任务 | 所需数学急救卡 | 典型易错边界 |
|---|---|---|---|
| **Ch.01** 问题定义与物理直觉 | 多麦同相增益、双耳线索、不相关噪声叠加 | [M-01](#card-m01) 复内积与厄米谱分解；[M-12](#card-m12) 3D/2D 弥散场相干 | 混用幅值 $20\log_{10}$ 与功率 $10\log_{10}$；未去直流直接算方差 |
| **Ch.02** 声学与信号模型 | 近远场传播、STFT、扩散噪声着色与分数时延 | [M-01](#card-m01) 厄米平方根着色；[M-12](#card-m12) $\operatorname{sinc}$ 弥散相干；[M-14](#card-m14) 分数时延与 Z 域 | 迟到相移正负号写反；NumPy `sinc(u)` 重复乘 $\pi$ |
| **Ch.03** 阵列几何与校准 | 孔径分辨、空间混叠、嵌套/互质差分协同阵 | [M-03](#card-m03) SVD 与条件数；[M-05](#card-m05) Toeplitz/Vandermonde；[M-07](#card-m07) `vec`/Kronecker/Khatri–Rao | $\operatorname{vec}(\mathbf A\mathbf X\mathbf B)$ 误把 $\mathbf B^\top$ 写为 $\mathbf B^H$；把协同阵重复滞后当独立自由度 |
| **Ch.04** 声源定位（DOA） | GCC/SRP、Chan/LM 定位、MUSIC/ESPRIT、稀疏与 CRLB | [M-02](#card-m02) 投影与 Cholesky；[M-03](#card-m03) SVD/TLS/微扰界；[M-09](#card-m09) LM 迭代；[M-10](#card-m10) 复高斯与 CRLB；[M-16](#card-m16) $J_n$ 展开 | 相干多径令源协方差秩亏；快拍数 $L < M$ 使子空间退化；窄间隙下子空间大幅偏转 |
| **Ch.05** 波束形成 | DSB、超指向加载、MVDR/LCMV/Frost、MWF、SOCP 与球谐波束 | [M-01](#card-m01) Cauchy–Schwarz；[M-06](#card-m06) 瑞利商与 GEV；[M-08](#card-m08) Wirtinger 与 LCMV/Frost；[M-11](#card-m11) Wiener–Hopf；[M-15](#card-m15) SOCP/SDP；[M-16](#card-m16) 球谐与刚性球 | LCMV 复响应右端漏共轭；开球阵在 $\kappa R = \pi$ 零陷硬逆放大噪声 |
| **Ch.06** 声学回声消除（AEC） | NLMS、PBFDAF、子带 AEC、APA、RLS 与 PBFDKF | [M-04](#card-m04) Woodbury 与 Schur 补；[M-05](#card-m05) 循环阵 DFT 对角化；[M-08](#card-m08) Wirtinger；[M-11](#card-m11) 卡尔曼 Joseph；[M-14](#card-m14) 多相与 Noble 恒等式 | 频域块更新未清零环绕梯度导致混叠；漏用 Joseph 形式在定点下丢半正定性 |
| **Ch.07** 去混响（WPE） | 离线/在线多通道 WPE、RLS-WPE、WPD 与 MINT 精确逆 | [M-04](#card-m04) Woodbury；[M-10](#card-m10) 复高斯似然；[M-11](#card-m11) GLS；[M-14](#card-m14) Bézout 互素逆；[M-15](#card-m15) MM/IRLS | 静音帧功率归零无地板保护；通道存在公共圆外零点导致 MINT 失控放大底噪 |
| **Ch.08** 语音分离 | AuxIVA、ILRMA、MNMF/FastMNMF、cACGMM/GSS 与 PIT | [M-02](#card-m02) 正交投影与 SI-SDR；[M-08](#card-m08) 矩阵 Wirtinger 与 log-det；[M-15](#card-m15) MM 代理；[M-17](#card-m17) EM/IS-NMF、非高斯先验与匈牙利指派 | 解混行更新漏取共轭；贪心指派取代匈牙利导致跨块说话人跳变 |
| **Ch.09** 声源追踪 | 卡尔曼、EKF/UKF/IMM、粒子滤波、GM-PHD、GNN 与姿态融合 | [M-11](#card-m11) 卡尔曼 Joseph 递推；[M-13](#card-m13) $\mathrm{SO}(3)$ 与四元数 SLERP；[M-17](#card-m17) 马尔可夫链、PF/PHD 与匈牙利；[M-18](#card-m18) 马氏 $\chi^2$ 门控 | 跨 $\pm 180^\circ$ 未做圆周折叠；用简写协方差更新破坏半正定性 |
| **Ch.10** 工程实现与实时预算 | SRO 重采样、定点量化、多级抽取、RTF 与实时调度 | [M-03](#card-m03) 条件数与数值精度；[M-14](#card-m14) 分数时延滚降与多相/Noble 恒等式 | 误用窗长代替帧移算 RTF；线性插值在 $f_s/4$ 处高频滚降 $-3\ \mathrm{dB}$ |
| **Ch.11** 系统选型与统计验收 | 几何与算法联合选型、Pareto 前沿、零失误界与多重检验 | [M-03](#card-m03) 正则化折中；[M-15](#card-m15) 凸包与 Pareto；[M-18](#card-m18) 零失误二项界、Wilson 区间与 Bonferroni | 零失误小样本误用 Wald 区间得出零风险；多指标联验未做族错误校正 |
| **Ch.12** 声学成像 | 脏图、点扩散函数、DAMAS/NNLS、CSM 拟合与无网格 ANM | [M-07](#card-m07) 列主序向量化与 Khatri–Rao；[M-15](#card-m15) NNLS KKT、投影 Gauss–Seidel 与 SDP Schur 补 LMI | 把无约束最小二乘负分量直接截零冒充 NNLS 最优解 |
| **Ch.13** 分布式无线阵列 | 集中式/分布式 MWF、DANSE、GEV 压缩与同步收敛 | [M-02](#card-m02) 正交投影；[M-06](#card-m06) GEV 联合对角化；[M-11](#card-m11) Wiener–Hopf；[M-18](#card-m18) 生成树与迭代谱半径 | 通信图含环引起正反馈发散；同步更新谱半径 $\ge 1$ 未加松弛阻尼 |
| **Ch.14** 空间声场与可穿戴阵列 | FOA/HOA、AmbiX/SOFA 坐标、头部追踪、MagLS 与气骨跨模态融合 | [M-13](#card-m13) 四套坐标系、$\mathrm{SO}(3)$ 与 SLERP；[M-15](#card-m15) MagLS 交替投影；[M-16](#card-m16) 球谐加法定理与刚性球 | 头部被动逆旋转漏转置 $\mathbf R^\top$；AmbiX 通道混入 Condon–Shortley 符号 |
| **Ch.15** 条件目标提取与多通道日志 | 声纹/空间/视觉线索条件调制、距离气泡、TS-VAD 对数几率融合与 DER 置换评测 | [M-10](#card-m10) 贝叶斯对数几率融合；[M-17](#card-m17) EM / 匈牙利置换指派 | 目标沉默段直接套标准 SI-SDR 遇 $0/0$ 奇异；硬单标签聚类无法覆盖多人重叠帧 |

---

## 二、复线性代数与矩阵分解急救卡

<a name="card-m01"></a>

### 急救卡 M-01：复内积、Cauchy–Schwarz 与厄米谱分解

**1. 几何直觉**
在复向量空间中，若内积不取共轭，非零向量 $[1, \mathrm{j}]^\top$ 会算出零长度；左共轭内积 $\vec u^H\vec v$ 让任意非零向量保有严格正能量，并使波束输出功率 $\vec w^H\mathbf R\vec w$ 恒为实数。厄米协方差矩阵 $\mathbf R = \mathbf R^H$ 的几何本质是一组相互复正交的主轴，沿每根主轴仅做纯实数倍拉伸（特征值 $\lambda_m$），因此其矩阵平方根 $\mathbf R^{1/2}$ 可将各向同性白噪声精准拉伸为指定空间相关噪声。

**2. 单义核心式**

$$\begin{aligned}
\lvert\vec u^H \vec v\rvert^2 &\le (\vec u^H \vec u)(\vec v^H \vec v) = \|\vec u\|_2^2\,\|\vec v\|_2^2,\\
\operatorname{tr}(\mathbf A\mathbf B) &= \operatorname{tr}(\mathbf B\mathbf A),\qquad
\|\mathbf A\|_F = \sqrt{\operatorname{tr}(\mathbf A^H\mathbf A)},\\
\mathbf R &= \mathbf U\boldsymbol{\Lambda}\mathbf U^H = \sum_{m=1}^M \lambda_m\vec u_m\vec u_m^H,\qquad
\mathbf R^{\pm 1/2} = \mathbf U\boldsymbol{\Lambda}^{\pm 1/2}\mathbf U^H\quad(\mathbf R \succ \mathbf 0).
\end{aligned}\tag{M-1}$$

**3. $2\times 2$ 极简口算**

取复厄米阵 $\mathbf R = \begin{bmatrix}2 & \mathrm{j}\\ -\mathrm{j} & 2\end{bmatrix}$。特征方程 $(2-\lambda)^2 - (\mathrm{j})(-\mathrm{j}) = (2-\lambda)^2 - 1 = 0$ 给出两个正实特征值 $\lambda_1 = 3, \lambda_2 = 1$。

对应单位特征向量为 $\vec u_1 = \frac{1}{\sqrt{2}}[1, -\mathrm{j}]^\top$ 与 $\vec u_2 = \frac{1}{\sqrt{2}}[1, +\mathrm{j}]^\top$。口算复正交性 $\vec u_1^H\vec u_2 = \frac{1}{2}(1 + \mathrm{j}\cdot\mathrm{j}) = 0$，且 $3\vec u_1\vec u_1^H + 1\vec u_2\vec u_2^H = \mathbf R$。

![图 116：复平面欧拉旋转、共轭镜像与相量投影叠加](../figures/fig116_euler_rotating_phasor.png)

*图 116：展示单位圆上的复数欧拉旋转、共轭镜像反射与多路旋转相量的几何叠加，帮助建立复内积与相位相干的直观图像。*

<details>
<summary>展开完整证明：Cauchy–Schwarz 不等式、厄米实谱/正交性与白噪声着色</summary>

1. **Cauchy–Schwarz 证明**：若 $\vec v = \vec 0$，两端皆为零。若 $\vec v \neq \vec 0$，令 $\alpha = \frac{\vec v^H\vec u}{\vec v^H\vec v}$，展开非负模平方：

$$\begin{aligned}
0 \le \|\vec u - \alpha\vec v\|_2^2
&= \vec u^H\vec u - \alpha\vec u^H\vec v - \alpha^*\vec v^H\vec u + \lvert\alpha\rvert^2\vec v^H\vec v\\
&= \|\vec u\|_2^2 - \frac{\lvert\vec u^H\vec v\rvert^2}{\|\vec v\|_2^2}.
\end{aligned}$$

移项同乘 $\|\vec v\|_2^2$ 即证式(M-1)第一行，等号当且仅当 $\vec u = \alpha\vec v$ 时成立。直接用于单源白噪声波束 $\mathrm{SNR}_{\mathrm{out}} = \frac{\phi_s\lvert\vec w^H\vec a\rvert^2}{\sigma_n^2\|\vec w\|_2^2} \le \frac{\phi_s}{\sigma_n^2}\|\vec a\|_2^2$，说明匹配滤波 $\vec w \propto \vec a$ 在白噪声下最优。

2. **厄米实特征值与正交特征向量**：设 $\mathbf R\vec u = \lambda\vec u$（$\vec u \neq \vec 0$），左乘 $\vec u^H$ 得 $\lambda\|\vec u\|_2^2 = \vec u^H\mathbf R\vec u$；整体取共轭转置并代入 $\mathbf R^H = \mathbf R$ 得 $\lambda^*\|\vec u\|_2^2 = \vec u^H\mathbf R\vec u$，故 $\lambda^* = \lambda \in \mathbb{R}$。对不同特征值 $\lambda_1 \neq \lambda_2$，由 $\lambda_1\vec u_2^H\vec u_1 = \vec u_2^H\mathbf R\vec u_1 = (\mathbf R\vec u_2)^H\vec u_1 = \lambda_2\vec u_2^H\vec u_1$ 相减得 $(\lambda_1-\lambda_2)\vec u_2^H\vec u_1 = 0$，故 $\vec u_2^H\vec u_1 = 0$。

3. **噪声着色验证**：对 $\mathbf R \succ \mathbf 0$，有 $\mathbf R^{1/2}\mathbf R^{1/2} = \mathbf U\boldsymbol{\Lambda}^{1/2}(\mathbf U^H\mathbf U)\boldsymbol{\Lambda}^{1/2}\mathbf U^H = \mathbf R$ 且 $(\mathbf R^{1/2})^H = \mathbf R^{1/2}$。将单位白噪声 $\vec z$（$\mathbb{E}[\vec z\vec z^H] = \mathbf I_M$）变换为 $\vec v = \mathbf R^{1/2}\vec z$，输出协方差为 $\mathbb{E}[\vec v\vec v^H] = \mathbf R^{1/2}\mathbf I_M(\mathbf R^{1/2})^H = \mathbf R$。

</details>

---

<a name="card-m02"></a>

### 急救卡 M-02：正交投影、SI-SDR 与 Cholesky 预白化

**1. 几何直觉**
把观测向量 $\vec b$ 分解为“落在目标子空间 $\mathcal R(\mathbf A)$ 内的影子 $\vec b_\parallel$”与“垂直于子空间的残差 $\vec b_\perp$”，残差与 $\mathbf A$ 的每一列复正交，满足复空间勾股定理。对于严格正定协方差 $\mathbf R \succ \mathbf 0$，Cholesky 下三角因子 $\mathbf R = \mathbf L\mathbf L^H$ 只需特征分解一半的算力；左乘 $\mathbf L^{-1}$ 等价于将倾斜的相关噪声椭圆还原成各向同性单位圆（预白化）。

**2. 单义核心式**

$$\begin{aligned}
\mathbf P_{\mathcal R(\mathbf A)} &= \mathbf A(\mathbf A^H\mathbf A)^{-1}\mathbf A^H,\qquad
\mathbf P_{\mathcal R(\mathbf A)}^\perp = \mathbf I_M - \mathbf P_{\mathcal R(\mathbf A)},\\
\vec s_{\mathrm{target}} &= \frac{\vec s^\top\hat{\vec s}}{\|\vec s\|_2^2}\vec s,\qquad
\mathrm{SI\text{-}SDR} = 10\log_{10}\!\left(\frac{\|\vec s_{\mathrm{target}}\|_2^2}{\|\hat{\vec s} - \vec s_{\mathrm{target}}\|_2^2}\right),\\
\mathbf R &= \mathbf L\mathbf L^H\;\Longleftrightarrow\;
L_{jj} = \sqrt{R_{jj} - \sum_{k=1}^{j-1}\lvert L_{jk}\rvert^2},\quad
L_{ij} = \frac{1}{L_{jj}}\!\left(R_{ij} - \sum_{k=1}^{j-1}L_{ik}L_{jk}^*\right)\ (i>j).
\end{aligned}\tag{M-2}$$

**3. $2\times 2$ 极简口算**

对正定阵 $\mathbf R = \begin{bmatrix}4 & 2\\ 2 & 5\end{bmatrix}$，按列解出 $L_{11} = \sqrt{4} = 2$、$L_{21} = 2/2 = 1$、$L_{22} = \sqrt{5 - 1^2} = 2$，得 $\mathbf L = \begin{bmatrix}2 & 0\\ 1 & 2\end{bmatrix}$ 与 $\mathbf L^{-1} = \frac{1}{4}\begin{bmatrix}2 & 0\\ -1 & 2\end{bmatrix}$，校验 $\mathbf L^{-1}\mathbf R\mathbf L^{-H} = \mathbf I_2$。

一维语音投影：$\vec s = [1, 1]^\top, \hat{\vec s} = [3, 1]^\top$ 得 $\vec s_{\mathrm{target}} = [2, 2]^\top$、残差 $[1, -1]^\top$，故 $\mathrm{SI\text{-}SDR} = 10\log_{10}(8/2) \approx +6.02\ \mathrm{dB}$。

![图 85：列空间正交投影分解、奇异值谱、Tikhonov 对角加载与 Woodbury 秩一更新](../figures/fig85_subspace_projection_svd.png)

*图 85：对照列空间正交投影的平行与垂直残差分解、奇异值衰减谱、对角加载收缩曲线以及秩一更新结构。*

<details>
<summary>展开完整证明：四基本子空间正交性、投影算子谱性质与 Cholesky 正定门槛</summary>

1. **Gram 矩阵可逆与正规方程**：当 $\mathbf A \in \mathbb{C}^{M\times K}$ 列满秩时，若 $(\mathbf A^H\mathbf A)\vec z = \vec 0$，左乘 $\vec z^H$ 得 $\|\mathbf A\vec z\|_2^2 = 0 \Rightarrow \mathbf A\vec z = \vec 0 \Rightarrow \vec z = \vec 0$，故 $\mathbf A^H\mathbf A \succ \mathbf 0$ 可逆。残差正交于列空间给出 $\mathbf A^H(\vec b - \mathbf A\hat{\vec z}) = \vec 0 \Rightarrow \hat{\vec z} = (\mathbf A^H\mathbf A)^{-1}\mathbf A^H\vec b$。

2. **投影矩阵三条代数性质**：
    - 共轭自对称：因 $(\mathbf A^H\mathbf A)^H = \mathbf A^H\mathbf A$，故 $\mathbf P^H = \mathbf A(\mathbf A^H\mathbf A)^{-H}\mathbf A^H = \mathbf P$。
    - 幂等性与二值谱：$\mathbf P^2 = \mathbf A(\mathbf A^H\mathbf A)^{-1}(\mathbf A^H\mathbf A)(\mathbf A^H\mathbf A)^{-1}\mathbf A^H = \mathbf P$；由 $\mathbf P\vec v = \lambda\vec v \Rightarrow (\lambda^2 - \lambda)\vec v = \vec 0$ 知特征值仅取 $\{0, 1\}$。
    - 迹等于维数：由迹循环律 $\operatorname{tr}(\mathbf P) = \operatorname{tr}\bigl((\mathbf A^H\mathbf A)^{-1}\mathbf A^H\mathbf A\bigr) = \operatorname{tr}(\mathbf I_K) = K$。
    - 勾股定理：$\vec b_\parallel^H\vec b_\perp = \vec b^H\mathbf P^H(\mathbf I_M - \mathbf P)\vec b = \vec b^H(\mathbf P - \mathbf P^2)\vec b = 0$，故 $\|\vec b\|_2^2 = \|\vec b_\parallel\|_2^2 + \|\vec b_\perp\|_2^2$。

3. **边界提醒**：若 $\mathbf A$ 列近乎共线，显式构造 $\mathbf A^H\mathbf A$ 会把条件数平方，工程应改用 QR/SVD 取正交基 $\mathbf U_r$ 计算 $\mathbf P = \mathbf U_r\mathbf U_r^H$。若协方差估计因差分产生负特征值，Cholesky 在根号处中止报错，需先做对角加载或特征值截断。

</details>

---

<a name="card-m03"></a>

### 急救卡 M-03：SVD、Tikhonov 正则化、Eckart–Young 低秩、TLS 与子空间微扰界

**1. 几何直觉**

任意矩形复矩阵 $\mathbf G \in \mathbb{C}^{M\times N}$ 都可拆解为“输入旋转 $\mathbf V^H$ → 沿正交轴拉伸 $\sigma_i$ → 输出旋转 $\mathbf U$”，把单位球映成椭球。椭球最扁处（最小奇异值 $\sigma_r$）在求逆时会把观测噪声放大 $1/\sigma_r$ 倍。

Tikhonov 岭正则 $\varepsilon$ 把弱模态增益平滑压低至 $\sigma_i/(\sigma_i^2 + \varepsilon)$，而截断 SVD 保留前 $K$ 个主轴给出了 Frobenius 与谱范数意义下的最优低秩逼近。在 ESPRIT 中，两个子阵均含噪，需用总体最小二乘（TLS）同时扰动 $[\mathbf A, \vec b]$ 并受 Weyl / Davis–Kahan 特征间隙保护。

**2. 单义核心式**

$$\begin{aligned}
\mathbf G &= \mathbf U\boldsymbol{\Sigma}\mathbf V^H = \sum_{i=1}^r \sigma_i\vec u_i\vec v_i^H,\qquad
\mathbf G^+ = \sum_{i=1}^r \frac{1}{\sigma_i}\vec v_i\vec u_i^H,\qquad
\kappa_2(\mathbf G^H\mathbf G) = \kappa_2(\mathbf G)^2,\\
\hat{\vec x}_\varepsilon &= (\mathbf G^H\mathbf G + \varepsilon\mathbf I_N)^{-1}\mathbf G^H\vec y = \sum_{i=1}^r \frac{\sigma_i}{\sigma_i^2 + \varepsilon}(\vec u_i^H\vec y)\vec v_i,\\
\min_{\operatorname{rank}(\mathbf B)\le K}\|\mathbf G - \mathbf B\|_F^2 &= \sum_{i=K+1}^r \sigma_i^2,\qquad
\min_{\operatorname{rank}(\mathbf B)\le K}\|\mathbf G - \mathbf B\|_2 = \sigma_{K+1},\\
\lvert\hat\lambda_i - \lambda_i\rvert &\le \|\mathbf E\|_2,\qquad
\|\sin\Theta(\hat{\mathbf U}_s, \mathbf U_s)\|_2 \le \frac{\|\mathbf E\|_2}{\Delta_{\mathrm{gap}}}.
\end{aligned}\tag{M-3}$$

**3. $2\times 2$ 极简口算**

取 $\mathbf G = \frac{1}{\sqrt{2}}\begin{bmatrix}3 & -1\\ 3 & 1\end{bmatrix}$，得 $\mathbf G^\top\mathbf G = \operatorname{diag}(9, 1)$，奇异值 $\sigma_1 = 3, \sigma_2 = 1$，条件数 $\kappa_2(\mathbf G) = 3$ 而 $\kappa_2(\mathbf G^\top\mathbf G) = 9$。

子空间微扰校验：$\mathbf R = \operatorname{diag}(5, 1)$ 叠加强度 $0.5$ 的非对角实扰动 $E_{12}=E_{21}=0.5$ 时，间隙 $\Delta_{\mathrm{gap}} = 4.0616$，实际偏转 $\sin\Theta = 0.1222 \le 0.5/4.0616 = 0.1231$；若间隙缩为 $\operatorname{diag}(1.2, 1.0)$，同一扰动使偏角跃升至 $39.3^\circ$（$\sin\Theta = 0.6340$）。

![图 118：SVD 几何三步变换与病态求逆噪声放大及 Tikhonov 阻尼](../figures/fig118_svd_geometry_conditioning.png)

*图 118：将奇异值分解拆解为输入旋转、沿主轴拉伸与输出旋转三步几何映射，并对比病态小奇异值求逆的噪声放大与 Tikhonov 阻尼抑噪效果。*

<details>
<summary>展开完整证明：Tikhonov 谱配方、Eckart–Young 定理（Weyl 交错法）与 TLS 增广求解</summary>

1. **Tikhonov 谱收缩证明**：对目标 $J_\varepsilon(\vec x) = \|\mathbf G\vec x - \vec y\|_2^2 + \varepsilon\|\vec x\|_2^2$ 作酉坐标变换 $\tilde{\vec x} = \mathbf V^H\vec x, \tilde{\vec y} = \mathbf U^H\vec y$，原目标解耦为逐模态之和。对第 $i$ 项复数配方：

$$\lvert\sigma_i\tilde x_i - \tilde y_i\rvert^2 + \varepsilon\lvert\tilde x_i\rvert^2 = (\sigma_i^2 + \varepsilon)\left\lvert\tilde x_i - \frac{\sigma_i}{\sigma_i^2 + \varepsilon}\tilde y_i\right\rvert^2 + \frac{\varepsilon}{\sigma_i^2 + \varepsilon}\lvert\tilde y_i\rvert^2.$$

唯一极小点为 $\tilde x_i = \frac{\sigma_i}{\sigma_i^2+\varepsilon}\tilde y_i$，左乘 $\mathbf V$ 导出式(M-3)第二行。相对对角加载写为 $\mathbf R + \alpha_{\mathrm{dl}}\frac{\operatorname{tr}(\mathbf R)}{M}\mathbf I$，静音 $\operatorname{tr}(\mathbf R)=0$ 时须配底噪下限。

2. **Eckart–Young–Mirsky 定理证明**：由维数计数得奇异值 Weyl 交错不等式 $\sigma_{i+j-1}(\mathbf X + \mathbf Y) \le \sigma_i(\mathbf X) + \sigma_j(\mathbf Y)$。令 $\mathbf G = (\mathbf G - \mathbf B) + \mathbf B$，因 $\operatorname{rank}(\mathbf B) \le K$ 有 $\sigma_{K+1}(\mathbf B) = 0$。取 $(i, j) = (1, K+1)$ 得 $\|\mathbf G - \mathbf B\|_2 = \sigma_1(\mathbf G - \mathbf B) \ge \sigma_{K+1}(\mathbf G)$；对 $i = 1, \dots, r-K$ 取 $(i, K+1)$ 平方求和得 $\|\mathbf G - \mathbf B\|_F^2 \ge \sum_{j=K+1}^r \sigma_j^2(\mathbf G)$。截断阵 $\mathbf G_K = \sum_{i=1}^K \sigma_i\vec u_i\vec v_i^H$ 使两下界同时取等。

3. **TLS 增广求解**：最小化 $\|\Delta\mathbf A\|_F^2 + \|\Delta\vec b\|_2^2$ 满足 $(\mathbf A + \Delta\mathbf A)\vec x = \vec b + \Delta\vec b$，等价于寻找增广阵 $\mathbf C = [\mathbf A, \vec b] \in \mathbb{C}^{m\times(n+1)}$ 的最佳秩 $n$ 逼近 $\hat{\mathbf C}$ 使 $\hat{\mathbf C}[\vec x^\top, -1]^\top = \vec 0$。对 $\mathbf C$ 做 SVD 取末右奇异向量 $\vec v_{n+1} = [\vec v_{1:n, n+1}^\top, v_{n+1,n+1}]^\top$；只要 $v_{n+1, n+1} \neq 0$ 且 $\sigma_n(\mathbf A) > \sigma_{n+1}(\mathbf C)$，唯一 TLS 解为 $\hat{\vec x}_{\mathrm{TLS}} = -\vec v_{1:n, n+1} / v_{n+1, n+1}$。

</details>

---

<a name="card-m04"></a>

### 急救卡 M-04：Woodbury 求逆、分块 LDU、舒尔补与 Sylvester 恒等式

**1. 几何直觉**
当易求逆基底 $\mathbf A$ 叠加 $K$ 个点干扰 $\mathbf U\mathbf C\mathbf V$（$K \ll M$）时，矩阵只在这 $K$ 个方向发生弯曲，不必重算 $O(M^3)$ 整阵求逆。把辅助变量写进增广分块矩阵后，Woodbury 引理与高维消元得到的**舒尔补（Schur complement）**本是同一代数操作按两种消元顺序的等价写照。

**2. 单义核心式**

$$\begin{aligned}
(\mathbf A + \mathbf U\mathbf C\mathbf V)^{-1} &= \mathbf A^{-1} - \mathbf A^{-1}\mathbf U\bigl(\mathbf C^{-1} + \mathbf V\mathbf A^{-1}\mathbf U\bigr)^{-1}\mathbf V\mathbf A^{-1},\\
\bigl(\sigma_n^2\mathbf I_M + \sigma_i^2\vec u\vec u^H\bigr)^{-1} &= \frac{1}{\sigma_n^2}\mathbf I_M - \frac{\sigma_i^2\vec u\vec u^H}{\sigma_n^2(\sigma_n^2 + \sigma_i^2\|\vec u\|_2^2)},\\
\det\!\begin{bmatrix}\mathbf A_{11} & \mathbf A_{12}\\ \mathbf A_{21} & \mathbf A_{22}\end{bmatrix} &= \det(\mathbf A_{11})\,\det(\mathbf S_2),\qquad
\mathbf S_2 \triangleq \mathbf A_{22} - \mathbf A_{21}\mathbf A_{11}^{-1}\mathbf A_{12},\\
\det(\mathbf I_M + \mathbf U\mathbf V) &= \det(\mathbf I_K + \mathbf V\mathbf U).
\end{aligned}\tag{M-4}$$

**3. $2\times 2$ 极简口算**

取 $\sigma_n^2 = 1, \sigma_i^2 = 2, \vec u = [1, 1]^\top$（$\|\vec u\|_2^2 = 2, \mathrm{INR} = 4$），矩阵为 $\mathbf R = \mathbf I_2 + 2\vec u\vec u^\top = \begin{bmatrix}3 & 2\\ 2 & 3\end{bmatrix}$。

套用秩一公式直接口算 $\mathbf R^{-1} = \mathbf I_2 - \frac{2}{5}\begin{bmatrix}1 & 1\\ 1 & 1\end{bmatrix} = \frac{1}{5}\begin{bmatrix}3 & -2\\ -2 & 3\end{bmatrix}$，且 $\mathbf R^{-1}\vec u = \frac{1}{5}\vec u = (1+\mathrm{INR})^{-1}\vec u$。

<details>
<summary>展开完整证明：分块 LDU 对角化、Woodbury 与舒尔补统一证明、Sylvester 恒等式</summary>

1. **分块 LDU 与求逆**：对 $\mathbf M = \begin{bmatrix}\mathbf A_{11} & \mathbf A_{12}\\ \mathbf A_{21} & \mathbf A_{22}\end{bmatrix}$（$\mathbf A_{11}$ 可逆），令 $\mathbf L_{21} = \mathbf A_{21}\mathbf A_{11}^{-1}, \mathbf U_{12} = \mathbf A_{11}^{-1}\mathbf A_{12}$，左乘下三角消元阵、右乘上三角消元阵得：

$$\mathbf M = \begin{bmatrix}\mathbf I & \mathbf 0\\ \mathbf L_{21} & \mathbf I\end{bmatrix}\begin{bmatrix}\mathbf A_{11} & \mathbf 0\\ \mathbf 0 & \mathbf S_2\end{bmatrix}\begin{bmatrix}\mathbf I & \mathbf U_{12}\\ \mathbf 0 & \mathbf I\end{bmatrix},\qquad
\mathbf M^{-1} = \begin{bmatrix}\mathbf A_{11}^{-1} + \mathbf U_{12}\mathbf S_2^{-1}\mathbf L_{21} & -\mathbf U_{12}\mathbf S_2^{-1}\\ -\mathbf S_2^{-1}\mathbf L_{21} & \mathbf S_2^{-1}\end{bmatrix}.$$

若 $\mathbf A_{22}$ 亦可逆，改从右下块先消元得左上块 $[\mathbf M^{-1}]_{11} = (\mathbf A_{11} - \mathbf A_{12}\mathbf A_{22}^{-1}\mathbf A_{21})^{-1}$。

2. **Woodbury 与舒尔补打通**：构造增广阵 $\mathbf M = \begin{bmatrix}\mathbf A & \mathbf U\\ \mathbf V & -\mathbf C^{-1}\end{bmatrix}$，其舒尔补 $\mathbf S_2 = -\mathbf C^{-1} - \mathbf V\mathbf A^{-1}\mathbf U$。两种消元顺序求得的左上块相等：$(\mathbf A + \mathbf U\mathbf C\mathbf V)^{-1} = \mathbf A^{-1} - \mathbf A^{-1}\mathbf U(\mathbf C^{-1} + \mathbf V\mathbf A^{-1}\mathbf U)^{-1}\mathbf V\mathbf A^{-1}$。

3. **Sylvester 行列式恒等式**：对 $\mathbf N = \begin{bmatrix}\mathbf I_M & -\mathbf U\\ \mathbf V & \mathbf I_K\end{bmatrix}$ 分别按左上块与右下块取分块行列式，得 $\det(\mathbf I_K + \mathbf V\mathbf U) = \det\mathbf N = \det(\mathbf I_M + \mathbf U\mathbf V)$。

</details>

---

<a name="card-m05"></a>

### 急救卡 M-05：Toeplitz、循环矩阵 DFT 对角化与 Vandermonde 行列式

**1. 几何直觉**
平稳噪声的均匀线阵协方差沿平行对角线相等（Toeplitz 阵）；若首尾周期卷绕即成为循环矩阵，而任意循环矩阵的特征基永远是固定的傅里叶基，这正是 PBFDAF 用 $O(N\log N)$ FFT 取代矩阵卷积的代数核心。均匀线阵对 $K$ 个远场声源的导向矩阵构成 Vandermonde 阵，其行列式非零当且仅当各源空间相位节点两两互异。

**2. 单义核心式**

$$\begin{aligned}
\mathbf F\mathbf C\mathbf F^H &= \operatorname{diag}\!\bigl(\operatorname{DFT}(\vec c)\bigr)\qquad\Bigl(F_{kn} = \frac{1}{\sqrt{N}}e^{-\mathrm{j}\frac{2\pi}{N}kn}\Bigr),\\
\det\!\begin{bmatrix}1 & \cdots & 1\\ z_1 & \cdots & z_K\\ \vdots & \ddots & \vdots\\ z_1^{K-1} & \cdots & z_K^{K-1}\end{bmatrix} &= \prod_{1\le i < j \le K}(z_j - z_i),\qquad z_k = e^{+\mathrm{j}\kappa d\sin\theta_k}.
\end{aligned}\tag{M-5}$$

**3. $2\times 2$ 极简口算**

取 $2\times 2$ 循环阵 $\mathbf C = \begin{bmatrix}c_0 & c_1\\ c_1 & c_0\end{bmatrix}$，首列 $\vec c = [c_0, c_1]^\top$ 的 $2$ 点 DFT 为 $[c_0+c_1,\ c_0-c_1]^\top$。取酉 DFT 阵 $\mathbf F = \frac{1}{\sqrt{2}}\begin{bmatrix}1 & 1\\ 1 & -1\end{bmatrix}$，口算得 $\mathbf F\mathbf C\mathbf F^H = \operatorname{diag}(c_0+c_1,\ c_0-c_1)$。

对 $2$ 麦半波长 ULA，若两源位于 $\pm 90^\circ$，则 $z_1 = e^{-\mathrm{j}\pi} = -1$ 且 $z_2 = e^{+\mathrm{j}\pi} = -1$，行列式 $z_2 - z_1 = 0$，出现端射相位混叠。

<details>
<summary>展开完整证明：循环矩阵特征值定理与 Vandermonde 归纳法</summary>

1. **循环矩阵对角化**：设 $C_{mn} = c_{(m-n)\bmod N}$，取 $\mathbf F^H$ 第 $k$ 列 $(\vec f_k)_n = \frac{1}{\sqrt{N}}e^{+\mathrm{j}\frac{2\pi}{N}kn}$，令 $r = (m-n)\bmod N$：

$$(\mathbf C\vec f_k)_m = \sum_{r=0}^{N-1} c_r\frac{1}{\sqrt{N}}e^{+\mathrm{j}\frac{2\pi}{N}k(m-r)} = \left(\sum_{r=0}^{N-1} c_r e^{-\mathrm{j}\frac{2\pi}{N}kr}\right)(\vec f_k)_m = \lambda_k(\vec f_k)_m.$$

合并全部 $N$ 列得 $\mathbf C\mathbf F^H = \mathbf F^H\operatorname{diag}(\operatorname{DFT}(\vec c))$，左乘 $\mathbf F$ 即证式(M-5)第一行。

2. **Vandermonde 行列式**：将 $D_K(z_1, \dots, z_K)$ 看作 $z_K$ 的 $K-1$ 次多项式。每当 $z_K = z_i$（$i < K$）时两列相等导致行列式为零，故含因子 $\prod_{i=1}^{K-1}(z_K - z_i)$；按末列展开，$z_K^{K-1}$ 首项系数恰为 $D_{K-1}$。由 $D_2 = z_2 - z_1$ 归纳导出式(M-5)第二行。

</details>

---

<a name="card-m06"></a>

### 急救卡 M-06：瑞利商、广义特征值（GEV）与白化合同联合对角化

**1. 几何直觉**
标准瑞利商 $\frac{\vec w^H\mathbf H\vec w}{\vec w^H\vec w}$ 把方向权重拆解到厄米主轴上的加权平均，因而必然被锁在 $[\lambda_{\min}, \lambda_{\max}]$ 内。当背景噪声相关（$\mathbf R_{nn} \neq \sigma^2\mathbf I$）时，广义瑞利商最大化信干噪比；先借 Cholesky 预白化把倾斜噪声椭球拉回单位圆，广义特征值问题就无缝还原为标准厄米特征分解，并借合同变换同时对角化目标与噪声两张协方差阵。

**2. 单义核心式**

$$\begin{aligned}
R(\mathbf H, \vec w) &= \frac{\vec w^H\mathbf H\vec w}{\vec w^H\vec w} \in [\lambda_M, \lambda_1],\\
\mathbf R_{ss}\vec\phi_m &= \lambda_m^{\mathrm{GEV}}\mathbf R_{nn}\vec\phi_m
\;\Longleftrightarrow\;
\bigl(\mathbf L^{-1}\mathbf R_{ss}\mathbf L^{-H}\bigr)\vec q_m = \lambda_m^{\mathrm{GEV}}\vec q_m\quad(\vec\phi_m = \mathbf L^{-H}\vec q_m),\\
\boldsymbol{\Phi}^H\mathbf R_{nn}\boldsymbol{\Phi} &= \mathbf I_M,\qquad
\boldsymbol{\Phi}^H\mathbf R_{ss}\boldsymbol{\Phi} = \boldsymbol{\Lambda}_{\mathrm{GEV}},\qquad
\tilde\lambda = \frac{\lambda^{\mathrm{GEV}}}{1 + \rho_{\mathrm{leak}}\lambda^{\mathrm{GEV}}}.
\end{aligned}\tag{M-6}$$

**3. $2\times 2$ 极简口算**

取 $\mathbf R_{nn} = \begin{bmatrix}4 & 2\\ 2 & 5\end{bmatrix}$ 与秩一目标 $\vec a = [2, \mathrm{j}2]^\top$。由卡 M-02 知 $\mathbf L = \begin{bmatrix}2 & 0\\ 1 & 2\end{bmatrix}$、$\mathbf L^{-1} = \frac{1}{4}\begin{bmatrix}2 & 0\\ -1 & 2\end{bmatrix}$，算得白化导向 $\mathbf L^{-1}\vec a = [1, -0.5+\mathrm{j}]^\top$。

于是最大广义特征值 $\lambda_{\max}^{\mathrm{GEV}} = \|\mathbf L^{-1}\vec a\|_2^2 = 2.25$（$+3.52\ \mathrm{dB}$），高于未白化匹配滤波 $16/9 \approx 1.778$（$+2.50\ \mathrm{dB}$），最优权重 $\vec w_{\mathrm{GEV}} \propto \mathbf R_{nn}^{-1}\vec a \propto [5-\mathrm{j}2,\ -2+\mathrm{j}4]^\top$。

![图 86：厄米瑞利商极值轨迹、广义特征值联合对角化与 Khatri–Rao 虚拟孔径展开](../figures/fig86_hermitian_rayleigh_gev.png)

*图 86：刻画厄米瑞利商在主轴特征值区间内的极值轨迹、预白化后的广义特征值联合对角化，以及差分协同阵的虚拟孔径展开。*

<details>
<summary>展开完整证明：数据白化/权重反变对偶、合同联合对角化与语音泄漏特征值压缩律</summary>

1. **权重反变对偶**：为保持输出标量不变，$y = \vec w^H\vec x = (\mathbf L^H\vec w)^H(\mathbf L^{-1}\vec x) = \tilde{\vec w}^H\tilde{\vec x}$，故 $\vec w = \mathbf L^{-H}\tilde{\vec w}$。代入广义瑞利商得分子 $\tilde{\vec w}^H(\mathbf L^{-1}\mathbf R_{ss}\mathbf L^{-H})\tilde{\vec w}$、分母 $\tilde{\vec w}^H\tilde{\vec w}$。其中 $\tilde{\mathbf R}_{ss} = \mathbf L^{-1}\mathbf R_{ss}\mathbf L^{-H}$ 严格厄米半正定，谱分解 $\tilde{\mathbf R}_{ss} = \mathbf Q\boldsymbol{\Lambda}_{\mathrm{GEV}}\mathbf Q^H$ 还原 $\boldsymbol{\Phi} = \mathbf L^{-H}\mathbf Q$ 从而得到合同联合对角化 $\boldsymbol{\Phi}^H\mathbf R_{nn}\boldsymbol{\Phi} = \mathbf I_M$、$\boldsymbol{\Phi}^H\mathbf R_{ss}\boldsymbol{\Phi} = \boldsymbol{\Lambda}_{\mathrm{GEV}}$。

2. **秩一单源闭式与语音泄漏压缩律**：当 $\mathbf R_{ss} = \phi_s\vec a\vec a^H$ 时，白化阵 $\phi_s(\mathbf L^{-1}\vec a)(\mathbf L^{-1}\vec a)^H$ 唯一非零特征值为 $\phi_s\vec a^H\mathbf R_{nn}^{-1}\vec a$，对应 $\vec w_{\mathrm{GEV}} \propto \mathbf R_{nn}^{-1}\vec a$。若噪声估计混入 $\rho_{\mathrm{leak}} > 0$ 倍目标语音，即 $\tilde{\mathbf R}_{nn} = \mathbf R_{nn} + \rho_{\mathrm{leak}}\mathbf R_{ss}$，代入广义特征方程并移项得 $(1 - \rho_{\mathrm{leak}}\tilde\lambda)\mathbf R_{ss}\vec w = \tilde\lambda\mathbf R_{nn}\vec w$，比对原方程解出 $\tilde\lambda = \frac{\lambda^{\mathrm{GEV}}}{1 + \rho_{\mathrm{leak}}\lambda^{\mathrm{GEV}}} < 1/\rho_{\mathrm{leak}}$，表明语音泄漏不改特征向量方向，却系统性压低后置滤波依赖的信噪比特征值。

</details>

---

<a name="card-m07"></a>

### 急救卡 M-07：列主序向量化、Kronecker、Hadamard 与 Khatri–Rao 积

**1. 几何直觉**
当未知矩阵 $\mathbf X$ 夹在 $\mathbf A\mathbf X\mathbf B$ 中间时，按列拉直 $\operatorname{vec}(\mathbf X)$ 配上 Kronecker 积就能把它展开成标准线性方程组。对物理协方差矩阵做按列向量化时，导向矩阵与其共轭的按列 Khatri–Rao 积 $\mathbf A^* \diamond \mathbf A$ 会把各物理阵元两两相减，凭空生成覆盖更长连续滞后的**虚拟差分协同阵**，使 $M$ 支物理麦突破 $M-1$ 的声源分辨上限。

**2. 单义核心式**

$$\begin{aligned}
\operatorname{vec}(\mathbf A\mathbf X\mathbf B) &= (\mathbf B^\top \otimes \mathbf A)\operatorname{vec}(\mathbf X)\quad\text{(注意为 }\mathbf B^\top\text{ 而非 }\mathbf B^H\text{)},\\
\operatorname{vec}\!\bigl(\mathbf A\operatorname{diag}(\vec p)\mathbf B^\top\bigr) &= (\mathbf B \diamond \mathbf A)\vec p,\\
\operatorname{vec}(\mathbf R_{xx}) &= (\mathbf A^* \diamond \mathbf A)\vec p + \sigma_v^2\operatorname{vec}(\mathbf I_M)\quad\bigl(\mathbf R_{xx} = \mathbf A\operatorname{diag}(\vec p)\mathbf A^H + \sigma_v^2\mathbf I_M\bigr).
\end{aligned}\tag{M-7}$$

**3. $2\times 2$ 极简口算**

取 $\mathbf P = \begin{bmatrix}1 & 2\\ 0 & 3\end{bmatrix}, \mathbf Q = \begin{bmatrix}4 & 5\\ 6 & 7\end{bmatrix}$，则逐元素 Hadamard 积为 $\mathbf P \odot \mathbf Q = \begin{bmatrix}4 & 10\\ 0 & 21\end{bmatrix}$（$2\times 2$）。

按列 Khatri–Rao 积为 $\mathbf P \diamond \mathbf Q = \begin{bmatrix}4 & 10\\ 6 & 14\\ 0 & 15\\ 0 & 21\end{bmatrix}$（$4\times 2$），而 $\mathbf P \otimes \mathbf Q$ 为 $4\times 4$ 分块阵。

对 $3$ 麦稀疏阵 $\{0, 1, 3\}d$，两两差集 $\{x_m - x_n\}$ 精确铺满 $\{-3, -2, -1, 0, +1, +2, +3\}d$ 共 $7$ 格无空洞虚拟阵列（同麦数 ULA 仅 $5$ 格）。

<details>
<summary>展开完整证明：Roth 列引理、Schur 乘积定理与差分协同阵虚拟流形</summary>

1. **Roth 列引理与无共轭转置**：将 $\mathbf X = \sum_{j=1}^N \vec x_j\vec e_j^\top$ 代入，$\mathbf A\mathbf X\mathbf B$ 的第 $k$ 列为 $\sum_{j=1}^N B_{jk}\mathbf A\vec x_j = \sum_{j=1}^N (\mathbf B^\top)_{kj}\mathbf A\vec x_j$。将各列纵向拼接恰等于 $(\mathbf B^\top \otimes \mathbf A)\operatorname{vec}(\mathbf X)$；推导全程无复共轭，故复矩阵仍取普通转置 $\mathbf B^\top$。

2. **对角拉直与协同阵**：单秩外积 $\vec a_k\vec b_k^\top$ 按列拉直恰为 $\vec b_k \otimes \vec a_k$，线性叠加 $\sum_k p_k\vec a_k\vec b_k^\top$ 得 $(\mathbf B \diamond \mathbf A)\vec p$。令 $\mathbf B = \mathbf A^*$（由 $\mathbf A^H = (\mathbf A^*)^\top$），虚拟流形列 $\vec a_k^* \otimes \vec a_k$ 的元素为 $e^{-\mathrm{j}\kappa x_n\sin\theta_k}e^{+\mathrm{j}\kappa x_m\sin\theta_k} = e^{+\mathrm{j}\kappa(x_m - x_n)\sin\theta_k}$，对应差位置 $x_m - x_n$ 上的虚拟阵元。

3. **Kronecker 混合乘积律与 Schur 乘积定理**：$(\mathbf A\otimes\mathbf B)(\mathbf C\otimes\mathbf D) = (\mathbf A\mathbf C)\otimes(\mathbf B\mathbf D)$ 推出 $\mathbf P\otimes\mathbf Q$ 特征值为 $\{\lambda_i\mu_j\}$。当 $\mathbf P, \mathbf Q \succeq \mathbf 0$ 时 $\mathbf P\otimes\mathbf Q \succeq \mathbf 0$；因 Hadamard 积 $\mathbf P\odot\mathbf Q$ 恰为其主子矩阵（取索引 $(i-1)N+i$），故必然半正定。

</details>

---

## 三、复微积分、约束优化与统计推断急救卡

<a name="card-m08"></a>

### 急救卡 M-08：Wirtinger 向量/矩阵求导、MVDR/LCMV 与 Frost 投影

**1. 几何直觉**
实值功率函数 $J(\vec w) = \vec w^H\mathbf R\vec w$ 不满足复变全纯条件，但将复变量 $\vec w$ 与其共轭 $\vec w^*$ 视作形式独立变量、直接对 $\vec w^*$ 求偏导，就能绕开 $2M$ 维实虚拆分且自动指向最速上升方向（错用 $\nabla_{\vec w}J$ 会在虚轴上反向爬坡）。在约束超平面 $\mathbf C^H\vec w = \vec f$ 上寻谷底时，最优点必满足目标梯度垂直于约束面（LCMV 闭式解），或以“梯度下坡再正交投影回平面”逐拍逼近（Frost 算法）。

**2. 单义核心式**

$$\begin{aligned}
\nabla_{\vec w^*}(\vec a^H\vec w) &= \vec 0,\qquad
\nabla_{\vec w^*}(\vec w^H\vec a) = \vec a,\qquad
\nabla_{\vec w^*}(\vec w^H\mathbf R\vec w) = \mathbf R\vec w,\\
\frac{\partial\operatorname{tr}(\mathbf A\mathbf W^H)}{\partial\mathbf W^*} &= \mathbf A,\qquad
\frac{\partial\operatorname{tr}(\mathbf W^H\mathbf R\mathbf W)}{\partial\mathbf W^*} = \mathbf R\mathbf W,\qquad
\frac{\partial\ln\lvert\det\mathbf W\rvert^2}{\partial\mathbf W^*} = \mathbf W^{-H},\\
\vec w_{\mathrm{LCMV}} &= \mathbf R^{-1}\mathbf C(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1}\vec f,\qquad
\vec w_{\mathrm{MVDR}} = \frac{\mathbf R^{-1}\vec a}{\vec a^H\mathbf R^{-1}\vec a},\\
\vec w^{(t+1)} &= \mathbf P_\perp\bigl(\vec w^{(t)} - \mu\mathbf R\vec w^{(t)}\bigr) + \vec w_{\mathrm{q}},\qquad
0 < \mu < \frac{2}{\lambda_{\max}(\mathbf P_\perp\mathbf R\mathbf P_\perp)}.
\end{aligned}\tag{M-8}$$

**3. $2\times 2$ 极简口算**

1D 标量 $J(w) = \lvert w\rvert^2$ 在虚轴点 $w_0 = \mathrm{j}$ 处，正确共轭梯度为 $\nabla_{w^*}J = w_0 = +\mathrm{j}$，下降步 $w_0 - \mu\mathrm{j} = (1-\mu)\mathrm{j}$ 缩向原点；若误用 $\nabla_w J = w_0^* = -\mathrm{j}$，迭代会变为 $(1+\mu)\mathrm{j}$ 而发散。

$2\times 2$ 对角阵 $\mathbf W = \operatorname{diag}(w_1, w_2)$ 核验：$\ln\lvert\det\mathbf W\rvert^2 = \ln(w_1^*w_1) + \ln(w_2^*w_2)$，对 $w_k^*$ 求偏导得 $1/w_k^* = (\mathbf W^{-H})_{kk}$。

![图 120：复平面 Wirtinger 最速下降方向与 MVDR/Frost 约束几何](../figures/fig120_wirtinger_mvdr_frost_geometry.png)

*图 120：对比复平面上正确的共轭最速下降方向与错误全纯梯度的发散方向，并在约束超平面上呈现 MVDR 闭式切点与 Frost 交替投影轨迹。*

<details>
<summary>展开完整证明：Wirtinger 最速下降、LCMV 配方全局最优、Frost 收敛界与矩阵 log-det / Burg 散度</summary>

1. **Wirtinger 最速下降**：定义 $\nabla_{\vec w^*} \triangleq \frac{1}{2}(\nabla_{\vec w_{\mathrm R}} + \mathrm{j}\nabla_{\vec w_{\mathrm I}})$。对实值函数 $J$，全微分为 $\mathrm{d}J = (\nabla_{\vec w_{\mathrm R}}J)^\top\delta\vec w_{\mathrm R} + (\nabla_{\vec w_{\mathrm I}}J)^\top\delta\vec w_{\mathrm I} = 2\operatorname{Re}\{(\nabla_{\vec w^*}J)^H\delta\vec w\}$。由 Cauchy–Schwarz 不等式，取 $\delta\vec w = -\mu\nabla_{\vec w^*}J$ 使 $\mathrm{d}J = -2\mu\|\nabla_{\vec w^*}J\|_2^2 \le 0$ 下降最快。

2. **LCMV 推导与唯一极小**：构造实值拉格朗日函数 $\mathcal L(\vec w, \vec\lambda) = \vec w^H\mathbf R\vec w + \vec\lambda^H(\mathbf C^H\vec w - \vec f) + (\vec w^H\mathbf C - \vec f^H)\vec\lambda$。令 $\nabla_{\vec w^*}\mathcal L = \mathbf R\vec w + \mathbf C\vec\lambda = \vec 0 \Rightarrow \vec w = -\mathbf R^{-1}\mathbf C\vec\lambda$，代回约束 $\mathbf C^H\vec w = \vec f$ 解出 $\vec\lambda = -(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1}\vec f$，从而导出 $\vec w_{\mathrm{LCMV}}$。对任一可行点 $\vec w = \vec w_* + \vec d$（$\mathbf C^H\vec d = \vec 0$），交叉项 $\vec d^H\mathbf R\vec w_* = (\mathbf C^H\vec d)^H(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1}\vec f = 0$，故 $\vec w^H\mathbf R\vec w = \vec w_*^H\mathbf R\vec w_* + \vec d^H\mathbf R\vec d > \vec w_*^H\mathbf R\vec w_*$。

3. **Frost 误差收敛界**：因 $\mathbf P_\perp = \mathbf I_M - \mathbf C(\mathbf C^H\mathbf C)^{-1}\mathbf C^H$ 与 $\vec w_{\mathrm q} = \mathbf C(\mathbf C^H\mathbf C)^{-1}\vec f$ 满足 $\mathbf P_\perp\vec w_{\mathrm{LCMV}} + \vec w_{\mathrm q} = \vec w_{\mathrm{LCMV}}$ 及 $\mathbf P_\perp\mathbf R\vec w_{\mathrm{LCMV}} = \vec 0$，误差 $\vec e^{(t)} = \vec w^{(t)} - \vec w_{\mathrm{LCMV}}$ 满足 $\mathbf P_\perp\vec e^{(t)} = \vec e^{(t)}$ 与 $\vec e^{(t+1)} = (\mathbf I_M - \mu\mathbf P_\perp\mathbf R\mathbf P_\perp)\vec e^{(t)}$。由于 $\vec e^{(t)}$ 恒垂直于 $\mathcal R(\mathbf C)$，零特征值方向投影恒为零，收敛充要条件为对正交补内全部正特征值满足 $\lvert 1 - \mu\lambda_i\rvert < 1$，即 $0 < \mu < 2/\lambda_{\max}(\mathbf P_\perp\mathbf R\mathbf P_\perp)$。

4. **矩阵 log-det 与 Burg 散度**：由 Jacobi 公式 $\mathrm{d}(\ln\det\mathbf X) = \operatorname{tr}(\mathbf X^{-1}\mathrm{d}\mathbf X)$，对 $\ln\lvert\det\mathbf W\rvert^2$ 仅关于 $\mathbf W^*$ 微分得 $\operatorname{tr}((\mathbf W^{-H})^\top\mathrm{d}\mathbf W^*)$，读出梯度 $\mathbf W^{-H}$。对 $\mathcal L(\mathbf R) = \ln\det\mathbf R + \operatorname{tr}(\mathbf R^{-1}\hat{\mathbf R})$ 结合 $\mathrm{d}(\mathbf R^{-1}) = -\mathbf R^{-1}(\mathrm{d}\mathbf R)\mathbf R^{-1}$ 得驻点 $\mathbf R = \hat{\mathbf R}$；令 $\mathbf M = \hat{\mathbf R}^{1/2}\mathbf R^{-1}\hat{\mathbf R}^{1/2} \succ \mathbf 0$，差值 $\mathcal L(\mathbf R) - \mathcal L(\hat{\mathbf R}) = \sum_i(\mu_i - 1 - \ln\mu_i) \ge 0$ 证得全局唯一极小。

</details>

---

<a name="card-m09"></a>

### 急救卡 M-09：Gauss–Newton 与 Levenberg–Marquardt（LM）非线性迭代

**1. 几何直觉**
面对非线性最小二乘残差 $\vec r(\vec p)$（如近场 TDOA 几何定位），在当前点用切平面局部线性化残差，把弯曲谷底拆成一串线性最小二乘步；加入阻尼项 $\lambda_{\mathrm{LM}}$ 后，远离谷底时自动退化为稳健梯度下降，贴近谷底时切换为快收敛 Gauss–Newton 步。

**2. 单义核心式**

$$\begin{aligned}
\Bigl(\mathbf J^\top\bigl(\vec p^{(t)}\bigr)\mathbf J\bigl(\vec p^{(t)}\bigr) + \lambda_{\mathrm{LM}}\mathbf I\Bigr)\Delta\vec p^{(t)} &= -\mathbf J^\top\bigl(\vec p^{(t)}\bigr)\vec r\bigl(\vec p^{(t)}\bigr),\\
\vec p^{(t+1)} &= \vec p^{(t)} + \Delta\vec p^{(t)}\qquad\Bigl([\mathbf J]_{mi} = \frac{\partial r_m}{\partial p_i}\Bigr).
\end{aligned}\tag{M-9}$$

**3. $2\times 2$ 极简口算**
一维求 $\sqrt{2}$：$r(p) = p^2 - 2$，初值 $p^{(0)} = 1$ 得 $r(1) = -1, J(1) = 2$。无阻尼 Gauss–Newton（$\lambda_{\mathrm{LM}} = 0$）得 $\Delta p = -\frac{2(-1)}{4} = +0.5 \Rightarrow p^{(1)} = 1.5$；加阻尼 LM（$\lambda_{\mathrm{LM}} = 1$）得 $\Delta p = -\frac{2(-1)}{4+1} = +0.4 \Rightarrow p^{(1)} = 1.4$，更贴近真值 $1.4142$。

![图 132：非线性最小二乘：高斯–牛顿过冲与 LM 阻尼轨迹](../figures/fig132_gauss_newton_lm_step.png)

*图 132：在弯曲代价等高线上对比无阻尼高斯–牛顿迭代的大步过冲与 LM 阻尼因子平滑收敛至谷底的轨迹。*

<details>
<summary>展开完整证明：一阶泰勒信任域推导与两端极限退化</summary>

将残差在当前点作一阶泰勒展开 $\vec r(\vec p^{(t)} + \Delta\vec p) \approx \vec r^{(t)} + \mathbf J^{(t)}\Delta\vec p$，最小化带阻尼目标 $\tilde J(\Delta\vec p) = \frac{1}{2}\|\vec r^{(t)} + \mathbf J^{(t)}\Delta\vec p\|_2^2 + \frac{\lambda_{\mathrm{LM}}}{2}\|\Delta\vec p\|_2^2$。

令 $\nabla_{\Delta\vec p}\tilde J = \mathbf J^{(t)\top}(\vec r^{(t)} + \mathbf J^{(t)}\Delta\vec p) + \lambda_{\mathrm{LM}}\Delta\vec p = \vec 0$，整理导出式(M-9)。

当 $\lambda_{\mathrm{LM}} \gg \|\mathbf J^\top\mathbf J\|_2$ 时，$\Delta\vec p \approx -\frac{1}{\lambda_{\mathrm{LM}}}\mathbf J^\top\vec r$（沿负梯度稳健缩步）；当 $\lambda_{\mathrm{LM}} \to 0$ 时退化为纯 Gauss–Newton。

</details>

---

<a name="card-m10"></a>

### 急救卡 M-10：复高斯分布、对数几率与克拉美–罗下界（CRLB）

**1. 几何直觉**
复随机向量除协方差 $\mathbf R_{zz}$ 外还需检查伪协方差 $\mathbf C_{zz} = \mathbb{E}[(\vec z - \vec\mu)(\vec z - \vec\mu)^\top]$：只有复平面散点云呈不扁不斜的正圆（$\mathbf C_{zz} = \mathbf 0$，恰当复高斯）时，密度才消去实高斯的 $\frac{1}{2}$ 系数；偶数点实信号 DFT 的直流与奈奎斯特端点因纯实数而不满足圆对称。CRLB 本质上是对无偏估计误差与似然斜率套用 Cauchy–Schwarz 不等式，给出任何无偏估计量都无法突破的理论方差下限。

**2. 单义核心式**

$$\begin{aligned}
\ln\frac{P(H_1\mid E)}{P(H_0\mid E)} &= \ln\frac{P(H_1)}{P(H_0)} + \ln\frac{P(E\mid H_1)}{P(E\mid H_0)},\qquad \sigma(\ell) = \frac{1}{1+e^{-\ell}},\\
p(\vec z) &= \frac{1}{\pi^M\det(\mathbf R_{zz})}\exp\!\Bigl(-(\vec z-\vec\mu)^H\mathbf R_{zz}^{-1}(\vec z-\vec\mu)\Bigr)\qquad(\mathbf C_{zz} = \mathbf 0),\\
\operatorname{Cov}(\hat{\vec\theta}) &\succeq \mathbf I^{-1}(\vec\theta),\qquad
[\mathbf I(\vec\theta)]_{ij}^{\mathrm{SB}} = L\operatorname{tr}\!\bigl(\mathbf C^{-1}\partial_i\mathbf C\,\mathbf C^{-1}\partial_j\mathbf C\bigr) + 2L\operatorname{Re}\!\bigl\{(\partial_i\vec\mu)^H\mathbf C^{-1}(\partial_j\vec\mu)\bigr\},\\
\operatorname{Var}(\hat\tau) &\ge \frac{1}{L\omega^2\mathrm{SNR}}\qquad\text{(双麦窄带未知初相 TDOA 下界)}.
\end{aligned}\tag{M-10}$$

**3. $2\times 2$ 极简口算**

双麦窄带 TDOA 联合 FIM 的未知参数为 $(\tau, \varphi)$，信噪比记为 $\mathrm{SNR} = \lvert A\rvert^2/\sigma_v^2$：

$$\mathbf I(\tau, \varphi) = 2L\,\mathrm{SNR}\begin{bmatrix}\omega^2 & -\omega\\ -\omega & 2\end{bmatrix},\qquad
\det\mathbf I = (2L\,\mathrm{SNR})^2(2\omega^2 - \omega^2) = (2L\,\mathrm{SNR})^2\omega^2.$$

套用 $2\times 2$ 求逆得左上角 $[\mathbf I^{-1}]_{\tau\tau} = \frac{2}{(2L\,\mathrm{SNR})\omega^2} = \frac{1}{L\omega^2\mathrm{SNR}}$。对比已知初相的 $1/(2L\omega^2\mathrm{SNR})$，未知初相恰好让双麦每帧信息减半。

![图 123：期望对数似然的局部曲率与二维参数舒尔补](../figures/fig123_fisher_curvature_schur_crlb.png)

*图 123：以期望对数似然峰顶的局部曲率刻画费雪信息量，并借助二维时延—初相联合椭球与舒尔补说明未知滋扰参数为何抬高方差下界。*

<details>
<summary>展开完整证明：Proper 复高斯密度推导、DFT 端点非圆性与 Slepian–Bangs CRLB</summary>

1. **Proper 复高斯消去 $1/2$**：标量零均值 $z = u + \mathrm{j}v$ 若 $C_{zz} = (\sigma_u^2 - \sigma_v^2) + \mathrm{j}2\mathbb{E}[uv] = 0$，则 $\sigma_u^2 = \sigma_v^2 = \sigma^2/2$ 且 $u, v$ 不相关；代入二维实高斯得 $\frac{1}{2\pi(\sigma^2/2)}\exp(-\frac{u^2+v^2}{2(\sigma^2/2)}) = \frac{1}{\pi\sigma^2}\exp(-\lvert z\rvert^2/\sigma^2)$。对一般 $M$ 维，作酉旋转 $\tilde{\vec z} = \mathbf U^H(\vec z - \vec\mu)$（$2M$ 维实雅可比绝对值为 $1$），变换后协方差为 $\boldsymbol{\Lambda}$、伪协方差 $\mathbf U^H\mathbf C_{zz}\mathbf U^* = \mathbf 0$，各分量独立连乘从而导出式(M-10)第二行。

2. **实白噪声偶数点 DFT 端点例外**：酉 DFT 伪方差 $C_{XX}[k] = \frac{\sigma^2}{N}\sum_{n=0}^{N-1}e^{-\mathrm{j}\frac{4\pi}{N}kn}$；仅在 $1 \le k < N/2$ 时由单位根正交和归零，在 $k = 0$ 与 $k = N/2$ 处恒为 $\sigma^2 \neq 0$（纯实高斯，对数似然须乘回 $1/2$）。

3. **标量 CRLB 与白噪声 Slepian–Bangs**：对无偏条件 $\int \hat\theta p\,\mathrm{d}\vec x = \theta$ 与归一条件求导相减得 $\mathbb{E}[(\hat\theta - \theta)\partial_\theta\ln p] = 1$，由 Cauchy–Schwarz 得 $1 \le \operatorname{Var}(\hat\theta)\mathbb{E}[(\partial_\theta\ln p)^2] = \operatorname{Var}(\hat\theta)I(\theta)$。对白噪声残差 $\vec v_\ell = \vec x_\ell - \vec\mu \sim \mathcal{CN}(\vec 0, \sigma_v^2\mathbf I_M)$，得分 $s_i = \frac{2}{\sigma_v^2}\sum_\ell\operatorname{Re}\{(\partial_i\vec\mu)^H\vec v_\ell\}$；因伪协方差为零，不共轭交叉项归零，得 $\mathbb{E}[s_i s_j] = \frac{2L}{\sigma_v^2}\operatorname{Re}\{(\partial_i\vec\mu)^H(\partial_j\vec\mu)\}$。

</details>

---

<a name="card-m11"></a>

### 急救卡 M-11：GLS、Wiener–Hopf 与卡尔曼 Joseph 稳定化协方差更新

**1. 几何直觉**
广义最小二乘（GLS）先用噪声协方差 Cholesky 因子把各通道预白化，再做普通最小二乘，在强正相关噪声下甚至通过负权重相减抵消共模噪声。维纳滤波在空间上严格等价于“无失真 MVDR 波束串联单通道标量维纳后置增益”。卡尔曼滤波则是“精度相加”的高维推广：用先验预测与新观测的误差方差反比加权融合，而 Joseph 形式把后验协方差写成两项半正定合同之和，在定点或近似误差下永不丧失正定性。

**2. 单义核心式**

$$\begin{aligned}
\hat{\vec x}_{\mathrm{GLS}} &= (\mathbf A^H\mathbf C_{nn}^{-1}\mathbf A)^{-1}\mathbf A^H\mathbf C_{nn}^{-1}\vec b,\qquad
\vec w_{\mathrm{W}} = \mathbf R_{xx}^{-1}\vec r_{xs} = \left(\frac{\mathrm{SINR}_{\mathrm{MVDR}}}{1+\mathrm{SINR}_{\mathrm{MVDR}}}\right)\vec w_{\mathrm{MVDR}},\\
\hat{\vec s}_{t|t-1} &= \mathbf F\hat{\vec s}_{t-1|t-1},\qquad
\mathbf P_{t|t-1} = \mathbf F\mathbf P_{t-1|t-1}\mathbf F^\top + \mathbf Q,\\
\vec\nu_t &= \vec z_t - \mathbf H\hat{\vec s}_{t|t-1},\qquad
\mathbf S_t = \mathbf H\mathbf P_{t|t-1}\mathbf H^\top + \mathbf R,\qquad
\mathbf K_t = \mathbf P_{t|t-1}\mathbf H^\top\mathbf S_t^{-1},\\
\hat{\vec s}_{t|t} &= \hat{\vec s}_{t|t-1} + \mathbf K_t\vec\nu_t,\qquad
\mathbf P_{t|t} = (\mathbf I - \mathbf K_t\mathbf H)\mathbf P_{t|t-1}(\mathbf I - \mathbf K_t\mathbf H)^\top + \mathbf K_t\mathbf R\mathbf K_t^\top.
\end{aligned}\tag{M-11}$$

**3. $2\times 2$ 极简口算**

相关噪声 GLS：$\mathbf A = [1, 1]^\top, \mathbf C_{nn} = \begin{bmatrix}1 & 1.2\\ 1.2 & 2\end{bmatrix}$（$\det = 0.56$），口算 $\mathbf C_{nn}^{-1}\mathbf A = \frac{1}{0.56}[0.8, -0.2]^\top$，归一化得最优权重 $\vec g_{\mathrm{GLS}} = [+\frac{4}{3}, -\frac{1}{3}]^\top$，方差降至 $14/15 \approx 0.933 < 1$。

1D 标量卡尔曼：先验方差 $P^- = 5$、观测方差 $R = 3$，增益 $K = \frac{5}{5+3} = 0.625$，Joseph 后验方差 $P^+ = (0.375)^2\cdot 5 + (0.625)^2\cdot 3 = 1.875$，与精度相加 $\frac{1}{5}+\frac{1}{3} = \frac{8}{15} = \frac{1}{1.875}$ 一致。

![图 87：Wirtinger 投影梯度下降、复高斯圆对称性与卡尔曼 Joseph 协方差递推](../figures/fig87_wirtinger_probability_bayesian.png)

*图 87：综合对比约束梯度收敛、恰当与非恰当复高斯散点形状、实信号 DFT 端点非圆性，以及卡尔曼滤波 Joseph 形式的协方差正定保持特性。*

<details>
<summary>展开完整证明：Gauss–Markov BLUE、MWF=MVDR 串联等价性与纯配方推卡尔曼增益</summary>

1. **Gauss–Markov 定理**：令 $\mathbf G_{\mathrm{GLS}} = (\mathbf A^H\mathbf C_{nn}^{-1}\mathbf A)^{-1}\mathbf A^H\mathbf C_{nn}^{-1}$，任意线性无偏估计 $\tilde{\vec x} = (\mathbf G_{\mathrm{GLS}} + \mathbf D)\vec b$ 须满足 $\mathbf D\mathbf A = \mathbf 0$。交叉项 $\mathbf G_{\mathrm{GLS}}\mathbf C_{nn}\mathbf D^H = (\mathbf A^H\mathbf C_{nn}^{-1}\mathbf A)^{-1}(\mathbf D\mathbf A)^H = \mathbf 0$，故 $\operatorname{Cov}(\tilde{\vec x}) = \operatorname{Cov}(\hat{\vec x}_{\mathrm{GLS}}) + \mathbf D\mathbf C_{nn}\mathbf D^H \succeq \operatorname{Cov}(\hat{\vec x}_{\mathrm{GLS}})$。

2. **维纳滤波拆解为 MVDR 串联单通道增益**：对 $\mathbf R_{xx} = \mathbf R_{nn} + \phi_s\vec a\vec a^H$ 与 $\beta = \vec a^H\mathbf R_{nn}^{-1}\vec a$，套用秩一 Woodbury（式(M-4)）得 $\mathbf R_{xx}^{-1}\vec a = \frac{\mathbf R_{nn}^{-1}\vec a}{1 + \phi_s\beta}$。两边乘 $\phi_s$ 并整理出 $\vec w_{\mathrm{MVDR}} = \mathbf R_{nn}^{-1}\vec a / \beta$ 与 $\mathrm{SINR}_{\mathrm{MVDR}} = \phi_s\beta$，即证式(M-11)第一行右式。

3. **纯配方法推出最优卡尔曼增益（零矩阵微积分）**：对任意增益 $\mathbf K$，后验误差 $\tilde{\vec s}_{t|t} = (\mathbf I - \mathbf K\mathbf H)\tilde{\vec s}_{t|t-1} - \mathbf K\vec v_t$ 外积取期望导出 Joseph 公式 $\mathbf P_{t|t}(\mathbf K) = (\mathbf I - \mathbf K\mathbf H)\mathbf P_{t|t-1}(\mathbf I - \mathbf K\mathbf H)^\top + \mathbf K\mathbf R\mathbf K^\top$。展开归并 $\mathbf S_t = \mathbf H\mathbf P_{t|t-1}\mathbf H^\top + \mathbf R$，令 $\mathbf K_t = \mathbf P_{t|t-1}\mathbf H^\top\mathbf S_t^{-1}$ 并加减 $\mathbf K_t\mathbf S_t\mathbf K_t^\top$ 配成完全平方：

$$\mathbf P_{t|t}(\mathbf K) = \bigl(\mathbf P_{t|t-1} - \mathbf K_t\mathbf S_t\mathbf K_t^\top\bigr) + (\mathbf K - \mathbf K_t)\mathbf S_t(\mathbf K - \mathbf K_t)^\top.$$

因 $\mathbf S_t \succ \mathbf 0$，二次项在 $\mathbf K = \mathbf K_t$ 处唯一归零，同时最小化每个分量的后验方差。复值频域卡尔曼（PBFDKF）只需将全部实转置 $^\top$ 替换为 $^H$。

</details>

---

<a name="card-m12"></a>

### 急救卡 M-12：三维弥散场 $\operatorname{sinc}$ 与球面传播

**1. 几何直觉**
三维各向同性弥散声场是单位球面全立体角均匀独立入射平面波的叠加。两支相距 $d$ 的麦克风在低频长波下几乎同相（相干接近 $+1$），随频率升高到半波长 $d = \lambda/2$ 时，球面正反两半球入射波的相位差恰好整体抵消，空间相干首次过零。

**2. 单义核心式**

$$\gamma_{\mathrm{3D}}(f) = \frac{\sin(\kappa d)}{\kappa d} = \operatorname{sinc}\!\left(\frac{2fd}{c}\right)\qquad\left(\kappa = \frac{2\pi f}{c},\ \operatorname{sinc}(u) \triangleq \frac{\sin(\pi u)}{\pi u}\right).\tag{M-12}$$

**3. $2\times 2$ 极简口算**

取麦距 $d = 4\ \mathrm{cm}$、声速 $c = 343\ \mathrm{m/s}$：$f = 500\ \mathrm{Hz}$ 时 $u = 2fd/c \approx 0.1166$，$\gamma_{\mathrm{3D}} \approx +0.978$（高度相关，普通 DSB 难压制）；$f = 2000\ \mathrm{Hz}$ 时 $u \approx 0.4665$，$\gamma_{\mathrm{3D}} \approx +0.678$。

在半波长频点 $f = 4287.5\ \mathrm{Hz}$ 时 $u = 1.000$，$\gamma_{\mathrm{3D}} = 0$。对应双麦 $2\times 2$ 弥散相干阵为 $\boldsymbol{\Gamma}(f) = \begin{bmatrix}1 & \gamma_{\mathrm{3D}}(f)\\ \gamma_{\mathrm{3D}}(f) & 1\end{bmatrix}$。

<details>
<summary>展开完整证明：球面立体角积分换元与 2D 圆柱场零点差异</summary>

将球坐标北极 $+z$ 轴沿两麦连线摆放，来自余纬角 $\vartheta$ 的平面波相对相位为 $e^{\mathrm{j}\kappa d\cos\vartheta}$。各方向平面波彼此统计独立，跨方向期望归零，球面均值为：

$$\gamma_{\mathrm{3D}}(f) = \frac{1}{4\pi}\int_0^{2\pi}\mathrm{d}\alpha\int_0^\pi e^{\mathrm{j}\kappa d\cos\vartheta}\sin\vartheta\,\mathrm{d}\vartheta = \frac{1}{2}\int_{-1}^{1} e^{\mathrm{j}\kappa d x}\,\mathrm{d}x = \frac{e^{\mathrm{j}\kappa d} - e^{-\mathrm{j}\kappa d}}{2\mathrm{j}\kappa d} = \frac{\sin(\kappa d)}{\kappa d}.$$

代码实现须注意 `np.sinc(u)` 已自带 $\pi$，直接传入 `2*f*d/c` 而不可写成 `kappa*d`。若噪声仅限水平二维圆周，积分退化为柱贝塞尔函数 $J_0(\kappa d_\parallel)$（见[急救卡 M-16](#card-m16)），首零点提前至 $\kappa d_\parallel \approx 2.4048$（$d_\parallel \approx 0.383\lambda$）。

</details>

---

## 四、空间旋转、Z 域多速率、凸优化、统计推断与球谐急救卡

<a name="card-m13"></a>

### 急救卡 M-13：四套三维坐标系、$\mathrm{SO}(3)$ 旋转与单位四元数 SLERP

**1. 几何直觉**
跨阅平面阵、球谐波束与 AmbiX/SOFA 库时，方位角零点与正旋向各不相同，必须用同一笛卡尔基底精确桥接。三维刚体旋转构成特殊正交群 $\mathrm{SO}(3)$（转置即逆、乘法不可交换）；欧拉角在俯仰 $\beta = \pm 90^\circ$ 时会发生两轴重合的**万向节死锁**，改用四维单位球面上的**单位四元数**与沿大圆弧恒速行进的 **SLERP** 插值可彻底消除死锁。

**2. 单义核心式**

$$\begin{aligned}
\alpha &= 90^\circ - \theta_{\mathrm{book}},\quad \vartheta = 90^\circ - \phi_{\mathrm{el}},\quad \phi_{\mathrm{SOFA}} = -\theta_{\mathrm{book}},\quad \vec p_{\mathrm{AmbiX}} = [y, -x, z]^\top,\\
\mathbf q &= \begin{bmatrix}\cos(\phi/2)\\ \sin(\phi/2)\vec k\end{bmatrix},\qquad
\mathbf R(\mathbf q) = \bigl(q_w^2 - \|\vec q_v\|_2^2\bigr)\mathbf I_3 + 2\vec q_v\vec q_v^\top + 2q_w[\vec q_v]_\times \in \mathrm{SO}(3),\\
\operatorname{SLERP}(\mathbf q_0, \mathbf q_1; t) &= \frac{\sin\bigl((1-t)\Omega\bigr)}{\sin\Omega}\mathbf q_0 + \frac{\sin(t\Omega)}{\sin\Omega}\mathbf q_1\qquad(\cos\Omega = \mathbf q_0^\top\mathbf q_1 \ge 0).
\end{aligned}\tag{M-13}$$

**3. $2\times 2$ / 极简口算**

绕 $+z$ 转 $90^\circ$ 对应 $\mathbf q_1 = [\frac{\sqrt{2}}{2}, 0, 0, \frac{\sqrt{2}}{2}]^\top$，代入式(M-13)还原 $\mathbf R_z(90^\circ)$，其左上 $2\times 2$ 子块为 $\begin{bmatrix}0 & -1\\ 1 & 0\end{bmatrix}$。

从单位姿态 $\mathbf q_0 = [1, 0, 0, 0]^\top$ 向 $\mathbf q_1$ 取中点 $t = 0.5$：$\cos\Omega = \frac{\sqrt{2}}{2} \Rightarrow \Omega = 45^\circ$，权重 $\frac{\sin 22.5^\circ}{\sin 45^\circ} \approx 0.5412$。

代回得 $\operatorname{SLERP} = [\cos 22.5^\circ, 0, 0, \sin 22.5^\circ]^\top$，精确对应转 $45^\circ$。若 $\mathbf q_0^\top\mathbf q_1 < 0$ 须先翻转 $\mathbf q_1 \leftarrow -\mathbf q_1$ 以走最短弧。

![图 88：三维球面坐标系与刚体姿态预览](../figures/fig88_spherical_coords_so3.png)

*图 88：并列展示本书平面阵方位—俯仰球面参考系与三维刚体旋转姿态，帮助核对坐标轴方向与被动逆旋转关系。*

<details>
<summary>展开完整证明：万向节死锁、四元数三明治夹乘导出 Rodrigues 公式与 SLERP 推导</summary>

1. **基元旋转与万向节死锁**：在 $\mathbf R_z(\alpha)\mathbf R_y(\beta)\mathbf R_x(\gamma)$ 中代入 $\beta = 90^\circ$，乘积化为仅依赖差角 $(\alpha - \gamma)$ 的矩阵，偏航与横滚两轴重合，丢失一个自由度。且主动旋转与被动坐标变换互为转置：头戴阵列转了 $\mathbf R_{\mathrm{head}}$ 时，静止世界声源在头部局部系下的坐标为 $\mathbf R_{\mathrm{head}}^\top\vec v_{\mathrm{world}}$。

2. **三明治夹乘与 Rodrigues 公式**：记纯虚四元数 $\mathbf v = [0, \vec v^\top]^\top$ 与共轭 $\mathbf q^* = [q_w, -\vec q_v^\top]^\top$。两步展开 Hamilton 乘积 $\mathbf v' = \mathbf q \circ_{\mathrm H} \mathbf v \circ_{\mathrm H} \mathbf q^*$ 并结合 BAC-CAB 恒等式 $\vec q_v\times(\vec q_v\times\vec v) = (\vec q_v^\top\vec v)\vec q_v - \|\vec q_v\|_2^2\vec v$，标量实部精确归零，虚部化为 $\vec v' = (q_w^2 - \|\vec q_v\|_2^2)\vec v + 2(\vec q_v^\top\vec v)\vec q_v + 2q_w(\vec q_v\times\vec v) = \mathbf R(\mathbf q)\vec v$。代入半角即化为 Rodrigues 公式 $\vec v' = (\cos\phi)\vec v + (1-\cos\phi)(\vec k^\top\vec v)\vec k + (\sin\phi)(\vec k\times\vec v)$，且 $(-\mathbf q)$ 给出同一旋转（双重覆盖）。

3. **SLERP 推导**：在 $\mathbf q_0, \mathbf q_1$ 张成的二维平面内构造正交单位基 $\mathbf u_\perp = \frac{\mathbf q_1 - (\cos\Omega)\mathbf q_0}{\sin\Omega}$，匀速旋转 $t\Omega$ 得 $\cos(t\Omega)\mathbf q_0 + \sin(t\Omega)\mathbf u_\perp$，由正弦差角公式合并导出式(M-13)末行。

</details>

---

<a name="card-m14"></a>

### 急救卡 M-14：Z 域稳定、Bézout 互素逆、分数时延与多相 Noble 恒等式

**1. 几何直觉**
单通道房间响应常含单位圆外零点，直接因果求逆会因圆外极点发散爆炸；多通道 **Bézout 互素恒等式**指出，只要多支麦克风的房间多项式没有公共零点，就能用有限长 FIR 逆滤波器组合精确消除混响（MINT）。在子带 AEC 与 PDM 抽取中，**多相分解配合 Noble 恒等式**能把滤波搬到低采样率支路，无损节省 $D$ 倍算力。

**2. 单义核心式**

$$\begin{aligned}
\sum_{m=1}^{M} H_m(z)\,G_m(z) &= 1\quad\text{(Bézout 互素逆)},\\
h_{\mathrm{ideal}}[n] &= \operatorname{sinc}(n - \tau),\qquad
\bigl\lvert H_{\mathrm{lin}}(e^{\mathrm{j}\Omega_{\mathrm d}})\bigr\rvert = \sqrt{1 - 4\alpha(1-\alpha)\sin^2(\Omega_{\mathrm d}/2)},\\
H(z) &= \sum_{p=0}^{D-1} z^{-p}E_p(z^D),\qquad
E(z^D)\to(\downarrow D) \equiv (\downarrow D)\to E(z).
\end{aligned}\tag{M-14}$$

**3. $2\times 2$ 极简口算**

双麦非最小相位通道 $H_1(z) = 1 - 2z^{-1}$（零点 $+2$）与 $H_2(z) = 1 - 3z^{-1}$（零点 $+3$）：对比系数解 $g_1 + g_2 = 1, 2g_1 + 3g_2 = 0$ 得 $G_1 = 3, G_2 = -2$，精确消去混响。

若 $H_2$ 改为近共零点 $1 - 2.01z^{-1}$，解飙升至 $G_1 = 201, G_2 = -200$，底噪放大 $+49.05\ \mathrm{dB}$。两点线性插值在 $\alpha = 0.5$ 时 $\lvert H_{\mathrm{lin}}\rvert = \lvert\cos(\Omega_{\mathrm d}/2)\rvert$，在 $f_s/4$ 处即滚降 $-3\ \mathrm{dB}$。

![图 130：STFT 滑窗重叠相加（COLA）与窗函数主瓣—旁瓣权衡](../figures/fig130_stft_window_tradeoff.png)

*图 130：展示短时傅里叶滑窗恒定重叠相加（COLA）的时域完全重构条件，并对比常用窗函数在主瓣频率分辨率与旁瓣泄漏抑制间的折中。*

<details>
<summary>展开完整证明：因果 IIR 单位圆稳定判据、线性插值幅度滚降与 Noble 恒等式</summary>

1. **BIBO 稳定与非最小相位**：单极点因果滤波器 $H(z) = \frac{1}{1 - p z^{-1}}$ 的脉冲响应 $h[n] = p^n u[n]$ 绝对可和当且仅当 $\lvert p\rvert < 1$（全部极点严格位于单位圆内）。若 FIR 零点在圆外（如 $z_0 = 2$），单通道因果逆 $1/(1 - 2z^{-1})$ 的脉冲响应按 $2^n$ 爆炸；多通道互素时 Sylvester 卷积块包含目标单位脉冲，可由有限长因果 FIR 组合精确恢复（参见 Miyoshi & Kaneda 1988）。

2. **两点线性插值滚降推导**：$H_{\mathrm{lin}}(e^{\mathrm{j}\Omega_{\mathrm d}}) = (1-\alpha) + \alpha e^{-\mathrm{j}\Omega_{\mathrm d}}$，乘共轭展开得 $(1-\alpha)^2 + \alpha^2 + 2\alpha(1-\alpha)\cos\Omega_{\mathrm d} = 1 - 2\alpha(1-\alpha)(1 - \cos\Omega_{\mathrm d}) = 1 - 4\alpha(1-\alpha)\sin^2(\Omega_{\mathrm d}/2)$。宽带工程应改用加窗截断 $\operatorname{sinc}$ 或 Farrow 分数时延滤波器。

3. **Noble 抽取恒等式**：滤波器 $E(z^D)$ 仅在 $nD$ 位置非零，先滤波再取 $kD$ 时刻输出为 $\sum_n e[n]x[(k-n)D]$，与先抽取 $x_\downarrow[k] = x[kD]$ 再经 $e[n]$ 卷积完全相同；上采样插值同理。注意多相拆解不改变总传递函数，原阻带抑制不足仍会导致抽取混叠。

</details>

---

<a name="card-m15"></a>

### 急救卡 M-15：凸优化（KKT / SOCP / SDP LMI）、MagLS 交替投影与 MM / IRLS

**1. 几何直觉**
凸优化保证任何局部极小必为全局极小：不等式约束（NNLS）的最优点要么落在内部（梯度为零），要么被挡在边界（沿可行方向梯度非负）；最坏导向失配约束写成二阶锥（SOCP），而二次功率约束借舒尔补可写成线性矩阵不等式（SDP LMI）。对非光滑或复杂目标，主化—最小化（MM）在当前点上方扣上一只贴合的二次代理碗，跳到碗底即可确保目标单调不增。

**2. 单义核心式**

$$\begin{aligned}
\vec q^\star &\ge \vec 0,\qquad \vec g(\vec q^\star) = \mathbf P^\top(\mathbf P\vec q^\star - \vec b) \ge \vec 0,\qquad q_i^\star g_i(\vec q^\star) = 0,\\
\vec x^H\mathbf A\vec x &\le t\ (\mathbf A \succ \mathbf 0)\;\Longleftrightarrow\;\begin{bmatrix}\mathbf A^{-1} & \vec x\\ \vec x^H & t\end{bmatrix} \succeq \mathbf 0,\qquad
\operatorname{prox}_{\tau\lvert\cdot\rvert}(z) = \frac{z}{\lvert z\rvert}\max(\lvert z\rvert - \tau, 0),\\
d_k^{(t)} &= m_k\frac{(\mathbf A\vec c^{(t)})_k}{\lvert(\mathbf A\vec c^{(t)})_k\rvert},\quad \vec c^{(t+1)} = \mathbf A^+\vec d^{(t)}\quad(\text{MagLS}),\\
\vec x^{(t+1)} &= \Bigl(\mathbf A^H\mathbf A + \lambda\operatorname{diag}\!\bigl(\vec w^{(t)}\bigr)\Bigr)^{-1}\mathbf A^H\vec y,\qquad w_i^{(t)} = \frac{1}{\sqrt{\lvert x_i^{(t)}\rvert^2 + \delta^2}}\quad(\text{IRLS}).
\end{aligned}\tag{M-15}$$

**3. $2\times 2$ 极简口算**

SDP 舒尔补边界检验：取 $\mathbf A = \operatorname{diag}(2, 4), \vec x = [1, 1]^\top$，精确二次型 $\vec x^H\mathbf A\vec x = 6$。构造 $3\times 3$ LMI 阵 $\begin{bmatrix}0.5 & 0 & 1\\ 0 & 0.25 & 1\\ 1 & 1 & t\end{bmatrix} \succeq \mathbf 0$，在 $t = 6$ 时最小特征值恰为 $0$，$t = 7$ 时 $+0.0408 > 0$，$t = 5$ 时 $-0.0567 < 0$。

1D IRLS 单步下降：$J(x) = \frac{1}{2}(x-2)^2 + \sqrt{x^2+1}$ 从 $x^{(0)} = 0$（$J=3.0$）出发，解 $(1+1)x^{(1)} = 2$ 得 $x^{(1)} = 1$，核验 $J(1) \approx 1.9142 \le Q(1\mid 0) = 2.0 \le J(0) = 3.0$。

<details>
<summary>展开完整证明：NNLS KKT 充分性、MagLS 单调性、SDP 舒尔补与 IRLS 平方根切线上界</summary>

1. **NNLS KKT 充分性**：对任意可行点 $\vec q = \vec q^\star + \Delta\vec q \ge \vec 0$，二次展开得 $f(\vec q) = f(\vec q^\star) + \vec g(\vec q^\star)^\top(\vec q - \vec q^\star) + \frac{1}{2}\|\mathbf P\Delta\vec q\|_2^2 \ge f(\vec q^\star) + \vec g(\vec q^\star)^\top\vec q - \vec g(\vec q^\star)^\top\vec q^\star \ge f(\vec q^\star)$（由互补松弛 $\vec g^\top\vec q^\star = 0$ 与非负性）。投影 Gauss–Seidel 对对称半正定 $\mathbf A$ 逐坐标截断更新单调降低目标并收敛至 KKT 点（支撑 DAMAS 声学成像）。

2. **MagLS 交替投影单调性**：目标幅度集合 $\mathcal C_2 = \{\vec d : \lvert d_k\rvert = m_k\}$ 上距 $z_k = r_k e^{\mathrm{j}\alpha_k}$ 最近的点必对齐相位 $\beta_k = \alpha_k$，从而令 $\cos(\alpha_k-\beta_k)=1$ 并最小化距离平方 $r_k^2 + m_k^2 - 2r_k m_k\cos(\alpha_k-\beta_k)$。交替做相位对齐与 $\mathbf A^+$ 线性拟合确保幅度误差单调不增（因 $\mathcal C_2$ 非凸，可能收敛到局部解）。

3. **SDP 舒尔补 LMI**：利用分块 LDU 合同分解 $\begin{bmatrix}\mathbf A^{-1} & \vec x\\ \vec x^H & t\end{bmatrix} = \begin{bmatrix}\mathbf I & \mathbf 0\\ \vec x^H\mathbf A & 1\end{bmatrix}\begin{bmatrix}\mathbf A^{-1} & \mathbf 0\\ \mathbf 0 & t - \vec x^H\mathbf A\vec x\end{bmatrix}\begin{bmatrix}\mathbf I & \mathbf A\vec x\\ \mathbf 0 & 1\end{bmatrix}$；因 $\mathbf A^{-1} \succ \mathbf 0$，合同变换保半正定性，故左端半正定当且仅当右下标量 $t - \vec x^H\mathbf A\vec x \ge 0$。

4. **MM / IRLS 平方根切线上界**：对 $u, u^{(t)} > 0$，完全平方恒等式 $\sqrt{u^{(t)}} + \frac{u - u^{(t)}}{2\sqrt{u^{(t)}}} - \sqrt{u} = \frac{(\sqrt{u}-\sqrt{u^{(t)}})^2}{2\sqrt{u^{(t)}}} \ge 0$ 给出严格相切二次上界。令 $u_i = \lvert x_i\rvert^2 + \delta^2$ 并对 $\vec x^*$ 求 Wirtinger 偏导置零，直接解出式(M-15)末行；单调链 $J(\vec x^{(t+1)}) \le Q(\vec x^{(t+1)}\mid\vec x^{(t)}) \le Q(\vec x^{(t)}\mid\vec x^{(t)}) = J(\vec x^{(t)})$ 保证每步不升。

</details>

---

<a name="card-m16"></a>

### 急救卡 M-16：柱贝塞尔 $J_0$ 2D 弥散、亥姆霍兹方程、刚性球去零陷与球谐函数

**1. 几何直觉**
噪声局限于水平面时，空间相干由三维 $\operatorname{sinc}$ 变为柱贝塞尔 $J_0(\kappa d_\parallel)$。在三维球面上，球谐函数 $Y_l^m$ 就是“球面傅里叶级数”。悬空开球阵在 $\kappa R = \pi$ 处会陷入球贝塞尔驻波零陷；换用实心刚性球后，硬表面强制法向振速为零，外行散射波与入射波叠加的分子恰好收束为非零朗斯基行列式，彻底消除了正实频率上的精确零点。

**2. 单义核心式**

$$\begin{aligned}
\gamma_{\mathrm{2D}}(f) &= J_0(\kappa d_\parallel),\qquad
e^{\mathrm{j}\kappa r\cos(\alpha-\alpha_s)} = \sum_{m=-\infty}^{\infty}\mathrm{j}^m J_m(\kappa r)e^{\mathrm{j}m(\alpha-\alpha_s)},\\
b_l^{\mathrm{rigid}}(\kappa R) &= \frac{4\pi\mathrm{j}^{l-1}}{(\kappa R)^2\,h_l^{(2)\prime}(\kappa R)},\qquad
\bigl\lvert b_l^{\mathrm{rigid}}(\kappa R)\bigr\rvert = \frac{4\pi}{(\kappa R)^2\,\bigl\lvert h_l^{(2)\prime}(\kappa R)\bigr\rvert} > 0\quad(e^{+\mathrm{j}\omega t}\text{ 约定}),\\
\sum_{m=-l}^{l} Y_l^m(\Omega_1)\bigl(Y_l^m(\Omega_2)\bigr)^* &= \frac{2l+1}{4\pi}P_l(\vec u_1^\top\vec u_2),\qquad
e^{\mathrm{j}\kappa\vec u_s^\top\vec r} = \sum_{l=0}^{\infty}\sum_{m=-l}^{l} 4\pi\mathrm{j}^l j_l(\kappa r)Y_l^m(\Omega_r)\bigl(Y_l^m(\Omega_s)\bigr)^*.
\end{aligned}\tag{M-16}$$

**3. 极简口算**
在开球零阶盲区频点 $\kappa R = \pi$ 处：$j_0(\pi) = \frac{\sin\pi}{\pi} = 0$（开球完全失明）；而在刚性球上，$j_0'(\pi) = -\frac{1}{\pi}, y_0'(\pi) = -\frac{1}{\pi^2}$，得 $\lvert h_0^{(2)\prime}(\pi)\rvert = \frac{1}{\pi}\sqrt{1 + 1/\pi^2}$，代入式(M-16)得 $\lvert b_0^{\mathrm{rigid}}(\pi)\rvert = \frac{4\pi}{\sqrt{\pi^2 + 1}} \approx 3.8116$，保持充沛灵敏度。

<details>
<summary>展开完整证明：球贝塞尔朗斯基恒等式、刚性球去零陷、球谐加法定理与 AmbiX 归一化</summary>

1. **朗斯基恒等式与刚性球去零陷**：球坐标亥姆霍兹方程 $(\nabla^2 + \kappa^2)p = 0$ 分离出径向方程 $(x^2 f')' + [x^2 - l(l+1)]f = 0$。将 $j_l, y_l$ 对应方程交叉相乘作差得 $\frac{\mathrm d}{\mathrm d x}\bigl(x^2 W\{j_l, y_l\}(x)\bigr) = 0$，由大宗量渐近式确定常数 $1$，故 $W\{j_l, y_l\}(x) = j_l y_l' - j_l' y_l = 1/x^2$。在 $e^{+\mathrm{j}\omega t}$ 约定下，外行散射波取第二类球汉克尔函数 $h_l^{(2)} = j_l - \mathrm{j}y_l$；刚性球边界条件 $R_l'(\kappa R) = 0$ 解出 $c_l = -j_l'/h_l^{(2)\prime}$，代入总场通分后分子收束为 $-\mathrm{j}W\{j_l, y_l\}(\kappa R) = -\mathrm{j}/(\kappa R)^2$，导出式(M-16)第二行。因若 $j_l'(x_0) = y_l'(x_0) = 0$ 会与 $W = 1/x_0^2 > 0$ 矛盾，故分母在正实轴严格非零。

2. **球谐加法定理与 AmbiX 口径**：$l = 1$ 时 $Y_1^0 = \sqrt{\frac{3}{4\pi}}\cos\vartheta, Y_1^{\pm 1} = \mp\sqrt{\frac{3}{8\pi}}\sin\vartheta e^{\pm\mathrm{j}\alpha}$，三项共轭内积和恰好合并为 $\frac{3}{4\pi}\vec u_1^\top\vec u_2 = \frac{3}{4\pi}P_1(\vec u_1^\top\vec u_2)$，说明轴对称波束与坐标系旋转无关。AmbiX（ACN $= l^2 + l + m$）省略 Condon–Shortley 相位 $(-1)^m$ 且定义在听者局部系 $\vec u_{\mathrm{AmbiX}}$ 上；SN3D 与 N3D 差因子 $\sqrt{2l+1}$，后者与球面标准正交基差因子 $\sqrt{4\pi}$。

3. **Gauss–Legendre 求积精度**：以 $P_Q(x)$ 的 $Q$ 个根作节点，对任意 $\le 2Q - 1$ 次多项式作带余除法 $f = q P_Q + r$；由正交性 $\int_{-1}^1 q P_Q\,\mathrm{d}x = 0$ 且节点处 $P_Q(x_q) = 0$，余式 $r$ 次数 $\le Q - 1$ 被 $Q$ 点插值型求积精确积分，故 $Q = 5$ 节点即可零误差积分最高 $9$ 次多项式。

</details>

---

<a name="card-m17"></a>

### 急救卡 M-17：EM / ELBO、Itakura–Saito 散度、非高斯先验、PF/PHD 与匈牙利指派

**1. 几何直觉**
EM 算法是 MM 的上下对偶镜像：在隐变量对数似然下方扣上一只相切下界（ELBO），每步抬升下界保证似然单调不降。Itakura–Saito（IS）散度严格尺度不变且在低估处惩罚陡升，与零均值复高斯谱似然等价，能平等守护高频弱辅音。语音时频图呈重尾超高斯分布，从而打破高斯旋转模糊；而多说话人 PIT 与多目标数据关联需要全局最优的匈牙利指派，避免贪心抢占陷入次优陷阱。

**2. 单义核心式**

$$\begin{aligned}
\ln p(\vec x; \theta) &\ge \mathcal F(q, \theta) = \ln p(\vec x; \theta) - D_{\mathrm{KL}}\bigl(q(z)\,\|\,p(z\mid\vec x; \theta)\bigr),\\
D_{\mathrm{IS}}(v \| \hat v) &= \frac{v}{\hat v} - \ln\frac{v}{\hat v} - 1,\qquad
\mathbf H \leftarrow \mathbf H \odot \left(\frac{\mathbf W^\top(\hat{\mathbf V}^{\odot(-2)} \odot \mathbf V)}{\mathbf W^\top\hat{\mathbf V}^{\odot(-1)}}\right)^{\odot(1/2)},\\
\operatorname{wrap}_{180}(\Delta\theta) &= \bigl((\Delta\theta + 180^\circ)\bmod 360^\circ\bigr) - 180^\circ,\qquad
N_{\mathrm{eff}} = \frac{1}{\sum_{i=1}^{N_p}(w_t^{(i)})^2},\\
\min_{\pi\in\mathcal S_K}\sum_{i=1}^K C_{i,\pi(i)} &= \max_{u_i + v_j \le C_{ij}}\left(\sum_{i=1}^K u_i + \sum_{j=1}^K v_j\right).
\end{aligned}\tag{M-17}$$

**3. 极简口算**

IS-NMF 单步下降：$\mathbf V = [4, 1]^\top, \mathbf W = \begin{bmatrix}1 & 2\\ 2 & 1\end{bmatrix}, \mathbf H^{(0)} = [1, 1]^\top$，得 $\hat{\mathbf V}^{(0)} = [3, 3]^\top$（$D_{\mathrm{IS}}^{(0)} \approx 0.4776$）；分子 $\mathbf W^\top[4/9, 1/9]^\top = [2/3, 1]^\top$、分母 $[1, 1]^\top$，更新 $\mathbf H^{(1)} = [\sqrt{2/3}, 1]^\top$ 后散度降至 $0.4173$。

匈牙利指派反例：$\mathbf C = \begin{bmatrix}2 & 4 & 7\\ 3 & 9 & 8\\ 8 & 4 & 5\end{bmatrix}$，贪心先抢 $2, 4$ 被迫选 $8$ 得总代价 $14$；匈牙利对偶势 $\vec u = [4, 5, 4]^\top, \vec v = [-2, 0, 1]^\top$ 给出最优匹配 $(1\mapsto 2, 2\mapsto 1, 3\mapsto 3)$，总代价 $12$（对偶间隙为零）。

<details>
<summary>展开完整证明：IS-NMF 四步乘性更新、声学非高斯先验与匈牙利 $O(K^3)$ 终止性</summary>

1. **IS-NMF 辅助函数推导**：令 $\hat v_{ft}^{(r)} = \sum_k W_{fk}H_{kt}^{(r)}$ 与归一化权重 $\alpha_{fkt} = W_{fk}H_{kt}^{(r)}/\hat v_{ft}^{(r)}$。对凸项 $1/\hat v_{ft}$ 应用詹森不等式得 $\frac{1}{\hat v_{ft}} \le \sum_k \frac{W_{fk}(H_{kt}^{(r)})^2}{(\hat v_{ft}^{(r)})^2 H_{kt}}$；对凹项 $\ln\hat v_{ft}$ 应用一阶切线上界 $\ln\hat v_{ft} \le \sum_k \frac{W_{fk}}{\hat v_{ft}^{(r)}}H_{kt} + \text{const}$。合并后关于 $H_{kt}$ 解耦为 $c_1/H_{kt} + c_2 H_{kt}$，求导置零得 $H_{kt}^{(r+1)} = \sqrt{c_1/c_2}$，转写为矩阵形式即式(M-17)第二行（Févotte & Idier 2011）。

2. **非高斯先验与粒子/PHD**：球对称拉普拉斯 $p(\vec s) \propto \exp(-\|\vec s\|_2/\sigma)$ 跨频绑定同一声源消除排列歧义；单位超球面复角中心高斯（cACG）$p(\tilde{\vec z}; \mathbf B) \propto (\det\mathbf B)^{-1}(\tilde{\vec z}^H\mathbf B^{-1}\tilde{\vec z})^{-M}$ 剥离音量专攻空间指纹；离散马尔可夫链平稳分布满足 $\vec\pi_\infty^\top\mathbf P = \vec\pi_\infty^\top$；PHD 强度积分 $\int_A D_t(\vec x)\,\mathrm{d}\vec x = \mathbb{E}[\lvert X_t \cap A\rvert]$ 给出区域期望目标数。

3. **匈牙利强对偶与终止性**：对任意可行对偶势 $u_i + v_j \le C_{ij}$，总代价恒满足 $\sum_i C_{i,\pi(i)} = \sum_i u_i + \sum_j v_j + \sum_i \tilde C_{i,\pi(i)} \ge \sum_i u_i + \sum_j v_j$，全落零约化边即证全局最优。每轮在未覆盖子块取最小元 $\delta > 0$ 调势，维持非负且严格扩大零边可达集，至多 $K$ 轮增广必达满匹配，总复杂度 $O(K^3)$。

</details>

---

<a name="card-m18"></a>

### 急救卡 M-18：统计门控（$\chi^2$ / Wilson / Bonferroni）与分布式谱半径收敛

**1. 几何直觉**
验收与追踪不能只靠单次点估计：对卡尔曼新息做白化后的欧氏平方长度服从 $\chi^2_m$ 分布，可自动按不确定度画椭球剔除野点；零失误测试须用精确二项界而非退化为零的 Wald 区间；多指标联合验收须用 Bonferroni 压缩单项显著性水平。在分布式麦克风网络中，迭代更新矩阵的谱半径 $\rho(\mathbf M) < 1$ 是稳定收敛的充要门槛。

**2. 单义核心式**

$$\begin{aligned}
d_t^2 &= \vec\nu_t^\top\mathbf S_t^{-1}\vec\nu_t \sim \chi^2_m,\qquad
p_U(k=0) = 1 - \alpha^{1/n},\qquad
P\!\left(\bigcup_{i=1}^K E_i\right) \le \sum_{i=1}^K P(E_i),\\
p_{\mathrm{Wilson}} &= \frac{1}{1 + z^2/n}\left(\hat p + \frac{z^2}{2n} \pm z\sqrt{\frac{\hat p(1-\hat p)}{n} + \frac{z^2}{4n^2}}\right),\qquad
\rho(\mathbf M) \triangleq \max_i\lvert\lambda_i(\mathbf M)\rvert < 1.
\end{aligned}\tag{M-18}$$

**3. 极简口算**

零失误验收：欲以 $95\%$ 置信度保证失误率 $< 1\%$（$\alpha = 0.05$），$n = 298$ 时 $p_U = 1 - 0.05^{1/298} \approx 1.00024\%$ 仍超限，至少须全通过 $n = 299$ 次（$p_U \approx 0.99691\%$）。马氏门控 $95\%$ 门限：$m = 1$ 取 $3.84$，$m = 2$ 取 $5.99$，$m = 3$ 取 $7.81$。

分布迭代阻尼：若 $\mathbf M_{\mathrm J} = \mathbf I - \mathbf A$ 特征值为 $\{-1.2, 0.6, 0.6\}$（$\rho = 1.2 > 1$ 发散），改用半松弛 $\mathbf M_{\mathrm{damp}} = 0.5\mathbf I + 0.5\mathbf M_{\mathrm J}$ 后特征值收束为 $\{-0.1, 0.8, 0.8\}$（$\rho = 0.8 < 1$ 收敛）。

<details>
<summary>展开完整证明：$\chi^2$ 白化、Wilson 二次求根与分布式生成树无环性</summary>

1. **马氏距离与 $\chi^2_m$**：令 $\tilde{\vec\nu}_t = \mathbf S_t^{-1/2}\vec\nu_t \sim \mathcal N(\vec 0, \mathbf I_m)$，则 $d_t^2 = \|\tilde{\vec\nu}_t\|_2^2 = \sum_{i=1}^m \tilde\nu_{t,i}^2 \sim \chi^2_m$。即使模型完全正确，$95\%$ 门限仍会拒收约 $5\%$ 的正常观测。

2. **零失误界与 Wilson 区间**：$n$ 次独立测试全通过概率 $(1 - p)^n = \alpha$ 解得 $p_U = 1 - \alpha^{1/n}$。Wilson 区间保留未知方差 $p(1-p)/n$，由 $(\hat p - p)^2 = z^2 p(1-p)/n$ 整理为一元二次方程 $(1 + z^2/n)p^2 - (2\hat p + z^2/n)p + \hat p^2 = 0$，套用求根公式导出式(M-18)第二行。

3. **生成树与谱半径**：$U$ 节点连通图裁剪为含 $U-1$ 条边的生成树后，任意两节点间路径唯一，子树汇聚（TI-DANSE）可彻底避免环路正反馈。误差递推 $\vec e^{(t+1)} = \mathbf M\vec e^{(t)}$ 对一切初值趋零当且仅当 $\rho(\mathbf M) < 1$。

</details>

---

## 核心参考文献

- Wirtinger, W. (1927), *Zur formalen Theorie der Funktionen von mehr komplexen Veränderlichen*, *Mathematische Annalen* 97, 357–375; Brandwood, D. H. (1983), *A Complex Gradient Operator and Its Application in Adaptive Array Theory*, *IEE Proc. F* 130(1), 11–16.
- Horn, R. A. & Johnson, C. R. (2012), *Matrix Analysis* (2nd ed.), Cambridge University Press; Golub, G. H. & Van Loan, C. F. (2013), *Matrix Computations* (4th ed.), Johns Hopkins University Press.
- Schreier, P. J. & Scharf, L. L. (2010), *Statistical Signal Processing of Complex-Valued Data*, Cambridge University Press; Kay, S. M. (1993), *Fundamentals of Statistical Signal Processing: Estimation Theory*, Prentice Hall.
- Bucy, R. S. & Joseph, P. D. (1968), *Filtering for Stochastic Processes with Applications to Guidance*, Wiley; Miyoshi, M. & Kaneda, Y. (1988), *Inverse Filtering of Room Acoustics*, *IEEE TASSP* 36(2), 145–152.
- Févotte, C. & Idier, J. (2011), *Algorithms for Nonnegative Matrix Factorization with the $\beta$-Divergence*, *Neural Computation* 23(9), 2421–2456; Yu, Y., Wang, T. & Samworth, R. J. (2015), *A Useful Variant of the Davis–Kahan Theorem for Statisticians*, *Biometrika* 102(2), 315–323.
- Rafaely, B. (2019), *Fundamentals of Spherical Array Processing* (2nd ed.), Springer; Zotter, F. & Frank, M. (2019), *Ambisonics*, Springer.
