"""Terrarium visualization suite: nine figures, three communication levels.

Read-only inputs from Phase 3. No model inference or candidate execution.

Example (PowerShell, from experiment root):
    & "$exp/env/enve/Scripts/python.exe" "$exp/harness/visualization.py" --analysis "$exp/results/analyses" --out "$exp/results/visualizations"

Optional --evaluations PATH enables signature-to-defect links in Figure 9.
Without it, Figure 9 shows the valid condition-to-defect bipartite graph.
The additional knowledge landscape figure is explicitly conceptual, NOT data.
"""
from __future__ import annotations

import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch
import numpy as np
import pandas as pd

BLUE = "#2E6EAC"
GREEN = "#27815D"
AMBER = "#D69C32"
RED = "#B94D51"
PURPLE = "#7755A5"
GRAY = "#65717C"
CONDITIONS = ["P1", "P2", "P3", "P4"]
NAMES = {"P1": "P1  Minimal", "P2": "P2  Objective", "P3": "P3  Navigation", "P4": "P4  Combined"}
FACTOR = {"P1": (0, 0), "P2": (1, 0), "P3": (0, 1), "P4": (1, 1)}


def setup():
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                         "axes.spines.right": False, "savefig.dpi": 160})


def save(fig, out, name):
    fig.savefig(out / (name + ".png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)


def load(analysis):
    required = ["summary.json", "probe_fidelity.csv", "signatures.csv",
                "realization_fidelity.csv", "failure_mechanisms.csv", "factorial_effects.json"]
    missing = [x for x in required if not (analysis / x).is_file()]
    if missing:
        raise FileNotFoundError("Missing Phase 3 outputs: " + ", ".join(missing))
    summary = json.loads((analysis / "summary.json").read_text(encoding="utf-8"))
    effects = json.loads((analysis / "factorial_effects.json").read_text(encoding="utf-8"))
    frames = {name: pd.read_csv(analysis / (name + ".csv")) for name in
              ("probe_fidelity", "signatures", "realization_fidelity", "failure_mechanisms")}
    return summary, effects, frames


def present(summary):
    return [c for c in CONDITIONS if c in summary["conditions"]]


def chart1(summary, out):
    cs = present(summary)
    vals = [summary["conditions"][c]["mean_probe_pass_fraction"] * 100 for c in cs]
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar([NAMES[c] for c in cs], vals, color=[BLUE, BLUE, BLUE, RED][:len(cs)])
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width()/2, v + 1.2, f"{v:.1f}%", ha="center", weight="bold")
    ax.set_ylim(0, max(75, max(vals) + 12))
    ax.set_ylabel("Mean fraction of frozen probes passed (%)")
    ax.set_title("1 | More instructions did not mean more passing probes", loc="left", weight="bold")
    ax.text(0, -0.20, "Finite 14-probe panel; one model and construct. Not a general software-quality score.",
            transform=ax.transAxes, color=GRAY, fontsize=9)
    save(fig, out, "01_stakeholder_reliability")


def chart2(summary, frames, out):
    failure = frames["failure_mechanisms"]
    count = {}
    for c in present(summary):
        rows = failure[(failure.condition == c) & (failure.category == "invalid_float_finiteness_method")]
        count[c] = int(rows.realizations.sum())
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6), gridspec_kw={"width_ratios": [1, 1.15]})
    ax1.axis("off")
    ax1.text(0, .89, "Defective operation", weight="bold", color=RED, fontsize=12)
    ax1.text(0, .68, "num.isfinite()", family="monospace", fontsize=17, color=RED)
    ax1.text(0, .47, "Valid Python operation", weight="bold", color=GREEN, fontsize=12)
    ax1.text(0, .27, "math.isfinite(num)", family="monospace", fontsize=17, color=GREEN)
    ax1.text(0, .06, "Runtime AttributeError, not a syntax error.", fontsize=9, color=GRAY)
    cs = present(summary)
    values = [count[c] for c in cs]
    ax2.barh([NAMES[c] for c in cs][::-1], values[::-1], color=[RED if c == "P4" else BLUE for c in cs][::-1])
    for y, c in enumerate(cs[::-1]):
        ax2.text(count[c]+.25, y, f"{count[c]}/{summary['conditions'][c]['n']}", va="center")
    ax2.set_xlim(0, max(21, max(values)+4))
    ax2.set_xlabel("Realizations exhibiting this diagnosed defect")
    fig.suptitle("2 | A recurring implementation defect", x=.04, ha="left", weight="bold")
    save(fig, out, "02_stakeholder_defect")


