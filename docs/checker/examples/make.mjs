// Makes the example files of the checker page from public reads. It needs fastq-dump of the SRA toolkit 3 and gzip:
//   fastq-dump -X 2000000 -Z -I --split-spot SRR30043282 | node make.mjs bulk
//   fastq-dump -X 200000 -Z -I --split-spot SRR19654320 | node make.mjs cells
//   fastq-dump -X 1000000 -Z -I --split-spot ERR1422175 | node make.mjs dna
// bulk: of the first 2 million read pairs, every pair that touches a mark or target of the page, and one in 100 of the others. cells: the barcode read and the gene read of the first 200,000 spots, all of them. dna: as bulk, of the first million.
// Read names are replaced by numbers and all quality letters by I, to keep the files small. The page does not look at quality.
import fs from "node:fs"; import path from "node:path"; import { execFileSync } from "node:child_process"; import { Panel, Counter } from "../core.js";
const here = import.meta.dirname, kind = process.argv[2], panel = new Panel(...["sites", "kmers", "strains", "lineorigin_marks"].map(f => fs.readFileSync(path.join(here, "../panel", f + ".tsv"), "utf8")));
const names = { bulk: ["example_bulk_R1.fastq", "example_bulk_R2.fastq"], cells: ["example_cells_S1_L001_R1_001.fastq", "example_cells_S1_L001_R2_001.fastq"], dna: ["example_dna_R1.fastq", "example_dna_R2.fastq"] }[kind], out = names.map(() => []);
const probe = new Counter(panel); let hits = 0; probe.counts = new Proxy({}, { get: () => 0, set: () => { hits++; return true; } });      // only asks whether a read holds a word of the panel
const touches = s => { hits = 0; probe.read(s, 0, 0, 0, s.length); return hits > 0; };
let rest = Buffer.alloc(0), spot = [], last = null, n = 0, kept = 0;
const take = () => {
  if (!spot.length) return; n++;
  const two = kind !== "cells" ? spot : spot.filter(s => s.length > 20); if (two.length !== 2) throw new Error("not two reads in spot " + last);
  if (kind !== "cells" && n % 100 && !two.some(touches)) return;
  kept++; two.forEach((s, i) => out[i].push(`@example.${kept} ${i + 1}:N:0\n${s.toString("latin1")}\n+\n${"I".repeat(s.length)}\n`));
};
for await (const x of process.stdin) {
  const b = Buffer.concat([rest, x]); let from = 0;
  for (;;) { const p = [from]; for (let i = 0; i < 4; i++) { const e = b.indexOf(10, p.at(-1)); if (e < 0) break; p.push(e + 1); } if (p.length < 5) break;
    const id = b.toString("latin1", from, p[1]).split(/[. ]/)[1]; if (id !== last) { take(); spot = []; last = id; }
    spot.push(Buffer.from(b.subarray(p[1], p[2] - 1))); from = p[4]; }
  rest = b.subarray(from);
}
take(); names.forEach((f, i) => { fs.writeFileSync(path.join(here, f), out[i].join("")); execFileSync("gzip", ["-9", "-n", "-f", path.join(here, f)]); }); console.log(kind, n, "spots read,", kept, "kept");
