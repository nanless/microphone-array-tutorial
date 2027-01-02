🌐 **简体中文** ｜ [English](../deep-dives_en/aec-advanced-filters.md)

> **Layer 2 进阶深度手册** ｜ [进阶深度手册总览](README.md) ｜ [统一数学急救工具箱](math-toolbox.md)

---

# 声学回声消除进阶：频域矩阵投影、高阶自适应滤波器与 PBFDKF

> **前置知识与第 6 章分工声明**：本手册作为第 6 章声学回声消除（AEC）的进阶数学与工程深度延伸，与主干正文形成清晰分工——**第 6 章正文聚焦物理直觉、系统框架与工程实操，本手册集中承接全部长定理证明、最优收敛界与神经—物理混合复数梯度推导**，覆盖频域重叠保存矩阵伴随证明、子带自适应滤波（SAF）、比例步长（PNLMS / IPNLMS）、仿射投影（APA）、递推最小二乘（RLS）、分区块频域卡尔曼滤波（PBFDKF）闭式收敛界、WebRTC AEC3 / SpeexDSP 工程切换判据与 NKF-AEC / Align-ULCNet 复数梯度。全篇遵循全局符号宪章 `N1–N10`，统一采用 1-based 阵元索引 $m=1,\dots,M$、正指数导向矢量、STFT 时频索引 $[k,\ell]$、花体代价函数 $\mathcal J$ 与分治正则小量；第 2～6 节重叠保存块递推局部保留分块序号 $m$ 以与正文衔接。其中**第 6 节频域分块卡尔曼滤波（PBFDKF）显式以第 9 章线性卡尔曼滤波状态空间框架及 [数学急救卡 M-11](math-toolbox.md#card-m11)（Joseph 稳定化协方差更新）为前置基础**；建议先完成第 9 章单目标卡尔曼预测—新息—更新闭环，再研读 PBFDKF 矩阵拆解。

---

## 一、六代线性自适应滤波演进全景

在进入逐项数学推导之前，先用一张演进对照表将 `NLMS → IPNLMS → APA → RLS → PBFDAF → PBFDKF` 六代线性自适应算法串成一条清晰脉络：

| 演进步骤 | 处理前痛点 | 数学改动 | 处理后效果 | 直观解释 |
|---|---|---|---|---|
| **NLMS → IPNLMS** | 稀疏主峰路径上所有抽头平分步长，强抽头慢吞吞 | 乘以按权重绝对值分配的对角加权阵 $\mathbf G$ | 稀疏路径冷启动与主峰重收敛明显加速 | 把有限更新预算优先投给已经显形的大抽头 |
| **NLMS → APA** | 有色语音相邻帧夹角极小，单方向投影来回折返 | 联立最近 $K$ 拍方程，用 $(\mathbf G_n+\delta\mathbf I)^{-1}$ 局部正交化 | 削平短期频谱斜坡，加快有色语音收敛 | 先扣掉与上一拍重复的成分，再沿真正的新方向迈步 |
| **APA → RLS** | 只看 $K$ 拍短窗，长程相关性仍残留 | 对全部指数加权历史用 Woodbury 维护逆相关阵 $\mathbf P_n$ | 彻底白化输入谱条件数，几拍即逼近最优解 | 记住从开头到现在的全部方向账本，代价是 $O(L^2)$ 算力与内存 |
| **NLMS → PBFDAF** | 长混响 $L$ 达数千抽头，时域 $2L$ 乘加爆表 | 切分为 $P$ 个 $N$ 点分区，做 $2N$ 点重叠保存逐频归一 | 算力直降约一个数量级且天然逐频预白化 | 把一条长卷尺拆成几段短尺，在频域逐格独立缩放 |
| **PBFDAF → PBFDKF** | 固定步长与 0/1 硬冻结难兼顾路径突变与双讲 | 引入路径误差方差 $P_{p,m}^-$ 与双讲观测方差 $\Psi_m^{\mathrm{DFT}}$ | 自动实现逐频连续软门控，突变放大、双讲收缩 | 给每个频点配两把尺子：不信旧路径就加速，不信当前麦克风就刹车 |

---

## 二、频域重叠保存矩阵伴随投影完整证明

记忆重叠保存全部矩阵投影的一句口诀是：**前向丢前 $N$ 点滤循环，反向清后 $N$ 点防分区重叠**。

### 2.1 互补掩膜算子与伴随梯度导出

固定频点 $k$，把当前至过去 $P-1$ 块的参考谱排成 $P\times 1$ 复列向量 $\vec X_m(k)=[X_m(k),X_{m-1}(k),\ldots,X_{m-P+1}(k)]^\top$，把 $P$ 个分区的频域权重排成 $\vec W_m(k)=[W_{0,m}(k),\ldots,W_{P-1,m}(k)]^\top$。单频点频域多抽头候选增量为：

$$\Delta\vec W_m(k)=\mu\frac{\vec X_m^*(k)E_m(k)}{\|\vec X_m(k)\|_2^2+\delta},\qquad \widetilde{\vec W}_{m+1}(k)=\vec W_m(k)+\Delta\vec W_m(k).$$

为证明它为何能优化时域有效残差且不能省去时域投影，定义两张位置严格互补的实数掩膜矩阵（为避开新息协方差 $\mathbf S_m$，后半块选择矩阵记作 $\mathbf J_{\mathrm{os}}$）：

| 算子与转置 | 矩阵定义与维度 | 物理职责（补零 / 截取位置） | 对应频域投影阵 |
|---|---|---|---|
| **权重掩膜** $\mathbf U,\ \mathbf U^\top$ | $\mathbf U=[\mathbf I_N\ \mathbf 0_{N\times N}]^\top\in\mathbb{R}^{2N\times N}$ | $\mathbf U$ 将合法抽头**右补零**；$\mathbf U^\top$ 截前 $N$ 个合法抽头 | $\mathbf G=\mathbf F\mathbf U\mathbf U^\top\mathbf F^{-1}$（清零后 $N$ 位） |
| **残差掩膜** $\mathbf J_{\mathrm{os}},\ \mathbf J_{\mathrm{os}}^\top$ | $\mathbf J_{\mathrm{os}}=[\mathbf 0_{N\times N}\ \mathbf I_N]\in\mathbb{R}^{N\times 2N}$ | $\mathbf J_{\mathrm{os}}$ 截后 $N$ 个有效预测；$\mathbf J_{\mathrm{os}}^\top$ 将残差**左补零** | $\mathbf C=\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^{-1}$（清零前 $N$ 位） |
| **互补正交性** | $\mathbf U\mathbf U^\top+\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}=\mathbf I_{2N}$ | 两段时域区间互斥互补，$\mathbf U^\top\mathbf U=\mathbf J_{\mathrm{os}}\mathbf J_{\mathrm{os}}^\top=\mathbf I_N$ | $\mathbf G+\mathbf C=\mathbf I_{2N}$，且 $\mathbf G\mathbf C=\mathbf 0$ |

记 $\mathbf F\in\mathbb{C}^{2N\times 2N}$ 为正向 DFT 矩阵（第 $(k,r)$ 元为 $e^{-\mathrm{j}2\pi kr/(2N)}$），由 $\mathbf F^H\mathbf F=2N\,\mathbf I_{2N}$ 得到 $\mathbf F^{-1}=\frac{1}{2N}\mathbf F^H$、$\mathbf F^H=2N\,\mathbf F^{-1}$ 以及 $(\mathbf F^{-1})^H=\frac{1}{2N}\mathbf F$。

令总频域预测为 $\vec Q_m=\sum_{p=0}^{P-1}\vec W_{p,m}\odot\vec X_{m-p}\in\mathbb{C}^{2N}$，经 $\mathbf J_{\mathrm{os}}\mathbf F^{-1}$ 取后半块有效预测并求有效残差 $\vec e_m=\vec d_m-\mathbf J_{\mathrm{os}}\mathbf F^{-1}\vec Q_m\in\mathbb{R}^N$，左补零变到频域得：

$$\begin{aligned}
\vec D_m&=\mathbf F\mathbf J_{\mathrm{os}}^\top\vec d_m,\qquad
\mathbf C=\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^{-1},\\
\vec E_m&=\mathbf F\mathbf J_{\mathrm{os}}^\top(\vec d_m-\mathbf J_{\mathrm{os}}\mathbf F^{-1}\vec Q_m)=\vec D_m-\mathbf C\vec Q_m.
\end{aligned}\tag{A-1}$$

因为 $\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}=\operatorname{diag}(\mathbf 0_N,\mathbf I_N)\neq\mathbf I_{2N}$，$\mathbf C$ 是耦合全部频点的非对角循环阵，故 $\vec E_m$ 一般不等于 $\vec D_m-\vec Q_m$。若漏掉 $\mathbf C$ 直接算 $\vec D_m-\vec Q_m$，即便权重已完美收敛，前半块循环混叠残值仍会制造假梯度把抽头推偏。

将第 $p$ 分区合法时域抽头 $\vec w_p\in\mathbb{R}^N$ 的线性卷积算子写为 $\mathbf A_{p,m}=\mathbf J_{\mathrm{os}}\mathbf F^{-1}\operatorname{diag}(\vec X_{m-p})\mathbf F\mathbf U$。

对块残差能量 $\mathcal J_m=\frac{1}{2}\|\vec e_m\|_2^2$ 求负梯度 $-\nabla_{\vec w_p}\mathcal J_m=\mathbf A_{p,m}^H\vec e_m$（实矩阵满足 $\mathbf A_{p,m}^\top=\mathbf A_{p,m}^H$），再逐项应用共轭转置反转律与 $\mathbf F^H=2N\,\mathbf F^{-1}$、$(\mathbf F^{-1})^H=\frac{1}{2N}\mathbf F$：

$$\begin{aligned}
\mathbf A_{p,m}^H\vec e_m
&=\bigl(\mathbf J_{\mathrm{os}}\mathbf F^{-1}\operatorname{diag}(\vec X_{m-p})\mathbf F\mathbf U\bigr)^H\vec e_m\\
&=\mathbf U^\top\mathbf F^H\operatorname{diag}(\vec X_{m-p}^*)\,(\mathbf F^{-1})^H\mathbf J_{\mathrm{os}}^\top\vec e_m\\
&=\mathbf U^\top\bigl(2N\,\mathbf F^{-1}\bigr)\operatorname{diag}(\vec X_{m-p}^*)\left(\frac{1}{2N}\mathbf F\right)\mathbf J_{\mathrm{os}}^\top\vec e_m\\
&=\mathbf U^\top\mathbf F^{-1}\bigl(\vec X_{m-p}^*\odot(\mathbf F\mathbf J_{\mathrm{os}}^\top\vec e_m)\bigr)\\
&=\mathbf U^\top\operatorname{IFFT}_{2N}(\vec X_{m-p}^*\odot\vec E_m).
\end{aligned}\tag{A-2}$$

因子 $2N$ 与 $\frac{1}{2N}$ 精确抵消：最右端 $\mathbf F\mathbf J_{\mathrm{os}}^\top\vec e_m$ 生成左补零误差谱 $\vec E_m$，中间完成频域互相关 $\vec X_{m-p}^*\odot\vec E_m$，最左端 $\mathbf U^\top\operatorname{IFFT}_{2N}(\cdot)$ 只保留前 $N$ 个合法抽头位置；再左乘 $\mathbf F\mathbf U$ 变回频域，即等价于施加频域合法投影阵 $\mathbf G=\mathbf F\mathbf U\mathbf U^\top\mathbf F^{-1}$。

