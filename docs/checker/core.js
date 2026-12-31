// Which MC38 tumor is in these reads, and is the target there? Plain JavaScript: runs in a browser worker and in Node.
// The marker panel and the tumor rule (classify) are those of mc38id by Gustavo Gilson Lacerda Costa, commit f2fb1c7, MIT (panel/LICENSE).
// The rule is written again here from mc38id.py, without its low-depth mode. LineOrigin's own marks (panel/lineorigin_marks.tsv, version 2), the rule
// for them (ownCall) and the target report are ours. The page puts our answer first and mc38id's beside it.
import { Gunzip } from "./vendor/fflate.js";

const K = 31, HIGH = 0x3fffffff;                                      // a 31-mer is 62 bits: 30 in `hi`, 32 in `lo`
const CODE = new Int8Array(256).fill(-1);
"ACGT".split("").forEach((c, i) => { CODE[c.charCodeAt(0)] = i; CODE[c.toLowerCase().charCodeAt(0)] = i; });

export const LINEAGES = [["A_T", "MC38-A"], ["Bp", "MC38-B"], ["C", "MC38-C"], ["Q", "MC38-D"], ["X650", "unconfirmed-E"], ["X910", "4T1"], ["Mp", "MCA205"], ["CT26", "CT26"]];
export const MAIN = ["A_T", "Bp", "C", "Q"];
const MIN_DEPTH = 8, MIN_ALT = 2, MIN_SITES = 10, MIN_FRAC = 0.30, TRACE_FRAC = 0.08, TRACE_SITES = 8, LOW_FRACTION = 0.10;

// A target that contradicts the aligned reads in one of the 26 test stocks is not shown.
const HIDDEN = new Set(["Trp53 R245L"]);
// name shown, site in the panel, tumor that is known for it, why people look for it
export const TARGETS = [
  ["Adpgk R304M", "f:Adpgk_R304M:neoag", "A", "neoantigen"],
  ["Rpl18 Q125R", "f:Rpl18_Q125R:neoag", "A", "neoantigen"],
  ["Reps1 P45A", "f:Reps1_P45A:neoag", "A", "neoantigen"],
  ["Ptpn11 G503V", "MARC:Ptpn11_G503V", "A", "driver mutation"],
  ["Trp53 G242V", "f:Trp53_G242V:driver", "A", "driver mutation"],
  ["Kras G12C", "BM:chr6:145192498:C>A", "B", "target of G12C inhibitors"],
  ["Trp53 R245L", "BM:chr11:69480037:G>T", "B", "driver mutation"],
  ["Kras G13R", "MARC:Kras_G13R", "C", "driver mutation"],
  ["Trp53 G263V", "GQ:chr11:69480413:G>T", "D", "driver mutation"],
].filter(([name]) => !HIDDEN.has(name)).map(([name, site, tumor, why]) => ({ name, site, tumor, why }));

const FLIP = { A: "T", C: "G", G: "C", T: "A" };
export const reverse = s => [...s].reverse().map(c => FLIP[c]).join("");
const lines = text => text.split(/\r?\n/).filter(Boolean);
const slot = (hi, lo) => (Math.imul(hi, 0x9E3779B1) ^ Math.imul(lo, 0x85EBCA6B)) >>> 14;      // 18 bits

/** The table in which Counter looks up 31-mers. */
export function table(kmers) {
  const size = 1 << 18, hi = new Uint32Array(size), lo = new Uint32Array(size), id = new Int32Array(size).fill(-1);
  kmers.forEach((k, n) => {
    let h = 0, l = 0;
    for (const c of k) { h = ((h << 2) | (l >>> 30)) & HIGH; l = ((l << 2) | CODE[c.charCodeAt(0)]) >>> 0; }
    let i = slot(h, l); while (id[i] >= 0) i = (i + 1) & (size - 1);
    hi[i] = h; lo[i] = l; id[i] = n;
  });
  return { size, hi, lo, id };
}

