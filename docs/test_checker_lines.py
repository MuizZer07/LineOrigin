"""The ten mouse lines on the checker page (checker/lines.js), run in Node: the rule on fixed counts, the first million spots, and how the answer stands beside that for MC38. Skipped where Node is missing.

The expected numbers are those of the Python program with which the marks were tested."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent; CHECKER = next(d for d in (HERE / "checker", HERE / "../lookup/checker") if (d / "lines.js").exists()); PANEL = json.loads((CHECKER / "panel/mouse_lines.json").read_text()); X = CHECKER / "examples"
NAMES = [x["group"] for x in PANEL["lines"]]; FLIP = str.maketrans("ACGT", "TGCA")
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="needs Node")


def ask(tmp_path, mode, what):
    f = tmp_path / "jobs.json"; f.write_text(json.dumps(what)); r = subprocess.run(["node", HERE / "lines.mjs", mode, f], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-900:]
    return json.loads(r.stdout)


def counts(depth, **share):
    """So many reads at each mark, and the share of mutant reads that a sample made of these lines would show, rounded."""
    out = []
    for *_, v, lines in PANEL["marks"]: k = round(depth * v * sum(share.get(NAMES[l], 0) for l in lines)); out += [depth - k, 0, k, 0]
    return out


CASES = [(12, {x: 1}) for x in NAMES] + [(200, {"CT26": .9, "MB49": .1}), (200, {"CT26": .5, "E0771": .5}), (200, {"CT26": .95, "LLC": .05}), (12, {}), (0, {})]


def test_the_rule(tmp_path):
    got = ask(tmp_path, "rules", [counts(d, **{k: v for k, v in s.items()}) for d, s in CASES]); short = [[g["names"], g["traces"], g["state"], {x: [round(e["score"], 4), e["share"], e["places"], e["readable"], e["mutant"]] for x, e in g["evidence"].items()}] for g in got]
    assert short == json.loads((HERE / "test_lines_expected.json").read_text())
    assert [g["names"] for g in got[:10]] == [[x] for x in NAMES] and got[-2]["state"] == "none" and got[-1]["state"] == "unknown"


def test_the_marks_are_their_own():
    words = [w for m in PANEL["marks"] for x in m[2:4] for w in (x, x.translate(FLIP)[::-1])]; assert len(words) == len(set(words)) == 4 * 629 and PANEL["rule"]["version"] == "2" and PANEL["tests"][0]["passed"]


def write(path, seqs, mate=1): path.write_text("".join(f"@r{i} {mate}:N:0\n{s}\n+\n{'I' * len(s)}\n" for i, s in enumerate(seqs))); return str(path)


def test_only_the_first_million_spots(tmp_path):
    """The mutant word of the first mark stands in read 1,000,000 and in read 1,000,001. Only the first counts, in both reads of a pair, with several files, and in a quick look."""
    usual, word = PANEL["marks"][0][2:4]; n = 1_000_000; empty = ["ACGTACGTACGTACGTACGTACGTACGTACGT"]; seqs = empty * (n - 1) + [word] * 2
    one, two = write(tmp_path / "a_R1.fastq", seqs), write(tmp_path / "a_R2.fastq", seqs, 2); part = write(tmp_path / "b.fastq", empty * (n - 2) + [word]); rest = write(tmp_path / "c.fastq", [word] * 5)
    got = ask(tmp_path, "files", [{"files": f, "limit": l, "single": s} for f, l, s in (([one, two], None, False), ([one], None, False), ([one, two], None, True), ([part, rest], None, True), ([rest, one, two], None, False), ([one], 1000, False))])
    assert [sum(g["counts"][2:4]) for g in got] == [2, 1, 1, 2, 5, 0] and [g["result"]["lines"]["spots"] for g in got] == [n] * 5 + [1000]
    assert [g["result"]["reads"] for g in got] == [2 * n + 2, n + 1, 2 * n + 2, n + 4, 2 * n + 7, 1000]                                      # the check for MC38 reads everything


def test_the_answer_for_mc38_is_the_same_with_and_without_the_lines(tmp_path):
    f = [str(X / f"example_bulk_R{i}.fastq.gz") for i in (1, 2)]; new = ask(tmp_path, "files", [{"files": f}])[0]["result"]; assert new["answer"]["names"] == ["A"] and new["lines"]["names"] == [] and new["lines"]["beside"] == "quiet"
    r = subprocess.run(["node", "--input-type=module", "-e", """import fs from "node:fs"; let last; globalThis.onmessage = null; globalThis.postMessage = d => { if (d.result) last = d; }; await import("%s/worker.js");
        await globalThis.onmessage({ data: { panel: ["sites", "kmers", "strains", "lineorigin_marks"].map(f => fs.readFileSync("%s/panel/" + f + ".tsv", "utf8")) } });
        await globalThis.onmessage({ data: { files: %s.map(f => new File([fs.readFileSync(f)], f.split("/").at(-1))), kind: "bulk" } }); fs.writeSync(1, JSON.stringify(last.result));""" % (CHECKER.resolve(), CHECKER.resolve(), json.dumps(f))], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-900:]
    old = json.loads(r.stdout); assert "lines" not in old and {k: v for k, v in new.items() if k != "lines"} == old


def test_only_for_bulk_rna(tmp_path):
    cells = [str(X / f"example_cells_S1_L001_R{i}_001.fastq.gz") for i in (1, 2)]; dna = [str(X / f"example_dna_R{i}.fastq.gz") for i in (1, 2)]
    got = ask(tmp_path, "files", [{"files": cells, "kind": "cells"}, {"files": cells, "kind": "spatial"}, {"files": dna, "kind": "dna"}, {"files": cells}]); assert all("lines" not in g["result"] for g in got) and got[3]["result"]["looksLikeCells"]



def test_the_million_with_other_orders_and_lengths(tmp_path):
    """Read 2 before read 1, another sample's file between the two, a longer read 2, both reads in one file, and a quick look of 2 million."""
    word = PANEL["marks"][0][3]; n = 1_000_000; empty = ["ACGT" * 8]; one, two = write(tmp_path / "a_R1.fastq", empty * n + [word]), write(tmp_path / "a_R2.fastq", empty * (n - 1) + [word] * 3, 2); small, more = write(tmp_path / "s_R1.fastq", [word] * 4), write(tmp_path / "s_R2.fastq", [word] * 9, 2)
    got = ask(tmp_path, "files", [{"files": f, "limit": l} for f, l in (([two, one], None), ([small, one, more, two], None), ([one, two], 2_000_000))]); assert [sum(g["counts"][2:4]) for g in got] == [1, 8, 1] and all(g["result"]["lines"]["spots"] == n and not g["result"]["lines"]["whole"] for g in got)                    # 4 + 4: a longer read 2 gets no more than its read 1


