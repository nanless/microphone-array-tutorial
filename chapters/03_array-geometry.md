🌐 **简体中文** ｜ [English](../chapters_en/03_array-geometry.md)

> 第 3 章 · [导读首页](00_overview.md) ｜ 上一篇：[第 2 章](02_basics-signal-model.md) ｜ 下一篇：[第 4 章](04_doa-estimation.md)

---

## 3. 阵列几何形态

麦克风阵列该摆成一条直线、一个圆环、一块平面，还是分布在整个房间？本章围绕三个核心工程问题展开：麦克风摆在什么位置，哪些三维方向能够产生可区分的声学观测，以及实际硬件的通道与位置误差会怎样破坏这些几何差异。读完本章后，读者应能从任意三维阵元坐标手算出相对时延与导向矢量，分清三维几何镜像与窄带空间混叠，并能在明确噪声和频带前提下定量比较不同阵列方案。

| 记号或缩写 | 本章含义与单位 |
|---|---|
| $\vec r_m$、$\vec u$ | 第 $m$ 只麦克风的三维坐标（单位 $\mathrm{m}$）；从阵列指向声源的单位方向向量（无量纲） |
| $c,f,\lambda,\kappa$ | 声速（$\mathrm{m/s}$，算例取 $343\ \mathrm{m/s}$）、频率（$\mathrm{Hz}$）、波长 $\lambda=c/f$（$\mathrm{m}$）、波数 $\kappa=2\pi f/c$（$\mathrm{rad/m}$） |
| $\theta,\phi_{\mathrm{el}}$ | 水平方位角从 $+y$ 朝 $+x$ 为正；俯仰角从水平面朝 $+z$ 为正；代入三角函数时按弧度计 |
| 延迟求和（Delay-and-Sum Beamforming，DSB） | 按目标方向补偿传播相位后对多路信号做等权平均 |
| 白噪声增益（White Noise Gain，WNG） | 目标功率增益除以权重范数平方，衡量独立同方差传感器底噪下的信噪比倍率 |
| 到达时间差（Time Difference of Arrival，TDOA） | 两麦到达时刻的有向差 $\tau_{ij}=t_i-t_j$（单位 $\mathrm{s}$） |
| 半功率波束宽度（Half-Power Beamwidth，HPBW） | 主瓣两侧功率降到峰值一半（约 $-3.01\ \mathrm{dB}$）的交点间角宽；可视角域无交点时不强报数值 |

本章沿用第 2 章前向傅里叶核 $e^{-\mathrm{j}2\pi ft}$。音频通道、坐标矩阵行号与导向矢量分量必须严格按同一阵元顺序排列；除第 3.4 节与挡板讨论外，自由场公式默认各通道采样同步、全向且幅相响应一致。

<a name="sec-3-1"></a>

### 3.1 形态总览

![图8 常见麦克风阵列几何形态](../figures/fig08_geometries.png)

图 8 汇总了工业产品与学术研究中最常见的八种几何图景。读图时注意各平面子图旨在对比拓扑排布而非共用同一米制比例尺，我们按从简到繁的顺序逐幅看清它们的设计意图：

- **子图 (a) 与 (b) 同一双麦基线的端射与正横工作方向**：两幅子图画的是完全相同的两只蓝色麦克风（间距固定为 $4$ 个示意单位），唯一的区别是橙色平面波从哪个方向传来。(a) 中竖直波前沿基线连线从右向左传播，先后扫过右麦与左麦，属于**端射（endfire）**工作方式——TWS 耳机柄和手机上下双麦常将连线对准嘴部，配合延时相减抑制后方噪声；(b) 中水平波前垂直于基线从上向下传播，同时到达两麦，属于**正横（broadside）**工作方式——笔记本屏幕边框与平板电脑常把两麦左右排开，让正前方用户落在正横主轴上。这直观说明“端射／正横”描述的是目标方向相对基线的几何关系，而不是两套不同的双麦硬件。
- **子图 (c) 四麦均匀线阵（Uniform Linear Array，ULA）**：四只麦克风按相等间距 $d$ 排在同一直线上。在给定阵元数和无混叠间距下，它把全部阵元集中在单一轴向上以换取最大的轴向孔径，条形音箱与电视机顶盒广泛采用；代价是只能分辨绕阵列轴的一维张角，无法区分上下俯仰与前后镜像。
- **子图 (d) 四麦方阵／平面阵**：四只麦克风构成二维正方形（图中灰色虚线外接圆提示它同时也可看作 4 麦均匀圆阵）。因为同时拥有水平横向和纵向两条正交基线，它能够联合估计两个平面方向余弦；但只要阵列平面上下两侧都开放，上半空间与下半空间的对称镜像点仍会产生完全相同的到达时差。
- **子图 (e) 六麦均匀圆阵加中心麦（$6+1$ 麦 UCA）**：六只蓝色阵元沿圆周每隔 $60^\circ$ 均匀分布，圆心再放一颗红色星号标记的中心参考麦。它在水平面 $360^\circ$ 各方位上的投影孔径均衡，没有线阵的端射盲区，是桌面智能音箱与圆盘会议麦克风的经典构型。
- **子图 (f) 32 麦斐波那契（Fibonacci）近均匀球阵**：阵元按确定性球面螺旋网格铺满三维球壳，基线同时张满 $x,y,z$ 三个维度，在全空间 $4\pi$ 立体角内都没有平面镜像死角，常用于球谐声场录制、机器人听觉头与声学相机。
- **子图 (g) 12 麦对数螺旋阵（$r_k=r_0 a^k$）**：阵元沿极半径指数增长的螺旋线向外展开。内圈的短基线可用于较高频率，外圈的长基线有助于在较低频率收窄主瓣。非周期排布能打散规则网格常见的周期栅瓣，具体可用频带和视场仍需用完整阵列坐标核查（见[第 12 章](12_acoustic-imaging.md)）。
- **子图 (h) 分布式／非规则阵**：五个节点散布在房间尺度的不规则坐标上（灰色虚线标出阵列凸包）。跨度达数米的超长基线提供了极高的空间几何灵敏度与抗遮挡空间分集，但各节点往往拥有独立采样时钟与悬殊的直达混响比，必须配合第 10、13 章的跨设备时钟同步与分布式协同算法使用。

还要澄清一个初学者常有的误解：裸露的全向麦克风摆成圆阵或线阵后，硬件本身并不会自动形成指向性波束主瓣。几何位置只决定了不同方向声波在各通道间留下的时延差，真正的指向性主瓣与零陷是由后端信号处理权重合成出来的；同一套物理阵列换一组权重，就能得到截然不同的空间响应。

从双麦过渡到多麦，先看两只麦克风在三维空间中的能力上限：两只麦克风只能提供一个独立的标量时延观测。只有事先把声源限制在已知平面的一侧单值半圆内，一个时延才能唯一反解出一个角度；一旦放开到三维空间，拿一支铅笔当作两麦连线——固定笔杆不动，让一条与笔杆成夹角 $\beta$ 的射线绕笔杆转满一圈，扫出的正是一个圆锥面。锥面上无穷多个方向到两麦的路程差完全相等，都会产生同一个双麦时延，称为**锥面模糊（cone of confusion）**。要解开三维模糊并改善各向均匀性，就必须增加阵元并拓展阵列维数。