export class Panel {
  constructor(sites, kmers, strains, marks = "") {
    this.cls = new Map(); this.kmers = []; this.at = []; this.index = new Map();
    for (const l of lines(sites)) {
      const [, , , , name, k] = l.split("\t");
      this.cls.set(name, k !== "A" ? k : name.startsWith("T:") ? "A_T" : name.startsWith("x:K1L0M0") ? "A_K" : name.startsWith("x:K0L1M0") ? "A_L" : "A_other");
    }
    for (const l of lines(kmers)) {                                   // one 31-mer can belong to several sites
      const [k, name, allele] = l.split("\t");
      let i = this.index.get(k);
      if (i === undefined) { i = this.kmers.length; this.index.set(k, i); this.kmers.push(k); this.at.push([]); }
      this.at[i].push([name, allele === "alt" ? 1 : 0]);
    }
    this.marks = own(marks);
    this.marks.words.forEach(([usual, mutant], i) => [[usual, 0], [mutant, 1]].forEach(([w, alt]) => [w, reverse(w)].forEach(k => {
      let n = this.index.get(k); if (n === undefined) { n = this.kmers.length; this.index.set(k, n); this.kmers.push(k); this.at.push([]); }
      this.marks.at[i][alt].push(n);
    })));
    const S = lines(strains); this.strains = S[0].split("\t").slice(1);
    this.geno = new Map(S.slice(1).map(l => { const c = l.split("\t"); return [c[0], c.slice(1)]; }));
    this.lines = [...new Set(this.cls.values())].filter(k => k.startsWith("line_") && k !== "line_MCA205").sort();
    if (this.kmers.length > 180000) throw new Error("The marker panel is too large for its table.");
    Object.assign(this, table(this.kmers));
    const wanted = new Map(TARGETS.map((t, n) => [t.site, n]));       // 31-mers of targets: read names are kept for these
    this.target = this.at.map(a => { const x = a.filter(([s]) => wanted.has(s)).map(([s, alt]) => [wanted.get(s), alt]); return x.length ? x : null; });
  }
}

export class BadFile extends Error {}
const DAMAGED = "The packed file is damaged or was not copied completely.";
const CRC = new Uint32Array(256).map((_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xEDB88320 ^ (n >>> 1) : n >>> 1; return n; });
function crc(b, c) { c = ~c; for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 255] ^ (c >>> 8); return ~c >>> 0; }
const join = (a, b) => { const x = new Uint8Array(a.length + b.length); x.set(a); x.set(b, a.length); return x; };
const text = b => new TextDecoder("latin1").decode(b);

/** The name that both reads of a pair share. */
export function pairName(header) {
  const name = header.slice(1).split(/\s/, 1)[0];
  return name.replace(/\/[12]$/, "").replace(/^([SED]RR\d+\.\d+)\.[12]$/, "$1");
}
/** 1 or 2 if the header says which read of the pair it is, else 0. */
const side = header => +(/^\S+\/([12])(?:\s|$)/.exec(header) ?? /^@[SED]RR\d+\.\d+\.([12])(?:\s|$)/.exec(header) ?? /\s([12]):[YN]:/.exec(header) ?? [0, 0])[1];
/** x_R1_001.fastq.gz -> [x_R#_001.fastq.gz, 1]. */
const numbered = file => { const m = /^(.*[._-]R?)([12])((?:_\d{3})?(?:\.(?:fastq|fq))?(?:\.gz)?)$/i.exec(file ?? ""); return m ? [m[1] + "#" + m[3], +m[2]] : [null, 0]; };

/** Which files are the two halves of read pairs? files: [{name, header}], header: the first line of the file. Returns a group number for each file; the order of the files does not matter.
 *  First, names that differ only in 1 and 2, if the first reads have the same name or say 1 and 2. Then, first reads with the same name that say 1 and 2.
 *  Only if there is one possible partner. All other files are separate: there, an equal read name is another read. single: no pairs at all. */
