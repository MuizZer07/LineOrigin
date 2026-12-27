"""The browser checker (checker/core.js), run in Node on small made-up reads. Skipped where Node is missing."""
import gzip, json, shutil, subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent / "checker"
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="needs Node")
RUN = """
import fs from "node:fs"; import { Panel, Counter, countFile, report, pairName, targetReport, together, doubt, pairFiles, firstLine, TARGETS } from "%s";
const P = "%s/panel/", panel = new Panel(...["sites", "kmers", "strains", "lineorigin_marks"].map(f => fs.readFileSync(P + f + ".tsv", "utf8")));
const say = async f => { try { return await f(); } catch (e) { return { error: e.message }; } };
""" % (HERE / "core.js", HERE)


def node(body):
    r = subprocess.run(["node", "--input-type=module", "-e", RUN + body], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]
    return json.loads(r.stdout)


def kmer(site, allele):
    return next(k for k, s, a in (l.split("\t") for l in (HERE / "panel/kmers.tsv").read_text().splitlines()) if s == site and a == allele)


def fastq(reads):
    return "".join(f"@{n}\n{s}\n+\n{'F' * len(s)}\n" for n, s in reads).encode()


def count(tmp_path, *files, step=1 << 20, limit="Infinity", names=None, single=False):
    called = names or [""] * len(files)
    names = []
    for i, data in enumerate(files):
        (tmp_path / f"{i}").write_bytes(data)
        names.append(str(tmp_path / f"{i}"))
    return node("const c = new Counter(panel); console.log(JSON.stringify(await say(async () => { const files = [], all = %s, group = pairFiles(all.map(([f, name]) => ({ name, header: firstLine(fs.readFileSync(f).subarray(0, 262144)) })), %s); for (const [i, [f]] of all.entries()) files.push(await countFile(c, fs.createReadStream(f, { highWaterMark: %d }), { limit: %s, group: group[i] }));"
                " return { files, ...report(c, { partial: files.some(f => f.partial) }) }; })));" % (json.dumps(list(zip(names, called))), json.dumps(single), step, limit))


def target(result, name):
    return next(t for t in result["targets"] if t["name"] == name)


def test_every_target_is_in_the_panel_once():
    sites = [l.split("\t")[4] for l in (HERE / "panel/sites.tsv").read_text().splitlines()]
    assert all(sites.count(t["site"]) == 1 for t in node("console.log(JSON.stringify(TARGETS))"))


def test_a_pair_counts_once_and_a_contradicting_pair_not_at_all(tmp_path):
    ref, alt = kmer("f:Adpgk_R304M:neoag", "ref"), kmer("f:Adpgk_R304M:neoag", "alt")
    one = fastq([(f"r{i}/1", alt) for i in range(5)] + [(f"u{i}/1", ref) for i in range(4)] + [("both/1", ref)])
    two = fastq([(f"r{i}/2", alt) for i in range(5)] + [("both/2", alt)])
    t = target(count(tmp_path, one, two), "Adpgk R304M")
    assert (t["alt"], t["all"], t["answer"]) == (5, 9, "present")


def test_absent_is_never_said_without_a_named_tumor(tmp_path):
    t = target(count(tmp_path, fastq([(f"r{i}", kmer("f:Adpgk_R304M:neoag", "ref")) for i in range(500)])), "Adpgk R304M")
    assert (t["alt"], t["all"], t["answer"]) == (0, 500, "unknown")


@pytest.mark.parametrize("share,reads,mutant,answer", [(.5, 7, 0, "unknown"), (.5, 8, 0, "absent"), (.5, 8, 1, "absent"), (.25, 17, 0, "unknown"), (.25, 18, 0, "absent"),
                                                       (.1, 45, 0, "unknown"), (.1, 46, 1, "absent"), (.5, 21, 2, "unknown"), (.5, 20, 2, "present")])
