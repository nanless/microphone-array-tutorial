🌐 **简体中文** ｜ [English](../deep-dives_en/separation-tracking-advanced.md)

> **Layer 2 进阶深度手册** ｜ [进阶深度手册总览](README.md) ｜ [统一数学急救工具箱](math-toolbox.md)

---

# 去混响、盲源分离与声源追踪进阶推导

本手册作为第 7 章（WPE 去混响）、第 8 章（语音分离）与第 9 章（声源追踪）的进阶数学深度延伸，集中收录四组高阶推导与收敛证明：多通道精确逆滤波（MINT / CR）与复数加权在线 RLS-WPE；满秩 MNMF / FastMNMF、TRINICON、OverIVA 与 cACGMM 矩阵微扰单调性证明；Itô 随机微分方程精确离散化、UKF 四阶矩分析、GM-PHD / LMB / OSPA / GOSPA、Singer 机动模型、OOSM 含过程噪声一步回溯与 FISST PGFL 闭式推导；以及 AuxIVA-IP / MDP 与 FastMNMF2 块坐标下降收敛定理。全篇统一遵循全局符号宪章 `N1–N10`（1-based 阵元索引 $m=1,\dots,M$、正指数导向矢量、STFT 索引 $[k,\ell]$ 与花体代价函数 $\mathcal J$）。基础矩阵微积分与统计引理详见[统一数学急救工具箱](math-toolbox.md)。

---

## 一、去混响进阶：MINT / CR 多通道逆滤波与复数加权 RLS-WPE

### 1.1 多通道精确逆滤波（MINT）与 Sylvester 满秩边界