export function pairFiles(files, single = false) {
  const f = files.map(({ name, header = "" }) => { const [stem, no] = numbered(name); return { stem, no, first: header && pairName(header), side: side(header) }; }), group = files.map(() => -1);
  const same = (a, b) => a.first && a.first === b.first, sides = (a, b) => a.side && b.side && a.side !== b.side, clash = (a, b) => a.side && a.side === b.side;
  const rules = single ? [] : [(a, b) => a.stem && a.stem === b.stem && a.no !== b.no && !clash(a, b) && (same(a, b) || sides(a, b)), (a, b) => same(a, b) && sides(a, b)];
  for (const fit of rules) {
    const free = f.map((_, i) => i).filter(i => group[i] < 0), of = i => free.filter(j => j !== i && fit(f[i], f[j]));
    for (const i of free) { const p = of(i); if (p.length === 1 && of(p[0]).length === 1) group[i] = group[p[0]] = Math.min(i, p[0]); }
  }
  return group.map((g, i) => g < 0 ? i : g);
}
/** The first line of a FASTQ file from its first bytes, packed or not; "" if it cannot be read. */
export function firstLine(bytes) {
  let out = new Uint8Array(0);
  try { if (bytes[0] === 0x1f && bytes[1] === 0x8b) new Gunzip(d => { if (out.length < 4096) out = join(out, d); }).push(bytes, false); else out = bytes; } catch { /* the reading itself will say what is wrong */ }
  const e = out.indexOf(10); return e < 0 ? "" : text(out.subarray(0, e)).trimEnd();
}

/** Counts the panel's 31-mers in FASTQ bytes. One Counter for all files of a sample; one open() for each file. group: files with the same number hold the two halves of the same pairs. */
export class Counter {
  constructor(panel) {
    this.panel = panel; this.counts = new Float64Array(panel.kmers.length); this.reads = 0; this.places = 0;      // places: 31-letter windows in all reads
    this.pairs = TARGETS.map(() => [new Set(), new Set()]);           // names of read pairs with the usual and the mutant letter
  }
  open(limit = Infinity, group = 0) { this.group = group; this.rest = new Uint8Array(0); this.fileReads = 0; this.limit = limit; this.started = false; this.full = false; }
  /** Bytes of unpacked FASTQ. Returns true once the limit of reads is reached. */
  push(chunk) {
    if (this.full) return true;
    let b = chunk;
    if (this.rest.length) { b = new Uint8Array(this.rest.length + chunk.length); b.set(this.rest); b.set(chunk, this.rest.length); }
    if (!this.started && b.length >= 8) { refuse(b); this.started = true; }
    let from = 0;
    for (;;) {
      const e1 = b.indexOf(10, from); if (e1 < 0) break;
      const e2 = b.indexOf(10, e1 + 1); if (e2 < 0) break;
      const e3 = b.indexOf(10, e2 + 1); if (e3 < 0) break;
      const e4 = b.indexOf(10, e3 + 1); if (e4 < 0) break;
      if (this.fileReads >= this.limit) { this.full = true; this.rest = new Uint8Array(0); return true; }   // there is more than was asked for
      const cr = b[e2 - 1] === 13 ? 1 : 0;
      if (b[from] !== 64 || b[e2 + 1] !== 43 || e2 - cr - e1 !== e4 - (b[e4 - 1] === 13 ? 1 : 0) - e3) throw new BadFile(`Read ${this.fileReads + 1} is not a complete FASTQ record. The file may be damaged.`);
      this.read(b, from, e1, e1 + 1, e2 - cr);
      from = e4 + 1; this.reads++; this.fileReads++;
    }
    this.rest = b.slice(from);
    if (this.rest.length > 5e6) throw new BadFile("This does not look like FASTQ: a record is longer than 5 million letters.");
    return false;
  }
  read(b, head, headEnd, p, end) {
    const { hi: H, lo: L, id: I, size, target } = this.panel, M = size - 1, counts = this.counts;
    let hi = 0, lo = 0, n = 0, name = null; this.places += Math.max(0, end - p - K + 1);
    for (; p < end; p++) {
      const v = CODE[b[p]];
      if (v < 0) { n = 0; continue; }
      hi = ((hi << 2) | (lo >>> 30)) & HIGH; lo = ((lo << 2) | v) >>> 0;
      if (++n < K) continue;
      let i = slot(hi, lo);
      while (I[i] >= 0) {
        if (H[i] === hi && L[i] === lo) {
          const k = I[i]; counts[k]++;
          if (target[k]) { name ??= (this.group ? this.group + " " : "") + pairName(text(b.subarray(head, headEnd))); for (const [t, alt] of target[k]) this.pairs[t][alt].add(name); }
          break;
        }
        i = (i + 1) & M;
      }
    }
  }
  close() {
    if (this.full) return;
    if (this.rest.length) this.push(new Uint8Array([10]));            // a last line without a line break
    if (this.rest.some(c => c !== 10 && c !== 13)) throw new BadFile("The file ends in the middle of a read. It may not have been copied completely.");
    if (!this.fileReads) throw new BadFile("No reads were found in this file.");
  }
  /** [read pairs with the mutant letter, all read pairs] of a target. A pair that shows both letters is left out. */
  targetPairs(t) {
    const [ref, alt] = this.pairs[t]; let both = 0;
    for (const x of alt) if (ref.has(x)) both++;
    return [alt.size - both, alt.size + ref.size - 2 * both, both];
  }
}

