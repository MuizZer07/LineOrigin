import json, re, shutil, subprocess
from pathlib import Path

import pytest

import build_table as b
import evidence as e

HERE = Path(__file__).parent


def stored(name):
    return b.local(name)


@pytest.mark.parametrize("cell", ["5/4", "-1/3", "x/2", "3"])
def test_a_wrong_count_stops_the_build(cell):
    with pytest.raises(ValueError):
        e.pair(cell)


def test_which_calls_are_weak():
    if not shutil.which("node"):
        pytest.skip("needs node")
    rule = re.search(r"const REASONS=.*?every\(Boolean\);", Path(__file__).with_name("page.html").read_text(encoding="utf-8"), re.S).group(0)
    rows = json.dumps(stored("table.tsv"))
    out = subprocess.run(["node", "-e", f"{rule}console.log(JSON.stringify(JSON.parse(require('fs').readFileSync(0)).filter(weak).map(r=>r.study)))"],
                         input=rows, capture_output=True, text=True, check=True).stdout
    alone = {r["study"] for r in stored("table.tsv") if r["named_by"] in ("lineorigin_cells", "lineorigin_dna")}
    theirs, ours = [s for s in json.loads(out) if s not in alone], [s for s in json.loads(out) if s in alone]
    rows = {r["study"]: r for r in stored("table.tsv")}
    new = {s for s in theirs if rows[s]["barra_2026"] or rows[s]["french_2026"]}
    assert new == {"PRJNA807316", "PRJNA836911", "PRJNA1491392", "PRJNA1110293"}          # tumor C by Barra 2026 alone, twice; tumor C by French 2026 alone; tumor B by few marks of ours and an untested match of French 2026
    theirs = [s for s in theirs if s not in new]
    assert theirs == ["PRJNA1200040", "PRJNA1261905", "PRJNA1391446", "PRJNA1468071", "PRJNA850409", "PRJNA850413"]
    assert ours == sorted([r["study"] for r in stored("lineorigin_cells.tsv") if r["label"] == "ours alone"] ) and len(ours) == 17          # not PRJNA1145300: French 2026 names tumor A there too, from the same genome


def test_every_row_belongs_to_a_study_of_the_table():
    # every study has evidence rows, except exactly those that only a single-cell source or our reading of DNA or slides, or Barra 2026 or French 2026, covers
    studies = {r["study"] for r in stored("table.tsv") if r["costa_2026"] or r["wilder_2026"] or r["lineorigin"]}
    assert all(r["rodrigues_2026"] or r["lineorigin_cells"] or r["lineorigin_dna"] or r["lineorigin_spatial"] or r["barra_2026"] or r["french_2026"] for r in stored("table.tsv") if r["study"] not in studies)
    runs, changes = stored("evidence_runs.tsv"), stored("evidence_changes.tsv")
    assert {r["study"] for r in runs + changes} == studies
    assert len({r["run"] for r in runs}) == len(runs) and len({r["study"] for r in changes}) == len(changes)


def test_the_marks_support_the_calls():
    """Where Costa 2026 names one tumor for a sample, at least 30 % of that tumor's own sites are mutated in it, its own rule."""
    n = 0
    for r in stored("evidence_runs.tsv"):
        if m := re.fullmatch(r"MC38-([ABCD])(\(low_fraction\))?", r["verdict"]):
            x, all_ = map(int, r[m.group(1)].split("/"))
            assert all_ >= int(r["sites_needed"]) and x / all_ >= 0.3, r["run"]
            n += 1
    assert n > 300


def js(code):
    """Runs the page's own functions, without a browser."""
    if not shutil.which("node"):
        pytest.skip("needs node")
    page = (HERE / "page.html").read_text(encoding="utf-8")
    verdict = re.search(r"function verdict\(a,b\)\{.*?\n(?=function compare)", page, re.S).group(0)
    return json.loads(subprocess.run(["node", "-e", f"{verdict};console.log(JSON.stringify({code}))"], capture_output=True, text=True, check=True).stdout)


@pytest.mark.parametrize("x,y,head", [
    ("A", "A", "Same tumor: A"), ("A", "B", "Different tumors: A and B"), ("A", "none", "Cannot be said"), ("", "B", "Cannot be said"), ("mixed", "A", "Cannot be said"),
    ("other", "A", "Different"), ("other", "other", "Cannot be said"), ("other", "none", "Cannot be said"), ("none", "none", "Cannot be said")])
def test_the_comparison(x, y, head):
    assert js(f"verdict({{tumor:{json.dumps(x)}}},{{tumor:{json.dumps(y)}}})")[0] == head
    assert js(f"verdict({{tumor:{json.dumps(y)}}},{{tumor:{json.dumps(x)}}})")[0].split(":")[0] == head.split(":")[0]


def test_the_page_uses_the_columns_of_the_tables():
    page = (HERE / "page.html").read_text(encoding="utf-8")
    assert json.loads(re.search(r"const SETS=(\[.*?\])", page).group(1)) == list(e.SETS)
    assert [tuple(x) for x in json.loads(re.search(r"CHANGES=(\[\[.*?\]\])", page).group(1))] == [(k, t) for k, (t, _) in e.CHANGES.items()]
    assert f"p[5]>={e.MIN_SITES}" in page


def test_the_guide_names_every_column_and_the_right_counts():
    guide = (HERE / "GUIDE.md").read_text(encoding="utf-8")
    rows = stored("table.tsv")
    for t in "ABCD":
        assert re.search(rf"^\| \*\*{t}\*\* \|.*\| {sum(r['tumor'] == t for r in rows)} studies \|$", guide, re.M), t
    for c in [*b.COLUMNS, *e.RUN_COLUMNS]:
        assert f"`{c}`" in guide or c.endswith("_note") and "`..._note`" in guide, c