真实房间冲激响应通常含有单位圆外的非最小相位零点（如 $H_1(z) = 1 - 2z^{-1}$），单通道因果逆 $1/(1-2z^{-1}) = \sum_{n=0}^{\infty} 2^n z^{-n}$ 按 $2^n$ 指数发散。**多通道逆滤波定理（MINT）**（[Miyoshi & Kaneda, 1988](https://www.kanedayyy.jp/asp/pub/sig_ac/MINT1988paper.pdf)）借 $M \ge 2$ 支麦克风的有限长 FIR 线性组合替代多项式除法：

$$\sum_{m=1}^{M} H_m(z)\,U_m(z) = z^{-d_0},\qquad \mathcal H\vec u = \vec e_{d_0},\tag{C-1}$$

其中 $\mathcal H \in \mathbb{R}^{(N_h+N_u+1)\times M(N_u+1)}$ 为广义 Sylvester 卷积矩阵。要求任意合法延迟 $d_0$ 可达（$\mathcal H$ 满行秩）的必要维数下界为 $N_u \ge \lceil(N_h - M + 1)/(M - 1)\rceil$：

- **双麦（$M = 2, N_u = N_h - 1$）**：方阵 $\mathcal H$ 满行秩的充要条件是两通道多项式互素（无非零有限公共零点，且首末抽头不全为零）；
- **多麦（$M \ge 3$）**：互素并不足以保证在最小阶数下严格满行秩。例如 $M = 3, N_h = 2, N_u = 0$ 时，$H_1 = 1+z^{-1}+z^{-2}, H_2 = 2+2z^{-1}+3z^{-2}, H_3 = 3+3z^{-1}+5z^{-2}$ 严格互素，但 $\mathcal H = \begin{bmatrix}1&2&3\\1&2&3\\1&3&5\end{bmatrix}$ 秩仅为 $2$，延迟 $0, 1$ 均无精确解，唯有延迟 $2$ 可由 $\vec u = [-2, 1, 0]^\top$ 精确解出。

**近似公共零点下的噪声放大权衡**：以双麦两抽头 $H_1 = 1+a z^{-1}, H_2 = 1+b z^{-1}$（约束 $u_1 + u_2 = 1$）为例，精确逆为 $u_1 = -b/(a-b), u_2 = a/(a-b)$。

一旦两路反射只差 $0.01$（$a = 0.5, b = 0.49$），权重飙升至 $u_1 = -49, u_2 = 50$，等功率独立底噪被放大 $4901$ 倍（$+36.9\ \mathrm{dB}$）。引入直达约束正则 $\varepsilon_{\mathrm{MINT}} = \sigma^2 / P_s$ 保留轻微反射（$\lvert r\rvert = 0.33$），可将底噪放大压至 $545$ 倍、总均方误差削减约三分之二。

### 1.2 交叉关系（CR）盲通道辨识与立体声 AEC 的孪生结构

在无噪 $M$ 通道单输入多输出（SIMO）观测 $x_m[n] = (h_m * s)[n]$ 中，卷积交换律给出**交叉关系（CR）恒等式**（Xu et al., 1995）：

$$x_i[n] * h_j[n] - x_j[n] * h_i[n] = 0\quad(\forall\,1 \le i < j \le M),\qquad \begin{bmatrix}\mathbf X_2 & -\mathbf X_1\end{bmatrix}\begin{bmatrix}\vec h_1\\ \vec h_2\end{bmatrix} = \vec 0\ (M=2).\tag{C-2}$$

式(C-2)与第 6 章立体声 AEC 非唯一性零空间 $(g_2 * x_1) - (g_1 * x_2) = 0$ 互为孪生结构。堆叠全部 $\binom{M}{2}$ 对通道得 $\mathbf X_{\mathrm{CR}}\vec h = \vec 0$：当通道互素、阶数匹配真值且声源持续激励时具有唯一一维右零空间。真实房间中“CR + MINT”会在三处同时失效：（1）加性底噪偏转最小奇异向量；（2）近似公共零点引发两级叠加病态；（3）阶数高估 $L > L_{\mathrm{true}}$ 时任意公共因子 $C(z)$ 令零空间膨胀至 $L - L_{\mathrm{true}} + 1$ 维。

### 1.3 复数加权在线 RLS-WPE 四步推导与静音防爆保护

为避免每帧 $O(D^3)$ 求解，在持续加载 $\varepsilon_{\mathrm{dl}} = 0$、仅保留按 $\alpha^n$ 衰减的正定初始先验 $\mathbf R_0$ 条件下，对相关阵递推 $\mathbf R_\ell = \alpha\mathbf R_{\ell-1} + \lambda_\ell^{-1}\vec q_\ell\vec q_\ell^H$ 与互相关 $\vec r_\ell = \alpha\vec r_{\ell-1} + \lambda_\ell^{-1}\vec q_\ell X_\ell^*$ 定义逆阵 $\mathbf\Psi_\ell = \mathbf R_\ell^{-1}$。

下面按 [数学急救卡 M-04](math-toolbox.md#card-m04) 四步导出 $O(D^2)$ 复数加权 RLS-WPE（[Drude et al., 2018](https://groups.uni-paderborn.de/nt/pubs/2018/ITG_2018_Drude_Paper.pdf)）：

1. **复厄米秩一求逆**：套用 $(\mathbf A + \vec u c^{-1}\vec u^H)^{-1}$ 并分子分母同乘 $\alpha$，定义卡尔曼增益 $\vec k_\ell = \mathbf\Psi_{\ell-1}\vec q_\ell / (\alpha\lambda_\ell + \vec q_\ell^H\mathbf\Psi_{\ell-1}\vec q_\ell)$，得 $\mathbf\Psi_\ell = \frac{1}{\alpha}(\mathbf\Psi_{\ell-1} - \vec k_\ell\vec q_\ell^H\mathbf\Psi_{\ell-1})$；
2. **增益恒等式检验**：将 $\mathbf\Psi_\ell$ 右乘 $\lambda_\ell^{-1}\vec q_\ell$ 通分消去二次型项，验证 $\mathbf\Psi_\ell(\vec q_\ell/\lambda_\ell) = \vec k_\ell$；
3. **代入互相关递推**：$\vec g_\ell = \mathbf\Psi_\ell(\alpha\vec r_{\ell-1} + \lambda_\ell^{-1}\vec q_\ell X_\ell^*) = (\mathbf\Psi_{\ell-1} - \vec k_\ell\vec q_\ell^H\mathbf\Psi_{\ell-1})\vec r_{\ell-1} + \vec k_\ell X_\ell^* = \vec g_{\ell-1} - \vec k_\ell\vec q_\ell^H\vec g_{\ell-1} + \vec k_\ell X_\ell^*$；
4. **合并共轭先验残差**：由 $(X_\ell - \vec g_{\ell-1}^H\vec q_\ell)^* = X_\ell^* - \vec q_\ell^H\vec g_{\ell-1}$ 汇总得：

$$\begin{aligned}
\vec k_\ell &= \frac{\mathbf\Psi_{\ell-1}\vec q_\ell}{\alpha\lambda_\ell + \vec q_\ell^H\mathbf\Psi_{\ell-1}\vec q_\ell},\qquad
\mathbf\Psi_\ell = \frac{1}{\alpha}\Bigl(\mathbf\Psi_{\ell-1} - \vec k_\ell\vec q_\ell^H\mathbf\Psi_{\ell-1}\Bigr),\\
\vec g_\ell &= \vec g_{\ell-1} + \vec k_\ell\bigl(E_\ell^{\mathrm{prior}}\bigr)^*.
\end{aligned}\tag{C-3}$$

**长静音两类发散机理与门控回拉**：
- 静音时 $\vec q_\ell \approx \vec 0$ 使 $\mathbf\Psi_\ell \approx \alpha^{-1}\mathbf\Psi_{\ell-1}$ 指数膨胀：在 $\alpha = 0.99$（$8\ \mathrm{ms}$ 帧移）下静音 $8\ \mathrm{s}$（$1000$ 帧），$\mathbf\Psi$ 放大至 $2.32\times 10^4$ 倍，复声首帧增益飙升至 $70.06$ 触发 **`+36.80 dB` 首字爆音**；
- $\lambda_\ell \to 0$ 令分母失去缓冲、微小输入引发抽头跳变。

工程须同时设**因果功率地板 $\lambda_{\min}$**，并在帧能量 $e_\ell = \lvert X_\ell\rvert^2 + \|\vec q_\ell\|_2^2 < \tau_e$ 时冻结权重并做凸对角回拉：

$$\vec g_\ell = \vec g_{\ell-1},\qquad \mathbf\Psi_\ell = (1-\beta)\mathbf\Psi_{\ell-1} + \beta\delta^{-1}\mathbf I_D\qquad(0 \le \beta \le 1,\ e_\ell < \tau_e).\tag{C-4}$$

---

## 二、盲源分离进阶：OverIVA、FastMNMF、TRINICON 与 cACGMM 矩阵微扰

### 2.1 MNMF 满秩模型、FastMNMF 联合对角化与 TRINICON

面对欠定混合（$N > M$）或强混响非秩一源，**MNMF** 直接对第 $n$ 个源图像建立满秩复高斯生成模型 $\vec c_{n}[k,\ell] \sim \mathcal{CN}(\vec 0, \lambda_n[k,\ell]\mathbf G_n[k])$，总协方差 $\mathbf R[k,\ell] = \sum_n \lambda_n[k,\ell]\mathbf G_n[k]$，收敛后由多通道维纳滤波 $\hat{\vec c}_n[k,\ell] = \mathbf R_n[k,\ell]\mathbf R[k,\ell]^{-1}\vec x[k,\ell]$ 重构。

**FastMNMF**（[Sekiguchi et al., 2019](https://www.eurasip.org/Proceedings/Eusipco/eusipco2019/Proceedings/papers/1570533283.pdf)；[2020](https://doi.org/10.1109/TASLP.2020.3019181)）假设同一频点 $k$ 下全部源空间矩阵可被共享可逆矩阵 $\mathbf Q[k]$ 同时合同对角化：$\mathbf Q[k]\mathbf G_n[k]\mathbf Q^H[k] = \operatorname{diag}(\vec g_n[k])$。记变换域观测 $\tilde{\vec x}[k,\ell] = \mathbf Q[k]\vec x[k,\ell]$ 与通道方差 $d_m[k,\ell] = \sum_n \lambda_n[k,\ell]g_{n,m}[k]$，原每格 $O(M^3)$ 求逆退化为标量除法（$16$ 麦下算力缩减约 $54\times$）：

$$\mathcal J_{\mathrm{FastMNMF}} = \sum_{k,\ell,m}\left(\frac{\lvert\tilde x_m[k,\ell]\rvert^2}{d_m[k,\ell]} + \ln d_m[k,\ell]\right) - 2L\sum_k\ln\lvert\det\mathbf Q[k]\rvert.\tag{C-5}$$

式(C-5)末项雅可比 $-2L\sum_k\ln\lvert\det\mathbf Q[k]\rvert$ 不可或缺：将 $\mathbf Q$ 乘 $2$、$\vec g_n$ 乘 $4$ 时物理协方差不变，全靠该项精确抵消 $\ln d$ 增量。其代数边界在于：任意两张厄米正定阵总能同时合同对角化，但三张及以上正定阵一般不存在精确公共对角化矩阵 $\mathbf Q[k]$。引入全频共享空间权重消除排列歧义的 **FastMNMF2** 块坐标下降收敛证明，见 [§4.2](#42-fastmnmf2-联合对角化块坐标下降收敛步与全频共享权重证明)；AuxIVA-IP 单调收敛与 MDP 唯一反投影证明见 [§4.1](#41-auxiva-ip-辅助函数-mm-单调收敛定理与-mdp-最小失真反投影唯一解证明)。

**TRINICON** 则跳出 STFT 窄带近似，直接在时域优化长抽头解混 FIR 滤波器组，联合利用语音的非白性、非平稳性与非高斯性；它彻底避开跨频排列歧义，但参数庞大、收敛窗口长，对快速移动声源负担较重。

### 2.2 OverIVA 超定分离：舒尔补二阶正交与闭式背景块

当麦克风数 $M > N_{\mathrm{tar}}$ 时，先做 PCA 降维会令强背景噪声把弱目标切入零空间。**OverIVA**（[Scheibler & Ono, 2019](https://arxiv.org/html/1905.07880v2)）保留全部 $M$ 通道，将解混方阵拆为目标块 $\mathbf W_{\mathrm{tar}} \in \mathbb{C}^{N_{\mathrm{tar}}\times M}$（跨频拉普拉斯先验）与背景块 $\mathbf U \in \mathbb{C}^{M_{\mathrm{bg}}\times M}$（时不变高斯吸收子空间，$M_{\mathrm{bg}} = M - N_{\mathrm{tar}}$）。

记观测二阶矩 $\mathbf C = \frac{1}{L}\sum_\ell \vec x_\ell\vec x_\ell^H$ 与分块输出协方差 $\mathbf W\mathbf C\mathbf W^H = \begin{bmatrix}\mathbf\Sigma_{\mathrm{tt}} & \mathbf\Sigma_{\mathrm{tb}}\\ \mathbf\Sigma_{\mathrm{tb}}^H & \mathbf\Sigma_{\mathrm{bb}}\end{bmatrix}$。

消去最优样本背景协方差 $\hat{\mathbf R}_{\mathrm{bg}} = \mathbf\Sigma_{\mathrm{bb}}$ 后，调用 [数学急救卡 M-04](math-toolbox.md#card-m04) 舒尔补行列式恒等式：

$$\ln\det\mathbf\Sigma_{\mathrm{bb}} - 2\ln\lvert\det\mathbf W\rvert = -\ln\det\!\bigl(\mathbf\Sigma_{\mathrm{tt}} - \mathbf\Sigma_{\mathrm{tb}}\mathbf\Sigma_{\mathrm{bb}}^{-1}\mathbf\Sigma_{\mathrm{tb}}^H\bigr) + \ln\det\mathbf C \ge -\ln\det\mathbf\Sigma_{\mathrm{tt}} + \ln\det\mathbf C.$$

下界在 $\mathbf\Sigma_{\mathrm{tb}} = \mathbf W_{\mathrm{tar}}\mathbf C\mathbf U^H = \mathbf 0$（目标与背景二阶正交）处唯一取得。将背景块参数化为 $\mathbf U = [\mathbf J,\ -\mathbf I_{M_{\mathrm{bg}}}]$ 并把 $\mathbf C\mathbf W_{\mathrm{tar}}^H$ 按行分块为 $[\mathbf C_1^\top, \mathbf C_2^\top]^\top$，直接导出闭式更新方程：

$$\mathbf U\mathbf C\mathbf W_{\mathrm{tar}}^H = \mathbf J\mathbf C_1 - \mathbf C_2 = \mathbf 0 \;\Longrightarrow\; \mathbf J = \mathbf C_2\mathbf C_1^{-1}.\tag{C-6}$$

注意 $\mathbf C \succ \mathbf 0$ 不保证截出的 $N_{\mathrm{tar}}\times N_{\mathrm{tar}}$ 主子块 $\mathbf C_1$ 永远可逆，遇病态主元时须置换参考麦顺序。

### 2.3 cACGMM 矩阵微扰、MM 单调性与活动门控似然反例

在导引源分离（GSS）中，对单位球面归一化观测 $\vec z_\ell = \vec Y_\ell/\|\vec Y_\ell\|_2$ 与固定责任权重 $\gamma_\ell \ge 0$，单类 cACG 形状矩阵 $\mathbf B \succ \mathbf 0$ 的负对数似然子目标为（[Boeddeker et al., 2018](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf)；[Ito et al., 2016](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2016/papers/1570256519.pdf)）：

$$\mathcal J_{\mathrm{cACG}}(\mathbf B) = \sum_\ell \gamma_\ell\bigl[\ln\det\mathbf B + M\ln(\vec z_\ell^H\mathbf B^{-1}\vec z_\ell)\bigr].\tag{C-7}$$

**1. 一阶矩阵微扰导出不动点方程**
利用 $\delta(\mathbf B^{-1}) = -\mathbf B^{-1}(\delta\mathbf B)\mathbf B^{-1}$、$\delta\ln\det\mathbf B = \operatorname{tr}(\mathbf B^{-1}\delta\mathbf B)$ 与迹循环移位：

$$\delta \mathcal J_{\mathrm{cACG}}(\mathbf B) = \operatorname{tr}\!\left[\sum_\ell \gamma_\ell\left(\mathbf B^{-1} - M\frac{\mathbf B^{-1}\vec z_\ell\vec z_\ell^H\mathbf B^{-1}}{\vec z_\ell^H\mathbf B^{-1}\vec z_\ell}\right)\delta\mathbf B\right] = 0.$$

令括号内厄米阵为零并左右同乘 $\mathbf B$，代入上一轮旧阵 $\mathbf B^{(r)}$ 得 M 步不动点迭代与迹归一化：

$$q_\ell^{(r)} = \vec z_\ell^H(\mathbf B^{(r)})^{-1}\vec z_\ell,\qquad \widetilde{\mathbf B}^{(r+1)} = \frac{M}{\sum_\ell\gamma_\ell}\sum_\ell\frac{\gamma_\ell}{q_\ell^{(r)}}\vec z_\ell\vec z_\ell^H,\qquad \mathbf B^{(r+1)} = M\frac{\widetilde{\mathbf B}^{(r+1)}}{\operatorname{tr}\widetilde{\mathbf B}^{(r+1)}}.\tag{C-8}$$

**2. MM 紧致上界证明单调下降**
令精度矩阵 $\mathbf P = \mathbf B^{-1} \succ \mathbf 0$ 与散布矩阵 $\mathbf S^{(r)} = \widetilde{\mathbf B}^{(r+1)}$。对凹函数 $\ln(\vec z_\ell^H\mathbf P\vec z_\ell)$ 在 $q_\ell^{(r)}$ 处作一阶切线上界 $\ln q_\ell^{(r)} + (\vec z_\ell^H\mathbf P\vec z_\ell)/q_\ell^{(r)} - 1$，合并求和构造代理上界：

$$\mathcal J_{\mathrm{cACG}}^+(\mathbf B \mid \mathbf B^{(r)}) = \Bigl(\sum_\ell\gamma_\ell\Bigr)\bigl[-\ln\det\mathbf P + \operatorname{tr}(\mathbf P\mathbf S^{(r)})\bigr] + \mathrm{const}.$$

由 $-\ln\det\mathbf P$ 严格凸，对 $\mathbf P$ 求微扰置零得唯一闭式极小点 $\mathbf B = \mathbf S^{(r)}$；又因迹归一化不改 $\mathcal J_{\mathrm{cACG}}$ 值，故无正则下严格单调不升。若带权方向未张满 $\mathbb C^M$，$\mathbf S^{(r)}$ 会秩亏，工程须叠加收缩正则 $(1-\delta)\mathbf B + \delta\mathbf I_M$。

**3. 活动门控下的先验更新陷阱**
在二值活动门控 $a_{j\ell} \in \{0, 1\}$ 下，条件边缘对数似然为 $\ell(\vec\pi, \mathbf B) = \sum_\ell\ln(\sum_j a_{j\ell}\pi_j p_j(\vec z_\ell)) - \sum_\ell\ln(\sum_j a_{j\ell}\pi_j)$。因后一项同样依赖 $\pi_j$，直接沿用无门控均值更新 $\pi_j \leftarrow \frac{1}{L}\sum_\ell \gamma_{j\ell}$ 不保证似然单调上升（三帧反例中 $\ell$ 反由 $\ln 5$ 跌至 $\ln 3.4$）。

---

## 三、声源追踪进阶：Itô 随机微分方程、UKF 四阶矩与 GM-PHD / OSPA

### 3.1 非等间隔白加速度与 Itô 随机微分方程精确离散化（OU 过程）

非均匀步长 $h > 0$（$\mathrm{s}$）下，连续白角加速度驱动（强度 $q$）的常速度模型满足 $\mathbf Q(2h) = \mathbf F(h)\mathbf Q(h)\mathbf F(h)^\top + \mathbf Q(h)$：

$$\mathbf F(h) = \begin{bmatrix}1 & h\\ 0 & 1\end{bmatrix},\qquad \mathbf Q(h) = q\begin{bmatrix}h^3/3 & h^2/2\\ h^2/2 & h\end{bmatrix}.\tag{C-9}$$

为防止说话人停顿静默时匀速惯性滑出目标，[Ward, Lehmann & Williamson (2003)](https://doi.org/10.1109/TSA.2003.818112) 引入阻尼率 $\beta > 0$、稳态速度标准差 $\bar v$ 的 **Langevin（Ornstein–Uhlenbeck，OU）随机微分方程** $\mathrm d\dot\theta + \beta\dot\theta\,\mathrm dt = \sqrt{2\beta}\bar v\,\mathrm dW_t$：

1. **积分因子解速度**：乘 $e^{\beta t}$ 在 $[0, h]$ 积分得 $\dot\theta(h) = e^{-\beta h}\dot\theta(0) + \sqrt{2\beta}\bar v\int_0^h e^{-\beta(h-s)}\,\mathrm dW_s$；
2. **交换积分次序解角度**：代入 $\theta(h) = \theta(0) + \int_0^h\dot\theta(\tau)\,\mathrm d\tau$ 并先对 $\tau \in [s, h]$ 积分，得 $\theta(h) = \theta(0) + \frac{1-e^{-\beta h}}{\beta}\dot\theta(0) + \sqrt{2\beta}\bar v\int_0^h\frac{1-e^{-\beta(h-s)}}{\beta}\,\mathrm dW_s$；
3. **Itô 等距求精确协方差**：令 $a = e^{-\beta h}$，由 $\mathbb{E}[\int_0^h f\,\mathrm dW\int_0^h g\,\mathrm dW] = \int_0^h fg\,\mathrm du$ 导出半群严格自洽的闭式转移阵与过程协方差：

$$\mathbf F_{\mathrm{OU}}(h) = \begin{bmatrix}1 & (1-a)/\beta\\ 0 & a\end{bmatrix},\qquad
\mathbf Q_{\mathrm{OU}}(h) = \bar v^2\begin{bmatrix}\dfrac{2\beta h - 3 + 4a - a^2}{\beta^2} & \dfrac{(1-a)^2}{\beta}\\ \dfrac{(1-a)^2}{\beta} & 1 - a^2\end{bmatrix}.\tag{C-10}$$

数值自检：当 $x = \beta h < 10^{-2}$ 时，左上角分子易发生相减抵消，应改用泰勒展开 $\frac{2}{3}x^3 - \frac{1}{2}x^4$；保持扩散强度 $q = 2\beta\bar v^2$ 令 $\beta \to 0$ 时精确退化为式(C-9)。

### 3.2 EKF 曲率偏差与 UKF 四阶矩精确展开

在 $+y$ 顺时针方位约定（$a = x-x_0 = r\sin\theta, b = y-y_0 = r\cos\theta$）下，全微分消去 $\mathrm dr$ 得观测雅可比 $\mathbf H_t = [b/r^2,\ -a/r^2,\ 0,\ 0]$。一阶 EKF 舍弃了二次曲率项：例如对 $y = r_0\cos\delta\theta$（$r_0 = 2\ \mathrm m, \sigma_\theta = 0.4\ \mathrm{rad}$），精确期望 $r_0 e^{-\sigma_\theta^2/2} \approx 1.846\ \mathrm m$，而一阶 EKF 高估为 $2.00\ \mathrm m$（误差 $0.154\ \mathrm m$）。

**UKF 一维四阶矩与 $\beta = 2$ 证明**（[Julier & Uhlmann, 2004](https://doi.org/10.1109/JPROC.2003.823141)）：设 $x \sim \mathcal N(\mu, \sigma^2)$ 与 $y = g(x) = a + b(x-\mu) + c(x-\mu)^2 + d(x-\mu)^3 + \cdots$，由正态偶次矩 $\mathbb{E}[(x-\mu)^4] = 3\sigma^4$ 知真实均值与方差为 $\mathbb{E}[y] = a + c\sigma^2 + O(\sigma^4)$ 与 $\operatorname{Var}(y) = b^2\sigma^2 + 2c^2\sigma^4 + 6bd\sigma^4 + O(\sigma^6)$。

置三点 $\chi_0 = \mu, \chi_\pm = \mu \pm s\sigma$（$s = \sqrt{1+\lambda}, \lambda = \alpha^2(1+\kappa)-1$）与权重 $W_0^{(m)} = \lambda/(1+\lambda), W_\pm^{(m)} = 1/[2(1+\lambda)], W_0^{(c)} = W_0^{(m)} + 1 - \alpha^2 + \beta$。代入展开至 $\sigma^4$ 阶得均值 $\bar y_{\mathrm{UT}} = a + c\sigma^2 + O(\sigma^4)$ 与方差：

$$S_y = b^2\sigma^2 + \bigl(1 + \lambda - \alpha^2 + \beta\bigr)c^2\sigma^4 + 2bd(1+\lambda)\sigma^4 + O(\sigma^6).\tag{C-11}$$

当取 $\kappa = 0$（$1 + \lambda = \alpha^2$）且 $\beta = 2$ 时，$c^2\sigma^4$ 系数恰好为 $2$，与高斯先验下任意二次函数的精确方差吻合。对极坐标余弦例 $y = 2\cos\theta$（$\alpha=1,\kappa=0,\beta=2$），UKF 均值误差仅 $0.0041\ \mathrm m$。

**负中心权重与圆周角保护**：即使 $\lambda < 0$ 使 $W_0^{(c)} < 0$（如 $L=1, \alpha=0.5, \kappa=0, \beta=2$ 时 $W_0^{(c)} = -0.25$），只要 $\beta + \alpha^2\kappa/L \ge 0$，精确算术下 $\mathbf S_y$ 仍半正定（对 $y=x^2$ 精确还原 $S_y = 2.0$）。

极端小 $\alpha$ 会引发浮点大数抵消，宜选 $\alpha \in [0.1, 1]$ 或改用平方根 UKF（[van der Merwe & Wan, 2001](https://doi.org/10.1109/ICASSP.2001.940586)）。方位观测跨越 $\pm 180^\circ$ 时，须以中心角 $y_0$ 作局部展开 $\tilde y_i = y_0 + \operatorname{wrap}_\pi(y_i - y_0)$ 并同步环绕状态与观测偏差。

### 3.3 多目标递推：GM-PHD、LMB 与 OSPA / GOSPA / MOTA

**1. PHD 强度预测/更新与 GM-PHD 闭式递推**

面对随机变化且无天然编号的说话人集合 $X_t = \{\vec x_{t,1},\dots,\vec x_{t,N_t}\}$，**PHD** 递推一阶强度 $D_t(\vec x)$，其区域积分 $\int_A D_t(\vec x)\,\mathrm d\vec x = \mathbb{E}[\lvert X_t \cap A\rvert]$ 给出期望目标数。

在线性高斯模型下，**GM-PHD**（[Vo & Ma, 2006](https://doi.org/10.1109/TSP.2006.881190)）以高斯混合之和 $D_{t-1}(\vec x) = \sum_j w_{t-1}^{(j)}\mathcal N(\vec x; \vec m_{t-1}^{(j)}, \mathbf P_{t-1}^{(j)})$ 闭式递推，将组合级关联降为多项式级 $J_{t|t-1} \times \lvert Z_t\rvert$ 次局部 KF 更新：

$$\begin{aligned}
D_{t|t-1}(\vec x) &= \gamma_{\mathrm b,t}(\vec x) + \int f_t(\vec x\mid\vec\xi)p_S(\vec\xi)D_{t-1}(\vec\xi)\,\mathrm d\vec\xi,\\
D_t(\vec x) &= (1 - p_D)D_{t|t-1}(\vec x) + \sum_{\vec z\in Z_t}\frac{p_D\,g_t(\vec z\mid\vec x)D_{t|t-1}(\vec x)}{\kappa_t(\vec z) + \int p_D\,g_t(\vec z\mid\vec\xi)D_{t|t-1}(\vec\xi)\,\mathrm d\vec\xi},\\
w_t^{(j)}(\vec z) &= \frac{p_D w_{t|t-1}^{(j)} q_t^{(j)}(\vec z)}{\kappa_t(\vec z) + p_D\sum_l w_{t|t-1}^{(l)} q_t^{(l)}(\vec z)}.
\end{aligned}\tag{C-12}$$

**1 峰裂变 2 峰手算**：上帧 $1$ 人在 $-20^\circ$（$w_1 = 1.0, p_S = 0.95$），新生峰在 $+26^\circ$（$w_{\mathrm b} = 0.30$），收到观测 $\{-20^\circ, +26^\circ\}$（$p_D = 0.9, \kappa = 0.001, q = 0.10$）。两观测激活权重为 $0.988$ 与 $0.964$，加上漏检留存 $0.095$ 与 $0.030$ 同位合并为 $1.083$ 与 $0.994$（均超 $0.5$ 提取门限，总期望人数 $2.08$），顺利完成新说话人进场。式(C-12)基于 FISST 概率生成泛函（PGFL）的完整贝叶斯推导见 [§3.6](#36-gm-phd-贝叶斯随机有限集fisst-pgfl更新闭式推导)。

**2. 从 RFS / PHD 到带标签 LMB / $\delta$-GLMB 与单伯努利空观测更新**

PHD 与 CPHD 均无原生身份标签；**LMB / $\delta$-GLMB** 为每个潜在目标绑定唯一出生标签 $\ell^{(i)} = (t_b, k)$ 与存在概率 $r^{(i)} \in [0, 1]$。对单候选声源收到空观测 $Z = \varnothing$，贝叶斯存在更新为 $r^+ = \frac{r(1-p_D)}{1 - r p_D}$：当 $r = 0.8$ 时，高检出率 $p_D = 0.9$ 下 $r^+$ 骤降至 $0.286$，停顿低检出率 $p_D = 0.1$ 下稳在 $0.783$。

面向轨迹的 **TOMHT**（[Reid, 1979](https://doi.org/10.1109/TAC.1979.1102177)）与 **RBMCDA**（[McCormack et al., 2021](https://eurasip.org/Proceedings/Eusipco/Eusipco2021/pdfs/0000206.pdf)）则保留跨帧假设树，并在后续帧拉开差距后裁决身份。

**3. 多目标评测：OSPA、GOSPA 与 MOTA / IDSW**
对真值集 $X$（$m$ 点）与估计集 $Y$（$n \ge m$ 点）、截断距 $c > 0$ 与阶数 $p \ge 1$：

$$\begin{aligned}
d_p^{(c)}(X,Y) &= \left[\frac{1}{n}\left(\min_{\pi}\sum_{i=1}^m d_c(x_i, y_{\pi(i)})^p + c^p(n-m)\right)\right]^{1/p}\quad(\text{OSPA}),\\
D_{\mathrm G}^p(X,Y) &= \min_{\mathcal M}\left[\sum_{(i,j)\in\mathcal M} d(x_i, y_j)^p + \frac{c^p}{2}(m + n - 2\lvert\mathcal M\rvert)\right]\quad(\text{GOSPA},\ \alpha=2),\\
\mathrm{MOTA} &= 1 - \frac{\sum_t(\mathrm{FN}_t + \mathrm{FP}_t + \mathrm{IDSW}_t)}{\sum_t g_t}.
\end{aligned}\tag{C-13}$$

**三项明账手算**：取 $X = \{10^\circ, 50^\circ\}, Y = \{12^\circ, 90^\circ\}$（$p=1, c=10^\circ$）：定位距 $2^\circ$，另一对超距 $40^\circ > 10^\circ$；OSPA 经人数归一得 $(2+10)/2 = 6.0^\circ$（[Schuhmacher et al., 2008](https://doi.org/10.1109/TSP.2008.920469)），GOSPA 拆成定位 $2^\circ$ + 漏检 $5^\circ$ + 虚警 $5^\circ = 12.0^\circ$（[Rahmathullah et al., 2017](https://arxiv.org/abs/1601.05585)）。

注意 OSPA/GOSPA 均在单帧无标签集合上评分：两帧 ID 互换时逐帧 OSPA/GOSPA 仍为 $0^\circ$，须配合 `MOTA` / `IDSW`（[Bernardin & Stiefelhagen, 2008](https://doi.org/10.1155/2008/246309)）或 `HOTA`（[Luiten et al., 2021](https://doi.org/10.1007/s11263-020-01375-2)）联合审计轨迹身份。

### 3.4 Singer 机动加速度动力学模型与小步长防相消离散化

常速度（CV）模型在说话人急转弯、折返或突然停步时会滞后，常加速度（CA）模型在匀速或静默段又会把短暂加速外推过头。[Singer（1970）](https://doi.org/10.1109/TAES.1970.310128) 将加速度建模为零均值、指数相关的一阶高斯—马尔可夫过程，用单个三维状态 $\vec x(t)=[\theta(t),\,\dot\theta(t),\,a(t)]^\top$ 平滑衔接 CV 与 CA 两端。

**1. 连续随机微分方程与白噪声强度**

设机动平均持续时间为 $\tau_m>0$（$\mathrm s$），对应衰减率 $\alpha=1/\tau_m$（$\mathrm s^{-1}$），加速度平稳方差为 $\sigma_m^2$（$\mathrm{deg}^2/\mathrm s^4$），使自相关函数满足 $R_{aa}(\tau)=\sigma_m^2 e^{-\alpha|\tau|}$。记角速度 $v(t)=\dot\theta(t)$，连续时间动力学写为：

$$\dot\theta(t)=v(t),\qquad \dot v(t)=a(t),\qquad \dot a(t)=-\alpha\,a(t)+w(t),\tag{C-14}$$

写成状态空间形式即 $\dot{\vec x}(t)=\mathbf A\vec x(t)+\mathbf G\,w(t)$，其中 $\mathbf A=\begin{bmatrix}0&1&0\\0&0&1\\0&0&-\alpha\end{bmatrix}$、$\mathbf G=[0,0,1]^\top$，连续白噪声 $w(t)$ 满足 $\mathbb{E}[w(t)w(\tau)]=2\alpha\sigma_m^2\,\delta(t-\tau)$（功率谱密度 $S_w=2\alpha\sigma_m^2$）。

由 [§3.1](#31-非等间隔白加速度与-itô-随机微分方程精确离散化ou-过程) 同样的积分因子法，解 $\dot a+\alpha a=w$ 得平稳方差 $\lim_{t\to\infty}\operatorname{Var}[a(t)]=S_w/(2\alpha)=\sigma_m^2$，正好反证白噪声强度因子必须取 $2\alpha\sigma_m^2$。

**2. 离散状态转移矩阵 $\mathbf F_{\mathrm{Singer}}(T,\alpha)$ 零跳步推导**

对步长 $T>0$，由矩阵指数 $\mathbf F_{\mathrm{Singer}}(T,\alpha)=e^{\mathbf A T}=\sum_{k=0}^\infty \frac{T^k}{k!}\mathbf A^k$ 展开。直接相乘可得 $\mathbf A^2=\begin{bmatrix}0&0&1\\0&0&-\alpha\\0&0&\alpha^2\end{bmatrix}$，归纳知对所有 $k\ge 2$ 均有 $\mathbf A^k=(-\alpha)^{k-2}\mathbf A^2$。将第三列幂级数分别按 $e^{-\alpha T}=\sum_{k=0}^\infty\frac{(-\alpha T)^k}{k!}$ 收拢：

- 第三行第三列：$1+\sum_{k=1}^\infty\frac{(-\alpha T)^k}{k!}=e^{-\alpha T}$；
- 第二行第三列：$\sum_{k=1}^\infty\frac{T^k}{k!}(-\alpha)^{k-1}=\frac{1-e^{-\alpha T}}{\alpha}$；
- 第一行第三列：$\sum_{k=2}^\infty\frac{T^k}{k!}(-\alpha)^{k-2}=\frac{e^{-\alpha T}-1+\alpha T}{\alpha^2}$。

将三列合写，组成精确离散状态转移矩阵（记无量纲步长 $u=\alpha T$）：

$$\mathbf F_{\mathrm{Singer}}(T,\alpha)=\begin{bmatrix}
1 & T & \dfrac{\alpha T-1+e^{-\alpha T}}{\alpha^2}\\[6pt]
0 & 1 & \dfrac{1-e^{-\alpha T}}{\alpha}\\[6pt]
0 & 0 & e^{-\alpha T}
\end{bmatrix}.\tag{C-15}$$

退化核验：令 $u=\alpha T\to 0$，利用 $e^{-u}=1-u+u^2/2-u^3/6+\cdots$ 得 $F_{13}\to T^2/2$、$F_{23}\to T$、$F_{33}\to 1$，精确退化为常加速度（CA）转移矩阵。

**3. 精确离散过程噪声协方差 $\mathbf Q_{\mathrm{Singer}}(T,\alpha,\sigma_m^2)$**

脉冲响应向量为 $\vec g(s)=\mathbf F_{\mathrm{Singer}}(s,\alpha)\mathbf G=\bigl[\frac{\alpha s-1+e^{-\alpha s}}{\alpha^2},\,\frac{1-e^{-\alpha s}}{\alpha},\,e^{-\alpha s}\bigr]^\top$。

按 Itô 等距在 $[0,T]$ 上积分 $\mathbf Q_{\mathrm{Singer}}(T,\alpha,\sigma_m^2)=2\alpha\sigma_m^2\int_0^T\vec g(s)\vec g(s)^\top\,\mathrm ds$，令变量代换 $x=\alpha s$（$\mathrm ds=\mathrm dx/\alpha$）逐项求定积分，得到对称正定闭式解：

$$\mathbf Q_{\mathrm{Singer}}(T,\alpha,\sigma_m^2)=
\begin{bmatrix}
q_{11} & q_{12} & q_{13}\\
q_{12} & q_{22} & q_{23}\\
q_{13} & q_{23} & q_{33}
\end{bmatrix},\tag{C-16}$$

其中记 $u=\alpha T$，六个独立上三角元素依次为：

$$\begin{aligned}
q_{11}&=\frac{\sigma_m^2}{\alpha^4}\!\left(1-e^{-2u}+2u+\frac{2}{3}u^3-2u^2-4u e^{-u}\right),\\
q_{12}&=\frac{\sigma_m^2}{\alpha^3}\!\left(e^{-2u}+1-2e^{-u}+2u e^{-u}-2u+u^2\right),\\
q_{13}&=\frac{\sigma_m^2}{\alpha^2}\!\left(1-e^{-2u}-2u e^{-u}\right),\\
q_{22}&=\frac{\sigma_m^2}{\alpha^2}\!\left(4e^{-u}-3-e^{-2u}+2u\right),\\
q_{23}&=\frac{\sigma_m^2}{\alpha}\!\left(1-e^{-u}\right)^2,\qquad
q_{33}=\sigma_m^2\!\left(1-e^{-2u}\right).
\end{aligned}\tag{C-17}$$

半群与极限自检：式(C-15)～(C-17)严格满足 $\mathbf Q(2T)=\mathbf F(T)\mathbf Q(T)\mathbf F(T)^\top+\mathbf Q(T)$。保持 $S_w=2\alpha\sigma_m^2$ 令 $\alpha\to 0$ 精确退化为连续白加加速度（CA）协方差；保持 $q_{\mathrm{cv}}=2\sigma_m^2/\alpha$ 令 $\alpha\to\infty$，左上 $2\times 2$ 子块精确退化为式(C-9)。

**4. 小无量纲步长 $u=\alpha T<10^{-3}$ 的防灾难性相消泰勒展开**

式(C-17)括号内的指数与多项式在 $u\ll 1$ 时前四阶几乎完全抵消：例如 IEEE 754 双精度下直接算 $q_{11}$ 括号，在 $u=10^{-3}$ 时相对误差高达 $13.2\%$，到 $u=10^{-4}$ 时甚至翻转成负值（$-1.14\times 10^{-17}$，真实值为 $+1.00\times 10^{-21}$），直接破坏 $\mathbf Q_{\mathrm{Singer}}$ 半正定性。工程在 $u=\alpha T<10^{-3}$ 时须切换为以下显式泰勒展开（三项即可将 $u=10^{-3}$ 处 $q_{11}$ 的相对误差压至 $<6\times 10^{-11}$、全部六个协方差元素均压至 $<4\times 10^{-10}$）：

$$\begin{aligned}
F_{13}&=T^2\!\left(\frac{1}{2}-\frac{u}{6}+\frac{u^2}{24}-\frac{u^3}{120}\right),\qquad
F_{23}=T\!\left(1-\frac{u}{2}+\frac{u^2}{6}-\frac{u^3}{24}\right),\\
q_{11}&=2\alpha\sigma_m^2 T^5\!\left(\frac{1}{20}-\frac{u}{36}+\frac{5u^2}{504}\right),\qquad
q_{12}=2\alpha\sigma_m^2 T^4\!\left(\frac{1}{8}-\frac{u}{12}+\frac{5u^2}{144}\right),\\
q_{13}&=2\alpha\sigma_m^2 T^3\!\left(\frac{1}{6}-\frac{u}{6}+\frac{11u^2}{120}\right),\qquad
q_{22}=2\alpha\sigma_m^2 T^3\!\left(\frac{1}{3}-\frac{u}{4}+\frac{7u^2}{60}\right),\\
q_{23}&=2\alpha\sigma_m^2 T^2\!\left(\frac{1}{2}-\frac{u}{2}+\frac{7u^2}{24}\right),\qquad
q_{33}=2\alpha\sigma_m^2 T\!\left(1-u+\frac{2u^2}{3}\right).
\end{aligned}\tag{C-18}$$

**5. 声源急转弯与停顿场景的参数标定参考**

按 Singer 三元先验（零机动概率 $P_0$、峰值 $\pm a_{\max}$ 概率各 $P_{\max}$，其余区间均匀），稳态方差由 $\sigma_m^2=\frac{a_{\max}^2}{3}(1+4P_{\max}-P_0)$ 标定。针对距阵 $1.5\text{～}3\ \mathrm m$ 的室内说话人，常用标定区间如下：

| 声学运动场景 | 平均机动时长 $\tau_m$（s） | 衰减率 $\alpha=1/\tau_m$（$\mathrm s^{-1}$） | 峰值角加速度 $a_{\max}$（$\mathrm{deg/s^2}$） | 建议 $\sigma_m$（$\mathrm{deg/s^2}$） |
|---|---|---|---|---|
| 坐姿微动 / 慢速转头 | $5\text{～}10$ | $0.1\text{～}0.2$ | $5\text{～}10$ | $1.4\text{～}2.8$（$P_0\approx 0.85$） |
| 常规踱步 / 缓弯行进 | $2\text{～}5$ | $0.2\text{～}0.5$ | $15\text{～}30$ | $7\text{～}14$（$P_0\approx 0.60$） |
| 急转弯 / 突然启停折返 | $0.5\text{～}1.5$ | $0.67\text{～}2.0$ | $45\text{～}90$ | $31\text{～}61$（$P_0\approx 0.20$） |

失效边界提示：Singer 模型在静默缺测期仅令加速度按 $e^{-\alpha T}$ 衰减，速度 $\dot\theta$ 仍按末值惯性滑行，不会像式(C-10)的 OU 阻尼速度模型那样把速度压回零；若说话人在急停后进入长时间静默，须叠加超时冻结门控或与 OU/静止模式组成 IMM 滤波器。

### 3.5 OOSM 含过程噪声一步精确回溯协方差矩阵证明

在视听联合追踪与分布式无线阵列中，摄像头检测框或网络节点的观测常常滞后声学前端 $60\text{～}150\ \mathrm{ms}$。设声学滤波已完成至当前时刻 $t_k$ 的量测更新，持有后验 $(\hat{\vec x}_{k|k}, \mathbf P_{k|k})$、时刻 $k$ 的新息 $\vec\nu_k = \vec z_k - \mathbf H_k\hat{\vec x}_{k|k-1}$、新息协方差 $\mathbf S_k = \mathbf H_k\mathbf P_{k|k-1}\mathbf H_k^\top + \mathbf R_k$ 与增益 $\mathbf W_k = \mathbf P_{k|k-1}\mathbf H_k^\top\mathbf S_k^{-1}$。此时收到一帧一步滞后（$t_{k-1} \le t_d < t_k$）的乱序观测 $\vec z_d = \mathbf H_d\vec x_d + \vec v_d$（$\vec v_d \sim \mathcal N(\vec 0, \mathbf R_d)$）。

**1. 过程噪声后验估计与误差协方差 $\mathbf P_{ww|k}$**

设 $[t_d, t_k]$ 段的前向状态转移为 $\vec x_k = \mathbf F_{k,d}\vec x_d + \vec w_{k,d}$（$\vec w_{k,d} \sim \mathcal N(\vec 0, \mathbf Q_{k,d})$，且 $\mathbf F_{k,d}$ 可逆）。因 $\vec w_{k,d}$ 独立于 $\mathbf Z^{1:k-1}$ 与 $\tilde{\vec x}_{d|k-1}$，仅通过时刻 $k$ 的新息 $\vec\nu_k = \mathbf H_k(\mathbf F_{k,d}\tilde{\vec x}_{d|k-1} + \vec w_{k,d}) + \vec v_k$ 与当前观测产生相关，其互协方差为 $\operatorname{Cov}(\vec w_{k,d}, \vec\nu_k \mid \mathbf Z^{1:k-1}) = \mathbf Q_{k,d}\mathbf H_k^\top$。按线性最小均方条件更新，导出 $\vec w_{k,d}$ 给定 $\mathbf Z^{1:k}$ 的回溯均值与误差协方差（[Bar-Shalom, 2002](https://doi.org/10.1109/TAES.2002.1008988)）：

$$\begin{aligned}
\hat{\vec w}_{k,d|k} &= \mathbf Q_{k,d}\mathbf H_k^\top\mathbf S_k^{-1}\vec\nu_k,\\
\mathbf P_{ww|k} &\triangleq \operatorname{Cov}(\tilde{\vec w}_{k,d|k}) = \mathbf Q_{k,d} - \mathbf Q_{k,d}\mathbf H_k^\top\mathbf S_k^{-1}\mathbf H_k\mathbf Q_{k,d}.
\end{aligned}\tag{C-19}$$

**2. 状态—过程噪声交叉协方差 $\mathbf P_{xw|k}$ 与回溯协方差 $\mathbf P_{dd|k}$**

记后验状态误差 $\tilde{\vec x}_{k|k} = (\mathbf I - \mathbf W_k\mathbf H_k)\tilde{\vec x}_{k|k-1} - \mathbf W_k\vec v_k$ 与过程噪声后验误差 $\tilde{\vec w}_{k,d|k} = \vec w_{k,d} - \mathbf Q_{k,d}\mathbf H_k^\top\mathbf S_k^{-1}\vec\nu_k$。由正交投影原理 $\mathbb{E}[\tilde{\vec x}_{k|k}\vec\nu_k^\top] = \mathbf 0$，交叉协方差展开时新息项精确消去，再代入 $\mathbb{E}[\tilde{\vec x}_{k|k-1}\vec w_{k,d}^\top] = \mathbf Q_{k,d}$ 与 $\mathbb{E}[\vec v_k\vec w_{k,d}^\top] = \mathbf 0$：

$$\mathbf P_{xw|k} \triangleq \mathbb{E}\!\left[\tilde{\vec x}_{k|k}\tilde{\vec w}_{k,d|k}^\top\right] = (\mathbf I - \mathbf W_k\mathbf H_k)\,\mathbb{E}\!\left[\tilde{\vec x}_{k|k-1}\vec w_{k,d}^\top\right] = (\mathbf I - \mathbf W_k\mathbf H_k)\mathbf Q_{k,d}.$$

对逆向状态关系 $\vec x_d = \mathbf F_{k,d}^{-1}(\vec x_k - \vec w_{k,d})$ 取条件期望与残差，得 $\hat{\vec x}_{d|k} = \mathbf F_{k,d}^{-1}(\hat{\vec x}_{k|k} - \hat{\vec w}_{k,d|k})$ 及 $\tilde{\vec x}_{d|k} = \mathbf F_{k,d}^{-1}(\tilde{\vec x}_{k|k} - \tilde{\vec w}_{k,d|k})$。两边求外积期望便导出含过程噪声的精确回溯状态协方差矩阵：

$$\begin{aligned}
\mathbf P_{xw|k} &= (\mathbf I - \mathbf W_k\mathbf H_k)\mathbf Q_{k,d},\\
\mathbf P_{dd|k} &= \mathbf F_{k,d}^{-1}\bigl(\mathbf P_{k|k} + \mathbf P_{ww|k} - \mathbf P_{xw|k} - \mathbf P_{xw|k}^\top\bigr)\mathbf F_{k,d}^{-\top}.
\end{aligned}\tag{C-20}$$

**3. 跨时刻互协方差与一步精确 OOSM 更新**

乱序新息 $\vec\nu_d = \vec z_d - \mathbf H_d\hat{\vec x}_{d|k} = \mathbf H_d\tilde{\vec x}_{d|k} + \vec v_d$ 的协方差为 $\mathbf S_d = \mathbf H_d\mathbf P_{dd|k}\mathbf H_d^\top + \mathbf R_d$。因 $\vec v_d$ 独立于 $\mathbf Z^{1:k}$，当前状态误差与乱序新息的互协方差由 $\mathbb{E}[\tilde{\vec x}_{k|k}\tilde{\vec x}_{d|k}^\top] = (\mathbf P_{k|k} - \mathbf P_{xw|k})\mathbf F_{k,d}^{-\top}$ 严格给出：

$$\begin{aligned}
\mathbf U_{k,d} &= \mathbf P_{k|k} - \mathbf P_{xw|k},\qquad \mathbf P_{x_k, z_d} = \mathbf U_{k,d}\,\mathbf F_{k,d}^{-\top}\mathbf H_d^\top,\\
\mathbf W_{\mathrm{oosm}} &= \mathbf P_{x_k, z_d}\mathbf S_d^{-1},\qquad
\hat{\vec x}_{k|k}^{\mathrm{new}} = \hat{\vec x}_{k|k} + \mathbf W_{\mathrm{oosm}}\vec\nu_d,\qquad
\mathbf P_{k|k}^{\mathrm{new}} = \mathbf P_{k|k} - \mathbf W_{\mathrm{oosm}}\mathbf S_d\mathbf W_{\mathrm{oosm}}^\top.
\end{aligned}\tag{C-21}$$

**与顺序卡尔曼滤波的数值等价性校验**：在一维常速度模型（式(C-9)，$q = 2$、$t_0=0, t_d=0.5, t_k=1.0$、初态 $\hat{\vec x}_0=[10, 2]^\top, \mathbf P_0=\begin{bmatrix}4&0.5\\0.5&1\end{bmatrix}$、观测 $H=[1,0], R_d=1, R_k=2, z_d=11.4, z_k=12.8$）下，先更新 $t_k$ 得 $\hat{\vec x}_{k|k}=[12.6154, 2.2308]^\top$，再经式(C-19)～(C-21)算得 $\hat{\vec w}_{k,d|k}=[0.0077, 0.0231]^\top$、回溯 $\hat{\vec x}_{d|k}=[11.5038, 2.2077]^\top$ 与最终后验 $\hat{\vec x}_{k|k}^{\mathrm{new}}=[12.5608, 2.2448]^\top$，与按真实时间序 $t_0 \to t_d \to t_k$ 顺序更新的结果误差 $< 10^{-15}$；若忽略过程噪声直接用 $\mathbf F_{k,d}^{-1}\hat{\vec x}_{k|k}$ 朴素回溯，状态偏差放大至 $8.15\times 10^{-3}$。

**失效边界**：式(C-19)～(C-21)严格成立在一步滞后区间 $t_{k-1} \le t_d < t_k$；当视觉延迟跨越多帧（$t_d < t_{k-1}$）时，$\vec w_{k,d}$ 同时与多帧历史新息相关，须采用多步等效近似或保留短滑窗队列重放。

### 3.6 GM-PHD 贝叶斯随机有限集（FISST PGFL）更新闭式推导

§3.3 式(C-12)直接给出了 PHD 强度更新方程。下面依托有限集统计（FISST）的**概率生成泛函（PGFL）**严格证明该更新公式（[Mahler, 2003](https://doi.org/10.1109/TAES.2003.1261119)），并揭示高斯混合闭式解与“幽灵效应”的代数来源。

**1. 概率生成泛函（PGFL）与联合状态—观测泛函 $F[g, h]$**

对状态空间 $\mathcal X$ 上的随机有限集 $X$ 与测试函数 $h:\mathcal X\to[0,1]$，定义 PGFL 为 $G_X[h]\triangleq\mathbb{E}\bigl[\prod_{\vec x\in X}h(\vec x)\bigr]$，一阶强度（PHD）即 $h\equiv 1$ 处的泛函导数 $D_X(\vec x)=\left.\frac{\delta G_X}{\delta\vec x}[h]\right|_{h=1}$。PHD 滤波的核心假设是将预测集 $X_{t|t-1}$ 近似为强度为 $D(\vec x)\equiv D_{t|t-1}(\vec x)$ 的泊松 RFS，其 PGFL 为 $G_{t|t-1}[h]=\exp\bigl(\int(h(\vec x)-1)D(\vec x)\,\mathrm d\vec x\bigr)$。

在标准多目标观测模型下，给定状态集 $X$，观测集 $Z = \bigl(\bigcup_{\vec x\in X}\Theta(\vec x)\bigr)\cup K_t$ 由各目标条件独立的伯努利检测集（检出概率 $p_D(\vec x)$、似然 $g_t(\vec z\mid\vec x)$）与独立泊松杂波集 $K_t$（强度 $\kappa_t(\vec z)$）并成。记内积 $\langle g, g_t(\cdot\mid\vec x)\rangle\triangleq\int g(\vec z)\,g_t(\vec z\mid\vec x)\,\mathrm d\vec z$，由独立并集 PGFL 相乘律对 $X$ 求期望，将 $h(\vec x)G_{\Theta(\vec x)}[g]$ 代入 $G_{t|t-1}[\cdot]$ 得到联合 PGFL：

$$F[g, h] = \exp\!\left(\int\bigl(g(\vec z)-1\bigr)\kappa_t(\vec z)\,\mathrm d\vec z + \int\Bigl[h(\vec x)\bigl(1-p_D(\vec x)+p_D(\vec x)\langle g, g_t(\cdot\mid\vec x)\rangle\bigr)-1\Bigr]D(\vec x)\,\mathrm d\vec x\right).\tag{C-22}$$

**2. 观测集高阶泛函导数与后验 PGFL 闭式结构**

由 Mahler 贝叶斯 PGFL 更新公式，收到观测集 $Z_t = \{\vec z_1,\dots,\vec z_m\}$ 后的后验 PGFL 为 $G_t[h] = \bigl(\left.\frac{\delta F}{\delta Z_t}[g,h]\right|_{g=0}\bigr)\big/\bigl(\left.\frac{\delta F}{\delta Z_t}[g,1]\right|_{g=0}\bigr)$。观察式(C-22)指数内部关于测试函数 $g$ 是**严格线性泛函**，记其斜率密度为 $\eta_h(\vec z)\triangleq\kappa_t(\vec z)+\int h(\vec x)p_D(\vec x)g_t(\vec z\mid\vec x)D(\vec x)\,\mathrm d\vec x$。对 $\vec z_1,\dots,\vec z_m$ 依次求泛函导数时，所有高阶混合导数恒为零，仅在指数前逐个拉出因子 $\eta_h(\vec z_i)$。再令 $g\equiv 0$ 并除以 $h\equiv 1$ 处的归一化常数，得精确后验 PGFL：

$$G_t[h] = \exp\!\left(\int\bigl(h(\vec x)-1\bigr)\bigl(1-p_D(\vec x)\bigr)D(\vec x)\,\mathrm d\vec x\right)\cdot\prod_{\vec z\in Z_t}\frac{\kappa_t(\vec z)+\int h(\vec x)\,p_D(\vec x)\,g_t(\vec z\mid\vec x)\,D(\vec x)\,\mathrm d\vec x}{\kappa_t(\vec z)+\int p_D(\vec\xi)\,g_t(\vec z\mid\vec\xi)\,D(\vec\xi)\,\mathrm d\vec\xi}.\tag{C-23}$$

**3. 对数泛函求导导出 PHD 更新与 GM-PHD 闭式递推**

利用 $G_t[1]=1$ 可知 $D_t(\vec x)=\left.\frac{\delta G_t}{\delta\vec x}[h]\right|_{h=1}=\left.\frac{\delta\ln G_t}{\delta\vec x}[h]\right|_{h=1}$。对式(C-23)取对数后求关于 $h$ 的一阶泛函导数并代入 $h\equiv 1$，乘积化为逐观测求和，完整证明式(C-12)的 PHD 更新主方程：

$$D_t(\vec x) = \bigl(1-p_D(\vec x)\bigr)D_{t|t-1}(\vec x) + \sum_{\vec z\in Z_t}\frac{p_D(\vec x)\,g_t(\vec z\mid\vec x)\,D_{t|t-1}(\vec x)}{\kappa_t(\vec z)+\int p_D(\vec\xi)\,g_t(\vec z\mid\vec\xi)\,D_{t|t-1}(\vec\xi)\,\mathrm d\vec\xi}.\tag{C-24}$$

当 $D_{t|t-1}(\vec x)=\sum_{j=1}^{J_{t|t-1}}w_{t|t-1}^{(j)}\mathcal N(\vec x;\vec m_{t|t-1}^{(j)},\mathbf P_{t|t-1}^{(j)})$、常检出率 $p_D$ 且线性高斯似然 $g_t(\vec z\mid\vec x)=\mathcal N(\vec z;\mathbf H\vec x,\mathbf R)$ 时，套用高斯乘积恒等式 $\mathcal N(\vec z;\mathbf H\vec x,\mathbf R)\mathcal N(\vec x;\vec m,\mathbf P)=q(\vec z)\mathcal N(\vec x;\vec m^+,\mathbf P^+)$（$q(\vec z)=\mathcal N(\vec z;\mathbf H\vec m,\mathbf H\mathbf P\mathbf H^\top+\mathbf R)$），直接把式(C-24)的积分化为有限求和，导出式(C-12)的 GM-PHD 权重与逐分量 KF 更新方程。

**代数洞见（“幽灵效应”的根源）**：式(C-23)表明，即使预测集是泊松 RFS，后验 $G_t[h]$ 也不再是泊松分布，而是一个漏检泊松集与 $\lvert Z_t\rvert$ 个独立多伯努利检测项的并集；下一帧重新强行投影回泊松分布（丢弃高阶基数方差）会使漏检目标的权重质量通过公共分母向邻近强观测目标偏移，这正是工程在高密度多说话人场景转向 CPHD 或带出生标签 LMB / $\delta$-GLMB 的理论动因。

---

## 四、盲源分离收敛定理：AuxIVA-IP / MDP 与 FastMNMF2 块坐标下降

第 8 章正文介绍了盲源分离的核心直觉与工程管线；本节补齐两条最关键的理论证明：（1）**AuxIVA-IP 辅助函数 MM 单调收敛定理与 MDP 最小失真反投影唯一解**；（2）**FastMNMF2 联合对角化块坐标下降（BCD）严格单调收敛步**。全节遵循 1-based 阵元索引 $m=1,\dots,M$、STFT 索引 $[k,\ell]$（$k=0,\dots,F-1$，$\ell=0,\dots,L-1$）与花体代价函数 $\mathcal J$。

### 4.1 AuxIVA-IP 辅助函数 MM 单调收敛定理与 MDP 最小失真反投影唯一解证明

**1. 球对称对比函数与 MM 紧致上界构造**

在正定混叠（$N=M$）下，设逐频解混矩阵 $\mathbf W[k]=[\vec w_1[k],\dots,\vec w_M[k]]^H\in\mathbb C^{M\times M}$、分离谱 $Y_n[k,\ell]=\vec w_n^H[k]\vec x[k,\ell]$、宽带源包络 $r_n[\ell]=\bigl(\sum_{k=0}^{F-1}\lvert Y_n[k,\ell]\rvert^2\bigr)^{1/2}$。采用球对称超高斯对比函数 $G(r)$（满足 $G'(r)/r$ 单调非增，典型拉普拉斯 $G(r)=r$），全频带负对数似然目标为（[Ono, 2011](https://doi.org/10.1109/ASPAA.2011.6082320)）：

$$\mathcal J_{\mathrm{IVA}}(\mathcal W) = \frac{1}{L}\sum_{\ell=0}^{L-1}\sum_{n=1}^{M}G\!\bigl(r_n[\ell]\bigr) - 2\sum_{k=0}^{F-1}\ln\lvert\det\mathbf W[k]\rvert.\tag{C-25}$$

因 $G(r)$ 关于 $u=r^2>0$ 为凹函数（对 $G(r)=\sqrt{u}$ 有 $G'(v)/(2v)=1/(2v)$），一阶切线上界给出对任意正辅助变量 $v_n[\ell]>0$ 成立的紧致不等式：$G(r_n[\ell])\le\frac{G'(v_n[\ell])}{2v_n[\ell]}r_n^2[\ell]+\bigl[G(v_n[\ell])-\frac{1}{2}v_n[\ell]G'(v_n[\ell])\bigr]$，等号当且仅当 $v_n[\ell]=r_n[\ell]$ 时取得。定义正定加权协方差 $\mathbf V_n[k]\triangleq\frac{1}{L}\sum_{\ell=0}^{L-1}\frac{G'(v_n[\ell])}{2v_n[\ell]}\vec x[k,\ell]\vec x^H[k,\ell]\succ\mathbf 0$，累加后构成二次型辅助函数：

$$\mathcal Q(\mathcal W,\mathcal V) = \sum_{k=0}^{F-1}\left(\sum_{n=1}^{M}\vec w_n^H[k]\mathbf V_n[k]\vec w_n[k] - 2\ln\lvert\det\mathbf W[k]\rvert\right) + R(\mathcal V) \ge \mathcal J_{\mathrm{IVA}}(\mathcal W).$$

**2. 迭代投影（IP）唯一极小步与单调收敛定理**

固定 $\mathcal V$ 与 $\mathbf W[k]$ 的其余 $M-1$ 行，仅优化第 $n$ 行共轭向量 $\vec w_n[k]$。由于 $\mathbf W[k]$ 的第 $n$ 行为 $\vec w_n^H[k]$，行列式 $\det\mathbf W[k]$ 关于 $\vec w_n^*[k]$ 全纯线性而 $\det\mathbf W^*[k]$ 与之无关，故 Wirtinger 偏导满足 $\frac{\partial(-2\ln\lvert\det\mathbf W\rvert)}{\partial\vec w_n^*}=-\frac{\partial\ln\det\mathbf W}{\partial\vec w_n^*}=-\mathbf W^{-1}\vec e_n$。令 $\frac{\partial\mathcal Q}{\partial\vec w_n^*[k]}=\mathbf V_n[k]\vec w_n[k]-\mathbf W^{-1}[k]\vec e_n=\vec 0$，左乘 $\mathbf W[k]$ 得 $\mathbf W[k]\mathbf V_n[k]\vec w_n[k]=\vec e_n$。

设上一轮矩阵为 $\mathbf W_{\mathrm{old}}[k]$，定义 $\vec u_n[k]\triangleq(\mathbf W_{\mathrm{old}}[k]\mathbf V_n[k])^{-1}\vec e_n$。因为新旧矩阵的其余 $M-1$ 行完全一致，对全部 $j\neq n$ 均有 $\vec w_j^H[k]\mathbf V_n[k]\vec u_n[k]=0$，故新解必共线于 $\vec u_n[k]$（记 $\vec w_n[k]=\alpha\vec u_n[k]$）。将该直线代入 $\mathcal Q$ 得到关于标量幅值 $\lvert\alpha\rvert>0$ 的单变量严格凸函数 $\lvert\alpha\rvert^2(\vec u_n^H\mathbf V_n\vec u_n)-2\ln\lvert\alpha\rvert+\mathrm{const}$，其二阶导数 $2\vec u_n^H\mathbf V_n\vec u_n+2/\lvert\alpha\rvert^2>0$，在 $\lvert\alpha\rvert=(\vec u_n^H\mathbf V_n\vec u_n)^{-1/2}$ 处取得全局唯一极小点：

$$\vec u_n[k] = \bigl(\mathbf W[k]\mathbf V_n[k]\bigr)^{-1}\vec e_n,\qquad
\vec w_n[k] \leftarrow \frac{\vec u_n[k]}{\sqrt{\vec u_n^H[k]\mathbf V_n[k]\vec u_n[k]}},\qquad
\mathcal J_{\mathrm{IVA}}(\mathcal W^{(t+1)}) \le \mathcal Q(\mathcal W^{(t+1)},\mathcal V^{(t)}) \le \mathcal J_{\mathrm{IVA}}(\mathcal W^{(t)}).\tag{C-26}$$

在正定协方差假设下 $\mathcal J_{\mathrm{IVA}}$ 存在有限下界，因而免步长 IP 迭代的代价序列严格单调不升并必收敛至驻点。

**3. 最小失真原理（MDP / Projection Back）唯一闭式解证明**

解混矩阵 $\mathbf W[k]$ 逐频左乘任意非零复对角阵均不改变独立性，因而存在频变复尺度歧义。为将第 $n$ 路分离输出 $Y_n[k,\ell]$ 无失真地映射回参考阵元 $r\in\{1,\dots,M\}$ 处的真实声源图像，**最小失真原理（MDP）**（Matsuoka & Nakashima, 2001）寻找复标量系数向量 $\vec\gamma_r[k]=[\gamma_{r,1}[k],\dots,\gamma_{r,M}[k]]^\top\in\mathbb C^M$，极小化参考麦信号的均方重构误差：

$$\min_{\vec\gamma_r[k]\in\mathbb C^M}\mathcal J_{\mathrm{MDP}}(\vec\gamma_r[k]) = \mathbb{E}\!\left[\Bigl\lvert x_r[k,\ell] - \sum_{n=1}^{M}\gamma_{r,n}[k]\,Y_n[k,\ell]\Bigr\rvert^2\right].$$

由 $\vec y[k,\ell]=\mathbf W[k]\vec x[k,\ell]$ 与 $\mathbf W[k]$ 可逆，精确有 $x_r[k,\ell]=\vec e_r^\top\mathbf W^{-1}[k]\vec y[k,\ell]$。记分离输出协方差 $\mathbf R_{yy}[k]=\mathbf W[k]\mathbf R_{xx}[k]\mathbf W^H[k]$，将目标展开为厄米二次型：

$$\mathcal J_{\mathrm{MDP}}(\vec\gamma_r[k]) = \bigl(\vec\gamma_r[k] - (\mathbf W^{-1}[k])^\top\vec e_r\bigr)^\top\mathbf R_{yy}[k]\bigl(\vec\gamma_r[k] - (\mathbf W^{-1}[k])^\top\vec e_r\bigr)^*.$$

只要观测协方差满秩（$\mathbf R_{xx}[k]\succ\mathbf 0$）且 $\mathbf W[k]$ 非奇异，便有 $\mathbf R_{yy}[k]\succ\mathbf 0$，该二次型在零误差点取得**全局唯一解**（等价地，对全阵元不相关输出得对角重标定阵 $\mathbf\Lambda_{\mathrm{MDP}}[k]=\operatorname{diag}(\mathbf W^{-1}[k])$）：

$$\gamma_{r,n}^\star[k] = \bigl[\mathbf W^{-1}[k]\bigr]_{r,n},\qquad
\hat c_{n,r}[k,\ell] = \bigl[\mathbf W^{-1}[k]\bigr]_{r,n}\,Y_n[k,\ell],\qquad
\mathbf\Lambda_{\mathrm{MDP}}[k] = \operatorname{diag}\!\bigl(\mathbf W^{-1}[k]\bigr).\tag{C-27}$$

**失效边界**：若某频点两源强相干导致 $\mathbf W[k]$ 条件数恶化，直接求逆会放大底噪；工程宜对 $\mathbf W[k]$ 施以微小正则线性求解（如 `solve(W + eps_dl * I, I)`）。

### 4.2 FastMNMF2 联合对角化块坐标下降收敛步与全频共享权重证明

初代 FastMNMF（式(C-5)）为每个频点独立估计空间权重 $\vec g_n[k]$，虽加速了求逆，却在强混响下仍留有跨频排列歧义。**FastMNMF2**（[Sekiguchi et al., 2020](https://doi.org/10.1109/TASLP.2020.3019181)）将各源满秩空间协方差约束为共享可逆对角化阵 $\mathbf Q[k]\in\mathbb C^{M\times M}$ 与**全频共享非负空间基 $\tilde{\vec g}_n\in\mathbb R_+^M$（不含下标 $k$）**的联合合同对角化：

$$\mathbf G_n[k] = \mathbf Q^{-1}[k]\operatorname{diag}(\tilde{\vec g}_n)\mathbf Q^{-H}[k],\qquad
\lambda_n[k,\ell] = \sum_{r=1}^{R}T_{n,k,r}H_{n,r,\ell}.$$

记对角化域观测功率 $\tilde x_m[k,\ell]\triangleq\lvert[\mathbf Q[k]\vec x[k,\ell]]_m\rvert^2$ 与对角模型总方差 $y_m[k,\ell]\triangleq\sum_{n=1}^{N}\lambda_n[k,\ell]\tilde g_{n,m}$，总负对数似然代价函数为：

$$\mathcal J_{\mathrm{FM2}}(\mathbf Q,\tilde{\mathbf G},\mathbf T,\mathbf H) = \sum_{k=0}^{F-1}\sum_{\ell=0}^{L-1}\sum_{m=1}^{M}\left(\frac{\tilde x_m[k,\ell]}{y_m[k,\ell]} + \ln y_m[k,\ell]\right) - 2L\sum_{k=0}^{F-1}\ln\lvert\det\mathbf Q[k]\rvert.\tag{C-28}$$

```text
  多麦 STFT X[k,l] ──► [块 1: IS-NMF 乘性更新 (C-29)]
                         顺序更新 g_tilde (全频共享) -> T -> H
                                         │
                                         ▼
                       [块 2: 对角化阵 Q[k] IP 精确极小步 (C-30)]
                         逐行解 (Q[k] V_m[k]) u_m = e_m 并单位化
                                         │
                                         ▼
                       [尺度不变归一化: tr(Q Q^H)=M, sum_m g_tilde=1]
                         └──── 收敛前循环 ────┘    收敛后 -> 联合对角化 MWF
```

下面证明块坐标下降（BCD）两套交替更新步均使 $\mathcal J_{\mathrm{FM2}}$ 严格单调不升。

**1. 块 1：非负参数 $(\tilde{\mathbf G}, \mathbf T, \mathbf H)$ 的双不等式 MM 乘性更新**

固定 $\mathbf Q[k]$，将 $y_m[k,\ell]=\sum_{n,r}T_{n,k,r}H_{n,r,\ell}\tilde g_{n,m}$ 代入式(C-28)。对凸函数 $1/y$ 引入归一化辅助权 $\beta_{n,r,m}[k,\ell]=T_{n,k,r}^{(0)}H_{n,r,\ell}^{(0)}\tilde g_{n,m}^{(0)}/y_m^{(0)}[k,\ell]$（$\sum_{n,r}\beta=1$）套用 Jensen 不等式：$\frac{1}{y_m}\le\sum_{n,r}\frac{\beta_{n,r,m}^2}{T_{n,k,r}H_{n,r,\ell}\tilde g_{n,m}}$；对凹函数 $\ln y$ 作一阶切线上界：$\ln y_m\le\ln y_m^{(0)}+(y_m-y_m^{(0)})/y_m^{(0)}$。合写分离变量后的紧致代理函数，分别对 $\tilde g_{n,m}$、$T_{n,k,r}$、$H_{n,r,\ell}$ 求偏导置零，得到保证单调不升的闭式平方根乘性更新：

$$\begin{aligned}
\tilde g_{n,m} &\leftarrow \tilde g_{n,m}\sqrt{\frac{\sum_{k,\ell}\lambda_n[k,\ell]\,\tilde x_m[k,\ell]\,y_m^{-2}[k,\ell]}{\sum_{k,\ell}\lambda_n[k,\ell]\,y_m^{-1}[k,\ell]}},\\
T_{n,k,r} &\leftarrow T_{n,k,r}\sqrt{\frac{\sum_{\ell,m}\tilde g_{n,m}H_{n,r,\ell}\,\tilde x_m[k,\ell]\,y_m^{-2}[k,\ell]}{\sum_{\ell,m}\tilde g_{n,m}H_{n,r,\ell}\,y_m^{-1}[k,\ell]}},\\
H_{n,r,\ell} &\leftarrow H_{n,r,\ell}\sqrt{\frac{\sum_{k,m}\tilde g_{n,m}T_{n,k,r}\,\tilde x_m[k,\ell]\,y_m^{-2}[k,\ell]}{\sum_{k,m}\tilde g_{n,m}T_{n,k,r}\,y_m^{-1}[k,\ell]}}.
\end{aligned}\tag{C-29}$$

**2. 块 2：对角化矩阵 $\mathbf Q[k]$ 的 IP 精确极小步与尺度不变重标定**

固定 $(\tilde{\mathbf G}, \mathbf T, \mathbf H)$，按行记 $\mathbf Q[k]=[\vec q_1[k],\dots,\vec q_M[k]]^H$ 并定义加权空间协方差 $\mathbf V_m[k]\triangleq\frac{1}{L}\sum_{\ell=0}^{L-1}\frac{\vec x[k,\ell]\vec x^H[k,\ell]}{y_m[k,\ell]}\succ\mathbf 0$，则式(C-28)关于 $\mathbf Q[k]$ 退化为与 AuxIVA 辅助函数同构的标准形式 $L\bigl(\sum_{m=1}^{M}\vec q_m^H[k]\mathbf V_m[k]\vec q_m[k]-2\ln\lvert\det\mathbf Q[k]\rvert\bigr)+\mathrm{const}$。调用 §4.1 IP 唯一极小步便可写出每行精确更新与收敛后联合对角化多通道维纳滤波（MWF）重构：

$$\vec u_m[k] = \bigl(\mathbf Q[k]\mathbf V_m[k]\bigr)^{-1}\vec e_m,\qquad
\vec q_m[k] \leftarrow \frac{\vec u_m[k]}{\sqrt{\vec u_m^H[k]\mathbf V_m[k]\vec u_m[k]}},\qquad
\hat{\vec c}_n[k,\ell] = \mathbf Q^{-1}[k]\operatorname{diag}\!\left(\frac{\lambda_n[k,\ell]\,\tilde{\vec g}_n}{\vec y[k,\ell]}\right)\mathbf Q[k]\vec x[k,\ell].\tag{C-30}$$

**尺度不变重标定校验**：每轮迭代末尾令 $\phi[k]=\frac{1}{M}\operatorname{tr}(\mathbf Q[k]\mathbf Q^H[k])$ 并同步缩放 $\mathbf Q[k]\leftarrow\mathbf Q[k]/\sqrt{\phi[k]}$、$T_{n,k,r}\leftarrow T_{n,k,r}/\phi[k]$；此时 $\tilde x_m$ 与 $y_m$ 同缩 $\phi^{-1}$ 使比值项 $\tilde x_m/y_m$ 恒定，且对数项增量 $LM\ln(\phi^{-1})$ 与雅可比增量 $-2L\ln(\phi^{-M/2})$ 精确抵消，保证 $\mathcal J_{\mathrm{FM2}}$ 严格不变并防止浮点上下溢；随后归一化 $\sum_{m=1}^M\tilde g_{n,m}=1$ 并将和值吸收至 $\mathbf T_n$，完成闭环。

---

## 核心参考文献

- Singer, R. A. (1970), *Estimating Optimal Tracking Filter Performance for Manned Maneuvering Targets*, *IEEE Trans. Aerosp. Electron. Syst.* AES-6(4), 473–483. [DOI](https://doi.org/10.1109/TAES.1970.310128)

- Miyoshi, M. & Kaneda, Y. (1988), *Inverse Filtering of Room Acoustics*, *IEEE TASSP* 36(2), 145–152. [PDF](https://www.kanedayyy.jp/asp/pub/sig_ac/MINT1988paper.pdf)
- Drude, L., Heymann, J., Boeddeker, C. & Haeb-Umbach, R. (2018), *NARA-WPE: A Python Package for Weighted Prediction Error Dereverberation in Numpy and Tensorflow for Online and Offline Processing*, *ITG 2018*. [PDF](https://groups.uni-paderborn.de/nt/pubs/2018/ITG_2018_Drude_Paper.pdf)
- Sekiguchi, K. et al. (2020), *Fast Multichannel Nonnegative Matrix Factorization with Directivity-Aware Jointly-Diagonalizable Spatial Covariance Matrices for Blind Source Separation*, *IEEE/ACM TASLP* 28, 2610–2625. [DOI](https://doi.org/10.1109/TASLP.2020.3019181)
- Scheibler, R. & Ono, N. (2019), *Independent Vector Analysis with More Microphones Than Sources*, *WASPAA 2019*. [arXiv](https://arxiv.org/html/1905.07880v2)
- Boeddeker, C. et al. (2018), *Front-End Processing for the CHiME-5 Dinner Party Scenario*, *CHiME5 Workshop*. [PDF](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf); Ito, N., Araki, S. & Nakatani, T. (2016), *Complex Angular Central Gaussian Mixture Model for Directional Statistics in Mask-Based Microphone Array Signal Processing*, *EUSIPCO 2016*. [PDF](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2016/papers/1570256519.pdf)
- Ward, D. B., Lehmann, E. A. & Williamson, R. C. (2003), *Particle Filtering Algorithms for Tracking an Acoustic Source in a Reverberant Environment*, *IEEE TSAP* 11(6), 826–836. [DOI](https://doi.org/10.1109/TSA.2003.818112)
- Julier, S. J. & Uhlmann, J. K. (2004), *Unscented Filtering and Nonlinear Estimation*, *Proc. IEEE* 92(3), 401–422. [DOI](https://doi.org/10.1109/JPROC.2003.823141); van der Merwe, R. & Wan, E. (2001), *The Square-Root Unscented Kalman Filter*, *ICASSP 2001*. [DOI](https://doi.org/10.1109/ICASSP.2001.940586)
- Vo, B.-N. & Ma, W.-K. (2006), *The Gaussian Mixture Probability Hypothesis Density Filter*, *IEEE TSP* 54(11), 4091–4104. [DOI](https://doi.org/10.1109/TSP.2006.881190)
- Schuhmacher, D., Vo, B.-T. & Vo, B.-N. (2008), *A Consistent Metric for Performance Evaluation of Multi-Object Filters*, *IEEE TSP* 56(8), 3447–3457. [DOI](https://doi.org/10.1109/TSP.2008.920469); Rahmathullah, A. S. et al. (2017), *Generalized Optimal Sub-Pattern Assignment Metric*, *FUSION 2017*. [arXiv](https://arxiv.org/abs/1601.05585)
- Bar-Shalom, Y. (2002), *Update with Out-of-Sequence Measurements in Tracking: Exact Solution*, *IEEE Trans. Aerosp. Electron. Syst.* 38(3), 769–777. [DOI](https://doi.org/10.1109/TAES.2002.1008988)
- Mahler, R. P. S. (2003), *Multitarget Bayes Filtering via First-Order Multitarget Moments*, *IEEE Trans. Aerosp. Electron. Syst.* 39(4), 1152–1178. [DOI](https://doi.org/10.1109/TAES.2003.1261119)
- Ono, N. (2011), *Stable and Fast Update Rules for Independent Vector Analysis Based on Auxiliary Function Technique*, *WASPAA 2011*, 189–192. [DOI](https://doi.org/10.1109/ASPAA.2011.6082320)
- Matsuoka, K. & Nakashima, S. (2001), *Minimal Distortion Principle for Blind Source Separation*, *Proc. ICA 2001*, 722–727.
