// Single-cell data: which file holds the gene reads, how many are read, and which names count. Everything else is core.js, which stays as it is.
// It does what the test did (README.md): of each spot the last read with at least 45 letters, the first 2 million spots, and the rule below.
import { Gunzip } from "./vendor/fflate.js";
import { Counter, BadFile, pairName, report, together } from "./core.js";

/** The name of the spot. Some archive files number their reads up to 4: SRR1.7.3, x/3. */
const spotName = header => pairName(header).replace(/\/[34]$/, "").replace(/^([SED]RR\d+\.\d+)\.[34]$/, "$1");
export const SPOTS = 2e6, SHORTEST = 45;
const FLOOR = 0.01, BESIDE = 0.1, READABLE = 25, EACH = 5, SHARED = "B/MCA205", EPS = 1e-9, PAIR = ["B", "MCA205"];

/** Counts every spot, but looks only into reads of at least 45 letters. */
export class CellCounter extends Counter {
  open(...x) { super.open(...x); this.short = 0; }
  read(b, head, headEnd, p, end) { if (end - p >= SHORTEST) super.read(b, head, headEnd, p, end); else this.short++; }
}
/** Looks through a file that is left out as too short. A long read in it means that the choice of the file was wrong for that spot. */
export class ShortOnly extends Counter {
  constructor(panel, name) { super(panel); this.name = name; }
  read(b, head, headEnd, p, end) { if (end - p >= SHORTEST) throw new BadFile(`Reads of very different length: this file starts with short reads but holds longer ones too. ${ASTRAY}`); }
}
const ASTRAY = "The page cannot tell which reads hold the genes. Please use the files as they came from the sequencer, before any trimming.";
/** The test took, of each spot, the last read with at least 45 letters. A file does the same only if nearly all its reads are that long, or the other read of the spot is a barcode. */
export function oneFileWillDo(counter, others) {
  if (others && counter.short > 0.05 * counter.fileReads) throw new BadFile(`Many reads of this file are shorter than ${SHORTEST} letters, and the other file of the pair holds long reads. ${ASTRAY}`);
}

/** The first records of a file from its first bytes, packed or not: {header, next, twice, length}. next: the second header; twice: two reads of one spot follow each other; length: of the longest of the first 200 reads. */
export function peek(bytes) {
  let parts = [], size = 0;
  try { if (bytes[0] === 0x1f && bytes[1] === 0x8b) new Gunzip(d => { if (size < 4e5) { parts.push(d.slice()); size += d.length; } }).push(bytes, false); else parts = [bytes.subarray(0, 4e5)]; } catch { /* the reading itself will say what is wrong */ }
  const l = parts.map(p => new TextDecoder("latin1").decode(p)).join("").split("\n").slice(0, 800); let length = 0, twice = false;
  for (let i = 1; i < l.length - 1; i += 4) { length = Math.max(length, l[i].trimEnd().length); if (i > 4) twice ||= spotName(l[i - 1].trimEnd()) === spotName(l[i - 5].trimEnd()); }
  return { header: (l[0] ?? "").trimEnd(), next: l.length > 5 ? l[4].trimEnd() : "", twice, length };
}

/** x_S1_L001_R2_001.fastq.gz -> {stem, kind: "R", no: 2}; SRR1_3.fastq -> {stem, kind: "", no: 3}. */
const part = name => { const m = /^(.*[._-])([RI]?)([1-4])((?:_\d{3})?(?:\.(?:fastq|fq))?(?:\.gz)?)$/i.exec(name); return m ? { stem: m[1] + "#" + m[4], kind: m[2].toUpperCase(), no: +m[3] } : { stem: "", kind: "", no: 0 }; };
const sideOf = h => +(/^\S+\/([1-4])(?:\s|$)/.exec(h) ?? /\s([1-4]):[YN]:/.exec(h) ?? /^@[SED]RR\d+\.\d+\.([1-4])(?:\s|$)/.exec(h) ?? [0, 0])[1];

