# Public copy: names of internal files and folders are replaced, nothing else. SHA-256 of the frozen original: 36e974edb95ed46c11946a1da8eea5ffacc02294955acf5f844ae1142ba3fd1b
"""0.2: the main number. Every sample of samples.tsv counts for every checker; a sample without a result is "failed", never left out.

python3 report.py write           writes results.tsv, calls.tsv, results.json and extra_samples.tsv, from ~/.lineorigin-0.2/counts
python3 report.py lineorigin      the 26 runs for lineorigin.py
python3 report.py splits          writes splits/, the sample lists of the contract, from samples.tsv and controls.tsv

It gives no number before every planned run is finished (answered, or failed in all its attempts) and the four controls are right.
"""
import csv, json, sys
from collections import Counter
from math import comb
from pathlib import Path

import mixtures as M
import run_sample as S
import score

HERE = Path(__file__).resolve().parent
CHECKERS = ("mc38id", "mc38id, low-depth mode", "MC38-Check", "Wilder's rule", "Wilder's rule with extra marks", "LineOrigin")
SLOW = {"LLC": 7, "B16": 3, "4T1": 3, "Pan02": 3, "Hepa1-6": 3, "EMT6": 3, "liver": 1, "spleen": 1, "colon": 1, "skin": 1}     # LineOrigin: the first ones of each group


def samples():
    return list(csv.DictReader(open(HERE / "samples.tsv", encoding="utf-8"), delimiter="\t"))


def slow(rows):
    seen, out = Counter(), []
    for r in rows:
        seen[r["group"]] += 1
        if seen[r["group"]] <= SLOW[r["group"]]:
            out.append(r["run"])
    return out


MARKS = {"LLC": "line_LL2", "B16": "line_B16F10", "Pan02": "line_PAN02", "4T1": "X910"}       # mc38id's own marks of these lines
MISSED = {("C", "MC38-Check")}                                    # accepted by Muiz on 2026-12-26: it names nothing, with one marker and too few reads. A wrong name is not accepted


def extra():
    with open(HERE / "controls.tsv", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def splits():
    """file name -> text. matched: the 26 samples that every checker gets; rest: the other 63; together they are the main set."""
    rows, part = samples(), set(slow(samples()))
    sets = {"matched": [r for r in rows if r["run"] in part], "rest": [r for r in rows if r["run"] not in part],
            "controls": [r for r in extra() if r["set"] == "control"], "look_alikes": [r for r in extra() if r["set"] == "look-alike"]}
    out = {f"{k}.txt": "".join(r["run"] + "\n" for r in v) for k, v in sets.items()}
    out["samples.csv"] = "run,study,group,split\n" + "".join(f"{r['run']},{r['study']},{r.get('group') or 'MC38-' * (k == 'controls') + r['name']},{k}\n" for k, v in sets.items() for r in v)
    return out


METHODS = {"candidate": "LineOrigin", "mc38id": "mc38id", "MC38-Check": "MC38-Check", "wilder-rule": "Wilder's rule", "wilder-rule-extra-marks": "Wilder's rule with extra marks"}
RATES = {"false_call_rate": score.FALSE, "no_answer_rate": score.NO_ANSWER, "strain_check_rate": score.STRAIN, "failed_rate": score.FAILED}


def matrix(rows, found):
    """The results table of the benchmark contract: split -> method -> metric -> share of the 26 samples."""
    runs = slow(rows)
    return {"matched": {m: {k: sum(found[x][c][0] == v for x in runs) / len(runs) for k, v in RATES.items()} for m, c in METHODS.items()}}


def interval(k, n):
    """Exact two-sided 95 % interval (Clopper and Pearson)."""
    def solve(rises, target):
        low, high = 0.0, 1.0
        for _ in range(60):
            mid = (low + high) / 2
            low, high = (mid, high) if rises(mid) < target else (low, mid)
        return low
    at_least = lambda k, p: sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))
    return (0.0 if k == 0 else solve(lambda p: at_least(k, p), 0.025), 1.0 if k == n else solve(lambda p: at_least(k + 1, p), 0.975))


