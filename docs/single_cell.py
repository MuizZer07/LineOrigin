"""The calls of Rodrigues 2026 for single-cell studies, from fixed versions of the author's tables. build_table.py and make_studies.py use it.

The source reads 10x libraries with the marks of Costa 2026 and a rule of its own for few reads (at least 5 marks seen, p < 0.0001). One or two samples per study.
Its control samples are not taken over, as they are not MC38. Studies whose download failed at the source are left out: they were not read.
"""
import calls
import evidence

URL = "https://raw.githubusercontent.com/birnayt/mc38-scrna-io-audit/32f3e27146573b00c4d552b6044dd1b37b42d75f/data/"
calls.FILES.update({
    "rodrigues first": (URL + "census_40_cohorts.csv", "d8913b1bd9e1f8012863ac33b4fa7441323cb6b98d6f993341f96600ff9e38ea"),
    "rodrigues second": (URL + "heldout_29_classifier_validation.csv", "1bf582fa10e8d0a8918808a8eef2472eac52c9e8da8b193e1aafa14a85c8af3b"),
    "rodrigues strict": (URL + "upstream_mc38id_f2fb1c7_comparison.csv", "1ad55d2a7e746c168e6d458000b0575560e066adae7665dd78963e5d4fece6d9"),
})
WORDS = {**{f"MC38-{t}": t for t in calls.TUMORS}, "host_only_or_low_tumor": "none"}


def join(runs):
    """[(run, word, sites, answer of mc38id's own mode for few reads)] of one study -> (call, note, sites, run) or None if nothing was read."""
    read = [(run, WORDS[word], sites, strict) for run, word, sites, strict in runs if word != "stream_error"]      # an unknown word stops the build
    if not read:
        return None
    named = {c for _, c, _, _ in read} - {"none"}
    if len(named) > 1:
        raise ValueError(f"two tumors in one study: {runs}")
    if not named:
        return "none", "single cells; no or too little tumor seen", "", read[0][0]
    call = named.pop()
    ours = [(r, r[3].replace("(low_depth)", "")) for r in read if r[1] == call]
    best, word = max(ours, key=lambda x: (x[1] == f"MC38-{call}", int(x[0][2].split("/")[0])))        # the run that mc38id's stricter rule confirms, then the one with most marks
    strict = {w for _, w in ours}
    note = "single cells"
    if word == f"MC38-{call}":
        other = [r[0] for r, w in ours if w == "B/MCA205-shared"]
        note += f"; for the run {' and '.join(other)} mc38id's own rule says tumor B or MCA205" if other else ""
    else:
        note += ("; mc38id's own rule for few reads says tumor B or MCA205" if "B/MCA205-shared" in strict else
                 "; few marks, mc38id's own rule for few reads names nothing" if strict - {""} else "; few marks, not compared with mc38id's own rule")
    return call, note, best[2], best[0]


def studies():
    """{study: (call, note, marks of the named tumor seen / readable, run)}"""
    strict = {r["srr"]: r["mc38id_f2fb1c7_low_depth"] for r in evidence.comma_table("rodrigues strict")}
    runs = {}
    for r in evidence.comma_table("rodrigues first"):
        runs.setdefault(r["bioproject"], []).append((r["srr"], r["call_10x_fisher"], r["sites_10x"], strict.get(r["srr"], "")))
    for r in evidence.comma_table("rodrigues second"):
        if not r["arm"].startswith("ArmC"):
            runs.setdefault(r["bioproject"], []).append((r["srr"], r["call_10x_frozen"], r["sites_10x"], strict.get(r["srr"], "")))
    return {s: j for s, v in runs.items() if (j := join(v))}
