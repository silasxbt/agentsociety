"""规则层参数扫描的折线图：延续概率（3.3 节）与启动时机（3.5 节）。

只读论文 numbers.tex 所用的同一批冻结结果，不重算：
- tests/scan_post_persist_result.json
- tests/scan_timing_result.json
输出：figures/fig_post_persist.{png,pdf}、figures/fig_timing.{png,pdf}
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

EXP = Path(__file__).resolve().parents[1]
OUT = EXP / "figures"
TESTS = EXP / "tests"

plt.rcParams.update({
    "font.sans-serif": ["PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", "sans-serif"],
    "font.family": "sans-serif",
    "axes.unicode_minus": False,
    "font.size": 8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.alpha": 0.2,
    "grid.linewidth": 0.5,
    "legend.frameon": False,
    "savefig.dpi": 300,
    "pdf.fonttype": 42,
})

# 与其他图一致的组别配色
COLORS = {"none": "#666666", "casework": "#0072B2", "timebank": "#009E73",
          "platform": "#D55E00"}
NAMES = {"none": "不干预", "casework": "社工探访", "timebank": "互助结对", "platform": "志愿匹配"}


def save(fig, name: str) -> None:
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"{name}.{ext}", bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


def post_persist() -> None:
    """小提琴图：各延续概率下 20 个种子的撤出后孤立率分布。"""
    d = json.loads((TESTS / "scan_post_persist_seeds.json").read_text(encoding="utf-8"))
    pps = sorted(d["timebank"], key=float)
    data = [[100 * v for v in d["timebank"][k]] for k in pps]
    none = 100 * sum(d["none"]) / len(d["none"])
    cw = 100 * sum(d["casework"]) / len(d["casework"])
    fig, ax = plt.subplots(figsize=(3.3, 2.2))
    pos = list(range(len(pps)))
    vp = ax.violinplot(data, positions=pos, widths=0.75, showextrema=False)
    for body in vp["bodies"]:
        body.set_facecolor(COLORS["timebank"]); body.set_alpha(0.28); body.set_edgecolor(COLORS["timebank"]); body.set_linewidth(0.6)
    import random
    rng = random.Random(0)
    for x, ys in zip(pos, data):
        ax.scatter([x + rng.uniform(-0.09, 0.09) for _ in ys], ys, s=4, color=COLORS["timebank"], alpha=0.55, lw=0)
        m = sum(ys) / len(ys)
        ax.plot([x - 0.22, x + 0.22], [m, m], color="#222", lw=1.3)
        ax.text(x + 0.26, m, f"{m:.1f}", fontsize=6, va="center", color="#222")
    ax.axhline(none, color=COLORS["none"], ls="--", lw=0.9)
    ax.axhline(cw, color=COLORS["casework"], ls=":", lw=1.1)
    ax.text(1.02, none, f"{NAMES['none']} {none:.1f}", color=COLORS["none"], fontsize=6.5,
            va="bottom", ha="left", transform=ax.get_yaxis_transform())
    ax.text(1.02, cw, f"{NAMES['casework']} {cw:.1f}", color=COLORS["casework"], fontsize=6.5,
            va="top", ha="left", transform=ax.get_yaxis_transform())
    ax.set_xticks(pos, [str(float(k)).rstrip("0").rstrip(".") if float(k) not in (0.0, 1.0) else f"{float(k):.1f}" for k in pps])
    ax.set_ylim(bottom=0)
    ax.set_xlabel("互助结对撤出后的延续概率 post_persist", fontsize=7)
    ax.set_ylabel("撤出后孤立率（%）", fontsize=7)
    ax.grid(axis="x", visible=False)
    ax.minorticks_off()
    save(fig, "fig_post_persist")


def timing() -> None:
    """误差棒图：各启动月的两年平均孤立率均值与 95% 区间（20 种子）。"""
    d = json.loads((TESTS / "scan_timing_result.json").read_text(encoding="utf-8"))
    none = 100 * d["baseline"]["none"]["overall_isolation_rate"]["mean"]
    fig, ax = plt.subplots(figsize=(3.3, 2.2))
    ax.axhspan(0, 0, alpha=0)
    ax.axhline(none, color=COLORS["none"], ls="--", lw=0.9)
    ax.text(1.02, none, f"{NAMES['none']} {none:.1f}", color=COLORS["none"], fontsize=6.5,
            va="center", ha="left", transform=ax.get_yaxis_transform())
    offs = {"casework": -0.32, "timebank": 0.0, "platform": 0.32}
    starts = [3, 5, 7, 9, 12]
    for cond in ("casework", "timebank", "platform"):
        xs, ys, es = [], [], []
        for i, st in enumerate(starts):
            r = d["timing_scan"][f"start{st}_{cond}"]["overall_isolation_rate"]
            xs.append(i + offs[cond]); ys.append(100 * r["mean"])
            es.append(100 * 1.96 * r["sd"] / r["n"] ** 0.5)
        ax.errorbar(xs, ys, yerr=es, fmt="o", ms=3.2, color=COLORS[cond], elinewidth=0.9,
                    capsize=1.8, capthick=0.8, label=NAMES[cond])
    ax.axvspan(2 - 0.5, 2 + 0.5, color="#eee", zorder=0)
    ax.text(2, 0.5, "主批次", fontsize=6, color="#777", ha="center", va="bottom")
    ax.set_xticks(range(len(starts)), [str(s) for s in starts])
    ax.set_xlim(-0.6, len(starts) - 0.4)
    ax.set_ylim(0, 17)
    ax.set_xlabel("干预启动月（时长 12 个月）", fontsize=7)
    ax.set_ylabel("两年平均孤立率（%）", fontsize=7)
    ax.legend(fontsize=6, loc="upper center", bbox_to_anchor=(0.5, 1.16), ncol=3, handletextpad=0.2, columnspacing=0.8)
    ax.grid(axis="x", visible=False)
    ax.minorticks_off()
    save(fig, "fig_timing")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    post_persist()
    timing()
    print(f"折线图已写入 {OUT}（fig_post_persist、fig_timing）")
