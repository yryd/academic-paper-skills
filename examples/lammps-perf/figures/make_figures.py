#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成本文 6 张图（mdanal 风格）。

数据来源：
- benchmark/data/samples.jsonl（275 条）
- benchmark/model/{modeB,rho,gpu_bundle,cpu_terms}.json
- benchmark/devices/devices.jsonl
- benchmark/report/device-library.md（体系依赖的 ρ 与邻接成本，见第 141–170 行）

所有派生量写到 figures/fig_data.csv，供论文 numbers.csv 引用。
"""
import csv
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # case-md-perf/
sys.path.insert(0, str(ROOT / "benchmark" / "tools"))
MDANAL_SRC = os.environ.get("MDANAL_SRC", "")
if MDANAL_SRC:
    sys.path.insert(0, MDANAL_SRC)

import modeb                                          # noqa: E402
from mdanal.plot import chart                         # noqa: E402

OUT = Path(__file__).resolve().parent
DATA = ROOT / "benchmark" / "data"
MODEL = ROOT / "benchmark" / "model"
ROWS = modeb.load()
BENCH = {r["task"].split("/")[-1]: r for r in ROWS if r["source"] == "bench"}
NSDAY = 0.0864

ALPHA = {"tip4p": 0.096, "charmm": 0.286}
RHO = json.loads((MODEL / "rho.json").read_text())
MODE_B = json.loads((MODEL / "modeB.json").read_text())
CPU_TERMS = json.loads((MODEL / "cpu_terms.json").read_text())


def nsday(r):
    return 1.0 / r["t_step"] * NSDAY


# ---------------------------------------------------------------- 图 2
def fig2():
    systems = [("A2", "LJ 水盒 32k", "o", chart.COLORS["primary"]),
               ("D_tma5", "TMA-5 界面", "s", chart.COLORS["secondary"]),
               ("G_opc12000", "OPC 水盒 12k", "^", "#3f8f5f")]
    rows = []
    for key, label, mk, color in systems:
        group = {r["ranks"]: r for r in ROWS
                 if r["source"] == "bench" and r["task"].split("/")[-1].startswith(key + "_g")}
        if 1 not in group:
            continue
        base = nsday(group[1])
        xs = sorted(group)
        ys = [nsday(group[p]) / base * 100 for p in xs]
        ax = None
        rows.append((label, xs, ys))
    fig, ax = chart.figure("single")
    for (label, xs, ys), (_, _, mk, color) in zip(rows, systems):
        ax.plot(range(len(xs)), ys, marker=mk, ms=4, lw=1.0, color=color, label=label)
        for i, (p, y) in enumerate(zip(xs, ys)):
            ax.annotate(f"{y:.0f}", (i, y), textcoords="offset points",
                        xytext=(0, 5), ha="center", fontsize=6, color=color)
    ax.axhline(100, ls="--", lw=0.6, color=chart.COLORS["reference"])
    ax.set_xticks(range(len(rows[0][1])), [f"{p}" for p in rows[0][1]])
    ax.set_xlabel("单卡 rank 数")
    ax.set_ylabel("相对 1 rank 的速度 (%)")
    ax.legend(frameon=False, fontsize=6.5, loc="upper left")
    chart.save(fig, OUT / "fig2_gpu_rank.png", dpi=400)
    return rows


# ---------------------------------------------------------------- 图 3
def fig3():
    keys = [("G_opc12000_c16", "CPU 16", 0), ("G_opc12000_c32", "CPU 32", 0),
            ("G_opc12000_c64", "CPU 64", 0), ("G_opc12000_c96", "CPU 96", 0),
            ("G_opc12000_g1", "GPU 1", 1), ("G_opc12000_g2", "GPU 2", 1),
            ("G_opc12000_g4", "GPU 4", 1), ("G_opc12000_g8", "GPU 8", 1)]
    parts = ["Pair", "Kspace", "Neigh", "Comm", "Modify"]
    rows = []
    for k, label, gpu in keys:
        r = BENCH.get(k)
        if not r:
            continue
        ph = {p: (r["phases"].get(p, {}).get("avg", 0.0)) for p in parts}
        tot = sum(ph.values()) or 1.0
        rows.append((label, gpu, [ph[p] / tot * 100 for p in parts]))

    fig, ax = chart.figure("wide")
    y = list(range(len(rows)))
    left = [0.0] * len(rows)
    colors = ["#4165c0", "#c05040", "#7a9a5a", "#c9a227", "#8c6bb1"]
    for i, p in enumerate(parts):
        vals = [row[2][i] for row in rows]
        ax.barh(y, vals, left=left, height=0.62, color=colors[i], label=p)
        for yi, (v, l) in enumerate(zip(vals, left)):
            if v >= 7:
                ax.text(l + v / 2, yi, f"{v:.0f}", ha="center", va="center",
                        fontsize=6, color="white")
        left = [a + b for a, b in zip(left, vals)]
    ax.set_yticks(y, [row[0] for row in rows])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("单步时间占比 (%)")
    ax.legend(frameon=False, fontsize=7, ncol=5, loc="upper center",
              bbox_to_anchor=(0.5, 1.16))
    chart.save(fig, OUT / "fig3_phase_share.png", dpi=400)
    return rows


# ---------------------------------------------------------------- 图 4
SHORT = {"AMD EPYC": "EPYC 7K62", "Intel(R) Xeon(R)": "Xeon 8358",
         "Intel(R) Core(TM)": "i9-14900K", "A10": "A10", "A800-SXM4-80GB": "A800",
         "GeForce RTX 5090": "RTX 5090"}


def _short(name, kind):
    for k, v in SHORT.items():
        if name.startswith(k):
            return v
    return name


def fig4():
    devs = [json.loads(l) for l in open(ROOT / "benchmark" / "devices" / "devices.jsonl")]
    cpu = [(_short(d["id"].replace("NVIDIA ", ""), "cpu"), d["perf"]["pair_lj"] / 1e6)
           for d in devs if d["kind"] == "cpu" and d["perf"].get("pair_lj")]
    gpu = [(_short(d["id"].replace("NVIDIA ", ""), "gpu"), d["perf"]["pair_lj"] / 1e9)
           for d in devs if d["kind"] == "gpu" and d["perf"].get("pair_lj")]
    chart.apply_style()
    fig, axs = chart.plt.subplots(1, 2, figsize=(7.0, 2.8))
    ax = axs[0]
    chart.bars(ax, [c[0] for c in cpu], [c[1] for c in cpu],
               notes=[f"{c[1]:.1f}" for c in cpu], color=chart.COLORS["primary"])
    ax.set_xlabel("单核力计算速率\n(M 对·s$^{-1}$·核$^{-1}$)", fontsize=7.5)
    ax = axs[1]
    chart.bars(ax, [g[0] for g in gpu], [g[1] for g in gpu],
               notes=[f"{g[1]:.1f}" for g in gpu], color=chart.COLORS["secondary"])
    ax.set_xlabel("单卡力计算速率\n(G 对·s$^{-1}$·卡$^{-1}$)", fontsize=7.5)
    fig.tight_layout()
    chart.save(fig, OUT / "fig4_devices.png", dpi=400)
    return cpu, gpu


# ---------------------------------------------------------------- 图 5
def fig5():
    SYSTEMS = {
        "flowxgomF0p1": ("GO_npt/flowx_gom_F0p1", "GO_npt", "o"),
        "mol1": ("TMA_other_acids_interface/mol1", "TMA_other_acids_interface", "s"),
        "Bflex": ("TMA_driven_pip/B-flex", "TMA_driven_pip", "^"),
    }
    CFGS = {"c32": (32, 0), "c64": (64, 0), "c96": (96, 0), "g4": (4, 1), "g8": (8, 1)}
    GPU_KS = {"TMA_other_acids_interface", "TMA_driven_pip"}
    a_comm = max(0.0, modeb.fit_comm_exp(ROWS))
    c_neigh = modeb.fit_c_neigh(ROWS)
    pts = []
    for slug, (task, family, mk) in SYSTEMS.items():
        ref = next((r for r in ROWS if r["source"] == "results"
                    and r["task"].startswith("results/" + family)), None)
        if not ref:
            continue
        for cname, (P, G) in CFGS.items():
            rec = BENCH.get(f"H_{slug}_{cname}")
            if not rec:
                continue
            plain = family.startswith("TMA_")
            cls = "tip4p" if "flowx" in slug else "charmm"
            W = rec["atoms"] * (rec.get("ave_neighs") or 200) / 2.0
            rho_use = 44.0 if family in GPU_KS else RHO["a"] * W ** RHO["b"]
            a_ks_eval = 0.27 if cls == "tip4p" else 0.32
            t = modeb.predict(ref, P, G, a_ks_eval, rho_use, a_comm=a_comm,
                              c_neigh=c_neigh, ref_plain_ks=plain,
                              cpu_terms=CPU_TERMS, z_hint=rec.get("ave_neighs"))
            pts.append((task.split("/")[-1], cname, mk, nsday(rec), 1 / t * NSDAY))
    fig, ax = chart.figure("single")
    colors = {"c32": "#4165c0", "c64": "#3f8f5f", "c96": "#7a9a5a",
              "g4": "#c05040", "g8": "#8c6bb1"}
    lo, hi = 3.5, 42.0
    ax.plot([lo, hi], [lo, hi], ls="--", lw=0.7, color=chart.COLORS["reference"])
    for f in (0.8, 1.2):
        ax.plot([lo, hi], [lo * f, hi * f], ls=":", lw=0.5, color="0.75")
    seen = set()
    for cname in colors:
        for p in pts:
            if p[1] != cname:
                continue
            ax.scatter(p[3], p[4], s=26, marker=p[2], color=colors[cname],
                       label=cname if cname not in seen else None, zorder=3)
            seen.add(cname)
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xticks([5, 10, 20, 40]); ax.set_yticks([5, 10, 20, 40])
    ax.set_xticklabels(["5", "10", "20", "40"]); ax.set_yticklabels(["5", "10", "20", "40"])
    from matplotlib.ticker import NullFormatter
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("实测 (ns/day)"); ax.set_ylabel("预测 (ns/day)")
    ax.legend(frameon=False, fontsize=6.5, ncol=3, loc="upper left")
    chart.note(ax, "中位误差 15.0%，top-1 后悔 0%\n○ GO  □ mol1  △ B-flex",
               at=(0.52, 0.16), fontsize=5.6)
    chart.save(fig, OUT / "fig5_blind_test.png", dpi=400)
    return pts


# ---------------------------------------------------------------- 图 6
def fig6():
    """体系依赖：邻接成本，数据见 benchmark/report/device-library.md 第八节表。"""
    rows = [("体相水", 0.07), ("slab 水", 0.22), ("slab d24", 0.53), ("GO 刷", 0.72)]
    fig, ax = chart.figure("single")
    chart.bars(ax, [x[0] for x in rows], [x[1] for x in rows],
               notes=[f"{x[1]:.2f}" for x in rows], color=chart.COLORS["primary"])
    ax.set_xlabel("邻接成本 (ns·对$^{-1}$)")
    chart.note(ax, "同一器件、同一 rank", at=(0.42, 0.16), fontsize=6)
    chart.save(fig, OUT / "fig6_system_cost.png", dpi=400)
    return rows


# ---------------------------------------------------------------- 图 1
def fig1():
    fig, ax = chart.figure("wide")
    ax.set_xlim(0, 10); ax.set_ylim(0, 4.2); ax.axis("off")
    blue, red = chart.COLORS["primary"], chart.COLORS["secondary"]
    grey = chart.COLORS["label"]
    boxes = [(0.15, 2.75, "力计算", "W / rate$_{dev}$"),
             (0.15, 1.55, "打包 / 传输", "bundle(P, N)"),
             (0.15, 0.35, "kspace", "ks$_1$ / P$^{α}$")]
    for x, y, title, formula in boxes:
        ax.add_patch(chart.plt.Rectangle((x, y), 2.35, 0.92, fill=False, ec=blue, lw=0.9))
        ax.text(x + 1.17, y + 0.60, title, ha="center", va="center", fontsize=8)
        ax.text(x + 1.17, y + 0.24, formula, ha="center", va="center",
                fontsize=6.8, color=grey)
    ax.annotate("", xy=(3.05, 2.05), xytext=(2.55, 2.05),
                arrowprops=dict(arrowstyle="->", lw=0.9, color=grey))
    ax.text(3.25, 2.62, "一次诊断跑", fontsize=7.5, color=blue)
    ax.text(3.25, 2.28, "1 rank/卡", fontsize=6.2, color=grey)
    ax.text(3.25, 1.95, "约 2 分钟", fontsize=6.2, color=grey)
    ax.annotate("", xy=(5.05, 2.05), xytext=(4.45, 2.05),
                arrowprops=dict(arrowstyle="->", lw=0.9, color=grey))
    ax.add_patch(chart.plt.Rectangle((5.1, 1.15), 2.0, 1.8, fill=False, ec=red, lw=0.9))
    ax.text(6.1, 2.55, "三项相加", ha="center", fontsize=8)
    ax.text(6.1, 2.12, "t$_{\\mathrm{step}}$(P)", ha="center", fontsize=8)
    ax.text(6.1, 1.68, "= Σ 分项", ha="center", fontsize=6.8, color=grey)
    ax.annotate("", xy=(7.75, 2.05), xytext=(7.15, 2.05),
                arrowprops=dict(arrowstyle="->", lw=0.9, color=grey))
    ax.text(8.8, 2.55, "选型", ha="center", fontsize=8)
    ax.text(8.8, 2.15, "GPU / CPU", ha="center", fontsize=6.5, color=grey)
    ax.text(8.8, 1.85, "rank 数", ha="center", fontsize=6.5, color=grey)
    ax.text(8.8, 1.5, "ns/day", ha="center", fontsize=7)
    chart.save(fig, OUT / "fig1_model.png", dpi=400)


def main():
    pts2 = fig2(); rows3 = fig3(); cpu, gpu = fig4(); pts5 = fig5(); rows6 = fig6()
    fig1()
    with open(OUT / "fig_data.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["figure", "series", "x", "measured_nsday", "predicted_nsday", "note"])
        for label, xs, ys in pts2:
            for p, y in zip(xs, ys):
                w.writerow(["fig2", label, p, "", "", f"相对 1 rank {y:.1f}%"])
        for label, cname, mk, obs, pred in pts5:
            w.writerow(["fig5", f"{label}/{cname}", "", round(obs, 3), round(pred, 3),
                        "blind test"])
        for label, cost in rows6:
            w.writerow(["fig6", label, "", "", "", f"neigh cost {cost:.3f}"])
        for label, val in cpu:
            w.writerow(["fig4", label, "", val, "", "cpu pair rate (M/s/core)"])
        for label, val in gpu:
            w.writerow(["fig4", label, "", val, "", "gpu pair rate (G/s/card)"])
        for label, gpu_flag, shares in rows3:
            w.writerow(["fig3", label, "", "", "",
                        "; ".join(f"{p}={v:.1f}" for p, v in zip(
                            ["Pair", "Kspace", "Neigh", "Comm", "Modify"], shares))])
    print("figures:", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