下表对比了六类主流多麦克风几何形态的方向覆盖范围、核心优缺点与常见载体。表格中的“覆盖”指纯几何布局可分辨的角度空间；“优缺点”概括该几何在波束增强以及子空间定位中的物理特性——例如多重信号分类（Multiple Signal Classification，MUSIC）或旋转不变子空间法（ESPRIT，详见[第 4 章 §4.6](04_doa-estimation.md#sec-4-6)）；“典型应用”仅列举常见产品形态，不代表脱离尺寸与频带后的绝对排名：

| 形态 | 覆盖 | 优点 | 缺点 | 典型应用 |
|---|---|---|---|---|
| **均匀线阵（ULA）** | 单侧一维 $\pm90^\circ$ | 具阵元平移不变与 Toeplitz 结构；同麦数同间距下单轴孔径最大 | 三维存在绕轴锥面模糊；靠近端射时 $\mathrm{d}\tau/\mathrm{d}\theta\to0$，测角误差急剧放大 | 条形音箱、长条会议终端 |
| **均匀圆阵（UCA）** | 水平 $360^\circ$ 全方位 | 水平各方位有效投影孔径均衡，无端射死角，适合环视寻向 | 有限阵元仅具离散旋转对称；单层共面圆环仍有上下半空间镜像歧义 | 桌面智能音箱、圆盘会议麦 |
| **方阵／平面阵** | 单侧半空间 | 两条非共线基线可联合估计三维方位角与俯仰角 | 阵列平面两侧对称镜像方向时延相同，需靠机身挡板或半空间先验消歧 | 墙面或屏幕嵌入式一体机 |
| **球阵（刚性／开放球）** | 全空间 $4\pi$ 立体角 | 三维各方向几何灵敏度均匀，可直接展开为正交球谐模式 | 体积与通道成本高；刚性球需散射流形，开放球在球贝塞尔零点处病态 | 机器人听觉头、全景声录制 |
| **螺旋阵／对数阵** | 视是否共面而定 | 短、长基线兼顾不同频带，非周期排布打散周期栅瓣 | 缺少平移不变结构，需按频带和视场检查方向歧义 | 声学相机成像、宽带研究 |
| **分布式／非规则阵** | 视节点三维张角而定 | 米级跨度提供高空间分集，显著提升抗遮挡与近场三维定位精度 | 节点常带独立晶振漂移、悬殊路径损耗与丢包，依赖时钟同步与自标定 | 大型多节点会议室、机器人网 |

结合具体场景读这张表，选型脉络就很清晰：如果桌面音箱只需定位围坐在四周的人声**水平 $360^\circ$ 方位**，平面均匀圆阵就能胜任；如果无人机或吊装设备还需要分辨声音来自上方还是下方，单层共面阵列就会遇到“平静湖面倒影”式的困境——湖面上空的飞鸟与水下对称位置的倒影，到湖面任意一处浮标的距离都分毫不差。同理，共面阵列上下两侧对称方向产生的到达时差完全相同，无法靠纯时延打破平面上下镜像，必须引入非共面的高度阵元，或借助机身刚性挡板的声影差异。

<a name="sec-3-1-1"></a>

#### 3.1.1 从坐标得到方向响应与三维坐标系对照

为了把上述几何形态统一纳入同一套公式，我们先交代阵元编号与坐标构造。

> **阵元下标约定（本章主线统一采用零起点 $m=0,\dots,M-1$）**
>
> 为贴合整数晶格与配套数组索引，本章除算例 3-1、算例 3-2 及其对应练习（E03-02、E03-05、E03-06、E03-12）外，其余各节与练习统一采用**零起点下标 $m=0,1,\dots,M-1$**，以**麦 0** 为参考阵元。它与全书其余章节默认的 **$1$ 起点下标 $m=1,2,\dots,M$** 仅差平移 $m'=m-1$：零起点的麦 0、麦 1、麦 $M-1$ 依次对应 $1$ 起点的麦 1、麦 2、麦 $M$，线阵总跨度恒为 $(M-1)d$。算例 3-1、算例 3-2 及上述四道练习则显式临时保留 $1$ 起点双麦记号 $x_1,x_2$，以直接衔接第 2 章。

在此约定下，沿 $+x$ 轴排列的均匀线阵坐标写作 $\vec r_m=(md,0,0)^\top$（$m=0,\dots,M-1$）。水平面半径为 $r$ 的 $M$ 麦均匀圆阵则写作 $\vec r_m=(r\cos\alpha_m,r\sin\alpha_m,0)^\top$，其中 $\alpha_m=2\pi m/M$ 是阵元自身在极坐标下从 $+x$ 轴逆时针量起的位置角；使用时注意把它与本书从 $+y$ 轴顺时针量起的声源方位角 $\theta$ 区分开。

由余弦定理或半角正弦可知，均匀圆阵相邻两麦的直线弦长为 $2r\sin(\pi/M)$。当 $M$ 为偶数时存在过圆心的对径麦对，最大两点间距恰为直径 $2r$；当 $M$ 为奇数时不存在对径麦对，最大麦距缩为 $2r\sin\bigl(\frac{M-1}{2M}\pi\bigr)<2r$。

接着把三维空间中的声源方向角 $(\theta,\phi_{\mathrm{el}})$ 一步步拆解成单位方向向量 $\vec u=[u_x,u_y,u_z]^\top$ 的三个直角坐标分量（三维球面坐标投影复习见[第 0 章 §0.1](00_math-foundations.md#sec-0-1)）：

1. **先做竖直方向分解**：声源射线从水平 $xy$ 平面向上抬起俯仰角 $\phi_{\mathrm{el}}\in[-90^\circ,90^\circ]$，由于 $\vec u$ 长度为 $1$，它在竖直 $+z$ 轴上的高度分量就是 $u_z=\sin\phi_{\mathrm{el}}$，落回水平 $xy$ 平面上的投影（“影子”）长度为 $\cos\phi_{\mathrm{el}}\ge0$。
2. **再在水平面内分解影子**：本书水平方位角 $\theta$ 以正横 $+y$ 轴为 $0^\circ$、顺时针偏向 $+x$ 轴为正，因此这段长为 $\cos\phi_{\mathrm{el}}$ 的水平影子对 $\theta$ 角的对边落在 $+x$ 轴上，得 $u_x=\cos\phi_{\mathrm{el}}\cdot\sin\theta$；邻边落在 $+y$ 轴上，得 $u_y=\cos\phi_{\mathrm{el}}\cdot\cos\theta$。可以随手平方相加验证模长：前两项平方和 $u_x^2+u_y^2=\cos^2\phi_{\mathrm{el}}$，再加上 $u_z^2=\sin^2\phi_{\mathrm{el}}$ 恒等于 $1$。

写出 $\vec u$ 之后，以第 $0$ 只麦克风 $\vec r_0$ 为参考，三维任意几何阵列的相对传播时延 $\tau_{m0}=t_m-t_0$ 与自由场远场导向矢量第 $m$ 个分量直接由内积给出：

$$\begin{aligned}
\vec u&=\begin{bmatrix}
\sin\theta\cos\phi_{\mathrm{el}}\\
\cos\theta\cos\phi_{\mathrm{el}}\\
\sin\phi_{\mathrm{el}}
\end{bmatrix},\\
\tau_{m0}&=-\frac{(\vec r_m-\vec r_0)^\top\vec u}{c},\\
a_m(f,\vec u)&=e^{-\mathrm{j}2\pi f\tau_{m0}}.
\end{aligned}\tag{3-1}$$

参考麦自身恒有 $\tau_{00}=0$、$a_0=1$。式(3-1)第二行里的负号源于一个直观的几何事实：$\vec u$ 从阵列**指向声源**，声波则逆着 $\vec u$ 方向飞来，内积 $(\vec r_m-\vec r_0)^\top\vec u$ 量出第 $m$ 麦相对参考麦“朝声源探出去”的投影距离。探出越远（内积为正），声波少走这段路、越早抵达，因此到达时刻差 $\tau_{m0}=t_m-t_0<0$ 取负号，代入前向核 $e^{-\mathrm{j}2\pi f\tau_{m0}}$ 后负负得正，呈正的导向超前相位。

固定频率 $f$，把三维空间里每个可能方向 $\vec u$ 对应的导向矢量 $\vec a(f,\vec u)=[a_0,\dots,a_{M-1}]^\top$ 汇集在一起，构成的连续向量集合称为**阵列流形（array manifold）**。初学时可以直接把它想成一张“**方向 $\to$ 多麦复数相位指纹**”的连续查找表：声波从哪个方向来，就在各麦克风间印下哪一条相位指纹；后续的定位与波束形成算法，本质上都是拿实测多通道数据去比对这张表。

用 [§2.3](02_basics-signal-model.md#sec-2-3) 手算过的水平面参数做一次快速核对：取线阵间距 $d=0.04\ \mathrm{m}$、$\theta=30^\circ$、$\phi_{\mathrm{el}}=0^\circ$，则 $\vec u=[0.5,\sqrt{3}/2,0]^\top$，第 $1$ 麦相对参考麦投影为 $0.04\times0.5=0.02\ \mathrm{m}$，算出 $\tau_{10}=-0.02/343\approx-58.31\ \mathrm{\mu s}$，$1\ \mathrm{kHz}$ 处导向相位为 $+20.99^\circ$，与第 2 章完全一致。

此外，将整座阵列在空间做刚体平移（所有 $\vec r_m$ 同加常向量 $\vec r_{\mathrm{shift}}$）时，$\vec r_m-\vec r_0$ 保持不变，远场相对导向矢量也完全不变；改选另一只麦克风作参考，也只是给整列 $\vec a(f,\vec u)$ 同乘一个公共相位因子，不改变跨通道相对信息。

**三维坐标系接口对照（本书约定、SOFA 与球谐余纬角）**：工程中加载实测 HRTF 数据库或球面阵列校准数据时，常见接口误差来自三维角度约定不一致。下图作为全书唯一权威的四套三维空间坐标系对照图，把本书水平方位/俯仰角、圆阵极坐标位置角、国际音频工程协会标准 **AES69（Spatially Oriented Format for Acoustics，简称 SOFA）** 以及球谐天顶余纬角的正方向与原点并排画在一起，后续各章涉及坐标换算时均直接回指此图。

![图138 全书四套三维空间坐标系与角度正负号统一对照](../figures/fig138_unified_3d_coordinates.png)

读图 138 时抓住三条最易撞车的正负号与原点切换规则即可（SOFA 局部右手笛卡尔轴的完整矩阵换算另见[附录 C §18.1.1 式(18-1)](18_appendix-advanced-math.md#sec-18-1-1)）：

- **方位角起算轴与转向**：本书水平方位角 $\theta$ 从正前方 $+y$ 朝正右方 $+x$ **顺时针**为正；SOFA 方位角则从正前 $+x$ 朝正左 $+y$ **逆时针**起算，满足 $\phi_{\mathrm{SOFA}} \equiv -\theta \pmod{360^\circ}$，而俯仰角同为 $\delta_{\mathrm{SOFA}}=\phi_{\mathrm{el}}\in[-90^\circ,+90^\circ]$；圆阵阵元位置角 $\alpha_m$ 则从 $+x$ 朝 $+y$ 逆时针量起，与 $\theta$ 互余。
- **俯仰角与余纬角的 $90^\circ$ 错位**：球谐域波束形成（见[附录 C §18.6.3](18_appendix-advanced-math.md#sec-18-6-3)、[§5.8](05_beamforming.md#sec-5-8)、[§14.2](14_spatial-wearable-arrays.md#sec-14-2) 与[附录 A §16.1](16_appendix-symbols-math.md#sec-16-1)）常采用从天顶 $+z$ 轴向下度量的**极角／余纬角（colatitude）** $\vartheta = 90^\circ - \delta_{\mathrm{SOFA}} \in [0^\circ, 180^\circ]$。水平赤道面对应的是 $\vartheta = 90^\circ$ 而非 $0^\circ$：若误把 SOFA 俯仰角 $\delta_{\mathrm{SOFA}}$ 直接传进余纬角接口，整圈水平赤道面（$\delta_{\mathrm{SOFA}}=0^\circ$）都会坍缩到头顶正上方 $(0,0,1)$，下半球声源（如 $\delta_{\mathrm{SOFA}}=-30^\circ$）也会被翻折到上半球且水平方位反转 $180^\circ$。

相关数值核对实现见[第 1 章空间相干与坐标核](../codes/chapters/ch01/core/spatial_coherence_and_dba.py)，`libmysofa` 的球面插值细节见[源码研究手册第 1 篇](../codes/chapters/ch00/research/01_spatial_and_tracking.md)。下表列出六个单位距离（$r=1\ \mathrm{m}$）方向在四套表示下的换算，供数据加载前核验：

| 物理方位描述 | 本书水平角 $\theta$ | SOFA 球坐标 $(\phi_{\mathrm{SOFA}}, \delta_{\mathrm{SOFA}})$ | 球谐余纬角 $\vartheta$ | SOFA 笛卡尔 $(x, y, z)\ [\mathrm{m}]$ |
|---|---|---|---|---|
| 水平正前方 | $0^\circ$ | $0^\circ,\ 0^\circ$ | $90^\circ$ | $(1, 0, 0)$ |
| 水平正右方 | $+90^\circ$ | $-90^\circ$（或 $270^\circ$）, $0^\circ$ | $90^\circ$ | $(0, -1, 0)$ |
| 水平正左方 | $-90^\circ$ | $+90^\circ,\ 0^\circ$ | $90^\circ$ | $(0, 1, 0)$ |
| 水平正后方 | $\pm 180^\circ$ | $180^\circ,\ 0^\circ$ | $90^\circ$ | $(-1, 0, 0)$ |
| 头顶正上方（天顶） | 任意（轴上奇点） | $0^\circ,\ +90^\circ$ | $0^\circ$ | $(0, 0, 1)$ |
| 右前 $30^\circ$、仰角 $+30^\circ$ | $+30^\circ$ | $-30^\circ$（或 $330^\circ$）, $+30^\circ$ | $60^\circ$ | $(0.75, -0.4330, 0.5)$ |

<a name="sec-3-1-2"></a>

#### 3.1.2 算例 3-1：双麦耳机的差分——1 cm 间距怎么做心形指向

无线蓝牙耳机（TWS）的耳柄只有几厘米长。设想把两颗间距仅 $d=1\ \mathrm{cm}$ 的理想全向麦克风沿嘴部方向一前一后端射排开；为衔接第 2 章双麦记号，本算例与算例 3-2 暂用 $1$ 起点记前麦 $x_1$、后麦 $x_2$，与零起点下标 $0,1$ 完全等价。

在 $1\ \mathrm{kHz}$ 语音中频处，波长 $\lambda=34.3\ \mathrm{cm}$，孔径连波长的三十分之一都不到。要是照搬第 2 章的等权延迟求和（DSB），全空间响应几乎是一个毫无方向区分度的圆球。微小设备究竟如何靠 $1\ \mathrm{cm}$ 间距做出“保留前方说话声、抑制后方噪声”的心形波束？答案就是[第 5 章 §5.3](05_beamforming.md#sec-5-3) 将系统展开的**一阶差分麦克风阵列（Differential Microphone Array，DMA）**。

在动笔算之前先想明白一个问题：如果直接把前麦 $x_1(t)$ 与乘了实增益 $g$ 的后麦 $x_2(t)$ 相减，写成 $y(t)=x_1(t)-g\,x_2(t)$，能不能抑制后方并保留前方？不能。记单程间距相位角为 $\phi_{\mathrm d}=2\pi fd/c$，前方来声在后麦产生滞后相位 $-\phi_{\mathrm d}$，后方来声在后麦产生超前相位 $+\phi_{\mathrm d}$；在实系数 $g$ 下，复共轭模长 $|1-ge^{-\mathrm{j}\phi_{\mathrm d}}|$ 与 $|1-ge^{+\mathrm{j}\phi_{\mathrm d}}|$ 恒相等，前后幅度响应永远严格对称。

顺带区分一点：前后对称未必都是“8 字形”。只有取等增益 $g=1$ 且小间距时，正横同相相消为零才呈 8 字形；取 $g=0$ 是单麦全向圆，取 $g=0.5$ 时正横仍留幅度 $|1-0.5|=0.5$（章末 [E03-05](#e03-05) 会复算这三档差异）。

要打破前后对称、精确抵消后方噪声，关键动作是在后麦通道上**人为串入一段等于麦间传播时间 $\tau_0=d/c$ 的电延迟**，然后再与前麦相减：

$$\begin{aligned}
y(t)&=x_1(t)-x_2(t-d/c),\\
Y(f)&=X_1(f)-e^{-\mathrm{j}2\pi fd/c}X_2(f).
\end{aligned}\tag{3-2}$$

式中 $x_1$ 为靠近嘴部的前麦，$x_2$ 为远离嘴部的后麦，第二行直接由 [§2.3.2](02_basics-signal-model.md#sec-2-3-2) 的傅里叶时移性质写出。下面分五步把 $d=0.01\ \mathrm{m}$、$c=343\ \mathrm{m/s}$、$f=1000\ \mathrm{Hz}$ 下的目标增益、后方零陷、底噪代价与失配敏感度全部算清：

1. **算单程端射传播时延与间距相位角**：本算例用 $\Delta\tau>0$ 记声波走完一段麦距 $d$ 的时间大小，

    $$\begin{aligned}
    \Delta\tau&=\frac{d}{c}=\frac{0.01}{343}
    \approx29.15\ \mathrm{\mu s},
    \end{aligned}$$

    在 $f=1\ \mathrm{kHz}$ 下折合单程间距相位角（本章统一记作 $\phi_{\mathrm d}$，以区分 §3.4 的通道相位偏差 $\Delta\phi_m$）为

    $$\begin{aligned}
    \phi_{\mathrm d}&=2\pi f\Delta\tau
    =\frac{2\pi\times1000\times0.01}{343}\\
    &\approx0.1832\ \mathrm{rad}\approx10.50^\circ.
    \end{aligned}$$

2. **看后方来声（$180^\circ$）：声学抢跑恰好被电延迟追平**：从正后方传来的干扰声先到达后麦 $x_2$，再花 $\Delta\tau=d/c$ 传到前麦 $x_1$，即 $x_1(t)=x_2(t-d/c)$。而式(3-2)恰好又给后麦 $x_2$ 补上了同样长的电延迟 $d/c$。两路信号在减法器入口处波形完全一致，相减后理想输出恒为 $y(t)=0$，在正后方形成精确的相消零陷。

3. **看前方来声（$0^\circ$）：提取半角公因子算剩余幅度**：从正前方嘴部传来的目标语音先到达前麦 $x_1$，晚 $\Delta\tau$ 才到后麦 $x_2$；接着后麦信号又被电延迟往后推迟了一个 $\Delta\tau$，两路一共错开了双倍时间 $2\Delta\tau$（即双倍相位角 $2\phi_{\mathrm d}\approx21.0^\circ$）。设单麦输入目标谱幅度归一化为 $1$，则输出复响应为 $1-e^{-\mathrm{j}2\phi_{\mathrm d}}$。不要跳步，提出半角中心相位因子 $e^{-\mathrm{j}\phi_{\mathrm d}}$ 凑出欧拉正弦式：

    $$\begin{aligned}
    1-e^{-\mathrm{j}2\phi_{\mathrm d}}
    &=e^{-\mathrm{j}\phi_{\mathrm d}}
    \bigl(e^{+\mathrm{j}\phi_{\mathrm d}}-e^{-\mathrm{j}\phi_{\mathrm d}}\bigr)\\
    &=e^{-\mathrm{j}\phi_{\mathrm d}}\,(2\mathrm{j}\sin\phi_{\mathrm d}).
    \end{aligned}$$

    由于 $|e^{-\mathrm{j}\phi_{\mathrm d}}|=1$ 且 $|\mathrm{j}|=1$，取模后（对未舍入的 $\phi_{\mathrm d}$ 计算，且 $\phi_{\mathrm d}\in(0,\pi)$）直接得到前方输出幅度：

    $$\begin{aligned}
    |Y|&=2\sin\phi_{\mathrm d}
    \approx2\sin(0.18318\ \mathrm{rad})\approx0.3643.
    \end{aligned}$$

    这个 $2\sin\phi_{\mathrm d}$ 在复平面上有一目了然的几何画面：$1$ 与 $e^{-\mathrm{j}2\phi_{\mathrm d}}$ 是单位圆上相隔圆心角 $2\phi_{\mathrm d}$ 的两个点，二者之差的模长恰好就是对应的**单位圆弦长**——把两腰为 $1$ 的等腰三角形沿角平分线对折，半弦长为 $\sin\phi_{\mathrm d}$，整条弦长自然等于 $2\sin\phi_{\mathrm d}$。

    换算成分贝为 $20\log_{10}0.3643\approx\mathbf{-8.77\ \mathrm{dB}}$（约 **$-8.8\ \mathrm{dB}$**）：前方语音虽然保留了下来，但 $1\ \mathrm{cm}$ 间距在 $1\ \mathrm{kHz}$ 下相位张角只有 $21^\circ$，弦长较短，使输出电平降低约 $8.8\ \mathrm{dB}$。

4. **算输出信噪比代价与抬音反算：为什么独立底噪“相减”反而让噪声功率翻倍？** 初学者容易以为“两路相减也会把底噪减掉”。设两颗麦克风各自的内部电路自噪声为 $v_1(t)$ 与 $v_2(t)$，均值为零、方差同为 $\sigma_v^2$ 且跨通道统计独立（故任意时延下互相关 $\mathbb{E}[v_1(t)v_2(t-d/c)]=0$）。经过式(3-2)减法器后，输出底噪为 $v_{\mathrm{out}}(t)=v_1(t)-v_2(t-d/c)$，计算其均方功率：

    $$\begin{aligned}
    \mathbb{E}\bigl[v_{\mathrm{out}}^2(t)\bigr]
    &=\mathbb{E}\bigl[v_1^2(t)\bigr]\\
    &\quad-2\mathbb{E}\bigl[v_1(t)v_2(t-d/c)\bigr]
    +\mathbb{E}\bigl[v_2^2(t-d/c)\bigr]\\
    &=\sigma_v^2-0+\sigma_v^2=2\sigma_v^2.
    \end{aligned}$$

    因为独立噪声交叉项为零，$(-1)^2=+1$，**两路独立噪声无论是相加还是相减，输出噪声功率都严格相加翻倍**，即底噪抬高 $10\log_{10}2\approx+3.01\ \mathrm{dB}$。一边是目标语音跌了 $8.77\ \mathrm{dB}$，一边是电路底噪涨了 $3.01\ \mathrm{dB}$，合起来输出白噪声信噪比共损失了 $8.77+3.01\approx\mathbf{11.78\ \mathrm{dB}}$（约 **$-11.8\ \mathrm{dB}$**）。

    不妨顺手做一次**抬音反算**：如果为了让前方人声听起来和单麦一样响，在减法器后串接 $+8.77\ \mathrm{dB}$（约 $2.745$ 倍幅度）的数字抬音，人声幅度确实回到了 $1$，但这级线性增益也会把已经翻倍的电路底噪再抬高 $+8.77\ \mathrm{dB}$。合算下来，输出底噪比单麦高出 **$+11.78\ \mathrm{dB}$**（噪声功率升至单麦的 $1/(2\sin^2\phi_{\mathrm d})\approx15.07$ 倍），白噪声信噪比依然净亏 $-11.78\ \mathrm{dB}$。频率越低、麦距越小，$\phi_{\mathrm d}$ 越趋近于零，这项抬音代价就越剧烈。

5. **看通道幅度失配最先破坏什么**：后方理想零陷全靠“$1-1=0$”。假如后麦灵敏度仅比前麦高了 $1\%$（即真实幅度比为 $1.01$，约 $+0.086\ \mathrm{dB}$ 的微小出厂公差），后方干扰相减后就不再为零，而是留下绝对幅度 $|1-1.01|=0.01$（相对单麦输入为 $20\log_{10}0.01=-40\ \mathrm{dB}$）。在绘制将前方主瓣峰值归为 $0\ \mathrm{dB}$ 的标准波束图时，还必须除以失配后的前方实际增益：

    $$\begin{aligned}
    |B_{\mathrm{front}}|
    &=|1-1.01\,e^{-\mathrm{j}2\phi_{\mathrm d}}|\\
    &=\sqrt{(1-1.01\cos 2\phi_{\mathrm d})^2+(1.01\sin 2\phi_{\mathrm d})^2}
    \approx0.3663,\\
    20\log_{10}\frac{0.01}{|B_{\mathrm{front}}|}
    &\approx20\log_{10}\frac{0.01}{0.3663}
    \approx-31.28\ \mathrm{dB}.
    \end{aligned}$$

    注意区分这两个分贝数字的分母：$-40\ \mathrm{dB}$ 是相对单麦输入的绝对残差，而 **$-31.3\ \mathrm{dB}$** 才是归到前方主瓣后的真实波束零陷深度。仅仅 $1\%$ 的增益偏差就把无穷深零陷填浅到了约 $-31\ \mathrm{dB}$，可见微型差分阵列对麦克风配对与产线校准的要求非常严苛（章末 [E03-12](#e03-12) 提供可试听的失配与补偿合成音频）。

若把上述计算推广到与端射轴成夹角 $\beta\in[0^\circ,180^\circ]$ 的任意水平方向，声波从前麦到后麦的传播相位为 $\phi_{\mathrm d}\cos\beta$，叠加上后路固定电延迟相位 $\phi_{\mathrm d}$，总滞后为 $\phi_{\mathrm d}(1+\cos\beta)$。在低频小间距极限 $\phi_{\mathrm d}=2\pi fd/c\to 0^+$ 下，由一阶泰勒展开 $1-e^{-\mathrm{j}x}\approx\mathrm{j}x$ 核对：

$$\begin{aligned}
&\frac{1-e^{-\mathrm{j}\phi_{\mathrm d}(1+\cos\beta)}}{1-e^{-\mathrm{j}2\phi_{\mathrm d}}}\\
&\qquad\approx\frac{\mathrm{j}\phi_{\mathrm d}(1+\cos\beta)}{\mathrm{j}2\phi_{\mathrm d}}
=\frac{1+\cos\beta}{2},
\end{aligned}$$

分子分母的 $\mathrm{j}\phi_{\mathrm d}$ 精确约去，归一化波束形状收敛到与频率无关的经典心形曲线（在 $0^\circ,90^\circ,180^\circ$ 处依次为 $1,0.5,0$）。

按白噪声增益定义 $\mathrm{WNG}(f)=|\vec w^H\vec a|^2/\|\vec w\|_2^2$ 核对式(3-2)：该差分器的权重向量为 $\vec w=[1,\,-e^{+\mathrm{j}\phi_{\mathrm d}}]^\top$（满足 $\vec w^H\vec x=X_1-e^{-\mathrm{j}\phi_{\mathrm d}}X_2$），其模长平方为 $\|\vec w\|_2^2=|1|^2+|-e^{+\mathrm{j}\phi_{\mathrm d}}|^2=1+1=2$，前方目标功率增益为 $|Y|^2=(2\sin\phi_{\mathrm d})^2=4\sin^2\phi_{\mathrm d}$，两者相除即得线性白噪声增益 $\mathrm{WNG}(f)=4\sin^2\phi_{\mathrm d}/2=2\sin^2\phi_{\mathrm d}$（$1\ \mathrm{kHz}$ 处即 $-11.78\ \mathrm{dB}$）。

后端即使串接低频提升均衡器拉平语音频响，也会把目标与自噪声按同一倍率放大而不改善 $\mathrm{WNG}_{\mathrm{dB}}$。更一般的任意角心形／超心形极坐标推导、高阶差分与低频 $1/f^3$ 噪声预算详见[第 5 章 §5.3.1](05_beamforming.md#sec-5-3-1)。

<a name="sec-3-1-3"></a>

#### 3.1.3 几何秩、镜像与相位歧义

为什么线阵有锥面模糊、平面阵有上下镜像、非共面阵才能唯一锁定三维方向？用线性代数里**基线矩阵的秩**一算就能彻底看透。把其余 $M-1$ 只麦克风相对参考麦 $\vec r_0$ 的三维基线向量 $\vec b_m^\top=(\vec r_m-\vec r_0)^\top$（$m=1,\dots,M-1$）逐行叠成 $(M-1)\times3$ 几何基线矩阵 $\mathbf G$，并把测得的 $M-1$ 个有向到达时差排成列向量 $\vec\tau=[\tau_{10},\dots,\tau_{M-1,0}]^\top\in\mathbb{R}^{M-1}$，式(3-1)的第二行就变成了一组关于三维方向向量 $\vec u$ 的线性方程组外加单位球面约束：

$$\mathbf G\vec u=-c\vec\tau,\qquad
\|\vec u\|_2=1.\tag{3-3}$$

矩阵 $\mathbf G$ 的秩 $\operatorname{rank}(\mathbf G)$ 通俗来说就是所有麦克风连线能撑开的**独立空间维数**（排成直线撑开 $1$ 维、铺成平面撑开 $2$ 维、立体垫高撑满 $3$ 维），它直接决定了这组纯时延方程锁住了几个空间自由度：

- **共线阵列（$\operatorname{rank}(\mathbf G)=1$）**：所有基线平行于同一条轴（如 $x$ 轴），方程组只锁住轴向分量 $u_x$。只要 $|u_x|<1$，剩下的 $u_y^2+u_z^2=1-u_x^2>0$ 在三维单位球面上切出一个半径为 $\sqrt{1-u_x^2}$ 的圆环，这就是锥面模糊（仅在端射极限 $u_x=\pm1$ 时圆环缩成单点）。往同一条直线上塞再多麦克风，行向量依然彼此共线，$\operatorname{rank}(\mathbf G)$ 永远是 $1$。
- **非共线平面阵列（$\operatorname{rank}(\mathbf G)=2$）**：比如铺在 $xy$ 水平面上的圆阵或方阵，所有基线的第 $3$ 列全为零（$b_{m,z}=0$）。方程组能唯一解出水平面内的两个方向余弦 $(u_x,u_y)$；只要 $u_x^2+u_y^2<1$，单位球约束 $u_z^2=1-u_x^2-u_y^2$ 就给出上下对称的正负两个实数解 $u_z=\pm\sqrt{1-u_x^2-u_y^2}$。例如水平面阵列测得 $u_x=0.3,u_y=0.4$，便有 $u_z=\pm\sqrt{0.75}\approx\pm0.866$，上半球和下半球的这两个镜像方向在平面内任意多只麦克风上留下的时延分毫不差（完整时延核对见 [E03-14](#e03-14)）。
- **三维非共面阵列（$\operatorname{rank}(\mathbf G)=3$）**：至少有一只麦克风跳出原平面（提供非零法向基线分量），使 $\mathbf G$ 满列秩为 $3$，此时在无噪有向 TDOA 下能唯一解出 $\vec u=-\mathbf G^+(c\vec\tau)$，其中 $\mathbf G^+=(\mathbf G^\top\mathbf G)^{-1}\mathbf G^\top$ 为满列秩时的 Moore–Penrose 伪逆（详见[第 0 章 §0.3.3](00_math-foundations.md#sec-0-3-3)）。

工程设计不能止步于“数学上满秩唯一”，还要紧接着追问**数值稳定性**。把平放在桌上的三麦平面阵比作一架三脚架（$\operatorname{rank}(\mathbf G)=2$），再把第四只麦垫高才能打破上下镜像。如果垫起一块 $4\ \mathrm{cm}$ 厚的实心木块，俯仰高度差稳健可测。

但如果只往第四只脚底下塞进几张 **A4 复印纸**（离面高度仅 $0.4\ \mathrm{mm}$），代数上 $\operatorname{rank}(\mathbf G)$ 依然等于 $3$，矩阵条件数却会暴涨百倍。此时测量时延里只要混入 $1\ \mathrm{\mu s}$ 微小抖动，无约束线性逆算出的法向分量就会剧烈失真，甚至冲出 $[-1,1]$ 的物理合法范围；§3.2.1 图 46 与章末 [E03-14](#e03-14) 将系统剖析四档高度的敏感性。

**[★★ 进阶选读] 到达时刻误差的几何费雪信息张量（初学可先跳过推导直接看三类阵列对比）**

几何基线矩阵还决定了时延误差如何放大为方向误差。先看直觉：若各通道到达时差 $\hat{\vec\tau}$ 存在零均值、等方差、互不相关的误差（协方差 $\sigma_\tau^2\mathbf I_{M-1}$），且 $\mathbf G$ 满列秩，那么无约束最小二乘解 $\hat{\vec u}_{\mathrm{lin}}=-c(\mathbf G^\top\mathbf G)^{-1}\mathbf G^\top\hat{\vec\tau}$ 只是对误差做了一次线性映射，其协方差阵为 $c^2\sigma_\tau^2(\mathbf G^\top\mathbf G)^{-1}$——这一二阶关系不要求误差服从高斯分布。

进一步，若误差源自各单麦独立的零均值高斯**到达时刻（TOA）**误差 $t_m=t_{m,\mathrm{true}}+e_m$（方差同为 $\sigma_t^2>0$），所有相对时差 $\tau_{m0}=t_m-t_0$ 都减去了同一个参考麦误差 $e_0$。

逐项计算协方差：对角方差为 $\operatorname{Var}(e_m-e_0)=2\sigma_t^2$，任意两不同时差的协方差为 $\operatorname{Cov}(e_m-e_0,e_k-e_0)=\operatorname{Var}(e_0)=\sigma_t^2$，因此时差协方差矩阵具有秩一修正结构 $\boldsymbol{\Sigma}_\tau=\sigma_t^2(\mathbf I_{M-1}+\vec 1\vec 1^\top)$。

借 Sherman–Morrison 公式（[第 0 章 §0.3.4](00_math-foundations.md#sec-0-3-4)）求其逆，直接相乘核验：

$$\begin{aligned}
&\left(\mathbf I_{M-1}+\vec 1\vec 1^\top\right)
\left(\mathbf I_{M-1}-\frac1M\vec 1\vec 1^\top\right)\\
&\qquad=\mathbf I_{M-1}+\left(1-\frac1M-\frac{M-1}{M}\right)\vec 1\vec 1^\top
=\mathbf I_{M-1},
\end{aligned}$$

故 $\boldsymbol{\Sigma}_\tau^{-1}=\sigma_t^{-2}(\mathbf I_{M-1}-\frac1M\vec 1\vec 1^\top)$。将其代入高斯模型的**无约束 $\mathbb{R}^3$** 费雪信息矩阵（[第 0 章 §0.5](00_math-foundations.md#sec-0-5)）：此处暂把 $\vec u\in\mathbb{R}^3$ 视为自由三维向量，尚未投影到单位球面 $\|\vec u\|_2=1$ 的切平面上。

展开 $\mathbf G^\top\boldsymbol{\Sigma}_\tau^{-1}\mathbf G$ 时逐项补全两步代数桥：因 $\mathbf G$ 第 $m$ 行为 $(\vec r_m-\vec r_0)^\top$（$m=1,\dots,M-1$）且 $m=0$ 对应零向量 $\vec r_0-\vec r_0=\vec 0$，可把求和下限补齐到 $m=0$：

$$\begin{aligned}
\mathbf G^\top\mathbf G
&=\sum_{m=0}^{M-1}(\vec r_m-\vec r_0)(\vec r_m-\vec r_0)^\top,\\
\mathbf G^\top\vec 1
&=\sum_{m=0}^{M-1}(\vec r_m-\vec r_0)
=M(\bar{\vec r}-\vec r_0),
\end{aligned}$$

式中 $\bar{\vec r}=\frac1M\sum_{m=0}^{M-1}\vec r_m$ 为阵列质心。再记质心坐标矩阵 $\mathbf R_c$ 第 $m$ 行为 $(\vec r_m-\bar{\vec r})^\top$，把 $\vec r_m-\vec r_0=(\vec r_m-\bar{\vec r})+(\bar{\vec r}-\vec r_0)$ 代入外积和，交叉项因 $\sum_{m=0}^{M-1}(\vec r_m-\bar{\vec r})=\vec 0$ 消去，便消掉了参考麦位置 $\vec r_0$：

$$\begin{aligned}
\operatorname{Cov}_{\text{i.i.d.\ TDOA}}(\hat{\vec u}_{\mathrm{lin}})
&=c^2\sigma_\tau^2\,(\mathbf G^\top\mathbf G)^{-1},\\
\mathbf F_u^{\text{i.i.d.\ TOA}}
&=\frac{1}{c^2}\mathbf G^\top\boldsymbol{\Sigma}_\tau^{-1}\mathbf G\\
&=\frac{1}{c^2\sigma_t^2}\left[\mathbf G^\top\mathbf G
-\frac{1}{M}(\mathbf G^\top\vec 1)(\mathbf G^\top\vec 1)^\top\right]\\
&=\frac{1}{c^2\sigma_t^2}\sum_{m=0}^{M-1}(\vec r_m-\bar{\vec r})(\vec r_m-\bar{\vec r})^\top\\
&=\frac{1}{c^2\sigma_t^2}\,\mathbf R_c^\top\mathbf R_c.
\end{aligned}$$

最终结果 $\mathbf R_c^\top\mathbf R_c$ 只与各麦相对质心的几何散布有关，与选哪只麦作参考无关。对比三类典型阵列的几何张量特征值，物理差异一目了然：

- **对称球阵**：$\mathbf R_c^\top\mathbf R_c\propto\mathbf I_3$，三个主轴特征值相等，三维全空间 CRLB 均匀各向同性；
- **水平平面圆阵（$M\ge3$）**：由圆周等分角 $\alpha_m=2\pi m/M$ 的离散三角正交和 $\sum_{m=0}^{M-1}\cos^2\alpha_m=\sum_{m=0}^{M-1}\sin^2\alpha_m=M/2$ 且 $\sum_{m=0}^{M-1}\cos\alpha_m\sin\alpha_m=0$，算得 $\mathbf R_c^\top\mathbf R_c=\operatorname{diag}(\frac{M}{2}r^2,\frac{M}{2}r^2,0)$，水平 $xy$ 面内各向同性，但沿 $z$ 轴特征值为 $0$（奇异）；
- **近共面正交阵**：$\mathbf G=\operatorname{diag}(d,d,h)$（$h\le d$）在独立时差噪声下最小特征值为 $\lambda_{\min}(\mathbf G^\top\mathbf G)=h^2$，法向分量方差按 $1/h^2$、标准差按 $1/h$ 放大。

**失效边界**：式(3-3)及上述几何张量都假定拿到了未缠绕的真实时差 $\vec\tau$；若仅在单一高频点观测模 $2\pi$ 缠绕的复相位，即使 $\operatorname{rank}(\mathbf G)=3$ 仍可能发生窄带空间混叠（判据见 §3.2.2）。

除了空间维数不足带来的全局模糊，同一阵列在不同入射角上的**局部测角灵敏度**也相差悬殊。回到麦 1 在 $x=0$、麦 2 在 $x=d$ 的线阵，有向时差 $\tau_{12}=d\sin\theta/c$ 对角度的导数在端射 $\theta\to\pm90^\circ$ 时趋于零——这与[第 2 章 §2.6.6](02_basics-signal-model.md#sec-2-6-6) 讨论的端射测角退化是同一个几何事实。

![图139 几何秩不足镜像模糊与端射 $1/\cos\theta$ 误差放大](../figures/fig139_rank_ambiguity_endfire_error.png)

图 139 将上述“全局几何歧义”与“局部端射误差放大”合并对照：左侧直观呈现 $\operatorname{rank}(\mathbf G)=1$ 的共线锥面模糊、$\operatorname{rank}(\mathbf G)=2$ 的平面上下镜像，以及 $\operatorname{rank}(\mathbf G)=3$ 垫高离面阵元后的唯一锁定；右侧展示一维线阵在固定时延抖动下，角误差如何随 $1/\cos\theta$ 逼近端射而陡升，并在越过最大物理时延 $\tau_{\max}=d/c$ 时跳出实数域。下面用一道算例看看同一个 $10\ \mathrm{\mu s}$ 时延误差在正横与端射附近会造成多大反差。

<a name="sec-3-1-4"></a>

#### 3.1.4 算例 3-2：端射灵敏度——同一个 10 μs 误差在不同方向的影响

沿用有向时差 $\tau_{12}=t_1-t_2=\frac{d}{c}\sin\theta$（其中 $\theta$ 按弧度代入求导），对 $\theta$ 求一阶微分并反解小角度扰动近似：

$$\begin{aligned}
\frac{\mathrm{d}\tau_{12}}{\mathrm{d}\theta}
&=\frac{d}{c}\cos\theta,\\
\delta\theta&\approx\frac{c\,\delta\tau_{12}}{d\cos\theta}.
\end{aligned}\tag{3-4}$$

式(3-4)清楚指出：**同样大小的时延测量误差 $\delta\tau_{12}$，换算成角度误差时必须除以投影余弦因子 $\cos\theta$**。

- **输入与设定**：取间距 $d=4\ \mathrm{cm}=0.04\ \mathrm{m}$ 的双麦基线（与 [§4.4](04_doa-estimation.md#sec-4-4) 算例一致），声速 $c=343\ \mathrm{m/s}$。设亚采样 TDOA 估计存在 $\delta\tau_{12}=10\ \mathrm{\mu s}$ 的误差（$16\ \mathrm{kHz}$ 下约 $0.16$ 个采样周期），分别核算正横 $\theta=0^\circ$ 与近端射 $\theta=85^\circ$ 处的测角偏差。
- **方向一：正横方向（$\theta=0^\circ$）**：此时 $\cos 0^\circ=1$，正弦曲线斜率最陡，一阶近似非常准确：

    $$\begin{aligned}
    \delta\theta&\approx\frac{343\times10\times10^{-6}}{0.04}
    =0.08575\ \mathrm{rad}\approx4.91^\circ.
    \end{aligned}$$

    即 $10\ \mathrm{\mu s}$ 时差误差在正横附近引起约 **$4.9^\circ$**（精确代入 $\arcsin(0.08575)\approx4.92^\circ$，两者几乎重合）。

- **方向二：近端射方向（$\theta=85^\circ$）**：这里不能套用一阶微分式（机械代入 $4.91^\circ/\cos 85^\circ\approx56.4^\circ$ 会严重失真），因为 $d=4\ \mathrm{cm}$ 的最大物理时延上限为 $\tau_{\max}=0.04/343\approx116.62\ \mathrm{\mu s}$，而真实角 $\theta=85^\circ$ 对应的真实时延 $\tau_{12}=(0.04/343)\sin 85^\circ\approx116.17\ \mathrm{\mu s}$ 已紧贴物理上限。此时正负两向误差高度不对称：

    - 若测量误差为 $+10\ \mathrm{\mu s}$，观测时延变为 $126.17\ \mathrm{\mu s}>\tau_{\max}$，导致 $c\hat\tau_{12}/d\approx1.082>1$，跳出反正弦 $[-1,1]$ 的实数定义域，不存在物理实角度。工程代码应显式记录越界标志，完整四组反演表见章末 [E03-02](#e03-02)；
    - 若测量误差为 $-10\ \mathrm{\mu s}$，先算得观测时延 $\hat\tau_{12}=116.1743-10=106.1743\ \mathrm{\mu s}$，再精确代入反正弦函数：

        $$\begin{aligned}
        \hat\theta&=\arcsin\!\left(
        \frac{343\times106.1743\times10^{-6}}{0.04}\right)\\
        &\approx65.57^\circ,
        \end{aligned}$$

        角度从 $85^\circ$ 偏到了 $65.6^\circ$，偏差达 **$19.4^\circ$**，约为正横方向同样时差误差的四倍。

- **工程启示与边界**：正因为线阵在端射附近存在“正偏越界、负偏放大数倍”的几何压缩效应，条形音箱若要求覆盖更宽的房间视角，要么拉大间距提高信噪比压低 $\delta\tau_{12}$，要么改用圆阵或多轴折线阵把边缘方向重新拉回高灵敏度投影区。

<a name="sec-3-2"></a>

### 3.2 四条设计规律

面对产品外壳与预算约束，筛选麦克风排布时可按以下四条规律依次排查：先定孔径与工作频带的电尺寸，再匹配目标覆盖角域，接着评估机身挡板散射，最后核算阵元数量带来的信噪比与计算开销。随后两道算例将把圆阵与线阵的关键数字逐一算清。

<a name="sec-3-2-1"></a>

#### 3.2.1 先看孔径、方向、挡板和麦数

1. **常规波束的角分辨尺度由孔径波长比决定（量级约 $\lambda/D$）**：直径 $7.5\ \mathrm{cm}$ 的桌面小圆阵在 $1\ \mathrm{kHz}$ 时孔径还不到四分之一波长，等权主瓣宽逾半周；要到 $4\ \mathrm{kHz}$ 以上主瓣才收窄到几十度量级（见下节算例 3-3）。高频虽然增大了电尺寸 $D/\lambda$，却同时把阵列推向空间混叠区并放大毫米级位置误差，因此孔径设计必须在低频分辨率与高频防混叠之间统筹兼顾。
2. **圆阵与线阵服务于不同的方向分布**：均匀线阵把全部孔径集中在正横轴附近，一旦声源偏到端射两侧，投影孔径与测角灵敏度同步缩水；均匀圆阵则在水平 $360^\circ$ 各方位保持均衡的有效投影孔径，三维球阵进一步补齐俯仰覆盖。远距离语音识别选线阵还是圆阵，取决于设备摆放位置、房间混响与说话人方位分布，不能脱离应用场景孤立排名；系统综述可参阅 [Kumatani、McDonough 与 Raj（2012）](https://doi.org/10.1109/MSP.2012.2205285) 及[课程讲义备份](https://course.ece.cmu.edu/~ece792/handouts/KumataniEtAl12.pdf)。
3. **刚性机身与挡板效应必须写进阵列流形**：实际麦克风很少悬空挂在自由场里，而是嵌在音箱圆柱壳体、屏幕边框或机器人头壳上。以半径 $a=5\ \mathrm{cm}$（直径 $10\ \mathrm{cm}$）的刚性球壳对径平齐嵌麦为例，空气质点法向速度在刚性表面被迫归零，低频段（$\kappa a\ll1$）气流绕行球体产生的偶极附加质量会把跨麦有效时延放大到自由场直径 $2a$ 的 **$1.5$ 倍**（Kuhn 1977，*JASA*）；高频段（$\kappa a\gg1$）则过渡为沿球面爬行的伍德沃思（Woodworth 1938）弧线绕射并伴随背面声影衰减。

   这在工程上会造成隐蔽的跨频测角偏移：对真实方位 $\theta=30^\circ$ 的同一位说话人，若算法仍按自由场直径 $10\ \mathrm{cm}$ 反算，低频瑞利区会错估成 **$48.6^\circ$**（偏大 $+18.6^\circ$），高频爬行波区则估成 **$30.8^\circ$**，致使宽带空间谱峰被拉宽分裂。

   更极端的是，低频只要 $|\theta|>41.8^\circ$、高频只要 $|\theta|>63.4^\circ$，实测时差就会超过自由场上限 $2a/c$ 而触发反正弦越界（完整推导见 [E03-17](#e03-17)）。因此刚性壳体应采用解析散射流形或消声室实测流形，不能简单折算成固定倍数的“虚拟自由场孔径”。

4. **麦克风数量受边际收益与硬件代价双重制约**：增加阵元数 $M$ 能提供更多干扰置零自由度并压低电路底噪。在目标同相、各通道自噪声独立同方差的理想基准下，等权 DSB 的线性白噪声增益为 $\mathrm{WNG}=M$，分贝值为 $\mathrm{WNG}_{\mathrm{dB}}=10\log_{10}M$，即**麦数每翻一倍，白噪声信噪比仅提升约 $3.01\ \mathrm{dB}$**：从 2 麦到 4 麦涨 $3\ \mathrm{dB}$，4 麦到 8 麦再涨 $3\ \mathrm{dB}$，8 麦到 16 麦才又涨 $3\ \mathrm{dB}$。与此同时，ADC 接口与 PCB 布线更复杂，协方差存储与逐帧更新需要 $O(M^2)$ 开销，一般稠密矩阵求逆还需要 $O(M^3)$ 开销。

**三维离面高度与数值条件数（近共面阵列的灵敏度对比）**：呼应第 2 条规律与 §3.1.3，为消除平面上下镜像而抬高一颗麦克风时，离面高度 $h$ 不仅决定了基线矩阵 $\mathbf G$ 是否满秩，更直接决定了法向误差放大倍数。

考察四只同步理想麦克风位于 $(0,0,0)$、$(0.04,0,0)$、$(0,0.04,0)$、$(0,0,h)\ \mathrm{m}$ 的正交阵列，基线矩阵为 $\mathbf G=\operatorname{diag}(0.04,0.04,h)$。若第三条相对时差出现扰动 $\Delta\tau_z$（前两条准确），对式(3-3)的线性方程直接求逆并减去真值，得到无约束法向分量偏移：

$$\begin{aligned}
\hat{\vec u}_{\mathrm{lin}}&=-c\mathbf G^{-1}\hat{\vec\tau},\\
\Delta\vec u_{\mathrm{lin}}
&=\hat{\vec u}_{\mathrm{lin}}-\vec u
=-c\mathbf G^{-1}\Delta\vec\tau,\\
\Delta u_{z,\mathrm{lin}}&=-\frac{c\,\Delta\tau_z}{h}.
\end{aligned}\tag{3-5}$$

在真实方向 $\vec u_+=(0.3,0.4,\sqrt{0.75})^\top$ 与 $+1\ \mathrm{\mu s}$ 第三时差扰动下，下图直观展示了三档离面高度 $h\in\{0.4,4,40\}\ \mathrm{mm}$ 的误差放大规律与上下镜像物理时差裕量：

![图46 近共面布局的无约束线性分量敏感性与镜像时差](../figures/fig46_near_planar_sensitivity.png)

读图 46 时可将左右两幅双对数坐标子图对照起来看：

- **子图 (a) 法向误差沿斜率 $-1$ 直线百倍攀升**：横轴为第四麦离面高度 $h$，纵轴为固定 $1\ \mathrm{\mu s}$ 扰动引起的无约束法向分量绝对偏差 $|\Delta u_{z,\mathrm{lin}}|=c|\Delta\tau_z|/h$。随着高度从 $40\ \mathrm{mm}$ 缩至 $0.4\ \mathrm{mm}$，二范数条件数 $\kappa_2(\mathbf G)$ 从 $1$ 升至 $100$，$|\Delta u_{z,\mathrm{lin}}|$ 从 $0.0086$ 放大百倍至 $0.8575$；一旦叠加在真实斜入射 $u_z\approx 0.8660$ 上，例如 $-1\ \mathrm{\mu s}$ 扰动就会算出 $\hat u_{z,\mathrm{lin}}=1.7235$，直接冲破 $|\hat u_z|\le 1$ 的物理可行域。
- **子图 (b) 上下镜像物理时差裕量沿斜率 $+1$ 直线百倍缩水**：真实方向与平面镜像方向在第三条基线上的物理时差间隔 $2hu_z/c$ 从 $201.99\ \mathrm{\mu s}$ 缩减至 $2.02\ \mathrm{\mu s}$。这提醒我们检查三维几何时，不能只看 $\operatorname{rank}(\mathbf G)=3$，还必须同步核查最小基线高度与条件数（完整四档数值表、俯仰角雅可比换算与球面约束求解见章末 [E03-14](#e03-14)）。

<a name="sec-3-2-2"></a>

#### 3.2.2 算例 3-3：6 麦圆环的数字

（初读者若想先看一维线阵栅瓣直觉，可先读 §3.2.3 与图 93，再回到本节看二维圆阵。）

桌面智能音箱最常见的一类构型是 6 麦均匀圆环。本节把内容拆成两层：**前半段主干**用四步简明算清几何间距、空间混叠频率、电尺寸与精确波束宽度；**后半段选读**再展开对偶格充分性证明与连续圆环贝塞尔 $J_0$ 推导，避免初学者在长推导里迷路。

取直径 $D=7.5\ \mathrm{cm}$（半径 $r=3.75\ \mathrm{cm}=0.0375\ \mathrm{m}$）、声速 $c=343\ \mathrm{m/s}$ 的理想自由场全向 6 麦圆环，按主干四步快速算清关键数字：

1. **第 1 步：算相邻麦距**。6 只麦克风每隔 $2\pi/6=\pi/3$（$60^\circ$）均匀分布在圆周上，顺次连线恰好构成一个内接正六边形。相邻两麦与圆心组成顶角 $60^\circ$ 的等腰三角形，故相邻弦长恰好等于半径：

    $$\begin{aligned}
    d&=2r\sin\!\left(\frac{\pi}{6}\right)
    =2\times0.0375\times0.5\\
    &=0.0375\ \mathrm{m}=3.75\ \mathrm{cm}.
    \end{aligned}$$

2. **第 2 步：从相邻弦长保守估算到正六边形层间距精确混叠上限**。先套用相邻两麦半波长充分条件 $d\le\lambda/2$ 做快速估算，得保守检查频率 $f_{\mathrm{check}}=c/(2d)=343/(2\times0.0375)\approx4573\ \mathrm{Hz}$（约 $4.6\ \mathrm{kHz}$）：低于该频率，任意相邻麦对的相位差都不超过 $\pm\pi$，自然无混叠。

    但在 $16\ \mathrm{kHz}$ 采样（最高频率 $8\ \mathrm{kHz}$）下，圆环真正的水平无混叠上限是 **$5.28\ \mathrm{kHz}$**，对应临界条件 $d<\lambda/\sqrt{3}\approx0.577\lambda$；严格证明见 [Tucker、Zhao、Ahmad 与 Potter 2022（*IEEE SPL* §V-B）](https://doi.org/10.1109/LSP.2022.3224834) 及[公开全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC9757818/)。把 6 个顶点坐标按 $\alpha_m=m\pi/3$ 全部列出来一眼就能看清：$(d,0)$、$(\tfrac12 d,+\tfrac{\sqrt{3}}{2}d)$、$(-\tfrac12 d,+\tfrac{\sqrt{3}}{2}d)$、$(-d,0)$、$(-\tfrac12 d,-\tfrac{\sqrt{3}}{2}d)$、$(\tfrac12 d,-\tfrac{\sqrt{3}}{2}d)$，它们正好分成三组落在 $y=-\frac{\sqrt{3}}{2}d$、$y=0$、$y=+\frac{\sqrt{3}}{2}d$ **三条水平平行线上，相邻层间距为 $d_\perp=\frac{\sqrt{3}}{2}d$**。

    比较正前方 $\theta=0^\circ$（$\vec u=[0,1,0]^\top$）与正后方 $\theta=180^\circ$（$\vec v=[0,-1,0]^\top$）时，方向差 $\vec u-\vec v=[0,2,0]^\top$ 只看 $y$ 坐标，圆环沿 $y$ 轴退化为层距 $d_\perp=\frac{\sqrt{3}}{2}d$ 的三层线阵。要求层距严格小于半波长，即

    $$\begin{aligned}
    d_\perp=\frac{\sqrt{3}}{2}d<\frac{\lambda}{2}
    \quad\Longleftrightarrow\quad
    d<\frac{\lambda}{\sqrt{3}}\approx0.577\lambda.
    \end{aligned}$$

    代入 $d=0.0375\ \mathrm{m}$，算得精确临界混叠频率 $f_*=c/(\sqrt{3}d)\approx\mathbf{5280.8\ \mathrm{Hz}}$（约 $5.28\ \mathrm{kHz}$）。

    为什么一般三维阵列也遵循同一条整周规律？把每个通道的复相位想成一块时钟表盘：指针多转整整几圈（差 $2\pi$ 的整数倍），停在表盘上的位置完全重合。对比两不同允许方向 $\vec u\ne\vec v$ 在基线 $\vec b_m=\vec r_m-\vec r_0$ 上的导向相位，要求 $a_m(f,\vec u)=a_m(f,\vec v)$ 就是要求相位差 $\frac{2\pi}{\lambda}\vec b_m^\top(\vec u-\vec v)=2\pi k_m$（$k_m\in\mathbb{Z}$），两边同除以 $2\pi$ 即得到完全混叠的充要条件（$\mathbb{Z}$ 为整数集）：

    $$\begin{aligned}
    \frac{\vec b_m^\top(\vec u-\vec v)}{\lambda}&\in\mathbb{Z}
    \qquad(m=1,\dots,M-1).
    \end{aligned}\tag{3-6}$$

3. **第 3 步：核算孔径与波长之比**。圆环外径 $D=2r=7.5\ \mathrm{cm}=0.075\ \mathrm{m}$，对比 $1\ \mathrm{kHz}$ 与 $4\ \mathrm{kHz}$ 的电尺寸：

    - 在 $1\ \mathrm{kHz}$ 处：波长 $\lambda=343/1000=0.343\ \mathrm{m}$，孔径波长比 $D/\lambda\approx0.219$——**整座圆环只有约五分之一波长大**；
    - 在 $4\ \mathrm{kHz}$ 处：波长 $\lambda=343/4000=0.08575\ \mathrm{m}$，孔径波长比 $D/\lambda\approx0.875$——直径已接近一个完整波长。

4. **第 4 步：精确计算圆环的等权波束宽度**。$\lambda/D$ 在 $1\ \mathrm{kHz}$ 与 $4\ \mathrm{kHz}$ 下分别约 $4.57\ \mathrm{rad}$ 与 $1.14\ \mathrm{rad}$，仅作量级参考，不能把线阵的 $0.886\lambda/D$ 直接套给圆环。记波数 $\kappa=2\pi f/c$，来波在麦 $m$ 的传播相位为 $\kappa\,\vec r_m^\top\vec u_\theta$，指向 $\theta_0$ 的延迟求和权重乘上共轭补偿相位 $e^{-\mathrm{j}\kappa\vec r_m^\top\vec u_{\theta_0}}$，两相相乘指数相减即得残余相位 $\psi_m$（改换参考麦仅多出公共相移而不改幅值 $|B|$）。对 6 麦（不含中心第 7 麦）做等权平均：

    $$\begin{aligned}
    \vec u_\theta&=(\sin\theta,\cos\theta,0)^\top,\\
    \psi_m&=\kappa\,\vec r_m^\top(\vec u_\theta-\vec u_{\theta_0}),\\
    B(f,\theta;\theta_0)
    &=\frac1M\sum_{m=0}^{M-1}e^{\mathrm{j}\psi_m}.
    \end{aligned}\tag{3-7}$$

    在目标方向 $\theta=\theta_0$ 上恒有 $B=1$。从 $0^\circ$ 向两侧扫描并二分求解半功率点 $|B(f,\theta;0^\circ)|^2=1/2$（约 $-3.0103\ \mathrm{dB}$），数值求根结果如下表（复算见[本章数值实验套件](../codes/chapters/ch03/chapter03_experiments.py)）：

| 频率（kHz） | 电尺寸 $D/\lambda$ | 6 麦圆环精确 HPBW（°） | 物理表现与工程判断 |
|---:|---:|---:|---|
| $1$ | $0.219$ | $220.23$ | 左右半功率点位于 $\pm110.12^\circ$，主瓣跨过半圆，低频方向选择性极弱 |
| $4$ | $0.875$ | $47.31$ | 主瓣收窄至四十余度，已具备清晰的水平方向聚焦能力 |

注意 $1\ \mathrm{kHz}$ 下圆环在 $360^\circ$ 全方位扫描，单侧半宽 $110.12^\circ$ 乘 $2$ 得 $220.23^\circ>180^\circ$ 完全合理，不可与仅在 $[-90^\circ,90^\circ]$ 单侧区间定义的线阵混为一谈。

**[★★ 进阶选读] 为什么 $d<\lambda/\sqrt{3}$ 对水平面内任意两方向都充分？（对偶格最短格矢证明）**

前面检验 $0^\circ$ 与 $180^\circ$ 只说明了 $d<\lambda/\sqrt{3}$ 是无混叠的**必要条件**——会不会存在某对斜向方向在更低频率就先发生混叠？把方向差向量除以波长记为 $\vec w=(\vec u-\vec v)/\lambda$，先看一个直观画面再动笔。

把 $\vec w$ 想成二维波数地图上的“物理波数差”：任意两水平单位向量之差的长度都不超过直径 $2$，所以一切真实方向对对应的 $\vec w$ 全落在原点周围半径 $2/\lambda$ 的圆盘内。而让全部基线相位同时绕整圈的“混叠危险点”构成一片规则网格（即**对偶格／倒易格**，对照[第 2 章 §2.6.5](02_basics-signal-model.md#sec-2-6-5)）。只要离原点最近的非零危险点比圆盘半径 $2/\lambda$ 更远，圆盘里就碰不着任何危险点，水平面内所有方向对都安全。下面分三步算清这段最短距离：

- **① 找出晶格原胞基矢**：以 $\vec r_0=(d,0)^\top$ 为参考，令两条六角原胞基矢为 $\vec v_1=(-\frac12 d,\frac{\sqrt{3}}{2}d)^\top$ 与 $\vec v_2=(-\frac12 d,-\frac{\sqrt{3}}{2}d)^\top$。逐一核对，其余五条平面基线 $\vec b_m=\vec r_m-\vec r_0$（$m=1,\dots,5$）依次等于 $\vec v_1$、$2\vec v_1+\vec v_2$、$2\vec v_1+2\vec v_2$、$\vec v_1+2\vec v_2$、$\vec v_2$，全都是 $\vec v_1,\vec v_2$ 的整系数线性组合。记原胞基矩阵 $\mathbf V=[\vec v_1,\vec v_2]$，因此式(3-6)成立当且仅当 $\mathbf V^\top\vec w=[k_1,k_2]^\top\in\mathbb{Z}^2$。
- **② 求对偶基矢与最短非零格矢模长**：对 $\mathbf V^\top\vec w=[k_1,k_2]^\top$ 两边左乘 $(\mathbf V^\top)^{-1}$，记对偶基矩阵 $[\vec w_1,\vec w_2]=(\mathbf V^\top)^{-1}$（满足正交对偶条件 $\vec v_i^\top\vec w_j=\delta_{ij}$），得到 $\vec w=k_1\vec w_1+k_2\vec w_2$。写出 $2\times 2$ 矩阵 $\mathbf V^\top$（行列式 $\det\mathbf V^\top=\frac{\sqrt{3}}{2}d^2$）并按二阶求逆公式直接验算：

    $$\begin{aligned}
    (\mathbf V^\top)^{-1}
    &=\begin{bmatrix}
    -\frac{d}{2} & \frac{\sqrt{3}}{2}d\\
    -\frac{d}{2} & -\frac{\sqrt{3}}{2}d
    \end{bmatrix}^{-1}
    =\frac{2}{\sqrt{3}d^2}
    \begin{bmatrix}
    -\frac{\sqrt{3}}{2}d & -\frac{\sqrt{3}}{2}d\\
    \frac{d}{2} & -\frac{d}{2}
    \end{bmatrix}\\
    &=\begin{bmatrix}
    -\frac{1}{d} & -\frac{1}{d}\\
    \frac{1}{\sqrt{3}d} & -\frac{1}{\sqrt{3}d}
    \end{bmatrix},
    \end{aligned}$$

    两列即 $\vec w_1=(-1/d,+\frac{1}{\sqrt{3}d})^\top$ 与 $\vec w_2=(-1/d,-\frac{1}{\sqrt{3}d})^\top$（可核对 $\vec v_1^\top\vec w_1=1$、$\vec v_1^\top\vec w_2=0$）。任意非零整数对 $(k_1,k_2)$ 的格矢模平方为：

    $$\begin{aligned}
    \|k_1\vec w_1+k_2\vec w_2\|_2^2
    &=\left(-\frac{k_1+k_2}{d}\right)^2
    +\left(\frac{k_1-k_2}{\sqrt{3}d}\right)^2\\
    &=\frac{4(k_1^2+k_1k_2+k_2^2)}{3d^2}.
    \end{aligned}$$

    因非零整数对必满足 $k_1^2+k_1k_2+k_2^2=(k_1+\frac12 k_2)^2+\frac34 k_2^2\ge 1$，对偶格最短非零格矢模长严格为 $\|\vec w\|_{\min}=\frac{2}{\sqrt{3}d}$。

- **③ 比较最大物理波数差与最短格矢**：任意两不同水平单位向量必满足 $0<\|\vec u-\vec v\|_2\le 2$，故

    $$\begin{aligned}
    \|\vec w\|_2&=\frac{\|\vec u-\vec v\|_2}{\lambda}
    \le\frac{2}{\lambda}<\frac{2}{\sqrt{3}d}
    =\|\vec w\|_{\min}
    \quad\Longleftrightarrow\quad
    d<\frac{\lambda}{\sqrt{3}}.
    \end{aligned}$$

只要 $d<\lambda/\sqrt{3}$，物理向量 $\vec w$ 就够不着任何非零对偶格点，从而证明式(3-6)对水平面内任意方向对都无解；在等号 $\lambda_*=\sqrt{3}d$ 处 $0^\circ$ 与 $180^\circ$ 完全混叠，[E03-08](#e03-08) 还在 $8\ \mathrm{kHz}$ 显式构造出一对水平混叠方向。需注意该充要条件仅针对水平窄带混叠，单层共面圆环在全频段仍存在 §3.1.3 的上下平面镜像。

**[★★ 进阶选读] 连续圆环 $J_0$ 近似、相位模式与 $6+1$ 中心麦填平盲区**

当声源抬高仰角至 $(\theta,\phi_{\mathrm{el}})$ 时，将圆环坐标 $\vec r_m=(r\cos\alpha_m,r\sin\alpha_m,0)^\top$ 代入式(3-1)得空间相位 $\kappa r\cos\phi_{\mathrm{el}}\sin(\theta+\alpha_m)$，相当于把圆环有效投影半径缩短为 $r_{\mathrm{eff}}=r\cos\phi_{\mathrm{el}}$，水平主瓣随之按 $1/\cos\phi_{\mathrm{el}}$ 展宽。固定仰角 $\phi_{\mathrm{el}}$ 下考察方位偏差 $\Delta\theta=\theta-\theta_0$，先用正弦和差化积改写残余相位：

$$\sin(\theta+\alpha)-\sin(\theta_0+\alpha)
=2\sin\frac{\Delta\theta}{2}
\cos\!\left(\alpha+\frac{\theta+\theta_0}{2}\right).$$

令 $M\to\infty$ 把式(3-7)转为圆周积分，并套用[附录 C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1) 的零阶柱贝塞尔积分 $\frac{1}{2\pi}\int_0^{2\pi} e^{\mathrm{j}z\cos\varphi}\,\mathrm{d}\varphi=J_0(z)$（详参 Van Trees 2002，Part IV 第 4 章；Rafaely 2019），得连续圆环阵因子与窄波束宽度：

$$\begin{aligned}
B_{\mathrm{ring}}(\Delta\theta,\phi_{\mathrm{el}})
&=J_0\!\left(2\kappa r\cos\phi_{\mathrm{el}}
\sin\frac{\Delta\theta}{2}\right),\\
\mathrm{HPBW}_{\mathrm{ring}}
&\approx\frac{2x_{\mathrm{hp}}}{\pi}
\frac{\lambda}{D\cos\phi_{\mathrm{el}}}
\approx\frac{0.717\,\lambda}{D\cos\phi_{\mathrm{el}}}
\quad(\mathrm{rad},\; D\cos\phi_{\mathrm{el}}\gg\lambda).
\end{aligned}$$

式中 $x_{\mathrm{hp}}\approx1.1264$ 是 $J_0(x)=1/\sqrt{2}$ 的正根。直接反解 $2\kappa r\sin(\Delta\theta/2)=x_{\mathrm{hp}}$ 得水平主瓣 $1\ \mathrm{kHz}$ 为 $220.28^\circ$、$4\ \mathrm{kHz}$ 为 $47.31^\circ$，与 6 麦离散值吻合到 $0.05^\circ$ 以内；同时 $J_0$ 第一旁瓣电平达 $|J_0(3.8317)|\approx0.4028$（**$-7.90\ \mathrm{dB}$**），高于均匀线阵的 $-13.26\ \mathrm{dB}$，因为阵元全集中在了外缘。

再把水平平面波在圆周上的相位核 $e^{\mathrm{j}\kappa r\cos\varphi}$ 按圆周角 $\varphi$ 展开为傅里叶级数，就得到 **Jacobi–Anger 展开**（[附录 C §18.6.1 式(18-18)](18_appendix-advanced-math.md#sec-18-6-1)）：

$$e^{\mathrm{j}\kappa r\cos\varphi}
=\sum_{n=-\infty}^{\infty}\mathrm{j}^n\,J_n(\kappa r)\,e^{\mathrm{j}n\varphi}.$$

其中 $e^{\mathrm{j}n\varphi}$ 是沿圆周旋转 $n$ 周的第 $n$ 阶**相位模式**，$J_n(\kappa r)$ 是该模式的径向增益。开放圆环只采样入射波，一旦 $J_n(\kappa r)=0$，圆周各点声压叠加就会发生驻波相消零陷：对零阶全向模式，首个零点 $J_0(2.4048)=0$ 在 $r=3.75\ \mathrm{cm}$ 处恰好落在 **$f_0=2.4048\,c/(2\pi r)\approx3.50\ \mathrm{kHz}$**。

在 $M=6$ 麦离散圆环上，等角采样在 $3.50\ \mathrm{kHz}$ 仅漏出微弱的 $6$ 阶混叠残余，幅值上界不足 $2|J_6(2.4048)|\approx\mathbf{0.0068}$；若只靠外圈 6 麦强行均衡零阶模式，该频点会把传感器底噪放大百倍以上。

**为什么图 8(e) 的 $6+1$ 中心麦能一举填平 $J_0=0$ 盲区？** 因为中心麦正好位于半径 $r_{\mathrm{center}}=0$ 的圆心，它的零阶径向权重在一切频率上恒为 $J_0(\kappa\cdot 0)=J_0(0)=1$，永远不会掉进驻波零点。加入这颗中心参考麦后，全向模式响应不再随外圈一起归零——哪怕直接做 $6+1$ 路等权平均，在 $3.50\ \mathrm{kHz}$ 处响应也能稳托在约 $1/7$ 以上，彻底化解了均衡时的百倍底噪放大。需同时分清边界：中心麦修补的是 $3.50\ \mathrm{kHz}$ 的**零阶驻波盲区**，它本身并不能消除 $8\ \mathrm{kHz}$ 下的水平空间混叠（验证见 [E03-08](#e03-08)）。

**高于 $5.28\ \mathrm{kHz}$ 的多频联合消歧（看图 47）**：遇到高于 $5.28\ \mathrm{kHz}$ 的语音高频段，工程上常用两条思路：定位时利用宽带语音在多个频点联合评分，波束增强时用低频定位角引导高频权重。

做多频联合判向有一个核心代数细节：**说话人在不同频点上的原始发声复幅度本来就各不相同且未知**。因此不能要求候选方向在每个频点预测相同的绝对谱值，而必须先在每个频点用最小二乘消去未知公共复幅度 $\beta$，只比较跨通道相对流形的归一化空间相干模值 $\rho_f$ 与归一化残差能量 $\epsilon_f$。记某频点真实方向导向为 $\vec a_t$、候选方向导向为 $\vec a_c$（均非零）：

$$\begin{aligned}
\hat\beta&=\underset{\beta\in\mathbb{C}}{\arg\min}
\|\vec a_t-\beta\vec a_c\|_2^2
=\frac{\vec a_c^H\vec a_t}{\vec a_c^H\vec a_c},\\
\rho_f&=\frac{|\vec a_c^H\vec a_t|}{\|\vec a_c\|_2\|\vec a_t\|_2},\\
\epsilon_f&=\frac{\|\vec a_t-\hat\beta\vec a_c\|_2^2}
{\|\vec a_t\|_2^2}=1-\rho_f^2.
\end{aligned}\tag{3-8}$$

式(3-8)的几何画面很直接：$\hat\beta\vec a_c$ 是把真实观测流形 $\vec a_t$ 正交投影到候选方向 $\vec a_c$ 张成的一维复直线上，投影系数 $\hat\beta$ 恰好令残差向量 $\vec a_t-\hat\beta\vec a_c$ 与 $\vec a_c$ 正交。由复勾股定理 $\|\vec a_t\|_2^2=\|\hat\beta\vec a_c\|_2^2+\|\vec a_t-\hat\beta\vec a_c\|_2^2$ 两边同除以 $\|\vec a_t\|_2^2$，投影占比就是 $\rho_f^2$，剩余垂直误差占比自然等于 $1-\rho_f^2$。图 47 用本例 6 麦圆环直观演示了这一消歧机制：

![图47 六麦圆环两方向的多频相对流形比较](../figures/fig47_hexagon_multifrequency.png)

读图 47 时可分两步对照几何对称性与双频分辨力：

- **子图 (a) 水平几何与混叠方向对**：在 $xy$ 水平面标出六颗圆环麦克风坐标，以及关于 $+x$ 轴对称的真实方向 $\vec u$（方位角约 $48.69^\circ$）与假方向 $\vec v$（方位角约 $131.31^\circ$），两者在六条基线上的路程差投影恰好是 $8\ \mathrm{kHz}$ 波长的整数倍。
- **子图 (b) 双频归一化空间相干扫描**：横轴为候选水平方位角 $0^\circ$～$180^\circ$，纵轴为式(3-8)的归一化相干功率 $\rho_f^2$。$8\ \mathrm{kHz}$ 虚线在真方向 $\vec u$ 与假方向 $\vec v$ 两处同时升至 $1$（单频完全混叠），而 $4\ \mathrm{kHz}$ 实线在假方向 $\vec v$ 处压低到了 $1/9\approx0.111$（归一化残差 $\epsilon_f=8/9$），干净利落地解开了 $8\ \mathrm{kHz}$ 的单频歧义。

完整六通道手算、合成双频音频核验，以及“$2\ \mathrm{kHz}$ 与 $4\ \mathrm{kHz}$ 倍频关系下依然共同混叠”的线阵反例见章末 [E03-15](#e03-15)。这也提醒我们：宽带消歧取决于实际频点组合是否打破公倍整周关系，而非简单增加频点个数。

<a name="sec-3-2-3"></a>

#### 3.2.3 算例 3-4：ULA 主瓣宽度计算

再拿一条紧凑型 4 麦均匀线阵检验第 2 章窄主瓣近似公式在低频与高频的适用边界。先把式(3-7)特化到沿 $+x$ 轴排列的均匀线阵 $\vec r_m=(md,0,0)^\top$（$m=0,\dots,M-1$）：每麦残余相位满足 $\psi_m=m\psi$，其中相邻两麦相位差 $\psi=\kappa d(\sin\theta-\sin\theta_0)=\frac{2\pi d}{\lambda}(\sin\theta-\sin\theta_0)$。对公比 $e^{\mathrm{j}\psi}$ 做有限等比数列求和并提取半角因子（完整步骤见[第 0 章 §0.2.2 式(0-9)](00_math-foundations.md#sec-0-2-2)）：

$$\begin{aligned}
\sum_{m=0}^{M-1}e^{\mathrm{j}m\psi}
&=\frac{1-e^{\mathrm{j}M\psi}}{1-e^{\mathrm{j}\psi}}\\
&=e^{\mathrm{j}(M-1)\psi/2}\frac{\sin(M\psi/2)}{\sin(\psi/2)},\\
\bigl|B(f,\theta;\theta_0)\bigr|
&=\left|\frac{\sin(M\psi/2)}{M\sin(\psi/2)}\right|
\qquad(\psi\neq2k\pi).
\end{aligned}$$

取 $M=4$、相邻间距 $d=3\ \mathrm{cm}=0.03\ \mathrm{m}$、等权 DSB 指向正横 $\theta_0=0^\circ$。首末两只麦克风之间的物理总跨度为 $(M-1)d=3\times3=9\ \mathrm{cm}$；而第 2 章式(2-11)在正横 $\cos 0^\circ=1$ 下的窄主瓣近似（单位 $\mathrm{rad}$）写作：

$$\mathrm{HPBW}\approx\frac{0.886\,\lambda}{Md}.\tag{3-9}$$

注意分母来自上述狄利克雷核尺度 $Md=4\times3=12\ \mathrm{cm}$，比物理跨度 $9\ \mathrm{cm}$ 大一截。分别在 $1\ \mathrm{kHz}$ 和 $8\ \mathrm{kHz}$ 下核算：

- **在 $1\ \mathrm{kHz}$ 处（近似式彻底失效）**：波长 $\lambda=0.343\ \mathrm{m}$。如果不加检查地往式(3-9)里代数字，由 $0.886\times0.343/0.12\approx2.532\ \mathrm{rad}$ 会算出约 $145.1^\circ$——但这并不是该阵列的真实 HPBW。在端射极限 $\theta=90^\circ$ 处，相邻相位差为 $\psi=2\pi d/\lambda=0.06\pi/0.343\approx0.5495\ \mathrm{rad}$；直接代入上面的精确狄利克雷核：

    $$\begin{aligned}
    \bigl|B(90^\circ)\bigr|
    &=\left|\frac{\sin(4\times0.5495/2)}
    {4\sin(0.5495/2)}\right|\\
    &\approx0.8208,
    \end{aligned}$$

    换算成分贝是 $20\log_{10}0.82077\approx-1.72\ \mathrm{dB}$，严格高于半功率门限 $-3.01\ \mathrm{dB}$。也就是说，从正横 $0^\circ$ 一直扫到左右端射 $\pm90^\circ$，波束增益最多只往下掉了 $1.72\ \mathrm{dB}$，整个可视区间内**根本不存在半功率交点**；代码应如实返回“无交点”，不能强填 $145.1^\circ$ 或 $180^\circ$。

- **在 $8\ \mathrm{kHz}$ 处（进入窄主瓣近似有效区，但需同步查栅瓣）**：波长 $\lambda=343/8000=0.042875\ \mathrm{m}$（约 $4.29\ \mathrm{cm}$），代入式(3-9)估算得

    $$\begin{aligned}
    \mathrm{HPBW}&\approx\frac{0.886\times0.042875}{0.12}\\
    &\approx0.3166\ \mathrm{rad}\approx18.14^\circ.
    \end{aligned}$$

    对精确离散阵因子做二分求根，真实半功率宽度为 **$18.73^\circ$**，式(3-9)仅小了约 $3.2\%$，主瓣已相当尖锐。但必须同步检查空间混叠：由[第 2 章 §2.6.5](02_basics-signal-model.md#sec-2-6-5) 的栅瓣条件 $d(\sin\theta-\sin\theta_0)=n\lambda$（$n$ 为非零整数），当波束扫描角限定在 $|\theta_0|\le\theta_{\max}$ 且允许任意可视入射角 $\theta\in[-90^\circ,90^\circ]$ 时，要求 $|\psi|<2\pi$ 不触及首个非零整数 $n=\pm1$：

    $$|\sin\theta-\sin\theta_0|\le 1+|\sin\theta_{\max}|<\frac{\lambda}{d}
    \quad\Longleftrightarrow\quad
    d<\frac{\lambda}{1+|\sin\theta_{\max}|}.$$

    在正横不扫描（$\theta_{\max}=0^\circ$）时上界放宽至 $d/\lambda<1$，故当前 $d/\lambda=0.03/0.042875\approx0.700$ 在 $\theta_0=0^\circ$ 时未出现栅瓣，因为 $\sin\theta=\pm\lambda/d\approx\pm1.429$ 落在 $[-1,1]$ 可视范围之外。

    一旦扫描范围扩至 $\theta_{\max}=60^\circ$，无栅瓣上界立刻收紧到 $1/(1+\sin 60^\circ)\approx0.536$，而 $0.700>0.536$：转向 $\theta_0=60^\circ$ 时，由 $\sin\theta=\sin 60^\circ-1.429\approx-0.563$ 在 $\theta\approx-34.27^\circ$ 处就会冒出一座 $0\ \mathrm{dB}$ 等高栅瓣。全视场扫描（$\theta_{\max}=90^\circ$）则退回经典半波长条件 $d<\lambda/2$，复算见[本章数值实验套件](../codes/chapters/ch03/chapter03_experiments.py)。“频率高、主瓣窄”与“全视场无混叠”是两笔必须分开核对的账。

把均匀线阵与本科《信号与系统》里的时域采样并排对照，空间栅瓣的物理本质一目了然：

| 对照维度 | 时域等间隔采样 | 一维线阵等间距空间采样 |
|---|---|---|
| **采样间隔** | 采样周期 $T_s = 1/f_s$ | 阵元间距 $d$ |
| **带宽 / 物理波数支持** | 频率 $f\in[-f_{\max},\,f_{\max}]$ | 轴向波数 $k_x=\kappa\sin\theta\in[-\kappa,\,\kappa]$ |
| **奈奎斯特无混叠条件** | $f_s\ge 2f_{\max}$ | $d<\lambda/2$（空间采样波数 $2\pi/d>2\kappa$） |
| **欠采样伪影** | 频谱混叠（高频折返成假低频） | 空间栅瓣（端射等方向折返成假主瓣） |

![图93：空间混叠机理与均匀线阵栅瓣图谱](../figures/fig93_spatial_aliasing_grating.png)

图 93 从物理波前与宽带图谱两个视角把均匀线阵的栅瓣形成机制画透：

- **子图 (a) $d=\lambda$ 时的波前相位重合机理**：四只均匀线阵阵元（图中按 $1$ 起点标作 $m_1$～$m_4$，对应本章零起点记号下的麦 $0$～麦 $3$）间距恰为一个波长时，$0^\circ$ 正横入射波（蓝色水平波前，自上而下）同时击中各麦；而 $+90^\circ$ 端射入射波（红棕竖直波前）按本书 $+x$ 右侧来波约定自右向左（$\leftarrow$）依次扫过 $m_4$～$m_1$，相邻阵元间恰好相差整整一个周期（$2\pi$ 弧度）。两方向在全部阵元上的采样相位完全一致，阵列无法分辨，于是产生虚假等高栅瓣。
- **子图 (b) 8 麦 ULA 宽带波束图谱（$d=5\ \mathrm{cm}$，指向 $\theta_0=45^\circ$）**：横轴为入射方位角（$-90^\circ$～$+90^\circ$），纵轴为频率（$0.5$～$8\ \mathrm{kHz}$），颜色表示响应电平（dB）。红色虚线标出全视场无混叠基准 $f_{\mathrm{alias}}=c/(2d)=3.43\ \mathrm{kHz}$，其下方可见域内只有 $+45^\circ$ 一条主瓣；一旦频率跨过 $\theta_0=45^\circ$ 对应的栅瓣临界点 $c/[d(1+\sin 45^\circ)]\approx 4.02\ \mathrm{kHz}$，橙色点线标注的 $0\ \mathrm{dB}$ 栅瓣便从 $-90^\circ$ 端射边界切入可见域，并随频率升高一路扫向正横方向（到 $8\ \mathrm{kHz}$ 已移至约 $-8.65^\circ$）。

**动手实操栅瓣**：打开[在线四麦波束形成实验室](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html)（本地离线文件见[交互实验室入口](../assets/readme/lab/array-lab.html)），把波束指向斜角，再拖动阵元间距 $d$ 与频率 $f$ 滑块跨过 $d=\lambda/2$ 红线，即可在极坐标方向图里亲眼看见 $0\ \mathrm{dB}$ 假主瓣从端射钻出并一路扫向正横。

![图9 麦克风数量、理想白噪声增益与数据项规模](../figures/fig09_tradeoffs.png)

图 9 把第 4 条设计规律中的“信噪比收益”与“数据规模增长”画在一起供选型对照：

- **子图 (a) 理想白噪声增益随麦数 $M$ 的对数增长**：横轴为麦克风数量 $M$，纵轴为目标精确对齐、传感器底噪独立同方差下的等权 DSB 白噪声增益 $\mathrm{WNG}_{\mathrm{dB}}=10\log_{10}M$（单位 $\mathrm{dB}$）。曲线一开始爬升很快（相对单麦基准，2 麦已拿到 $3\ \mathrm{dB}$、4 麦即可拿到 $6\ \mathrm{dB}$），越往右越平缓，直观体现了“麦数翻倍才涨 $3\ \mathrm{dB}$”的边际递减规律。
- **子图 (b) 多通道数据项规模的增长**：横轴同样为 $M$，纵轴采用以 $2$ 为底的对数坐标，对比三种核心数据结构的规模——原始输入通道数 $M$（一次线性增长）、GCC-PHAT 等互相关算法遍历的无序麦克风对数 $M(M-1)/2$（二次增长），以及频域自适应波束与子空间算法维护的完整空间协方差矩阵元素数 $M^2$（二次增长；稠密矩阵求逆或特征分解计算量进一步升至 $O(M^3)$）。

<a name="sec-3-2-4"></a>

#### 3.2.4 阵列几何选型核对清单

把上述四条规律落到实际硬件立项时，可按下面五步清单依次核对指标，避免先定工业外观再试图单靠算法弥补物理缺陷：

1. **定工作频带与空间覆盖角域**：先明确核心语音频带 $[f_{\min},f_{\max}]$ 以及所需覆盖范围——单侧一维视角可选线阵，水平 $360^\circ$ 环视选平面圆阵，全空间 $4\pi$（或需区分上下仰角）则必须采用非共面三维阵或球阵。
2. **由高频上限 $f_{\max}$ 锁死无混叠间距 $d_{\max}$**：均匀线阵取 $d_{\max}=c/(2f_{\max})$，6 麦圆环按层间距精确边界取 $d_{\max}=c/(\sqrt{3}f_{\max})$。以 $f_{\max}=4\ \mathrm{kHz}$、$c=343\ \mathrm{m/s}$ 为例，线阵无混叠间距上限为 $4.29\ \mathrm{cm}$，6 麦圆环相邻弦长上限为 $4.95\ \mathrm{cm}$；若需覆盖更宽频带同时保住低频孔径，可转向 §3.3.3 的宽带谐波嵌套子阵或多频联合定位。
3. **由低频下限 $f_{\min}$ 与机身包络 $D_{\max}$ 验算低频指向性**：用 $\mathrm{HPBW}\sim\lambda_{\max}/D$（其中 $\lambda_{\max}=c/f_{\min}$）初估最小孔径并用式(3-7)精确求根核对；若外壳最大尺寸 $D_{\max}\ll\lambda_{\max}$（如耳机、眼镜等穿戴设备），常规延迟求和在低频几乎全向，应切换为差分阵列（[§5.3](05_beamforming.md#sec-5-3)）或超指向设计并同步提高通道配对精度预算。
4. **权衡阵元数 $M$、WNG、自由度与算力**：综合所需白噪声增益 $10\log_{10}M$、需要同时抑制的独立干扰个数（空间自由度受限于 $M-1$）以及 $O(M^2)$～$O(M^3)$ 的协方差算力与走线成本，确定最小够用的阵元数 $M$。
5. **拉回壳体散射、桌面反射与公差预算进行综合复验**：核查近共面高度条件数（图 46 与 [E03-14](#e03-14)）、刚性壳体散射流形（[E03-17](#e03-17)）、桌面半空间反射与声孔高频谐振（§3.4.2），以及高频位置公差和低频声孔密封公差（§3.4.4），必要时在消声室实测流形替换自由场解析公式。

**球阵：开放球为何有零陷、刚性球为何无零陷**

如果产品需要覆盖全空间 $4\pi$ 立体角（例如图 8(f) 的 32 麦球阵），工程上马上会遇到一个结构抉择：把麦克风用细支架悬空摆成透明的**开放球（open sphere）**，还是齐平嵌在实心**刚性球（rigid sphere）**表面？两者在三维球谐模态（全书统一以 $l=0,1,2,\dots$ 记球谐阶次）上的径向增益 $b_l(\kappa R)$ 截然不同（$R$ 为球半径）：

$$\begin{aligned}
b_l^{\mathrm{open}}(\kappa R)&=4\pi\mathrm{j}^l\,j_l(\kappa R),\\
b_l^{\mathrm{rigid}}(\kappa R)&=\frac{4\pi\mathrm{j}^{l-1}}{(\kappa R)^2\,h_l^{(2)\prime}(\kappa R)}.
\end{aligned}$$

其中上标撇号 $h_l^{(2)\prime}(x)=\mathrm{d}h_l^{(2)}(x)/\mathrm{d}x$ 表示第二类 $l$ 阶球汉克尔函数对其无量纲自变量 $x=\kappa R$ 的一阶导数，它直接来自刚性球面径向振速归零的边界求导条件。

先看开放球为何存在听不见的盲区：悬空开球只采样自由场入射波，第 $l$ 阶径向权重正比于球贝塞尔函数 $j_l(\kappa R)$。以零阶全向模式 $j_0(\kappa R)=\sin(\kappa R)/(\kappa R)$ 为例，只要球径 $D=2R$ 恰好等于一个波长 $\lambda$（即 $\kappa R=\pi$），球面各点的入射波声压叠加恰好正负相消，出现驻波零陷 $j_0(\pi)=0$——例如半径 $R=4.2\ \mathrm{cm}$ 的球阵在 $f=c/(2R)\approx4.08\ \mathrm{kHz}$ 处零阶模态彻底归零，直接求逆均衡会剧烈放大传感器底噪。

再看刚性球为何能消灭全部零陷：实心硬球迫使球面法向空气质点振速为零（$\left.\partial p_{\mathrm{tot}}/\partial r\right|_{r=R}=0$），激发出与入射驻波相位正交的向外散射波（由第二类球汉克尔函数 $h_l^{(2)}$ 刻画）。

由[附录 C §18.6.2 式(18-20)](18_appendix-advanced-math.md#sec-18-6-2) 的朗斯基（Wronskian）恒等式可知，入射波与散射波的零点永远错开，合权重分子恒为非零常数，因而在一切正频率上都严格满足 $|b_l^{\mathrm{rigid}}(\kappa R)|>0$。在开球归零的 $\kappa R=\pi$ 处，刚性球仍有 $|b_0^{\mathrm{rigid}}(\pi)|/(4\pi)=1/\sqrt{\pi^2+1}\approx0.303$（曲线对比见[附录 C §18.6.3 图 89(b)](18_appendix-advanced-math.md#sec-18-6-3)）。

因此商用全向球阵（如 Eigenmike）普遍采用刚性球壳；球谐波束形成、高频模态混叠（$\kappa R>N$）与低频正则化径向均衡详见[第 5 章 §5.8](05_beamforming.md#sec-5-8) 与[第 14 章 §14.2](14_spatial-wearable-arrays.md#sec-14-2)。

既然在固定麦克风数量 $M$ 下，均匀线阵一旦把间距拉大超过半波长就会招来栅瓣，有没有办法用同样少的几颗麦克风，既拉大总孔径、又不掉进周期栅瓣陷阱？这就引出了下一节的非均匀稀疏阵列与差分协同阵设计。

<a name="sec-3-3"></a>

### 3.3 稀疏阵列与差分协同阵

<a name="sec-3-3-1"></a>

#### 3.3.1 协同阵的概念：从麦的位置到麦对的间距

回顾均匀线阵的两难处境：如果只有 $M=6$ 只麦克风，为了守住半波长无混叠间距 $d=\lambda/2$，只能把它们紧挨着放在 $\{0,1,2,3,4,5\}\,(\lambda/2)$ 上，最大物理跨度被限制在 $5\,(\lambda/2)$。仔细观察就会发现，均匀线阵存在大量“间距冗余”：间距为 $1$ 的相邻麦对重复测了 $5$ 次（$1-0,2-1,3-2,4-3,5-4$），间距为 $2$ 的麦对重复测了 $4$ 次，而大于 $5$ 的长基线一次都没测到。

**稀疏阵列（sparse array）**的巧思，就像一把**故意省掉中间刻度的神奇尺子**：普通尺子为了量出 $1$ 到 $11$ 的每一段整数长度，每隔 $1$ 格都得刻一条线，共需 $12$ 条；而只要在 $\{0,1,2,3,7,11\}$ 这 $6$ 处刻线，任挑两条刻度相减（如 $7-3=4$、$7-2=5$、$11-3=8$、$11-0=11$），就能不重不漏量出 $1$ 到 $11$ 之间的全部整数长度。

稀疏麦克风阵列正是打破等间距排布，把省下来的阵元挪到更远处，用更少的物理麦克风凑齐从小到大的各种基线间距。早期一维至三维稀疏阵可参阅 [Pumphrey（1993，*JASA*）](https://doi.org/10.1121/1.406821)，连续位置平面稀疏设计见 [Yan 等（2016，*IET MAP*）](https://doi.org/10.1049/iet-map.2015.0775)。本节聚焦子空间定位中最经典的**半波长整数网格稀疏线阵**：预先设定单位间距为 $d_0=\lambda/2$ 的整数标尺，只挑选其中一部分刻度安放物理麦克风。

为什么二阶统计量关心的是“麦对的位置差”而不是单只麦的绝对位置？回到第 2 章的窄带远场信号模型：对来自方向 $\vec u$ 的平面波，第 $i$ 路携带空间相位因子 $e^{\mathrm{j}\kappa \vec r_i^\top\vec u}$，第 $j$ 路携带 $e^{\mathrm{j}\kappa \vec r_j^\top\vec u}$。计算空间协方差矩阵元素 $R_{ij}=\mathbb{E}[X_i X_j^*]$ 时，对第 $j$ 路取复共轭把指数符号反号，两路相乘就变成**位置坐标相减**：

$$\begin{aligned}
&e^{\mathrm{j}\kappa \vec r_i^\top\vec u}
\cdot\bigl(e^{\mathrm{j}\kappa \vec r_j^\top\vec u}\bigr)^*\\
&\qquad= e^{\mathrm{j}\kappa (\vec r_i-\vec r_j)^\top\vec u}.
\end{aligned}$$

这个指数减法正是协同阵理论的核心：平稳非相干源的互相关相位只取决于有序麦对的位置差 $\vec r_i-\vec r_j$。把全部 $M\times M$ 个有序麦对（含自身配对 $i=j$）的整数位置差 $p_i-p_j$ 收集去重，得到的集合就称为**差分协同阵（difference coarray）**。

拿同样使用 $M=6$ 只物理麦克风的两种摆法一算（位置单位均为 $\lambda/2$，对照下文图 10）：

- **6 麦均匀线阵** $\{0,1,2,3,4,5\}$：两两相减得到的有符号滞后集合只有 $\{0,\pm1,\pm2,\pm3,\pm4,\pm5\}$，共 **$11$ 个**连续整数滞后；
- **6 麦嵌套阵（nested array）** $\{0,1,2,3,7,11\}$：按 Pal 与 Vaidyanathan（2010）的两级嵌套构造取 $(N_1,N_2)=(3,3)$，内层密集子阵由步长 $1$ 的 $\{0,1,2\}$ 组成，外层稀疏子阵由步长 $N_1+1=4$ 的 $\{3,7,11\}$ 组成；两两相减无空洞地铺满了 $\{0,\pm1,\pm2,\dots,\pm11\}$，共 **$23$ 个**连续整数滞后。

**一般代数构造与自由度公式（MRA、两级嵌套阵与互质阵）**：历史上，[Moffet（1968，*IEEE TAP*）](https://doi.org/10.1109/TAP.1968.1139138)最早提出**最小冗余阵（Minimum Redundancy Array，MRA）**，在固定麦数下尽量减少重复滞后。例如 $M=6$ 的 MRA $\{0,1,2,6,10,13\}$ 可无空洞覆盖 $[-13,13]$（共 $27$ 个连续滞后、虚拟 ULA 维数 $14$），但一般 $M$ 缺乏闭式构造、须靠组合搜索。

Pal 与 Vaidyanathan 的解析结构稀疏阵则给出了任意阵元数的闭式连续滞后半跨度 $L$：覆盖 $[-L,L]$ 共 $2L+1$ 个无洞连续滞后，经空间平滑映射为 $(L+1)\times(L+1)$ 半正定虚拟协方差（具体构造见 §3.3.2 与章末 [E03-07](#e03-07)）后，子空间方法最多可分辨 $L$ 个互不相关声源。先明确两组结构整数参数：两级嵌套阵用 $N_1,N_2\ge1$ 分别记内层密集子阵与外层稀疏子阵的阵元数；互质阵用一对满足 $\gcd(M_1,M_2)=1$ 且 $1<M_1<M_2$ 的互质正整数 $M_1,M_2$ 决定两套子阵的步长与阵元数：

- **两级嵌套阵**：

    $$\begin{aligned}
    S_1&=\{0,\dots,N_1-1\},\qquad
    S_2=\{m(N_1+1)-1\}_{m=1}^{N_2},\\
    M&=N_1+N_2,\qquad
    L=N_2(N_1+1)-1.
    \end{aligned}$$

- **原型互质阵**：

    $$\begin{aligned}
    S_p&=\{mM_2\}_{m=0}^{M_1-1}\cup\{nM_1\}_{n=0}^{M_2-1},\\
    M&=M_1+M_2-1,\qquad
    L_p=M_1+M_2-1.
    \end{aligned}$$

- **扩展互质阵**：

    $$\begin{aligned}
    S_e&=\{mM_2\}_{m=0}^{2M_1-1}\cup\{nM_1\}_{n=0}^{M_2-1},\\
    M_e&=2M_1+M_2-1,\qquad
    L_e=M_1M_2+M_1-1.
    \end{aligned}$$

为什么两级嵌套阵只需 $O(M)$ 颗物理麦克风就能合成 $O(M^2)$ 个连续滞后？把它想成一把“**$(N_1+1)$ 进制刻度尺**”就能一眼看穿：外层粗刻度 $p_i=m(N_1+1)-1\in S_2$ 减去内层细刻度 $p_j=r\in S_1$，得 $p_i-p_j=(m-1)(N_1+1)+(N_1-r)$，正好扫满每段宽度 $N_1+1$ 内的全部非零余数 $\{1,\dots,N_1\}$；外层粗刻度两两相减则填满全部 $(N_1+1)$ 的整数倍。

于是粗细两排共 $N_1+N_2$ 个刻度做差，便无缝铺满 $0$～$N_2(N_1+1)-1$ 共 $N_2(N_1+1)$ 个连续滞后。偶数 $M$ 取 $N_1=N_2=M/2$ 时达到最大 $L=M^2/4+M/2-1=\mathcal{O}(M^2)$；例如 $M=6$、$N_1=N_2=3$ 恰好给出 $\{0,1,2\}\cup\{3,7,11\}$，$L=11$，虚拟维数 $L+1=12$。

再看互质阵（[Vaidyanathan 与 Pal 2011](https://doi.org/10.1109/TSP.2010.2089682)）的物理直觉：它就像一把**游标卡尺**，把两排稀疏刻度分别按互质步长 $M_1,M_2$ 排开，靠两排刻度错位做差凑出步长为 $1$ 的细密差值。反过来，若两排步长不互质（例如 $M_1=2$ 与 $M_2=4$，有公因数 $2$），所有刻度全落在偶数格上，任意两格相减永远凑不出奇数滞后。

按裴蜀（Bézout）恒等式，只要 $\gcd(M_1,M_2)=1$，无界整系数差 $nM_1-mM_2$ 就能表出全部整数。但在原型阵有限范围 $0\le m<M_1$、$0\le n<M_2$ 内，要凑出 $M_1+M_2=nM_1-mM_2$ 须满足 $(n-1)M_1=(m+1)M_2$，因互质必迫使 $m=M_1-1$、$n=M_2+1$（反向亦迫使 $m=M_1+1$），恰好越出上界。

因此原型阵的首个滞后孔洞落在 $\pm(M_1+M_2)$，连续段仅 $L_p=M_1+M_2-1=\mathcal{O}(M)$——如图 10 的 $(3,4)$ 原型阵 $\{0,3,4,6,8,9\}$ 连续段为 $[-6,6]$、孔洞在 $\pm7$。将首子阵加倍至 $2M_1$ 只阵元构成扩展互质阵后，孔洞被填平至 $L_e=M_1M_2+M_1-1=\mathcal{O}(M_1M_2)$：例如 $(3,4)$ 扩展为 $9$ 麦时，首子阵延展为 $\{0,4,8,12,16,20\}$、副子阵仍为 $\{0,3,6,9\}$，原先缺口的滞后 $7$ 立刻由 $16-9=7$ 补齐，连续段贯通至 $[-14,14]$、对应 $15\times15$ 虚拟阵。

初学协同阵时，建议先把下面三个物理概念严格区分开：

1. **虚拟滞后数不等于独立物理通道数**：嵌套阵的 $23$ 个连续滞后是从 $6\times6=36$ 个二阶相关项中整理出的滞后索引，硬件并未多录到 $23$ 路独立波形。利用单侧连续滞后 $0,1,\dots,L$（均匀例 $L=5$，嵌套例 $L=11$）构造的虚拟 ULA 协方差维数是 $L+1$（分别为 $6\times6$ 与 $12\times12$）。在源互不相关、信噪比与快拍充足时，子空间方法借 $12\times12$ 虚拟矩阵突破“最多分辨 $M-1=5$ 个源”的物理限制，但可分辨源数不等于双侧有符号差集长度 $23$。
2. **分清物理孔径、双侧差集跨度与虚拟 ULA 孔径**：嵌套阵 $\{0,1,2,3,7,11\}$ 的物理跨度是 $L=11$（单位 $\lambda/2$），双侧差集从 $-11$ 到 $+11$，跨度为 $2L=22$。重排得到的 $12$ 维虚拟 ULA 单侧孔径仍为 $L=11$。连续滞后使定位算法可以利用虚拟均匀阵的二阶统计量，物理阵列直接相加的旁瓣仍需另行评估。
3. **固定相同物理孔径比较常规波束**：图 10 的均匀阵跨度为 $5$、嵌套阵跨度为 $11$，直接比主瓣宽度并不公平。固定相同总物理跨度 $0.11\ \mathrm{m}$、同样用 $6$ 麦在 $4\ \mathrm{kHz}$ 自由场正横方向做等权 DSB（每路权重 $1/6$，独立同方差底噪），按式(3-7)求得的精确半功率宽度对比如下（复算见[本章数值实验套件](../codes/chapters/ch03/chapter03_experiments.py)）：

| 同孔径六麦布局（$x$ 坐标，单位 $\mathrm{m}$） | 精确 HPBW（°） | 线性 WNG | $\mathrm{WNG}_{\mathrm{dB}}$（dB） |
|---|---:|---:|---:|
| 等间距 ULA：$0, 0.022, 0.044, 0.066, 0.088, 0.11$ | $33.867$ | $6$ | $7.782$ |
| 嵌套稀疏阵：$0, 0.01, 0.02, 0.03, 0.07, 0.11$ | $33.869$ | $6$ | $7.782$ |

总孔径固定为 $0.11\ \mathrm{m}$ 时，两种等权 DSB 的主瓣宽度都约为 $33.87^\circ$，$\mathrm{WNG}$ 也相同。嵌套阵外侧的空档使峰值旁瓣在 $\pm61.9^\circ$ 达到 $-5.60\ \mathrm{dB}$，高于均匀阵的 $-12.43\ \mathrm{dB}$。

嵌套阵的 $1\ \mathrm{cm}$ 短基线有助于在本例的 $4\ \mathrm{kHz}$ 区分方向。所有基线都是 $1\ \mathrm{cm}$ 的整数倍，所以到 $f=c/(2\times0.01)=17.15\ \mathrm{kHz}$ 时，两侧端射方向仍会产生相同的归一化导向矢量。用虚拟滞后做定位时也受这一物理歧义约束。

![图10 稀疏阵列与差分协同阵](../figures/fig10_sparse_array.png)

对照图 10 的左右两栏，三种 6 麦线阵的“物理阵元位置”与“有符号差分滞后”关系一目了然（横轴单位均为半波长 $\lambda/2$）：

- **第一行（均匀线阵 $\{0,1,2,3,4,5\}$）**：左栏 6 颗阵元紧挨排列，右栏差分协同阵仅覆盖 $-5$～$+5$ 共 $11$ 个连续滞后；
- **第二行（嵌套阵 $\{0,1,2,3,7,11\}$）**：左栏同样只用 6 颗阵元，右栏差分协同阵无空洞地铺满 $-11$～$+11$ 共 $23$ 个连续滞后，可直接构造 $12\times12$ 虚拟协方差；
- **第三行（互质阵 $\{0,3,4,6,8,9\}$）**：左栏由互质步长子阵并集构成，右栏总跨度覆盖 $-9$～$+9$ 共 $17$ 个滞后，但 $\pm7$ 两格为空（存在**滞后孔洞 hole**）。不引入额外矩阵补全假设时，可用的无洞连续中心段只有 $-6$～$+6$ 共 $13$ 个滞后，对应 $7\times7$ 虚拟矩阵（逐项核对见 [E03-11](#e03-11)）。

<a name="sec-3-3-2"></a>

#### 3.3.2 物理协方差怎样给出虚拟滞后 [★★★ 专题深化]

> **[★★★ 专题深化]** 本小节虚拟协方差重构、Khatri–Rao 向量化及练习 [E03-07](#e03-07) 面向[第 4 章 §4.6](04_doa-estimation.md#sec-4-6) 子空间超分辨，依赖[附录 C §18.3.3](18_appendix-advanced-math.md#sec-18-3-3) 关卡 3 工具。初学者首遍读完 §3.3.1 与图 10 后可先跳过本小节，直接阅读 §3.3.3 与 §3.4；待学习子空间定位时再回看。

下面把“从物理协方差矩阵提取虚拟均匀阵统计量”的数学步骤一步步写出来。固定单个频点，假设远场有 $K$ 个零均值、**两两互不相关**的声源（第 $k$ 个源在参考麦处功率为 $P_k>0$、方向为 $\vec u_k$），各通道幅相响应一致，传感器加性白噪声方差同为 $\sigma_v^2$ 且与声源不相关。记基线差 $\vec b_{ij}=\vec r_i-\vec r_j$、波数 $\kappa=2\pi f/c$，总体空间协方差元素 $R_{ij}=\mathbb{E}[X_i X_j^*]$ 与有限样本同滞后平均估计 $\hat r[\ell]$ 分别为：

$$\begin{aligned}
R_{ij}&=\sum_{k=1}^{K}P_k\,
e^{\mathrm{j}\kappa\vec b_{ij}^\top\vec u_k}
+\sigma_v^2\delta_{ij},\\
\hat r[\ell]&=\frac{1}{N_\ell}
\sum_{(i,j):\,p_i-p_j=\ell}\hat R_{ij}.
\end{aligned}\tag{3-10}$$

式中克罗内克符号 $\delta_{ij}$ 在 $i=j$ 时为 $1$、$i\ne j$ 时为 $0$；无量纲整数 $p_i$ 为第 $i$ 麦在半波长网格上的刻度（对应物理坐标 $x_i=p_i\lambda/2$，故 $\kappa x_i=\pi p_i$）；$N_\ell$ 为满足 $p_i-p_j=\ell$ 的有序麦对重数（[E03-01](#e03-01) 核对所有重数之和恒等于 $M^2$）。

将物理协方差 $\mathbf R_{xx}=\mathbf A\operatorname{diag}(\vec p)\mathbf A^H+\sigma_v^2\mathbf I_M$ 按列主序拉直为长度 $M^2$ 的长向量，即可把式(3-10)改写成**Khatri–Rao 虚拟孔径观测方程**（完整推导见[附录 C §18.3.3 式(18-7)](18_appendix-advanced-math.md#sec-18-3-3)）：

$$\operatorname{vec}(\mathbf R_{xx})
=(\mathbf A^*\diamond\mathbf A)\vec p
+\sigma_v^2\operatorname{vec}(\mathbf I_M).$$

式中 $\mathbf A=[\vec a_1,\dots,\vec a_K]\in\mathbb{C}^{M\times K}$ 为物理导向矩阵，$\mathbf A^*\diamond\mathbf A\in\mathbb{C}^{M^2\times K}$ 为按列 Khatri–Rao 积，$\vec p=[P_1,\dots,P_K]^\top\in\mathbb{R}^K$ 为源功率向量，$\operatorname{vec}(\mathbf R_{xx})\in\mathbb{C}^{M^2}$ 与 $\operatorname{vec}(\mathbf I_M)\in\mathbb{R}^{M^2}$ 为按列拉直向量。该乘积把第 $k$ 列变成 $\vec a_k^*\otimes\vec a_k$，各元素 $a_{j,k}^*a_{i,k}=e^{\mathrm{j}\kappa(x_i-x_j)\sin\theta_k}$ 等价于摆在差位置 $x_i-x_j$ 上的虚拟阵元单快拍观测，只是“源信号”变成了实正功率向量 $\vec p$。

观察式(3-10)第一行：独立白噪声方差 $\sigma_v^2$ 只落在零滞后 $\ell=0$（主对角线）上，而每个源的贡献只依赖整数滞后 $\ell=p_i-p_j$。把所有满足 $p_i-p_j=\ell$ 的样本协方差元素加起来除以 $N_\ell$，便得到虚拟滞后序列 $\hat r[\ell]$。

使用该平均估计时需留意两条边界：其一，不同麦对可能共用同一只麦克风并来自同一批时间快拍，估计误差未必独立，方差不必然严格缩为 $1/N_\ell$；其二，若两声源完全相干，交叉项 $e^{\mathrm{j}\pi(p_i\sin\theta_1-p_j\sin\theta_2)}$ 分别依赖 $p_i$ 与 $p_j$ 而不再只依赖 $p_i-p_j$，同滞后元素不再相等（反例见 [E03-07](#e03-07)）。

为了看清一颗**小尺寸物理协方差矩阵 $\mathbf R_{xx}$ 如何变成更大维数的虚拟常对角（Toeplitz）矩阵 $\mathbf T$**，我们亲手算完一个 3 麦变虚拟 4 麦的锚点例子：

- **输入与设定**：3 只物理麦克风摆在半波长整数刻度 $\{p_0,p_1,p_2\}=\{0,1,3\}$ 上（第 $2$ 格空缺）。远场有两个单位功率（$P_1=P_2=1$）、互不相关的声源，位于正横 $\theta_1=0^\circ$（$\sin 0^\circ=0$）与 $\theta_2=+30^\circ$（$\sin 30^\circ=1/2$），各麦叠加方差 $\sigma_v^2=0.1$ 的独立白噪声。
- **第 1 步：写出三维物理导向矢量并算出 $3\times3$ 物理协方差 $\mathbf R_{xx}$**：在半波长网格上，第 $m$ 个导向分量为 $a_m(\theta)=e^{\mathrm{j}\pi p_m\sin\theta}$。代入刻度 $\{0,1,3\}$：

    - 对 $\theta_1=0^\circ$：$\vec a(0^\circ)=[1,\,1,\,1]^\top$；
    - 对 $\theta_2=30^\circ$：相位依次为 $0,\pi/2,3\pi/2$，由 $e^{\mathrm{j}\pi/2}=\mathrm{j}$ 与 $e^{\mathrm{j}3\pi/2}=-\mathrm{j}$ 得 $\vec a(30^\circ)=[1,\,\mathrm{j},\,-\mathrm{j}]^\top$。

    把两个外积与白噪声对角阵相加，算出真实的 $3\times3$ 物理总体协方差矩阵（行、列对应物理位置 $0,1,3$）：

    $$\begin{aligned}
    \mathbf R_{xx}
    &=\vec a(0^\circ)\vec a(0^\circ)^H+\vec a(30^\circ)\vec a(30^\circ)^H+0.1\mathbf I_3\\
    &=\begin{bmatrix}1&1&1\\1&1&1\\1&1&1\end{bmatrix}\\
    &\quad +\begin{bmatrix}
    1&-\mathrm{j}&\mathrm{j}\\
    \mathrm{j}&1&-1\\
    -\mathrm{j}&-1&1
    \end{bmatrix}
    +0.1\mathbf I_3\\
    &=\begin{bmatrix}
    2.1 & 1-\mathrm{j} & 1+\mathrm{j}\\
    1+\mathrm{j} & 2.1 & 0\\
    1-\mathrm{j} & 0 & 2.1
    \end{bmatrix}.
    \end{aligned}$$

- **第 2 步：按位置差 $\ell=p_i-p_j$ 查表抽出连续滞后 $r[-3]$～$r[+3]$**（编程索引须严格按**行位置减列位置**读取 $\hat R_{ij}$：例如 $\ell=+1$ 对应 $p_1-p_0=1$，读的是 `R[1, 0]` 而非 `R[0, 1]`，下标写反会让全部滞后共轭取反、导致最终估计角度整体反号）：

    - 零滞后 $\ell=0$（对角元 $0-0,1-1,3-3$）：$r[0]=2.1$；
    - 滞后 $\ell=+1$（来自 $p_1-p_0=1-0$，即 $R_{10}$）：$r[1]=1+\mathrm{j}$；
    - 滞后 $\ell=+2$（来自 $p_2-p_1=3-1$，即 $R_{21}$）：$r[2]=0$；
    - 滞后 $\ell=+3$（来自 $p_2-p_0=3-0$，即 $R_{20}$）：$r[3]=1-\mathrm{j}$；
    - 负滞后由共轭对称 $r[-\ell]=r[\ell]^*$ 给出：$r[-1]=1-\mathrm{j}$，$r[-2]=0$，$r[-3]=1+\mathrm{j}$。

- **第 3 步：按 $T_{\alpha\beta}=r[\alpha-\beta]$（$\alpha,\beta\in\{0,1,2,3\}$）拼成 $4\times4$ 虚拟 Toeplitz 矩阵 $\mathbf T$**：

    $$\begin{aligned}
    \mathbf T&=\begin{bmatrix}
    r[0] & r[-1] & r[-2] & r[-3]\\
    r[1] & r[0] & r[-1] & r[-2]\\
    r[2] & r[1] & r[0] & r[-1]\\
    r[3] & r[2] & r[1] & r[0]
    \end{bmatrix}\\
    &=\begin{bmatrix}
    2.1 & 1-\mathrm{j} & 0 & 1+\mathrm{j}\\
    1+\mathrm{j} & 2.1 & 1-\mathrm{j} & 0\\
    0 & 1+\mathrm{j} & 2.1 & 1-\mathrm{j}\\
    1-\mathrm{j} & 0 & 1+\mathrm{j} & 2.1
    \end{bmatrix}.
    \end{aligned}$$

- **结果检验、$K=3>M-1$ 突破与有限样本空间平滑**：尽管刻度 $2$ 没有物理麦克风，依靠 $p_2-p_1=3-1=2$ 补出的 $r[2]=0$，令四维虚拟导向矢量 $\vec v_1=[1,1,1,1]^\top$、$\vec v_2=[1,\mathrm{j},-1,-\mathrm{j}]^\top$。直接核验正交性与模方：$\vec v_1^H\vec v_2=1+\mathrm{j}-1-\mathrm{j}=0$，$\|\vec v_1\|_2^2=\|\vec v_2\|_2^2=4$，且 $\mathbf T=\vec v_1\vec v_1^H+\vec v_2\vec v_2^H+0.1\mathbf I_4$。因此 $\mathbf T\vec v_1=4.1\vec v_1$、$\mathbf T\vec v_2=4.1\vec v_2$，与两者正交的二维子空间特征值为 $0.1$，清晰分出二维信号子空间与二维噪声子空间。

    现在往同一套 $M=3$ 麦阵上再加第 $3$ 个单位功率不相关源 $\theta_3=-30^\circ$（$\vec a(-30^\circ)=[1,-\mathrm{j},\mathrm{j}]^\top$）：物理 $3\times3$ 协方差 $\mathbf R_{xx}$ 已无噪声子空间（常规物理 MUSIC 最多只能分辨 $M-1=2$ 个源）。

    但在 $4\times4$ 虚拟矩阵 $\mathbf T$ 中，新增虚拟导向 $\vec v_3=[1,-\mathrm{j},-1,\mathrm{j}]^\top$ 与 $\vec v_1,\vec v_2$ 两两正交且模方均为 $4$，滞后变为实值 $r[0]=3.1,r[\pm1]=1,r[\pm2]=-1,r[\pm3]=1$；$\mathbf T$ 的特征值清晰分离为 $4.1,4.1,4.1$ 与 $0.1$（噪声特征向量 $[1,-1,1,-1]^\top$），实打实实现了 **$K=3>M-1=2$** 个源分辨。

    需要留意有限快拍与单快拍秩坍缩两条边界：一方面，直接把去重后的滞后排成长向量 $\vec z=[r[-L],\dots,r[+L]]^\top$ 算外积 $\vec z\vec z^H$，就像只拍了“一张虚拟照片”，其矩阵秩恒为 $1$，面对 $K\ge2$ 个声源会直接失效；另一方面，直接把有限样本平均 $\hat r[\ell]$ 填进 $\mathbf T$ **不保证半正定**（[E03-07](#e03-07) 用单帧快拍 $[1,0,1]^\top$ 算出了负特征值 $-1/3$）。因此 [Pal 与 Vaidyanathan（2010 第 IV 节）](https://doi.org/10.1109/TSP.2010.2049264)提出**协同阵空间平滑（coarray spatial smoothing）**：

    $$\mathbf R_{\mathrm{ss}}
    =\frac{1}{L+1}\sum_{q=0}^{L}\vec t_q\vec t_q^H
    =\frac{1}{L+1}\mathbf T\mathbf T^H.$$

    回到本例的 $4\times4$ 矩阵 $\mathbf T$，它的 $4$ 个列向量 $\vec t_0=[r[0],r[1],r[2],r[3]]^\top$、$\vec t_1=[r[-1],r[0],r[1],r[2]]^\top$、$\vec t_2=[r[-2],r[-1],r[0],r[1]]^\top$、$\vec t_3=[r[-3],r[-2],r[-1],r[0]]^\top$，恰好就是沿连续滞后 $[-3,+3]$ 依次滑动截取的 $4$ 段虚拟子阵观测。对这 $L+1$ 列的外积求平均，一方面把单张照片的秩 $1$ 撑开恢复为满信号子空间秩，另一方面使任意非零向量 $\vec v$ 恒满足 $\vec v^H\mathbf R_{\mathrm{ss}}\vec v=\frac{1}{L+1}\|\mathbf T^H\vec v\|_2^2\ge0$，严格恢复厄米半正定性（单快拍反例与特征值平方映射详见 [E03-07](#e03-07) 式(3-16)）。

写代码时可直接按下面 5 步可执行 NumPy 流程落地协同阵空间平滑（其中 `X` 形状为 `(M, N_snap)`，`p` 为整数刻度列表）：

```python
import numpy as np

# 1. 估计物理样本协方差 R_hat (M, M)
R_hat = (X @ X.conj().T) / X.shape[1]
# 2. 按严格“行位置减列位置”lag = p[i] - p[j] 分组平均（如 lag=+1 读 R_hat[1, 0]，切忌写反）
buckets = {}
for i, pi in enumerate(p):
    for j, pj in enumerate(p):
        buckets.setdefault(pi - pj, []).append(R_hat[i, j])
r_lag = {lag: np.mean(vals) for lag, vals in buckets.items()}
# 3. 找到 0 附近的连续无洞半跨度 L，拼装 (L+1, L+1) 虚拟 Toeplitz 矩阵 T
L = 0
while (L + 1) in r_lag and -(L + 1) in r_lag:
    L += 1
T = np.array([[r_lag[a - b] for b in range(L + 1)] for a in range(L + 1)])
# 4. 空间平滑恢复满信号秩并确保厄米半正定
R_ss = (T @ T.conj().T) / (L + 1)
# 5. 特征分解（np.linalg.eigh 升序返回特征值），送入第 4 章 MUSIC / ESPRIT
eigvals, eigvecs = np.linalg.eigh(R_ss)
```

<a name="sec-3-3-3"></a>

#### 3.3.3 代价与边界：差分空缺、宽带和混响

嵌套阵（[Pal 与 Vaidyanathan 2010](https://doi.org/10.1109/TSP.2010.2049264)）与互质阵（[Vaidyanathan 与 Pal 2011](https://doi.org/10.1109/TSP.2010.2089682)，*IEEE TSP* 59(2)）在雷达与窄带阵列中应用广泛，但搬到室内语音麦克风阵列时，必须看清三道现实门槛：

1. **高度依赖二阶非相干统计与足够快拍**：协同阵把物理一阶快拍升阶到了二阶相关域，不仅要求足够多的平稳快拍来压低滞后平均方差，而且室内强早期反射与直达声相干，会直接破坏式(3-10)“同滞后元素相等”的前提；
2. **宽带频率与子阵选择**：麦克风固定在电路板后，物理坐标不变，但以波长为单位的坐标随频率变化。偏离设计频率 $f_0$ 时，可以按实际坐标为各频点独立建立流形；需要将不同频率的子空间相干汇总到同一流形时，再采用宽带聚焦或其他跨频对齐方法。

    一种按倍频程组织孔径的构造是**谐波嵌套子阵（harmonic nested subarrays）**：将步长依次加倍的均匀子阵（间距 $d,2d,4d,\dots$）围绕中心重叠排布，共享重合阵元，并让大间距子阵负责低频、小间距子阵负责高频。频率增倍、间距减半时，乘积 $fd$ 不变，同阵元数、同权重的阵因子也相同。这个缩放关系使各倍频程对应位置的束宽相近；每个子带内部仍有频率变化，严格恒定束宽还需要逐频权重、跨带过渡和明确的束宽容差。

    例如，三组原点对称的 5 麦均匀子阵取间距 $d=2,4,8\ \mathrm{cm}$，半波长无混叠上限依次为 $8.58,4.29,2.14\ \mathrm{kHz}$，分别负责 $4$～$8\ \mathrm{kHz}$、$2$～$4\ \mathrm{kHz}$、$1$～$2\ \mathrm{kHz}$。并集坐标为 $\{-16,-8,-4,-2,0,2,4,8,16\}\ \mathrm{cm}$，用 **9 只物理麦克风**即可组成三组 5 麦子阵。这里的目标是跨频段选择合适孔径；Pal–Vaidyanathan 嵌套协同阵的目标则是窄带二阶统计域的虚拟阵元扩展，两者不能仅凭“嵌套”名称混为同一方法；

3. **密布子阵的物理互耦**：嵌套阵内层阵元挤得很近，硬件声学散射与走线串扰往往比外层稀疏阵元更强。

此外还要区分“单机稀疏阵”与“多机分布式阵”：前者仍在同一块刚性支架或共享 ADC 时钟下省阵元扩孔径；后者由多台物理分离的设备拼成，除了几何非均匀外，首要矛盾是独立晶振漂移与未知节点位置。这也把我们带入本章最后一个核心主题——硬件失配与阵列校准。

<a name="sec-3-4"></a>

### 3.4 阵列校准：麦克风个个不一样时怎么办

前面三节的推导都假定每颗麦克风的增益和相位响应完全相同、安装坐标分毫不差，且不存在壳体散射与电路串扰。走进真实量产车间，画面却截然不同：同一批次的硅麦出厂自带 $\pm1\ \mathrm{dB}$ 灵敏度公差，防尘网粘胶厚薄不一，外壳注塑存在亚毫米装配偏差，哪怕一条 PDM 时钟边沿配错或差分走线焊反，都会让某一路通道整整反相 $180^\circ$。

先用真实女声听一听硬件通道反相带来的灾难性后果（以下两段来自真实音频听诊室 G03，同组共用固定导出增益，请先调低耳机音量）：

- 1 麦极性反相直接相加（直达人声相互抵消，实测电平暴跌 **$-32.42\ \mathrm{dB}$**）：[试听极性反相灾难](../assets/real_audio_clinic/audio/g03_polarity_flip_disaster.wav)
- 翻转符号校正极性后相加（清晰自然女声立刻完整恢复，基准 **$0.00\ \mathrm{dB}$**）：[试听极性校正恢复](../assets/real_audio_clinic/audio/g03_polarity_fixed.wav)

一耳朵就能听出，两只正对前方说话人的麦克风只要有一路极性接反，原本用于降噪的同相相加瞬间变成“自我抵消”，直达人声被削掉三十多分贝，只剩空洞发薄的残余。一旦真实流形偏离算法手里的名义导向矢量，MUSIC 谱峰也会偏移展宽，超指向与差分波束的零陷迅速填平。

本节依次把通道复增益误差、跨通道互耦和阵元位置误差写进数学模型，讲清哪些参数能标定出来、哪些存在本征不可辨识歧义，以及工程产线如何实施验收。

<a name="sec-3-4-1"></a>

#### 3.4.1 增益相位自校准：利用未知声源的多位置观测

讨论通道幅相校准前，先分清两类问题：**有校准源的已知方向标定**与**边定位边估计的未知方向自校准**。前者在消声室或工装治具里播放已知方向信号，直接求通道复增益；后者同时估计未知声源方向与未知通道复增益，编写优化算法前必须先做**可辨识性检查**——如果两套截然不同的“方向 + 通道相位”组合能生成一模一样的无噪数据，残差迭代到零也无法分出真假。

先固定单个频点写出多场景窄带观测模型。设依次录制 $q=1,\dots,Q$ 个单声源场景，每个场景取 $t=1,\dots,T$ 帧快拍，通道沿用零起点下标 $m=0,\dots,M-1$。

记场景真实方向为 $\boldsymbol{\theta}\in\mathbb{R}^Q$，参考点未知源复谱为 $\mathbf S\in\mathbb{C}^{Q\times T}$，通道复增益为 $\vec g\in\mathbb{C}^M$，观测快拍与加性噪声分别为 $\vec x_{qt},\vec n_{qt}\in\mathbb{C}^M$（本节与 §3.4.2 暂用 $t$ 记帧、$\vec n_{qt}$ 记噪声）。假设各场景期间通道复增益不变，其参数化形式与复数最小二乘代价函数 $J$ 为：

$$\begin{aligned}
g_m(f)&=[1+\Delta g_m(f)]\,e^{\mathrm{j}\Delta\phi_m(f)},\\
\vec x_{qt}
&=\operatorname{diag}(\vec g)\,\vec a(\theta_q)\,s_{qt}
+\vec n_{qt},\\
J&=\sum_{q,t,m}|e_{qtm}|^2,\qquad
e_{qtm}=x_{qtm}-g_m a_m(\theta_q)s_{qt}.
\end{aligned}\tag{3-11}$$

式中 $\Delta g_m(f)>-1$ 为无量纲相对幅度偏差，$\Delta\phi_m(f)$ 为相位偏差（$\mathrm{rad}$），对角阵 $\operatorname{diag}(\vec g)$ 表示各通道独立乘上各自的复增益（跨通道串扰留到 §3.4.2）。

首先看最明显的尺度模糊：把全部 $g_m$ 同乘非零复常数 $c_0$，同时把全部 $s_{qt}$ 同除以 $c_0$，乘积 $g_m s_{qt}$ 不变。因此相对校准统一以麦 0 为参考，固定 $g_0=1$ 以消除通道间相对失配；绝对声压级灵敏度另由声校准器标定。

**关键警示：固定 $g_0=1$ 后，均匀线阵依然存在本征的“方向正弦—通道线性相位斜率”不可辨识歧义。** 对间距为 $d$ 的均匀线阵，导向分量为 $a_m(\theta)=e^{\mathrm{j}\kappa md\sin\theta}$（$\kappa=2\pi f/c$）。任选使偏移后正弦值仍落在 $[-1,1]$ 内的实常数 $\delta$，构造另一套假方向 $\theta'_q$ 与假复增益 $g'_m$：

$$\begin{aligned}
\sin\theta'_q&=\sin\theta_q+\delta,\qquad
g'_m=g_m\,e^{-\mathrm{j}\kappa md\delta},\\
g'_m a_m(\theta'_q)
&=g_m\,e^{-\mathrm{j}\kappa md\delta}
\cdot e^{\mathrm{j}\kappa md(\sin\theta_q+\delta)}\\
&=g_m a_m(\theta_q).
\end{aligned}$$

观察这三行恒等式：麦 0 依然满足 $g'_0=g_0 e^0=1$，所有通道幅度 $|g'_m|=|g_m|$ 均未改变；只需给通道相位叠上一条与序号 $m$ 成正比的**线性相位斜坡** $-\kappa md\delta$，就能把全部 $Q$ 个场景的方向正弦值集体平移 $\delta$。

从几何画面看，给均匀线阵按序号叠一条等差线性相位斜坡，在来波眼里完全等同于**把整条阵面悄悄转过一个假角度**：没有外部已知方向作锚点，盲自校准永远无法分辨是“各通道相位斜了”还是“整个房间相对阵列歪了”。

用一组四麦数字验算：$d=0.04\ \mathrm{m}$、$f=1\ \mathrm{kHz}$、$c=343\ \mathrm{m/s}$，三个真实方向为 $[-40^\circ,0^\circ,35^\circ]$。取 $\delta=0.15$ 时，三个假方向平移到 $[-29.524^\circ,8.627^\circ,46.351^\circ]$，麦 1 相位仅偏转 $-\kappa d(0.15)\approx-6.297^\circ$，两套参数生成的双精度观测最大差值仅约 $7.0\times10^{-16}$（纯机器舍入量级）。

换到多个频点能不能解开这道锁？答案取决于硬件通道误差的物理来源：

- 若逐频独立允许任意未知 $g_m(f)$，每个频点都能各自乘上 $e^{-\mathrm{j}2\pi f md\delta/c}$ 吸收同一个 $\delta$，加再多频点也解不开；
- 若通道相位来自前置电路或排线的**固定物理时间延迟** $\epsilon_m$（$g_m(f)=h_m e^{-\mathrm{j}2\pi f\epsilon_m}$），假延迟 $\epsilon'_m=\epsilon_m+md\delta/c$ 同样在所有频率上同时抵消方向偏移；
- 只有物理上确信同一个常复增益在两不同频率 $f_1\ne f_2$ 上恒定不变，令 $(f_2-f_1)md\delta/c\in\mathbb{Z}$，最小非零周期 $c/(d|f_2-f_1|)$ 才能排除非零 $\delta$；例如 $d=0.04\ \mathrm{m}$、$|f_2-f_1|=1\ \mathrm{kHz}$ 时该周期为 $8.575>2$。

因此，一般宽带阵列实测校准（经典方案见 [Sachar、Silverman 与 Patterson 2005](https://doi.org/10.1109/TSA.2004.834459)）通常采用三条路径之一：使用已知方向标定声源、在自校准中只修幅度不修相位（如 [Tashev 2004](https://www.microsoft.com/en-us/research/wp-content/uploads/2004/06/2004-ivantash-icme.pdf)），或引入外部独立相位锚（联合特征结构分析见 [Weiss 与 Friedlander 1990](https://doi.org/10.1007/BF01201215)）。

**方向已知时的单通道最小二乘标定**：当校准源方向已知、参考信号 $z_i$（$i=1,\dots,Q$，由可靠参考与已知几何相位算出）信噪比充足时，待标定通道实测复谱满足 $y_i=g z_i+n_i$，最小化残差平方和得闭式估计：

$$\begin{aligned}
\hat g&=\underset{g\in\mathbb{C}}{\arg\min}
\sum_{i=1}^{Q}|y_i-g z_i|^2,\\
\hat g&=\frac{\sum_{i=1}^Q z_i^* y_i}{\sum_{i=1}^Q |z_i|^2}.
\end{aligned}\tag{3-12}$$

记 $A=\sum_{i=1}^Q|z_i|^2>0$ 与 $B=\sum_{i=1}^Q z_i^* y_i$，把 $|y_i-g z_i|^2$ 逐项展开并关于复标量 $g$ 配方：

$$\begin{aligned}
\sum_{i=1}^Q|y_i-g z_i|^2
&=A|g|^2-2\operatorname{Re}(g^*B)\\
&\quad+\sum_{i=1}^Q|y_i|^2\\
&=A\left|g-\frac{B}{A}\right|^2
+\sum_{i=1}^Q|y_i|^2-\frac{|B|^2}{A}.
\end{aligned}$$

因 $A>0$，首项非负且仅在 $\hat g=B/A$ 处唯一取零，这就得到式(3-12)第二行（分子参考项须取共轭 $z_i^*$，手算见 [E03-10](#e03-10)）。

使用时需要区分两个向量：**拟合残差** $\vec r=\vec y-\hat g\vec z$ 由最优性恒满足 $\vec z^H\vec r=0$，而有限样本下的**真实测量噪声** $\vec n=\vec y-g\vec z$ 通常不满足 $\vec z^H\vec n=0$，因此不能拿“残差与输入正交”证明 $\hat g$ 无偏。此外，若把混有强噪声的参考麦 $X_0$ 直接当作无噪 $z_i$ 代入分母，多出的参考噪声功率会把估计增益系统性拉低（含误差变量衰减偏差，见 [E03-13](#e03-13)）。

配套[自校准演示脚本](../codes/chapters/ch03/examples/self_calibration_demo.py)与[通道校准核心实现](../codes/chapters/ch03/core/calibration.py)在 4 麦 ULA 上演示了受锚自校准：录制 $3$ 个未知单源场景（每场景 $48$ 帧，角度在 $[-60^\circ,60^\circ]$ 内），固定 $g_0=1$ 并给定麦 1 相对麦 0 的外部相位锚以锁死线性斜率，随后按 3 步交替最小化循环反复更新（运行命令见本章练习提示框）：

1. **固定方向 $\theta_q$ 与通道增益 $\vec g$，闭式更新源复谱 $s_{qt}$**：令 $\vec h_q=\operatorname{diag}(\vec g)\vec a(\theta_q)$，逐帧做一维最小二乘投影 $s_{qt}=(\vec h_q^H\vec x_{qt})/\|\vec h_q\|_2^2$；
2. **固定增益 $\vec g$（按第 1 步闭式消去 $s_{qt}$ 做变量投影），更新各场景方向 $\theta_q$**：对各场景做一维角网格扫描与局部细化，挑出令该场景投影残差最小的 $\theta_q$；
3. **固定源谱 $s_{qt}$ 与方向 $\theta_q$，按式(3-12)闭式更新各通道增益 $g_m$**：同时保持 $g_0=1$ 并固定麦 1 外部相位锚（沿该相位射线仅更新其正幅度），反复循环直至代价函数 $J$ 收敛。

在复高斯噪声均方根为 $0.005$ 的一组数值对照中，正确的 $0^\circ$ 相位锚经 21 轮收敛，将 $[-40^\circ,0^\circ,35^\circ]$ 恢复为 $[-39.994^\circ,-0.012^\circ,34.997^\circ]$，目标值从 $0.011823$ 降至 $0.011719$。反过来，在无噪数据上把相位锚故意设错为 $+5^\circ$，残差虽低至 $1.1\times10^{-28}$，三方向却整体偏到 $[-49.631^\circ,-6.840^\circ,27.031^\circ]$——再次印证**残差极小只说明模型自洽，不能证明外部锚点正确**。

**利用扩散背景追踪相对幅度**：MEMS 振膜老化、防尘网积灰或温湿度漂移会引起慢变幅度失配。若所选频段的背景可近似为各向同性扩散声场，理想全向阵元接收到的背景功率谱密度相同，就能用自功率比追踪相对幅度。声活动检测／语音存在概率（VAD / SPP）与跨麦相干度有助于筛选背景帧，但仍须结合环境确认扩散假设成立。

沿用本节零起点下标 $m=0,\dots,M-1$ 并以**麦 0** 为参考。记共同扩散背景功率谱密度为 $\Phi_{\mathrm{diff}}(f)$，各路附加电路自噪声方差为 $\sigma_{v,m}^2(f)$ 且与背景不相关，则期望功率、指数平滑估计与相对幅度估计为：

$$\begin{aligned}
\mathbb{E}\bigl[\lvert X_m(f,t)\rvert^2\bigr]
&= \lvert g_m(f)\rvert^2\,\Phi_{\mathrm{diff}}(f)\\
&\quad + \sigma_{v,m}^2(f),\\
\bar\Phi_{mm}(f,t)
&= \alpha\,\bar\Phi_{mm}(f,t-1) + (1-\alpha)\,\lvert X_m(f,t)\rvert^2,\\
\hat\gamma_m(f)
&= \sqrt{\frac{\bar\Phi_{mm}(f)}{\bar\Phi_{00}(f)}}.
\end{aligned}$$

当麦 0 与待校准麦 $m$ 的扩散环境声均远高于各自底噪时，总体功率比近似为 $\lvert g_m(f)\rvert^2/\lvert g_0(f)\rvert^2$，开方即可得到相对幅度比；在增益近似恒定时，乘以 $1/\hat\gamma_m(f)$ 可缓解幅度失配。平滑系数 $0\le\alpha<1$ 权衡跟踪速度与随机波动。

固定 $\alpha$ 并不会随运行时间增长消除随机波动。例如单路瞬时功率 $Z_t=\lvert X_m(f,t)\rvert^2$ 帧间独立、方差为 $\sigma_Z^2$ 时，稳态平滑方差为 $(1-\alpha)\sigma_Z^2/(1+\alpha)$（$\alpha=0.5$ 时仍为 $\sigma_Z^2/3$）；功率比开方也不保持无偏，因此这是有限精度的跟踪估计。它与 [Tashev（2004，§2～4）](https://www.microsoft.com/en-us/research/wp-content/uploads/2004/06/2004-ivantash-icme.pdf) 利用主导说话人方向插值的方案前提不同，应用时须逐项核查三条条件：

1. **自功率只含幅度信息**：$\lvert X_m\rvert^2$ 不包含相位 $\Delta\phi_m(f)$，无法校正通道相位失配，相位校准仍需互谱或已知方向标定；
2. **定向／各向异性背景偏置**：空调出风口或电脑风扇若贴近某一通道，未加低相干度门控会把近侧多收的声能误判为灵敏度偏高；
3. **安静房间自噪声底污染**：当器件自噪声 $\sigma_{v,m}^2(f)$ 接近或超过 $\Phi_{\mathrm{diff}}(f)$ 时，相近的电路底噪会把比值拉向 $1$ 而掩盖真实声孔衰减，必须设最低扩散信噪比门限才允许更新。

下面用麦 0（参考）与麦 1 的三组数字核对这三种情形：

- **扩散场主导下的积灰补偿**：设麦 1 因积灰相对麦 0 衰减 $-3.0\ \mathrm{dB}$（功率比 $10^{-3/10}\approx 0.5012$）。扩散声主导时，$\bar\Phi_{11}/\bar\Phi_{00}=0.5012$ 给出 $\hat\gamma_1=\sqrt{0.5012}\approx 0.7080$（精确 $10^{-3/20}\approx 0.7079$），施加数字补偿 $1/\hat\gamma_1\approx 1.4125$ 恰好恢复 $0.0\ \mathrm{dB}$ 匹配；
- **未门控定向风扇引入的错误偏置**：若两麦原本完全一致（$\lvert g_0\rvert=\lvert g_1\rvert=1$），但在单位扩散声 $\Phi_{\mathrm{diff}}$ 之上有一台靠近麦 1 的风扇，使麦 0 收到 $0.5\,\Phi_{\mathrm{diff}}$、麦 1 收到 $2.0\,\Phi_{\mathrm{diff}}$（相差 $+6.02\ \mathrm{dB}$），观测功率比便变为 $(1+2.0)/(1+0.5)=2.0000$，算出 $\hat\gamma_1=\sqrt{2}\approx 1.4142$，引入 **$+3.01\ \mathrm{dB}$** 偏置（反向压低完好的麦 1；风扇完全主导时偏置逼近 $+6.0\ \mathrm{dB}$）；
- **安静房间自噪声拉偏**：回到麦 1 积灰 $-3.0\ \mathrm{dB}$ 场景，若房间安静至 $\sigma_v^2=\Phi_{\mathrm{diff}}$（$0\ \mathrm{dB}$ 扩散自噪比），功率比被拉高至 $(0.5012+1)/(1+1)=0.7506$，给出 $\hat\gamma_1\approx 0.8664$（$-1.25\ \mathrm{dB}$），残留 $1.75\ \mathrm{dB}$ 未补偿误差。

<a name="sec-3-4-2"></a>

#### 3.4.2 互耦补偿：把串音矩阵抵消掉

单通道复增益 $\operatorname{diag}(\vec g)$ 只刻画各路自身的幅相偏差。当紧凑电路板的模拟走线或共享电源在通道间产生线性电串扰，且串扰系数近似不随入射角改变时，可用 $M\times M$ 频率相关耦合矩阵 $\mathbf C(f)$ 描述，实际流形变为 $\mathbf C(f)\vec a(f,\theta)$（经典分析见 Friedlander 与 Weiss 1991，*IEEE TAP*）。若偏差来自音箱外壳声学绕射与声影且随方向 $\theta$ 变化，则应直接存储方向相关的实测流形 $\vec a_{\mathrm{meas}}(f,\theta)$，不能硬套固定矩阵 $\mathbf C(f)$。

![图140 阵列三大硬件失配（增益相位、互耦与位置误差）与灵敏度对照](../figures/fig140_array_hardware_mismatch.png)

图 140 把增益相位误差、跨通道互耦与阵元位置误差三类硬件失配并排对照：微小的通道增益与互耦偏差会率先填平差分／超指向波束零陷并抬高后置噪声，而毫米级几何位置偏差随频率线性转化为导向相位误差，高频段退化最剧烈。下面先看互耦矩阵的正则化补偿，随后在 §3.4.3 与 §3.4.4 量化位置标定与公差预算。

已知可逆耦合矩阵 $\mathbf C$ 时，能不能直接左乘精确逆 $\mathbf C^{-1}$ 消去串音？动笔前先分清**噪声进入耦合网络的位置**。设无串扰信号为 $\vec s$，耦合前声学噪声为 $\vec n_{\mathrm{pre}}$，耦合后 ADC 读出底噪为 $\vec n_{\mathrm{post}}$：

$$\begin{aligned}
\vec x&=\mathbf C(\vec s+\vec n_{\mathrm{pre}})
+\vec n_{\mathrm{post}},\\
\mathbf C^{-1}\vec x
&=\vec s+\vec n_{\mathrm{pre}}
+\mathbf C^{-1}\vec n_{\mathrm{post}}.
\end{aligned}\tag{3-13}$$

对比式(3-13)右端两项噪声：左乘 $\mathbf C^{-1}$ 仅把前置噪声还原回 $\vec n_{\mathrm{pre}}$，却把后置读出底噪乘上了 $\mathbf C^{-1}$。一旦强耦合使 $\mathbf C$ 接近奇异（最小奇异值 $\sigma_{\min}\ll1$），弱奇异方向上的增益 $1/\sigma_{\min}$ 就会把后置底噪成倍放大。另需注意，条件数 $\sigma_{\max}/\sigma_{\min}$ 只反映各模态相对反差，绝对噪声放大取决于奇异值本身（例如 $0.01\mathbf I$ 条件数为 $1$，求逆仍把后置噪声幅度放大 $100$ 倍）。

抑制逆矩阵底噪放大的标准做法是引入全书统一的绝对对角加载参数 $\varepsilon>0$，或按无量纲相对加载设为 $\varepsilon=\alpha_{\mathrm{dl}}\operatorname{tr}(\mathbf C^H\mathbf C)/M$，求解吉洪诺夫（Tikhonov）正则化最小二乘：

$$\begin{aligned}
J(\vec v)&=\|\mathbf C\vec v-\vec x\|_2^2+\varepsilon\|\vec v\|_2^2,\\
\hat{\vec s}&=\underset{\vec v}{\arg\min}\,J(\vec v),\\
(\mathbf C^H\mathbf C+\varepsilon\mathbf I)\hat{\vec s}
&=\mathbf C^H\vec x.
\end{aligned}\tag{3-14}$$

数值实现直接求解末行正定线性方程组，无需显式求逆。该模型的奇异值分解与软收缩推导已集中展开于[第 0 章 §0.3.3 式(0-22)](00_math-foundations.md#sec-0-3-3)：精确逆把奇异值 $\sigma$ 映为 $1/\sigma$，而式(3-14)改为有界滤波因子 $\sigma/(\sigma^2+\varepsilon)$，在压住弱模态底噪的同时把该模态信号传递系数缩为 $\sigma^2/(\sigma^2+\varepsilon)$（双通道条件数 $19$ 下精确逆与 $\varepsilon=0.01$ 的折中手算见 [E03-09](#e03-09)）。

除电路串扰与刚性球壳外，结构封装还常引入两类**边界反射与声学谐振失配**：

- **桌面半空间刚性反射与梳状滤波**：将会议圆盘阵尽量平贴硬质刚性桌面（声孔高度 $h\to0$）时，直达声与桌面镜像反射几乎同相叠加，带来约 $+6.02\ \mathrm{dB}$ 声压加倍且语音频带内无近距陷波；若把阵列支高 $h$（如立式终端 $h=2\ \mathrm{cm}$），正上方入射波与桌面反射产生 $2h$ 往返路程差，在半波奇数倍 $f=(2k+1)c/(4h)$（$k=0,1,2,\dots$，首阶 $f_{\mathrm{notch}}=c/(4h)\approx4.29\ \mathrm{kHz}$）处周期性切出一排等间隔深陷波。因其幅频响应像一把等齿距的梳子，声学上称为**梳状滤波（comb filtering）**，斜入射时陷波频率还会随仰角漂移。
- **MEMS 声孔—前腔高频亥姆霍兹谐振**：外壳导音孔与 MEMS 振膜前腔构成微型亥姆霍兹谐振器。**短直孔声学前腔的谐振峰通常落在 $8$～$15\ \mathrm{kHz}$，而加长细导音管或弹性橡胶靴会把谐振峰拉低至 $3$～$8\ \mathrm{kHz}$**，在峰顶附近诱发数分贝增益突起与陡峭相移。各通道胶厚、防尘网阻尼或开孔偏心的微小差异会使谐振峰错位并放大高频失配；完整的硬件声腔谐振模型、防水透气膜与结构隔振设计统一主讲于[第 10 章 §10.2](10_engineering-practice.md#sec-10-2)，低频垫圈微漏气引起的极点失配则见 §3.4.4 与 [E03-18](#e03-18)。

<a name="sec-3-4-3"></a>

#### 3.4.3 位置自标定：有锚测绘、无锚边走边建图

结构件装配公差或分布式设备随手摆放带来的**阵元位置误差**，在高频段会直接转化成显著的导向相位失配。以 $8\ \mathrm{kHz}$ 为例，声波波长仅 $\lambda=343/8000\approx4.29\ \mathrm{cm}$。

远场平面波下，决定相对相位偏差的是**相对基线位置误差在声源方向 $\vec u$ 上的内积投影**。设第 $m$ 麦与参考麦的安装坐标误差为 $\Delta\vec r_m$ 与 $\Delta\vec r_0$，记相对基线误差 $\delta\vec b_m=\Delta\vec r_m-\Delta\vec r_0$（$\mathrm{m}$）；把误差代入式(3-1)的相位项并相减消去名义坐标，便得到相对导向相位偏差（$\mathrm{rad}$）：

$$\begin{aligned}
\Delta\phi_m
&=\frac{2\pi f}{c}\,\delta\vec b_m^\top\vec u.
\end{aligned}\tag{3-15}$$

核对几个具体数字就能建立工程量感：若某只麦克风沿 $+x$ 轴装偏了 $2\ \mathrm{mm}$（参考麦未偏），声源从 $+y$ 正横方向（$\theta=0^\circ$）入射时投影为零，相位偏差为 $0^\circ$；从 $\theta=30^\circ$ 入射时投影为 $1\ \mathrm{mm}$，$8\ \mathrm{kHz}$ 下相位偏约 $8.4^\circ$。

若声源沿 $+x$ 端射（$\theta=90^\circ$）入射，投影拉满 $2\ \mathrm{mm}$，$8\ \mathrm{kHz}$ 下相位偏差由 $2\pi\times0.002/0.042875$ 算得约 $0.293\ \mathrm{rad}$（约 $16.8^\circ$，近 $17^\circ$）。

标定麦克风三维坐标在工程上分为两条路线：

- **有锚点几何标定（anchor-based calibration）**：在消声室或房间内若干已知方位 $\vec u_q$（$q=1,\dots,Q$）处依次播放标定声源，利用多通道 TDOA 反解麦克风相对基线 $\vec b$。即便通道间混有未知的固定硬件采集延迟 $\delta_t$，把等效路程偏置 $\ell_t=c\delta_t$ 拼进四维参数向量 $\vec p_{\mathrm{cal}}=(\vec b^\top,\ell_t)^\top$、并将各已知方向行叠成 $\mathbf U\in\mathbb{R}^{Q\times3}$，就能写出无量纲增广线性标定模型（把秒乘声速 $c$ 折算成米制 $\ell_t$ 是为了做量纲与数值尺度平衡，使设计矩阵 $\mathbf D$ 各列都落在 $[-1,1]$ 内，避免直接混排米与秒时产生 $343$ 倍尺度畸变）：

  $$\begin{aligned}
  \tau_q&=-\frac{\vec u_q^\top\vec b}{c}+\delta_t,\qquad
  \mathbf D=[-\mathbf U,\ \vec 1_Q],\\
  \mathbf D\vec p_{\mathrm{cal}}&=c\vec\tau.
  \end{aligned}$$

  因为几何投影 $-\vec u_q^\top\vec b/c$ 随方向 $\vec u_q$ 变化而 $\delta_t$ 恒定，只要 $\operatorname{rank}(\mathbf D)=4$，线性最小二乘即可同时拆解出三维基线 $\vec b$ 与固定延迟 $\delta_t$。

  这里有一处容易忽略的秩退化陷阱：哪怕四个非共面三维方向张满 $\mathbb{R}^3$、使 $\operatorname{rank}(\mathbf U)=3$，只要它们处于**同一个俯仰角**（$u_{q,z}$ 为常数），就永远拆不开高度 $b_z$ 与固定时延 $\delta_t$。物理直觉很清楚：标定声源绕水平面转满一圈时，只要仰角不变，它投射到竖直高度 $b_z$ 上的路程差永远是一个固定常数 $-b_z u_{q,z}$，与同样不随方位改变的电路固定偏置 $c\delta_t$ 混成了一笔总账。

  代数上这表现为 $\mathbf D$ 的第 $3$ 列（$-u_{q,z}$）与第 $4$ 列 $\vec 1_Q$ 线性相关，使 $\operatorname{rank}(\mathbf D)<4$；要打破退化，标定声源必须覆盖至少两个不同仰角（完整推导与音频验证详见 [E03-16](#e03-16) 式(3-18)～(3-19)）。

- **无锚点几何自标定（self-calibration）**：在未知声源位置下同时反推声源轨迹与麦克风坐标。由欧氏几何距离差的不变性可知，没有外部锚点时，纯内部距离或时差观测无法区分整套“阵列 + 声源”在房间里的刚体平移、旋转与手性镜像，仅用远场方向观测还无法确定整体缩放尺度（奠基分析见 Rockah 与 Schultheiss 1987，*IEEE TASSP*）。把麦 0 固定在原点、麦 1 固定在 $+x$ 轴、麦 2 固定在 $+xy$ 半平面，只是选定一套局部内部参考系。

  此外需注意同步前提：基于绝对传播时间的到达时间（Time of Arrival，TOA）求解器不能直接搬给发声时刻未知的 TDOA 数据。针对“接收同步、发声时刻未知”的最小代数框架可参阅 [Zhayida 等（2016，§2、§5～6）](https://arxiv.org/abs/1610.02392)，上游接口核对见[空间算法源码研究](../codes/chapters/ch00/research/01_spatial_and_tracking.md)；跨设备异步节点还必须联立[第 10 章 §10.2](10_engineering-practice.md#sec-10-2) 的时钟偏移与漂移估计。

<a name="sec-3-4-4"></a>

#### 3.4.4 失配灵敏度表：先坏哪、坏多少

为了便于硬件立项与产线制定公差预算，下表汇总了五类典型失配的示例量级、最先受损的环节、定量后果及工程对策。表中数字用于对照不同失配的物理放大规律，实际产品验收门限须按自身孔径与频带核算；模型扰动下子空间偏差与方差界可参阅 Swindlehurst 与 Kailath（1992，*IEEE TSP*）：

| 失配类型 | 示例量级 | 首先受影响的量 | 按该示例计算 | 可采取的措施 |
|---|---|---|---|---|
| 增益失配 | $1\%$（约 $0.1\ \mathrm{dB}$） | 差分／超指向零陷 | 后方相对单麦残差 $-40\ \mathrm{dB}$，归到前方主瓣约 $-31\ \mathrm{dB}$ | 受控声场测相对增益并补偿 |
| 相位失配 | $2^\circ$（高频段） | 高频指向与零陷 | $8\ \mathrm{kHz}$ 下等效 $0.24\ \mathrm{mm}$ 路程差，MUSIC 谱峰偏移、旁瓣抬高 | 按频点测量并补偿相对复响应 |
| 位置误差 | 投影误差 $2\ \mathrm{mm}$ | 高频导向矢量 | $1\ \mathrm{kHz}$ 相偏约 $2.1^\circ$（两路相减残余约 $-29\ \mathrm{dB}$，精确 $-28.72\ \mathrm{dB}$）；$8\ \mathrm{kHz}$ 升至约 $16.8^\circ$（残余恶化至约 $-11\ \mathrm{dB}$，精确 $-10.69\ \mathrm{dB}$） | 有锚／无锚三维位置标定 |
| 耦合与散射 | 随壳体与频率变 | 零陷深度与旁瓣 | 偏离自由场平面波流形，不能仅靠固定孔径倍数近似 | 实测流形或正则化逆补偿 |
| 时钟漂移 | 相对频偏 $50\ \mathrm{ppm}$ | TDOA 系统性漂移 | 运行 $1\ \mathrm{h}$ 累积 $0.18\ \mathrm{s}$ 时移，彻底淹没微秒级时差 | 硬件共时钟或在线同步补偿 |

使用这张对比表时，建议重点把握四条工程脉络：

1. **看分母基准，不要混读零陷分贝值**：第一行增益失配中，$-40\ \mathrm{dB}$ 是后方残留除以单麦原始输入幅度；而归一化波束图的零陷深度还要除以失配后衰减的前方主响应（算例 3-1 中为 $0.3663$），实际波束零陷只有约 $-31\ \mathrm{dB}$。
2. **区分高频几何误差与低频声孔极点失配**：第三行 $2\ \mathrm{mm}$ 位置投影误差导致的相偏随频率线性增长：$1\ \mathrm{kHz}$ 约 $2.1^\circ$、相减残余约 $-29\ \mathrm{dB}$，$8\ \mathrm{kHz}$ 增至约 $16.8^\circ$、残余恶化至约 $-11\ \mathrm{dB}$。与之相反，MEMS 进声孔密封泡棉出现微米级漏气时，会把一阶声学高通截止频率从 $25\ \mathrm{Hz}$ 抬升至 $80\ \mathrm{Hz}$，引入随频率降低而剧增的相偏 $\arctan(f_c/f)$。

   这种缺陷在产线极易漏检：在常规 $1\ \mathrm{kHz}$ 抽检点，两麦灵敏度差只有 **$-0.025\ \mathrm{dB}$**（远低于 $\pm0.2\ \mathrm{dB}$ 门限）；但到了 $100\ \mathrm{Hz}$ 语音基频，漏气通道会产生 **$24.6^\circ$**（精确 $24.62^\circ$）的寄生超前相偏。它高达 $2\ \mathrm{cm}$ 麦距物理传播相位 $2.10^\circ$ 的 **$11.7$ 倍**，直接把一阶心形波束前后翻转、前后比跌至 **$-1.22\ \mathrm{dB}$**（完整算例见 [E03-18](#e03-18)）。

   因此，搭载差分或超指向算法的量产线除 $1\ \mathrm{kHz}$ 灵敏度外，还需加测 $100$～$125\ \mathrm{Hz}$ 低频相对幅相一致性。

   片上补偿原语也各有边界：[ADI SigmaStudio 离线麦克风匹配模块](https://wiki.analog.com/resources/tools-software/sigmastudio/toolbox/adialgorithms/offlinemicrophonematch)仅做双通道宽带电平对齐；在 TI TAC5x1x 系列编解码器上，`Phase Calibration` 模块提供逐通道纯整数调制器时钟延迟（线性相频），适合抵消采样管线或声孔路径差，却拉不平低频高通极点的弯曲相频；频率相关幅相均衡则需启用其每通道最多 $3$ 级的可编程数字二阶 IIR 双二阶滤波器（配置见 [TI 应用说明 SLAAEH6，2024](https://www.ti.com/lit/pdf/SLAAEH6)）。

3. **分清分布式时钟漂移的两种计数定义**：第五行 $50\ \mathrm{ppm}$ 指两节点实际采样率的相对差；若两颗晶振各自容差 $\pm50\ \mathrm{ppm}$，一快一慢相对误差可达 $100\ \mathrm{ppm}$。在标称 $16\ \mathrm{kHz}$ 下运行 $1$ 小时（$3600\ \mathrm{s}$），同一物理时刻两节点相差 $2880$ 个采样点，按标称采样率折合 $0.18\ \mathrm{s}$；若比较两节点数组同一采样下标 $n=57600000$ 的真实物理时刻，时间差为 $n|1/f_1-1/f_2|=0.18/1.00005\approx0.179991\ \mathrm{s}$。
4. **可追溯的产线标定流程**：量产标定通常按“受控声场测流形 → 补偿参数带元数据写入设备 → 留出方向复测主瓣、旁瓣与零陷”三步实施。落盘文件除复系数外，还应绑定设备序列号、通道顺序、坐标系与单位、参考麦编号、采样率、频率网格、温湿度与校验摘要；固件加载若发现通道数或频率网格不匹配应直接拒绝套用。

本书[阵列几何与导向矢量核](../codes/chapters/ch03/core/geometry.py)统一实现了遵循 [§2.1](02_basics-signal-model.md#sec-2-1) 与式(3-1)符号约定的平面波及球面波导向矢量，供接入实测流形前快速核对坐标轴与共轭符号。至此，阵列几何排布与校准的地基已经打牢；从下一章开始，我们将进入多通道信号处理的核心算法篇，从经典的 GCC-PHAT 一步步展开声源定位（DOA 估计）。

<a name="sec-3-5"></a>

### 3.5 本章练习

> **适用范围与复现提示**：本章练习默认取 $c=343\ \mathrm{m/s}$，合成音频通用口径见[15 分钟入门指南](00a_quickstart.md)与[音频实验手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。一键复算可运行 `.venv/bin/python -m codes.chapters.ch03.chapter03_experiments`，分题脚本另见[跨章空间练习脚本](../codes/chapters/ch00/cross_chapter/exercises_spatial.py)、[协同阵协方差练习脚本](../codes/chapters/ch03/coarray_covariance_exercise.py)与[自校准演示脚本](../codes/chapters/ch03/examples/self_calibration_demo.py)。

下表按学习深度将全部 18 题原地分为两档，初学可先完成第一档巩固主线，第二档留到学习第 4、5、14 章时再对照延伸：

| 难度档位 | 练习编号与主题 |
|---|---|
| **基础与核心巩固（15 题）** | **几何与近远场**：[E03-02](#e03-02)（端射越界）、[E03-03](#e03-03)（方位角换算）、[E03-04](#e03-04)（球面波近似）、[E03-14](#e03-14)（近共面高度敏感性）；<br>**差分与空间混叠**：[E03-05](#e03-05)（双麦相减对称性）、[E03-08](#e03-08)（正六边形混叠）、[E03-12](#e03-12)（1% 增益失配音频）、[E03-15](#e03-15)（双频消歧音频）；<br>**协同计数与校准**：[E03-01](#e03-01)（滞后重数）、[E03-06](#e03-06)（方向与相偏）、[E03-09](#e03-09)（互耦正则逆）、[E03-10](#e03-10)（复增益手算）、[E03-13](#e03-13)（带噪参考偏差）、[E03-16](#e03-16)（有锚基线与时延音频）、[E03-18](#e03-18)（MEMS 漏气低频相偏） |
| **★ 进阶与跨章延伸（3 题，可先跳过）** | [E03-07](#e03-07)（虚拟协方差、空间平滑与相干失效 → [第 4 章 §4.6](04_doa-estimation.md#sec-4-6)）；[E03-11](#e03-11)（互质阵滞后孔洞 → [第 4 章 §4.6](04_doa-estimation.md#sec-4-6)）；[E03-17](#e03-17)（刚性球壳散射流形与越界 → [第 5 章 §5.8](05_beamforming.md#sec-5-8)、[第 14 章 §14.2](14_spatial-wearable-arrays.md#sec-14-2)） |

<a id="e03-01"></a>

#### E03-01：差分位置相同，观测次数也相同吗？

对位置 $\{0,1,2,3,4,5\}$ 和 $\{0,1,2,3,7,11\}$，枚举全部有序麦对，包括同一麦与自身配对。计算每个差分滞后的重数，并检查重数之和。位置单位为半波长。

**参考答案**：两种 6 麦布局各自包含 $6\times6=36$ 个有序麦对，零滞后 $\ell=0$（即 $i=j$）的重数均为 $6$。均匀线阵 $\{0,1,2,3,4,5\}$ 的有符号滞后覆盖 $-5$～$5$ 共 $11$ 个位置，重数呈三角形对称分布：$1,2,3,4,5,6,5,4,3,2,1$（总和为 $36$）。

嵌套阵 $\{0,1,2,3,7,11\}$ 的有符号滞后无间断覆盖 $-11$～$11$ 共 $23$ 个位置；正滞后 $1$～$11$ 的重数依次为 $3,2,1,2,1,1,1,1,1,1,1$，负滞后对称，全部重数之和仍为 $6+2\times15=36$。虽然重数大于 $1$ 的滞后可以在式(3-10)中取平均，但不同麦对往往共用同一颗麦克风且基于同一批快拍，误差并非相互独立；由单侧连续滞后 $0$～$11$ 构造的虚拟协方差矩阵维数为 $12\times12$，不可把有符号差集长度 $23$ 误当成 $23$ 路独立录音或 $22$ 个可分辨声源。

<a id="e03-02"></a>

#### E03-02：把越界时延与大角度误差分开

沿用算例 3-2 的双麦基线：麦 1 在 $x=0$、麦 2 在 $x=d=4\ \mathrm{cm}$，取 $c=343\ \mathrm{m/s}$，有向时差 $\tau_{12}=-\tau_{21}=d\sin\theta/c$。对真角 $0^\circ$ 和 $85^\circ$ 分别施加 $\pm10\ \mathrm{\mu s}$ 时差扰动并用完整反正弦反算，汇总四组结果的合法性状态，并说明当反正弦输入超出 $[-1,1]$ 时的工程接口记录规范。

**参考答案**：结合算例 3-2 的物理上限 $\tau_{\max}=d/c\approx116.62\ \mathrm{\mu s}$（$85^\circ$ 真时延约 $116.17\ \mathrm{\mu s}$），四组扰动按精确反正弦 $\hat\theta=\arcsin(c\hat\tau_{12}/d)$ 反演的结果与状态标志汇总如下（对应[跨章空间练习脚本](../codes/chapters/ch00/cross_chapter/exercises_spatial.py)中的端射误差核对）：

| 真角 $\theta$ | 时延扰动（μs） | 归一化自变量 $c\hat\tau_{12}/d$ | 合法标志 `valid` | 反演角度 $\hat\theta$ |
|---:|---:|---:|---|---|
| $0^\circ$ | $-10$ | $-0.0858$ | `true` | $-4.92^\circ$ |
| $0^\circ$ | $+10$ | $+0.0858$ | `true` | $+4.92^\circ$ |
| $85^\circ$ | $-10$ | $+0.9104$ | `true` | $+65.57^\circ$（偏差 $-19.43^\circ$） |
| $85^\circ$ | $+10$ | $+1.0819$ | `false` | `null`（实数域无解） |

工程代码应将越界观测显式标记为 `valid=false`、角度置 `null`，而不在无提示下静默截断为 $90^\circ$；即便下游追踪器为了连续输出采用端射夹限恢复，也必须保留越界诊断标志以便门控降权。

<a id="e03-03"></a>

#### E03-03：同一方向为什么会有两个方位角数字？

已知方向单位向量 $\vec u=[-1/2,-1/\sqrt{2},1/2]^\top$。按本书约定——方位角零点为 $+y$、正角转向 $+x$——反算方位角与俯仰角，并将角度重新代回方向向量。再与从 $+x$ 朝 $+y$ 计角的常见数学约定比较。

**参考答案**：对照式(3-1)的 $u_x=\sin\theta\cos\phi_{\mathrm{el}}$、$u_y=\cos\theta\cos\phi_{\mathrm{el}}$、$u_z=\sin\phi_{\mathrm{el}}$，由 $u_z=1/2$ 得俯仰角 $\phi_{\mathrm{el}}=\arcsin(1/2)=30^\circ$；水平方位角满足 $\tan\theta=u_x/u_y$，调用象限感知反正切 $\theta=\operatorname{atan2}(u_x,u_y)$ 代入 $(-1/2,-1/\sqrt{2})$ 得约 $-144.74^\circ$（代回式(3-1)双精度重构最大绝对误差小于 $10^{-14}$）。

若改用极坐标常见的“从 $+x$ 轴逆时针朝 $+y$ 轴起算”方位角 $\alpha$，同一向量满足 $\alpha=\operatorname{atan2}(u_y,u_x)\approx-125.26^\circ$；两套角通过 $\theta=90^\circ-\alpha$（模 $360^\circ$ 折回主值区间）一一换算。调用 [NumPy `arctan2(y, x)` / `atan2(y, x)`](https://numpy.org/doc/2.0/reference/generated/numpy.atan2.html) 时需留意前纵后横的参数次序，本书约定传入 `(u_x, u_y)`；若需兼容 NumPy 1.x 则统一调用 `numpy.arctan2`。

<a id="e03-04"></a>

#### E03-04：球面波何时足够接近平面波？

三只麦位于 $(-0.05,0)$、$(0,0)$、$(0.05,0)\ \mathrm{m}$，中心麦作参考，声速为 $343\ \mathrm{m/s}$。声源方向为本书方位角 $30^\circ$，距中心分别为 $0.2,0.5,2,20\ \mathrm{m}$。用真实距离差与平面投影分别计算相对时延，比较三通道时延误差的均方根，并换算为 $4\ \mathrm{kHz}$ 的相位误差。

**参考答案**：声源平面坐标为 $(r\sin 30^\circ,r\cos 30^\circ)=(r/2,\sqrt{3}r/2)$，第 $m$ 麦真实距离为 $d_m=\sqrt{r^2-2rx_m\sin 30^\circ+x_m^2}$，球面波相对时延为 $(d_m-r)/343$，平面波近似时延为 $-x_m\sin 30^\circ/343$。例如 $r=0.2\ \mathrm{m}$ 时，真实相对路程差约为 $[29.13,0,-19.72]\ \mathrm{mm}$，平面投影为 $[25,0,-25]\ \mathrm{mm}$。将三通道时延差（含参考麦零误差）求均方根（RMS）并乘 $360f$ 换算为 $4\ \mathrm{kHz}$ 未缠绕相位误差：

| 声源距离 $r$（m） | 三通道时延误差均方根（μs） | $4\ \mathrm{kHz}$ 未缠绕相位误差均方根（°） |
|---:|---:|---:|
| $0.2$ | $11.28$ | $16.24$ |
| $0.5$ | $4.47$ | $6.44$ |
| $2$ | $1.12$ | $1.61$ |
| $20$ | $0.11$ | $0.16$ |

同时在 $r=0.2\ \mathrm{m}$ 近距离处，按中心麦归一化的幅度比 $r/d_m$ 约为 $[0.8729,1,1.1094]$；随着距离拉远到 $2\ \mathrm{m}$ 以上，相位曲率偏差与幅度差同步收敛到平面波近似。

<a id="e03-05"></a>

#### E03-05：前后对称为什么不一定是 8 字形？

两个理想全向麦间距 $1\ \mathrm{cm}$，声速 $343\ \mathrm{m/s}$，频率 $1\ \mathrm{kHz}$。先计算不加电延迟的 $y=x_1-gx_2$，分别取 $g=0,0.5,1$，比较前端射、后端射和正横的幅度。再令 $g=1$，给后路增加 $d/c$ 延迟，比较两个端射方向。

**参考答案**：记单程间距相位角 $\phi_{\mathrm d}=2\pi fd/c\approx0.1832\ \mathrm{rad}$。不加电延迟时，前、后端射的复响应分别为 $1-ge^{-\mathrm{j}\phi_{\mathrm d}}$ 与 $1-ge^{+\mathrm{j}\phi_{\mathrm d}}$，模平方同为 $1+g^2-2g\cos\phi_{\mathrm d}$；正横两麦同相，幅度为 $|1-g|$（均相对单麦输入幅度统计，不做峰值归一化）：

| 实增益 $g$ | 前端射幅度 | 后端射幅度 | 正横幅度 |
|---:|---:|---:|---:|
| $0$ | $1.0000$ | $1.0000$ | $1.0000$ |
| $0.5$ | $0.5165$ | $0.5165$ | $0.5000$ |
| $1$ | $0.1829$ | $0.1829$ | $0.0000$ |

可见三行全都前后对称，但只有 $g=1$ 在正横处相消出零点呈 8 字形；再给 $g=1$ 的后路补上电延迟 $d/c$ 后，前端射幅度翻倍至 $|1-e^{-\mathrm{j}2\phi_{\mathrm d}}|=2\sin\phi_{\mathrm d}\approx0.3643$，后端射精确相消为 $0$，才由对称 8 字形变成单侧指向的心形。

<a id="e03-06"></a>

#### E03-06：方向误差还是通道相位误差？

两只同步麦克风位于 $x_1=0$、$x_2=d=8.575\ \mathrm{cm}$，声速为 $343\ \mathrm{m/s}$，频率为 $1\ \mathrm{kHz}$。按 [§2.3](02_basics-signal-model.md#sec-2-3) 的约定，麦 1 是参考通道；麦 2 有未知但在两次观测间不变的相对复增益 $g$。用两个方向已知的窄带校准声源，分别置于 $+30^\circ$ 与 $-30^\circ$，测得两麦复谱之比 $q_\theta=X_2/X_1$ 分别为 $1.2e^{\mathrm{j}75^\circ}$ 和 $1.2e^{-\mathrm{j}15^\circ}$。

求两次理想导向比与通道复增益 $g$；若漏做校准把 $g$ 当作 $1$，仅凭 $+30^\circ$ 观测相位反推角度会偏多少？最后说明为何单条未知方向观测无法同时分开方向与相位误差。

**参考答案**：

1. **算理想几何相位比**：$1\ \mathrm{kHz}$ 波长为 $0.343\ \mathrm{m}$，故麦距恰为四分之一波长 $d=\lambda/4=0.08575\ \mathrm{m}$，相对相位为 $\psi(\theta)=2\pi fd\sin\theta/c=(\pi/2)\sin\theta$。在 $\pm30^\circ$ 处几何相位分别为 $+45^\circ$ 与 $-45^\circ$，理想导向比 $a_2/a_1$ 分别为 $e^{\mathrm{j}45^\circ}$ 与 $e^{-\mathrm{j}45^\circ}$（未知的源复幅度在比值 $X_2/X_1$ 中已自动约掉）。
2. **求通道复增益与漏标测角偏差**：由 $q_\theta=g\,(a_2/a_1)$，两次观测分别给出 $1.2e^{\mathrm{j}(75^\circ-45^\circ)}$ 与 $1.2e^{\mathrm{j}(-15^\circ+45^\circ)}$，算出的复增益完全一致：$g=1.2e^{\mathrm{j}30^\circ}\approx1.0392+0.6\mathrm{j}$。若漏做校准，把 $+30^\circ$ 时测到的总相位 $75^\circ$ 全当成几何相位 $90^\circ\sin\hat\theta$，就会解出 $\sin\hat\theta=75/90=5/6$、即 $\hat\theta\approx56.44^\circ$，比真实方向偏出 **$26.44^\circ$**。
3. **单条未知方向观测的不可辨识性**：如果不知道声源在哪里，只拿到 $q=1.2e^{\mathrm{j}75^\circ}$ 这一个复数，那么“真方向 $30^\circ$ + 通道相移 $30^\circ$”与“真方向 $0^\circ$ + 通道相移 $75^\circ$”都会给出分毫不差的 $1.2e^{\mathrm{j}75^\circ}$。在无噪理想模型下，已知一个方向即可定出固定双麦相对复增益 $g$，第二个已知方向则用于交叉检验“$g$ 不随入射角改变（无显著壳体散射失配）”这一物理前提。

<a id="e03-07"></a>

#### E03-07：从三麦协方差构造虚拟四阵元统计量

承接 §3.3.2 的物理位置 $p=\{0,1,3\}$（单位半波长）与两不相关单位功率源（$0^\circ,+30^\circ$、噪声方差 $0.1$），验证由 $T_{ij}=r[i-j]$ 拼成的 $4\times4$ 虚拟 Toeplitz 矩阵的共轭对称性、特征值与物理通道数，再分别检验单快拍有限样本非半正定反例、空间平滑恢复半正定性，以及相干源失效反例。

**参考答案**：

1. **总体统计量结构校验**：直接核对 §3.3.2 由滞后 $r[0]=2.1,r[1]=1+\mathrm{j},r[2]=0,r[3]=1-\mathrm{j}$ 及共轭负滞后构造的 $4\times4$ 虚拟矩阵 $\mathbf T$：它满足厄米对称 $\mathbf T=\mathbf T^H$，且精确分解为两条正交四维虚拟导向矢量外积和加 $0.1\mathbf I_4$，四个特征值依次为 $4.1,4.1,0.1,0.1$（维数 $4$ 仅代表二阶滞后索引长度，物理采集通道仍为 $3$ 路）。

2. **有限样本直接填表失去半正定性的反例**：改取单帧物理快拍 $\vec x=[1,0,1]^\top$，物理样本外积 $\vec x\vec x^H$ 特征值为 $2,0,0$（合法半正定）；但按同滞后平均得到 $\hat r[0]=2/3,\hat r[\pm3]=1$、其余滞后为 $0$，直接填入 $4\times4$ Toeplitz 矩阵后特征值变为 $5/3,2/3,2/3,-1/3$，出现了负特征值 $-1/3$。为在有限样本下严格保证半正定，可采用 [Pal 与 Vaidyanathan 2010 第 IV 节](https://doi.org/10.1109/TSP.2010.2049264)的协同阵空间平滑（亦见 [doatools](https://github.com/morriswmz/doatools.py) 的 `CoarrayACMBuilder1D` 与[上游锁表](../codes/chapters/ch00/SOURCES.lock.json)），对 $\mathbf T$ 的四列 $\vec t_q$ 求外积平均：

    $$\begin{aligned}
    \mathbf R_{\mathrm{ss}}
    &=\frac14\sum_{q=0}^{3}\vec t_q\vec t_q^H
    =\frac14\mathbf T\mathbf T^H.
    \end{aligned}\tag{3-16}$$

    对任意向量 $\vec v$，二次型 $\vec v^H\mathbf R_{\mathrm{ss}}\vec v=\frac14\|\mathbf T^H\vec v\|_2^2\ge0$ 恒非负；且因 $\mathbf T=\mathbf T^H$ 为厄米矩阵，$\mathbf R_{\mathrm{ss}}=\frac14\mathbf T^2$ 与 $\mathbf T$ 共享特征向量、特征值按 $\lambda\mapsto\lambda^2/4$ 映射，于是上述单帧反例的四个特征值 $5/3,2/3,2/3,-1/3$ 平方非负化为 $25/36,1/9,1/9,1/36$（注意量纲也从电压平方 $\mathrm{V}^2$ 变成了四次方 $\mathrm{V}^4$）。

3. **相干源失效反例**：另在三麦均匀位置 $p=\{0,1,2\}$ 上放 $0^\circ$ 与 $30^\circ$ 两个播放**完全相同波形**的无噪相干源，两路导向和 $[1,1,1]^\top+[1,\mathrm{j},-1]^\top$ 使合成快拍固定正比于 $\vec v=[2,1+\mathrm{j},0]^\top$，总体协方差 $\mathbf R=\vec v\vec v^H$ 中同属滞后 $+1$ 的两个元素分别为 $R_{10}=2+2\mathrm{j}$ 与 $R_{21}=0$，已不再相等，不能直接套用式(3-10)。

<a id="e03-08"></a>

#### E03-08：六个通道一起比较，仍会有完全相同的相位吗？

取算例 3-3 的六麦均匀圆环：半径 $r=0.0375\ \mathrm{m}$，水平坐标为 $r(\cos m\pi/3,\sin m\pi/3)$（$m=0,\dots,5$），以 $m=0$ 处的 $(r,0)$ 为参考麦。先求精确临界混叠频率 $f_*=c/(\sqrt{3}r)$，检查该频率下的水平 $\theta=0^\circ$ 与 $180^\circ$；再在 $8\ \mathrm{kHz}$ 构造两个不同的水平方向，使完整六维相对导向矢量完全重合，并分析在圆心增设第 $7$ 颗中心麦能否消除这对混叠。

**参考答案**：

1. **临界混叠频率核验**：按算例 3-3 第 2 步的层间距推导，由 $343/(\sqrt{3}\times0.0375)$ 得临界频率 $f_*\approx5280.8\ \mathrm{Hz}$（波长 $\lambda_*=\sqrt{3}r$）。此时 $\theta=0^\circ$ 与 $180^\circ$ 的方向差为 $(0,2,0)^\top$，六只麦克风纵坐标 $y_m\in\{0,\pm\sqrt{3}r/2\}$ 给出的路程差整周数依次为 $[0,1,1,0,-1,-1]\in\mathbb{Z}^6$，严格满足式(3-6)，证明等号处确有空间混叠。
2. **在 $8\ \mathrm{kHz}$ 显式构造水平混叠方向对**：在 $8\ \mathrm{kHz}$ 下 $\lambda=343/8000=0.042875\ \mathrm{m}<\lambda_*$，只需让两方向的 $y$ 分量差缩减为 $2b=\lambda/(\frac{\sqrt{3}}{2}r)$，令

    $$\begin{aligned}
    b&=\frac{\lambda}{\sqrt{3}r}\approx0.6601,\qquad
    a=\sqrt{1-b^2}\approx0.7512,\\
    \vec u&=(a,b,0)^\top,\qquad\qquad\ \ \,
    \vec v=(a,-b,0)^\top.
    \end{aligned}$$

    这两个水平单位方向对应的本书方位角分别为 $\operatorname{atan2}(a,b)\approx48.69^\circ$ 与 $\operatorname{atan2}(a,-b)\approx131.31^\circ$。因为 $\vec u-\vec v=(0,2b,0)^\top$，六条基线的路程差除以 $8\ \mathrm{kHz}$ 波长依然精确等于整数 $[0,1,1,0,-1,-1]$，完整六维导向矢量在双精度下完全重合。

    即使像图 8(e) 那样在圆心 $(0,0,0)$ 再加第 $7$ 颗全向中心麦，参考麦 $(r,0,0)$ 到圆心的基线沿 $x$ 轴、与 $\vec u-\vec v$ 正交（整周数为 $0$），第 $7$ 通道同样给出完全相同的相位，单靠中心加麦不能消除这对 $8\ \mathrm{kHz}$ 水平空间混叠。

<a id="e03-09"></a>

#### E03-09：互耦矩阵可逆，为什么补偿后噪声仍然很大？

已知观测 $\vec x=\mathbf C\vec s+\vec n$，其中互耦矩阵为

$$\mathbf C=\begin{bmatrix}1&0.9\\0.9&1\end{bmatrix},$$

$\vec n$ 是混合**之后**加入的独立单位方差噪声，$\mathbb{E}[\vec n\vec n^H]=\mathbf I_2$。比较精确逆与式(3-14)中 $\varepsilon=0.01$（配套脚本字段记作 `regularization_eta`）的正则化解。

**参考答案**：对称矩阵 $\mathbf C$ 在正交共模向量 $[1,1]^\top/\sqrt{2}$ 与差模向量 $[1,-1]^\top/\sqrt{2}$ 上的特征值分别为 $\lambda_+=1.9$ 与 $\lambda_-=0.1$（条件数 $19$）。

- **直接左乘精确逆 $\mathbf C^{-1}$**：共模与差模增益分别为 $1/1.9$ 与 $1/0.1=10$；由正交对称性转回物理通道，每路输出后置噪声方差增至 $\frac12\bigl[(1/1.9)^2+10^2\bigr]\approx50.14$（若噪声在耦合前混入即 $\mathbf C(\vec s+\vec n)$，精确逆后每路方差则仍保持 $1$）。
- **采用 $\varepsilon=0.01$ 正则化求逆**：按式(3-14)，两模态滤波系数变为 $1.9/(1.9^2+0.01)\approx0.5249$ 与 $0.1/(0.1^2+0.01)=5$，每通道输出后置噪声方差大幅回落至 $\frac12(0.5249^2+5^2)\approx12.64$；与此同时，共模信号传递系数为 $1.9\times0.5249\approx0.9972$，而差模信号传递系数变为 $0.1\times5=0.5$（差模幅度减半），清晰体现了降噪与差模保真度之间的折中。

<a id="e03-10"></a>

#### E03-10：从两次复数观测手算一个通道标定系数

可靠的已知输入为 $\vec z=[1,2\mathrm{j}]^\top$，真实通道增益为 $g=1+0.5\mathrm{j}$。两次观测分别加入误差 $\vec n=[0.1,-0.2\mathrm{j}]^\top$，因此测得 $\vec y=[1.1+0.5\mathrm{j},-1+1.8\mathrm{j}]^\top$。按式(3-12)估计增益，求两个残差和残差平方和；再解释 $\vec z=\vec 0$ 时如何处理。

**参考答案**：校准输入总能量为 $\vec z^H\vec z=|1|^2+|2\mathrm{j}|^2=1+4=5$；注意式(3-12)分子第 $2$ 项必须取复共轭 $z_2^*=-2\mathrm{j}$：

$$\begin{aligned}
\sum_{i=1}^2 z_i^* y_i
&=(1)(1.1+0.5\mathrm{j})
+(-2\mathrm{j})(-1+1.8\mathrm{j})\\
&=1.1+0.5\mathrm{j}+3.6+2\mathrm{j}=4.7+2.5\mathrm{j},
\end{aligned}$$

故 $\hat g=(4.7+2.5\mathrm{j})/5=0.94+0.5\mathrm{j}$。拟合预测值 $\hat g\vec z=[0.94+0.5\mathrm{j},-1+1.88\mathrm{j}]^\top$，拟合残差 $\vec r=\vec y-\hat g\vec z=[0.16,-0.08\mathrm{j}]^\top$，残差平方和为 $0.16^2+0.08^2=0.032$。

对比两个内积可加深理解：原始噪声与输入的内积为 $\vec z^H\vec n=0.1+(-2\mathrm{j})(-0.2\mathrm{j})=-0.3\ne0$，造成估计偏差 $\hat g-g=(\vec z^H\vec n)/5=-0.06$；拟合残差则恒满足正规方程正交性 $\vec z^H\vec r=0.16+(-2\mathrm{j})(-0.08\mathrm{j})=0$。当 $\vec z=\vec 0$ 时激励能量与分母均为零，代码必须直接拒绝标定。

<a id="e03-11"></a>

#### E03-11：互质阵有 17 个滞后，为什么虚拟矩阵不能直接取 9 维？

图 10 的互质阵位置为 $\{0,3,4,6,8,9\}$，单位为某个固定设计频率的半波长。枚举全部 $36$ 个有序麦对，求不同滞后集合、重数、缺失位置与连续中心段。和六麦 ULA、六麦嵌套阵比较物理跨度及可直接填成的连续虚拟矩阵维数。

**参考答案**：枚举两两之差可得正滞后集合为 $\{1,2,3,4,5,6,8,9\}$（重数依次为 $2,2,3,2,2,2,1,1$），连同对称负滞后与重数为 $6$ 的零滞后，共有 $1+2\times8=17$ 个不同有符号滞后（重数总和为 $6+2\times15=36$），其中 **$\pm7$ 缺失**。三种六麦构型横向对比如下：

| 六麦整数网格构型 | 物理跨度（网格单位） | 不同有符号滞后总数 | 无洞连续中心段 | 无补洞虚拟矩阵维数 |
|---|---:|---:|---|---:|
| 均匀阵：$0,1,2,3,4,5$ | $5$ | $11$ | $-5$～$5$ | $6$ |
| 嵌套阵：$0,1,2,3,7,11$ | $11$ | $23$ | $-11$～$11$ | $12$ |
| 互质阵：$0,3,4,6,8,9$ | $9$ | $17$ | $-6$～$6$ | $7$ |

要填满一颗 $9\times9$ 虚拟 Toeplitz 矩阵，必须备齐 $-8$～$8$ 的全部连续滞后，而互质阵在 $\pm7$ 处断开了，因此不引入额外稀疏补全假设时只能截取 $-6$～$6$ 构造 $7\times7$ 虚拟矩阵。

<a id="e03-12"></a>

#### E03-12：1% 增益误差怎样变成后方残留？

本题对应算例 3-1 的 $d=1\ \mathrm{cm}$ 双麦一阶差分器，配套四份 $16\ \mathrm{kHz}$、时长 $2\ \mathrm{s}$（$32000$ 点）的可试听合成音频；此处沿用算例 3-1 的 $1$ 起点记号 $x_1,x_2$，后续 [E03-16](#e03-16)～[E03-18](#e03-18) 恢复零起点 $x_0,x_1$。

设基准传播延迟 $b=2\ \mathrm{ms}$、单程麦间延迟 $\tau=d/c$：前方信号 $F(t)$ 为 $[0.1,0.7)\ \mathrm{s}$ 内的 $1\ \mathrm{kHz}$ 纯音（幅度 $0.25$），后方干扰 $B(t)$ 为 $[0.9,1.5)\ \mathrm{s}$ 内的 $1.6\ \mathrm{kHz}$ 纯音（幅度 $0.25$，首尾均带 $10\ \mathrm{ms}$ 线性渐变）。后麦存在 $+1\%$ 幅度偏差（实际增益 $1.01$）：

$$\begin{aligned}
x_1(t)&=F(t-b)+B(t-b-\tau),\\
x_2(t)&=1.01\bigl[F(t-b-\tau)+B(t-b)\bigr].
\end{aligned}$$

未校准差分输出直接算 $x_1(t)-x_2(t-\tau)$，已知增益补偿输出先除 $1.01$ 再算 $x_1(t)-x_2(t-\tau)/1.01$。请分别计算前段 $1\ \mathrm{kHz}$ 与后段 $1.6\ \mathrm{kHz}$ 在两种处理下的稳态输出幅度及相对分贝值，并与下方 WAV 试听及实读结果核对：

- 双通道原始输入：[播放双麦观测](../codes/chapters/ch03/audio/dma_calibration_array.wav)
- 理想前方差分参考：[播放目标参考](../codes/chapters/ch03/audio/dma_calibration_target.wav)
- $1\%$ 增益失配输出：[播放增益失配输出](../codes/chapters/ch03/audio/dma_calibration_mismatch.wav)
- 已知增益校正输出：[播放已知增益校正输出](../codes/chapters/ch03/audio/dma_calibration_corrected.wav)

**参考答案**：避开首尾渐变与传播过渡，分别取前段稳定窗 $[0.15,0.65)\ \mathrm{s}$ 与后段稳定窗 $[0.95,1.45)\ \mathrm{s}$（各 $8000$ 点）拟合对应频率正余弦相量求幅度。在 $1\ \mathrm{kHz}$ 前段，理想差分增益比为 $2\sin(2\pi\times1000\tau)\approx0.3643$，乘输入幅度 $0.25$ 得目标输出幅度约 $0.09108$。

在 $1.6\ \mathrm{kHz}$ 后段，未校准输出因 $|1-1.01|=0.01$ 漏出 $0.01\times0.25=0.00250$ 的后方纯音残留，相对单麦输入为 $-40.0\ \mathrm{dB}$；若与前段 $1\ \mathrm{kHz}$ 失配输出 $0.09157$ 跨频比较，比值为 $20\log_{10}(0.00250/0.09157)\approx-31.28\ \mathrm{dB}$（对应算例 3-1 的 $1\ \mathrm{kHz}$ 零陷深度）。

按同频 $1.6\ \mathrm{kHz}$ 失配前方主瓣 $|B_{\mathrm{front}}(1.6\ \mathrm{kHz})|=|1-1.01e^{-\mathrm{j}2\phi_{\mathrm d}(1.6\ \mathrm{kHz})}|\approx0.58080$ 归一化，真实同频波束零陷深度为 $20\log_{10}(0.01/0.58080)\approx\mathbf{-35.28\ \mathrm{dB}}$。经 $1.01$ 增益校正后，后段残留彻底归零：

| 评估文件与稳定评分区间 | 浮点生成纯音幅度 | WAV（PCM16）实读拟合幅度 |
|---|---:|---:|
| 目标参考 ／ 已知增益校正，前段 $1\ \mathrm{kHz}$ | $0.09108$ | $0.09108$ |
| $1\%$ 增益失配输出，前段 $1\ \mathrm{kHz}$ | $0.09157$ | $0.09157$ |
| $1\%$ 增益失配输出，后段 $1.6\ \mathrm{kHz}$ | $0.00250$ | $0.00250$ |
| 目标参考 ／ 已知增益校正，后段 $1.6\ \mathrm{kHz}$ | $0$（机器舍入量级） | $0$ |

<a id="e03-13"></a>

#### E03-13：参考麦带噪时，残差更小为什么仍会标错？

把一个真实通道增益为 $g=2$ 的系统写成 $y_i=2s_i$；输出端暂不加噪声。校准者无法直接取得干净输入 $s_i$，只能测得混有独立误差 $e_i$ 的带噪参考 $z_i=s_i+e_i$。用下面四个等权观测按式(3-12)估计增益：

| 观测 $i$ | 干净输入 $s_i$ | 参考噪声 $e_i$ | 可用参考 $z_i$ | 输出 $y_i$ |
|---|---:|---:|---:|---:|
| $1$ | $1$ | $0.5$ | $1.5$ | $2$ |
| $2$ | $1$ | $-0.5$ | $0.5$ | $2$ |
| $3$ | $-1$ | $0.5$ | $-0.5$ | $-2$ |
| $4$ | $-1$ | $-0.5$ | $-1.5$ | $-2$ |

所有幅度采用相同的示意单位，通道增益无量纲。求最小二乘估计 $\hat g$、拟合残差及平方和，检查可用参考与拟合残差是否正交；再将真实增益 $2$ 直接乘可用参考 $\vec z$，比较两种预测的残差。若把这四个观测完整重复 $100$ 次，估计结果会改变吗？

**参考答案**：

1. **分子中的噪声交叉项相消，分母中的噪声能量却保留了下来**：本题满足 $\sum_i s_i e_i=0$、$\sum_i s_i^2=4$、$\sum_i e_i^2=1$，逐项代入式(3-12)得

    $$\begin{aligned}
    \vec z^H\vec y&=1.5\times2+0.5\times2\\
    &\quad+(-0.5)\times(-2)+(-1.5)\times(-2)=8,\\
    \vec z^H\vec z&=1.5^2+0.5^2+(-0.5)^2+(-1.5)^2=5,\\
    \hat g&=\frac{8}{5}=1.6.
    \end{aligned}$$

    倘若能拿到干净输入 $\vec s$，分子同样为 $8$、分母为 $4$，才能恢复真实增益 $2$。带噪参考让分母凭空多出了参考噪声能量 $\sum_i e_i^2=1$，而普通最小二乘默认自变量无噪，结果把真实增益 $2$ 系统性拉低到了 $1.6$。

2. **训练残差更小且与参考正交，并不等于恢复了真实物理增益**：用 $\hat g=1.6$ 乘带噪参考得预测值 $1.6\vec z=[2.4,0.8,-0.8,-2.4]^\top$，对应拟合残差与内积为

    $$\begin{aligned}
    \vec r&=\vec y-1.6\vec z=[-0.4,1.2,-1.2,0.4]^\top,\\
    \|\vec r\|_2^2&=0.16+1.44+1.44+0.16=3.2,\\
    \vec z^H\vec r&=1.5\times(-0.4)+0.5\times1.2\\
    &\quad+(-0.5)\times(-1.2)+(-1.5)\times0.4=0.
    \end{aligned}$$

    反过来，如果代入真实物理增益 $g=2$ 去乘带噪参考 $\vec z$，预测残差为 $\vec y-2\vec z=-2\vec e=[-1,1,-1,1]^\top$，残差平方和达到 $4>3.2$。原因很清楚：普通最小二乘最小化的是“用带噪参考 $z$ 线性预测 $y$”的均方误差，而不是结构参数 $y=gs$ 的辨识误差。

3. **单纯堆叠观测次数救不了含误差变量偏差**：把这四个观测原封不动重复 $100$ 次，分子变为 $800$、分母变为 $500$，比值依然停在 $800/500=1.6$。推广到一般零均值不相关总体：设 $z=s+e$、$y=gs$，其中 $\mathbb{E}[se^*]=0$，$P_s=\mathbb{E}[|s|^2]>0$，$P_e=\mathbb{E}[|e|^2]$，总体二阶矩之比为

    $$\begin{aligned}
    \mathbb{E}[z^*y]&=g\,\mathbb{E}[(s+e)^*s]=gP_s,\qquad
    \mathbb{E}[|z|^2]=P_s+P_e,\\
    g_{\mathrm{ratio}}
    &=\frac{\mathbb{E}[z^*y]}{\mathbb{E}[|z|^2]}
    =\frac{gP_s}{P_s+P_e}.
    \end{aligned}\tag{3-17}$$

    大样本下普通最小二乘收敛到总体比值 $g_{\mathrm{ratio}}$（总体期望之比不同于有限样本比值的期望）。本题 $P_s=1$、$P_e=0.25$，故 $g_{\mathrm{ratio}}=2/1.25=1.6$。唯有提高参考信噪比（$P_e\ll P_s$）或改用总体最小二乘（[附录 C §18.3.1](18_appendix-advanced-math.md#sec-18-3-1)）与工具变量法，才能消除该衰减偏差；若噪声与源相关，分子分母还会多出交叉项。

<a id="e03-14"></a>

#### E03-14：从共面镜像到近共面满秩，离面高度怎样决定法向灵敏度？

四只同步理想麦克风位于 $(0,0,0)$、$(0.04,0,0)$、$(0,0.04,0)$、$(0,0,h)\ \mathrm{m}$，以麦 0 为参考；上下镜像候选方向为 $\vec u_\pm=(0.3,0.4,\pm\sqrt{0.75})^\top$，以 $\vec u_+$ 为真实方向。

请完成三项核算：（1）检验 $h=0$（前三只共面阵）时两镜像方向的相对时延与基线矩阵秩；（2）分别取 $h=0.04,0.004,0.0004\ \mathrm{m}$，求基线矩阵 $\mathbf G$ 的秩、二范数条件数、第三条相对 TDOA 及上下镜像时差间隔；（3）保持前两条水平 TDOA 准确，仅给第三条 TDOA 加上 $+1\ \mathrm{\mu s}$ 误差，按式(3-5)求**无约束线性逆解**，检查法向分量 $u_z$ 变化并说明该向量为何不能直接充当物理方向。

**参考答案**：

1. **共面镜像退化（$h=0$）与非共面四档高度对比**：前三只麦共处 $z=0$ 水平面，两条水平基线在 $\vec u_\pm$ 上的内积投影恒为 $0.012\ \mathrm{m}$ 与 $0.016\ \mathrm{m}$，相对 TDOA 恒同为 $[-34.99,-46.65]\ \mathrm{\mu s}$，此时 $\operatorname{rank}(\mathbf G)=2$，无法区分上下半球。加入高度为 $h>0$ 的第四只麦后，基线排成对角阵 $\mathbf G=\operatorname{diag}(0.04,0.04,h)$，秩升至 $3$；在 $h\le0.04\ \mathrm{m}$ 下条件数为 $\kappa_2(\mathbf G)=0.04/h$，第三条真 TDOA 为 $\tau_z=-h\sqrt{0.75}/343$，上下镜像时差间隔为 $2h\sqrt{0.75}/343$：

    | 第四麦高度 $h$（mm） | 秩 $\operatorname{rank}(\mathbf G)$ | 条件数 $\kappa_2(\mathbf G)$ | 第三条真 TDOA（μs） | 上下镜像 TDOA 间隔（μs） |
    |---:|---:|---:|---:|---:|
    | $0$（纯平面） | $2$ | $\infty$（奇异） | 无第三基线 | $0$ |
    | $40$ | $3$ | $1$ | $-100.99$ | $201.99$ |
    | $4$ | $3$ | $10$ | $-10.10$ | $20.20$ |
    | $0.4$ | $3$ | $100$ | $-1.01$ | $2.02$ |

    高度每缩减 $10$ 倍，区分上下半球所需的物理时差裕量也缩减 $10$ 倍，直至 $h=0$ 归零（非共面消除的是宽带时延镜像，高频窄带仍需查式(3-6)确认无空间混叠）。

2. **无约束线性逆的法向误差放大计算**：记带误差观测 $\hat{\vec\tau}=\vec\tau+\Delta\vec\tau$，其中 $\Delta\vec\tau=(0,0,10^{-6})^\top\ \mathrm{s}$。代入正文 §3.2.1 式(3-5)的 $\Delta u_{z,\mathrm{lin}}=-c\,\Delta\tau_z/h$（$\Delta\tau_z>0$ 表示第四麦偏晚，法向正投影减小）以及 $c\Delta\tau_z=0.343\ \mathrm{mm}$，三档非零高度下的法向偏移对比如下：

    | 第四麦高度 $h$（mm） | $+1\ \mathrm{\mu s}$ 引起的 $\Delta u_{z,\mathrm{lin}}$ | 无约束法向解 $\hat u_{z,\mathrm{lin}}$ | 无约束向量模平方 $\lVert\hat{\vec u}_{\mathrm{lin}}\rVert_2^2$ |
    |---:|---:|---:|---:|
    | $40$ | $-0.0086$ | $0.8575$ | $0.9852$ |
    | $4$ | $-0.0858$ | $0.7803$ | $0.8588$ |
    | $0.4$ | $-0.8575$ | $0.0085$ | $0.2501$ |

    在 $h=0.4\ \mathrm{mm}$ 近共面条件下，仅 $1\ \mathrm{\mu s}$ 时差扰动就使法向分量偏移 $0.8575$。若把法向方向余弦扰动 $\delta u_z$ 换算为俯仰角扰动 $\delta\phi_{\mathrm{el}}$，对 $u_z=\sin\phi_{\mathrm{el}}$ 求一阶微分并移项，得到小扰动区（$|\Delta u_z|\ll\cos\phi_{\mathrm{el}}$）的局域雅可比关系：

    $$\begin{aligned}
    u_z&=\sin\phi_{\mathrm{el}}
    \implies\mathrm{d}u_z=\cos\phi_{\mathrm{el}}\,\mathrm{d}\phi_{\mathrm{el}},\\
    \delta\phi_{\mathrm{el}}
    &\approx\frac{\delta u_z}{\cos\phi_{\mathrm{el}}}
    =-\frac{c\,\Delta\tau_z}{h\cos\phi_{\mathrm{el}}}.
    \end{aligned}$$

    在俯仰角 $\phi_{\mathrm{el}}=\arcsin(\sqrt{0.75})=60^\circ$ 处，$1/\cos 60^\circ=2$ 会把俯仰角误差再放大一倍；逼近天顶／地底（$|\phi_{\mathrm{el}}|\to90^\circ$）时还会叠加第二重奇异性。

3. **为什么不能忽略单位球面约束 $\|\vec u\|_2=1$**：水平两条时差准确时 $\hat u_x=0.3,\hat u_y=0.4$，合法物理方向只允许 $\hat u_z=\pm\sqrt{1-0.3^2-0.4^2}\approx\pm0.8660$。而 $h=0.4\ \mathrm{mm}$ 时无约束解模平方仅 $0.2501\ll1$；若误差反号为 $-1\ \mathrm{\mu s}$，甚至算出 $\hat u_{z,\mathrm{lin}}\approx1.7235>1$，越出方向余弦合法区间。同时也不应把 $\hat{\vec u}_{\mathrm{lin}}$ 粗暴除以自身模长归一化（那会拉偏准确的水平分量），实际三维定位器应按噪声协方差联合施加球面约束求解，遇 $\hat u_x^2+\hat u_y^2>1$ 时显式报错。双对数敏感性曲线与镜像时差裕量对比参见正文 §3.2.1 图 46。

<a id="e03-15"></a>

#### E03-15：允许每频源幅不同，多频还能分开混叠方向吗？

沿用 [E03-08](#e03-08) 的六麦均匀圆环（半径 $r=0.0375\ \mathrm{m}$，参考麦位于 $(r,0,0)$），固定那对按 **$8\ \mathrm{kHz}$ 波长**构造的水平空间混叠方向（切换频率时保持两个几何方向不变）：

$$\vec u=(a,b,0)^\top,\qquad\vec v=(a,-b,0)^\top,$$

其中 $b=(343/8000)/(\sqrt{3}r)\approx0.6601$、$a=\sqrt{1-b^2}\approx0.7512$。设每频只有单一远场声源，但源复幅度随频率未知变化：先用正文 §3.2.2 式(3-8)逐频消去未知公共复幅度，比较 $4\ \mathrm{kHz}$ 与 $8\ \mathrm{kHz}$ 下的归一化残差；再结合六声道合成音频核验浮点与 PCM16 实读残差；最后给出一个倍频关系下依然共同混叠的线阵反例。

**参考答案**：

1. **对比 $8\ \mathrm{kHz}$ 与 $4\ \mathrm{kHz}$ 的逐通道相位差整周数**：按圆周顺序 $m=0,\dots,5$ 排列六麦，方向差 $\vec u-\vec v=(0,2b,0)^\top$ 仅含 $y$ 分量，逐通道相对相位整周数为 $\vec b_m^\top(\vec u-\vec v)/\lambda_f$：

    | 频率 | 逐通道相位差（周） | 相对导向逐元素比值 $a_m(f,\vec u)/a_m(f,\vec v)$ |
    |---|---|---|
    | $8\ \mathrm{kHz}$ | $[0,1,1,0,-1,-1]$ | $[1,1,1,1,1,1]$ |
    | $4\ \mathrm{kHz}$ | $[0,1/2,1/2,0,-1/2,-1/2]$ | $[1,-1,-1,1,-1,-1]$ |

    在 $8\ \mathrm{kHz}$ 下每路相位差皆为整数周，两方向导向矢量完全相等；换到波长翻倍的 $4\ \mathrm{kHz}$ 后，四路通道变成半周反相（$-1$），无法再用同一个跨通道公共复数把 $\vec a(f,\vec v)$ 变成 $\vec a(f,\vec u)$。

2. **代入式(3-8)手算归一化相干功率与残差**：本题 $\|\vec a_t\|_2^2=\|\vec a_c\|_2^2=6$。在 $4\ \mathrm{kHz}$ 检验错误候选 $\vec v$ 时，内积为 $\vec a_c^H\vec a_t=1-1-1+1-1-1=-2$，故最优公共系数 $\hat\beta=-2/6=-1/3$，相干模值 $\rho_f=|-1/3|=1/3$，相干功率 $\rho_f^2=1/9$，归一化残差 $\epsilon_f=1-1/9=8/9$。而在 $8\ \mathrm{kHz}$ 下内积为 $6$，得 $\hat\beta=1,\rho_f^2=1,\epsilon_f=0$：

    | 频率（kHz） | 候选方向 | 归一化相干功率 $\rho_f^2$ | 归一化残差 $\epsilon_f$ |
    |---:|---|---:|---:|
    | $4$ | 真实方向 $\vec u$ | $1$ | $0$ |
    | $4$ | 混叠候选 $\vec v$ | $1/9$ | $8/9$ |
    | $8$ | 真实方向 $\vec u$ | $1$ | $0$ |
    | $8$ | 混叠候选 $\vec v$ | $1$ | $0$ |

    六麦圆环几何对称性与双频归一化相干扫描曲线参见正文 §3.2.2 图 47。

3. **六声道合成音频复算与量化残差核对**：配套[音频生成入口](../codes/chapters/ch03/examples/generate_geometry_audio.py)与[连续双音源及相量测量核](../codes/chapters/ch03/core/geometry_audio.py)生成了三份 $32\ \mathrm{kHz}$、时长 $2\ \mathrm{s}$ 的 $4/8\ \mathrm{kHz}$ 双音合成 WAV（普通双声道声卡可能对六声道做下混）：

    - [圆心源参考：单声道](../codes/chapters/ch03/geometry_audio/geometry_reference.wav)
    - [方向 $\vec u$：六声道观测](../codes/chapters/ch03/geometry_audio/geometry_u.wav)
    - [方向 $\vec v$：六声道观测](../codes/chapters/ch03/geometry_audio/geometry_v.wav)

    截取避开首尾渐变与传播边界的稳定窗 $[0.15,1.85)\ \mathrm{s}$（$8\ \mathrm{kHz}$ 整周等价仅针对稳态纯音相位，首尾渐变包络仍含真实传播时移），逐频拟合六通道实测复相量后对假候选 $\vec v$ 计算式(3-8)残差，结果与解析值高度吻合（完整中间量见[独立音频清单](../codes/chapters/ch03/geometry_audio/MANIFEST.json)）：

    | 频率（kHz） | 理想解析残差 | 合成浮点残差 | PCM16 实读残差 |
    |---:|---:|---:|---:|
    | $4$ | $8/9\approx0.8889$ | $0.8889$ | $0.8889$ |
    | $8$ | $0$ | $\approx1.6\times10^{-24}$ | $\approx3.9\times10^{-9}$ |

    可见 $8\ \mathrm{kHz}$ PCM16 残差约 $3.9\times10^{-9}$，与正确候选 $\vec u$ 自身的 16 位量化底噪（约 $3.5$～$3.9\times10^{-9}$）同量级，单靠 $8\ \mathrm{kHz}$ 无法区分两方向，而 $4\ \mathrm{kHz}$ 立刻将残差拉开至 $8/9$。

4. **倍频线阵反例（两个频点依然共同混叠）**：另取间距 $d=0.1\ \mathrm{m}$ 的四麦 ULA（$x_m=0.1m\ \mathrm{m}$）与对称方向 $\sin\theta_\pm=\pm0.8575$（$\theta_\pm\approx\pm59.04^\circ$），相邻麦路程差为 $0.1\times1.715=0.1715\ \mathrm{m}$。在 $2\ \mathrm{kHz}$（$\lambda=0.1715\ \mathrm{m}$）与倍频 $4\ \mathrm{kHz}$（$\lambda=0.08575\ \mathrm{m}$）下，第 $m$ 麦相位差依次为整数 $m$ 周与 $2m$ 周，两频残差 $\epsilon_f$ 同时为零。唯有补入打破公倍关系的频点，例如在 $1\ \mathrm{kHz}$ 下相位差为 $m/2$ 周、导向比 $[1,-1,1,-1]$ 使 $\rho_f=0$ 与 $\epsilon_f=1$，才能真正消解空间混叠。

<a id="e03-16"></a>

#### E03-16：已知方向能把麦克风位置与固定时延分开吗？

两只理想全向麦克风中，参考麦 0 位于原点，待标定麦 1 位于未知三维基线 $\vec b=(b_x,b_y,b_z)^\top$（$\mathrm{m}$），且麦 1 的采集通道比麦 0 多出恒定的固定相对时延 $\delta_t$（$\delta_t>0$ 表示额外滞后，采样时钟无频率漂移），声速 $c=343\ \mathrm{m/s}$。

依次从已知的 $+x,-x,+y,+z$ 四个远场方向播放标定声源，测得有向到达时差 $\tau_q=t_{1,q}-t_{0,q}$ 如下表。表内数值由真值 $\vec b=(0.04,0.03,0.02)^\top\ \mathrm{m}$ 与 $\delta_t=20\ \mathrm{\mu s}$ 合成，反演时只用方向、时差和声速：

| 已知训练方向 | 观测 $\tau_q$（μs） |
|---|---:|
| $+x$ | $-96.62$ |
| $-x$ | $+136.62$ |
| $+y$ | $-67.46$ |
| $+z$ | $-38.31$ |

请完成以下分析与计算：（1）建立同时包含未知三维基线与固定时延的线性标定方程，反解四个未知参数，并用未参加拟合的留出方向 $(0.6,0.8,0)^\top$ 预测时差；（2）若把四个训练方向换成水平方位 $0^\circ,90^\circ,180^\circ,270^\circ$、共同俯仰角 $30^\circ$，检查方向矩阵与增广矩阵的秩，说明能否唯一分开高度与固定时延；（3）结合 $500\ \mathrm{Hz}$ 合成音频核验 PCM16 相位反演结果。

**参考答案**：

1. **增广线性标定模型与相反方向消元手算**：在第 $q$ 个已知单位方向 $\vec u_q$ 下，给式(3-1)叠加上恒定的硬件相对延迟 $\delta_t$，并折算成等效路程偏置 $\ell_t=c\delta_t$（$\mathrm{m}$）。为与麦克风观测谱 $\vec x$ 区分，把四个待估长度参数排成标定参数向量 $\vec p_{\mathrm{cal}}=(b_x,b_y,b_z,\ell_t)^\top\in\mathbb{R}^4$：

    $$\begin{aligned}
    \tau_q&=-\frac{\vec u_q^\top\vec b}{c}+\delta_t,\qquad
    \ell_t=c\delta_t,\\
    \vec p_{\mathrm{cal}}&=(b_x,b_y,b_z,\ell_t)^\top,\qquad
    \mathbf D=[-\mathbf U,\vec 1_Q],\\
    \mathbf D\vec p_{\mathrm{cal}}&=c\vec\tau.
    \end{aligned}\tag{3-18}$$

    式中 $\mathbf U\in\mathbb{R}^{Q\times3}$ 第 $q$ 行为 $\vec u_q^\top$，$\vec 1_Q$ 为全 $1$ 列向量；设计矩阵 $\mathbf D$ 完全无量纲，条件数不随时间单位而变。将相反方向行 $\tau_{+x}=-b_x/c+\delta_t$ 与 $\tau_{-x}=+b_x/c+\delta_t$ 相加消去位置、相减消去延迟（以未舍入双精度代入）：

    $$\begin{aligned}
    \delta_t&=\frac{\tau_{+x}+\tau_{-x}}{2}=20\ \mathrm{\mu s},\qquad
    \ell_t=c\delta_t=0.00686\ \mathrm{m},\\
    b_x&=\frac{c}{2}(\tau_{-x}-\tau_{+x})=0.04\ \mathrm{m},\\
    b_y&=c(\delta_t-\tau_{+y})=0.03\ \mathrm{m},\\
    b_z&=c(\delta_t-\tau_{+z})=0.02\ \mathrm{m}.
    \end{aligned}$$

    对应四行增广矩阵为

    $$\mathbf D=\begin{bmatrix}
    -1&0&0&1\\
    1&0&0&1\\
    0&-1&0&1\\
    0&0&-1&1
    \end{bmatrix},$$

    其秩为 $\operatorname{rank}(\mathbf D)=4$，二范数条件数约 $3.23$。预测留出方向 $(0.6,0.8,0)^\top$：路程投影为 $0.6\times0.04+0.8\times0.03=0.048\ \mathrm{m}$，代入 $-0.048/343+20\ \mathrm{\mu s}$ 算得预测时差约 $-119.94\ \mathrm{\mu s}$。

    反过来，若漏建 $\delta_t$ 项而强设 $\delta_t=0$ 做三参数拟合，正负成对的 $x$ 轴虽能抵消偏置保住 $0.04\ \mathrm{m}$，单侧的 $y,z$ 坐标却会把 $c\delta_t=6.86\ \mathrm{mm}$ 吸收进位置估计，错算成 $(0.04,0.0231,0.0131)\ \mathrm{m}$。

2. **共同俯仰角 $30^\circ$ 下的增广矩阵秩亏损**：四个方向共享俯仰角 $30^\circ$ 时，竖直分量恒为 $u_{q,z}=\sin 30^\circ=1/2$：

    $$\mathbf U=\begin{bmatrix}
    0&\sqrt{3}/2&1/2\\
    \sqrt{3}/2&0&1/2\\
    0&-\sqrt{3}/2&1/2\\
    -\sqrt{3}/2&0&1/2
    \end{bmatrix}.$$

    尽管方向矩阵满列秩 $\operatorname{rank}(\mathbf U)=3$，但增广矩阵 $\mathbf D=[-\mathbf U,\vec 1_4]$ 第 $3$ 列恒为第 $4$ 列的 $-1/2$ 倍，秩跌为 $\operatorname{rank}(\mathbf D)=3<4$。

    例如把高度 $b_z$ 抬高 $10\ \mathrm{mm}$ 并把 $\ell_t$ 增加 $5\ \mathrm{mm}$，即假基线 $(0.04,0.03,0.03)\ \mathrm{m}$ 配假延迟 $20+5000/343\approx34.58\ \mathrm{\mu s}$：所有 $30^\circ$ 仰角方向上的路程增量 $-(1/2)\times10+5=0\ \mathrm{mm}$ 恒为零，加密方位角也无法分开 $b_z$ 与 $\delta_t$。同理，若所有测量共享同一计时偏置，留出残差依然为零，区分采集链路延迟与参考偏置仍需依赖[第 10 章 §10.2](10_engineering-practice.md#sec-10-2) 的独立硬件时间基准。

3. **超定最小二乘求解、误差界与 $500\ \mathrm{Hz}$ 音频复算**：一般 $Q\ge4$ 个带噪方向下，采用等权最小二乘反求 $\hat{\vec p}_{\mathrm{cal}}$（实现见[有锚基线标定核](../codes/chapters/ch03/core/baseline_calibration.py)，遇秩亏损直接报错）：

    $$\begin{aligned}
    \hat{\vec p}_{\mathrm{cal}}
    &=\underset{\vec v\in\mathbb{R}^4}{\arg\min}
    \|\mathbf D\vec v-c\vec\tau\|_2^2,\\
    \hat{\vec b}&=\hat{\vec p}_{\mathrm{cal},1:3},\qquad
    \hat\delta_t=\frac{\hat p_{\mathrm{cal},4}}{c},\\
    \hat{\vec\tau}&=\mathbf D\hat{\vec p}_{\mathrm{cal}}/c,\qquad
    \vec r_\tau=\vec\tau-\hat{\vec\tau}.
    \end{aligned}\tag{3-19}$$

    在独立同方差时差噪声 $\sigma_\tau^2\mathbf I_Q$ 下，式(3-19)的误差协方差与最坏情形扰动界受控于最小奇异值 $\sigma_{\min}(\mathbf D)$：

    $$\begin{aligned}
    \operatorname{Cov}(\hat{\vec p}_{\mathrm{cal}})
    &=c^2\sigma_\tau^2\,(\mathbf D^\top\mathbf D)^{-1},\\
    \|\Delta\vec p_{\mathrm{cal}}\|_2
    &\le\frac{c}{\sigma_{\min}(\mathbf D)}\|\Delta\vec\tau\|_2.
    \end{aligned}$$

    配套[音频生成入口](../codes/chapters/ch03/examples/generate_baseline_audio.py)与[连续源相量测量核](../codes/chapters/ch03/core/baseline_audio.py)生成了六份 $16\ \mathrm{kHz}$、$2\ \mathrm{s}$ 的 $500\ \mathrm{Hz}$ 正弦合成 WAV：

    - [源参考：单声道](../codes/chapters/ch03/baseline_audio/baseline_source.wav)
    - [$+x$训练：双声道](../codes/chapters/ch03/baseline_audio/baseline_train_px.wav)
    - [$-x$训练：双声道](../codes/chapters/ch03/baseline_audio/baseline_train_nx.wav)
    - [$+y$训练：双声道](../codes/chapters/ch03/baseline_audio/baseline_train_py.wav)
    - [$+z$训练：双声道](../codes/chapters/ch03/baseline_audio/baseline_train_pz.wav)
    - [留出方向：双声道](../codes/chapters/ch03/baseline_audio/baseline_heldout.wav)

    为从主值相位 $-\operatorname{Arg}(z_1 z_0^*)\in(-\pi,\pi]$ 无缠绕地反算全向时差，标定单频 $f_{\mathrm{cal}}$ 须满足半周期无缠绕上界：

    $$\begin{aligned}
    |\tau_{\max}|&=\frac{\|\vec b\|_2}{c}+|\delta_t|
    <\frac{1}{2f_{\mathrm{cal}}}\\
    &\Longleftrightarrow\quad
    f_{\mathrm{cal}}<\frac{1}{2\bigl(\|\vec b\|_2/c+|\delta_t|\bigr)}.
    \end{aligned}$$

    代入本题 $\|\vec b\|_2=\sqrt{0.04^2+0.03^2+0.02^2}\approx5.385\ \mathrm{cm}$ 与 $|\delta_t|=20\ \mathrm{\mu s}$，算得 $|\tau_{\max}|\approx177.0\ \mathrm{\mu s}$、无缠绕上限 **$f_{\mathrm{cal}}<2824.8\ \mathrm{Hz}$**，因此选用 $f_{\mathrm{cal}}=500\ \mathrm{Hz}$（半周期 $1\ \mathrm{ms}$）留有充裕裕量。

    在稳定整数周期窗 $[0.15,1.85)\ \mathrm{s}$（$850$ 个完整周期）内拟合双通道复相量 $z_m$，由 $\tau=-\operatorname{Arg}(z_1 z_0^*)/(2\pi\times500)$ 提取时差并代入式(3-19)，反求误差均小于 $3\ \mathrm{\mu m}$ 与 $1\ \mathrm{ns}$（完整中间量见[独立音频清单](../codes/chapters/ch03/baseline_audio/MANIFEST.json)）：

    | 反求参数 | 理想真值 ／ 合成浮点反求 | PCM16 实读反求 |
    |---|---:|---:|
    | $b_x$（mm） | $40.000$ | $39.997$ |
    | $b_y$（mm） | $30.000$ | $30.001$ |
    | $b_z$（mm） | $20.000$ | $20.000$ |
    | $\delta_t$（μs） | $20.000$ | $20.000$ |

    在留出方向 $(0.6,0.8,0)^\top$ 上，PCM16 预测时差与实测时差均四舍五入为 $-119.94\ \mathrm{\mu s}$，与理论真值偏差均在 $2.1\ \mathrm{ns}$ 以内：预测误差 $1.92\ \mathrm{ns}$、实测误差 $2.06\ \mathrm{ns}$，两者互差仅 $0.14\ \mathrm{ns}$。

<a id="e03-17"></a>

#### E03-17：刚性外壳为什么会让自由场导向矢量算偏角度？

将两只理想全向麦克风对径平齐嵌入半径 $a=5\ \mathrm{cm}=0.05\ \mathrm{m}$（直径 $2a=10\ \mathrm{cm}$）的刚性球壳表面：麦 0 位于 $(-a,0,0)$，麦 1 位于 $(+a,0,0)$，声速 $c=343\ \mathrm{m/s}$。水平远场平面波从 $\theta\in\{20^\circ,30^\circ,45^\circ,60^\circ\}$ 入射。

请推导低频瑞利（Rayleigh）散射极限（$\kappa a\ll1$）与高频伍德沃思（Woodworth）爬行波绕射（$\kappa a\gg1$）下的跨麦时差 $\tau_{10}$，求误按自由场孔径 $2a$ 反推方位角时的偏差及越界临界角。配套[刚性球散射与声孔漏气核](../codes/chapters/ch03/core/baffle_and_vent.py)用截断球谐和核对低频极限，其中 `tau_10_sphere_s` 由逐频主值相位差除以 $-2\pi f$ 得到（跨频比较需先选定相位展开或时域到达定义）。

**参考答案**：

1. **低频 $1.5$ 倍孔径扩展与高频弧长绕射**：在前向核 $e^{-\mathrm{j}2\pi ft}$ 下，刚性球面 $r=a$ 要求径向导数 $\partial p_{\mathrm{tot}}/\partial r=0$。按[附录 C §18.6.2 式(18-20)](18_appendix-advanced-math.md#sec-18-6-2) 与[§5.8](05_beamforming.md#sec-5-8) 统一球谐阶次 $l$，剥离球谐常数 $4\pi\mathrm{j}^l$ 后的归一化刚性球径向权重记为 $\tilde b_l(\kappa a)=b_l^{\mathrm{rigid}}(\kappa a)/(4\pi\mathrm{j}^l)=-\mathrm{j}/[(\kappa a)^2 h_l^{(2)\prime}(\kappa a)]$。

    在低频极限 $x=\kappa a\ll1$ 下，由 $y_0(x)\sim-x^{-1}$、$y_1(x)=-\cos x/x^2-\sin x/x\sim-x^{-2}$ 求导得 $h_0^{(2)\prime}(x)\sim-\mathrm{j}x^{-2}$ 与 $h_1^{(2)\prime}(x)=j_1'(x)-\mathrm{j}y_1'(x)\sim-2\mathrm{j}x^{-3}$，代入 $\tilde b_l$ 算出前两阶渐近值：

    $$\begin{aligned}
    \tilde b_0(\kappa a)&\approx\frac{-\mathrm{j}}{(\kappa a)^2(-\mathrm{j}(\kappa a)^{-2})}=1,\\
    \tilde b_1(\kappa a)&\approx\frac{-\mathrm{j}}{(\kappa a)^2(-2\mathrm{j}(\kappa a)^{-3})}
    =\frac{\kappa a}{2}.
    \end{aligned}$$

    对照自由场开放球 $j_1(\kappa a)\approx\kappa a/3$，刚性球偶极项 $3\mathrm{j}\,\tilde b_1(\kappa a)\approx+\mathrm{j}\frac32\kappa a$（自由场为 $+\mathrm{j}\kappa a$）因绕流附加质量放大为自由场的 **$1.5$ 倍**（Kuhn 1977，*JASA*）；截断级数在 $\theta=30^\circ$、$20\ \mathrm{Hz}$ 算得 $1.500$，$200\ \mathrm{Hz}$ 为 $1.515$。

    高频 $\kappa a\gg1$ 时，考虑水平圆截面：入射波前经过球心 $O$ 时也经过 $T=(-a\cos\theta,a\sin\theta)$，因为半径 $\overrightarrow{OT}$ 与 $\vec u=(\sin\theta,\cos\theta)$ 垂直。沿传播方向 $-\vec u$ 抵达 $T$ 的声线也垂直于这条半径，恰好在 $T$ 与球面相切。

    因切点 $T$ 与背声侧麦 0 $(-a,0)$ 之间的圆心角恰为 $\angle TOM_0=\theta$，绕射波沿圆弧 $T\to M_0$ 爬行弧长 $a\theta$ 而推迟 $a\theta/c$，迎声侧麦 1 $(+a,0)$ 则提前 $a\sin\theta/c$（对应 Woodworth 1938 与[第 1 章 §1.2](01_problem-definition.md#sec-1-2)），合并得总时差与自由场反推公式：

    $$\begin{aligned}
    \tau_{10,\mathrm{LF}}^{\mathrm{sphere}}(\theta)
    &\approx-\frac{3a\sin\theta}{c}\\
    &=1.5\,\tau_{10}^{\mathrm{free}}(\theta)
    \qquad(\kappa a\ll1),\\
    \tau_{10,\mathrm{HF}}^{\mathrm{Woodworth}}(\theta)
    &\approx-\frac{a(\theta+\sin\theta)}{c}
    \qquad(\kappa a\gg1),\\
    \hat\theta_{\mathrm{free}}(\tau_{10})
    &=\arcsin\!\left(-\frac{c\,\tau_{10}}{2a}\right).
    \end{aligned}\tag{3-20}$$

    高频绕射式适用于 $\theta\in[-\pi/2,\pi/2]$（弧度制），相对自由场的扩张倍数为 $\frac12(1+\theta/\sin\theta)$：从正横 $0^\circ$ 的 $1.000\times$ 平滑增至端射 $90^\circ$ 的 $(1+\pi/2)/2\approx\mathbf{1.285\times}$。

2. **自由场导向反推的系统性偏大与反正弦越界**：若算法无视刚性外壳，仍拿物理直径 $2a=0.10\ \mathrm{m}$ 的自由场公式反推角度，四个真实方位角下的结果如下：

    | 真实角 $\theta$ | 自由场 $\tau_{10}^{\mathrm{free}}$（μs） | 低频模型 $\tau_{10,\mathrm{LF}}$（μs） | 低频自由场反推 $\hat\theta_{\mathrm{LF}}$ | 高频模型 $\tau_{10,\mathrm{HF}}$（μs） | 高频自由场反推 $\hat\theta_{\mathrm{HF}}$ |
    |---:|---:|---:|---|---:|---|
    | $20^\circ$ | $-99.71$ | $-149.57$ | $30.87^\circ$（偏大 $+10.87^\circ$） | $-100.74$ | $20.21^\circ$（偏大 $+0.21^\circ$） |
    | $30^\circ$ | $-145.77$ | $-218.66$ | $48.59^\circ$（偏大 $+18.59^\circ$） | $-149.21$ | $30.78^\circ$（偏大 $+0.78^\circ$） |
    | $45^\circ$ | $-206.15$ | $-309.23$ | 越界（自变量 $1.061>1$） | $-217.57$ | $48.27^\circ$（偏大 $+3.27^\circ$） |
    | $60^\circ$ | $-252.49$ | $-378.73$ | 越界（自变量 $1.299>1$） | $-278.90$ | $73.06^\circ$（偏大 $+13.06^\circ$） |

3. **临界越界角与宽带谱峰分裂**：低频瑞利极限下，只要 $|\theta|>\arcsin(2/3)\approx\mathbf{41.81}^\circ$，时差即超出自由场上限 $2a/c$；高频伍德沃思绕射下，解 $\theta+\sin\theta=2$ 得越界临界角 $|\theta|>\mathbf{63.37}^\circ$。对 $\theta=30^\circ$ 处的同一说话人，自由场定位器在低频反推约 $48.6^\circ$、在高频反推约 $30.8^\circ$，引起跨频相位斜率弯曲与宽带谱峰弥散——因此圆柱／球形音箱必须采用散射流形或实测流形表，不能用单一固定虚拟孔径代替。

<a id="e03-18"></a>

#### E03-18：1 kHz 灵敏度配对合格，为什么 100 Hz 相位会差出 24.6°？

两颗间距 $d=2\ \mathrm{cm}=0.02\ \mathrm{m}$ 的微型 MEMS 麦克风组成一阶心形差分阵列（声速 $c=343\ \mathrm{m/s}$）。密封完好的前麦 0 声孔—背腔一阶高通截止频率为 $f_{c0}=25\ \mathrm{Hz}$；后麦 1 因泡棉密封垫圈存在微米级装配缝隙，等效声学漏气高通极点上移至 $f_{c1}=80\ \mathrm{Hz}$。

在本书前向核 $e^{-\mathrm{j}2\pi ft}$ 下，请依次分析：（1）写出因果一阶高通复频率响应，检验 $1\ \mathrm{kHz}$ 出厂灵敏度抽检能否发现异常；（2）计算 $100\ \mathrm{Hz}$ 处的通道相位失配，并与两麦最大物理传播相位对比；（3）核算该微漏气对 $100\ \mathrm{Hz}$ 一阶心形波束前后比（FBR）的破坏。

**参考答案**：

1. **因果一阶高通模型与 $1\ \mathrm{kHz}$ 抽检盲区**：将进声孔垫圈漏气与振膜泄压孔合并为一阶集总声学 RC 高通网络（稳定左半平面极点对应 $\mathrm{j}f/f_c$），其复响应、幅频与正频率相频为：

    $$\begin{aligned}
    H_{\mathrm{LF}}(f;f_c)
    &=\frac{\mathrm{j}(f/f_c)}{1+\mathrm{j}(f/f_c)},\\
    \bigl|H_{\mathrm{LF}}(f;f_c)\bigr|
    &=\frac{1}{\sqrt{1+(f_c/f)^2}},\\
    \arg H_{\mathrm{LF}}(f;f_c)
    &=\arctan\!\left(\frac{f_c}{f}\right),\\
    \Delta\phi_{\mathrm{vent}}(f)
    &=\arctan\!\left(\frac{f_{c1}}{f}\right)
    -\arctan\!\left(\frac{f_{c0}}{f}\right).
    \end{aligned}\tag{3-21}$$

    在产线常规抽检频率 $f=1000\ \mathrm{Hz}$ 处，前麦 $|H_0(1000)|\approx0.9997$、后麦 $|H_1(1000)|\approx0.9968$，相对电平差仅 **$-0.025\ \mathrm{dB}$**，远小于常规 $\pm1\ \mathrm{dB}$（甚至严苛 $\pm0.2\ \mathrm{dB}$）公差，单看 $1\ \mathrm{kHz}$ 幅度表根本不会报警，而此时相位差已悄然出现 $4.57^\circ-1.43^\circ=3.14^\circ$。

2. **$100\ \mathrm{Hz}$ 相位误差高达物理传播相位的 $11.7$ 倍**：到了语音基频 $f=100\ \mathrm{Hz}$，前麦 0 幅度 $4/\sqrt{17}\approx0.9701$、相位 $\arctan(1/4)\approx14.04^\circ$；漏气后麦 1 幅度跌至 $5/\sqrt{41}\approx0.7809$（相对低 $-1.89\ \mathrm{dB}$），相位超前至 $\arctan(4/5)\approx38.66^\circ$。由反正切差角恒等式精确手算：

    $$\begin{aligned}
    \Delta\phi_{\mathrm{vent}}(100\ \mathrm{Hz})
    &=\arctan\!\left(\frac{4}{5}\right)
    -\arctan\!\left(\frac{1}{4}\right)\\
    &=\arctan\!\left(\frac{4/5-1/4}{1+(4/5)(1/4)}\right)\\
    &=\arctan\!\left(\frac{11}{24}\right)
    \approx\mathbf{24.62}^\circ.
    \end{aligned}$$

    而 $d=2\ \mathrm{cm}$ 基线在 $100\ \mathrm{Hz}$ 下的最大物理传播时差仅 $\tau_{\max}=0.02/343\approx58.31\ \mathrm{\mu s}$，折合最大间距相位角 $\phi_{\mathrm d}=720^\circ/343\approx\mathbf{2.10}^\circ$。寄生相移高达真实传播相位的 $24.62^\circ/2.10^\circ\approx\mathbf{11.73\times}$（等效约 $684\ \mathrm{\mu s}$ 虚假超前时移），彻底淹没了低频方向相位。

3. **心形差分波束在 $100\ \mathrm{Hz}$ 发生前后翻转**：记单程间距相位角 $\phi_{\mathrm d}=4\pi/343\ \mathrm{rad}$，按算例 3-1 构造 $d=2\ \mathrm{cm}$ 一阶心形差分器 $Y=X_0-e^{-\mathrm{j}\phi_{\mathrm d}}X_1$（零起点下标 $X_0,X_1$）。理想平坦频响（$H_0=H_1=1$）前方增益为 $2\sin\phi_{\mathrm d}\approx0.0733$，理想配对密封 $25\ \mathrm{Hz}$ MEMS（$H_0=H_1=H_{\mathrm{LF}}(100;25)$）前方增益为 $\mathbf{0.0711}$，两者正后方响应均为零（前后比 $+\infty\ \mathrm{dB}$）。

    一旦后麦出现上述垫圈微漏气，前方增益 $|H_0-H_1 e^{-\mathrm{j}2\phi_{\mathrm d}}|$ 变为 **$0.3621$**，而正后方泄漏 $|H_0-H_1|$ 升至 **$0.4167$**——**后方灵敏度反超前方**，前后比 $20\log_{10}(0.3621/0.4167)$ 跌成负值 **$-1.22\ \mathrm{dB}$**。因此搭载差分或超指向算法的穿戴与会议设备在产线终检时，除 $1\ \mathrm{kHz}$ 灵敏度外，还应增设 $100$～$125\ \mathrm{Hz}$ 低频相对幅相一致性门限以筛除密封不良品（更多跨章音频与复现细节见[实验总览](../codes/chapters/ch00/research/05_exercises_and_audio.md)及[双麦差分增益失配与校正](../codes/chapters/ch00/research/05_exercises_and_audio.md#61-极性接反与一阶差分增益失配主清单-8-wav关联-e03-12e10-09)）。

---

> 📄 本篇信息：配图 9 张 ｜ [回首页](00_overview.md)