def outcomes(result, ours, other_lines):
    """result: the file of run_sample.py, ours: the file of lineorigin.py; None if there is none. checker -> (outcome, note)"""
    def one(key, rule):
        part = (result or {}).get(key, {"failed": "no result"})
        return (score.FAILED, part["failed"]) if "failed" in part else rule(part)
    return {"mc38id": one("costa", lambda c: score.costa(c["standard"]["verdict"], other_lines)),
            "mc38id, low-depth mode": one("costa", lambda c: score.costa(c["low_depth"]["verdict"], other_lines)),
            "MC38-Check": one("gonal", lambda c: score.gonal(c["standard"]["predicted_group"], c["standard"]["confidence_flag"])),
            "Wilder's rule": one("wilder", lambda c: score.wilder(c["call"])),
            "Wilder's rule with extra marks": one("wilder", lambda c: score.wilder(c["call"], c["extra_marks"])),
            "LineOrigin": score.lineorigin(ours["call"], ours["reason"]) if ours else (score.FAILED, "no result")}


def names(result, other_lines, mode="standard"):
    """checker -> MC38 tumors that it names. None: the checker failed."""
    silent = {"costa": {"standard": {"verdict": "none_detected"}}, "wilder": {"call": "not readable"}, "gonal": {"predicted_group": "Unassigned", "confidence_flag": "low_marker_signal"}}
    ok = {k: k in result and "failed" not in result[k] for k in silent}
    given = {"costa": {"standard": result["costa"][mode]} if ok["costa"] else 0, "wilder": result.get("wilder"), "gonal": result["gonal"]["standard"] if ok["gonal"] else 0}
    n = M.named({k: given[k] if ok[k] else silent[k] for k in silent}, other_lines)
    return {c: n[c] if ok[k] else None for c, k in (("mc38id", "costa"), ("Wilder's rule", "wilder"), ("MC38-Check", "gonal"))}


def contradicted(group, result, other_lines):
    """The label does not fit: two of the three outside checkers name the same MC38 tumor, and mc38id can read the marks of the labelled line
    (10 sites or more) but finds under 8 % of them, its own limit for a trace. Only for lines whose marks mc38id has. A failed checker names nothing."""
    if group not in MARKS or not result or "failed" in result["costa"]:
        return False
    seen, sites = map(int, result["costa"]["standard"][MARKS[group]].split("/"))
    named = [n for n in names(result, other_lines).values() if n]
    return any(sum(t in n for n in named) >= 2 for t in M.TUMORS) and sites >= 10 and seen < 0.08 * sites


def unfinished(rows, results, ours, everything, tries):
    """Runs that still have attempts left. tries: script -> run -> attempts."""
    control = {r["name"]: r["run"] for r in extra() if r["set"] == "control"}
    plan = (("run_sample", [r["run"] for r in [*rows, *extra()]], results), ("lineorigin", [*slow(rows), *(control[t] for t in "ABC")], ours), ("all_reads", list(control.values()), everything))
    return [f"{x} ({script})" for script, runs, have in plan for x in runs if (not have.get(x) or S.failed(have[x])) and tries.get(script, {}).get(x, 0) < S.TRIES]


def bad_controls(results, ours, everything, other_lines):
    """Controls that a checker does not name as it should, in the standard and the low-depth mode of mc38id. MC38-Check on all reads must have run; its answer is only shown."""
    out = []
    for r in extra():
        if r["set"] != "control":
            continue
        t, result = r["name"], results.get(r["run"])
        if not result:
            out.append((t, "no result"))
            continue
        said = names(result, other_lines)
        said["mc38id, low-depth mode"] = names(result, other_lines, "low_depth")["mc38id"]
        out += [(t, c) for c, n in said.items() if n != (set() if (t, c) in MISSED else {t})]
        if t != "D" and (not ours.get(r["run"]) or ours[r["run"]]["call"] != t):
            out.append((t, "LineOrigin"))
        if "all_reads" not in (everything.get(r["run"]) or {}):
            out.append((t, "MC38-Check, all reads"))
    return out


