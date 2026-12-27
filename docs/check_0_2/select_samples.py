"""0.2, step 1: order the candidates by a hash of their study number, so nobody picks them. Metadata only, downloads no reads.

Writes ranked.tsv: per group, three times as many candidates as needed (spleen: twelve times). A person then reads each record from the top and takes the first that pass.
"""
import csv, hashlib, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
NEED = {"LLC": 20, "B16": 10, "4T1": 10, "Pan02": 10, "Hepa1-6": 10, "EMT6": 10, "liver": 5, "spleen": 5, "colon": 5, "skin": 5}
DEEPER = {"spleen": 12}                                         # most "spleen" records are sorted immune cells, so more of the same order is read
CAP = 15_000_000                                                # reads (or read pairs) used per sample


def rank(rows):
    out = []
    for group, n in NEED.items():
        ordered = sorted((r for r in rows if r["name"] == group), key=lambda r: hashlib.sha256(r["study"].encode()).hexdigest())
        out += [dict(group=group, rank=i, need=n, **{k: r[k] for k in ("study", "run", "reads", "label", "strain", "sample_title", "study_title")}) for i, r in enumerate(ordered[:DEEPER.get(group, 3) * n], 1)]
    return out


def sizes(rows):
    query = " OR ".join(f'run_accession="{r["run"]}"' for r in rows)
    data = urllib.parse.urlencode(dict(query=query, result="read_run", fields="run_accession,read_count,fastq_bytes", format="tsv", limit=0)).encode()
    text = urllib.request.urlopen("https://www.ebi.ac.uk/ena/portal/api/search", data=data, timeout=60).read().decode()
    found = {r["run_accession"]: r for r in csv.DictReader(text.splitlines(), delimiter="\t")}
    for r in rows:
        e = found[r["run"]]
        r["gb"] = round(sum(int(x) for x in e["fastq_bytes"].split(";") if x) * min(1, CAP / int(e["read_count"])) / 1e9, 2)


if __name__ == "__main__":
    ranked = rank(list(csv.DictReader(open(HERE.parent / "known_origin/candidates.tsv", encoding="utf-8"), delimiter="\t")))
    sizes(ranked)
    with open(HERE / "ranked.tsv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ranked[0], delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(ranked)
    first = [r for r in ranked if r["rank"] <= r["need"]]
    print(f"{len(ranked)} ranked; the first {len(first)}: {sum(r['gb'] for r in first):.0f} GB to download, largest {max(r['gb'] for r in first)} GB, without size {sum(r['gb'] == 0 for r in first)}")
