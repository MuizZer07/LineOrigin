"""0.2, step 2: apply the decisions made while reading the archive records. Writes samples.tsv (chosen) and rejected.tsv (with reasons).

The records were read by Claude, before any checker saw any of these samples. Muiz can overrule a decision before the freeze.
"""
import csv, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SORTED = "sorted or cultured immune cells"
REJECT = {
    ("LLC", 15): "another line (LLC 46), edited, from a study of new Kras G12C lines",
    ("LLC", 18): "contradictory record: tissue 'Rat tail', study 'mouse metagenome'",
    ("LLC", 21): "macrophages from the tumor",
    ("LLC", 22): "co-culture with another cell type (missed in the first reading, found by the review of 2026-12-26)",
    ("4T1", 3): "bone-marrow dendritic cells",
    ("EMT6", 2): "CD45 positive cells",
    ("liver", 3): "liver bud of an embryo, not liver tissue",
    ("colon", 1): "sorted cell nuclei",
    ("colon", 4): "sorted Th17 cells",
    ("colon", 5): "sorted cell nuclei",
    ("colon", 8): "cultured fibroblasts",
    ("spleen", 7): "stromal cells",
    ("spleen", 9): "megakaryocytes",
    ("spleen", 12): "study of dendritic cells; the record does not say whole spleen",
    ("spleen", 14): "endothelial cells",
    ("spleen", 19): "leukemia",
    ("spleen", 20): "red blood cell precursors",
    ("spleen", 22): "study of cultured B cells",
    ("spleen", 23): "B cells",
}
REJECT |= {("spleen", i): SORTED for i in (3, 4, 5, 6, 8, 10, 11, 13, 15, 16, 17, 18, 24, 25, 27, 28, 29, 30)}
CONTROLS = [("A", "SRR37568556", "PRJNA1434342"), ("B", "SRR35645991", "PRJNA1335378"), ("C", "SRR30576342", "PRJNA1157863"), ("D", "SRR13594945", "PRJNA698537")]
ALIKE = [("CT26", "SRR26337594", "PRJNA1026544"), ("CT26", "SRR27585748", "PRJNA1063267"), ("MCA205", "SRR30315327", "PRJNA1150178"), ("MCA205", "SRR15738869", "PRJNA761355"),
         ("MCA205", "SRR14878095", "PRJNA738675"), ("MCA205", "SRR22135545", "PRJNA893858"), ("MCA205", "SRR14421589", "PRJNA727297")]


def check_archive(rows):
    """Every run exists, belongs to its study, and is RNA-seq with at least 15 million reads."""
    query = " OR ".join(f'run_accession="{run}"' for _, run, _ in rows)
    data = urllib.parse.urlencode(dict(query=query, result="read_run", fields="run_accession,study_accession,read_count,library_strategy", format="tsv", limit=0)).encode()
    text = urllib.request.urlopen("https://www.ebi.ac.uk/ena/portal/api/search", data=data, timeout=60).read().decode()
    found = {r["run_accession"]: r for r in csv.DictReader(text.splitlines(), delimiter="\t")}
    for name, run, study in rows:
        r = found[run]
        assert r["study_accession"] == study and int(r["read_count"]) >= 15_000_000 and r["library_strategy"] == "RNA-Seq", (name, run, r)


def main():
    ranked = list(csv.DictReader(open(HERE / "ranked.tsv", encoding="utf-8"), delimiter="\t"))
    chosen, rejected, used = [], [], set()
    for r in ranked:
        key, group = (r["group"], int(r["rank"])), r["group"]
        if sum(c["group"] == group for c in chosen) == int(r["need"]):
            continue
        used.add(key)
        if key in REJECT:
            rejected.append(r | {"reason": REJECT[key]})
        else:
            chosen.append(r)
    assert set(REJECT) <= used, f"a decision that was not needed: {set(REJECT) - used}"
    assert len({c["study"] for c in chosen}) == len(chosen)
    for name, rows in (("samples.tsv", chosen), ("rejected.tsv", rejected)):
        with open(HERE / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, rows[0], delimiter="\t", lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    check_archive([(r["group"], r["run"], r["study"]) for r in chosen] + CONTROLS + ALIKE)
    with open(HERE / "controls.tsv", "w", encoding="utf-8") as f:
        f.write("set\tname\trun\tstudy\n" + "".join("\t".join((kind, *row)) + "\n" for kind, rows in (("control", CONTROLS), ("look-alike", ALIKE)) for row in rows))
    for g in dict.fromkeys(r["group"] for r in ranked):
        print(g, sum(c["group"] == g for c in chosen), "chosen,", sum(c["group"] == g for c in rejected), "rejected")
    print(len(chosen), "samples,", round(sum(float(c["gb"]) for c in chosen)), "GB")


if __name__ == "__main__":
    main()