def table(rows, found, wrong=()):
    """found: run -> outcomes. wrong: runs whose label is contradicted. One line for each checker and set of samples."""
    part, lines = set(slow(rows)), []
    sets = {"all": rows, **{g: [r for r in rows if r["group"] == g] for g in dict.fromkeys(r["group"] for r in rows)}, "the 26 of LineOrigin": [r for r in rows if r["run"] in part]}
    show = lambda k, n: "{:.1%} to {:.1%}".format(*interval(k, n))
    for name, chosen in sets.items():
        for c in CHECKERS:
            runs = [r["run"] for r in chosen if c != "LineOrigin" or r["run"] in part]
            if (c == "LineOrigin" and name == "all") or not runs:
                continue
            n, fit = Counter(found[x][c][0] for x in runs), [x for x in runs if x not in wrong]
            k = sum(found[x][c][0] == score.FALSE for x in fit)
            lines.append({"samples": name, "checker": c, "n": len(runs), "false calls": n[score.FALSE], "95 % interval": show(n[score.FALSE], len(runs)), "correct": n[score.CORRECT],
                          "no answer": n[score.NO_ANSWER], "strain check": n[score.STRAIN], "failed": n[score.FAILED],
                          "without contradicted labels": f"{k} of {len(fit)}", "95 % interval of that": show(k, len(fit)) if fit else ""})
    return lines


def calls(rows, found, wrong=()):
    """One line for each sample and checker. LineOrigin only for its 26: the others were never planned for it."""
    part = set(slow(rows))
    return [(r["group"], r["study"], r["run"], c, o, " ".join(note.split()), "contradicted" if r["run"] in wrong else "") for r in rows for c, (o, note) in found[r["run"]].items()
            if c != "LineOrigin" or r["run"] in part]


def extras(results, ours, everything, other_lines):
    """What each checker says about the controls and the look-alikes. Never part of the main number."""
    out = []
    for r in extra():
        o, l, a = results.get(r["run"]) or {}, ours.get(r["run"]), everything.get(r["run"])
        one = lambda key, f: "failed" if "failed" in o.get(key, {"failed": ""}) else f(o[key])
        out.append((r["set"], r["name"], r["study"], r["run"], one("costa", lambda c: c["standard"]["verdict"]), one("costa", lambda c: c["low_depth"]["verdict"]),
                    one("gonal", lambda c: f"{c['standard']['predicted_group']}, {c['standard']['confidence_flag']}"), a["all_reads"]["predicted_group"] if a else "not run",
                    one("wilder", lambda c: c["call"]), " ".join((l["call"], l["reason"])).strip() if l else "not run"))
    return out


def read(path):
    return json.loads(path.read_text()) if path.exists() else None


def write(name, head, rows):
    text = "\n".join("\t".join(map(str, r)) for r in [head, *rows]) + "\n"
    (HERE / name).write_text(text, encoding="utf-8")
    print(f"\n{name}\n{text}" if name != "calls.tsv" else f"\n{name}: {len(rows)} lines", end="")


if __name__ == "__main__":
    rows = samples()
    if sys.argv[1:] == ["lineorigin"]:
        print(*slow(rows))
    elif sys.argv[1:] == ["splits"]:
        (HERE / "splits").mkdir(exist_ok=True)
        for name, text in splits().items():
            (HERE / "splits" / name).write_text(text, encoding="utf-8")
    elif sys.argv[1:] == ["write"]:
        import lineorigin as L
        S.check_tools()
        other, runs = S.other_lines(), [r["run"] for r in [*rows, *extra()]]
        made_by = {"run_sample": S.setup(), "lineorigin": L.setup(), "all_reads": S.setup()}
        results, ours, everything = ({x: S.saved(S.result_file(script, x), x, v) for x in runs} for script, v in made_by.items())
        if left := unfinished(rows, results, ours, everything, {script: S.attempts(script, v) for script, v in made_by.items()}):
            raise SystemExit(f"no numbers yet, {len(left)} runs are not finished: {left}")
        if bad := bad_controls(results, ours, everything, other):
            raise SystemExit(f"no numbers: controls are not named as they should be: {bad}")
        found = {r["run"]: outcomes(results[r["run"]], ours[r["run"]], other) for r in rows}
        wrong = {r["run"] for r in rows if contradicted(r["group"], results[r["run"]], other)}
        lines = table(rows, found, wrong)
        write("results.tsv", list(lines[0]), [x.values() for x in lines])
        write("calls.tsv", ("group", "study", "run", "checker", "outcome", "note", "label"), calls(rows, found, wrong))
        write("extra_samples.tsv", ("set", "name", "study", "run", "mc38id", "mc38id, low-depth mode", "MC38-Check", "MC38-Check, all reads", "Wilder's rule", "LineOrigin"), extras(results, ours, everything, other))
        (HERE / "results.json").write_text(json.dumps(matrix(rows, found), indent=1) + "\n")
    else:
        raise SystemExit(__doc__)
