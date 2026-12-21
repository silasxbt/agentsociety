"""把论文表 1（分窗口孤立率）和表 2（撤出后关系去向）画成统计图。

数据只读 paper/numbers.tex 中的冻结宏，不重算任何数字；
因此须在 gen_paper_numbers.py / layer_numbers.py 之后运行。
输出：figures/fig_main_windows.{png,pdf}、figures/fig_rel_layers.{png,pdf}（中文版）
"""
from __future__ import annotations

import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

EXP = Path(__file__).resolve().parents[1]
OUT = EXP / "figures"
NUMBERS = EXP / "paper" / "numbers.tex"

plt.rcParams.update({
    "font.sans-serif": ["PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", "sans-serif"],
    "font.family": "sans-serif",
    "axes.unicode_minus": False,
    "font.size": 8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.grid.axis": "y",
    "axes.axisbelow": True,
    "grid.alpha": 0.2,
    "grid.linewidth": 0.5,
    "legend.frameon": False,
    "savefig.dpi": 300,
    "pdf.fonttype": 42,
})

# 与 make_figures.py 的条件配色一致；干预期实色，撤出期浅色
COLORS = {"none": "#666666", "casework": "#0072B2", "timebank": "#009E73",
          "platform": "#D55E00"}
LIGHT_ALPHA = 0.35  # 保留给旧调用；撤出期改用与白色混合的实色


def light(c: str, w: float = 0.6) -> str:
    """颜色与白色按 w 混合，得到不透明浅色（避免半透明叠边）。"""
    from matplotlib.colors import to_rgb, to_hex
    r, g, b = to_rgb(c)
    return to_hex((r + (1 - r) * w, g + (1 - g) * w, b + (1 - b) * w))


def load_macros() -> dict[str, str]:
    text = NUMBERS.read_text(encoding="utf-8")
    return dict(re.findall(r"\\newcommand\{\\([A-Za-z]+)\}\{([^}]*)\}", text))


def num(m: dict[str, str], key: str) -> float:
    return float(m[key].replace("+", ""))


def bar_pair(ax, xs, iv, post, colors, width=0.38, fmt="{:.1f}", fontsize=6.5, label_offset=0.0):
    """每组两根柱：干预期（实）/ 撤出期（浅），柱顶标数值。"""
    for x, a, b, c in zip(xs, iv, post, colors):
        ax.bar(x - width / 2, a, width, color=c)
        ax.bar(x + width / 2, b, width, color=c, alpha=LIGHT_ALPHA,
               edgecolor=c, linewidth=0.6)
        for xx, v in ((x - width / 2, a), (x + width / 2, b)):
            ax.text(xx, v + (label_offset if v >= 0 else -label_offset), fmt.format(v), ha="center",
                    va="bottom" if v >= 0 else "top", fontsize=fontsize)


def legend_handles(ax, iv_label, post_label):
    from matplotlib.patches import Patch
    return [Patch(color="#555", lw=0), Patch(color=light("#555"), lw=0)], [iv_label, post_label]


def seed_windows() -> dict:
    """各条件各种子的干预期 / 撤出期孤立率均值（%），取自 tmp/batch/comparison.json。"""
    import json
    path = EXP / "tmp" / "batch" / "comparison.json"
    if not path.exists():
        return {}
    traj = json.loads(path.read_text(encoding="utf-8"))["trajectories"]["isolation_rate"]
    out = {}
    for cond, rows in traj.items():
        seeds = sorted({sv["seed"] for r in rows for sv in r["seed_values"]})
        res = {"iv": [], "post": []}
        for key, (a, b) in (("iv", (7, 18)), ("post", (19, 24))):
            for sd in seeds:
                v = [sv["value"] for r in rows if a <= r["month"] <= b
                     for sv in r["seed_values"] if sv["seed"] == sd]
                if v:
                    res[key].append(100 * sum(v) / len(v))
        out[cond] = res
    return out


