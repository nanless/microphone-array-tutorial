# 麦克风阵列微玩具（Micro-Toys）

🌐 **简体中文** ｜ [English](README_EN.md)

`micro_toys/` 收录与《麦克风阵列信号处理：从入门到工业实践》正文配套的 **12 个纯 NumPy 教学微玩具**。每个脚本均严格自包含（仅依赖 Python 标准库与 `numpy`），控制在 90～160 行，核心算法保持 5～15 行可读实现，单次运行耗时通常低于 1 秒。

本目录用于让初学者先亲眼看见物理现象与常见实现错误，再回到教材正文推导公式，与 `codes/chapters/` 中面向全书复现与严格契约验收的参考代码库互不重叠。

## 三步上手方法

所有 12 个脚本均遵循同一套命令行接口，建议按以下三步逐个完成：

1. **跑通基线（Baseline）**：先运行默认 `--mode baseline`，记录正常物理效果与口算级对比指标。
   ```bash
   .venv/bin/python micro_toys/toy06_mvdr_self_cancel.py --mode baseline
   ```
2. **一键破坏（Break）**：用 `--break <fault>` 主动注入典型物理或实现缺陷（如写反符号、漏写复共轭、跳过空间平滑、高信噪比含目标 MPDR 偏角），对照崩塌后的数字与故障诊断。
   ```bash
   .venv/bin/python micro_toys/toy06_mvdr_self_cancel.py --break mpdr_3deg
   ```
3. **挖空重写与自检（Student & Verify）**：运行 `--student` 查看需要亲手补全的核心函数与行号提示，清空核心函数体并自行重写后，运行 `--verify` 一键核验（返回码 `0` 表示全部物理断言通过）。
   ```bash
   .venv/bin/python micro_toys/toy06_mvdr_self_cancel.py --student
   .venv/bin/python micro_toys/toy06_mvdr_self_cancel.py --verify
   ```

如需全英文终端输出，在任意命令末尾追加 `--en` 即可。

## 全部 12 个微玩具清单

| 编号 | 脚本文件 | 对应章节 | 核心物理与算法主题 | 推荐破坏命令（`--break`） |
|---:|---|---|---|---|
| 01 | [`toy01_two_mic_align.py`](toy01_two_mic_align.py) | 入门前哨 / 第 1 章 | 两麦延迟对齐平均与 `+3.01 dB` 独立噪声减半 | `--break wrong_sign`、`--break correlated_noise` |
| 02 | [`toy02_steering_conjugate.py`](toy02_steering_conjugate.py) | 第 2 章 | 导向矢量共轭内积 `w^H a = 1` 与漏共轭 `w^T a = 0` 自消、宽带线性相位 | `--break drop_conj`、`--break phase_warp` |
| 03 | [`toy03_spatial_aliasing.py`](toy03_spatial_aliasing.py) | 第 3 章 | 4 麦均匀线阵空间混叠栅瓣与三频平均打假 | `--break wide_spacing` |
| 04 | [`toy04_gcc_phat_vs_cc.py`](toy04_gcc_phat_vs_cc.py) | 第 4 章 | 低频占优语音下 GCC-PHAT 细针、普通 CC 宽馒头与纯噪死频段放大 | `--break no_phat`、`--break noisy_deadband` |
| 05 | [`toy05_music_spatial_smooth.py`](toy05_music_spatial_smooth.py) | 第 4 章 | 4 麦相干源 MUSIC 秩坍缩、`eigh` 升序切片与 2 行前向空间平滑 | `--break coherent_sources`、`--break wrong_order` |
| 06 | [`toy06_mvdr_self_cancel.py`](toy06_mvdr_self_cancel.py) | 第 5 章 | 纯噪 MVDR vs 30 dB 含目标 MPDR 偏 3° 自消（`-23.25 dB`）与对角加载 | `--break mpdr_3deg`、`--break zero_loading` |
| 07 | [`toy07_aec_pbfdaf_doubletalk.py`](toy07_aec_pbfdaf_doubletalk.py) | 第 6 章 | AEC 相位失配、4 点 FFT 重叠保留与 NLMS 双讲发散 | `--break keep_first_half`、`--break no_dtd` |
| 08 | [`toy08_wpe_irls_guard.py`](toy08_wpe_irls_guard.py) | 第 7 章 | WPE 迭代重加权方差估计（`5.25 -> 0.50`）与保护延迟 $\Delta$ | `--break delta1`、`--break no_weighting` |
| 09 | [`toy09_ica_kurtosis_perm.py`](toy09_ica_kurtosis_perm.py) | 第 8 章 | ICA 最大峰度旋转（`36.9°`）与跨频带排列对齐 | `--break perm_swap`、`--break gaussian_source` |
| 10 | [`toy10_kf_pf_circular.py`](toy10_kf_pf_circular.py) | 第 9 章 | 卡尔曼信任跷跷板、粒子系统重采样与 $\pm 179^\circ$ 圆周均值 | `--break linear_mean_179`、`--break no_resample` |
| 11 | [`toy11_realtime_three_killers.py`](toy11_realtime_three_killers.py) | 第 10 / 6 / 13 章 | 实时三大杀手：WOLA 延迟、100 ppm 采样率偏移与先波束后 AEC 突变 | `--break sro_100ppm`、`--break bf_before_aec` |
| 12 | [`toy12_spatial_tse_bubble.py`](toy12_spatial_tse_bubble.py) | 第 13 / 14 / 15 章 | 近场距离声学气泡 vs 远场模型失效与三维声纹余弦门控 | `--break farfield_model`、`--break wrong_embedding` |

## 统一 CLI 选项速查

| 参数 | 作用 |
|---|---|
| `--mode baseline` | 默认模式，运行正确物理配置并打印指标对比表与物理结论 |
| `--break <fault>` | 注入指定物理或编码故障，输出指标崩塌数字与诊断说明 |
| `--student` | 打印挖空练习指引，标明核心函数位置与实现提示 |
| `--verify` | 运行内置独立物理断言；全部通过返回码 `0`，失败返回非 `0` |
| `--en` | 切换纯英文终端输出（无汉字与全角标点） |

## 批量自动化测试

```bash
.venv/bin/python -m unittest discover -s tests -p 'test_micro_toys*.py' -v
```