def made(path, **share):
    seqs = []
    for m in PANEL["marks"]: k = round(20 * m[4] * sum(share.get(NAMES[l], 0) for l in m[5])); seqs += [m[3]] * k + [m[2]] * (20 - k)
    return write(path, seqs)


def test_what_the_page_says(tmp_path):
    ex = str(X / "example_bulk_R1.fastq.gz"); a = made(tmp_path / "a.fastq", **{"Hepa1-6": 1}); jobs = [[a], [made(tmp_path / "b.fastq", MB49=.5, E0771=.5)], [made(tmp_path / "c.fastq", CT26=1)], [ex, a], [ex], [made(tmp_path / "d.fastq")], [made(tmp_path / "e.fastq", B16=.5, E0771=.5)]]
    lead, several, same, also, quiet, none, apart = (g["text"] for g in ask(tmp_path, "page", [{"files": f, "single": True} for f in jobs]))
    assert lead.startswith("Hepa1-6 liver carcinoma\n") and "MC38 beside this line is not ruled out" in lead and lead.index("Which of ten") < lead.index("What the tumor answer")
    assert several.startswith("More than one line: ") and "Mixtures of these lines were not tested" in several
    assert apart.startswith("The checks name different lines\n") and "Please do not rely on either" in apart                                       # the check for MC38 knows B16, not E0771
    assert same.startswith("CT26 colon carcinoma\n") and "not independent proof" in same
    assert also.startswith("Tumor A\n") and "The ten-line check names Hepa1-6 liver carcinoma in these reads too" in also
    assert quiet.startswith("Tumor A\n") and quiet.index("Which of ten") > quiet.index("Is your target there?") and "MC38 is not among them" in quiet
    assert "None of the ten was found. That does not rule one out" in none and "Cannot be told" in none


