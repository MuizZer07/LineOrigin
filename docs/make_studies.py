"""Write studies.tsv (BioProject, GEO series, title) from NCBI and ENA. Needs the network; run only when the sources change."""
import csv, json, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import calls

NCBI = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
ENA = "https://www.ebi.ac.uk/ena/portal/api/filereport?result=study&fields=study_title&format=json&accession="


def ncbi(tool, **p):
    time.sleep(0.5)
    data = urllib.parse.urlencode({"db": "gds", "retmode": "json", "retmax": 500, **p}).encode()
    return json.load(urllib.request.urlopen(NCBI + tool + ".fcgi", data=data, timeout=60))


def title(study):
    found = json.loads(urllib.request.urlopen(ENA + study, timeout=60).read() or "[]")
    return " ".join(found[0]["study_title"].split()) if found else ""        # ENA does not hold every study


if __name__ == "__main__":
    studies = sorted(set().union(*calls.source_calls().values()))
    geo = {}
    for i in range(0, len(studies), 60):
        ids = ncbi("esearch", term="(" + " OR ".join(studies[i:i + 60]) + ") AND gse[ETYP]")["esearchresult"]["idlist"]
        if ids:
            for k, r in ncbi("esummary", id=",".join(ids))["result"].items():
                if k != "uids" and r.get("bioproject") in studies:
                    geo.setdefault(r["bioproject"], set()).add(r["accession"])
    with ThreadPoolExecutor(12) as ex:
        titles = dict(zip(studies, ex.map(title, studies)))
    with open(Path(__file__).with_name("studies.tsv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["study", "gse", "title"])
        w.writerows([s, ",".join(sorted(geo.get(s, []))), titles[s]] for s in studies)
    print(len(studies), "studies,", len(geo), "with GEO series,", sum(map(bool, titles.values())), "with a title")
