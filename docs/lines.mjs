// The ten-line check of the checker page, for its tests.
//   node lines.mjs rules CASES.json   [[count of each word]] -> the answers of the rule
//   node lines.mjs files JOBS.json    [{files, kind, single, limit}] through worker.js, as the page does -> its results, with the counts of the ten lines
//   node lines.mjs page JOBS.json     the same, and then the text that the page shows for each result. lost: without the file of the ten lines
//   node lines.mjs beside CASES.json  [{answer, calls, names}] -> how the two checks stand beside each other
import fs from "node:fs"; import path from "node:path";
const here = import.meta.dirname, C = [here + "/checker/", here + "/../lookup/checker/"].find(d => fs.existsSync(d + "lines.js")), read = f => fs.readFileSync(C + "panel/" + f, "utf8"), [mode, arg] = process.argv.slice(2), jobs = JSON.parse(fs.readFileSync(arg, "utf8")), out = [];
const { LinePanel, LineCounter, lineCall, beside } = await import(C + "lines.js"), text = read("mouse_lines.json");
if (mode === "rules") { const panel = new LinePanel(text); for (const c of jobs) out.push(lineCall(panel, c)); }
else if (mode === "beside") { const known = [...new Set(new LinePanel(text).lines.map(l => l.group))]; for (const c of jobs) out.push(beside({ maybe: [], names: [], ...c.answer }, { calls: (c.calls ?? []).map(lab => ({ lab })) }, { names: c.names, known })); }
else {
  let last, counter; globalThis.onmessage = null; globalThis.postMessage = d => { if (d.result || d.error) last = d; };
  const open = LineCounter.prototype.open; LineCounter.prototype.open = function (...x) { counter = this; return open.apply(this, x); };
  await import(C + "worker.js"); await globalThis.onmessage({ data: { panel: ["sites", "kmers", "strains", "lineorigin_marks"].map(f => read(f + ".tsv")), lines: text } });
  const show = mode === "page" && await drawn();
  for (const j of jobs) {
    last = counter = undefined; const files = j.files.map(f => new File([fs.readFileSync(f)], path.basename(f)));
    await globalThis.onmessage({ data: { files, kind: j.kind ?? "bulk", single: j.single ?? false, limit: j.limit } }); out.push({ ...last, counts: counter && [...counter.beside.counts], ...(show ? { text: show(last.result) } : {}) });
  }
}
/** page.js with a page that only keeps texts. Returns what it writes for a result. */
async function drawn() {
  const node = () => ({ kids: [], style: {}, dataset: {}, classList: { add() {}, remove() {} }, append(...k) { this.kids.push(...k); }, replaceChildren(...k) { this.kids = k; }, scrollIntoView() {} }), all = {}, words = n => typeof n === "string" ? n : (n.textContent ?? "") + n.kids.map(words).join(" ");
  const old = globalThis.postMessage; let worker; globalThis.document = { getElementById: id => all[id] ??= node(), createElement: node, body: node() }; globalThis.addEventListener = () => {}; globalThis.Worker = class { constructor() { worker = this; } postMessage() {} };
  globalThis.fetch = async f => ({ ok: true, text: async () => fs.readFileSync(path.resolve(C, f), "utf8") }); await import(C + "page.js"); while (!worker) await new Promise(r => setTimeout(r, 5)); globalThis.postMessage = old;
  return result => { worker.onmessage({ data: { result } }); return all.result.kids.map(words).join("\n"); };
}
fs.writeSync(1, JSON.stringify(out) + "\n");
