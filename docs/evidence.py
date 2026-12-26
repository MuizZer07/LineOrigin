"""The numbers behind the calls, from the tables that Costa 2026 and Wilder 2026 published. Writes nothing by itself: build_table.py uses it.

evidence_runs.tsv      one row per sequenced sample (run) read by Costa 2026: mutated / readable sites of each tumor's own mutation set
evidence_changes.tsv   one row per study read by Wilder 2026: reads with / all reads at seven named changes
"""
import csv

import calls

RAW = calls.PREPRINT + "frozen/case-counts/"
calls.FILES.update({
    "costa runs": (calls.MC38ID + "tables/supplementary_table_2_runs.tsv", "640cee72d83f40398fb22a3e75fda59d7f807f70243006e0920cb2d294a8c617"),
    "wilder changes 1": (RAW + "tumor_calls_240.csv", "222684db2a37a16d27f6cc8fdc093826f58d11a5d397dd5d5cbc55e8e5b2d38c"),
    "wilder changes 2": (RAW + "tumor_calls_rest.csv", "6057f420e186f580eb99dc9f38c6906bfbd07ea65cbcb11696ab480747536714"),
})
SETS = {"A": "A_T", "B": "Bp", "C": "C", "D": "Q", "CT26": "CT26", "MCA205": "Mp", "B16-F10": "line_B16F10", "4T1": "X910"}      # ours: the source's column
CHANGES = {"Ptpn11 G503V": ("A", "Ptpn11:1520:T"), "Trp53 G242V": ("A", "Trp53:725:T"), "Kras G12C": ("B", "Kras:34:T"), "Trp53 R245L": ("B", "Trp53:734:T"),
           "Kras G13R": ("C", "Kras:37:C"), "Apc Q186*": ("D", "Apc:556:T"), "Trp53 G263V": ("D", "Trp53:788:T")}
RUN_COLUMNS = ["study", "run", "data", "sample", "verdict", *SETS, "strain", "sites_needed"]
CHANGE_COLUMNS = ["study", "run", *CHANGES]
MIN_SITES = 10                                             # Costa 2026: fewer readable sites of a set say nothing about it


def comma_table(name):
    """A pinned file with commas. calls.py belongs to the frozen check of 0.1 and reads tables with tabs only."""
    calls.fetch(name)                                      # downloads it once and checks its SHA-256
    with open(calls.CACHE / f"{calls.FILES[name][1][:16]}.tsv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def pair(cell):
    x, n = (int(v) for v in cell.split("/"))
    if not 0 <= x <= n:
        raise ValueError(f"not a count: {cell}")
    return cell


def runs():
    out = []
    for r in calls.fetch("costa runs"):
        out.append(dict(study=r["study"], run=r["run"], data=r["strategy"], sample=" ".join(r["sample_title"].split()), verdict=r["verdict"],
                        **{k: pair(r[c]) for k, c in SETS.items()}, strain="" if r["strain"] == "-" else r["strain"], sites_needed=str(MIN_SITES)))
    return sorted(out, key=lambda r: (r["study"], r["run"]))


def changes():
    out = [dict(study=r["study"], run=r["run"], **{k: pair(r[f"{c} mutant/reads"]) for k, (_, c) in CHANGES.items()})
           for n in ("wilder changes 1", "wilder changes 2") for r in comma_table(n)]
    if len({r["study"] for r in out}) != len(out):
        raise ValueError("a study is listed twice")
    return sorted(out, key=lambda r: r["study"])


def compact(rows_runs, rows_changes):
    """The same numbers for the page, short: study -> {r: [[run, data, sample, verdict, strain, sets ...]], c: [run, changes ...]}"""
    out = {}
    for r in rows_runs:
        out.setdefault(r["study"], {}).setdefault("r", []).append([r["run"], r["data"], r["sample"], r["verdict"], r["strain"], *(r[k] for k in SETS)])
    for r in rows_changes:
        out.setdefault(r["study"], {})["c"] = [r["run"], *(r[k] for k in CHANGES)]
    return out
