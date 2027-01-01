"""The B16 page: its table, its build and its search. The search runs in Node (skipped without it). Page and search are tried on invented studies, so they are tested before there are answers; the real table is tested once it exists."""
import csv, json, re, shutil, subprocess

import pytest

import build_b16 as b

COLUMNS = "study gse title deposited kind answer detail samples run sample_title marks_mutated marks_readable run_2 sample_title_2 marks_mutated_2 marks_readable_2".split()
ONE = {"B16", "cannot be told", "not read", "weak sign of B16"}                          # may rest on one sample
ANSWERS = ONE | {"another line", "B16 and another line", "no line seen", "B16 in one of two samples", "B16 in one sample, weak sign in the other"}
there = pytest.mark.skipif(not (b.HERE / "table.tsv").is_file(), reason="nothing is scored yet")
node = pytest.mark.skipif(not shutil.which("node"), reason="needs Node")


def invented():
    """Studies that do not exist, with every answer and kind of sample"""
    out, say = [], sorted(ANSWERS - {"B16"})
    for i in range(64):
        a = say[i // 4 % len(say)] if i % 4 == 0 else "B16"; two = a not in ONE
        out.append(dict.fromkeys(COLUMNS, "") | dict(study=f"PRJNA{i + 1:07d}", gse=f"GSE{i + 1:07d}" if i % 3 else "", title=f"Invented{i} study about nothing </script><b>", deposited="2026-01-01", kind=("culture", "tumor", "not said")[i % 3], answer=a, detail="an invented answer", samples=2 if two else 1, run=f"SRR{i + 1:07d}",
            sample_title=f"made-up sample {i}", marks_mutated=0 if a in ("not read", "no line seen", "another line") else 3 if a != "B16" else 24 + i % 6, marks_readable=0 if a == "not read" else 32) | (dict(run_2=f"SRR{i + 500:07d}", sample_title_2="another made-up sample", marks_mutated_2=0, marks_readable_2=30) if two else {}))
    return [{k: str(v) for k, v in r.items()} for r in out]


def write(folder, held=3):
    with open(folder / "table.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COLUMNS, delimiter="\t", lineterminator="\n"); w.writeheader(); w.writerows(invented())
    (folder / "facts.json").write_text(json.dumps(dict(held=held, single=min(held, 1), judged=20, right=19, untold=2)))


@pytest.fixture
def page(tmp_path):
    write(tmp_path); return b.render(tmp_path / "table.tsv", tmp_path / "facts.json")


@there
def test_the_table():
    rows = list(csv.DictReader(open(b.HERE / "table.tsv", encoding="utf-8"), delimiter="\t")); n = json.loads((b.HERE / "facts.json").read_text())
    assert len(rows) + n["held"] == 272 and len({r["study"] for r in rows}) == len(rows) and {r["answer"] for r in rows} <= ANSWERS and {r["kind"] for r in rows} <= {"culture", "tumor", "not said"}
    assert n["right"] >= .9 * n["judged"]
    for r in rows:
        assert (r["samples"] == "2") == bool(r["run_2"]) and (r["answer"] in ONE or r["run_2"]), r["study"]               # what names something else, or nothing, rests on two samples
        assert int(r["marks_mutated"]) <= int(r["marks_readable"]) <= 35
    page = (b.HERE / "index.html").read_text(encoding="utf-8"); assert page == b.render() and "DRAFT" not in page


def test_the_page(page, tmp_path):
    one = sum(r["answer"] == "B16" for r in invented())
    assert "{{" not in page and "from each of 67 studies" in page and "64 of them are listed here" in page and f"<b>In {one} of the 64, our checks named B16 in that sample and no other line.</b>" in page and "The other 3 are not listed: 2 because two samples did not settle the answer and 1 because its record speaks of single cells." in page and "Of 20 cultures" in page and "19 were named B16" in page and "2 more could not" in page
    assert not re.search(r"<(script|link|img|iframe)[^>]+(src|href)=[\"']https?:", page) and "</script><b>" not in page and "DRAFT" not in page       # nothing from elsewhere; a title cannot end the script
    write(tmp_path, 0); assert "are not listed" not in b.render(tmp_path / "table.tsv", tmp_path / "facts.json") and "made up" in b.render(tmp_path / "table.tsv", tmp_path / "facts.json", True)


@node
def test_search(page):
    rows = invented(); parts = re.search(r"const ROWS=.*?;\n(const \$=.*?)\nlet answer", page, re.S)[1]; find = re.search(r"function query\(s\)\{.*?\n  return r=>.*?\n", page, re.S)[0]; s = rows[5]["study"]; link = "https://www.ncbi.nlm.nih.gov/bioproject/" + s
    asked = [s, rows[5]["run"].lower(), s[:-1], link, "  ", "zzzz", rows[5]["gse"], s + " nonexistent", s + " invented5", link + " nonexistent"]
    code = f"const ROWS={json.dumps(rows)};{parts}\n{find}\nconsole.log(JSON.stringify({json.dumps(asked)}.map(q=>ROWS.filter(query(q)).map(r=>r.study))))"
    got = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout)
    assert got[0] == got[1] == got[3] == got[6] == got[8] == [s] and len(got[4]) == len(rows) and got[2] == got[5] == got[7] == got[9] == []


@node
def test_back_from_a_study_link_shows_all_again(page):
    """Another section, a study link, then Back twice; and a search that the visitor typed stays."""
    rows = invented(); code = re.search(r'let byLink="";\nfunction route\(\)\{.*?\n', page, re.S)[0]; study = rows[3]["study"]
    run = f"""const ROWS={json.dumps(rows)},box={{value:"",scrollIntoView(){{}},focus(){{}}}},$=()=>box,location={{hash:""}},draw=()=>{{}};let answer,kind,shown;{code}
        const go=h=>{{location.hash=h;route();return box.value}},out=["#how","#{study}","#how",""].map(go);go("#{study}");box.value="typed";out.push(go(""),go("#%"));console.log(JSON.stringify(out))"""
    r = subprocess.run(["node", "-e", run], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-900:]
    assert json.loads(r.stdout) == ["", study, study, "", "typed", "typed"]
