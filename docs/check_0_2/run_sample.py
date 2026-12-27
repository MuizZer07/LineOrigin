# Public copy: names of internal files and folders are replaced, nothing else. SHA-256 of the frozen original: f36990ddb8df33203bdb0330935060945126854f62a80eaf3520cdc386645f9f
"""0.2: download the first reads of one public run and give them to three checkers. Counts and calls are kept, reads are deleted.

Usage: python3 run_sample.py RUN [RUN ...]                      writes ~/.lineorigin-0.2/counts/RUN.json
       python3 run_sample.py --all-reads RUN [RUN ...]          only MC38-Check on all reads, only controls: RUN.all_reads.json
Tools: ~/.lineorigin-0.2/tools, clones at the commits in PINS.
"""
import csv, functools, gzip, hashlib, importlib.util, json, re, shutil, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HOME = Path.home() / ".lineorigin-0.2"
TOOLS, TMP, OUT = HOME / "tools", HOME / "tmp", HOME / "counts"
PINS = {"mc38id": "f2fb1c7de45d84ea83b119f8d1c4c72268c9bc07", "MC38-Check": "388cbc089616226075c409236d68e96033d78c2f",
        "mc38-at-least-four-unrelated-tumors": "1d55db64e3a87ba2815c89347e4dc136f21dd785"}
COSTA, GONAL, WILDER = (TOOLS / n for n in PINS)
PARTS, DUMP = 4, TOOLS / "sra/sratoolkit.3.4.1-mac-arm64/bin/fastq-dump"
CAP, WILDER_CAP, GONAL_CAP = 15_000_000, 6_000_000, 1_000_000       # reads per file; Wilder's and Gonal's are their own settings
KRAS = {"g12c": ("Kras", 34, "T"), "g13r": ("Kras", 37, "C"), "g263v": ("Trp53", 788, "T"), "q186": ("Apc", 556, "T"),
        "r245l": ("Trp53", 734, "T"), "nras_a11a": ("Nras", 33, "T")}                 # the last two: extra marks of the G12C tumor
FREE_GB, WORK_GB, TRIES = 25, 20, 3                                # free disk space that must stay, space for one sample, attempts for one sample
COMP = str.maketrans("ACGT", "TGCA")


def rc(k):
    return k.translate(COMP)[::-1]


def sh(command, **kw):
    return subprocess.run(["bash", "-c", command], capture_output=True, text=True, **kw)


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def program():
    """blend.c, compiled."""
    out, code = HOME / "blend", Path(__file__).resolve().parent / "blend.c"
    if not out.exists() or out.stat().st_mtime < code.stat().st_mtime:
        r = sh(f"cc -O2 -Wall -Werror -o '{out}' '{code}'")
        if r.returncode:
            raise RuntimeError(r.stderr[-500:])
    return out


@functools.cache
def setup():
    """What made a result. Results of another setup are never mixed in."""
    here = Path(__file__).resolve().parent
    return PINS | {p.name: digest(p) for p in (here / "run_sample.py", here / "blend.c", program(), here / "mc38_check_posix.py", COSTA / "kcount", DUMP)}


def head(files, reads):
    """Shell text that prints the first `reads` records of each file. A file is a list of parts, in order."""
    return "{ " + " ".join("cat " + " ".join(f"'{p}'" for p in parts) + f" | head -n {4 * reads};" for parts in files) + " }"


# ---------------------------------------------------------------- download
def mates(meta):
    return {"SINGLE": 1, "PAIRED": 2}[meta["library_layout"]]


def archive(run):
    url = f"https://www.ebi.ac.uk/ena/portal/api/filereport?accession={run}&result=read_run&fields=study_accession,library_layout,read_count&format=tsv"
    for _ in range(5):
        try:
            return next(csv.DictReader(urllib.request.urlopen(url, timeout=60).read().decode().splitlines(), delimiter="\t"))
        except Exception as e:
            error = e
            time.sleep(3)
    raise RuntimeError(f"ENA record of {run}: {error}")


def room(gigabytes):
    if shutil.disk_usage(HOME).free < gigabytes * 1e9:
        raise SystemExit(f"less than {gigabytes} GB of free disk space")            # stops the batch; not an attempt of the sample