/** Which files to read? files: [{name, header, next, length}] -> {read: [numbers, in the order of the names], skipped: [{file, why}]}. Stops where that is not clear: a wrong choice would give a wrong answer. */
export function geneFiles(files) {
  const f = files.map((x, i) => ({ ...x, i, ...part(x.name), first: x.header && spotName(x.header), side: sideOf(x.header ?? "") })), sets = new Map(), read = [], skipped = [];
  for (const x of f) {
    if (!x.header) throw new BadFile(`${x.name}: no reads were found in this file.`);
    if (x.twice || x.next && spotName(x.next) === x.first) throw new BadFile(`${x.name}: this file holds more than one read of each spot. Please use the separate files, read 1 and read 2.`);
    const key = x.first + "\n" + x.stem; sets.set(key, [...(sets.get(key) ?? []), x]);
  }
  for (const a of f) for (const b of f) if (a.i < b.i && a.stem && a.stem === b.stem && a.first !== b.first && ((a.kind && b.kind) || (a.side && b.side && a.side !== b.side)))
    throw new BadFile(`${a.name} and ${b.name} do not start with the same read. Please use the files as they came from the sequencer.`);
  for (const set of sets.values()) {
    const index = set.filter(x => x.kind === "I"), rest = set.filter(x => x.kind !== "I"), order = x => x.no || x.side;
    if (rest.length > 1 && (rest.some(x => !order(x)) || new Set(rest.map(order)).size < rest.length)) throw new BadFile(`It is not clear which of these files holds the gene read: ${rest.map(x => x.name).join(", ")}. Please choose only that one, usually read 2.`);
    rest.sort((a, b) => order(a) - order(b));
    if (rest.length === 1 && (rest[0].kind === "R" || rest[0].side) && order(rest[0]) === 1 && rest[0].length >= SHORTEST) throw new BadFile(`${rest[0].name} is read 1. Please choose read 2 of the same spots too, so that the page can tell which one holds the genes.`);
    const gene = rest.findLast(x => x.length >= SHORTEST);
    if (gene) { read.push(gene); gene.others = rest.some(x => x !== gene && x.length >= SHORTEST); }
    for (const x of index) skipped.push({ file: x.i, why: "index" });
    for (const x of rest) if (x !== gene) skipped.push({ file: x.i, why: x.length < SHORTEST ? "short" : "other read" });
  }
  if (!read.length) throw new BadFile(`None of these files holds gene reads: all reads are shorter than ${SHORTEST} letters, like cell barcodes. Please add the other file, usually read 2.`);
  read.sort((a, b) => a.name.localeCompare(b.name, "en", { numeric: true }));
  return { read: read.map(x => x.i), others: read.map(x => x.others), skipped };
}

/** Do the files look like single cells? One file with reads of 24 to 32 letters, as cell barcodes have, beside one with long reads of the same spots. */
export const looksLikeCells = files => files.some(a => a.length >= 24 && a.length <= 32 && files.some(b => b.length >= SHORTEST && a.header && b.header && spotName(a.header) === spotName(b.header)));

/** mine: ownCall() of core.js. A name stays if its marks have at least 1 % of their strength in a pure sample and at least a tenth of the share of the strongest line seen.
 *  B or MCA205 without enough of its own marks becomes "B or MCA205" if the marks of both are strong enough. If only traces are left, the answer is "unknown", never "none". */
export function withoutTraces(mine) {
  const share = x => mine.lists[x]?.share ?? 0, both = mine.lists[SHARED]?.called ? [SHARED] : [], top = Math.max(0, ...[...mine.called, ...both].map(share)), stays = x => share(x) >= FLOOR - EPS && share(x) >= BESIDE * top - EPS;
  const called = mine.called.filter(stays), traces = mine.called.filter(x => !stays(x));
  if (traces.some(x => PAIR.includes(x)) && !called.some(x => PAIR.includes(x)) && both.some(stays)) called.push(SHARED);
  called.sort();
  return { ...mine, called, traces, state: called.length ? "called" : traces.length ? "unknown" : mine.state };
}

/** The answer for single cells. r: {mine, call}. No name if too few marks can be read, if the two methods contradicted each other before faint names were taken out, or if only mc38id has a name. */
export function cellAnswer({ mine, call }) {
  const m = withoutTraces(mine), marks = ["A", "B", "C", "D"].map(x => mine.lists[x]?.readable ?? 0), readable = marks.reduce((a, b) => a + b, 0);
  const none = kind => ({ kind, names: [], maybe: [], second: "", traces: m.traces, readable });
  if (readable < READABLE || marks.some(n => n < EACH)) return none("not read");
  if (together(mine, call).kind === "disagree") return none("disagree");
  const a = together(m, call);
  return a.by === "mc38id" ? none("unknown") : { ...a, traces: m.traces, readable };
}

/** Like report() of core.js, but by the rule for single cells and without targets: they were not tested on single cells, and copies of one molecule would count as several reads. */
export function cellReport(counter) {
  const r = report(counter, { partial: true });
  return { cells: true, reads: r.reads, call: r.call, mine: withoutTraces(r.mine), answer: cellAnswer(r), targets: [] };
}
