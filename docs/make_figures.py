"""Draw figures/ from table.tsv, lineorigin_calls.tsv and the results of the checker test. Needs matplotlib."""
import csv
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT = HERE / "figures"
INK, SOFT, GRID, GREY = "#191919", "#666666", "#e6e6e6", "#b9bdc2"
WORK = Path("docs", "check_0_2")
COLOR = {"A": "#257de0", "B": "#f47230", "C": "#00b894", "D": "#f2a600"}
plt.rcParams.update({"font.family": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 12, "text.color": INK, "axes.labelcolor": SOFT,
                     "xtick.color": SOFT, "ytick.color": INK, "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False})


def read(name):
    with open(HERE / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def finish(fig, name, title, note):
    fig.text(0.02, 0.965, title, fontsize=16, fontweight="bold", va="top")
    fig.text(0.02, 0.02, note, fontsize=10, color=SOFT, va="bottom", linespacing=1.4)
    fig.savefig(OUT / name, dpi=170, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def studies(rows):
    n = Counter(r["tumor"] for r in rows)
    order = [("A", "Tumor A"), ("B", "Tumor B"), ("C", "Tumor C"), ("D", "Tumor D"), ("other", "Another line"), ("mixed", "More than one"), ("none", "No call")]
    fig, ax = plt.subplots(figsize=(9, 5))
    fig.subplots_adjust(left=0.17, right=0.94, top=0.86, bottom=0.17)
    for i, (k, _) in enumerate(order):
        ax.barh(i, n[k], height=0.55, color=COLOR.get(k, GREY))
        ax.text(n[k] + 2, i, str(n[k]), va="center")
    ax.set_yticks(range(len(order)), [x for _, x in order])
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(length=0)
    finish(fig, "studies_by_tumor.png", f"{len(rows)} public MC38 studies: which tumor is in the data?",
           "Number of studies. Calls by Costa, Wilder, Rodrigues, Barra and French (all 2026) and LineOrigin, combined.\nNo call: the sources read the study but could not name a tumor, often because the sample holds little tumor.")


def years(rows):
    dated = [r for r in rows if r["deposited"] and r["tumor"] in COLOR]
    undated = sum(not r["deposited"] and r["tumor"] in COLOR for r in rows)
    n = Counter((int(r["deposited"][:4]), r["tumor"]) for r in dated)
    span = range(min(y for y, _ in n), max(y for y, _ in n) + 1)
    fig, ax = plt.subplots(figsize=(9, 5))
    fig.subplots_adjust(left=0.08, right=0.97, top=0.8, bottom=0.19)
    base = Counter()
    for t, c in COLOR.items():
        ax.bar(span, [n[y, t] for y in span], 0.6, bottom=[base[y] for y in span], color=c, edgecolor="white", linewidth=1.2, label=f"Tumor {t}")
        for y in span:
            if t in "AB" and n[y, t] >= 7:
                ax.text(y, base[y] + n[y, t] / 2, str(n[y, t]), ha="center", va="center", color="white" if t == "A" else INK, fontsize=11)
            base[y] += n[y, t]
    ax.set_xticks(list(span))
    ax.yaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.tick_params(length=0)
    fig.legend(loc="upper left", bbox_to_anchor=(0.012, 0.905), ncol=4, frameon=False, handlelength=1, handleheight=1)
    finish(fig, "tumors_by_year.png", "In 2026, tumor B was deposited about as often as tumor A",
           f"Studies with a tumor named, by year of deposit ({len(dated)} studies{f"; {undated} more have no date" if undated else ""}).\nThe share moves from year to year: B was " + ", ".join(f"{100 * n[y, 'B'] / sum(n[y, t] for t in COLOR):.0f} % in {y}" for y in (2024, 2025, 2026)) + ".")


def false_calls(rows):
    """What each checker said about samples that are not MC38. Shares, because LineOrigin got 26 samples and the others 89."""
    shown = [("mc38id", "all", "mc38id"), ("Wilder's rule", "all", "Wilder's rule\nas written"), ("Wilder's rule with extra marks", "all", "Wilder's rule,\nextra marks"),
             ("MC38-Check", "all", "MC38-Check\ndefault setting"), ("LineOrigin", "the 26 of LineOrigin", "LineOrigin\n(ours)")]
    parts = [("Names an MC38 tumor (false call)", ("false calls", "failed"), "#c4401c", "white"), ("Names none (correct)", ("correct",), "#8fc1b5", INK),
             ("Gives no answer", ("no answer", "strain check"), "#d9dcdf", INK)]
    by = {(r["samples"], r["checker"]): r for r in rows}
    fig, ax = plt.subplots(figsize=(9, 5))
    fig.subplots_adjust(left=0.18, right=0.86, top=0.79, bottom=0.17)
    for i, (checker, samples, _) in enumerate(shown):
        r, left = by[samples, checker], 0
        if int(r["failed"]):
            raise ValueError("a failed run needs a colour of its own")
        for label, keys, color, ink in parts:
            n = sum(int(r[k]) for k in keys)
            ax.barh(i, n / int(r["n"]), 0.6, left=left, color=color, edgecolor="white", linewidth=1.5, label=label if i == 0 else None)
            if n / int(r["n"]) > 0.03:
                ax.text(left + n / int(r["n"]) / 2, i, str(n), ha="center", va="center", color=ink)
            left += n / int(r["n"])
        ax.text(1.02, i, f"{r['false calls']} of {r['n']}", va="center", fontweight="bold")
    ax.text(1.02, -0.62, "False calls", va="center", color=SOFT, fontsize=10)
    ax.set_yticks(range(len(shown)), [x for _, _, x in shown])
    ax.set_xlim(0, 1)
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.spines[["left", "bottom"]].set_visible(False)
    ax.tick_params(length=0)
    fig.legend(loc="upper left", bbox_to_anchor=(0.012, 0.905), ncol=3, frameon=False, handlelength=1, handleheight=1)
    finish(fig, "false_calls.png", "How often is MC38 named in samples labelled as something else?",
           "Numbers of samples; bars show shares. 89 public samples, labelled as other mouse tumors or normal tissue; LineOrigin got 26 of them.\n"
           "One sample behind the 1s does not fit its own label. Not a ranking: few samples, chosen by us.")


def evidence(rows):
    fig, ax = plt.subplots(figsize=(9, 5))
    fig.subplots_adjust(left=0.13, right=0.95, top=0.83, bottom=0.27)
    for i, t in enumerate("ABC"):
        some = sorted((100 * int(r["tumor_a_sites_carried"]) / int(r["tumor_a_sites_readable"]) for r in rows if r["call"] == t))
        for j, x in enumerate(some):
            ax.scatter(x, i + ((j % 5) - 2) * 0.15, s=80, color=COLOR[t], edgecolor="white", linewidth=1.2, zorder=3)
        ax.text(50, i, f"{len(some)} stocks", ha="center", va="center", color=SOFT, bbox={"color": "white", "pad": 4})
    ax.set_yticks(range(3), ["Tumor A", "Tumor B", "Tumor C"])
    ax.set_ylim(2.6, -0.6)
    ax.set_xlim(-2, 100)
    ax.set_xticks([0, 25, 50, 75, 100], ["0 %", "25 %", "50 %", "75 %", "100 %"])
    ax.set_xlabel("Share of the readable tumor A mutations that the stock carries")
    ax.xaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.tick_params(length=0)
    finish(fig, "marker_evidence.png", "Tumor A stocks stand apart from B and C, with nothing in between",
           "One dot per stock (RNA), LineOrigin's own analysis of public reads. Dots are spread up and down only to keep them apart.\nB and C are told apart by their own mutations, not by this measure.")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    table = read("table.tsv")
    studies(table)
    years(table)
    evidence(read("lineorigin_calls.tsv"))
    results = HERE / "check_0_2/results.tsv"                              # in the public repository; the working repository keeps it elsewhere
    with open(results if results.is_file() else HERE.parent / WORK / "results.tsv", encoding="utf-8") as f:
        false_calls(list(csv.DictReader(f, delimiter="\t")))