def test_a_missing_or_wrong_file_of_the_lines_leaves_mc38_alone(tmp_path):
    f = tmp_path / "x.mjs"; f.write_text("""import fs from "node:fs"; const C = "%s/"; let last; globalThis.onmessage = null; globalThis.postMessage = d => { last = d; }; await import(C + "worker.js"); const { LinePanel } = await import(C + "lines.js"), good = JSON.parse(fs.readFileSync(C + "panel/mouse_lines.json", "utf8"));
        const panel = ["sites", "kmers", "strains", "lineorigin_marks"].map(f => fs.readFileSync(C + "panel/" + f + ".tsv", "utf8")), files = [new File([fs.readFileSync(C + "examples/example_bulk_R1.fastq.gz")], "a.fastq.gz")], out = [];
        for (const lines of [undefined, null, "", "<html>", "{}"]) { await onmessage({ data: { panel, lines } }); await onmessage({ data: { files, kind: "bulk" } }); out.push([last.result.answer.names[0], "lines" in last.result]); }
        const bad = change => { const d = structuredClone(good); change(d); try { new LinePanel(JSON.stringify(d)); return false; } catch { return true; } };
        console.log(JSON.stringify([out, [d => { d.k = 29; }, d => { d.rule.version = "3"; }, d => { d.rule.settings.error_from_sample = 1; }, d => { d.rule.settings.error = 0.1; }, d => { d.strands = "one"; }].map(bad), bad(() => {})]));""" % CHECKER.resolve()); r = subprocess.run(["node", f], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-900:]
    assert json.loads(r.stdout) == [[["A", False]] * 5, [True] * 5, False]


T, L = "tumor", "line"
@pytest.mark.parametrize("answer, calls, names, want", [
    ({"kind": T, "names": ["A"]}, ["MC38-A"], [], "quiet"), ({"kind": T, "names": ["A"]}, ["MC38-A"], ["B16"], "also"), ({"kind": "pair", "names": ["B/MCA205"]}, [], ["B16"], "also"), ({"kind": "mixture", "names": ["A", "C"]}, [], ["B16", "LLC"], "also"), ({"kind": "mixture", "names": ["A", "C"]}, [], [], "quiet"),
    ({"kind": "mixture", "names": ["4T1", "B16"]}, [], ["4T1", "B16"], "same"), ({"kind": "mixture", "names": ["4T1", "B16"]}, [], ["B16"], "apart"), ({"kind": "mixture", "names": ["4T1", "B16"]}, [], [], "unconfirmed"), ({"kind": "mixture", "names": ["C", "B16"]}, ["MC38-C"], ["B16"], "also"),
    ({"kind": "none"}, [], ["Hepa1-6"], "lead"), ({"kind": "unknown"}, [], ["Hepa1-6"], "lead"), ({"kind": "possible", "maybe": ["LLC"]}, [], ["Hepa1-6"], "lead"), ({"kind": "possible", "maybe": ["LLC"]}, [], ["LLC"], "lead"), ({"kind": "none"}, [], ["B16", "LLC"], "several"),
    ({"kind": "unknown"}, ["LL2"], ["LLC"], "lead"), ({"kind": "unknown"}, ["PAN02"], ["LLC"], "apart"), ({"kind": "unknown"}, ["MC38-A"], ["LLC"], "apart"), ({"kind": "unknown"}, ["MC38-A"], [], "quiet"), ({"kind": "none"}, [], [], "quiet"),
    ({"kind": L, "names": ["CT26"]}, ["CT26"], ["CT26"], "same"), ({"kind": L, "names": ["CT26"]}, ["CT26"], ["4T1"], "apart"), ({"kind": L, "names": ["CT26"]}, ["CT26"], ["4T1", "CT26"], "apart"), ({"kind": L, "names": ["4T1"], "maybe": ["LLC"]}, ["4T1"], ["4T1"], "same"), ({"kind": L, "names": ["4T1"], "maybe": ["LLC"]}, ["4T1"], ["4T1", "LLC"], "same"), ({"kind": L, "names": ["4T1"], "maybe": ["LLC"]}, ["4T1"], ["LLC"], "apart"), ({"kind": "possible", "maybe": ["LLC"]}, [], ["B16", "LLC"], "several"), ({"kind": "unknown"}, [], ["B16", "LLC"], "several"), ({"kind": L, "names": ["EMT6"]}, [], ["EMT6"], "same"), ({"kind": L, "names": ["CT26"]}, ["CT26"], [], "unconfirmed"),
    ({"kind": L, "names": ["MCA205"]}, ["MCA205"], [], "quiet"), ({"kind": L, "names": ["EL4"], "by": "mc38id"}, ["EL4"], [], "quiet"), ({"kind": L, "names": ["EL4"], "by": "mc38id"}, ["EL4"], ["B16"], "apart"), ({"kind": "disagree"}, ["CT26"], ["B16"], "quiet"), ({"kind": "disagree"}, ["CT26"], [], "quiet")])