def chart3(summary, out):
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.set_xlim(0, 2); ax.set_ylim(0, 2)
    ax.set_xticks([.5, 1.5], ["Low navigation", "High navigation"])
    ax.set_yticks([.5, 1.5], ["High objective", "Low objective"])
    mapping = {(0, 1): "P1", (1, 1): "P3", (0, 0): "P2", (1, 0): "P4"}
    for (x, y), c in mapping.items():
        if c not in summary["conditions"]: continue
        s = summary["conditions"][c]
        ax.add_patch(plt.Rectangle((x+.03, y+.03), .94, .94, color="#EAF1F8" if c != "P4" else "#F8E8E8"))
        ax.text(x+.5, y+.79, c, ha="center", weight="bold", fontsize=17)
        ax.text(x+.5, y+.58, f"n = {s['n']}", ha="center")
        ax.text(x+.5, y+.41, f"Probe pass: {100*s['mean_probe_pass_fraction']:.1f}%", ha="center")
        ax.text(x+.5, y+.25, f"Exception-free: {100*s['exception_free_fraction']:.0f}%", ha="center")
        ax.text(x+.5, y+.11, f"H = {s['primary_entropy_bits']:.2f} bits", ha="center", color=PURPLE)
    ax.set_aspect("equal")
    ax.set_title("3 | Terrarium's 2 × 2 prompt grid", loc="left", weight="bold", pad=18)
    save(fig, out, "03_collaborator_grid")


def chart4(frames, summary, out):
    df = frames["probe_fidelity"]
    cs = present(summary)
    probes = list(dict.fromkeys(df[df.condition == cs[0]].probe_id))
    fig, axes = plt.subplots(1, 3, figsize=(13, max(6, len(probes)*.38)), sharey=True)
    total = np.zeros((len(probes), len(cs)))
    data = []
    for field in ("passed", "behavioral_deviations", "exceptions"):
        a = np.full((len(probes), len(cs)), np.nan)
        for i, pid in enumerate(probes):
            for j, c in enumerate(cs):
                row = df[(df.condition == c) & (df.probe_id == pid)]
                if not row.empty: a[i,j] = float(row.iloc[0][field])/float(row.iloc[0]["n"])
        data.append(a)
    cmap = LinearSegmentedColormap.from_list("strength", ["#FFFFFF", BLUE])
    for ax, array, title in zip(axes, data, ["Pass", "Behavioral deviation", "Exception"]):
        im = ax.imshow(array, vmin=0, vmax=1, aspect="auto", cmap=cmap)
        ax.set_xticks(range(len(cs)), cs)
        ax.set_yticks(range(len(probes)), probes)
        ax.set_title(title)
        for i in range(len(probes)):
            for j in range(len(cs)):
                if not np.isnan(array[i,j]):
                    ax.text(j, i, f"{array[i,j]:.0%}", ha="center", va="center", fontsize=7,
                            color="white" if array[i,j] > .65 else "#263746")
    fig.colorbar(im, ax=axes, shrink=.65, label="Fraction of realizations")
    fig.suptitle("4 | Probe-level behavioral fingerprints", x=.06, ha="left", weight="bold")
    save(fig, out, "04_collaborator_probe_heatmap")


def chart5(frames, summary, out):
    df = frames["realization_fidelity"]
    cs = present(summary)
    fig, ax = plt.subplots(figsize=(9, 5))
    bottoms = np.zeros(len(cs))
    for field, label, color in [("passed", "Pass", GREEN),
                                ("behavioral_deviations", "Behavioral deviation", AMBER),
                                ("exceptions", "Exception", RED)]:
        values = np.array([df[df.condition == c][field].sum()/df[df.condition == c].total.sum()*100 for c in cs])
        ax.bar(cs, values, bottom=bottoms, label=label, color=color)
        bottoms += values
    ax.set_ylim(0, 100)
    ax.set_ylabel("Share of all probe invocations (%)")
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(.5, -.12), frameon=False)
    ax.set_title("5 | Anatomy of observed probe outcomes", loc="left", weight="bold")
    save(fig, out, "05_collaborator_outcome_composition")