function refuse(b) {
  const s = text(b.subarray(0, 8));
  if (s.startsWith("BAM\x01") || s.startsWith("CRAM")) throw new BadFile("This is an alignment file (BAM or CRAM). Please use the FASTQ files.");
  if (s.startsWith("NCBI.sra")) throw new BadFile("This is an SRA archive file. Please unpack it to FASTQ first.");
  if (s.startsWith("PK") || s.startsWith("BZh") || s.startsWith("\xfd7zXZ")) throw new BadFile("This kind of compression is not supported. Please use .fastq or .fastq.gz.");
  if (s[0] === ">") throw new BadFile("This is a FASTA file. Please use the FASTQ files from the sequencer.");
  if (s[0] !== "@") throw new BadFile("This does not look like a FASTQ file.");
}

/** Reads one file. chunks: an async iterable of bytes, packed (gzip) or not. progress(packed bytes read). Returns {reads, partial}. */
export async function countFile(counter, chunks, { limit = Infinity, progress = () => {}, group = 0 } = {}) {
  counter.open(limit, group);
  let bytes = 0, unzip = null, first = true, full = false, head = new Uint8Array(0), tail = new Uint8Array(0);
  let size = 0, sum = 0, fed = 0, near = new Uint8Array(0);             // of the present part of a gzip file: unpacked length and checksum; and the packed bytes just fed
  const whole = b => { const d = new DataView(b.buffer, b.byteOffset, b.length); if (b.length < 8 || d.getUint32(0, true) !== sum || d.getUint32(4, true) !== size % 2 ** 32) throw new BadFile(DAMAGED); };
  const feed = async (c, last) => {
    if (!unzip) { full = counter.push(c); return; }
    for (let i = 0; i < c.length || (last && i === 0); i += 131072) {
      const end = Math.min(i + 131072, c.length);
      near = join(near.length > 262144 ? near.slice(-262144) : near, c.subarray(i, end)); fed += end - i;
      try { unzip.push(c.subarray(i, end), last && end === c.length); }
      catch (e) { if (e instanceof BadFile) throw e; throw new BadFile(DAMAGED); }
      if (full) return;
      if (last && c.length === 0) return;
    }
  };
  let held = null;                                                     // one chunk is held back, so that the last one is known
  for await (let c of chunks) {
    bytes += c.length;
    if (first) {
      if (head.length) { const x = new Uint8Array(head.length + c.length); x.set(head); x.set(c, head.length); c = x; }
      if (c.length < 2) { head = c; continue; }
      first = false;
      if (c[0] === 0x1f && c[1] === 0x8b) { unzip = new Gunzip(d => { size += d.length; sum = crc(d, sum); if (d.length && !full) full = counter.push(d); });
        unzip.onmember = start => { const at = near.length - (fed - start); whole(near.slice(Math.max(at - 8, 0), at)); size = sum = 0; }; }
    }
    tail = c.length >= 8 ? c.slice(-8) : join(tail, c).slice(-8);
    if (held) await feed(held, false);
    held = c; progress(bytes);
    if (full) break;
  }
  if (first) throw new BadFile("This file is empty.");
  if (!full) {
    await feed(held, true);
    if (unzip && !full) whole(tail);                                    // each part of a gzip file ends with its checksum and length
  }
  counter.close();
  return { reads: counter.fileReads, partial: counter.full, group };
}

