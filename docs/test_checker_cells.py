"""Single cells in the browser checker (checker/cells.js), run in Node on made-up files. Skipped where Node is missing."""
import gzip, json, shutil, subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent / "checker"
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="needs Node")


def node(body):
    r = subprocess.run(["node", "--input-type=module", "-e", 'import fs from "node:fs"; import * as c from "%s"; import { Panel, countFile } from "%s";\n%s' % (HERE / "cells.js", HERE / "core.js", body)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]
    return json.loads(r.stdout)


def choose(*files):
    """files: (name, first header, length of its reads[, second header]) -> names read and {name: why} left out, or the error"""
    f = [{"name": n, "header": h, "length": l, "next": more[0] if more else "@other"} for n, h, l, *more in files]
    got = node("let r; try { r = c.geneFiles(%s) } catch (e) { r = { error: e.message } } console.log(JSON.stringify(r))" % json.dumps(f))
    return got["error"] if "error" in got else ([f[i]["name"] for i in got["read"]], {f[x["file"]]["name"]: x["why"] for x in got["skipped"]})


def ten(lane, lengths=(28, 90), index=True, spot="a"):
    """The files of one lane as the 10x programs write them."""
    kinds = {"R1": lengths[0], "R2": lengths[1], **({"I1": 10, "I2": 10} if index else {})}
    return [(f"s_S1_L00{lane}_{k}_001.fastq.gz", f"@M:{lane}:{spot} {k[1]}:N:0:ACGT", n) for k, n in kinds.items()]


@pytest.mark.parametrize("order", [1, -1])
def test_files_from_the_sequencer(order):
    read, out = choose(*(ten(1) + ten(2))[::order])
    assert read == ["s_S1_L001_R2_001.fastq.gz", "s_S1_L002_R2_001.fastq.gz"]
    assert out == {f"s_S1_L00{n}_{k}_001.fastq.gz": why for n in (1, 2) for k, why in (("I1", "index"), ("I2", "index"), ("R1", "short"))}


def test_of_two_long_reads_only_the_last_is_read():
    assert choose(*ten(1, (150, 150), False)) == (["s_S1_L001_R2_001.fastq.gz"], {"s_S1_L001_R1_001.fastq.gz": "other read"})


@pytest.mark.parametrize("lengths,want", [((10, 10, 28, 90), 4), ((28, 150, 8, 8), 2), ((92, 15), 1), ((8, 28, 91), 3), ((150, 150), 2), ((60, 8, 8, 14), 1), ((8, 151, 151), 3)])
def test_files_from_the_archive(lengths, want):
    read, out = choose(*[(f"SRR1_{i}.fastq", "@SRR1.1 1 length=%d" % n, n) for i, n in enumerate(lengths, 1)])
    assert read == [f"SRR1_{want}.fastq"] and len(out) == len(lengths) - 1


def test_reads_numbered_up_to_four_belong_together():
    assert choose(*[(f"SRR1_{i}.fastq", f"@SRR1.1.{i} 1 length={n}", n) for i, n in enumerate((10, 10, 28, 90), 1)])[0] == ["SRR1_4.fastq"]


def test_one_file_with_gene_reads_is_enough():
    assert choose(("SRR1.fastq", "@SRR1.1 1 length=90", 90)) == (["SRR1.fastq"], {})
    assert choose(ten(1)[1])[0] == ["s_S1_L001_R2_001.fastq.gz"]


def test_two_runs_with_a_number_at_the_end_are_two_files():
    assert choose(("mouse_1.fastq", "@SRR1.1", 90), ("mouse_2.fastq", "@SRR2.1", 90))[0] == ["mouse_1.fastq", "mouse_2.fastq"]


def test_what_is_not_clear_is_refused():
    assert "shorter than 45" in choose(ten(1)[0]) and "shorter than 45" in choose(ten(1)[2], ten(1)[3])
    assert "is read 1" in choose(ten(1, (150, 150))[0])
    assert "more than one read" in choose(("x.fastq", "@SRR1.1.1 1", 90, "@SRR1.1.2 1"))
    assert "not clear" in choose(("a.fastq", "@x", 90), ("b.fastq", "@x", 90))
    assert "do not start with the same read" in choose(ten(1, (150, 150), False)[0], ten(1, (150, 150), False, "b")[1])


def test_the_first_look_at_a_file(tmp_path):
    text = b"@a 1\r\nACGT\r\n+\r\nIIII\r\n@b 1\r\n" + b"A" * 60 + b"\r\n+\r\n" + b"I" * 60 + b"\r\n"
    for data in (text, gzip.compress(text), gzip.compress(text)[:-9]):
        (tmp_path / "f").write_bytes(data)
        got = node('console.log(JSON.stringify(c.peek(new Uint8Array(fs.readFileSync("%s")))))' % (tmp_path / "f"))
        assert (got["header"], got["next"], got["length"]) == ("@a 1", "@b 1", 60)


def test_bulk_files_do_not_look_like_cells():
    look = lambda *f: node("console.log(JSON.stringify(c.looksLikeCells(%s)))" % json.dumps([{"header": h, "length": n} for _, h, n in f]))
    assert look(*ten(1)) and not look(*ten(1, (150, 150))) and not look(*ten(1, (12, 100), False)) and not look(("a", "@x", 28), ("b", "@y", 90))


def answer(called, shares, state="called", labs=(), readable=100):
    lists = {x: {"share": v, "called": x in called or x == "B/MCA205", "readable": readable} for x, v in ({x: 0 for x in "ABCD"} | shares).items()}
    call = {"calls": [{"lab": x} for x in labs], "verdict": "+".join(labs) or "insufficient_coverage", "traces": []}
    r = node("console.log(JSON.stringify(c.cellAnswer(%s)))" % json.dumps({"mine": {"called": called, "lists": lists, "state": state}, "call": call}))
    return "+".join(r["names"]), r["kind"], "+".join(r["traces"])


@pytest.mark.parametrize("called,shares,want", [
    (["A"], {"A": .0117}, ("A", "tumor", "")), (["A"], {"A": .0099}, ("", "unknown", "A")), (["A", "C"], {"A": .0117, "C": .0041}, ("A", "tumor", "C")),
    (["A", "B"], {"A": .3, "B": .2}, ("A+B", "mixture", "")), (["A", "B"], {"A": .28, "B": .028}, ("A+B", "mixture", "")), (["A", "D", "LLC"], {"A": .0075, "D": .0042, "LLC": .37}, ("", "possible", "A+D")),
    (["B"], {"B": .005, "B/MCA205": .05}, ("B/MCA205", "pair", "B")), (["A", "B"], {"A": .03, "B": .005, "B/MCA205": .8}, ("B/MCA205", "pair", "A+B"))])
def test_a_faint_name_is_a_trace(called, shares, want):
    assert answer(called, shares) == want


def test_no_name_by_the_back_door():
    assert answer(["A"], {"A": .5}, readable=4)[:2] == ("", "not read")
    assert answer([], {}, "none", ["unconfirmed-E"])[:2] == ("", "unknown")
    assert answer(["A", "C"], {"A": .5, "C": .005}, labs=["MC38-A", "MC38-D"])[:2] == ("", "disagree")


def test_short_reads_are_counted_as_spots_but_not_looked_into(tmp_path):
    marks = [l.split("\t") for l in (HERE / "panel/lineorigin_marks.tsv").read_text().splitlines()[1:] if l.startswith("A\t")][:60]
    reads = [f"@r{i}\n{s}\n+\n{'I' * len(s)}\n" for i, m in enumerate(marks) for s in (m[3], m[3] + "N" * 20)]
    (tmp_path / "f").write_text("".join(reads))
    got = node("""const P = "%s/panel/", p = new Panel(...["sites", "kmers", "strains", "lineorigin_marks"].map(f => fs.readFileSync(P + f + ".tsv", "utf8"))), n = new c.CellCounter(p);
        await countFile(n, fs.createReadStream("%s")); const r = c.cellReport(n); console.log(JSON.stringify([n.reads, n.places, r.mine.lists.A.mutant, r.targets, r.cells]))""" % (HERE, tmp_path / "f"))
    assert got[0] == len(reads) and got[1] == 21 * len(marks) and 0 < got[2] <= len(marks) and got[3:] == [[], True]


def example(kind):
    """The answer to an example of the page, read as the page reads it."""
    return node("""const D = "%s/", X = D + "examples/", p = new Panel(...["sites", "kmers", "strains", "lineorigin_marks"].map(f => fs.readFileSync(D + "panel/" + f + ".tsv", "utf8"))), all = fs.readdirSync(X).filter(f => f.startsWith("example_%s"));
        const { Counter, report } = await import(D + "core.js"), heads = all.map(name => ({ name, ...c.peek(new Uint8Array(fs.readFileSync(X + name).subarray(0, 262144))) })), cells = %s, read = cells ? c.geneFiles(heads).read : [0, 1], n = new (cells ? c.CellCounter : Counter)(p);
        for (const i of read) await countFile(n, fs.createReadStream(X + all[i]), { group: 1 }); const r = cells ? c.cellReport(n) : report(n);
        console.log(JSON.stringify({ names: r.answer.names, second: r.answer.second, read: read.map(i => all[i]), marks: Object.fromEntries("ABCD".split("").map(t => [t, [r.mine.lists[t].mutant, r.mine.lists[t].readable]])), share: r.mine.lists[r.answer.names[0]].share, targets: Object.fromEntries(r.targets.map(t => [t.name, [t.answer, t.alt, t.all]])) }))""" % (HERE, kind, str(kind == "cells").lower()))


def test_the_bulk_example_shows_what_the_tutorial_says():
    r = example("bulk")
    assert (r["names"], r["second"]) == (["A"], "agrees") and r["share"] >= 0.8
    assert r["targets"]["Adpgk R304M"] == ["present", 4, 9] and r["targets"]["Rpl18 Q125R"] == ["absent", 0, 209]


def test_the_single_cell_example_shows_what_the_tutorial_says():
    r = example("cells")
    assert (r["names"], r["second"], r["read"]) == (["C"], "silent", ["example_cells_S1_L001_R2_001.fastq.gz"])
    assert r["marks"]["C"] == [33, 62] and all(r["marks"][t][0] <= 2 for t in "ABD")