### 2.2 同块后验误差、单步过冲反例与跨频耦合边界

由 $\mathbf J_{\mathrm{os}}\mathbf J_{\mathrm{os}}^\top=\mathbf I_N$ 验证 $\mathbf C\vec E_m=\vec E_m$。暂不施加时域投影且当 $\delta\ll\sum_{q=0}^{P-1}\lvert X_{m-q}\rvert^2$ 时，$\Delta\vec Q_m\approx\mu\vec E_m$，同块后验误差谱收缩为 $\vec E_m^+=\vec E_m-\mathbf C\Delta\vec Q_m\approx(1-\mu)\vec E_m$，要求 $0<\mu<2$。

加入合法抽头投影 $\mathbf G$ 后，逐频预条件 $\operatorname{diag}(\vec R_m)^{-1}$ 与 $\mathbf G$ 一般不可交换，个别单块可能出现后验残差略高于先验残差的过冲。以最小受约束反例验算：取 $P=1, N=1$（$2N=2$）、$\mu=\delta=1$，缓存历史 $2$ 与零权重，收到 $x[1]=1, d[1]=1$。

1. 拼接输入 $u=[2,1]$，两点 DFT 为 $X=(3,1)$；先验残差 $e=1$，左补零 $[0,1]$ 的 DFT 为 $E=(1,-1)$；
2. 分母 $\lvert X(k)\rvert^2+1$ 为 $(10,2)$，候选增量 $\Delta\widetilde W=(3/10,-1/2)$；
3. 两点 IFFT 得合法首抽头 $\Delta w_0=\frac{1}{2}(3/10-1/2)=-0.1$，非法后半位 $+0.4$ 被 $\mathbf G$ 裁掉；
4. 后验残差 $e^+=1-(-0.1)\times 1=1.1>1$。这提醒我们加投影后不再保证每块严格单调收缩，而是依靠适中步长与持续宽带激励在统计平均意义下收敛。

**逐频预条件为何不同于时域 NLMS？** 取 $N=2, P=1, \mu=\delta=1$、零初值、$u=[0,0,1,2]$、有效块 $d=[1,0]$（$e=[1,0]$）：

| $k$ | $X(k)$ | $E(k)$ | $\lvert X(k)\rvert^2+1$ | 候选更新量 $\Delta W(k)$ |
|---:|---:|---:|---:|---:|
| 0 | $3$ | $1$ | $10$ | $3/10$ |
| 1 | $-1+2\mathrm{j}$ | $-1$ | $6$ | $(1+2\mathrm{j})/6$ |
| 2 | $-1$ | $1$ | $2$ | $-1/2$ |
| 3 | $-1-2\mathrm{j}$ | $-1$ | $6$ | $(1-2\mathrm{j})/6$ |

对末列作四点 IFFT 并清零后两点得合法更新 $[1/30, 1/30]^\top$；而去掉逐频除法直接算 $\operatorname{IFFT}(X^*\odot E)$ 截取前两点得 $[1, 0]^\top$，第 $1$ 号抽头增量恒为零。逐频功率预条件压低强频点、抬高弱频点，经时域投影耦合旋转了更新方向，这正是频域白化加速有色信号收敛的代数本质。

**普通加窗 STFT 域同频滤波（CTF）的跨频项缺失**：以两点无重叠矩形窗 DFT 与一拍延迟 $y[n]=x[n-1]$ 验算：帧 $m$ 的两频点为 $X_{0,m}=x[2m]+x[2m+1]$ 与 $X_{1,m}=x[2m]-x[2m+1]$，反解样本后得输出零频点：

$$Y_{0,m}=x[2m-1]+x[2m]=\frac{1}{2}(X_{0,m-1}-X_{1,m-1})+\frac{1}{2}(X_{0,m}+X_{1,m}).$$

输出零频点一半来自高频输入 $X_1$，仅靠同频跨帧历史必然漏掉跨带耦合（[Avargel & Cohen, 2007](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/TASL_May2007.pdf)）。

**留出检验警示**：对九抽头稀疏路径 $h=[0,0,0.7,-0.2,0.08,0,0,0,0.05]$（$N=16, L=9, \mu=0.3, \delta=0.05$），用周期 $8$ 点纯音训练 $4096$ 点后，训练末先验残差均方低至 $1.11\times 10^{-8}$，看似收敛充分，但相对路径误差高达 $86.8\%$，冻结换宽带测试时留出残差均方骤升至 $0.382$；同配置宽带白噪声训练的留出残差均方则为 $7.52\times 10^{-32}$。单音仅激励二维频率子空间，验收自适应滤波须纳入宽带留出检验。

---

## 三、子带自适应滤波（SAF）：跨带混叠与过采样解法

### 3.1 临界采样两带 Haar 多相分解与跨带传递矩阵

初学者常以为完美重建（PR）滤波器组配独立对角子带滤波器就能无损抵消全带回声。以两点正交 Haar 分析变换（抽取倍数 $2$，等于子带数）即可严格证伪：

$$u_0[m]=\frac{x[2m]+x[2m+1]}{\sqrt{2}},\qquad u_1[m]=\frac{x[2m]-x[2m+1]}{\sqrt{2}}.\tag{A-3}$$

二阶 Haar 阵 $\mathbf H=\frac{1}{\sqrt{2}}\begin{bmatrix}1&1\\1&-1\end{bmatrix}$ 满足 $\mathbf H^\top=\mathbf H$ 且 $\mathbf H^2=\mathbf I_2$。把全带 FIR $d[n]=\sum_{\ell=0}^{L-1}h[\ell]x[n-\ell]$ 按偶抽头 $2r$ 与奇抽头 $2r+1$ 拆为两路多相分解：所有偶抽头在两点块上呈标量单位阵 $h[2r]\mathbf I_2$，经 $\mathbf H(h[2r]\mathbf I_2)\mathbf H^\top=h[2r]\mathbf I_2$ 不产生泄漏；而奇抽头颠倒奇偶相位并跨越块边界。

取最简一拍延迟 $d[n]=x[n-1]$（仅 $h[1]=1$），多相块方程为：

$$\begin{bmatrix}d[2m]\\d[2m+1]\end{bmatrix}=\underbrace{\begin{bmatrix}0&0\\1&0\end{bmatrix}}_{\mathbf P_0}\begin{bmatrix}x[2m]\\x[2m+1]\end{bmatrix}+\underbrace{\begin{bmatrix}0&1\\0&0\end{bmatrix}}_{\mathbf P_1}\begin{bmatrix}x[2m-2]\\x[2m-1]\end{bmatrix}.$$

记子带输出 $\vec d_{\mathrm{sb},m}=\mathbf H[d[2m],d[2m+1]]^\top$，左乘 $\mathbf H$ 并插入 $\mathbf H^\top\mathbf H=\mathbf I_2$，算得子带传递矩阵 $\mathbf G_0=\frac{1}{2}\begin{bmatrix}1&1\\-1&-1\end{bmatrix}$ 与 $\mathbf G_1=\frac{1}{2}\begin{bmatrix}1&-1\\1&-1\end{bmatrix}$。

以子带块延迟 $z_b^{-1}=z_{\mathrm{full}}^{-2}$ 写出子带 $z$ 域传递矩阵：

$$\mathbf G(z_b)=\mathbf G_0+z_b^{-1}\mathbf G_1=\frac{1}{2}\begin{bmatrix}1+z_b^{-1}&1-z_b^{-1}\\z_b^{-1}-1&-(1+z_b^{-1})\end{bmatrix}.\tag{A-4}$$