/** Reads for each site: Map(name -> [usual letter, mutant letter]). counts: one number for each of panel.kmers. */
export function siteCounts(panel, counts) {
  const n = new Map();
  panel.at.forEach((sites, i) => {
    if (!counts[i]) return;
    for (const [name, alt] of sites) { let s = n.get(name); if (!s) n.set(name, s = [0, 0]); s[alt] += counts[i]; }
  });
  return n;
}

/** The standard rule of mc38id.py (classify), on the same counts. */
export function classify(panel, n) {
  const st = {}, g = [];
  const S = k => st[k] ?? [0, 0, 0];
  for (const [name, [ref, alt]] of n) {
    const t = ref + alt;
    if (name.startsWith("e:")) continue;
    if (name.startsWith("g:")) { if (t >= 10) g.push([name, alt / t]); continue; }
    const k = panel.cls.get(name);
    if (k === undefined || t < MIN_DEPTH) continue;
    const s = st[k] ??= [0, 0, 0]; s[0]++; s[1] += alt >= MIN_ALT ? 1 : 0; s[2] += alt / t;
  }
  const frac = k => S(k)[0] ? S(k)[1] / S(k)[0] : 0;
  const present = k => S(k)[0] >= MIN_SITES && frac(k) >= MIN_FRAC;
  const trace = k => !present(k) && S(k)[1] >= TRACE_SITES && frac(k) >= TRACE_FRAC;
  const all = [...LINEAGES, ...panel.lines.map(k => [k, k.slice(5)])];
  let calls = all.filter(([k]) => present(k));
  if (calls.some(c => c[1] === "CT26")) calls = calls.filter(c => c[1] !== "4T1");
  if (!calls.length && present("BM")) calls = [["BM", "B/MCA205-shared"]];
  const traces = all.filter(([k]) => trace(k)).map(([k, lab]) => `${lab}:${S(k)[1]}/${S(k)[0]}`);
  const notEvaluable = LINEAGES.filter(([k]) => MAIN.includes(k) && S(k)[0] < MIN_SITES).map(x => x[1]);
  const share = Object.fromEntries(calls.map(([k, lab]) => [lab, 2 * S(k)[2] / S(k)[0]]));
  const tag = lab => lab + (share[lab] < LOW_FRACTION ? "(low_fraction)" : "");
  const verdict = calls.length === 1 ? tag(calls[0][1]) : calls.length ? "mixture:" + calls.map(c => tag(c[1])).join("+") : notEvaluable.length ? "insufficient_coverage" : "none_detected";
  let branch = "";
  if (verdict === "MC38-A" && S("A_K")[0] >= 5 && S("A_L")[0] >= 10) {
    const k = frac("A_K"), l = frac("A_L");
    branch = k >= 0.5 && l < 0.2 ? "Kerafast-like" : l >= 0.5 && k < 0.2 ? "Leiden-like" : k >= 0.5 && l >= 0.5 ? "both" : k < 0.2 && l < 0.2 ? "neither" : "partial";
  }
  let strain = "-", concordance = 0;
  if (g.length >= 100) {
    panel.strains.forEach((name, i) => {
      let same = 0;
      for (const [k, x] of g) if ((x >= 0.9) === (panel.geno.get(k)[i] === "1") && (x >= 0.9 || x <= 0.1)) same++;
      const c = same / g.length;
      if (strain === "-" || c > concordance || (c === concordance && name > strain)) { concordance = c; strain = name; }
    });
    if (strain === "C57BL_6NJ") strain = "C57BL/6";
  }
  return { verdict, branch, traces, notEvaluable, st, share, strain, concordance, calls: calls.map(([k, lab]) => ({ k, lab, low: share[lab] < LOW_FRACTION })) };
}