def test_the_frozen_target_rule(share, reads, mutant, answer):
    got = node("const n = new Map([...panel.cls].filter(([, k]) => k === 'A_T').slice(0, 9).map(([s]) => [s, [%d, %d]]));"
               "console.log(JSON.stringify(targetReport(panel, n, 'A_T', () => [%d, %d])[0]))" % (100 - 100 * share, 100 * share, mutant, reads))
    assert got["answer"] == answer


def test_four_marks_are_too_few_to_say_absent():
    got = node("const n = new Map([...panel.cls].filter(([, k]) => k === 'A_T').slice(0, 4).map(([s]) => [s, [50, 50]]));"
               "console.log(JSON.stringify(targetReport(panel, n, 'A_T', () => [0, 99])[0]))")
    assert got["answer"] == "unknown"


def test_packing_and_chunk_borders_do_not_change_the_counts(tmp_path):
    a = fastq([(f"a{i}", "AC" + kmer("MARC:Kras_G13R", "alt") + "GT") for i in range(9)])
    b = fastq([(f"b{i}", kmer("MARC:Kras_G13R", "ref")) for i in range(11)])
    want = target(count(tmp_path, a + b), "Kras G13R")
    assert (want["alt"], want["all"]) == (9, 20)
    for data in (gzip.compress(a + b), gzip.compress(a) + gzip.compress(b), gzip.compress(a) + gzip.compress(b) + gzip.compress(b""), (a + b).replace(b"\n", b"\r\n"), (a + b)[:-1]):
        for step in (1, 7, 1 << 16):
            assert target(count(tmp_path, data, step=step), "Kras G13R") == want


