🌐 [简体中文](../chapters/18_appendix-advanced-math.md) ｜ **English**

> Appendix C · Previous: [Appendix B Learning Roadmap & Troubleshooting](17_appendix-guide.md) | Core Prerequisite: [Chapter 0 Core Mathematical Foundations](00_math-foundations.md) | [Overview](00_overview.md)

---

## Appendix C: Advanced Mathematical Rescue Cards (Gate 3 On-Demand Reference)

This appendix organizes the textbook's **Gate 3** advanced mathematical tools by **"chapter bottleneck → instant rescue card."** It underpins Special Topics I–IV (Chapters 12–15) plus advanced main-track subsections, and links one-to-one with the 18 standalone cards (`card-m01`–`card-m18`) in the **[Layer 2 Unified Math Toolbox](../deep-dives_en/math-toolbox.md#card-m13)**. On a first pass, use [Chapter 0](00_math-foundations.md) to work through Chapters 1–11. Whenever an advanced derivation blocks you, jump directly via the lookup table below:

| Chapter Bottleneck | Appendix C Rescue Section | Layer 2 Math Toolbox Cards | Paired Exercises |
|---|---|---|---|
| **Ch. 1–2**: Complex inner products, projection, SI-SDR, 3D diffuse $\operatorname{sinc}$ | See [Chapter 0](00_math-foundations.md) & [Appendix A](16_appendix-symbols-math.md) | [`M-01`](../deep-dives_en/math-toolbox.md#card-m01), [`M-02`](../deep-dives_en/math-toolbox.md#card-m02), [`M-12`](../deep-dives_en/math-toolbox.md#card-m12) | `E00-01`–`06` |
| **Ch. 3 (§3.1, §3.3)**: Coarray Khatri–Rao, Vandermonde, cylindrical Bessel | [§18.3.3](#sec-18-3-3), [§18.6.1](#sec-18-6-1) | [`M-05`](../deep-dives_en/math-toolbox.md#card-m05), [`M-07`](../deep-dives_en/math-toolbox.md#card-m07), [`M-16`](../deep-dives_en/math-toolbox.md#card-m16) | [E00-10](00_math-foundations.md#e00-10) |
| **Ch. 4 (§4.6–§4.8)**: Root-MUSIC, TLS-ESPRIT, subspace perturbation, $\ell_1$ shrinkage, CRLB | [§18.2.2](#sec-18-2-2), [§18.3.1](#sec-18-3-1), [§18.4.3](#sec-18-4-3) | [`M-03`](../deep-dives_en/math-toolbox.md#card-m03), [`M-09`](../deep-dives_en/math-toolbox.md#card-m09), [`M-10`](../deep-dives_en/math-toolbox.md#card-m10), [`M-15`](../deep-dives_en/math-toolbox.md#card-m15) | [E00-08](00_math-foundations.md#e00-08) |
| **Ch. 5 (§5.3, §5.8–§5.9)**: SOCP/SDP robust BF, GEV, spherical harmonics, rigid sphere & differentiable adjoint | [§18.1.1](#sec-18-1-1), [§18.4.2–§18.4.3](#sec-18-4-2), [§18.6.2–§18.6.3](#sec-18-6-2) (Eq. (18-22)) | [`M-06`](../deep-dives_en/math-toolbox.md#card-m06), [`M-08`](../deep-dives_en/math-toolbox.md#card-m08), [`M-15`](../deep-dives_en/math-toolbox.md#card-m15), [`M-16`](../deep-dives_en/math-toolbox.md#card-m16) | [E00-16](00_math-foundations.md#e00-16) |
| **Ch. 6–7 (§6.6, §7.2, §7.6)**: Polyphase Noble identities, Bézout MINT, MM/IRLS, matrix calculus & OT-CFM | [§18.2.2](#sec-18-2-2), [§18.2.4](#sec-18-2-4), [§18.3.2](#sec-18-3-2), [§18.4.1](#sec-18-4-1), [§18.4.4](#sec-18-4-4), [§18.6.3](#sec-18-6-3) (Eq. (18-23)) | [`M-04`](../deep-dives_en/math-toolbox.md#card-m04), [`M-14`](../deep-dives_en/math-toolbox.md#card-m14), [`M-15`](../deep-dives_en/math-toolbox.md#card-m15) | [E00-12](00_math-foundations.md#e00-12) |
| **Ch. 8 (§8.1, §8.3–§8.6)**: EM/ELBO, IS-NMF, heavy-tail priors, PIT Hungarian & flow-matching equivalence | [§18.4.1](#sec-18-4-1), [§18.5.1–§18.5.3](#sec-18-5-1), [§18.6.3](#sec-18-6-3) (Eq. (18-23)) | [`M-17`](../deep-dives_en/math-toolbox.md#card-m17) | [E00-15](00_math-foundations.md#e00-15) |
| **Ch. 9 (§9.2–§9.4)**: $\mathrm{SO}(3)$/SLERP, EKF/UKF/PF/vMF/PHD, $\chi^2$ gating, assignment | [§18.1.2–§18.1.3](#sec-18-1-2), [§18.5.2–§18.5.4](#sec-18-5-2) | [`M-11`](../deep-dives_en/math-toolbox.md#card-m11), [`M-13`](../deep-dives_en/math-toolbox.md#card-m13), [`M-17`](../deep-dives_en/math-toolbox.md#card-m17), [`M-18`](../deep-dives_en/math-toolbox.md#card-m18) | [E00-02](00_math-foundations.md#e00-02), [E00-15](00_math-foundations.md#e00-15) |
| **Ch. 10–11 (§10.2, §11.5)**: Fractional-delay droop, polyphase decimation, binomial/Wilson, Bonferroni | [§18.2.3–§18.2.4](#sec-18-2-3), [§18.4.2](#sec-18-4-2), [§18.5.4](#sec-18-5-4) | [`M-14`](../deep-dives_en/math-toolbox.md#card-m14), [`M-18`](../deep-dives_en/math-toolbox.md#card-m18) | — |
| **Ch. 12 (Topic I Imaging)**: NNLS KKT, projected Gauss–Seidel, CMF Khatri–Rao, SDP | [§18.3.3](#sec-18-3-3), [§18.4.2–§18.4.3](#sec-18-4-2) | [`M-07`](../deep-dives_en/math-toolbox.md#card-m07), [`M-15`](../deep-dives_en/math-toolbox.md#card-m15) | [E00-10](00_math-foundations.md#e00-10), [E00-12](00_math-foundations.md#e00-12) |
| **Ch. 13 (Topic II Distributed)**: Spanning-tree acyclic fusion, spectral-radius convergence, damping | [§18.3.4](#sec-18-3-4) | [`M-06`](../deep-dives_en/math-toolbox.md#card-m06), [`M-18`](../deep-dives_en/math-toolbox.md#card-m18) | — |
| **Ch. 14 (Topic III Wearables)**: AmbiX frame bridge, SLERP, MagLS, rigid-sphere SH & Wigner-D recursion | [§18.1](#sec-18-1), [§18.4.3](#sec-18-4-3), [§18.6.2–§18.6.3](#sec-18-6-2) (Eq. (18-24)) | [`M-13`](../deep-dives_en/math-toolbox.md#card-m13), [`M-15`](../deep-dives_en/math-toolbox.md#card-m15), [`M-16`](../deep-dives_en/math-toolbox.md#card-m16) | [E00-01](00_math-foundations.md#e00-01), [E00-16](00_math-foundations.md#e00-16) |
| **Ch. 15 (Topic IV TSE / Diarization)**: Hungarian optimal assignment (DER), non-Gaussian models | [§18.5.2–§18.5.3](#sec-18-5-2) | [`M-17`](../deep-dives_en/math-toolbox.md#card-m17) | [E00-15](00_math-foundations.md#e00-15) |

> **Scope and Reproducibility Note**: This appendix includes 7 mechanism figures (Figs. 119, 117, 179, 121, 122, 180, and 89). All numerical checks share pure NumPy kernels and CLI entry points with [Chapter 0](00_math-foundations.md) (see [§0.6.3](00_math-foundations.md#sec-0-6-3)), and classic references live in [§0.6.2](00_math-foundations.md#sec-0-6-2).

---

<a name="sec-18-1"></a>

### 18.1 Multi-Frame 3D Coordinates, SO(3) Rigid Rotations, and Unit Quaternions

<a name="sec-18-1-1"></a>

#### 18.1.1 Four-Frame Spatial Coordinate Bridge

Spherical-harmonic beamforming ([Ch. 5 §5.8](05_beamforming.md#sec-5-8)) and spatial audio libraries ([Ch. 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2)) disagree on which axis faces forward and whether azimuth runs clockwise or counterclockwise. To stop left-right mirror bugs, this table maps all four 3D frames used across the book:

| Coordinate Frame | Chapters & Standards | Cartesian Basis | Azimuth Zero & Sign | Elevation / Polar Angle |
|---|---|---|---|---|
| Right-handed Cartesian $(x,y,z)$ | Book-wide Euclidean inner-product basis | Mic positions $\vec r_m$, source $\vec p = r\vec u$ | — | — |
| Book planar array frame $(\theta_{\mathrm{book}}, \phi_{\mathrm{el}}, r)$ | Ch. 2–13 default | Line array along $x$, broadside $+y$, up $+z$ | $\theta_{\mathrm{book}}$ **clockwise** from $+y$ to $+x$ | $\phi_{\mathrm{el}} \in [-90^\circ, +90^\circ]$ up from horizontal |
| Same-basis spherical polar $(\alpha, \vartheta, r)$ | Ch. 5 §5.8 & §18.6 | Identical $(x,y,z)$ basis | $\alpha \in (-\pi, \pi]$ **counterclockwise** from $+x$ to $+y$ | Colatitude $\vartheta \in [0, \pi]$ down from zenith $+z$ |
| Listener-local AmbiX / AES69 (`SOFA`) | [Ch. 3 §3.1.1](03_array-geometry.md#sec-3-1-1) & [Ch. 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2) | Front $+x_{\mathrm{AmbiX}}$, left $+y_{\mathrm{AmbiX}}$, up $+z_{\mathrm{AmbiX}}$ | **Counterclockwise** from $+x_{\mathrm{AmbiX}}$ to $+y_{\mathrm{AmbiX}}$ | Elevation up from horizontal |

AES69 (`SOFA`) names its spherical fields `(azimuth, elevation, radius)` with default `ListenerView = [1, 0, 0]` ($+x_{\mathrm{AmbiX}}$), `ListenerUp = [0, 0, 1]` ($+z_{\mathrm{AmbiX}}$), and left along $+y_{\mathrm{AmbiX}}$. To avoid colliding with book elevation $\phi_{\mathrm{el}}$, we write SOFA angles as $(\phi_{\mathrm{SOFA}}, \delta_{\mathrm{SOFA}})$ and label this frame $\mathrm{AmbiX}$ (distinct from Ch. 9 array-local $\vec u_{\mathrm{A}}$).

Align listener-front $+x_{\mathrm{AmbiX}}$ with book broadside $+y$ and head-up $+z_{\mathrm{AmbiX}}$ with $+z$. Then listener-left $+y_{\mathrm{AmbiX}}$ points along book $-x$, yielding the Cartesian axis bridge $(x_{\mathrm{AmbiX}}, y_{\mathrm{AmbiX}}, z_{\mathrm{AmbiX}}) = (y, -x, z)$.

Reversing clockwise $\theta_{\mathrm{book}}$ to counterclockwise gives $\phi_{\mathrm{SOFA}} = -\theta_{\mathrm{book}}$. Measuring $\alpha$ counterclockwise from $+x$ is complementary to clockwise $\theta_{\mathrm{book}}$ from $+y$, so $\alpha = 90^\circ - \theta_{\mathrm{book}}$ and colatitude $\vartheta = 90^\circ - \phi_{\mathrm{el}}$. The closed-form four-frame bridge reads:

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

Fold $\alpha$ and $\phi_{\mathrm{SOFA}}$ modulo $360^\circ$ into $(-180^\circ, 180^\circ]$. Recover them from Cartesian coordinates via $\alpha = \operatorname{atan2}(y, x)$ and $\phi_{\mathrm{SOFA}} = \operatorname{atan2}(y_{\mathrm{AmbiX}}, x_{\mathrm{AmbiX}}) = \operatorname{atan2}(-x, y)$.

**Hand check (four-frame round-trip)**: Take the point $\theta_{\mathrm{book}} = 60^\circ, \phi_{\mathrm{el}} = 30^\circ, r = 2.0\ \mathrm{m}$ from [Ch. 0 §0.2.1](00_math-foundations.md#sec-0-2-1), where $\vec p = [1.5,\ 0.87\ (\sqrt{3}/2),\ 1.0]^\top\ \mathrm{m}$. Eq. (18-1) yields $\alpha = 30^\circ$, $\vartheta = 60^\circ$, $\phi_{\mathrm{SOFA}} = -60^\circ$, and $\delta_{\mathrm{SOFA}} = +30^\circ$:

$$\begin{aligned}
\vec p_{\mathrm{AmbiX}} &= \begin{bmatrix}y\\ -x\\ z\end{bmatrix}
= \begin{bmatrix}\sqrt{3}/2\\ -1.5\\ 1.0\end{bmatrix}\ \mathrm{m}
\approx \begin{bmatrix}0.87\\ -1.5\\ 1.0\end{bmatrix}\ \mathrm{m},\\
\vec p_{\mathrm{SOFA}} &= 2\bigl[\cos 30^\circ\cos(-60^\circ),\ \cos 30^\circ\sin(-60^\circ),\ \sin 30^\circ\bigr]^\top\\
&= \left[\frac{\sqrt{3}}{2},\ -\frac{3}{2},\ 1\right]^\top = \vec p_{\mathrm{AmbiX}}.
\end{aligned}$$

Both paths match exactly (second numerical test in [E00-01](00_math-foundations.md#e00-01)).

<a name="sec-18-1-2"></a>

#### 18.1.2 SO(3) Rotation Matrices and Gimbal Lock

In $\mathbf R\vec v = v_1\vec r_1 + v_2\vec r_2 + v_3\vec r_3$, **column $j$ of $\mathbf R$ is the rotated image of basis axis $\vec e_j$**. A rigid 3D rotation preserves all lengths and angles without mirror reflection, requiring orthogonality $\mathbf R^\top\mathbf R = \mathbf I_3$ and right-handed orientation $\det\mathbf R = +1$. All such $3\times 3$ real matrices form the **3D special orthogonal group $\mathrm{SO}(3)$**.

Applying the right-hand rule to each axis explains why $\sin\beta$ flips signs in $\mathbf R_y(\beta)$ relative to $\mathbf R_z$ and $\mathbf R_x$:

- **Yaw $\alpha$ around $+z$**: Fingers curl $+x \to +y$, mapping $\vec e_x \mapsto [\cos\alpha, \sin\alpha, 0]^\top$, $\vec e_y \mapsto [-\sin\alpha, \cos\alpha, 0]^\top$, and fixing $\vec e_z$.
- **Pitch $\beta$ around $+y$**: Because $\vec e_z \times \vec e_x = +\vec e_y$, fingers curl **$+z \to +x$**. Thus $\vec e_z \mapsto [\sin\beta, 0, \cos\beta]^\top$ ($+\sin\beta$ in column 3) while $\vec e_x$ tilts toward $-z$, giving $\vec e_x \mapsto [\cos\beta, 0, -\sin\beta]^\top$ ($-\sin\beta$ in column 1).
- **Roll $\gamma$ around $+x$**: Fingers curl $+y \to +z$, mapping $\vec e_y \mapsto [0, \cos\gamma, \sin\gamma]^\top$ and $\vec e_z \mapsto [0, -\sin\gamma, \cos\gamma]^\top$.

Stacking the three rotated basis vectors as columns yields the elementary rotation matrices:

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

Every matrix satisfies $\det\mathbf R = 1$, preserves norms ($\|\mathbf R\vec v\|_2^2 = \|\vec v\|_2^2$), and inverts by transpose ($\mathbf R^{-1} = \mathbf R^\top$). Two engineering pitfalls deserve constant care:

- **Finite 3D rotations do not commute**: Acting on $\vec e_y = [0,1,0]^\top$, $\mathbf R_z(90^\circ)\mathbf R_x(90^\circ)\vec e_y = [0,0,1]^\top$, whereas reversing order yields $\mathbf R_x(90^\circ)\mathbf R_z(90^\circ)\vec e_y = [-1,0,0]^\top$ (see [E00-02](00_math-foundations.md#e00-02)).
- **Active rotation vs. passive frame change are transposes**: When a wearer's head rotates by $\mathbf R_{\mathrm{head}}$ relative to the room, a static world source $\vec v_{\mathrm{world}}$ appears in the head frame at $\mathbf R_{\mathrm{head}}^\top\vec v_{\mathrm{world}}$; dropping the transpose swings the audio image twice as far in the wrong direction.

**Proof of gimbal lock**: Substitute $\beta = 90^\circ$ ($\cos 90^\circ = 0, \sin 90^\circ = 1$) into Euler composition $\mathbf R_z(\alpha)\mathbf R_y(\beta)\mathbf R_x(\gamma)$:

$$\begin{aligned}
\mathbf R_z(\alpha)\mathbf R_y(90^\circ)\mathbf R_x(\gamma)
&= \begin{bmatrix}\cos\alpha & -\sin\alpha & 0\\ \sin\alpha & \cos\alpha & 0\\ 0 & 0 & 1\end{bmatrix}
\begin{bmatrix}0 & \sin\gamma & \cos\gamma\\ 0 & \cos\gamma & -\sin\gamma\\ -1 & 0 & 0\end{bmatrix}\\
&= \begin{bmatrix}
0 & -\sin(\alpha-\gamma) & \cos(\alpha-\gamma)\\
0 & \cos(\alpha-\gamma) & \sin(\alpha-\gamma)\\
-1 & 0 & 0
\end{bmatrix}.
\end{aligned}$$

Independent yaw $\alpha$ and roll $\gamma$ collapse into one difference angle $(\alpha-\gamma)$, aligning two rotation axes and losing one degree of freedom. Linearly blending rotation matrices $(1-t)\mathbf R_0 + t\mathbf R_1$ also breaks orthogonality and leaves $\mathrm{SO}(3)$.

<a name="sec-18-1-3"></a>

#### 18.1.3 Unit Quaternions, Rodrigues Formula, and SLERP Interpolation

Just as unit complex numbers $e^{\mathrm{j}\phi}$ rotate 2D vectors without singularities ([Ch. 0 §0.2.2](00_math-foundations.md#sec-0-2-2)), **unit quaternions** extend to three anticommuting imaginary units ($\mathrm{i}^2 = \mathrm{j}^2 = \mathrm{k}^2 = \mathrm{i}\mathrm{j}\mathrm{k} = -1$) to represent a right-handed rotation of angle $\phi$ around unit axis $\vec k\in\mathbb R^3$:

$$\mathbf q = \begin{bmatrix}q_w\\ \vec q_v\end{bmatrix}
= \begin{bmatrix}\cos(\phi/2)\\ \sin(\phi/2)\,\vec k\end{bmatrix}\in\mathbb{R}^4,\qquad
\|\mathbf q\|_2^2 = q_w^2 + \|\vec q_v\|_2^2 = 1.$$

Let $[\vec v]_\times$ denote the skew-symmetric cross-product matrix ($[\vec v]_\times\vec u = \vec v\times\vec u$). To avoid colliding with Kronecker $\otimes$, this book writes the **Hamilton product** as $\circ_{\mathrm H}$:

$$\begin{aligned}
[\vec v]_\times &= \begin{bmatrix}0 & -v_z & v_y\\ v_z & 0 & -v_x\\ -v_y & v_x & 0\end{bmatrix},\\
\mathbf q_2 \circ_{\mathrm H} \mathbf q_1
&= \begin{bmatrix}
q_{w,2}q_{w,1} - \vec q_{v,2}^\top\vec q_{v,1}\\
q_{w,2}\vec q_{v,1} + q_{w,1}\vec q_{v,2} + \vec q_{v,2}\times\vec q_{v,1}
\end{bmatrix},\\
\mathbf R(\mathbf q) &= \bigl(q_w^2 - \|\vec q_v\|_2^2\bigr)\mathbf I_3 + 2\vec q_v\vec q_v^\top + 2q_w[\vec q_v]_\times \in \mathrm{SO}(3),\\
\mathbf R(\mathbf q_2 \circ_{\mathrm H} \mathbf q_1) &= \mathbf R(\mathbf q_2)\mathbf R(\mathbf q_1).
\end{aligned}$$

Expanding $(q_{w,2}+x_2\mathrm i+y_2\mathrm j+z_2\mathrm k)(q_{w,1}+x_1\mathrm i+y_1\mathrm j+z_1\mathrm k)$ explains both terms directly: matching imaginary squares flip sign into $-\vec q_{v,2}^\top\vec q_{v,1}$, while mixed anticommuting pairs ($\mathrm{ij}=\mathrm k=-\mathrm{ji}$, etc.) assemble $+\vec q_{v,2}\times\vec q_{v,1}$.

**Why half-angles $\phi/2$ and the sandwich product $\mathbf q\circ_{\mathrm H}\mathbf v\circ_{\mathrm H}\mathbf q^*$?** Embed $\vec v\in\mathbb R^3$ as pure imaginary quaternion $\mathbf v=[0,\vec v^\top]^\top$ with unit conjugate inverse $\mathbf q^*=[q_w,-\vec q_v^\top]^\top$. Left multiplication $\mathbf p=\mathbf q\circ_{\mathrm H}\mathbf v=[-\vec q_v^\top\vec v,\; q_w\vec v+\vec q_v\times\vec v]^\top$ leaks a nonzero scalar part out of 3D space. Right-multiplying by $\mathbf q^*$ cancels the scalar part and doubles the half-angle:

$$\begin{aligned}
v'_w &= (-\vec q_v^\top\vec v)q_w + q_w(\vec v^\top\vec q_v) + \underbrace{(\vec q_v\times\vec v)^\top\vec q_v}_{=\,0} = 0,\\
\vec v' &= (\vec q_v^\top\vec v)\vec q_v + q_w^2\vec v + 2q_w(\vec q_v\times\vec v) + \vec q_v\times(\vec q_v\times\vec v)\\
&= \bigl(q_w^2 - \|\vec q_v\|_2^2\bigr)\vec v + 2(\vec q_v^\top\vec v)\vec q_v + 2q_w(\vec q_v\times\vec v) = \mathbf R(\mathbf q)\vec v.
\end{aligned}$$

The last line uses the BAC-CAB identity $\vec a\times(\vec b\times\vec c)=(\vec a^\top\vec c)\vec b-(\vec a^\top\vec b)\vec c$. Substituting $q_w=\cos(\phi/2)$ and $\vec q_v=\sin(\phi/2)\vec k$ yields the classic **Rodrigues rotation formula**:

$$\vec v' = (\cos\phi)\vec v + (1 - \cos\phi)(\vec k^\top\vec v)\vec k + (\sin\phi)(\vec k\times\vec v).$$

Because $(-\mathbf q)\circ_{\mathrm H}\mathbf v\circ_{\mathrm H}(-\mathbf q)^*=\mathbf q\circ_{\mathrm H}\mathbf v\circ_{\mathrm H}\mathbf q^*$, antipodal quaternions $\mathbf q$ and $-\mathbf q$ form a **double cover** representing the exact same 3D rotation.

**Two-step Gram–Schmidt derivation of SLERP**: For IMU head tracking ([Ch. 9 §9.2.5](09_source-tracking.md#sec-9-2-5), [§9.4](09_source-tracking.md#sec-9-4)) and binaural rendering ([Ch. 14 §14.3](14_spatial-wearable-arrays.md#sec-14-3)), interpolate between $\mathbf q_0$ and $\mathbf q_1$ at constant angular speed ($t\in[0,1]$). First flip $\mathbf q_1\leftarrow -\mathbf q_1$ whenever $\mathbf q_0^\top\mathbf q_1<0$ so $\cos\Omega=\mathbf q_0^\top\mathbf q_1\ge 0$ guarantees the shortest great-circle arc. Form the orthogonal unit basis $\mathbf u_\perp=(\mathbf q_1-(\cos\Omega)\mathbf q_0)/\sin\Omega$ and rotate by $t\Omega$:

$$\begin{aligned}
\operatorname{SLERP}(\mathbf q_0, \mathbf q_1; t)
&= \cos(t\Omega)\mathbf q_0 + \sin(t\Omega)\frac{\mathbf q_1 - (\cos\Omega)\mathbf q_0}{\sin\Omega}\\
&= \frac{\sin\bigl((1-t)\Omega\bigr)}{\sin\Omega}\,\mathbf q_0
+ \frac{\sin(t\Omega)}{\sin\Omega}\,\mathbf q_1\qquad (\cos\Omega = \mathbf q_0^\top\mathbf q_1 \ge 0).
\end{aligned}$$

Fall back to normalized linear interpolation as $\Omega\to 0$ to prevent $0/0$ underflow.

![Figure 119: SO(3) gimbal lock, unit-quaternion double cover, and SLERP great-circle interpolation](../figures_en/fig119_so3_quaternion_slerp_gimbal.png)

Figure 119 contrasts Euler limits against quaternions:

- **Panel (a) $\mathrm{SO}(3)$ gimbal lock at $\beta = 90^\circ$**: Yaw and roll axes align collinearly, collapsing the matrix onto $(\alpha-\gamma)$ and dropping one degree of freedom.
- **Panel (b) Double cover and SLERP arc**: Antipodal $\mathbf q$ and $-\mathbf q$ represent one pose. SLERP travels at constant speed along the shortest great-circle arc, whereas chordal lerp dips inside the sphere and skipping the sign flip takes the long detour.

**Quick hand check**: For $+90^\circ$ yaw around $+z$, $\mathbf q_1=[\frac{\sqrt 2}{2},0,0,\frac{\sqrt 2}{2}]^\top$ reconstructs $\mathbf R_z(90^\circ)$ exactly. Interpolating from identity $\mathbf q_0=[1,0,0,0]^\top$ to $\mathbf q_1$ gives $\Omega=45^\circ$; at $t=0.5$, weight $\frac{\sin 22.5^\circ}{\sin 45^\circ}\approx 0.5412$ produces $[\cos 22.5^\circ,0,0,\sin 22.5^\circ]^\top$ ($\mathbf R_z(45^\circ)$). Using $-\mathbf q_1$ without flipping sign yields $\Omega=135^\circ$ and routes through $-135^\circ$.

Head-mounted IMU pipelines ([Ch. 9 §9.4](09_source-tracking.md#sec-9-4), [Ch. 14 §14.3](14_spatial-wearable-arrays.md#sec-14-3)) apply quaternions in three steps: (1) integrate gyroscope step $\Delta\vec\theta=\vec\omega\Delta t$ via incremental quaternion $\delta\mathbf q$ and re-normalize $\mathbf q_{t+1}=\mathbf q_t\circ_{\mathrm H}\delta\mathbf q$; (2) SLERP between IMU samples to align with STFT frame centers; (3) apply passive transpose $\mathbf R(\mathbf q)^\top$ to transform room sources into the head frame (practice in [E00-02](00_math-foundations.md#e00-02)).

---

<a name="sec-18-2"></a>

### 18.2 Z-Domain Stability, Bézout Coprime Inversion, and Polyphase Filterbanks

<a name="sec-18-2-1"></a>

#### 18.2.1 Unilateral Z-Transform, Unit-Circle Poles/Zeros, and Minimum-Phase Criterion

Read $z^{-1}$ simply as **delaying a discrete sequence by one sample**. The unilateral Z-transform of causal $h[n]$ ($h[n]=0$ for $n<0$) attaches $z^{-n}$ to each tap: $H(z)=\sum_{n=0}^{\infty} h[n]z^{-n}$. Shifting $x[n-1]$ pulls out one factor $z^{-1}$ ($z^{-1}X(z)$), turning causal linear convolution $y=x*h$ into polynomial multiplication $Y(z)=H(z)X(z)$.

This book denotes **discrete digital angular frequency** by $\Omega_{\mathrm{d}}=2\pi f/f_s$ ($\mathrm{rad/sample}$, Rule N7). Evaluating $H(z)$ along the **unit circle** $z=e^{\mathrm{j}\Omega_{\mathrm{d}}}$ yields the DTFT $H(e^{\mathrm{j}\Omega_{\mathrm{d}}})$, with DC at $z=+1$, $f_s/4$ at $z=+\mathrm{j}$, and Nyquist $f_s/2$ at $z=-1$. Discrete phase delay $\tau_p(\Omega_{\mathrm{d}})$ and group delay $\tau_g(\Omega_{\mathrm{d}})$ in Eq. (18-3) have units of **samples** (multiply by $1/f_s$ for seconds).

**FIR, IIR stability, and non-minimum-phase channels**: An $L$-tap FIR polynomial $H(z)=\sum_{k=0}^{L-1} h[k]z^{-k}$ has only zeros and is unconditionally BIBO stable; symmetric taps ($h[L-1-k]=h[k]$) give linear phase and constant group delay $\tau_g=(L-1)/2$ samples. A causal single-pole IIR filter $H(z)=1/(1-pz^{-1})$ has impulse response $h[n]=p^n u[n]$, which is absolutely summable (BIBO stable) if and only if **every pole lies strictly inside the unit circle ($\lvert p_k\rvert<1$)**.

Compare inverting two 2-tap FIR channels:

- **Minimum-phase $H_{\min}(z)=1-0.5z^{-1}$**: Zero at $z_0=0.5$ sits inside the unit circle, so causal inverse $1/(1-0.5z^{-1})$ decays stably as $0.5^n u[n]$.
- **Non-minimum-phase $H_{\mathrm{nmp}}(z)=1-2z^{-1}$**: Zero at $z_0=2$ sits outside the unit circle, so causal inverse $1/(1-2z^{-1})$ blows up exponentially as $2^n u[n]$.

Real room impulse responses almost always contain non-minimum-phase zeros outside the unit circle, blocking exact single-mic causal inversion.

<a name="sec-18-2-2"></a>

#### 18.2.2 Multichannel Bézout Coprimeness Identity

Just as coprime integers $3$ and $5$ satisfy $2(3)+(-1)(5)=1$ whereas $4$ and $6$ share factor $2$ and can never sum to $1$, polynomial **Bézout's identity** rescues multichannel dereverberation. Write $q=z^{-1}$ and express $M$ finite room responses and causal FIR inverses as polynomials in $q$. Whenever the $M$ room polynomials share **no common complex root** (including $q=0$), finite causal FIR inverse filters exist whose convolved sum equals a zero-delay unit impulse:

$$\begin{aligned}
H(z) &= \sum_{n=0}^{\infty} h[n]\,z^{-n},\\
\tau_p(\Omega_{\mathrm{d}}) &= -\frac{\phi(\Omega_{\mathrm{d}})}{\Omega_{\mathrm{d}}},\\
\tau_g(\Omega_{\mathrm{d}}) &= -\frac{\mathrm{d}\phi(\Omega_{\mathrm{d}})}{\mathrm{d}\Omega_{\mathrm{d}}},\\
\sum_{m=1}^{M} H_m(z)\,G_m(z) &= 1.
\end{aligned}\tag{18-3}$$

If all channels share a root $q_0$, the sum evaluates to $0$ at $q_0$ and can never equal $1$. For $H_1(z)=z^{-1}$ and $H_2(z)=z^{-2}$, both share $q=0$, forcing at least 1-sample target delay $q^D$ ($D=1$). Generally, exact target $q^D$ is achievable iff the channels' greatest common divisor divides $q^D$ (see [Miyoshi & Kaneda's original MINT paper](https://www.kanedayyy.jp/asp/pub/sig_ac/MINT1988paper.pdf)).

Three 2-mic 2-tap hand checks (each channel individually non-minimum-phase):

- **Symmetric coprime**: $H_1=1-2z^{-1}$ (zero $+2$) and $H_2=1+2z^{-1}$ (zero $-2$) yield exact inverse $G_1=0.5, G_2=0.5$.
- **Asymmetric coprime**: $H_1=1-2z^{-1}$ and $H_2=1-3z^{-1}$ (zeros $+2, +3$) solve $g_1+g_2=1$ and $2g_1+3g_2=0$, giving $G_1=3, G_2=-2$.
- **Near-common zeros blow up noise**: Moving $H_2$ to $1-2.01z^{-1}$ forces $G_1=201, G_2=-200$, boosting independent sensor noise by $10\log_{10}(201^2+200^2)\approx 49.05\ \mathrm{dB}$. [Chapter 7 §7.6](07_wpe-dereverberation.md#sec-7-6) uses regularization $\varepsilon_{\mathrm{MINT}}$ to tame this gain.

In the time domain, fixed-length FIR channel convolution blocks form a **Sylvester block matrix**; Eq. (18-3) is solvable iff the target impulse lies in its column space ([Ch. 7 §7.6](07_wpe-dereverberation.md#sec-7-6)). In ULA Root-MUSIC ([Ch. 4 §4.6](04_doa-estimation.md#sec-4-6)), true plane-wave bearings correspond to noise-subspace polynomial roots sitting on the unit circle $z_k=e^{+\mathrm{j}\kappa d\sin\theta_k}$, bypassing grid search.

<a name="sec-18-2-3"></a>

#### 18.2.3 Fractional Delay Ideal sinc Kernel and Two-Point Linear Interpolation Roll-Off

Beam alignment and SRO compensation ([Ch. 10 §10.2](10_engineering-practice.md#sec-10-2), [Ch. 13](13_distributed-enhancement.md)) often require non-integer delay $\tau = n_0 + \alpha$ ($\alpha\in(0,1)$). Taking the inverse DTFT of $e^{-\mathrm{j}\Omega_{\mathrm{d}}\tau}$ yields the infinite noncausal **Shannon–Whittaker $\operatorname{sinc}$ kernel** $h_{\mathrm{ideal}}[n]=\operatorname{sinc}(n-\tau)$, using the normalized $\operatorname{sinc}(u)=\sin(\pi u)/(\pi u)$ matching `numpy.sinc`.

Replacing it with cheap **two-point linear interpolation** $y[n]=(1-\alpha)x[n]+\alpha x[n-1]$ gives $H_{\mathrm{lin}}(e^{\mathrm{j}\Omega_{\mathrm{d}}})=(1-\alpha)+\alpha e^{-\mathrm{j}\Omega_{\mathrm{d}}}$. Multiplying by its conjugate and substituting $1-\cos\Omega_{\mathrm{d}}=2\sin^2(\Omega_{\mathrm{d}}/2)$ gives:

$$\begin{aligned}
h_{\mathrm{ideal}}[n] &= \frac{\sin\bigl(\pi(n - \tau)\bigr)}{\pi(n - \tau)} = \operatorname{sinc}(n - \tau),\\
\bigl\lvert H_{\mathrm{lin}}(e^{\mathrm{j}\Omega_{\mathrm{d}}})\bigr\rvert
&= \bigl\lvert (1 - \alpha) + \alpha e^{-\mathrm{j}\Omega_{\mathrm{d}}}\bigr\rvert
= \sqrt{1 - 4\alpha(1 - \alpha)\sin^2\!\left(\frac{\Omega_{\mathrm{d}}}{2}\right)}.
\end{aligned}\tag{18-4}$$

At worst-case half-sample shift $\alpha=0.5$, Eq. (18-4) simplifies to $\lvert\cos(\Omega_{\mathrm{d}}/2)\rvert$, dropping $-3\ \mathrm{dB}$ at $f_s/4$ and hitting zero at Nyquist (see [Appendix B E17-02](17_appendix-guide.md#e17-02)). High-fidelity wideband pipelines truncate the ideal kernel to an odd causal length $L=2P+1$ with window $w[n]$ (Hann, Hamming, or Kaiser): $h_{\mathrm{win}}[n]=w[n]\operatorname{sinc}(n-P-\alpha)$, normalized for unit DC gain, or use Lagrange/Farrow structures when $\alpha$ varies every frame.

<a name="sec-18-2-4"></a>

#### 18.2.4 Multirate Polyphase Decomposition and the Noble Identities

Subband AEC ([Ch. 6 §6.6.1](06_aec.md#sec-6-6-1)) and PDM decimation ([Ch. 10 §10.2](10_engineering-practice.md#sec-10-2)) pair filters with integer decimators $(\downarrow D)$ and upsamplers $(\uparrow U)$ (where upsampling maps $X(z)\to X(z^U)$). Filtering at the high rate before discarding $(D-1)/D$ samples wastes compute. Splitting indices by $m=nD+p$ ($p\in\{0,\ldots,D-1\}$) yields the **$D$-branch Type-1 polyphase decomposition** and **Noble identities**:

$$\begin{aligned}
H(z) &= \sum_{p=0}^{D-1} z^{-p}\,E_p(z^D),\qquad
E_p(z) \triangleq \sum_{n=0}^{\infty} h[nD + p]\,z^{-n},\\
E(z^D) &\longrightarrow (\downarrow D) \;\equiv\; (\downarrow D) \longrightarrow E(z)\quad\text{(decimation),}\\
(\uparrow U) &\longrightarrow E(z^U) \;\equiv\; E(z) \longrightarrow (\uparrow U)\quad\text{(interpolation).}
\end{aligned}$$

Moving $E(z^D)$ past $(\downarrow D)$ keeps the impulse response strictly identical while cutting MAC operations by $D\times$. For a $64$-tap anti-aliasing FIR followed by $D=4$ decimation ($64\ \mathrm{kHz}\to 16\ \mathrm{kHz}$), polyphase restructuring drops compute from $4.096$ to $1.024\ \mathrm{MMAC/s}$ losslessly. Note that polyphase factorization preserves $H(z)$ exactly: weak stopband attenuation above $\pi/D$ will still alias after decimation.

![Figure 117: Z-plane pole-zero geometry and polyphase Noble identities](../figures_en/fig117_zplane_polyphase_geometry.png)

Figure 117 links both parts visually:

- **Panel (a) Z-plane poles and zeros**: Stable causal IIR poles stay inside $\lvert z\rvert=1$; non-minimum-phase room zeros lie outside (solved via multichannel coprime MINT); ideal Root-MUSIC signal roots sit on the unit circle, drifting slightly under finite snapshots.
- **Panel (b) $D=2$ polyphase Noble identity**: Even branch decimates $x[2k]$ directly, while odd branch delays one high-rate sample before decimating $x[2k-1]$, running both half-length subfilters at half rate without altering the overall convolution.

---

<a name="sec-18-3"></a>

### 18.3 Advanced Matrix Tools: Low-Rank Truncation, Block Schur Complements, and Tensor Products

<a name="sec-18-3-1"></a>

#### 18.3.1 Best Low-Rank Approximation (Eckart–Young–Mirsky), TLS, and Subspace Perturbation Bounds

**Eckart–Young–Mirsky Theorem**: Given SVD $\mathbf G=\sum_{i=1}^r \sigma_i\vec u_i\vec v_i^H$ ([Ch. 0 §0.3.3](00_math-foundations.md#sec-0-3-3)), truncating to the top $K<r$ terms $\mathbf G_K=\sum_{i=1}^K \sigma_i\vec u_i\vec v_i^H$ minimizes both Frobenius and spectral errors across all matrices with $\operatorname{rank}(\mathbf B)\le K$:

$$\min_{\operatorname{rank}(\mathbf B)\le K}\|\mathbf G - \mathbf B\|_F^2 = \sum_{i=K+1}^r \sigma_i^2,\qquad
\min_{\operatorname{rank}(\mathbf B)\le K}\|\mathbf G - \mathbf B\|_2 = \sigma_{K+1}.$$

Both lower bounds follow from **Weyl's singular-value interlacing inequality** $\sigma_{i+j-1}(\mathbf X+\mathbf Y)\le\sigma_i(\mathbf X)+\sigma_j(\mathbf Y)$ applied to $\mathbf G=(\mathbf G-\mathbf B)+\mathbf B$ with $\sigma_{K+1}(\mathbf B)=0$. Setting $i=1,j=K+1$ proves $\sigma_{K+1}(\mathbf G)\le\|\mathbf G-\mathbf B\|_2$; summing $(i,K+1)$ over $i=1,\ldots,r-K$ proves the Frobenius bound, and $\mathbf B=\mathbf G_K$ achieves equality (uniquely in Frobenius norm whenever $\sigma_K>\sigma_{K+1}$; spectral norm allows ties, as in $\mathbf G=\operatorname{diag}(3,1)$ with $2\le b\le 4$).

**Total Least Squares (TLS)**: Ordinary least squares assumes noise only in $\vec b$. In TLS-ESPRIT ([Ch. 4 §4.6](04_doa-estimation.md#sec-4-6)), both subarray bases carry finite-snapshot errors, so TLS minimizes joint perturbation $\|\Delta\mathbf A\|_F^2+\|\Delta\vec b\|_2^2$ subject to $(\mathbf A+\Delta\mathbf A)\vec x=\vec b+\Delta\vec b$. Forming augmented matrix $\mathbf C=[\mathbf A,\vec b]\in\mathbb C^{m\times(n+1)}$, Eckart–Young–Mirsky gives best rank-$n$ approximation $\mathbf C_n$ with null vector equal to the last right singular vector $\vec v_{n+1}=[\vec v_{1:n,n+1}^\top,v_{n+1,n+1}]^\top$. Under separation $\sigma_n(\mathbf A)>\sigma_{n+1}(\mathbf C)$, $v_{n+1,n+1}\neq 0$ and the unique TLS solution reads:

$$\hat{\vec x}_{\mathrm{TLS}} = -\frac{1}{v_{n+1,n+1}}\,\vec v_{1:n,\,n+1}.$$

**Hand check**: Perturbing noiseless $\mathbf A_0=[1,2,2]^\top, \vec b_0=[2,4,4]^\top$ ($x_{\mathrm{true}}=2$) into $\mathbf A=[1.4,1.6,2.2]^\top, \vec b=[1.8,4.2,3.9]^\top$ biases OLS down to $\hat x_{\mathrm{OLS}}\approx 1.9038$, whereas SVD of $[\mathbf A,\vec b]$ gives $\vec v_2=[0.8944,-0.4472]^\top$ and exact $\hat x_{\mathrm{TLS}}=2.0000$. Extending to multi-column $\mathbf A\mathbf X\approx\mathbf B$ ($\mathbf A,\mathbf B\in\mathbb C^{m\times K}$) partitions the trailing $K$ right singular vectors into $[\mathbf V_{12}^\top,\mathbf V_{22}^\top]^\top$ and yields $\hat{\mathbf X}_{\mathrm{TLS}}=-\mathbf V_{12}\mathbf V_{22}^{-1}$, the core of TLS-ESPRIT.

**Weyl and Davis–Kahan Perturbation Bounds**: For perturbed Hermitian covariance $\hat{\mathbf R}=\mathbf R+\mathbf E$ with sorted eigenvalues and $K$-dimensional signal bases $\mathbf U_s,\hat{\mathbf U}_s$ (see [Yu, Wang & Samworth, 2015](https://personal.lse.ac.uk/wangt60/publication/DKvariant.pdf)):

$$\bigl\lvert\lambda_i(\hat{\mathbf R}) - \lambda_i(\mathbf R)\bigr\rvert \le \|\mathbf E\|_2,\qquad
\bigl\|\sin\Theta(\hat{\mathbf U}_s, \mathbf U_s)\bigr\|_2 \le \frac{\|\mathbf E\|_2}{\Delta_{\mathrm{gap}}},$$

where $\Delta_{\mathrm{gap}}=\lambda_K(\mathbf R)-\lambda_{K+1}(\hat{\mathbf R})>0$. Wide eigengap $\mathbf R=\operatorname{diag}(5,1)$ under off-diagonal $E_{12}=0.5$ tilts only $\sin\Theta=0.1222\le 0.1231$, whereas narrow gap $\mathbf R=\operatorname{diag}(1.2,1.0)$ under identical perturbation tilts $\sin\Theta=0.6340$ ($39.3^\circ$).

<a name="sec-18-3-2"></a>

#### 18.3.2 Block LDU Factorization, Schur Complement Inversion, and Sylvester's Identity

Block elimination generalizes $2\times 2$ scalar Gaussian elimination. Given invertible $\mathbf A_{11}$, left-multiplying to zero the lower-left block creates the **Schur complement** $\mathbf S_2 \triangleq \mathbf A_{22} - \mathbf A_{21}\mathbf A_{11}^{-1}\mathbf A_{12}$. Right-multiplying to zero the upper-right block completes **block LDU diagonalization**, yielding the block determinant and inverse formulas (used for high-dimensional CRLBs in [Ch. 0 §0.5.2](00_math-foundations.md#sec-0-5-2)):

$$\begin{aligned}
\begin{bmatrix}\mathbf A_{11} & \mathbf A_{12}\\ \mathbf A_{21} & \mathbf A_{22}\end{bmatrix}
&= \begin{bmatrix}\mathbf I & \mathbf 0\\ \mathbf L_{21} & \mathbf I\end{bmatrix}
\begin{bmatrix}\mathbf A_{11} & \mathbf 0\\ \mathbf 0 & \mathbf S_2\end{bmatrix}
\begin{bmatrix}\mathbf I & \mathbf U_{12}\\ \mathbf 0 & \mathbf I\end{bmatrix},\\
\mathbf L_{21} &\triangleq \mathbf A_{21}\mathbf A_{11}^{-1},\qquad
\mathbf U_{12} \triangleq \mathbf A_{11}^{-1}\mathbf A_{12},\\
\det\mathbf M &= \det(\mathbf A_{11})\,\det\!\bigl(\mathbf A_{22} - \mathbf A_{21}\mathbf A_{11}^{-1}\mathbf A_{12}\bigr),\\
\mathbf M^{-1} &= \begin{bmatrix}
\mathbf A_{11}^{-1} + \mathbf U_{12}\mathbf S_2^{-1}\mathbf L_{21} & -\mathbf U_{12}\mathbf S_2^{-1}\\
-\mathbf S_2^{-1}\mathbf L_{21} & \mathbf S_2^{-1}
\end{bmatrix},\\
\bigl[\mathbf M^{-1}\bigr]_{11} &= \bigl(\mathbf A_{11} - \mathbf A_{12}\mathbf A_{22}^{-1}\mathbf A_{21}\bigr)^{-1}.
\end{aligned}\tag{18-5}$$

**Unifying Woodbury and Sylvester via Eq. (18-5)**: Applying both $[\mathbf M^{-1}]_{11}$ expressions to $\mathbf M=\begin{bmatrix}\mathbf A & \mathbf U\\ \mathbf V & -\mathbf C^{-1}\end{bmatrix}$ immediately equates $(\mathbf A+\mathbf U\mathbf C\mathbf V)^{-1}$ to $\mathbf A^{-1}-\mathbf A^{-1}\mathbf U(\mathbf C^{-1}+\mathbf V\mathbf A^{-1}\mathbf U)^{-1}\mathbf V\mathbf A^{-1}$ (see [Ch. 0 §0.3.4](00_math-foundations.md#sec-0-3-4) and [Card M-04](../deep-dives_en/math-toolbox.md#card-m04)). Eliminating $\mathbf N=\begin{bmatrix}\mathbf I_M & -\mathbf U\\ \mathbf V & \mathbf I_K\end{bmatrix}$ from top-left vs. bottom-right proves **Sylvester's determinant identity** $\det(\mathbf I_M+\mathbf U\mathbf V)=\det(\mathbf I_K+\mathbf V\mathbf U)$ (hand check in [E00-08](00_math-foundations.md#e00-08)).

<a name="sec-18-3-3"></a>

#### 18.3.3 Column-Major Vectorization, Kronecker, Hadamard, and Khatri–Rao Products

Following Rule N3 ([Appendix A §16.1](16_appendix-symbols-math.md#sec-16-1)), **$\odot$ uniquely denotes Hadamard elementwise product, $\diamond$ uniquely denotes column-wise Khatri–Rao product, and $\otimes$ denotes Kronecker product**:

1. **Column-major vectorization $\operatorname{vec}(\mathbf X)$**: Stacks columns of $\mathbf X\in\mathbb C^{M\times N}$ vertically (`X.reshape(-1, order='F')` in NumPy; avoid default `'C'` row order).
2. **Kronecker product $\mathbf A\otimes\mathbf B$**: Replaces each entry $A_{ij}$ with block $A_{ij}\mathbf B$. Obeys mixed-product rule $(\mathbf A\otimes\mathbf B)(\mathbf C\otimes\mathbf D)=(\mathbf A\mathbf C)\otimes(\mathbf B\mathbf D)$, trace product $\operatorname{tr}(\mathbf P\otimes\mathbf Q)=\operatorname{tr}(\mathbf P)\operatorname{tr}(\mathbf Q)$, and eigenvalue products $\{\lambda_i\mu_j\}$.
3. **Hadamard product $\mathbf A\odot\mathbf B$**: Elementwise product $(\mathbf A\odot\mathbf B)_{ij}=A_{ij}B_{ij}$. Because $\mathbf P\odot\mathbf Q$ is a principal submatrix of $\mathbf P\otimes\mathbf Q$, positive semidefinite $\mathbf P,\mathbf Q\succeq\mathbf 0$ imply $\mathbf P\odot\mathbf Q\succeq\mathbf 0$ (**Schur product theorem**).
4. **Column-wise Khatri–Rao product $\mathbf B\diamond\mathbf A$**: Stacks pairwise column Kronecker products $[\vec b_1\otimes\vec a_1,\ldots,\vec b_K\otimes\vec a_K]$.

Two core vectorization identities—**Roth's lemma** (note plain transpose $\mathbf B^\top$, never $\mathbf B^H$; see [E00-10](00_math-foundations.md#e00-10)) and **diagonal vectorization**—linearize bilateral matrix equations:

$$\begin{aligned}
\operatorname{vec}(\mathbf A\mathbf X\mathbf B) &= (\mathbf B^\top \otimes \mathbf A)\operatorname{vec}(\mathbf X),\\
\operatorname{vec}\!\bigl(\mathbf A\operatorname{diag}(\vec p)\mathbf B^\top\bigr) &= (\mathbf B \diamond \mathbf A)\vec p.
\end{aligned}\tag{18-6}$$

Setting $\mathbf B=\mathbf A^*$ in Eq. (18-6) produces the **difference coarray** equation for sparse arrays ([Ch. 3 §3.3](03_array-geometry.md#sec-3-3)):

$$\begin{aligned}
\mathbf R_{xx} &= \mathbf A\operatorname{diag}(\vec p)\mathbf A^H + \sigma_v^2\mathbf I_M,\\
\operatorname{vec}(\mathbf R_{xx}) &= (\mathbf A^* \diamond \mathbf A)\vec p + \sigma_v^2\operatorname{vec}(\mathbf I_M).
\end{aligned}\tag{18-7}$$

Entries of $\vec a_k^*\otimes\vec a_k$ read $e^{+\mathrm{j}\kappa(x_m-x_n)\sin\theta_k}$, behaving like virtual sensors at difference lags $x_m-x_n$. A 3-mic sparse array at $\{0,1,3\}d$ produces 7 hole-free lags $\{-3,-2,-1,0,+1,+2,+3\}d$, whereas a 3-mic ULA $\{0,1,2\}d$ produces only 5 lags $\{-2,\ldots,+2\}d$ due to redundant $\pm 1d$ pairs.

![Figure 179: Three matrix products, sparse virtual difference coarray, and block Schur complement](../figures_en/fig179_matrix_products_schur.png)

Figure 179 pairs both topics side by side: Panel (a) contrasts the sizes and layouts of $\mathbf P\odot\mathbf Q$ ($2\times 2$), $\mathbf P\diamond\mathbf Q$ ($4\times 2$), and $\mathbf P\otimes\mathbf Q$ ($4\times 4$) above the 3-to-7 virtual coarray expansion of $\{0,1,3\}d$; Panel (b) maps $2\times 2$ block elimination condensing Schur complement $\mathbf S=\mathbf D-\mathbf C\mathbf A^{-1}\mathbf B$.

Distinguish **Kruskal rank** $k_{\mathbf A}$ from continuous coarray lags: $\{0,1,3\}d$ drops $z^2$, so it is not automatically full Kruskal rank, and Sidiropoulos–Bro's bound $k_{\mathbf A^*\diamond\mathbf A}\ge\min(2k_{\mathbf A}-1,K)$ caps at $5$ for $M=3$. The sparse array wins 7 virtual elements because its deduplicated lags $\{-3,\ldots,+3\}d$ form a contiguous 7-element virtual Vandermonde ULA; spatial smoothing builds a $4\times 4$ full-rank covariance resolving up to $3$ uncorrelated sources—exceeding $M-1=2$ (practice in [E00-10](00_math-foundations.md#e00-10)).

<a name="sec-18-3-4"></a>

#### 18.3.4 Spanning Trees for Distributed Arrays and Spectral-Radius Convergence

In wireless distributed microphone networks ([Ch. 13 §13.10–§13.11](13_distributed-enhancement.md#sec-13-10), [Card M-18](../deep-dives_en/math-toolbox.md#card-m18)), graph topology and matrix spectral radius determine whether collaborative iterations converge cleanly:

- **Spanning trees and acyclic aggregation**: Pruning a connected $U$-node communication graph $\mathcal G=(\mathcal V,\mathcal E)$ to an acyclic **spanning tree** (exactly $U-1$ edges) guarantees one unique path between every pair of nodes. Summing subtree broadcasts upstream (TI-DANSE) eliminates cyclic feedback loops and signal double-counting.
- **Spectral-radius fixed-point criterion and relaxation damping**: Linear error recursion $\vec e^{(t+1)}=\mathbf M\vec e^{(t)}$ converges to zero from every initial state iff the **spectral radius** satisfies $\rho(\mathbf M)\triangleq\max_i\lvert\lambda_i(\mathbf M)\rvert<1$.
- **Minimal $3\times 3$ damping hand check**: Take positive definite $\mathbf A$ with diagonal $1$ and off-diagonals $0.6$ (eigenvalues $2.2, 0.4, 0.4$). Undamped simultaneous Jacobi iteration $\mathbf M_{\mathrm J}=\mathbf I-\mathbf A$ has eigenvalues $-1.2, 0.6, 0.6$, giving $\rho(\mathbf M_{\mathrm J})=1.2>1$ and oscillation blow-up. Adding damping $\mathbf M_{\mathrm{damp}}=0.5\mathbf I+0.5\mathbf M_{\mathrm J}$ pulls eigenvalues to $-0.1, 0.8, 0.8$ ($\rho=0.8<1$) for smooth convergence—explaining why simultaneous DANSE requires relaxation factors or sequential block-coordinate updates.

---

<a name="sec-18-4"></a>

### 18.4 Matrix Complex Calculus, Convex Optimization (KKT/SOCP/MagLS/SDP), and MM Surrogates

<a name="sec-18-4-1"></a>

#### 18.4.1 Matrix Wirtinger Derivatives, Log-Determinants, and Burg Matrix Divergence

Matrix calculus powers [WPE](07_wpe-dereverberation.md#sec-7-2) normal equations, [AuxIVA/ILRMA](08_speech-separation.md#sec-8-3) unmixing matrices $\mathbf W\in\mathbb C^{M\times M}$, and [complex Gaussian likelihoods](00_math-foundations.md#sec-0-5-1) over $\mathbf R\succ\mathbf 0$. The first differential of real-valued cost $J$ writes as the real trace inner product $\mathrm{d}J = 2\operatorname{Re}\{\operatorname{tr}[(\partial J/\partial\mathbf W^*)^H\mathrm{d}\mathbf W]\}$.

Using Jacobi's formula $\mathrm{d}(\ln\det\mathbf X)=\operatorname{tr}(\mathbf X^{-1}\mathrm{d}\mathbf X)$ and matrix-inverse differential $\mathrm{d}(\mathbf R^{-1})=-\mathbf R^{-1}(\mathrm{d}\mathbf R)\mathbf R^{-1}$, we assemble four book-wide identities:

$$\begin{aligned}
\frac{\partial\operatorname{tr}(\mathbf A\mathbf W^H)}{\partial\mathbf W^*} &= \mathbf A,\\
\frac{\partial\operatorname{tr}(\mathbf W^H\mathbf R\mathbf W)}{\partial\mathbf W^*} &= \mathbf R\mathbf W,\\
\frac{\partial\ln\lvert\det\mathbf W\rvert}{\partial\mathbf W^*} &= \frac{1}{2}\mathbf W^{-H}
\;\Longleftrightarrow\;
\frac{\partial\ln\lvert\det\mathbf W\rvert^2}{\partial\mathbf W^*} = \mathbf W^{-H},\\
\mathrm{d}\Bigl(\ln\det\mathbf R + \operatorname{tr}(\mathbf R^{-1}\hat{\mathbf R})\Bigr)
&= \operatorname{tr}\!\Bigl(\bigl(\mathbf R^{-1} - \mathbf R^{-1}\hat{\mathbf R}\mathbf R^{-1}\bigr)\mathrm{d}\mathbf R\Bigr).
\end{aligned}\tag{18-8}$$

**Global minimum of Burg / Log-Det divergence**: Setting the last line of Eq. (18-8) to zero gives unique stationary point $\mathbf R=\hat{\mathbf R}$ for $\hat{\mathbf R}\succ\mathbf 0$. Defining $\mathbf M=\hat{\mathbf R}^{1/2}\mathbf R^{-1}\hat{\mathbf R}^{1/2}\succ\mathbf 0$ with positive eigenvalues $\lambda_i$ yields $\mathcal L(\mathbf R)-\mathcal L(\hat{\mathbf R})=\sum_{i=1}^M(\lambda_i-1-\ln\lambda_i)\ge 0$, vanishing iff every $\lambda_i=1$ ($\mathbf R=\hat{\mathbf R}$). Combining the second and third identities on AuxIVA's per-bin surrogate $Q(\mathbf W_f)=-\ln\lvert\det\mathbf W_f\rvert^2+\sum_n\vec w_{nf}^H\mathbf V_{nf}\vec w_{nf}$ yields the step-size-free Iterative Projection equation $\mathbf W_f\mathbf V_{nf}\vec w_{nf}=\vec e_n$ ([Ch. 8 §8.3](08_speech-separation.md#sec-8-3)).

<a name="sec-18-4-2"></a>

#### 18.4.2 Convex Sets, Jensen's Inequality, SOCP, and NNLS KKT Conditions

A set $\mathcal C$ is **convex** if every segment joining two points in $\mathcal C$ stays inside $\mathcal C$. A function is **convex** if $f(\theta\vec x+(1-\theta)\vec y)\le\theta f(\vec x)+(1-\theta)f(\vec y)$ for $\theta\in[0,1]$ ($\nabla^2 f\succeq\mathbf 0$ when twice differentiable), guaranteeing every local minimum is global. Inducting to finite weights $p_i\ge 0, \sum_i p_i=1$ gives **Jensen's inequality** $f(\mathbb E[X])\le\mathbb E[f(X)]$.

Two convex geometries recur across Chapters 5 and 11:

- **Second-Order Cone Programming (SOCP)**: Constraining steering mismatch inside $\|\vec e\|_2\le\delta_{\mathrm{err}}$ (Rule N6) enforces worst-case response $\operatorname{Re}\{\vec w^H\vec a\}-\delta_{\mathrm{err}}\|\vec w\|_2\ge 1$, a standard "ice-cream cone" constraint $\delta_{\mathrm{err}}\|\vec w\|_2\le\operatorname{Re}\{\vec w^H\vec a\}-1$ ([Ch. 5 §5.3.1](05_beamforming.md#sec-5-3-1)).
- **Pareto frontier**: Linear scalarization only reaches the lower-left convex hull and misses non-convex pockets ([Ch. 11 §11.5](11_selection-guide.md#sec-11-5)).

**NNLS KKT conditions and projected Gauss–Seidel**: Minimizing $\min_{\vec q\ge\vec 0}\frac{1}{2}\|\mathbf P\vec q-\vec b\|_2^2$ for acoustic imaging ([Ch. 12 §12.5](12_acoustic-imaging.md#sec-12-5)) via Lagrangian $\mathcal L(\vec q,\vec\mu)=\frac{1}{2}\|\mathbf P\vec q-\vec b\|_2^2-\vec\mu^\top\vec q$ ($\vec\mu\ge\vec 0$) produces necessary and sufficient global **KKT conditions** (grouped with Jensen's inequality below):

$$\begin{aligned}
f\!\left(\sum_i p_i x_i\right) &\le \sum_i p_i f(x_i)\qquad\Bigl(p_i \ge 0,\ \sum_i p_i = 1\Bigr),\\
f\bigl(\mathbb{E}[X]\bigr) &\le \mathbb{E}\bigl[f(X)\bigr],\\
\vec q^\star &\ge \vec 0,\qquad
\vec g(\vec q^\star) = \mathbf P^\top(\mathbf P\vec q^\star - \vec b) \ge \vec 0,\\
q_i^\star\,g_i(\vec q^\star) &= 0\qquad(\forall\,i,\text{ complementary slackness}).
\end{aligned}\tag{18-9}$$

Expanding $f(\vec q^\star+\Delta\vec q)=f(\vec q^\star)+\vec g(\vec q^\star)^\top\vec q+\frac{1}{2}\|\mathbf P\Delta\vec q\|_2^2\ge f(\vec q^\star)$ proves sufficiency directly. Notice that zeroing negative entries of an unconstrained least-squares solution violates active-set zero gradients and is *not* NNLS-optimal ([E00-12](00_math-foundations.md#e00-12)).

For large systems $\mathbf A\vec q\approx\vec b$ ($A_{jj}>0$), coordinate-wise updates clamped to $[0,\infty)$ give **projected Gauss–Seidel**:

$$q_j^{(k+1)} = \max\!\biggl(0,\ \frac{1}{A_{jj}}\Bigl(b_j - \sum_{i < j} A_{ji}q_i^{(k+1)} - \sum_{i > j} A_{ji}q_i^{(k)}\Bigr)\biggr).$$

Using the PSF matrix yields DAMAS forward sweeps ([Ch. 12 Eq. (12-12)](12_acoustic-imaging.md#sec-12-5)). Setting $\mathbf A=\mathbf P^\top\mathbf P$ and right-hand side $\mathbf P^\top\vec b$ guarantees monotonic NNLS decrease toward KKT fixed points.

<a name="sec-18-4-3"></a>

#### 18.4.3 Alternating Projections (MagLS), $\ell_1$ Soft-Thresholding, and Semidefinite Programming (SDP)

**Alternating Projections (MagLS)**: For high-frequency binaural matching ([Ch. 14 §14.6](14_spatial-wearable-arrays.md#sec-14-6)), let $\mathcal C_1=\{\mathbf A\vec c\}$ be realizable array responses and $\mathcal C_2=\{\vec d:\lvert d_k\rvert=m_k\}$ be the target magnitude torus. Because $\lvert r_k e^{\mathrm{j}\alpha_k}-m_k e^{\mathrm{j}\beta_k}\rvert^2\ge (r_k-m_k)^2$ with equality at $\beta_k=\alpha_k$, nearest-point projection onto $\mathcal C_2$ simply copies current phase, guaranteeing monotonic magnitude-error decrease (to a local solution, as $\mathcal C_2$ is non-convex):

$$\begin{aligned}
d_k^{(t)} &= m_k\,\frac{(\mathbf A\vec c^{(t)})_k}{\lvert(\mathbf A\vec c^{(t)})_k\rvert},\qquad
\vec c^{(t+1)} = \mathbf A^+\vec d^{(t)},\\
\bigl\lVert\,\lvert\mathbf A\vec c^{(t+1)}\rvert - \vec m\,\bigr\rVert_2
&\le \bigl\lVert\,\lvert\mathbf A\vec c^{(t)}\rvert - \vec m\,\bigr\rVert_2.
\end{aligned}\tag{18-10}$$

**$\ell_1$ proximal soft-thresholding**: For sparse LASSO / L1-SVD DOA ([Ch. 4 §4.7](04_doa-estimation.md#sec-4-7)), minimizing $\frac{1}{2}\lvert x-z\rvert^2+\tau\lvert x\rvert$ aligns phase to $z$ and shrinks magnitude smoothly by $\tau$:

$$\operatorname{prox}_{\tau\lvert\cdot\rvert}(z)
= \begin{cases}
\operatorname{sign}(z)\max(\lvert z\rvert - \tau,\ 0), & z \in \mathbb{R},\\
\dfrac{z}{\lvert z\rvert}\max(\lvert z\rvert - \tau,\ 0), & z \in \mathbb{C}\;(\text{0 when }\lvert z\rvert\le\tau).
\end{cases}$$

![Figure 121: NNLS KKT tangency, MagLS alternating projections, and complex soft-thresholding](../figures_en/fig121_convex_kkt_magls_shrinkage.png)

Figure 121 visualizes both constraints: Panel (a) contrasts the true NNLS KKT tangent against naive zero clipping; Panel (b) displays MagLS bouncing between the linear subspace and magnitude torus alongside the complex $\ell_1$ dead-zone disk $\lvert z\rvert\le\tau$.

**Semidefinite Programming (SDP) via Schur LMI**: By block LDU congruence (Eq. (18-5)), any convex quadratic constraint with $\mathbf A\succ\mathbf 0$ becomes an affine **Linear Matrix Inequality (LMI)**:

$$\vec x^H\mathbf A\vec x \le t\quad(\mathbf A \succ \mathbf 0)
\;\Longleftrightarrow\;
\begin{bmatrix}\mathbf A^{-1} & \vec x\\ \vec x^H & t\end{bmatrix} \succeq \mathbf 0.$$

This powers worst-case robust beamforming ([Ch. 5 §5.3.1](05_beamforming.md#sec-5-3-1)) and gridless Atomic Norm Minimization ([Ch. 12 §12.11](12_acoustic-imaging.md#sec-12-11)). For $\mathbf A=\operatorname{diag}(2,4)$ and $\vec x=[1,1]^\top$ (exact quadratic $6$), the $3\times 3$ LMI minimum eigenvalue equals $0$ at $t=6$, $+0.0408$ at $t=7$, and $-0.0567$ at $t=5$. Because interior-point SDP scales steeply in $M$, real-time arrays often prefer closed-form RCB or SOCP.

<a name="sec-18-4-4"></a>

#### 18.4.4 Majorization–Minimization (MM) and IRLS for Smooth $\ell_1$

**Majorization–Minimization (MM)** minimizes difficult cost $J(\vec x)$ by fitting a simple tangent upper bound $Q(\vec x\mid\vec x^{(t)})\ge J(\vec x)$ touching at $Q(\vec x^{(t)}\mid\vec x^{(t)})=J(\vec x^{(t)})$. Setting $\vec x^{(t+1)}=\arg\min_{\vec x} Q(\vec x\mid\vec x^{(t)})$ enforces monotonic descent $J(\vec x^{(t+1)})\le Q(\vec x^{(t+1)}\mid\vec x^{(t)})\le Q(\vec x^{(t)}\mid\vec x^{(t)})=J(\vec x^{(t)})$.

For smooth sparse $\ell_1$ objective $J(\vec x)=\frac{1}{2}\|\mathbf A\vec x-\vec y\|_2^2+\lambda\sum_{i=1}^N\sqrt{\lvert x_i\rvert^2+\delta^2}$ ($\delta>0$), completing the square proves $\sqrt{u}\le\sqrt{u^{(t)}}+(u-u^{(t)})/(2\sqrt{u^{(t)}})$ for all $u,u^{(t)}>0$. Substituting $u_i=\lvert x_i\rvert^2+\delta^2$ and solving the Wirtinger gradient gives **Iteratively Reweighted Least Squares (IRLS)**:

$$\begin{aligned}
Q\bigl(\vec x \mid \vec x^{(t)}\bigr)
&= \frac{1}{2}\|\mathbf A\vec x - \vec y\|_2^2 + \lambda\sum_{i=1}^N\Biggl[\sqrt{u_i^{(t)}} + \frac{\lvert x_i\rvert^2 - \lvert x_i^{(t)}\rvert^2}{2\sqrt{u_i^{(t)}}}\Biggr],\\
\vec x^{(t+1)} &= \Bigl(\mathbf A^H\mathbf A + \lambda\operatorname{diag}\!\bigl(\vec w^{(t)}\bigr)\Bigr)^{-1}\mathbf A^H\vec y,\\
w_i^{(t)} &= \frac{1}{\sqrt{\lvert x_i^{(t)}\rvert^2 + \delta^2}}.
\end{aligned}\tag{18-11}$$

**1D hand check**: With $A=1, y=2, \lambda=1, \delta=1$ from $x^{(0)}=0$ ($J(0)=3.0$), one step yields $x^{(1)}=1$ with $J(1)=0.5+\sqrt{2}\approx 1.9142 \le Q(1\mid 0)=2.0 \le J(0)=3.0$. [Chapter 7 §7.2](07_wpe-dereverberation.md#sec-7-2) WPE follows this exact alternating reweighted least-squares pattern between prediction filters $\mathbf G$ and inverse-variance weights $(\sigma^2_{k,\ell})^{-1}$.

![Figure 122: Upper-bound MM/IRLS descent and lower-bound EM ELBO ascent duality](../figures_en/fig122_mm_em_duality_geometry.png)

Figure 122 pairs MM descent (Panel a: tangent quadratic bowl above $J$) with EM ascent (Panel b: tangent ELBO below log-likelihood) as mirror duals (numerical check in [E00-12](00_math-foundations.md#e00-12)).

---

<a name="sec-18-5"></a>

### 18.5 Advanced Statistical Inference: EM/IS-NMF, Non-Gaussian Filtering, Assignment, and Gating

This section covers four advanced statistical rescue modules for separation, tracking, and acceptance (distributed spanning trees and spectral-radius convergence sit in [§18.3.4](#sec-18-3-4)).

<a name="sec-18-5-1"></a>

#### 18.5.1 EM Algorithm, ELBO, KL / Itakura–Saito Divergences, and IS-NMF

**EM and ELBO**: To maximize marginal log-likelihood $\ln p(\vec x;\theta)=\ln\sum_z p(\vec x,z;\theta)$ with latent speaker labels $z$, introduce any distribution $q(z)$ and apply Jensen's inequality (Eq. (18-9)) to concave $\ln$:

$$\ln p(\vec x;\theta) \ge \sum_z q(z)\ln\frac{p(\vec x,z;\theta)}{q(z)} = \ln p(\vec x;\theta) - D_{\mathrm{KL}}\bigl(q(z)\,\|\,p(z\mid\vec x;\theta)\bigr).$$

**E-step** sets $q^{(t)}(z)=p(z\mid\vec x;\theta^{(t)})$ to zero the KL gap and lock the ELBO $\mathcal F(q,\theta)$ onto $\ln p$; **M-step** maximizes $\sum_z q^{(t)}(z)\ln p(\vec x,z;\theta)$ over $\theta$, guaranteeing monotonic likelihood ascent (Fig. 122b).

**Itakura–Saito (IS) Divergence and IS-NMF**: Approximating power spectrogram $\mathbf V$ by $\hat{\mathbf V}=\mathbf W\mathbf H$ (denoted $\mathbf T_n\mathbf H_n$ in Ch. 8 to avoid unmixing $\mathbf W_f$), Euclidean distance over-weights loud low frequencies. **IS divergence** $D_{\mathrm{IS}}(v\|\hat v)=\frac{v}{\hat v}-\ln\frac{v}{\hat v}-1\ge 0$ is **scale-invariant** ($D_{\mathrm{IS}}(\alpha v\|\alpha\hat v)=D_{\mathrm{IS}}(v\|\hat v)$), penalizing underestimation steeply to protect weak high-frequency fricatives (Fig. 180a), and matches zero-mean complex Gaussian negative log-likelihood up to constants for $v_{ft}>0,\hat v_{ft}>0$.

To derive step-size-free multiplicative updates, set component shares $\alpha_{fkt}=W_{fk}H_{kt}^{(r)}/\hat v_{ft}^{(r)}$ ($\sum_k\alpha_{fkt}=1$). Bound convex $1/\hat v_{ft}$ above via Jensen's inequality with weights $\alpha_{fkt}$ (tight at $H_{kt}=H_{kt}^{(r)}$), and bound concave $\ln\hat v_{ft}$ above by its first-order tangent. Each entry $H_{kt}$ decouples into $c_1/H_{kt}+c_2 H_{kt}$, whose stationary point $\sqrt{c_1/c_2}$ yields the classic matrix update (Févotte & Idier, 2011; [Ch. 8 Eq. (8-12)](08_speech-separation.md#sec-8-3)):

$$\begin{aligned}
D_{\mathrm{KL}}(q \| p) &= \sum_i q_i\ln\frac{q_i}{p_i} \ge 0,\qquad
D_{\mathrm{IS}}(v \| \hat v) = \frac{v}{\hat v} - \ln\frac{v}{\hat v} - 1 \ge 0,\\
\mathbf H &\leftarrow \mathbf H \odot \left(\frac{\mathbf W^\top\bigl(\hat{\mathbf V}^{\odot(-2)} \odot \mathbf V\bigr)}{\mathbf W^\top\hat{\mathbf V}^{\odot(-1)}}\right)^{\odot(1/2)},\qquad
\hat{\mathbf V} \triangleq \mathbf W\mathbf H.
\end{aligned}\tag{18-12}$$

**Hand check**: For $\mathbf V=[4,1]^\top$, $\mathbf W=\begin{bmatrix}1&2\\2&1\end{bmatrix}$, and $\mathbf H^{(0)}=[1,1]^\top$ ($D_{\mathrm{IS}}^{(0)}\approx 0.4776$), one Eq. (18-12) step produces $\mathbf H^{(1)}=[\sqrt{2/3},1]^\top$ and drops divergence cleanly to $D_{\mathrm{IS}}^{(1)}\approx 0.4173$.

<a name="sec-18-5-2"></a>

#### 18.5.2 Non-Gaussian Acoustic Priors, Markov Chains, and Five Nonlinear/Multi-Target Tracking Cards

**Heavy-tail priors and discrete Markov chains**: Independent standard Gaussians have spherical contours invariant to rotation $\mathbf Q\vec s$, preventing unique blind source separation. Generalized Gaussian priors $p(x)\propto\exp(-\lvert x/a\rvert^\beta)$ with $\beta\le 1$ (Laplace $\beta=1$, super-Gaussian $\beta=0.65$) sharpen zero peaks and thicken tails (Fig. 180b), breaking rotational ambiguity. Four key distributions power Chapters 8, 9, and 15:

- **Spherical Laplace prior** $p(\vec s)\propto\exp(-\|\vec s\|_2/\sigma)$: couples all frequency bins of one speaker in AuxIVA.
- **Complex Angular Central Gaussian (cACG)**: models unit-normalized multichannel directions $\tilde{\vec z}=\vec z/\|\vec z\|_2$ for cACGMM/GSS clustering.
- **Bernoulli $\mathrm{Bern}(p)$ and Poisson $\mathrm{Pois}(\lambda)$**: model frame activity/detection and random birth/clutter counts.
- **Discrete Markov chains**: row-stochastic transition matrix $\mathbf P$ evolves state probabilities $\vec\pi_t^\top=\vec\pi_{t-1}^\top\mathbf P$ toward stationary $\vec\pi_\infty^\top\mathbf P=\vec\pi_\infty^\top$:

$$\sum_{j=1}^K P_{ij} = 1\;(P_{ij}\ge 0),\qquad
\vec\pi_\infty^\top\mathbf P = \vec\pi_\infty^\top,\qquad
\pi_{t,j} = \sum_{i=1}^K \pi_{t-1,i} P_{ij}.\tag{18-13}$$

For speech active/silent chain $\mathbf P=\begin{bmatrix}0.8 & 0.2\\ 0.3 & 0.7\end{bmatrix}$, detailed balance $0.2\pi_1=0.3\pi_2$ gives stationary share $\vec\pi_\infty=[0.6,0.4]^\top$ (used in Ch. 9 IMM tracking).

**Five Core Recursion Quick-Reference Cards (EKF / UKF / PF / vMF / PHD)**

Polar-to-Cartesian conversions bend Gaussian ellipses into banana-shaped posteriors (Fig. 180c). These five cards consolidate the core tracking equations of [Chapter 9 §9.2–§9.3](09_source-tracking.md#sec-9-2) (aligned with [Card M-17](../deep-dives_en/math-toolbox.md#card-m17)):

1. **Extended Kalman Filter (EKF)**: For nonlinear $\vec x_t=f(\vec x_{t-1})+\vec w_t$ and $\vec z_t=h(\vec x_t)+\vec v_t$, evaluate first-order Jacobians $\mathbf F_t=\partial f/\partial\vec x|_{\hat{\vec x}_{t-1}}$ and $\mathbf H_t=\partial h/\partial\vec x|_{\hat{\vec x}_{t|t-1}}$. Predict $\hat{\vec x}_{t|t-1}=f(\hat{\vec x}_{t-1})$, $\mathbf P_{t|t-1}=\mathbf F_t\mathbf P_{t-1}\mathbf F_t^\top+\mathbf Q$; update $\mathbf S_t=\mathbf H_t\mathbf P_{t|t-1}\mathbf H_t^\top+\mathbf R$, $\mathbf K_t=\mathbf P_{t|t-1}\mathbf H_t^\top\mathbf S_t^{-1}$, $\hat{\vec x}_t=\hat{\vec x}_{t|t-1}+\mathbf K_t(\vec z_t-h(\hat{\vec x}_{t|t-1}))$, and $\mathbf P_t=(\mathbf I-\mathbf K_t\mathbf H_t)\mathbf P_{t|t-1}$. Strong nonlinearity biases tangent linearization.
2. **Unscented Kalman Filter (UKF)**: Factor $\mathbf P=\mathbf L\mathbf L^\top$ to build $2d_x+1$ deterministic Sigma points $\mathcal X^{(0)}=\hat{\vec x}$ and $\mathcal X^{(i)},\mathcal X^{(d_x+i)}=\hat{\vec x}\pm\sqrt{d_x+\lambda_{\mathrm u}}\,[\mathbf L]_{:,i}$ ($i=1,\dots,d_x$). Propagate every point through $f(\cdot)$ and $h(\cdot)$ to reconstruct mean, covariance, and cross-covariance to second-order accuracy without analytic Jacobians.
3. **Particle Filter (PF / SIR)**: Maintain $N_p$ weighted samples $\{\vec s_t^{(i)}, w_t^{(i)}\}$. Draw $\vec s_t^{(i)}\sim p(\cdot\mid\vec s_{t-1}^{(i)})$, reweight by $\tilde w_t^{(i)}=w_{t-1}^{(i)}p(\vec z_t\mid\vec s_t^{(i)})$, and normalize. Trigger systematic resampling back to $1/N_p$ whenever Eq. (18-14) effective sample size $N_{\mathrm{eff}}$ drops below threshold (e.g., $N_p/2$; weights $[0.90, 0.05, 0.05]$ give $N_{\mathrm{eff}}\approx 1.23$).
4. **von Mises–Fisher (vMF) Directional Distribution**: On the 3D unit sphere, $p(\vec u;\vec\mu,\kappa_{\mathrm{vMF}})=\frac{\kappa_{\mathrm{vMF}}}{4\pi\sinh\kappa_{\mathrm{vMF}}}e^{\kappa_{\mathrm{vMF}}\vec\mu^\top\vec u}$ ($\|\vec\mu\|_2=1$) with mean resultant length $A_3(\kappa_{\mathrm{vMF}})=\coth\kappa_{\mathrm{vMF}}-1/\kappa_{\mathrm{vMF}}$. Multi-frame or multi-array fusion adds natural parameters directly: $\kappa_{\mathrm{post}}\vec\mu_{\mathrm{post}}=\kappa_1\vec\mu_1+\kappa_2\vec\mu_2$, immune to polar and $\pm 180^\circ$ wrap seams.
5. **Probability Hypothesis Density (PHD) Filter**: Propagates non-negative multi-target intensity $D_t(\vec x)$ (regional integral gives expected count, Eq. (18-14)): predict $D_{t|t-1}(\vec x)=\gamma_t(\vec x)+\int p_S(\vec\xi)f_t(\vec x\mid\vec\xi)D_{t-1}(\vec\xi)\,\mathrm d\vec\xi$; update $D_t(\vec x)=[1-p_D(\vec x)]D_{t|t-1}(\vec x)+\sum_{\vec z\in Z_t}\frac{p_D(\vec x)g_t(\vec z\mid\vec x)D_{t|t-1}(\vec x)}{\kappa_t(\vec z)+\int p_D(\vec\xi)g_t(\vec z\mid\vec\xi)D_{t|t-1}(\vec\xi)\,\mathrm d\vec\xi}$ (single-cell hand check in [Appendix B §17.5](17_appendix-guide.md#sec-17-5)).

Always wrap circular bearing residuals into $[-180^\circ, 180^\circ)$ so $+179^\circ$ and $-179^\circ$ differ by $2^\circ$, not $358^\circ$:

$$\begin{aligned}
\operatorname{wrap}_{180}(\Delta\theta) &= \bigl((\Delta\theta + 180^\circ)\bmod 360^\circ\bigr) - 180^\circ,\\
N_{\mathrm{eff}} &= \frac{1}{\sum_{i=1}^{N_p} \bigl(w_t^{(i)}\bigr)^2},\qquad
\mathbb{E}\bigl[\lvert X_t \cap A\rvert\bigr] = \int_A D_t(\vec x)\,\mathrm{d}\vec x.
\end{aligned}\tag{18-14}$$

<a name="sec-18-5-3"></a>

#### 18.5.3 Permutation-Invariant Hungarian Optimal Assignment

For $K\times K$ cost matrix $\mathbf C=[C_{ij}]$ in PIT ([Ch. 8 §8.1](08_speech-separation.md#sec-8-1)), DER ([Ch. 15 §15.4](15_target-extraction-diarization.md#sec-15-4)), and GNN data association ([Ch. 9 §9.3](09_source-tracking.md#sec-9-3)), optimal assignment obeys **LP strong duality** with dual potentials $(\vec u,\vec v)$:

$$\min_{\pi \in \mathcal S_K}\sum_{i=1}^K C_{i,\pi(i)}
= \max_{\vec u, \vec v \in \mathbb{R}^K}\left(\sum_{i=1}^K u_i + \sum_{j=1}^K v_j\right)
\quad\text{s.t.}\quad u_i + v_j \le C_{ij}\;(\forall\,i, j).\tag{18-15}$$

Whenever reduced costs $\tilde C_{ij}=C_{ij}-u_i-v_j\ge 0$ admit $K$ independent zeros, duality gap vanishes and global optimality is certified.

**$3\times 3$ Hungarian walkthrough**: Take $\mathbf C=\begin{bmatrix}2 & 4 & 7\\ 3 & 9 & 8\\ 8 & 4 & 5\end{bmatrix}$. Greedy matching grabs $C_{11}=2$ and $C_{32}=4$, forcing $C_{23}=8$ for suboptimal total $14$. Hungarian reduction proceeds in four steps:

1. **Row reduction**: Subtract row minima $\vec u^{(0)}=[2,3,4]^\top$ to get $\tilde{\mathbf C}^{(1)}$.
2. **Column reduction**: Subtract column minima $\vec v^{(0)}=[0,0,1]^\top$ to get $\tilde{\mathbf C}^{(2)}$:

   $$\tilde{\mathbf C}^{(1)} = \begin{bmatrix}0 & 2 & 5\\ 0 & 6 & 5\\ 4 & 0 & 1\end{bmatrix}
   \;\longrightarrow\;
   \tilde{\mathbf C}^{(2)} = \begin{bmatrix}0 & 2 & 4\\ 0 & 6 & 4\\ 4 & 0 & 0\end{bmatrix}.$$

3. **Minimum line cover**: Column 1 and Row 3 (only 2 lines $<3$) cover all zeros, so no full matching exists yet.
4. **Dual augmentation**: The minimum uncovered entry is $\delta=2$. Adding $2$ to uncovered rows ($u_1,u_2$) and subtracting $2$ from covered column $v_1$ gives $\vec u=[4,5,4]^\top$, $\vec v=[-2,0,1]^\top$, and:

   $$\tilde{\mathbf C}^{(3)} = \mathbf C - \bigl(\vec u\vec 1^\top + \vec 1\vec v^\top\bigr)
   = \begin{bmatrix}0 & 0 & 2\\ 0 & 4 & 2\\ 6 & 0 & 0\end{bmatrix} \ge \mathbf 0.$$

New zero $(1,2)$ unlocks full matching $(1\mapsto 2,\ 2\mapsto 1,\ 3\mapsto 3)$ with primal cost $4+3+5=12$ matching dual value $(4+5+4)+(-2+0+1)=12$—saving $2$ over greedy matching ([E00-15](00_math-foundations.md#e00-15)).

![Figure 180: Advanced statistical inference panorama—divergences, heavy tails, nonlinear filtering, and Hungarian matching](../figures_en/fig180_is_div_heavy_tail_hungarian.png)

Figure 180 maps all four modules: Panel (a) shows steep IS-divergence penalties for underestimation ($\hat v<1$); Panel (b) contrasts sharp, heavy-tailed Laplace/GGD densities against Gaussians; Panel (c) compares EKF ellipse drift against UKF Sigma points and PF particles on a bent polar cloud; Panel (d) shows green optimal assignment ($12$) beating the red greedy trap ($14$) on $\mathbf C$.

<a name="sec-18-5-4"></a>

#### 18.5.4 Statistical Confidence Intervals, Mahalanobis $\chi^2$ Gating, and Multiple-Testing Correction

Four statistical checks support tracking outlier rejection ([Ch. 9 §9.2](09_source-tracking.md#sec-9-2)) and release acceptance ([Ch. 11 §11.5](11_selection-guide.md#sec-11-5); distributed spanning trees sit in [§18.3.4](#sec-18-3-4)):

1. **Mahalanobis $\chi^2_m$ gating (NIS)**: Whitening Kalman innovation $\vec\nu_t\sim\mathcal N(\vec 0,\mathbf S_t)$ yields $d_t^2=\vec\nu_t^\top\mathbf S_t^{-1}\vec\nu_t\sim\chi^2_m$. Reject outliers above $95\%$ gate ($3.84$ for $m=1$, $5.99$ for $m=2$, $7.81$ for $m=3$), remembering even valid observations exceed the gate $5\%$ of the time.
2. **Exact zero-failure binomial bound**: Observing $k=0$ failures in $n$ independent trials yields one-sided $(1-\alpha)$ bound $p_U=1-\alpha^{1/n}$ ($n\ge 299$ for $p_U<1\%$ at $95\%$).
3. **Wilson score interval**: Retains unknown variance $p(1-p)/n$ to stay nonzero at $k=0$ (e.g., $[0, 16.1\%]$ at $k=0, n=20, z=1.96$); prefer exact binomial bounds for formal small-sample release gates.
4. **Bonferroni multiple testing**: Tightening per-metric significance to $\alpha_i=\alpha/K$ bounds family-wise error by $\alpha$ via Boole's union bound without requiring independence:

$$\begin{aligned}
d_t^2 &= \vec\nu_t^\top\mathbf S_t^{-1}\vec\nu_t \sim \chi^2_m,\qquad
p_U(k=0) = 1 - \alpha^{1/n},\\
P\!\left(\bigcup_{i=1}^K E_i\right) &\le \sum_{i=1}^K P(E_i),\\
p_{\mathrm{Wilson}} &= \frac{1}{1 + z^2/n}\Biggl(\hat p + \frac{z^2}{2n}
\pm z\sqrt{\frac{\hat p(1-\hat p)}{n} + \frac{z^2}{4n^2}}\Biggr).
\end{aligned}\tag{18-16}$$

---

<a name="sec-18-6"></a>

### 18.6 Special Functions, Rigid-Sphere Boundaries, and Spherical Harmonics

<a name="sec-18-6-1"></a>

#### 18.6.1 Cylindrical Bessel Functions $J_n(x)$, 2D Ring Diffuse Coherence, and Jacobi–Anger Expansion

When diffuse noise arrives uniformly only inside the 2D horizontal ring ($\vartheta=\pi/2$), let $d_{\parallel}=\sqrt{(x_1-x_2)^2+(y_1-y_2)^2}$ be the horizontal spacing projection. Averaging $e^{\mathrm{j}\kappa d_{\parallel}\cos\alpha}$ over $\alpha\in[0,2\pi)$ yields the zeroth-order **cylindrical Bessel function of the first kind** $J_0(\kappa d_{\parallel})$ (purely vertical pairs have $d_{\parallel}=0$ and coherence $1$).

For non-negative integer $n$ (with $J_{-n}(x)=(-1)^n J_n(x)$):

$$\begin{aligned}
J_n(x) &= \sum_{m=0}^{\infty}\frac{(-1)^m}{m!(n+m)!}\left(\frac{x}{2}\right)^{2m+n}
= \frac{1}{\pi}\int_0^\pi \cos(n\alpha - x\sin\alpha)\,\mathrm{d}\alpha,\\
J_{n-1}(x) + J_{n+1}(x) &= \frac{2n}{x}J_n(x).
\end{aligned}\tag{18-17}$$

Notice $J_0(x)$ hits its first zero at $x\approx 2.4048$, earlier than 3D $\operatorname{sinc}$'s zero at $\pi\approx 3.1416$. Expanding $e^{\mathrm{j}\kappa r\cos(\alpha-\alpha_s)}$ as a Fourier series in $\alpha-\alpha_s$ yields the **Jacobi–Anger expansion** underlying circular modal beamforming:

$$e^{\mathrm{j}\kappa r\cos(\alpha - \alpha_s)}
= \sum_{m=-\infty}^{\infty}\mathrm{j}^m\,J_m(\kappa r)\,e^{\mathrm{j}m(\alpha - \alpha_s)}.\tag{18-18}$$

Because $\lvert J_m(\kappa r)\rvert$ decays super-exponentially once $\lvert m\rvert>\lceil e\kappa r/2\rceil$, circular sound fields truncate accurately to finite modal order.

<a name="sec-18-6-2"></a>

#### 18.6.2 Helmholtz Equation, Spherical Bessel/Hankel Functions, and Rigid-Sphere Null Elimination

Substituting harmonic time factor $e^{+\mathrm{j}\omega t}$ into the 3D wave equation produces the **Helmholtz equation** $(\nabla^2+\kappa^2)p(\vec r)=0$. Separating variables in spherical coordinates $p(r,\vartheta,\alpha)=R_l(r)Y_l^m(\vartheta,\alpha)$ (using order $l\ge 0$ across Ch. 5, Ch. 14, and Appendix A) produces the radial equation $\frac{\mathrm d}{\mathrm dr}(r^2 R_l')+[\kappa^2 r^2-l(l+1)]R_l=0$.

Its two independent solutions are **spherical Bessel functions** $j_l(x)=\sqrt{\frac{\pi}{2x}}J_{l+1/2}(x)$ (regular at origin, standing waves) and $y_l(x)$ (singular at origin). Combining them gives the outgoing **spherical Hankel function of the second kind** $h_l^{(2)}(x)=j_l(x)-\mathrm{j}y_l(x)$:

$$\begin{aligned}
&\biggl[\frac{1}{r^2}\frac{\partial}{\partial r}\!\left(r^2\frac{\partial}{\partial r}\right)
+ \frac{1}{r^2\sin\vartheta}\frac{\partial}{\partial\vartheta}\!\left(\sin\vartheta\frac{\partial}{\partial\vartheta}\right)
+ \frac{1}{r^2\sin^2\vartheta}\frac{\partial^2}{\partial\alpha^2} + \kappa^2\biggr] p = 0,\\
&j_0(x) = \frac{\sin x}{x},\qquad y_0(x) = -\frac{\cos x}{x},\\
&j_1(x) = \frac{\sin x}{x^2} - \frac{\cos x}{x},\qquad
y_1(x) = -\frac{\cos x}{x^2} - \frac{\sin x}{x}.
\end{aligned}\tag{18-19}$$

Multiplying $h_0^{(2)}(\kappa r)$ by $e^{+\mathrm{j}\omega t}$ gives $\frac{\mathrm{j}}{\kappa r}e^{+\mathrm{j}(\omega t-\kappa r)}$, confirming an outward-traveling $1/r$ spherical wave.

> **Sign-Collision Guard: $e^{+\mathrm{j}\omega t}$ vs. Spherical Hankel Kind**
>
> Array-processing literature (this book, Rafaely 2019, Williams 1999) uses **$e^{+\mathrm{j}\omega t}$**, so outgoing scattered waves require **$h_l^{(2)}(\kappa r)=j_l-\mathrm{j}y_l$** and incoming plane waves use $e^{+\mathrm{j}\kappa\vec u_s^\top\vec r}$. Physics texts using **$e^{-\mathrm{j}\omega t}$** flip to **$h_l^{(1)}=j_l+\mathrm{j}y_l$** and $e^{-\mathrm{j}\kappa\vec u_s^\top\vec r}$. Mixing $h_l^{(1)}$ into an $e^{+\mathrm{j}\omega t}$ pipeline turns scattered waves inward and reverses all radial equalization phases.

**Wronskian proof of rigid-sphere null elimination**: On an open sphere, radial gain $b_l^{\mathrm{open}}(\kappa R)=4\pi\mathrm{j}^l j_l(\kappa R)$ hits exact zeros whenever $j_l(\kappa R)=0$ (such as $j_0(\pi)=0$). On a rigid sphere, enforcing zero normal velocity $\frac{\mathrm d}{\mathrm dr}[j_l(\kappa r)+c_l h_l^{(2)}(\kappa r)]_{r=R}=0$ yields $c_l=-j_l'(\kappa R)/h_l^{(2)\prime}(\kappa R)$. By Abel's identity, the spherical Bessel Wronskian holds identically for all $l\ge 0$: $W\{j_l,y_l\}(x)=j_l y_l'-j_l' y_l=1/x^2$. Simplifying collapses the numerator cleanly:

$$\begin{aligned}
b_l^{\mathrm{rigid}}(\kappa R)
&= 4\pi\mathrm{j}^l\biggl[j_l(\kappa R) - \frac{j_l'(\kappa R)}{h_l^{(2)\prime}(\kappa R)}h_l^{(2)}(\kappa R)\biggr]
= \frac{4\pi\mathrm{j}^{l-1}}{(\kappa R)^2\,h_l^{(2)\prime}(\kappa R)},\\
\bigl\lvert b_l^{\mathrm{rigid}}(\kappa R)\bigr\rvert
&= \frac{4\pi}{(\kappa R)^2\,\bigl\lvert h_l^{(2)\prime}(\kappa R)\bigr\rvert} > 0.
\end{aligned}\tag{18-20}$$

Because $j_l'(x)$ and $y_l'(x)$ share no positive real zeros (otherwise $W\{j_l,y_l\}(x)=0$, contradicting $1/x^2>0$), every rigid-sphere modal gain stays strictly positive on the real axis. At $\kappa R=\pi$, $\lvert b_0^{\mathrm{rigid}}(\pi)\rvert=4\pi/\sqrt{\pi^2+1}\approx 3.81$, whereas an open sphere vanishes identically ([E00-16](00_math-foundations.md#e00-16)).

| Sound Field / Array | Geometric Symmetry | Core Special Function | First Zero / Characteristic Limit |
|---|---|---|---|
| 3D spherical diffuse field | Uniform over $4\pi$ steradians | $\operatorname{sinc}(2fd/c)$ | $\kappa d = \pi$ ($d = \lambda/2$) |
| 2D horizontal ring field | Uniform over $2\pi$ azimuth | $J_0(2\pi fd_{\parallel}/c)$ | $\kappa d_{\parallel} \approx 2.4048$ (earlier than 3D) |
| Open spherical array | Free-field transparent sphere | $b_l^{\mathrm{open}}(\kappa R) = 4\pi\mathrm{j}^l j_l(\kappa R)$ | Order-0 null at $\kappa R = \pi$ |
| Rigid spherical array | Zero normal velocity hard sphere | $\lvert b_l^{\mathrm{rigid}}(\kappa R)\rvert = \frac{4\pi}{(\kappa R)^2\lvert h_l^{(2)\prime}(\kappa R)\rvert}$ | Strictly zero-free on positive real axis |

<a name="sec-18-6-3"></a>

#### 18.6.3 Legendre Polynomials, Real/Complex Spherical Harmonics, and Gauss–Legendre Quadrature

Think of **spherical harmonics $Y_l^m(\vartheta,\alpha)$** as "Fourier series on the 3D unit sphere $S^2$." **Order $l=0,1,2,\ldots$** sets angular sharpness ($l=0$ omnidirectional, $l=1$ three dipoles, $l=2$ five quadrupoles), while **degree $m\in\{-l,\ldots,+l\}$** spans $2l+1$ orthogonal orientations per order.

The colatitude factor yields **Legendre polynomials** $P_0(x)=1, P_1(x)=x, P_2(x)=\frac{1}{2}(3x^2-1)$ ($x=\cos\vartheta$) obeying $(l+1)P_{l+1}=(2l+1)xP_l-lP_{l-1}$ and $\int_{-1}^1 P_k P_l\,\mathrm dx=\frac{2}{2l+1}\delta_{kl}$, plus associated Legendre functions $P_l^m(x)=(-1)^m(1-x^2)^{m/2}\frac{\mathrm d^m}{\mathrm dx^m}P_l(x)$. Orthonormal complex spherical harmonics ($Y_l^{-\lvert m\rvert}=(-1)^{\lvert m\rvert}(Y_l^{\lvert m\rvert})^*$) obey the **spherical harmonic addition theorem**:

$$\begin{aligned}
Y_l^m(\vartheta, \alpha)
&= \sqrt{\frac{2l+1}{4\pi}\frac{(l-m)!}{(l+m)!}}\,P_l^m(\cos\vartheta)\,e^{\mathrm{j}m\alpha}\quad(m \ge 0),\\
\sum_{m=-l}^{l} Y_l^m(\vartheta_1, \alpha_1)\bigl(Y_l^m(\vartheta_2, \alpha_2)\bigr)^*
&= \frac{2l+1}{4\pi}\,P_l\bigl(\vec u_1^\top\vec u_2\bigr).
\end{aligned}\tag{18-21}$$

**3D spherical Jacobi–Anger expansion**: Projecting plane wave $e^{\mathrm{j}\kappa r\cos\gamma}$ onto $P_l(\cos\gamma)$ via $\frac{1}{2}\int_{-1}^1 e^{\mathrm{j}zx}P_l(x)\,\mathrm dx=\mathrm{j}^l j_l(z)$ and inserting Eq. (18-21) directly bridges to $b_l^{\mathrm{open}}(\kappa r)=4\pi\mathrm{j}^l j_l(\kappa r)$:

$$e^{\mathrm{j}\kappa\vec u_s^\top\vec r}
= \sum_{l=0}^{\infty}\sum_{m=-l}^{l}\underbrace{4\pi\mathrm{j}^l\,j_l(\kappa r)}_{b_l^{\mathrm{open}}(\kappa r)}\,Y_l^m(\Omega_r)\bigl(Y_l^m(\Omega_s)\bigr)^*.$$

**Real Ambisonics conventions (ACN / SN3D / N3D, [Ch. 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2))**: Watch three practical differences when coding spatial audio: (1) AmbiX omits Condon–Shortley phase $(-1)^m$, so flip odd-$m$ signs when converting from `scipy.special.sph_harm_y`; (2) ACN channels `[W, Y, Z, X]` ($\mathrm{ACN}=l^2+l+m$) live in listener-local $\vec u_{\mathrm{AmbiX}}=[u_y,-u_x,u_z]^\top$; (3) SN3D hits peak $1$ for FOA ($l\le 1$) and stays $\le 1$ for higher orders ($l\ge 2$). Switching orthonormal bases to N3D ($Y_{l,m}^{\mathrm{N3D}}=\sqrt{4\pi}Y_{l,m}^{\mathrm{ortho}}$) absorbs the factor $4\pi$ from $b_l(\kappa r)$, giving $b_0^{\mathrm{rigid}}(0)=1$ in Chapter 14:

| ACN | $(l, m)$ Channel | SN3D (AmbiX) | N3D ($\sqrt{2l+1}\cdot\text{SN3D}$) | Orthonormal ($\frac{1}{\sqrt{4\pi}}\cdot\text{N3D}$) |
|---|---|---|---|---|
| 0 | $(0, 0)$ Omni $W$ | $1$ | $1$ | $1/\sqrt{4\pi}$ |
| 1 | $(1, -1)$ Dipole $Y$ | $n_{y,\mathrm{AmbiX}}$ | $\sqrt{3}\,n_{y,\mathrm{AmbiX}}$ | $\sqrt{3/(4\pi)}\,n_{y,\mathrm{AmbiX}}$ |
| 2 | $(1, 0)$ Dipole $Z$ | $n_{z,\mathrm{AmbiX}}$ | $\sqrt{3}\,n_{z,\mathrm{AmbiX}}$ | $\sqrt{3/(4\pi)}\,n_{z,\mathrm{AmbiX}}$ |
| 3 | $(1, +1)$ Dipole $X$ | $n_{x,\mathrm{AmbiX}}$ | $\sqrt{3}\,n_{x,\mathrm{AmbiX}}$ | $\sqrt{3/(4\pi)}\,n_{x,\mathrm{AmbiX}}$ |

**Gauss–Legendre quadrature**: Placing $Q$ nodes at the real roots of $P_Q(x)$ integrates every polynomial of degree $\le 2Q-1$ exactly (dividing $f=qP_Q+r$ zeroes the $qP_Q$ integral by orthogonality and evaluates $P_Q(x_q)=0$ at every node). Just $Q=5$ nodes integrate polynomials up to degree $9$ with zero truncation error ([E00-16](00_math-foundations.md#e00-16)).

![Figure 89: Low-order real spherical harmonics and spherical Bessel vs. rigid-sphere radial gains](../figures_en/fig89_spherical_harmonics_bessel.png)

Figure 89 connects both subsections visually: Panel (a) shows blue positive ($+$) and red negative ($-$) lobes of $W, X, Y, Z, Y_2^0$; Panel (b) contrasts open-sphere $j_0(\kappa R)$ hitting zero at $\kappa R=\pi$ against the smooth nonzero rigid-sphere gain $\lvert b_0^{\mathrm{rigid}}\rvert/(4\pi)\approx 0.3033$.

##### Modern Tool 1: Wirtinger Adjoint Backpropagation for Complex Linear Solver $\mathbf R\vec u=\vec a$

In end-to-end differentiable beamforming ([Ch. 5 §5.9 Eq. (5-27)](05_beamforming.md#sec-5-9)), a neural mask network assembles a complex covariance matrix $\mathbf R\in\mathbb C^{M\times M}$, solves $\mathbf R\vec u=\vec a$ for $\vec u=\mathbf R^{-1}\vec a$, and feeds the resulting audio into a real-valued loss $\mathcal L(\vec u,\vec u^*)\in\mathbb R$. Wirtinger adjoint calculus yields the exact backward rule and its squared-singularity bound in three steps without differentiating through matrix inversion explicitly.

Let $\vec g\triangleq \partial\mathcal L/\partial\vec u^*\in\mathbb C^M$ denote the upstream conjugate gradient (written $\bar{\vec u}$ in Ch. 5 Eq. (5-27)), so $\mathrm d\mathcal L=2\operatorname{Re}(\vec g^H\mathrm d\vec u)$. Differentiating $\mathbf R\vec u=\vec a$ gives $(\mathrm d\mathbf R)\vec u+\mathbf R\,\mathrm d\vec u=\mathrm d\vec a$, hence $\mathrm d\vec u=\mathbf R^{-1}\bigl(\mathrm d\vec a-(\mathrm d\mathbf R)\vec u\bigr)$ whenever $\mathbf R$ is invertible.

Substituting $\mathrm d\vec u$ into $\mathrm d\mathcal L$ and applying trace cyclicity $\operatorname{tr}(\vec b^H(\mathrm d\mathbf R)\vec u)=\operatorname{tr}(\vec u\vec b^H\mathrm d\mathbf R)$ with $\vec b=\mathbf R^{-H}\vec g$ gives:

$$\begin{aligned}
\mathrm d\mathcal L
&= 2\operatorname{Re}\!\Bigl(\vec g^H\mathbf R^{-1}\mathrm d\vec a - \vec g^H\mathbf R^{-1}(\mathrm d\mathbf R)\vec u\Bigr)\\
&= 2\operatorname{Re}\!\Bigl((\mathbf R^{-H}\vec g)^H\mathrm d\vec a - \operatorname{tr}\!\bigl(\vec u(\mathbf R^{-H}\vec g)^H\mathrm d\mathbf R\bigr)\Bigr).
\end{aligned}$$

Matching [§18.4.1](#sec-18-4-1)'s matrix Wirtinger form $\mathrm d\mathcal L=2\operatorname{Re}\bigl((\partial\mathcal L/\partial\vec a^*)^H\mathrm d\vec a+\operatorname{tr}[(\partial\mathcal L/\partial\mathbf R^*)^H\mathrm d\mathbf R]\bigr)$ via $\bigl(\vec u(\mathbf R^{-H}\vec g)^H\bigr)^H=(\mathbf R^{-H}\vec g)\vec u^H$ yields the general adjoint gradient and its squared singular-value bound:

$$\begin{aligned}
\frac{\partial\mathcal L}{\partial\vec a^*} &= \mathbf R^{-H}\vec g,\\
\frac{\partial\mathcal L}{\partial\mathbf R^*} &= -(\mathbf R^{-H}\vec g)\vec u^H = -\mathbf R^{-H}\vec g\,\vec a^H\mathbf R^{-H},\\
\left\|\frac{\partial\mathcal L}{\partial\mathbf R^*}\right\|_F &= \|\mathbf R^{-H}\vec g\|_2\,\|\mathbf R^{-1}\vec a\|_2 \le \frac{\|\vec g\|_2\,\|\vec a\|_2}{\sigma_{\min}^2(\mathbf R)}.
\end{aligned}\tag{18-22}$$

The norm identity uses $\|\vec p\vec q^H\|_F=\|\vec p\|_2\|\vec q\|_2$ and $\|\mathbf R^{-1}\vec x\|_2\le\|\vec x\|_2/\sigma_{\min}(\mathbf R)$. For Hermitian positive definite $\mathbf R=\mathbf R^H\succ\mathbf 0$, $\mathbf R^{-H}=\mathbf R^{-1}$ and $\sigma_{\min}(\mathbf R)=\lambda_{\min}(\mathbf R)$, matching [Ch. 5 Eq. (5-27)](05_beamforming.md#sec-5-9) directly (symmetrize as $\frac{1}{2}(\mathbf G+\mathbf G^H)$ when projecting onto Hermitian matrices). Relative to input scale, gradient norm grows as $\kappa_2^2(\mathbf R)$ and $1/\lambda_{\min}^2$, triggering rapid `NaN` overflow under ill-conditioned frames ([Appendix A §16.3.4](16_appendix-symbols-math.md#sec-16-3-4) Trap 1).

**Minimal $2\times 2$ numerical check**: Take $\mathbf R=\operatorname{diag}(1,10^{-2})$, $\vec a=[1,1]^\top$, and real linear loss $\mathcal L=2\operatorname{Re}(\vec g^H\vec u)$ with fixed upstream gradient $\vec g=[0,1]^\top$. Forward and adjoint solves yield $\vec u=[1,100]^\top$ and $\mathbf R^{-H}\vec g=[0,100]^\top$, so Eq. (18-22) gives:

$$\frac{\partial\mathcal L}{\partial\mathbf R^*}
= -\begin{bmatrix}0\\ 100\end{bmatrix}\begin{bmatrix}1 & 100\end{bmatrix}
= \begin{bmatrix}0 & 0\\ -100 & -10^4\end{bmatrix}.$$

The bottom-right magnitude equals $1/\lambda_{\min}^2=10^4$ exactly, with Frobenius norm $\sqrt{100^2+10^8}\approx 1.00005\times 10^4\le\sqrt{2}\times 10^4$, matching complex central finite differences to $10^{-10}$ relative error. Lowering $\lambda_{\min}$ to $10^{-4}$ pushes the gradient to $10^8$, overflowing `FP16`'s $65504$ ceiling instantly.

##### Modern Tool 2: Marginal Velocity Gradient Equivalence for Conditional Flow Matching (OT-CFM)

Generative dereverberation and separation ([Ch. 7 §7.6](07_wpe-dereverberation.md#sec-7-6), [Ch. 8 §8.6](08_speech-separation.md#sec-8-6), and [Micro-Toy 18](../micro_toys/toy18_flow_matching_ode.py)) transport prior noise $\vec x_0\sim p_0$ to clean speech $q(\vec x_1)$ via an ODE $\mathrm d\vec x_\tau/\mathrm d\tau=\vec v_\theta(\vec x_\tau,\tau\mid\vec y)$ over $\tau\in[0,1]$. Below we absorb conditioning $\vec y$ into the distributions and write $\vec v_\theta(\vec x,\tau)$ for brevity.

Training directly against the true **marginal velocity field** $\vec u_\tau(\vec x)$ that generates $p_\tau(\vec x)=\int p_\tau(\vec x\mid\vec x_1)q(\vec x_1)\,\mathrm d\vec x_1$ is intractable because it averages over the full dataset. Conditional Flow Matching (Lipman et al., ICLR 2023) replaces it with a tractable per-sample conditional velocity $\vec u_\tau(\vec x\mid\vec x_1)$ via two steps:

1. **Marginal continuity equation**: Suppose each conditional path $p_\tau(\vec x\mid\vec x_1)$ satisfies $\partial_\tau p_\tau(\vec x\mid\vec x_1)+\nabla_{\vec x}\cdot\bigl(p_\tau(\vec x\mid\vec x_1)\vec u_\tau(\vec x\mid\vec x_1)\bigr)=0$. Where $p_\tau(\vec x)>0$, define the marginal field as the posterior conditional expectation:

   $$\vec u_\tau(\vec x) \triangleq \int \vec u_\tau(\vec x\mid\vec x_1)\frac{p_\tau(\vec x\mid\vec x_1)q(\vec x_1)}{p_\tau(\vec x)}\,\mathrm d\vec x_1 = \mathbb E\!\bigl[\vec u_\tau(\vec x\mid\vec x_1)\mid \vec x_\tau=\vec x\bigr].$$

   Substituting $p_\tau(\vec x)\vec u_\tau(\vec x)=\int p_\tau(\vec x\mid\vec x_1)\vec u_\tau(\vec x\mid\vec x_1)q(\vec x_1)\,\mathrm d\vec x_1$ and exchanging differentiation and integration under standard regularity conditions gives $\partial_\tau p_\tau(\vec x)+\nabla_{\vec x}\cdot\bigl(p_\tau(\vec x)\vec u_\tau(\vec x)\bigr)=0$, proving that $\vec u_\tau(\vec x)$ generates $p_\tau(\vec x)$ exactly.

2. **Exact gradient equivalence**: Compare marginal loss $\mathcal L_{\mathrm{FM}}(\theta)=\mathbb E_{\tau,\vec x\sim p_\tau}\bigl[\|\vec v_\theta(\vec x,\tau)-\vec u_\tau(\vec x)\|_2^2\bigr]$ against conditional loss $\mathcal L_{\mathrm{CFM}}(\theta)=\mathbb E_{\tau,\vec x_1\sim q,\vec x\sim p_\tau(\cdot\mid\vec x_1)}\bigl[\|\vec v_\theta(\vec x,\tau)-\vec u_\tau(\vec x\mid\vec x_1)\|_2^2\bigr]$. Expanding both squared norms shows:
   - **Quadratic terms match**: Because the marginal distribution of $\vec x$ is $p_\tau(\vec x)$, $\mathbb E_{\vec x_1,\vec x\sim p_\tau(\cdot\mid\vec x_1)}[\|\vec v_\theta(\vec x,\tau)\|_2^2]=\mathbb E_{\vec x\sim p_\tau}[\|\vec v_\theta(\vec x,\tau)\|_2^2]$.
   - **Cross terms match by the tower property**: Fixing $\tau$ and integrating out $\vec x_1$ first yields:

     $$\begin{aligned}
     &\mathbb E_{\vec x_1,\vec x\sim p_\tau(\cdot\mid\vec x_1)}\!\bigl[\vec v_\theta(\vec x,\tau)^\top\vec u_\tau(\vec x\mid\vec x_1)\bigr]\\
     &\quad = \int p_\tau(\vec x)\,\vec v_\theta(\vec x,\tau)^\top\left(\int \vec u_\tau(\vec x\mid\vec x_1)\frac{p_\tau(\vec x\mid\vec x_1)q(\vec x_1)}{p_\tau(\vec x)}\,\mathrm d\vec x_1\right)\mathrm d\vec x\\
     &\quad = \mathbb E_{\vec x\sim p_\tau}\!\bigl[\vec v_\theta(\vec x,\tau)^\top\vec u_\tau(\vec x)\bigr].
     \end{aligned}$$

   - **Residual gap is $\theta$-independent**: The difference equals the non-negative conditional variance $C\triangleq\mathbb E[\|\vec u_\tau(\vec x\mid\vec x_1)-\vec u_\tau(\vec x)\|_2^2]\ge 0$, which carries no dependence on $\theta$.

Differentiating with respect to $\theta$ yields exact gradient equivalence. Replacing $\vec x_1$ by a coupled pair $\vec z=(\vec x_0,\vec x_1)\sim\pi(\vec x_0,\vec x_1)$ preserves the proof identically and yields Optimal Transport Conditional Flow Matching (OT-CFM):

$$\begin{aligned}
\mathcal L_{\mathrm{CFM}}(\theta) &= \mathcal L_{\mathrm{FM}}(\theta) + C\qquad(C\ge 0\text{ independent of }\theta),\\
\nabla_\theta\mathcal L_{\mathrm{CFM}}(\theta) &= \nabla_\theta\mathcal L_{\mathrm{FM}}(\theta),\\
\text{OT-CFM straight path:}\quad \vec x_\tau &= (1-\tau)\vec x_0 + \tau\vec x_1,\qquad \vec u_\tau(\vec x_\tau\mid\vec x_0,\vec x_1)=\vec x_1-\vec x_0.
\end{aligned}\tag{18-23}$$

Regressing constant straight-line velocities $\vec x_1-\vec x_0$ on random pairs $(\vec x_0,\vec x_1)$ and $\tau\sim\mathcal U(0,1)$ therefore supplies unbiased gradients for the true marginal flow. Low path curvature allows $1$–$5$-step Euler sampling at inference time (verified numerically in [Micro-Toy 18](../micro_toys/toy18_flow_matching_ode.py)).

**Minimal 1D two-point mixture check**: Couple $x_0\in\{0,2\}$ (probabilities $1/2, 1/2$) independently with $x_1\in\{1,3\}$ (probabilities $1/4, 3/4$) at $\tau=0.5$. The four pairs give midpoints $x_{0.5}=\frac{1}{2}(x_0+x_1)$ and velocities $u=x_1-x_0$: $(0,1)\mapsto(0.5,+1)$ ($1/8$), $(0,3)\mapsto(1.5,+3)$ ($3/8$), $(2,1)\mapsto(1.5,-1)$ ($1/8$), and $(2,3)\mapsto(2.5,+1)$ ($3/8$).

At the crossing point $x=1.5$ (total probability $1/2$), the marginal velocity is $\bar u(1.5)=\frac{3}{4}(3)+\frac{1}{4}(-1)=2.0$, giving conditional variance $C=\frac{1}{2}\bigl[\frac{3}{4}(3-2)^2+\frac{1}{4}(-1-2)^2\bigr]=1.5$. For linear model $v_\theta(x)=\theta x$ at $\theta=1$, direct sums yield $\mathcal L_{\mathrm{FM}}(1)=1.0$ and $\mathcal L_{\mathrm{CFM}}(1)=2.5$ (constant gap $C=1.5$), with identical exact derivatives $\frac{\mathrm d\mathcal L_{\mathrm{FM}}}{\mathrm d\theta}\big|_{\theta=1}=\frac{\mathrm d\mathcal L_{\mathrm{CFM}}}{\mathrm d\theta}\big|_{\theta=1}=2.0$.

##### Modern Tool 3: $\mathrm{SO}(3)$ Spherical-Harmonic Rotation and Block-Diagonal Wigner-D Recursion

Real-time head tracking in Higher-Order Ambisonics ([Ch. 14 §14.3](14_spatial-wearable-arrays.md#sec-14-3)) rotates an $(N_{\mathrm{sh}}+1)^2$-channel spherical-harmonic coefficient vector $\vec c=[\vec c_0^\top,\vec c_1^\top,\ldots,\vec c_{N_{\mathrm{sh}}}^\top]^\top$ under rigid head pose $\mathbf R\in\mathrm{SO}(3)$. Why can this rotation act directly as a **block-diagonal matrix multiply** in the spherical-harmonic domain without decoding to loudspeakers?

Because the Laplace–Beltrami operator $\nabla_{S^2}^2$ on $S^2$ is rotationally invariant, any rotated harmonic $Y_l^m(\mathbf R^{-1}\vec u)$ retains the exact eigenvalue $-l(l+1)$ and stays strictly inside its $(2l+1)$-dimensional order-$l$ subspace, with zero leakage across orders $l'\neq l$. Factoring $\mathbf R(\alpha,\beta,\gamma)=\mathbf R_z(\alpha)\mathbf R_y(\beta)\mathbf R_z(\gamma)$ reduces $z$-rotations on complex harmonics to diagonal phase shifts, concentrating all off-diagonal coupling inside the real orthogonal **Wigner small-$d$ matrix** $d_{m',m}^{(l)}(\beta)$:

$$\begin{aligned}
\mathbf D(\alpha,\beta,\gamma) &= \operatorname{blkdiag}\!\bigl(\mathbf D^{(0)},\mathbf D^{(1)},\ldots,\mathbf D^{(N_{\mathrm{sh}})}\bigr),\\
D_{m',m}^{(l)}(\alpha,\beta,\gamma) &= e^{-\mathrm{j}m'\alpha}\,d_{m',m}^{(l)}(\beta)\,e^{-\mathrm{j}m\gamma}\qquad(-l\le m',m\le l),\\
\text{Low-order real SH (ACN }[W,Y,Z,X]\text{):}\quad
\mathbf R_{\mathrm{SH}}^{(0)} &= [1],\qquad
\mathbf R_{\mathrm{SH}}^{(1)} = \mathbf P_{\mathrm{ACN}}\mathbf R\,\mathbf P_{\mathrm{ACN}}^\top,
\end{aligned}\tag{18-24}$$

where permutation matrix $\mathbf P_{\mathrm{ACN}}$ maps AmbiX Cartesian order $[X,Y,Z]^\top$ to ACN order $[Y,Z,X]^\top$. For higher orders $l\ge 2$, direct factorial trigonometric formulas risk overflow; real-time renderers instead use the **Ivanic–Ruedenberg recursion** (1996), coupling order $1$ with order $l-1$ to generate each entry of real orthogonal block $\mathbf R_{\mathrm{SH}}^{(l)}\in\mathbb R^{(2l+1)\times(2l+1)}$ via pure multiply-adds:

$$R_{m',m}^{(l)} = u_{m',m}^{(l)}\,U_{m',m}^{(l)} + v_{m',m}^{(l)}\,V_{m',m}^{(l)} + w_{m',m}^{(l)}\,W_{m',m}^{(l)}.$$

Here scalar coefficients $u,v,w$ depend solely on integers $(l,m',m)$ (precomputed in lookup tables), while $U,V,W$ combine already-computed entries of $\mathbf R_{\mathrm{SH}}^{(1)}$ and $\mathbf R_{\mathrm{SH}}^{(l-1)}$, preserving orthogonality $(\mathbf R_{\mathrm{SH}}^{(l)})^\top\mathbf R_{\mathrm{SH}}^{(l)}=\mathbf I_{2l+1}$ with zero high-order trigonometric calls. Block-diagonal multiplication cuts per-frame cost from dense $O(N_{\mathrm{sh}}^4)$ to $\sum_{l=0}^{N_{\mathrm{sh}}}(2l+1)^2=O(N_{\mathrm{sh}}^3)$ (reducing 5th-order HOA from $1296$ to $286$ multiply-adds per frame, over $4.5\times$ faster).

**Minimal order-1 hand check ($\beta=90^\circ$)**: For $l=1$ ($m',m\in\{-1,0,+1\}$), the closed-form complex Wigner small-$d$ matrix reads:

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

Direct multiplication confirms $\bigl(d^{(1)}(90^\circ)\bigr)^\top d^{(1)}(90^\circ)=\mathbf I_3$. In real ACN order $[W,Y,Z,X]^\top$, plugging $\mathbf R_y(90^\circ)$ from Eq. (18-2) into Eq. (18-24) yields $\mathbf R_{\mathrm{SH}}^{(1)}=\mathbf P_{\mathrm{ACN}}\mathbf R_y(90^\circ)\mathbf P_{\mathrm{ACN}}^\top=\begin{bmatrix}1 & 0 & 0\\ 0 & 0 & -1\\ 0 & 1 & 0\end{bmatrix}$, mapping $[Y,Z,X]^\top\mapsto[Y,-X,Z]^\top$ while keeping $W$ invariant—matching $+x\mapsto -z$ and $+z\mapsto +x$ exactly. For passive head-tracking stabilization ([§14.3](14_spatial-wearable-arrays.md#sec-14-3)), transpose each orthogonal block $(\mathbf R_{\mathrm{SH}}^{(l)})^\top$ directly without inversion.

**Two-Way Index to Chapter 0 `[★★★ Advanced Topic]` Exercises**:

| Chapter 0 Exercise | Core Concept Tested | Appendix C Section | Supported Chapters |
|---|---|---|---|
| [E00-02](00_math-foundations.md#e00-02) | $\mathrm{SO}(3)$ non-commutativity, passive transpose inverse, rigid mapping | [§18.1.2](#sec-18-1-2)–[§18.1.3](#sec-18-1-3) | Ch. 9 §9.4, Ch. 14 §14.3 |
| [E00-10](00_math-foundations.md#e00-10) | Column-major $\operatorname{vec}(\mathbf A\mathbf X\mathbf B)$, Kronecker spectra, Khatri–Rao coarray | [§18.3.3](#sec-18-3-3) (Fig. 179a) | Ch. 3 §3.3, Ch. 12 §12.7 |
| [E00-12](00_math-foundations.md#e00-12) | NNLS KKT complementary slackness & smooth $\ell_1$ MM/IRLS descent | [§18.4.2](#sec-18-4-2), [§18.4.4](#sec-18-4-4) (Figs. 121–122) | Ch. 7 §7.2, Ch. 12 §12.5 |
| [E00-15](00_math-foundations.md#e00-15) | $3\times 3$ assignment matrix, greedy failure, Hungarian strong duality | [§18.5.3](#sec-18-5-3) (Fig. 180d) | Ch. 8 §8.1, Ch. 9 §9.3, Ch. 15 §15.4 |
| [E00-16](00_math-foundations.md#e00-16) | Cylindrical/spherical Bessel recursion, Legendre orthogonality, addition theorem | [§18.6.1](#sec-18-6-1)–[§18.6.3](#sec-18-6-3) (Fig. 89) | Ch. 5 §5.8, Ch. 14 §14.2 |

With these cards in place, the textbook's full mathematical toolkit—from 3D coordinates and complex linear algebra to convex optimization, statistical inference, and spherical harmonics—is complete. Pair them with [Chapter 0 §0.6.1](00_math-foundations.md#sec-0-6-1), [§0.6.3](00_math-foundations.md#sec-0-6-3), and [Appendix A](16_appendix-symbols-math.md) whenever diving into Chapters 12–15 or industrial algorithm design.

---

> 📄 Page Info: 7 Figures | [Back to Overview](00_overview.md)
