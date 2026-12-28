// DNA (exomes, genomes): how much is read, and which names count. Everything else is core.js, which stays as it is.
// It does what the test did (README.md): the first million spots, both reads of each, and the rule below. The test had a second way to read a file from four places; a packed file cannot be read like that, so the page does not.
import { BadFile, Counter, pairName, report, together } from "./core.js";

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

/** Counts as core.js does and keeps track of the names, so that a spot is a spot: twice: the file holds both reads of each pair, one after the other. sum: a number made from all names in their order. */
export class SpotCounter extends Counter {
  twice = false;
  open(...x) { super.open(...x); this.last = null; this.sum = 0; }
  close() { super.close(); if (this.twice && this.fileReads % 2) throw new BadFile("The last read has no partner, although this file holds pairs one after the other. It may not have been copied completely."); }
  read(b, head, headEnd, p, end) {
    let line = ""; for (let i = head; i < headEnd && b[i] !== 32 && b[i] !== 9 && b[i] !== 13; i++) line += String.fromCharCode(b[i]);
    const name = pairName(line);
    if (this.twice && this.fileReads % 2 && name !== this.last) throw new BadFile(`Read ${this.fileReads + 1} has no partner. This file holds pairs one after the other, but not everywhere. Please use separate files, read 1 and read 2.`);
    for (let i = 0; i < name.length; i++) this.sum = Math.imul(this.sum ^ name.charCodeAt(i), 16777619) >>> 0;
    this.sum = Math.imul(this.sum ^ 10, 16777619) >>> 0; this.last = name; super.read(b, head, headEnd, p, end);
  }
}
/** Two files of a pair must hold the same spots in the same order. seen: [{name, reads, sum}] */
export function samePairs(seen) {
  if (seen.length === 2 && (seen[0].reads !== seen[1].reads || seen[0].sum !== seen[1].sum)) throw new BadFile(`${seen[0].name} and ${seen[1].name} do not hold the same read pairs in the same order. Please use both files as they came from the sequencer. If they are not pairs, tick “My files are unpaired reads”.`);
}

/** How the files are read: groups of files that belong together (a pair, or a file by itself), in the order of their names, 1 million spots in all. names, group: as from pairFiles(). -> [[file numbers]] */
export function sets(names, group) {
  const by = new Map(); names.forEach((_, i) => by.set(group[i], [...(by.get(group[i]) ?? []), i]));
  return [...by.values()].map(s => s.sort((a, b) => names[a].localeCompare(names[b], "en", { numeric: true }))).sort((a, b) => names[a[0]].localeCompare(names[b[0]], "en", { numeric: true }));
}
