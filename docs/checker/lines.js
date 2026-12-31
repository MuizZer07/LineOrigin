// Which of ten mouse tumor lines is in these reads? Marks and settings: panel/mouse_lines.json. The rule, mutation-groups 2, is that of the Python program that was tested, written again.
// Only bulk RNA, and only the first million spots, because that is what was tested. The check for MC38 (core.js) does not use anything of this file.
import { Counter, table, reverse, addLogs, median, SAME } from "./core.js";

export const SPOTS = 1e6;
/** The range of each setting, as in the Python program. */
const RANGE = { score: [0, 1e6], places: [1, 1e6], floor: [0, 1], faint: [0, 1], enough: [0, 1e6], error: [1e-6, 0.1], error_most: [1e-6, 0.5], error_from_sample: [0, 0], odd: [1e-9, 0.5], cap: [0.1, 1e3], kept: [0.01, 0.9999] };
const SHARES = [.005, .01, .02, .03, .05, .075, .1, .15, .2, .3, .4, .5, .65, .8, 1];

export class LinePanel {
  constructor(text) {
    const d = JSON.parse(text);
    if (d.format !== "lineorigin-panel/1" || d.k !== 31 || d.strands !== "both" || d.rule.name !== "mutation-groups" || d.rule.version !== "2" || d.rule.settings.error_from_sample || d.rule.settings.error > d.rule.settings.error_most) throw new Error("The panel of mouse lines cannot be used by this page.");
    const word = w => typeof w === "string" && /^[ACGT]{31}$/.test(w), s = d.rule.settings;
    if (!Array.isArray(d.lines) || !d.lines.length || !d.lines.every(l => l && typeof l.group === "string" && l.group) || !Object.entries(RANGE).every(([x, [low, high]]) => Number.isFinite(s[x]) && s[x] >= low && s[x] <= high)
      || !Array.isArray(d.marks) || !d.marks.length || !d.marks.every(m => Array.isArray(m) && word(m[2]) && word(m[3]) && m[4] > 0 && m[4] <= 1 && Array.isArray(m[5]) && m[5].length && m[5].every(l => Number.isInteger(l) && l >= 0 && l < d.lines.length))) throw new Error("The panel of mouse lines is damaged.");
    const places = new Map(), place = p => places.get(p) ?? (places.set(p, places.size), places.size - 1);
    this.version = d.version; this.settings = d.rule.settings; this.lines = d.lines; this.kmers = []; this.at = [];
    this.marks = d.marks.map(([, p, usual, mutant, v, lines]) => { this.kmers.push(usual, reverse(usual), mutant, reverse(mutant)); this.at.push(null, null, null, null); return { place: place(p), v, lines }; });
    this.target = this.at; Object.assign(this, table(this.kmers));
  }
}

/** Counts for MC38 as before and, beside it, the marks of the ten lines in the first million spots. The two reads of a pair are one spot; a later file gets what the earlier ones left. */
export class LineCounter extends Counter {
  constructor(panel, lines) { super(panel); this.beside = new Counter(lines); this.spent = new Map(); this.looked = new Map(); }
  open(limit = Infinity, group = 0) {
    super.open(limit, group);
    this.most = this.spent.get(group) ?? SPOTS - this.full_spots;     // the second read of a pair: as many as of the first
    if (!this.spent.has(group)) { this.spent.set(group, 0); this.looked.set(group, []); }
    this.looked.get(group).push(0);
  }
  /** Was every read looked at for the lines? Two files of a pair with unequal numbers of reads are never called whole, in whatever order they come. */
  get whole() { return this.beside.reads === this.reads && !this.cut && [...this.looked.values()].every(x => x.every(n => n === x[0])); }
  /** Spots of which every read was looked at; for the page, and for what is left for the next files. */
  get full_spots() { let n = 0; for (const x of this.looked.values()) n += Math.min(...x); return n; }
  close() { super.close(); this.cut ||= this.full; }
  read(b, head, headEnd, p, end) {
    super.read(b, head, headEnd, p, end);
    if (this.fileReads < this.most) { this.beside.reads++; this.looked.get(this.group)[this.looked.get(this.group).length - 1]++; this.beside.read(b, head, headEnd, p, end); if (this.spent.get(this.group) <= this.fileReads) this.spent.set(this.group, this.fileReads + 1); }
  }
}

/** ln((n-1)!) for whole numbers, as counts are: a table, then Stirling's series. */
const LG = [0, 0]; while (LG.length < 64) LG.push(LG.at(-1) + Math.log(LG.length - 1));
const lgamma = n => n < 64 ? LG[n] : (n - 0.5) * Math.log(n) - n + 0.5 * Math.log(2 * Math.PI) + 1 / (12 * n) - 1 / (360 * n ** 3) + 1 / (1260 * n ** 5);