def hdumbbell(ax, labels, iv, post, colors, dec=1, seeds=None, pad=1.42):
    """横向哑铃图：实心点干预期，空心点撤出后，连线为两期之差；seeds 为各行
    (干预期种子值, 撤出期种子值)，以小灰点叠加离散度。"""
    ys = list(range(len(labels)))[::-1]
    hi = max(iv + post + [v for sv in (seeds or []) for vs in sv for v in vs])
    for i, (y, a, b, c) in enumerate(zip(ys, iv, post, colors)):
        ax.plot([a, b], [y, y], color=light(c, 0.45), lw=2.4, solid_capstyle="round", zorder=1)
        if seeds:
            si, sp = seeds[i]
            ax.scatter(si, [y + 0.18] * len(si), s=6, color="#999", lw=0, zorder=2)
            ax.scatter(sp, [y - 0.18] * len(sp), s=6, color="#999", lw=0, zorder=2)
        ax.scatter([a], [y], s=28, color=c, lw=0, zorder=3)
        ax.scatter([b], [y], s=28, facecolor="white", edgecolor=c, lw=1.2, zorder=3)
        ax.text(hi * pad * 0.985, y, f"{a:.{dec}f}→{b:.{dec}f}", va="center", ha="right",
                fontsize=5.2, color="#444")
    ax.set_yticks(ys, labels)
    ax.set_ylim(-0.6, len(labels) - 0.4)
    ax.tick_params(axis="y", length=0, labelsize=6.5)
    ax.tick_params(axis="x", labelsize=6.3)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", alpha=0.2, lw=0.5)
    ax.minorticks_off()
    return hi


def period_legend(fig_or_ax, extra=None, **kw):
    from matplotlib.lines import Line2D
    g = "#555"
    h = [Line2D([], [], marker="o", ls="", color=g, ms=4.5),
         Line2D([], [], marker="o", ls="", mfc="white", mec=g, mew=1.1, ms=4.5)]
    lab = ["干预期（实心）", "撤出后（空心）"]
    if extra:
        h.append(Line2D([], [], marker="o", ls="", color="#999", ms=2.5)); lab.append(extra)
    fig_or_ax.legend(h, lab, **kw)


def main_windows(m: dict[str, str]) -> None:
    """表 1：四条件干预期 / 撤出期孤立率，斜率图。单栏宽。"""
    conds = [("none", "None", "不干预"), ("casework", "Casework", "社工探访"),
             ("timebank", "Timebank", "互助结对"), ("platform", "Platform", "志愿匹配")]
    iv = [num(m, f"IsoIv{k}") for _, k, _ in conds]
    post = [num(m, f"IsoPost{k}") for _, k, _ in conds]
    ns = [m[f"N{k}"] for _, k, _ in conds]
    sw = seed_windows()
    fig, ax = plt.subplots(figsize=(3.3, 2.4))
    for (c, _, zh), a, b, n in zip(conds, iv, post, ns):
        si, sp = sw.get(c, {}).get("iv", []), sw.get(c, {}).get("post", [])
        for x, y in zip(si, sp):
            ax.plot([0, 1], [x, y], color=light(COLORS[c], 0.55), lw=0.7, zorder=1)
        ax.plot([0, 1], [a, b], color=COLORS[c], lw=2.0, marker="o", ms=4.5, zorder=3)
    # 撤出期右侧标签：值接近时错开
    order = sorted(range(4), key=lambda i: post[i])
    ylab, last = {}, -1e9
    for i in order:
        y = max(post[i], last + 2.2); ylab[i] = y; last = y
    lo, last = {}, -1e9
    for i in sorted(range(4), key=lambda i: iv[i]):
        y = max(iv[i], last + 2.2); lo[i] = y; last = y
    for i, (c, _, zh) in enumerate(conds):
        ax.text(-0.05, lo[i], f"{zh} {iv[i]:.1f}", ha="right", va="center", fontsize=6.3, color=COLORS[c])
    for i, (c, _, zh) in enumerate(conds):
        ax.text(1.05, ylab[i], f"{post[i]:.1f}（n={ns[i]}）", ha="left", va="center",
                fontsize=6.3, color=COLORS[c])
    ax.set_xticks([0, 1], ["干预期\n第 7–18 月", "撤出期\n第 19–24 月"])
    ax.set_xlim(-0.55, 1.5)
    ax.set_ylim(0, 40)
    ax.set_ylabel("孤立率（%）", fontsize=7)
    ax.tick_params(axis="x", length=0, labelsize=6.8)
    ax.spines["bottom"].set_visible(False)
    ax.minorticks_off()
    fig.tight_layout(pad=0.3)
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"fig_main_windows.{ext}")
    plt.close(fig)


