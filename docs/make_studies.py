"""Write studies.tsv (BioProject, GEO series, title, and the date of ENA where Wilder 2026 gives none) from NCBI and ENA. Needs the network; run only when the sources change.
`--new` keeps the rows that are there and adds what is missing."""
import csv, json, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import build_table
import calls
import more_sources
import single_cell

NCBI = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
ENA = "https://www.ebi.ac.uk/ena/portal/api/filereport?result=study&fields=study_title,first_public&format=json&accession="


def ncbi(tool, **p):
    time.sleep(0.5)
    data = urllib.parse.urlencode({"db": "gds", "retmode": "json", "retmax": 500, **p}).encode()
    return json.load(urllib.request.urlopen(NCBI + tool + ".fcgi", data=data, timeout=60))


def title(study):
    found = json.loads(urllib.request.urlopen(ENA + study, timeout=60).read() or "[]")
    return (" ".join(found[0]["study_title"].split()), found[0]["first_public"]) if found else ("", "")        # ENA does not hold every study


if __name__ == "__main__":
    every = sorted(set().union(*calls.source_calls().values(), single_cell.studies(), more_sources.barra(), more_sources.french()[0], {r["study"] for n in ("lineorigin_cells.tsv", "lineorigin_dna.tsv", "lineorigin_spatial.tsv") for r in build_table.local(n)}))
    path, old = Path(__file__).with_name("studies.tsv"), {}
    if "--new" in sys.argv:
        with open(path, encoding="utf-8", newline="") as f:
            old = {r["study"]: r for r in csv.DictReader(f, delimiter="\t")}
    studies = [s for s in every if s not in old]
    dated = {r["study"] for r in calls.fetch("preprint") if r["deposited"]}
    geo = {}
    for i in range(0, len(studies), 60):
        ids = ncbi("esearch", term="(" + " OR ".join(studies[i:i + 60]) + ") AND gse[ETYP]")["esearchresult"]["idlist"]
        if ids:
            for k, r in ncbi("esummary", id=",".join(ids))["result"].items():
                if k != "uids" and r.get("bioproject") in studies:
                    geo.setdefault(r["bioproject"], set()).add(r["accession"])
    ask = [s for s in every if s not in old or (s not in dated and not old[s].get("first_public"))]
    with ThreadPoolExecutor(12) as ex:
        titles = dict(zip(ask, ex.map(title, ask)))
    rows = [[s, old[s]["gse"], old[s]["title"]] if s in old else [s, ",".join(sorted(geo.get(s, []))), titles[s][0]] for s in every]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["study", "gse", "title", "first_public"])
        w.writerows([*r, "" if r[0] in dated else (old.get(r[0], {}).get("first_public") or titles.get(r[0], ("", ""))[1])] for r in rows)
    print(len(rows), "studies,", len(studies), "of them new,", sum(bool(r[1]) for r in rows), "with GEO series,", sum(bool(r[2]) for r in rows), "with a title")
