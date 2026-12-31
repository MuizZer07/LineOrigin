"""The calls of Barra 2026 and French 2026. build_table.py and make_studies.py use them.

Barra 2026 reads one RNA run of each study with marks of its own. Only its limits for tumor A were fixed before its main round; the marks and groups
for the other tumors were made after its author had seen data, without such limits. Its tables come from a fixed version. A study that the author chose
but gives no result for is left out: we do not know that it was read.
French 2026 is a text without a table of studies. french_calls.tsv holds the studies that the text ties to a tumor by accession, entered by hand with the
place in the text (PDF of doi:10.5281/zenodo.25592692, version 2, SHA-256 86d4e598cfc8be1c...). About half of its 56 studies are given as totals only.
"""
import csv, re
from pathlib import Path

import calls

URL = "https://raw.githubusercontent.com/gbbarra/mc38-lineages/118aad30f3b02c895c9fd2409dee4461e7638054/dados/"
calls.FILES.update({
    "barra first": (URL + "rna/classificacao_rna.tsv", "a2e87a42f2b0fc97acb9eb3885f090da2066b4045ea9843f969814b6eea95dce"),
    "barra lineages": (URL + "neoantigenos/estudos.tsv", "cf070b12b49c39662d84fd9e821e77641bfbd882e1aecca39553e4e6c66270ab"),
    "barra last": (URL + "rna/numeros_rna5.txt", "cdc5e7f6d1cfa54da05fe8fd5517f2ecaa04ce191fa7874fadc3e274f5b3359e"),
})
R270C = ("other", "a separate tumor with Trp53 R270C")          # the words of Wilder 2026 for the same tumor, so that the two can agree
LINEAGE = {"principal": ("A", ""), "segunda": ("B", ""), "terceira": ("C", ""), "quarta": ("D", ""), "par_R270C": R270C}
FIRST = {"familia_A": ("A", ""), "nao_e_A": ("none", "not A; no other tumor named"),
         "indeterminado": ("none", "between the limits for tumor A"), "sem_leitura": ("none", "too few readable marks")}
UNNAMED = {"controle_principal", "controle_segunda", "nenhuma", "pouca_leitura"}      # groups of the last round that name nothing new


def last_round(text):
    """{study: (call, note, run)} of the last round, which the author gives as a printed list with one heading for each group"""
    out, group = {}, None
    for line in text.splitlines():
        if line.startswith("=="):
            group = (m := re.match(r"== (\w+):", line)) and m[1]
            if group not in LINEAGE and group not in UNNAMED:
                raise ValueError(f"unknown group of Barra 2026: {line}")
        elif group in LINEAGE and "PRJ" in line:
            m = re.match(r"\s+(PRJ[A-Z]+\d+)_([DES]RR\d+)(\s|$)", line)
            if not m or m[1] in out:
                raise ValueError(f"unreadable or repeated line of Barra 2026: {line}")
            out[m[1]] = (*LINEAGE[group], m[2])
    return out


def barra():
    """{study: (call, note, run)}"""
    out = {}
    for r in calls.fetch("barra first"):
        study, run = r["rotulo"].split("_")
        if study in out:
            raise ValueError(f"Barra 2026 gives two results for {study}")
        out[study] = (*FIRST[r["veredito"]], run)                # an unknown word stops the build
    calls.fetch("barra last")                                    # downloads it once and checks its SHA-256
    last = last_round((calls.CACHE / f"{calls.FILES['barra last'][1][:16]}.tsv").read_text(encoding="utf-8"))
    for study, call, note, run in [(r["bioproject"], *LINEAGE[r["linhagem"]], r["run"]) for r in calls.fetch("barra lineages")] + [(s, *x) for s, x in last.items()]:
        if out[study][0] not in ("none", call) or out[study][2] != run:
            raise ValueError(f"Barra 2026 names two tumors or two runs for {study}")
        out[study] = (call, note, run)
    return out


def french():
    """{study: (call, note, run)}, and {study: the study with the same data}"""
    with open(Path(__file__).with_name("french_calls.tsv"), encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    if len({r["study"] for r in rows}) != len(rows) or {r["call"] for r in rows} - {*"ABCD", "other", "none"}:
        raise ValueError("french_calls.tsv: a study twice, or an unknown call")
    return {r["study"]: (r["call"], r["note"], r["run"]) for r in rows}, {r["study"]: r["same_data_as"] for r in rows if r["same_data_as"]}
