🌐 [简体中文](../chapters/18_appendix-advanced-math.md) ｜ **English**

> Appendix C · Previous: [Appendix B Learning Roadmap & Troubleshooting](17_appendix-guide.md) | Core Prerequisite: [Chapter 0 Core Mathematical Foundations](00_math-foundations.md) | [Overview](00_overview.md)

---

## Appendix C: Advanced Mathematical Toolbox (Gate 3 On-Demand Reference)

This appendix collects the monograph's **Gate 3** advanced mathematical and signal-analysis tools supporting Chapters 12–15 and optional advanced subsections across the main track. First-time readers can safely skip this appendix—complete [Chapter 0](00_math-foundations.md) (Gate 1A → Gate 1B → Gate 2) and read Chapters 1–11 first, then jump straight to the matching section below whenever spherical arrays, sparse coarrays, convex/MM optimization, EM/particle filtering, or rigid-body attitude tracking arises.

| Appendix Section | Advanced Mathematical Tools Covered | Primary Supported Chapters | Companion Runnable Exercises |
|---|---|---|---|
| [§18.1](#sec-18-1) | Four-frame 3D coordinate bridge, $\mathrm{SO}(3)$ rotation group, gimbal lock, and quaternion SLERP | [Chapter 5 §5.8](05_beamforming.md#sec-5-8), [Chapter 9 §9.4](09_source-tracking.md#sec-9-4), [Chapter 14 §14.2–§14.3](14_spatial-wearable-arrays.md#sec-14-2) | [E00-01](00_math-foundations.md#e00-01), [E00-02](00_math-foundations.md#e00-02) |
| [§18.2](#sec-18-2) | Unilateral $z$-transform poles/zeros, multichannel Bézout coprime inverse, fractional-delay roll-off, and polyphase/Noble identities | [Chapter 4 §4.6](04_doa-estimation.md#sec-4-6), [Chapter 6 §6.6.1](06_aec.md#sec-6-6-1), [Chapter 7 §7.6](07_wpe-dereverberation.md#sec-7-6), [Chapter 10 §10.2](10_engineering-practice.md#sec-10-2) | — |
| [§18.3](#sec-18-3) | Eckart–Young low-rank truncation, TLS & perturbation bounds, block LDU/Schur complement, Kronecker & Khatri–Rao products | [Chapter 3 §3.3](03_array-geometry.md#sec-3-3), [Chapter 4 §4.6](04_doa-estimation.md#sec-4-6), [Chapter 7 §7.3](07_wpe-dereverberation.md#sec-7-3), [Chapter 12 §12.7](12_acoustic-imaging.md#sec-12-7) | [E00-08](00_math-foundations.md#e00-08), [E00-10](00_math-foundations.md#e00-10) |
| [§18.4](#sec-18-4) | Matrix Wirtinger & log-det, Jensen & NNLS KKT, SOCP/MagLS/SDP, and MM/IRLS surrogates | [Chapter 4 §4.7](04_doa-estimation.md#sec-4-7), [Chapter 5 §5.4](05_beamforming.md#sec-5-4), [Chapter 7 §7.2](07_wpe-dereverberation.md#sec-7-2), [Chapter 8 §8.3](08_speech-separation.md#sec-8-3), [Chapter 12 §12.5](12_acoustic-imaging.md#sec-12-5), [Chapter 14 §14.6](14_spatial-wearable-arrays.md#sec-14-6) | [E00-12](00_math-foundations.md#e00-12) |
| [§18.5](#sec-18-5) | EM & ELBO, KL/IS divergences & IS-NMF, heavy-tailed priors, EKF/UKF/PF & PHD, Hungarian assignment, statistical gating, and graph convergence tools | [Chapter 8 §8.3–§8.6](08_speech-separation.md#sec-8-3), [Chapter 9 §9.2–§9.3](09_source-tracking.md#sec-9-2), [Chapter 11 §11.5](11_selection-guide.md#sec-11-5), [Chapter 13 §13.10–§13.11](13_distributed-enhancement.md#sec-13-10), [Chapter 15 §15.4](15_target-extraction-diarization.md#sec-15-4) | [E00-15](00_math-foundations.md#e00-15) |
| [§18.6](#sec-18-6) | Cylindrical Bessel & Jacobi–Anger, Helmholtz/rigid-sphere Wronskian null elimination, Legendre & spherical harmonics | [Chapter 3 §3.1](03_array-geometry.md#sec-3-1), [Chapter 5 §5.8](05_beamforming.md#sec-5-8), [Chapter 12 §12.11](12_acoustic-imaging.md#sec-12-11), [Chapter 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2) | [E00-16](00_math-foundations.md#e00-16) |

> **Scope and Reproducibility Note**: This appendix includes 7 advanced mechanism figures (Figures 119, 117, 179, 121, 122, 180, and 89) and shares the same pure-NumPy numerical core and runnable CLI verification entries with [Chapter 0](00_math-foundations.md) (see [Chapter 0 §0.6.3](00_math-foundations.md#sec-0-6-3)). Foundational references for all sections are listed in [Chapter 0 §0.6.2](00_math-foundations.md#sec-0-6-2).

---

<a name="sec-18-1"></a>

### 18.1 Multi-Frame 3D Coordinates, SO(3) Rigid Rotations, and Unit Quaternions

<a name="sec-18-1-1"></a>

#### 18.1.1 Four-Frame Spatial Coordinate Bridge

When cross-reading spherical-harmonic beamforming papers ([Chapter 5 §5.8](05_beamforming.md#sec-5-8)) and spatial-audio libraries ([Chapter 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2)), different standards assign different axes to "front" and opposite sign conventions to azimuth. The table below aligns all four 3D frames used across this book so directional left–right flips never happen silently:

| Coordinate System | Chapters & Standards | Cartesian Basis Definition | Azimuth Origin & Positive Sense | Elevation / Polar Angle Definition |
|---|---|---|---|---|
| Right-handed Cartesian $(x,y,z)$ | Shared Euclidean inner-product basis book-wide | Sensor positions $\vec r_m$, source $\vec p = r\vec u$ | — | — |
| Book planar-array frame $(\theta_{\mathrm{book}}, \phi_{\mathrm{el}}, r)$ | Default in Chapters 2–13 | Linear array along $x$-axis, $+y$ broadside front, $+z$ up | $\theta_{\mathrm{book}}$ **clockwise** from $+y$ toward $+x$ | $\phi_{\mathrm{el}} \in [-90^\circ, +90^\circ]$ upward from horizontal plane |
| Shared-basis spherical-harmonic frame $(\alpha, \vartheta, r)$ | Chapter 5 §5.8 and §18.6 | Same $(x,y,z)$ axes as above | $\alpha \in (-\pi, \pi]$ **counterclockwise** from $+x$ toward $+y$ | Colatitude $\vartheta \in [0, \pi]$ downward from $+z$ zenith |
| Listener-local AmbiX / AES69 (`SOFA`) frame | [Chapter 3 §3.1.1](03_array-geometry.md#sec-3-1-1) and [Chapter 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2) | Listener front $+x_{\mathrm{AmbiX}}$, left $+y_{\mathrm{AmbiX}}$, up $+z_{\mathrm{AmbiX}}$ | Horizontal azimuth **counterclockwise** from $+x_{\mathrm{AmbiX}}$ toward $+y_{\mathrm{AmbiX}}$ | Elevation positive upward from horizontal plane |

The AES69 (`SOFA`) standard names its fields `(azimuth, elevation, radius)` with default listener front `ListenerView = [1, 0, 0]` ($+x_{\mathrm{AmbiX}}$), head-up `ListenerUp = [0, 0, 1]` ($+z_{\mathrm{AmbiX}}$), and left $+y_{\mathrm{AmbiX}}$. To avoid colliding with our elevation symbol $\phi_{\mathrm{el}}$, we denote SOFA angles by $(\phi_{\mathrm{SOFA}}, \delta_{\mathrm{SOFA}})$ and tag this listener-local frame with subscript $\mathrm{AmbiX}$ (distinguishing it from Chapter 9's array-local frame $\vec u_{\mathrm{A}}$).

Let us align the axes step by step. When listener front $+x_{\mathrm{AmbiX}}$ aligns physically with broadside front $+y$ and $+z_{\mathrm{AmbiX}}$ aligns with $+z$, listener left points along our $-x$-axis, yielding the Cartesian axis bridge $(x_{\mathrm{AmbiX}}, y_{\mathrm{AmbiX}}, z_{\mathrm{AmbiX}}) = (y, -x, z)$. Switching from clockwise $\theta_{\mathrm{book}}$ to counterclockwise measurement flips the sign to $\phi_{\mathrm{SOFA}} = -\theta_{\mathrm{book}}$, while measuring counterclockwise from $+x$ toward $+y$ is complementary to $\theta_{\mathrm{book}}$, giving $\alpha = 90^\circ - \theta_{\mathrm{book}}$ and colatitude $\vartheta = 90^\circ - \phi_{\mathrm{el}}$. All four frames close cleanly as:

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

Here both azimuths $\alpha$ and $\phi_{\mathrm{SOFA}}$ wrap modulo $360^\circ$ into $(-180^\circ, 180^\circ]$. Correspondingly, Cartesian inversion yields $\alpha = \operatorname{atan2}(y, x)$ and $\phi_{\mathrm{SOFA}} = \operatorname{atan2}(y_{\mathrm{AmbiX}}, x_{\mathrm{AmbiX}}) = \operatorname{atan2}(-x, y)$.

**Hand-Check (Four-Frame Coordinate Bridge Verification).** Continuing from `Worked Anchor 0-1` in [Chapter 0 §0.2.1](00_math-foundations.md#sec-0-2-1), take the point $\theta_{\mathrm{book}} = 60^\circ$, $\phi_{\mathrm{el}} = 30^\circ$, and $r = 2.0\ \mathrm{m}$, whose book Cartesian position is $\vec p = [1.500000, 0.866025, 1.000000]^\top\ \mathrm{m}$.

Converting via Eq. (18-1) yields spherical-harmonic angles $\alpha = 30^\circ, \vartheta = 60^\circ$ and SOFA angles $\phi_{\mathrm{SOFA}} = -60^\circ, \delta_{\mathrm{SOFA}} = +30^\circ$:

$$\begin{aligned}
\vec p_{\mathrm{AmbiX}} &= \begin{bmatrix}y\\ -x\\ z\end{bmatrix}\\
&= \begin{bmatrix}0.866025\\ -1.500000\\ 1.000000\end{bmatrix}\ \mathrm{m},\\
\vec p_{\mathrm{SOFA}} &= 2\bigl[\cos 30^\circ\cos(-60^\circ),\\
&\qquad \cos 30^\circ\sin(-60^\circ),\ \sin 30^\circ\bigr]^\top\\
&= \left[\frac{\sqrt{3}}{2},\ -\frac{3}{2},\ 1\right]^\top = \vec p_{\mathrm{AmbiX}},
\end{aligned}$$

confirming exact agreement between both formulas (see [E00-01](00_math-foundations.md#e00-01) for an independent numerical verification).

<a name="sec-18-1-2"></a>

#### 18.1.2 SO(3) Rotation Matrices and Gimbal Lock

Returning to the rigid-body attitude preview in [Chapter 0 §0.1.1](00_math-foundations.md#sec-0-1-1) Figure 88(b): with matrix multiplication, transposition, orthogonality, determinants, and Frobenius norms established in [Chapter 0 §0.2.5](00_math-foundations.md#sec-0-2-5), we can describe 3D rigid-body rotations cleanly using $3\times 3$ real matrices. In $\mathbf R\vec v = v_1\vec r_1 + v_2\vec r_2 + v_3\vec r_3$, **column $j$ of $\mathbf R$ is simply the rotated image of the $j$-th coordinate basis vector $\vec e_j$**.

A rigid rotation preserves every length and angle without mirror reflection, so it obeys both orthogonality $\mathbf R^\top\mathbf R = \mathbf I_3$ (orthonormal columns) and right-handed orientation $\det\mathbf R = +1$. All such $3\times 3$ real matrices form the **3D special orthogonal group $\mathrm{SO}(3)$**.

Using the column-image rule and the right-hand rule around each positive axis—while tracing why $\mathbf R_y(\beta)$ flips the signs of its $\sin\beta$ entries relative to $\mathbf R_z$ and $\mathbf R_x$:

- **Rotation by $\alpha$ about $+z$ (yaw)**: Pointing the right thumb along $+z$ curls fingers from $+x$ toward $+y$, giving $\vec e_x \mapsto [\cos\alpha, \sin\alpha, 0]^\top$, $\vec e_y \mapsto [-\sin\alpha, \cos\alpha, 0]^\top$, and $\vec e_z \mapsto \vec e_z$.
- **Rotation by $\beta$ about $+y$ (pitch)**: Pointing the right thumb along $+y$ curls fingers **from $+z$ toward $+x$** (since $\vec e_z \times \vec e_x = +\vec e_y$). Hence $\vec e_z \mapsto [\sin\beta, 0, \cos\beta]^\top$ ($+\sin\beta$ in row 1, col 3), while $\vec e_x$ tips toward $-z$ to give $\vec e_x \mapsto [\cos\beta, 0, -\sin\beta]^\top$ ($-\sin\beta$ in row 3, col 1)—the exact geometric origin of the flipped sine signs in $\mathbf R_y(\beta)$.
- **Rotation by $\gamma$ about $+x$ (roll)**: Pointing the right thumb along $+x$ curls fingers from $+y$ toward $+z$, giving $\vec e_y \mapsto [0, \cos\gamma, \sin\gamma]^\top$ and $\vec e_z \mapsto [0, -\sin\gamma, \cos\gamma]^\top$.

Placing each rotated basis triplet into columns gives the three elementary rotation matrices:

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

Direct expansion verifies $\det\mathbf R_z(\alpha) = \cos^2\alpha + \sin^2\alpha = 1$ (likewise for $\mathbf R_y$ and $\mathbf R_x$). Orthogonality $\mathbf R^\top\mathbf R = \mathbf I_3$ gives two vital properties: lengths and angles are preserved ($\|\mathbf R\vec v\|_2^2 = \vec v^\top\mathbf R^\top\mathbf R\vec v = \|\vec v\|_2^2$), and inversion requires only a transpose ($\mathbf R^{-1} = \mathbf R^\top$).

Watch two frequent engineering pitfalls:

- **Finite 3D rotations do not commute**: Acting on $\vec e_y = [0, 1, 0]^\top$, rotating $90^\circ$ about $x$ then $90^\circ$ about $z$ gives $\mathbf R_z(90^\circ)\mathbf R_x(90^\circ)\vec e_y = \mathbf R_z(90^\circ)[0, 0, 1]^\top = [0, 0, 1]^\top$, whereas reversing order gives $\mathbf R_x(90^\circ)\mathbf R_z(90^\circ)\vec e_y = \mathbf R_x(90^\circ)[-1, 0, 0]^\top = [-1, 0, 0]^\top$. Exercise [E00-02](00_math-foundations.md#e00-02) evaluates the commutator Frobenius norm of $\mathbf R_z\mathbf R_y$ vs. $\mathbf R_y\mathbf R_z$.
- **Active rotation and passive coordinate transformation are transpose inverses**: If a listener's head rotates by $\mathbf R_{\mathrm{head}}$ relative to the world frame, a stationary world source at $\vec v_{\mathrm{world}}$ sits at $\mathbf R_{\mathrm{head}}^\top\vec v_{\mathrm{world}}$ in head coordinates; dropping the transpose deflects the sound image doubly in the wrong direction.

**Gimbal-Lock Proof**

Why does chaining three Euler angles $\mathbf R_z(\alpha)\mathbf R_y(\beta)\mathbf R_x(\gamma)$ suffer **gimbal lock** near pitch $\beta = \pm 90^\circ$? Plugging $\beta = 90^\circ$ ($\cos 90^\circ = 0, \sin 90^\circ = 1$) straight into Eq. (18-2) and multiplying out proves it:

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

Independent yaw $\alpha$ and roll $\gamma$ collapse into a single difference angle $(\alpha - \gamma)$ because two rotation axes align, losing one rotational degree of freedom. Moreover, naive linear blending $(1-t)\mathbf R_0 + t\mathbf R_1$ breaks orthogonality and leaves $\mathrm{SO}(3)$.

<a name="sec-18-1-3"></a>

#### 18.1.3 Unit Quaternions, Rodrigues Formula, and SLERP Interpolation

In [Chapter 0 §0.2.2](00_math-foundations.md#sec-0-2-2) we saw that multiplying by a unit complex number $e^{\mathrm{j}\phi} = \cos\phi + \mathrm{j}\sin\phi$ rotates a 2D vector without singularities. Hamilton generalized the imaginary unit to three anti-commuting imaginary units $\mathrm{i}, \mathrm{j}, \mathrm{k}$ obeying $\mathrm{i}^2 = \mathrm{j}^2 = \mathrm{k}^2 = \mathrm{i}\mathrm{j}\mathrm{k} = -1$, letting four real numbers encode a right-handed rotation by angle $\phi$ around unit axis $\vec k \in \mathbb{R}^3$ ($\|\vec k\|_2 = 1$) as a **unit quaternion**:

$$\begin{aligned}
\mathbf q &= \begin{bmatrix}q_w\\ \vec q_v\end{bmatrix}
= \begin{bmatrix}\cos(\phi/2)\\ \sin(\phi/2)\,\vec k\end{bmatrix}\in\mathbb{R}^4,\\
\|\mathbf q\|_2^2 &= q_w^2 + \|\vec q_v\|_2^2 = 1.
\end{aligned}$$

Let $[\vec v]_\times$ be the skew-symmetric cross-product matrix of $\vec v = [v_x, v_y, v_z]^\top$ (so $[\vec v]_\times\vec u = \vec v\times\vec u$). To avoid colliding with the Kronecker product $\otimes$ in §18.3.3, we denote the **Hamilton quaternion product** by **$\circ_{\mathrm H}$**:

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

Readers often wonder why the Hamilton product mixes a negative dot product with a positive cross product. Expanding $\mathbf q_2 = q_{w,2} + x_2\mathrm i + y_2\mathrm j + z_2\mathrm k$ times $\mathbf q_1 = q_{w,1} + x_1\mathrm i + y_1\mathrm j + z_1\mathrm k$ directly by distributivity explains both terms: the real parts give $q_{w,2}q_{w,1}$, like imaginary pairs flip sign via $\mathrm i^2 = \mathrm j^2 = \mathrm k^2 = -1$ to collect into the scalar $-(x_2x_1 + y_2y_1 + z_2z_1) = -\vec q_{v,2}^\top\vec q_{v,1}$, scalar–imaginary products give $q_{w,2}\vec q_{v,1} + q_{w,1}\vec q_{v,2}$, and distinct imaginary pairs combine under the cyclic anti-commuting rules $\mathrm{ij}=\mathrm k=-\mathrm{ji}$, $\mathrm{jk}=\mathrm i=-\mathrm{kj}$, and $\mathrm{ki}=\mathrm j=-\mathrm{ik}$ into $(y_2z_1 - z_2y_1)\mathrm i + (z_2x_1 - x_2z_1)\mathrm j + (x_2y_1 - y_2x_1)\mathrm k = +\vec q_{v,2}\times\vec q_{v,1}$.

**Why the Half-Angle $\phi/2$ and Sandwich Product $\mathbf q \circ_{\mathrm H} \mathbf v \circ_{\mathrm H} \mathbf q^*$?**

Embed any 3D vector $\vec v$ as a pure imaginary quaternion $\mathbf v = [0, \vec v^\top]^\top$; a unit quaternion's inverse is its conjugate $\mathbf q^{-1} = \mathbf q^* = [q_w, -\vec q_v^\top]^\top$. A single-sided product $\mathbf q \circ_{\mathrm H} \mathbf v$ creates a nonzero scalar part $-\vec q_v^\top\vec v$ and leaves 3D space.

Using the two-sided **sandwich product** $\mathbf v' = \mathbf q \circ_{\mathrm H} \mathbf v \circ_{\mathrm H} \mathbf q^*$, expand the Hamilton product in two explicit steps. First evaluate the left product $\mathbf p = \mathbf q \circ_{\mathrm H} \mathbf v$:

$$\mathbf p = \mathbf q \circ_{\mathrm H} \mathbf v
= \begin{bmatrix}-\vec q_v^\top\vec v\\ q_w\vec v + \vec q_v\times\vec v\end{bmatrix}.$$

Next right-multiply by $\mathbf q^* = [q_w, -\vec q_v^\top]^\top$ to check scalar-part cancellation and vector-part collection separately:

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

The scalar part vanishes because $\vec q_v\times\vec v$ is orthogonal to $\vec q_v$. The vector part uses $-\vec v\times\vec q_v = +\vec q_v\times\vec v$ together with the **BAC-CAB vector triple-product identity** $\vec a\times(\vec b\times\vec c) = (\vec a^\top\vec c)\vec b - (\vec a^\top\vec b)\vec c$: setting $\vec a = \vec b = \vec q_v$ and $\vec c = \vec v$ yields $-(\vec q_v\times\vec v)\times\vec q_v = \vec q_v\times(\vec q_v\times\vec v) = (\vec q_v^\top\vec v)\vec q_v - \|\vec q_v\|_2^2\vec v$.

As a quick check, rotate $\vec v = [1, 2, 3]^\top$ by $+90^\circ$ around $+z$ using $\mathbf q = [\frac{\sqrt 2}{2}, 0, 0, \frac{\sqrt 2}{2}]^\top$: first $\mathbf p = [-\frac{3\sqrt 2}{2}, -\frac{\sqrt 2}{2}, \frac{3\sqrt 2}{2}, \frac{3\sqrt 2}{2}]^\top$, then right-multiplying by $\mathbf q^*$ gives $v'_w = 0$ and $\vec v' = [-2, 1, 3]^\top$, matching $\mathbf R_z(90^\circ)\vec v$.

Substituting $q_w = \cos(\phi/2)$ and $\vec q_v = \sin(\phi/2)\vec k$ and applying $\cos^2(\phi/2) - \sin^2(\phi/2) = \cos\phi$, $2\sin^2(\phi/2) = 1 - \cos\phi$, and $2\sin(\phi/2)\cos(\phi/2) = \sin\phi$ recovers the classic **Rodrigues rotation formula**:

$$\vec v' = (\cos\phi)\vec v + (1 - \cos\phi)(\vec k^\top\vec v)\vec k + (\sin\phi)(\vec k\times\vec v).$$

Multiplying on both sides adds the half-angle twice ($\phi/2 + \phi/2 = \phi$), and $(-\mathbf q) \circ_{\mathrm H} \mathbf v \circ_{\mathrm H} (-\mathbf q)^* = (-1)^2\mathbf q \circ_{\mathrm H} \mathbf v \circ_{\mathrm H} \mathbf q^*$ shows the **double cover**: antipodal quaternions $\mathbf q$ and $-\mathbf q$ represent angles $\phi$ and $\phi - 2\pi$ of the exact same 3D rotation.

**Two-Step Gram–Schmidt Derivation of Spherical Linear Interpolation (SLERP)**

In IMU attitude tracking ([Chapter 9 §9.2.3](09_source-tracking.md#sec-9-2-3), [§9.4](09_source-tracking.md#sec-9-4)) and head-tracked binaural rendering ([Chapter 14 §14.3](14_spatial-wearable-arrays.md#sec-14-3)), constant-speed great-circle interpolation between poses $\mathbf q_0$ and $\mathbf q_1$ ($t \in [0, 1]$) first checks dot-product sign: if $\mathbf q_0^\top\mathbf q_1 < 0$, flip $\mathbf q_1 \leftarrow -\mathbf q_1$ so $\cos\Omega = \mathbf q_0^\top\mathbf q_1 \ge 0$ ($\Omega \in (0, \pi/2]$) to follow the **shortest arc** instead of the $360^\circ - \phi$ long way round.

Inside the 2D plane spanned by $\mathbf q_0$ and $\mathbf q_1$, subtract $\mathbf q_1$'s projection onto $\mathbf q_0$ and normalize to form the perpendicular unit vector $\mathbf u_\perp = \frac{\mathbf q_1 - (\cos\Omega)\mathbf q_0}{\sin\Omega}$. Rotating steadily from $\mathbf q_0$ toward $\mathbf u_\perp$ by angle $t\Omega$ and applying the sine-difference identity from [Chapter 0 §0.1.1](00_math-foundations.md#sec-0-1-1) Eq. (0-1) $\sin\Omega\cos(t\Omega) - \cos\Omega\sin(t\Omega) = \sin\bigl((1-t)\Omega\bigr)$ yields:

$$\begin{aligned}
&\operatorname{SLERP}(\mathbf q_0, \mathbf q_1; t)\\
&\quad = \cos(t\Omega)\mathbf q_0 + \sin(t\Omega)\frac{\mathbf q_1 - (\cos\Omega)\mathbf q_0}{\sin\Omega}\\
&\quad = \frac{\sin\bigl((1-t)\Omega\bigr)}{\sin\Omega}\,\mathbf q_0
+ \frac{\sin(t\Omega)}{\sin\Omega}\,\mathbf q_1\\
&\qquad (\cos\Omega = \mathbf q_0^\top\mathbf q_1 \ge 0),
\end{aligned}$$

falling back to normalized linear interpolation as $\Omega \to 0$ to avoid $0/0$ underflow.

![Figure 119 SO(3) gimbal lock, unit-quaternion double cover, and SLERP great-circle interpolation](../figures_en/fig119_so3_quaternion_slerp_gimbal.png)

When reading Figure 119, compare Euler limitations on the left with quaternion geometry on the right:

- **Panel (a) $\mathrm{SO}(3)$ rigid-body rotation and $\beta = 90^\circ$ gimbal lock**: At $90^\circ$ pitch, the yaw and roll axes align collinearly so the matrix collapses onto the single difference angle $(\alpha - \gamma)$, losing one degree of freedom.
- **Panel (b) Unit-quaternion double cover and SLERP paths**: Antipodal points $\mathbf q$ and $-\mathbf q$ represent the same rotation; SLERP moves at constant speed along the shortest great-circle arc, whereas chord interpolation dips inside the sphere and slows down, and omitting the sign flip detours around the long outer arc.

Hand-check a $+90^\circ$ rotation about $+z$ ($\vec k = [0, 0, 1]^\top$, $\phi = 90^\circ$): the unit quaternion $\mathbf q_1 = [\frac{\sqrt 2}{2}, 0, 0, \frac{\sqrt 2}{2}]^\top$ yields $q_w^2 - \|\vec q_v\|_2^2 = 0$, $2\vec q_v\vec q_v^\top = \operatorname{diag}(0, 0, 1)$, and:

$$2q_w[\vec q_v]_\times = \begin{bmatrix}0 & -1 & 0\\ 1 & 0 & 0\\ 0 & 0 & 0\end{bmatrix},$$

which sum exactly to $\mathbf R_z(90^\circ)$ in Eq. (18-2).

Interpolating from identity $\mathbf q_0 = [1, 0, 0, 0]^\top$ to $\mathbf q_1$ gives $\cos\Omega = \frac{\sqrt 2}{2}$ ($\Omega = 45^\circ$). At midpoint $t = 0.5$, weight $\frac{\sin 22.5^\circ}{\sin 45^\circ} \approx 0.5412$ produces $\operatorname{SLERP}(\mathbf q_0, \mathbf q_1; 0.5) = [\cos 22.5^\circ, 0, 0, \sin 22.5^\circ]^\top \approx [0.9239, 0, 0, 0.3827]^\top$, matching $\mathbf R_z(45^\circ)$. Passing $-\mathbf q_1$ without flipping sign yields $\Omega = 135^\circ$ and routes the midpoint the long way to $-135^\circ$.

In head-worn IMU attitude tracking ([Chapter 9 §9.4](09_source-tracking.md#sec-9-4) and [Chapter 14 §14.3](14_spatial-wearable-arrays.md#sec-14-3)), these tools work together in three direct steps: each gyroscope angular-velocity reading $\vec\omega$ over step $\Delta t$ forms an incremental rotation $\Delta\vec\theta = \vec\omega\Delta t$ and delta quaternion $\delta\mathbf q = [\cos(\|\Delta\vec\theta\|_2/2),\ \sin(\|\Delta\vec\theta\|_2/2)\,\Delta\vec\theta/\|\Delta\vec\theta\|_2]^\top$, which updates the pose via $\mathbf q_{t+1} = \mathbf q_t \circ_{\mathrm H} \delta\mathbf q$ followed by renormalization to arrest drift; because IMU timestamps rarely align with audio STFT frame centers, SLERP interpolates between adjacent IMU poses at each audio frame center; finally, the passive transpose $\mathbf R(\mathbf q)^\top$ rotates world-fixed source directions into the head-local frame to keep the rendered sound scene anchored in space.

For a full hand calculation verifying $\mathrm{SO}(3)$ non-commutativity and passive transpose inversion, see exercise [E00-02](00_math-foundations.md#e00-02).

---

<a name="sec-18-2"></a>

### 18.2 Z-Domain Stability, Bézout Coprime Inversion, and Polyphase Filterbanks

<a name="sec-18-2-1"></a>

#### 18.2.1 Unilateral Z-Transform, Unit-Circle Poles/Zeros, and Minimum-Phase Criterion

If you have never studied the $z$-transform before, start with one concrete idea: the symbol $z^{-1}$ simply means **delay a discrete signal by $1$ sample**. For any causal sequence $h[n]$ ($h[n] = 0$ for $n < 0$), its **unilateral $z$-transform** attaches each sample value to its matching delay power, $H(z) = \sum_{n=0}^{\infty} h[n]\,z^{-n}$.

Check what a $1$-sample delay does to a causal sequence $x[n]$ ($x[-1] = 0$). Shifting the index to $m = n - 1$ pulls out a clean factor of $z^{-1}$:

$$\sum_{n=0}^{\infty} x[n-1]\,z^{-n}
= \sum_{m=0}^{\infty} x[m]\,z^{-(m+1)}
= z^{-1}X(z).$$

Consequently, a $3$-tap difference equation $y[n] = h[0]x[n] + h[1]x[n-1] + h[2]x[n-2]$ turns into plain polynomial multiplication $Y(z) = \bigl(h[0] + h[1]z^{-1} + h[2]z^{-2}\bigr)X(z)$, and every causal linear convolution $y = x * h$ becomes $Y(z) = H(z)X(z)$.

Throughout this book we denote **discrete digital angular frequency** by $\Omega_{\mathrm{d}} = 2\pi f / f_s$ ($\mathrm{rad/sample}$), distinct from continuous $\omega = 2\pi f$ ($\mathrm{rad/s}$). Restricting $z$ to the **unit circle** $z = e^{\mathrm{j}\Omega_{\mathrm{d}}}$ ($\lvert z\rvert = 1$) recovers the discrete-time Fourier transform (DTFT) $H(e^{\mathrm{j}\Omega_{\mathrm{d}}})$.

On the unit circle, $\Omega_{\mathrm{d}} = 0$ ($z = +1$) is DC ($f = 0$), $\Omega_{\mathrm{d}} = \pi/2$ ($z = +\mathrm{j}$) is $f_s/4$, and $\Omega_{\mathrm{d}} = \pi$ ($z = -1$) is Nyquist ($f_s/2$). Both discrete phase delay $\tau_p(\Omega_{\mathrm{d}})$ and group delay $\tau_g(\Omega_{\mathrm{d}})$ summarized below in §18.2.2 Eq. (18-3) have units of **samples**; multiplying by $T_s = 1/f_s$ converts them to seconds.

**FIR, IIR, Unit-Circle Stability, and Non-Minimum-Phase Comparison**

An $L$-tap finite impulse response (**FIR**) filter is a polynomial $H(z) = \sum_{k=0}^{L-1} h[k]z^{-k}$ with only finite **zeros** (roots of $H(z) = 0$), so its output is always a finite weighted sum and is unconditionally BIBO stable. For an even-symmetric FIR ($h[L-1-k] = h[k]$), verify a $3$-tap filter $[a, b, a]$:

$$\begin{aligned}
H(e^{\mathrm{j}\Omega_{\mathrm{d}}}) &= a + b e^{-\mathrm{j}\Omega_{\mathrm{d}}} + a e^{-\mathrm{j}2\Omega_{\mathrm{d}}}\\
&= e^{-\mathrm{j}\Omega_{\mathrm{d}}}\bigl(b + 2a\cos\Omega_{\mathrm{d}}\bigr).
\end{aligned}$$

The bracket is purely real, leaving exact linear phase $-\Omega_{\mathrm{d}}$ (with $\pi$ jumps where the bracket changes sign) and constant group delay $\tau_g = 1 = (3-1)/2$ sample; the same factoring gives $\tau_g = (L-1)/2$ for any $L$-tap even-symmetric FIR.

An infinite impulse response (**IIR**) filter is a rational function $H(z) = B(z)/A(z)$ whose denominator roots $p_k$ are **poles**. Let $u[n]$ denote the **unit step sequence** ($1$ for $n \ge 0$, $0$ for $n < 0$). Expanding a causal single-pole filter $H(z) = \frac{1}{1 - p z^{-1}}$ as a geometric series gives $H(z) = \sum_{n=0}^{\infty} p^n z^{-n}$, so $h[n] = p^n u[n]$. Checking absolute summability for BIBO stability yields:

$$\sum_{n=0}^{\infty}\lvert h[n]\rvert = \sum_{n=0}^{\infty}\lvert p\rvert^n
= \frac{1}{1 - \lvert p\rvert} < \infty
\quad\Longleftrightarrow\quad \lvert p\rvert < 1.$$

Thus a causal IIR filter is stable if and only if **every pole lies strictly inside the unit circle ($\lvert p_k\rvert < 1$)**. Compare inverting two $2$-tap FIR channels via $1/H(z)$:

- **Minimum-phase channel $H_{\min}(z) = 1 - 0.5 z^{-1}$**: Its zero $z_0 = 0.5$ lies inside the unit circle, so the inverse $\frac{1}{1 - 0.5z^{-1}}$ has impulse response $0.5^n u[n] = [1, 0.5, 0.25, \ldots]$, decaying smoothly and stably.
- **Non-minimum-phase channel $H_{\mathrm{nmp}}(z) = 1 - 2 z^{-1}$**: Its zero $z_0 = 2$ lies outside the unit circle, so the causal inverse $\frac{1}{1 - 2z^{-1}}$ acquires an unstable outside pole with impulse response $2^n u[n] = [1, 2, 4, 8, \ldots]$, blowing up exponentially.

Because real room impulse responses almost always contain many zeros outside the unit circle, single-microphone causal inverse filtering cannot cleanly remove reverberation.

<a name="sec-18-2-2"></a>

#### 18.2.2 Multichannel Bézout Coprimeness Identity

Recall integer coprimeness: because $3$ and $5$ share no common factor, integers $2$ and $-1$ satisfy $2\times 3 + (-1)\times 5 = 1$, whereas $4$ and $6$ share factor $2$ and can never combine into $1$. Polynomial **Bézout's identity** gives the same result.

Let $q=z^{-1}$ denote a one-sample delay. Write each finite room response and each causal FIR inverse as a polynomial in $q$. When no complex root is shared by all $M$ room polynomials, including at $q=0$, the polynomials are collectively coprime. A finite set of inverse filters then makes the summed convolution an undelayed unit impulse. Equation (18-3) writes this relation in $z$ notation:

$$\begin{aligned}
H(z) &= \sum_{n=0}^{\infty} h[n]\,z^{-n},\\
\tau_p(\Omega_{\mathrm{d}}) &= -\frac{\phi(\Omega_{\mathrm{d}})}{\Omega_{\mathrm{d}}},\\
\tau_g(\Omega_{\mathrm{d}}) &= -\frac{\mathrm{d}\phi(\Omega_{\mathrm{d}})}{\mathrm{d}\Omega_{\mathrm{d}}},\\
\sum_{m=1}^{M} H_m(z)\,G_m(z) &= 1.
\end{aligned}\tag{18-3}$$

A root $q_0$ shared by all channels forces the summed polynomial to vanish at $q_0$, so the sum cannot equal $1$. For example, $H_1(z)=z^{-1}$ and $H_2(z)=z^{-2}$ share no root at finite $z$, yet both vanish at $q=0$. Any causal FIR combination retains at least one sample of delay. Changing the target to $q$ keeps that delay and can be achieved with $G_1=1$ and $G_2=0$.

In general, the convolution sum can equal $q^D$ exactly when the greatest common divisor of the channel polynomials divides $q^D$. If that divisor is $q^d$, the shortest achievable target delay is $D=d$. If all channels also share a nonzero root $q_0$, adding a pure delay cannot give an exact inverse because $q_0^D\ne 0$. See [Miyoshi and Kaneda's original MINT paper](https://www.kanedayyy.jp/asp/pub/sig_ac/MINT1988paper.pdf).

Compare three two-mic $2$-tap FIR pairs (none stably invertible alone) to see both the coprime rescue and the near-common-zero cliff:

- **Symmetric coprime**: $H_1(z) = 1 - 2z^{-1}$ (zero $+2$) and $H_2(z) = 1 + 2z^{-1}$ (zero $-2$) yield $G_1 = 0.5, G_2 = 0.5$, since $0.5(1-2z^{-1}) + 0.5(1+2z^{-1}) = 1$.
- **Asymmetric coprime**: $H_1(z) = 1 - 2z^{-1}$ and $H_2(z) = 1 - 3z^{-1}$ (zeros $+2, +3$). Matching constant and $z^{-1}$ terms in $g_1(1-2z^{-1}) + g_2(1-3z^{-1}) = 1$ gives $g_1 + g_2 = 1$ and $2g_1 + 3g_2 = 0$, so $G_1 = 3$ and $G_2 = -2$.
- **Noise amplification near a common zero**. Changing $H_2$ to $1 - 2.01z^{-1}$ brings the zeros to $+2$ and $+2.01$ and yields $G_1=201$ and $G_2=-200$. For two independent sensor noises of equal power, this raises output noise power by $10\log_{10}(201^2+200^2)\approx49.05\ \mathrm{dB}$ relative to one channel. [Chapter 7 §7.6](07_wpe-dereverberation.md#sec-7-6) uses regularization to limit this amplification.

In time-domain matrix form, fixing the inverse filter lengths gives a multichannel **Sylvester block matrix**. Eq. (18-3) is solvable precisely when its unit impulse target lies in the column space. Full row rank is required to reach every possible target. For example, channels with coefficients $(1,1,1)$ and $(1,-1,-1)$ recover $(1,0,0)$ with a gain of $1/2$ on each channel, although the two columns span only two dimensions (matrix rank is defined in [Chapter 0 §0.2.5](00_math-foundations.md#sec-0-2-5); boundaries for $M = 2$ and $M \ge 3$ appear in [Chapter 7 §7.6](07_wpe-dereverberation.md#sec-7-6)).

In ULA Root-MUSIC, true far-field plane waves correspond to noise-subspace polynomial roots sitting on the **unit circle** $z_k = e^{+\mathrm{j}\kappa d\sin\theta_k}$ ($\lvert z_k\rvert = 1$, [Chapter 4 §4.6](04_doa-estimation.md#sec-4-6)), avoiding grid search.

<a name="sec-18-2-3"></a>

#### 18.2.3 Fractional Delay Ideal sinc Kernel and Two-Point Linear Interpolation Roll-Off

Beam steering and sampling-rate offset (SRO) compensation ([Chapter 10 §10.2](10_engineering-practice.md#sec-10-2), [Chapter 13](13_distributed-enhancement.md)) often require non-integer delays $\tau = n_0 + \alpha$ with $\alpha \in (0, 1)$. Taking the inverse DTFT of the ideal delay response $e^{-\mathrm{j}\Omega_{\mathrm{d}}\tau}$ over $[-\pi, \pi]$ directly yields the infinite non-causal **Shannon–Whittaker $\operatorname{sinc}$ kernel**:

$$\begin{aligned}
h_{\mathrm{ideal}}[n]
&= \frac{1}{2\pi}\int_{-\pi}^{\pi} e^{\mathrm{j}\Omega_{\mathrm{d}}(n-\tau)}\,\mathrm{d}\Omega_{\mathrm{d}}\\
&= \frac{1}{2\pi}\left[\frac{e^{\mathrm{j}\Omega_{\mathrm{d}}(n - \tau)}}{\mathrm{j}(n - \tau)}\right]_{-\pi}^{\pi}\\
&= \frac{\sin\bigl(\pi(n - \tau)\bigr)}{\pi(n - \tau)}
= \operatorname{sinc}(n - \tau).
\end{aligned}$$

Convention check for code: signal-processing textbooks and `numpy.sinc(u)` use the normalized definition $\operatorname{sinc}(u) \triangleq \frac{\sin(\pi u)}{\pi u}$ (zero at nonzero integers $u = \pm 1, \pm 2, \ldots$), distinct from the unnormalized math convention $\frac{\sin u}{u}$.

When compute constraints favor **two-point linear interpolation** $y[n] = (1-\alpha)x[n] + \alpha x[n-1]$, its frequency response is $H_{\mathrm{lin}}(e^{\mathrm{j}\Omega_{\mathrm{d}}}) = (1-\alpha) + \alpha e^{-\mathrm{j}\Omega_{\mathrm{d}}}$. Multiplying by its conjugate $H_{\mathrm{lin}}^*$ and applying [Chapter 0 §0.2.2](00_math-foundations.md#sec-0-2-2) Eq. (0-8) and the half-angle identity $1 - \cos\Omega_{\mathrm{d}} = 2\sin^2(\Omega_{\mathrm{d}}/2)$ from [§0.1.1](00_math-foundations.md#sec-0-1-1) Eq. (0-1) gives:

$$\begin{aligned}
\bigl\lvert H_{\mathrm{lin}}(e^{\mathrm{j}\Omega_{\mathrm{d}}})\bigr\rvert^2
&= \bigl((1-\alpha) + \alpha e^{-\mathrm{j}\Omega_{\mathrm{d}}}\bigr)\\
&\quad \times \bigl((1-\alpha) + \alpha e^{+\mathrm{j}\Omega_{\mathrm{d}}}\bigr)\\
&= (1 - \alpha)^2 + \alpha^2 + 2\alpha(1 - \alpha)\cos\Omega_{\mathrm{d}}\\
&= \bigl((1-\alpha) + \alpha\bigr)^2 - 2\alpha(1-\alpha)(1 - \cos\Omega_{\mathrm{d}})\\
&= 1 - 4\alpha(1 - \alpha)\sin^2\!\left(\frac{\Omega_{\mathrm{d}}}{2}\right).
\end{aligned}$$

Taking the square root alongside the ideal kernel yields:

$$\begin{aligned}
h_{\mathrm{ideal}}[n] &= \frac{\sin\bigl(\pi(n - \tau)\bigr)}{\pi(n - \tau)} = \operatorname{sinc}(n - \tau),\\
\bigl\lvert H_{\mathrm{lin}}(e^{\mathrm{j}\Omega_{\mathrm{d}}})\bigr\rvert
&= \bigl\lvert (1 - \alpha) + \alpha e^{-\mathrm{j}\Omega_{\mathrm{d}}}\bigr\rvert\\
&= \sqrt{1 - 4\alpha(1 - \alpha)\sin^2\!\left(\frac{\Omega_{\mathrm{d}}}{2}\right)}.
\end{aligned}\tag{18-4}$$

Check the worst-case half-sample delay $\alpha = 0.5$, where Eq. (18-4) reduces to:

$$\begin{aligned}
\bigl\lvert H_{\mathrm{lin}}(e^{\mathrm{j}\Omega_{\mathrm{d}}})\bigr\rvert
&= \sqrt{1 - \sin^2\!\left(\frac{\Omega_{\mathrm{d}}}{2}\right)}\\
&= \left\lvert\cos\!\left(\frac{\Omega_{\mathrm{d}}}{2}\right)\right\rvert.
\end{aligned}$$

It stays near $1$ at low frequencies, drops to $-3\ \mathrm{dB}$ at $f_s/4$ ($\Omega_{\mathrm{d}} = \pi/2$), and vanishes completely at Nyquist ($\Omega_{\mathrm{d}} = \pi$); see [Appendix B §17.6.8](17_appendix-guide.md#sec-17-6-8) ([E17-02](17_appendix-guide.md#e17-02) and Figure 36) for the full analytic curve versus PCM16 measurement.

For wideband high-fidelity fractional delays, practical implementations truncate the infinite kernel to an odd-length $L = 2P + 1$ causal FIR filter centered on a fixed integer group delay $P$ (total delay $D = P + \alpha$), multiplied by a smooth taper window $w[n]$ (such as Hann, Hamming, or Kaiser) to suppress truncation sidelobes:

$$h_{\mathrm{win}}[n] = w[n]\,\operatorname{sinc}(n - P - \alpha),\qquad n = 0, 1, \ldots, 2P,$$

optionally normalized by $\sum_{n=0}^{2P} h_{\mathrm{win}}[n]$ to preserve exact unit DC gain. When $\alpha$ must vary continuously from frame to frame (such as live SRO compensation), higher-order Lagrange or Farrow structures avoid recomputing the impulse response on every sample.

<a name="sec-18-2-4"></a>

#### 18.2.4 Multirate Polyphase Decomposition and the Noble Identities

In subband AEC ([Chapter 6 §6.6.1](06_aec.md#sec-6-6-1)) and digital PDM microphone decimation ([Chapter 10 §10.2](10_engineering-practice.md#sec-10-2)), filters sit next to integer decimators $(\downarrow D)$ ($y[k] = w[kD]$) or upsamplers $(\uparrow U)$ (inserting $U - 1$ zeros between samples). Verify the upsampler $z$-transform directly: since nonzero samples appear only at $n = kU$, $X_\uparrow(z) = \sum_{n=0}^{\infty} x_\uparrow[n]z^{-n} = \sum_{k=0}^{\infty} x[k]z^{-kU} = X(z^U)$.

Running an $L$-tap FIR at the high rate $f_s$ and discarding $D - 1$ out of every $D$ outputs wastes $(D - 1)/D$ of the compute budget. Start with a $4$-tap FIR and $D = 2$ to see the even/odd split explicitly:

$$\begin{aligned}
H(z) &= h[0] + h[1]z^{-1} + h[2]z^{-2} + h[3]z^{-3}\\
&= \underbrace{\bigl(h[0] + h[2]z^{-2}\bigr)}_{E_0(z^2)}\\
&\quad + z^{-1}\underbrace{\bigl(h[1] + h[3]z^{-2}\bigr)}_{E_1(z^2)},
\end{aligned}$$

with even subfilter $E_0(z) = h[0] + h[2]z^{-1}$ and odd subfilter $E_1(z) = h[1] + h[3]z^{-1}$. Splitting tap indices in general via $m = nD + p$ ($n \ge 0$, $p \in \{0, \ldots, D-1\}$) yields the **$D$-branch Type-1 polyphase decomposition** and the two **Noble identities**:

$$\begin{aligned}
H(z) &= \sum_{p=0}^{D-1} z^{-p}\,E_p(z^D),\\
E_p(z) &\triangleq \sum_{n=0}^{\infty} h[nD + p]\,z^{-n},\\
E(z^D) &\longrightarrow (\downarrow D) \;\equiv\; (\downarrow D) \longrightarrow E(z)\quad\text{(decimation)},\\
(\uparrow U) &\longrightarrow E(z^U) \;\equiv\; E(z) \longrightarrow (\uparrow U)\quad\text{(interpolation)}.
\end{aligned}$$

Verify both Noble identities directly:

- **Decimation identity**: On the left, $E(z^D)$ places nonzero taps $e[n]$ only at multiples $nD$, so keeping $kD$ outputs gives $w[kD] = \sum_n e[n]x[kD - nD] = \sum_n e[n]x[(k-n)D]$—identical to decimating $x_\downarrow[k] = x[kD]$ first and convolving with $e[n]$.
- **Interpolation identity**: On the left, upsampling produces $X_\uparrow(z) = X(z^U)$, and filtering yields $E(z^U)X(z^U) = [E(z)X(z)]_{z\leftarrow z^U}$—identical to filtering at the low rate first and inserting zeros afterward.

For a $64$-tap anti-aliasing FIR followed by $D = 4$ decimation ($64\ \mathrm{kHz} \to 16\ \mathrm{kHz}$), high-rate filtering costs $64 f_s = 4.096\ \mathrm{MMAC/s}$, whereas four $16$-tap low-rate polyphase branches cost $4 \times 16 \times (f_s/4) = 1.024\ \mathrm{MMAC/s}$—an exact $4\times$ lossless saving. Keep the boundary in mind: Noble identities require filters strictly in powers of $z^D$ (or $z^U$), and polyphase rearrangement leaves $H(z)$ unchanged—if stopband rejection above $\Omega_{\mathrm{d}} = \pi/D$ is too weak, decimation still aliases.

![Figure 117 Z-plane pole-zero geometry and multirate polyphase Noble identities](../figures_en/fig117_zplane_polyphase_geometry.png)

When reading Figure 117, connect each panel to one core $z$-domain mechanism:

- **Panel (a) Unit circle and pole–zero geometry**: A stable causal IIR filter has poles inside the unit circle ($\lvert p\rvert<1$). A non-minimum-phase room channel can have a zero outside the circle. Coprime channels allow a multichannel MINT inverse when the model and the chosen inverse-filter length satisfy the design conditions. Root-MUSIC source roots lie on the unit circle in the ideal model. Finite-sample roots can lie away from it.
- **Panel (b) $D=2$ even/odd polyphase split and Noble identity**: The even branch keeps $x[2k]$ and the odd branch delays by one input sample before decimation, keeping $x[2k-1]$. The two subfilters act at half the sampling rate on these separate streams. The one-sample phase offset preserves the odd input indices used by the original convolution.

---

<a name="sec-18-3"></a>

### 18.3 Advanced Matrix Tools: Low-Rank Truncation, Block Schur Complements, and Tensor Products

<a name="sec-18-3-1"></a>

#### 18.3.1 Best Low-Rank Approximation (Eckart–Young–Mirsky), TLS, and Subspace Perturbation Bounds

**Best Rank-$K$ Approximation (Eckart–Young–Mirsky Theorem)**

For the SVD $\mathbf G = \sum_{i=1}^r \sigma_i\vec u_i\vec v_i^H$ in [Chapter 0 §0.3.3](00_math-foundations.md#sec-0-3-3) Eq. (0-21) and target rank $1 \le K < r$, truncating to the top $K$ modes $\mathbf G_K = \sum_{i=1}^K \sigma_i\vec u_i\vec v_i^H$ simultaneously minimizes both Frobenius and spectral-norm approximation error over all $\mathbf B \in \mathbb{C}^{M\times N}$ with $\operatorname{rank}(\mathbf B) \le K$:

$$\begin{aligned}
\min_{\operatorname{rank}(\mathbf B)\le K}\|\mathbf G - \mathbf B\|_F^2
&= \|\mathbf G - \mathbf G_K\|_F^2\\
&= \sum_{i=K+1}^r \sigma_i^2,\\
\min_{\operatorname{rank}(\mathbf B)\le K}\|\mathbf G - \mathbf B\|_2
&= \|\mathbf G - \mathbf G_K\|_2 = \sigma_{K+1}.
\end{aligned}$$

Both lower bounds follow from one unified **Weyl singular-value interlacing inequality**: for any same-sized $\mathbf X, \mathbf Y \in \mathbb{C}^{M\times N}$ and indices $i + j - 1 \le \min(M, N)$, $\sigma_{i+j-1}(\mathbf X + \mathbf Y) \le \sigma_i(\mathbf X) + \sigma_j(\mathbf Y)$.

Its geometric proof is a straightforward dimension count inside $\mathbb{C}^N$: we seek a unit vector $\vec z$ satisfying three homogeneous linear conditions simultaneously—orthogonal to the top $i - 1$ right singular vectors of $\mathbf X$ ($i - 1$ linear equations), orthogonal to the top $j - 1$ right singular vectors of $\mathbf Y$ ($j - 1$ equations), and lying inside the top $i + j - 1$ right singular subspace of $\mathbf X + \mathbf Y$ (equivalently orthogonal to the remaining $N - (i + j - 1)$ right singular vectors). Summing all constraints gives $(i - 1) + (j - 1) + [N - (i + j - 1)] = N - 1 < N$, one fewer constraint than the $N$ degrees of freedom, so the solution subspace has dimension at least $1$ and contains a unit vector $\vec z$; the triangle inequality then gives $\sigma_{i+j-1}(\mathbf X+\mathbf Y) \le \|(\mathbf X+\mathbf Y)\vec z\|_2 \le \|\mathbf X\vec z\|_2 + \|\mathbf Y\vec z\|_2 \le \sigma_i(\mathbf X) + \sigma_j(\mathbf Y)$.

Split $\mathbf G = (\mathbf G - \mathbf B) + \mathbf B$. Because $\operatorname{rank}(\mathbf B) \le K$, its $(K+1)$-th singular value vanishes ($\sigma_{K+1}(\mathbf B) = 0$). Applying the Weyl bound in two steps establishes both norms:

- **Step 1 (Spectral-norm lower bound)**: Setting $i = 1, j = K + 1$ gives:

  $$\begin{aligned}
  \sigma_{K+1}(\mathbf G)
  &= \sigma_{1+(K+1)-1}\bigl((\mathbf G - \mathbf B) + \mathbf B\bigr)\\
  &\le \sigma_1(\mathbf G - \mathbf B) + \underbrace{\sigma_{K+1}(\mathbf B)}_{=\,0}
  = \|\mathbf G - \mathbf B\|_2.
  \end{aligned}$$

- **Step 2 (Frobenius-norm lower bound)**: Applying $(i, K+1)$ for each $i = 1, \ldots, r - K$, then squaring and summing, yields:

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

Setting $\mathbf B = \mathbf G_K$ gives residual singular values $\sigma_{K+1}, \ldots, \sigma_r$, attaining both bounds simultaneously. On $\mathbf G = \operatorname{diag}(3, 2, 1)$ with $K = 1$, every rank-$1$ matrix $\mathbf B$ satisfies $\sigma_1(\mathbf G - \mathbf B) \ge 2$ and $\sigma_2(\mathbf G - \mathbf B) \ge 1$, so $\|\mathbf G - \mathbf B\|_2 \ge 2$ and $\|\mathbf G - \mathbf B\|_F^2 \ge 2^2 + 1^2 = 5$, both achieved by $\mathbf G_1 = \operatorname{diag}(3, 0, 0)$.

When $\sigma_K > \sigma_{K+1}$, the Frobenius best rank-$K$ minimizer is unique. The spectral norm can admit ties: for $\mathbf G = \operatorname{diag}(3,1)$ and $\mathbf B = \operatorname{diag}(b,0)$, the spectral error is $\max(|3-b|,1)$, so every $2 \le b \le 4$ attains error $1$. Truncated SVD supplies one minimizer for TLS-ESPRIT ([Chapter 4 §4.6](04_doa-estimation.md#sec-4-6)) and low-rank denoising.

**Total Least Squares (TLS) and Weyl / Davis–Kahan Subspace Perturbation Bounds**

Ordinary least squares (OLS) assumes the design matrix $\mathbf A \in \mathbb{C}^{m\times n}$ ($m > n$) is noise-free and all errors sit in $\vec b$. In TLS-ESPRIT ([Chapter 4 §4.6](04_doa-estimation.md#sec-4-6)), however, both subarray eigenbases carry finite-snapshot noise, causing OLS attenuation bias. **Total Least Squares (TLS)** seeks the smallest joint Frobenius perturbation to both $\mathbf A$ and $\vec b$ that makes the system consistent:

$$\begin{aligned}
&\min_{\Delta\mathbf A,\,\Delta\vec b,\,\vec x}
\bigl(\|\Delta\mathbf A\|_F^2 + \|\Delta\vec b\|_2^2\bigr)\\
&\qquad \text{s.t.}\quad
(\mathbf A + \Delta\mathbf A)\vec x = \vec b + \Delta\vec b.
\end{aligned}$$

Define the augmented matrix $\mathbf C \triangleq [\mathbf A, \vec b] \in \mathbb{C}^{m\times(n+1)}$, perturbation $\Delta\mathbf C \triangleq [\Delta\mathbf A, \Delta\vec b]$, and approximation $\hat{\mathbf C} \triangleq \mathbf C + \Delta\mathbf C$. The objective equals $\|\Delta\mathbf C\|_F^2 = \|\mathbf C - \hat{\mathbf C}\|_F^2$, while the constraint becomes:

$$\hat{\mathbf C}\begin{bmatrix}\vec x\\ -1\end{bmatrix}
= [\mathbf A + \Delta\mathbf A,\ \vec b + \Delta\vec b]\begin{bmatrix}\vec x\\ -1\end{bmatrix} = \vec 0,$$

forcing $\hat{\mathbf C}$ to have a nontrivial nullspace and hence $\operatorname{rank}(\hat{\mathbf C}) \le n$. Take the SVD $\mathbf C = \sum_{i=1}^{n+1}\sigma_i\vec u_i\vec v_i^H$, where right singular vectors are orthonormal ($\vec v_i^H\vec v_{n+1} = 0$ for all $i \le n$), and partition $\vec v_{n+1} = [\vec v_{1:n,\,n+1}^\top,\ v_{n+1,n+1}]^\top$.

By Eckart–Young–Mirsky, the Frobenius-optimal rank-$n$ matrix is $\hat{\mathbf C} = \mathbf C_n = \sum_{i=1}^n \sigma_i\vec u_i\vec v_i^H$ with minimum cost $\|\Delta\mathbf C\|_F^2 = \sigma_{n+1}^2$. Right-multiplying $\hat{\mathbf C}$ by $\vec v_{n+1}$ annihilates every term by orthogonality:

$$\begin{aligned}
\hat{\mathbf C}\vec v_{n+1}
&= \left(\sum_{i=1}^n \sigma_i\vec u_i\vec v_i^H\right)\vec v_{n+1}
= \sum_{i=1}^n \sigma_i\vec u_i\underbrace{\bigl(\vec v_i^H\vec v_{n+1}\bigr)}_{=\,0}
= \vec 0.
\end{aligned}$$

Under the non-degeneracy condition $\sigma_n(\mathbf A) > \sigma_{n+1}(\mathbf C)$, we must have $v_{n+1,n+1} \neq 0$; otherwise unit vector $\vec v_{1:n,\,n+1}$ would satisfy $\|\mathbf A\vec v_{1:n,\,n+1}\|_2 = \|\mathbf C\vec v_{n+1}\|_2 = \sigma_{n+1}(\mathbf C) < \sigma_n(\mathbf A)$, contradicting the definition of $\sigma_n(\mathbf A)$. Dividing by $-v_{n+1,n+1}$ scales the last entry to $-1$ and yields the unique TLS solution:

$$\begin{aligned}
\hat{\mathbf C}\begin{bmatrix}-\dfrac{1}{v_{n+1,n+1}}\,\vec v_{1:n,\,n+1}\\ -1\end{bmatrix} &= \vec 0,\\
\hat{\vec x}_{\mathrm{TLS}} &= -\frac{1}{v_{n+1,n+1}}\,\vec v_{1:n,\,n+1}.
\end{aligned}$$

Check a small numerical comparison: taking noise-free $\mathbf A_0 = [1, 2, 2]^\top$, $\vec b_0 = [2, 4, 4]^\top$ ($x_{\mathrm{true}} = 2$) with balanced perturbations $\mathbf A = [1.4, 1.6, 2.2]^\top$ and $\vec b = [1.8, 4.2, 3.9]^\top$, OLS underestimates at $\hat x_{\mathrm{OLS}} \approx 1.9038$.

Meanwhile, the augmented SVD gives $\sigma_1(\mathbf A) \approx 3.0594 > \sigma_2([\mathbf A, \vec b]) \approx 0.6708$ (joint perturbation cost $\|\Delta\mathbf C\|_F^2 = \sigma_2^2 = 0.4500$) and $\vec v_2 = [0.8944, -0.4472]^\top$, verifying $\hat{\mathbf C}\vec v_2 = \vec 0$ and recovering $\hat x_{\mathrm{TLS}} = 2.0000$ exactly. Always inspect both the singular-value gap and $\lvert v_{n+1,n+1}\rvert$, since a tiny denominator magnifies normalization error.

Extending the right-hand side to multiple columns $\mathbf A\mathbf X \approx \mathbf B$ ($\mathbf A, \mathbf B \in \mathbb{C}^{m\times K}$), taking the SVD of the augmented matrix $[\mathbf A, \mathbf B] \in \mathbb{C}^{m\times 2K}$, and partitioning the $2K\times 2K$ right singular matrix into four $K\times K$ blocks places the approximate nullspace of the best rank-$K$ fit in the trailing $K$ columns $[\mathbf V_{12}^\top, \mathbf V_{22}^\top]^\top$, yielding the closed-form multi-column solution $\hat{\mathbf X}_{\mathrm{TLS}} = -\mathbf V_{12}\mathbf V_{22}^{-1}$ whenever $\mathbf V_{22}$ is invertible. This is the exact algebraic origin of TLS-ESPRIT in [Chapter 4 §4.6](04_doa-estimation.md#sec-4-6), where stacking the two subarray signal subspaces into $[\mathbf E_{s1}, \mathbf E_{s2}]$ produces the rotation operator $\hat{\boldsymbol\Psi}_{\mathrm{TLS}} = -\mathbf V_{12}\mathbf V_{22}^{-1}$.

For a finite-snapshot sample covariance $\hat{\mathbf R} = \mathbf R + \mathbf E$ ($\mathbf R, \mathbf E$ Hermitian $M\times M$ with descending eigenvalues), two classical bounds quantify eigenvalue and subspace sensitivity:

$$\begin{aligned}
\bigl\lvert\lambda_i(\hat{\mathbf R}) - \lambda_i(\mathbf R)\bigr\rvert &\le \|\mathbf E\|_2\quad(i = 1, \ldots, M),\\
\bigl\|\sin\Theta(\hat{\mathbf U}_s, \mathbf U_s)\bigr\|_2 &\le \frac{\|\mathbf E\|_2}{\Delta_{\mathrm{gap}}},\\
\Delta_{\mathrm{gap}} &= \lambda_K(\mathbf R) - \lambda_{K+1}(\hat{\mathbf R}) > 0,
\end{aligned}$$

where $\mathbf U_s, \hat{\mathbf U}_s \in \mathbb{C}^{M\times K}$ are orthonormal signal-subspace bases and $\|\sin\Theta(\hat{\mathbf U}_s, \mathbf U_s)\|_2 = \|\hat{\mathbf U}_s\hat{\mathbf U}_s^H - \mathbf U_s\mathbf U_s^H\|_2$ measures the sine of the largest principal angle between them ([Yu, Wang & Samworth 2015](https://personal.lse.ac.uk/wangt60/publication/DKvariant.pdf)).

Comparing wide and narrow gaps in $2\times 2$: perturbing $\mathbf R = \operatorname{diag}(5, 1)$ with $E_{12} = E_{21} = 0.5$ ($\|\mathbf E\|_2 = 0.5$) gives $\hat\lambda = [5.0616, 0.9384]$, $\Delta_{\mathrm{gap}} = 4.0616$, and actual rotation $\sin\Theta = 0.1222 \le 0.5/4.0616 = 0.1231$.

Narrowing the true matrix to $\mathbf R = \operatorname{diag}(1.2, 1.0)$ under the identical perturbation shrinks $\Delta_{\mathrm{gap}}$ to $0.6099$ and drives $\sin\Theta$ up to $0.6340$ ($39.3^\circ$ tilt). Remember that a loose upper bound indicates risk rather than guaranteed subspace swapping—for example, adding $\mathbf E = \mathbf I_2$ to $\mathbf R = \operatorname{diag}(3, 1)$ gives $\|\mathbf E\|_2 = \Delta_{\mathrm{gap}} = 1$ yet leaves all eigenvectors completely unchanged.

<a name="sec-18-3-2"></a>

#### 18.3.2 Block LDU Factorization, Schur Complement Inversion, and Sylvester's Identity

The quickest intuition for the Schur complement comes from high-school substitution on two scalar equations: $a_{11}x_1 + a_{12}x_2 = b_1$ and $a_{21}x_1 + a_{22}x_2 = b_2$ ($a_{11} \neq 0$). Solving $x_1 = a_{11}^{-1}(b_1 - a_{12}x_2)$ from row 1 and substituting into row 2 gives:

$$\underbrace{\bigl(a_{22} - a_{21}a_{11}^{-1}a_{12}\bigr)}_{s_2}\,x_2 = b_2 - a_{21}a_{11}^{-1}b_1.$$

That leftover coefficient $s_2$ is the effective coefficient of $x_2$ after eliminating $x_1$. For $2x_1 + x_2 = 5$ and $4x_1 + 5x_2 = 13$, subtracting $4/2 = 2$ times row 1 from row 2 gives $s_2 = 5 - 4\cdot\frac{1}{2}\cdot 1 = 3$, yielding $3x_2 = 3 \Rightarrow x_2 = 1, x_1 = 2$ and determinant $a_{11}s_2 = 2\times 3 = 6$.

Now promote the four scalars directly to matrix blocks $(\mathbf A_{11}, \mathbf A_{12}, \mathbf A_{21}, \mathbf A_{22})$ with invertible $\mathbf A_{11}$, keeping left/right multiplication order intact. Left-multiplying $\mathbf M$ by the lower block-triangular factor $\mathbf L_{\mathrm B}^{-1}$ zeroes out $\mathbf A_{21}$ and leaves the **Schur complement** $\mathbf S_2 \triangleq \mathbf A_{22} - \mathbf A_{21}\mathbf A_{11}^{-1}\mathbf A_{12}$ in the bottom-right corner:

$$\begin{bmatrix}\mathbf I & \mathbf 0\\ -\mathbf A_{21}\mathbf A_{11}^{-1} & \mathbf I\end{bmatrix}
\begin{bmatrix}\mathbf A_{11} & \mathbf A_{12}\\ \mathbf A_{21} & \mathbf A_{22}\end{bmatrix}
= \begin{bmatrix}\mathbf A_{11} & \mathbf A_{12}\\ \mathbf 0 & \mathbf S_2\end{bmatrix}.$$

Right-multiplying next by $\mathbf U_{\mathrm B}^{-1}$ clears $\mathbf A_{12}$ as well, yielding $\mathbf L_{\mathrm B}^{-1}\mathbf M\mathbf U_{\mathrm B}^{-1} = \operatorname{blkdiag}(\mathbf A_{11}, \mathbf S_2)$, or the **block LDU diagonalization** $\mathbf M = \mathbf L_{\mathrm B}\mathbf D_{\mathrm B}\mathbf U_{\mathrm B}$. Unit block-triangular matrices have determinant $1$ and invert simply by negating the off-diagonal block, since:

$$\begin{aligned}
\begin{bmatrix}\mathbf I & \mathbf 0\\ \mathbf L_{21} & \mathbf I\end{bmatrix}
\begin{bmatrix}\mathbf I & \mathbf 0\\ -\mathbf L_{21} & \mathbf I\end{bmatrix} &= \mathbf I,\\
\begin{bmatrix}\mathbf I & \mathbf U_{12}\\ \mathbf 0 & \mathbf I\end{bmatrix}
\begin{bmatrix}\mathbf I & -\mathbf U_{12}\\ \mathbf 0 & \mathbf I\end{bmatrix} &= \mathbf I.
\end{aligned}$$

Multiplying $\mathbf M^{-1} = \mathbf U_{\mathrm B}^{-1}\mathbf D_{\mathrm B}^{-1}\mathbf L_{\mathrm B}^{-1}$ in reverse order gives both the **block determinant formula** and the **block inverse** needed for high-dimensional Fisher information inversion in [Chapter 0 §0.5.2](00_math-foundations.md#sec-0-5-2) (eliminating from $\mathbf A_{22}$ when invertible gives the final top-left form):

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

**Unifying Woodbury and the Schur Complement**: Assemble the four-step Woodbury elimination system from [Chapter 0 §0.3.4](00_math-foundations.md#sec-0-3-4) $\mathbf A\vec x + \mathbf U\vec y = \vec b$, $\mathbf V\vec x - \mathbf C^{-1}\vec y = \vec 0$ into one augmented block matrix $\mathbf M$, and evaluate $[\mathbf M^{-1}]_{11}$ using the block inverse and final line of Eq. (18-5):

$$\mathbf M = \begin{bmatrix}\mathbf A & \mathbf U\\ \mathbf V & -\mathbf C^{-1}\end{bmatrix},\qquad
\mathbf S_2 = -\mathbf C^{-1} - \mathbf V\mathbf A^{-1}\mathbf U.$$

The final line gives $[\mathbf M^{-1}]_{11} = (\mathbf A - \mathbf U(-\mathbf C)\mathbf V)^{-1} = (\mathbf A + \mathbf U\mathbf C\mathbf V)^{-1}$, while the top-left block of $\mathbf M^{-1}$ gives $\mathbf A^{-1} + \mathbf A^{-1}\mathbf U\mathbf S_2^{-1}\mathbf V\mathbf A^{-1} = \mathbf A^{-1} - \mathbf A^{-1}\mathbf U(\mathbf C^{-1} + \mathbf V\mathbf A^{-1}\mathbf U)^{-1}\mathbf V\mathbf A^{-1}$. Thus **Woodbury and block Schur-complement inversion are the exact same theorem**: eliminating the augmented matrix in two orders and equating $[\mathbf M^{-1}]_{11}$ recovers [Chapter 0 §0.3.4](00_math-foundations.md#sec-0-3-4) Eq. (0-23) directly!

The block determinant in Eq. (18-5) yields a clean proof of **Sylvester's determinant identity** $\det(\mathbf I_M + \mathbf U\mathbf V) = \det(\mathbf I_K + \mathbf V\mathbf U)$. Form the auxiliary block matrix:

$$\mathbf N = \begin{bmatrix}\mathbf I_M & -\mathbf U\\ \mathbf V & \mathbf I_K\end{bmatrix}.$$

Eliminating the top-left block gives $\det\mathbf N = \det(\mathbf I_M)\det(\mathbf I_K - \mathbf V\mathbf I_M^{-1}(-\mathbf U)) = \det(\mathbf I_K + \mathbf V\mathbf U)$; eliminating the bottom-right block gives $\det\mathbf N = \det(\mathbf I_K)\det(\mathbf I_M - (-\mathbf U)\mathbf I_K^{-1}\mathbf V) = \det(\mathbf I_M + \mathbf U\mathbf V)$, so both determinants coincide.

Part (2) of exercise [E00-08](00_math-foundations.md#e00-08) provides a complete $3\times 3$ Hermitian hand check of the block Schur complement and Sylvester's determinant identity.

<a name="sec-18-3-3"></a>

#### 18.3.3 Column-Major Vectorization, Kronecker, Hadamard, and Khatri–Rao Products

When an unknown matrix $\mathbf X$ sits trapped inside a two-sided product $\mathbf A\mathbf X\mathbf B$, ordinary linear solvers $\mathbf M\vec x = \vec y$ do not apply directly. Combining the cyclic trace law of [Chapter 0 §0.2.5](00_math-foundations.md#sec-0-2-5) (which rewrites sample quadratic means as $\frac{1}{L}\sum_{\ell=1}^L \vec x_\ell^H\mathbf R\vec x_\ell = \operatorname{tr}(\mathbf R\hat{\mathbf R}_{xx})$) with four tensor operators flattens such matrix equations cleanly into vector form. Throughout the book (matching [Appendix A §16.1](16_appendix-symbols-math.md#sec-16-1)), **$\odot$ uniquely denotes the Hadamard elementwise product and $\diamond$ uniquely denotes the column-wise Khatri–Rao product**.

1. **Column-major vectorization $\operatorname{vec}(\mathbf X)$**: Stacks columns $1$ through $N$ of $\mathbf X = [\vec x_1, \ldots, \vec x_N] \in \mathbb{C}^{M\times N}$ vertically into $[\vec x_1^\top, \ldots, \vec x_N^\top]^\top \in \mathbb{C}^{MN\times 1}$. In NumPy this is `X.reshape(-1, order='F')`, not default row-major `'C'`.
2. **Kronecker product $\mathbf A \otimes \mathbf B \in \mathbb{C}^{MP\times NQ}$**: Replaces every scalar entry $A_{ij}$ by the block $A_{ij}\mathbf B$. Checking block $(i, j)$ of $(\mathbf A\otimes\mathbf B)(\mathbf C\otimes\mathbf D)$ gives $\sum_k (A_{ik}\mathbf B)(C_{kj}\mathbf D) = \bigl(\sum_k A_{ik}C_{kj}\bigr)(\mathbf B\mathbf D) = (\mathbf A\mathbf C)_{ij}(\mathbf B\mathbf D)$, establishing the **mixed-product rule** $(\mathbf A\otimes\mathbf B)(\mathbf C\otimes\mathbf D) = (\mathbf A\mathbf C)\otimes(\mathbf B\mathbf D)$. Trace and eigenpairs obey:

   $$\begin{aligned}
   \operatorname{tr}(\mathbf P\otimes\mathbf Q) &= \sum_i P_{ii}\operatorname{tr}(\mathbf Q) = \operatorname{tr}(\mathbf P)\operatorname{tr}(\mathbf Q),\\
   (\mathbf P\otimes\mathbf Q)(\vec u_i\otimes\vec v_j) &= (\mathbf P\vec u_i)\otimes(\mathbf Q\vec v_j)\\
   &= \lambda_i\mu_j(\vec u_i\otimes\vec v_j),
   \end{aligned}$$

   showing that the eigenvalues of $\mathbf P\otimes\mathbf Q$ are all pairwise products $\{\lambda_i\mu_j\}$.

3. **Hadamard (elementwise) product $\mathbf A \odot \mathbf B$**: Multiplies matching entries of same-size matrices, $(\mathbf A \odot \mathbf B)_{ij} = A_{ij}B_{ij}$. For $N\times N$ matrices $\mathbf P, \mathbf Q$, extracting rows and columns $S = \{(i - 1)N + i : i = 1, \ldots, N\}$ from $\mathbf P \otimes \mathbf Q$ recovers $\mathbf P \odot \mathbf Q$ (e.g., rows/columns $\{1, 4\}$ below for $N = 2$). When $\mathbf P, \mathbf Q \succeq \mathbf 0$, $\mathbf P \otimes \mathbf Q \succeq \mathbf 0$ ($\lambda_i\mu_j \ge 0$), so its principal submatrix $\mathbf P \odot \mathbf Q \succeq \mathbf 0$ (**Schur product theorem**).
4. **Column-wise Khatri–Rao product $\mathbf B \diamond \mathbf A \in \mathbb{C}^{PM\times K}$**: For two matrices $\mathbf B = [\vec b_1, \ldots, \vec b_K]$ and $\mathbf A = [\vec a_1, \ldots, \vec a_K]$ with the same number of columns, stacks column-by-column Kronecker products horizontally: $\mathbf B \diamond \mathbf A = [\vec b_1\otimes\vec a_1,\ \ldots,\ \vec b_K\otimes\vec a_K]$.

Compare the dimensions and entries of all three products on a $2\times 2$ toy pair $\mathbf P, \mathbf Q$:

$$\begin{gathered}
\mathbf P = \begin{bmatrix}1 & 2\\ 0 & 3\end{bmatrix},\qquad
\mathbf Q = \begin{bmatrix}4 & 5\\ 6 & 7\end{bmatrix},\\
\mathbf P \odot \mathbf Q = \begin{bmatrix}4 & 10\\ 0 & 21\end{bmatrix}\text{ (}2\times 2\text{)},\\
\mathbf P \diamond \mathbf Q = \begin{bmatrix}4 & 10\\ 6 & 14\\ 0 & 15\\ 0 & 21\end{bmatrix}\text{ (}4\times 2\text{)},\\
\mathbf P \otimes \mathbf Q = \begin{bmatrix}
4 & 5 & 8 & 10\\
6 & 7 & 12 & 14\\
0 & 0 & 12 & 15\\
0 & 0 & 18 & 21
\end{bmatrix}\text{ (}4\times 4\text{)}.
\end{gathered}$$

Two core identities connect $\operatorname{vec}$ with matrix products—**Roth's column lemma** and the **diagonal vectorization identity**:

$$\begin{aligned}
\operatorname{vec}(\mathbf A\mathbf X\mathbf B) &= (\mathbf B^\top \otimes \mathbf A)\operatorname{vec}(\mathbf X),\\
\operatorname{vec}\!\bigl(\mathbf A\operatorname{diag}(\vec p)\mathbf B^\top\bigr) &= (\mathbf B \diamond \mathbf A)\vec p.
\end{aligned}\tag{18-6}$$

Let us derive Eq. (18-6) entry by entry, paying close attention to why the first identity uses plain transpose $\mathbf B^\top$ rather than conjugate transpose $\mathbf B^H$:

- **Deriving Roth's lemma**: Write $\mathbf X = \sum_{j=1}^N \vec x_j\vec e_j^\top$. Column $k$ of $\mathbf A\mathbf X\mathbf B$ is:

  $$\begin{aligned}
  \sum_{j=1}^N \mathbf A\vec x_j(\vec e_j^\top\mathbf B\vec e_k)
  &= \sum_{j=1}^N B_{jk}\mathbf A\vec x_j\\
  &= \sum_{j=1}^N (\mathbf B^\top)_{kj}\mathbf A\vec x_j.
  \end{aligned}$$

  Stacking columns $k = 1, \ldots, Q$ vertically reproduces the block matrix $\mathbf B^\top \otimes \mathbf A$ multiplying $\operatorname{vec}(\mathbf X)$. Because no conjugation occurs anywhere, complex matrices still require plain transpose $\mathbf B^\top$ (exercise [E00-10](00_math-foundations.md#e00-10) shows mistakenly using $\mathbf B^H$ produces a reconstruction error of $30.53$).
- **Deriving diagonal vectorization**: Column $p$ of the rank-one outer product $\vec a_k\vec b_k^\top$ is scalar $b_{pk}$ times $\vec a_k$, so stacking its columns gives $\vec b_k \otimes \vec a_k$. Expanding $\mathbf A\operatorname{diag}(\vec p)\mathbf B^\top = \sum_{k=1}^K p_k\vec a_k\vec b_k^\top$ and vectorizing term by term yields $\sum_{k=1}^K p_k(\vec b_k \otimes \vec a_k) = (\mathbf B \diamond \mathbf A)\vec p$.

Setting $\mathbf B = \mathbf A^*$ in the second line of Eq. (18-6) (since $\mathbf A^H = (\mathbf A^*)^\top$) produces the virtual-aperture equation of the **difference coarray** ([Chapter 3 §3.3](03_array-geometry.md#sec-3-3)):

$$\begin{aligned}
\mathbf R_{xx} &= \mathbf A\operatorname{diag}(\vec p)\mathbf A^H + \sigma_v^2\mathbf I_M,\\
\operatorname{vec}(\mathbf R_{xx}) &= (\mathbf A^* \diamond \mathbf A)\vec p + \sigma_v^2\operatorname{vec}(\mathbf I_M).
\end{aligned}\tag{18-7}$$

Inspecting a typical entry of column $\vec a_k^*\otimes\vec a_k$ in Eq. (18-7), $e^{-\mathrm{j}\kappa x_n\sin\theta_k}e^{+\mathrm{j}\kappa x_m\sin\theta_k} = e^{+\mathrm{j}\kappa(x_m - x_n)\sin\theta_k}$, shows it behaves identically to a virtual sensor placed at the difference coordinate $x_m - x_n$.

The $3\times 3$ pairwise difference table below compares a $3$-mic ULA $\{0, 1, 2\}d$ against the sparse array $\{0, 1, 3\}d$ (cells show $x_m - x_n$ in units of $d$):

| Array Layout & Row Sensor $x_m$ | Col $x_1$ | Col $x_2$ | Col $x_3$ | Deduplicated Consecutive Virtual Lags |
|---|---|---|---|---|
| Uniform ULA: $x_1=0$ / $x_2=1$ / $x_3=2$ | $0,\ +1,\ +2$ | $-1,\ 0,\ +1$ | $-2,\ -1,\ 0$ | $\{-2, -1, 0, +1, +2\}d$ ($5$ lags; redundant at $\pm 1d$) |
| Sparse array: $x_1=0$ / $x_2=1$ / $x_3=3$ | $0,\ +1,\ +3$ | $-1,\ 0,\ +2$ | $-3,\ -2,\ 0$ | $\{-3, -2, -1, 0, +1, +2, +3\}d$ ($7$ hole-free lags) |

![Figure 179 Matrix products (Hadamard, Kronecker, Khatri-Rao), sparse coarray aperture, and block Schur complement](../figures_en/fig179_matrix_products_schur.png)

When reading Figure 179, pair the three matrix products on the left with the block elimination flow from §18.3.2 on the right:

- **Panel (a) Matrix products and sparse coarray**: The top contrasts entry layouts and shapes of $\mathbf P\odot\mathbf Q$ ($2\times 2$), $\mathbf P\diamond\mathbf Q$ ($4\times 2$), and $\mathbf P\otimes\mathbf Q$ ($4\times 4$); the bottom shows how Eq. (18-7) maps the $3$ physical sensors at $\{0, 1, 3\}d$ into a hole-free $7$-element virtual ULA spanning $-3d$ to $+3d$.
- **Panel (b) Block elimination to Schur complement**: Using compact labels $(\mathbf A, \mathbf B, \mathbf C, \mathbf D)$ for $(\mathbf A_{11}, \mathbf A_{12}, \mathbf A_{21}, \mathbf A_{22})$ in Eq. (18-5), three steps track left-multiplication by the lower block factor to zero out $\mathbf C$ and condense coupling into $\mathbf S = \mathbf D - \mathbf C\mathbf A^{-1}\mathbf B$.

Distinguish two concepts carefully: the **Kruskal rank** $k_{\mathbf A}$ is the largest integer $k$ such that every $k$ columns of $\mathbf A$ are linearly independent. For a consecutive-power ULA Vandermonde matrix, [Chapter 0 §0.3.5](00_math-foundations.md#sec-0-3-5) Eq. (0-25) guarantees $k_{\mathbf A} = \min(M, K)$; for the sparse array $\{0, 1, 3\}d$, the missing $z^2$ power means full Kruskal rank is not automatic, and the Sidiropoulos–Bro bound $k_{\mathbf A^*\diamond\mathbf A} \ge \min(k_{\mathbf A^*} + k_{\mathbf A} - 1, K)$ reaches at most $3 + 3 - 1 = 5$ for $M = 3$.

What genuinely gives $\{0, 1, 3\}d$ its $7$ consecutive virtual elements is that the deduplicated, sorted lags $\{-3, \ldots, +3\}d$ form a **$7$-element consecutive-power virtual ULA Vandermonde matrix**. Applying spatial smoothing ([Chapter 3 §3.3.2](03_array-geometry.md#sec-3-3-2)) builds a $4\times 4$ full-rank covariance matrix capable of resolving up to $3$ uncorrelated sources—breaking the classical $M - 1 = 2$ physical-sensor limit.

For a full numerical check of all three tensor products and sparse-coarray aperture reconstruction, pair this section with [Chapter 0 §0.3.6 Figure 86(d)](00_math-foundations.md#sec-0-3-6) and exercise [E00-10](00_math-foundations.md#e00-10).

---

<a name="sec-18-4"></a>

### 18.4 Matrix Complex Calculus, Convex Optimization (KKT/SOCP/MagLS/SDP), and MM Surrogates

<a name="sec-18-4-1"></a>

#### 18.4.1 Matrix Wirtinger Derivatives, Log-Determinants, and Burg Matrix Divergence

Matrix differentiation applies to the prediction normal equations in [WPE](07_wpe-dereverberation.md#sec-7-2), the invertible demixing matrix $\mathbf W\in\mathbb C^{M\times M}$ in [AuxIVA / ILRMA](08_speech-separation.md#sec-8-3), and the positive-definite covariance $\mathbf R\succ\mathbf 0$ in the [complex Gaussian likelihood](00_math-foundations.md#sec-0-5-1). For example, the first differential of a real objective $J$ with respect to $\mathbf W$ has a real trace inner-product form.

$$\mathrm{d}J = 2\operatorname{Re}\!\left\{\operatorname{tr}\!\left[\left(\frac{\partial J}{\partial\mathbf W^*}\right)^H\mathrm{d}\mathbf W\right]\right\}.$$

First verify the two trace derivatives in Eq. (18-8) entrywise: $\operatorname{tr}(\mathbf A\mathbf W^H) = \sum_{i,j} A_{ij}W_{ij}^*$ differentiates with respect to $W_{ij}^*$ to $A_{ij}$ (matrix $\mathbf A$); $\operatorname{tr}(\mathbf W^H\mathbf R\mathbf W) = \sum_{k,i,j} W_{ik}^* R_{ij} W_{jk}$ differentiates with respect to $W_{ik}^*$ to $\sum_j R_{ij} W_{jk} = (\mathbf R\mathbf W)_{ik}$ (matrix $\mathbf R\mathbf W$). Next, three clean steps establish the log-det and matrix-inverse rules:

- **Jacobi determinant differential and matrix-inverse differential**: Expanding $\det\mathbf X = \sum_j X_{ij} C_{ij}$ along row $i$ with cofactors satisfying $(\mathbf X^{-1})_{ji} = C_{ij}/\det\mathbf X$ gives $\frac{\partial\det\mathbf X}{\partial X_{ij}} = (\det\mathbf X)(\mathbf X^{-1})_{ji}$, packing into **Jacobi's formula** $\mathrm{d}(\ln\det\mathbf X) = \operatorname{tr}(\mathbf X^{-1}\mathrm{d}\mathbf X)$. Differentiating $\mathbf R\mathbf R^{-1} = \mathbf I$ gives $(\mathrm{d}\mathbf R)\mathbf R^{-1} + \mathbf R\,\mathrm{d}(\mathbf R^{-1}) = \mathbf 0$, and left-multiplying by $\mathbf R^{-1}$ yields $\mathrm{d}(\mathbf R^{-1}) = -\mathbf R^{-1}(\mathrm{d}\mathbf R)\mathbf R^{-1}$.
- **Log-determinant gradient for general invertible $\mathbf W$**: To avoid multi-valued complex log branches, differentiate the real-valued function $\ln\lvert\det\mathbf W\rvert^2 = \ln\bigl((\det\mathbf W)(\det\mathbf W^*)\bigr)$ with respect to $\mathbf W^*$ while holding $\mathbf W$ fixed:

  $$\begin{aligned}
  \mathrm{d}_{\mathbf W^*}\ln\lvert\det\mathbf W\rvert^2
  &= \operatorname{tr}\!\bigl((\mathbf W^*)^{-1}\mathrm{d}\mathbf W^*\bigr)\\
  &= \operatorname{tr}\!\bigl((\mathbf W^{-H})^\top\mathrm{d}\mathbf W^*\bigr).
  \end{aligned}$$

  Expanding the trace gives $\operatorname{tr}(\mathbf G^\top\mathrm{d}\mathbf W^*) = \sum_{i,j} G_{ij}\,\mathrm{d}W_{ij}^*$, so the partial-derivative matrix reads off directly as $\mathbf G = \frac{\partial\ln\lvert\det\mathbf W\rvert^2}{\partial\mathbf W^*} = \mathbf W^{-H}$, and halving yields $\frac{\partial\ln\lvert\det\mathbf W\rvert}{\partial\mathbf W^*} = \frac{1}{2}\mathbf W^{-H}$. This agrees seamlessly with $\mathrm{d}J = 2\operatorname{Re}\{\operatorname{tr}[(\frac{\partial J}{\partial\mathbf W^*})^H\mathrm{d}\mathbf W]\}$ above because conjugating the scalar trace satisfies $\bigl(\operatorname{tr}(\mathbf G^H\mathrm{d}\mathbf W)\bigr)^* = \operatorname{tr}(\mathbf G^\top\mathrm{d}\mathbf W^*)$, bridging the conjugate transpose $^H$ and plain transpose $^\top$. Quick check on diagonal $\mathbf W = \operatorname{diag}(w_1, w_2)$: $\ln\lvert\det\mathbf W\rvert^2 = \ln(w_1^* w_1) + \ln(w_2^* w_2)$ differentiates with respect to $w_k^*$ to $1/w_k^* = (\mathbf W^{-H})_{kk}$.

- **Deterministic Burg / Log-Det matrix divergence and global-minimum proof**: Given $\hat{\mathbf R} \succ \mathbf 0$, consider $\mathcal L(\mathbf R) = \ln\det\mathbf R + \operatorname{tr}(\mathbf R^{-1}\hat{\mathbf R})$ ([Chapter 0 §0.5.1](00_math-foundations.md#sec-0-5-1) Eq. (0-38) proves this equals the Proper complex Gaussian negative log-likelihood). Combining the first two differentials with cyclic trace permutation gives:

  $$\begin{aligned}
  \mathrm{d}\mathcal L &= \operatorname{tr}\!\bigl(\mathbf R^{-1}\mathrm{d}\mathbf R\bigr)\\
  &\quad - \operatorname{tr}\!\bigl(\mathbf R^{-1}(\mathrm{d}\mathbf R)\mathbf R^{-1}\hat{\mathbf R}\bigr)\\
  &= \operatorname{tr}\!\Bigl(\bigl(\mathbf R^{-1} - \mathbf R^{-1}\hat{\mathbf R}\mathbf R^{-1}\bigr)\mathrm{d}\mathbf R\Bigr).
  \end{aligned}$$

  Setting the coefficient to zero yields the unique stationary point $\mathbf R = \hat{\mathbf R}$. To prove it is the **global minimizer**, set $\mathbf M \triangleq \hat{\mathbf R}^{1/2}\mathbf R^{-1}\hat{\mathbf R}^{1/2} \succ \mathbf 0$ with eigenvalues $\lambda_1, \ldots, \lambda_M > 0$, reducing the difference to a scalar sum:

  $$\begin{aligned}
  \mathcal L(\mathbf R) - \mathcal L(\hat{\mathbf R})
  &= \operatorname{tr}(\mathbf M) - M - \ln\det\mathbf M\\
  &= \sum_{i=1}^M \bigl(\lambda_i - 1 - \ln\lambda_i\bigr) \ge 0.
  \end{aligned}$$

  Because $g(\lambda) = \lambda - 1 - \ln\lambda$ has derivative $g'(\lambda) = 1 - 1/\lambda$ (negative on $(0, 1)$, positive on $(1, \infty)$, with $g(1) = 0$), every term is non-negative and vanishes if and only if all $\lambda_i = 1$ ($\mathbf R = \hat{\mathbf R}$). If $\hat{\mathbf R}$ is singular, shrinking an eigenvalue along its nullspace sends $\mathcal L(\mathbf R) \to -\infty$, so no strictly positive-definite minimizer exists.

Collecting all four matrix differentiation identities (verified against central finite differences on complex $2\times 2$ matrices to within $10^{-10}$):

$$\begin{aligned}
\frac{\partial\operatorname{tr}(\mathbf A\mathbf W^H)}{\partial\mathbf W^*} &= \mathbf A,\\
\frac{\partial\operatorname{tr}(\mathbf W^H\mathbf R\mathbf W)}{\partial\mathbf W^*} &= \mathbf R\mathbf W,\\
\frac{\partial\ln\lvert\det\mathbf W\rvert}{\partial\mathbf W^*} &= \frac{1}{2}\mathbf W^{-H}\\
&\Longleftrightarrow\;
\frac{\partial\ln\lvert\det\mathbf W\rvert^2}{\partial\mathbf W^*} = \mathbf W^{-H},\\
&\mathrm{d}\Bigl(\ln\det\mathbf R + \operatorname{tr}(\mathbf R^{-1}\hat{\mathbf R})\Bigr)\\
&\quad = \operatorname{tr}\!\Bigl(\bigl(\mathbf R^{-1} - \mathbf R^{-1}\hat{\mathbf R}\mathbf R^{-1}\bigr)\mathrm{d}\mathbf R\Bigr).
\end{aligned}\tag{18-8}$$

Combining the second and third lines of Eq. (18-8) directly yields the step-size-free Iterative Projection (IP) equation of AuxIVA in [Chapter 8 §8.3](08_speech-separation.md#sec-8-3). At each frequency bin, AuxIVA's quadratic surrogate reads $Q(\mathbf W_f) = -\ln\lvert\det\mathbf W_f\rvert^2 + \sum_{n=1}^M \vec w_{nf}^H\mathbf V_{nf}\vec w_{nf}$, where $\vec w_{nf}^H$ is row $n$ of the demixing matrix $\mathbf W_f$ and $\mathbf V_{nf} \succ \mathbf 0$ is the weighted input covariance for source $n$; setting its conjugate derivative with respect to row $n$ to zero via Eq. (18-8) gives $\vec w_{nf}^H\mathbf V_{nf} = (\mathbf W_f^{-H})_{n,:}$ (taking the Hermitian transpose yields $\mathbf V_{nf}\vec w_{nf} = (\mathbf W_f^{-1})_{:,n} = \mathbf W_f^{-1}\vec e_n$, or equivalently $\mathbf W_f\mathbf V_{nf}\vec w_{nf} = \vec e_n$), turning non-convex blind separation into sequential linear solves and normalizations.

<a name="sec-18-4-2"></a>

#### 18.4.2 Convex Sets, Jensen's Inequality, SOCP, and NNLS KKT Conditions

**Convex Sets, Convex Functions, Jensen's Inequality, and SOCP / Pareto Geometry**

A set $\mathcal C$ is **convex** if the line segment joining any two of its points stays inside $\mathcal C$. A function $f$ is **convex** if $f(\theta\vec x + (1-\theta)\vec y) \le \theta f(\vec x) + (1-\theta)f(\vec y)$ for all $\theta \in [0, 1]$ (equivalently $\nabla^2 f \succeq \mathbf 0$ when twice differentiable; reversed for concave functions). The defining gift of convex optimization is that **every local minimizer is automatically a global minimizer**.

Inducting the two-point inequality over any non-negative normalized weights $p_i \ge 0$, $\sum_i p_i = 1$ yields **Jensen's inequality** (top of Eq. (18-9)), which in expectation form ([Chapter 0 §0.1.2](00_math-foundations.md#sec-0-1-2)) reads $f(\mathbb{E}[X]) \le \mathbb{E}[f(X)]$.

Two convex geometric structures arise frequently in robust beamforming and multi-objective selection:

- **Second-Order Cone Programming (SOCP) and steering mismatch**: The constraint $\|\vec u\|_2 \le t$ looks in 3D like an upward-opening cone $\sqrt{u_1^2 + u_2^2} \le t$ (the "ice-cream cone"). When the true steering vector lies in an uncertainty ball $\tilde{\vec a} = \vec a + \vec e$ ($\|\vec e\|_2 \le \epsilon$), Cauchy–Schwarz gives worst-case response $\operatorname{Re}\{\vec w^H\vec a\} - \epsilon\|\vec w\|_2 \ge 1$; rearranging to $\epsilon\|\vec w\|_2 \le \operatorname{Re}\{\vec w^H\vec a\} - 1$ yields a standard SOCP constraint ([Chapter 5 §5.4](05_beamforming.md#sec-5-4)).
- **Pareto optimal fronts**: In multi-objective selection ([Chapter 11 §11.5](11_selection-guide.md#sec-11-5)), linear scalarization $\min_i(w u_i + (1-w)v_i)$ sweeps only supporting lines of the lower-left convex hull and can skip valid Pareto points inside non-convex pockets.

**KKT Conditions for Non-Negative Least Squares (NNLS) and Projected Gauss–Seidel**

First build intuition on a **1D toy example**: minimize $\frac{1}{2}(q - b)^2$ over $q \ge 0$, with derivative $g(q) = q - b$. If $b = +2$, the optimum sits inside at $q^\star = 2 > 0$ with $g(2) = 0$; if $b = -2$, the optimum is pinned at the boundary $q^\star = 0$ where $g(0) = +2 > 0$ (moving into $q > 0$ only increases cost). Both cases satisfy the exact same unified conditions: $q^\star \ge 0$, $g(q^\star) \ge 0$, and $q^\star g(q^\star) = 0$!

Generalizing to multi-grid non-negative least squares $\min_{\vec q \ge \vec 0}\frac{1}{2}\|\mathbf P\vec q - \vec b\|_2^2$ in acoustic imaging ([Chapter 12 §12.5](12_acoustic-imaging.md#sec-12-5)), form the Lagrangian $\mathcal L(\vec q, \vec\mu) = \frac{1}{2}\|\mathbf P\vec q - \vec b\|_2^2 - \vec\mu^\top\vec q$ ($\vec\mu \ge \vec 0$). Stationarity gives $\vec\mu^\star = \vec g(\vec q^\star) = \mathbf P^\top(\mathbf P\vec q^\star - \vec b)$; collecting Jensen's inequality above together with the **Karush–Kuhn–Tucker (KKT) conditions** for global optimality:

$$\begin{aligned}
f\!\left(\sum_i p_i x_i\right) &\le \sum_i p_i f(x_i)\qquad\Bigl(p_i \ge 0,\ \sum_i p_i = 1\Bigr),\\
f\bigl(\mathbb{E}[X]\bigr) &\le \mathbb{E}\bigl[f(X)\bigr]\qquad\text{(expectation form)},\\
\vec q^\star &\ge \vec 0,\qquad
\vec g(\vec q^\star) = \mathbf P^\top(\mathbf P\vec q^\star - \vec b) \ge \vec 0,\\
q_i^\star\,g_i(\vec q^\star) &= 0\qquad(\forall\,i,\ \text{complementary slackness}).
\end{aligned}\tag{18-9}$$

Verify sufficiency directly via elementary quadratic expansion: write any feasible $\vec q \ge \vec 0$ as $\vec q = \vec q^\star + \Delta\vec q$ and expand $f(\vec q) = \frac{1}{2}\|\mathbf P\vec q - \vec b\|_2^2$:

$$\begin{aligned}
f(\vec q) &= f(\vec q^\star) + \vec g(\vec q^\star)^\top(\vec q - \vec q^\star) + \frac{1}{2}\|\mathbf P\Delta\vec q\|_2^2\\
&\ge f(\vec q^\star) + \vec g(\vec q^\star)^\top\vec q - \vec g(\vec q^\star)^\top\vec q^\star.
\end{aligned}$$

Complementary slackness forces $\vec g(\vec q^\star)^\top\vec q^\star = 0$, while $\vec g(\vec q^\star) \ge \vec 0$ and $\vec q \ge \vec 0$ ensure $\vec g(\vec q^\star)^\top\vec q \ge 0$, confirming $f(\vec q) \ge f(\vec q^\star)$ globally.

At a zero coordinate $q_i^\star=0$, only positive perturbations are feasible, so the one-sided derivative must be nonnegative ($g_i\ge0$). The objective can stay constant in this direction, as it does when column $i$ of $\mathbf P$ is zero. At a positive coordinate $q_j^\star>0$, both signs of a small perturbation are feasible, so $g_j=0$. Simply clipping negative entries of an unconstrained least-squares solution to zero can violate this rule (see exercise [E00-12](00_math-foundations.md#e00-12)).

For large non-negative linear systems $\mathbf A\vec q \approx \vec b$ ($A_{jj} > 0$), solving row $j$ with all other coordinates held fixed, clipping to $[0, \infty)$, and updating immediately gives **projected Gauss–Seidel**:

$$\begin{aligned}
q_j^{(k+1)} &= \max\!\biggl(0,\ \frac{1}{A_{jj}}\Bigl(b_j - \sum_{i < j} A_{ji}q_i^{(k+1)}\\
&\quad - \sum_{i > j} A_{ji}q_i^{(k)}\Bigr)\biggr).
\end{aligned}$$

With the appropriate point-spread matrix, this is the forward sweep of acoustic-imaging DAMAS ([Chapter 12 §12.5 Eq. (12-12)](12_acoustic-imaging.md#sec-12-5)). For real symmetric positive semidefinite $\mathbf A$ with positive diagonal, the row update also minimizes the convex quadratic $\frac12\vec q^\top\mathbf A\vec q-\vec b^\top\vec q$ along coordinate $j$ on the nonnegative half-line. In the NNLS normal equations, substitute $\mathbf A=\mathbf P^\top\mathbf P$ and $\mathbf P^\top\vec b$ for the right-hand side. Each coordinate update then cannot increase the NNLS objective, and fixed points satisfy Eq. (18-9).

<a name="sec-18-4-3"></a>

#### 18.4.3 Alternating Projections (MagLS), $\ell_1$ Soft-Thresholding, and Semidefinite Programming (SDP)

**Alternating Projections and MagLS Phase Iteration**

To find a point common to two closed sets $\mathcal C_1, \mathcal C_2$ (or minimize distance between them), **alternating projections** project repeatedly onto each set in turn: $\vec v^{(t)} = \Pi_{\mathcal C_2}(\vec u^{(t)})$, $\vec u^{(t+1)} = \Pi_{\mathcal C_1}(\vec v^{(t)})$. By nearest-point optimality, the gap never increases: $\|\vec u^{(t+1)} - \vec v^{(t)}\|_2 \le \|\vec u^{(t)} - \vec v^{(t)}\|_2 \le \|\vec u^{(t)} - \vec v^{(t-1)}\|_2$.

In high-frequency binaural rendering **MagLS (Magnitude Least Squares, [Chapter 14 §14.6](14_spatial-wearable-arrays.md#sec-14-6))** and Griffin–Lim phase reconstruction, set $\mathcal C_1 = \{\mathbf A\vec c : \vec c \in \mathbb{C}^Q\}$ (realizable array responses) and $\mathcal C_2 = \{\vec d \in \mathbb{C}^K : \lvert d_k\rvert = m_k\}$ (target-magnitude torus).

Why does the nearest point on $\mathcal C_2$ simply keep the current phase? Writing $z_k = r_k e^{\mathrm{j}\alpha_k}$ and candidate $d_k = m_k e^{\mathrm{j}\beta_k}$, expanding squared distance gives $\lvert z_k - d_k\rvert^2 = r_k^2 + m_k^2 - 2 r_k m_k\cos(\alpha_k - \beta_k) \ge (r_k - m_k)^2$, with equality if and only if $\beta_k = \alpha_k$ (exact distance $\lvert r_k - m_k\rvert$)! Alternating projections thus simplify to a closed-form two-step loop guaranteeing monotonic magnitude-error decrease:

$$\begin{aligned}
\text{Phase:}\quad
d_k^{(t)} &= m_k\,\frac{(\mathbf A\vec c^{(t)})_k}{\lvert(\mathbf A\vec c^{(t)})_k\rvert},\\
\text{Linear fit:}\quad
\vec c^{(t+1)} &= \mathbf A^+\vec d^{(t)},\\
\bigl\lVert\,\lvert\mathbf A\vec c^{(t+1)}\rvert - \vec m\,\bigr\rVert_2
&\le \bigl\lVert\,\lvert\mathbf A\vec c^{(t)}\rvert - \vec m\,\bigr\rVert_2.
\end{aligned}\tag{18-10}$$

When $(\mathbf A\vec c^{(t)})_k = 0$, any unit phase multiplied by $m_k$ is valid. Because $\mathcal C_2$ is non-convex, Eq. (18-10) guarantees monotonic magnitude-error decrease but different initializations may settle in different local minima.

**$\ell_1$ Proximal Soft-Thresholding and Semidefinite Programming (SDP) Schur-Complement LMI**

To solve complex LASSO / L1-SVD with a non-smooth $\ell_1$ sparsity penalty $\min_{\vec x}\frac{1}{2}\|\mathbf A\vec x - \vec y\|_2^2 + \lambda\|\vec x\|_1$ ([Chapter 4 §4.7](04_doa-estimation.md#sec-4-7)), proximal gradient methods (ISTA/FISTA) follow each gradient step with the componentwise $\ell_1$ **proximal operator**:

$$\operatorname{prox}_{\tau\lvert\cdot\rvert}(z)
= \arg\min_x\left(\frac{1}{2}\lvert x - z\rvert^2 + \tau\lvert x\rvert\right)\qquad(\tau > 0).$$

Writing $z = \lvert z\rvert e^{\mathrm{j}\phi}$ and $x = r e^{\mathrm{j}\alpha}$ ($r \ge 0$), $\lvert x - z\rvert^2 = r^2 + \lvert z\rvert^2 - 2r\lvert z\rvert\cos(\alpha - \phi)$ is minimized by aligning phase $\alpha = \phi$, then minimizing $\frac{1}{2}(r - \lvert z\rvert)^2 + \tau r$ gives $r^\star = \max(\lvert z\rvert - \tau, 0)$. The unified real/complex **soft-thresholding operator** is:

$$\begin{aligned}
&\operatorname{prox}_{\tau\lvert\cdot\rvert}(z)\\
&\quad = \begin{cases}
\operatorname{sign}(z)\max(\lvert z\rvert - \tau,\ 0), & z \in \mathbb{R},\\
\dfrac{z}{\lvert z\rvert}\max(\lvert z\rvert - \tau,\ 0), & z \in \mathbb{C}\ (0\text{ if }\lvert z\rvert \le \tau).
\end{cases}
\end{aligned}$$

Components weaker than $\tau$ collapse cleanly to zero, while stronger entries shrink smoothly by $\tau$ without hard-threshold jumps.

![Figure 121 NNLS KKT tangent optimum, MagLS alternating projections, and complex-plane soft thresholding](../figures_en/fig121_convex_kkt_magls_shrinkage.png)

When reading Figure 121, contrast the convex KKT geometry on the left with non-convex and non-smooth projections on the right:

- **Panel (a) 2D NNLS active-set KKT tangency vs. naive zero-clipping**: When the unconstrained ellipse center falls into the negative half-plane, the true NNLS optimum is where the level ellipse touches the non-negative boundary (zero gradient along active axes), not the suboptimal clipped projection.
- **Panel (b) MagLS alternating projections and complex $\ell_1$ soft thresholding**: On the left, alternating between the linear subspace and the target-magnitude torus shrinks the gap; on the right, the complex plane splits into a zero dead zone $\lvert z\rvert \le \tau$ and phase-preserving radial shrinkage outside.

Extending SOCP to the Hermitian positive semidefinite cone $\mathbf X \succeq \mathbf 0$ under a **Linear Matrix Inequality (LMI)** $\mathbf F(\vec x) = \mathbf F_0 + \sum_i x_i\mathbf F_i \succeq \mathbf 0$ defines **Semidefinite Programming (SDP)**. Why is it called "linear"? Because every matrix entry is purely affine-linear in the decision variables $\vec x$ (and scalar $t$), while all quadratic nonlinearity lives implicitly in the boundary of the positive-semidefinite cone.

The bridge translating convex quadratic power bounds into LMIs is the block LDU congruence of §18.3.2 Eq. (18-5): for any $\mathbf A \succ \mathbf 0$, $\vec x \in \mathbb{C}^M$, and real $t$,

$$\begin{aligned}
&\begin{bmatrix}\mathbf A^{-1} & \vec x\\ \vec x^H & t\end{bmatrix}\\
&\quad = \begin{bmatrix}\mathbf I_M & \mathbf 0\\ \vec x^H\mathbf A & 1\end{bmatrix}
  \begin{bmatrix}\mathbf A^{-1} & \mathbf 0\\ \mathbf 0 & t - \vec x^H\mathbf A\vec x\end{bmatrix}\\
&\qquad \times \begin{bmatrix}\mathbf I_M & \mathbf A\vec x\\ \mathbf 0 & 1\end{bmatrix}.
\end{aligned}$$

Because the outer block-triangular factors are invertible and $\mathbf A^{-1} \succ \mathbf 0$, congruence preserves positive semidefiniteness, so the block matrix is positive semidefinite if and only if its bottom-right scalar Schur complement is non-negative:

$$\vec x^H\mathbf A\vec x \le t\quad(\mathbf A \succ \mathbf 0)
\qquad\Longleftrightarrow\qquad
\begin{bmatrix}\mathbf A^{-1} & \vec x\\ \vec x^H & t\end{bmatrix} \succeq \mathbf 0.$$

This equivalence underpins worst-case robust beamforming ([Chapter 5 §5.4.1](05_beamforming.md#sec-5-4-1)) and gridless Atomic Norm Minimization (ANM, [Chapter 4 §4.7](04_doa-estimation.md#sec-4-7), [Chapter 12 §12.11](12_acoustic-imaging.md#sec-12-11)). Check on $\mathbf A = \operatorname{diag}(2, 4)$ and $\vec x = [1, 1]^\top$ ($\vec x^H\mathbf A\vec x = 6$), whose $3\times 3$ block LMI matrix is:

$$\begin{bmatrix}0.5 & 0 & 1\\ 0 & 0.25 & 1\\ 1 & 1 & t\end{bmatrix} \succeq \mathbf 0.$$

Its minimum eigenvalue is $0$ at $t = 6$ (tight boundary), $+0.0408 > 0$ at $t = 7$ (feasible), and $-0.0567 < 0$ at $t = 5$ (infeasible). Because interior-point SDP solvers scale rapidly with $M$, real-time arrays often prefer closed-form RCB or lightweight SOCP.

<a name="sec-18-4-4"></a>

#### 18.4.4 Majorization–Minimization (MM) and IRLS for Smooth $\ell_1$

For tough objectives without closed-form stationary points—such as WPE time-varying variances, AuxIVA, or sparse imaging—**Majorization–Minimization (MM)** builds a simple surrogate bowl $Q(\vec x \mid \vec x^{(t)})$ resting snugly on top of $J(\vec x)$ at the current iterate $\vec x^{(t)}$, obeying **global majorization** $Q(\vec x \mid \vec x^{(t)}) \ge J(\vec x)$ for all $\vec x$ and **tangency** $Q(\vec x^{(t)} \mid \vec x^{(t)}) = J(\vec x^{(t)})$.

Jumping to the bottom of the simple bowl $\vec x^{(t+1)} = \arg\min_{\vec x} Q(\vec x \mid \vec x^{(t)})$ guarantees monotonic descent through three tight inequalities:

$$\begin{aligned}
J\bigl(\vec x^{(t+1)}\bigr)
&\underbrace{\le}_{\text{majorizer}} Q\bigl(\vec x^{(t+1)} \mid \vec x^{(t)}\bigr)\\
&\underbrace{\le}_{\text{minimization}} Q\bigl(\vec x^{(t)} \mid \vec x^{(t)}\bigr)\\
&\underbrace{=}_{\text{tangency}} J\bigl(\vec x^{(t)}\bigr).
\end{aligned}$$

Whenever $J(\vec x)$ is bounded below, the cost sequence converges (iterates themselves converge to stationary points under bounded sublevel sets and continuity of the update map).

Let us derive **Iteratively Reweighted Least Squares (IRLS)** for the smoothed $\ell_1$ objective $J(\vec x) = \frac{1}{2}\|\mathbf A\vec x - \vec y\|_2^2 + \lambda\sum_{i=1}^N \sqrt{\lvert x_i\rvert^2 + \delta^2}$ ($\delta > 0$). Pure elementary algebra (no calculus required) proves the square-root tangent upper bound for every $u > 0, u^{(t)} > 0$:

$$\begin{aligned}
&\sqrt{u^{(t)}} + \frac{u - u^{(t)}}{2\sqrt{u^{(t)}}} - \sqrt{u}\\
&\quad = \frac{u - 2\sqrt{u\,u^{(t)}} + u^{(t)}}{2\sqrt{u^{(t)}}}\\
&\quad = \frac{\bigl(\sqrt{u} - \sqrt{u^{(t)}}\bigr)^2}{2\sqrt{u^{(t)}}} \ge 0,
\end{aligned}$$

with equality if and only if $u = u^{(t)}$, so $\sqrt{u} \le \sqrt{u^{(t)}} + \frac{u - u^{(t)}}{2\sqrt{u^{(t)}}}$. Substituting $u_i = \lvert x_i\rvert^2 + \delta^2$ and defining weights $w_i^{(t)} = 1/\sqrt{\lvert x_i^{(t)}\rvert^2 + \delta^2}$ gives a quadratic majorizer $Q(\vec x \mid \vec x^{(t)})$. Applying [Chapter 0 §0.4.1](00_math-foundations.md#sec-0-4-1) Eq. (0-30) to set its conjugate gradient to zero:

$$\begin{aligned}
\nabla_{\vec x^*} Q
&= \frac{1}{2}\bigl(\mathbf A^H\mathbf A\vec x - \mathbf A^H\vec y\bigr)\\
&\quad + \frac{\lambda}{2}\operatorname{diag}\!\bigl(\vec w^{(t)}\bigr)\vec x = \vec 0.
\end{aligned}$$

Canceling $\frac{1}{2}$ and solving gives:

$$\begin{aligned}
Q\bigl(\vec x \mid \vec x^{(t)}\bigr)
&= \frac{1}{2}\|\mathbf A\vec x - \vec y\|_2^2\\
&\quad + \lambda\sum_{i=1}^N\Biggl[\sqrt{u_i^{(t)}}\\
&\qquad + \frac{\lvert x_i\rvert^2 - \lvert x_i^{(t)}\rvert^2}{2\sqrt{u_i^{(t)}}}\Biggr],\\
\vec x^{(t+1)}
&= \Bigl(\mathbf A^H\mathbf A + \lambda\operatorname{diag}\!\bigl(\vec w^{(t)}\bigr)\Bigr)^{-1}\mathbf A^H\vec y,\\
w_i^{(t)} &= \frac{1}{\sqrt{\lvert x_i^{(t)}\rvert^2 + \delta^2}}.
\end{aligned}\tag{18-11}$$

Verify the one-step descent chain on $J(x) = \frac{1}{2}(x - 2)^2 + \sqrt{x^2 + 1}$ ($A = 1, y = 2, \lambda = 1, \delta = 1$) starting from $x^{(0)} = 0$ ($u^{(0)} = 1, w^{(0)} = 1, J(0) = 3.0$): Eq. (18-11) solves $(1 + 1)x^{(1)} = 2$ to give $x^{(1)} = 1$, confirming $J(1) = 0.5 + \sqrt{2} \approx 1.9142 \le Q(1\mid 0) = 2.0 \le J(0) = 3.0$.

The same alternating reweighted quadratic-solve principle powers WPE blind dereverberation in [Chapter 7 §7.2](07_wpe-dereverberation.md#sec-7-2): under a time-varying complex Gaussian negative log-likelihood, WPE alternates between solving a weighted linear least-squares prediction filter $\mathbf G$ with fixed inverse-variance weights $\lambda_{nf}^{-1}$ and updating the per-bin variances $\lambda_{nf} = \lvert E(n, f)\rvert^2$ from the new residual. Just like IRLS in Eq. (18-11), each iteration replaces a difficult non-quadratic joint objective with an easily solved weighted linear system.

Applying the same surrogate principle to maximize latent-variable log-likelihoods yields the EM algorithm; because EM builds directly on conditional probabilities and complex Gaussian likelihoods, we present it without forward jumps right inside **§18.5.1** below.

![Figure 122 Upper-lower duality between MM/IRLS tangent majorization descent and EM tangent ELBO ascent](../figures_en/fig122_mm_em_duality_geometry.png)

When reading Figure 122, remember the two panels as exact vertical mirror images:

- **Panel (a) MM / IRLS upper-bound surrogate descent**: A tangent quadratic bowl $Q(\vec x\mid\vec x^{(t)}) \ge J(\vec x)$ sits above the true cost at $\vec x^{(t)}$, so jumping to its minimum guarantees monotonic decrease of $J(\vec x)$.
- **Panel (b) EM evidence lower bound (ELBO) ascent**: In §18.5.1 below, EM builds a tangent lower bound beneath the marginal log-likelihood $\ln p(\vec x; \theta)$, so maximizing the lower bound guarantees monotonic ascent—the exact upside-down dual of MM.

Exercise [E00-12](00_math-foundations.md#e00-12) verifies both NNLS complementary slackness and the monotonic smooth-$\ell_1$ IRLS majorization chain.

---

<a name="sec-18-5"></a>

### 18.5 Advanced Statistical Inference: EM/IS-NMF, Non-Gaussian Models, Particle Filtering, and Assignment

This section organizes five core statistical and combinatorial toolkits used across separation, tracking, and distributed arrays: divergences and NMF, heavy-tailed speech priors, nonlinear Kalman and particle propagation, Hungarian optimal assignment, and statistical gating with graph convergence tools.

<a name="sec-18-5-1"></a>

#### 18.5.1 EM Algorithm, ELBO, KL / Itakura–Saito Divergences, and IS-NMF

**(1) Divergences and Non-Negative Factorization: EM, ELBO, and KL / IS Divergences**

With probability densities and Jensen's inequality (Eq. (18-9)) in hand, we can derive the **Expectation–Maximization (EM)** engine behind blind separation and spatial mixture models ([Chapter 8 §8.3–§8.4](08_speech-separation.md#sec-8-3)) without skipping a step. When observations $\vec x$ involve hidden variables $z$ (such as speaker labels), maximizing $\ln p(\vec x; \theta) = \ln\sum_z p(\vec x, z; \theta)$ directly is awkward because the sum sits inside the logarithm.

Introduce any distribution $q(z) \ge 0$ ($\sum_z q(z) = 1$), rewrite the sum as an expectation, and apply Jensen's inequality (Eq. (18-9)) to the concave function $\ln$ to obtain the **Evidence Lower Bound (ELBO)**:

$$\begin{aligned}
\ln p(\vec x; \theta)
&= \ln\sum_z q(z)\frac{p(\vec x, z; \theta)}{q(z)}\\
&\ge \sum_z q(z)\ln\frac{p(\vec x, z; \theta)}{q(z)}\\
&= \sum_z q(z)\ln\frac{p(z\mid\vec x;\theta)\,p(\vec x;\theta)}{q(z)}\\
&= \ln p(\vec x; \theta) - D_{\mathrm{KL}}\bigl(q(z)\,\|\,p(z\mid\vec x;\theta)\bigr).
\end{aligned}$$

Here the **Kullback–Leibler (KL) divergence** $D_{\mathrm{KL}}(q \| p) = \sum_z q(z)\ln\frac{q(z)}{p(z)}$ measures discrepancy between distributions. Applying Jensen to strictly convex $-\ln$ gives $D_{\mathrm{KL}}(q \| p) = \sum_z q(z)\bigl(-\ln\frac{p(z)}{q(z)}\bigr) \ge -\ln\sum_z q(z)\frac{p(z)}{q(z)} = -\ln 1 = 0$, with equality if and only if $q(z) = p(z\mid\vec x;\theta)$.

Denote the evidence lower bound by $\mathcal F(q, \theta) \triangleq \sum_z q(z)\ln p(\vec x, z; \theta) - \sum_z q(z)\ln q(z)$, where the second term is the entropy of $q$ (independent of $\theta$). The **E-step** fixes $\theta^{(t)}$ and sets $q^{(t)}(z) = p(z\mid\vec x;\theta^{(t)})$ so KL vanishes and the lower bound touches the true log-likelihood; the **M-step** fixes $q^{(t)}(z)$ and maximizes $Q(\theta\mid\theta^{(t)}) = \sum_z q^{(t)}(z)\ln p(\vec x, z; \theta)$ to obtain $\theta^{(t+1)}$, yielding the monotonic ascent chain in Figure 122(b):

$$\begin{aligned}
\ln p(\vec x; \theta^{(t+1)})
&\underbrace{\ge}_{\text{lower bound}} \mathcal F\bigl(q^{(t)}, \theta^{(t+1)}\bigr)\\
&\underbrace{\ge}_{\text{M-step}} \mathcal F\bigl(q^{(t)}, \theta^{(t)}\bigr)\\
&\underbrace{=}_{\text{E-step tangency}} \ln p(\vec x; \theta^{(t)}).
\end{aligned}$$

In spectral non-negative matrix factorization (NMF / ILRMA), we approximate observed power $\mathbf V$ by $\hat{\mathbf V} = \mathbf W\mathbf H$ with non-negative entries (this section follows the standard NMF notation $\mathbf W\mathbf H$, whereas [Chapter 8 §8.3](08_speech-separation.md#sec-8-3) and [Appendix A](16_appendix-symbols-math.md) rename the basis and activation matrices $\mathbf T_n$ and $\mathbf H_n$—i.e., $\mathbf W \leftrightarrow \mathbf T_n$ and $\mathbf H \leftrightarrow \mathbf H_n$—to avoid clashing with the spatial demixing matrix $\mathbf W_f$). Euclidean distance $\frac{1}{2}(v - \hat v)^2$ focuses almost entirely on loud low-frequency bins, while generalized KL $v\ln(v/\hat v) - v + \hat v$ sits in between. The **Itakura–Saito (IS) divergence** $D_{\mathrm{IS}}(v \| \hat v) = \frac{v}{\hat v} - \ln\frac{v}{\hat v} - 1 \ge 0$ is strictly **scale-invariant** ($D_{\mathrm{IS}}(\alpha v \| \alpha\hat v) = D_{\mathrm{IS}}(v \| \hat v)$ for $\alpha > 0$) and penalizes under-estimation steeply, preserving weak high-frequency fricatives (Figure 180a).

Assuming positive $v_{ft}, \hat v_{ft}$ and positive initialization, comparing $D_{\mathrm{IS}}$ with the scalar complex Gaussian negative log-likelihood $\ln\hat v + v/\hat v$ in [Chapter 0 §0.5.1](00_math-foundations.md#sec-0-5-1) Eq. (0-38) shows they differ only by $-\ln v - 1$, so IS-NMF equals complex-Gaussian MLE. At $v=0$ and $\hat v>0$, the Gaussian criterion stays finite at $\ln\hat v$ while $D_{\mathrm{IS}} \to +\infty$; for zero-power bins use the Gaussian likelihood directly or report any positive power floor explicitly.

**Zero-Skip Four-Step Derivation of the IS-NMF Auxiliary Function**

Let $\hat v_{ft}^{(r)} = \sum_k W_{fk}H_{kt}^{(r)}$ and $\alpha_{fkt} \triangleq \frac{W_{fk}H_{kt}^{(r)}}{\hat v_{ft}^{(r)}} > 0$ ($\sum_k \alpha_{fkt} = 1$). Holding $\mathbf W$ fixed, majorize $\sum_{f,t}\bigl(\frac{v_{ft}}{\hat v_{ft}} + \ln\hat v_{ft}\bigr)$ step by step:

1. **Explicit Jensen substitution for convex $1/\hat v_{ft}$**: Since $\varphi(u) = 1/u$ is strictly convex on $(0, \infty)$, rewrite $\hat v_{ft} = \sum_k \alpha_{fkt}\bigl(\frac{W_{fk}H_{kt}}{\alpha_{fkt}}\bigr)$, apply Eq. (18-9), and substitute $\alpha_{fkt}$ back explicitly. Choosing the current component shares $\alpha_{fkt}$ as the convex weights serves two essential purposes: their unit sum $\sum_k \alpha_{fkt} = 1$ allows Jensen's inequality to split the sum in the denominator, and even more importantly, at $H_{kt} = H_{kt}^{(r)}$ every bracketed ratio $\frac{W_{fk}H_{kt}^{(r)}}{\alpha_{fkt}}$ collapses to the exact same value $\hat v_{ft}^{(r)}$, forcing Jensen's inequality to hold with equality so the surrogate sits tangent to the objective at the current iterate:

   $$\begin{aligned}
   \frac{1}{\hat v_{ft}}
   &= \varphi\!\left(\sum_k \alpha_{fkt}\,\frac{W_{fk}H_{kt}}{\alpha_{fkt}}\right)
   \le \sum_k \alpha_{fkt}\,\varphi\!\left(\frac{W_{fk}H_{kt}}{\alpha_{fkt}}\right)\\
   &= \sum_k \frac{\alpha_{fkt}^2}{W_{fk}H_{kt}}
   = \sum_k \frac{1}{W_{fk}H_{kt}}\left(\frac{W_{fk}H_{kt}^{(r)}}{\hat v_{ft}^{(r)}}\right)^2\\
   &= \sum_k \frac{W_{fk}\bigl(H_{kt}^{(r)}\bigr)^2}{\bigl(\hat v_{ft}^{(r)}\bigr)^2 H_{kt}}.
   \end{aligned}$$

   Check tangency at $H_{kt} = H_{kt}^{(r)}$: the right-hand sum simplifies to $\frac{1}{(\hat v_{ft}^{(r)})^2}\sum_k W_{fk}H_{kt}^{(r)} = \frac{1}{\hat v_{ft}^{(r)}}$, matching the left-hand side identically.

2. **First-order tangent bound on concave $\ln\hat v_{ft}$**: Concavity of $\ln$ places the curve below its tangent line:

   $$\ln\hat v_{ft} \le \ln\hat v_{ft}^{(r)} + \frac{\hat v_{ft} - \hat v_{ft}^{(r)}}{\hat v_{ft}^{(r)}}
   = \sum_k \frac{W_{fk}}{\hat v_{ft}^{(r)}}H_{kt} + \text{const}.$$

3. **Entrywise separable surrogate**: Weighting the first bound by $v_{ft}$ and summing over frequency $f$ decouples every $H_{kt}$ into $Q(H_{kt}\mid\mathbf H^{(r)}) = \frac{c_1}{H_{kt}} + c_2 H_{kt} + \text{const}$, where:

   $$\begin{aligned}
   c_1 &= \bigl(H_{kt}^{(r)}\bigr)^2\sum_f W_{fk}\frac{v_{ft}}{\bigl(\hat v_{ft}^{(r)}\bigr)^2},\\
   c_2 &= \sum_f \frac{W_{fk}}{\hat v_{ft}^{(r)}}.
   \end{aligned}$$

4. **Stationary point and explicit transpose transition**: Setting $\frac{\partial Q}{\partial H_{kt}} = -\frac{c_1}{H_{kt}^2} + c_2 = 0$ solves $H_{kt}^{(r+1)} = \sqrt{c_1/c_2}$:

   $$H_{kt}^{(r+1)} = H_{kt}^{(r)}\sqrt{\frac{\sum_f W_{fk}\bigl(\hat v_{ft}^{(r)}\bigr)^{-2} v_{ft}}{\sum_f W_{fk}\bigl(\hat v_{ft}^{(r)}\bigr)^{-1}}}.$$

   Notice that the summation index $f$ sits in the first slot of $W_{fk}$: because $(\mathbf W^\top)_{kf} = W_{fk}$, any sum $\sum_f W_{fk}A_{ft} = \sum_f (\mathbf W^\top)_{kf}A_{ft}$ equals entry $(k, t)$ of $\mathbf W^\top\mathbf A$. Applying this to $\mathbf A = \hat{\mathbf V}^{\odot(-2)} \odot \mathbf V$ in the numerator and $\mathbf A = \hat{\mathbf V}^{\odot(-1)}$ in the denominator yields the matrix multiplicative update in Eq. (18-12) (Févotte & Idier 2011; [Chapter 8 Eq. (8-12)](08_speech-separation.md#sec-8-3)):

$$\begin{aligned}
D_{\mathrm{KL}}(q \| p) &= \sum_i q_i\ln\frac{q_i}{p_i} \ge 0,\\
D_{\mathrm{IS}}(v \| \hat v) &= \frac{v}{\hat v} - \ln\frac{v}{\hat v} - 1 \ge 0,\\
\mathbf H &\leftarrow \mathbf H\\
&\quad \odot \left(\frac{\mathbf W^\top\bigl(\hat{\mathbf V}^{\odot(-2)} \odot \mathbf V\bigr)}{\mathbf W^\top\hat{\mathbf V}^{\odot(-1)}}\right)^{\odot(1/2)},\\
\hat{\mathbf V} &\triangleq \mathbf W\mathbf H.
\end{aligned}\tag{18-12}$$

**Tiny Hand-Check (Single-Step IS-NMF Descent).** Take $\mathbf V = [4, 1]^\top$, $\mathbf W = \begin{bmatrix}1 & 2\\ 2 & 1\end{bmatrix}$, and $\mathbf H^{(0)} = [1, 1]^\top$, giving $\hat{\mathbf V}^{(0)} = [3, 3]^\top$ and $D_{\mathrm{IS}}^{(0)} \approx 0.4776$. Eq. (18-12) yields numerator $\mathbf W^\top[4/9, 1/9]^\top = [2/3, 1]^\top$ and denominator $\mathbf W^\top[1/3, 1/3]^\top = [1, 1]^\top$, so $\mathbf H^{(1)} = [\sqrt{2/3}, 1]^\top \approx [0.8165, 1.0000]^\top$, $\hat{\mathbf V}^{(1)} \approx [2.8165, 2.6330]^\top$, and $D_{\mathrm{IS}}$ drops cleanly to $0.4173$.

<a name="sec-18-5-2"></a>

#### 18.5.2 Non-Gaussian Acoustic Priors, Discrete Markov Chains, and Particle Filtering (PF / PHD)

**(2) Heavy-Tailed Distributions and Sparse Acoustic Priors**

Gaussians are analytically tidy, yet they fail to capture speech time–frequency sparsity: most bins sit near silence while a few harmonic peaks carry high energy. Worse still, an isotropic Gaussian $p(\vec s) \propto \exp(-\|\vec s\|_2^2/2)$ has spherical contours invariant to any orthogonal rotation $\mathbf Q\vec s$, so Gaussian ICA cannot pin down unique source axes.

In the unit-variance Generalized Gaussian Distribution (GGD) $p(x) \propto \exp(-\lvert x/a\rvert^\beta)$, $\beta = 2$ is Gaussian, $\beta = 1$ is Laplace, and $\beta < 1$ (e.g., $\beta = 0.65$) is super-Gaussian with a sharper peak at zero and heavier tails (Figure 180b). Its star-shaped contours break rotational ambiguity. Separation and tracking chapters rely on four specialized priors ([Chapter 8 §8.3–§8.4](08_speech-separation.md#sec-8-3), [Chapter 9](09_source-tracking.md), [Chapter 15](15_target-extraction-diarization.md)):

- **Super-Gaussian spherical Laplace prior**: $p(\vec s) \propto \exp(-\|\vec s\|_2/\sigma)$ couples all frequency bins of one speaker via the broadband Euclidean norm, letting AuxIVA resolve frequency permutation ambiguity.
- **Complex Angular Central Gaussian (cACG)**: Defined on unit-normalized observations $\tilde{\vec z} = \vec z / \|\vec z\|_2$, $p(\tilde{\vec z}; \mathbf B) = \frac{(M-1)!}{2\pi^M\det\mathbf B}(\tilde{\vec z}^H\mathbf B^{-1}\tilde{\vec z})^{-M}$ strips out amplitude swings to retain pure directional signatures for cACGMM / GSS clustering.
- **Bernoulli and Poisson count models**: Per-frame activity or detection uses **Bernoulli** $\mathrm{Bern}(p)$ (mean $p$, variance $p(1-p)$); bursty speaker arrivals or clutter false alarms per frame use **Poisson** $\mathrm{Pois}(\lambda)$ (mean and variance both $\lambda$).
- **Discrete Markov chains and stationary occupancy**: A first-order homogeneous chain obeys $P(q_t = j \mid q_{t-1} = i, q_{t-2}, \ldots) = P_{ij}$ with row-stochastic $\mathbf P \in \mathbb{R}^{K\times K}$ ($P_{ij} \ge 0$, rows summing to $1$). Distributions evolve via $\vec\pi_t^\top = \vec\pi_{t-1}^\top\mathbf P$, solving:

$$\begin{aligned}
\sum_{j=1}^K P_{ij} &= 1\quad(P_{ij}\ge 0),\qquad
\vec\pi_\infty^\top\mathbf P = \vec\pi_\infty^\top,\\
\pi_{t,j} &= \sum_{i=1}^K \pi_{t-1,i} P_{ij}.
\end{aligned}\tag{18-13}$$

Check a $2\times 2$ active/silent toy chain with $P_{12} = 0.2$ (stay active $0.8$) and $P_{21} = 0.3$ (stay silent $0.7$):

$$\mathbf P = \begin{bmatrix}0.8 & 0.2\\ 0.3 & 0.7\end{bmatrix}.$$

Detailed balance $0.2\pi_1 = 0.3\pi_2$ with $\pi_1 + \pi_2 = 1$ yields stationary occupancy $\vec\pi_\infty = [0.6, 0.4]^\top$ (Chapter 9 IMM tracking blends constant-velocity and maneuvering models identically).

**(3) Nonlinear Kalman Filters (EKF / UKF), Particle Propagation (PF), and RFS / PHD Intensity**

Transforming a Gaussian range–bearing uncertainty $(r, \theta)$ into Cartesian $(x, y) = (r\cos\theta, r\sin\theta)$—or measuring nonlinear $\operatorname{atan2}$ bearings—bends the ellipse into a banana-shaped crescent (Figure 180c). Three progressive filters handle this nonlinearity ([Chapter 9 §9.2–§9.3](09_source-tracking.md#sec-9-2)):

- **Extended Kalman Filter (EKF)**: Linearizes locally around the mean via first-order Jacobians; cheap to run, but under wide bearing uncertainty its tangent ellipse drifts off the true curved mean.
- **Unscented Kalman Filter (UKF)**: Places deterministic Cholesky sigma points along covariance axes, propagates them through the exact nonlinearity, and rebuilds mean and covariance—typically matching second-order accuracy without analytic Jacobians.
- **Particle Filter (PF) and Effective Sample Size (ESS)**: Approximates curved or multimodal posteriors with $N_p$ normalized weighted particles $\{\vec s_t^{(i)}, w_t^{(i)}\}$ ($w_t^{(i)} \ge 0$, $\sum_{i=1}^{N_p} w_t^{(i)} = 1$) while tracking $N_{\mathrm{eff}} = 1/\sum_{i=1}^{N_p}(w_t^{(i)})^2 \in [1, N_p]$. Three equal particles $[1/3, 1/3, 1/3]$ give $N_{\mathrm{eff}} = 3$, whereas degenerate weights $[0.90, 0.05, 0.05]$ drop to $N_{\mathrm{eff}} = 1/0.815 \approx 1.23$, triggering resampling.
- **Circular wrapping, vMF density, and RFS / PHD intensity**: Azimuth wraps at $\pm 180^\circ$, so naive subtraction misreads $+179^\circ$ vs. $-179^\circ$ as $358^\circ$ instead of $2^\circ$; always wrap via Eq. (18-14) into $[-180^\circ, 180^\circ)$ (mapping $-180^\circ \mapsto +180^\circ$ for $(-180^\circ, 180^\circ]$). Unit-sphere concentration uses **von Mises–Fisher (vMF)** $p(\vec u; \vec\mu, \kappa) \propto e^{\kappa\vec\mu^\top\vec u}$. For time-varying speaker counts, the **Probability Hypothesis Density (PHD)** intensity $D_t(\vec x) \ge 0$ integrates over region $A$ to the **expected target count** (each point source contributing a Dirac mass $\delta(\vec x - \vec x_k)$):

$$\begin{aligned}
\operatorname{wrap}_{180}(\Delta\theta) &= \bigl((\Delta\theta + 180^\circ)\bmod 360^\circ\bigr) - 180^\circ,\\
N_{\mathrm{eff}} &= \frac{1}{\sum_{i=1}^{N_p} \bigl(w_t^{(i)}\bigr)^2},\\
\mathbb{E}\bigl[\lvert X_t \cap A\rvert\bigr] &= \int_A D_t(\vec x)\,\mathrm{d}\vec x.
\end{aligned}\tag{18-14}$$

<a name="sec-18-5-3"></a>

#### 18.5.3 Permutation-Invariant Hungarian Optimal Assignment

**(4) Combinatorial Assignment, Strong Duality, and Full $3\times 3$ Hungarian Hand Walkthrough**

In multi-speaker PIT training ([Chapter 8 §8.1](08_speech-separation.md#sec-8-1)), DER evaluation ([Chapter 15 §15.4](15_target-extraction-diarization.md#sec-15-4)), and GNN track association ([Chapter 9 §9.3](09_source-tracking.md#sec-9-3)), given a $K\times K$ cost matrix $\mathbf C = [C_{ij}]$ (1-based indices $1 \le i, j \le K$; subtract $1$ for Python 0-based arrays), we seek the minimum-cost bijection $\pi \in \mathcal S_K$ among all $K!$ permutations. Its linear-programming relaxation and dual potentials $(\vec u, \vec v) \in \mathbb{R}^K \times \mathbb{R}^K$ obey **strong duality**:

$$\begin{aligned}
&\min_{\pi \in \mathcal S_K}\sum_{i=1}^K C_{i,\pi(i)}\\
&\quad = \max_{\vec u, \vec v \in \mathbb{R}^K}\left(\sum_{i=1}^K u_i + \sum_{j=1}^K v_j\right)\\
&\quad\text{s.t.}\quad u_i + v_j \le C_{ij}\quad(\forall\,i, j).
\end{aligned}\tag{18-15}$$

Why do dual potentials certify global optimality? For any dual pair with non-negative reduced costs $\tilde C_{ij} = C_{ij} - u_i - v_j \ge 0$, every permutation satisfies $\sum_i C_{i,\pi(i)} = \sum_i u_i + \sum_j v_j + \sum_i \tilde C_{i,\pi(i)} \ge \sum_i u_i + \sum_j v_j$. Selecting $K$ independent edges that all sit on **zero reduced costs** ($\tilde C_{i,\pi(i)} = 0$) closes the duality gap to zero, proving global optimality.

The **Hungarian (Kuhn–Munkres) algorithm** terminates in at most $O(K^3)$ operations. Work through all four stages (row reduction → column reduction → minimum line cover → $\delta$-augmentation) on a $3\times 3$ cost matrix:

$$\mathbf C = \begin{bmatrix}2 & 4 & 7\\ 3 & 9 & 8\\ 8 & 4 & 5\end{bmatrix}.$$

A greedy pass grabs $C_{11} = 2$, then $C_{32} = 4$, and gets stuck with $C_{23} = 8$ (total cost $14$). The Hungarian algorithm solves it cleanly in four steps:

1. **Row reduction**: Subtract each row minimum $\vec u^{(0)} = [2, 3, 4]^\top$ to obtain $\tilde{\mathbf C}^{(1)}$.
2. **Column reduction**: Subtract each column minimum $\vec v^{(0)} = [0, 0, 1]^\top$ to obtain $\tilde{\mathbf C}^{(2)}$:

   $$\tilde{\mathbf C}^{(1)} = \begin{bmatrix}0 & 2 & 5\\ 0 & 6 & 5\\ 4 & 0 & 1\end{bmatrix}
   \;\longrightarrow\;
   \tilde{\mathbf C}^{(2)} = \begin{bmatrix}0 & 2 & 4\\ 0 & 6 & 4\\ 4 & 0 & 0\end{bmatrix}.$$

3. **Minimum line cover**: Zeros sit at $(1,1), (2,1), (3,2), (3,3)$. Because rows $1$ and $2$ both share column $1$, only $2$ independent zeros exist; just **2 lines** (Column 1 and Row 3, $< 3$) cover all zeros, so augmentation is needed.
4. **Dual shift by $\delta$ and augmentation**: The smallest uncovered entry inside rows $\{1, 2\}$, columns $\{2, 3\}$ is $\delta = 2$ at $(1, 2)$. Adding $\delta = 2$ to uncovered rows $u_1, u_2$ and subtracting $2$ from covered column $v_1$ gives $\vec u = [4, 5, 4]^\top$ and $\vec v = [-2, 0, 1]^\top$. Checking $\tilde C_{ij} = C_{ij} - u_i - v_j$ shows exactly how all four cell categories shift: entries in uncovered rows and uncovered columns decrease by $\delta$; entries covered by a single row line or a single column line stay unchanged; and entries at doubly covered row–column intersections (here $(3, 1)$) increase by $\delta$:

   $$\tilde{\mathbf C}^{(3)} = \mathbf C - \bigl(\vec u\vec 1^\top + \vec 1\vec v^\top\bigr)
   = \begin{bmatrix}0 & 0 & 2\\ 0 & 4 & 2\\ 6 & 0 & 0\end{bmatrix} \ge \mathbf 0.$$

   This update guarantees finite termination: because $\delta > 0$ is the minimum uncovered entry, every reduced cost remains non-negative while at least one new zero appears in the uncovered submatrix; meanwhile all existing matched zeros lie on singly covered lines and remain intact. Thus each shift strictly enlarges the zero-edge reachable set, producing an augmenting path that raises the maximum matching size by at least $1$ after at most $K$ shifts. Over a $K\times K$ matrix, at most $K$ augmentation rounds of $O(K^2)$ work each guarantee convergence to a zero-gap optimum in $O(K^3)$ time. Returning to our example, the new zero at $(1, 2)$ unlocks $3$ independent zeros $(1\mapsto 2,\ 2\mapsto 1,\ 3\mapsto 3)$ with primal cost $4 + 3 + 5 = 12$ and dual sum $(4+5+4) + (-2+0+1) = 12$ (zero duality gap, saving $2$ over greedy; see [E00-15](00_math-foundations.md#e00-15) for an independent $3\times 3$ certificate).

![Figure 180 Advanced statistics and assignment overview: divergences, heavy tails, nonlinear filtering, and Hungarian matching](../figures_en/fig180_is_div_heavy_tail_hungarian.png)

When reading Figure 180, match each panel to one core statistical tool in this section:

- **Panel (a) L2 vs. KL vs. Itakura–Saito divergence**: Against estimated power $\hat v$ (true $v = 1$), IS divergence rises steeply for under-estimation ($\hat v < 1$), protecting weak high-frequency speech bins that Euclidean distance neglects.
- **Panel (b) Gaussian vs. heavy-tailed speech**: At unit variance $\sigma^2 = 1$, Laplace ($\beta = 1$) and super-Gaussian GGD ($\beta = 0.65$) exhibit sharper zero peaks and heavier tails than Gaussian ($\beta = 2$), breaking rotational ambiguity in ICA/AuxIVA.
- **Panel (c) Nonlinear propagation (EKF / UKF / PF)**: On a polar-to-Cartesian crescent cloud, the EKF linearized ellipse drifts off-center, the UKF sigma-point ellipse better tracks mean and spread, and PF particles capture the full curved posterior.
- **Panel (d) $3\times 3$ Hungarian optimal assignment**: Green boxes highlight the optimal mapping $(1\mapsto 2,\ 2\mapsto 1,\ 3\mapsto 3)$ with cost $2+2+3 = 7$, while dashed red boxes show the greedy trap grabbing $C_{11} = 1$ and paying $C_{22} = 8$ (cost $12$).

<a name="sec-18-5-4"></a>

#### 18.5.4 Statistical Confidence Intervals, Mahalanobis $\chi^2$ Gating, and Multiple-Testing Correction

**(5) Statistical Gating, Confidence Bounds, and Graph / Distributed Convergence Tools**

Outlier rejection in tracking ([Chapter 9 §9.2](09_source-tracking.md#sec-9-2)) and system-level acceptance testing ([Chapter 11 §11.5](11_selection-guide.md#sec-11-5)) require more than single point estimates; four statistical tools provide rigorous bounds, followed at the end of this subsection by two graph-theoretic spanning-tree and spectral-radius convergence tools for wireless distributed arrays:

1. **Mahalanobis distance and $\chi^2_m$ gating (NIS)**: Whitening a Kalman innovation $\vec\nu_t \sim \mathcal N(\vec 0, \mathbf S_t)$ ($\vec\nu_t \in \mathbb{R}^m$) via $\tilde{\vec\nu}_t = \mathbf S_t^{-1/2}\vec\nu_t \sim \mathcal N(\vec 0, \mathbf I_m)$ ([Chapter 0 §0.2.5](00_math-foundations.md#sec-0-2-5)) turns its squared norm into the **squared Mahalanobis distance** (Normalized Innovation Squared, NIS) $d_t^2 = \vec\nu_t^\top\mathbf S_t^{-1}\vec\nu_t = \sum_{i=1}^m \tilde\nu_{t,i}^2$, which follows a **chi-squared $\chi^2_m$** distribution. Setting a $95\%$ gate ($3.84$ for $m = 1$, $5.99$ for $m = 2$, $7.81$ for $m = 3$) rejects observations with $d_t^2 > \gamma_G$; note that even under a perfectly calibrated model, a $95\%$ gate still rejects roughly $5\%$ of valid observations.
2. **Exact zero-failure binomial upper bound**: Across $n$ independent Bernoulli trials with $k = 0$ failures and true failure rate $p$, observing zero failures has probability $(1 - p)^n$. Solving $(1 - p_U)^n = \alpha$ gives the one-sided $(1-\alpha)$ exact upper bound $p_U = 1 - \alpha^{1/n}$. Guaranteeing $p < 1\%$ at $95\%$ confidence requires $1 - 0.05^{1/n} < 0.01$: $n = 298$ leaves $p_U = 1.00024\%$ (still above $1\%$), so at least $n = 299$ clean passes are required ($0.99691\%$).
3. **Wilson score confidence interval**: For general failures $k \ge 0$ ($\hat p = k/n$), let $z = \Phi^{-1}(1 - \alpha/2)$ denote the two-sided standard normal quantile (for instance, $z \approx 1.96$ for $95\%$ confidence and $z \approx 2.58$ for $99\%$ confidence). The naive Wald interval $\hat p \pm z\sqrt{\hat p(1-\hat p)/n}$ collapses to zero width $[0, 0]$ at $k = 0$. The **Wilson score interval** retains the unknown true variance $p(1-p)/n$, rearranging $\frac{(\hat p - p)^2}{p(1-p)/n} = z^2$ into the quadratic $(1 + \frac{z^2}{n})p^2 - (2\hat p + \frac{z^2}{n})p + \hat p^2 = 0$ and solving by the quadratic formula (for $k = 0, n = 20, z = 1.96$, giving $[0, 16.1\%]$). Because Wilson is still a normal approximation, strict finite-sample sign-off uses exact binomial bounds.
4. **Bonferroni multiple-testing correction**: When testing $K$ acceptance criteria simultaneously, let $E_i$ be a false positive on metric $i$. By **Boole's union bound** $P\!\bigl(\bigcup_{i=1}^K E_i\bigr) \le \sum_{i=1}^K P(E_i)$, tightening each individual level to $\alpha_i = \alpha / K$ bounds the family-wise error rate (FWER) by $\alpha$ without assuming independence among metrics:

$$\begin{aligned}
d_t^2 &= \vec\nu_t^\top\mathbf S_t^{-1}\vec\nu_t \sim \chi^2_m,\\
p_U(k=0) &= 1 - \alpha^{1/n},\\
P\!\left(\bigcup_{i=1}^K E_i\right) &\le \sum_{i=1}^K P(E_i),\\
p_{\mathrm{Wilson}} &= \frac{1}{1 + z^2/n}\Biggl(\hat p + \frac{z^2}{2n}\\
&\quad \pm z\sqrt{\frac{\hat p(1-\hat p)}{n} + \frac{z^2}{4n^2}}\Biggr).
\end{aligned}\tag{18-16}$$

Wireless distributed arrays ([Chapter 13 §13.10–§13.11](13_distributed-enhancement.md#sec-13-10)) pair these tools with two **graph-theoretic and iterative-convergence criteria**:

- **Spanning trees and acyclic aggregation**: Pruning a connected $U$-node communication graph $\mathcal G = (\mathcal V, \mathcal E)$ to an acyclic **spanning tree** ($U - 1$ edges) guarantees a unique path between every node pair. Summing compressed signals along tree subbranches (TI-DANSE) prevents loop echo and double-counting.
- **Spectral radius and damped relaxation**: A linear error recursion $\vec e^{(t+1)} = \mathbf M\vec e^{(t)}$ converges to zero from any initial point if and only if its **spectral radius** obeys $\rho(\mathbf M) \triangleq \max_i\lvert\lambda_i(\mathbf M)\rvert < 1$. On the positive-definite matrix $\mathbf A = \begin{bmatrix}1 & 0.6 & 0.6\\ 0.6 & 1 & 0.6\\ 0.6 & 0.6 & 1\end{bmatrix}$ (eigenvalues $2.2, 0.4, 0.4 > 0$), undamped simultaneous Jacobi $\mathbf M_{\mathrm J} = \mathbf I - \mathbf A$ has eigenvalues $-1.2, 0.6, 0.6$ ($\rho = 1.2 > 1$, diverging), whereas damped relaxation $\mathbf M_{\mathrm{damp}} = 0.5\mathbf I + 0.5\mathbf M_{\mathrm J}$ pulls eigenvalues to $-0.1, 0.8, 0.8$ ($\rho = 0.8 < 1$, converging)—explaining why simultaneous DANSE needs relaxation damping or sequential block updates.

---

<a name="sec-18-6"></a>

### 18.6 Special Functions, Rigid-Sphere Boundaries, and Spherical Harmonics

<a name="sec-18-6-1"></a>

#### 18.6.1 Cylindrical Bessel Functions $J_n(x)$, 2D Ring Diffuse Coherence, and Jacobi–Anger Expansion

When ambient noise arrives uniformly only inside the horizontal plane ($\vartheta = \pi/2$, $\alpha \in [0, 2\pi)$)—such as street traffic or crowd chatter at ear height—let $d_{\parallel}=\sqrt{(x_1-x_2)^2+(y_1-y_2)^2}$ be the length of the microphone baseline projected onto that plane. For a nonzero projection, measure azimuth from the projected baseline. The spherical average collapses to the ring average $\gamma_{\mathrm{2D}}(f) = \frac{1}{2\pi}\int_0^{2\pi} e^{\mathrm{j}\kappa d_{\parallel}\cos\alpha}\,\mathrm{d}\alpha$, which is the zeroth-order **cylindrical Bessel function of the first kind** $J_0(\kappa d_{\parallel})$. With microphones at equal height, $d_{\parallel}$ is their physical spacing. A vertical baseline has $d_{\parallel}=0$, so every horizontal arrival has zero phase difference and the coherence is $1$.

For any non-negative integer order $n \in \mathbb{Z}_{\ge 0}$, $J_n(x)$ is defined by its convergent power series, integral representation, and three-term recurrence (negative orders satisfy $J_{-n}(x) = (-1)^n J_n(x)$):

$$\begin{aligned}
J_n(x) &= \sum_{m=0}^{\infty}\frac{(-1)^m}{m!(n+m)!}\left(\frac{x}{2}\right)^{2m+n}\\
&= \frac{1}{\pi}\int_0^\pi \cos(n\alpha - x\sin\alpha)\,\mathrm{d}\alpha,\\
J_{n-1}(x) + J_{n+1}(x) &= \frac{2n}{x}J_n(x).
\end{aligned}\tag{18-17}$$

Expanding the first few terms of the zeroth-order series gives $J_0(x) = 1 - \frac{x^2}{4} + \frac{x^4}{64} - \cdots$: it starts at $1$ at the origin and then oscillates around zero like a slowly decaying cosine. Note the distinct first zeros: $J_0(x)$ first vanishes at $x \approx 2.4048$, noticeably earlier than the 3D $\operatorname{sinc}$ zero at $\pi \approx 3.1416$, so 2D and 3D diffuse models are not interchangeable.

Next examine a plane wave $f(\phi) = e^{\mathrm{j}\kappa r\cos\phi}$ ($\phi = \alpha - \alpha_s$) sampled around a circle of radius $r$. Expanding this smooth $2\pi$-periodic function in a Fourier series $\sum_{m=-\infty}^{\infty} c_m e^{\mathrm{j}m\phi}$ and substituting $\phi = \beta - \pi/2$ into $c_m = \frac{1}{2\pi}\int_{-\pi}^{\pi} e^{\mathrm{j}\kappa r\cos\phi}e^{-\mathrm{j}m\phi}\,\mathrm{d}\phi$ gives $\cos\phi = \sin\beta$ and $e^{-\mathrm{j}m\phi} = \mathrm{j}^m e^{-\mathrm{j}m\beta}$, turning the integral into Eq. (18-17):

$$c_m = \frac{\mathrm{j}^m}{2\pi}\int_{-\pi}^{\pi} e^{\mathrm{j}(\kappa r\sin\beta - m\beta)}\,\mathrm{d}\beta = \mathrm{j}^m J_m(\kappa r).$$

This yields the **Jacobi–Anger plane-wave expansion** used in circular eigenbeamforming:

$$e^{\mathrm{j}\kappa r\cos(\alpha - \alpha_s)}
= \sum_{m=-\infty}^{\infty}\mathrm{j}^m\,J_m(\kappa r)\,e^{\mathrm{j}m(\alpha - \alpha_s)}.\tag{18-18}$$

Above modal order $\lvert m\rvert > \lceil e\kappa r / 2\rceil$, $\lvert J_m(\kappa r)\rvert$ decays super-exponentially, allowing accurate finite-order circular harmonic truncation.

<a name="sec-18-6-2"></a>

#### 18.6.2 Helmholtz Equation, Spherical Bessel/Hankel Functions, and Rigid-Sphere Null Elimination

Small-amplitude sound pressure $p(\vec r, t)$ in air satisfies the linear wave equation $\nabla^2 p - \frac{1}{c^2}\frac{\partial^2 p}{\partial t^2} = 0$, with $\nabla^2 = \frac{\partial^2}{\partial x^2} + \frac{\partial^2}{\partial y^2} + \frac{\partial^2}{\partial z^2}$. Substituting a time-harmonic factor $p(\vec r, t) = p(\vec r)e^{+\mathrm{j}\omega t}$ ($\omega = 2\pi f = \kappa c$) brings down $-\omega^2$ and yields the frequency-domain **Helmholtz equation** $(\nabla^2 + \kappa^2)p(\vec r) = 0$.

Separating variables $p(r, \vartheta, \alpha) = R_l(r)Y_l^m(\vartheta, \alpha)$ in spherical coordinates $(r, \vartheta, \alpha)$ (throughout this book we uniformly denote spherical Bessel and spherical harmonic order by $l \ge 0$, consistent with Chapters 5 and 14 and Appendix A) assigns eigenvalue $-l(l+1)$ to the angular part—much like the squared wavenumber $k_n^2$ on a vibrating string, it measures how rapidly the spherical standing pattern oscillates across angle, with higher order $l$ packing more nodal lines on the sphere and raising the radial centrifugal barrier $l(l+1)/r^2$—and isolates the radial ODE:

$$\begin{aligned}
&\frac{\mathrm{d}}{\mathrm{d}r}\!\left(r^2\frac{\mathrm{d}R_l}{\mathrm{d}r}\right)\\
&\quad + \bigl[\kappa^2 r^2 - l(l+1)\bigr]R_l(r) = 0.
\end{aligned}$$

Its two linearly independent radial solutions are the **spherical Bessel function of the first kind** $j_l(x) = \sqrt{\frac{\pi}{2x}}J_{l+1/2}(x)$ (finite at the origin, representing free-space standing waves formed by superposed arrivals) and the **second kind** $y_l(x)$ (singular at the origin). Just as Euler's formula combines sine and cosine into a complex traveling wave, pairing $j_l$ with $-\mathrm{j}y_l$ builds the outgoing traveling wave—the **spherical Hankel function of the second kind** $h_l^{(2)}(x) = j_l(x) - \mathrm{j}y_l(x)$, which models the scattered sound radiating outward after hitting a rigid sphere:

$$\begin{aligned}
&\biggl[\frac{1}{r^2}\frac{\partial}{\partial r}\!\left(r^2\frac{\partial}{\partial r}\right)\\
&\quad + \frac{1}{r^2\sin\vartheta}\frac{\partial}{\partial\vartheta}\!\left(\sin\vartheta\frac{\partial}{\partial\vartheta}\right)\\
&\quad + \frac{1}{r^2\sin^2\vartheta}\frac{\partial^2}{\partial\alpha^2} + \kappa^2\biggr] p = 0,\\
&j_0(x) = \frac{\sin x}{x},\qquad y_0(x) = -\frac{\cos x}{x},\\
&j_1(x) = \frac{\sin x}{x^2} - \frac{\cos x}{x},\qquad
y_1(x) = -\frac{\cos x}{x^2} - \frac{\sin x}{x}.
\end{aligned}\tag{18-19}$$

Verify directly why zeroth-order $h_0^{(2)}(\kappa r)$ represents an **outgoing spherical wave** under $e^{+\mathrm{j}\omega t}$: substituting $j_0$ and $y_0$ yields:

$$\begin{aligned}
h_0^{(2)}(\kappa r)\,e^{+\mathrm{j}\omega t}
&= \frac{\sin(\kappa r) + \mathrm{j}\cos(\kappa r)}{\kappa r}\,e^{+\mathrm{j}\omega t}\\
&= \frac{\mathrm{j}}{\kappa r}\,e^{+\mathrm{j}(\omega t - \kappa r)},
\end{aligned}$$

whose constant-phase spheres $\omega t - \kappa r = \text{const}$ expand outward at $r = c t$ while amplitude decays as $1/r$.

> **Convention Warning: Time Factor $e^{+\mathrm{j}\omega t}$ and Spherical Hankel Kind**
>
> Array signal processing texts (including this book, Rafaely 2019, and Williams 1999) use the engineering time factor **$e^{+\mathrm{j}\omega t}$**, so an outgoing phase $e^{+\mathrm{j}(\omega t - \kappa r)}$ requires the **spherical Hankel function of the second kind** $h_l^{(2)}(\kappa r) = j_l(\kappa r) - \mathrm{j}y_l(\kappa r)$ and incident plane-wave factor $e^{+\mathrm{j}\kappa\vec u_s^\top\vec r}$. Physics and classical acoustics references (such as Morse & Ingard and some Ambisonics papers) instead use **$e^{-\mathrm{j}\omega t}$**, where outgoing waves use the **first kind** $h_l^{(1)}(\kappa r) = j_l(\kappa r) + \mathrm{j}y_l(\kappa r)$ and plane waves carry $e^{-\mathrm{j}\kappa\vec u_s^\top\vec r}$. The two conventions are complex conjugates; plugging $h_l^{(1)}$ into an $e^{+\mathrm{j}\omega t}$ derivation turns scattered outgoing waves into unphysical incoming waves and flips radial equalization phase.

**Spherical Bessel Wronskian Identity and Physical Intuition for Rigid-Sphere Null Elimination**

On an open sphere, a radial null suppresses one spherical harmonic mode. Consider a unit-amplitude plane wave. Its pressure magnitude is $1$ at every point on the sphere. At $\kappa R=\pi$ its spherical average vanishes because $j_0(\pi)=0$, while its first-order radial factor is still $j_1(\pi)=1/\pi$. On a rigid sphere, the scattered field must enforce zero normal particle velocity at the surface. The following calculation shows that the resulting radial response of each mode has no exact zero at positive real frequencies. Inverting a small response can still amplify measurement noise.

Now prove this rigorously via the Wronskian. Differentiating $j_0(x)$ and $y_0(x)$ by the quotient rule gives $j_0'(x) = \frac{x\cos x - \sin x}{x^2}$ and $y_0'(x) = \frac{x\sin x + \cos x}{x^2}$, confirming the zeroth-order Wronskian:

$$\begin{aligned}
W\{j_0, y_0\}(x) &= j_0(x)y_0'(x) - j_0'(x)y_0(x)\\
&= \frac{\sin x(x\sin x+\cos x) + \cos x(x\cos x-\sin x)}{x^3}\\
&= \frac{x(\sin^2 x + \cos^2 x)}{x^3} = \frac{1}{x^2}.
\end{aligned}$$

For arbitrary order $l \ge 0$, prove **Abel's identity**: the spherical Bessel ODE reads $(x^2 f')' + [x^2 - l(l+1)]f = 0$. Multiplying the $y_l$ ODE by $j_l$, subtracting the $j_l$ ODE times $y_l$, and canceling $[x^2 - l(l+1)]j_l y_l$ leaves:

$$\begin{aligned}
&j_l(x^2 y_l')' - y_l(x^2 j_l')'\\
&\quad = \frac{\mathrm{d}}{\mathrm{d}x}\Bigl(x^2\bigl(j_l y_l' - j_l' y_l\bigr)\Bigr)\\
&\quad = \frac{\mathrm{d}}{\mathrm{d}x}\bigl(x^2 W\{j_l, y_l\}(x)\bigr) = 0.
\end{aligned}$$

Thus $x^2 W\{j_l, y_l\}(x)$ is constant in $x$; checking large-argument asymptotics $j_l(x) \sim \frac{\sin(x - l\pi/2)}{x}$ and $y_l(x) \sim -\frac{\cos(x - l\pi/2)}{x}$ fixes the constant to $1$, proving $W\{j_l, y_l\}(x) = 1/x^2$ for all $l \ge 0$.

Now derive the rigid-sphere radial modal weight ([Chapter 5 §5.8](05_beamforming.md#sec-5-8), [Chapter 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2)): an open sphere contains only the incident mode $b_l^{\mathrm{open}}(\kappa R) = 4\pi\mathrm{j}^l j_l(\kappa R)$, vanishing wherever $j_l(\kappa R) = 0$.

For a rigid sphere, the total radial field adds an outgoing scattered wave $R_l(\kappa r) = j_l(\kappa r) + c_l h_l^{(2)}(\kappa r)$. Enforcing zero normal velocity $\left.\frac{\mathrm{d}R_l}{\mathrm{d}r}\right|_{r=R} = 0$ gives $j_l'(\kappa R) + c_l h_l^{(2)\prime}(\kappa R) = 0$, solving $c_l = -\frac{j_l'(\kappa R)}{h_l^{(2)\prime}(\kappa R)}$; combining over a common denominator collapses the numerator directly to the Wronskian:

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

Because $j_l'(x)$ and $-y_l'(x)$ share no positive real zeros, the denominator never vanishes and the numerator remains fixed at $4\pi$. The Wronskian identity proves this in one line by contradiction: if some positive real $x_0 > 0$ satisfied both $j_l'(x_0) = 0$ and $y_l'(x_0) = 0$, substituting them into $W\{j_l, y_l\}(x_0) = j_l(x_0)y_l'(x_0) - j_l'(x_0)y_l(x_0)$ would yield $0$, contradicting $W\{j_l, y_l\}(x_0) = 1/x_0^2 > 0$. Checking $\kappa R = \pi$ for $l = 0$: $j_0'(\pi) = -\frac{1}{\pi}$ and $y_0'(\pi) = -\frac{1}{\pi^2}$ yield $h_0^{(2)\prime}(\pi) = -\frac{1}{\pi} + \mathrm{j}\frac{1}{\pi^2}$ of modulus $\frac{1}{\pi}\sqrt{1 + 1/\pi^2}$, so Eq. (18-20) gives:

$$\begin{aligned}
\bigl\lvert b_0^{\mathrm{rigid}}(\pi)\bigr\rvert
&= \frac{4\pi}{\pi^2 \cdot \frac{1}{\pi}\sqrt{1 + 1/\pi^2}}\\
&= \frac{4\pi}{\sqrt{\pi^2 + 1}} \approx 3.8116,
\end{aligned}$$

whereas the open sphere collapses to machine zero ($4.90 \times 10^{-16}$; see exercise [E00-16](00_math-foundations.md#e00-16)). The table below contrasts all four spatial acoustic kernels:

| Physical Field / Array Structure | Geometric Symmetry Assumption | Core Special-Function Expression | First Null or Characteristic Boundary |
|---|---|---|---|
| 3D isotropic spherical diffuse field | Uniform independent waves over $4\pi$ sr | $\frac{\sin(\kappa d)}{\kappa d} = \operatorname{sinc}\!\left(\frac{2fd}{c}\right)$ | $\kappa d = \pi$ (spacing $d = \lambda/2$) |
| 2D horizontal ring diffuse field | Uniform independent waves over $2\pi$ ring | $J_0(\kappa d_{\parallel}) = J_0\!\left(\frac{2\pi fd_{\parallel}}{c}\right)$ | $\kappa d_{\parallel} \approx 2.4048$ (earlier than 3D $\operatorname{sinc}$) |
| Open-sphere array radial mode | Free-field sampling without scattering | $b_l^{\mathrm{open}}(\kappa R) = 4\pi\mathrm{j}^l j_l(\kappa R)$ | $l = 0$ hits standing-wave null at $\kappa R = \pi$ |
| Rigid-sphere array radial mode | Zero normal velocity hard-sphere boundary | $\lvert b_l^{\mathrm{rigid}}(\kappa R)\rvert = \frac{4\pi}{(\kappa R)^2\lvert h_l^{(2)\prime}(\kappa R)\rvert}$ | Strictly zero-free on positive real axis (Wronskian) |

<a name="sec-18-6-3"></a>

#### 18.6.3 Legendre Polynomials, Real/Complex Spherical Harmonics, and Gauss–Legendre Quadrature

**Intuition bridge: spherical harmonics as "Fourier series on the 3D sphere"**. Any periodic pattern on a 1D circle splits into harmonics $e^{\mathrm{j}m\alpha}$; similarly, any directional sound field on the 3D unit sphere $S^2$ splits into mutually orthogonal directional patterns—**spherical harmonics** $Y_l^m(\vartheta, \alpha)$. Here **order $l = 0, 1, 2, \ldots$** sets spatial angular resolution ($l = 0$ omnidirectional, $l = 1$ three orthogonal dipoles, $l = 2$ five quadrupoles; higher $l$ means sharper beams), while **degree $m \in \{-l, \ldots, +l\}$** distinguishes the $2l + 1$ orthogonal orientations within order $l$.

The angular part of Eq. (18-19) yields the **Legendre polynomials** $P_l(x)$ on $x = \cos\vartheta \in [-1, 1]$: $P_0(x) = 1$, $P_1(x) = x$, $P_2(x) = \frac{1}{2}(3x^2 - 1)$, satisfying Bonnet's recurrence $(l+1)P_{l+1}(x) = (2l+1)xP_l(x) - lP_{l-1}(x)$, parity $P_l(-x) = (-1)^l P_l(x)$, and interval orthogonality $\int_{-1}^1 P_k(x)P_l(x)\,\mathrm{d}x = \frac{2}{2l+1}\delta_{kl}$. Including the Condon–Shortley phase defines the **associated Legendre functions** $P_l^m(x) = (-1)^m(1-x^2)^{m/2}\frac{\mathrm{d}^m}{\mathrm{d}x^m}P_l(x)$ ($0 \le m \le l$).

Together they construct the **complex spherical harmonics** $Y_l^m(\vartheta, \alpha)$ satisfying unit-sphere orthonormality:

$$\begin{aligned}
&\int_0^{2\pi}\!\!\int_0^\pi Y_l^m(\vartheta, \alpha)\,\bigl(Y_{l'}^{m'}(\vartheta, \alpha)\bigr)^*\\
&\qquad \times \sin\vartheta\,\mathrm{d}\vartheta\,\mathrm{d}\alpha
= \delta_{ll'}\delta_{mm'},
\end{aligned}$$

with negative degree $Y_l^{-\lvert m\rvert} = (-1)^{\lvert m\rvert}(Y_l^{\lvert m\rvert})^*$, obeying the **spherical harmonic addition theorem**:

$$\begin{aligned}
Y_l^m(\vartheta, \alpha)
&= \sqrt{\frac{2l+1}{4\pi}\frac{(l-m)!}{(l+m)!}}\,P_l^m(\cos\vartheta)\\
&\quad \times e^{\mathrm{j}m\alpha}\quad(m \ge 0),\\
&\sum_{m=-l}^{l} Y_l^m(\vartheta_1, \alpha_1)\bigl(Y_l^m(\vartheta_2, \alpha_2)\bigr)^*\\
&\quad = \frac{2l+1}{4\pi}\,P_l\bigl(\vec u_1^\top\vec u_2\bigr).
\end{aligned}\tag{18-21}$$

Hand-check the addition theorem at $l = 1$: plugging $Y_0^0 = \frac{1}{\sqrt{4\pi}}$, $Y_1^0 = \sqrt{\frac{3}{4\pi}}\cos\vartheta$, and $Y_1^{\pm 1} = \mp\sqrt{\frac{3}{8\pi}}\sin\vartheta e^{\pm\mathrm{j}\alpha}$ into the $m = -1, 0, +1$ sum gives:

$$\begin{aligned}
&\sum_{m=-1}^1 Y_1^m(\Omega_1)\bigl(Y_1^m(\Omega_2)\bigr)^*\\
&\quad = \frac{3}{4\pi}\cos\vartheta_1\cos\vartheta_2\\
&\qquad + \frac{3}{8\pi}\sin\vartheta_1\sin\vartheta_2\bigl(e^{\mathrm{j}(\alpha_1-\alpha_2)} + e^{-\mathrm{j}(\alpha_1-\alpha_2)}\bigr)\\
&\quad = \frac{3}{4\pi}\bigl(\cos\vartheta_1\cos\vartheta_2 + \sin\vartheta_1\sin\vartheta_2\cos(\alpha_1 - \alpha_2)\bigr)\\
&\quad = \frac{3}{4\pi}P_1(\vec u_1^\top\vec u_2).
\end{aligned}$$

Because the result depends solely on the cosine of the inter-direction angle and is rotation-invariant, applying real per-order modal weights in the SH domain synthesizes an axisymmetric beam steerable toward any 3D direction (such as `max-rE` decoding in [Chapter 14 §14.4](14_spatial-wearable-arrays.md#sec-14-4) and [E14-14](14_spatial-wearable-arrays.md#e14-14)).

**Two-Step Bridge: 3D Spherical Jacobi–Anger Plane-Wave Expansion**

Combining Legendre orthogonality with Eq. (18-21) directly establishes the open-sphere modal factor $b_l^{\mathrm{open}}(\kappa r) = 4\pi\mathrm{j}^l j_l(\kappa r)$ used in §18.6.2. Let $\vec u_s$ (angle $\Omega_s$) be the arrival direction and $\vec r = r\vec u_r$ (angle $\Omega_r$) the observation point, with $\cos\gamma = \vec u_s^\top\vec u_r$:

1. **Expand the plane wave in Legendre polynomials**: Projecting $e^{\mathrm{j}\kappa r x}$ ($x = \cos\gamma \in [-1, 1]$) onto $P_l(x)$ with normalization $\frac{2l+1}{2}$ and the integral identity $\frac{1}{2}\int_{-1}^{1} e^{\mathrm{j}z x}P_l(x)\,\mathrm{d}x = \mathrm{j}^l j_l(z)$ (direct integration at $l = 0$ gives $\frac{\sin z}{z} = j_0(z)$; integration by parts at $l = 1$ gives $\mathrm{j}(\frac{\sin z}{z^2} - \frac{\cos z}{z}) = \mathrm{j}j_1(z)$) yields Rayleigh's expansion $e^{\mathrm{j}\kappa r\cos\gamma} = \sum_{l=0}^{\infty}(2l+1)\,\mathrm{j}^l j_l(\kappa r)\,P_l(\cos\gamma)$.
2. **Substitute the addition theorem (Eq. (18-21))**: Replacing $(2l+1)P_l(\vec u_r^\top\vec u_s) = 4\pi\sum_{m=-l}^{l} Y_l^m(\Omega_r)\bigl(Y_l^m(\Omega_s)\bigr)^*$ produces the **3D spherical Jacobi–Anger expansion**:

$$\begin{aligned}
e^{\mathrm{j}\kappa\vec u_s^\top\vec r}
&= \sum_{l=0}^{\infty}(2l+1)\,\mathrm{j}^l\,j_l(\kappa r)\,P_l\bigl(\vec u_r^\top\vec u_s\bigr)\\
&= \sum_{l=0}^{\infty}\sum_{m=-l}^{l}\underbrace{4\pi\mathrm{j}^l\,j_l(\kappa r)}_{b_l^{\mathrm{open}}(\kappa r)}\,Y_l^m(\Omega_r)\bigl(Y_l^m(\Omega_s)\bigr)^*.
\end{aligned}$$

**Real Spherical Harmonics and Ambisonics Standards (ACN / SN3D / N3D, [Chapter 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2))**

Spatial-audio pipelines recombine $Y_l^{\pm m}$ into real-valued spherical harmonics ordered by $\mathrm{ACN} = l^2 + l + m$ (Nachbar et al. 2011; Zotter & Frank 2019). Watch three interoperability conventions:

1. **Condon–Shortley phase**: AmbiX omits the $(-1)^m$ phase in Eq. (18-21) so all first-order dipoles $(Y, Z, X)$ carry positive signs; when converting from `scipy.special.sph_harm_y`, flip signs for odd $m$.
2. **Local coordinate frame**: AmbiX channels $(W, Y, Z, X)$ use the listener-local vector $\vec u_{\mathrm{AmbiX}} = [n_{x,\mathrm{AmbiX}}, n_{y,\mathrm{AmbiX}}, n_{z,\mathrm{AmbiX}}]^\top$ from Eq. (18-1) ($+x$ forward, $+y$ left, $+z$ up), bridged to our default book frame by $(u_y, -u_x, u_z)$.
3. **Normalization scale**: SN3D attains exact unit spherical peak only for first-order FOA ($l \le 1$); for higher-order HOA ($l \ge 2$) peaks stay $\le 1$ (e.g., $\sqrt{3}/2 \approx 0.866$ for $l = 2, m = \pm 1, \pm 2$).

Comparing the three first-order FOA normalizations:

| ACN Index | $(l, m)$ & Channel | SN3D (AmbiX; FOA peak $= 1$, HOA $\le 1$) | N3D (unit spherical RMS, $\sqrt{2l+1}\cdot\text{SN3D}$) | Orthonormal Basis ($\frac{1}{\sqrt{4\pi}}\cdot\text{N3D}$) |
|---|---|---|---|---|
| 0 | $(0, 0)$ Omni $W$ | $1$ | $1$ | $1/\sqrt{4\pi}$ |
| 1 | $(1, -1)$ Dipole $Y$ | $n_{y,\mathrm{AmbiX}}$ | $\sqrt{3}\,n_{y,\mathrm{AmbiX}}$ | $\sqrt{3/(4\pi)}\,n_{y,\mathrm{AmbiX}}$ |
| 2 | $(1, 0)$ Dipole $Z$ | $n_{z,\mathrm{AmbiX}}$ | $\sqrt{3}\,n_{z,\mathrm{AmbiX}}$ | $\sqrt{3/(4\pi)}\,n_{z,\mathrm{AmbiX}}$ |
| 3 | $(1, +1)$ Dipole $X$ | $n_{x,\mathrm{AmbiX}}$ | $\sqrt{3}\,n_{x,\mathrm{AmbiX}}$ | $\sqrt{3/(4\pi)}\,n_{x,\mathrm{AmbiX}}$ |

The last two columns also explain why the radial modal weights in [Chapter 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2) drop the leading $4\pi$: because $Y_{l,m}^{\mathrm{N3D}} = \sqrt{4\pi}\,Y_{l,m}^{\mathrm{ortho}}$, replacing the conjugate pair $Y_l^m(\Omega_r)\bigl(Y_l^m(\Omega_s)\bigr)^*$ in the 3D spherical Jacobi–Anger expansion with N3D (or matching order-scaled SN3D) harmonics multiplies two factors of $\sqrt{4\pi}$ that absorb the $4\pi$ factor inside $b_l(\kappa r)$, leaving Chapter 14's spherical-mean convention naturally normalized to $b_0^{\mathrm{rigid}}(0) = 1$.

**Gauss–Legendre Numerical Quadrature**

To integrate colatitude functions on $[-1, 1]$ via $\int_{-1}^1 f(x)\,\mathrm{d}x \approx \sum_{q=1}^Q w_q f(x_q)$, placing the $Q$ nodes $x_q$ at the real roots of $P_Q(x)$ with interpolatory positive weights $w_q$ achieves exactness up to polynomial degree **$2Q - 1$**. The proof takes three steps:

1. Divide any polynomial $f(x)$ of degree $\le 2Q - 1$ by $P_Q(x)$ to write $f(x) = q(x)P_Q(x) + r(x)$, where both quotient $q(x)$ and remainder $r(x)$ have degree $\le Q - 1$.
2. Expand $q(x)$ in $\{P_0, \ldots, P_{Q-1}\}$; Legendre orthogonality forces $\int_{-1}^1 q(x)P_Q(x)\,\mathrm{d}x = 0$, leaving $\int_{-1}^1 f(x)\,\mathrm{d}x = \int_{-1}^1 r(x)\,\mathrm{d}x$.
3. At every root node $P_Q(x_q) = 0$, so the quadrature sum collapses to $\sum_{q=1}^Q w_q r(x_q)$, which is exact because $Q$-point interpolatory quadrature integrates all polynomials of degree $\le Q - 1$ identically.

Accordingly, exercise [E00-16](00_math-foundations.md#e00-16) needs just $Q = 5$ nodes to integrate every polynomial up to degree $9$ with zero truncation error (covering all pairwise products of $P_0$–$P_3$ up to degree $6$).

![Figure 89 Low-order real spherical harmonics and spherical Bessel radial-null comparison](../figures_en/fig89_spherical_harmonics_bessel.png)

Compare the two panels of Figure 89 directly with §18.6.2–§18.6.3:

- **Panel (a) Low-order real spherical harmonic directivity slices ($l = 0, 1, 2$)**: In-phase positive blue lobes ($+$) and inverted-phase red lobes ($-$) visualize the omnidirectional $W$, orthogonal first-order dipoles $X, Y, Z$, and second-order quadrupole $Y_2^0$ behind Eq. (18-21) and Ambisonics encoding.
- **Panel (b) Open-sphere Bessel nulls vs. rigid-sphere zero-free protection**: Against dimensionless frequency $\kappa R = 2\pi fR/c$, the open-sphere zeroth mode $j_0(\kappa R)$ (solid blue) crosses zero right at $\kappa R = \pi$ (open circle blind spot), and $j_1, j_2$ also vanish periodically; meanwhile the rigid-sphere normalized amplitude $\lvert b_0^{\mathrm{rigid}}\rvert/(4\pi)$ (bold maroon), protected by the Wronskian identity Eq. (18-20), stays near $0.30$ at $\kappa R = \pi$ (exact $3.8116/(4\pi) \approx 0.3033$) and remains smoothly nonzero across the entire axis.

**Two-Way Companion Exercise Index (Chapter 0 `[★★★ Specialized]` Problems)**

Each major toolkit in this appendix pairs one-to-one with a `[★★★ Specialized]` pure-NumPy exercise in [Chapter 0 §0.6.3](00_math-foundations.md#sec-0-6-3) so readers can verify every derivation numerically:

| Chapter 0 Exercise | Core Numerical Verification | Matching Appendix C Section | Supported Chapters |
|---|---|---|---|
| [E00-02](00_math-foundations.md#e00-02) | $\mathrm{SO}(3)$ non-commutativity, passive transpose inverse, and rigid-body mapping | [§18.1.2](#sec-18-1-2)–[§18.1.3](#sec-18-1-3) | Chapter 9 §9.4, Chapter 14 §14.3 |
| [E00-10](00_math-foundations.md#e00-10) | Column-major $\operatorname{vec}(\mathbf A\mathbf X\mathbf B)$, Kronecker spectral laws, and Khatri–Rao coarray | [§18.3.3](#sec-18-3-3) (Fig. 179a) | Chapter 3 §3.3, Chapter 12 §12.7 |
| [E00-12](00_math-foundations.md#e00-12) | NNLS KKT complementary slackness and smooth-$\ell_1$ MM/IRLS monotonic descent | [§18.4.2](#sec-18-4-2), [§18.4.4](#sec-18-4-4) (Figs. 121, 122) | Chapter 7 §7.2, Chapter 12 §12.5 |
| [E00-15](00_math-foundations.md#e00-15) | $3\times 3$ permutation-invariant cost, greedy trap, and Hungarian dual certificate | [§18.5.3](#sec-18-5-3) (Fig. 180d) | Chapter 8 §8.1, Chapter 9 §9.3, Chapter 15 §15.4 |
| [E00-16](00_math-foundations.md#e00-16) | Cylindrical/spherical Bessel recurrence, Legendre orthogonality, and SH addition theorem | [§18.6.1](#sec-18-6-1)–[§18.6.3](#sec-18-6-3) (Fig. 89) | Chapter 5 §5.8, Chapter 14 §14.2 |

With these tools in place, the monograph's complete mathematical toolbox—from elementary 3D geometry to spherical special functions, and from complex linear algebra to convex optimization and statistical inference—is now at hand. When studying the extended special topics in Chapters 12–15 or deriving production array algorithms, cross-check this appendix alongside the [Chapter 0 §0.6.1 Mathematical Dependency Map](00_math-foundations.md#sec-0-6-1), the [Chapter 0 §0.6.3 Sixteen Runnable Exercises](00_math-foundations.md#sec-0-6-3), and the [Appendix A Master Symbol Table](16_appendix-symbols-math.md) as needed.

---

> 📄 Page Info: 7 figures | [Back to Overview](00_overview.md)