def chart6(frames, summary, out):
    df = frames["signatures"]
    cs = present(summary)
    digests = list(dict.fromkeys(df.signature_digest))
    order = sorted(digests, key=lambda d: -df[df.signature_digest == d]["count"].sum())
    a = np.zeros((len(order), len(cs)))
    for i, d in enumerate(order):
        for j, c in enumerate(cs):
            row = df[(df.condition == c) & (df.signature_digest == d)]
            if not row.empty: a[i,j] = float(row.iloc[0].proportion)
    fig, ax = plt.subplots(figsize=(9, max(5, .36*len(order)+1.5)))
    im = ax.imshow(a, cmap=LinearSegmentedColormap.from_list("mass", ["white", PURPLE]), vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(cs)), cs)
    ax.set_yticks(range(len(order)), [f"S{i+1:02d} · {d[:8]}" for i,d in enumerate(order)])
    for i in range(len(order)):
        for j in range(len(cs)):
            if a[i,j]: ax.text(j,i,f"{a[i,j]:.0%}",ha="center",va="center",fontsize=8,
                                 color="white" if a[i,j]>.55 else "#273547")
    fig.colorbar(im, ax=ax, label="Observed probability mass")
    ax.set_title("6 | Shared behavioral-signature classes", loc="left", weight="bold")
    save(fig, out, "06_investigator_signature_mass")


def chart7(summary, out):
    cs = present(summary)
    fig, ax = plt.subplots(figsize=(8, 6))
    for c in cs:
        s = summary["conditions"][c]
        x = s["primary_entropy_bits"]; y = s["mean_probe_pass_fraction"]
        size = 140 + 700*s["exception_free_fraction"]
        ax.scatter(x, y, s=size, color=PURPLE if c != "P4" else RED, alpha=.75, edgecolor="white", linewidth=1.2)
        ax.annotate(c, (x,y), xytext=(8,7), textcoords="offset points", weight="bold")
    ax.set_xlim(-.18, max(3.1, max(summary['conditions'][c]['primary_entropy_bits'] for c in cs)+.3))
    ax.set_ylim(0, .82)
    ax.set_xlabel("Empirical primary behavioral entropy (bits)")
    ax.set_ylabel("Mean fraction of probes passed")
    ax.set_title("7 | Behavioral diversity is not correctness", loc="left", weight="bold")
    ax.text(.02,.02,"Marker area represents exception-free fraction; descriptive estimates (n=20/cell).",
            transform=ax.transAxes, fontsize=8, color=GRAY)
    save(fig, out, "07_investigator_entropy_fidelity")


def chart8(effects, out):
    metrics = [("mean_probe_pass_fraction", "Probe pass fraction"),
               ("diagnostic_incidence:invalid_float_finiteness_method", "Invalid finiteness method incidence"),
               ("exception_free_fraction", "Exception-free fraction")]
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.6))
    for ax, (key, label) in zip(axes, metrics):
        record = effects.get(key)
        if not record:
            ax.text(.5,.5,"Unavailable",ha="center",va="center",transform=ax.transAxes)
            continue
        values = record.get("cell_values", {})
        for high, color, title, codes in [(False, BLUE, "Low navigation", ("P1","P2")),
                                          (True, RED, "High navigation", ("P3","P4"))]:
            if all(c in values for c in codes):
                ax.plot([0,1],[values[c] for c in codes], marker="o", linewidth=2.2,
                        label=title,color=color)
        ax.set_xticks([0,1],["Low", "High"])
        ax.set_xlabel("Objective specification")
        ax.set_ylabel(label)
        ax.set_ylim(-.05,1.05)
        ax.set_title(label,fontsize=10,weight="bold")
        ax.text(.03,.03,f"Interaction: {record.get('interaction', float('nan')):+.3f}",
                transform=ax.transAxes,fontsize=9,color=GRAY)
    axes[0].legend(loc="upper right",fontsize=8,frameon=False)
    fig.suptitle("8 | Descriptive factorial interactions",x=.05,ha="left",weight="bold")
    save(fig, out, "08_investigator_factorial_interactions")


