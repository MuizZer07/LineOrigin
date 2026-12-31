// Reads the files on the visitor's computer. The page fetches the panel and hands it over; this worker sends nothing anywhere.
import { Panel, Counter, countFile, report, pairFiles, firstLine } from "./core.js";
import { CellCounter, ShortOnly, SPOTS, peek, geneFiles, looksLikeCells, oneFileWillDo, cellReport } from "./cells.js";
import { SPOTS as DNA_SPOTS, SpotCounter, dnaReport, samePairs, sets } from "./dna.js";
import { LinePanel, LineCounter, lineReport } from "./lines.js";

async function* chunks(file) {
  const r = file.stream().getReader();
  try { for (;;) { const { done, value } = await r.read(); if (cancelled) throw new Cancelled(); if (done) return; yield value; } } finally { r.cancel().catch(() => {}); }
}

/** Single cells and spatial data: only the files with the gene reads, and 2 million spots in all, as in both tests. The rule is the same; the page words the answer by the kind. */
async function cells(list, spatial) {
  const heads = await Promise.all(list.map(async f => ({ name: f.name, ...peek(new Uint8Array(await f.slice(0, 262144).arrayBuffer())) }))), { read, others, skipped } = geneFiles(heads);
  const counter = new CellCounter(panel), files = [], total = read.reduce((s, i) => s + list[i].size, 0); let before = 0, told = 0;
  for (const [k, i] of read.entries()) {
    const left = SPOTS - counter.reads; if (left <= 0) { skipped.push({ file: i, why: "enough" }); continue; }
    const progress = b => { const now = Date.now(); if (now - told > 150) { told = now; postMessage({ progress: Math.min(1, Math.max(counter.reads / SPOTS, (before + b) / total)), reads: counter.reads }); } };
    try { files.push({ name: list[i].name, ...await countFile(counter, chunks(list[i]), { limit: left, progress, group: i }) }); oneFileWillDo(counter, others[k]); }
    catch (e) { if (!(e instanceof Cancelled)) e.message = `${list[i].name}: ${e.message}`; throw e; }
    before += list[i].size;
  }
  for (const x of skipped) if (x.why === "short") {
    try { await countFile(new ShortOnly(panel), chunks(list[x.file]), { limit: SPOTS }); } catch (e) { if (!(e instanceof Cancelled)) e.message = `${list[x.file].name}: ${e.message}`; throw e; }
  }
  postMessage({ result: { ...cellReport(counter), spatial, files, skipped: skipped.map(x => ({ name: list[x.file].name, why: x.why })) } });
}

/** DNA: a million spots in all, both reads of each, as in the test. */
async function dna(list, single) {
  const heads = await Promise.all(list.map(async f => ({ name: f.name, ...peek(new Uint8Array(await f.slice(0, 262144).arrayBuffer())) }))), group = pairFiles(heads, single), all = sets(list.map(f => f.name), group);
  const counter = new SpotCounter(panel), files = [], skipped = []; let spots = 0, told = 0;
  for (const set of all) {
    const left = DNA_SPOTS - spots; if (left <= 0) { skipped.push(...set); continue; }
    const seen = [];
    for (const [k, i] of set.entries()) {
      const twice = !single && set.length === 1 && heads[i].twice, limit = twice ? 2 * left : left, before = counter.reads, progress = () => { const now = Date.now(); if (now - told > 150) { told = now; postMessage({ progress: Math.min(1, (spots + ((k + (counter.reads - before) / limit) / set.length) * left) / DNA_SPOTS), reads: counter.reads }); } };
      counter.twice = twice;
      try { const r = await countFile(counter, chunks(list[i]), { limit, progress, group: group[i] }); files.push({ name: list[i].name, twice, ...r }); seen.push({ name: list[i].name, reads: twice ? r.reads / 2 : r.reads, sum: counter.sum }); }
      catch (e) { if (!(e instanceof Cancelled)) e.message = `${list[i].name}: ${e.message}`; throw e; }
    }
    samePairs(seen); spots += seen[0].reads;
  }
  postMessage({ result: { ...dnaReport(counter), files, skipped: skipped.map(i => ({ name: list[i].name, why: "enough" })) } });
}

let panel = null, lines = null, cancelled = false;
class Cancelled extends Error {}
onmessage = async ({ data }) => {
  if (data.panel) { panel = new Panel(...data.panel); try { lines = data.lines ? new LinePanel(data.lines) : null; } catch { lines = null; } /* the check for MC38 works without it */ postMessage({ ready: true }); return; }
  if (data.cancel) { cancelled = true; return; }
  cancelled = false;
  try {
    if (data.kind === "cells" || data.kind === "spatial") return await cells(data.files, data.kind === "spatial");
    if (data.kind === "dna") return await dna(data.files, data.single);
    const counter = lines ? new LineCounter(panel, lines) : new Counter(panel), total = data.files.reduce((s, f) => s + f.size, 0), files = [];
    const heads = await Promise.all(data.files.map(async f => { const b = new Uint8Array(await f.slice(0, 262144).arrayBuffer()); return { name: f.name, header: firstLine(b), length: peek(b).length }; })), group = pairFiles(heads, data.single);
    let before = 0, told = 0;
    for (const [i, file] of data.files.entries()) {
      try {
        const progress = b => { const now = Date.now(); if (now - told > 150) { told = now; postMessage({ progress: (before + b) / total, reads: counter.reads }); } };
        files.push({ name: file.name, ...await countFile(counter, chunks(file), { limit: data.limit ?? Infinity, progress, group: group[i] }) });
      } catch (e) { if (!(e instanceof Cancelled)) e.message = `${file.name}: ${e.message}`; throw e; }
      before += file.size;
    }
    const result = report(counter, { partial: files.some(f => f.partial) }), single = looksLikeCells(heads);
    let ten = null; if (lines && !single) try { ten = lineReport(counter, result.answer, result.call); } catch { ten = null; }      // the answer for MC38 stands without it
    postMessage({ result: { ...result, files, looksLikeCells: single, ...(ten ? { lines: ten } : {}) } });
  } catch (e) { postMessage(e instanceof Cancelled ? { cancelled: true } : { error: e.message }); }
};