def rel_layers(m: dict[str, str]) -> None:
    """表 2 的图版：上排规则层、下排焦点层；列为家庭 / 邻里朋友 / 服务关系。

    a 为相对不干预的差，用横向发散条形；其余五格比较同一组别在两个窗口的水平，
    用横向哑铃图：实心点为干预期，空心点为撤出后，连线长度即变化量。
    两排指标口径不同（规则层为获得的情感接触，焦点层为主动联系），横轴各自独立。
    """
    from matplotlib.lines import Line2D
    from matplotlib.ticker import MaxNLocator

    fig, axes = plt.subplots(2, 3, figsize=(6.9, 4.9),
                             gridspec_kw={"hspace": 0.62, "wspace": 0.62})

    def style(ax, labels, title):
        ys = list(range(len(labels)))[::-1]
        ax.set_yticks(ys, labels)
        ax.tick_params(axis="y", length=0, labelsize=6.5)
        ax.tick_params(axis="x", labelsize=6.2)
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", alpha=0.2, lw=0.5)
        ax.xaxis.set_major_locator(MaxNLocator(nbins=4))
        ax.set_ylim(-0.6, len(labels) - 0.4)
        ax.set_title(title, fontsize=8)
        ax.minorticks_off()
        return ys

    def heat(ax, labels, iv, post, colors, title, dec=2):
        """热力图：行为组别，列为干预期 / 撤出后，色深表示每月次数。"""
        import numpy as np
        vals = np.array([iv, post]).T
        ax.imshow(vals, cmap="Greys", vmin=0, vmax=vals.max() * 1.25, aspect="auto")
        for i in range(vals.shape[0]):
            for j in range(2):
                v = vals[i, j]
                ax.text(j, i, f"{v:.{dec}f}", ha="center", va="center", fontsize=6,
                        color="white" if v > vals.max() * 0.62 else "#222")
        ax.set_yticks(range(len(labels)), labels)
        for t, c in zip(ax.get_yticklabels(), colors):
            t.set_color(c)
        ax.set_xticks([0, 1], ["干预期", "撤出后"])
        ax.xaxis.tick_top()
        ax.tick_params(length=0, labelsize=6.3)
        ax.grid(False)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_title(title, fontsize=8, pad=14)
        ax.minorticks_off()

    # ---- 上排：规则层 ----
    rule_rows = [("None", "不干预", "none"), ("Cw", "社工探访", "casework"),
                 ("CwNolink", "社工不联结", "casework"),
                 ("Tb", "互助结对", "timebank"), ("TbZero", "互助置零", "timebank"),
                 ("Pf", "志愿匹配", "platform")]
    base_iv, base_post = num(m, "LyNoneFamIv"), num(m, "LyNoneFamPost")
    fam_rows = rule_rows[1:]
    ax = axes[0, 0]
    ys = style(ax, [r[1] for r in fam_rows], "家庭：相对不干预的变化量")
    h = 0.36
    for y, (k, _, c) in zip(ys, fam_rows):
        a = num(m, f"Ly{k}FamIv") - base_iv
        b = num(m, f"Ly{k}FamPost") - base_post
        ax.barh(y + h / 2, a, h, color=COLORS[c], lw=0)
        ax.barh(y - h / 2, b, h, color=light(COLORS[c]), lw=0)
        for yy, v in ((y + h / 2, a), (y - h / 2, b)):
            ax.text(v + (0.006 if v >= 0 else -0.006), yy, f"{v:+.2f}", va="center",
                    ha="left" if v >= 0 else "right", fontsize=4.8, color="#444")
    ax.axvline(0, color="#222", lw=0.8)
    ax.set_xlim(-0.09, 0.24)

    heat(axes[0, 1], [r[1] for r in rule_rows],
             [num(m, f"Ly{k}PeerIv") for k, _, _ in rule_rows],
             [num(m, f"Ly{k}PeerPost") for k, _, _ in rule_rows],
             [COLORS[r[2]] for r in rule_rows], "邻里朋友")
    svc = [("社工", "CwSw", "casework"), ("社工不联结", "CwNolinkSw", "casework"),
           ("结对", "TbPair", "timebank"), ("结对置零", "TbZeroPair", "timebank"),
           ("志愿者", "PfVol", "platform")]
    heat(axes[0, 2], [s[0] for s in svc], [num(m, f"Ly{k}Iv") for _, k, _ in svc],
             [num(m, f"Ly{k}Post") for _, k, _ in svc], [COLORS[c] for *_, c in svc], "服务关系")

    # ---- 下排：焦点层 ----
    llm_rows = [("None", "不干预", "none"), ("Cw", "社工探访", "casework"),
                ("Tb", "互助结对", "timebank"), ("Pf", "志愿匹配", "platform")]
    llabels = [f"{r[1]} (n={m['LyLlmN' + r[0]]})" for r in llm_rows]
    lcols = [COLORS[r[2]] for r in llm_rows]
    for ax, layer, title in ((axes[1, 0], "Fam", "家庭"), (axes[1, 1], "Peer", "邻里朋友")):
        heat(ax, llabels, [num(m, f"LyLlm{k}{layer}Iv") for k, _, _ in llm_rows],
                 [num(m, f"LyLlm{k}{layer}Post") for k, _, _ in llm_rows], lcols, title)
    lsvc = [("社工", "CwSw", "casework"), ("结对", "TbPair", "timebank"),
            ("志愿者", "PfVol", "platform")]
    heat(axes[1, 2], [s[0] for s in lsvc], [num(m, f"LyLlm{k}Iv") for _, k, _ in lsvc],
             [num(m, f"LyLlm{k}Post") for _, k, _ in lsvc], [COLORS[c] for *_, c in lsvc], "服务关系")

    for i, ax in enumerate(axes.flat):
        ax.text(-0.02, 1.08, "abcdef"[i], transform=ax.transAxes, fontsize=9,
                fontweight="bold", ha="right", va="bottom")
        if i == 0:
            ax.set_xlabel("次/月", fontsize=6.2, color="#555", labelpad=1)

    fig.subplots_adjust(left=0.15, right=0.99, top=0.84, bottom=0.08)
    for row, txt in ((0, "A  规则层\n获得的情感接触"), (1, "B  焦点层\n主动联系")):
        bb = axes[row, 0].get_position()
        fig.text(0.018, (bb.y0 + bb.y1) / 2, txt, rotation=90, ha="center", va="center",
                 fontsize=8, fontweight="bold", linespacing=1.4)
    g = "#555"
    handles = [Line2D([], [], marker="o", ls="", color=COLORS[k], ms=5) for k in
               ("none", "casework", "timebank", "platform")]
    labels = ["不干预", "社工探访", "互助结对", "志愿匹配"]
    from matplotlib.patches import Patch
    handles += [Patch(color=g), Patch(color=light(g))]
    labels += ["a 干预期（深色条）", "a 撤出后（浅色条）"]
    fig.legend(handles, labels, loc="upper center", ncol=6, fontsize=6.5,
               bbox_to_anchor=(0.56, 1.0), handletextpad=0.3, columnspacing=1.0)
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"fig_rel_layers.{ext}")
    plt.close(fig)


