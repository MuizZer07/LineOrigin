"""0.2, second question: what is the smallest share of MC38 reads that each checker still names?

python3 mixtures.py count NAME         one source (A, B, C, D, spleen, B16): download, count its reads in bins, keep its first 1,000,000 reads, delete the rest
python3 mixtures.py call MC38 BACK     all shares and seeds of one MC38 source (A, B, C, D) in one background
python3 mixtures.py report             the smallest detected shares, also into mixtures.tsv
python3 mixtures.py proof RUN RUN      real reads of two controls: added counts against counts of really blended files

blend.c says which read positions come from MC38. mc38id and Wilder's rule only see counts, and counts of the bins add up to the counts of
the blend; test_mixtures.py checks this on invented reads, `proof` on real ones. MC38-Check gets a real blend as a file.
"""
import csv, json, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import run_sample as S
import score

HERE = Path(__file__).resolve().parent
SHARES, SEEDS = (0.5, 0.2, 0.1, 0.05, 0.02, 0.01), (1, 2, 3)
EDGES = sorted(SHARES)                                           # bins of u: [0, .01), [.01, .02) ... [.5, 1)
TUMORS, BACKGROUNDS = "ABCD", ("spleen", "B16")
FOLDER = S.HOME / "mixtures"


program = S.program


def sources():
    """The only runs that may be blended. MC38: the four controls. Backgrounds: the first spleen and B16 sample. "B" in "A" and so on is for rehearsal."""
    with open(HERE / "controls.tsv", encoding="utf-8") as f:
        out = {r["name"]: r["run"] for r in csv.DictReader(f, delimiter="\t") if r["set"] == "control"}
    with open(HERE / "samples.tsv", encoding="utf-8") as f:
        first = {(r["group"], r["rank"]): r["run"] for r in csv.DictReader(f, delimiter="\t")}
    return out | {b: first[b, "1"] for b in BACKGROUNDS}


def setup():
    return S.setup() | {"mixtures.py": S.digest(HERE / "mixtures.py")}


def source(name):
    """The counts of one source, only if they were made from the planned run by this version, and its first reads are unchanged."""
    out = S.saved(FOLDER / f"{name}.json", sources()[name], setup())
    if not out or S.digest(FOLDER / f"{name}.first.fastq") != out["first_reads"]:
        raise SystemExit(f"{name} is not counted, or its first reads were changed")
    return out


