"""One vocabulary for what each source says about a study. Pinned source files, checked by SHA-256.

A, B, C, D: the four tumors (mc38id's letters). "other": another named or unnamed tumor or cell line.
"mixed": more than one signal. "none": the source read the study but names no tumor.
"""
import csv, hashlib, os, urllib.request
from pathlib import Path

CACHE = Path(os.environ.get("LINEORIGIN_CACHE") or Path.home() / ".cache/lineorigin")
MC38ID = "https://raw.githubusercontent.com/gustavolac/mc38id/f2fb1c7de45d84ea83b119f8d1c4c72268c9bc07/"
PREPRINT = "https://raw.githubusercontent.com/jaredwilder/mc38-at-least-four-unrelated-tumors/1d55db64e3a87ba2815c89347e4dc136f21dd785/"
FILES = {
    "mc38id": (MC38ID + "tables/supplementary_table_1_studies.tsv", "f13d1e5c6b57eb365752c75d95ed8d6b462e9d8e10b1cb030ee3f8a6ef302ee9"),
    "preprint": (PREPRINT + "frozen/final_assignments.tsv", "5e3521c738a17d66ba8c9cace3be75a331c46299b17cb7d4183c8da74c883187"),
}
TUMORS = ("A", "B", "C", "D")
PREPRINT_CALLS = {
    "published MC38": ("A", ""), "KRAS G12C tumor": ("B", ""), "KRAS G13R tumor": ("C", ""), "APC Q186* tumor": ("D", ""),
    "CT26 (BALB/c colon tumor)": ("other", "CT26"), "Lewis lung carcinoma": ("other", "Lewis lung carcinoma"),
    "B16-F10 melanoma": ("other", "B16-F10"), "a separate tumor with Trp53 R270C": ("other", "a separate tumor with Trp53 R270C"),
    "BALB/c background, normal Kras": ("other", "BALB/c background, line not named"),
    "not assigned (too few covered sites)": ("none", "too few covered sites"),
    "host animal's Kras only": ("none", "only host cells seen"),
    "lacks the published MC38 mutations; Kras not read": ("none", "not A; Kras not read"),
}


def mc38id_call(verdict):
    if verdict in ("none_detected", "insufficient_coverage"):
        return "none", verdict.replace("_", " ")
    signals = verdict.removeprefix("several:").split(",") if verdict.startswith("several:") else [verdict]
    if any(s.startswith("mixture:") for s in signals):
        return "mixed", verdict
    lines = {s.removesuffix("(low_fraction)") for s in signals}
    if len(lines) > 1:
        return "mixed", verdict
    line = lines.pop()
    note = "low fraction" if "(low_fraction)" in verdict else ""
    if line.startswith("MC38-") and line[5:] in TUMORS:
        return line[5:], note
    if line in ("CT26", "4T1", "B16F10"):
        return "other", line
    if line == "unconfirmed-E":
        return "other", "a mutation set seen in one study"
    raise ValueError(f"unknown mc38id verdict: {verdict}")


def preprint_call(assignment):
    if assignment.startswith(("non-tumor", "tumor library with the layout of single-cell")):
        return "none", assignment
    if assignment not in PREPRINT_CALLS:
        raise ValueError(f"unknown preprint assignment: {assignment}")
    return PREPRINT_CALLS[assignment]


def fetch(name):
    """Rows of a pinned source file; downloaded once, refused if the bytes differ."""
    url, sha = FILES[name]
    path = CACHE / f"{sha[:16]}.tsv"
    data = path.read_bytes() if path.is_file() else urllib.request.urlopen(url, timeout=60).read()
    if hashlib.sha256(data).hexdigest() != sha:
        raise SystemExit(f"{name}: the file is not the pinned version ({path if path.is_file() else url})")
    if not path.is_file():
        CACHE.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return list(csv.DictReader(data.decode("utf-8").splitlines(), delimiter="\t"))


def source_calls():
    """{source: {study: (call, note)}}"""
    return {"mc38id": {r["study"]: mc38id_call(r["verdict"]) for r in fetch("mc38id")},
            "preprint": {r["study"]: preprint_call(r["final_assignment"]) for r in fetch("preprint")}}
