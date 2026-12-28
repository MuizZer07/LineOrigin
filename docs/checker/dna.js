// DNA (exomes, genomes): how much is read, and which names count. Everything else is core.js, which stays as it is.
// It does what the test did (README.md): the first million spots, both reads of each, and the rule below. The test had a second way to read a file from four places; a packed file cannot be read like that, so the page does not.
import { report, together } from "./core.js";

export const SPOTS = 1e6;
const FLOOR = 0.03, BESIDE = 0.1, READABLE = 25, EACH = 5, SHARED = "B/MCA205", EPS = 1e-9, PAIR = ["B", "MCA205"];

/** The share of a line's readable marks that are mutated. The strength of core.js was scaled on RNA and does not fit DNA. */
export const mutated = (mine, x) => { const l = mine.lists[x]; return l?.readable ? l.mutant / l.readable : 0; };

/** mine: ownCall() of core.js. A name stays if at least 3 % of its readable marks are mutated, and at least a tenth of the share of the strongest line seen. */
export function withoutFaint(mine) {
  const share = x => mutated(mine, x), both = mine.lists[SHARED]?.called ? [SHARED] : [], top = Math.max(0, ...[...mine.called, ...both].map(share)), stays = x => share(x) >= FLOOR - EPS && share(x) >= BESIDE * top - EPS;
  const called = mine.called.filter(stays), traces = mine.called.filter(x => !stays(x));
  if (traces.some(x => PAIR.includes(x)) && !called.some(x => PAIR.includes(x)) && both.some(stays)) called.push(SHARED);
  called.sort();
  return { ...mine, called, traces, state: called.length ? "called" : traces.length ? "unknown" : mine.state };
}

/** The answer for DNA. r: {mine, call}. No name if too few marks can be read, if the two methods contradicted each other before faint names were taken out, or if only mc38id has a name. */
export function dnaAnswer({ mine, call }) {
  const m = withoutFaint(mine), marks = ["A", "B", "C", "D"].map(x => mine.lists[x]?.readable ?? 0), readable = marks.reduce((a, b) => a + b, 0), none = kind => ({ kind, names: [], maybe: [], traces: m.traces, readable });
  if (readable < READABLE || marks.some(n => n < EACH)) return none("not read");
  if (together(mine, call).kind === "disagree") return none("disagree");
  const a = together(m, call);
  return a.by === "mc38id" ? none("unknown") : { ...a, traces: m.traces, readable };
}

/** Like report() of core.js, but by the rule for DNA and without targets: they were not tested on DNA, and a million spots cover each place only once or twice. */
export function dnaReport(counter) {
  const r = report(counter, { partial: true });
  return { dna: true, reads: r.reads, call: r.call, mine: withoutFaint(r.mine), answer: dnaAnswer(r), targets: [] };
}

/** How the files are read: groups of files that belong together (a pair, or a file by itself), in the order of their names, 1 million spots in all. names, group: as from pairFiles(). -> [[file numbers]] */
export function sets(names, group) {
  const by = new Map(); names.forEach((_, i) => by.set(group[i], [...(by.get(group[i]) ?? []), i]));
  return [...by.values()].map(s => s.sort((a, b) => names[a].localeCompare(names[b], "en", { numeric: true }))).sort((a, b) => names[a[0]].localeCompare(names[b[0]], "en", { numeric: true }));
}
