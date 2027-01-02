🌐 **简体中文** ｜ [English](../deep-dives_en/doa-bf-advanced.md)

> **Layer 2 进阶深度手册** ｜ [进阶深度手册总览](README.md) ｜ [统一数学急救工具箱](math-toolbox.md)

---

# 协同阵、宽带与稀疏 DOA、CRLB 及鲁棒波束形成进阶

本手册作为第 3 章（阵列几何）、第 4 章（声源定位）与第 5 章（波束形成）的进阶数学深度延伸，完整呈现五个专题的无跳步推导与数值边界：嵌套/互质差分协同阵、宽带子空间聚焦（CSSM / RSS / WAVES / TOPS）与直达筛选、稀疏与无网格定位（SBL / FRIDA / ANM）及神经 SELD 演进、窄带 ULA 与宽带 Knapp–Carter 克拉美–罗下界（CRLB），以及 Cox KKT 对角加载、最差情况范数球 SOCP / RCB 与频率不变波束（FIB）鲁棒优化。所需矩阵与凸优化引理可随时反查[统一数学急救工具箱](math-toolbox.md)。

---

## 一、稀疏阵列与嵌套/互质差分协同阵完整推导

<a name="sec-1-1"></a>

### 1.1 解析结构稀疏阵：两级嵌套阵与互质阵自由度

在半波长整数标尺 $d_0 = \lambda/2$ 上，平稳非相干源的空间协方差元素 $R_{ij} = \mathbb{E}[X_i X_j^*]$ 仅取决于有序麦对的位置差 $p_i - p_j$。将全部 $M^2$ 个有序位置差去重构成**差分协同阵**；若中心连续无空洞滞后覆盖 $[-L, L]$（共 $2L+1$ 格），经空间平滑可构造 $(L+1)\times(L+1)$ 半正定虚拟协方差，在非相干源假设下分辨多达 $L$ 个声源。