def locked(run):
    """Test samples and look-alikes may not be touched before Muiz's GO, whichever script asks. GO.txt is written after the freeze, with Muiz's words."""
    here = Path(__file__).resolve().parent
    with open(here / "splits/samples.csv", encoding="utf-8") as f:
        planned = {r["run"] for r in csv.DictReader(f) if r["split"] != "controls"}
    go = here / "GO.txt"
    return run in planned and not (go.is_file() and "Muiz" in go.read_text(encoding="utf-8"))


def fetch(run):
    """The run's own archive file, from the public mirror of the Sequence Read Archive at Amazon. No account needed."""
    if not re.fullmatch(r"[SED]RR\d+", run):
        raise SystemExit(f"{run} is not a run number")
    if locked(run):
        raise SystemExit(f"{run} is a test sample, and there is no GO yet")
    room(FREE_GB + WORK_GB)
    url, path = f"https://sra-pub-run-odp.s3.amazonaws.com/sra/{run}/{run}", TMP / f"{run}.sra"
    want = int(sh(f"curl -sSI --fail --max-time 60 '{url}' | grep -i '^content-length' | tr -dc 0-9").stdout or 0)
    r = sh(f"curl -sS --fail --retry 8 --retry-all-errors --retry-delay 5 --speed-limit 1000 --speed-time 60 -C - -o '{path}' '{url}'")
    if r.returncode or not want or not path.exists() or path.stat().st_size != want:
        raise RuntimeError(f"{url}: incomplete, {r.stderr[-200:]}")
    return path


