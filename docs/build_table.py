"""Build table.tsv, the two evidence tables and index.html from the pinned sources. `--check` rebuilds and compares instead of writing."""
import csv, html, io, json, re, sys
from collections import Counter
from pathlib import Path

import calls
import evidence
import more_sources
import single_cell

HERE = Path(__file__).resolve().parent
COLUMNS = """study gse title deposited tumor agreement named_by costa_2026 costa_2026_note wilder_2026 wilder_2026_note wilder_2026_sites wilder_2026_run
lineorigin lineorigin_note lineorigin_run rodrigues_2026 rodrigues_2026_note rodrigues_2026_sites rodrigues_2026_run
lineorigin_cells lineorigin_cells_note lineorigin_cells_sites lineorigin_cells_run
lineorigin_dna lineorigin_dna_note lineorigin_dna_sites lineorigin_dna_run
lineorigin_spatial lineorigin_spatial_note lineorigin_spatial_sites lineorigin_spatial_run barra_2026 barra_2026_note barra_2026_run french_2026 french_2026_note french_2026_run same_data_as pmid paper paper_note""".split()
SAME = {"B16F10": "B16-F10"}
CITED = {"mc38id": "costa_2026", "preprint": "wilder_2026", "lineorigin": "lineorigin", "single cell": "rodrigues_2026", "our cells": "lineorigin_cells", "our dna": "lineorigin_dna", "our slides": "lineorigin_spatial", "barra": "barra_2026", "french": "french_2026"}      # full references: REFERENCES.md
KNOWN = {"CT26", "4T1", "B16-F10", "Lewis lung carcinoma"}
RETRACTED = {"33830945"}                                    # all linked PubMed records checked on 2026-12-25, those of our single-cell studies on 2026-12-27
COSTA_NOTES = {                                             # studies with more than one signal, from the source's run table
    "PRJNA1129022": "tumor B and CT26 together in all 3 runs",
    "PRJNA801871": "different samples differ: 6 control runs are tumor B, 6 sgHcar1 runs are CT26",
    "PRJNA859788": "different samples differ: 3 runs are tumor A, 7 tumor C, 2 tumor C with a little CT26",
    "PRJNA860111": "different samples differ: 6 runs are tumor C, 2 CT26, 2 both, 4 too shallow",
    "PRJNA1226250": "mutations seen in no other study",
}
WILDER_NOTES = {
    "PRJNA1129022": "the run read is this study's CT26 control sample, so it says nothing about its MC38",
    "PRJEB127440": "the run read is this study's CMT93 sample, so it says nothing about its MC38",
    "PRJNA874066": "the run read is this study's B16 sample, so it says nothing about its MC38",
}
calls.FILES.update({
    "preprint papers 1": (calls.PREPRINT + "frozen/study_tumor_calls_240_papers.tsv", "12618ca22245ceaa37817372413282d89a1b8ff2b2c8e84890dd9d8041c16fc4"),
    "preprint papers 2": (calls.PREPRINT + "frozen/study_tumor_calls_rest_papers.tsv", "35635a0dc96f716dc9e6757940a6affbb9df412b30efc36d99b28269dfe8b6d1"),
})


def plain(title):
    """A title without markup: some records hold tags, some hold escaped tags."""
    return " ".join(re.sub(r"</?(i|b|sub|sup|em|strong)>", "", html.unescape(html.unescape(title)), flags=re.I).split())


def costa(row):
    call, note = calls.mc38id_call(row["verdict"])
    return call, COSTA_NOTES.get(row["study"], note)


def wilder(row):
    call, note = calls.preprint_call(row["final_assignment"])
    if row["study"] in WILDER_NOTES:
        return "none", WILDER_NOTES[row["study"]]
    if row["final_assignment"].startswith("not assigned") and row["registered_call"] == "no call":
        return "none", "sorted cells or other tissue; the sample may hold little tumor"
    if row["final_assignment"] == "host animal's Kras only":
        return "none", "host animal's Kras only"
    return call, note


def agreement(found):
    """found: {source: (call, note)} -> (tumor, agreement, sources that name something)"""
    named = {s: (c, SAME.get(n, n) if c == "other" else "") for s, (c, n) in found.items() if c != "none"}
    kinds = {c for c, _ in named.values()}
    who = ",".join(CITED.get(s, s) for s in named)
    if not named:
        return "none", "no call", who
    tumor = kinds.pop() if len(kinds) == 1 else ""
    if len(named) == 1:
        return tumor, "one source", who
    if tumor and tumor != "mixed" and len(set(named.values())) == 1:
        return tumor, "agree", who
    if tumor == "other" and len({n for _, n in named.values()} & KNOWN) > 1:
        return "", "conflict", who                     # two different known lines
    if tumor == "other":
        return "other", "partly agree", who            # both say none of the four, in different words
    if tumor == "mixed" or "mixed" in {c for c, _ in named.values()} and len({c for c, _ in named.values()}) == 2:
        return "mixed", "partly agree", who            # one saw a mixture, the other one tumor or line
    return "", "conflict", who