def arrows(ax, labels, iv, post, colors, dec=1):
    """箭头图：箭尾为干预期，箭头指向撤出后，长度即两期之差。"""
    ys = list(range(len(labels)))[::-1]
    hi = max(iv + post)
    for y, a, b, c in zip(ys, iv, post, colors):
        if abs(b - a) > 1e-9:
            ax.annotate("", xy=(b, y), xytext=(a, y),
                        arrowprops=dict(arrowstyle="-|>,head_width=0.25,head_length=0.5",
                                        color=c, lw=1.6, shrinkA=0, shrinkB=0))
        ax.plot([a], [y], marker="|", ms=7, mew=1.6, color=c)
        ax.text(hi * 1.4, y, f"{a:.{dec}f}→{b:.{dec}f}", va="center", ha="right",
                fontsize=5.2, color="#444")
    ax.set_yticks(ys, labels)
    ax.set_ylim(-0.6, len(labels) - 0.4)
    ax.set_xlim(0, hi * 1.42)
    ax.tick_params(axis="y", length=0, labelsize=6.5)
    ax.tick_params(axis="x", labelsize=6.3)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", alpha=0.2, lw=0.5)
    ax.minorticks_off()


def combo(m: dict[str, str]) -> None:
    """表：干预组合。a 规则层孤立率，b 规则层撤出后孤独感，c LLM 层孤立率（单 run，无 F 组）。

    a、c 为横向哑铃图；b 只有撤出后一个值，用点图。"""
    groups = list("ABCDEF")
    names = {"A": "A 不干预", "B": "B 社工", "C": "C 互助", "D": "D 社工→互助",
             "E": "E 同时", "F": "F 互助→社工"}
    col = {"A": COLORS["none"], "B": COLORS["casework"], "C": COLORS["timebank"],
           "D": "#56B4E9", "E": "#CC79A7", "F": "#E69F00"}
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.6),
                             gridspec_kw={"width_ratios": [5, 4, 5], "wspace": 0.55})

    ax = axes[0]
    arrows(ax, [names[g] for g in groups], [num(m, f"CbIv{g}") for g in groups],
           [num(m, f"CbPost{g}") for g in groups], [col[g] for g in groups])
    ax.set_title("规则层孤立率（%）", fontsize=8)

    ax = axes[1]
    lon = [num(m, f"CbLonPost{g}") for g in groups]
    ys = list(range(6))[::-1]
    for y, g, v in zip(ys, groups, lon):
        ax.plot([0.2, v], [y, y], color=col[g], lw=1.2, zorder=1)
        ax.scatter([v], [y], s=30, color=col[g], lw=0, zorder=3)
        ax.text(v + 0.006, y, f"{v:.3f}", va="center", ha="left", fontsize=5.2, color="#444")
    ax.set_yticks(ys, [names[g] for g in groups])
    ax.set_ylim(-0.6, 5.6)
    ax.set_xlim(0.2, 0.37)
    ax.tick_params(axis="y", length=0, labelsize=6.5); ax.tick_params(axis="x", labelsize=6.3)
    ax.grid(axis="y", visible=False); ax.grid(axis="x", alpha=0.2, lw=0.5); ax.minorticks_off()
    ax.set_title("规则层撤出后孤独感", fontsize=8)

    ax = axes[2]
    lg = list("ABCDE")
    arrows(ax, [names[g] for g in lg], [num(m, f"CbLlmIv{g}") for g in lg],
           [num(m, f"CbLlmPost{g}") for g in lg], [col[g] for g in lg])
    ax.set_title("LLM 层孤立率（%，单 run）", fontsize=8)
    for i, ax in enumerate(axes):
        ax.text(-0.02, 1.08, "abc"[i], transform=ax.transAxes, fontsize=9,
                fontweight="bold", ha="right", va="bottom")
    from matplotlib.lines import Line2D
    fig.legend([Line2D([], [], marker="|", ls="", color="#555", ms=7, mew=1.6),
                Line2D([], [], marker=">", ls="", color="#555", ms=5)],
               ["干预期（竖线）", "撤出后（箭头）"], loc="upper center", ncol=2, fontsize=7,
               bbox_to_anchor=(0.5, 0.99))
    fig.subplots_adjust(left=0.09, right=0.99, top=0.78, bottom=0.12)
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"fig_combo.{ext}")
    plt.close(fig)


def main() -> int:
    m = load_macros()
    main_windows(m)
    rel_layers(m)
    combo(m)
    print(f"表图已写入 {OUT}（fig_main_windows、fig_rel_layers）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