/** {names, traces, state: "called" | "none" | "unknown", error, expected, read, evidence}. A name is that of a group of lines.
 *  The Python program knows a fourth state, too many wrong letters. It needs a setting that this panel does not use and LinePanel refuses. */
export function lineCall(panel, counts) {
  const s = panel.settings, at = panel.marks.map((m, i) => [m, counts[4 * i] + counts[4 * i + 1], counts[4 * i + 2] + counts[4 * i + 3]]).filter(([, u, k]) => u || k);
  const error = s.error, e = Math.min(error, s.error_most), e1 = Math.log(e), e0 = Math.log1p(-e), low = Math.log1p(-s.odd), high = Math.log(s.odd), k1 = Math.log(s.kept), k0 = Math.log1p(-s.kept);
  const n = panel.lines.length, zero = () => Array(n).fill(0), places = Array.from({ length: n }, () => new Map()), hit = Array.from({ length: n }, () => new Set()), visible = zero(), readable = zero(), mutated = zero();
  for (const [{ place, v, lines }, u, k] of at) {
    const odd = high + lgamma(k + 1) + lgamma(u + 1) - lgamma(k + u + 2), base = addLogs(low + k * e1 + u * e0, odd);
    const scores = SHARES.map(f => { const c = Math.min(e + f * v, 0.999); return Math.min(addLogs(k1 + addLogs(low + k * Math.log(c) + u * Math.log1p(-c), odd), k0 + base) - base, s.cap); });
    for (const l of lines) {
      const have = places[l].get(place); places[l].set(place, have ? have.map((x, j) => x + scores[j]) : scores);
      visible[l] += s.kept * (1 - (1 - v) ** (k + u)); readable[l]++; if (k) { mutated[l]++; hit[l].add(place); }
    }
  }
  const total = places.map(p => { const t = SHARES.map(() => 0); for (const x of p.values()) x.forEach((y, j) => { t[j] += Math.min(y, s.cap); }); return t; }), best = total.map(t => Math.max(...t)), share = total.map((t, l) => SHARES[t.indexOf(best[l])]);
  const good = panel.lines.map((_, l) => l).filter(l => best[l] >= s.score && hit[l].size >= s.places), top = Math.max(0, ...good.map(l => share[l])), named = good.filter(l => share[l] >= Math.max(s.floor, s.faint * top) - 1e-9);
  const group = l => panel.lines[l].group, names = [...new Set(named.map(group))].sort(), traces = [...new Set(good.map(group))].filter(g => !names.includes(g)).sort(), evidence = {}, expected = median(visible);
  for (const g of [...names, ...traces]) { const l = (names.includes(g) ? named : good).filter(l => group(l) === g).reduce((a, b) => best[b] > best[a] ? b : a); evidence[g] = { score: best[l], share: share[l], places: hit[l].size, readable: readable[l], mutant: mutated[l] }; }
  return { names, traces, state: names.length ? "called" : expected >= s.enough ? "none" : "unknown", error, expected, read: at.length, evidence };
}

/** How the ten lines stand beside the answer for MC38, which is never changed. What the page puts on top:
 *  lead: the line named here, as the check for MC38 names nothing. several: more than one line here, nothing there. same: both name the same line or lines; "possibly LLC" is no name, but does not contradict LLC here.
 *  apart: they name different lines. also: MC38 is named, and here a line too. unconfirmed: a line of the ten is named there only. quiet: nothing to add. */
export function beside(answer, call, lines) {
  const { names } = lines, mc38 = answer.names.some(x => /^[A-D]$|^B\//.test(x)), all = [...answer.names, ...answer.maybe.filter(x => names.includes(x))], equal = names.length === all.length && names.every(x => all.includes(x)), theirs = call.calls.map(c => SAME[c.lab] ?? c.lab);
  if (answer.kind === "disagree") return "quiet";
  if (mc38) return names.length ? "also" : "quiet";
  if (answer.names.length) return !names.length ? answer.names.some(x => lines.known.includes(x)) ? "unconfirmed" : "quiet" : equal ? "same" : "apart";
  if (!names.length) return "quiet";
  if (theirs.some(x => !names.includes(x))) return "apart";
  return names.length > 1 ? "several" : "lead";
}

export function lineReport(counter, answer, call) {
  const panel = counter.beside.panel, lines = { ...lineCall(panel, counter.beside.counts), spots: counter.full_spots, whole: counter.whole, needed: panel.settings.score, known: [...new Set(panel.lines.map(l => l.group))] };
  return { ...lines, beside: beside(answer, call, lines) };
}