def unpack(sra, run, reads, mates, whole=False):
    """First `reads` spots as FASTQ, in PARTS pieces at the same time. Returns [[parts of read 1], [parts of read 2]] and the reads in each file.
    mates: 1 or 2, from the archive record. Every record is checked: whole, of this run, in order. The spots found must be those that fastq-dump
    says it wrote. A spot may lack one mate, as some archive files do; whole=True refuses this, and any missing spot."""
    step = -(-reads // PARTS)
    spans = [(i * step + 1, min(reads, (i + 1) * step)) for i in range(PARTS) if i * step < reads]

    def piece(span):
        folder, asked = TMP / f"{run}.{span[0]}", span[1] - span[0] + 1
        r = sh(f"'{DUMP}' --split-files --skip-technical -N {span[0]} -X {span[1]} -O '{folder}' '{sra}'")
        said = r.stdout + r.stderr
        written = re.search(r"Written (\d+) spots", said)
        if r.returncode or f"Read {asked} spots" not in said or not written:
            raise RuntimeError(f"fastq-dump {span}: {said[-300:]}")
        parts = sorted(folder.glob("*.fastq"))
        ends = [e for e in "12"[:mates] if folder / f"{run}_{e}.fastq" in parts]
        if not parts or len(ends) != len(parts):                             # exactly RUN_1.fastq and RUN_2.fastq, nothing else
            raise RuntimeError(f"{run}: files {[p.name for p in parts]}, expected {mates} for each spot")
        c = sh(f"'{program()}' check {run} {span[0]} {span[1]} " + " ".join(f"'{p}'" for p in parts))
        if c.returncode:
            raise RuntimeError(f"{run}, spots {span}: {c.stderr[-300:]}")
        one, two, spots = map(int, c.stdout.split())
        if spots != int(written[1]) or whole and not (one == spots == asked and (mates == 1 or two == one)):
            raise RuntimeError(f"{run}, spots {span}: {one} and {two} reads from {spots} spots, {written[1]} written")
        return dict(zip(ends, zip(parts, (one, two)))), spots

    program()                                                              # compiled once, before the parts need it
    with ThreadPoolExecutor(PARTS) as pool:
        done = list(pool.map(piece, spans))
    files = [[d[e][0] for d, _ in done if e in d] for e in "12"[:mates]]
    counts = [sum(d[e][1] for d, _ in done if e in d) for e in "12"[:mates]]
    if not all(counts):
        raise RuntimeError(f"{run}: {counts} reads, but the archive record says {mates} for each spot")
    room(FREE_GB)
    return files, counts, sum(spots for _, spots in done)


# ---------------------------------------------------------------- checkers
def kcount(files, counts, reads, kmers, table):
    """Counts the listed k-mers in the first `reads` reads of each file. counts: reads in each file. Stops unless the counter saw exactly these reads."""
    want = sum(min(reads, c) for c in counts)
    r = sh(f"{head(files, reads)} | '{COSTA}/kcount' -t 4 -f fastq '{kmers}' > '{table}'")          # the exit code is the counter's own
    seen = int(r.stderr.split("kcount: ")[1].split()[0]) if "kcount: " in r.stderr and "sequences" in r.stderr else 0
    if r.returncode or seen != want:
        raise RuntimeError(f"kcount read {seen} of {want} reads: {r.stderr[-300:]}")
    return seen


def keep(table, name):
    """The count table stays with the results."""
    OUT.mkdir(exist_ok=True)
    with open(table, "rb") as f, gzip.open(OUT / name, "wb") as g:
        shutil.copyfileobj(f, g)
    table.unlink()


def costa(files, counts, name):
    table = TMP / f"{name}.costa.tsv"
    out = {"reads": kcount(files, counts, CAP, COSTA / "panel/kmers.txt", table)} | costa_call(table)
    keep(table, f"{name}.mc38id.tsv.gz")
    return out


def costa_call(counts):
    """counts: a table as kcount writes it."""
    out = {}
    for mode, flag in (("standard", ""), ("low_depth", "--low-depth")):
        r = sh(f"python3 '{COSTA}/mc38id.py' --panel '{COSTA}/panel' {flag} '{counts}'")
        rows = [line.split("\t") for line in r.stdout.strip("\n").splitlines()]
        if r.returncode or len(rows) != 2 or len(rows[1]) - len(rows[0]) not in (0, 1):      # low-depth: one more column than names
            raise RuntimeError(f"mc38id: exit {r.returncode}, {r.stdout[-200:]} {r.stderr[-300:]}")
        head_row, row = rows
        out[mode] = dict(zip(head_row + ["low_depth_tests"], row))
    return out


def gonal_call(fastq, reads):
    """MC38-Check's own program on one FASTQ file."""
    r = sh(f"'{TOOLS}/gonal_env/bin/python' -B '{Path(__file__).resolve().parent}/mc38_check_posix.py' '{GONAL}' '{fastq}' --max-reads {reads} --json")   # needs httpx; see that file
    if r.returncode:
        raise RuntimeError(f"MC38-Check: {r.stderr[-300:]}")
    c = json.loads(r.stdout)["classification"]
    if c["reads_scanned"] != reads:
        raise RuntimeError(f"MC38-Check read {c['reads_scanned']} of {reads} reads")
    return {k: c[k] for k in ("predicted_group", "confidence_flag", "reads_scanned")} | {
        "markers": {g: [v["detected_markers"], v["total_markers"], v["raw_kmer_hits"]] for g, v in c["tumor_groups"].items()}}


def gonal(files, counts, name):
    first = TMP / f"{name}.first.fastq"
    if sh(f"{head(files[:1], GONAL_CAP)} > '{first}'").returncode:
        raise RuntimeError("could not write the first reads")
    return {"standard": gonal_call(first, min(counts[0], GONAL_CAP))}                  # read 1 only, as the tool does for an archive run


def wilder_lists():
    """Wilder's k-mers as two maps: the published MC38 sites, and the named changes in four genes."""
    spec = importlib.util.spec_from_file_location("score_runs", WILDER / "code/score_runs.py")
    score = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(score)
    panel = score.load_panel(WILDER / "frozen/panels/mc38_kmers.tsv", set())
    ref, mut = {}, {}
    where = {(g, p): None for g, p, _ in KRAS.values()}
    for r in csv.DictReader(gzip.open(WILDER / "frozen/panels/driver_kmers.tsv.gz", "rt"), delimiter="\t"):
        key = (r["gene"], int(r["cds_pos"]))
        if key in where:
            if r["allele"] == "ref":
                ref[r["kmer"]] = key
            elif key + (r["alt"],) in KRAS.values():
                mut[r["kmer"]] = key + (r["alt"],)
    return score, panel, ref, mut


def both_strands(kmers, rc):
    """kcount finds a k-mer only as it is listed; Wilder's make_patterns.py lists each one and its reverse complement."""
    kmers = set(kmers)                                                     # a generator can be read only once
    return kmers | {rc(k) for k in kmers}


def reads_of(table, key, counts, rc):
    return sum(counts.get(x, 0) for x in both_strands((k for k, v in table.items() if v == key), rc))


def carried(mut, ref):
    return mut + ref >= 8 and mut >= 2 and mut * 10 >= mut + ref


def wilder_call(mutant, sites, change):
    """The rule of tumor_calls_all.py, in its order. change: name -> (mutant reads, reference reads)."""
    if sites < 5:
        return "not readable"
    if mutant * 10 >= sites:
        return "published MC38"
    for name, call in (("g12c", "KRAS G12C tumor"), ("g13r", "KRAS G13R tumor"), ("g263v", "APC Q186* tumor"), ("q186", "APC Q186* tumor")):
        if carried(*change[name]):
            return call
    return "lacks, Kras normal" if sum(change["g12c"]) >= 8 and sum(change["g13r"]) >= 8 else "lacks, Kras not covered"


def wilder_kmers(lists):
    score, panel, ref, mut = lists
    return sorted(both_strands({k for v in panel.values() for a in v.values() for k in a} | set(ref) | set(mut), score.rc))


def wilder_score(lists, counts):
    """counts: k-mer -> reads."""
    score, panel, ref, mut = lists
    sites, mutant = score.genotype(panel, counts)
    change = {n: (reads_of(mut, c, counts, score.rc), reads_of(ref, c[:2], counts, score.rc)) for n, c in KRAS.items()}
    call = wilder_call(mutant, sites, change)
    marks = [change["r245l"], change["nras_a11a"]]
    extra = True if any(m >= 2 and m + n >= 8 for m, n in marks) else False if all(m + n >= 8 for m, n in marks) else None      # as in g12c_marks.py
    return {"call": call, "mutant_sites": mutant, "sites": sites, "changes": change,
            "extra_marks": extra}                                          # True: one is seen. False: both are readable and absent. None: cannot be told


def wilder(files, counts, name):
    lists, lst, table = wilder_lists(), TMP / f"{name}.wilder.txt", TMP / f"{name}.wilder.tsv"
    lst.write_text("\n".join(wilder_kmers(lists)) + "\n")
    kcount(files, counts, WILDER_CAP, lst, table)
    lst.unlink()
    found = {k: int(n) for k, n in (line.split("\t") for line in table.read_text().splitlines())}      # may be empty: then the rule says "not readable"
    keep(table, f"{name}.wilder.tsv.gz")
    return wilder_score(lists, found)


# ---------------------------------------------------------------- one sample
def controls():
    return {r["run"] for r in csv.DictReader(open(Path(__file__).resolve().parent / "controls.tsv", encoding="utf-8"), delimiter="\t") if r["set"] == "control"}


def attempt(checker, *args):
    """A checker that does not run is written down as failed; the others still run."""
    try:
        return checker(*args)
    except Exception as e:
        return {"failed": f"{type(e).__name__}: {e}"[:600]}


def failed(result):
    return {k: v["failed"] for k, v in result.items() if isinstance(v, dict) and "failed" in v}


def saved(path, run, made_by):
    """An earlier result of this run, or None. One of another run or setup stops the program."""
    if not path.exists():
        return None
    old = json.loads(path.read_text())
    if old["run"] != run or old.get("setup") != made_by:
        raise SystemExit(f"{path} was made for another run or by another version; move it away first")
    return old


def sample(run, old=None, all_reads=False):
    """old: the result of an earlier attempt. A checker that has answered is never run again; only failed ones are.
    all_reads: only MC38-Check on all reads, into a file of its own, so that no other answer can change."""
    clock, times = time.time(), {}

    def lap(name):
        nonlocal clock
        times[name], clock = round(time.time() - clock, 1), time.time()

    meta = archive(run)
    reads = min(CAP, int(meta["read_count"]))
    try:
        sra = fetch(run)
        size, check = sra.stat().st_size, digest(sra)
        lap("download")
        files, counts, spots = unpack(sra, run, reads, mates(meta))
        sra.unlink()
        lap("unpack")
        out = old or {"run": run, "study": meta["study_accession"], "spots": reads, "spots_with_reads": spots, "reads": counts, "gigabytes": round(size / 1e9, 2), "sha256": check, "setup": setup()}
        if (out["sha256"], out["reads"]) != (check, counts):
            raise RuntimeError("the archive file is not the one of the first attempt")
        if all_reads:
            everything = TMP / f"{run}.all.fastq"
            if sh(f"{head(files, CAP)} > '{everything}'").returncode:
                raise RuntimeError("could not join the reads")
            out["all_reads"] = gonal_call(everything, sum(counts))
        else:
            for name, checker in (("costa", costa), ("wilder", wilder), ("gonal", gonal)):
                if "failed" in out.get(name, {"failed": ""}):
                    out[name] = attempt(checker, files, counts, run)
                    lap(name)
        return out | {"seconds": times}
    finally:
        for p in TMP.glob(f"{run}.*"):
            shutil.rmtree(p) if p.is_dir() else p.unlink()


def version(made_by):
    return hashlib.sha256(json.dumps(made_by, sort_keys=True).encode()).hexdigest()[:12]


def attempts(script, made_by):
    """run -> how many attempts of this version of the script have ended, as written in attempts.tsv."""
    n, log = {}, OUT / "attempts.tsv"
    for line in log.read_text().splitlines() if log.exists() else []:
        by_v_run = line.split("\t", 4)[1:4]                                      # rows of older versions have another form
        if by_v_run[:2] == [script, version(made_by)]:
            n[by_v_run[2]] = n.get(by_v_run[2], 0) + 1
    return n


def result_file(script, run):
    return OUT / f"{run}{'' if script == 'run_sample' else '.' + script}.json"


def batch(script, runs, work, show, made_by):
    """work(run, earlier result or None) -> result. Every ended attempt is written down before the next one starts, whatever came out of it. At most
    TRIES attempts for a sample. A stop from outside (disk full, power, Ctrl-C) is not an attempt; a complete result is never made again."""
    OUT.mkdir(parents=True, exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    for run in runs:
        path = result_file(script, run)
        old = saved(path, run, made_by)
        if old and not failed(old):
            print(run, "complete:", show(old), flush=True)
            continue
        if attempts(script, made_by).get(run, 0) >= TRIES:
            print(run, "has used its", TRIES, "attempts", flush=True)
            continue
        try:
            out = work(run, old)
            text = f"FAILED in part: {failed(out)}" if failed(out) else "complete"
        except Exception as e:
            out, text = None, f"FAILED: {type(e).__name__}: {e}"
        if text != "complete":
            if "No space left" in text or "disk full" in text.lower():
                raise SystemExit(f"{run}: the disk ran full. This is not an attempt. {text[:300]}")
            room(FREE_GB)                                                        # nearly full: the same
        if out:
            path.write_text(json.dumps(out, indent=1) + "\n")
        with open(OUT / "attempts.tsv", "a", encoding="utf-8") as f:
            f.write("\t".join((time.strftime("%F %T"), script, version(made_by), run, " ".join(text.split()))) + "\n")
        print(run, show(out) if text == "complete" else text, flush=True)


def other_lines():
    """The names that mc38id can give to lines and tumors other than MC38, from its own program and panel."""
    spec = importlib.util.spec_from_file_location("mc38id", COSTA / "mc38id.py")
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    names = {label for _, label, _ in tool.LINEAGES} | {tool.line_label(c) for c in tool.Panel(str(COSTA / "panel")).lines}
    return {n for n in names if not n.startswith("MC38-")}


def check_tools():
    for name, commit in PINS.items():
        at = sh(f"git -C '{TOOLS / name}' rev-parse HEAD; git -C '{TOOLS / name}' status --porcelain --untracked-files=no").stdout.split("\n")
        if at[0] != commit or at[1]:
            raise SystemExit(f"{name} is not the pinned, unchanged version")


def show(o):
    if "all_reads" in o:
        return f"MC38-Check, all reads: {o['all_reads']['predicted_group']}, {o['all_reads']['confidence_flag']} {o['seconds']}"
    return " ".join(map(str, (o["gigabytes"], "GB", o["seconds"], "| Costa:", o["costa"]["standard"]["verdict"], "| Gonal:", o["gonal"]["standard"]["predicted_group"],
                              "| Wilder:", o["wilder"]["call"], f"{o['wilder']['mutant_sites']}/{o['wilder']['sites']}")))


if __name__ == "__main__":
    check_tools()
    if sys.argv[1] == "--all-reads":
        if set(sys.argv[2:]) - controls():
            raise SystemExit("--all-reads is for the four controls only")
        batch("all_reads", sys.argv[2:], lambda run, old: sample(run, old, all_reads=True), show, setup())
    else:
        batch("run_sample", sys.argv[1:], sample, show, setup())
