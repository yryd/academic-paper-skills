#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""示例用绘图样式：SciencePlots + 中文衬线字体 + 固定配色。

只保留本示例需要的部分：figure / line / bars / note / save。
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle  # noqa: F401  (供绘图脚本使用)

STYLE = ("science", "no-latex", "retro")
CJK_FONT = "Noto Serif CJK SC"
SIZES = {"single": (3.5, 2.6), "wide": (7.0, 3.2), "map": (4.2, 3.0)}
COLORS = {"primary": "#4165c0", "secondary": "#c05040",
          "reference": "0.5", "guide": "0.45", "label": "0.35"}

_styled = False


def apply_style():
    global _styled
    if _styled:
        return
    import scienceplots  # noqa: F401
    plt.style.use(list(STYLE))
    matplotlib.rcParams["font.family"] = [CJK_FONT]
    matplotlib.rcParams["axes.unicode_minus"] = False
    _styled = True


def figure(size="single"):
    apply_style()
    if isinstance(size, str):
        size = SIZES[size]
    return plt.subplots(figsize=size)


def save(fig, path, dpi=300):
    from pathlib import Path
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    return path


def line(ax, x, y, *, label=None, color=None, lw=1.2, ls="-", marker=None, ms=None, **kw):
    opts = {"lw": lw, "ls": ls}
    if label is not None:
        opts["label"] = label
    if color is not None:
        opts["color"] = color
    if marker is not None:
        opts["marker"] = marker
    if ms is not None:
        opts["ms"] = ms
    opts.update(kw)
    return ax.plot(x, y, **opts)


def bars(ax, labels, values, *, notes=None, height=0.7, color=None,
         note_fontsize=6, headroom=1.35):
    import numpy as np
    values = np.asarray(values, dtype=float)
    pos = np.arange(len(labels))
    drawn = ax.barh(pos, values, height=height, color=color or COLORS["primary"])
    ax.set_yticks(pos, list(labels))
    ax.invert_yaxis()
    if notes is not None:
        ax.bar_label(drawn, labels=list(notes), padding=2, fontsize=note_fontsize)
    finite = values[np.isfinite(values)]
    low = min(0.0, float(finite.min())) if finite.size else 0.0
    high = max(0.0, float(finite.max())) if finite.size else 1.0
    if high == low:
        high = low + 1.0
    else:
        if high > 0:
            high *= headroom
        if low < 0:
            low *= headroom
    ax.set_xlim(low, high)
    return drawn


def note(ax, text, *, at=(0.015, 0.985), fontsize=6):
    ax.text(at[0], at[1], text, transform=ax.transAxes, ha="left", va="top",
            fontsize=fontsize,
            bbox={"boxstyle": "round,pad=0.25", "facecolor": "white",
                  "edgecolor": "0.7", "alpha": 0.85})