与需组合搜索的最小冗余阵（MRA，[Moffet, 1968](https://doi.org/10.1109/TAP.1968.1139138)）不同，两级嵌套阵（[Pal & Vaidyanathan, 2010](https://doi.org/10.1109/TSP.2010.2049264)）与互质阵（[Vaidyanathan & Pal, 2011](https://doi.org/10.1109/TSP.2010.2089682)）具备闭式解析构造。记嵌套阵内外子阵阵元数为 $N_1, N_2 \ge 1$，记互质阵步长为满足 $\gcd(M_1, M_2)=1, 1 < M_1 < M_2$ 的正整数：

$$\begin{aligned}
\text{两级嵌套阵：}\quad & S_1=\{0,\dots,N_1-1\},\quad S_2=\{m(N_1+1)-1\}_{m=1}^{N_2},\\
& M=N_1+N_2,\qquad L=N_2(N_1+1)-1,\\
\text{原型互质阵：}\quad & S_p=\{mM_2\}_{m=0}^{M_1-1}\cup\{nM_1\}_{n=0}^{M_2-1},\quad M=M_1+M_2-1,\quad L_p=M_1+M_2-1,\\
\text{扩展互质阵：}\quad & S_e=\{mM_2\}_{m=0}^{2M_1-1}\cup\{nM_1\}_{n=0}^{M_2-1},\quad M_e=2M_1+M_2-1,\quad L_e=M_1M_2+M_1-1.
\end{aligned}\tag{B-1}$$

**为何两级嵌套阵能用 $O(M)$ 颗麦铺出 $O(M^2)$ 连续滞后？** 外层粗刻度 $m(N_1+1)-1 \in S_2$ 减去内层细刻度 $r \in S_1$ 得 $(m-1)(N_1+1) + (N_1 - r)$，扫满每段宽度 $N_1+1$ 内的全部非零余数 $\{1, \dots, N_1\}$；外层两两做差填满全部 $N_1+1$ 的整数倍。偶数 $M$ 取 $N_1 = N_2 = M/2$ 时达最大 $L = M^2/4 + M/2 - 1 = \mathcal{O}(M^2)$（如 $M=6$ 嵌套阵 $\{0,1,2,3,7,11\}$ 给出 $L=11$，虚拟阵 $12\times 12$）。

**互质阵为何存在首孔洞 $\pm(M_1+M_2)$？** 由裴蜀恒等式，$\gcd(M_1, M_2)=1$ 保证无界整系数差 $nM_1 - mM_2$ 可表出全部整数；但在原型阵有界范围 $0 \le m < M_1, 0 \le n < M_2$ 内，凑出 $M_1 + M_2$ 须满足 $(n-1)M_1 = (m+1)M_2$，因互质迫使 $m = M_1 - 1, n = M_2 + 1$ 恰好越界。例如 $(3,4)$ 原型阵 $\{0,3,4,6,8,9\}$ 连续段止于 $[-6, 6]$、在 $\pm 7$ 出现空洞；将首子阵扩倍至 $2M_1$ 只阵元后，$16 - 9 = 7$ 填平缺口，连续段贯通至 $[-14, 14]$。

<a name="sec-1-2"></a>

### 1.2 Khatri–Rao 虚拟孔径观测方程与 3 麦变 4 麦完整手算

固定频点下，$K$ 个互不相关远场源（功率 $P_k > 0$）加同方差白噪 $\sigma_v^2$ 满足物理协方差 $\mathbf R_{xx} = \mathbf A\operatorname{diag}(\vec p)\mathbf A^H + \sigma_v^2\mathbf I_M$。按列拉直调用 [数学急救卡 M-07](math-toolbox.md#card-m07) 导出 Khatri–Rao 虚拟观测方程与同滞后平均估计：

$$\operatorname{vec}(\mathbf R_{xx}) = (\mathbf A^* \diamond \mathbf A)\vec p + \sigma_v^2\operatorname{vec}(\mathbf I_M),\qquad
\hat r[\ell] = \frac{1}{N_\ell}\sum_{(i,j):\,p_i - p_j = \ell}\hat R_{ij}.\tag{B-2}$$

**锚点手算（$M=3$ 稀疏阵 $\{0, 1, 3\}$ 构造 $4\times 4$ 虚拟阵并突破 $K=3 > M-1=2$）**：
设两个单位功率不相关源位于 $\theta_1=0^\circ$（$\vec a_1=[1,1,1]^\top$）与 $\theta_2=+30^\circ$（$\vec a_2=[1,\mathrm{j},-\mathrm{j}]^\top$），白噪 $\sigma_v^2=0.1$。物理 $3\times 3$ 协方差为：

$$\mathbf R_{xx} = \begin{bmatrix}2.1 & 1-\mathrm{j} & 1+\mathrm{j}\\ 1+\mathrm{j} & 2.1 & 0\\ 1-\mathrm{j} & 0 & 2.1\end{bmatrix}.$$

按严格“行位置减列位置” $\ell = p_i - p_j$ 抽表（如 $\ell=+1$ 读 $R_{10}$ 而非 $R_{01}$），得 $r[0]=2.1, r[1]=1+\mathrm{j}, r[2]=0, r[3]=1-\mathrm{j}$ 及共轭对称负滞后，拼成 $4\times 4$ 虚拟 Toeplitz 矩阵 $T_{\alpha\beta} = r[\alpha-\beta]$：

$$\mathbf T = \begin{bmatrix}2.1 & 1-\mathrm{j} & 0 & 1+\mathrm{j}\\ 1+\mathrm{j} & 2.1 & 1-\mathrm{j} & 0\\ 0 & 1+\mathrm{j} & 2.1 & 1-\mathrm{j}\\ 1-\mathrm{j} & 0 & 1+\mathrm{j} & 2.1\end{bmatrix} = \vec v_1\vec v_1^H + \vec v_2\vec v_2^H + 0.1\mathbf I_4.$$

再加入第 $3$ 个单位功率不相关源 $\theta_3=-30^\circ$（$\vec a_3=[1,-\mathrm{j},\mathrm{j}]^\top$）：物理 $3\times 3$ 矩阵已无噪声子空间，而 $4\times 4$ 虚拟矩阵滞后变为 $r[0]=3.1, r[\pm 1]=1, r[\pm 2]=-1, r[\pm 3]=1$，特征值清晰分离为 $4.1, 4.1, 4.1$ 与 $0.1$（噪声特征向量 $[1,-1,1,-1]^\top$），实现 $K=3 > M-1=2$ 源分辨。

<a name="sec-1-3"></a>

### 1.3 协同阵空间平滑与谐波嵌套子阵区分

有限样本下直接拼装 $\mathbf T$ 不保证半正定，且单快拍虚拟向量外积 $\vec z\vec z^H$ 秩恒为 $1$。对 $\mathbf T$ 的 $L+1$ 列做**协同阵空间平滑**（[Pal & Vaidyanathan, 2010](https://doi.org/10.1109/TSP.2010.2049264)）可同时恢复满信号秩并严格确保厄米半正定：

$$\mathbf R_{\mathrm{ss}} = \frac{1}{L+1}\sum_{q=0}^{L}\vec t_q\vec t_q^H = \frac{1}{L+1}\mathbf T\mathbf T^H \succeq \mathbf 0.$$

**现实边界与概念区分**：其一，室内强相干反射破坏式(B-2)“同滞后元素相等”的前提；其二，须区分 Pal–Vaidyanathan 窄带二阶协同阵与**宽带谐波嵌套子阵**——后者将步长加倍的均匀子阵（如 $d=2,4,8\ \mathrm{cm}$ 共享中心阵元组成 $9$ 麦阵）按倍频程分工以保持各频带束宽相近，属于一阶宽带孔径设计。

---

## 二、宽带子空间聚焦（CSSM / RSS / WAVES / TOPS）与直达筛选

<a name="sec-2-1"></a>

### 2.1 CSSM 聚焦与 RSS 正交 Procrustes 酉聚焦证明

语音跨数千赫兹带宽，同一方向在不同频点 $f_j$ 导向矢量不同。**相干信号子空间方法（CSSM）**（[Wang & Kaveh, 1985](https://doi.org/10.1109/TASSP.1985.1164667)）用 $M\times M$ 聚焦阵 $\mathbf T_j$ 将各频点流形对齐至参考频点 $f_0$（$\mathbf T_j\mathbf A_j \approx \mathbf A_0$）后再跨频平均协方差：

$$\mathbf R_{xx,f} = \frac{1}{J}\sum_{j=1}^J \mathbf T_j\mathbf R_{xx}(f_j)\mathbf T_j^H = \frac{1}{J}\sum_{j=1}^J \widetilde{\mathbf A}_j\mathbf R_{ss,j}\widetilde{\mathbf A}_j^H + \frac{1}{J}\sum_{j=1}^J \sigma_j^2\mathbf T_j\mathbf T_j^H.\tag{B-3}$$

若 $\mathbf T_j$ 非酉（$\mathbf T_j\mathbf T_j^H \neq \mathbf I_M$），原本白噪声会被拉扯着色——例如双麦取 $\mathbf T_1 = \mathbf I_2, \mathbf T_2 = \begin{bmatrix}2&-1\\-1&2\end{bmatrix}$ 时，正交纯噪声轴功率被放大至 $5$（超过目标轴总功率 $3$），未白化特征分解会误把噪声轴当信号主方向。

**RSS 酉聚焦证明**（[Hung & Kaveh, 1988](https://doi.org/10.1109/29.1655)）：在酉约束 $\mathbf T_j\mathbf T_j^H = \mathbf I_M$ 下最小化聚焦误差 $\|\mathbf A_0 - \mathbf T_j\mathbf A_j\|_F^2$。

展开后平方项 $\|\mathbf T_j\mathbf A_j\|_F^2 = \|\mathbf A_j\|_F^2$ 消去 $\mathbf T_j$，原问题等价于最大化 $\operatorname{Re}\operatorname{tr}(\mathbf T_j\mathbf A_j\mathbf A_0^H)$。

对交叉阵作奇异值分解 $\mathbf A(f_j)\mathbf A^H(f_0) = \mathbf U\boldsymbol\Sigma\mathbf V^H$，并记酉矩阵 $\mathbf Z = \mathbf V^H\mathbf T_j\mathbf U$（满足 $\operatorname{Re}(Z_{ii}) \le \lvert Z_{ii}\rvert \le 1$）：

$$\operatorname{Re}\operatorname{tr}(\mathbf T_j\mathbf U\boldsymbol\Sigma\mathbf V^H) = \operatorname{Re}\operatorname{tr}(\mathbf Z\boldsymbol\Sigma) = \sum_{i=1}^M \sigma_i\operatorname{Re}(Z_{ii}) \le \sum_{i=1}^M \sigma_i.$$

等号在 $\mathbf Z = \mathbf I_M$ 处取到，解得最优酉聚焦阵 $\mathbf T_j = \mathbf V\mathbf U^H$（注意次序为 $\mathbf V\mathbf U^H$），既保持白噪声协方差为单位阵，又借跨频相对相位变化 $e^{-\mathrm{j}2\pi f_j\Delta\tau}$ 解开直达声与反射的相干秩塌缩。

<a name="sec-2-2"></a>

### 2.2 WAVES 与免粗扫聚焦的 TOPS 正交检验

**WAVES**（[Di Claudio & Parisi, 2001](https://doi.org/10.1109/78.950774)）将聚焦后的各频点信号子空间按信噪比加权拼接后做总 SVD，抑制低 SNR 频点拖累。

**TOPS（投影子空间正交性检验）**（[Yoon, Kaplan & McClellan, 2006](https://doi.org/10.1109/TSP.2006.872581)）无需粗扫聚焦初值。对导向 $a_m(f,\theta)=e^{-\mathrm{j}2\pi f\tau_{m1}(\theta)}$ 与频移 $\Delta f_j = f_j - f_0$，构造对角变换阵 $\boldsymbol\Phi(\Delta f_j, \theta) = \operatorname{diag}\bigl(e^{-\mathrm{j}2\pi\Delta f_j\tau_{11}(\theta)}, \dots, e^{-\mathrm{j}2\pi\Delta f_j\tau_{M1}(\theta)}\bigr)$。

将参考信号子空间 $\mathbf E_s(f_0)$ 搬移至各频点 $\mathbf U_j(\theta) = \boldsymbol\Phi(\Delta f_j,\theta)\mathbf E_s(f_0)$，拼出 $K\times(J-1)(M-K)$ 正交检验阵：

$$\mathbf D(\theta) = \Bigl[\mathbf U_1^H(\theta)\mathbf E_n(f_1),\;\ldots,\;\mathbf U_{J-1}^H(\theta)\mathbf E_n(f_{J-1})\Bigr],\qquad P_{\mathrm{TOPS}}(\theta) = \frac{1}{\sigma_{\min}(\mathbf D(\theta))}.\tag{B-4}$$

**真源降秩证明**：因 $\mathbf E_s(f_0) = \mathbf A(f_0)\mathbf T$，存在与频点无关的非零向量 $\vec v_k = \mathbf T^{-1}\vec e_k$ 使 $\mathbf E_s(f_0)\vec v_k = \vec a(f_0, \theta_k)$。

左乘 $\boldsymbol\Phi(\Delta f_j, \theta_k)$ 对全部 $j$ 同步得 $\mathbf U_j(\theta_k)\vec v_k = \vec a(f_j, \theta_k) \perp \mathbf E_n(f_j)$，因此 $\vec v_k^H\mathbf D(\theta_k) = \vec 0^\top$，导致 $\sigma_{\min}(\mathbf D(\theta_k)) = 0$ 而打出尖峰。

满行秩维数条件为 $(J-1)(M-K) \ge K$，且高选频间距须防频移相位 $2\pi$ 混叠（原论文要求阵元间距小于最高参与频率半波长）。

<a name="sec-2-3"></a>

### 2.3 强混响直达路径筛选：DPD、DP-RTF 与盲 $\mathrm{CDR}_{\mathrm{nodir}}$

单频秩为 $1$ 不能证明仅含直达声（直达与强反射相干叠加仍秩 $1$）。三条强混响直达筛选工具如下：

1. **直达占优检验（DPD）**（[Nadiri & Rafaely, 2014](https://doi.org/10.1109/TASLP.2014.2337846)；快速版 [Rafaely & Alhaiany, 2018](https://doi.org/10.1016/j.sigpro.2017.08.010)）：在球谐域做“时间 × 邻近频点”平滑，以最大与次大奇异值之比筛选单径主导格点。
2. **直达相对传递函数（DP-RTF）**（[Li et al., 2016](https://www.gipsa-lab.grenoble-inp.fr/~laurent.girin/papers/Li_et_al_TASLP_2016.pdf)）：利用单频跨帧卷积传递函数（CTF）两通道交换律 $(a*y)_p = (b*x)_p$ 消去未知源序列 $s_p$，在两抽头 $Q=2$ 下记 $\vec z_p = [x_p, x_{p-1}, y_{p-1}]^\top$ 与 $\vec g = [b_0/a_0, b_1/a_0, -a_1/a_0]^\top$，由线性回归 $y_p = \vec z_p^\top\vec g$ 的首分量 $b_0/a_0$ 提取直达传递比。
3. **双麦盲相干扩散比（$\mathrm{CDR}_{\mathrm{nodir}}$）**（[Schwarz & Kellermann, 2015](https://doi.org/10.1109/TASLP.2015.2418571)）：对已知扩散实相干 $\Gamma_n(f) = \operatorname{sinc}(2fd/c)$ 与未知直达单位模相干 $\Gamma_s = e^{\mathrm{j}\phi_s}$，由 $\Gamma_x = (\gamma\Gamma_s + \Gamma_n)/(\gamma + 1)$ 解出 $\Gamma_s = \Gamma_x + u(\Gamma_x - \Gamma_n)$（$u = 1/\gamma$），借 $\lvert\Gamma_s\rvert^2 = 1$ 消去未知相位得二次方程 $au^2 + 2bu + c_0 = 0$，取正根倒数导出闭式解与权重 $w_{\mathrm{CDR}} = \hat\gamma/(\hat\gamma+1)$：

$$\begin{aligned}
a&=\lvert\Gamma_x-\Gamma_n\rvert^2,\qquad b=\lvert\Gamma_x\rvert^2-\Gamma_n\operatorname{Re}\{\Gamma_x\},\qquad c_0=\lvert\Gamma_x\rvert^2-1,\\
\widehat{\mathrm{CDR}}_{\mathrm{nodir}}&=\frac{b+\sqrt{b^2-ac_0}}{1-\lvert\Gamma_x\rvert^2}\qquad\bigl(\lvert\Gamma_n\rvert < 1-\varepsilon_{\mathrm{cdr}}\bigr).
\end{aligned}\tag{B-5}$$

有理数验算：$\Gamma_n = 1/2, \Gamma_s = \mathrm{j}, \gamma = 2$ 时观测 $\Gamma_x = \frac{1}{6} + \frac{2}{3}\mathrm{j}$，代入式(B-5)精确还原 $\widehat{\mathrm{CDR}}_{\mathrm{nodir}} = 2$ 与 $w_{\mathrm{CDR}} = 2/3$。低频 $\Gamma_n \to 1$ 处退化不可辨识。

---

## 三、稀疏重构、无网格恢复（ANM / FRIDA）与神经 SELD 综述

<a name="sec-3-1"></a>

### 3.1 离散稀疏字典与稀疏贝叶斯学习（SBL）

在 $N_g \gg M$ 过完备字典 $\boldsymbol\Phi = [\vec a(\theta_1),\dots,\vec a(\theta_{N_g})]$ 上，复数 LASSO 求解 $\min_{\vec s}\frac{1}{2}\|\vec y - \boldsymbol\Phi\vec s\|_2^2 + \mu\|\vec s\|_1$（用 ISTA 复软阈值求解，见[急救卡 M-15](math-toolbox.md#card-m15)）；[L1-SVD（Malioutov 等, 2005）](https://doi.org/10.1109/TSP.2005.850882) 先 SVD 压缩多快拍再最小化行联合稀疏范数 $\|\mathbf S\|_{2,1} = \sum_g\|\mathbf S_{g,:}\|_2$；OMP 则贪心迭代选原子但无法回溯。

**稀疏贝叶斯学习（SBL）**（[Gerstoft et al., 2016](https://doi.org/10.1109/LSP.2016.2598550)）给各格点赋独立先验方差 $\gamma_g \ge 0$，边缘观测协方差为 $\boldsymbol\Sigma_x = \sigma^2\mathbf I_M + \sum_{g=1}^{N_g}\gamma_g\vec a_g\vec a_g^H$。

对边缘负对数似然 $\mathcal L(\boldsymbol\gamma) = -\ln\det\boldsymbol\Sigma_x - \operatorname{tr}(\boldsymbol\Sigma_x^{-1}\hat{\mathbf R}_{xx})$ 求偏导置零，得驻点 $\vec a_g^H\boldsymbol\Sigma_x^{-1}\vec a_g = \vec a_g^H\boldsymbol\Sigma_x^{-1}\hat{\mathbf R}_{xx}\boldsymbol\Sigma_x^{-1}\vec a_g$，从而导出无需全局 $\mu$ 的 SBL1 迭代：

$$\gamma_g^{\mathrm{new}} = \gamma_g\left[\frac{\|\vec a_g^H\boldsymbol\Sigma_x^{-1}\mathbf X\|_2^2 / L}{\vec a_g^H\boldsymbol\Sigma_x^{-1}\vec a_g}\right]^{1/2}.\tag{B-6}$$

**离网格基底失配代价**：在 $8$ 元半波距 ULA 配 $5^\circ$ 粗字典上，真源在格点 $10.0^\circ$ 时复 LASSO 精准收束为唯一原子（权重 $0.98$、相对残差 $0.020$）；真源移至格间 $12.5^\circ$ 时，能量劈裂进 $10^\circ$（$49.1\%$）与 $15^\circ$（$50.9\%$），并在 $-5^\circ, +30^\circ$ 渗出假旁瓣、残差跃升 $1.75$ 倍。

<a name="sec-3-2"></a>

### 3.2 无网格连续恢复：FRIDA 与原子范数最小化（ANM）

- **FRIDA**（[Pan et al., 2017](https://doi.org/10.1109/ICASSP.2017.7952744)；[扩展稿](https://dokmanic.ece.illinois.edu/assets/pdf/Pan2016tv.pdf)）：借贝塞尔展开将任意平面阵互协方差映为均匀采样复指数和，由零化滤波器直接反解连续方位角。
- **原子范数最小化（ANM）**（[Tang et al., 2013](https://doi.org/10.1109/TIT.2013.2277451)；[Yang & Xie, 2015](https://doi.org/10.1109/TSP.2015.2420541)）：在连续原子库 $\mathcal A = \{\vec a(\theta): \theta\in[-90^\circ,90^\circ]\}$ 上定义 $\|\vec x\|_{\mathcal A} = \inf\{\sum_k\lvert c_k\rvert: \vec x = \sum_k c_k\vec a(\theta_k)\}$。在半波长完整 ULA 上（$d < \lambda/2$ 需附加[频带约束](https://arxiv.org/abs/1605.02431)），由 Carathéodory–Vandermonde 分解与 [急救卡 M-15](math-toolbox.md#card-m15) 舒尔补 LMI 等价化为有限维 SDP：

$$\min_{t\ge 0,\,\vec u,\,\vec x\in\mathbb C^M}\; \frac{\mu}{2}\!\left(t + \frac{1}{M}\operatorname{tr}\bigl(\mathcal T(\vec u)\bigr)\right) + \frac{1}{2}\|\vec y - \vec x\|_2^2,\qquad \text{s.t.}\;\begin{bmatrix}\mathcal T(\vec u) & \vec x\\ \vec x^H & t\end{bmatrix} \succeq \mathbf 0.\tag{B-7}$$

解出最优厄米 Toeplitz 阵 $\mathcal T(\vec u^*)$ 后运行 Vandermonde 分解或 root-MUSIC 即可求得连续角度。其分离度充分条件为：[Candès & Fernandez-Granda (2014)](https://doi.org/10.1002/cpa.21455) 证得 $f_c \ge 128$ 时 $\Delta u_{\min} \ge 4/(M-1)$，[Fernandez-Granda (2016)](https://doi.org/10.1093/imaiai/iaw005) 在 $f_c \ge 1000$ 收紧至 $2.52/(M-1)$。工程瓶颈在于 SDP 内点法随 $M$ 增长较快且依赖 Toeplitz 结构。

<a name="sec-3-3"></a>

### 3.3 神经 SELD 架构演进与 DCASE 2023–2026 口径对照

| 代表模型 | 输入特征 | 网络与输出形态 | 核心边界 |
|---|---|---|---|
| **SELDnet**（[Adavanne et al., 2019](https://doi.org/10.1109/JSTSP.2018.2885636)） | 多通道幅相谱 / FOA 声强 | CRNN 双分支输出 SED + 笛卡尔 DOA | 早年双分支难解耦同类重叠源 |
| **SALSA / SALSA-Lite**（[Nguyen et al., 2022a](https://doi.org/10.1109/TASLP.2022.3173054)；[2022b](https://doi.org/10.1109/ICASSP43922.2022.9746132)） | 对数线性谱 + 主特征向量 / 归一化 IPD | 像素对齐空谱张量送入 CNN / Conformer | 超半波长高频混叠段须截断 |
| **CST-former**（[Shul & Choi, 2024](https://doi.org/10.1109/ICASSP48485.2024.10447181)） | FOA 声强 / SALSA-Lite | 通道—频率—时间三轴解耦 Transformer | 强混响重叠优异，算力高于 CRNN |
| **Cross3D / Neural-SRP**（[Díaz-Guerra et al., 2021](https://doi.org/10.1109/TASLP.2020.3040031)；[Grinstein et al., 2024](https://doi.org/10.1109/OJSP.2023.3340057)） | SRP 空间图 / 成对神经特征 | 因果 3D CNN 或几何无关神经 SRP | 跨阵泛化仍须核验标定与混响覆盖 |
| **icoDOA / IPDnet**（[Díaz-Guerra et al., 2023](https://doi.org/10.1109/TASLP.2022.3224282)；[Wang et al., 2024](https://doi.org/10.1109/TASLP.2024.3507560)） | 正二十面体 SRP / 多通道复谱 | 球面卷积 soft-argmax / 直达 IPD 反解 | 须核对麦克风对序与有限群近似 |
| **ACCDOA / mACCDOA**（[Shimada et al., 2021](https://doi.org/10.1109/ICASSP39728.2021.9413609)；[2022](https://doi.org/10.1109/ICASSP43922.2022.9746384)） | FOA 声强 / SALSA-Lite | 模长表活动、指向表 DOA（多轨配 ADPIT） | 模长非距离且未经校准不是概率 |

**DCASE Task 3 历届输出契约变化**：[2023（STARSS23）](https://dcase.community/challenge2023/task-sound-event-localization-and-detection-evaluated-in-real-spatial-sound-scenes) 仅评方向；[2024](https://dcase.community/challenge2024/task-audio-and-audiovisual-sound-event-localization-and-detection-with-source-distance-estimation) 首次纳入声源距离估计；[2025](https://dcase.community/challenge2025/task-stereo-sound-event-localization-and-detection-in-regular-video-content) 转向视频立体声并把第三分量改为米制距离；[2026](https://dcase.community/challenge2026/task-semantic-acoustic-imaging-for-sound-event-localization-and-detection-from-spatial-audio-and-audiovisual-scenes) 升级为语义声学成像（4 通道输入预测稠密空间能量掩码，代表模型如 [SAID, 2026 预印本](https://arxiv.org/html/2609.31492v1)）。复用基线前须严格对齐届次与输出语义。

---

## 四、窄带 ULA 与宽带 Knapp–Carter 克拉美–罗下界（CRLB）完整证明

<a name="sec-4-1"></a>

### 4.1 窄带 ULA 确定性单源 CRLB（Schur 补消去未知复幅度）

考察 $M$ 元间距 $d$ 的均匀线阵、$L_{\mathrm{snap}}$ 帧独立快拍、确定性未知源复幅度 $s_\ell = s_{R,\ell} + \mathrm{j}s_{I,\ell}$ 与白噪 $\mathcal{CN}(\vec 0, \sigma^2\mathbf I_M)$（[Stoica & Nehorai, 1989](https://doi.org/10.1109/29.17564)），定义 $\mathrm{SNR} = \frac{1}{L_{\mathrm{snap}}\sigma^2}\sum_{\ell=1}^{L_{\mathrm{snap}}}\lvert s_\ell\rvert^2$。

对单快拍实参数 $\boldsymbol\eta = [\theta, s_R, s_I]^\top$，均值偏导为 $\vec g_\theta = s\vec a', \vec g_R = \vec a, \vec g_I = \mathrm{j}\vec a$。代入白噪声 Slepian–Bangs 公式（[急救卡 M-10](math-toolbox.md#card-m10)）并记 $c = s\,\vec a^H\vec a'$：

$$\mathbf J_1 = \frac{2}{\sigma^2}\begin{bmatrix}\lvert s\rvert^2\|\vec a'\|_2^2 & \operatorname{Re}(c) & \operatorname{Im}(c)\\ \operatorname{Re}(c) & M & 0\\ \operatorname{Im}(c) & 0 & M\end{bmatrix}.$$

对右下角 $2\times 2$ 干扰块做分块 Schur 补消元（[急救卡 M-04](math-toolbox.md#card-m04)），得单快拍有效角度信息 $J_{\theta,1} = \frac{2\lvert s\rvert^2}{\sigma^2}\bigl(\|\vec a'\|_2^2 - \frac{\lvert\vec a^H\vec a'\rvert^2}{M}\bigr) = \frac{2\lvert s\rvert^2}{\sigma^2}\|\vec a'_\perp\|_2^2$。

其中 $\vec a'_\perp = (\mathbf I_M - \frac{\vec a\vec a^H}{M})\vec a'$ 剥离了被未知幅度吸收的分量；跨 $L_{\mathrm{snap}}$ 帧累加得 $J_\theta = 2L_{\mathrm{snap}}\,\mathrm{SNR}\,\|\vec a'_\perp\|_2^2$。

令 0-based 阵元位置 $x_m = md$、质心 $\bar m = (M-1)/2$ 与相位梯度 $\eta(\theta) = \frac{2\pi d}{\lambda}\cos\theta$，则 $\|\vec a'_\perp\|_2^2 = \eta^2(\theta)\sum_{m=0}^{M-1}(m-\bar m)^2 = \eta^2(\theta)\frac{M(M^2-1)}{12}$。系数 $2$ 与 $12$ 约分为 $1/6$，取倒数导出窄带 ULA 弧度方差下界：

$$\eta(\theta)=\frac{2\pi d}{\lambda}\cos\theta,\qquad G_\theta=M(M^2-1)\eta^2(\theta),\qquad \mathrm{CRLB}(\theta)=\frac{6}{L_{\mathrm{snap}}\,\mathrm{SNR}\,G_\theta}.\tag{B-8}$$

**四条关键缩放边界**：

1. **端射退化**：$\theta \to \pm 90^\circ$ 时 $\cos\theta \to 0$，方差发散；
2. **固定间距 $1/M^3$ vs 固定孔径 $1/M$**：固定间距 $d$ 扩麦时 $M(M^2-1)d^2 \sim M^3 d^2$；固定总孔径 $D=(M-1)d$ 内部加密时 $M(M^2-1)d^2 = \frac{M(M+1)}{M-1}D^2 \sim MD^2$，仅呈 $1/M$ 改善；
3. **随机高斯源修正**：非条件随机源模型（[Stoica & Nehorai, 1990](https://doi.org/10.1109/29.60109)）在式(B-8)上乘以因子 $(1 + \frac{1}{M\cdot\mathrm{SNR}})$，极低 SNR 下转为 $1/\mathrm{SNR}^2$ 恶化；
4. **局部曲率盲区**：CRLB 不检验全局栅瓣混叠（如 $d = \lambda$ 时 $\pm 30^\circ$ 同导向矢量，局部 CRLB 仍极小但全局不可辨识）。

**数值速算校验**：取 $M=6, d=1.4\ \mathrm{cm}, f=1\ \mathrm{kHz}, c=343\ \mathrm{m/s}, \theta=0^\circ, L_{\mathrm{snap}}=100, \mathrm{SNR}=10\ \mathrm{dB}$。

五个因子相乘得 $100\times 10\times 210\times 0.06577\times 1 \approx 1.381\times 10^4$，故 $\mathrm{CRLB}(0^\circ) \approx 4.344\times 10^{-4}\ \mathrm{rad}^2$（标准差下界 $1.19^\circ$）；偏至 $60^\circ$ 时 $\cos^2 60^\circ = 1/4$ 使标准差翻倍至 $2.39^\circ$。

<a name="sec-4-2"></a>

### 4.2 宽带双通道 Knapp–Carter CRLB

在双通道平稳高斯随机源的 Whittle 渐近对数似然 $\ell(\tau) = \mathrm{const} + 2T\int_0^B \Phi_{\mathrm{ML}}(f)\operatorname{Re}\{\hat G_{12}(f)e^{+\mathrm{j}2\pi f\tau}\}\,\mathrm{d}f$ 中，对 $\tau$ 求二次导拉出 $-4\pi^2 f^2$。在真值 $\tau_0$ 处取负二阶导期望，约去 $\Phi_{\mathrm{ML}}(f)$ 分母中的 $\lvert G_{12}(f)\rvert$，取倒数便导出宽带时延下界：

$$\sigma_\tau^2 \ge \left[8\pi^2 T\int_0^B f^2\,\frac{\lvert\gamma_{12}(f)\rvert^2}{1 - \lvert\gamma_{12}(f)\rvert^2}\,\mathrm{d}f\right]^{-1}.\tag{B-9}$$

---

## 五、鲁棒波束形成：Cox KKT、最差情况 SOCP / RCB 与宽带 FIB

<a name="sec-5-1"></a>

### 5.1 Cox KKT 对偶：WNG 约束等价于对角加载 MVDR

在无失真约束 $\vec w^H\vec a = 1$ 下附加白噪声增益下界 $G_{\mathrm{WNG}} \ge G_{\mathrm{WNG},\min}$，等价于权重范数上界 $\|\vec w\|_2^2 \le \delta = 1/G_{\mathrm{WNG},\min}$（可行域要求 $\delta \ge 1/\|\vec a\|_2^2$）。[Cox, Zeskind & Owen (1987)](https://doi.org/10.1109/TASSP.1987.1165054) 的四步证明如下：

1. **拉格朗日驻点**：对 $\|\vec w\|_2^2 - \delta \le 0$ 引入非负乘子 $\varepsilon \ge 0$，构造 $\mathcal L(\vec w, \lambda, \varepsilon) = \vec w^H(\hat{\mathbf R}_{nn}+\varepsilon\mathbf I)\vec w - \varepsilon\delta + \lambda(1-\vec w^H\vec a) + \lambda^*(1-\vec a^H\vec w)$。令 $\partial\mathcal L/\partial\vec w^* = \vec 0$ 得：

$$\vec w(\varepsilon) = \frac{(\hat{\mathbf R}_{nn} + \varepsilon\mathbf I)^{-1}\vec a}{\vec a^H(\hat{\mathbf R}_{nn} + \varepsilon\mathbf I)^{-1}\vec a}.\tag{B-10}$$

2. **互补松弛**：若未加载解已满足 $\|\vec w(0)\|_2^2 \le \delta$，则取 $\varepsilon^\star = 0$；否则必存在 $\varepsilon^\star > 0$ 使 $\|\vec w(\varepsilon^\star)\|_2^2 = \delta$。
3. **单调递减证明**：作谱分解 $\hat{\mathbf R}_{nn} = \sum_m \lambda_m\vec u_m\vec u_m^H$，记 $\alpha_m = \lvert\vec u_m^H\vec a\rvert^2$ 与 $S_k(\varepsilon) = \sum_m \alpha_m(\lambda_m+\varepsilon)^{-k}$。于是 $\|\vec w(\varepsilon)\|_2^2 = S_2(\varepsilon)/S_1(\varepsilon)^2$，由 $S_k'(\varepsilon) = -kS_{k+1}(\varepsilon)$ 求导得：

$$\frac{\mathrm d}{\mathrm d\varepsilon}\!\left(\frac{S_2}{S_1^2}\right) = \frac{2(S_2^2 - S_1 S_3)}{S_1^3} \le 0,$$

其中 $S_2^2 \le S_1 S_3$ 由对 $p_m = \sqrt{\alpha_m}(\lambda_m+\varepsilon)^{-1/2}$ 与 $q_m = \sqrt{\alpha_m}(\lambda_m+\varepsilon)^{-3/2}$ 应用 Cauchy–Schwarz 证得。只要 $\vec a$ 在至少两个不同特征值上投影非零，范数平方严格单调递减并趋于 $1/\|\vec a\|_2^2$。

4. **唯一有限根**：对严格内部预算 $\delta > 1/\|\vec a\|_2^2$ 且约束激活时，存在唯一有限正根 $\varepsilon^\star > 0$；工程常改用尺度不变相对加载 $\hat{\mathbf R}_{nn} + \alpha_{\mathrm{dl}}\frac{\operatorname{tr}(\hat{\mathbf R}_{nn})}{M}\mathbf I$。

<a name="sec-5-2"></a>

### 5.2 最差情况范数球 SOCP、稳健 Capon（RCB）与协方差重构

设真实导向落在欧氏不确定球 $\mathcal U = \{\vec a_0 + \vec e : \|\vec e\|_2 \le \varepsilon_a\}$ 内，要求球内最差幅度响应不低于 $1$（[Vorobyov, Gershman & Luo, 2003](https://doi.org/10.1109/TSP.2002.806865)）。三步将其转为标准凸二阶锥规划（SOCP）：

1. **最差扰动求值**：当 $\vec w \neq \vec 0$ 时，$\vec w^H\vec e$ 填满半径 $\varepsilon_a\|\vec w\|_2$ 的复圆盘，沿 $-\vec w^H\vec a_0$ 方向压至最近点得 $\min_{\|\vec e\|_2\le\varepsilon_a}\lvert\vec w^H(\vec a_0+\vec e)\rvert = \max(0, \lvert\vec w^H\vec a_0\rvert - \varepsilon_a\|\vec w\|_2) \ge 1$；
2. **相位旋转不变性**：将 $\vec w$ 乘以单位相位不改变 $\vec w^H\hat{\mathbf R}_{nn}\vec w$ 与 $\|\vec w\|_2$，总可旋转使 $\vec w^H\vec a_0$ 为非负实数，消去非凸模长得到标准凸 SOCP：

$$\min_{\vec w}\;\vec w^H\hat{\mathbf R}_{nn}\vec w,\qquad \text{s.t.}\;\operatorname{Re}(\vec w^H\vec a_0) \ge 1 + \varepsilon_a\|\vec w\|_2.\tag{B-11}$$

3. **与 RCB 等价性**（[Li, Stoica & Wang, 2003](https://doi.org/10.1109/TSP.2003.812831)）：稳健 Capon 求解 $\min_{\|\vec a-\vec a_0\|_2\le\varepsilon_a}\vec a^H\hat{\mathbf R}_{nn}^{-1}\vec a$，其 KKT 解自动导出自适应对角加载，所得权重与式(B-11)仅差正标量（输出 SINR 完全相同）。

针对目标泄漏进 $\hat{\mathbf R}_{nn}$ 或有限快拍失配，另可联合两类加固措施：一是**特征空间投影** $\tilde{\vec a} = \mathbf U_s\mathbf U_s^H\vec a_0$（[Chang & Yeh, 1992](https://doi.org/10.1109/8.202711)）；二是**空间谱积分协方差重构**，在目标扇区补集上积分 $\hat{\mathbf R}_{nn} = \int_{\bar\Theta}\hat P(\theta)\vec a(\theta)\vec a^H(\theta)\,\mathrm{d}\theta$（[Gu & Leshem, 2012](https://doi.org/10.1109/TSP.2012.2194289)）。

<a name="sec-5-3"></a>

### 5.3 宽带频率不变波束形成（FIB）与低频孔径边界

固定孔径的波束宽度 $\theta_{\mathrm{HPBW}}(f) \propto c/(fD)$ 随频率变窄，造成偏轴低通声染色。两条宽带频率不变路径为：

1. **连续孔径缩放（Ward–Kennedy–Williamson 原理，1995）**：保持有效电孔径 $f\cdot D_{\mathrm{eff}}(f) = f_0 D_0$ 恒定，按 $w(x,f) = \frac{f}{f_0}g\bigl(\frac{f}{f_0}x\bigr)$ 伸缩原型窗，作代换 $u = (f/f_0)x$ 后方向图 $B(\theta, f) = \int g^*(u)e^{+\mathrm{j}\frac{2\pi f_0}{c}u\sin\theta}\,\mathrm{d}u$ 严格与频率无关。
2. **带 WNG 约束的 SOCP 方向图匹配**：面向任意离散阵元几何，引入上镜图（epigraph）标量 $t$，在全角域网格 $\Theta$ 上最小化极小极大误差：

$$\min_{t,\,\vec w(f_k)}\; t,\qquad \text{s.t.}\;\lvert\vec w^H(f_k)\vec a(\theta,f_k) - B_{\mathrm{des}}(\theta)\rvert \le t\ (\forall\theta\in\Theta),\quad \vec w^H(f_k)\vec a(\theta_0,f_k) = 1,\quad \|\vec w(f_k)\|_2 \le \frac{1}{\sqrt{G_{\mathrm{WNG},\min}}}.\tag{B-12}$$

**低频物理硬边界**：真实孔径无法大于物理尺寸 $D$；当电尺寸跌破 $D/\lambda \lesssim 0.5$ 时，强行维持窄主瓣会逼迫求解器滑向超指向大数相减并令 WNG 崩溃，必须在放宽低频主瓣与让渡 WNG 余量间显式折中。

---

## 核心参考文献

- Moffet, A. (1968), *Minimum-Redundancy Linear Arrays*, *IEEE TAP* 16(2), 172–175. [DOI](https://doi.org/10.1109/TAP.1968.1139138)
- Pal, P. & Vaidyanathan, P. P. (2010), *Nested Arrays: A Novel Approach to Array Processing with Enhanced Degrees of Freedom*, *IEEE TSP* 58(8), 4167–4181. [DOI](https://doi.org/10.1109/TSP.2010.2049264); Vaidyanathan, P. P. & Pal, P. (2011), *Sparse Sensing with Co-Prime Samplers and Arrays*, *IEEE TSP* 59(2), 573–586. [DOI](https://doi.org/10.1109/TSP.2010.2089682)
- Wang, H. & Kaveh, M. (1985), *Coherent Signal-Subspace Processing for the Detection and Estimation of Angles of Arrival of Multiple Wide-Band Sources*, *IEEE TASSP* 33(4), 823–831. [DOI](https://doi.org/10.1109/TASSP.1985.1164667); Hung, H. & Kaveh, M. (1988), *Focusing Matrices for Coherent Signal-Subspace Processing*, *IEEE TASSP* 36(8), 1272–1281. [DOI](https://doi.org/10.1109/29.1655)
- Yoon, Y. S., Kaplan, L. M. & McClellan, J. H. (2006), *TOPS: New DOA Estimator for Wideband Signals*, *IEEE TSP* 54(6), 1977–1989. [DOI](https://doi.org/10.1109/TSP.2006.872581)
- Tang, G. et al. (2013), *Compressed Sensing Off the Grid*, *IEEE TIT* 59(11), 7465–7490. [DOI](https://doi.org/10.1109/TIT.2013.2277451); Candès, E. J. & Fernandez-Granda, C. (2014), *Towards a Mathematical Theory of Super-Resolution*, *CPAM* 67(6), 906–956. [DOI](https://doi.org/10.1002/cpa.21455)
- Stoica, P. & Nehorai, A. (1989), *MUSIC, Maximum Likelihood, and Cramér–Rao Bound*, *IEEE TASSP* 37(5), 720–741. [DOI](https://doi.org/10.1109/29.17564)
- Cox, H., Zeskind, R. M. & Owen, M. M. (1987), *Robust Adaptive Beamforming*, *IEEE TASSP* 35(10), 1365–1376. [DOI](https://doi.org/10.1109/TASSP.1987.1165054); Vorobyov, S. A., Gershman, A. B. & Luo, Z.-Q. (2003), *Robust Adaptive Beamforming Using Worst-Case Performance Optimization*, *IEEE TSP* 51(2), 313–324. [DOI](https://doi.org/10.1109/TSP.2002.806865); Li, J., Stoica, P. & Wang, Z. (2003), *On Robust Capon Beamforming and Diagonal Loading*, *IEEE TSP* 51(7), 1702–1715. [DOI](https://doi.org/10.1109/TSP.2003.812831)