def bins(files, seed, lists, first=S.WILDER_CAP):
    """files: one list of FASTQ parts for each mate. lists: (file of mc38id's k-mers, file of Wilder's k-mers).
    Returns [mc38id's counts of each bin], [Wilder's counts of each bin, only positions < first], and the reads of each mate."""
    n = len(EDGES) + 1
    jobs = [subprocess.Popen([S.COSTA / "kcount", "-f", "lines", lists[i // n]], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE) for i in range(2 * n)]
    with ThreadPoolExecutor(2 * n) as pool:
        said = [pool.submit(lambda j=j: (j.stdout.read(), j.stderr.read())) for j in jobs]
        fds, reads = [j.stdin.fileno() for j in jobs], []
        try:
            for parts in files:                                  # each mate starts again at position 0
                cat = subprocess.Popen(["cat", *parts], stdout=subprocess.PIPE)
                r = subprocess.run([program(), "bins", str(seed), str(first), *map(str, EDGES), *map(str, fds)], stdin=cat.stdout, stderr=subprocess.PIPE, pass_fds=fds, text=True)
                cat.stdout.close()
                if cat.wait() or r.returncode:
                    raise RuntimeError("blend: " + r.stderr[-300:])
                reads.append(int(r.stderr.split()[1]))
        finally:                                                 # also after an error: a counter waits until its input is closed
            for j in jobs:
                j.stdin.close()
        out = [x.result() for x in said]
    if any(j.wait() for j in jobs):
        raise RuntimeError("kcount: " + out[0][1].decode()[-300:])
    table = [{k: int(c) for k, c in (line.split("\t") for line in o.decode().splitlines())} for o, _ in out]
    seen = sum(int(e.decode().split("kcount: ")[1].split()[0]) for _, e in out[:n])
    early = sum(int(e.decode().split("kcount: ")[1].split()[0]) for _, e in out[n:])
    if seen != sum(reads) or early != sum(min(r, first) for r in reads) or len(set(reads)) != 1:
        raise RuntimeError(f"counted {seen} and {early} of {reads} reads")
    return table[:n], table[n:], reads


def add(tables):
    out = {}
    for t in tables:
        for k, c in t.items():
            out[k] = out.get(k, 0) + c
    return out


def blend(mc38, back, share):
    """Counts of a blend. mc38, back: the counts of each bin. A bin below the share comes from MC38, the others from the background."""
    cut = 0 if share == 0 else len(EDGES) + 1 if share == 1 else EDGES.index(share) + 1
    return add([*mc38[:cut], *back[cut:]])


def lists(folder):
    w = folder / "wilder_kmers.txt"
    w.write_text("\n".join(S.wilder_kmers(S.wilder_lists())) + "\n")
    return S.COSTA / "panel/kmers.txt", w


def count(name):
    done = FOLDER / f"{name}.json"
    run = sources()[name]
    if S.saved(done, run, setup()):
        return
    clock, reads = time.time(), S.CAP
    if int(S.archive(run)["read_count"]) < reads:
        raise SystemExit(f"{run} has fewer than {reads} reads")
    try:
        sra = S.fetch(run)
        check = S.digest(sra)
        files, counts, _ = S.unpack(sra, run, reads, 2, whole=True)
        sra.unlink()
        if len(files) != 2 or counts != [reads, reads]:
            raise RuntimeError(f"{run}: {counts}, expected two mates of {reads}")
        both, seconds = lists(FOLDER), {"download and unpack": round(time.time() - clock)}
        out = {str(s): dict(zip(("costa", "wilder", "reads"), bins(files, s, both))) for s in SEEDS}
        r = S.sh(f"cat {' '.join(repr(str(p)) for p in files[0])} | head -n {4 * S.GONAL_CAP} > '{FOLDER}/{name}.first.fastq'")
        if r.returncode not in (0, 141) or int(S.sh(f"wc -l < '{FOLDER}/{name}.first.fastq'").stdout) != 4 * S.GONAL_CAP:
            raise RuntimeError("could not keep the first reads")
        done.write_text(json.dumps({"run": run, "reads": reads, "seconds": seconds | {"all": round(time.time() - clock)}, "seeds": out, "setup": setup(), "sha256": check,
                                    "first_reads": S.digest(FOLDER / f"{name}.first.fastq")}))
        print(name, run, seconds, round(time.time() - clock), "s", flush=True)
    finally:
        for p in S.TMP.glob(f"{run}.*"):
            S.shutil.rmtree(p) if p.is_dir() else p.unlink()


def proof(mc38, back, reads=4_000_000, first=1_000_000):
    """Blend two controls for real, count the blended files with kcount, and compare every k-mer with the added bins. Never on test samples."""
    if {mc38, back} - S.controls():
        raise SystemExit("only with controls")
    both, files = lists(FOLDER), {}
    try:
        for run in (mc38, back):
            sra = S.fetch(run)
            files[run], _, _ = S.unpack(sra, run, reads, 2, whole=True)
            sra.unlink()
        for seed, share in ((1, 0.01), (2, 0.2)):
            m, b = (bins(files[r], seed, both, first) for r in (mc38, back))
            for kind, kmers, limit in ((0, both[0], reads), (1, both[1], first)):
                real = {}
                for mate in (0, 1):
                    f, g = (" ".join(f"'{p}'" for p in files[r][mate]) for r in (mc38, back))
                    r = S.sh(f"set -o pipefail; '{program()}' mix {seed} {share} {limit} <(cat {f}) <(cat {g}) | '{S.COSTA}/kcount' -t 4 -f fastq '{kmers}'")
                    if r.returncode:
                        raise RuntimeError(r.stderr[-300:])
                    real = add([real, {k: int(c) for k, c in (x.split("\t") for x in r.stdout.splitlines())}])
                added = blend(m[kind], b[kind], share)
                print(f"seed {seed}, share {share}, {('mc38id', 'Wilder')[kind]}: {len(real)} k-mers, {sum(real.values())} hits,", "identical" if real == added else "DIFFERENT", flush=True)
                if real != added:
                    raise SystemExit("the added counts are not those of a real blend")
    finally:
        for run in (mc38, back):
            for p in S.TMP.glob(f"{run}.*"):
                S.shutil.rmtree(p) if p.is_dir() else p.unlink()


# ---------------------------------------------------------------- the three checkers on one blend
def three(mc38, back, share, seed, order, seeds):
    """mc38, back: names of sources. seeds: the counts of both. order: mc38id's k-mers in the order of its list."""
    tag = f"{mc38}.{back}.{share}.{seed}"
    m, b = (x[str(seed)] for x in seeds)
    counts, file = blend(m["costa"], b["costa"], share), S.TMP / f"mix.{tag}.tsv"
    file.write_text("".join(f"{k}\t{counts[k]}\n" for k in order if counts.get(k)))
    fastq = S.TMP / f"mix.{tag}.fastq"
    try:
        out = {"costa": S.costa_call(file), "wilder": S.wilder_score(S.wilder_lists(), blend(m["wilder"], b["wilder"], share))}
        r = S.sh(f"'{program()}' mix {seed} {share} {S.GONAL_CAP} '{FOLDER}/{mc38}.first.fastq' '{FOLDER}/{back}.first.fastq' > '{fastq}'")
        if r.returncode:
            raise RuntimeError(r.stderr[-300:])
        out["gonal"] = S.gonal_call(fastq, S.GONAL_CAP)
        return {"mc38": mc38, "background": back, "share": share, "seed": seed} | out
    finally:
        for p in (file, fastq):
            p.unlink(missing_ok=True)


def call(mc38, back):
    done = FOLDER / f"calls.{mc38}.{back}.json"
    if done.exists():
        series(mc38, back)                                       # stops if it was made from something else
        return
    digests = [S.digest(FOLDER / f"{x}.json") for x in (mc38, back)]                # before and after the files are read
    both = [source(mc38), source(back)]
    order = (S.COSTA / "panel/kmers.txt").read_text().split()
    todo = [(0.0, SEEDS[0]), *((p, s) for p in SHARES for s in SEEDS)]                 # share 0: the pure background
    with ThreadPoolExecutor(4) as pool:
        blends = list(pool.map(lambda x: three(mc38, back, *x, order, [b["seeds"] for b in both]), todo))
    if digests != [S.digest(FOLDER / f"{x}.json") for x in (mc38, back)] or [source(x)["run"] for x in (mc38, back)] != [b["run"] for b in both]:
        raise SystemExit("a source was changed during the calculation")
    done.write_text(json.dumps({"mc38": mc38, "background": back, "runs": [b["run"] for b in both], "sources": digests, "setup": setup(), "blends": blends}, indent=1) + "\n")


def series(mc38, back):
    """The blends of one tumor in one background, only if they are what their name says."""
    o = json.loads((FOLDER / f"calls.{mc38}.{back}.json").read_text())
    for x in (mc38, back):
        source(x)
    if tuple(o.get(k) for k in ("mc38", "background", "runs", "sources", "setup")) != (mc38, back, [sources()[mc38], sources()[back]], [S.digest(FOLDER / f"{x}.json") for x in (mc38, back)], setup()) or any((b["mc38"], b["background"]) != (mc38, back) for b in o["blends"]):
        raise SystemExit(f"calls.{mc38}.{back}.json was made from other sources or by another version")
    return o["blends"]


# ---------------------------------------------------------------- which tumor is named?
WILDER_NAMES = {"published MC38": "A", "KRAS G12C tumor": "B", "KRAS G13R tumor": "C", "APC Q186* tumor": "D"}


def named(o, other_lines):
    """checker -> the set of MC38 tumors that it names. "?" stands for "mixed" without a name."""
    verdict, group = o["costa"]["standard"]["verdict"], o["gonal"]["predicted_group"]
    score.costa(verdict, other_lines), score.gonal(group, o["gonal"]["confidence_flag"]), score.wilder(o["wilder"]["call"])     # stop at an unknown text
    return {"mc38id": {t for t in TUMORS if any(n.startswith(f"MC38-{t}") for n in verdict.removeprefix("mixture:").split("+"))},
            "Wilder's rule": {WILDER_NAMES[o["wilder"]["call"]]} if o["wilder"]["call"] in WILDER_NAMES else set(),
            "MC38-Check": {"?"} if group == "Mixed/Contaminated" else {"D" if group == "Fourth" else group} if group in score.GONAL_GROUPS else set()}


def smallest(right):
    """right: share -> [True or False for each seed]. The lowest share at which all draws, and those of all higher shares, are right."""
    best = None
    for share in sorted(right, reverse=True):
        if not all(right[share]):
            break
        best = share
    return best


def report(calls, tumor, other_lines):
    """calls: the blends of one tumor in one background. checker -> (smallest share or None, times it named another tumor), or why it is not scored."""
    want = [(0.0, SEEDS[0]), *((p, s) for p in SHARES for s in SEEDS)]
    if sorted((o["share"], o["seed"]) for o in calls) != sorted(want):
        raise ValueError("a blend is missing or was counted twice")
    pure = [named(o, other_lines) for o in calls if o["share"] == 0]
    out = {}
    for checker in pure[0]:
        if any(p[checker] for p in pure):
            out[checker] = "not scored: names MC38 in the pure background"
            continue
        got = {}
        for o in calls:
            if o["share"]:
                got.setdefault(o["share"], []).append(named(o, other_lines)[checker])
        out[checker] = (smallest({p: [g == {tumor} for g in v] for p, v in got.items()}), sum(bool(g - {tumor, "?"}) for v in got.values() for g in v))
    return out


if __name__ == "__main__":
    S.check_tools()
    S.TMP = S.HOME / "tmp_mixtures"
    for f in (FOLDER, S.TMP):
        f.mkdir(exist_ok=True)
    if sys.argv[1] == "count":
        count(*sys.argv[2:])
    elif sys.argv[1] == "call":
        call(*sys.argv[2:])
    elif sys.argv[1] == "proof":
        proof(*sys.argv[2:])
    elif sys.argv[1] == "report":
        other = S.other_lines()
        lines = ["background\ttumor\tchecker\tsmallest share named\tblends with a wrong name"]
        for back in BACKGROUNDS:
            for t in TUMORS:
                for checker, x in report(series(t, back), t, other).items():
                    lines.append("\t".join((back, t, checker, x if isinstance(x, str) else f"{x[0]:.0%}" if x[0] else "none", "" if isinstance(x, str) else str(x[1]))))
        (HERE / "mixtures.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(*lines, sep="\n")