export const median = a => { const s = [...a].sort((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };

/** The target rule of LineOrigin: present, absent or unknown, with a reason. tumor: panel class of the one tumor named, or null. pairs(t) gives [mutant, all]. */
export function targetReport(panel, n, tumor, pairs) {
  const marks = [];
  if (tumor) for (const [name, [ref, alt]] of n) if (panel.cls.get(name) === tumor && ref + alt >= MIN_DEPTH) marks.push(alt / (ref + alt));
  const share = marks.length >= 5 ? median(marks) : null;
  return TARGETS.map((t, i) => {
    const [alt, all] = pairs(i), out = { ...t, alt, all };
    if (all < 8) return { ...out, answer: "unknown", reason: "too few reads here" };
    if (alt >= 2) return alt / all >= 0.1 ? { ...out, answer: "present" } : { ...out, answer: "unknown", reason: "a few mutant reads, too few to say" };
    if (!tumor) return { ...out, answer: "unknown", reason: "no single MC38 tumor was named" };
    if (share === null) return { ...out, answer: "unknown", reason: "too few marks to judge the amount of tumor" };
    const chance = (1 - share) ** all + all * share * (1 - share) ** (all - 1);
    return chance < 0.05 ? { ...out, answer: "absent", ...(alt ? { reason: "one read pair shows it, which can be a reading error" } : {}) } : { ...out, answer: "unknown", reason: "too few tumor reads to say it is missing" };
  });
}

// ---------------------------------------------------------------- LineOrigin's own marks and rule, version 2. The numbers are equal to those of the Python program that was tested (README.md).
// Left out here: Hepa1-6. In the test its marks were in none of four samples, so they are not marks of that line.
const ERROR = 0.0005, ODD = 0.002, CAP = 6, NEAR = 100000, SHARES = [.005, .01, .02, .03, .05, .075, .1, .15, .2, .3, .4, .5, .65, .8, 1], SEE = 0.2, ENOUGH = 15;
const TUMORS = ["A", "B", "C", "D"], PAIR = ["B", "MCA205"], SHARED = "B/MCA205", withShared = x => x + " with shared", OWN = 7, APART = 5, PLACES = 4;
/** Mutant reads per million places in a pure sample: the median of the samples used for building. */
export const USUAL = {"4T1": 0.83, "A": 8.91, "B": 5.03, "B/MCA205": 12.35, "B16": 3.44, "C": 8.05, "CT26": 11.42, "D": 25.92, "EMT6": 1.63, "LLC": 11.18, "MCA205": 5.14, "Pan02": 5.06};
const NEEDED = { A: 10, B: 10, C: 10, D: 10, [SHARED]: 10, [withShared("B")]: 10, [withShared("MCA205")]: 10 };
/** The score a line needs by itself. B and MCA205 need it from their own marks, and more than the other. */
export const needed = line => PAIR.includes(line) ? OWN : NEEDED[line] ?? 14;

/** Marks in genome order, and the lists they form. In a list, marks less than 100,000 letters from the one before are one place. */
function own(text) {
  const rows = lines(text).slice(1).map(l => { const [line, site, usual, mutant, v, q] = l.split("\t"), [chr, pos] = site.split(":"); return { line, chr, pos: +pos, words: [usual, mutant], v: +v, q: +q }; });
  const cmp = (a, b) => a.chr < b.chr ? -1 : a.chr > b.chr ? 1 : a.pos - b.pos; rows.sort(cmp);
  const have = new Set(rows.map(r => r.line)), lists = {}, make = (name, parts) => { let place = -1, last = null; lists[name] = rows.flatMap((r, i) => { if (!parts.includes(r.line)) return []; if (!last || last.chr !== r.chr || r.pos - last.pos >= NEAR) place++; last = r; return [[i, place]]; }); };
  [...have].sort().forEach(x => make(x, [x])); PAIR.filter(x => have.has(x)).forEach(x => make(withShared(x), [x, SHARED]));
  return { words: rows.map(r => r.words), v: rows.map(r => r.v), q: rows.map(r => r.q), at: rows.map(() => [[], []]), lists };
}
const LG = [0, 0]; const lgamma = n => { while (LG.length <= n) LG.push(LG.at(-1) + Math.log(LG.length - 1)); return LG[n]; };      // whole numbers
export const addLogs = (a, b) => { const m = Math.max(a, b); return m + Math.log1p(Math.exp(Math.min(a, b) - m)); };

/** {called: ["A"], state: "called" | "none" | "unknown", lists: {A: {score, share, places, readable, mutant, called, enough}}}. places: 31-letter windows read. */
export function ownCall(panel, counts, windows) {
  const m = panel.marks, out = {};
  for (const [name, list] of Object.entries(m.lists)) {
    const sums = new Float64Array(SHARES.length), here = new Float64Array(SHARES.length), hit = new Set(); let last = -1, readable = 0, mutant = 0, reads = 0, visible = 0;
    const flush = () => { for (let j = 0; j < here.length; j++) { sums[j] += Math.min(here[j], CAP); here[j] = 0; } };
    for (const [i, place] of list) {
      const [u, k] = m.at[i].map(a => a.reduce((s, x) => s + counts[x], 0)), n = u + k, v = m.v[i], q = m.q[i]; if (!n) continue;
      if (place !== last) { flush(); last = place; }
      readable++; reads += k; if (k) { mutant++; hit.add(place); } visible += 1 - (1 - SEE * v * q) ** n;
      const odd = Math.log(ODD) + lgamma(k + 1) + lgamma(u + 1) - lgamma(n + 2), base = addLogs(Math.log1p(-ODD) + k * Math.log(ERROR) + u * Math.log1p(-ERROR), odd);
      SHARES.forEach((f, j) => { const p = Math.min(ERROR + f * v, 0.999); here[j] += Math.min(addLogs(Math.log(q) + addLogs(Math.log1p(-ODD) + k * Math.log(p) + u * Math.log1p(-p), odd), Math.log1p(-q) + base) - base, CAP); });
    }
    flush(); const score = readable ? Math.max(...sums) : 0;
    out[name] = { score, places: hit.size, readable, mutant, share: USUAL[name] ? Math.min(1e6 * reads / Math.max(windows, 1) / USUAL[name], 1) : null, called: score >= (NEEDED[name] ?? 14) && hit.size >= PLACES, enough: visible >= ENOUGH };
  }
  const called = Object.keys(out).filter(x => x !== SHARED && !PAIR.includes(x) && !x.includes("with") && out[x].called);
  // B and MCA205: all marks of a line say whether one of the two is there; the marks that tell them apart say which, if one speaks clearly louder. Never both.
  const mine = x => out[x]?.score ?? 0, there = PAIR.filter(x => out[withShared(x)]?.called);
  const sure = there.filter(x => { const y = PAIR.find(z => z !== x); return out[x].places >= PLACES && mine(x) >= Math.max(OWN, mine(y) + APART, 2 * mine(y)); });
  called.push(...(sure.length ? sure : there.length || out[SHARED]?.called ? [SHARED] : [])); called.sort();
  return { called, lists: out, state: called.length ? "called" : TUMORS.every(t => out[t]?.enough) ? "none" : "unknown" };
}

/** mc38id's name -> ours. Its other lines (EL4, ID8, TC1, TRAMPC2, the unconfirmed group) are not known to our marks. */
export const SAME = { "MC38-A": "A", "MC38-B": "B", "MC38-C": "C", "MC38-D": "D", "B/MCA205-shared": SHARED, LL2: "LLC", B16F10: "B16", PAN02: "Pan02", "4T1": "4T1", CT26: "CT26", MCA205: "MCA205" };
const fits = (a, b) => a === b || (a === SHARED && PAIR.includes(b)) || (b === SHARED && PAIR.includes(a));

/** Our answer with mc38id's beside it. mc38id never adds a name to our answer; where the two contradict each other no name is given.
 *  kind: tumor (A to D), pair (B or MCA205), line, mixture, possible, none, unknown or disagree.
 *  maybe: LLC, if only our marks see it. In the test they saw it in Hepa1-6 and in one 4T1 sample too, so alone they are not enough.
 *  second: agrees (the same names), fits (one of the two says only "B or MCA205"), partly (one of them names more), silent (too few marks),
 *  nothing (finds none), unaware (does not know the line), names (only mc38id names something) or differs. */
export function together(mine, call) {
  const theirs = call.calls.map(c => c.lab), known = theirs.map(x => SAME[x]).filter(Boolean), empty = call.verdict === "none_detected" ? "nothing" : "silent";
  if (!mine.called.length) {
    if (known.length) return mine.state === "none" ? { kind: "disagree", names: [], maybe: [], second: "differs" } : { kind: "unknown", names: [], maybe: [], second: "names" };
    if (theirs.length) return mine.state === "none" ? { kind: "line", names: theirs, maybe: [], by: "mc38id", second: "names" } : { kind: "unknown", names: [], maybe: [], second: "names" };
    return { kind: mine.state === "none" ? "none" : "unknown", names: [], maybe: [], second: (call.verdict === "none_detected") === (mine.state === "none") ? "agrees" : empty };
  }
  const maybe = mine.called.filter(x => x === "LLC" && !known.includes(x)), a = mine.called.filter(x => !maybe.includes(x)), differs = { kind: "disagree", names: [], maybe: [], second: "differs" };
  if (!a.length) return theirs.length ? differs : { kind: "possible", names: [], maybe, second: empty };
  const kind = a.length > 1 ? "mixture" : TUMORS.includes(a[0]) ? "tumor" : a[0] === SHARED ? "pair" : "line";
  if (!theirs.length) return { kind, names: a, maybe, second: a.every(x => !Object.values(SAME).includes(x)) ? "unaware" : empty };
  const crossed = (p, q) => PAIR.some((x, i) => { const y = PAIR[1 - i]; return p.includes(x) && !p.includes(y) && q.includes(y) && !q.includes(x) && !q.includes(SHARED); });      // one says B, the other MCA205
  const onlyOurs = a.some(x => Object.values(SAME).includes(x) && !known.some(y => fits(x, y))), onlyTheirs = known.some(x => !a.some(y => fits(x, y)));
  if (crossed(a, known) || !known.some(x => a.some(y => fits(x, y))) || (onlyOurs && onlyTheirs)) return differs;
  const all = a.every(x => known.some(y => fits(x, y))) && theirs.every(x => SAME[x] && a.some(y => fits(SAME[x], y)));
  return { kind, names: a, maybe, second: !all ? "partly" : a.length === known.length && a.every(x => known.includes(x)) ? "agrees" : "fits" };
}

const CLASS = { A: "A_T", B: "Bp", C: "C", D: "Q" };
/** Why "not found" is not said for any target, or null. It needs one MC38 tumor, named by us and not doubted by mc38id, and whole files. */
export function doubt(answer, call, partial) {
  if (answer.kind !== "tumor") return "no single MC38 tumor was named";
  if (answer.maybe.length) return "another cell line may be in the sample";
  if (!["agrees", "silent"].includes(answer.second)) return "the two methods do not name exactly the same";
  if (call.traces.some(x => !fits(SAME[x.split(":")[0]] ?? "", answer.names[0]))) return "there are traces of another tumor or line";
  return partial ? "only part of the files was read" : null;
}

/** A read pair can show both letters of a target. Such pairs are left out of the count; if they outnumber those with the mutation, it is not called present. */
const contradicted = t => t.answer === "present" && t.both > t.alt ? { ...t, answer: "unknown", reason: "more read pairs show both letters than the mutation alone" } : t;

/** partial: a file was not read to its end. */
export function report(counter, { partial = false } = {}) {
  const n = siteCounts(counter.panel, counter.counts), call = classify(counter.panel, n), mine = ownCall(counter.panel, counter.counts, counter.places), answer = together(mine, call), why = doubt(answer, call, partial);
  const targets = targetReport(counter.panel, n, answer.kind === "tumor" ? CLASS[answer.names[0]] : null, t => counter.targetPairs(t)).map((t, i) => ({ ...t, both: counter.targetPairs(i)[2] })).map(t => t.answer !== "absent" ? contradicted(t)
    : why ? { ...t, answer: "unknown", reason: why } : t.alt ? { ...t, answer: "unknown", reason: "one read pair shows it, which can be a reading error" }
    : t.both ? { ...t, answer: "unknown", reason: "a read pair shows both letters, with and without the mutation" } : t);
  return { reads: counter.reads, call, mine, answer, targets };
}
