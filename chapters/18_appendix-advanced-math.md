🌐 **简体中文** ｜ [English](../chapters_en/18_appendix-advanced-math.md)

> 附录 C · 前篇：[附录 B 路径地图与排障手册](17_appendix-guide.md) ｜ 核心前置：[第 0 章 核心数学基础](00_math-foundations.md) ｜ [全书导读](00_overview.md)

---

## 附录 C：高阶数学急救卡（关卡 3 按需查阅）

本附录按**“正文章节卡点 → 急救卡直达”**重组全书**关卡 3** 的高阶数学工具，专门支撑第 12～15 章四篇扩展专题与主线进阶小节，并与 **[Layer 2 数学工具箱手册](../deep-dives/math-toolbox.md#card-m13)** 的 18 张独立速查卡（`card-m01`～`card-m18`）一一合龙。初次入门可先按[第 0 章](00_math-foundations.md)读通第 1～11 章主干；遇到具体高阶推导卡点时，直接从下表反查跳转：

| 正文章节与常见数学卡点 | 本附录急救小节 | Layer 2 数学工具箱合龙直达 | 配套练习 |
|---|---|---|---|
| **第 1～2 章**：复内积、正交投影、SI-SDR、三维弥散场 $\operatorname{sinc}$ | 见[第 0 章](00_math-foundations.md)与[附录 A](16_appendix-symbols-math.md) | [`M-01`](../deep-dives/math-toolbox.md#card-m01)、[`M-02`](../deep-dives/math-toolbox.md#card-m02)、[`M-12`](../deep-dives/math-toolbox.md#card-m12) | `E00-01`～`06` |
| **第 3 章（§3.1、§3.3）**：稀疏协同阵 Khatri–Rao、Vandermonde、柱贝塞尔 | [§18.3.3](#sec-18-3-3)、[§18.6.1](#sec-18-6-1) | [`M-05`](../deep-dives/math-toolbox.md#card-m05)、[`M-07`](../deep-dives/math-toolbox.md#card-m07)、[`M-16`](../deep-dives/math-toolbox.md#card-m16) | [E00-10](00_math-foundations.md#e00-10) |
| **第 4 章（§4.6–§4.8）**：Root-MUSIC、TLS-ESPRIT、子空间微扰、$\ell_1$ 软阈值、CRLB | [§18.2.2](#sec-18-2-2)、[§18.3.1](#sec-18-3-1)、[§18.4.3](#sec-18-4-3) | [`M-03`](../deep-dives/math-toolbox.md#card-m03)、[`M-09`](../deep-dives/math-toolbox.md#card-m09)、[`M-10`](../deep-dives/math-toolbox.md#card-m10)、[`M-15`](../deep-dives/math-toolbox.md#card-m15) | [E00-08](00_math-foundations.md#e00-08) |
| **第 5 章（§5.3、§5.8–§5.9）**：SOCP/SDP 稳健波束、GEV、球谐展开、刚性球与可微伴随反传 | [§18.1.1](#sec-18-1-1)、[§18.4.2–§18.4.3](#sec-18-4-2)、[§18.6.2–§18.6.3](#sec-18-6-2)（式(18-22)） | [`M-06`](../deep-dives/math-toolbox.md#card-m06)、[`M-08`](../deep-dives/math-toolbox.md#card-m08)、[`M-15`](../deep-dives/math-toolbox.md#card-m15)、[`M-16`](../deep-dives/math-toolbox.md#card-m16) | [E00-16](00_math-foundations.md#e00-16) |
| **第 6～7 章（§6.6、§7.2、§7.6）**：多相 Noble 恒等式、Bézout 互素逆、MM/IRLS、矩阵微分与 OT-CFM | [§18.2.2](#sec-18-2-2)、[§18.2.4](#sec-18-2-4)、[§18.3.2](#sec-18-3-2)、[§18.4.1](#sec-18-4-1)、[§18.4.4](#sec-18-4-4)、[§18.6.3](#sec-18-6-3)（式(18-23)） | [`M-04`](../deep-dives/math-toolbox.md#card-m04)、[`M-14`](../deep-dives/math-toolbox.md#card-m14)、[`M-15`](../deep-dives/math-toolbox.md#card-m15) | [E00-12](00_math-foundations.md#e00-12) |
| **第 8 章（§8.1、§8.3–§8.6）**：EM/ELBO、IS-NMF、重尾先验、PIT 匈牙利指派与流匹配梯度等价 | [§18.4.1](#sec-18-4-1)、[§18.5.1–§18.5.3](#sec-18-5-1)、[§18.6.3](#sec-18-6-3)（式(18-23)） | [`M-17`](../deep-dives/math-toolbox.md#card-m17) | [E00-15](00_math-foundations.md#e00-15) |
| **第 9 章（§9.2–§9.4）**：$\mathrm{SO}(3)$/SLERP、EKF/UKF/PF/vMF/PHD、$\chi^2$ 门控与指派 | [§18.1.2–§18.1.3](#sec-18-1-2)、[§18.5.2–§18.5.4](#sec-18-5-2) | [`M-11`](../deep-dives/math-toolbox.md#card-m11)、[`M-13`](../deep-dives/math-toolbox.md#card-m13)、[`M-17`](../deep-dives/math-toolbox.md#card-m17)、[`M-18`](../deep-dives/math-toolbox.md#card-m18) | [E00-02](00_math-foundations.md#e00-02)、[E00-15](00_math-foundations.md#e00-15) |
| **第 10～11 章（§10.2、§11.5）**：分数时延滚降、多相抽取、二项/Wilson 置信界与 Bonferroni | [§18.2.3–§18.2.4](#sec-18-2-3)、[§18.4.2](#sec-18-4-2)、[§18.5.4](#sec-18-5-4) | [`M-14`](../deep-dives/math-toolbox.md#card-m14)、[`M-18`](../deep-dives/math-toolbox.md#card-m18) | — |
| **第 12 章（专题Ⅰ 声学成像）**：NNLS KKT、投影 Gauss–Seidel、CMF Khatri–Rao 与 SDP | [§18.3.3](#sec-18-3-3)、[§18.4.2–§18.4.3](#sec-18-4-2) | [`M-07`](../deep-dives/math-toolbox.md#card-m07)、[`M-15`](../deep-dives/math-toolbox.md#card-m15) | [E00-10](00_math-foundations.md#e00-10)、[E00-12](00_math-foundations.md#e00-12) |
| **第 13 章（专题Ⅱ 分布式协同）**：生成树无环汇聚、迭代谱半径判据与松弛阻尼 | [§18.3.4](#sec-18-3-4) | [`M-06`](../deep-dives/math-toolbox.md#card-m06)、[`M-18`](../deep-dives/math-toolbox.md#card-m18) | — |
| **第 14 章（专题Ⅲ 空间可穿戴）**：AmbiX 坐标桥、四元数 SLERP、MagLS、球谐刚性球与 Wigner-D 递归 | [§18.1](#sec-18-1)、[§18.4.3](#sec-18-4-3)、[§18.6.2–§18.6.3](#sec-18-6-2)（式(18-24)） | [`M-13`](../deep-dives/math-toolbox.md#card-m13)、[`M-15`](../deep-dives/math-toolbox.md#card-m15)、[`M-16`](../deep-dives/math-toolbox.md#card-m16) | [E00-01](00_math-foundations.md#e00-01)、[E00-16](00_math-foundations.md#e00-16) |
| **第 15 章（专题Ⅳ 目标提取/日志）**：匈牙利最优指派（DER）与非高斯条件模型 | [§18.5.2–§18.5.3](#sec-18-5-2) | [`M-17`](../deep-dives/math-toolbox.md#card-m17) | [E00-15](00_math-foundations.md#e00-15) |

> **适用范围与复现提示**：本附录含 7 张高阶机理配图（图 119、图 117、图 179、图 121、图 122、图 180、图 89），与[第 0 章](00_math-foundations.md)共用纯 NumPy 数值核与命令行核对入口（见[§0.6.3](00_math-foundations.md#sec-0-6-3)），经典参考文献统一收录于[§0.6.2](00_math-foundations.md#sec-0-6-2)。

---

<a name="sec-18-1"></a>

### 18.1 空间多坐标系桥接、SO(3) 刚体旋转与单位四元数

<a name="sec-18-1-1"></a>

#### 18.1.1 四套空间坐标系桥接

跨阅球谐波束文献（[第 5 章 §5.8](05_beamforming.md#sec-5-8)）与空间音频开源库（[第 14 章 §14.2](14_spatial-wearable-arrays.md#sec-14-2)）时，不同标准对“正前方是哪条轴”“方位角顺时针还是逆时针为正”各有约定。为避免方向左右静默翻转，下表汇总全书涉及的四套三维坐标系：

| 坐标系名称 | 适用章节与标准 | 笛卡尔基底定义 | 方位角零点与正旋向 | 俯仰 / 极角定义 |
|---|---|---|---|---|
| 右手笛卡尔系 $(x,y,z)$ | 全书欧氏内积共同基底 | 阵元坐标 $\vec r_m$、声源 $\vec p = r\vec u$ | — | — |
| 本书平面阵参考系 $(\theta_{\mathrm{book}}, \phi_{\mathrm{el}}, r)$ | 第 2～13 章默认 | 线阵沿 $x$ 轴，$+y$ 为正前正横，$+z$ 向上 | $\theta_{\mathrm{book}}$ 从 $+y$ 向 $+x$ **顺时针**为正 | $\phi_{\mathrm{el}} \in [-90^\circ, +90^\circ]$ 从水平面向上 |
| 同基底球谐极角系 $(\alpha, \vartheta, r)$ | 第 5 章 §5.8 与 §18.6 | 与上相同 $(x,y,z)$ | $\alpha \in (-\pi, \pi]$ 从 $+x$ 向 $+y$ **逆时针**为正 | 余纬角 $\vartheta \in [0, \pi]$ 从天顶 $+z$ 向下 |
| 听者局部 AmbiX / AES69 (`SOFA`) 系 | [第 3 章 §3.1.1](03_array-geometry.md#sec-3-1-1) 与[第 14 章 §14.2](14_spatial-wearable-arrays.md#sec-14-2) | 听者正前 $+x_{\mathrm{AmbiX}}$、正左 $+y_{\mathrm{AmbiX}}$、正上 $+z_{\mathrm{AmbiX}}$ | 水平方位从 $+x_{\mathrm{AmbiX}}$ 向 $+y_{\mathrm{AmbiX}}$ **逆时针**为正 | 俯仰角从水平面向上为正 |

AES69（`SOFA`）标准的正式字段名为 `(azimuth, elevation, radius)`，默认听者正前为 `ListenerView = [1, 0, 0]`（$+x_{\mathrm{AmbiX}}$）、头顶为 `ListenerUp = [0, 0, 1]`（$+z_{\mathrm{AmbiX}}$）、正左为 $+y_{\mathrm{AmbiX}}$。

为免与本书俯仰角 $\phi_{\mathrm{el}}$ 撞符，本书将 SOFA 球面角记为 $(\phi_{\mathrm{SOFA}}, \delta_{\mathrm{SOFA}})$，并用下标 $\mathrm{AmbiX}$ 标示该听者局部系，以区别于第 9 章的阵列局部系 $\vec u_{\mathrm{A}}$。

下面把坐标系换算关系一步步对齐。当听者正前方 $+x_{\mathrm{AmbiX}}$ 与本书正横方向 $+y$ 物理重合、头顶 $+z_{\mathrm{AmbiX}}$ 与 $+z$ 重合时，听者正左方正好指向本书的 $-x$ 轴，因此笛卡尔轴桥为 $(x_{\mathrm{AmbiX}}, y_{\mathrm{AmbiX}}, z_{\mathrm{AmbiX}}) = (y, -x, z)$。

同时，顺时针量度的 $\theta_{\mathrm{book}}$ 换作逆时针量度后符号取反，故 $\phi_{\mathrm{SOFA}} = -\theta_{\mathrm{book}}$；而同基底球谐系从 $+x$ 向 $+y$ 逆时针量度，与 $+y$ 顺时针量度的 $\theta_{\mathrm{book}}$ 互余，故 $\alpha = 90^\circ - \theta_{\mathrm{book}}$，余纬角 $\vartheta = 90^\circ - \phi_{\mathrm{el}}$。四套坐标系的闭合换算关系如下：

$$\begin{aligned}
\alpha &= 90^\circ - \theta_{\mathrm{book}} \pmod{360^\circ},\\
\vartheta &= 90^\circ - \phi_{\mathrm{el}},\\
\phi_{\mathrm{SOFA}} &= -\theta_{\mathrm{book}} \pmod{360^\circ},\\
\delta_{\mathrm{SOFA}} &= \phi_{\mathrm{el}},\\
\vec u &= \begin{bmatrix}
\cos\phi_{\mathrm{el}}\sin\theta_{\mathrm{book}}\\
\cos\phi_{\mathrm{el}}\cos\theta_{\mathrm{book}}\\
\sin\phi_{\mathrm{el}}
\end{bmatrix}\\
&= \begin{bmatrix}
\sin\vartheta\cos\alpha\\
\sin\vartheta\sin\alpha\\
\cos\vartheta
\end{bmatrix},\\
\vec p &= r\vec u = \begin{bmatrix}x\\ y\\ z\end{bmatrix},\\
\vec u_{\mathrm{AmbiX}} &= \begin{bmatrix}
\cos\delta_{\mathrm{SOFA}}\cos\phi_{\mathrm{SOFA}}\\
\cos\delta_{\mathrm{SOFA}}\sin\phi_{\mathrm{SOFA}}\\
\sin\delta_{\mathrm{SOFA}}
\end{bmatrix}\\
&= \begin{bmatrix}u_y\\ -u_x\\ u_z\end{bmatrix},\\
\vec p_{\mathrm{AmbiX}} &= r\vec u_{\mathrm{AmbiX}} = \begin{bmatrix}y\\ -x\\ z\end{bmatrix}.
\end{aligned}\tag{18-1}$$

其中方位角 $\alpha$ 与 $\phi_{\mathrm{SOFA}}$ 按模 $360^\circ$ 折叠至 $(-180^\circ, 180^\circ]$。对应地，由笛卡尔坐标反解其余两套方位角分别为 $\alpha = \operatorname{atan2}(y, x)$ 与 $\phi_{\mathrm{SOFA}} = \operatorname{atan2}(y_{\mathrm{AmbiX}}, x_{\mathrm{AmbiX}}) = \operatorname{atan2}(-x, y)$。

**手算核对（四套坐标系互转复算）。** 承接 [第 0 章 §0.2.1](00_math-foundations.md#sec-0-2-1) 的空间点 $\theta_{\mathrm{book}} = 60^\circ, \phi_{\mathrm{el}} = 30^\circ, r = 2.0\ \mathrm{m}$，其本书坐标为 $\vec p = [1.5,\ 0.87\ (\sqrt{3}/2),\ 1.0]^\top\ \mathrm{m}$。

按式(18-1)换算到球谐与听者局部系，得球谐角 $\alpha = 30^\circ$、$\vartheta = 60^\circ$，以及 SOFA 球面角 $\phi_{\mathrm{SOFA}} = -60^\circ$、$\delta_{\mathrm{SOFA}} = +30^\circ$：

$$\begin{aligned}
\vec p_{\mathrm{AmbiX}} &= \begin{bmatrix}y\\ -x\\ z\end{bmatrix}
= \begin{bmatrix}\sqrt{3}/2\\ -1.5\\ 1.0\end{bmatrix}\ \mathrm{m}
\approx \begin{bmatrix}0.87\\ -1.5\\ 1.0\end{bmatrix}\ \mathrm{m},\\
\vec p_{\mathrm{SOFA}} &= 2\bigl[\cos 30^\circ\cos(-60^\circ),\\
&\qquad \cos 30^\circ\sin(-60^\circ),\ \sin 30^\circ\bigr]^\top\\
&= \left[\frac{\sqrt{3}}{2},\ -\frac{3}{2},\ 1\right]^\top = \vec p_{\mathrm{AmbiX}},
\end{aligned}$$

两种算法完全一致（独立第二组参数的数值验证见练习 [E00-01](00_math-foundations.md#e00-01)）。

<a name="sec-18-1-2"></a>

#### 18.1.2 SO(3) 旋转矩阵与万向节死锁

回到 [第 0 章 §0.1.1](00_math-foundations.md#sec-0-1-1) 的图 88(b) 刚体姿态旋转预览：在 [第 0 章 §0.2.5](00_math-foundations.md#sec-0-2-5) 建立矩阵乘法、转置、正交性、行列式与 Frobenius 范数后，可以顺理成章地用 $3\times 3$ 实矩阵刻画三维刚体旋转。在矩阵乘向量 $\mathbf R\vec v = v_1\vec r_1 + v_2\vec r_2 + v_3\vec r_3$ 中，**矩阵 $\mathbf R$ 的第 $j$ 列恰好就是第 $j$ 个坐标轴基向量 $\vec e_j$ 旋转后的像**。

刚体旋转必须保持一切长度和夹角不变且不产生镜面翻转，因此同时满足正交性 $\mathbf R^\top\mathbf R = \mathbf I_3$（三列两两垂直且为单位长）与右手定向 $\det\mathbf R = +1$。全体此类 $3\times 3$ 实矩阵构成**三维特殊正交群 $\mathrm{SO}(3)$**。

借助“第 $j$ 列即基向量 $\vec e_j$ 的像”这一规则，按右手定则逐轴写出三个基元旋转矩阵，同时看清为什么绕 $y$ 轴旋转 $\mathbf R_y(\beta)$ 中 $\sin\beta$ 的正负号位置与 $\mathbf R_z, \mathbf R_x$ 相反：

- **绕 $+z$ 轴转 $\alpha$（偏航 yaw）**：右手大拇指指向 $+z$，四指从 $+x$ 卷向 $+y$，故 $\vec e_x \mapsto [\cos\alpha, \sin\alpha, 0]^\top$、$\vec e_y \mapsto [-\sin\alpha, \cos\alpha, 0]^\top$、$\vec e_z$ 保持不变。
- **绕 $+y$ 轴转 $\beta$（俯仰 pitch）**：右手大拇指指向 $+y$，因右手系循环叉积为 $\vec e_z \times \vec e_x = +\vec e_y$，四指是**从 $+z$ 卷向 $+x$**。因此 $\vec e_z \mapsto [\sin\beta, 0, \cos\beta]^\top$（第 $3$ 列首行为 $+\sin\beta$），而 $\vec e_x$ 被压向 $-z$ 侧得 $\vec e_x \mapsto [\cos\beta, 0, -\sin\beta]^\top$（第 $1$ 列末行为 $-\sin\beta$）。这就是 $\mathbf R_y(\beta)$ 正负号反置的几何根源。
- **绕 $+x$ 轴转 $\gamma$（横滚 roll）**：右手大拇指指向 $+x$，四指从 $+y$ 卷向 $+z$，故 $\vec e_y \mapsto [0, \cos\gamma, \sin\gamma]^\top$、$\vec e_z \mapsto [0, -\sin\gamma, \cos\gamma]^\top$。

将三组基向量像依次排成列，得到三个基元旋转矩阵：

$$\begin{aligned}
\mathbf R_z(\alpha) &= \begin{bmatrix}
\cos\alpha & -\sin\alpha & 0\\
\sin\alpha & \cos\alpha & 0\\
0 & 0 & 1
\end{bmatrix},\\
\mathbf R_y(\beta) &= \begin{bmatrix}
\cos\beta & 0 & \sin\beta\\
0 & 1 & 0\\
-\sin\beta & 0 & \cos\beta
\end{bmatrix},\\
\mathbf R_x(\gamma) &= \begin{bmatrix}
1 & 0 & 0\\
0 & \cos\gamma & -\sin\gamma\\
0 & \sin\gamma & \cos\gamma
\end{bmatrix}.
\end{aligned}\tag{18-2}$$

展开行列式可直接验证 $\det\mathbf R_z(\alpha) = \cos^2\alpha + \sin^2\alpha = 1$（$\mathbf R_y, \mathbf R_x$ 同理）。正交性 $\mathbf R^\top\mathbf R = \mathbf I_3$ 带来两条核心性质：一是严格保范保角，$\|\mathbf R\vec v\|_2^2 = \vec v^\top(\mathbf R^\top\mathbf R)\vec v = \|\vec v\|_2^2$；二是求逆无需消元，直接转置即可 $\mathbf R^{-1} = \mathbf R^\top$。

工程使用中需要留意两条常见误区：

- **三维有限角旋转不可交换**：对 $\vec e_y = [0, 1, 0]^\top$，先绕 $x$ 转 $90^\circ$ 再绕 $z$ 转 $90^\circ$ 得 $\mathbf R_z(90^\circ)\mathbf R_x(90^\circ)\vec e_y = \mathbf R_z(90^\circ)[0, 0, 1]^\top = [0, 0, 1]^\top$；而调换顺序得 $\mathbf R_x(90^\circ)\mathbf R_z(90^\circ)\vec e_y = \mathbf R_x(90^\circ)[-1, 0, 0]^\top = [-1, 0, 0]^\top$，结果截然不同。练习 [E00-02](00_math-foundations.md#e00-02) 系统核算了 $\mathbf R_z\mathbf R_y$ 与 $\mathbf R_y\mathbf R_z$ 的交换子范数。
- **主动旋转与被动坐标变换互为转置逆**：若佩戴者头部相对世界系旋转了 $\mathbf R_{\mathrm{head}}$，则静止在世界系位置 $\vec v_{\mathrm{world}}$ 的声源在头部局部系下的坐标是 $\mathbf R_{\mathrm{head}}^\top\vec v_{\mathrm{world}}$；漏写转置会让声像朝反方向加倍偏转。

**万向节死锁证明**

串联三个欧拉角 $\mathbf R_z(\alpha)\mathbf R_y(\beta)\mathbf R_x(\gamma)$ 为什么会在俯仰角 $\beta = \pm 90^\circ$ 附近发生**万向节死锁（gimbal lock）**？把 $\beta = 90^\circ$（$\cos 90^\circ = 0,\ \sin 90^\circ = 1$）直接代入式(18-2)展开乘积：

$$\begin{aligned}
&\mathbf R_z(\alpha)\mathbf R_y(90^\circ)\mathbf R_x(\gamma)\\
&\quad = \begin{bmatrix}\cos\alpha & -\sin\alpha & 0\\ \sin\alpha & \cos\alpha & 0\\ 0 & 0 & 1\end{bmatrix}\\
&\qquad \times \begin{bmatrix}0 & \sin\gamma & \cos\gamma\\ 0 & \cos\gamma & -\sin\gamma\\ -1 & 0 & 0\end{bmatrix}\\
&\quad = \begin{bmatrix}
0 & -\sin(\alpha-\gamma) & \cos(\alpha-\gamma)\\
0 & \cos(\alpha-\gamma) & \sin(\alpha-\gamma)\\
-1 & 0 & 0
\end{bmatrix}.
\end{aligned}$$

原本独立的偏航 $\alpha$ 与横滚 $\gamma$ 坍缩成了同一个差角 $(\alpha - \gamma)$，两根旋转轴共线重合，丢失了一个旋转自由度。另外，对两个旋转矩阵直接做线性加权 $(1-t)\mathbf R_0 + t\mathbf R_1$ 会破坏正交性，使结果脱离 $\mathrm{SO}(3)$。

<a name="sec-18-1-3"></a>

#### 18.1.3 单位四元数、Rodrigues 与 SLERP 球面插值

在 [第 0 章 §0.2.2](00_math-foundations.md#sec-0-2-2) 我们看到，二维平面乘以单位复数 $e^{\mathrm{j}\phi} = \cos\phi + \mathrm{j}\sin\phi$ 就能实现无死锁旋转。Hamilton 将虚数单位扩展到三个反交换虚部基 $\mathrm{i}, \mathrm{j}, \mathrm{k}$，满足 $\mathrm{i}^2 = \mathrm{j}^2 = \mathrm{k}^2 = \mathrm{i}\mathrm{j}\mathrm{k} = -1$，从而用四个实数构成的**单位四元数**描述绕单位转轴 $\vec k \in \mathbb{R}^3$（$\|\vec k\|_2 = 1$）右手旋转 $\phi$ 角的刚体姿态：

$$\begin{aligned}
\mathbf q &= \begin{bmatrix}q_w\\ \vec q_v\end{bmatrix}
= \begin{bmatrix}\cos(\phi/2)\\ \sin(\phi/2)\,\vec k\end{bmatrix}\in\mathbb{R}^4,\\
\|\mathbf q\|_2^2 &= q_w^2 + \|\vec q_v\|_2^2 = 1.
\end{aligned}$$

记三维向量 $\vec v = [v_x, v_y, v_z]^\top$ 的反对称叉积矩阵为 $[\vec v]_\times$（满足 $[\vec v]_\times\vec u = \vec v\times\vec u$）。为避免与 §18.3.3 的 Kronecker 直积 $\otimes$ 撞符，本书统一用 **$\circ_{\mathrm H}$** 记 **Hamilton 四元数乘积**：

$$\begin{aligned}
[\vec v]_\times &= \begin{bmatrix}0 & -v_z & v_y\\ v_z & 0 & -v_x\\ -v_y & v_x & 0\end{bmatrix},\\
&\mathbf q_2 \circ_{\mathrm H} \mathbf q_1\\
&\quad = \begin{bmatrix}
q_{w,2}q_{w,1} - \vec q_{v,2}^\top\vec q_{v,1}\\
q_{w,2}\vec q_{v,1} + q_{w,1}\vec q_{v,2} + \vec q_{v,2}\times\vec q_{v,1}
\end{bmatrix},\\
\mathbf R(\mathbf q) &= \bigl(q_w^2 - \|\vec q_v\|_2^2\bigr)\mathbf I_3 + 2\vec q_v\vec q_v^\top\\
&\quad + 2q_w[\vec q_v]_\times \in \mathrm{SO}(3),\\
\mathbf R(\mathbf q_2 \circ_{\mathrm H} \mathbf q_1) &= \mathbf R(\mathbf q_2)\mathbf R(\mathbf q_1).
\end{aligned}$$

初学者常好奇 Hamilton 乘积为何同时出现“负点积”和“正叉积”。把 $\mathbf q_2 = q_{w,2} + x_2\mathrm i + y_2\mathrm j + z_2\mathrm k$ 与 $\mathbf q_1 = q_{w,1} + x_1\mathrm i + y_1\mathrm j + z_1\mathrm k$ 按分配律展开即知：实部相乘得 $q_{w,2}q_{w,1}$，同类虚部由 $\mathrm i^2=\mathrm j^2=\mathrm k^2=-1$ 翻负合并为 $-\vec q_{v,2}^\top\vec q_{v,1}$。

标量与虚部交叉相乘得 $q_{w,2}\vec q_{v,1} + q_{w,1}\vec q_{v,2}$；不同虚部按反交换律 $\mathrm{ij}=\mathrm k=-\mathrm{ji}$、$\mathrm{jk}=\mathrm i=-\mathrm{kj}$、$\mathrm{ki}=\mathrm j=-\mathrm{ik}$ 合并，恰好凑出三维叉积 $+\vec q_{v,2}\times\vec q_{v,1}$。

**为什么旋转公式采用半角 $\phi/2$ 与三明治夹乘 $\mathbf q \circ_{\mathrm H} \mathbf v \circ_{\mathrm H} \mathbf q^*$？**

把三维向量 $\vec v$ 嵌入为纯虚四元数 $\mathbf v = [0, \vec v^\top]^\top$，单位四元数的逆恰好是共轭 $\mathbf q^{-1} = \mathbf q^* = [q_w, -\vec q_v^\top]^\top$。若只做单边乘法 $\mathbf q \circ_{\mathrm H} \mathbf v$，结果会产生非零标量部 $-\vec q_v^\top\vec v$ 而跑出三维空间。

改用双边**三明治夹乘** $\mathbf v' = \mathbf q \circ_{\mathrm H} \mathbf v \circ_{\mathrm H} \mathbf q^*$，分两步展开 Hamilton 乘积。先算左乘 $\mathbf p = \mathbf q \circ_{\mathrm H} \mathbf v$：

$$\mathbf p = \mathbf q \circ_{\mathrm H} \mathbf v
= \begin{bmatrix}-\vec q_v^\top\vec v\\ q_w\vec v + \vec q_v\times\vec v\end{bmatrix}.$$

再右乘共轭 $\mathbf q^* = [q_w, -\vec q_v^\top]^\top$，分别核对标量实部清零与虚部合并：

$$\begin{aligned}
v'_w &= (-\vec q_v^\top\vec v)q_w - (q_w\vec v + \vec q_v\times\vec v)^\top(-\vec q_v)\\
&= -q_w(\vec q_v^\top\vec v) + q_w(\vec v^\top\vec q_v) + \underbrace{(\vec q_v\times\vec v)^\top\vec q_v}_{=\,0}
= 0,\\
\vec v' &= (-\vec q_v^\top\vec v)(-\vec q_v) + q_w(q_w\vec v + \vec q_v\times\vec v)\\
&\quad + (q_w\vec v + \vec q_v\times\vec v)\times(-\vec q_v)\\
&= (\vec q_v^\top\vec v)\vec q_v + q_w^2\vec v + 2q_w(\vec q_v\times\vec v) + \vec q_v\times(\vec q_v\times\vec v)\\
&= \bigl(q_w^2 - \|\vec q_v\|_2^2\bigr)\vec v
+ 2(\vec q_v^\top\vec v)\vec q_v
+ 2q_w(\vec q_v\times\vec v)
= \mathbf R(\mathbf q)\vec v.
\end{aligned}$$

实部利用 $\vec q_v\times\vec v$ 垂直于 $\vec q_v$ 从而内积为零；虚部利用反对称性 $-\vec v\times\vec q_v = +\vec q_v\times\vec v$ 及 BAC-CAB 恒等式 $\vec a\times(\vec b\times\vec c)=(\vec a^\top\vec c)\vec b-(\vec a^\top\vec b)\vec c$，代入 $\vec a=\vec b=\vec q_v$、$\vec c=\vec v$ 化简得出。

以绕 $+z$ 转 $90^\circ$ 的 $\mathbf q = [\frac{\sqrt 2}{2}, 0, 0, \frac{\sqrt 2}{2}]^\top$ 作用在 $\vec v = [1, 2, 3]^\top$ 速检：先得 $\mathbf p = [-\frac{3\sqrt 2}{2},\ -\frac{\sqrt 2}{2},\ \frac{3\sqrt 2}{2},\ \frac{3\sqrt 2}{2}]^\top$，右乘 $\mathbf q^*$ 后实部 $v'_w = 0$，虚部 $\vec v' = [-2, 1, 3]^\top$，与 $\mathbf R_z(90^\circ)\vec v$ 一致。

把 $q_w = \cos(\phi/2)$ 与 $\vec q_v = \sin(\phi/2)\vec k$ 代入上式，结合二倍角公式 $\cos^2(\phi/2)-\sin^2(\phi/2) = \cos\phi$、$2\sin^2(\phi/2) = 1 - \cos\phi$ 与 $2\sin(\phi/2)\cos(\phi/2) = \sin\phi$，恰好化为经典的 **Rodrigues 旋转公式**：

$$\vec v' = (\cos\phi)\vec v + (1 - \cos\phi)(\vec k^\top\vec v)\vec k + (\sin\phi)(\vec k\times\vec v).$$

左右各夹乘一次相当于累加了两次半角 $\phi/2 + \phi/2 = \phi$，同时 $(-\mathbf q) \circ_{\mathrm H} \mathbf v \circ_{\mathrm H} (-\mathbf q)^* = (-1)^2\mathbf q \circ_{\mathrm H} \mathbf v \circ_{\mathrm H} \mathbf q^*$ 立即说明了**双重覆盖**：对跖点 $\mathbf q$ 与 $-\mathbf q$ 对应转角 $\phi$ 与 $\phi - 2\pi$，表示同一个三维旋转。

**球面线性插值（SLERP）的两步 Gram–Schmidt 推导**

在惯性测量单元（IMU）姿态追踪（[第 9 章 §9.2.5](09_source-tracking.md#sec-9-2-5)、[§9.4](09_source-tracking.md#sec-9-4)）与头部追踪双耳渲染（[第 14 章 §14.3](14_spatial-wearable-arrays.md#sec-14-3)）中，需要在相邻姿态 $\mathbf q_0, \mathbf q_1$ 之间以恒定角速度沿四维单位球面大圆弧插值（$t \in [0, 1]$）。插值前先检查点积符号：若 $\mathbf q_0^\top\mathbf q_1 < 0$，则令 $\mathbf q_1 \leftarrow -\mathbf q_1$ 使 $\cos\Omega = \mathbf q_0^\top\mathbf q_1 \ge 0$（$\Omega \in (0, \pi/2]$），保证走最短圆弧而非绕远 $360^\circ - \phi$。

在 $\mathbf q_0, \mathbf q_1$ 张成的二维平面内，对 $\mathbf q_1$ 减去沿 $\mathbf q_0$ 的投影并归一化，构造与 $\mathbf q_0$ 垂直的单位基 $\mathbf u_\perp = \frac{\mathbf q_1 - (\cos\Omega)\mathbf q_0}{\sin\Omega}$。从 $\mathbf q_0$ 向 $\mathbf u_\perp$ 匀速旋转角度 $t\Omega$，再利用 [第 0 章 §0.1.1](00_math-foundations.md#sec-0-1-1) 式(0-1)正弦差角公式 $\sin\Omega\cos(t\Omega) - \cos\Omega\sin(t\Omega) = \sin\bigl((1-t)\Omega\bigr)$：

$$\begin{aligned}
&\operatorname{SLERP}(\mathbf q_0, \mathbf q_1; t)\\
&\quad = \cos(t\Omega)\mathbf q_0 + \sin(t\Omega)\frac{\mathbf q_1 - (\cos\Omega)\mathbf q_0}{\sin\Omega}\\
&\quad = \frac{\sin\bigl((1-t)\Omega\bigr)}{\sin\Omega}\,\mathbf q_0
+ \frac{\sin(t\Omega)}{\sin\Omega}\,\mathbf q_1\\
&\qquad (\cos\Omega = \mathbf q_0^\top\mathbf q_1 \ge 0),
\end{aligned}$$

当两姿态极近（$\Omega \to 0$）时退化为归一化线性插值以避免 $0/0$ 数值下溢。

![图119 SO(3) 万向节死锁与单位四元数双覆盖及 SLERP 大圆弧插值](../figures/fig119_so3_quaternion_slerp_gimbal.png)

读图 119 时，可对照左右两幅子图理解欧拉角局限与四元数优势：

- **子图 (a) $\mathrm{SO}(3)$ 刚体旋转与 $\beta = 90^\circ$ 万向节死锁**：俯仰角达到 $90^\circ$ 时，偏航轴与横滚轴重合共线，矩阵退化为仅取决于差角 $(\alpha - \gamma)$，丢失一个自由度。
- **子图 (b) 单位四元数双覆盖与 SLERP 轨迹对比**：对跖点 $\mathbf q$ 与 $-\mathbf q$ 表示同一旋转；SLERP 沿单位球面保持恒速最短大圆弧行进，而普通弦插值会向球内凹陷变慢，漏翻符号则会绕行外侧长弧。

手算核对绕 $+z$ 轴转 $90^\circ$（$\vec k = [0, 0, 1]^\top,\ \phi = 90^\circ$）：对应单位四元数 $\mathbf q_1 = [\frac{\sqrt 2}{2}, 0, 0, \frac{\sqrt 2}{2}]^\top$，代入映射得 $q_w^2 - \|\vec q_v\|_2^2 = 0$、$2\vec q_v\vec q_v^\top = \operatorname{diag}(0, 0, 1)$ 与：

$$2q_w[\vec q_v]_\times = \begin{bmatrix}0 & -1 & 0\\ 1 & 0 & 0\\ 0 & 0 & 0\end{bmatrix},$$

三项相加恰好还原式(18-2)的 $\mathbf R_z(90^\circ)$。

从单位姿态 $\mathbf q_0 = [1, 0, 0, 0]^\top$ 向 $\mathbf q_1$ 插值时，$\cos\Omega = \frac{\sqrt 2}{2}$ 得 $\Omega = 45^\circ$；中点 $t = 0.5$ 的权重为 $\frac{\sin 22.5^\circ}{\sin 45^\circ} \approx 0.5412$。

算得 $\operatorname{SLERP}(\mathbf q_0, \mathbf q_1; 0.5) = [\cos 22.5^\circ, 0, 0, \sin 22.5^\circ]^\top \approx [0.9239, 0, 0, 0.3827]^\top$，精确对应 $\mathbf R_z(45^\circ)$。若错用 $-\mathbf q_1$ 且漏做符号翻转，则 $\Omega = 135^\circ$，中点会绕远路落到 $-135^\circ$。

在[第 9 章 §9.4](09_source-tracking.md#sec-9-4)与[第 14 章 §14.3](14_spatial-wearable-arrays.md#sec-14-3)的头戴 IMU 姿态追踪链路中，四元数按三步落地：

1. 陀螺仪每拍读出角速度 $\vec\omega$ 后，将微步转角 $\Delta\vec\theta = \vec\omega\Delta t$ 构造为增量四元数 $\delta\mathbf q = [\cos(\|\Delta\vec\theta\|_2/2),\ \sin(\|\Delta\vec\theta\|_2/2)\,\Delta\vec\theta/\|\Delta\vec\theta\|_2]^\top$，按 $\mathbf q_{t+1}=\mathbf q_t\circ_{\mathrm H}\delta\mathbf q$ 递推并单位化；
2. 当 IMU 时钟与音频 STFT 帧中心错开时，用 SLERP 在相邻姿态间插值对齐到音频帧时刻；
3. 取被动转置 $\mathbf R(\mathbf q)^\top$ 将世界系声源方向转入头戴阵列局部系，完成稳态声像锁定。

关于 $\mathrm{SO}(3)$ 旋转矩阵非交换性与被动转置逆的完整手算核验，可配合完成练习 [E00-02](00_math-foundations.md#e00-02)。

---

<a name="sec-18-2"></a>

### 18.2 Z 域稳定、Bézout 互质逆与多相滤波器组

<a name="sec-18-2-1"></a>

#### 18.2.1 单边 Z 变换、单位圆极零点与最小相位判定

从未学过 Z 变换的读者，只需把记号 $z^{-1}$ 理解成一个最朴素的动作——**将离散信号向后延迟 $1$ 个采样点**。对因果序列 $h[n]$（$n < 0$ 时取零），其**单边 Z 变换**把每一拍的数值挂在对应幂次 $z^{-n}$ 上，定义为 $H(z) = \sum_{n=0}^{\infty} h[n]\,z^{-n}$。

检查延迟 $1$ 拍的效果：对因果序列 $x[n]$（$x[-1] = 0$），延迟序列 $x[n-1]$ 的 Z 变换作下标代换 $m = n - 1$，恰好抽出公因子 $z^{-1}$：

$$\sum_{n=0}^{\infty} x[n-1]\,z^{-n}
= \sum_{m=0}^{\infty} x[m]\,z^{-(m+1)}
= z^{-1}X(z).$$

于是 $3$ 抽头差分方程 $y[n] = h[0]x[n] + h[1]x[n-1] + h[2]x[n-2]$ 在 Z 域立刻变成简洁的多项式乘法 $Y(z) = \bigl(h[0] + h[1]z^{-1} + h[2]z^{-2}\bigr)X(z)$，一般因果线性卷积 $y = x * h$ 均对应 $Y(z) = H(z)X(z)$。

本书统一用 $\Omega_{\mathrm{d}} = 2\pi f / f_s$（单位 $\mathrm{rad/sample}$）记**离散数字角频率**，以区别于连续角频率 $\omega = 2\pi f$（$\mathrm{rad/s}$）。令复变量沿**单位圆** $z = e^{\mathrm{j}\Omega_{\mathrm{d}}}$（$\lvert z\rvert = 1$）绕行一周，Z 变换就退化为离散时间傅里叶变换（DTFT）$H(e^{\mathrm{j}\Omega_{\mathrm{d}}})$。

在单位圆上，$\Omega_{\mathrm{d}} = 0$（$z = +1$）对应直流 $f = 0$，$\Omega_{\mathrm{d}} = \pi/2$（$z = +\mathrm{j}$）对应 $f_s/4$，$\Omega_{\mathrm{d}} = \pi$（$z = -1$）对应奈奎斯特频率 $f_s/2$。下文 §18.2.2 式(18-3)汇总的离散相延迟 $\tau_p(\Omega_{\mathrm{d}})$ 与群延迟 $\tau_g(\Omega_{\mathrm{d}})$ 单位均为**采样点数（samples）**，乘以 $T_s = 1/f_s$ 即可换算为秒。

**FIR、IIR、单位圆稳定准则与非最小相位对比**

有限长脉冲响应（**FIR**，$L$ 抽头）是关于 $z^{-1}$ 的多项式 $H(z) = \sum_{k=0}^{L-1} h[k]z^{-k}$，只有有限个**零点**（使 $H(z) = 0$ 的根），输出恒为有限项加权和，因此无条件有界输入有界输出（BIBO）稳定。若抽头偶对称 $h[L-1-k] = h[k]$，以 $3$ 抽头 $[a, b, a]$ 验算：

$$\begin{aligned}
H(e^{\mathrm{j}\Omega_{\mathrm{d}}}) &= a + b e^{-\mathrm{j}\Omega_{\mathrm{d}}} + a e^{-\mathrm{j}2\Omega_{\mathrm{d}}}\\
&= e^{-\mathrm{j}\Omega_{\mathrm{d}}}\bigl(b + 2a\cos\Omega_{\mathrm{d}}\bigr).
\end{aligned}$$

括号内为纯实幅值，相位严格为线性 $-\Omega_{\mathrm{d}}$（幅值反号处跳变 $\pi$），给出常数群延迟 $\tau_g = 1 = (3-1)/2$ 采样点；一般 $L$ 抽头偶对称 FIR 同理满足 $\tau_g = (L-1)/2$。

无限长脉冲响应（**IIR**）是有理函数 $H(z) = B(z)/A(z)$，分母的根 $p_k$ 称为**极点**。记**单位阶跃序列** $u[n]$ 在 $n \ge 0$ 时为 $1$、$n < 0$ 时为 $0$。对因果单极点滤波器 $H(z) = \frac{1}{1 - p z^{-1}}$，按等比级数展开得 $H(z) = \sum_{n=0}^{\infty} p^n z^{-n}$，脉冲响应为 $h[n] = p^n u[n]$。检查绝对可和 BIBO 稳定条件：

$$\sum_{n=0}^{\infty}\lvert h[n]\rvert = \sum_{n=0}^{\infty}\lvert p\rvert^n
= \frac{1}{1 - \lvert p\rvert} < \infty
\quad\Longleftrightarrow\quad \lvert p\rvert < 1.$$

由此看清因果 IIR 稳定的几何判据：**全部极点必须严格落在单位圆内（$\lvert p_k\rvert < 1$）**。对比两个 $2$ 抽头 FIR 通道求单通道逆 $1/H(z)$ 的命运：

- **最小相位通道 $H_{\min}(z) = 1 - 0.5 z^{-1}$**：零点 $z_0 = 0.5$ 在单位圆内，逆滤波器 $\frac{1}{1 - 0.5z^{-1}}$ 的脉冲响应为 $0.5^n u[n] = [1, 0.5, 0.25, \ldots]$，迅速衰减且完全稳定。
- **非最小相位通道 $H_{\mathrm{nmp}}(z) = 1 - 2 z^{-1}$**：零点 $z_0 = 2$ 在单位圆外，直接求因果逆 $\frac{1}{1 - 2z^{-1}}$ 变成圆外不稳定极点，脉冲响应 $2^n u[n] = [1, 2, 4, 8, \ldots]$ 指数发散爆炸。

真实房间冲激响应几乎总是含有大量圆外非最小相位零点，因此无法靠单支麦克风的因果逆滤波彻底去混响。

<a name="sec-18-2-2"></a>

#### 18.2.2 多通道 Bézout 互素恒等式

回忆初等数论的整数互质定理：整数 $3$ 与 $5$ 没有公因子，就能找到整数 $2$ 和 $-1$ 使 $2\times 3 + (-1)\times 5 = 1$；而 $4$ 与 $6$ 有公因子 $2$，无论怎么线性组合都只能得到偶数，绝凑不出 $1$。多项式的 **Bézout 恒等式**给出同样的结论。令 $q=z^{-1}$ 表示一个采样点的延迟，把每条有限长房间响应和因果 FIR 逆滤波器都写成 $q$ 的多项式。$M$ 路房间多项式没有被所有通道共享的复根时（包括 $q=0$），它们整体互素，存在有限长的逆滤波器，使卷积和等于无延迟的单位脉冲。式(18-3)用 $z$ 记号写出这一关系：

$$\begin{aligned}
H(z) &= \sum_{n=0}^{\infty} h[n]\,z^{-n},\\
\tau_p(\Omega_{\mathrm{d}}) &= -\frac{\phi(\Omega_{\mathrm{d}})}{\Omega_{\mathrm{d}}},\\
\tau_g(\Omega_{\mathrm{d}}) &= -\frac{\mathrm{d}\phi(\Omega_{\mathrm{d}})}{\mathrm{d}\Omega_{\mathrm{d}}},\\
\sum_{m=1}^{M} H_m(z)\,G_m(z) &= 1.
\end{aligned}\tag{18-3}$$

如果某个 $q_0$ 是所有通道的零点，代入后卷积和的多项式值恒为 $0$，就无法得到右端恒等于 $1$ 的目标。若 $H_1(z)=z^{-1}$、$H_2(z)=z^{-2}$，两路在有限的复 $z$ 平面上没有公共零点，却在 $q=0$ 共享零点。任何因果 FIR 组合的输出都至少晚一个采样点。把目标改成 $q$ 就可以保留这个延迟，例如取 $G_1=1$、$G_2=0$。

一般地，卷积和能精确产生 $q^D$ 的条件是各路最大公因式整除 $q^D$。若最大公因式为 $q^d$，最短目标延迟就是 $D=d$。若各路还共享某个非零根，则 $q_0^D\ne 0$，增加纯延迟也无法得到精确逆。参见 [Miyoshi 与 Kaneda 的 MINT 原论文](https://www.kanedayyy.jp/asp/pub/sig_ac/MINT1988paper.pdf)。

下面手算三组双麦 $2$ 抽头 FIR 对照（单通道皆因圆外零点不可逆），体悟互素解救与近共零点病态边界：

- **对称互素**：$H_1(z) = 1 - 2z^{-1}$（零点 $+2$）与 $H_2(z) = 1 + 2z^{-1}$（零点 $-2$），取常数 $G_1 = 0.5, G_2 = 0.5$，相加化简为 $0.5(1-2z^{-1}) + 0.5(1+2z^{-1}) = 1$。
- **非对称互素**：$H_1(z) = 1 - 2z^{-1}$ 与 $H_2(z) = 1 - 3z^{-1}$（零点 $+2, +3$）。设 $g_1(1-2z^{-1}) + g_2(1-3z^{-1}) = 1$，对比常数项与 $z^{-1}$ 系数解得 $g_1 + g_2 = 1$、$2g_1 + 3g_2 = 0$，即 $G_1 = 3,\ G_2 = -2$。
- **接近公共零点时的噪声放大**。若将 $H_2$ 改为 $1 - 2.01z^{-1}$，两零点 $+2$ 与 $+2.01$ 接近，同法解出 $G_1 = 201,\ G_2 = -200$。两路底噪独立且等功率时，输出噪声功率相对单路增加 $10\log_{10}(201^2+200^2)\approx49.05\ \mathrm{dB}$。[第 7 章 §7.6](07_wpe-dereverberation.md#sec-7-6) 用正则化限制这类噪声放大。

在时域视角下，固定逆滤波器长度后，各通道卷积块构成 **Sylvester 块矩阵**。式(18-3)可解的充要条件是目标单位脉冲在其列空间中；若要求每个目标向量都可达，才需要满行秩。例如两通道抽头为 $(1,1,1)$ 与 $(1,-1,-1)$ 时，各乘 $1/2$ 相加便得到 $(1,0,0)$，但这两列张成的空间只有两维（矩阵秩见 [第 0 章 §0.2.5](00_math-foundations.md#sec-0-2-5)，$M = 2$ 与 $M \ge 3$ 边界见[第 7 章 §7.6](07_wpe-dereverberation.md#sec-7-6)）。

在均匀线阵 Root-MUSIC 中，真实远场平面波对应噪声子空间多项式恰好落在**单位圆**上的根 $z_k = e^{+\mathrm{j}\kappa d\sin\theta_k}$（$\lvert z_k\rvert = 1$，见[第 4 章 §4.6](04_doa-estimation.md#sec-4-6)），免去了离散网格搜索。

<a name="sec-18-2-3"></a>

#### 18.2.3 分数时延理想 sinc 核与两点线性插值滚降

波束对齐或采样率偏差补偿（SRO，[第 10 章 §10.2](10_engineering-practice.md#sec-10-2)、[第 13 章](13_distributed-enhancement.md)）常需将信号延迟非整数个采样点 $\tau = n_0 + \alpha$（$\alpha \in (0, 1)$）。对理想延迟频响 $e^{-\mathrm{j}\Omega_{\mathrm{d}}\tau}$ 在 $[-\pi, \pi]$ 上求逆 DTFT，直接积分即可得出无限长非因果 **Shannon–Whittaker $\operatorname{sinc}$ 核**：

$$\begin{aligned}
h_{\mathrm{ideal}}[n]
&= \frac{1}{2\pi}\int_{-\pi}^{\pi} e^{\mathrm{j}\Omega_{\mathrm{d}}(n-\tau)}\,\mathrm{d}\Omega_{\mathrm{d}}\\
&= \frac{1}{2\pi}\left[\frac{e^{\mathrm{j}\Omega_{\mathrm{d}}(n - \tau)}}{\mathrm{j}(n - \tau)}\right]_{-\pi}^{\pi}\\
&= \frac{\sin\bigl(\pi(n - \tau)\bigr)}{\pi(n - \tau)}
= \operatorname{sinc}(n - \tau).
\end{aligned}$$

编程核对口径：信号处理教材与 `numpy.sinc(u)` 统一采用带 $\pi$ 的归一化定义 $\operatorname{sinc}(u) \triangleq \frac{\sin(\pi u)}{\pi u}$（零点落在非零整数 $u = \pm 1, \pm 2, \ldots$），不要与纯数学无 $\pi$ 定义 $\frac{\sin u}{u}$ 混淆。

若为省算力改用最简单的**两点线性插值** $y[n] = (1-\alpha)x[n] + \alpha x[n-1]$，其频响为 $H_{\mathrm{lin}}(e^{\mathrm{j}\Omega_{\mathrm{d}}}) = (1-\alpha) + \alpha e^{-\mathrm{j}\Omega_{\mathrm{d}}}$。先乘共轭 $H_{\mathrm{lin}}H_{\mathrm{lin}}^*$ 展开模平方，再代入 [第 0 章 §0.2.2](00_math-foundations.md#sec-0-2-2) 式(0-8)余弦式与 [§0.1.1](00_math-foundations.md#sec-0-1-1) 式(0-1)半角公式 $1 - \cos\Omega_{\mathrm{d}} = 2\sin^2(\Omega_{\mathrm{d}}/2)$：

$$\begin{aligned}
\bigl\lvert H_{\mathrm{lin}}(e^{\mathrm{j}\Omega_{\mathrm{d}}})\bigr\rvert^2
&= \bigl((1-\alpha) + \alpha e^{-\mathrm{j}\Omega_{\mathrm{d}}}\bigr)\\
&\quad \times \bigl((1-\alpha) + \alpha e^{+\mathrm{j}\Omega_{\mathrm{d}}}\bigr)\\
&= (1 - \alpha)^2 + \alpha^2 + 2\alpha(1 - \alpha)\cos\Omega_{\mathrm{d}}\\
&= \bigl((1-\alpha) + \alpha\bigr)^2 - 2\alpha(1-\alpha)(1 - \cos\Omega_{\mathrm{d}})\\
&= 1 - 4\alpha(1 - \alpha)\sin^2\!\left(\frac{\Omega_{\mathrm{d}}}{2}\right).
\end{aligned}$$

开方后与理想 $\operatorname{sinc}$ 核并列如下：

$$\begin{aligned}
h_{\mathrm{ideal}}[n] &= \frac{\sin\bigl(\pi(n - \tau)\bigr)}{\pi(n - \tau)} = \operatorname{sinc}(n - \tau),\\
\bigl\lvert H_{\mathrm{lin}}(e^{\mathrm{j}\Omega_{\mathrm{d}}})\bigr\rvert
&= \bigl\lvert (1 - \alpha) + \alpha e^{-\mathrm{j}\Omega_{\mathrm{d}}}\bigr\rvert\\
&= \sqrt{1 - 4\alpha(1 - \alpha)\sin^2\!\left(\frac{\Omega_{\mathrm{d}}}{2}\right)}.
\end{aligned}\tag{18-4}$$

检查最坏点 $\alpha = 0.5$（半采样点延迟），式(18-4)化为：

$$\begin{aligned}
\bigl\lvert H_{\mathrm{lin}}(e^{\mathrm{j}\Omega_{\mathrm{d}}})\bigr\rvert
&= \sqrt{1 - \sin^2\!\left(\frac{\Omega_{\mathrm{d}}}{2}\right)}\\
&= \left\lvert\cos\!\left(\frac{\Omega_{\mathrm{d}}}{2}\right)\right\rvert.
\end{aligned}$$

它在低频接近 $1$，在 $f_s/4$（$\Omega_{\mathrm{d}} = \pi/2$）处已跌至 $-3\ \mathrm{dB}$，到奈奎斯特频率 $\Omega_{\mathrm{d}} = \pi$ 时直接归零；这一解析滚降曲线与 PCM16 量化实测的完整对比见[附录 B §17.6.8](17_appendix-guide.md#sec-17-6-8) 的 [E17-02](17_appendix-guide.md#e17-02) 与图 36。

要在宽带音频上实现高保真分数时延，实际工程把无限长的理想核截断为奇数长 $L = 2P + 1$ 抽头的因果 FIR 滤波器，主动引入 $P$ 个采样点的固定整数群延迟使总延迟 $D = P + \alpha$ 居中，并乘上平滑窗函数 $w[n]$（如 Hann、Hamming 或 Kaiser 窗）压低截断旁瓣：

$$h_{\mathrm{win}}[n] = w[n]\,\operatorname{sinc}(n - P - \alpha),\qquad n = 0, 1, \ldots, 2P,$$

必要时再除以 $\sum_{n=0}^{2P} h_{\mathrm{win}}[n]$ 保证直流增益严格为 $1$。若系统需要逐帧平滑改变小数延迟 $\alpha$（如实时 SRO 补偿），则可改用只需按多项式系数在线组合的高阶 Lagrange 或 Farrow 滤波器。

<a name="sec-18-2-4"></a>

#### 18.2.4 多速率多相分解与 Noble 恒等式

在子带回声消除（[第 6 章 §6.6.1](06_aec.md#sec-6-6-1)）与 PDM 麦克风多级抽取（[第 10 章 §10.2](10_engineering-practice.md#sec-10-2)）中，滤波器常紧邻整数倍抽取器 $(\downarrow D)$（保留 $y[k] = w[kD]$）或插值器 $(\uparrow U)$（每两点间插入 $U-1$ 个零）。先核对插值器的 Z 变换：由于非零值只出现在 $n = kU$ 处，$X_\uparrow(z) = \sum_{n=0}^{\infty} x_\uparrow[n]z^{-n} = \sum_{k=0}^{\infty} x[k]z^{-kU} = X(z^U)$。

若先在高采样率上算完 $L$ 抽头卷积、再每 $D$ 点扔掉 $D-1$ 点，会浪费 $(D-1)/D$ 的算力。先在 $4$ 抽头 FIR、$D = 2$ 上看懂偶奇拆分：

$$\begin{aligned}
H(z) &= h[0] + h[1]z^{-1} + h[2]z^{-2} + h[3]z^{-3}\\
&= \underbrace{\bigl(h[0] + h[2]z^{-2}\bigr)}_{E_0(z^2)}\\
&\quad + z^{-1}\underbrace{\bigl(h[1] + h[3]z^{-2}\bigr)}_{E_1(z^2)},
\end{aligned}$$

其中偶抽头子滤波器 $E_0(z) = h[0] + h[2]z^{-1}$，奇抽头子滤波器 $E_1(z) = h[1] + h[3]z^{-1}$。推广到任意 $D$，按带余除法把下标拆成 $m = nD + p$（$n \ge 0,\ p \in \{0, \ldots, D-1\}$），即可写出 **$D$ 支路 Type-1 多相分解**与两条 **Noble 恒等式**：

$$\begin{aligned}
H(z) &= \sum_{p=0}^{D-1} z^{-p}\,E_p(z^D),\\
E_p(z) &\triangleq \sum_{n=0}^{\infty} h[nD + p]\,z^{-n},\\
E(z^D) &\longrightarrow (\downarrow D) \;\equiv\; (\downarrow D) \longrightarrow E(z)\quad\text{(抽取),}\\
(\uparrow U) &\longrightarrow E(z^U) \;\equiv\; E(z) \longrightarrow (\uparrow U)\quad\text{(插值).}
\end{aligned}$$

分别核对两条 Noble 恒等式：

- **抽取恒等式**：在左路中，$E(z^D)$ 只在整数倍延迟 $nD$ 上有非零抽头 $e[n]$，经抽取器取 $kD$ 时刻的输出为 $w[kD] = \sum_n e[n]x[kD - nD] = \sum_n e[n]x[(k-n)D]$，与先抽取 $x_\downarrow[k] = x[kD]$ 再用 $e[n]$ 卷积完全相同。
- **插值恒等式**：在左路中，输入先插零得 $X_\uparrow(z) = X(z^U)$ 再乘 $E(z^U)$，输出为 $E(z^U)X(z^U) = [E(z)X(z)]_{z\leftarrow z^U}$，恰好等于先在低速率做滤波 $E(z)X(z)$ 再插零上采样。

以 $L = 64$ 抽头抗混叠 FIR 后接 $D = 4$ 倍抽取（$f_s = 64\ \mathrm{kHz} \to 16\ \mathrm{kHz}$）为例：直接高率滤波需 $64 f_s = 4.096\ \mathrm{MMAC/s}$；拆成 $4$ 条各 $16$ 抽头的低率支路后，总算力降为 $4\times 16\times (f_s/4) = 1.024\ \mathrm{MMAC/s}$，无损节省 $4$ 倍算力。需要注意边界条件：Noble 恒等式要求滤波器仅含 $z^D$（或 $z^U$）幂次，且多相重构不改变总传递函数 $H(z)$——若原滤波器在 $\Omega_{\mathrm{d}} > \pi/D$ 阻带抑制不足，抽取后依然会混叠。

![图117 Z 平面极零点几何与多相分解 Noble 恒等式](../figures/fig117_zplane_polyphase_geometry.png)

读图 117 时，可把两幅子图分别对应到极零点稳定与多速率省算力两条主线：

- **子图 (a) Z 平面单位圆与极零点分布**：稳定的因果 IIR 滤波器极点位于单位圆内 ($\lvert p\rvert<1$)。房间非最小相位通道可在单位圆外有零点。通道互质且逆滤波器长度满足要求时，可用 MINT 构造多通道逆滤波器。理想模型下的 Root-MUSIC 信号根在单位圆上，有限样本下估计的根可以偏离单位圆。
- **子图 (b) $D=2$ 偶奇多相分解与 Noble 恒等式**：偶支路抽取后保留 $x[2k]$。奇支路先在原采样率下延迟一点，再抽取出 $x[2k-1]$。两个子滤波器分别以一半采样率处理这两组数据。保留奇支路的相位偏移，才能取到原卷积所需的奇数下标。

---

<a name="sec-18-3"></a>

### 18.3 高阶矩阵工具：低秩截断、分块舒尔补与张量积

<a name="sec-18-3-1"></a>

#### 18.3.1 最佳低秩逼近（Eckart–Young–Mirsky）、TLS 与子空间微扰界

**最佳秩 $K$ 逼近（Eckart–Young–Mirsky 定理）**

对奇异值分解 $\mathbf G = \sum_{i=1}^r \sigma_i\vec u_i\vec v_i^H$（见[第 0 章 §0.3.3](00_math-foundations.md#sec-0-3-3)与[急救卡 M-03](../deep-dives/math-toolbox.md#card-m03)）与目标秩 $1 \le K < r$，截取前 $K$ 项得到 $\mathbf G_K = \sum_{i=1}^K \sigma_i\vec u_i\vec v_i^H$。在所有满足 $\operatorname{rank}(\mathbf B) \le K$ 的矩阵 $\mathbf B \in \mathbb{C}^{M\times N}$ 中，$\mathbf G_K$ 同时使 Frobenius 范数与谱二范数逼近误差达到全局最小：

$$\begin{aligned}
\min_{\operatorname{rank}(\mathbf B)\le K}\|\mathbf G - \mathbf B\|_F^2
&= \|\mathbf G - \mathbf G_K\|_F^2\\
&= \sum_{i=K+1}^r \sigma_i^2,\\
\min_{\operatorname{rank}(\mathbf B)\le K}\|\mathbf G - \mathbf B\|_2
&= \|\mathbf G - \mathbf G_K\|_2 = \sigma_{K+1}.
\end{aligned}$$

验证这两条下界只需一条统一的**奇异值 Weyl 交错不等式**：对任意同维矩阵 $\mathbf X, \mathbf Y \in \mathbb{C}^{M\times N}$ 与满足 $i + j - 1 \le \min(M, N)$ 的下标，恒有 $\sigma_{i+j-1}(\mathbf X + \mathbf Y) \le \sigma_i(\mathbf X) + \sigma_j(\mathbf Y)$。

其几何依据是直接的维数计数：在 $\mathbb{C}^N$ 中寻找单位向量 $\vec z$，使其同时与 $\mathbf X$ 的前 $i-1$ 个右奇异向量正交、与 $\mathbf Y$ 的前 $j-1$ 个右奇异向量正交，且落在 $\mathbf X+\mathbf Y$ 的前 $i+j-1$ 个右奇异子空间内（等价于与剩余 $N-(i+j-1)$ 个右奇异向量正交）。

三组齐次线性约束合计 $(i-1)+(j-1)+[N-(i+j-1)]=N-1<N$，解空间至少一维，必存在非零单位交向量 $\vec z$；再由三角不等式推得 $\sigma_{i+j-1}(\mathbf X+\mathbf Y)\le\|(\mathbf X+\mathbf Y)\vec z\|_2\le\sigma_i(\mathbf X)+\sigma_j(\mathbf Y)$。

将矩阵拆成 $\mathbf G = (\mathbf G - \mathbf B) + \mathbf B$，由于 $\operatorname{rank}(\mathbf B) \le K$，其第 $K+1$ 个奇异值必为零（$\sigma_{K+1}(\mathbf B) = 0$）。分两步套用上述 Weyl 交错界：

- **第一步（谱范数下界）**：取 $i = 1, j = K + 1$，立刻得到：

  $$\begin{aligned}
  \sigma_{K+1}(\mathbf G)
  &= \sigma_{1+(K+1)-1}\bigl((\mathbf G - \mathbf B) + \mathbf B\bigr)\\
  &\le \sigma_1(\mathbf G - \mathbf B) + \underbrace{\sigma_{K+1}(\mathbf B)}_{=\,0}
  = \|\mathbf G - \mathbf B\|_2.
  \end{aligned}$$

- **第二步（Frobenius 范数下界）**：对每个 $i = 1, \ldots, r - K$ 取下标对 $(i, K+1)$，逐项放缩后再平方求和：

  $$\begin{aligned}
  \sigma_{K+i}(\mathbf G)
  &\le \sigma_i(\mathbf G - \mathbf B) + \underbrace{\sigma_{K+1}(\mathbf B)}_{=\,0}
  = \sigma_i(\mathbf G - \mathbf B),\\
  \|\mathbf G - \mathbf B\|_F^2
  &= \sum_{i=1}^{\min(M,N)} \sigma_i^2(\mathbf G - \mathbf B)\\
  &\ge \sum_{i=1}^{r-K}\sigma_i^2(\mathbf G - \mathbf B)
  \ge \sum_{i=1}^{r-K}\sigma_{K+i}^2(\mathbf G)
  = \sum_{j=K+1}^r \sigma_j^2(\mathbf G).
  \end{aligned}$$

令 $\mathbf B = \mathbf G_K$ 时，残差 $\mathbf G - \mathbf G_K = \sum_{j=K+1}^r \sigma_j\vec u_j\vec v_j^H$ 的非零奇异值恰好逐项等于 $\sigma_{K+1}, \ldots, \sigma_r$，两条下界同时取等。当 $\sigma_K > \sigma_{K+1}$ 时，Frobenius 范数下的最佳秩 $K$ 逼近唯一。

以 $3\times 3$ 对角阵 $\mathbf G = \operatorname{diag}(3, 2, 1)$ 做秩一截断（$K = 1$）为例：任意秩一矩阵 $\mathbf B$ 必满足 $\sigma_1(\mathbf G - \mathbf B) \ge 2$ 且 $\sigma_2(\mathbf G - \mathbf B) \ge 1$，故 $\|\mathbf G - \mathbf B\|_2 \ge 2$ 且 $\|\mathbf G - \mathbf B\|_F^2 \ge 2^2 + 1^2 = 5$，截断解 $\mathbf G_1 = \operatorname{diag}(3, 0, 0)$ 恰好达到这两个极值。

谱范数允许并列最优。例如 $\mathbf G=\operatorname{diag}(3,1)$ 时，取 $\mathbf B=\operatorname{diag}(b,0)$，谱误差为 $\max(|3-b|,1)$，故 $2\le b\le4$ 都达到最小误差 $1$。截断 SVD 仍给出一个最优解，支撑[第 4 章 §4.6](04_doa-estimation.md#sec-4-6)的 TLS-ESPRIT 与低秩子空间降噪。

**总体最小二乘（TLS）与 Weyl / Davis–Kahan 子空间微扰界**

普通最小二乘（OLS）假定设计矩阵 $\mathbf A \in \mathbb{C}^{m\times n}$（$m > n$）完全无噪、误差只落在右端 $\vec b$。但在 TLS-ESPRIT（[第 4 章 §4.6](04_doa-estimation.md#sec-4-6)）中，两个子阵的特征基同时含有有限快拍误差，只对 $\vec b$ 投影会产生系统性衰减偏差。**总体最小二乘（Total Least Squares，TLS）**允许同时给 $\mathbf A$ 与 $\vec b$ 施加最小联合 Frobenius 微扰以使方程相容：

$$\begin{aligned}
&\min_{\Delta\mathbf A,\,\Delta\vec b,\,\vec x}
\bigl(\|\Delta\mathbf A\|_F^2 + \|\Delta\vec b\|_2^2\bigr)\\
&\qquad \text{s.t.}\quad
(\mathbf A + \Delta\mathbf A)\vec x = \vec b + \Delta\vec b.
\end{aligned}$$

令增广矩阵 $\mathbf C \triangleq [\mathbf A, \vec b] \in \mathbb{C}^{m\times(n+1)}$、扰动 $\Delta\mathbf C \triangleq [\Delta\mathbf A, \Delta\vec b]$ 与逼近阵 $\hat{\mathbf C} \triangleq \mathbf C + \Delta\mathbf C$。目标函数恰好是 $\|\Delta\mathbf C\|_F^2 = \|\mathbf C - \hat{\mathbf C}\|_F^2$，约束则改写为增广齐次方程：

$$\hat{\mathbf C}\begin{bmatrix}\vec x\\ -1\end{bmatrix}
= [\mathbf A + \Delta\mathbf A,\ \vec b + \Delta\vec b]\begin{bmatrix}\vec x\\ -1\end{bmatrix} = \vec 0,$$

说明 $\hat{\mathbf C}$ 含有非零零空间向量，故 $\operatorname{rank}(\hat{\mathbf C}) \le n$。对 $\mathbf C$ 做 SVD 得 $\mathbf C = \sum_{i=1}^{n+1}\sigma_i\vec u_i\vec v_i^H$，其右奇异向量两两正交（$i \le n$ 时 $\vec v_i^H\vec v_{n+1} = 0$），将末列分块为 $\vec v_{n+1} = [\vec v_{1:n,\,n+1}^\top,\ v_{n+1,n+1}]^\top$。

按 Eckart–Young–Mirsky 定理，最佳秩 $n$ 逼近为 $\hat{\mathbf C} = \mathbf C_n = \sum_{i=1}^n \sigma_i\vec u_i\vec v_i^H$，对应最小联合微扰 $\Delta\mathbf C = -\sigma_{n+1}\vec u_{n+1}\vec v_{n+1}^H$（平方代价恰为 $\sigma_{n+1}^2$）。用 $\vec v_{n+1}$ 右乘 $\hat{\mathbf C}$，正交性使每一项精确归零：

$$\begin{aligned}
\hat{\mathbf C}\vec v_{n+1}
&= \left(\sum_{i=1}^n \sigma_i\vec u_i\vec v_i^H\right)\vec v_{n+1}
= \sum_{i=1}^n \sigma_i\vec u_i\underbrace{\bigl(\vec v_i^H\vec v_{n+1}\bigr)}_{=\,0}
= \vec 0.
\end{aligned}$$

在非退化分离条件 $\sigma_n(\mathbf A) > \sigma_{n+1}(\mathbf C)$ 下，必有 $v_{n+1,n+1} \neq 0$——否则 $\vec v_{1:n,\,n+1}$ 为单位向量且满足 $\|\mathbf A\vec v_{1:n,\,n+1}\|_2 = \|\mathbf C\vec v_{n+1}\|_2 = \sigma_{n+1}(\mathbf C) < \sigma_n(\mathbf A)$，与 $\sigma_n(\mathbf A)$ 是最小奇异值矛盾。将上式两边同除以 $-v_{n+1,n+1}$，使末分量归一为 $-1$，从而解出唯一 TLS 解：

$$\begin{aligned}
\hat{\mathbf C}\begin{bmatrix}-\dfrac{1}{v_{n+1,n+1}}\,\vec v_{1:n,\,n+1}\\ -1\end{bmatrix} &= \vec 0,\\
\hat{\vec x}_{\mathrm{TLS}} &= -\frac{1}{v_{n+1,n+1}}\,\vec v_{1:n,\,n+1}.
\end{aligned}$$

看一组小型手算对照：真值 $x_{\mathrm{true}} = 2$ 的无噪关系 $\mathbf A_0 = [1, 2, 2]^\top$、$\vec b_0 = [2, 4, 4]^\top$ 叠加对称扰动得 $\mathbf A = [1.4, 1.6, 2.2]^\top$、$\vec b = [1.8, 4.2, 3.9]^\top$，此时 OLS 偏低估计为 $\hat x_{\mathrm{OLS}} \approx 1.9038$。

对 $[\mathbf A, \vec b]$ 做 SVD 得 $\sigma_1(\mathbf A) \approx 3.0594 > \sigma_2([\mathbf A, \vec b]) \approx 0.6708$，最小扰动 $\|\Delta\mathbf C\|_F^2 = \sigma_2^2 = 0.4500$；末右奇异向量 $\vec v_2 = [0.8944, -0.4472]^\top$ 满足 $\hat{\mathbf C}\vec v_2 = \vec 0$，得 $\hat x_{\mathrm{TLS}} = 2.0000$。实务中须同时核对奇异值间隔与 $\lvert v_{n+1,n+1}\rvert$，分母过小会放大归一误差。

把单列右端推广到多列方程 $\mathbf A\mathbf X \approx \mathbf B$（$\mathbf A, \mathbf B \in \mathbb{C}^{m\times K}$）时，对增广矩阵 $[\mathbf A, \mathbf B] \in \mathbb{C}^{m\times 2K}$ 做 SVD，将 $2K\times 2K$ 右奇异矩阵按 $K\times K$ 均分为四块。

末 $K$ 列构成最佳秩 $K$ 逼近的近似零空间 $[\mathbf V_{12}^\top, \mathbf V_{22}^\top]^\top$，在 $\mathbf V_{22}$ 可逆时直接解出 $\hat{\mathbf X}_{\mathrm{TLS}} = -\mathbf V_{12}\mathbf V_{22}^{-1}$——这正是[第 4 章 §4.6](04_doa-estimation.md#sec-4-6) TLS-ESPRIT 求解旋转算子 $\hat{\boldsymbol\Psi}_{\mathrm{TLS}}$ 的代数来源。

有限快拍样本协方差 $\hat{\mathbf R} = \mathbf R + \mathbf E$（$\mathbf R, \mathbf E$ 为 $M\times M$ 厄米矩阵，特征值降序排列）对特征值与信号子空间的影响，由两条经典微扰定理定界：

$$\begin{aligned}
\bigl\lvert\lambda_i(\hat{\mathbf R}) - \lambda_i(\mathbf R)\bigr\rvert &\le \|\mathbf E\|_2\quad(i = 1, \ldots, M),\\
\bigl\|\sin\Theta(\hat{\mathbf U}_s, \mathbf U_s)\bigr\|_2 &\le \frac{\|\mathbf E\|_2}{\Delta_{\mathrm{gap}}},\\
\Delta_{\mathrm{gap}} &= \lambda_K(\mathbf R) - \lambda_{K+1}(\hat{\mathbf R}) > 0,
\end{aligned}$$

其中 $\mathbf U_s, \hat{\mathbf U}_s \in \mathbb{C}^{M\times K}$ 是信号子空间的标准正交基，$\|\sin\Theta(\hat{\mathbf U}_s, \mathbf U_s)\|_2 = \|\hat{\mathbf U}_s\hat{\mathbf U}_s^H - \mathbf U_s\mathbf U_s^H\|_2$ 度量两子空间最大主夹角的正弦。**Weyl 不等式**限制了单特征值的最大偏移，**Davis–Kahan 定理**则将子空间偏转上界与“扰动强度除以特征间隙 $\Delta_{\mathrm{gap}}$”挂钩（参见 [Yu、Wang 与 Samworth 2015](https://personal.lse.ac.uk/wangt60/publication/DKvariant.pdf)）。

在 $2\times 2$ 算例上对比间隙大小的影响：取 $\mathbf R = \operatorname{diag}(5, 1)$ 叠加非对角实扰动 $E_{12} = E_{21} = 0.5$（$\|\mathbf E\|_2 = 0.5$），得 $\hat\lambda = [5.0616, 0.9384]$、$\Delta_{\mathrm{gap}} = 4.0616$，实际偏转 $\sin\Theta = 0.1222 \le 0.5/4.0616 = 0.1231$。

若将真协方差换成窄间隙 $\mathbf R = \operatorname{diag}(1.2, 1.0)$ 并保持同一扰动，$\Delta_{\mathrm{gap}}$ 缩至 $0.6099$，实际 $\sin\Theta$ 骤增至 $0.6340$（偏角 $39.3^\circ$）。需要注意，该上界变宽仅说明存在大偏转风险，并不意味子空间必然互换——例如 $\mathbf R = \operatorname{diag}(3, 1)$ 叠加 $\mathbf E = \mathbf I_2$ 时 $\|\mathbf E\|_2 = \Delta_{\mathrm{gap}} = 1$，但特征向量完全不变。

<a name="sec-18-3-2"></a>

#### 18.3.2 分块矩阵 LDU 分解、舒尔补求逆与 Sylvester 恒等式

理解舒尔补最直接的入口是初中二元一次方程组的代入消元。给定两个未知数 $x_1, x_2$ 满足 $a_{11}x_1 + a_{12}x_2 = b_1$ 与 $a_{21}x_1 + a_{22}x_2 = b_2$（$a_{11} \neq 0$），先由第一式解出 $x_1 = a_{11}^{-1}(b_1 - a_{12}x_2)$ 并代入第二式，整理得：

$$\underbrace{\bigl(a_{22} - a_{21}a_{11}^{-1}a_{12}\bigr)}_{s_2}\,x_2 = b_2 - a_{21}a_{11}^{-1}b_1.$$

系数 $s_2$ 就是消去 $x_1$ 后留给 $x_2$ 的“等效系数”。例如对 $2x_1 + x_2 = 5$ 与 $4x_1 + 5x_2 = 13$，第二式减去第一式的 $4/2 = 2$ 倍，得 $s_2 = 5 - 4\cdot\frac{1}{2}\cdot 1 = 3$，立刻解出 $3x_2 = 3 \Rightarrow x_2 = 1, x_1 = 2$，且行列式恰好满足 $a_{11}s_2 = 2\times 3 = 6$。

把四个标量升级为矩阵子块 $(\mathbf A_{11}, \mathbf A_{12}, \mathbf A_{21}, \mathbf A_{22})$（$\mathbf A_{11}$ 可逆），注意乘法不可交换。左乘消元阵 $\mathbf L_{\mathrm B}^{-1}$（第二块行减 $\mathbf A_{21}\mathbf A_{11}^{-1}$ 乘第一块行），左下块清零，右下角即为 **Schur 补** $\mathbf S_2 \triangleq \mathbf A_{22} - \mathbf A_{21}\mathbf A_{11}^{-1}\mathbf A_{12}$：

$$\begin{bmatrix}\mathbf I & \mathbf 0\\ -\mathbf A_{21}\mathbf A_{11}^{-1} & \mathbf I\end{bmatrix}
\begin{bmatrix}\mathbf A_{11} & \mathbf A_{12}\\ \mathbf A_{21} & \mathbf A_{22}\end{bmatrix}
= \begin{bmatrix}\mathbf A_{11} & \mathbf A_{12}\\ \mathbf 0 & \mathbf S_2\end{bmatrix}.$$

继续右乘上三角分块消元阵 $\mathbf U_{\mathrm B}^{-1}$ 消去右上块 $\mathbf A_{12}$，可得 $\mathbf L_{\mathrm B}^{-1}\mathbf M\mathbf U_{\mathrm B}^{-1} = \operatorname{blkdiag}(\mathbf A_{11}, \mathbf S_2)$，移项写出**分块 LDU 对角化** $\mathbf M = \mathbf L_{\mathrm B}\mathbf D_{\mathrm B}\mathbf U_{\mathrm B}$。上下三角单位分块阵的行列式恒为 $1$，且求逆只需把副对角块取负号，因为：

$$\begin{aligned}
\begin{bmatrix}\mathbf I & \mathbf 0\\ \mathbf L_{21} & \mathbf I\end{bmatrix}
\begin{bmatrix}\mathbf I & \mathbf 0\\ -\mathbf L_{21} & \mathbf I\end{bmatrix} &= \mathbf I,\\
\begin{bmatrix}\mathbf I & \mathbf U_{12}\\ \mathbf 0 & \mathbf I\end{bmatrix}
\begin{bmatrix}\mathbf I & -\mathbf U_{12}\\ \mathbf 0 & \mathbf I\end{bmatrix} &= \mathbf I.
\end{aligned}$$

按反序乘开 $\mathbf M^{-1} = \mathbf U_{\mathrm B}^{-1}\mathbf D_{\mathrm B}^{-1}\mathbf L_{\mathrm B}^{-1}$，同时得到**分块行列式公式**与 **[第 0 章 §0.5.2](00_math-foundations.md#sec-0-5-2) 求逆高维 Fisher 信息矩阵所需的分块求逆公式**（当 $\mathbf A_{22}$ 亦可逆时，改从右下块对称消元得末行左上块闭式）：

$$\begin{aligned}
\begin{bmatrix}\mathbf A_{11} & \mathbf A_{12}\\ \mathbf A_{21} & \mathbf A_{22}\end{bmatrix}
&=\\
&\quad\begin{bmatrix}\mathbf I & \mathbf 0\\ \mathbf L_{21} & \mathbf I\end{bmatrix}
\begin{bmatrix}\mathbf A_{11} & \mathbf 0\\ \mathbf 0 & \mathbf S_2\end{bmatrix}\\
&\qquad\times\begin{bmatrix}\mathbf I & \mathbf U_{12}\\ \mathbf 0 & \mathbf I\end{bmatrix},\\
\mathbf L_{21} &\triangleq \mathbf A_{21}\mathbf A_{11}^{-1},\qquad
\mathbf U_{12} \triangleq \mathbf A_{11}^{-1}\mathbf A_{12},\\
\det\mathbf M &= \det(\mathbf A_{11})\,\det(\mathbf S_2)\\
&= \det(\mathbf A_{11})\,\det\!\bigl(\mathbf A_{22} - \mathbf A_{21}\mathbf A_{11}^{-1}\mathbf A_{12}\bigr),\\
\mathbf M^{-1} &=\\
&\quad\begin{bmatrix}
\mathbf A_{11}^{-1} + \mathbf U_{12}\mathbf S_2^{-1}\mathbf L_{21} & -\mathbf U_{12}\mathbf S_2^{-1}\\
-\mathbf S_2^{-1}\mathbf L_{21} & \mathbf S_2^{-1}
\end{bmatrix},\\
\bigl[\mathbf M^{-1}\bigr]_{11} &= \bigl(\mathbf A_{11} - \mathbf A_{12}\mathbf A_{22}^{-1}\mathbf A_{21}\bigr)^{-1}.
\end{aligned}\tag{18-5}$$

**把 Woodbury 与 Schur 补彻底打通**：把 [第 0 章 §0.3.4](00_math-foundations.md#sec-0-3-4) 推导 Woodbury 引理时的消元方程组 $\mathbf A\vec x + \mathbf U\vec y = \vec b$、$\mathbf V\vec x - \mathbf C^{-1}\vec y = \vec 0$ 拼成增广分块阵 $\mathbf M$，分别套用式(18-5)的分块逆与末行左上块表达式：

$$\mathbf M = \begin{bmatrix}\mathbf A & \mathbf U\\ \mathbf V & -\mathbf C^{-1}\end{bmatrix},\qquad
\mathbf S_2 = -\mathbf C^{-1} - \mathbf V\mathbf A^{-1}\mathbf U.$$

末行直接给出 $[\mathbf M^{-1}]_{11} = (\mathbf A - \mathbf U(-\mathbf C)\mathbf V)^{-1} = (\mathbf A + \mathbf U\mathbf C\mathbf V)^{-1}$，分块逆左上块则给出 $\mathbf A^{-1} + \mathbf A^{-1}\mathbf U\mathbf S_2^{-1}\mathbf V\mathbf A^{-1} = \mathbf A^{-1} - \mathbf A^{-1}\mathbf U(\mathbf C^{-1} + \mathbf V\mathbf A^{-1}\mathbf U)^{-1}\mathbf V\mathbf A^{-1}$。

由此可见，**Woodbury 引理与分块 Schur 补求逆本是同一件事**：对同一增广分块阵按两种消元顺序求左上块 $[\mathbf M^{-1}]_{11}$，两端相等就得到 [第 0 章 §0.3.4](00_math-foundations.md#sec-0-3-4) 与[急救卡 M-04](../deep-dives/math-toolbox.md#card-m04)中的 Woodbury 矩阵求逆恒等式！

同样利用式(18-5)的分块行列式，可以干净地证明 **Sylvester 行列式恒等式** $\det(\mathbf I_M + \mathbf U\mathbf V) = \det(\mathbf I_K + \mathbf V\mathbf U)$。构造如下辅助分块阵：

$$\mathbf N = \begin{bmatrix}\mathbf I_M & -\mathbf U\\ \mathbf V & \mathbf I_K\end{bmatrix}.$$

按左上块消元得 $\det\mathbf N = \det(\mathbf I_M)\det(\mathbf I_K - \mathbf V\mathbf I_M^{-1}(-\mathbf U)) = \det(\mathbf I_K + \mathbf V\mathbf U)$；改为按右下块消元得 $\det\mathbf N = \det(\mathbf I_K)\det(\mathbf I_M - (-\mathbf U)\mathbf I_K^{-1}\mathbf V) = \det(\mathbf I_M + \mathbf U\mathbf V)$，两者相等，证明完毕。

练习 [E00-08](00_math-foundations.md#e00-08) 第（2）问对三阶厄米矩阵给出了完整的舒尔补与 Sylvester 行列式手算对照。

<a name="sec-18-3-3"></a>

#### 18.3.3 列主序向量化、Kronecker、Hadamard 与 Khatri–Rao 积

当待估矩阵 $\mathbf X$ 夹在双边矩阵乘积 $\mathbf A\mathbf X\mathbf B$ 中间时，难以直接用标准线性方程组 $\mathbf M\vec x = \vec y$ 求解。借助 [第 0 章 §0.2.5](00_math-foundations.md#sec-0-2-5) 的迹循环置换律——它把样本二次型均值写为 $\frac{1}{L}\sum_{\ell=1}^L \vec x_\ell^H\mathbf R\vec x_\ell = \operatorname{tr}(\mathbf R\hat{\mathbf R}_{xx})$——以及下面四类张量算子，就能把矩阵方程整齐地拉直为向量方程。

全书统一约定（与[附录 A §16.1](16_appendix-symbols-math.md#sec-16-1)同步）：**$\odot$ 唯一表示 Hadamard 逐元素积，$\diamond$ 唯一表示按列 Khatri–Rao 积**。

1. **列主序向量化 $\operatorname{vec}(\mathbf X)$**：把 $\mathbf X = [\vec x_1, \ldots, \vec x_N] \in \mathbb{C}^{M\times N}$ 按第 $1$ 列到第 $N$ 列依次纵向拼成长列向量 $[\vec x_1^\top, \ldots, \vec x_N^\top]^\top \in \mathbb{C}^{MN\times 1}$。在 NumPy 中对应 `X.reshape(-1, order='F')`，不要误用默认行主序 `'C'`。
2. **Kronecker 积（直积）$\mathbf A \otimes \mathbf B \in \mathbb{C}^{MP\times NQ}$**：把 $\mathbf A$ 的每个标量元素 $A_{ij}$ 替换成整块子矩阵 $A_{ij}\mathbf B$。核验**混合乘积律** $(\mathbf A\otimes\mathbf B)(\mathbf C\otimes\mathbf D) = (\mathbf A\mathbf C)\otimes(\mathbf B\mathbf D)$：左端分块乘积的第 $(i, j)$ 块为 $\sum_k (A_{ik}\mathbf B)(C_{kj}\mathbf D) = \bigl(\sum_k A_{ik}C_{kj}\bigr)(\mathbf B\mathbf D) = (\mathbf A\mathbf C)_{ij}(\mathbf B\mathbf D)$，与右端第 $(i, j)$ 块完全相等。由此可得直积的迹与特征值：

   $$\begin{aligned}
   \operatorname{tr}(\mathbf P\otimes\mathbf Q) &= \sum_i P_{ii}\operatorname{tr}(\mathbf Q) = \operatorname{tr}(\mathbf P)\operatorname{tr}(\mathbf Q),\\
   (\mathbf P\otimes\mathbf Q)(\vec u_i\otimes\vec v_j) &= (\mathbf P\vec u_i)\otimes(\mathbf Q\vec v_j)\\
   &= \lambda_i\mu_j(\vec u_i\otimes\vec v_j),
   \end{aligned}$$

   说明直积特征值集合为两两乘积 $\{\lambda_i\mu_j\}$。

3. **Hadamard 积（逐元素积）$\mathbf A \odot \mathbf B$**：同维矩阵对应位置元素直接相乘，$(\mathbf A \odot \mathbf B)_{ij} = A_{ij}B_{ij}$。对 $N\times N$ 矩阵 $\mathbf P, \mathbf Q$，从 $N^2\times N^2$ 直积 $\mathbf P \otimes \mathbf Q$ 中按指标集 $S = \{(i - 1)N + i : i = 1, \ldots, N\}$ 抽取相同的 $N$ 行与 $N$ 列，所得主子矩阵恰好就是 $\mathbf P \odot \mathbf Q$——例如下方 $N = 2$ 玩具例中抽取第 $\{1, 4\}$ 行列，正好抽出 $\mathbf P \odot \mathbf Q$。当 $\mathbf P, \mathbf Q \succeq \mathbf 0$ 时直积特征值 $\lambda_i\mu_j \ge 0$ 保持半正定，其主子矩阵也必然半正定，由此证明了 **Schur 乘积定理**。
4. **按列 Khatri–Rao 积 $\mathbf B \diamond \mathbf A \in \mathbb{C}^{PM\times K}$**：对列数相同的矩阵 $\mathbf B = [\vec b_1, \ldots, \vec b_K]$ 与 $\mathbf A = [\vec a_1, \ldots, \vec a_K]$，将对应列的 Kronecker 积横向拼接，定义为 $\mathbf B \diamond \mathbf A = [\vec b_1\otimes\vec a_1,\ \ldots,\ \vec b_K\otimes\vec a_K]$。

先用一组 $2\times 2$ 玩具矩阵 $\mathbf P, \mathbf Q$ 直观看清三种乘积的尺寸与数值差别：

$$\begin{gathered}
\mathbf P = \begin{bmatrix}1 & 2\\ 0 & 3\end{bmatrix},\qquad
\mathbf Q = \begin{bmatrix}4 & 5\\ 6 & 7\end{bmatrix},\\
\mathbf P \odot \mathbf Q = \begin{bmatrix}4 & 10\\ 0 & 21\end{bmatrix}\text{(}2\times 2\text{),}\\
\mathbf P \diamond \mathbf Q = \begin{bmatrix}4 & 10\\ 6 & 14\\ 0 & 15\\ 0 & 21\end{bmatrix}\text{(}4\times 2\text{),}\\
\mathbf P \otimes \mathbf Q = \begin{bmatrix}
4 & 5 & 8 & 10\\
6 & 7 & 12 & 14\\
0 & 0 & 12 & 15\\
0 & 0 & 18 & 21
\end{bmatrix}\text{(}4\times 4\text{).}
\end{gathered}$$

连接拉直运算与矩阵乘积的两条核心恒等式是 **Roth 列引理**与**对角拉直公式**：

$$\begin{aligned}
\operatorname{vec}(\mathbf A\mathbf X\mathbf B) &= (\mathbf B^\top \otimes \mathbf A)\operatorname{vec}(\mathbf X),\\
\operatorname{vec}\!\bigl(\mathbf A\operatorname{diag}(\vec p)\mathbf B^\top\bigr) &= (\mathbf B \diamond \mathbf A)\vec p.
\end{aligned}\tag{18-6}$$

下面逐项推导式(18-6)，特别核对第一式中为何是普通转置 $\mathbf B^\top$ 而非共轭转置 $\mathbf B^H$：

- **推导 Roth 列引理**：把 $\mathbf X$ 按列写成 $\mathbf X = \sum_{j=1}^N \vec x_j\vec e_j^\top$，则 $\mathbf A\mathbf X\mathbf B$ 的第 $k$ 列为：

  $$\begin{aligned}
  \sum_{j=1}^N \mathbf A\vec x_j(\vec e_j^\top\mathbf B\vec e_k)
  &= \sum_{j=1}^N B_{jk}\mathbf A\vec x_j\\
  &= \sum_{j=1}^N (\mathbf B^\top)_{kj}\mathbf A\vec x_j.
  \end{aligned}$$

  将 $k = 1, \ldots, Q$ 纵向拼接起来，恰好就是分块矩阵 $\mathbf B^\top \otimes \mathbf A$ 乘以列拉直向量 $\operatorname{vec}(\mathbf X)$。全程未出现任何复共轭，因此复矩阵情形仍用普通转置 $\mathbf B^\top$（练习 [E00-10](00_math-foundations.md#e00-10) 核验若误用 $\mathbf B^H$，重构误差高达 $30.53$）。

- **推导对角拉直公式**：单秩外积 $\vec a_k\vec b_k^\top$ 的第 $p$ 列等于标量 $b_{pk}$ 乘以向量 $\vec a_k$，按列纵向拼起正是 $\vec b_k\otimes\vec a_k$。将 $\mathbf A\operatorname{diag}(\vec p)\mathbf B^\top$ 拆成和式 $\sum_{k=1}^K p_k\vec a_k\vec b_k^\top$ 并逐项取 $\operatorname{vec}$，得到 $\sum_{k=1}^K p_k(\vec b_k\otimes\vec a_k) = (\mathbf B \diamond \mathbf A)\vec p$。

在式(18-6)第二式中令 $\mathbf B = \mathbf A^*$（利用 $\mathbf A^H = (\mathbf A^*)^\top$），便推导出稀疏阵列**差分协同阵（difference coarray，[第 3 章 §3.3](03_array-geometry.md#sec-3-3)）**的虚拟孔径方程：

$$\begin{aligned}
\mathbf R_{xx} &= \mathbf A\operatorname{diag}(\vec p)\mathbf A^H + \sigma_v^2\mathbf I_M,\\
\operatorname{vec}(\mathbf R_{xx}) &= (\mathbf A^* \diamond \mathbf A)\vec p + \sigma_v^2\operatorname{vec}(\mathbf I_M).
\end{aligned}\tag{18-7}$$

观察式(18-7)中虚拟流形列 $\vec a_k^*\otimes\vec a_k$ 的元素 $e^{-\mathrm{j}\kappa x_n\sin\theta_k}e^{+\mathrm{j}\kappa x_m\sin\theta_k} = e^{+\mathrm{j}\kappa(x_m - x_n)\sin\theta_k}$：它完全等价于放置在差位置 $x_m - x_n$ 上的虚拟传感器。

下表用 $3\times 3$ 逐对差集对比同样 $3$ 支麦克风的等距阵 $\{0, 1, 2\}d$ 与稀疏阵 $\{0, 1, 3\}d$（单元格为 $x_m - x_n$，单位 $d$）：

| 阵列布局与行位置 $x_m$ | 列 $x_1$ | 列 $x_2$ | 列 $x_3$ | 去重后的连续虚拟滞后集合 |
|---|---|---|---|---|
| 等距 ULA：$x_1=0$ / $x_2=1$ / $x_3=2$ | $0,\ +1,\ +2$ | $-1,\ 0,\ +1$ | $-2,\ -1,\ 0$ | $\{-2, -1, 0, +1, +2\}d$（共 $5$ 格，重复浪费在 $\pm 1d$） |
| 稀疏阵：$x_1=0$ / $x_2=1$ / $x_3=3$ | $0,\ +1,\ +3$ | $-1,\ 0,\ +2$ | $-3,\ -2,\ 0$ | $\{-3, -2, -1, 0, +1, +2, +3\}d$（共 $7$ 格无空洞） |

![图179 阵列矩阵三大乘积、稀疏虚拟协同阵与分块舒尔补推导](../figures/fig179_matrix_products_schur.png)

读图 179 时，可以把本节的三大矩阵乘积与上一节的分块舒尔补对照成左右两幅操作图谱：

- **子图 (a) 三大矩阵积映射与稀疏虚拟协同阵**：上方并排对比 $\mathbf P\odot\mathbf Q$（$2\times 2$ 逐元素）、$\mathbf P\diamond\mathbf Q$（$4\times 2$ 按列直积）与 $\mathbf P\otimes\mathbf Q$（$4\times 4$ 全分块直积）的元素排布与尺寸差异；下方展示 $\{0, 1, 3\}d$ 的 $3$ 支物理阵元经式(18-7)按列 Khatri–Rao 积展开为 $\{-3d, \ldots, +3d\}$ 的 $7$ 阵元无空洞连续虚拟线阵。
- **子图 (b) $2\times 2$ 分块高斯消元导出舒尔补**：图中用简记分块 $(\mathbf A, \mathbf B, \mathbf C, \mathbf D)$ 对应式(18-5)的 $(\mathbf A_{11}, \mathbf A_{12}, \mathbf A_{21}, \mathbf A_{22})$，按“原分块阵 → 左乘下三角消元阵清零左下块 → 右下角凝结舒尔补 $\mathbf S = \mathbf D - \mathbf C\mathbf A^{-1}\mathbf B$”三步呈现行列式乘积与半正定等价判据。

这里需要分清两套概念：**Kruskal 秩** $k_{\mathbf A}$ 定义为使任意 $k$ 列线性无关的最大整数 $k$。对连续幂次均匀线阵 Vandermonde 阵，[急救卡 M-05](../deep-dives/math-toolbox.md#card-m05)中的 Vandermonde 行列式定理保证了 $k_{\mathbf A} = \min(M, K)$；但稀疏阵 $\{0, 1, 3\}d$ 缺失二次幂 $z^2$，一般不再自动保证满 Kruskal 秩，且 Sidiropoulos–Bro 下界 $k_{\mathbf A^*\diamond\mathbf A} \ge \min(k_{\mathbf A^*} + k_{\mathbf A} - 1, K)$ 对 $M = 3$ 最多只提供到 $3 + 3 - 1 = 5$。

稀疏阵 $\{0, 1, 3\}d$ 真正赢得 $7$ 个连续虚拟阵元的原因，在于去重排序后的差集 $\{-3, \ldots, +3\}d$ 本身构成了一条 **7 阵元连续幂次虚拟均匀线阵的 Vandermonde 矩阵**；经[第 3 章 §3.3.2](03_array-geometry.md#sec-3-3-2) 空间平滑后可构造 $4\times 4$ 满秩协方差，在互不相关源假设下分辨至多 $3$ 个声源，突破物理阵元数 $M - 1 = 2$ 的上限。

关于三种矩阵积谱性质与稀疏阵虚拟孔径重构的完整数值核验，可配合 [第 0 章 §0.3.6 图 86(d)](00_math-foundations.md#sec-0-3-6) 与练习 [E00-10](00_math-foundations.md#e00-10) 一起复算。

<a name="sec-18-3-4"></a>

#### 18.3.4 分布式阵列图论生成树与线性迭代谱半径收敛

在无线分布式麦克风网络（[第 13 章 §13.10–§13.11](13_distributed-enhancement.md#sec-13-10)，详见[急救卡 M-18](../deep-dives/math-toolbox.md#card-m18)）中，矩阵谱半径与图拓扑共同决定多节点协同迭代能否稳定收敛：

- **生成树与无环消息汇聚**：含 $U$ 个节点的连通通信图 $\mathcal G = (\mathcal V, \mathcal E)$ 若裁剪为无环**生成树**（恰有 $U - 1$ 条边），则任意两节点间存在唯一路径。在树拓扑上按子树求和并向上游转发压缩信号（TI-DANSE），可避免环路引起的信号重复叠加与正反馈发散。
- **线性不动点谱半径判据与松弛阻尼**：误差递推 $\vec e^{(t+1)} = \mathbf M\vec e^{(t)}$ 对任意初值收敛到零的充要条件，是迭代矩阵的**谱半径** $\rho(\mathbf M) \triangleq \max_i\lvert\lambda_i(\mathbf M)\rvert < 1$。
- **极小 $3\times 3$ 阻尼手算例**：取正定矩阵 $\mathbf A$ 对角元为 $1$、非对角元全为 $0.6$（特征值 $2.2, 0.4, 0.4$）。无阻尼同时 Jacobi 迭代阵 $\mathbf M_{\mathrm J} = \mathbf I - \mathbf A$ 的特征值为 $-1.2, 0.6, 0.6$，$\rho(\mathbf M_{\mathrm J}) = 1.2 > 1$ 会振荡发散；引入阻尼松弛 $\mathbf M_{\mathrm{damp}} = 0.5\mathbf I + 0.5\mathbf M_{\mathrm J}$ 后，特征值拉回 $-0.1, 0.8, 0.8$，$\rho = 0.8 < 1$ 立刻稳定收敛。这正是同步 DANSE 需加松弛因子或改用顺序块坐标下降的代数根源。

---

<a name="sec-18-4"></a>

### 18.4 矩阵复微分、凸优化（KKT/SOCP/MagLS/SDP）与 MM 代理优化

<a name="sec-18-4-1"></a>

#### 18.4.1 矩阵 Wirtinger 微分、对数行列式与 Burg 矩阵散度

矩阵微分可用于 [WPE](07_wpe-dereverberation.md#sec-7-2) 的预测系数正规方程、[AuxIVA / ILRMA](08_speech-separation.md#sec-8-3) 的可逆解混矩阵 $\mathbf W\in\mathbb C^{M\times M}$，以及[复高斯似然](00_math-foundations.md#sec-0-5-1)中的厄米正定协方差 $\mathbf R\succ\mathbf 0$。以实值目标函数 $J$ 对 $\mathbf W$ 的一阶微分为例，可写成实值迹内积。

$$\mathrm{d}J = 2\operatorname{Re}\!\left\{\operatorname{tr}\!\left[\left(\frac{\partial J}{\partial\mathbf W^*}\right)^H\mathrm{d}\mathbf W\right]\right\}.$$

先逐分量核对式(18-8)前两条矩阵迹导数：$\operatorname{tr}(\mathbf A\mathbf W^H) = \sum_{i,j} A_{ij}W_{ij}^*$，对 $W_{ij}^*$ 求偏导留下 $A_{ij}$，故导数为 $\mathbf A$；$\operatorname{tr}(\mathbf W^H\mathbf R\mathbf W) = \sum_{k,i,j} W_{ik}^* R_{ij} W_{jk}$，对 $W_{ik}^*$ 求偏导留下 $\sum_j R_{ij} W_{jk} = (\mathbf R\mathbf W)_{ik}$，故导数为 $\mathbf R\mathbf W$。再分三步推出对数行列式与矩阵逆微分：

- **Jacobi 行列式微分与矩阵逆微分**：对可逆阵 $\mathbf X$，按拉普拉斯行展开 $\det\mathbf X = \sum_j X_{ij} C_{ij}$，其中代数余子式满足 $(\mathbf X^{-1})_{ji} = C_{ij}/\det\mathbf X$，故 $\frac{\partial\det\mathbf X}{\partial X_{ij}} = (\det\mathbf X)(\mathbf X^{-1})_{ji}$，汇总成迹即 **Jacobi 公式** $\mathrm{d}(\ln\det\mathbf X) = \operatorname{tr}(\mathbf X^{-1}\mathrm{d}\mathbf X)$。再对恒等式 $\mathbf R\mathbf R^{-1} = \mathbf I$ 两边微分得 $(\mathrm{d}\mathbf R)\mathbf R^{-1} + \mathbf R\,\mathrm{d}(\mathbf R^{-1}) = \mathbf 0$，左乘 $\mathbf R^{-1}$ 解出 $\mathrm{d}(\mathbf R^{-1}) = -\mathbf R^{-1}(\mathrm{d}\mathbf R)\mathbf R^{-1}$。
- **一般可逆阵对数行列式梯度**：为避开多值复对数分枝，直接对正实值函数 $\ln\lvert\det\mathbf W\rvert^2 = \ln\bigl((\det\mathbf W)(\det\mathbf W^*)\bigr)$ 把 $\mathbf W$ 视作常量仅对 $\mathbf W^*$ 微分：

  $$\begin{aligned}
  \mathrm{d}_{\mathbf W^*}\ln\lvert\det\mathbf W\rvert^2
  &= \operatorname{tr}\!\bigl((\mathbf W^*)^{-1}\mathrm{d}\mathbf W^*\bigr)\\
  &= \operatorname{tr}\!\bigl((\mathbf W^{-H})^\top\mathrm{d}\mathbf W^*\bigr).
  \end{aligned}$$

  按迹的定义展开可知 $\operatorname{tr}(\mathbf G^\top\mathrm{d}\mathbf W^*) = \sum_{i,j} G_{ij}\,\mathrm{d}W_{ij}^*$，因此直接读出偏导矩阵 $\mathbf G = \frac{\partial\ln\lvert\det\mathbf W\rvert^2}{\partial\mathbf W^*} = \mathbf W^{-H}$，两边乘 $\frac{1}{2}$ 得 $\frac{\partial\ln\lvert\det\mathbf W\rvert}{\partial\mathbf W^*} = \frac{1}{2}\mathbf W^{-H}$。

  这一读法与开头实值迹内积自洽：$\bigl(\operatorname{tr}(\mathbf G^H\mathrm{d}\mathbf W)\bigr)^* = \operatorname{tr}(\mathbf G^\top\mathrm{d}\mathbf W^*)$。用 $2\times 2$ 对角阵 $\mathbf W = \operatorname{diag}(w_1, w_2)$ 速检：$\ln\lvert\det\mathbf W\rvert^2 = \ln(w_1^* w_1) + \ln(w_2^* w_2)$，对 $w_k^*$ 求偏导恰为 $1/w_k^* = (\mathbf W^{-H})_{kk}$。

- **确定性 Burg / Log-Det 矩阵散度与全局唯一极小证明**：给定 $\hat{\mathbf R} \succ \mathbf 0$，考察确定性函数 $\mathcal L(\mathbf R) = \ln\det\mathbf R + \operatorname{tr}(\mathbf R^{-1}\hat{\mathbf R})$（见[第 0 章 §0.5.1](00_math-foundations.md#sec-0-5-1)与[急救卡 M-10](../deep-dives/math-toolbox.md#card-m10)，恰为恰当复高斯负对数似然）。联用前两条微分与迹循环律：

  $$\begin{aligned}
  \mathrm{d}\mathcal L &= \operatorname{tr}\!\bigl(\mathbf R^{-1}\mathrm{d}\mathbf R\bigr)\\
  &\quad - \operatorname{tr}\!\bigl(\mathbf R^{-1}(\mathrm{d}\mathbf R)\mathbf R^{-1}\hat{\mathbf R}\bigr)\\
  &= \operatorname{tr}\!\Bigl(\bigl(\mathbf R^{-1} - \mathbf R^{-1}\hat{\mathbf R}\mathbf R^{-1}\bigr)\mathrm{d}\mathbf R\Bigr).
  \end{aligned}$$

  令系数为零解出唯一驻点 $\mathbf R = \hat{\mathbf R}$。进一步直接证明它是**全局极小点**：令正定阵 $\mathbf M \triangleq \hat{\mathbf R}^{1/2}\mathbf R^{-1}\hat{\mathbf R}^{1/2} \succ \mathbf 0$，记其特征值为 $\lambda_1, \ldots, \lambda_M > 0$，则差值化为标量之和：

  $$\begin{aligned}
  \mathcal L(\mathbf R) - \mathcal L(\hat{\mathbf R})
  &= \operatorname{tr}(\mathbf M) - M - \ln\det\mathbf M\\
  &= \sum_{i=1}^M \bigl(\lambda_i - 1 - \ln\lambda_i\bigr) \ge 0.
  \end{aligned}$$

  因为函数 $g(\lambda) = \lambda - 1 - \ln\lambda$ 的导数 $g'(\lambda) = 1 - 1/\lambda$ 在 $(0, 1)$ 负、$(1, \infty)$ 正且 $g(1) = 0$，故各项非负，当且仅当全部 $\lambda_i = 1$（即 $\mathbf R = \hat{\mathbf R}$）时取等。若 $\hat{\mathbf R}$ 奇异，沿零特征方向压缩特征值可使 $\mathcal L(\mathbf R) \to -\infty$，严格正定域内不存在最小值。

汇总四条矩阵求导恒等式如下（解析式与复矩阵数值中心有限差分高度一致）：

$$\begin{aligned}
\frac{\partial\operatorname{tr}(\mathbf A\mathbf W^H)}{\partial\mathbf W^*} &= \mathbf A,\\
\frac{\partial\operatorname{tr}(\mathbf W^H\mathbf R\mathbf W)}{\partial\mathbf W^*} &= \mathbf R\mathbf W,\\
\frac{\partial\ln\lvert\det\mathbf W\rvert}{\partial\mathbf W^*} &= \frac{1}{2}\mathbf W^{-H}\\
&\Longleftrightarrow\;
\frac{\partial\ln\lvert\det\mathbf W\rvert^2}{\partial\mathbf W^*} = \mathbf W^{-H},\\
&\mathrm{d}\Bigl(\ln\det\mathbf R + \operatorname{tr}(\mathbf R^{-1}\hat{\mathbf R})\Bigr)\\
&\quad = \operatorname{tr}\!\Bigl(\bigl(\mathbf R^{-1} - \mathbf R^{-1}\hat{\mathbf R}\mathbf R^{-1}\bigr)\mathrm{d}\mathbf R\Bigr).
\end{aligned}\tag{18-8}$$

将式(18-8)中第二、三条联用，可直接推出[第 8 章 §8.3](08_speech-separation.md#sec-8-3) AuxIVA 的免步长迭代投影（IP）方程。在每个频点，AuxIVA 的二次代理目标为 $Q(\mathbf W_f) = -\ln\lvert\det\mathbf W_f\rvert^2 + \sum_{n=1}^M \vec w_{nf}^H\mathbf V_{nf}\vec w_{nf}$，其中 $\vec w_{nf}^H$ 为 $\mathbf W_f$ 第 $n$ 行、$\mathbf V_{nf} \succ \mathbf 0$ 为该声源的加权输入协方差。

按式(18-8)对第 $n$ 行求共轭偏导并置零，得 $\vec w_{nf}^H\mathbf V_{nf} = (\mathbf W_f^{-H})_{n,:}$；两边取共轭转置并左乘 $\mathbf W_f$ 化为 $\mathbf W_f\mathbf V_{nf}\vec w_{nf} = \vec e_n$，从而将非凸盲分离转化为逐行求解线性方程并归一化的闭式更新。

<a name="sec-18-4-2"></a>

#### 18.4.2 凸集、詹森不等式、SOCP 与 NNLS 的 KKT 条件

**凸集、凸函数、詹森不等式与 SOCP / Pareto 几何**

若集合 $\mathcal C$ 内任意两点连线仍完全落在 $\mathcal C$ 内，称 $\mathcal C$ 为**凸集**。若函数对任意 $\theta \in [0, 1]$ 满足 $f(\theta\vec x + (1-\theta)\vec y) \le \theta f(\vec x) + (1-\theta)f(\vec y)$，称其为**凸函数**（二阶可微时等价于海森阵半正定 $\nabla^2 f \succeq \mathbf 0$；反号称凹函数）。凸优化最宝贵的性质是**任何局部极小点必为全局极小点**。

将两点凸不等式按数学归纳法推广到任意有限非负归一化权重 $p_i \ge 0,\ \sum_i p_i = 1$，得到**詹森（Jensen）不等式**（见式(18-9)第一行）；把权重取作离散概率分布，借助 [第 0 章 §0.1.2](00_math-foundations.md#sec-0-1-2) 的期望定义就写作 $f(\mathbb{E}[X]) \le \mathbb{E}[f(X)]$。

在稳健波束形成与多目标选型中，常遇到两类凸几何结构：

- **二阶锥规划（SOCP）与导向失配例**：约束 $\|\vec u\|_2 \le t$ 在三维空间里形如 $\sqrt{u_1^2 + u_2^2} \le t$，是一个顶点在原点、开口向上的圆锥（俗称“冰淇淋锥”）。当真实导向矢量落在误差球 $\tilde{\vec a} = \vec a + \vec e$（$\|\vec e\|_2 \le \delta_{\mathrm{err}}$，规范 N6）内时，按柯西—施瓦茨不等式，最坏响应下界为 $\operatorname{Re}\{\vec w^H\vec a\} - \delta_{\mathrm{err}}\|\vec w\|_2 \ge 1$，移项写为 $\delta_{\mathrm{err}}\|\vec w\|_2 \le \operatorname{Re}\{\vec w^H\vec a\} - 1$，恰好是标准二阶锥约束（见[第 5 章 §5.3.1](05_beamforming.md#sec-5-3-1)）。
- **Pareto 最优前沿**：在多目标选型（[第 11 章 §11.5](11_selection-guide.md#sec-11-5)）中，线性加权和 $\min_i(w u_i + (1-w)v_i)$ 几何上只扫描候选集的左下凸包切线，可能漏掉非凸凹陷区的 Pareto 解。

**非负最小二乘（NNLS）的 KKT 条件与投影 Gauss–Seidel**

先看一个**一维玩具例**理解不等式约束极值：求 $\min_{q \ge 0} \frac{1}{2}(q - b)^2$，梯度为 $g(q) = q - b$。若 $b = +2$，最优点落在内部 $q^\star = 2 > 0$ 且梯度 $g(2) = 0$；若 $b = -2$，最优点被挡在边界 $q^\star = 0$，此时梯度 $g(0) = +2 > 0$（往可行正方向挪一步代价就上升）。两种情形恰好统一满足 $q^\star \ge 0$、$g(q^\star) \ge 0$ 且乘积 $q^\star g(q^\star) = 0$！

推广到声学成像（[第 12 章 §12.5](12_acoustic-imaging.md#sec-12-5)）的多格点非负最小二乘 $\min_{\vec q \ge \vec 0} \frac{1}{2}\|\mathbf P\vec q - \vec b\|_2^2$，构造拉格朗日函数 $\mathcal L(\vec q, \vec\mu) = \frac{1}{2}\|\mathbf P\vec q - \vec b\|_2^2 - \vec\mu^\top\vec q$（对偶乘子 $\vec\mu \ge \vec 0$）。

驻点给出 $\vec\mu^\star = \vec g(\vec q^\star) = \mathbf P^\top(\mathbf P\vec q^\star - \vec b)$，汇总前文詹森不等式与如下全局最优 **KKT 充要条件**：

$$\begin{aligned}
f\!\left(\sum_i p_i x_i\right) &\le \sum_i p_i f(x_i)\qquad\Bigl(p_i \ge 0,\ \sum_i p_i = 1\Bigr),\\
f\bigl(\mathbb{E}[X]\bigr) &\le \mathbb{E}\bigl[f(X)\bigr]\qquad\text{(期望形式),}\\
\vec q^\star &\ge \vec 0,\qquad
\vec g(\vec q^\star) = \mathbf P^\top(\mathbf P\vec q^\star - \vec b) \ge \vec 0,\\
q_i^\star\,g_i(\vec q^\star) &= 0\qquad(\forall\,i\text{,互补松弛条件}).
\end{aligned}\tag{18-9}$$

用初等二次展开直接验证 KKT 条件的充分性：令任意可行点写为 $\vec q = \vec q^\star + \Delta\vec q$，展开 $f(\vec q) = \frac{1}{2}\|\mathbf P\vec q - \vec b\|_2^2$：

$$\begin{aligned}
f(\vec q) &= f(\vec q^\star) + \vec g(\vec q^\star)^\top(\vec q - \vec q^\star) + \frac{1}{2}\|\mathbf P\Delta\vec q\|_2^2\\
&\ge f(\vec q^\star) + \vec g(\vec q^\star)^\top\vec q - \vec g(\vec q^\star)^\top\vec q^\star.
\end{aligned}$$

由互补松弛知 $\vec g(\vec q^\star)^\top\vec q^\star = 0$，又 $\vec g(\vec q^\star) \ge \vec 0$ 且 $\vec q \ge \vec 0$ 保证 $\vec g(\vec q^\star)^\top\vec q \ge 0$，因此 $f(\vec q) \ge f(\vec q^\star)$ 恒成立。

几何上，式(18-9)表达的规律很直观：若 $q_i^\star=0$，向正方向移动的单侧一阶导数必须非负（$g_i\ge0$）；该方向的代价可以保持不变，例如 $\mathbf P$ 的第 $i$ 列全为零。若 $q_j^\star>0$，足够小的正负扰动都可行，故偏导必须为零（$g_j=0$）。因此不能把无约束最小二乘解的负分量粗暴截断置零当作 NNLS 最优解（练习 [E00-12](00_math-foundations.md#e00-12) 给出数值反例）。

求解大规模非负线性系统 $\mathbf A\vec q \approx \vec b$（$A_{jj} > 0$）时，每次固定其余分量，将第 $j$ 行移项求解后投影截断到 $[0, \infty)$ 并立刻更新，便得到**投影 Gauss–Seidel**迭代：

$$\begin{aligned}
q_j^{(k+1)} &= \max\!\biggl(0,\ \frac{1}{A_{jj}}\Bigl(b_j - \sum_{i < j} A_{ji}q_i^{(k+1)}\\
&\quad - \sum_{i > j} A_{ji}q_i^{(k)}\Bigr)\biggr).
\end{aligned}$$

采用相应的点扩散函数矩阵时，上式给出声学成像 DAMAS 的前向遍历（[第 12 章 §12.5 式(12-12)](12_acoustic-imaging.md#sec-12-5)）。若 $\mathbf A$ 为实对称半正定矩阵且对角元为正，这一步也在第 $j$ 个坐标的非负半轴上最小化凸二次函数 $\frac12\vec q^\top\mathbf A\vec q-\vec b^\top\vec q$。用于 NNLS 正规方程时，令 $\mathbf A=\mathbf P^\top\mathbf P$，右端取 $\mathbf P^\top\vec b$。每次坐标更新都不会增加 NNLS 目标值，不动点满足式(18-9)的 KKT 条件。

<a name="sec-18-4-3"></a>

#### 18.4.3 交替投影（MagLS）、$\ell_1$ 软阈值与半正定规划（SDP）

**交替投影（Alternating Projections）与 MagLS 相位迭代**

需要寻找同时满足两个闭集合 $\mathcal C_1, \mathcal C_2$ 的点（或最小化两集合间欧氏距离）时，**交替投影法**轮流把当前点正交投影到两个集合：$\vec v^{(t)} = \Pi_{\mathcal C_2}(\vec u^{(t)})$、$\vec u^{(t+1)} = \Pi_{\mathcal C_1}(\vec v^{(t)})$。根据最近点投影定义，距离单调不增：$\|\vec u^{(t+1)} - \vec v^{(t)}\|_2 \le \|\vec u^{(t)} - \vec v^{(t)}\|_2 \le \|\vec u^{(t)} - \vec v^{(t-1)}\|_2$。

在高频双耳渲染 **MagLS（幅度最小二乘，[第 14 章 §14.6](14_spatial-wearable-arrays.md#sec-14-6)）** 与相位重建（Griffin–Lim）中，令 $\mathcal C_1 = \{\mathbf A\vec c : \vec c \in \mathbb{C}^Q\}$ 为阵列可实现的复响应子空间，$\mathcal C_2 = \{\vec d \in \mathbb{C}^K : \lvert d_k\rvert = m_k\}$ 为目标幅度圆环面。

为什么向 $\mathcal C_2$ 的最近点投影只需保留当前相位？把当前复值写为 $z_k = r_k e^{\mathrm{j}\alpha_k}$、候选目标写为 $d_k = m_k e^{\mathrm{j}\beta_k}$，展开距离平方得 $\lvert z_k - d_k\rvert^2 = r_k^2 + m_k^2 - 2 r_k m_k\cos(\alpha_k - \beta_k) \ge (r_k - m_k)^2$，当且仅当相位对齐 $\beta_k = \alpha_k$ 时取等，此时距离恰为 $\bigl\lvert r_k - m_k\bigr\rvert$！于是交替投影化为两步闭式迭代，并直接保证幅度误差单调不增：

$$\begin{aligned}
\text{相位对齐:}\quad
d_k^{(t)} &= m_k\,\frac{(\mathbf A\vec c^{(t)})_k}{\lvert(\mathbf A\vec c^{(t)})_k\rvert},\\
\text{线性拟合:}\quad
\vec c^{(t+1)} &= \mathbf A^+\vec d^{(t)},\\
\bigl\lVert\,\lvert\mathbf A\vec c^{(t+1)}\rvert - \vec m\,\bigr\rVert_2
&\le \bigl\lVert\,\lvert\mathbf A\vec c^{(t)}\rvert - \vec m\,\bigr\rVert_2.
\end{aligned}\tag{18-10}$$

当 $(\mathbf A\vec c^{(t)})_k = 0$ 时，相位对齐可任选相位并取模长 $m_k$。需要注意：集合 $\mathcal C_2$ 是非凸圆环面，式(18-10)保证幅度误差单调不增，但不同初值可能收敛到不同局部解。

**$\ell_1$ 近端软阈值与半正定规划（SDP）Schur 补 LMI**

处理含非光滑 $\ell_1$ 稀疏惩罚的复 LASSO / L1-SVD 目标 $\min_{\vec x}\frac{1}{2}\|\mathbf A\vec x - \vec y\|_2^2 + \lambda\|\vec x\|_1$（[第 4 章 §4.7](04_doa-estimation.md#sec-4-7)）时，近端梯度法（ISTA/FISTA）先沿数据项做梯度下降，再对各分量独立施加 $\ell_1$ **近端算子**：

$$\operatorname{prox}_{\tau\lvert\cdot\rvert}(z)
= \arg\min_x\left(\frac{1}{2}\lvert x - z\rvert^2 + \tau\lvert x\rvert\right)\qquad(\tau > 0).$$

对复标量 $z = \lvert z\rvert e^{\mathrm{j}\phi}$，设 $x = r e^{\mathrm{j}\alpha}$（$r \ge 0$），由 $\lvert x - z\rvert^2 = r^2 + \lvert z\rvert^2 - 2r\lvert z\rvert\cos(\alpha - \phi)$ 知相位对齐 $\alpha = \phi$ 时最小，进而对模长最小化 $\frac{1}{2}(r - \lvert z\rvert)^2 + \tau r$ 得 $r^\star = \max(\lvert z\rvert - \tau, 0)$。合写实复**软阈值收缩算子**为：

$$\begin{aligned}
&\operatorname{prox}_{\tau\lvert\cdot\rvert}(z)\\
&\quad = \begin{cases}
\operatorname{sign}(z)\max(\lvert z\rvert - \tau,\ 0), & z \in \mathbb{R},\\
\dfrac{z}{\lvert z\rvert}\max(\lvert z\rvert - \tau,\ 0), & z \in \mathbb{C}\text{(}\lvert z\rvert \le \tau\text{ 时取 }0\text{).}
\end{cases}
\end{aligned}$$

凡幅值不超过门限 $\tau$ 的弱分量被直接压为零，大分量向原点平滑收缩 $\tau$，不引入硬截断跳变。

![图121 非负最小二乘 KKT 切点、MagLS 交替投影与复平面软阈值收缩](../figures/fig121_convex_kkt_magls_shrinkage.png)

读图 121 时，可从左右两幅子图直观对照凸约束与非凸/非光滑投影机制：

- **子图 (a) 二维 NNLS 有效集 KKT 切点与天真截零对比**：无约束椭圆中心落在负半区时，真正 NNLS 最优点是目标椭圆与非负边界相切的点（满足活动轴零梯度），而非把负分量粗暴截零得到的次优投影点。
- **子图 (b) MagLS 交替投影与复平面 $\ell_1$ 软阈值收缩**：左侧展示复向量在线性子空间与目标幅度圆环间往复投影缩短距离；右侧展示复平面 $\lvert z\rvert \le \tau$ 的零死区圆盘与圆外保相向心收缩。

把二阶锥规划进一步推广到厄米半正定矩阵锥 $\mathbf X \succeq \mathbf 0$，在**线性矩阵不等式（LMI）**约束 $\mathbf F(\vec x) = \mathbf F_0 + \sum_i x_i\mathbf F_i \succeq \mathbf 0$ 下最小化线性目标即构成**半正定规划（SDP）**。为什么称它“线性”？因为矩阵里的每一个元素都只与决策变量 $\vec x$（及标量 $t$）呈一次仿射线性关系，所有非线性的二次约束都由半正定锥的几何边界隐式承担。

把阵列中的凸二次功率约束写成 LMI 的桥梁，正是 §18.3.2 式(18-5)的分块 LDU 合同分解：对任意 $\mathbf A \succ \mathbf 0$、$\vec x \in \mathbb{C}^M$ 与实标量 $t$，

$$\begin{aligned}
&\begin{bmatrix}\mathbf A^{-1} & \vec x\\ \vec x^H & t\end{bmatrix}\\
&\quad = \begin{bmatrix}\mathbf I_M & \mathbf 0\\ \vec x^H\mathbf A & 1\end{bmatrix}
  \begin{bmatrix}\mathbf A^{-1} & \mathbf 0\\ \mathbf 0 & t - \vec x^H\mathbf A\vec x\end{bmatrix}\\
&\qquad \times \begin{bmatrix}\mathbf I_M & \mathbf A\vec x\\ \mathbf 0 & 1\end{bmatrix}.
\end{aligned}$$

因外侧分块三角阵可逆且 $\mathbf A^{-1} \succ \mathbf 0$，合同变换保持半正定性，故左端矩阵半正定当且仅当右下角标量 Schur 补非负：

$$\vec x^H\mathbf A\vec x \le t\quad(\mathbf A \succ \mathbf 0)
\qquad\Longleftrightarrow\qquad
\begin{bmatrix}\mathbf A^{-1} & \vec x\\ \vec x^H & t\end{bmatrix} \succeq \mathbf 0.$$

这一等价式支撑[第 5 章 §5.3.1](05_beamforming.md#sec-5-3-1) 的稳健最差情况波束形成与[第 12 章 §12.11](12_acoustic-imaging.md#sec-12-11)（及[第 4 章 §4.7](04_doa-estimation.md#sec-4-7)）的无网格原子范数最小化（ANM）。手算边界核对：取 $\mathbf A = \operatorname{diag}(2, 4)$、$\vec x = [1, 1]^\top$，精确二次型 $\vec x^H\mathbf A\vec x = 6$，对应 $3\times 3$ 分块 LMI 矩阵为：

$$\begin{bmatrix}0.5 & 0 & 1\\ 0 & 0.25 & 1\\ 1 & 1 & t\end{bmatrix} \succeq \mathbf 0.$$

检查其最小特征值：$t = 6$ 时恰为 $0$（紧边界），$t = 7$ 时为 $+0.0408 > 0$（可行），$t = 5$ 时为 $-0.0567 < 0$（不可行）。SDP 内点法复杂度随阵元数 $M$ 增长较快，实时部署常不如闭式 RCB 或 SOCP 轻量。

<a name="sec-18-4-4"></a>

#### 18.4.4 主化—最小化（MM）与平滑 $\ell_1$ 的 IRLS 推导

对于 WPE 时变方差、AuxIVA 或稀疏成像等没有闭式解的复杂目标 $J(\vec x)$，**主化—最小化（Majorization–Minimization，MM）**提供了一个通用构造思路：在当前点 $\vec x^{(t)}$ 处，在困难曲线上方严丝合缝地扣上一只形状简单（例如二次碗形）的替代上界函数 $Q(\vec x \mid \vec x^{(t)})$，使其同时满足**全局上界性** $Q(\vec x \mid \vec x^{(t)}) \ge J(\vec x)$ 与**切点相切性** $Q(\vec x^{(t)} \mid \vec x^{(t)}) = J(\vec x^{(t)})$。

每步跳到这只简单“碗”的最低点 $\vec x^{(t+1)} = \arg\min_{\vec x} Q(\vec x \mid \vec x^{(t)})$，下面三条紧扣的不等式严格保证原目标值单调不增：

$$\begin{aligned}
J\bigl(\vec x^{(t+1)}\bigr)
&\underbrace{\le}_{\text{全局上界}} Q\bigl(\vec x^{(t+1)} \mid \vec x^{(t)}\bigr)\\
&\underbrace{\le}_{\text{极小化代理}} Q\bigl(\vec x^{(t)} \mid \vec x^{(t)}\bigr)
\underbrace{=}_{\text{切点紧贴}} J\bigl(\vec x^{(t)}\bigr).
\end{aligned}$$

若 $J(\vec x)$ 有下界，目标值序列必然收敛（要进一步证明迭代点收敛到驻点，还需对具体算法核查水平集有界性与更新连续性）。

下面推导平滑稀疏 $\ell_1$ 目标 $J(\vec x) = \frac{1}{2}\|\mathbf A\vec x - \vec y\|_2^2 + \lambda\sum_{i=1}^N \sqrt{\lvert x_i\rvert^2 + \delta^2}$（$\delta > 0$）的 **IRLS（迭代重加权最小二乘）**更新。先用初等完全平方直接证明对一切 $u > 0,\ u^{(t)} > 0$ 成立的平方根切线上界，全程甚至不需微积分：

$$\begin{aligned}
&\sqrt{u^{(t)}} + \frac{u - u^{(t)}}{2\sqrt{u^{(t)}}} - \sqrt{u}\\
&\quad = \frac{u - 2\sqrt{u\,u^{(t)}} + u^{(t)}}{2\sqrt{u^{(t)}}}\\
&\quad = \frac{\bigl(\sqrt{u} - \sqrt{u^{(t)}}\bigr)^2}{2\sqrt{u^{(t)}}} \ge 0,
\end{aligned}$$

当且仅当 $u = u^{(t)}$ 时取等号，即 $\sqrt{u} \le \sqrt{u^{(t)}} + \frac{u - u^{(t)}}{2\sqrt{u^{(t)}}}$。代入 $u_i = \lvert x_i\rvert^2 + \delta^2$，令权重 $w_i^{(t)} = 1/\sqrt{\lvert x_i^{(t)}\rvert^2 + \delta^2}$，便得到关于 $\vec x$ 的二次替代上界 $Q(\vec x \mid \vec x^{(t)})$。按 [第 0 章 §0.4.1](00_math-foundations.md#sec-0-4-1) 与[急救卡 M-08](../deep-dives/math-toolbox.md#card-m08)的 Wirtinger 法则对 $\vec x^*$ 求偏导：

$$\begin{aligned}
\nabla_{\vec x^*} Q
&= \frac{1}{2}\bigl(\mathbf A^H\mathbf A\vec x - \mathbf A^H\vec y\bigr)\\
&\quad + \frac{\lambda}{2}\operatorname{diag}\!\bigl(\vec w^{(t)}\bigr)\vec x = \vec 0.
\end{aligned}$$

两边消去 $\frac{1}{2}$ 并移项求解：

$$\begin{aligned}
Q\bigl(\vec x \mid \vec x^{(t)}\bigr)
&= \frac{1}{2}\|\mathbf A\vec x - \vec y\|_2^2\\
&\quad + \lambda\sum_{i=1}^N\Biggl[\sqrt{u_i^{(t)}}\\
&\qquad + \frac{\lvert x_i\rvert^2 - \lvert x_i^{(t)}\rvert^2}{2\sqrt{u_i^{(t)}}}\Biggr],\\
\vec x^{(t+1)}
&= \Bigl(\mathbf A^H\mathbf A + \lambda\operatorname{diag}\!\bigl(\vec w^{(t)}\bigr)\Bigr)^{-1}\mathbf A^H\vec y,\\
w_i^{(t)} &= \frac{1}{\sqrt{\lvert x_i^{(t)}\rvert^2 + \delta^2}}.
\end{aligned}\tag{18-11}$$

用一维手算例检验单步下降链：取 $J(x) = \frac{1}{2}(x - 2)^2 + \sqrt{x^2 + 1}$（对应 $A = 1, y = 2, \lambda = 1, \delta = 1$），从 $x^{(0)} = 0$ 出发（$u^{(0)} = 1,\ w^{(0)} = 1$，$J(0) = 3.0$）。按式(18-11)解 $(1 + 1)x^{(1)} = 2$ 得 $x^{(1)} = 1$，核验三值关系：$J(1) = 0.5 + \sqrt{2} \approx 1.9142 \le Q(1\mid 0) = 2.0 \le J(0) = 3.0$，严丝合缝。

这套“先按当前残差构造权重，再求解加权二次最小二乘”的交替重加权思路，同样支撑[第 7 章 §7.2](07_wpe-dereverberation.md#sec-7-2)的 WPE 盲去混响：WPE 在复高斯时变方差负对数似然下交替执行两步——给定各时频格点逆方差权重 $(\sigma^2_{k,\ell})^{-1}$ 求解线性预测滤波器 $\mathbf G$，再按新得到的去混响残差更新时变方差 $\sigma^2_{k,\ell} = \lvert E[k, \ell]\rvert^2$。与式(18-11)的 IRLS 相同，每次迭代都把棘手的非二次联合优化拆成容易求解的加权线性方程组。

将 MM 思想用于含隐变量的概率似然极大化便得到 EM 算法；由于它直接用到条件概率与复高斯似然，我们将其安排在下一节 **§18.5.1** 紧接着展开。

![图122 MM/IRLS 相切上界代理下降与 EM 相切下界 ELBO 上升的上下对偶几何](../figures/fig122_mm_em_duality_geometry.png)

读图 122 时，可把左右两幅子图当作“上下镜像”一起记忆：

- **子图 (a) MM / IRLS 上界代理单调下降**：在当前点 $\vec x^{(t)}$ 处构造紧贴原曲线上方的二次代理碗 $Q(\vec x\mid\vec x^{(t)}) \ge J(\vec x)$，每步跳至碗底确保原目标 $J(\vec x)$ 步步不升。
- **子图 (b) EM 证据下界 ELBO 单调上升**：下节 §18.5.1 的 EM 算法在边缘对数似然 $\ln p(\vec x; \theta)$ 下方构造相切下界，每步最大化下界确保对数似然单调抬升，与 MM 形成严格的上下对偶。

练习 [E00-12](00_math-foundations.md#e00-12) 同步核验了 NNLS 互补松弛条件与平滑 $\ell_1$ IRLS 的单调上界下降链。

---

<a name="sec-18-5"></a>

### 18.5 高阶统计推断：EM/IS-NMF、非高斯滤波、匈牙利指派与统计门控

本节集中整理多说话人分离、声源追踪与系统验收的四套高阶统计急救工具：散度与非负分解、非高斯先验与非线性/粒子/PHD 递推速查、组合指派与匈牙利算法，以及统计门控与多重检验校正（无线分布式图论生成树与谱半径收敛判据已归口至 [§18.3.4](#sec-18-3-4)）。

<a name="sec-18-5-1"></a>

#### 18.5.1 EM 算法、ELBO、KL / Itakura–Saito 散度与 IS-NMF

**（一）散度与非负分解：EM、ELBO 与 KL / IS 散度**

现在我们已具备概率密度与詹森不等式（式(18-9)），可以无跳步地推导盲源分离与空间混合模型的核心算法 **EM（期望最大化）**（[第 8 章 §8.3–§8.4](08_speech-separation.md#sec-8-3)）。当观测 $\vec x$ 伴随未知隐变量 $z$（如时频格点所属的说话人标签）时，直接最大化边缘对数似然 $\ln p(\vec x; \theta) = \ln\sum_z p(\vec x, z; \theta)$ 往往很困难，因为求和卡在对数内部。

引入任意隐变量分布 $q(z) \ge 0$（$\sum_z q(z) = 1$），把和式改写成期望形式并应用凹函数 $\ln$ 的詹森不等式（式(18-9)），得到**证据下界（ELBO）**：

$$\begin{aligned}
\ln p(\vec x; \theta)
&= \ln\sum_z q(z)\frac{p(\vec x, z; \theta)}{q(z)}\\
&\ge \sum_z q(z)\ln\frac{p(\vec x, z; \theta)}{q(z)}\\
&= \sum_z q(z)\ln\frac{p(z\mid\vec x;\theta)\,p(\vec x;\theta)}{q(z)}\\
&= \ln p(\vec x; \theta) - D_{\mathrm{KL}}\bigl(q(z)\,\|\,p(z\mid\vec x;\theta)\bigr).
\end{aligned}$$

其中 **Kullback–Leibler（KL）散度** $D_{\mathrm{KL}}(q \| p) = \sum_z q(z)\ln\frac{q(z)}{p(z)}$ 衡量两分布的差异。利用 $-\ln$ 严格凸与詹森不等式可得 $D_{\mathrm{KL}}(q \| p) = \sum_z q(z)\bigl(-\ln\frac{p(z)}{q(z)}\bigr) \ge -\ln\sum_z q(z)\frac{p(z)}{q(z)} = -\ln 1 = 0$，且等号当且仅当 $q(z) = p(z\mid\vec x;\theta)$ 时成立。

把上式中的证据下界记为 $\mathcal F(q, \theta) \triangleq \sum_z q(z)\ln p(\vec x, z; \theta) - \sum_z q(z)\ln q(z)$，后项为不依赖参数 $\theta$ 的分布熵。

于是 EM 算法自然拆为两步：**E 步**固定参数 $\theta^{(t)}$，令 $q^{(t)}(z) = p(z\mid\vec x;\theta^{(t)})$ 使 KL 散度归零、下界紧贴真实似然；**M 步**固定 $q^{(t)}(z)$，最大化期望完全对数似然 $Q(\theta\mid\theta^{(t)}) = \sum_z q^{(t)}(z)\ln p(\vec x, z; \theta)$ 更新 $\theta^{(t+1)}$。三步单调链严格对应图 122(b)（与图 122a 的 MM 上界构成精确上下对偶）：

$$\begin{aligned}
\ln p(\vec x; \theta^{(t+1)})
&\underbrace{\ge}_{\text{全局下界}} \mathcal F\bigl(q^{(t)}, \theta^{(t+1)}\bigr)\\
&\underbrace{\ge}_{\text{M 步极大化}} \mathcal F\bigl(q^{(t)}, \theta^{(t)}\bigr)
\underbrace{=}_{\text{E 步紧贴}} \ln p(\vec x; \theta^{(t)}).
\end{aligned}$$

在频谱非负矩阵分解（NMF / ILRMA）中，需用 $\hat{\mathbf V} = \mathbf W\mathbf H$ 近似非负观测功率谱 $\mathbf V$；本节沿用 NMF 文献习惯记作 $\mathbf W\mathbf H$，而在[第 8 章 §8.3](08_speech-separation.md#sec-8-3)与[附录 A](16_appendix-symbols-math.md)中为避开空间解混阵 $\mathbf W_f$，分别记为基矩阵 $\mathbf T_n$ 与激活矩阵 $\mathbf H_n$。

欧氏距离 $\frac{1}{2}(v - \hat v)^2$ 对绝对差敏感，会把拟合精力几乎全押在强能量低频上；广义 KL 散度 $v\ln(v/\hat v) - v + \hat v$ 居中。

相比之下，**Itakura–Saito（IS）散度** $D_{\mathrm{IS}}(v \| \hat v) = \frac{v}{\hat v} - \ln\frac{v}{\hat v} - 1 \ge 0$ 满足**严格尺度不变性** $D_{\mathrm{IS}}(\alpha v \| \alpha\hat v) = D_{\mathrm{IS}}(v \| \hat v)$（$\alpha > 0$），且在低估区间（$\hat v < v$）惩罚急剧变陡，能平等保护高频弱清擦音细节（见下文图 180a）。

下面推导假定观测功率 $v_{ft}>0$、模型方差 $\hat v_{ft}>0$，并用正数初始化因子。对比 [第 0 章 §0.5.1](00_math-foundations.md#sec-0-5-1) 与[急救卡 M-10](../deep-dives/math-toolbox.md#card-m10)中的标量复高斯负对数似然 $\ln\hat v + v/\hat v$，两者仅差与 $\hat v$ 无关的常数 $-\ln v - 1$，因此最小化 IS 散度等价于零均值复高斯谱模型的最大似然估计。当 $v=0$ 且 $\hat v>0$ 时，负对数似然仍为 $\ln\hat v$，IS 散度却趋于正无穷；处理含零功率观测时可直接用高斯似然，若设正下限则须按修改后的观测解释目标值。

**IS-NMF 辅助函数与乘性更新的零跳步四步推导**

记当前迭代重构谱 $\hat v_{ft}^{(r)} = \sum_k W_{fk}H_{kt}^{(r)}$ 与归一化分量占比 $\alpha_{fkt} \triangleq \frac{W_{fk}H_{kt}^{(r)}}{\hat v_{ft}^{(r)}} > 0$（满足 $\sum_k \alpha_{fkt} = 1$）。固定 $\mathbf W$ 更新 $\mathbf H$ 时，对目标 $\sum_{f,t}\bigl(\frac{v_{ft}}{\hat v_{ft}} + \ln\hat v_{ft}\bigr)$ 构造上界代理：

1. **凸项 $1/\hat v_{ft}$ 的詹森不等式显式代入**：函数 $\varphi(u) = 1/u$ 在 $(0, \infty)$ 严格凸（二阶导 $2/u^3 > 0$）。先把 $\hat v_{ft} = \sum_k \alpha_{fkt}\bigl(\frac{W_{fk}H_{kt}}{\alpha_{fkt}}\bigr)$ 写成凸组合，再套用式(18-9)并把 $\alpha_{fkt}$ 完整代回。之所以特意选当前分量占比 $\alpha_{fkt}$ 作权重，既因为权重之和为 $1$ 才能套用詹森不等式把分母中的求和拆开，更因为当 $H_{kt} = H_{kt}^{(r)}$ 时括号内每一项 $\frac{W_{fk}H_{kt}^{(r)}}{\alpha_{fkt}}$ 恰好全等于同一常数 $\hat v_{ft}^{(r)}$，保证詹森不等式在切点精确取等、让代理曲线与原函数严丝合缝地相切：

   $$\begin{aligned}
   \frac{1}{\hat v_{ft}}
   &= \varphi\!\left(\sum_k \alpha_{fkt}\,\frac{W_{fk}H_{kt}}{\alpha_{fkt}}\right)
   \le \sum_k \alpha_{fkt}\,\varphi\!\left(\frac{W_{fk}H_{kt}}{\alpha_{fkt}}\right)\\
   &= \sum_k \frac{\alpha_{fkt}^2}{W_{fk}H_{kt}}
   = \sum_k \frac{1}{W_{fk}H_{kt}}\left(\frac{W_{fk}H_{kt}^{(r)}}{\hat v_{ft}^{(r)}}\right)^2\\
   &= \sum_k \frac{W_{fk}\bigl(H_{kt}^{(r)}\bigr)^2}{\bigl(\hat v_{ft}^{(r)}\bigr)^2 H_{kt}}.
   \end{aligned}$$

   检验切点相切性：令 $H_{kt} = H_{kt}^{(r)}$，右端恰好收束为 $\frac{1}{(\hat v_{ft}^{(r)})^2}\sum_k W_{fk}H_{kt}^{(r)} = \frac{1}{\hat v_{ft}^{(r)}}$，与左端相等。

2. **凹项 $\ln\hat v_{ft}$ 的一阶切线上界**：因 $\ln$ 在正轴严格凹，任意点处曲线恒在切线下方：

   $$\ln\hat v_{ft} \le \ln\hat v_{ft}^{(r)} + \frac{\hat v_{ft} - \hat v_{ft}^{(r)}}{\hat v_{ft}^{(r)}}
   = \sum_k \frac{W_{fk}}{\hat v_{ft}^{(r)}}H_{kt} + \text{const}.$$

3. **汇总为逐元素可分离代理函数**：两项乘以 $v_{ft}$ 并对全部频率 $f$ 求和后，各激活元 $H_{kt}$ 彻底解耦，写作 $Q(H_{kt}\mid\mathbf H^{(r)}) = \frac{c_1}{H_{kt}} + c_2 H_{kt} + \text{const}$，其中：

   $$\begin{aligned}
   c_1 &= \bigl(H_{kt}^{(r)}\bigr)^2\sum_f W_{fk}\frac{v_{ft}}{\bigl(\hat v_{ft}^{(r)}\bigr)^2},\\
   c_2 &= \sum_f \frac{W_{fk}}{\hat v_{ft}^{(r)}}.
   \end{aligned}$$

4. **求驻点与矩阵转置过渡**：令 $\frac{\partial Q}{\partial H_{kt}} = -\frac{c_1}{H_{kt}^2} + c_2 = 0$ 解出 $H_{kt}^{(r+1)} = \sqrt{c_1/c_2}$：

   $$H_{kt}^{(r+1)} = H_{kt}^{(r)}\sqrt{\frac{\sum_f W_{fk}\bigl(\hat v_{ft}^{(r)}\bigr)^{-2} v_{ft}}{\sum_f W_{fk}\bigl(\hat v_{ft}^{(r)}\bigr)^{-1}}}.$$

   注意求和下标 $f$ 落在 $W_{fk}$ 的第一维上：利用转置定义 $(\mathbf W^\top)_{kf} = W_{fk}$，对任意矩阵 $\mathbf A$ 恒有 $\sum_f W_{fk}A_{ft} = \sum_f (\mathbf W^\top)_{kf}A_{ft} = (\mathbf W^\top\mathbf A)_{kt}$。分别将分子的 $\hat{\mathbf V}^{\odot(-2)} \odot \mathbf V$ 与分母的 $\hat{\mathbf V}^{\odot(-1)}$ 代入 $\mathbf A$，便得到式(18-12)末行的矩阵乘性更新法则（原始证明见 Févotte & Idier 2011 与[第 8 章式(8-12)](08_speech-separation.md#sec-8-3)）：

$$\begin{aligned}
D_{\mathrm{KL}}(q \| p) &= \sum_i q_i\ln\frac{q_i}{p_i} \ge 0,\\
D_{\mathrm{IS}}(v \| \hat v) &= \frac{v}{\hat v} - \ln\frac{v}{\hat v} - 1 \ge 0,\\
\mathbf H &\leftarrow \mathbf H\\
&\quad \odot \left(\frac{\mathbf W^\top\bigl(\hat{\mathbf V}^{\odot(-2)} \odot \mathbf V\bigr)}{\mathbf W^\top\hat{\mathbf V}^{\odot(-1)}}\right)^{\odot(1/2)},\\
\hat{\mathbf V} &\triangleq \mathbf W\mathbf H.
\end{aligned}\tag{18-12}$$

**极小手算验证（单步 IS-NMF 严格下降）。** 取两频点观测 $\mathbf V = [4, 1]^\top$、固定字典 $\mathbf W = \begin{bmatrix}1 & 2\\ 2 & 1\end{bmatrix}$ 与初值 $\mathbf H^{(0)} = [1, 1]^\top$，得 $\hat{\mathbf V}^{(0)} = [3, 3]^\top$，初始总 IS 散度 $D_{\mathrm{IS}}^{(0)} \approx 0.4776$。

按式(18-12)计算分子 $\mathbf W^\top[4/9, 1/9]^\top = [2/3, 1]^\top$ 与分母 $\mathbf W^\top[1/3, 1/3]^\top = [1, 1]^\top$，更新得 $\mathbf H^{(1)} = [\sqrt{2/3},\ 1]^\top \approx [0.8165,\ 1.0000]^\top$；重构谱变为 $[2.8165, 2.6330]^\top$，单步散度即降至 $D_{\mathrm{IS}}^{(1)} \approx 0.4173$。

<a name="sec-18-5-2"></a>

#### 18.5.2 声学非高斯先验、离散马尔可夫链与粒子滤波（PF / PHD）

**（二）重尾分布与声学稀疏先验**

高斯分布虽然解析方便，但等方差下它在零点过于平缓、尾部衰减太快，无法刻画语音时频图“绝大多数格点接近静默、少数谐波格点突发高能”的稀疏特性。更重要的是，多维独立标准高斯分布 $p(\vec s) \propto \exp(-\|\vec s\|_2^2/2)$ 的等高线是圆球，对任意正交旋转 $\mathbf Q\vec s$ 完全不变，因此纯高斯盲源分离无法唯一锁定独立声源方向。

将高斯密度推广到一维广义高斯分布（GGD）$p(x) \propto \exp\bigl(-\lvert x/a\rvert^\beta\bigr)$（等方差 $\sigma^2 = 1$）：$\beta = 2$ 退化为高斯分布，$\beta = 1$ 为拉普拉斯分布，而 $\beta < 1$（如 $\beta = 0.65$）的超高斯分布同时具备“零点更尖、尾部更重”两个特征（见图 180b）。二维等高线从圆形变为向坐标轴收拢的菱形与星形，旋转后会改变联合密度，从而打破了高斯旋转模糊。全书在分离与追踪中主要使用以下四类非高斯与计数分布（[第 8 章 §8.3–§8.4](08_speech-separation.md#sec-8-3)、[第 9 章](09_source-tracking.md)、[第 15 章](15_target-extraction-diarization.md)）：

- **超高斯球对称拉普拉斯先验**：$p(\vec s) \propto \exp(-\|\vec s\|_2/\sigma)$，以跨频欧氏范数把同一说话人的多频谐波绑定在一起，是 AuxIVA 消除频率排列歧义的关键。
- **复角中心高斯（cACG）分布**：定义在单位超球面归一化观测 $\tilde{\vec z} = \vec z / \|\vec z\|_2$ 上，$p(\tilde{\vec z}; \mathbf B) = \frac{(M-1)!}{2\pi^M\det\mathbf B}(\tilde{\vec z}^H\mathbf B^{-1}\tilde{\vec z})^{-M}$，先剥离绝对音量只保留多麦空间方向指纹，专用于 cACGMM / GSS 聚类。
- **伯努利与泊松离散计数分布**：单帧声源是否活跃或被检测到用**伯努利分布** $\mathrm{Bern}(p)$（均值 $p$，方差 $p(1-p)$）；单帧突发新声源数或杂波虚警数用**泊松分布** $\mathrm{Pois}(\lambda)$（均值与方差同为 $\lambda$）。
- **离散马尔可夫链与平稳分布**：一阶齐次链满足无后效性 $P(q_t = j \mid q_{t-1} = i, q_{t-2}, \ldots) = P_{ij}$，行随机转移矩阵 $\mathbf P \in \mathbb{R}^{K\times K}$ 满足 $P_{ij} \ge 0$ 且每行和为 $1$，状态分布按 $\vec\pi_t^\top = \vec\pi_{t-1}^\top\mathbf P$ 演化，平稳分布满足：

$$\begin{aligned}
\sum_{j=1}^K P_{ij} &= 1\quad(P_{ij}\ge 0),\qquad
\vec\pi_\infty^\top\mathbf P = \vec\pi_\infty^\top,\\
\pi_{t,j} &= \sum_{i=1}^K \pi_{t-1,i} P_{ij}.
\end{aligned}\tag{18-13}$$

用 $2\times 2$ 语音活跃/静音两态链核对：设活跃转静音概率 $P_{12} = 0.2$（保持 $0.8$）、静音转活跃概率 $P_{21} = 0.3$（保持 $0.7$）：

$$\mathbf P = \begin{bmatrix}0.8 & 0.2\\ 0.3 & 0.7\end{bmatrix}.$$

由细致平衡 $0.2\pi_1 = 0.3\pi_2$ 与归一条件 $\pi_1 + \pi_2 = 1$，解得平稳活跃占比 $\vec\pi_\infty = [0.6, 0.4]^\top$（第 9 章 IMM 交互多模型追踪即据此融合匀速与机动两套模型）。

**（三）EKF / UKF / PF / vMF / PHD 五张核心递推速查卡**

当追踪系统在极坐标 $(r,\theta)$ 与笛卡尔坐标 $(x,y)=(r\cos\theta, r\sin\theta)$ 之间转换，或用 $\operatorname{atan2}$ 计算方位角观测时，高斯椭球会弯成非对称弯月形（见图 180c）。下表与递推式集中整理[第 9 章 §9.2–§9.3](09_source-tracking.md#sec-9-2)高频调用的五类非线性/方向/多目标滤波核心方程（与[急救卡 M-17](../deep-dives/math-toolbox.md#card-m17)合龙）：

1. **扩展卡尔曼滤波（EKF）**：对非线性转移 $\vec x_t=f(\vec x_{t-1})+\vec w_t$ 与观测 $\vec z_t=h(\vec x_t)+\vec v_t$，在当前估计处求一阶雅可比 $\mathbf F_t=\left.\frac{\partial f}{\partial\vec x}\right|_{\hat{\vec x}_{t-1}}$、$\mathbf H_t=\left.\frac{\partial h}{\partial\vec x}\right|_{\hat{\vec x}_{t|t-1}}$，按两步递推：
    - 预测：$\hat{\vec x}_{t|t-1}=f(\hat{\vec x}_{t-1})$，$\mathbf P_{t|t-1}=\mathbf F_t\mathbf P_{t-1}\mathbf F_t^\top+\mathbf Q$；
    - 更新：$\mathbf S_t=\mathbf H_t\mathbf P_{t|t-1}\mathbf H_t^\top+\mathbf R$，$\mathbf K_t=\mathbf P_{t|t-1}\mathbf H_t^\top\mathbf S_t^{-1}$，$\hat{\vec x}_t=\hat{\vec x}_{t|t-1}+\mathbf K_t\bigl(\vec z_t-h(\hat{\vec x}_{t|t-1})\bigr)$，$\mathbf P_t=(\mathbf I-\mathbf K_t\mathbf H_t)\mathbf P_{t|t-1}$。强非线性大方差下切线线性化易偏移重心。
2. **无迹卡尔曼滤波（UKF）**：借 Cholesky 分解 $\mathbf P=\mathbf L\mathbf L^\top$ 在 $d_x$ 维状态空间构造 $2d_x+1$ 个确定性 Sigma 点：$\mathcal X^{(0)}=\hat{\vec x}$、$\mathcal X^{(i)}=\hat{\vec x}+\sqrt{d_x+\lambda_{\mathrm u}}\,[\mathbf L]_{:,i}$、$\mathcal X^{(d_x+i)}=\hat{\vec x}-\sqrt{d_x+\lambda_{\mathrm u}}\,[\mathbf L]_{:,i}$（$i=1,\dots,d_x$）。让每个 Sigma 点直接穿过 $f(\cdot)$ 与 $h(\cdot)$ 后按权加权重构均值、协方差与互协方差，无需手推雅可比即可达二阶精度。
3. **粒子滤波（PF / SIR 序贯重要性重采样）**：维护 $N_p$ 个带权随机样本 $\{\vec s_t^{(i)}, w_t^{(i)}\}$（$\sum_i w_t^{(i)}=1$）：每帧按转移先验采样 $\vec s_t^{(i)}\sim p(\cdot\mid\vec s_{t-1}^{(i)})$，按观测似然更新权重 $\tilde w_t^{(i)}=w_{t-1}^{(i)}p(\vec z_t\mid\vec s_t^{(i)})$ 并归一化。当式(18-14)的有效样本数 $N_{\mathrm{eff}}$ 低于门限（如 $N_p/2$）时执行系统重采样并重置等权 $1/N_p$；例如三粒子权重退化为 $[0.90, 0.05, 0.05]$ 时，$N_{\mathrm{eff}}\approx 1.23$ 触发重采样。
4. **球面方向分布（vMF）**：三维单位球面上的 von Mises–Fisher 密度为 $p(\vec u;\vec\mu,\kappa_{\mathrm{vMF}})=\frac{\kappa_{\mathrm{vMF}}}{4\pi\sinh\kappa_{\mathrm{vMF}}}e^{\kappa_{\mathrm{vMF}}\vec\mu^\top\vec u}$（$\|\vec\mu\|_2=1$），期望方向模长 $A_3(\kappa_{\mathrm{vMF}})=\coth\kappa_{\mathrm{vMF}}-1/\kappa_{\mathrm{vMF}}$。多帧或多阵融合时，自然参数直接闭合相加：$\kappa_{\mathrm{post}}\vec\mu_{\mathrm{post}}=\kappa_1\vec\mu_1+\kappa_2\vec\mu_2$，天然免疫极点与 $\pm 180^\circ$ 接缝跳变。
5. **多目标随机有限集（PHD 强度递推）**：声源数动态增减时，直接演化非负一阶矩强度函数 $D_t(\vec x)$（区域积分即期望目标数，见式(18-14)）：
    - 预测：$D_{t|t-1}(\vec x)=\gamma_t(\vec x)+\int p_S(\vec\xi)f_t(\vec x\mid\vec\xi)D_{t-1}(\vec\xi)\,\mathrm d\vec\xi$（新生强度加存活转移）；
    - 更新：$D_t(\vec x)=[1-p_D(\vec x)]D_{t|t-1}(\vec x)+\sum_{\vec z\in Z_t}\frac{p_D(\vec x)g_t(\vec z\mid\vec x)D_{t|t-1}(\vec x)}{\kappa_t(\vec z)+\int p_D(\vec\xi)g_t(\vec z\mid\vec\xi)D_{t|t-1}(\vec\xi)\,\mathrm d\vec\xi}$（漏检留存加逐条观测归一加权，单格手算例见[附录 B §17.5](17_appendix-guide.md#sec-17-5)）。

圆周方位角差值须按式(18-14)折叠到 $[-180^\circ, 180^\circ)$，避免把 $+179^\circ$ 与 $-179^\circ$ 错算成差 $358^\circ$：

$$\begin{aligned}
\operatorname{wrap}_{180}(\Delta\theta) &= \bigl((\Delta\theta + 180^\circ)\bmod 360^\circ\bigr) - 180^\circ,\\
N_{\mathrm{eff}} &= \frac{1}{\sum_{i=1}^{N_p} \bigl(w_t^{(i)}\bigr)^2},\\
\mathbb{E}\bigl[\lvert X_t \cap A\rvert\bigr] &= \int_A D_t(\vec x)\,\mathrm{d}\vec x.
\end{aligned}\tag{18-14}$$

<a name="sec-18-5-3"></a>

#### 18.5.3 置换不变二分图匈牙利最优指派

**（四）组合指派、线性规划强对偶与匈牙利算法完整示范**

在多说话人 PIT 训练（[第 8 章 §8.1](08_speech-separation.md#sec-8-1)）、DER 评测（[第 15 章 §15.4](15_target-extraction-diarization.md#sec-15-4)）与多轨 GNN 数据关联（[第 9 章 §9.3](09_source-tracking.md#sec-9-3)）中，给定 $K\times K$ 代价矩阵 $\mathbf C = [C_{ij}]$（数学下标 $1 \le i, j \le K$；Python 数组返回 0-based 时对应减 $1$），需要在全部 $K!$ 个双射置换 $\pi \in \mathcal S_K$ 中找最小总代价。其线性规划松弛与对偶势向量 $(\vec u, \vec v) \in \mathbb{R}^K \times \mathbb{R}^K$ 满足**强对偶定理**：

$$\begin{aligned}
&\min_{\pi \in \mathcal S_K}\sum_{i=1}^K C_{i,\pi(i)}\\
&\quad = \max_{\vec u, \vec v \in \mathbb{R}^K}\left(\sum_{i=1}^K u_i + \sum_{j=1}^K v_j\right)\\
&\quad\text{s.t.}\quad u_i + v_j \le C_{ij}\quad(\forall\,i, j).
\end{aligned}\tag{18-15}$$

为什么对偶势能锁定全局最优？对任意满足约化代价 $\tilde C_{ij} = C_{ij} - u_i - v_j \ge 0$ 的对偶势，任何置换 $\pi$ 的总代价都满足 $\sum_i C_{i,\pi(i)} = \sum_i u_i + \sum_j v_j + \sum_i \tilde C_{i,\pi(i)} \ge \sum_i u_i + \sum_j v_j$。因此只要找到一组置换，使其选中的 $K$ 条边全落在**零约化代价元**（$\tilde C_{i,\pi(i)} = 0$）上，对偶间隙为零，就严格证明了它是全局最优。

**匈牙利（Kuhn–Munkres）算法**重复执行行列归约与零边覆盖增广，至多 $O(K^3)$ 步必然终止。下面用一组 $3\times 3$ 代价矩阵完整手算示范全部四个阶段（行减 → 列减 → 最少线覆盖 → 增量 $\delta$ 增广）：

$$\mathbf C = \begin{bmatrix}2 & 4 & 7\\ 3 & 9 & 8\\ 8 & 4 & 5\end{bmatrix}.$$

若用局部贪心法，先抢全局最小元 $C_{11} = 2$，再抢 $C_{32} = 4$，第 $2$ 行被迫承受 $C_{23} = 8$，总代价高达 $2 + 4 + 8 = 14$。改用匈牙利算法按四步推进：

1. **行归约**：各行减去行最小值 $\vec u^{(0)} = [2, 3, 4]^\top$，得 $\tilde{\mathbf C}^{(1)}$。
2. **列归约**：再将各列减去列最小值 $\vec v^{(0)} = [0, 0, 1]^\top$，得 $\tilde{\mathbf C}^{(2)}$：

   $$\tilde{\mathbf C}^{(1)} = \begin{bmatrix}0 & 2 & 5\\ 0 & 6 & 5\\ 4 & 0 & 1\end{bmatrix}
   \;\longrightarrow\;
   \tilde{\mathbf C}^{(2)} = \begin{bmatrix}0 & 2 & 4\\ 0 & 6 & 4\\ 4 & 0 & 0\end{bmatrix}.$$

3. **最少线覆盖检验**：$\tilde{\mathbf C}^{(2)}$ 的全部零元位于 $(1,1), (2,1), (3,2), (3,3)$。由于第 $1, 2$ 行的零元都挤在第 $1$ 列，最多只能挑出 $2$ 个独立零元；只需用**第 $1$ 列与第 $3$ 行**共 $2$ 条线（$< 3$）即可盖住全部零，尚未收敛。
4. **对偶势调整与增广**：在未被线覆盖的 $2\times 2$ 子块 $\begin{bmatrix}2 & 4\\ 6 & 4\end{bmatrix}$（第 $1, 2$ 行与第 $2, 3$ 列）中取最小元 $\delta = 2$。把未覆盖行势 $u_1, u_2$ 加 $2$、已覆盖列势 $v_1$ 减 $2$，得到新对偶势 $\vec u = [4, 5, 4]^\top$ 与 $\vec v = [-2, 0, 1]^\top$。按 $\tilde C_{ij} = C_{ij} - u_i - v_j$ 核对矩阵中四类格子的变化：未覆盖行且未覆盖列的格子减去 $\delta$；仅被一条覆盖行或仅被一条覆盖列盖住的格子保持不变；同时被覆盖行与覆盖列双重盖住的交叉点（此处为 $(3, 1)$）加上 $\delta$：

   $$\tilde{\mathbf C}^{(3)} = \mathbf C - \bigl(\vec u\vec 1^\top + \vec 1\vec v^\top\bigr)
   = \begin{bmatrix}0 & 0 & 2\\ 0 & 4 & 2\\ 6 & 0 & 0\end{bmatrix} \ge \mathbf 0.$$

   这一操作保证有限步终止：由于 $\delta > 0$ 是未覆盖子块的最小值，所有约化代价保持非负且未覆盖区至少新增 $1$ 个零元，原有独立匹配零元不受破坏，至多 $O(K^3)$ 步必达满匹配。

   回到本例，新出现的零元 $(1, 2)$ 打通了 $3$ 条独立零边 $(1\mapsto 2,\ 2\mapsto 1,\ 3\mapsto 3)$：总代价 $4 + 3 + 5 = 12$，对偶目标 $(4+5+4) + (-2+0+1) = 12$，对偶间隙严格为零，比贪心法（$14$）净省 $2$（另见 [E00-15](00_math-foundations.md#e00-15)）。

![图180 高阶统计与指派全景：散度曲线、语音重尾分布、非线性滤波与匈牙利匹配](../figures/fig180_is_div_heavy_tail_hungarian.png)

读图 180 时，可将四幅子图与本节四个统计模块一一对应：

- **子图 (a) 欧氏 / KL / Itakura–Saito 散度**：横轴为模型估计功率 $\hat v$（真值 $v = 1$）。当 $\hat v < 1$（低估）时，IS 散度曲线骤然拉高，迫使模型保护高频弱能量成分。
- **子图 (b) 高斯 vs 语音重尾分布**：等方差 $\sigma^2 = 1$ 下，拉普拉斯（$\beta = 1$）与超高斯 GGD（$\beta = 0.65$）呈现更尖零峰与更厚尾部，为 AuxIVA 打破高斯旋转模糊提供统计支点。
- **子图 (c) 非线性变换：EKF vs UKF vs PF**：面对极坐标转笛卡尔坐标的弯月形粒子云，EKF 切线椭圆发生明显偏移，UKF 借 Sigma 点更贴合重心与主轴，PF 粒子集完整刻画弯曲后验。
- **子图 (d) $3\times 3$ 代价矩阵匈牙利最优指派**：直接对应上文手算代价矩阵 $\mathbf C$（三行依次为 $(2, 4, 7)$、$(3, 9, 8)$ 与 $(8, 4, 5)$）——绿色实框标出匈牙利全局最优映射 $(1\mapsto 2,\ 2\mapsto 1,\ 3\mapsto 3)$，总代价 $4+3+5=12$；红色虚框标出先抢 $C_{11}=2$、再抢 $C_{32}=4$ 后被迫落入 $C_{23}=8$ 的贪心陷阱，总代价 $14$。

<a name="sec-18-5-4"></a>

#### 18.5.4 统计置信区间、马氏距离 $\chi^2$ 门控与多重检验校正

**（五）统计门控与验收置信界**

在追踪异常值剔除（[第 9 章 §9.2](09_source-tracking.md#sec-9-2)）与系统级压测验收（[第 11 章 §11.5](11_selection-guide.md#sec-11-5)）中，不能仅靠单次样本点估下结论，需要配备四套统计检验工具（无线分布式阵列的图论生成树与迭代谱半径判据见 [§18.3.4](#sec-18-3-4)）：

1. **马氏距离与 $\chi^2_m$ 门控（NIS）**：对卡尔曼观测新息 $\vec\nu_t \sim \mathcal N(\vec 0, \mathbf S_t)$（$\vec\nu_t \in \mathbb{R}^m$），按 [第 0 章 §0.2.5](00_math-foundations.md#sec-0-2-5) 用 $\mathbf S_t^{-1/2}$ 白化得 $\tilde{\vec\nu}_t = \mathbf S_t^{-1/2}\vec\nu_t \sim \mathcal N(\vec 0, \mathbf I_m)$。其欧氏范数平方即**马氏距离平方**（归一化新息平方 NIS）$d_t^2 = \vec\nu_t^\top\mathbf S_t^{-1}\vec\nu_t = \sum_{i=1}^m \tilde\nu_{t,i}^2$——作为 $m$ 个独立标准正态的平方和，它服从自由度为 $m$ 的**卡方分布 $\chi^2_m$**。设定 $95\%$ 门限（$m = 1$ 取 $3.84$，$m = 2$ 取 $5.99$，$m = 3$ 取 $7.81$），若 $d_t^2 > \gamma_G$ 则拒收观测；同时须知即便模型完全正确，$95\%$ 门限仍会正常拒收约 $5\%$ 的观测。
2. **二项零失误置信上界**：在 $n$ 次独立伯努利测试中发生 $k = 0$ 次失误，若真实失误率为 $p$，全通过概率为 $(1 - p)^n$。令 $(1 - p_U)^n = \alpha$ 解得单侧 $(1-\alpha)$ 精确置信上界 $p_U = 1 - \alpha^{1/n}$。例如要以 $95\%$ 置信度保证失误率低于 $1\%$，至少需要 $n = 299$ 次全通过（此时上界降至 $0.997\% < 1\%$）。
3. **Wilson 得分置信区间**：对一般失误数 $k \ge 0$（经验率 $\hat p = k/n$），记 $z = \Phi^{-1}(1 - \alpha/2)$ 为标准正态双侧分位数（$95\%$ 取 $z \approx 1.96$、$99\%$ 取 $z \approx 2.58$）。**Wilson 得分置信区间**在分母保留未知真实方差 $p(1-p)/n$，解一元二次方程避免 $k=0$ 时区间坍缩为零（如 $k=0, n=20, z=1.96$ 得 $[0, 16.1\%]$）；正式有限样本发版仍应优先用精确二项界。
4. **Bonferroni 多重检验校正**：同时验收 $K$ 个指标时，由 Boole 并集上界 $P\!\bigl(\bigcup_{i=1}^K E_i\bigr) \le \sum_{i=1}^K P(E_i)$ 可知，将单项显著性收紧为 $\alpha_i = \alpha / K$，即可不依赖指标独立性假设保证全族错误率不超过 $\alpha$：

$$\begin{aligned}
d_t^2 &= \vec\nu_t^\top\mathbf S_t^{-1}\vec\nu_t \sim \chi^2_m,\\
p_U(k=0) &= 1 - \alpha^{1/n},\\
P\!\left(\bigcup_{i=1}^K E_i\right) &\le \sum_{i=1}^K P(E_i),\\
p_{\mathrm{Wilson}} &= \frac{1}{1 + z^2/n}\Biggl(\hat p + \frac{z^2}{2n}\\
&\quad \pm z\sqrt{\frac{\hat p(1-\hat p)}{n} + \frac{z^2}{4n^2}}\Biggr).
\end{aligned}\tag{18-16}$$

---

<a name="sec-18-6"></a>

### 18.6 特殊函数、刚性球边界与球谐函数展开

<a name="sec-18-6-1"></a>

#### 18.6.1 柱贝塞尔函数 $J_n(x)$、二维扩散相干与 Jacobi–Anger 展开

如果噪声并非从整个三维球面均匀入射，而是只局限在二维水平面（$\vartheta = \pi/2$）内沿圆周 $\alpha \in [0, 2\pi)$ 均匀入射（例如贴近地面的交通或水平人群噪声），记 $d_{\parallel}=\sqrt{(x_1-x_2)^2+(y_1-y_2)^2}$ 为麦克风间距在水平面上的投影长度，若投影非零，以该投影方向为方位角零点。

球面积分退化为圆周平均 $\gamma_{\mathrm{2D}}(f) = \frac{1}{2\pi}\int_0^{2\pi} e^{\mathrm{j}\kappa d_{\parallel}\cos\alpha}\,\mathrm{d}\alpha$。这一积分正是零阶**第一类柱贝塞尔函数** $J_0(\kappa d_{\parallel})$。等高时投影长度就是实际间距；纯竖直基线的 $d_{\parallel}=0$，所有水平来波在两麦上同相，相干系数为 $1$。

一般非负整数阶 $n \in \mathbb{Z}_{\ge 0}$ 的柱贝塞尔函数 $J_n(x)$ 由收敛幂级数、积分表示及三项递推关系确定（负整数阶满足 $J_{-n}(x) = (-1)^n J_n(x)$）：

$$\begin{aligned}
J_n(x) &= \sum_{m=0}^{\infty}\frac{(-1)^m}{m!(n+m)!}\left(\frac{x}{2}\right)^{2m+n}\\
&= \frac{1}{\pi}\int_0^\pi \cos(n\alpha - x\sin\alpha)\,\mathrm{d}\alpha,\\
J_{n-1}(x) + J_{n+1}(x) &= \frac{2n}{x}J_n(x).
\end{aligned}\tag{18-17}$$

展开零阶幂级数前几项得 $J_0(x) = 1 - \frac{x^2}{4} + \frac{x^4}{64} - \cdots$，可见它在原点取 $1$，随后像振幅缓慢衰减的余弦波一样在零轴上下振荡。需要注意三维与二维扩散场的首零点差异：$J_0(x)$ 的首个零点落在 $x \approx 2.4048$，早于三维 $\operatorname{sinc}$ 函数的首零点 $\pi \approx 3.1416$，建模时不能将两者混用。

再考察半径为 $r$ 的圆周上平面波相位核 $f(\phi) = e^{\mathrm{j}\kappa r\cos\phi}$（$\phi = \alpha - \alpha_s$）。它是关于 $\phi$ 的 $2\pi$ 周期光滑函数，可展成傅里叶级数 $\sum_{m=-\infty}^{\infty} c_m e^{\mathrm{j}m\phi}$。

计算第 $m$ 阶系数 $c_m = \frac{1}{2\pi}\int_{-\pi}^{\pi} e^{\mathrm{j}\kappa r\cos\phi}e^{-\mathrm{j}m\phi}\,\mathrm{d}\phi$ 时，作代换 $\phi = \beta - \pi/2$：于是 $\cos\phi = \sin\beta$，且 $e^{-\mathrm{j}m\phi} = e^{\mathrm{j}m\pi/2}e^{-\mathrm{j}m\beta} = \mathrm{j}^m e^{-\mathrm{j}m\beta}$，积分化为式(18-17)对应的形式：

$$c_m = \frac{\mathrm{j}^m}{2\pi}\int_{-\pi}^{\pi} e^{\mathrm{j}(\kappa r\sin\beta - m\beta)}\,\mathrm{d}\beta = \mathrm{j}^m J_m(\kappa r).$$

由此得到圆阵模态波束基石——**Jacobi–Anger 平面波展开恒等式**：

$$e^{\mathrm{j}\kappa r\cos(\alpha - \alpha_s)}
= \sum_{m=-\infty}^{\infty}\mathrm{j}^m\,J_m(\kappa r)\,e^{\mathrm{j}m(\alpha - \alpha_s)}.\tag{18-18}$$

当模态阶数超过 $\lvert m\rvert > \lceil e\kappa r / 2\rceil$ 后，$\lvert J_m(\kappa r)\rvert$ 随阶数呈超指数衰减，因此连续圆周声场只需有限阶圆谐模态就能高精度截断表示。

<a name="sec-18-6-2"></a>

#### 18.6.2 亥姆霍兹方程、球贝塞尔/汉克尔函数与刚性球去零陷证明

空气中三维小振幅声压 $p(\vec r, t)$ 服从线性波动方程 $\nabla^2 p - \frac{1}{c^2}\frac{\partial^2 p}{\partial t^2} = 0$，其中拉普拉斯算子 $\nabla^2 = \frac{\partial^2}{\partial x^2} + \frac{\partial^2}{\partial y^2} + \frac{\partial^2}{\partial z^2}$。

代入单频简谐时间因子 $p(\vec r, t) = p(\vec r)e^{+\mathrm{j}\omega t}$（$\omega = 2\pi f = \kappa c$），对时间求二阶偏导拉出 $-\omega^2$，化为频域**亥姆霍兹（Helmholtz）方程** $(\nabla^2 + \kappa^2)p(\vec r) = 0$。

在球坐标 $(r, \vartheta, \alpha)$ 下写出球面拉普拉斯算子并作**分离变量** $p(r, \vartheta, \alpha) = R_l(r)Y_l^m(\vartheta, \alpha)$（全书统一以 $l \ge 0$ 记球贝塞尔与球谐阶次，与第 5 章、第 14 章及附录 A 保持一致）。角度部分贡献特征值 $-l(l+1)$——好比一维振弦上的空间波数平方 $k_n^2$，刻画球面驻波在角度方向的起伏密度，阶次 $l$ 越高，球面波瓣节线越密，径向方程里对应的离心势垒 $l(l+1)/r^2$ 也越强——从而分离出径向常微分方程：

$$\begin{aligned}
&\frac{\mathrm{d}}{\mathrm{d}r}\!\left(r^2\frac{\mathrm{d}R_l}{\mathrm{d}r}\right)\\
&\quad + \bigl[\kappa^2 r^2 - l(l+1)\bigr]R_l(r) = 0.
\end{aligned}$$

它的两个线性无关解分别是**第一类球贝塞尔函数** $j_l(x) = \sqrt{\frac{\pi}{2x}}J_{l+1/2}(x)$（原点有限，对应自由空间内各方向波叠加而成的驻波）与**第二类球贝塞尔函数** $y_l(x)$（原点奇异解）。正如同欧拉公式把正弦和余弦拼成复指数行波，把实部的 $j_l$ 与虚部的 $-y_l$ 组合，便得到向外辐射的行波解——**第二类球汉克尔函数** $h_l^{(2)}(x) = j_l(x) - \mathrm{j}y_l(x)$，用来描述声波撞到刚性球面后向外散开的散射波：

$$\begin{aligned}
&\biggl[\frac{1}{r^2}\frac{\partial}{\partial r}\!\left(r^2\frac{\partial}{\partial r}\right)\\
&\quad + \frac{1}{r^2\sin\vartheta}\frac{\partial}{\partial\vartheta}\!\left(\sin\vartheta\frac{\partial}{\partial\vartheta}\right)\\
&\quad + \frac{1}{r^2\sin^2\vartheta}\frac{\partial^2}{\partial\alpha^2} + \kappa^2\biggr] p = 0,\\
&j_0(x) = \frac{\sin x}{x},\qquad y_0(x) = -\frac{\cos x}{x},\\
&j_1(x) = \frac{\sin x}{x^2} - \frac{\cos x}{x},\qquad
y_1(x) = -\frac{\cos x}{x^2} - \frac{\sin x}{x}.
\end{aligned}\tag{18-19}$$

核对零阶 $h_0^{(2)}(\kappa r)$ 为什么代表**向外传播的球面波**：将 $j_0, y_0$ 代入并乘回时间因子 $e^{+\mathrm{j}\omega t}$，得：

$$\begin{aligned}
h_0^{(2)}(\kappa r)\,e^{+\mathrm{j}\omega t}
&= \frac{\sin(\kappa r) + \mathrm{j}\cos(\kappa r)}{\kappa r}\,e^{+\mathrm{j}\omega t}\\
&= \frac{\mathrm{j}}{\kappa r}\,e^{+\mathrm{j}(\omega t - \kappa r)},
\end{aligned}$$

等相位面 $\omega t - \kappa r = \text{const}$ 随时间 $t$ 增大按 $r = c t$ 向外扩张，幅值按 $1/r$ 衰减，正是外行球面波。

> **符号防撞提示：时间因子 $e^{+\mathrm{j}\omega t}$ 与球汉克尔函数种类**
>
> 阵列信号处理与球谐波束文献（含本书、Rafaely 2019、Williams 1999）采用工程时间因子 **$e^{+\mathrm{j}\omega t}$**，因此外行波相位写作 $e^{+\mathrm{j}(\omega t - \kappa r)}$，必须选用**第二类球汉克尔函数 $h_l^{(2)}(\kappa r) = j_l(\kappa r) - \mathrm{j}y_l(\kappa r)$**，平面波入射因子写作 $e^{+\mathrm{j}\kappa\vec u_s^\top\vec r}$。物理与经典声学文献（如 Morse & Ingard、部分 Ambisonics 论文）常采用时间因子 **$e^{-\mathrm{j}\omega t}$**，此时外行波改由**第一类球汉克尔函数 $h_l^{(1)}(\kappa r) = j_l(\kappa r) + \mathrm{j}y_l(\kappa r)$** 表示，平面波相位同步翻号为 $e^{-\mathrm{j}\kappa\vec u_s^\top\vec r}$。两者互为复共轭；若在 $e^{+\mathrm{j}\omega t}$ 体系里误代 $h_l^{(1)}$，外行散射波会变成向球心汇聚的物理反向波，导致径向均衡相位全部翻反。

**球贝塞尔朗斯基（Wronskian）恒等式与刚性球去零陷证明**

在开球表面，零陷对应一个球谐模态的径向响应。以单位幅度平面波为例，球面各点的声压幅值均为 $1$。当 $\kappa R=\pi$ 时，球面平均的零阶系数正好抵消，因为 $j_0(\pi)=0$，而一阶径向系数仍有 $j_1(\pi)=1/\pi$。换成刚性球后，球面法向振速必须为零，散射场随之改变每一阶的径向响应。下面证明各阶在正实频率上没有精确零点；当响应很小时，逆滤波仍会放大测量噪声。

下面用朗斯基行列式把这一物理直觉严格证出。先对零阶 $j_0(x), y_0(x)$ 按商的求导法则微分，得 $j_0'(x) = \frac{x\cos x - \sin x}{x^2}$ 与 $y_0'(x) = \frac{x\sin x + \cos x}{x^2}$，代入验证零阶朗斯基行列式：

$$\begin{aligned}
W\{j_0, y_0\}(x) &= j_0(x)y_0'(x) - j_0'(x)y_0(x)\\
&= \frac{\sin x(x\sin x+\cos x) + \cos x(x\cos x-\sin x)}{x^3}\\
&= \frac{x(\sin^2 x + \cos^2 x)}{x^3} = \frac{1}{x^2}.
\end{aligned}$$

再证明任意阶 $l \ge 0$ 的**阿贝尔（Abel）恒等式**：径向球贝塞尔方程写作 $(x^2 f')' + [x^2 - l(l+1)]f = 0$。把 $y_l$ 满足的方程乘以 $j_l$，减去 $j_l$ 满足的方程乘以 $y_l$，消去 $[x^2 - l(l+1)]j_l y_l$ 项：

$$\begin{aligned}
&j_l(x^2 y_l')' - y_l(x^2 j_l')'\\
&\quad = \frac{\mathrm{d}}{\mathrm{d}x}\Bigl(x^2\bigl(j_l y_l' - j_l' y_l\bigr)\Bigr)\\
&\quad = \frac{\mathrm{d}}{\mathrm{d}x}\bigl(x^2 W\{j_l, y_l\}(x)\bigr) = 0.
\end{aligned}$$

因此 $x^2 W\{j_l, y_l\}(x)$ 是与 $x$ 无关的常数。代入大宗量渐近式 $j_l(x) \sim \frac{\sin(x - l\pi/2)}{x}$、$y_l(x) \sim -\frac{\cos(x - l\pi/2)}{x}$ 确定该常数恒为 $1$，从而对一切 $l \ge 0$ 恒有 $W\{j_l, y_l\}(x) = 1/x^2$。

现在推导刚性球径向模态权重（[第 5 章 §5.8](05_beamforming.md#sec-5-8)、[第 14 章 §14.2](14_spatial-wearable-arrays.md#sec-14-2)）：开球只含入射模态 $b_l^{\mathrm{open}}(\kappa R) = 4\pi\mathrm{j}^l j_l(\kappa R)$，在 $j_l(\kappa R) = 0$ 处归零。

刚性球总径向场叠加外行散射模态 $R_l(\kappa r) = j_l(\kappa r) + c_l h_l^{(2)}(\kappa r)$。由硬表面法向振速为零 $\left.\frac{\mathrm{d}R_l}{\mathrm{d}r}\right|_{r=R} = 0$，得 $j_l'(\kappa R) + c_l h_l^{(2)\prime}(\kappa R) = 0$，解出 $c_l = -\frac{j_l'(\kappa R)}{h_l^{(2)\prime}(\kappa R)}$，通分展开后分子恰好收束为朗斯基行列式：

$$\begin{aligned}
b_l^{\mathrm{rigid}}(\kappa R)
&= 4\pi\mathrm{j}^l\biggl[j_l(\kappa R)\\
&\quad - \frac{j_l'(\kappa R)}{h_l^{(2)\prime}(\kappa R)}h_l^{(2)}(\kappa R)\biggr]\\
&= \frac{4\pi\mathrm{j}^l}{h_l^{(2)\prime}(\kappa R)}\\
&\quad \times \Bigl[j_l(\kappa R)\bigl(j_l'(\kappa R) - \mathrm{j}y_l'(\kappa R)\bigr)\\
&\qquad - j_l'(\kappa R)\bigl(j_l(\kappa R) - \mathrm{j}y_l(\kappa R)\bigr)\Bigr]\\
&= 4\pi\mathrm{j}^l\,\frac{-\mathrm{j}\,W\{j_l, y_l\}(\kappa R)}{h_l^{(2)\prime}(\kappa R)}\\
&= \frac{4\pi\mathrm{j}^{l-1}}{(\kappa R)^2\,h_l^{(2)\prime}(\kappa R)},\\
\bigl\lvert b_l^{\mathrm{rigid}}(\kappa R)\bigr\rvert
&= \frac{4\pi}{(\kappa R)^2\,\bigl\lvert h_l^{(2)\prime}(\kappa R)\bigr\rvert} > 0.
\end{aligned}\tag{18-20}$$

因 $j_l'(x)$ 与 $-y_l'(x)$ 在正实轴无公共零点，分母严格非零且分子恒为 $4\pi$——反证即知：若某正点 $x_0$ 使两者同为零，代入朗斯基恒等式将得 $0$，与 $W\{j_l, y_l\}(x_0)=1/x_0^2>0$ 矛盾。

代算 $\kappa R = \pi$ 处零阶幅值：$j_0'(\pi) = -\frac{1}{\pi}$、$y_0'(\pi) = -\frac{1}{\pi^2}$，得 $h_0^{(2)\prime}(\pi) = -\frac{1}{\pi} + \mathrm{j}\frac{1}{\pi^2}$，模长为 $\frac{1}{\pi}\sqrt{1 + 1/\pi^2}$；代入式(18-20)约去 $\pi$ 得：

$$\begin{aligned}
\bigl\lvert b_0^{\mathrm{rigid}}(\pi)\bigr\rvert
&= \frac{4\pi}{\pi^2 \cdot \frac{1}{\pi}\sqrt{1 + 1/\pi^2}}\\
&= \frac{4\pi}{\sqrt{\pi^2 + 1}} \approx 3.81,
\end{aligned}$$

而同一频点开球零阶模值理论严格为零（见练习 [E00-16](00_math-foundations.md#e00-16)）。下表汇总四类空间声学核函数的几何假设与特征边界：

| 物理声场 / 阵列结构 | 几何对称假设 | 核心特殊函数表达式 | 首个零点或特征边界 |
|---|---|---|---|
| 三维球面各向同性扩散场 | 全立体角 $4\pi$ 均匀独立入射 | $\frac{\sin(\kappa d)}{\kappa d} = \operatorname{sinc}\!\left(\frac{2fd}{c}\right)$ | $\kappa d = \pi$（即间距 $d = \lambda/2$） |
| 二维水平环面各向同性场 | 水平面圆周 $2\pi$ 均匀独立入射 | $J_0(\kappa d_{\parallel}) = J_0\!\left(\frac{2\pi fd_{\parallel}}{c}\right)$ | $\kappa d_{\parallel} \approx 2.4048$（早于三维球面零点） |
| 悬空开球阵列径向模态 | 自由场无散射球面采样 | $b_l^{\mathrm{open}}(\kappa R) = 4\pi\mathrm{j}^l j_l(\kappa R)$ | 零阶在 $\kappa R = \pi$ 陷入驻波盲区零点 |
| 实心刚性球阵列径向模态 | 球面法向振速为零硬散射边界 | $\lvert b_l^{\mathrm{rigid}}(\kappa R)\rvert = \frac{4\pi}{(\kappa R)^2\lvert h_l^{(2)\prime}(\kappa R)\rvert}$ | 正实轴严格无零点（朗斯基恒等式保护） |

<a name="sec-18-6-3"></a>

#### 18.6.3 Legendre 正交多项式、实/复球谐函数与 Gauss–Legendre 求积

**直觉搭桥：把球谐函数当成“三维球面上的傅里叶级数”**。一维圆周上的任意周期函数，都能拆成不同频率的谐波 $e^{\mathrm{j}m\alpha}$ 之和；类似地，三维单位球面 $S^2$ 上的任意方向性声场，也能拆成一组相互正交的基本方向图案——**球谐函数（spherical harmonics）** $Y_l^m(\vartheta, \alpha)$。其中**阶次（order）$l = 0, 1, 2, \ldots$** 决定空间角分辨率（$l = 0$ 全向球、$l = 1$ 三轴偶极子、$l = 2$ 五个四极子，阶次越高主瓣越细），**次数（degree）$m \in \{-l, \ldots, +l\}$** 区分同阶下的 $2l + 1$ 个正交朝向。

式(18-19)球面角度部分分离出定义在 $x = \cos\vartheta \in [-1, 1]$ 上的 **Legendre 多项式** $P_l(x)$：前几阶为 $P_0(x) = 1$、$P_1(x) = x$、$P_2(x) = \frac{1}{2}(3x^2 - 1)$，满足 Bonnet 三项递推 $(l+1)P_{l+1}(x) = (2l+1)xP_l(x) - lP_{l-1}(x)$。

它们还满足奇偶对称性 $P_l(-x) = (-1)^l P_l(x)$ 与区间正交性 $\int_{-1}^1 P_k(x)P_l(x)\,\mathrm{d}x = \frac{2}{2l+1}\delta_{kl}$；进一步可定义带 Condon–Shortley 相位的**连带 Legendre 函数** $P_l^m(x) = (-1)^m(1-x^2)^{m/2}\frac{\mathrm{d}^m}{\mathrm{d}x^m}P_l(x)$（$0 \le m \le l$）。

由此构造单位球面 $S^2$ 上满足标准正交积分关系：

$$\begin{aligned}
&\int_0^{2\pi}\!\!\int_0^\pi Y_l^m(\vartheta, \alpha)\,\bigl(Y_{l'}^{m'}(\vartheta, \alpha)\bigr)^*\\
&\qquad \times \sin\vartheta\,\mathrm{d}\vartheta\,\mathrm{d}\alpha
= \delta_{ll'}\delta_{mm'},
\end{aligned}$$

的**复球谐函数** $Y_l^m(\vartheta, \alpha)$——负次数满足 $Y_l^{-\lvert m\rvert} = (-1)^{\lvert m\rvert}(Y_l^{\lvert m\rvert})^*$——及其核心**球谐函数加法定理**：

$$\begin{aligned}
Y_l^m(\vartheta, \alpha)
&= \sqrt{\frac{2l+1}{4\pi}\frac{(l-m)!}{(l+m)!}}\,P_l^m(\cos\vartheta)\\
&\quad \times e^{\mathrm{j}m\alpha}\quad(m \ge 0),\\
&\sum_{m=-l}^{l} Y_l^m(\vartheta_1, \alpha_1)\bigl(Y_l^m(\vartheta_2, \alpha_2)\bigr)^*\\
&\quad = \frac{2l+1}{4\pi}\,P_l\bigl(\vec u_1^\top\vec u_2\bigr).
\end{aligned}\tag{18-21}$$

在最低非平凡阶 $l = 1$ 上手算验证加法定理：代入式(18-21)写出 $Y_0^0 = \frac{1}{\sqrt{4\pi}}$、$Y_1^0 = \sqrt{\frac{3}{4\pi}}\cos\vartheta$、$Y_1^{\pm 1} = \mp\sqrt{\frac{3}{8\pi}}\sin\vartheta e^{\pm\mathrm{j}\alpha}$，把 $m = -1, 0, +1$ 三项相加：

$$\begin{aligned}
&\sum_{m=-1}^1 Y_1^m(\Omega_1)\bigl(Y_1^m(\Omega_2)\bigr)^*\\
&\quad = \frac{3}{4\pi}\cos\vartheta_1\cos\vartheta_2\\
&\qquad + \frac{3}{8\pi}\sin\vartheta_1\sin\vartheta_2\bigl(e^{\mathrm{j}(\alpha_1-\alpha_2)} + e^{-\mathrm{j}(\alpha_1-\alpha_2)}\bigr)\\
&\quad = \frac{3}{4\pi}\bigl(\cos\vartheta_1\cos\vartheta_2 + \sin\vartheta_1\sin\vartheta_2\cos(\alpha_1 - \alpha_2)\bigr)\\
&\quad = \frac{3}{4\pi}P_1(\vec u_1^\top\vec u_2).
\end{aligned}$$

结果只取决于两方向的夹角余弦、与坐标系旋转无关。这说明在球谐域里，只要给各阶施加实标量阶次权重，就能合成指向任意方向的轴对称波束（如[第 14 章 §14.4](14_spatial-wearable-arrays.md#sec-14-4)与 [E14-14](14_spatial-wearable-arrays.md#e14-14) 的 `max-rE` 解码）。

**两步桥接：三维球谐 Jacobi–Anger 平面波展开**

有了 Legendre 正交基与式(18-21)加法定理，就能直接补全 §18.6.2 中开球入射模态系数 $b_l^{\mathrm{open}}(\kappa r) = 4\pi\mathrm{j}^l j_l(\kappa r)$ 的严格出处。设来波单位方向为 $\vec u_s$（角 $\Omega_s$）、观察点 $\vec r = r\vec u_r$（角 $\Omega_r$），两方向夹角满足 $\cos\gamma = \vec u_s^\top\vec u_r$：

1. **按 Legendre 正交基展开平面波**：将 $e^{\mathrm{j}\kappa r\cos\gamma}$ 对 $x = \cos\gamma \in [-1, 1]$ 投影到 $P_l(x)$，利用正交归一系数 $\frac{2l+1}{2}$ 与球贝塞尔积分恒等式 $\frac{1}{2}\int_{-1}^{1} e^{\mathrm{j}zx}P_l(x)\,\mathrm{d}x = \mathrm{j}^l j_l(z)$，得到 Rayleigh 展开式 $e^{\mathrm{j}\kappa r\cos\gamma} = \sum_{l=0}^{\infty}(2l+1)\,\mathrm{j}^l j_l(\kappa r)\,P_l(\cos\gamma)$；其中 $l = 0$ 直接积分得 $\frac{\sin z}{z} = j_0(z)$，$l = 1$ 分部积分得 $\mathrm{j}(\frac{\sin z}{z^2} - \frac{\cos z}{z}) = \mathrm{j}j_1(z)$。
2. **代入球谐加法定理（式(18-21)）**：将 $(2l+1)P_l(\vec u_r^\top\vec u_s) = 4\pi\sum_{m=-l}^{l} Y_l^m(\Omega_r)\bigl(Y_l^m(\Omega_s)\bigr)^*$ 代入上式，立刻桥接出**三维球谐 Jacobi–Anger 展开**：

$$\begin{aligned}
e^{\mathrm{j}\kappa\vec u_s^\top\vec r}
&= \sum_{l=0}^{\infty}(2l+1)\,\mathrm{j}^l\,j_l(\kappa r)\,P_l\bigl(\vec u_r^\top\vec u_s\bigr)\\
&= \sum_{l=0}^{\infty}\sum_{m=-l}^{l}\underbrace{4\pi\mathrm{j}^l\,j_l(\kappa r)}_{b_l^{\mathrm{open}}(\kappa r)}\,Y_l^m(\Omega_r)\bigl(Y_l^m(\Omega_s)\bigr)^*.
\end{aligned}$$

**实球谐函数与 Ambisonics 标准（ACN / SN3D / N3D，[第 14 章 §14.2](14_spatial-wearable-arrays.md#sec-14-2)）**

空间音频工程把 $Y_l^{\pm m}$ 实虚重组为实值球谐基，并按 $\mathrm{ACN} = l^2 + l + m$ 编排通道（Nachbar 等 2011；Zotter & Frank 2019）。工程对接时需留意三处约定差异：

1. **相位因子**：AmbiX 标准省略式(18-21)中的 Condon–Shortley 相位 $(-1)^m$，一阶偶极子 $(Y, Z, X)$ 均为正号；若从 `scipy.special.sph_harm_y` 转换，对奇数 $m$ 需补乘负号。
2. **局部坐标系**：AmbiX 通道 $(W, Y, Z, X)$ 定义在式(18-1)的听者局部系 $\vec u_{\mathrm{AmbiX}} = [n_{x,\mathrm{AmbiX}}, n_{y,\mathrm{AmbiX}}, n_{z,\mathrm{AmbiX}}]^\top$，即 $+x_{\mathrm{AmbiX}}$ 正前、$+y_{\mathrm{AmbiX}}$ 正左、$+z_{\mathrm{AmbiX}}$ 正上，经 $(u_y, -u_x, u_z)$ 与本书默认系桥接。
3. **归一化刻度**：SN3D 仅对一阶 FOA（$l \le 1$）使球面峰值恰好等于 $1$，对高阶 HOA（$l \ge 2$）只保证峰值 $\le 1$（如 $l = 2, m = \pm 1, \pm 2$ 峰值为 $\sqrt{3}/2 \approx 0.866$）。

一阶 FOA 三套归一化基对照如下：

| ACN 编号 | $(l, m)$ 与通道名 | SN3D（AmbiX；FOA 峰值 $= 1$，高阶 $\le 1$） | N3D（球面均方为 $1$，$\sqrt{2l+1}\cdot\text{SN3D}$） | 球面标准正交基（$\frac{1}{\sqrt{4\pi}}\cdot\text{N3D}$） |
|---|---|---|---|---|
| 0 | $(0, 0)$ 全向 $W$ | $1$ | $1$ | $1/\sqrt{4\pi}$ |
| 1 | $(1, -1)$ 偶极 $Y$ | $n_{y,\mathrm{AmbiX}}$ | $\sqrt{3}\,n_{y,\mathrm{AmbiX}}$ | $\sqrt{3/(4\pi)}\,n_{y,\mathrm{AmbiX}}$ |
| 2 | $(1, 0)$ 偶极 $Z$ | $n_{z,\mathrm{AmbiX}}$ | $\sqrt{3}\,n_{z,\mathrm{AmbiX}}$ | $\sqrt{3/(4\pi)}\,n_{z,\mathrm{AmbiX}}$ |
| 3 | $(1, +1)$ 偶极 $X$ | $n_{x,\mathrm{AmbiX}}$ | $\sqrt{3}\,n_{x,\mathrm{AmbiX}}$ | $\sqrt{3/(4\pi)}\,n_{x,\mathrm{AmbiX}}$ |

对照上表末两列还能看清[第 14 章 §14.2](14_spatial-wearable-arrays.md#sec-14-2)径向模态权重为何去掉了前置因子 $4\pi$：由于 $Y_{l,m}^{\mathrm{N3D}} = \sqrt{4\pi}\,Y_{l,m}^{\mathrm{ortho}}$，将三维球谐 Jacobi–Anger 展开中的一对共轭标准正交基 $Y_l^m(\Omega_r)\bigl(Y_l^m(\Omega_s)\bigr)^*$ 换为 N3D（或配对应阶次比例的 SN3D）基时，两只 $\sqrt{4\pi}$ 相乘恰好吸收掉 $b_l(\kappa r)$ 里的 $4\pi$，从而使第 14 章球面均值归一化口径自然满足 $b_0^{\mathrm{rigid}}(0) = 1$。

**高斯—勒让德（Gauss–Legendre）数值求积**

要在 $[-1, 1]$ 上高精度计算球面余纬积分 $\int_{-1}^1 f(x)\,\mathrm{d}x \approx \sum_{q=1}^Q w_q f(x_q)$，选取 $Q$ 阶 Legendre 多项式 $P_Q(x)$ 的 $Q$ 个实根作节点 $x_q$、配以插值型正权重 $w_q$，其代数精度可达 **$2Q - 1$ 次**。证明思路分为三步：

1. 对任意次数不超过 $2Q - 1$ 的多项式 $f(x)$，用 $P_Q(x)$ 作带余除法得 $f(x) = q(x)P_Q(x) + r(x)$，其中商式 $q(x)$ 与余式 $r(x)$ 的次数均不超过 $Q - 1$。
2. 因为 $q(x)$ 可展开为 $P_0, \ldots, P_{Q-1}$ 的线性组合，由 Legendre 正交性知 $\int_{-1}^1 q(x)P_Q(x)\,\mathrm{d}x = 0$，于是精确积分等于 $\int_{-1}^1 r(x)\,\mathrm{d}x$。
3. 在每个求积节点上均有 $P_Q(x_q) = 0$，故数值求积和也退化为 $\sum_{q=1}^Q w_q r(x_q)$；而 $Q$ 点插值型求积对所有次数不超过 $Q - 1$ 的多项式精确成立，因此两端严格相等。

由此，练习 [E00-16](00_math-foundations.md#e00-16) 只需 $Q = 5$ 个节点就能零截断误差地精确积分一切 $9$ 次以内的多项式（覆盖 $0$～$3$ 阶 Legendre 多项式两两乘积的最高 $6$ 次积分）。

![图89：低阶实球谐基函数与球贝塞尔函数径向零点对比](../figures/fig89_spherical_harmonics_bessel.png)

读图 89 时，可将左右两幅子图与 §18.6.2～§18.6.3 直接对照：

- **子图 (a) 低阶实球谐方向图截面（$l = 0, 1, 2$）**：蓝色同相正瓣（$+$）与红色反相负瓣（$-$）直观呈现零阶全向 $W$、一阶三轴正交偶极 $X, Y, Z$ 与二阶四极 $Y_2^0$ 的空间指向性，直接对应式(18-21)与 Ambisonics 空间编码基底。
- **子图 (b) 球贝塞尔零陷与刚性球无零陷保护**：横轴为无量纲频率 $\kappa R = 2\pi fR/c$，纵轴为归一化径向幅值。开球零阶 $j_0(\kappa R)$（蓝色实线）在 $\kappa R = \pi$ 处精确过零形成空心圆盲区，一阶 $j_1$ 与二阶 $j_2$ 也周期过零；而红棕色粗线刚性球归一化幅值 $\lvert b_0^{\mathrm{rigid}}\rvert/(4\pi)$ 受式(18-20)朗斯基恒等式保护，在 $\kappa R = \pi$ 处仍保持约 $0.30$（精确值 $3.8116/(4\pi) \approx 0.3033$），全程平滑非零。

##### 现代工具一：复数线性求解器 $\mathbf R\vec u=\vec a$ 的 Wirtinger 伴随反传定理

在端到端可微波束形成（[第 5 章 §5.9 式(5-27)](05_beamforming.md#sec-5-9)）中，神经网络预测掩码并组装复协方差矩阵 $\mathbf R\in\mathbb C^{M\times M}$，前向通过线性方程 $\mathbf R\vec u=\vec a$ 解出复向量 $\vec u=\mathbf R^{-1}\vec a$，再把输出波形送入实值训练损失 $\mathcal L(\vec u,\vec u^*)\in\mathbb R$。直接对矩阵求逆展开求导既繁琐又易错，利用 Wirtinger 伴随微分只需三步即可写出精确反传公式并定界梯度爆炸。

记上游传回的复共轭梯度为 $\vec g\triangleq \partial\mathcal L/\partial\vec u^*\in\mathbb C^M$（对应第 5 章式(5-27)中的 $\bar{\vec u}$），使实值损失的一阶微分为 $\mathrm d\mathcal L=2\operatorname{Re}(\vec g^H\mathrm d\vec u)$。对前向约束 $\mathbf R\vec u=\vec a$ 两边取微分，得 $(\mathrm d\mathbf R)\vec u+\mathbf R\,\mathrm d\vec u=\mathrm d\vec a$；在 $\mathbf R$ 可逆时左乘 $\mathbf R^{-1}$，解出 $\mathrm d\vec u=\mathbf R^{-1}\bigl(\mathrm d\vec a-(\mathrm d\mathbf R)\vec u\bigr)$。

将 $\mathrm d\vec u$ 代入 $\mathrm d\mathcal L$，并把标量项 $\vec g^H\mathbf R^{-1}(\mathrm d\mathbf R)\vec u$ 写成迹并套用迹循环置换律 $\operatorname{tr}(\vec b^H(\mathrm d\mathbf R)\vec u)=\operatorname{tr}(\vec u\vec b^H\mathrm d\mathbf R)$（令 $\vec b=\mathbf R^{-H}\vec g$）：

$$\begin{aligned}
\mathrm d\mathcal L
&= 2\operatorname{Re}\!\Bigl(\vec g^H\mathbf R^{-1}\mathrm d\vec a - \vec g^H\mathbf R^{-1}(\mathrm d\mathbf R)\vec u\Bigr)\\
&= 2\operatorname{Re}\!\Bigl((\mathbf R^{-H}\vec g)^H\mathrm d\vec a - \operatorname{tr}\!\bigl(\vec u(\mathbf R^{-H}\vec g)^H\mathrm d\mathbf R\bigr)\Bigr).
\end{aligned}$$

对照 [§18.4.1](#sec-18-4-1) 的标准矩阵 Wirtinger 微分定义 $\mathrm d\mathcal L=2\operatorname{Re}\bigl((\partial\mathcal L/\partial\vec a^*)^H\mathrm d\vec a+\operatorname{tr}[(\partial\mathcal L/\partial\mathbf R^*)^H\mathrm d\mathbf R]\bigr)$，由 $\bigl(\vec u(\mathbf R^{-H}\vec g)^H\bigr)^H=(\mathbf R^{-H}\vec g)\vec u^H$ 直接读出对一般可逆矩阵 $\mathbf R$ 的伴随梯度与奇异值平方反比上界：

$$\begin{aligned}
\frac{\partial\mathcal L}{\partial\vec a^*} &= \mathbf R^{-H}\vec g,\\
\frac{\partial\mathcal L}{\partial\mathbf R^*} &= -(\mathbf R^{-H}\vec g)\vec u^H = -\mathbf R^{-H}\vec g\,\vec a^H\mathbf R^{-H},\\
\left\|\frac{\partial\mathcal L}{\partial\mathbf R^*}\right\|_F &= \|\mathbf R^{-H}\vec g\|_2\,\|\mathbf R^{-1}\vec a\|_2 \le \frac{\|\vec g\|_2\,\|\vec a\|_2}{\sigma_{\min}^2(\mathbf R)}.
\end{aligned}\tag{18-22}$$

上界由秩一矩阵 Frobenius 范数恒等式 $\|\vec p\vec q^H\|_F=\|\vec p\|_2\|\vec q\|_2$ 及谱范数不等式 $\|\mathbf R^{-1}\vec x\|_2\le \|\mathbf R^{-1}\|_2\|\vec x\|_2=\|\vec x\|_2/\sigma_{\min}(\mathbf R)$ 得到。当 $\mathbf R=\mathbf R^H\succ\mathbf 0$ 为厄米正定阵时，$\mathbf R^{-H}=\mathbf R^{-1}$ 且 $\sigma_{\min}(\mathbf R)=\lambda_{\min}(\mathbf R)$，式(18-22)精确收束为[第 5 章式(5-27)](05_beamforming.md#sec-5-9)；若需保持梯度在厄米子空间内，再对称化为 $\frac{1}{2}(\mathbf G+\mathbf G^H)$。相对输入功率尺度，该界随条件数平方 $\kappa_2^2(\mathbf R)$ 增长，这解释了为何病态协方差会在反传中按 $1/\lambda_{\min}^2$ 迅速触发 `NaN`（[附录 A §16.3.4](16_appendix-symbols-math.md#sec-16-3-4) 陷阱 1）。

**极小 $2\times 2$ 数值自检**：取 $\mathbf R=\operatorname{diag}(1,10^{-2})$、$\vec a=[1,1]^\top$，设固定实值线性损失 $\mathcal L=2\operatorname{Re}(\vec g^H\vec u)$，其中上游梯度 $\vec g=[0,1]^\top$（与 $\lambda_{\min}$ 无关）。前向解得 $\vec u=\mathbf R^{-1}\vec a=[1,100]^\top$，伴随解得 $\mathbf R^{-H}\vec g=[0,100]^\top$，代入式(18-22)得：

$$\frac{\partial\mathcal L}{\partial\mathbf R^*}
= -\begin{bmatrix}0\\ 100\end{bmatrix}\begin{bmatrix}1 & 100\end{bmatrix}
= \begin{bmatrix}0 & 0\\ -100 & -10^4\end{bmatrix}.$$

右下角梯度幅值恰好等于 $1/\lambda_{\min}^2=10^4$，整体 Frobenius 范数 $\sqrt{100^2+10^8}\approx 1.00005\times 10^4$，紧贴式(18-22)上界 $\sqrt{2}\times 10^4$，与复数中心有限差分吻合至 $10^{-10}$ 相对误差。若把 $\lambda_{\min}$ 压低至 $10^{-4}$，单步梯度即冲至 $10^8$，超过 `FP16` 有限上限 $65504$ 而直接溢出。

##### 现代工具二：条件流匹配（OT-CFM）边际速度场梯度等价定理

生成式语音去混响与分离（[第 7 章 §7.6](07_wpe-dereverberation.md#sec-7-6)、[第 8 章 §8.6](08_speech-separation.md#sec-8-6)及[微玩具 Toy 18](../micro_toys/toy18_flow_matching_ode.py)）通过常微分方程 $\mathrm d\vec x_\tau/\mathrm d\tau=\vec v_\theta(\vec x_\tau,\tau\mid\vec y)$（$\tau\in[0,1]$）将先验噪声 $\vec x_0\sim p_0$ 输送到干净目标分布 $q(\vec x_1)$。为简洁起见，下面把条件观测 $\vec y$ 隐含于各分布中并简记 $\vec v_\theta(\vec x,\tau)$。

实际训练的障碍在于：生成整条边际密度路径 $p_\tau(\vec x)=\int p_\tau(\vec x\mid\vec x_1)q(\vec x_1)\,\mathrm d\vec x_1$ 的真实**边际速度场** $\vec u_\tau(\vec x)$ 涉及对整个数据集的难算积分，无法直接拿来回归。条件流匹配（Lipman 等, ICLR 2023）的核心突破，是用单样本已知解析**条件速度场** $\vec u_\tau(\vec x\mid\vec x_1)$ 构造完全等价的随机回归目标。证明分为两步：

1. **边际速度场生成边际密度路径**：设每条单样本条件路径 $p_\tau(\vec x\mid\vec x_1)$ 由已知条件速度场 $\vec u_\tau(\vec x\mid\vec x_1)$ 驱动，满足条件连续性方程 $\partial_\tau p_\tau(\vec x\mid\vec x_1)+\nabla_{\vec x}\cdot\bigl(p_\tau(\vec x\mid\vec x_1)\vec u_\tau(\vec x\mid\vec x_1)\bigr)=0$。在 $p_\tau(\vec x)>0$ 处定义边际速度场为后验条件期望：

   $$\vec u_\tau(\vec x) \triangleq \int \vec u_\tau(\vec x\mid\vec x_1)\frac{p_\tau(\vec x\mid\vec x_1)q(\vec x_1)}{p_\tau(\vec x)}\,\mathrm d\vec x_1 = \mathbb E\!\bigl[\vec u_\tau(\vec x\mid\vec x_1)\mid \vec x_\tau=\vec x\bigr].$$

   将 $p_\tau(\vec x)\vec u_\tau(\vec x)=\int p_\tau(\vec x\mid\vec x_1)\vec u_\tau(\vec x\mid\vec x_1)q(\vec x_1)\,\mathrm d\vec x_1$ 代入散度项，在正则可积条件下交换积分与微商，得 $\partial_\tau p_\tau(\vec x)+\nabla_{\vec x}\cdot\bigl(p_\tau(\vec x)\vec u_\tau(\vec x)\bigr)=\int\bigl[\partial_\tau p_\tau(\vec x\mid\vec x_1)+\nabla_{\vec x}\cdot(p_\tau(\vec x\mid\vec x_1)\vec u_\tau(\vec x\mid\vec x_1))\bigr]q(\vec x_1)\,\mathrm d\vec x_1=0$，证实 $\vec u_\tau(\vec x)$ 精确生成边际密度族 $p_\tau(\vec x)$。

2. **边际损失与条件损失梯度严格等价**：对比难算的边际流损失 $\mathcal L_{\mathrm{FM}}(\theta)=\mathbb E_{\tau,\vec x\sim p_\tau}\bigl[\|\vec v_\theta(\vec x,\tau)-\vec u_\tau(\vec x)\|_2^2\bigr]$ 与易采样的条件流损失 $\mathcal L_{\mathrm{CFM}}(\theta)=\mathbb E_{\tau,\vec x_1\sim q,\vec x\sim p_\tau(\cdot\mid\vec x_1)}\bigl[\|\vec v_\theta(\vec x,\tau)-\vec u_\tau(\vec x\mid\vec x_1)\|_2^2\bigr]$。展开二范数平方后逐项核对：
   - **二次项相等**：因 $\vec x$ 的联合边缘分布正是 $p_\tau(\vec x)$，故 $\mathbb E_{\vec x_1,\vec x\sim p_\tau(\cdot\mid\vec x_1)}[\|\vec v_\theta(\vec x,\tau)\|_2^2]=\mathbb E_{\vec x\sim p_\tau}[\|\vec v_\theta(\vec x,\tau)\|_2^2]$；
   - **交叉项相等（迭代期望塔法则）**：对固定 $\tau$，交换积分顺序并代入边际速度场定义：

     $$\begin{aligned}
     &\mathbb E_{\vec x_1,\vec x\sim p_\tau(\cdot\mid\vec x_1)}\!\bigl[\vec v_\theta(\vec x,\tau)^\top\vec u_\tau(\vec x\mid\vec x_1)\bigr]\\
     &\quad = \int p_\tau(\vec x)\,\vec v_\theta(\vec x,\tau)^\top\left(\int \vec u_\tau(\vec x\mid\vec x_1)\frac{p_\tau(\vec x\mid\vec x_1)q(\vec x_1)}{p_\tau(\vec x)}\,\mathrm d\vec x_1\right)\mathrm d\vec x\\
     &\quad = \mathbb E_{\vec x\sim p_\tau}\!\bigl[\vec v_\theta(\vec x,\tau)^\top\vec u_\tau(\vec x)\bigr];
     \end{aligned}$$

   - **剩余差项与参数 $\theta$ 无关**：两损失之差为条件方差非负常数 $C\triangleq\mathbb E_{\tau,\vec x_1,\vec x}[\|\vec u_\tau(\vec x\mid\vec x_1)\|_2^2]-\mathbb E_{\tau,\vec x}[\|\vec u_\tau(\vec x)\|_2^2]=\mathbb E[\|\vec u_\tau(\vec x\mid\vec x_1)-\vec u_\tau(\vec x)\|_2^2]\ge 0$，不含 $\theta$。

对两式关于 $\theta$ 求梯度，便得到核心等价定理；若把条件变量推广为先验—目标耦合对 $\vec z=(\vec x_0,\vec x_1)\sim\pi(\vec x_0,\vec x_1)$，上述塔法则完全同构成立，并直接导出最优传输直线条件流（OT-CFM）：

$$\begin{aligned}
\mathcal L_{\mathrm{CFM}}(\theta) &= \mathcal L_{\mathrm{FM}}(\theta) + C\qquad(C\ge 0\text{ 与 }\theta\text{ 无关}),\\
\nabla_\theta\mathcal L_{\mathrm{CFM}}(\theta) &= \nabla_\theta\mathcal L_{\mathrm{FM}}(\theta),\\
\text{OT-CFM 直线路径: }\quad \vec x_\tau &= (1-\tau)\vec x_0 + \tau\vec x_1,\qquad \vec u_\tau(\vec x_\tau\mid\vec x_0,\vec x_1)=\vec x_1-\vec x_0.
\end{aligned}\tag{18-23}$$

式(18-23)表明：只需随机抽取样本对 $(\vec x_0,\vec x_1)$ 与 $\tau\sim\mathcal U(0,1)$ 并回归直线速度 $\vec x_1-\vec x_0$，随机梯度便无偏指向真实边际速度场的最优解；由于直线路径曲率趋零，推理端 $1$～$5$ 步欧拉积分即可逼近目标分布（对应[微玩具 Toy 18](../micro_toys/toy18_flow_matching_ode.py)的 1-NFE 实测对比）。

**极小一维两点混合手算自检**：取独立耦合 $x_0\in\{0,2\}$（各概率 $1/2$）与 $x_1\in\{1,3\}$（概率 $1/4, 3/4$），固定 $\tau=0.5$。四组直线配对 $(x_0,x_1)$ 的中点 $x_{0.5}=\frac{1}{2}(x_0+x_1)$ 与速度 $u=x_1-x_0$ 为：$(0,1)\mapsto(0.5,+1)$（概率 $1/8$）、$(0,3)\mapsto(1.5,+3)$（概率 $3/8$）、$(2,1)\mapsto(1.5,-1)$（概率 $1/8$）、$(2,3)\mapsto(2.5,+1)$（概率 $3/8$）。

在交叉点 $x=1.5$（总概率 $1/2$）处，后验边际速度为 $\bar u(1.5)=\frac{3}{4}\cdot 3+\frac{1}{4}\cdot(-1)=2.0$，条件方差贡献 $C=\frac{1}{2}\bigl[\frac{3}{4}(3-2)^2+\frac{1}{4}(-1-2)^2\bigr]=1.5$。对线性模型 $v_\theta(x)=\theta x$ 在 $\theta=1$ 处逐项核算：$\mathcal L_{\mathrm{FM}}(1)=\frac{1}{8}(0.5)^2+\frac{1}{2}(0.5)^2+\frac{3}{8}(1.5)^2=1.0$，而 $\mathcal L_{\mathrm{CFM}}(1)=\frac{1}{8}(0.5)^2+\frac{3}{8}(1.5)^2+\frac{1}{8}(2.5)^2+\frac{3}{8}(1.5)^2=2.5$，差值恒等于 $C=1.5$；两式导数 $\frac{\mathrm d\mathcal L_{\mathrm{FM}}}{\mathrm d\theta}\big|_{\theta=1}=\frac{\mathrm d\mathcal L_{\mathrm{CFM}}}{\mathrm d\theta}\big|_{\theta=1}=2.0$ 精确一致。

##### 现代工具三：$\mathrm{SO}(3)$ 球谐旋转与 Wigner-D 块对角矩阵递归关系

在高阶全景声（HOA）实时头部追踪（[第 14 章 §14.3](14_spatial-wearable-arrays.md#sec-14-3)）中，需要将 $(N_{\mathrm{sh}}+1)^2$ 维球谐声场系数向量 $\vec c=[\vec c_0^\top,\vec c_1^\top,\ldots,\vec c_{N_{\mathrm{sh}}}^\top]^\top$ 随三维刚体姿态 $\mathbf R\in\mathrm{SO}(3)$ 实时旋转。为什么无须先解码回扬声器再重新编码，而可以直接在球谐域做**分阶块对角矩阵乘法**？

物理与群论根源在于球面拉普拉斯—贝尔特拉米算子 $\nabla_{S^2}^2$ 具有完全的旋转不变性：对任意 $\mathbf R\in\mathrm{SO}(3)$，把球谐基 $Y_l^m(\mathbf R^{-1}\vec u)$ 旋转后仍是同一特征值 $-l(l+1)$ 的特征函数，因此必完全落在同阶 $l$ 的 $(2l+1)$ 维子空间内，绝不向 $l'\neq l$ 的其他阶次泄露。利用 $Z$-$Y$-$Z$ 欧拉角分解 $\mathbf R(\alpha,\beta,\gamma)=\mathbf R_z(\alpha)\mathbf R_y(\beta)\mathbf R_z(\gamma)$，绕 $z$ 轴旋转仅对复球谐 $e^{\mathrm{j}m\alpha}$ 施加对角相移，核心非对角混合全部浓缩在绕 $y$ 轴旋转 $\beta$ 的实正交 **Wigner 小 $d$ 矩阵** $d_{m',m}^{(l)}(\beta)$ 中：

$$\begin{aligned}
\mathbf D(\alpha,\beta,\gamma) &= \operatorname{blkdiag}\!\bigl(\mathbf D^{(0)},\mathbf D^{(1)},\ldots,\mathbf D^{(N_{\mathrm{sh}})}\bigr),\\
D_{m',m}^{(l)}(\alpha,\beta,\gamma) &= e^{-\mathrm{j}m'\alpha}\,d_{m',m}^{(l)}(\beta)\,e^{-\mathrm{j}m\gamma}\qquad(-l\le m',m\le l),\\
\text{实球谐低阶块 (ACN 序 }[W,Y,Z,X]\text{): }\quad
\mathbf R_{\mathrm{SH}}^{(0)} &= [1],\qquad
\mathbf R_{\mathrm{SH}}^{(1)} = \mathbf P_{\mathrm{ACN}}\mathbf R\,\mathbf P_{\mathrm{ACN}}^\top,
\end{aligned}\tag{18-24}$$

其中置换矩阵 $\mathbf P_{\mathrm{ACN}}$ 将 AmbiX 笛卡尔序 $[X,Y,Z]^\top$ 映射到 ACN 一阶序 $[Y,Z,X]^\top$（满足 $[Y,Z,X]^\top=\mathbf P_{\mathrm{ACN}}[X,Y,Z]^\top$）。对高阶 $l\ge 2$ 实球谐旋转阵 $\mathbf R_{\mathrm{SH}}^{(l)}\in\mathbb R^{(2l+1)\times(2l+1)}$，直接调用高阶阶乘三角公式易发生数值溢出；工程主流采用 **Ivanic–Ruedenberg 递归**（1996），把 $l$ 阶球谐拆为 $l=1$ 与 $l-1$ 阶基的张量积耦合，由已算得的 $\mathbf R_{\mathrm{SH}}^{(1)}$ 与 $\mathbf R_{\mathrm{SH}}^{(l-1)}$ 按纯乘加递推每一元素：

$$R_{m',m}^{(l)} = u_{m',m}^{(l)}\,U_{m',m}^{(l)} + v_{m',m}^{(l)}\,V_{m',m}^{(l)} + w_{m',m}^{(l)}\,W_{m',m}^{(l)}.$$

上式中标量系数 $u,v,w$ 仅依赖整数下标 $(l,m',m)$（可离线预存查表），$U,V,W$ 仅由 $\mathbf R_{\mathrm{SH}}^{(1)}$ 与 $\mathbf R_{\mathrm{SH}}^{(l-1)}$ 乘加构成，全程零高阶三角求值，且各阶块天然满足正交性 $(\mathbf R_{\mathrm{SH}}^{(l)})^\top\mathbf R_{\mathrm{SH}}^{(l)}=\mathbf I_{2l+1}$。与 $(N_{\mathrm{sh}}+1)^2$ 维稠密矩阵相乘的 $O(N_{\mathrm{sh}}^4)$ 相比，块对角旋转仅需 $\sum_{l=0}^{N_{\mathrm{sh}}}(2l+1)^2=O(N_{\mathrm{sh}}^3)$ 次乘加；五阶 HOA（$36$ 通道）可把每帧旋转乘加量从 $1296$ 降至 $286$，节省超过 $4.5$ 倍。

**极小一阶手算自检（$\beta=90^\circ$）**：一阶复球谐 Wigner 小 $d$ 矩阵（按 $m',m\in\{-1,0,+1\}$ 排列）的显式形式为：

$$d^{(1)}(\beta)=\begin{bmatrix}
\frac{1+\cos\beta}{2} & \frac{\sin\beta}{\sqrt{2}} & \frac{1-\cos\beta}{2}\\
-\frac{\sin\beta}{\sqrt{2}} & \cos\beta & \frac{\sin\beta}{\sqrt{2}}\\
\frac{1-\cos\beta}{2} & -\frac{\sin\beta}{\sqrt{2}} & \frac{1+\cos\beta}{2}
\end{bmatrix},\qquad
d^{(1)}(90^\circ)=\begin{bmatrix}
\frac{1}{2} & \frac{1}{\sqrt{2}} & \frac{1}{2}\\
-\frac{1}{\sqrt{2}} & 0 & \frac{1}{\sqrt{2}}\\
\frac{1}{2} & -\frac{1}{\sqrt{2}} & \frac{1}{2}
\end{bmatrix}.$$

直接相乘即验得 $\bigl(d^{(1)}(90^\circ)\bigr)^\top d^{(1)}(90^\circ)=\mathbf I_3$（每列平方和 $\frac{1}{4}+\frac{1}{2}+\frac{1}{4}=1$、任意异列点积为零）。在实球谐 ACN 序 $[W,Y,Z,X]^\top$ 下，将式(18-2)的 $\mathbf R_y(90^\circ)$ 代入式(18-24)得 $\mathbf R_{\mathrm{SH}}^{(1)}=\mathbf P_{\mathrm{ACN}}\mathbf R_y(90^\circ)\mathbf P_{\mathrm{ACN}}^\top=\begin{bmatrix}1 & 0 & 0\\ 0 & 0 & -1\\ 0 & 1 & 0\end{bmatrix}$，使一阶通道 $[Y,Z,X]^\top\mapsto[Y,-X,Z]^\top$、零阶 $W$ 不变，与绕 $+y$ 轴旋转 $90^\circ$ 将 $+x$ 压向 $-z$、将 $+z$ 抬向 $+x$ 完全吻合；在头追被动逆旋转场景（[§14.3](14_spatial-wearable-arrays.md#sec-14-3)）中，只需逐块取转置 $(\mathbf R_{\mathrm{SH}}^{(l)})^\top$ 即可零求逆还原世界系声像。

**配套练习双向直达表（第 0 章 `[★★★ 专题深化]` 题）**

本附录与[第 0 章 §0.6.3](00_math-foundations.md#sec-0-6-3) 的 5 道 `[★★★ 专题深化]` 纯 NumPy 练习一一对应；读完对应推导后可直接跳转动笔复算并运行核对：

| 第 0 章专题练习 | 核心考核内容 | 对应本附录推导小节 | 支撑的扩展/主线章节 |
|---|---|---|---|
| [E00-02](00_math-foundations.md#e00-02) | $\mathrm{SO}(3)$ 旋转复合非交换性、被动转置逆与刚体坐标映射 | [§18.1.2](#sec-18-1-2)～[§18.1.3](#sec-18-1-3) | 第 9 章 §9.4、第 14 章 §14.3 |
| [E00-10](00_math-foundations.md#e00-10) | 列主序 $\operatorname{vec}(\mathbf A\mathbf X\mathbf B)$、Kronecker 谱律与 Khatri–Rao 协同阵 | [§18.3.3](#sec-18-3-3)（图 179a） | 第 3 章 §3.3、第 12 章 §12.7 |
| [E00-12](00_math-foundations.md#e00-12) | NNLS 有效集 KKT 互补松弛检验与平滑 $\ell_1$ MM/IRLS 单调下降 | [§18.4.2](#sec-18-4-2)、[§18.4.4](#sec-18-4-4)（图 121、122） | 第 7 章 §7.2、第 12 章 §12.5 |
| [E00-15](00_math-foundations.md#e00-15) | $3\times 3$ 置换不变代价矩阵、贪心次优反例与匈牙利强对偶证书 | [§18.5.3](#sec-18-5-3)（图 180d） | 第 8 章 §8.1、第 9 章 §9.3、第 15 章 §15.4 |
| [E00-16](00_math-foundations.md#e00-16) | 柱/球贝塞尔递推、Legendre 正交解耦与球谐加法定理检验 | [§18.6.1](#sec-18-6-1)～[§18.6.3](#sec-18-6-3)（图 89） | 第 5 章 §5.8、第 14 章 §14.2 |

至此，全书从基础三维几何到球谐特殊函数、从复线性代数到高阶凸优化与统计推断的完整数学工具体系已全部齐备。读者在学习第 12～15 章扩展专题或开展工业算法推导时，可结合[第 0 章 §0.6.1 数学依赖速查表](00_math-foundations.md#sec-0-6-1)、[第 0 章 §0.6.3 十六道可运行基础练习](00_math-foundations.md#sec-0-6-3)与[附录 A 全书符号总表](16_appendix-symbols-math.md)相互印证，随查随用。

---

> 📄 本篇信息：配图 7 张 ｜ [回导读](00_overview.md)
