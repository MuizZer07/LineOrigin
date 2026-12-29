"""The way from chosen files to the answer (checker/worker.js), run in Node with made-up files and the example files: which files are read, how far, and what is refused. Skipped where Node is missing."""
import gzip, json, shutil, subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent / "checker"; X = HERE / "examples"
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="needs Node")


def ask(kind, *files, single=False):
    """The worker's last message for these files: a result, or the error as a text."""
    r = subprocess.run(["node", "--input-type=module", "-e", """import fs from "node:fs"; let last; globalThis.onmessage = null; globalThis.postMessage = d => { if (d.result || d.error) last = d; };
        await import("%s"); const P = "%s/panel/"; await globalThis.onmessage({ data: { panel: ["sites", "kmers", "strains", "lineorigin_marks"].map(f => fs.readFileSync(P + f + ".tsv", "utf8")) } });
        const files = %s.map(f => new File([fs.readFileSync(f)], f.split("/").at(-1))); await globalThis.onmessage({ data: { files, kind: "%s", single: %s } });
        const r = last.result; console.log(JSON.stringify(last.error ?? { names: r.answer.names, kind: r.answer.kind, files: r.files, skipped: r.skipped, A: r.mine.lists.A.mutant }))""" % (HERE / "worker.js", HERE, json.dumps([str(f) for f in files]), kind, json.dumps(single))], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]
    return json.loads(r.stdout)


def spots(name): x = gzip.decompress((X / name).read_bytes()).decode().split("\n"); return ["\n".join(x[i:i + 4]) + "\n" for i in range(0, len(x) - 1, 4)]
def made(name, seq): return f"@{name}\n{seq}\n+\n{'I' * len(seq)}\n"


@pytest.fixture(scope="module")
def dna(): return spots("example_dna_R1.fastq.gz"), spots("example_dna_R2.fastq.gz")


def test_dna_counts_pairs_and_not_reads(tmp_path, dna):
    """The same pairs, in two files or one after the other in one file, give the same answer, also where half a million pairs stand before the marks."""
    empty = [made(f"none.{i}", "ACGT" * 10) for i in range(500_000)]; a, b = tmp_path / "x_R1.fastq", tmp_path / "x_R2.fastq"; one = tmp_path / "x.fastq"
    a.write_text("".join(empty + dna[0])); b.write_text("".join(empty + dna[1])); one.write_text("".join(x + y for p, q in ((empty, empty), dna) for x, y in zip(p, q)))
    two, single = ask("dna", a, b), ask("dna", one)
    assert two["names"] == single["names"] == ["A"] and two["A"] == single["A"] == 172
    assert [f["reads"] for f in two["files"]] == [536545] * 2 and [f["reads"] for f in single["files"]] == [1073090] and single["files"][0]["twice"]


@pytest.mark.parametrize("change", ["other names", "one more", "other order"])
def test_dna_files_that_are_no_pair_are_refused(tmp_path, dna, change):
    a, b = (list(x[:300]) for x in dna)
    if change == "other names": b = [x.replace("@example.", "@else.") for x in b]
    if change == "one more": b.append(made("example.999999 2:N:0", "ACGT" * 10))
    if change == "other order": b[100], b[101] = b[101], b[100]
    (tmp_path / "x_R1.fastq").write_text("".join(a)); (tmp_path / "x_R2.fastq").write_text("".join(b))
    assert "do not hold the same read pairs" in ask("dna", tmp_path / "x_R1.fastq", tmp_path / "x_R2.fastq")


def test_dna_pairs_in_one_file_must_be_whole(tmp_path, dna):
    both = [r for p in zip(*dna) for r in p][:2000]
    for name, some in (("a.fastq", both[:1000] + both[1001:]), ("b.fastq", both[:-1])):
        (tmp_path / name).write_text("".join(some)); assert "no partner" in ask("dna", tmp_path / name)


def test_dna_unpaired_files_are_read_one_after_the_other(tmp_path, dna):
    (tmp_path / "x_1.fastq").write_text("".join(dna[0][:300])); (tmp_path / "x_2.fastq").write_text("".join(r.replace("@example", "@else") for r in dna[1][:200]))
    assert [f["reads"] for f in ask("dna", tmp_path / "x_1.fastq", tmp_path / "x_2.fastq", single=True)["files"]] == [300, 200]


def test_single_cells_never_take_the_wrong_read_in_silence(tmp_path):
    """Read 2 starts with short reads and holds long ones later: of these spots the test took read 2, and the page would take read 1."""
    long, a, b = "ACGTTGCA" * 12, tmp_path / "s_R1.fastq", tmp_path / "s_R2.fastq"; one = [made(f"r{i}", long) for i in range(900)]
    a.write_text("".join(one)); b.write_text("".join(made(f"r{i}", long if i >= 300 else long[:30]) for i in range(900)))
    assert "very different length" in ask("cells", a, b)
    b.write_text("".join(made(f"r{i}", long if i < 300 else long[:30]) for i in range(900))); assert "Many reads of this file are shorter" in ask("cells", a, b)
    b.write_text("".join(made(f"r{i}", long if i % 50 else long[:30]) for i in range(900))); assert ask("cells", a, b)["skipped"] == [{"name": "s_R1.fastq", "why": "other read"}]
    a.write_text("".join(made(f"r{i}", long[:28]) for i in range(900))); b.write_text("".join(made(f"r{i}", long if i % 2 else long[:30]) for i in range(900))); assert ask("cells", a, b)["skipped"] == [{"name": "s_R1.fastq", "why": "short"}]


def test_single_cells_refuse_empty_files_and_pairs_in_one_file(tmp_path):
    good, empty, mix = tmp_path / "a.fastq", tmp_path / "b.fastq", tmp_path / "c.fastq"; s = "ACGTTGCA" * 12
    good.write_text("".join(made(f"r{i}", s) for i in range(9))); empty.write_bytes(b""); mix.write_text("".join(made(n, s) for n in ("q1", "q2", "q3", "q3")))
    assert "no reads were found" in ask("cells", good, empty) and "more than one read of each spot" in ask("cells", mix)


@pytest.mark.parametrize("kind,names", [("bulk", ["A"]), ("cells", ["C"]), ("dna", ["A"])])
def test_the_examples_through_the_worker(kind, names):
    assert ask(kind, *sorted(X.glob(f"example_{kind}_*.gz")))["names"] == names


def test_spatial_data_are_read_like_single_cells():
    """One rule and one way to read for both, as tested; only the words of the page differ."""
    files = sorted(X.glob("example_cells_*.gz")); assert ask("spatial", *files) == ask("cells", *files)
    page = (HERE / "page.js").read_text(encoding="utf-8"); assert 'r.spatial ? spatialVerdict(r) : r.cells ? cellVerdict(r)' in page
