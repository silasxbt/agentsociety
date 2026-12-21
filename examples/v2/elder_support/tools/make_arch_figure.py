#!/usr/bin/env python3
"""论文架构图：分层（LLM 焦点层 / 规则层）、环境路由、数据锚定与科学性纪律回路。

输出：figures/fig0_architecture.png（中文）、figures/fig0_architecture_en.png（英文）
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

plt.rcParams["font.sans-serif"] = ["PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
OUT = Path(__file__).resolve().parents[1] / "figures"

TEXT = {
    "zh": {
        "survey": "调查数据",
        "profiles": "画像生成",
        "focal": "焦点层",
        "rules": "规则层",
        "router": "环境路由",
        "env": "变量与实验设计",
        "trace": "数据收集",
        "gate": "科学性检验",
        "loop": "提案评估",
        "ask": "环境请求",
        "tools": "工具调用",
        "auto": "规则接触",
        "dyn": "动力学参数",
        "fit": "调查靶标",
        "title": "",
    },
    "en": {
        "survey": "Survey data",
        "profiles": "Persona generation",
        "focal": "Focal layer",
        "rules": "Rule layer",
        "router": "Environment routing",
        "env": "Variables & design",
        "trace": "Data collection",
        "gate": "Validity check",
        "loop": "Proposal evaluation",
        "ask": "env request",
        "tools": "tool calls",
        "auto": "rules",
        "dyn": "dynamics params",
        "fit": "survey targets",
        "title": "",
    },
}

COLORS = {"data": "#e8eef7", "llm": "#fde7d4", "rule": "#e3f1e3", "env": "#f2f2f2", "disc": "#efe6f7"}


SCALE = {"v": 1.0}


def box(ax, x, y, w, h, text, color, fs=12):
    fs *= SCALE["v"]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=color, ec="#555", lw=0.9))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, linespacing=1.35)


def arrow(ax, p, q, label="", fs=7.5, off=(0, 0.12)):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=11, lw=1.0, color="#333"))
    if label:
        ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], label,
                ha="center", va="center", fontsize=fs, color="#333")


def elbow(ax, pts, label="", fs=7.5, at=None, off=(0, 0.12)):
    """直角折线箭头：pts 为折点序列，最后一段带箭头。"""
    for a, b in zip(pts[:-2], pts[1:-1]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color="#333", lw=1.0, solid_capstyle="butt")
    ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=11, lw=1.0,
                                 color="#333", shrinkA=0, shrinkB=0))
    if label:
        a, b = pts[at] if at is not None else pts[-2], pts[(at if at is not None else -2) + 1]
        ax.text((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], label,
                ha="center", va="center", fontsize=fs, color="#333")


def draw(lang: str) -> Path:
    t = TEXT[lang]
    SCALE["v"] = 1.0 if lang == "zh" else 0.92
    fig, ax = plt.subplots(figsize=(13.8, 4.6))
    ax.set_xlim(0, 13.8)
    ax.set_ylim(0, 4.6)
    ax.axis("off")
    # 统一尺寸与配色：所有区块同宽同高、同一底色
    W, H, C = 1.9, 0.75, "#eef2f7"
    X = [0.1, 2.9, 5.7, 8.5, 11.3]    # 五列左边界
    Y = [3.6, 2.0, 0.4]               # 三行下边界
    YM = (Y[0] + Y[1]) / 2            # 画像生成居中：焦点层与规则层关于它上下对称
    def B(col, row, key):
        box(ax, X[col], Y[row], W, H, t[key], C)
    def cx(col): return X[col] + W / 2
    def cy(row): return Y[row] + H / 2
    box(ax, X[0], YM, W, H, t["survey"], C)
    box(ax, X[1], YM, W, H, t["profiles"], C)
    B(2, 0, "focal"); B(2, 1, "rules")
    B(3, 0, "router"); B(3, 1, "env")
    B(4, 1, "trace"); B(4, 0, "gate")
    B(3, 2, "loop")
    arrow(ax, (X[0] + W, YM + H / 2), (X[1], YM + H / 2))
    xm = (X[1] + W + X[2]) / 2
    elbow(ax, [(X[1] + W, YM + H / 2), (xm, YM + H / 2), (xm, cy(0)), (X[2], cy(0))])
    elbow(ax, [(xm, YM + H / 2), (xm, cy(1)), (X[2], cy(1))])
    arrow(ax, (X[2] + W, cy(0)), (X[3], cy(0)), t["ask"], off=(0, 0.15))
    arrow(ax, (cx(3), Y[0]), (cx(3), Y[1] + H), t["tools"], off=(0.35, 0))
    arrow(ax, (X[2] + W, cy(1)), (X[3], cy(1)), t["auto"], off=(0, 0.15))
    arrow(ax, (X[3] + W, cy(1)), (X[4], cy(1)))
    arrow(ax, (cx(4), Y[1] + H), (cx(4), Y[0]))
    elbow(ax, [(cx(4), Y[1]), (cx(4), cy(2)), (X[3] + W, cy(2))])
    elbow(ax, [(cx(0), YM), (cx(0), cy(2)), (X[3], cy(2))], t["fit"], at=1, off=(0, 0.15))
    arrow(ax, (cx(3), Y[2] + H), (cx(3), Y[1]), t["dyn"], off=(0.42, 0))
    out = OUT / ("fig0_architecture.png" if lang == "zh" else "fig0_architecture_en.png")
    fig.savefig(out, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out


if __name__ == "__main__":
    for lang in ("zh", "en"):
        print(draw(lang))