def chart9(frames, summary, out, evaluations=None):
    """Bipartite network: signature classes to diagnosed mechanisms if joined records exist;
    otherwise condition to diagnosed mechanisms. Each edge counts DISTINCT realizations.
    """
    fidelity = frames["realization_fidelity"].copy()
    fidelity["diagnostic_categories"] = fidelity["diagnostic_categories"].fillna("")
    if evaluations and Path(evaluations).is_file():
        with open(evaluations, encoding="utf-8") as f:
            mapping = {r["realization_id"]: r.get("signature_digest") for line in f if line.strip()
                       for r in [json.loads(line)]}
        fidelity["source"] = fidelity.realization_id.map(mapping).map(lambda d: "S:"+d[:9] if isinstance(d,str) else None)
        subtitle = "Behavioral signature ↔ diagnosed failure mechanism"
    else:
        fidelity["source"] = fidelity.condition
        subtitle = "Prompt condition ↔ diagnosed failure mechanism (add --evaluations for signatures)"
    edges = Counter()
    for _, r in fidelity.iterrows():
        if not r["source"]: continue
        for cat in set(filter(None, str(r.diagnostic_categories).split(";"))):
            edges[(r["source"],cat)] += 1
    fig, ax = plt.subplots(figsize=(13, max(6, .34*len(edges)+3)))
    ax.axis("off")
    if not edges:
        ax.text(.5,.5,"No diagnosed failure mechanisms available",ha="center",va="center")
    else:
        left = sorted({k[0] for k in edges}, key=lambda k: (-sum(v for (s,_),v in edges.items() if s==k),k))
        right = sorted({k[1] for k in edges})
        ly = {s:y for s,y in zip(left,np.linspace(.92,.08,len(left)))}
        ry = {s:y for s,y in zip(right,np.linspace(.92,.08,len(right)))}
        for (s,t), count in edges.items():
            ax.plot([.25,.75],[ly[s],ry[t]], color=PURPLE, alpha=.20+.65*count/max(edges.values()),
                    linewidth=.7+4*count/max(edges.values()),transform=ax.transAxes,zorder=1)
            ax.text(.50,(ly[s]+ry[t])/2, str(count), fontsize=7, alpha=.7,
                    ha="center",va="center",transform=ax.transAxes)
        for s,y in ly.items():
            ax.scatter([.25],[y],s=95,color=BLUE,transform=ax.transAxes,zorder=3)
            ax.text(.23,y,s,ha="right",va="center",transform=ax.transAxes,fontsize=9)
        for s,y in ry.items():
            ax.scatter([.75],[y],s=95,color=RED,transform=ax.transAxes,zorder=3)
            ax.text(.77,y,s.replace("_"," "),ha="left",va="center",transform=ax.transAxes,fontsize=9)
    ax.set_title("9 | " + subtitle, loc="left",weight="bold")
    ax.text(.5,-.04,"Edge labels count distinct realizations; categories can overlap.",
            ha="center",transform=ax.transAxes,color=GRAY,fontsize=9)
    save(fig, out, "09_investigator_failure_bipartite")


def conceptual(summary, out):
    """Additional conceptual 3D knowledge-space diagram; explicitly not empirical."""
    fig = plt.figure(figsize=(9,6))
    ax = fig.add_subplot(111,projection="3d")
    coords = [(0,0,0),(1,0,0),(0,1,0),(1,1,0)]
    for c,(x,y,z) in zip(CONDITIONS,coords):
        ax.scatter(x,y,z,color=BLUE,s=95)
        ax.text(x,y,z+.08,c)
    ax.set_xlim(-.1,1.15); ax.set_ylim(-.1,1.15); ax.set_zlim(-.05,1.05)
    ax.set_xlabel("Objective disclosure")
    ax.set_ylabel("Navigation guidance")
    ax.set_zlabel("Ontological disclosure (not manipulated)")
    ax.set_title("Conceptual only | Future three-factor knowledge grid",weight="bold")
    fig.text(.5,.02,"No measured surface or inferred outcome on the third axis.",ha="center",color=RED)
    save(fig,out,"10_conceptual_future_knowledge_grid")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analysis",type=Path,default=Path("results/analyses"))
    parser.add_argument("--out",type=Path,default=Path("results/visualizations"))
    parser.add_argument("--evaluations",type=Path,help="Optional evaluation JSONL for signature-to-defect bipartite graph")
    args = parser.parse_args()
    setup()
    summary,effects,frames = load(args.analysis)
    args.out.mkdir(parents=True,exist_ok=True)
    chart1(summary,args.out)
    chart2(summary,frames,args.out)
    chart3(summary,args.out)
    chart4(frames,summary,args.out)
    chart5(frames,summary,args.out)
    chart6(frames,summary,args.out)
    chart7(summary,args.out)
    chart8(effects,args.out)
    chart9(frames,summary,args.out,args.evaluations)
    conceptual(summary,args.out)
    print(f"Created nine empirical visualizations plus one explicitly conceptual diagram in {args.out}")


if __name__ == "__main__":
    main()
