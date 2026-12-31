"""The CT26 page: its table, its build and its search. The search runs in Node (skipped without it)."""
import csv, json, re, shutil, subprocess
from pathlib import Path

import pytest

import build_ct26 as b

ROWS = list(csv.DictReader(open(b.HERE / "table.tsv", encoding="utf-8"), delimiter="\t"))
HELD = int((b.HERE / "held_back.txt").read_text())
ANSWERS = {"CT26", "cannot be told", "another line", "no line seen", "weak sign of CT26", "CT26 in one of two samples"}


def test_the_table():
    assert len(ROWS) + HELD == 126 and len({r["study"] for r in ROWS}) == len(ROWS) and {r["answer"] for r in ROWS} <= ANSWERS and {r["kind"] for r in ROWS} <= {"culture", "tumor", "not said"}
    for r in ROWS:
        assert (r["samples"] == "2") == bool(r["run_2"]) == (r["answer"] not in ("CT26", "cannot be told")), r["study"]        # what is not CT26 rests on two samples
        assert int(r["marks_mutated"]) <= int(r["marks_readable"]) <= 142 and (r["answer"] != "CT26" or int(r["marks_mutated"]) > int(r["marks_readable"]) / 2)


def test_the_page_is_a_fresh_build_with_the_right_numbers():
    page = (b.HERE / "index.html").read_text(encoding="utf-8")
    assert page == b.render() and "{{" not in page and f"<b>In {sum(r['answer'] == 'CT26' for r in ROWS)} of them, our checks named CT26 in that sample and no other line.</b>" in page and ("not listed" in page) == bool(HELD)
    assert not re.search(r"<(script|link|img|iframe)[^>]+(src|href)=[\"']https?:", page)                                  # nothing is loaded from elsewhere


def test_a_title_cannot_end_the_script(monkeypatch, tmp_path):
    (tmp_path / "ct26").mkdir(); shutil.copy(b.HERE / "page.html", tmp_path / "ct26"); (tmp_path / "ct26/held_back.txt").write_text("0"); (tmp_path / "table.tsv").write_text("study\nX\n")
    (tmp_path / "ct26/table.tsv").write_text("study\tanswer\ttitle\nX\tCT26\t</script><b>x\n"); monkeypatch.setattr(b, "HERE", tmp_path / "ct26"); page = b.render()
    assert "</script><b>" not in page and '"mc38":true' in page and "not listed" not in page


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node")
def test_search():
    page = (b.HERE / "index.html").read_text(encoding="utf-8"); parts = re.search(r"const ROWS=.*?;\n(const \$=.*?)\nlet answer", page, re.S)[1]; find = re.search(r"function query\(s\)\{.*?\n  return r=>.*?\n", page, re.S)[0]
    asked = [ROWS[0]["study"], ROWS[0]["run"].lower(), ROWS[0]["study"][:-1], "https://www.ncbi.nlm.nih.gov/bioproject/" + ROWS[5]["study"], "  ", "zzzz", next(r["gse"] for r in ROWS if r["gse"]), ROWS[0]["study"] + " nonexistent", ROWS[0]["study"] + " " + ROWS[0]["title"].split()[0], "https://www.ncbi.nlm.nih.gov/bioproject/" + ROWS[5]["study"] + " nonexistent", "https://www.ncbi.nlm.nih.gov/bioproject/" + ROWS[5]["study"] + " tumor" + ROWS[5]["study"]]
    code = f"const ROWS={json.dumps(ROWS)};{parts}\n{find}\nconsole.log(JSON.stringify({json.dumps(asked)}.map(q=>ROWS.filter(query(q)).map(r=>r.study))))"
    got = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout)
    assert got[0] == got[1] == [ROWS[0]["study"]] and got[2] == [] and got[3] == [ROWS[5]["study"]] and len(got[4]) == len(ROWS) and got[5] == [] and len(got[6]) == 1 and got[7] == [] and got[8] == [ROWS[0]["study"]] and got[9] == got[10] == []


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node")
def test_back_from_a_study_link_shows_all_again():
    """Another section, a study link, then Back twice; and a search that the visitor typed stays."""
    page = (b.HERE / "index.html").read_text(encoding="utf-8"); code = re.search(r'let byLink="";\nfunction route\(\)\{.*?\n', page, re.S)[0]; study = ROWS[3]["study"]
    run = f"""const ROWS={json.dumps(ROWS)},box={{value:"",scrollIntoView(){{}}}},$=()=>box,location={{hash:""}},draw=()=>{{}};let answer,kind,shown;{code}
        const go=h=>{{location.hash=h;route();return box.value}},out=["#how","#{study}","#how",""].map(go);go("#{study}");box.value="typed";out.push(go(""),go("#%"));console.log(JSON.stringify(out))"""
    r = subprocess.run(["node", "-e", run], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-900:]
    assert json.loads(r.stdout) == ["", study, study, "", "typed", "typed"]
