// Reads the files on the visitor's computer. The page fetches the panel and hands it over; this worker sends nothing anywhere.
import { Panel, Counter, countFile, report, pairFiles, firstLine } from "./core.js";

async function* chunks(file) {
  const r = file.stream().getReader();
  try { for (;;) { const { done, value } = await r.read(); if (cancelled) throw new Cancelled(); if (done) return; yield value; } } finally { r.cancel().catch(() => {}); }
}

let panel = null, cancelled = false;
class Cancelled extends Error {}
onmessage = async ({ data }) => {
  if (data.panel) { panel = new Panel(...data.panel); postMessage({ ready: true }); return; }
  if (data.cancel) { cancelled = true; return; }
  cancelled = false;
  try {
    const counter = new Counter(panel), total = data.files.reduce((s, f) => s + f.size, 0), files = [];
    const heads = await Promise.all(data.files.map(async f => ({ name: f.name, header: firstLine(new Uint8Array(await f.slice(0, 262144).arrayBuffer())) }))), group = pairFiles(heads, data.single);
    let before = 0, told = 0;
    for (const [i, file] of data.files.entries()) {
      try {
        const progress = b => { const now = Date.now(); if (now - told > 150) { told = now; postMessage({ progress: (before + b) / total, reads: counter.reads }); } };
        files.push({ name: file.name, ...await countFile(counter, chunks(file), { limit: data.limit ?? Infinity, progress, group: group[i] }) });
      } catch (e) { if (!(e instanceof Cancelled)) e.message = `${file.name}: ${e.message}`; throw e; }
      before += file.size;
    }
    postMessage({ result: { ...report(counter, { partial: files.some(f => f.partial) }), files } });
  } catch (e) { postMessage(e instanceof Cancelled ? { cancelled: true } : { error: e.message }); }
};