两条非对角跨带项 $G_{01}(z_b)=(1-z_b^{-1})/2$ 与 $G_{10}(z_b)=(z_b^{-1}-1)/2$ 非零（[Gilloire & Vetterli, 1992](https://doi.org/10.1109/78.149989)）。用四点输入 $x=[1,1\mid 0,0]$ 验算：高带输入 $u_1[m]\equiv 0$，而一拍延迟输出 $d=[0,1\mid 1,0]$ 的高带输出为 $[-1/\sqrt{2}, +1/\sqrt{2}]$。对角模型面对全零高带输入只能输出全零，漏掉全部高带回声；全交叉模型经由 $u_0\to d_{\mathrm{sb},1}$ 精确重构全部高带回声。

### 3.2 全交叉更新与工业过采样 / NSAF 路线

未知路径下，设 $2\times 2\times K$ 实权重张量 $W_{i,j,k}$（$K=\lfloor L/2\rfloor+1$），每块以汇集全部输入带能量的公共分母更新：

$$\begin{aligned}
\hat d_{\mathrm{sb},i}&=\sum_{j=0}^{1}\sum_{k=0}^{K-1}W_{i,j,k}U_{j,k},\qquad
e_i=d_{\mathrm{sb},i}-\hat d_{\mathrm{sb},i},\\
D&=\varepsilon_{\mathrm{nlms}}+\sum_{j=0}^{1}\sum_{k=0}^{K-1}U_{j,k}^2,\qquad
W_{i,j,k}^{+}=W_{i,j,k}+\mu\frac{e_iU_{j,k}}{D}.
\end{aligned}\tag{A-5}$$

然而无约束全交叉矩阵含 $4K$ 个实参数，反超原时域 $L$ 个抽头。因此现代工业子带 AEC 普遍走两条路线：

1. **过采样滤波器组（Oversampled Filter Bank）**：令抽取倍数小于子带数并设计高阻带衰减原型滤波器，将相邻通带混叠压至噪声底以下，从而安全退回对角逐带更新；
2. **归一化子带自适应滤波（NSAF）**（[Lee & Gan, 2004](https://doi.org/10.1109/LSP.2004.833445)）：仅用子带白化误差更新单一一条**全带时域抽头向量**，从根源避开合成混叠与参数膨胀。

---

## 四、比例步长（PNLMS / IPNLMS）与仿射投影（APA）

### 4.1 IPNLMS：稀疏路径的加权最小扰动解

对于主峰稀疏的回声路径，PNLMS（[Duttweiler, 2000](https://doi.org/10.1109/89.861368)）与 IPNLMS（[Benesty & Gay, 2002](https://cris.technion.ac.il/en/publications/an-improved-pnlms-algorithm/)；[Benesty 等, 2004](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2004/defevent/papers/cr1026.pdf)）通过参数 $\kappa\in[-1,1]$ 线性混合均匀探索与比例更新：

$$\begin{aligned}
g_l&=\frac{1-\kappa}{2L}+\frac{(1+\kappa)\lvert\hat w_l\rvert}{2\|\hat{\vec w}\|_1+\varepsilon_g},\\
\hat{\vec w}^{+}&=\hat{\vec w}+\mu\frac{e\,\mathbf G\vec x}{\vec x^\top\mathbf G\vec x+\delta}\qquad\bigl(\mathbf G=\operatorname{diag}(g_0,\ldots,g_{L-1})\bigr).
\end{aligned}\tag{A-6}$$

在忽略极小正则 $\delta$ 且 $\mu=1$ 时，式(A-6)正是加权最小扰动优化 $\min_{\Delta\vec w}\frac{1}{2}\Delta\vec w^\top\mathbf G^{-1}\Delta\vec w$（约束 $\vec x^\top\Delta\vec w=e$）的拉格朗日唯一解：幅值大的抽头惩罚 $g_l^{-1}$ 更小，允许迈出更大步幅；后验残差满足 $e^+=\bigl(1-\mu\frac{\vec x^\top\mathbf G\vec x}{\vec x^\top\mathbf G\vec x+\delta}\bigr)e$，要求 $0<\mu<2$。

边界核查：$\kappa=-1$ 退化为 $\varepsilon_{\mathrm{NLMS}}=L\delta_{\mathrm{IPNLMS}}$ 的标准 NLMS；$\kappa=+1$ 为纯比例项，全零初值起步会因 $\lvert\hat w_l\rvert=0$ 卡死在零点，工程常取 $\kappa\in[-0.5,0]$。

以两抽头手算验算，取 $\hat{\vec w}=[0.8,0.2]^\top, \vec x=[1,1]^\top, d=1.2, \mu=1$，先验残差 $e=0.2$：

- **忽略正则（$\varepsilon_g\to 0,\delta\to 0$）**：$\kappa=0$ 得 $g=[0.65, 0.35]$，增量为 $[0.13, 0.07]^\top$；$\kappa=-1$ 得均分 $[0.10, 0.10]^\top$；
- **显式正则（$\varepsilon_g=2, \delta=0.25$）**：$\kappa=0$ 时 $g_0=0.25+0.8/4=0.45, g_1=0.25+0.2/4=0.30$（注意 $g_0+g_1=0.75\neq 1$），分母 $1.0$，增量为 $[0.09, 0.06]^\top$。

### 4.2 仿射投影（APA）：核推入降维与 AR(1) 噪声放大证明

**1. 约束投影与核推入降维**
记最近 $K_n\le K$ 拍回归矩阵 $\mathbf U_n=[\vec x_n,\ldots,\vec x_{n-K_n+1}]\in\mathbb{R}^{L\times K_n}$、观测向量 $\vec d_n$、用同一旧权重 $\vec w_{n-1}$ 重算的整窗误差 $\vec e_n^-=\vec d_n-\mathbf U_n^\top\vec w_{n-1}$（切忌拼接过去输出过的历史残差）以及 Gram 矩阵 $\mathbf G_n=\mathbf U_n^\top\mathbf U_n$（[Ozeki & Umeda, 1984](https://doi.org/10.1002/ecja.4400670503)；[Rey et al., 2004](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2004/defevent/papers/cr1033.pdf)）。

最小化带对角加载的岭回归目标 $\mathcal J_\delta(\Delta\vec w)=\|\mathbf U_n^\top\Delta\vec w-\vec e_n^-\|_2^2+\delta\|\Delta\vec w\|_2^2$，得 $L\times L$ 方程 $(\mathbf U_n\mathbf U_n^\top+\delta\mathbf I_L)\Delta\vec w_\delta=\mathbf U_n\vec e_n^-$。

利用结合律 $(\mathbf U_n\mathbf U_n^\top+\delta\mathbf I_L)\mathbf U_n=\mathbf U_n(\mathbf G_n+\delta\mathbf I_{K_n})$ 推出**核推入恒等式** $(\mathbf U_n\mathbf U_n^\top+\delta\mathbf I_L)^{-1}\mathbf U_n=\mathbf U_n(\mathbf G_n+\delta\mathbf I_{K_n})^{-1}$，将复杂度从 $O(L^3)$ 降至 $O(LK_n^2+K_n^3)$：

$$\begin{aligned}
(\mathbf G_n+\delta\mathbf I_{K_n})\vec\alpha_{\delta,n}&=\vec e_n^-,\qquad
\vec w_n=\vec w_{n-1}+\mu\mathbf U_n\vec\alpha_{\delta,n},\\
\vec e_n^+&=\bigl[\mathbf I_{K_n}-\mu\mathbf G_n(\mathbf G_n+\delta\mathbf I_{K_n})^{-1}\bigr]\vec e_n^-.
\end{aligned}\tag{A-7}$$

当 $K_n=1$ 时式(A-7)精确退化为 NLMS。需注意高阶 APA 的**双讲窗口记忆效应**：双讲冻结结束恢复时，若未清空最近 $K$ 拍含近端语音的观测窗，残留双讲样本会通过 $\vec e_n^-$ 立刻拉偏权重。

**2. $K=2$ 的 Gram–Schmidt 预白化与 $1/(1-\rho^2)$ 噪声放大证明**

对两列窗口 $\mathbf U_n=[\vec x_n,\vec x_{n-1}]$，令经验投影系数 $\hat\rho_n=(\vec x_n^\top\vec x_{n-1})/\|\vec x_{n-1}\|_2^2$ 与正交新息方向 $\vec\phi_n=\vec x_n-\hat\rho_n\vec x_{n-1}$（$\vec\phi_n\perp\vec x_{n-1}$）。

记 $\mathbf T_n=\begin{bmatrix}1&0\\\hat\rho_n&1\end{bmatrix}$，则 $\mathbf U_n=[\vec\phi_n,\vec x_{n-1}]\mathbf T_n$ 且 $\mathbf G_n=\mathbf T_n^\top\operatorname{diag}(\|\vec\phi_n\|_2^2,\|\vec x_{n-1}\|_2^2)\mathbf T_n$。代入无正则 APA 更新并约去 $\mathbf T_n\mathbf T_n^{-1}=\mathbf I_2$：

$$\Delta\vec w_n=\mu\frac{e_0^--\hat\rho_n e_1^-}{\|\vec\phi_n\|_2^2}\,\vec\phi_n+\mu\frac{e_1^-}{\|\vec x_{n-1}\|_2^2}\,\vec x_{n-1}.\tag{A-8}$$

在 AR(1) 强有色激励 $x[n]=\rho x[n-1]+u_{\mathrm{in}}[n]$（$\lvert\rho\rvert<1$）下，$\hat\rho_n\approx\rho$，故 $\vec\phi_n\approx\vec u_{\mathrm{in},n}$ 充当一阶预白化滤波器加速收敛；然而其能量骤缩为 $\|\vec\phi_n\|_2^2\approx(1-\rho^2)L\sigma_x^2$。因此当权重逼近真值、受独立白底噪 $v[n]$（方差 $\sigma_v^2$）冲击时，单步均方扰动对比为：

$$\begin{aligned}
\mathbb{E}\!\left[\|\Delta\vec w_n^{(1)}\|_2^2\;\middle|\;\mathbf U_n\right]&\approx\frac{\mu^2\sigma_v^2}{L\sigma_x^2}\quad(\text{NLMS}),\\
\mathbb{E}\!\left[\|\Delta\vec w_{\perp}^{(2)}\|_2^2\;\middle|\;\mathbf U_n\right]&\approx\frac{1}{1-\rho^2}\cdot\frac{\mu^2\sigma_v^2}{L\sigma_x^2}\quad(\text{单点正交方向}),\\
\mathbb{E}\!\left[\|\Delta\vec w_n^{(2)}\|_2^2\;\middle|\;\mathbf U_n\right]&=\mu^2\sigma_v^2\operatorname{tr}(\mathbf G_n^{-1})\approx\frac{2}{1-\rho^2}\cdot\frac{\mu^2\sigma_v^2}{L\sigma_x^2}\quad(\text{两拍白噪声}).
\end{aligned}$$

代入 $\rho=0.98$（$1-\rho^2=0.0396$），仅正交方向单点噪声方差放大即达 $25.25$ 倍（$+14.0\ \mathrm{dB}$），两拍总注入达 $50.5$ 倍。工程提高投影阶数 $K$ 时，必须同步减小稳态步长 $\mu$ 或抬高正则 $\delta$，否则含噪稳态失调地板反劣于 NLMS。

---

## 五、递推最小二乘（RLS）：全历史白化与四道硬门槛

### 5.1 指数加权最小二乘与 Woodbury 递推

对已对齐实数 $L$ 抽头 FIR，设遗忘因子 $0<\lambda\le 1$、初始正则 $\delta>0$，最小化与 [MathWorks `dsp.RLSFilter`](https://www.mathworks.com/help/dsp/ref/dsp.rlsfilter-system-object.html) 一致的指数加权目标：

$$\mathcal J_n(\vec w)=\sum_{i=0}^{n}\lambda^{n-i}(d[i]-\vec w^\top\vec x_i)^2+\lambda^{n+1}\delta\|\vec w-\vec w_{-1}\|_2^2.$$

正规方程 $\mathbf R_n\vec w_n=\vec p_n$ 满足秩一递推 $\mathbf R_n=\lambda\mathbf R_{n-1}+\vec x_n\vec x_n^\top$（初值 $\mathbf R_{-1}=\delta\mathbf I_L$）与 $\vec p_n=\lambda\vec p_{n-1}+\vec x_n d[n]$。

对 $\mathbf P_n=\mathbf R_n^{-1}$ 套用 [数学急救卡 M-04](math-toolbox.md#card-m04) Sherman–Morrison 引理并记 $\vec q_n=\mathbf P_{n-1}\vec x_n$，先导出 $\mathbf P_n=\lambda^{-1}(\mathbf P_{n-1}-\vec K_n\vec q_n^\top)$ 并右乘 $\vec x_n$ 验证 $\mathbf P_n\vec x_n=\vec K_n$，再代入 $\vec w_n=\mathbf P_n(\lambda\vec p_{n-1}+\vec x_n d[n])$ 导出 $O(L^2)$ 标准 RLS 递推：

$$\begin{aligned}
\vec q_n&=\mathbf P_{n-1}\vec x_n,\qquad
\vec K_n=\frac{\vec q_n}{\lambda+\vec x_n^\top\vec q_n},\\
e_n^-&=d[n]-\vec w_{n-1}^\top\vec x_n,\qquad
\vec w_n=\vec w_{n-1}+\vec K_n e_n^-,\\
\mathbf P_n&=\lambda^{-1}(\mathbf P_{n-1}-\vec K_n\vec q_n^\top).
\end{aligned}\tag{A-9}$$

**两抽头双路互验手算**：取 $L=2, \lambda=1/2, \delta=1, \vec w_{-1}=\vec 0$（$\mathbf P_{-1}=\mathbf I_2$），依次送入 $(\vec x_0=[1,0]^\top, d[0]=1)$ 与 $(\vec x_1=[1,1]^\top, d[1]=2)$：

- **$n=0$**：$\vec K_0=[2/3, 0]^\top, \vec w_0=[2/3, 0]^\top, \mathbf P_0=\operatorname{diag}(2/3, 2)$（第 $1$ 抽头未被激励，经 $\lambda^{-1}=2$ 膨胀为 $2$）；
- **$n=1$**：$\vec q_1=[2/3, 2]^\top, \vec K_1=[4/19, 12/19]^\top, e_1^-=4/3$，得 $\vec w_1=[18/19, 16/19]^\top$ 与 $\mathbf P_1=\frac{1}{19}\begin{bmatrix}20&-16\\-16&28\end{bmatrix}$；
- **独立批量复核**：$\mathbf R_1=\frac{1}{4}\mathbf I_2+\frac{1}{2}\begin{bmatrix}1&0\\0&0\end{bmatrix}+\begin{bmatrix}1&1\\1&1\end{bmatrix}=\begin{bmatrix}7/4&1\\1&5/4\end{bmatrix}$，$\mathbf R_1^{-1}=\mathbf P_1$ 且 $\mathbf R_1^{-1}[5/2,2]^\top=\vec w_1$，精确吻合。

### 5.2 有效记忆长度与四道工程门槛

对最近 $J$ 次更新权重 $a_j=\lambda^j$，总权重 $A_J=\sum_{j=0}^{J-1}a_j$ 与有效记忆样本数 $N_{\mathrm{eff},J}=A_J^2/\sum_{j=0}^{J-1}a_j^2$ 的稳态极限为（[MathWorks 在线递归估计文档](https://www.mathworks.com/help/ident/ref/recursiveleastsquaresestimator.html)）：

$$A_\infty=\frac{1}{1-\lambda},\qquad N_{\mathrm{eff},\infty}=\frac{1+\lambda}{1-\lambda}\qquad(0<\lambda<1).$$

例如 $\lambda=0.99$ 时 $A_\infty=100, N_{\mathrm{eff},\infty}=199$。标准全矩阵 RLS 部署至实时 AEC 面临四道硬门槛：（1）双讲极度脆弱，需严密冻结；（2）远端静音 $\vec x_n=\vec 0$ 时 $\mathbf P_n=\lambda^{-1}\mathbf P_{n-1}$ 呈指数膨胀（协方差 windup），须暂停遗忘或限幅；（3）减法更新在有限精度下易丧失正定性，须用 QR/Householder 平方根形式；（4）$L=4096$ 时双精度 $\mathbf P_n$ 独占 $128\ \mathrm{MiB}$ 且每拍需上千万次乘加。

---

## 六、频域分块卡尔曼滤波（PBFDKF）完整推导

> **前置框架**：本节直接建立在第 9 章线性卡尔曼滤波状态空间模型与 [数学急救卡 M-11](math-toolbox.md#card-m11) 之上。核心思想是给每个频点配备两把独立不确定度仪表盘——**路径漂移不确定度 $P_{p,m}^-$** 与**双讲观测干扰方差 $\Psi_m^{\mathrm{DFT}}$**——用二者的连续比值自动实现路径突变加速与双讲软冻结；原始推导参见 [Enzner & Vary (2006)](https://doi.org/10.1016/j.sigpro.2005.09.013)、[Enzner 状态空间综述](https://homepages.ruhr-uni-bochum.de/gerald.enzner/StateSpaceFDAF.html) 与 [Kuech, Mabande & Enzner (2014)](https://doi.org/10.1109/ICASSP.2014.6853806)。

### 6.1 时域状态空间模型与逐频标量对角推导

将长度 $L$ 的时变回声路径 $\vec h_n\in\mathbb{R}^L$ 建模为一阶马尔可夫随机过程，麦克风观测混入近端语音 $s[n]$ 与底噪 $v[n]$：

$$\vec h_n=a\vec h_{n-1}+\Delta\vec h_n,\qquad d[n]=\vec x_n^\top\vec h_n+s[n]+v[n].\tag{A-10}$$

过程协方差 $\mathbf Q=\operatorname{Cov}(\Delta\vec h_n)$ 刻画路径漂移速率，观测方差 $\Psi=\operatorname{Var}(s[n]+v[n])$ 刻画近端双讲与环境噪声。省略频点下标 $k$，记复路径估计 $W_m$、误差方差 $P_m\ge 0$、过程方差 $\Phi_m\ge 0$、观测方差 $\Psi_m>0$，逐频标量对角近似递推如下（非圆对称增强滤波边界见 [Dini & Mandic, 2010](https://www.commsp.ee.ic.ac.uk/~mandic/research/WL_Complex_Stuff/Dini_Mandic_Augmented_Kalman_Filter_Analysis_SSPD_2010.pdf)）：

$$\begin{aligned}
\hat W_m^-&=aW_{m-1},\qquad P_m^-=\lvert a\rvert^2 P_{m-1}+\Phi_m,\\
E_m&=D_m-X_m\hat W_m^-,\qquad K_m=\frac{P_m^- X_m^*}{\lvert X_m\rvert^2 P_m^-+\Psi_m},\\
W_m&=\hat W_m^-+K_m E_m,\qquad P_m=(1-K_m X_m)P_m^-.
\end{aligned}\tag{A-11}$$

**Wirtinger 推导最优标量增益**：记先验误差 $\widetilde W_m^-=W_{\mathrm{true}}-\hat W_m^-$、总观测干扰 $U_m=S_m^{\mathrm{near}}+V_m$，则后验误差 $\widetilde W_m=(1-K_m X_m)\widetilde W_m^--K_m U_m$，后验均方误差为 $P_m(K_m)=\lvert 1-K_m X_m\rvert^2 P_m^-+\lvert K_m\rvert^2\Psi_m$。对共轭变量 $K_m^*$ 求偏导令零：

$$\frac{\partial P_m}{\partial K_m^*}=-(1-K_m X_m)X_m^* P_m^-+K_m\Psi_m=0\;\Longrightarrow\; K_m=\frac{P_m^- X_m^*}{S_m}\quad\bigl(S_m=\lvert X_m\rvert^2 P_m^-+\Psi_m\bigr).$$

将 $K_m S_m=P_m^- X_m^*$ 代回 $P_m(K_m)$，可见 $\lvert K_m\rvert^2 S_m$ 精确抵消交叉项 $-K_m^* X_m^* P_m^-$，留下 $P_m=(1-K_m X_m)P_m^-$，且 $K_m X_m=\lvert X_m\rvert^2 P_m^-/S_m\in[0,1)$ 恰为路径误差方差占总新息方差的份额。

**过程与观测方差估计的边界**：由一阶马尔可夫稳态方差恒等式得 $\hat\Phi_m(k)=(1-\lvert a\rvert^2)\mathbb{E}[\lvert W_m(k)\rvert^2]\approx(1-\lvert a\rvert^2)\lvert W_m(k)\rvert^2$（$a\in[0.99,0.9999]$）。

对观测方差 $\Psi_m$，不能在冷启动或路径突变时直接拿 $\lvert E_m\rvert^2$ 替代，因为总新息方差 $S_m=\lvert X_m\rvert^2 P_m^-+\Psi_m$ 混入了路径失配；单帧受限极大似然估计为 $\hat\Psi_m=\max(0,\lvert E_m\rvert^2-\lvert X_m\rvert^2 P_m^-)$，需先扣减路径不确定度底项并配跨帧平滑。

**标量与复数共轭手算核对**：取 $W_{m-1}=0.2, P_{m-1}=0.5, a=1, \Phi_m=0.1, X_m=2, D_m=1.4, \Psi_m=0.4$，算得 $P_m^-=0.6, E_m=1.0, S_m=2.8, K_m=3/7\approx 0.4286, W_m=22/35\approx 0.6286, P_m=3/35\approx 0.0857$。

若双讲使 $\Psi_m$ 升至 $4$，增益收缩至 $3/16$。在复频点取纯虚参考 $X=\mathrm{j}, P^-=\Psi=1$ 时，分子共轭 $X^*=-\mathrm{j}$ 给出 $K=-\mathrm{j}/2$（确保 $KX=+1/2>0$），漏写共轭会令符号翻反而发散。

### 6.2 时域全矩阵 Joseph 形式与 RLS 的精确代数桥梁

在时域全矩阵模型（状态转移 $\mathbf A$、过程协方差 $\mathbf Q$、标量观测方差 $\Psi$）中，完整实数卡尔曼递推（含 Joseph 稳定化后验协方差）写为：

$$\begin{aligned}
\hat{\vec h}_n^-&=\mathbf A\hat{\vec h}_{n-1},\qquad \mathbf P_n^-=\mathbf A\mathbf P_{n-1}\mathbf A^\top+\mathbf Q,\\
S_n&=\vec x_n^\top\mathbf P_n^-\vec x_n+\Psi,\qquad \vec K_n=\mathbf P_n^-\vec x_n/S_n,\\
\hat{\vec h}_n&=\hat{\vec h}_n^-+\vec K_n(d[n]-\vec x_n^\top\hat{\vec h}_n^-),\qquad \mathbf B_n=\mathbf I_L-\vec K_n\vec x_n^\top,\\
\mathbf P_n&=\mathbf B_n\mathbf P_n^-\mathbf B_n^\top+\vec K_n\Psi\vec K_n^\top.
\end{aligned}\tag{A-12}$$

当 $\mathbf A=\mathbf I_L, \Psi=1$ 且按 $\mathbf P_n^-=\lambda^{-1}\mathbf P_{n-1}$（等价于自适应过程噪声 $\mathbf Q_n=(\lambda^{-1}-1)\mathbf P_{n-1}$）膨胀先验协方差时，式(A-12)卡尔曼增益化为：

$$\vec K_n=\frac{\lambda^{-1}\mathbf P_{n-1}\vec x_n}{1+\lambda^{-1}\vec x_n^\top\mathbf P_{n-1}\vec x_n}=\frac{\mathbf P_{n-1}\vec x_n}{\lambda+\vec x_n^\top\mathbf P_{n-1}\vec x_n},$$

与式(A-9) RLS 增益严格合一。

### 6.3 PBFDKF 密集母式到实用递推的四步完整拆解

将各分区频域权重拼成总状态向量 $\vec w_m=[\vec W_{0,m}^\top,\ldots,\vec W_{P-1,m}^\top]^\top\in\mathbb{C}^{2NP}$。

定义第 $p$ 分块观测算子 $\mathbf H_{p,m}=\mathbf J_{\mathrm{os}}\mathbf F^{-1}\operatorname{diag}(\vec X_{m-p})\in\mathbb{C}^{N\times 2N}$ 及总观测阵 $\mathbf H_m=[\mathbf H_{0,m},\ldots,\mathbf H_{P-1,m}]\in\mathbb{C}^{N\times 2NP}$。设时域干扰协方差 $\mathbf\Psi_m\succ\mathbf 0$，密集矩阵母式为：

$$\begin{aligned}
\hat{\vec w}_m^-&=\mathbf A\hat{\vec w}_{m-1},\qquad \mathbf P_m^-=\mathbf A\mathbf P_{m-1}\mathbf A^H+\mathbf Q,\\
\vec e_m^-&=\vec d_m-\mathbf H_m\hat{\vec w}_m^-,\qquad \mathbf S_m=\mathbf H_m\mathbf P_m^-\mathbf H_m^H+\mathbf\Psi_m,\\
\mathbf K_m&=\mathbf P_m^-\mathbf H_m^H\mathbf S_m^{-1},\qquad \hat{\vec w}_m=\hat{\vec w}_m^-+\mathbf K_m\vec e_m^-,\\
\mathbf P_m&=(\mathbf I_{2NP}-\mathbf K_m\mathbf H_m)\mathbf P_m^-.
\end{aligned}\tag{A-13}$$

全阵维护需要 $O((2NP)^2)$ 存储与高维求逆。令先验协方差取分块对角近似，只保留第 $p$ 分区第 $k$ 频点的标量先验方差 $P_{p,m}^-(k)=\lvert a\rvert^2 P_{p,m-1}(k)+\Phi_{p,m}(k)$，并将有效残差左补零变到频域 $\vec E_m^-=\mathbf F\mathbf J_{\mathrm{os}}^\top\vec e_m^-$，分四步完成无跳步化简：

**第一步：投影阵 $\mathbf C$ 幂等性与伴随观测算子**

由 $\mathbf J_{\mathrm{os}}\mathbf J_{\mathrm{os}}^\top=\mathbf I_N$、$(\mathbf F^{-1})^H=\frac{1}{2N}\mathbf F$ 与 $\mathbf F^H=2N\,\mathbf F^{-1}$ 可知，频域有效区投影阵 $\mathbf C=\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^{-1}$ 满足 $\mathbf C^2=\mathbf C=\mathbf C^H$。

其主对角元恒为 $C_{kk}=\frac{N}{2N}$（一般帧移下为 $R_{\mathrm{hop}}/M_{\mathrm{DFT}}$），伴随观测算子展开为：

$$\begin{aligned}
\mathbf H_{p,m}^H&=\operatorname{diag}(\vec X_{m-p}^*)\,(\mathbf F^{-1})^H\mathbf J_{\mathrm{os}}^\top=\frac{1}{2N}\operatorname{diag}(\vec X_{m-p}^*)\mathbf F\mathbf J_{\mathrm{os}}^\top,\\
\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf H_{p,m}&=\mathbf C\operatorname{diag}(\vec X_{m-p}),\qquad \mathbf H_{p,m}^H\mathbf J_{\mathrm{os}}\mathbf F^H=\operatorname{diag}(\vec X_{m-p}^*)\mathbf C.
\end{aligned}$$

**第二步：证明 $\mathbf C\mathbf D\mathbf C\approx\mathbf D\mathbf C$ 并导出 DFT 域新息协方差**

定义 DFT 域新息协方差 $\mathbf S_m^{\mathrm{DFT}}\triangleq\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf S_m\mathbf J_{\mathrm{os}}\mathbf F^H$，并记对角阵 $\mathbf D\triangleq\operatorname{diag}(d_0,\ldots,d_{2N-1})$，其中 $d_k=\sum_{q=0}^{P-1}\lvert X_{m-q}(k)\rvert^2 P_{q,m}^-(k)$。

在分块对角近似下，对 $\mathbf S_m$ 两端夹乘 $\mathbf F\mathbf J_{\mathrm{os}}^\top$ 与 $\mathbf J_{\mathrm{os}}\mathbf F^H$ 得到：

$$\mathbf S_m^{\mathrm{DFT}}=\mathbf C\mathbf D\mathbf C+\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf\Psi_m\mathbf J_{\mathrm{os}}\mathbf F^H.$$

因 $\mathbf C=\mathbf C^H$ 能量集中于主对角邻域，在主瓣内作缓变谱近似 $d_j\approx d_k$，严格写出第 $(k,k)$ 对角元：

$$(\mathbf C\mathbf D\mathbf C)_{kk}=\sum_{j=0}^{2N-1}\lvert C_{kj}\rvert^2 d_j\approx d_k\sum_{j=0}^{2N-1}\lvert C_{kj}\rvert^2=d_k(\mathbf C^2)_{kk}=d_k C_{kk}=\frac{N}{2N}\,d_k.$$

这一步阐明了为何比例系数是 $\frac{N}{2N}$ 而非 $(\frac{N}{2N})^2$：幂等性 $\mathbf C^2=\mathbf C$ 将两个 $\mathbf C$ 合并成了一次 $\frac{N}{2N}$。于是主对角元为 $S_m^{\mathrm{DFT}}(k)\approx\frac{N}{2N}d_k+\Psi_m^{\mathrm{DFT}}(k)$。

**第三步：证明 DFT 帕塞瓦尔缩放因子 $N$ 与分区卡尔曼增益**

在白噪声基准 $\mathbf S_m=\sigma_S^2\mathbf I_N$ 下，由 $\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^H=2N\,\mathbf C$ 得 $S_m^{\mathrm{DFT}}(k)=2N\sigma_S^2 C_{kk}=N\sigma_S^2$（未归一化 DFT 对 $N$ 个独立采样求和使方差放大 $N$ 倍）。

反求 $\mathbf S_m^{-1}$ 须乘回因子 $N$ 以抵消该放大：对平稳缓变谱有 $\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf S_m^{-1}\vec e_m^-\approx N\operatorname{diag}(\vec S_m^{\mathrm{DFT}})^{-1}\vec E_m^-$。代入第 $p$ 分区增益 $\mathbf K_{p,m}=\operatorname{diag}(\vec P_{p,m}^-)\mathbf H_{p,m}^H\mathbf S_m^{-1}$ 后，$\frac{1}{2N}$ 与 $N$ 合成 $\frac{N}{2N}$：

$$\mathbf K_{p,m}\vec e_m^-=\frac{1}{2N}\operatorname{diag}(\vec P_{p,m}^-\odot\vec X_{m-p}^*)\bigl(\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf S_m^{-1}\vec e_m^-\bigr)\approx\operatorname{diag}\!\left(\frac{\frac{N}{2N}\,\vec P_{p,m}^-\odot\vec X_{m-p}^*}{\vec S_m^{\mathrm{DFT}}}\right)\vec E_m^-=\operatorname{diag}(\vec K_{p,m})\vec E_m^-.$$

**第四步：后验方差收缩与实用六步闭环**

取式(A-13)末行第 $p$ 对角块，并将 $\mathbf K_{p,m}\mathbf H_{p,m}\approx\operatorname{diag}(\vec K_{p,m})\mathbf C\operatorname{diag}(\vec X_{m-p})$ 的 $\mathbf C$ 取主对角近似 $C_{kk}=\frac{N}{2N}$，导出逐分区、逐频点实用 PBFDKF 核心更新（省略 $k$，保留 $\frac{N}{2N}$ 以表征通用帧移比）：

$$\begin{aligned}
S_m^{\mathrm{DFT}}&=\frac{N}{2N}\sum_{q=0}^{P-1}\lvert X_{m-q}\rvert^2 P_{q,m}^- + \Psi_m^{\mathrm{DFT}},\\
K_{p,m}&=\frac{\frac{N}{2N}\,P_{p,m}^- X_{m-p}^*}{S_m^{\mathrm{DFT}}},\\
\widetilde W_{p,m}&=\hat W_{p,m}^-+K_{p,m}E_m^-,\\
P_{p,m}&=\left(1-\frac{N}{2N}\,K_{p,m}X_{m-p}\right)P_{p,m}^-.
\end{aligned}\tag{A-14}$$

第 $m$ 块按六步闭环执行：（1）时间预测 $\hat W_{p,m}^-=aW_{p,m-1}, P_{p,m}^-=\lvert a\rvert^2 P_{p,m-1}+\Phi_{p,m}$；（2）重叠保存求先验残差 $\vec e_m^-$ 与左补零谱 $\vec E_m^-$；（3）更新 $\Psi_m^{\mathrm{DFT}}$ 与 $\Phi_{p,m}$；（4）按式(A-14)更新候选权重 $\widetilde W_{p,m}$ 与后验方差 $P_{p,m}$；（5）施加时域清零投影 $\vec W_{p,m}=\mathbf G\widetilde{\vec W}_{p,m}$ 提交正式权重；（6）推进参考谱延迟线。

**无噪单分区极限与最小两块闭环手算**
当 $P=1, \Psi_m^{\mathrm{DFT}}\to 0$ 时，分子分母的 $\frac{N}{2N}$ 约去，得 $K_{0,m}\to 1/X_m$（对应步长 $1$），后验方差收缩因子为 $1-\frac{N}{2N}=\frac{1}{2}$，如实反映 $N$ 个有效观测约束了 $2N$ 维未投影频谱的一半自由度。

取 $N=2, P=1$（$\frac{N}{2N}=\frac{1}{2}$）、真路径 $h=[1,0]$、$a=1, \Phi_m=0$、初值 $W_{0,-1}=0, P_{0,-1}=2$：

1. **第 $m=0$ 块（远端单讲，$\Psi_0^{\mathrm{DFT}}=1/2$）**：$u_0=[0,0,1,0]\Rightarrow\vec X_0=[1,-1,1,-1]^\top$，$\vec d_0=[1,0]^\top\Rightarrow\vec E_0^-=\vec X_0$。式(A-14)得 $S_0^{\mathrm{DFT}}=3/2, K_{0,0}=\frac{2}{3}X_0^*, \widetilde W_{0,0}=2/3$；投影 $\mathbf G$ 保持 $\vec w_{0,0}=[2/3, 0]^\top$，后验方差收缩至 $P_{0,0}=(1-\frac{1}{2}\cdot\frac{2}{3})\cdot 2=4/3$。
2. **第 $m=1$ 块（双讲突发，近端 $\vec s_1=[2,0]^\top$）**：$u_1=[1,0,1,0]\Rightarrow\vec X_1=[2,0,2,0]^\top$，$\vec d_1=[3,0]^\top$ 得 $\vec e_1^-=[7/3,0]^\top$。活跃频点 $k\in\{0,2\}$ 上 $\frac{1}{2}\lvert X_1\rvert^2 P_{0,1}^-=8/3$：
    - **漏检双讲（沿用 $\Psi_1^{\mathrm{DFT}}=1/2$）**：$S_1^{\mathrm{DFT}}=19/6, K_{0,1}=8/19$，经 $\mathbf G$ 投影后首抽头冲过真值 $1$ 偏至 $22/19\approx 1.158$（$P_{0,1}=44/57$）；
    - **抬升观测方差（$\Psi_1^{\mathrm{DFT}}=10$）**：$S_1^{\mathrm{DFT}}=38/3, K_{0,1}=2/19$，首抽头仅微调至 $15/19\approx 0.789$（$P_{0,1}=68/57\approx 1.193$），自动借软门控挡住双讲冲击。

**边界提示**：式(A-14)舍弃了跨频点与跨分区相关性；立体声多路高度相关播放需保留同分区内 $2\times 2$ 跨声道协方差块（如 [Zhu et al., 2021](https://www.isca-archive.org/interspeech_2021/zhu21d_interspeech.pdf) 的 SD-PBFDKF）。

### 6.4 PBFDKF 频域卡尔曼增益与状态转移协方差最优闭式收敛推导

式(A-14)给出了实用 PBFDKF 的逐块递推，但工程调参还需回答三个核心问题：在平稳激励下后验方差 $P_{p,m}(k)$ 会收敛到什么闭式极限？状态转移协方差 $\Phi_{p,m}(k)$ 与残余回声功率谱如何由模型参数闭式确定？不同帧移重叠率 $\rho_{\mathrm{os}}=R_{\mathrm{hop}}/M_{\mathrm{DFT}}$（$50\%$ 重叠保存时 $\rho_{\mathrm{os}}=N/(2N)=1/2$）如何影响收敛速率与稳态失调？

**1. 标量离散代数里卡提方程（DARE）与唯一闭式正根**

固定频点 $k$（以下简记），考虑单分区 $P=1$、平稳宽带激励 $\mathbb{E}[\lvert X[k,\ell]\rvert^2]=\sigma_X^2>0$、一阶马尔可夫系数 $\alpha=\lvert a\rvert^2\in(0,1]$、恒定过程方差 $\phi=\Phi>0$ 与干扰方差 $r=\Psi^{\mathrm{DFT}}>0$。令有效激励强度 $s\triangleq\rho_{\mathrm{os}}\sigma_X^2>0$，由式(A-14)写出先验方差到后验方差的迭代映射：

$$K[k,\ell]\,X[k,\ell]=\frac{s\,P^-[k,\ell]}{s\,P^-[k,\ell]+r},\qquad
P[k,\ell]=\left(1-\rho_{\mathrm{os}}\frac{s\,P^-[k,\ell]}{s\,P^-[k,\ell]+r}\right)P^-[k,\ell]=\frac{(1-\rho_{\mathrm{os}})s\bigl(P^-[k,\ell]\bigr)^2+r\,P^-[k,\ell]}{s\,P^-[k,\ell]+r}.$$

将稳态时间预测方程 $P_\infty^-=\alpha P_\infty+\phi$ 与上式联立，两边同乘正分母 $s P_\infty^-+r$ 并整理关于 $P_\infty^-$ 的二次方程：

$$\underbrace{\bigl[1-\alpha(1-\rho_{\mathrm{os}})\bigr]s}_{A_q>0}\,(P_\infty^-)^2 + \underbrace{\bigl[(1-\alpha)r-s\phi\bigr]}_{B_q}\,P_\infty^- - r\phi = 0.\tag{A-15}$$

检验正根唯一性：因 $\alpha\in(0,1]$ 且 $\rho_{\mathrm{os}}\in(0,1]$，故 $1-\alpha(1-\rho_{\mathrm{os}})\ge\rho_{\mathrm{os}}>0$，必有 $A_q>0$；同时常数项 $-r\phi<0$，判别式 $\Delta_q=B_q^2+4A_qr\phi>B_q^2$。因此式(A-15)存在**唯一正实稳态先验方差与对应最优稳态增益幅值**：

$$P_\infty^-(k)=\frac{-B_q+\sqrt{B_q^2+4A_q r\phi}}{2A_q},\qquad
\lvert K_\infty(k)\rvert=\frac{\rho_{\mathrm{os}} P_\infty^-(k)\,\sigma_X(k)}{s\,P_\infty^-(k)+r}.\tag{A-16}$$

**四组退化极限自检**：

- **无重叠标量卡尔曼极限（$\rho_{\mathrm{os}}=1$）**：此时 $A_q=s$，在 $\alpha=1$ 随机游走下退化为 $P_\infty^-=\bigl(\phi+\sqrt{\phi^2+4\phi r/s}\bigr)/2$，与经典标量卡尔曼稳态解吻合；
- **静态路径极限（$\phi\to 0,\ \alpha=1$）**：$B_q=0, r\phi=0\implies P_\infty^-\to 0$，误差方差按 $O(1/\ell)$ 收敛至零；
- **强双讲极限（$r\to\infty,\ \alpha<1$）**：$B_q\approx(1-\alpha)r\gg\sqrt{A_q r\phi}$，展开得 $P_\infty^-\to\phi/(1-\alpha)=\sigma_W^2$（回归路径先验总方差），而 $\lvert K_\infty\rvert\sim O(1/r)\to 0$，自动软刹车；
- **高信噪比无双讲极限（$r\to 0,\ s\phi>0$）**：$B_q=-s\phi\implies P_\infty^-\to\phi/\bigl[1-\alpha(1-\rho_{\mathrm{os}})\bigr]$。当 $\rho_{\mathrm{os}}=1/2,\ \alpha=1$ 时得 $P_\infty^-=2\phi$，准确反映 $50\%$ 重叠保存每块仅观测 $2N$ 维频谱的一半自由度。

**2. 压缩映射收敛界、最优状态转移协方差与 SS-RES 残余谱闭式估计**

将式(A-15)前一步映射记为 $P_{\ell+1}^-=\mathcal T(P_\ell^-)\triangleq \alpha P_\ell+\phi$。对 $\mathcal T(P)$ 关于 $P>0$ 求导并利用 $sP/(sP+r)\in(0,1)$ 化简，得一阶导数：

$$\mathcal T'(P)=\alpha\left[1-\rho_{\mathrm{os}}+\rho_{\mathrm{os}}\left(\frac{r}{sP+r}\right)^2\right]\in\bigl(\alpha(1-\rho_{\mathrm{os}}),\ \alpha\bigr).$$

可见在任意有限激励 $s>0$ 与 $\alpha<1$（或 $P\ge P_{\min}>0$）下，$\mathcal T$ 是严格单调增压缩映射，满足一致压缩常数 $\gamma_{\mathrm{con}}=\sup_{P\ge P_{\min}}\mathcal T'(P)<1$，故误差方差按几何速率 $\lvert P_\ell^--P_\infty^-\rvert\le\gamma_{\mathrm{con}}^\ell\lvert P_0^--P_\infty^-\rvert$ 全局收敛至唯一不动点 $P_\infty^-$，不依赖初始猜测 $P_0^->0$。

对状态转移协方差 $\Phi_p[k,\ell]$，由一阶马尔可夫稳态二阶矩恒等式 $\mathbb{E}[\lvert W_p\rvert^2]=\lvert a\rvert^2\mathbb{E}[\lvert W_p\rvert^2]+\Phi_p$，结合路径突变补偿项 $\Delta\Phi_{\mathrm{epc}}[k,\ell]$ 与多分区状态不确定度，得到最优过程方差闭式估计及**状态空间残余回声功率谱（SS-RES）**：

$$\Phi_p^\star[k,\ell]=(1-\lvert a\rvert^2)\,\mathbb{E}\!\left[\lvert W_p[k,\ell]\rvert^2\right]+\Delta\Phi_{\mathrm{epc}}[k,\ell],\qquad
\hat\Phi_{e_{\mathrm{res}}}[k,\ell]=\rho_{\mathrm{os}}\sum_{p=0}^{P-1}\lvert X[k,\ell-p]\rvert^2 P_p[k,\ell].\tag{A-17}$$

**最小手算复核**：取 $\rho_{\mathrm{os}}=1/2,\ \sigma_X^2=4$（$s=2$）、$\alpha=0.98,\ \phi=0.04,\ r=0.5$。代入式(A-15)得 $A_q=[1-0.98\times 0.5]\times 2=1.02$、$B_q=0.02\times 0.5-2\times 0.04=-0.07$、$4A_q r\phi=0.0816$，式(A-16)给出唯一正根 $P_\infty^-=(0.07+\sqrt{0.0049+0.0816})/2.04\approx 0.1785$，对应后验方差 $P_\infty=(0.1785-0.04)/0.98\approx 0.1413$、增益乘积 $K_\infty X\approx 0.4165$ 及局部收缩率 $\alpha(1-\rho_{\mathrm{os}}K_\infty X)\approx 0.7759$（约 $10$ 块可将初始偏差压至 $8\%$ 以下）。

**失效边界**：若房间内人员走动引起路径突变但仍沿用纯稳态估计 $\Delta\Phi_{\mathrm{epc}}=0$，且观测方差直接取 $\hat\Psi^{\mathrm{DFT}}\leftarrow\lvert E^-\rvert^2$，则突变飙升的残差会被误判为双讲、令 $r$ 暴涨并锁死滤波器；工程需配阴影滤波器或残余比检测器在单讲突变时主动注入 $\Delta\Phi_{\mathrm{epc}}>0$。

---

## 七、七类线性自适应算法总选型与工业引擎对照

### 7.1 七类线性自适应结构选型坐标系

| 算法 | 每样本主要计算 | 收敛受什么影响 | 双讲更新控制 | 适用条件 |
|---|---|---|---|---|
| 时域 NLMS | $O(L)$；能量递推约 $2L$ | 输入谱条件数、步长、路径变化 | 需外部冻结或连续步长控制 | 路径很短，或教学/极简验证 |
| 比例更新 IPNLMS | $O(L)$，另加比例权重计算 | 稀疏路径初期更快；稠密尾声收益有限 | 仍需外部双讲控制 | 冲激响应具有显著稀疏主峰 |
| 仿射投影 APA | 直接实现约 $O(LK^2+K^3)$ | 投影阶数 $K$、列相关性、正则 $\delta$ 与噪声 | 冻结后窗口留双讲历史，须清窗 | 小阶数（$K=2$～$4$）加速有色语音 |
| 分区频域 PBFDAF | 无约束约 $O(\log N+L/N)$；约束另加 $O((L/N)\log N)$ | 逐频功率归一化、块长 $N$ 与约束周期 | 需外部冻结或连续步长调节 | 中长混响路径实时设备主流 |
| 子带自适应 SAF | 滤波器组加低速短滤波 | 子带谱平坦度、过采样率或跨带耦合 | 仍需外部双讲控制 | 前端已有过采样分析—合成组 |
| 递推最小二乘 RLS | 全矩阵 $O(L^2)$（存储亦 $O(L^2)$） | 遗忘因子 $\lambda$、初始正则与静音保护 | 对双讲和静音极敏感，须严密门控 | 极低阶模块或离线基准 |
| 频域卡尔曼 PBFDKF | 频域分区外另维护误差与噪声方差 | 过程方差 $\mathbf Q$ 与观测方差 $\mathbf\Psi$ 估计精度 | 抬升 $\mathbf\Psi$ 天然实现逐频软门控 | 路径时变频繁、需精细平衡双讲的终端 |

### 7.2 工业引擎变体对照：WebRTC AEC3 vs SpeexDSP

| 工程维度 | WebRTC AEC3 | SpeexDSP |
|---|---|---|
| **核心频域架构** | 外部 $10\ \mathrm{ms}$ 帧内部重组为 $64$ 点块（$2N=128$ 基-2 FFT，$16\ \mathrm{kHz}$ 最低子带每块 $4\ \mathrm{ms}$） | 交替无约束多延迟块频域滤波（AUMDF）；$P>1$ 时每块固定投影首分区 $p=0$，尾部其余分区轮流投影一个，约束变换对数压缩至全投影的 $2/P$ |
| **双滤波器 / 学习率机制** | **主/阴影双滤波器**：主滤波器保守步长抗双讲，阴影滤波器激进类 NLMS 探路径突变；动态择优交叉淡化输出；阴影残差连续 $5$ 块劣于主滤波器时将主系数拷回阴影复位 | 通过输出与估计回声功率谱变化的线性回归估计回声泄漏，按估计残余回声功率与总误差功率之比连续调节学习率（[Valin, 2007](https://jmvalin.ca/papers/valin_tasl2007.pdf)） |
| **延迟对齐与时序陷阱** | 环形参考缓冲配两级延迟跟踪（降采样匹配滤波直方图 + 主滤波器主峰对齐至 $64$ 点块索引）；宿主报告总缓冲延迟超 $0$～$500\ \mathrm{ms}$ 截断告警 | 异步播放/采集接口遇采集早于播放或参考欠载（underrun）时会直接原样旁路原始麦克风帧，且单声道排队不适用交织多通道流 |
| **残余抑制与调试建议** | 线性抵消深度联动残余谱估计（线性缩放 + 晚期指数尾 + 饱和裕量）驱动 RES/CNG；联调须双取点导出线性残差与最终输出 | 由独立预处理器承接残余抑制；上机联调前须先查欠载计数并用错开时刻单脉冲验证声道映射 |

### 7.3 WebRTC AEC3 主/影子双滤波器切换判据与线性 ERLE 置信度估计

第 6 章正文概述了 WebRTC AEC3（Chromium `modules/audio_processing/aec3/`）将外部 $10\ \mathrm{ms}$ 帧重组为 $64$ 样本内部块（$2N=128$ 点 FFT、$65$ 个单边频点）的系统框图；上游源码已将旧名主/影子双滤波器（`MainFilter / ShadowFilter`）重命名为 `RefinedFilter / CoarseFilter`。本节补充双滤波器切换的数学判据与线性 ERLE 置信度估计方程。

**1. 主/影子双滤波器并行结构与非对称迟滞切换判据**

记第 $\ell$ 块（$N=64$ 样本）的主滤波器先验残差 $\vec e_{\mathrm{ref}}[\ell]$、影子滤波器残差 $\vec e_{\mathrm{crs}}[\ell]$ 与麦克风块 $\vec d[\ell]$，其时域块能量分别为 $E_{\mathrm{ref}}^2[\ell]=\|\vec e_{\mathrm{ref}}[\ell]\|_2^2$、$E_{\mathrm{crs}}^2[\ell]=\|\vec e_{\mathrm{crs}}[\ell]\|_2^2$ 与 $D^2[\ell]=\|\vec d[\ell]\|_2^2$。影子滤波器采用较大固定步长快速追赶路径突变，主滤波器则采用基于回声泄漏与误差功率谱的准卡尔曼保守步长（`RefinedFilterUpdateGain`）抵御双讲冲击。

`SubtractorOutputAnalyzer` 维护连续优胜计数器 $c_{\mathrm{sw}}[\ell]$，按以下非对称双阈值迟滞规则决定系数拷贝方向（典型阈值 $\eta_{\mathrm{sw}}\approx 0.7,\ \eta_d\approx 0.5,\ \eta_{\mathrm{div}}\approx 1.5,\ N_{\mathrm{sw}}=5$ 块）：

$$\begin{cases}
\mathbf W_{\mathrm{ref}}\leftarrow\mathbf W_{\mathrm{crs}},\ c_{\mathrm{sw}}\leftarrow 0, & \text{若连续 }N_{\mathrm{sw}}\text{ 块满足 } E_{\mathrm{crs}}^2[\ell]<\eta_{\mathrm{sw}}E_{\mathrm{ref}}^2[\ell]\ \text{且}\ E_{\mathrm{crs}}^2[\ell]<\eta_d D^2[\ell],\\[4pt]
\mathbf W_{\mathrm{crs}}\leftarrow\mathbf W_{\mathrm{ref}},\ c_{\mathrm{sw}}\leftarrow 0, & \text{若 } E_{\mathrm{crs}}^2[\ell]>\eta_{\mathrm{div}}E_{\mathrm{ref}}^2[\ell]\ \text{（影子遇双讲发散回拉）}.
\end{cases}\tag{A-18}$$

第一条分支附加 $E_{\mathrm{crs}}^2[\ell]<\eta_d D^2[\ell]$ 约束的物理意义明确：只有在影子滤波器确实带来显著真实回声衰减（而非主滤波同样发散）时才允许覆盖主滤波器；第二条分支则在双讲冲击影子滤波器瞬间及时把保守主系数拷回影子，防止影子长久发散。

```text
  x[l] (对齐) ──┬──► RefinedFilter (主: 准卡尔曼) ──► e_ref[l], y_ref[l]
                └──► CoarseFilter  (影: 快步长)   ──► e_crs[l], y_crs[l]
                                   │
                                   ▼
                [SubtractorOutputAnalyzer 非对称切换判据 (A-18)]
                  连续 5 块影胜主 -> W_ref <- W_crs (快速接管)
                  影残差 > 1.5 主 -> W_crs <- W_ref (双讲回拉)
                                   │
                                   ▼
                [ErleEstimator 非对称平滑 + ReverbModel -> R^2 (A-19)]
                                   │
                                   ▼
                [SuppressionGain + CNG 舒适噪声补底 -> 输出 10 ms 帧]
```

**2. 线性回声 ERLE 置信度估计与残余回声谱联动**

仅在远端充分激励（$\bar X^2[k,\ell]>\tau_X$）且线性预测显著高于本底噪底时，`ErleEstimator` 才计算逐频瞬时回声返回损耗增强比 $\widehat{\mathrm{ERLE}}_{\mathrm{inst}}[k,\ell]=\bar Y_{\mathrm{ref}}^2[k,\ell]/\max(\bar E_{\mathrm{ref}}^2[k,\ell],\varepsilon_{\mathrm{reg}})$。为防双讲阶段高估线性抵消能力（漏回声）并保证路径突变瞬间迅速降级，ERLE 置信度采用**慢升快降的非对称递归平滑**（$0<\alpha_{\uparrow}\ll\alpha_{\downarrow}<1$）：

$$\begin{aligned}
\widehat{\mathrm{ERLE}}[k,\ell] &= \begin{cases}
(1-\alpha_{\uparrow})\,\widehat{\mathrm{ERLE}}[k,\ell-1]+\alpha_{\uparrow}\,\widehat{\mathrm{ERLE}}_{\mathrm{inst}}[k,\ell], & \widehat{\mathrm{ERLE}}_{\mathrm{inst}}>\widehat{\mathrm{ERLE}}[k,\ell-1],\\
(1-\alpha_{\downarrow})\,\widehat{\mathrm{ERLE}}[k,\ell-1]+\alpha_{\downarrow}\,\widehat{\mathrm{ERLE}}_{\mathrm{inst}}[k,\ell], & \text{否则},
\end{cases}\\[4pt]
R_{\mathrm{rev}}^2[k,\ell] &= \gamma_{\mathrm{rev}}R_{\mathrm{rev}}^2[k,\ell-1]+(1-\gamma_{\mathrm{rev}})\,\beta_{\mathrm{rev}}\bar Y_{\mathrm{ref}}^2[k,\ell],\\[4pt]
R^2[k,\ell] &= \begin{cases}
\dfrac{\bar Y_{\mathrm{ref}}^2[k,\ell]}{\max\!\bigl(\widehat{\mathrm{ERLE}}_{\mathrm{eff}}[k,\ell],\,1\bigr)} + R_{\mathrm{rev}}^2[k,\ell], & \text{线性未饱和区},\\[6pt]
\kappa_{\mathrm{sat}}\,\widehat{\mathrm{ERL}}[k,\ell]\,\bar X^2[k,\ell] + R_{\mathrm{rev}}^2[k,\ell], & \text{饱和削波区（SaturatedEcho）}.
\end{cases}
\end{aligned}\tag{A-19}$$

其中 $\widehat{\mathrm{ERLE}}_{\mathrm{eff}}[k,\ell]\in[1,\mathrm{ERLE}_{\max}]$ 融合逐频估计与全带下界置信度，$\gamma_{\mathrm{rev}}\in(0,1)$ 对应超出 $48\text{～}52\ \mathrm{ms}$ 线性窗外的房间指数混响尾衰减率。最终 `SuppressionGain` 依据 $R^2[k,\ell]$、误差功率与本底噪声谱计算平滑维纳增益 $G[k,\ell]$，并由 CNG 按功率守恒补足舒适噪声。

---

## 八、神经—物理混合 AEC 端到端复数梯度推导（NKF-AEC 与 Align-ULCNet）

第 6 章正文介绍了从纯线性 AEC 到神经—物理混合 AEC 的工程演进。在把线性自适应滤波或潜空间对齐模块嵌入端到端复数神经网络联合训练时，梯度必须严格穿过复数状态递推与幂律压缩算子。本节依据 [数学急救卡 M-07](math-toolbox.md#card-m07) 的 Wirtinger 复微积分，完整推导 **NKF-AEC** 与 **Align-ULCNet** 两类代表架构的复数反向传播梯度。

### 8.1 NKF-AEC：复数 GRU 卡尔曼增益与跨时间步递归反传（TBPTT）

**神经卡尔曼滤波（NKF-AEC）**（[Yang et al., 2022](https://arxiv.org/abs/2207.11388)；综述见 [Seidel et al., 2025](https://arxiv.org/abs/2501.16367)）保留线性多抽头频域卷积结构，在每个频点 $k$ 上维护 $L$ 抽头复路径估计 $\hat{\vec h}[k,\ell]\in\mathbb{C}^L$ 与远端滞后向量 $\vec x[k,\ell]\in\mathbb{C}^L$，并由跨频共享的轻量复数 GRU（KGNet，隐维 $L^2+2$，如 $L=4$ 时仅 $18$ 隐单元、全网约 $5.3\mathrm{K}$ 参数）直接预测复卡尔曼增益 $\vec k_\theta[k,\ell]\in\mathbb{C}^L$：

$$E[k,\ell]=D[k,\ell]-\vec x^\top[k,\ell]\hat{\vec h}[k,\ell-1],\qquad
\hat{\vec h}[k,\ell]=\hat{\vec h}[k,\ell-1]+\vec k_\theta[k,\ell]\,E[k,\ell].$$

记线性状态转移矩阵 $\mathbf M[k,\ell]\triangleq\mathbf I_L-\vec k_\theta[k,\ell]\vec x^\top[k,\ell]\in\mathbb{C}^{L\times L}$，使递推写为 $\hat{\vec h}[k,\ell]=\mathbf M[k,\ell]\hat{\vec h}[k,\ell-1]+\vec k_\theta[k,\ell]D[k,\ell]$。给定截断时间窗 $\ell=1,\dots,T_b$ 上的实值复谱损失 $\mathcal J_{\mathrm{NKF}}(\theta)=\sum_{\ell=1}^{T_b}\sum_k\mathcal L\bigl(E[k,\ell], S[k,\ell]\bigr)$，定义伴随状态 $\vec\lambda[k,\ell]\triangleq\frac{\partial\mathcal J_{\mathrm{NKF}}}{\partial\hat{\vec h}^*[k,\ell]}\in\mathbb{C}^L$（即实虚梯度的共轭复合成）。

对全微分 $\mathrm d\mathcal J_{\mathrm{NKF}}$ 逐帧展开：因 $\hat{\vec h}[k,\ell]$ 与 $E[k,\ell]$ 关于 $\hat{\vec h}[k,\ell-1]$ 均全纯（不含共轭项），代入 $\mathrm dE[k,\ell]=-\vec x^\top[k,\ell]\mathrm d\hat{\vec h}[k,\ell-1]$ 与 $\mathrm d\hat{\vec h}[k,\ell]=\mathbf M[k,\ell]\mathrm d\hat{\vec h}[k,\ell-1]+E[k,\ell]\mathrm d\vec k_\theta[k,\ell]$，整理 $2\operatorname{Re}[\cdot]$ 内的共轭转置系数，得到精确的**逆时 Wirtinger 伴随递推与 KGNet 输出复梯度**：

$$\begin{aligned}
\frac{\partial\mathcal J_{\mathrm{NKF}}}{\partial\vec k_\theta^*[k,\ell]} &= E^*[k,\ell]\,\vec\lambda[k,\ell],\\
\vec\lambda[k,\ell-1] &= \bigl(\mathbf I_L-\vec x^*[k,\ell]\vec k_\theta^H[k,\ell]\bigr)\vec\lambda[k,\ell] - \frac{\partial\mathcal L}{\partial E^*[k,\ell]}\,\vec x^*[k,\ell] + \vec g_{\mathrm{in}}[k,\ell],
\end{aligned}\tag{A-20}$$

其中终值条件为 $\vec\lambda[k,T_b]=\vec 0$（若损失同时监督后验残差 $E^+[k,\ell]=D[k,\ell]-\vec x^\top[k,\ell]\hat{\vec h}[k,\ell]$，则在 $\vec\lambda[k,\ell]$ 上同步叠加 $-\frac{\partial\mathcal L}{\partial(E^+)^*}\vec x^*[k,\ell]$），$\vec g_{\mathrm{in}}[k,\ell]$ 表示经由 KGNet 输入特征 $[\Delta\hat{\vec h}, E]$ 传回的神经网络路径梯度。

**梯度爆炸机理与稳定性边界**：式(A-20)的伴随状态沿时间反向连乘转移阵 $\prod_\tau\bigl(\mathbf I_L-\vec x^*[k,\tau]\vec k_\theta^H[k,\tau]\bigr)$。当某批训练样本使该矩阵谱半径持续大于 $1$ 时，长序列反向传播会触发梯度指数爆炸或诱导滤波器走畸形捷径；工程训练必须联合采用适中截断窗长 $T_b$、梯度范数裁剪，或在线性残差支路上叠加显式上界约束损失（如约束递归训练），锁定物理线性滤波轨迹。

### 8.2 Align-ULCNet：潜空间交叉注意力对齐与幂律压缩复谱联合梯度

**Align-ULCNet**（[Shetu et al., 2024](https://arxiv.org/abs/2410.13620)）将前置线性/卡尔曼 AEC 残差 $E[k,\ell]$ 与未对齐远端参考 $X[k,\ell]$ 分别送入轻量因果编码器得到潜空间特征 $\vec z_{\mathrm{near}}[\ell]$ 与 $\vec z_{\mathrm{far}}[\ell]$，再经**滞后窗交叉注意力时间对齐模块（TA）**在候选滞后 $d\in\{0,\dots,d_{\max}-1\}$ 上完成可微软对齐：

$$\alpha[\ell,d]=\frac{\exp\!\bigl(\langle\vec q[\ell],\vec k[\ell-d]\rangle/\sqrt{d_k}\bigr)}{\sum_{j=0}^{d_{\max}-1}\exp\!\bigl(\langle\vec q[\ell],\vec k[\ell-j]\rangle/\sqrt{d_k}\bigr)},\qquad
\vec z_{\mathrm{far}}^{\mathrm{al}}[\ell]=\sum_{d=0}^{d_{\max}-1}\alpha[\ell,d]\,\vec v[\ell-d].$$

即使前置线性滤波器因突发延迟跳变暂时失锁，Softmax 权重对滞后查询向量的梯度 $\frac{\partial\vec z_{\mathrm{far}}^{\mathrm{al}}}{\partial\langle\vec q,\vec k_d\rangle}=\alpha[\ell,d]\bigl(\vec v[\ell-d]-\vec z_{\mathrm{far}}^{\mathrm{al}}[\ell]\bigr)/\sqrt{d_k}$ 仍保持平滑有界，可在潜空间自动把远端特征拉回正确时延槽。

解码器输出增强复谱 $\hat S[k,\ell]$ 后，为兼顾弱辅音高保真度与相位准确度，Align-ULCNet 采用压缩指数 $c\in(0,1)$（典型 $c=0.3$）的**幂律幅值压缩幅值—复谱联合损失**。引入稳定正则偏置 $\varepsilon_{\mathrm{reg}}>0$，记安全幅值 $r_{\hat S}=\bigl(\lvert\hat S\rvert^2+\varepsilon_{\mathrm{reg}}\bigr)^{1/2}$、安全压缩复谱 $\tilde S=r_{\hat S}^{c-1}\hat S$（目标同理记 $r_S, \tilde S_{\mathrm{tar}}$），联合损失写为：

$$\mathcal J_{\mathrm{comp}}=\sum_{k,\ell}\Bigl[(1-\alpha_{\mathrm c})\bigl(r_S^c[k,\ell]-r_{\hat S}^c[k,\ell]\bigr)^2 + \alpha_{\mathrm c}\bigl\lvert\tilde S_{\mathrm{tar}}[k,\ell]-\tilde S[k,\ell]\bigr\rvert^2\Bigr].\tag{A-21}$$

**零跳步 Wirtinger 复梯度推导**：省略 $[k,\ell]$ 并简记 $z=\hat S$、$r=(\lvert z\rvert^2+\varepsilon_{\mathrm{reg}})^{1/2}$、$\tilde z=r^{c-1}z$ 及压缩复残差 $\delta_{\mathrm c}=\tilde z-\tilde S_{\mathrm{tar}}$。由 $\frac{\partial r}{\partial z^*}=\frac{z}{2r}$ 依次算出基础偏导：

$$\frac{\partial (r^c)}{\partial z^*}=\frac{c}{2}r^{c-2}z,\qquad
\frac{\partial \tilde z}{\partial z^*}=\frac{c-1}{2}r^{c-3}z^2,\qquad
\frac{\partial \tilde z^*}{\partial z^*}=r^{c-1}+\frac{c-1}{2}r^{c-3}\lvert z\rvert^2.$$

套用乘积法则合并幅值项与复谱项（利用 $\delta_{\mathrm c}\lvert z\rvert^2+\delta_{\mathrm c}^*z^2=2\operatorname{Re}(\delta_{\mathrm c}z^*)z$），导出端到端精确复数梯度：

$$\frac{\partial\mathcal J_{\mathrm{comp}}}{\partial\hat S^*[k,\ell]}=(1-\alpha_{\mathrm c})\,c\bigl(r_{\hat S}^c-r_S^c\bigr)r_{\hat S}^{c-2}\hat S + \alpha_{\mathrm c}\Bigl[r_{\hat S}^{c-1}\delta_{\mathrm c}+(c-1)\,r_{\hat S}^{c-3}\operatorname{Re}\bigl(\delta_{\mathrm c}\hat S^*\bigr)\,\hat S\Bigr].\tag{A-22}$$

**两项极限与数值奇异性核验**：

- **无压缩极限（$c=1$）**：式(A-22)括号内第二项 $(c-1)=0$ 消失，复谱项精确退化为标准复 MSE 梯度 $\hat S-S$；
- **相位完全对齐检验（$\varepsilon_{\mathrm{reg}}\to 0,\ \angle\hat S=\angle S$）**：此时 $\operatorname{Re}(\delta_{\mathrm c}\hat S^*)=\bigl(r_{\hat S}^c-r_S^c\bigr)r_{\hat S}$，复谱项两项合并后系数为 $1+(c-1)=c$，与幅值项梯度 $c(r_{\hat S}^c-r_S^c)r_{\hat S}^{c-2}\hat S$ 严格一致；
- **静音帧奇异性边界**：若省略 $\varepsilon_{\mathrm{reg}}$，在 $c=0.3$ 下当 $\lvert\hat S\rvert\to 0$ 时因子 $r_{\hat S}^{c-1}=\lvert\hat S\rvert^{-0.7}\to\infty$，反向传播会在静音时频格直接溢出 `NaN`；因此工程训练必须在根号内保留 $\varepsilon_{\mathrm{reg}}\in[10^{-12},10^{-8}]$ 并在幅值门控外做梯度裁剪。

---

## 核心参考文献

- Avargel, Y. & Cohen, I. (2007), *System Identification in the Short-Time Fourier Transform Domain With Crossband Filtering*, *IEEE TASLP* 15(4), 1305–1319. [PDF](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/TASL_May2007.pdf)
- Gilloire, A. & Vetterli, M. (1992), *Adaptive Filtering in Subbands with Critical Sampling: Analysis, Experiments, and Application to Acoustic Echo Cancellation*, *IEEE TSP* 40(8), 1862–1875. [DOI](https://doi.org/10.1109/78.149989)
- Lee, K. A. & Gan, W. S. (2004), *Improving Convergence of the NLMS Algorithm Using Constrained Subband Updates*, *IEEE SPL* 11(9), 736–739. [DOI](https://doi.org/10.1109/LSP.2004.833445)
- Duttweiler, D. L. (2000), *Proportionate Normalized Least-Mean-Squares Adaptation in Echo Cancelers*, *IEEE TSAP* 8(5), 508–518. [DOI](https://doi.org/10.1109/89.861368); Benesty, J. & Gay, S. L. (2002), *An Improved PNLMS Algorithm*, *ICASSP 2002*. [Link](https://cris.technion.ac.il/en/publications/an-improved-pnlms-algorithm/)
- Ozeki, K. & Umeda, T. (1984), *An Adaptive Filtering Algorithm Using an Orthogonal Projection to an Affine Subspace*, *IEICE* 67-A(5), 19–27. [DOI](https://doi.org/10.1002/ecja.4400670503)
- Enzner, G. & Vary, P. (2006), *Frequency-Domain Adaptive Kalman Filter for Acoustic Echo Control in Hands-Free Telephones*, *Signal Processing* 86(6), 1140–1156. [DOI](https://doi.org/10.1016/j.sigpro.2005.09.013)
- Kuech, F., Mabande, E. & Enzner, G. (2014), *State-Space Architecture of the Partitioned-Block-Based Acoustic Echo Controller*, *ICASSP 2014*, 1295–1299. [DOI](https://doi.org/10.1109/ICASSP.2014.6853806)
- Valin, J.-M. (2007), *On Adjusting the Learning Rate in Frequency Domain Echo Cancellation with Double-Talk*, *IEEE TASLP* 15(3), 1030–1034. [PDF](https://jmvalin.ca/papers/valin_tasl2007.pdf)
- Zhu, Z. et al. (2021), *Stereophonic Acoustic Echo Cancellation Using State-Space Partitioned-Block Frequency-Domain Kalman Filter*, *Interspeech 2021*. [PDF](https://www.isca-archive.org/interspeech_2021/zhu21d_interspeech.pdf)
- Yang, D., Jiang, F., Wu, W., Fang, X. & Cao, M. (2022), *Low-Complexity Acoustic Echo Cancellation with Neural Kalman Filtering*, *arXiv:2207.11388*. [arXiv](https://arxiv.org/abs/2207.11388)
- Seidel, E., Haubner, T., Brendel, A., Kellermann, W. et al. (2025), *State-Space Acoustic Echo Cancellation Meets Deep Learning*, *IEEE Signal Processing Magazine*, *arXiv:2501.16367*. [arXiv](https://arxiv.org/abs/2501.16367)
- Shetu, S. S., Desiraju, N. K., Mack, W. & Habets, E. A. P. (2024), *Align-ULCNet: Towards Low-Complexity and Robust Acoustic Echo and Noise Reduction*, *arXiv:2410.13620*. [arXiv](https://arxiv.org/abs/2410.13620)