def local(name):
    with open(HERE / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def own_cells(row):
    """Our reading of one single-cell sample: (call, note, marks of the named tumor seen / readable, run). "Firm" and "ours alone" stand first in the note."""
    label = f"{row['label']}: " if row["label"] else ""
    return row["call"], f"one single-cell sample; {label}{row['note']}", row.get(row["call"], ""), row["run"]


def own_dna(row):
    """The same for our reading of one exome or genome."""
    label = f"{row['label']}: " if row["label"] else ""
    return row["call"], f"one {row['data']}; {label}{row['note']}", row.get(row["call"], ""), row["run"]


def own_spatial(row):
    """The same for our reading of Visium slides: several slides, the numbers of one."""
    return row["call"], f"Visium slides; {row['label']}: {row['note']}", row[row["call"]], row["run"]


def twins(cells):
    """{study: the study that holds the same reads under another number}, in both directions"""
    pairs = {r["study"]: r["same_data_as"] for r in cells if r["same_data_as"]}
    return pairs | {b: a for a, b in pairs.items()}


def build():
    info = {r["study"]: r for r in local("studies.tsv")}
    ours = {r["study"]: r for r in local("lineorigin_calls.tsv")}
    a = {r["study"]: r for r in calls.fetch("mc38id")}
    b = {r["study"]: r for r in calls.fetch("preprint")}
    papers = {r["study"]: r for n in ("preprint papers 1", "preprint papers 2") for r in calls.fetch(n)}
    cells = single_cell.studies()
    mine = {r["study"]: r for r in local("lineorigin_cells.tsv")}
    same = twins(mine.values())
    dna = {r["study"]: r for r in local("lineorigin_dna.tsv")}
    slides = {r["study"]: r for r in local("lineorigin_spatial.tsv")}
    barra, (french, french_same) = more_sources.barra(), more_sources.french()
    same |= french_same
    rows = []
    for s in sorted({*a, *b, *ours, *cells, *mine, *dna, *slides, *barra, *french}):
        p, q, w, o = papers.get(s, {}), a.get(s, {}), b.get(s, {}), ours.get(s, {})
        found = {}
        if q:
            found["mc38id"] = costa(q)
        if w:
            found["preprint"] = wilder(w)
        if o:
            found["lineorigin"] = (o["call"] or "none", o["no_call_reason"])
        if s in cells:
            found["single cell"] = cells[s][:2]
        m = mine.get(s, {})
        if m:
            found["our cells"] = own_cells(m)[:2]
        g = dna.get(s, {})
        if g:
            found["our dna"] = own_dna(g)[:2]
        v = slides.get(s, {})
        if v:
            found["our slides"] = own_spatial(v)[:2]
        for name, source in (("barra", barra), ("french", french)):
            if s in source:
                found[name] = source[s][:2]
        tumor, agree, who = agreement(found)
        c, d, e = (found.get(k, ("", "")) for k in ("mc38id", "preprint", "lineorigin"))
        pmids = list(dict.fromkeys(x for x in (p.get("pmid"), q.get("pmid"), *m.get("pmid", "").split(","), *g.get("pmid", "").split(","), *v.get("pmid", "").split(",")) if x))        # the paper whose title is shown comes first
        rows.append(dict(zip(COLUMNS, (
            s, info[s]["gse"], plain(info[s]["title"] or q.get("title", "")), w.get("deposited", "") or info[s]["first_public"], tumor, agree, who,
            *c, *d, w.get("published_MC38_sites_mutant/covered", ""), w.get("run", ""), *e, o.get("run", ""), *cells.get(s, ("",) * 4),
            *(own_cells(m) if m else ("",) * 4), *(own_dna(g) if g else ("",) * 4), *(own_spatial(v) if v else ("",) * 4), *barra.get(s, ("",) * 3), *french.get(s, ("",) * 3), same.get(s, ""), ",".join(pmids), plain(p.get("title", "") or m.get("paper", "") or g.get("paper", "") or v.get("paper", "")), "retracted" if RETRACTED & set(pmids) else ""))))
    return rows


def tsv(rows, columns):
    out = io.StringIO()
    w = csv.DictWriter(out, columns, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue()


def script(data):
    """JSON that cannot end the page's script element."""
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def render(rows, runs=(), changes=()):
    proof = evidence.compact(runs, changes)
    for r in local("lineorigin_calls.tsv"):
        proof.setdefault(r["study"], {})["l"] = [r["run"], f"{r['tumor_a_sites_carried']}/{r['tumor_a_sites_readable']}"]
    for r in local("lineorigin_cells.tsv"):
        proof.setdefault(r["study"], {})["s"] = [r["run"], *(r[t] for t in "ABCD")]
    for r in local("lineorigin_dna.tsv"):
        proof.setdefault(r["study"], {})["d"] = [r["run"], *(r[t] for t in "ABCD")]
    for r in local("lineorigin_spatial.tsv"):
        proof.setdefault(r["study"], {})["v"] = [r["run"], *(r[t] for t in "ABCD")]
    page = (HERE / "page.html").read_text(encoding="utf-8").replace("/*DATA*/[]", script(rows)).replace("/*EVIDENCE*/{}", script(proof))
    return {"table.tsv": tsv(rows, COLUMNS), "evidence_runs.tsv": tsv(runs, evidence.RUN_COLUMNS), "evidence_changes.tsv": tsv(changes, evidence.CHANGE_COLUMNS), "index.html": page}


if __name__ == "__main__":
    rows = build()
    files = render(rows, evidence.runs(), evidence.changes())
    if "--check" in sys.argv:
        bad = [n for n, t in files.items() if not (HERE / n).is_file() or (HERE / n).read_text(encoding="utf-8") != t]
        raise SystemExit(f"differs from a fresh build: {', '.join(bad)}" if bad else print("table.tsv, the evidence tables and index.html match a fresh build"))
    for n, t in files.items():
        (HERE / n).write_text(t, encoding="utf-8")
    print(len(rows), "studies;", dict(Counter(r["agreement"] for r in rows)), dict(Counter(r["tumor"] for r in rows)))