def test_beside_the_check_for_mc38(tmp_path, answer, calls, names, want): assert ask(tmp_path, "beside", [{"answer": answer, "calls": calls, "names": names}]) == [want]


def test_a_pair_of_unequal_files_reads_the_same_in_both_orders(tmp_path):
    empty = "ACGT" * 8; one, two = write(tmp_path / "a_R1.fastq", [empty]), write(tmp_path / "a_R2.fastq", [empty] * 2, 2)
    got = [g["result"]["lines"] for g in ask(tmp_path, "files", [{"files": [one, two]}, {"files": [two, one]}])]; assert [(g["spots"], g["whole"]) for g in got] == [(1, False)] * 2
    more = write(tmp_path / "z.fastq", [empty] * 1_000_000)                                                                                       # the cap, after such a pair
    got = [g["result"]["lines"] for g in ask(tmp_path, "files", [{"files": [one, two, more]}, {"files": [two, one, more]}])]; assert [(g["spots"], g["whole"]) for g in got] == [(1_000_000, False)] * 2


def test_agreement_is_not_overstated(tmp_path):
    f = tmp_path / "x.mjs"; f.write_text((HERE / "lines.mjs").read_text().replace("import.meta.dirname", json.dumps(str(HERE))).replace("text: show(last.result)", "text: show(j.change ? { ...last.result, answer: { ...last.result.answer, ...j.change.answer }, call: { ...last.result.call, ...j.change.call }, lines: { ...last.result.lines, ...j.change.lines } } : last.result)"))
    ct = made(tmp_path / "c.fastq", CT26=1); e = dict(score=30, share=1, places=9, readable=9, mutant=9); jobs = tmp_path / "j.json"
    jobs.write_text(json.dumps([dict(files=[ct], single=True, change=dict(call=dict(calls=[dict(lab="CT26"), dict(lab="MC38-A")]))), dict(files=[ct], single=True, change=dict(answer=dict(names=["4T1"], maybe=["LLC"]), call=dict(calls=[dict(lab="4T1")]), lines=dict(names=["4T1", "LLC"], beside="same", evidence={"4T1": e, "LLC": e})))]))
    r = subprocess.run(["node", f, "page", jobs], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-900:]
    a, b = (g["text"] for g in json.loads(r.stdout)); assert "names an MC38 tumor too, so a mixture is not ruled out" in a and "None of its four tumors is named" not in a
    assert "also names 4T1" in b and "and possibly L" in b and "these lines and none" not in b


@pytest.mark.parametrize("change", ["delete d.lines", "d.lines = []", "d.marks[3][5] = [99]", "d.marks[3][2] = 'ACG'", "delete d.rule.settings.cap", "d.marks = []", "d.rule.settings.error = -1", "d.rule.settings.score = -5", "d.rule.settings.kept = 1"])
def test_a_damaged_panel_leaves_mc38_alone(tmp_path, change):
    f = tmp_path / "x.mjs"; f.write_text("""import fs from "node:fs"; const C = "%s/"; let last; globalThis.onmessage = null; globalThis.postMessage = d => { last = d; }; await import(C + "worker.js"); const d = JSON.parse(fs.readFileSync(C + "panel/mouse_lines.json", "utf8")); %s;
        await onmessage({ data: { panel: ["sites", "kmers", "strains", "lineorigin_marks"].map(f => fs.readFileSync(C + "panel/" + f + ".tsv", "utf8")), lines: JSON.stringify(d) } }); await onmessage({ data: { files: [new File([fs.readFileSync(C + "examples/example_bulk_R1.fastq.gz")], "a.fastq.gz")], kind: "bulk" } }); console.log(JSON.stringify([last.result?.answer.names, "lines" in (last.result ?? {})]));""" % (CHECKER.resolve(), change)); r = subprocess.run(["node", f], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-900:]
    assert json.loads(r.stdout) == [["A"], False]
