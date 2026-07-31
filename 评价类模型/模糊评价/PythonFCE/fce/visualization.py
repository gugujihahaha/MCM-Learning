# -*- coding: utf-8 -*-
"""
模糊综合评价 — 学术图表模块
==========================
严格遵循学术论文规范：简洁配色、清晰标注、无冗余装饰。
参考: Nature 期刊配色 + 国赛优秀论文可视化标准。
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.patheffects import withStroke
from matplotlib.colors import LinearSegmentedColormap
from matplotlib import font_manager
from typing import List, Dict, Tuple, Optional

# ═══════════════════════════════════════════
# 学术配色 — Nature / NPG 期刊标准
# ═══════════════════════════════════════════
BLUE    = "#0072B2"   # 主色
ORANGE  = "#D55E00"   # 强调
GREEN   = "#009E73"   # 辅助
RED     = "#CC3311"   # 警示
CYAN    = "#56B4E9"
PURPLE  = "#CC79A7"
YELLOW  = "#F0E442"
SKY     = "#88CCEE"

NPG_PALETTE = [BLUE, ORANGE, GREEN, RED, CYAN, PURPLE, YELLOW, SKY]

# 映射到 fce 所需的常量
COLORS = {"primary": BLUE}
GRADE_PALETTES = {}
COLORS["semantic"] = GRADE_PALETTES


def _grade_colors(m: int) -> List[str]:
    """返回 m 个等级的颜色 — 从浅蓝到深蓝的序列渐变"""
    if m <= len(NPG_PALETTE):
        return NPG_PALETTE[:m]
    return (NPG_PALETTE * ((m // len(NPG_PALETTE)) + 1))[:m]


SAVEFIG_KW = dict(dpi=300, bbox_inches="tight", facecolor="white", edgecolor="none")


def _save(fig, path):
    if path:
        fig.savefig(path, **SAVEFIG_KW); print(f"  [OK] {path}")


def _clean_ax(ax):
    """统一坐标轴样式"""
    for s in ax.spines.values():
        s.set_color("#CCCCCC"); s.set_linewidth(0.6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=9, color="#555555")
    ax.set_facecolor("white")


# ═══════════════════════════════════════════
# 1. 隶属函数曲线图
# ═══════════════════════════════════════════

def plot_membership_curves(
    grade_config: Dict,
    x_range=(0, 100),
    title="隶属度函数曲线",
    figsize=(10, 5),
    save_path=None,
) -> plt.Figure:

    funcs = grade_config["funcs"]
    names = grade_config["names"]
    bnds  = grade_config.get("boundaries", [])
    m = len(funcs)
    colors = _grade_colors(m)
    x = np.linspace(x_range[0], x_range[1], 600)

    fig, ax = plt.subplots(figsize=figsize, facecolor="white")
    ax.set_facecolor("white")

    # 等级区域底色
    all_b = [x_range[0]] + list(bnds) + [x_range[1]]
    for i in range(len(all_b) - 1):
        ax.axvspan(all_b[i], all_b[i + 1], alpha=0.04,
                   color=colors[min(i, m - 1)], linewidth=0)

    # 分界线
    for b in bnds:
        ax.axvline(x=b, color="#999999", linewidth=0.8, linestyle=(0, (4, 4)), alpha=0.6)

    # 曲线
    for j in range(m):
        y = np.array([funcs[j](xi) for xi in x])
        ax.plot(x, y, linewidth=2.0, color=colors[j], label=names[j])
        ax.fill_between(x, 0, y, alpha=0.06, color=colors[j])

    ax.set_xlim(x_range); ax.set_ylim(-0.02, 1.05)
    ax.set_xlabel("指标值", fontsize=11, color="#333333")
    ax.set_ylabel("隶属度", fontsize=11, color="#333333")
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.grid(True, alpha=0.30, linestyle="--", linewidth=0.5, color="#CCCCCC")
    ax.set_axisbelow(True)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=m,
              frameon=False, fontsize=10)
    ax.set_title(title, fontsize=13, fontweight="bold", color="#222222", pad=12)
    _clean_ax(ax)
    fig.tight_layout(); _save(fig, save_path)
    return fig


# ═══════════════════════════════════════════
# 2. 热力图 (seaborn viridis 风格)
# ═══════════════════════════════════════════

def plot_heatmap(
    R, factor_names, grade_names,
    title="评价矩阵热力图",
    figsize=None, save_path=None,
) -> plt.Figure:

    n, m = R.shape
    if figsize is None:
        figsize = (m * 1.3 + 3, n * 0.6 + 2)

    fig, ax = plt.subplots(figsize=figsize, facecolor="white")
    ax.set_facecolor("white")

    # 用 viridis — 学术热力图标准
    im = ax.imshow(R, cmap="viridis", aspect="auto", vmin=0, vmax=1, origin="upper")

    # 数值标注
    for i in range(n):
        for j in range(m):
            v = R[i, j]
            ax.text(j, i, f"{v:.3f}", ha="center", va="center",
                    fontsize=9.5, fontweight="bold",
                    color="white" if v > 0.55 else "#222222")

    ax.set_xticks(range(m)); ax.set_xticklabels(grade_names, fontsize=10)
    ax.set_yticks(range(n)); ax.set_yticklabels(factor_names, fontsize=10)
    ax.tick_params(left=False, bottom=False)
    for s in ax.spines.values(): s.set_visible(False)

    cbar = fig.colorbar(im, ax=ax, shrink=0.80, pad=0.02, aspect=35)
    cbar.set_label("隶属度", fontsize=9)
    cbar.ax.tick_params(labelsize=8)
    cbar.outline.set_linewidth(0.4)

    ax.set_title(title, fontsize=12, fontweight="bold", color="#222222", pad=12)
    fig.tight_layout(); _save(fig, save_path)
    return fig


# ═══════════════════════════════════════════
# 3. 雷达图
# ═══════════════════════════════════════════

def plot_radar(
    B, grade_names,
    R=None, factor_names=None,
    title="综合评价结果",
    color=None, figsize=None, save_path=None,
) -> plt.Figure:

    if color is None: color = BLUE
    B = np.array(B).flatten(); m = len(B)
    angles = np.linspace(0, 2 * np.pi, m, endpoint=False).tolist()
    ac = angles + [angles[0]]; vc = B.tolist() + [B[0]]
    has_R = R is not None and factor_names is not None and len(factor_names) > 0
    if figsize is None: figsize = (14, 5.8) if has_R else (7, 7)

    fig = plt.figure(figsize=figsize, facecolor="white")

    # 雷达
    ax = fig.add_subplot(1, 2 if has_R else 1, 1, projection="polar")
    ax.set_facecolor("white")
    ax.fill(ac, vc, alpha=0.18, color=color, zorder=2)
    ax.plot(ac, vc, "o-", linewidth=2.2, color=color, markersize=8,
            markerfacecolor="white", markeredgewidth=2.2, markeredgecolor=color,
            solid_capstyle="round", zorder=3)
    ax.set_xticks(angles)
    ax.set_xticklabels(grade_names, fontsize=10, fontweight="bold", color="#333333")
    ax.set_ylim(0, max(0.5, max(B) * 1.3)); ax.set_yticks([])
    ax.set_theta_offset(np.pi / 2); ax.set_theta_direction(-1)
    ax.grid(True, alpha=0.20, linestyle="--", linewidth=0.5, color="#BBBBBB")
    for j in range(m):
        ax.annotate(f"{B[j]:.3f}", xy=(angles[j], B[j]),
                    fontsize=9, fontweight="bold", color=color, ha="center",
                    textcoords="offset points", xytext=(0, 11),
                    path_effects=[withStroke(linewidth=2.5, foreground="white")])
    ax.set_title("B 向量", fontsize=12, fontweight="bold", color="#222222", pad=18)

    if has_R:
        ax2 = fig.add_subplot(1, 2, 2, facecolor="white")
        _draw_grouped_bars(ax2, R, factor_names, grade_names)
        ax2.set_title("因素隶属度", fontsize=12, fontweight="bold", color="#222222", pad=12)

    fig.suptitle(title, fontsize=14, fontweight="bold", color="#222222", y=1.01)
    fig.tight_layout(); _save(fig, save_path)
    return fig


def _draw_grouped_bars(ax, R, fn, gn):
    nf, m = R.shape; colors = _grade_colors(m)
    x = np.arange(nf); bw = 0.68 / m
    for j in range(m):
        vals = R[:, j]; off = (j - (m - 1) / 2) * bw
        ax.bar(x + off, vals, bw * 0.88, color=colors[j],
               label=gn[j], edgecolor="white", linewidth=0.4)
    ax.set_xticks(x); ax.set_xticklabels(fn, fontsize=9, color="#333333")
    ax.set_ylabel("隶属度", fontsize=9, color="#555555"); ax.set_ylim(0, 1.10)
    ax.legend(fontsize=7, loc="upper right", ncol=min(m, 5), frameon=False)
    ax.grid(axis="y", alpha=0.25, linestyle="--", linewidth=0.4, color="#CCCCCC")
    _clean_ax(ax)


# ═══════════════════════════════════════════
# 4. 堆叠柱状图
# ═══════════════════════════════════════════

def plot_stacked_bar(
    R, factor_names, grade_names,
    title="隶属度分布",
    horizontal=True, figsize=None, save_path=None,
) -> plt.Figure:

    n, m = R.shape; colors = _grade_colors(m)
    if figsize is None:
        figsize = (10, n * 0.65 + 2.5) if horizontal else (n * 1.2 + 3, 6.5)

    fig, ax = plt.subplots(figsize=figsize, facecolor="white")
    ax.set_facecolor("white")
    idx = np.arange(n); left = np.zeros(n)

    for j in range(m):
        vals = R[:, j]
        kw = dict(color=colors[j], label=grade_names[j],
                   edgecolor="white", linewidth=1.2, height=0.55, zorder=2)
        if horizontal:
            ax.barh(idx, vals, left=left, **kw)
            for i in range(n):
                if vals[i] > 0.08:
                    ax.text(left[i] + vals[i] / 2, i, f"{vals[i]:.2f}",
                            ha="center", va="center", fontsize=8.5, fontweight="bold",
                            color="white" if vals[i] > 0.5 else "#333333")
        else:
            ax.bar(idx, vals, bottom=left, width=0.55, **kw)
            for i in range(n):
                if vals[i] > 0.08:
                    ax.text(i, left[i] + vals[i] / 2, f"{vals[i]:.2f}",
                            ha="center", va="center", fontsize=8.5, fontweight="bold",
                            color="white" if vals[i] > 0.5 else "#333333")
        left += vals

    if horizontal:
        ax.set_yticks(idx); ax.set_yticklabels(factor_names, fontsize=10, color="#333333")
        ax.set_xlabel("隶属度", fontsize=9, color="#555555"); ax.set_xlim(0, 1.02)
        ax.invert_yaxis(); ax.grid(axis="x", alpha=0.25, linestyle="--", linewidth=0.4, color="#CCCCCC", zorder=0)
    else:
        ax.set_xticks(idx); ax.set_xticklabels(factor_names, fontsize=10, color="#333333")
        ax.set_ylabel("隶属度", fontsize=9, color="#555555"); ax.set_ylim(0, 1.02)
        ax.grid(axis="y", alpha=0.25, linestyle="--", linewidth=0.4, color="#CCCCCC", zorder=0)

    ax.legend(fontsize=8, loc="upper right", ncol=m, frameon=False)
    ax.set_title(title, fontsize=12, fontweight="bold", color="#222222", pad=12)
    _clean_ax(ax); ax.set_axisbelow(True)
    fig.tight_layout(); _save(fig, save_path)
    return fig


# ═══════════════════════════════════════════
# 5. 仪表盘
# ═══════════════════════════════════════════

def plot_gauge(
    score, grade_name,
    title="综合得分", min_val=0, max_val=100,
    figsize=(6.5, 5.5), save_path=None,
) -> plt.Figure:

    fig = plt.figure(figsize=figsize, facecolor="white")
    ax = fig.add_axes([0.08, 0.05, 0.84, 0.80], projection="polar", facecolor="white")
    ax.set_theta_zero_location("W"); ax.set_theta_direction(-1)

    # 颜色区段
    zones = [(0, 40, "#D55E00"), (40, 60, "#E69F00"), (60, 80, "#F0E442"),
             (80, 90, "#56B4E9"), (90, 100, "#0072B2")]
    ts = np.pi
    for lo, hi, zc in zones:
        a1 = ts - lo / max_val * np.pi; a2 = ts - hi / max_val * np.pi
        ax.fill_between(np.linspace(a2, a1, 80), 0.60, 0.82, color=zc, alpha=0.90, linewidth=0)

    arc = np.linspace(0, np.pi, 300)
    ax.plot(arc, [0.82] * 300, color="#333333", linewidth=2.0, solid_capstyle="round")
    ax.plot(arc, [0.60] * 300, color="#333333", linewidth=2.0, solid_capstyle="round")

    for t in np.linspace(0, max_val, 11):
        ang = ts - t / max_val * np.pi
        ax.plot([ang, ang], [0.68, 0.82], color="#333333", linewidth=0.9, solid_capstyle="round")
        ax.text(ang, 0.90, f"{int(t)}", ha="center", va="center",
                fontsize=7, color="#555555", fontweight="bold")

    needle = ts - score / max_val * np.pi
    ax.annotate("", xy=(needle, 0.78), xytext=(np.pi, 0),
                arrowprops=dict(arrowstyle="->", color=RED, lw=3.0, shrinkA=0, shrinkB=0,
                                connectionstyle="arc3,rad=0"))
    ax.plot(np.pi, 0, "o", color="#333333", markersize=12, zorder=10)
    ax.plot(np.pi, 0, "o", color="white", markersize=6, zorder=11)

    ax.set_ylim(0, 1.08); ax.set_yticks([]); ax.set_xticks([])
    ax.spines["polar"].set_visible(False); ax.grid(False)

    fig.text(0.5, 0.27, f"{score:.1f}", ha="center", va="center",
             fontsize=42, fontweight="bold", color=BLUE)
    fig.text(0.5, 0.17, grade_name, ha="center", va="center",
             fontsize=16, fontweight="bold", color="#222222")
    fig.text(0.5, 0.08, "分", ha="center", va="center", fontsize=11, color="#888888")
    fig.suptitle(title, fontsize=13, fontweight="bold", color="#222222", y=1.02)
    _save(fig, save_path)
    return fig


# ═══════════════════════════════════════════
# 6. 综合仪表盘
# ═══════════════════════════════════════════

def plot_dashboard(
    B, R, factor_names, grade_names, score, grade_name,
    weights=None, title="模糊综合评价结果总览",
    figsize=(19, 15), save_path=None,
) -> plt.Figure:

    m = len(grade_names); nf = len(factor_names); colors = _grade_colors(m)

    fig = plt.figure(figsize=figsize, facecolor="white")
    gs = fig.add_gridspec(2, 2, hspace=0.28, wspace=0.22,
                          left=0.05, right=0.98, top=0.91, bottom=0.04)

    # ── (0,0) 雷达 ──
    ax1 = fig.add_subplot(gs[0, 0], projection="polar"); ax1.set_facecolor("white")
    ang = np.linspace(0, 2 * np.pi, m, endpoint=False).tolist() + [0]
    vals = B.flatten().tolist() + [B[0]]
    ax1.fill(ang, vals, alpha=0.18, color=BLUE, zorder=2)
    ax1.plot(ang, vals, "o-", linewidth=2.2, color=BLUE, markersize=8,
             markerfacecolor="white", markeredgewidth=2.2, markeredgecolor=BLUE,
             solid_capstyle="round", zorder=3)
    ax1.set_xticks(ang[:-1]); ax1.set_xticklabels(grade_names, fontsize=10, fontweight="bold", color="#333333")
    ax1.set_ylim(0, max(0.5, max(vals) * 1.3)); ax1.set_yticks([])
    ax1.set_theta_offset(np.pi / 2); ax1.set_theta_direction(-1)
    ax1.grid(True, alpha=0.20, linestyle="--", linewidth=0.5, color="#CCCCCC")
    for j in range(m):
        ax1.annotate(f"{B[j]:.3f}", xy=(ang[j], B[j]), fontsize=9,
                     fontweight="bold", color=BLUE, ha="center",
                     textcoords="offset points", xytext=(0, 11),
                     path_effects=[withStroke(linewidth=2.5, foreground="white")])
    ax1.set_title("综合评价向量 B", fontsize=12, fontweight="bold", color="#222222", pad=18)

    # ── (0,1) 热力图 ──
    ax2 = fig.add_subplot(gs[0, 1]); ax2.set_facecolor("white")
    im = ax2.imshow(R, cmap="viridis", aspect="auto", vmin=0, vmax=1, origin="upper")
    for i in range(nf):
        for j in range(m):
            v = R[i, j]
            ax2.text(j, i, f"{v:.3f}", ha="center", va="center",
                     fontsize=9, fontweight="bold",
                     color="white" if v > 0.55 else "#222222")
    ax2.set_xticks(range(m)); ax2.set_xticklabels(grade_names, fontsize=9, color="#333333")
    ax2.set_yticks(range(nf)); ax2.set_yticklabels(factor_names, fontsize=9, color="#333333")
    ax2.tick_params(left=False, bottom=False)
    for s in ax2.spines.values(): s.set_visible(False)
    cbar = fig.colorbar(im, ax=ax2, shrink=0.82, pad=0.02, aspect=32)
    cbar.set_label("隶属度", fontsize=9); cbar.ax.tick_params(labelsize=7.5)
    cbar.outline.set_linewidth(0.4)
    ax2.set_title("评价矩阵 R", fontsize=12, fontweight="bold", color="#222222", pad=10)

    # ── (1,0) 堆叠柱状图 ──
    ax3 = fig.add_subplot(gs[1, 0]); ax3.set_facecolor("white")
    idx = np.arange(nf); left = np.zeros(nf)
    for j in range(m):
        vals = R[:, j]
        ax3.barh(idx, vals, left=left, color=colors[j], label=grade_names[j],
                 edgecolor="white", linewidth=1.2, height=0.55, zorder=2)
        for i in range(nf):
            if vals[i] > 0.09:
                ax3.text(left[i] + vals[i] / 2, i, f"{vals[i]:.2f}",
                         ha="center", va="center", fontsize=8, fontweight="bold",
                         color="white" if vals[i] > 0.5 else "#333333")
        left += vals
    ax3.set_yticks(idx); ax3.set_yticklabels(factor_names, fontsize=9, color="#333333")
    ax3.set_xlabel("隶属度", fontsize=9, color="#555555"); ax3.set_xlim(0, 1.02)
    ax3.invert_yaxis()
    ax3.legend(fontsize=7.5, loc="upper right", ncol=m if m <= 5 else 3, frameon=False)
    ax3.set_title("因素隶属度分布", fontsize=12, fontweight="bold", color="#222222", pad=10)
    ax3.grid(axis="x", alpha=0.25, linestyle="--", linewidth=0.4, color="#CCCCCC")
    _clean_ax(ax3); ax3.set_axisbelow(True)

    # ── (1,1) 得分 ──
    ax4 = fig.add_subplot(gs[1, 1]); ax4.set_facecolor("white")
    ax4.set_xlim(0, 10); ax4.set_ylim(0, 10); ax4.axis("off")

    ax4.text(5, 8.6, f"{score:.1f}", ha="center", va="center",
             fontsize=56, fontweight="bold", color=BLUE)
    ax4.text(5, 7.5, "分", ha="center", va="center", fontsize=14, color="#888888")
    ax4.text(5, 6.8, grade_name, ha="center", va="center",
             fontsize=18, fontweight="bold", color="#222222")
    ax4.axhline(y=6.0, xmin=0.1, xmax=0.9, color="#DDDDDD", linewidth=0.6)

    if weights is not None:
        ax4.text(5, 5.5, "指标权重", ha="center", va="center",
                 fontsize=11, fontweight="bold", color="#222222")
        nw = len(weights)
        wn = factor_names[:nw] if nf >= nw else factor_names + [f"W{i+1}" for i in range(nw - nf)]
        for i in range(nw):
            y = 4.8 - i * 0.55; wv = weights[i]
            ax4.barh(y, 1, height=0.26, left=1.5, color="#EEEEEE", alpha=0.6, zorder=0)
            ax4.barh(y, wv, height=0.26, left=1.5,
                     color=_grade_colors(nw)[i] if nw <= 7 else BLUE, alpha=0.85, zorder=1)
            ax4.text(1.35, y, wn[i], ha="right", va="center", fontsize=8, color="#333333")
            ax4.text(9.2, y, f"{wv:.3f}", ha="right", va="center",
                     fontsize=8, fontweight="bold", color="#333333")

    for s in ax4.spines.values():
        s.set_visible(True); s.set_color("#DDDDDD"); s.set_linewidth(0.5)
    ax4.set_title("综合得分", fontsize=12, fontweight="bold", color="#222222", pad=10)

    fig.suptitle(title, fontsize=16, fontweight="bold", color="#222222", y=0.97)
    _save(fig, save_path)
    return fig


# ═══════════════════════════════════════════
# 7. 多方案对比
# ═══════════════════════════════════════════

def plot_score_comparison(
    scores: Dict, grades: Dict,
    title="多方案综合评价得分对比",
    figsize=(10, 6), save_path=None,
) -> plt.Figure:

    names = list(scores.keys()); vals = [scores[n] for n in names]
    glist = [grades[n] for n in names]
    uniq = list(dict.fromkeys(glist))
    gcolors = _grade_colors(len(uniq))
    gmap = {g: gcolors[i % len(gcolors)] for i, g in enumerate(uniq)}
    bc = [gmap[g] for g in glist]

    fig, ax = plt.subplots(figsize=figsize, facecolor="white")
    ax.set_facecolor("white")
    x = np.arange(len(names))
    ax.bar(x, vals, color=bc, edgecolor="white", linewidth=1.0, width=0.50, zorder=3)

    avg = np.mean(vals)
    ax.axhline(y=avg, color="#999999", linestyle="--", linewidth=1.0, alpha=0.6)
    ax.text(len(names) - 0.4, avg + 2, f"均值 {avg:.1f}", fontsize=8.5, color="#888888")

    for i, (val, g) in enumerate(zip(vals, glist)):
        ax.text(i, val + 3, f"{val:.1f} ({g})", ha="center",
                fontsize=9.5, fontweight="bold", color=gmap[g])

    ax.set_xticks(x); ax.set_xticklabels(names, fontsize=10, color="#333333")
    ax.set_ylabel("综合得分 (百分制)", fontsize=10, color="#555555")
    ax.set_ylim(0, max(105, max(vals) * 1.30))
    ax.set_title(title, fontsize=13, fontweight="bold", color="#222222", pad=14)
    ax.grid(axis="y", alpha=0.25, linestyle="--", linewidth=0.4, color="#CCCCCC", zorder=0)
    ax.set_axisbelow(True); _clean_ax(ax)

    from matplotlib.patches import Patch as Pt
    ax.legend([Pt(color=gmap[g]) for g in uniq], uniq,
              fontsize=8.5, loc="upper right", frameon=False, title="评价等级")
    fig.tight_layout(); _save(fig, save_path)
    return fig


# ═══════════════════════════════════════════
# 8. 气泡矩阵
# ═══════════════════════════════════════════

def plot_factor_waterfall(
    B, R, factor_names, grade_names,
    title="因素贡献分析",
    figsize=(11, 6), save_path=None,
) -> plt.Figure:

    m = len(grade_names); nf = len(factor_names)
    colors = _grade_colors(m)
    dom = np.argmax(R, axis=1); contrib = np.max(R, axis=1)

    fig = plt.figure(figsize=figsize, facecolor="white")
    gs = fig.add_gridspec(1, 2, width_ratios=[1, 1.1], wspace=0.30)

    # 左: 气泡
    axl = fig.add_subplot(gs[0, 0]); axl.set_facecolor("white")
    for i in range(nf):
        for j in range(m):
            v = R[i, j]; r = v * 0.42; a = 0.12 + v * 0.72
            axl.add_patch(plt.Circle((j, i), r, facecolor=colors[j], alpha=a,
                           edgecolor="#DDDDDD", linewidth=0.4, zorder=2))
    for i in range(nf):
        jm = int(dom[i]); vm = R[i, jm]
        axl.plot(jm, i, "D", color=colors[jm], markersize=vm * 18 + 5,
                 markeredgecolor="#333333", markeredgewidth=1.0, zorder=5)
        axl.text(jm, i, f"{vm:.2f}", ha="center", va="center",
                 fontsize=8, fontweight="bold", color="#222222", zorder=6)
    axl.set_xticks(range(m)); axl.set_xticklabels(grade_names, fontsize=9, color="#333333")
    axl.set_yticks(range(nf)); axl.set_yticklabels(factor_names, fontsize=9, color="#333333")
    axl.set_xlim(-0.6, m - 0.4); axl.set_ylim(nf - 0.5, -0.5)
    axl.set_title("因素-等级气泡图", fontsize=11, fontweight="bold", color="#222222", pad=10)
    _clean_ax(axl)

    # 右: 主导等级
    axr = fig.add_subplot(gs[0, 1]); axr.set_facecolor("white")
    yp = np.arange(nf)
    axr.barh(yp, contrib, color=[colors[int(d)] for d in dom],
             edgecolor="white", linewidth=1.0, height=0.55, zorder=3)
    for i, (val, d) in enumerate(zip(contrib, dom)):
        axr.text(val + 0.018, i, f"{val:.2f}  ({grade_names[int(d)]})",
                 va="center", fontsize=8.5, fontweight="bold", color="#333333")
    axr.set_yticks(yp); axr.set_yticklabels(factor_names, fontsize=9, color="#333333")
    axr.set_xlabel("最大隶属度", fontsize=9, color="#555555")
    axr.set_xlim(0, max(contrib) * 1.42); axr.invert_yaxis()
    axr.set_title("主导等级与强度", fontsize=11, fontweight="bold", color="#222222", pad=10)
    axr.grid(axis="x", alpha=0.25, linestyle="--", linewidth=0.4, color="#CCCCCC")
    _clean_ax(axr)

    fig.suptitle(title, fontsize=13, fontweight="bold", color="#222222", y=1.02)
    _save(fig, save_path)
    return fig