def test_damaged_and_foreign_files_are_refused(tmp_path):
    a = fastq([(f"a{i}", "ACGT" * 20) for i in range(400)])
    z = gzip.compress(a)
    bad = bytearray(gzip.compress(a, 0) + z); bad[2000] ^= 1                 # one letter changed in the first part: only the checksum shows it
    for data in (bytes(bad), bad[: len(bad) - len(z)], b"", z[:-1], z[:-8], z[: len(z) // 2], (z + z)[:-9], a[:-60], b">x\nACGTACGT\n", b"hello there", gzip.compress(b"BAM\1" + bytes(50)), b"BZh91AY&SY00"):
        assert "error" in count(tmp_path, data), data[:20]


def test_a_partial_read_is_marked(tmp_path):
    r = count(tmp_path, gzip.compress(fastq([(f"a{i}", "ACGT" * 20) for i in range(400)])), limit=100)
    assert r["files"] == [{"reads": 100, "partial": True, "group": 0}] and r["reads"] == 100


def test_exactly_the_limit_is_not_partial_and_mixed_line_endings_pass(tmp_path):
    assert count(tmp_path, b"@r\nACGT\r\n+\nIIII\n", limit=1)["files"] == [{"reads": 1, "partial": False, "group": 0}]
    assert "error" in count(tmp_path, b"@r\nACGT\r\n+\nIIIII\n")


def test_pair_names():
    assert node("console.log(JSON.stringify(['@x:1 1:N:0', '@x:1 2:N:0', '@x:1/1', '@SRR1.7.2 7 length=9', '@SRR1.7 7'].map(pairName)))") == ["x:1", "x:1", "x:1", "SRR1.7", "SRR1.7"]


NAMES = {"A_T": "MC38-A", "Bp": "MC38-B", "C": "MC38-C", "Q": "MC38-D", "Mp": "MCA205", "BM": "B/MCA205-shared", "CT26": "CT26", "line_LL2": "LL2", "line_EL4": "EL4"}
FEW, NO = "insufficient_coverage", "none_detected"


@pytest.mark.parametrize("mine,theirs,verdict,kind,second", [
    ("A", ["A_T"], "x", "tumor", "agrees"), ("A", [], FEW, "tumor", "silent"), ("A", [], NO, "tumor", "nothing"), ("A", ["Q"], "x", "disagree", "differs"), ("A", ["A_T", "line_EL4"], "x", "tumor", "partly"),
    ("B", ["Bp"], "x", "tumor", "agrees"), ("B", ["Mp"], "x", "disagree", "differs"), ("B", ["BM"], "x", "tumor", "fits"), ("MCA205", ["Mp"], "x", "line", "agrees"), ("MCA205", ["Bp"], "x", "disagree", "differs"),
    ("B/MCA205", ["Mp"], "x", "pair", "fits"), ("B/MCA205", ["BM"], "x", "pair", "agrees"), ("B/MCA205", [], FEW, "pair", "silent"), ("A+B", ["A_T"], "x", "mixture", "partly"), ("A+B", ["A_T", "Bp"], "x", "mixture", "agrees"),
    ("LLC", ["line_LL2"], "x", "line", "agrees"), ("LLC", ["CT26"], "x", "disagree", "differs"), ("LLC", [], NO, "possible", "nothing"), ("LLC", [], FEW, "possible", "silent"), ("4T1+LLC", [], FEW, "line", "silent"), ("A+B", ["A_T", "Mp"], "x", "disagree", "differs"),
    ("B", ["Bp", "Mp"], "x", "tumor", "partly"), ("MCA205", ["BM"], "x", "line", "fits"), ("A+B", ["A_T", "BM"], "x", "mixture", "fits"), ("unknown", ["C"], "x", "unknown", "names"), ("EMT6", [], NO, "line", "unaware"),
    ("none", ["CT26"], "x", "disagree", "differs"), ("none", ["line_EL4"], "x", "line", "names"), ("unknown", ["line_EL4"], "x", "unknown", "names"), ("unknown", [], NO, "unknown", "nothing"), ("A+B", ["A_T", "C"], "x", "disagree", "differs"), ("A+EMT6", ["A_T"], "x", "mixture", "partly"), ("none", ["C"], "x", "disagree", "differs"), ("none", ["BM"], "x", "disagree", "differs"),
    ("none", [], NO, "none", "agrees"), ("none", [], FEW, "none", "silent"), ("unknown", [], FEW, "unknown", "agrees")])
def test_two_opinions(mine, theirs, verdict, kind, second):
    own = {"called": [] if mine in ("none", "unknown") else mine.split("+"), "state": mine if mine in ("none", "unknown") else "called"}
    r = node("console.log(JSON.stringify(together(%s, %s)))" % (json.dumps(own), json.dumps({"verdict": verdict, "calls": [{"k": k, "lab": NAMES[k]} for k in theirs]})))
    assert (r["kind"], r["second"]) == (kind, second)


def test_llc_by_our_marks_alone_is_only_possible():
    say = lambda called, theirs: node("console.log(JSON.stringify(together(%s, %s)))" % (json.dumps({"called": called, "state": "called"}), json.dumps({"verdict": "x" if theirs else FEW, "calls": [{"lab": t} for t in theirs]})))
    assert [(r["names"], r["maybe"]) for r in (say(["LLC"], []), say(["4T1", "LLC"], ["4T1"]), say(["LLC"], ["LL2"]))] == [([], ["LLC"]), (["4T1"], ["LLC"]), (["LLC"], [])]


@pytest.mark.parametrize("called,theirs,traces,partial,free", [
    (["A"], ["MC38-A"], [], False, True), (["A"], [], [], False, True), (["A"], ["MC38-A"], ["MC38-A:9/50"], False, True), (["A"], ["MC38-A"], [], True, False), (["A"], ["MC38-A"], ["MC38-C:9/50"], False, False),
    (["B"], ["B/MCA205-shared"], [], False, False), (["A", "LLC"], ["MC38-A"], [], False, False), (["A"], ["MC38-A", "EL4"], [], False, False), (["B/MCA205"], ["MC38-B"], [], False, False), (["CT26"], ["CT26"], [], False, False)])
def test_when_not_found_may_be_said(called, theirs, traces, partial, free):
    call = {"verdict": "x" if theirs else FEW, "calls": [{"lab": t} for t in theirs], "traces": traces}
    assert (node("const call = %s; console.log(JSON.stringify(doubt(together(%s, call), call, %s)))" % (json.dumps(call), json.dumps({"called": called, "state": "called"}), json.dumps(partial))) is None) == free


def pure_a(tmp_path, target_reads, **how):
    """Many reads of all tumor A marks (ours and mc38id's), and the given reads at one target."""
    theirs = [l.split("\t") for l in (HERE / "panel/kmers.tsv").read_text().splitlines()]; sites = {l.split("\t")[4] for l in (HERE / "panel/sites.tsv").read_text().splitlines() if l.split("\t")[4].startswith("T:")}
    reads = [(f"m{i}-{j}", m[2 + j % 2]) for i, m in enumerate(marks("A")[::3]) for j in range(4)] + [(f"k{i}-{j}", k) for i, (k, s, a) in enumerate(theirs) if s in sites for j in range(6)]
    return target(count(tmp_path, fastq(reads + target_reads), **how), "Adpgk R304M")


def test_not_found_needs_no_mutant_read_and_whole_files(tmp_path):
    ref, alt = kmer("f:Adpgk_R304M:neoag", "ref"), kmer("f:Adpgk_R304M:neoag", "alt"); usual = [(f"u{i}", ref) for i in range(60)]
    assert pure_a(tmp_path, usual)["answer"] == "absent"
    one = pure_a(tmp_path, usual + [("x", alt)]); assert (one["answer"], one["alt"]) == ("unknown", 1)
    cut = pure_a(tmp_path, usual + [("last", "ACGT" * 9)] * 5, limit="fs.readFileSync('%s', 'latin1').split('\\n').length / 4 - 3" % (tmp_path / "0")); assert cut["answer"] == "unknown" and "part" in cut["reason"]


def test_the_same_name_in_other_files_is_another_read(tmp_path):
    ref, alt = kmer("f:Adpgk_R304M:neoag", "ref"), kmer("f:Adpgk_R304M:neoag", "alt"); one = fastq([("repeat", alt)]); get = lambda *f, **k: (lambda t: (t["alt"], t["all"]))(target(count(tmp_path, *f, **k), "Adpgk R304M"))
    assert get(one, one, names=["mouse7.fastq", "mouse9.fastq"]) == (2, 2)
    assert get(one, one, names=["s_L001_R1_001.fastq.gz", "s_L001_R2_001.fastq.gz"]) == (1, 1)
    assert get(one, one, one, one, names=["s_L001_R1_001.fastq.gz", "s_L002_R1_001.fastq.gz", "s_L001_R2_001.fastq.gz", "s_L002_R2_001.fastq.gz"]) == (2, 2)
    assert get(fastq([("x 1:N:0", alt)]), fastq([("x 2:N:0", alt)]), names=["forward.fastq", "reverse.fastq"]) == (1, 1)
    assert get(one, fastq([("repeat", ref)]), names=["a.fastq", "b.fastq"]) == (1, 2)
    assert get(one, one, names=["x_1.fastq", "x_2.fastq"], single=True) == (2, 2)
    inter = fastq([("i/1", alt), ("i/2", alt)]); assert get(inter) == (1, 1) and get(inter, inter, names=["x_1.fastq", "x_2.fastq"]) == (2, 2)      # the two mates in one file
    assert get(gzip.compress(one), gzip.compress(one), names=["x_1.fastq.gz", "x_2.fastq.gz"]) == (1, 1)


def test_the_order_of_the_files_does_not_matter(tmp_path):
    import itertools
    ref, alt = kmer("f:Adpgk_R304M:neoag", "ref"), kmer("f:Adpgk_R304M:neoag", "alt"); f = {"L1_R1.fq": ("repeat/1", alt), "L1_R2.fq": ("repeat/2", alt), "L2_R1.fq": ("repeat/1", ref), "L2_R2.fq": ("repeat/2", ref)}
    for order in itertools.permutations(f):
        t = target(count(tmp_path, *[fastq([f[n]]) for n in order], names=list(order)), "Adpgk R304M"); assert (t["alt"], t["all"]) == (1, 2), order


@pytest.mark.parametrize("both,answer", [(0, "present"), (8, "present"), (9, "unknown"), (100, "unknown")])
def test_present_is_not_said_against_many_contradictions(tmp_path, both, answer):
    ref, alt = kmer("f:Adpgk_R304M:neoag", "ref"), kmer("f:Adpgk_R304M:neoag", "alt"); same = [(f"a{i}", alt) for i in range(8)] + [(f"u{i}", ref) for i in range(60)]
    one, two = ([(f"{n}/{k}", s) for n, s in same] + [(f"b{i}/{k}", x) for i in range(both)] for k, x in ((1, ref), (2, alt)))
    t = target(count(tmp_path, fastq(one), fastq(two)), "Adpgk R304M"); assert (t["alt"], t["all"], t["both"], t["answer"]) == (8, 68, both, answer)


def test_a_contradicted_mutant_read_still_stops_not_found(tmp_path):
    ref, alt = kmer("f:Adpgk_R304M:neoag", "ref"), kmer("f:Adpgk_R304M:neoag", "alt"); t = pure_a(tmp_path, [(f"u{i}", ref) for i in range(60)] + [("x/1", alt), ("x/2", ref)])
    assert (t["alt"], t["all"], t["answer"]) == (0, 60, "unknown")


def test_one_read_over_the_limit_is_seen_with_and_without_a_last_line_break(tmp_path):
    three = fastq([(f"a{i}", "ACGT" * 20) for i in range(3)])
    for data in (three, three[:-1], gzip.compress(three[:-1])):
        assert [count(tmp_path, data, limit=n)["files"][0]["partial"] for n in (2, 3)] == [True, False]


def test_a_panel_with_windows_line_ends_is_the_same():
    assert node("const q = new Panel(...['sites', 'kmers', 'strains', 'lineorigin_marks'].map(f => fs.readFileSync(P + f + '.tsv', 'utf8').replaceAll('\\n', '\\r\\n'))); console.log(JSON.stringify([q.kmers.length === panel.kmers.length, JSON.stringify(q.at) === JSON.stringify(panel.at), JSON.stringify(q.marks) === JSON.stringify(panel.marks)]))") == [True, True, True]


def marks(line):
    return [l.split("\t") for l in (HERE / "panel/lineorigin_marks.tsv").read_text().splitlines()[1:] if l.split("\t")[0] == line]


@pytest.mark.parametrize("lists,want", [(["A"], ["A"]), (["B", "B/MCA205"], ["B"]), (["MCA205", "B/MCA205"], ["MCA205"]), (["B/MCA205"], ["B/MCA205"]), (["EMT6"], ["EMT6"]), (["A", "D"], ["A", "D"])])
def test_reads_with_the_marks_of_a_line_name_it(tmp_path, lists, want):
    reads = [(f"{l}{i}-{j}", m[3 if l in lists else 2]) for l in ("A", "B", "C", "D", "MCA205", "B/MCA205", "EMT6") for i, m in enumerate(marks(l)[::4]) for j in range(3)]
    r = count(tmp_path, fastq(reads)); assert r["mine"]["called"] == want


def test_hepa16_is_not_offered():
    assert not marks("Hepa1-6")


def test_the_share_uses_all_reads(tmp_path):
    a = [(f"a{i}", m[3]) for i, m in enumerate(marks("A")[:100])]; n = 100 / 8.91e-6                              # 100 mutant reads, one window each; 8.91 per million is pure
    assert abs(count(tmp_path, fastq(a + [("long", "ACGT" * 250000)] * 20))["mine"]["lists"]["A"]["share"] - n / (100 + 20 * 999970)) < 1e-3
