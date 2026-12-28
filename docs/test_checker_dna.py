"""DNA in the browser checker (checker/dna.js), run in Node on made-up numbers and on the example files. Skipped where Node is missing."""
import json, shutil, subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent / "checker"
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="needs Node")


def node(body):
    r = subprocess.run(["node", "--input-type=module", "-e", 'import fs from "node:fs"; import * as c from "%s"; import { Panel, Counter, countFile, pairFiles } from "%s";\n%s' % (HERE / "dna.js", HERE / "core.js", body)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]
    return json.loads(r.stdout)


def answer(called, marks, labs=(), state="called"):
    """marks: {line: (mutated, readable)}; A to D have 0 of 100 if not given"""
    lists = {x: {"share": 1, "called": x in called or x == "B/MCA205", "mutant": m, "readable": n} for x, (m, n) in ({x: (0, 100) for x in "ABCD"} | marks).items()}
    call = {"calls": [{"lab": x} for x in labs], "verdict": "+".join(labs) or "insufficient_coverage", "traces": []}
    r = node("console.log(JSON.stringify(c.dnaAnswer(%s)))" % json.dumps({"mine": {"called": called, "lists": lists, "state": state}, "call": call}))
    return "+".join(r["names"]), r["kind"], "+".join(r["traces"])


@pytest.mark.parametrize("called,marks,want", [
    (["A"], {"A": (3, 100)}, ("A", "tumor", "")), (["A"], {"A": (2, 100)}, ("", "unknown", "A")), (["A", "C"], {"A": (50, 100), "C": (4, 100)}, ("A", "tumor", "C")),
    (["A", "B"], {"A": (50, 100), "B": (5, 100)}, ("A+B", "mixture", "")), (["A", "LLC"], {"A": (2, 100), "LLC": (60, 100)}, ("", "possible", "A")),
    (["B"], {"B": (2, 100), "B/MCA205": (30, 100)}, ("B/MCA205", "pair", "B"))])
def test_the_share_of_mutated_marks_decides(called, marks, want):
    assert answer(called, marks) == want


def test_no_name_by_the_back_door():
    assert answer(["A"], {"A": (4, 4)})[:2] == ("", "not read")                                              # fewer than 5 marks of one tumor
    assert answer(["A"], {x: (6 if x == "A" else 0, 6) for x in "ABCD"})[:2] == ("", "not read")             # fewer than 25 marks in all
    assert answer([], {}, ["unconfirmed-E"], "none")[:2] == ("", "unknown")
    assert answer(["A", "C"], {"A": (50, 100), "C": (1, 100)}, ["MC38-A", "MC38-D"])[:2] == ("", "disagree")


def test_files_that_belong_together_are_read_one_after_the_other():
    names = ["b_2.fastq.gz", "a10_1.fastq.gz", "a10_2.fastq.gz", "b_1.fastq.gz", "a9.fastq.gz"]
    got = node("console.log(JSON.stringify(c.sets(%s, [1, 0, 0, 1, 2])))" % json.dumps(names))
    assert [[names[i] for i in s] for s in got] == [["a9.fastq.gz"], ["a10_1.fastq.gz", "a10_2.fastq.gz"], ["b_1.fastq.gz", "b_2.fastq.gz"]]


def test_the_dna_example_shows_what_the_tutorial_says():
    r = node("""const D = "%s/", X = D + "examples/", p = new Panel(...["sites", "kmers", "strains", "lineorigin_marks"].map(f => fs.readFileSync(D + "panel/" + f + ".tsv", "utf8"))), n = new Counter(p);
        for (const k of [1, 2]) await countFile(n, fs.createReadStream(X + `example_dna_R${k}.fastq.gz`), { group: 1, limit: c.SPOTS });
        const r = c.dnaReport(n); console.log(JSON.stringify([r.answer.names, r.answer.second, r.targets, "ABCD".split("").map(t => [r.mine.lists[t].mutant, r.mine.lists[t].readable])]))""" % HERE)
    assert r == [["A"], "silent", [], [[172, 502], [1, 167], [0, 304], [0, 860]]]
