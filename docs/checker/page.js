import { needed } from "./core.js";
// The page around worker.js. It loads the panel once; after that nothing is requested, unless you choose an example, and the files are never sent.
const $ = id => document.getElementById(id), QUICK = 2e6;
const el = (tag, cls, ...kids) => { const e = document.createElement(tag); if (cls) e.className = cls; e.append(...kids); return e; };
const LINES = { LLC: "Lewis lung carcinoma (LLC)", LL2: "Lewis lung carcinoma (LLC)", B16: "B16-F10 melanoma", B16F10: "B16-F10 melanoma", Pan02: "Pan02 pancreatic cells", PAN02: "Pan02 pancreatic cells", EMT6: "EMT6 breast carcinoma", EL4: "EL4 lymphoma", ID8: "ID8 ovarian cells", TC1: "TC-1 lung cells", TRAMPC2: "TRAMP-C2 prostate cells",
  CT26: "CT26 colon carcinoma", "4T1": "4T1 breast carcinoma", MCA205: "MCA205 fibrosarcoma", "B/MCA205": "tumor B or MCA205", "B/MCA205-shared": "tumor B or MCA205", "unconfirmed-E": "an unconfirmed fifth group" };
/** The ten lines of lines.js, only for bulk RNA. */
const TEN = { B16: "B16 melanoma", LLC: "Lewis lung carcinoma (LLC)", E0771: "E0771 breast carcinoma", "Hepa1-6": "Hepa1-6 liver carcinoma", MB49: "MB49 bladder carcinoma", CT26: "CT26 colon carcinoma", "4T1": "4T1 breast carcinoma or a relative of it", Pan02: "Pan02 pancreatic cells", RENCA: "RENCA kidney carcinoma", EMT6: "EMT6 breast carcinoma" };
const number = n => n.toLocaleString("en-US"), nameOf = x => { const t = /^(?:MC38-)?([A-D])$/.exec(x)?.[1]; return t ? "tumor " + t : LINES[x] ?? x; };
const LLC = "Our marks for LLC are not enough by themselves: in our test they also named Hepa1-6 liver cells (294 of 400 times with few reads) and one 4T1 sample.";
/** The example files, and what to look at in their answer. The answers are fixed by test_checker_cells.py. */
const EXAMPLES = {
  bulk: { files: ["example_bulk_R1.fastq.gz", "example_bulk_R2.fastq.gz"], title: "Example: bulk RNA of an MC38 tumor", run: "SRR30043282", study: "PRJNA1142004",
    made: "To keep the files small, they hold only the read pairs of the first 2 million that touch a mark or target of this page, and one in 100 of the others. In your own files most reads touch no mark.",
    steps: ["The headline names the tumor: A. The line below says how strong its marks are.", "The second opinion, mc38id, has its own marks and its own rule. Here it agrees.", "In the first table only the bar of tumor A passes the dashed line. The other tumors stay near 0.",
      "The targets: the Adpgk mutation is in these reads. That of Rpl18 is not found, although about 200 read pairs cover the place: stocks of tumor A differ. For others the page says “cannot be told”, as too few reads cover them."] },
  cells: { files: ["example_cells_S1_L001_R1_001.fastq.gz", "example_cells_S1_L001_R2_001.fastq.gz"], title: "Example: single cells of an MC38 tumor", run: "SRR19654320", study: "PRJNA849218",
    made: "The files hold the barcode read and the gene read of the first 200,000 spots; the index read is left out. Your own files hold many more; the page stops after 2 million.",
    steps: ["The headline names the tumor: C, the rarer one with Kras G13R.", "The second opinion, mc38id, cannot tell. That is usual here: its standard rule needs 8 reads at a place, and single-cell reads are spread thin. It is not a contradiction.", "In the table tumor C has 33 of 62 marks mutated, the others almost none.",
      "At the end the page says which file it read. Read 1 holds only cell barcodes, so it was left out."] },
  dna: { files: ["example_dna_R1.fastq.gz", "example_dna_R2.fastq.gz"], title: "Example: exome of MC38 cells", run: "ERR1422175", study: "PRJEB12925",
    made: "To keep the files small, they hold only the read pairs of the first million that touch a mark of this page, and one in 100 of the others.",
    steps: ["The headline names the tumor: A. About a third of its readable marks are mutated.", "In DNA not every mark can show: a cell usually has a second, normal copy of the gene, and a million read pairs cover each place only once or twice.",
      "The second opinion, mc38id, cannot tell. Its standard rule needs 8 reads at a place.", "In the table the other tumors have almost no mutated marks."] } };
let example = null, loading = null, worker, studies = {}, texts, ten, stopped = false, early = null, broken = false;

async function load() {
  const get = async f => { const r = await fetch(f); if (!r.ok) throw new Error(f); return r.text(); };
  try {
    texts = await Promise.all(["panel/sites.tsv", "panel/kmers.tsv", "panel/strains.tsv", "panel/lineorigin_marks.tsv"].map(get)); ten = await get("panel/mouse_lines.json").catch(() => null);      // the check for MC38 works without it
   
    $("version").textContent = "mc38id marker panel: " + (await get("panel/VERSION")).trim();
  } catch { broken = true; early = null; fail("The marker panel could not be loaded. Please reload the page."); $("files").disabled = true; return; }
  start();
  try {
    const [head, ...rows] = (await get("../table.tsv")).trim().split("\n").map(l => l.split("\t")), at = head.indexOf("tumor");
    for (const r of rows) studies[r[at]] = (studies[r[at]] ?? 0) + 1;
  } catch { /* the answer works without the number of studies */ }
}
/** While something is read, the kind of data cannot be changed: the answer belongs to the kind it was read as. */
function busy(on) { $("busy").hidden = !on; for (const k of ["bulk", "cells", "spatial", "dna"]) $(k).disabled = on; }
function start() {
  worker = new Worker("worker.js", { type: "module" }); worker.onmessage = ({ data }) => told(data);
  worker.onerror = () => fail("The checker stopped unexpectedly. Please reload the page and try again.");
  worker.postMessage({ panel: texts, lines: ten });
  if (early) { const files = early; early = null; busy(false); check(files); }
}
function told(d) {
  if (d.ready) { $("files").disabled = $("try-bulk").disabled = $("try-cells").disabled = $("try-dna").disabled = false; document.body.dataset.ready = "yes"; return; }
  if (d.progress !== undefined) { if (stopped) return; $("bar").value = d.progress; $("state").textContent = `Reading: ${Math.round(100 * d.progress)} %, ${number(d.reads)} reads so far`; return; }
  busy(false); $("files").value = "";
  if (d.cancelled || stopped) return fail("Stopped. Nothing was checked.");
  if (d.error) fail(d.error); else { show(d.result); tour(); }
}
function fail(m) { $("tour").hidden = true; busy(false); $("error").textContent = m; $("error").hidden = false; }

/** Fetches the example files from this site and reads them as if you had chosen them. */
async function tryExample(name) {
  if (broken || !$("busy").hidden) return;
  $(name).click(); $("tour").hidden = $("result").hidden = $("error").hidden = true; busy(true); $("bar").removeAttribute("value"); $("state").textContent = "Loading the example files…"; stopped = false;
  const mine = loading = new AbortController(), get = async f => { const r = await fetch("examples/" + f, { signal: mine.signal }); if (!r.ok) throw new Error(f); return new File([await r.blob()], f, { lastModified: 0 }); };
  let files; try { files = await Promise.all(EXAMPLES[name].files.map(get)); } catch { return mine.signal.aborted ? undefined : fail("The example files could not be loaded. Please try again."); } finally { if (loading === mine) loading = null; }
  if (mine.signal.aborted) return;
  busy(false); check(files, name);
}
function tour() {
  const x = EXAMPLES[example]; $("tour").hidden = !x; if (!x) return;
  const steps = el("ol"); for (const s of x.steps) steps.append(el("li", "", s));
  $("tour").replaceChildren(el("h3", "", x.title), steps, el("p", "soft", x.made + " The reads are public: run " + x.run + " of ", Object.assign(el("a", "", x.study), { href: "../#" + x.study }), "."));
  $("tour").firstChild.style.marginTop = 0; $("tour").scrollIntoView({ block: "start" });
}

function check(list, name = null) {
  const files = [...list]; if (!files.length || broken || !$("busy").hidden) return;
  if (!worker) { early = files; $("error").hidden = $("result").hidden = true; busy(true); $("bar").value = 0; $("state").textContent = "The page is still loading. It starts with your files by itself."; return; }
  example = name; $("error").hidden = $("result").hidden = $("tour").hidden = true;
  if (new Set(files.map(f => f.name + "/" + f.size + "/" + f.lastModified)).size < files.length) return fail("The same file was chosen twice.");
  stopped = false; busy(true); $("bar").value = 0; $("state").textContent = "Reading…";
  worker.postMessage({ files, kind: name ?? ["cells", "spatial", "dna"].find(k => $(k).checked) ?? "bulk", single: $("single").checked, limit: $("quick").checked ? QUICK : undefined });
}

const list = a => a.length < 2 ? a.join("") : a.slice(0, -1).join(", ") + " and " + a.at(-1);
const theirs = ({ verdict: v, calls }) => v === "insufficient_coverage" ? "cannot tell, too few marks can be read" : v === "none_detected" ? "no tumor and no other line found" : list(calls.map(c => nameOf(c.lab) + (c.low ? " (weak marks)" : "")));

/** [headline, explanation, letter for the colour] */
function verdict({ answer: a, mine, call }) {
  const share = t => { const f = mine.lists[t].share; return f >= 0.8 ? "about as strong as in a pure sample" : f < 0.01 ? "less than 1 % as strong as in a pure sample" : `roughly ${Math.round(100 * f)} % as strong as in a pure sample`; };
  const t = a.names[0], also = a.maybe.length ? " Possibly also " + nameOf("LLC") + ". " + LLC : "";
  if (a.kind === "unknown") return ["Cannot be told", a.second === "names" ? `Our marks are too few to name anything. mc38id alone names ${theirs(call)}: take that as a hint, and read more of the sample if you can.` : "Too few marks can be read to say anything about the four tumors. More reads may help."];
  if (a.kind === "none") return ["No MC38 tumor found", "No pattern of MC38 marks passed our rule in these reads. That does not rule a tumor out: in our test one sample of tumor A was missed even where a fifth of the reads came from it. The sample may also be another cell line, or tissue with few tumor cells."];
  if (a.kind === "disagree") return ["The two methods disagree", "Please do not rely on either answer. Look at the numbers below, and read more of the sample if you can."];
  if (a.kind === "possible") return ["Possibly " + nameOf("LLC"), LLC + " None of the four MC38 tumors was named."];
  if (a.by) return ["mc38id names " + list(a.names.map(nameOf)), "Our marks name none of the four MC38 tumors. They do not know " + (a.names.length > 1 ? "these lines" : "this line") + ", so the answer rests on mc38id alone."];
  if (a.kind === "line") return ["Not MC38: " + nameOf(t), `These reads carry the marks of this cell line, ${share(t)}.` + (t === "MCA205" ? " MCA205 shares many mutations with tumor B; the marks that tell them apart point to MCA205." : "") + also];
  if (a.kind === "mixture") return ["More than one: " + list(a.names.map(nameOf)), a.names.map(x => `${nameOf(x).replace(/^t/, "T")}: marks ${share(x)}.`).join(" ") + also];
  if (a.kind === "pair") return ["Tumor B or MCA205", `These two share many mutations, and the marks that tell them apart did not decide. The shared marks are ${share(t)}.` + also];
  return ["Tumor " + t, `These reads carry the marks of MC38 tumor ${t}, ${share(t)}.` + also, t];
}

/** The same for single cells. Its texts say only what the test on single cells showed. */
function cellVerdict({ answer: a, mine, call }) {
  const strong = t => { const f = mine.lists[t].share; return f >= 0.8 ? "about as strong as in a pure bulk sample" : `roughly ${Math.max(1, Math.round(100 * f))} % as strong as in a pure bulk sample`; };
  const t = a.names[0], also = a.maybe.length ? " Possibly also " + nameOf("LLC") + ". " + LLC : "", d = a.names.includes("D") ? " Tumor D was not part of the test on single cells." : "";
  const faint = a.traces.length ? ` There are faint signs of ${list(a.traces.map(nameOf))}, too weak to be named: such signs gave wrong names in our first test.` : "";
  if (a.kind === "not read") return ["Cannot be told", `Only ${number(a.readable)} mark${a.readable === 1 ? "" : "s"} of the four tumors can be read here. That is too few to say anything. It is usual for kits that read probes instead of the RNA itself, and for files that do not hold gene reads.`];
  if (a.kind === "unknown") return ["Cannot be told", (a.traces.length ? "No tumor is clear enough to be named." + faint : "Our marks do not name anything.") + (call.calls.length ? ` mc38id alone names ${theirs(call)}: take that as a hint only.` : "")];
  if (a.kind === "none") return ["No MC38 tumor seen", "No pattern of MC38 marks passed our rule in these reads. That does not rule a tumor out: samples sorted for immune cells often hold too few tumor cells. If you have an unsorted sample of the same tumor, try that."];
  if (a.kind === "disagree") return ["The two methods disagree", "Please do not rely on either answer. Look at the numbers below, and try another sample of the same tumor if you can."];
  if (a.kind === "possible") return ["Possibly " + nameOf("LLC"), LLC + " None of the four MC38 tumors was named." + faint];
  if (a.kind === "line") return ["Not MC38: " + nameOf(t), `These reads carry the marks of this cell line, ${strong(t)}.` + (t === "MCA205" ? " MCA205 shares many mutations with tumor B. Telling the two apart was not tested on single cells." : "") + also + faint];
  if (a.kind === "mixture") return ["More than one: " + list(a.names.map(nameOf)), a.names.map(x => `${nameOf(x).replace(/^t/, "T")}: marks ${strong(x)}.`).join(" ") + " Mixtures were not tested on single cells." + d + also + faint];
  if (a.kind === "pair") return ["Tumor B or MCA205", `These two share many mutations, and the marks that tell them apart did not decide. The shared marks are ${strong(t)}.` + also + faint];
  return ["Tumor " + t, `These reads carry the marks of MC38 tumor ${t}, ${strong(t)}.` + (t === "B" ? " Tumor B shares many mutations with MCA205, and telling the two apart was not tested on single cells." : "") + d + also + faint, t];
}

/** The same for spatial data. The rule is that for single cells; the texts say only what the test on slides showed. */
function spatialVerdict({ answer: a, mine, call }) {
  const strong = t => { const f = mine.lists[t].share; return f >= 0.8 ? "about as strong as in a pure bulk sample" : `roughly ${Math.max(1, Math.round(100 * f))} % as strong as in a pure bulk sample`; };
  const llc = "Our marks for LLC are not specific: in our test on slides they also came up in E0771 breast cancer and in GL261 glioma.", t = a.names[0], also = a.maybe.length ? " Possibly also " + nameOf("LLC") + ". " + llc : "", untested = a.names.filter(x => "BCD".includes(x));
  const faint = a.traces.length ? ` There are faint signs of ${list(a.traces.map(nameOf))}, too weak to be named.` : "", not = untested.length ? ` Our test had no slide of ${list(untested.map(nameOf))}: take this as a hint, not as a tested answer.` : "", whole = " This is one answer for the whole slide; it does not say where on it the tumor lies.";
  if (a.kind === "not read") return ["Cannot be told", `Only ${number(a.readable)} mark${a.readable === 1 ? "" : "s"} of the four tumors can be read here, or almost none of one of them. That is too few to say anything. It is usual for kits with probes, which read the probe and not the RNA of the tumor.`];
  if (a.kind === "unknown") return ["Cannot be told", (a.traces.length ? "No tumor is clear enough to be named." + faint : "Our marks do not name anything, and there are too few of them to say that nothing is there.") + (call.calls.length ? ` mc38id alone names ${theirs(call)}: take that as a hint only.` : "")];
  if (a.kind === "none") return ["No MC38 tumor seen", "No pattern of MC38 marks passed our rule in these reads. That does not rule a tumor out: a slide can hold little tumor, and that was not tested."];
  if (a.kind === "disagree") return ["The two methods disagree", "Please do not rely on either answer. Look at the numbers below, and try another slide of the same tumor if you can."];
  if (a.kind === "possible") return ["Possibly " + nameOf("LLC"), llc + " None of the four MC38 tumors was named." + faint];
  if (a.kind === "line") return ["Not MC38: " + nameOf(t), `These reads carry the marks of this cell line, ${strong(t)}.` + (t === "MCA205" ? " MCA205 shares many mutations with tumor B. Only one slide of it was in our test." : "") + also + faint + whole];
  if (a.kind === "mixture") return ["More than one: " + list(a.names.map(nameOf)), a.names.map(x => `${nameOf(x).replace(/^t/, "T")}: marks ${strong(x)}.`).join(" ") + " Mixtures were not tested on slides." + not + also + faint + whole];
  if (a.kind === "pair") return ["Tumor B or MCA205", `These two share many mutations, and the marks that tell them apart did not decide. The shared marks are ${strong(t)}. Our test had no slide of tumor B.` + also + faint + whole];
  return ["Tumor " + t, `These reads carry the marks of MC38 tumor ${t}, ${strong(t)}.` + not + also + faint + whole, t];
}

/** The same for DNA. In place of a strength it says how many marks are mutated. */
function dnaVerdict({ answer: a, mine, call }) {
  const seen = t => { const l = mine.lists[t]; return `${number(l.mutant)} of ${number(l.readable)} readable marks are mutated`; };
  const t = a.names[0], also = a.maybe.length ? " Possibly also " + nameOf("LLC") + ". Our marks for LLC are not specific: in our test on DNA they also came up in a glioma line (GL261) and in liver cancer cells (Hepa1-6)." : "", untested = a.names.filter(x => "BCD".includes(x));
  const faint = a.traces.length ? ` There are faint signs of ${list(a.traces.map(nameOf))}, too weak to be named.` : "", few = a.readable < 500 ? ` Only ${number(a.readable)} marks of the four tumors could be read, as with most whole genomes and with small files. Our test had no whole genome of MC38 with a known tumor.` : "";
  const not = untested.length ? ` Our test on DNA had no sample of ${list(untested.map(nameOf))}: take this as a hint, not as a tested answer.` : "";
  if (a.kind === "not read") return ["Cannot be told", `Only ${number(a.readable)} mark${a.readable === 1 ? "" : "s"} of the four tumors can be read here. That is too few to say anything. Some files hold few usable reads at their start, and the page reads only the first million read pairs.`];
  if (a.kind === "unknown") return ["Cannot be told", (a.traces.length ? "No tumor is clear enough to be named." + faint : "Our marks do not name anything, and there are too few of them to say that nothing is there.") + (call.calls.length ? ` mc38id alone names ${theirs(call)}: take that as a hint only.` : "")];
  if (a.kind === "none") return ["No MC38 tumor seen", `No pattern of MC38 marks passed our rule, although ${number(a.readable)} marks could be read. That does not rule a tumor out: tissue can hold few tumor cells, and little tumor in DNA was not tested.`];
  if (a.kind === "disagree") return ["The two methods disagree", "Please do not rely on either answer. Look at the numbers below."];
  if (a.kind === "possible") return ["Possibly " + nameOf("LLC"), "Our marks for LLC are not specific: in our test on DNA they also came up in a glioma line (GL261) and in liver cancer cells (Hepa1-6). None of the four MC38 tumors was named." + faint];
  if (a.kind === "line") return ["Not MC38: " + nameOf(t), `These reads carry the marks of this cell line: ${seen(t)}.` + (t === "MCA205" ? " MCA205 shares many mutations with tumor B. Only one sample of it was in our test on DNA." : "") + also + faint];
  if (a.kind === "mixture") return ["More than one: " + list(a.names.map(nameOf)), a.names.map(x => `${nameOf(x).replace(/^t/, "T")}: ${seen(x)}.`).join(" ") + " Mixtures were not tested on DNA." + not + also + faint];
  if (a.kind === "pair") return ["Tumor B or MCA205", `These two share many mutations, and the marks that tell them apart did not decide. Of the shared marks, ${seen(t)}.`.replace("readable marks are", "readable are") + also + faint];
  return ["Tumor " + t, `These reads carry the marks of MC38 tumor ${t}: ${seen(t)}.` + not + few + also + faint, t];
}

/** The answer of the ten-line check beside that for MC38: {title, text, warn} for the top, where it has something to say there. */
function tenTop({ lines: n, answer: a, call }, [title, text]) {
  const names = n.names.map(x => TEN[x]), one = x => `${number(n.evidence[x].mutant)} of ${number(n.evidence[x].readable)} readable marks of ${names.length > 1 ? TEN[x] : "this mouse line"} are mutated`, first = `The check for MC38 says: ${title}. `;
  if (n.beside === "lead") return { title: names[0], text: `In these reads ${one(n.names[0])}.`, more: a.kind === "none" ? "The check for MC38 names none of its four tumors." : a.kind === "possible" ? "The check for MC38 names none of its four tumors. Its own marks for LLC are not specific." : "The check for MC38 cannot tell, so MC38 beside this line is not ruled out." };
  if (n.beside === "several") return { title: "More than one line: " + list(names), text: `${n.names.map(one).join("; ")}. This can be a mixture or a mistake. Mixtures of these lines were not tested.`, more: first + text };
  if (n.beside === "same") return { title: names.length > 1 ? "More than one line: " + list(names) : names[0], text: `In these reads ${n.names.map(one).join("; ")}. ${names.length > 1 ? "This can be a mixture or a mistake. Mixtures of these lines were not tested. " : ""}The check for MC38 ${a.names.length ? `also names ${list(a.names.map(nameOf))}` : "names no line for sure"}${a.maybe.length ? `, and possibly ${nameOf("LLC")}, for which its marks are not specific` : ""}. ${call.calls.some(c => /^MC38-|^B\//.test(c.lab)) ? "mc38id, its second opinion, names an MC38 tumor too, so a mixture is not ruled out. " : "None of its four tumors is named. "}The two use different lists of marks, which can overlap, so this is not independent proof.`, more: "" };
  if (n.beside === "apart") return { title: "The checks name different lines", text: `The ten-line check names ${list(names)}. ${a.names.length ? `The check for MC38 names ${list(a.names.map(nameOf))}` : `mc38id names ${theirs(call)}`}${a.names.length && a.maybe.length ? `, and possibly ${nameOf("LLC")}` : ""}. Please do not rely on either. It can be a mixture, which was not tested.`, more: "" };
  if (n.beside === "also") return { warn: `The ten-line check names ${list(names)} in these reads too. This can be a mixture or a mistake. It was not tested.` };
  if (n.beside === "unconfirmed") return { warn: `The ten-line check does not confirm this: ${a.names.some(x => n.traces.includes(x)) ? "it sees only a faint sign" : n.state === "none" ? "it finds none of its lines" : "it cannot tell"}.` };
  return {};
}
/** The part of the answer about the ten lines. */
function tenPart({ lines: n }) {
  const out = [el("h3", "", "Which of ten other mouse lines?")], faint = n.traces.length ? ` There are faint signs of ${list(n.traces.map(x => TEN[x]))}, too weak to be named. They can be noise.` : "";
  out.push(el("p", "", (n.names.length ? `Named: ${list(n.names.map(x => TEN[x]))}.` : n.state === "none" ? "None of the ten was found. That does not rule one out: in our test 2 of 46 cultures of these lines were missed this way." : "Cannot be told: too few of their marks can be read.") + faint));
  if (n.names.length + n.traces.length) {
    const head = el("tr"), body = el("tbody"); for (const h of ["Line", "Marks, mutated", "Genes with a mutated mark", "Score", "Needed"]) { const th = el("th", "", h); th.scope = "col"; head.append(th); }
    for (const x of [...n.names, ...n.traces]) { const e = n.evidence[x], tr = el("tr"); for (const y of [TEN[x] + (n.traces.includes(x) ? " (faint)" : ""), `${number(e.mutant)} of ${number(e.readable)}`, number(e.places), number(Math.round(e.score)), String(n.needed)]) tr.append(el("td", "", y)); body.append(tr); }
    out.push(el("div", "wide", el("table", "", el("thead", "", head), body)));
  }
  out.push(el("p", "soft", `The ten: ${list(n.known.map(x => x === "4T1" ? "4T1 and its relatives" : x))}. MC38 is not among them. Read for this: ${n.spots < 1e6 ? `${n.whole ? "all" : "the first"} ${number(n.spots)} reads or read pairs; the test read up to a million` : "the first million reads or read pairs, as in the test"}. Tested on 46 cultures, 3 to 5 of each line: 43 named rightly, 3 not named, none wrongly (up to about 8 % is still possible). Tumors grown in mice were not part of the test, and neither was MC38. `, Object.assign(el("a", "", "More"), { href: "#ten-rule" })));
  return out;
}

function show(r) {
  const said = r.dna ? dnaVerdict(r) : r.spatial ? spatialVerdict(r) : r.cells ? cellVerdict(r) : verdict(r), top = r.lines ? tenTop(r, said) : {}, [title, text, t] = top.title ? [top.title, top.text] : said, box = $("result"), st = r.call.st, second = { agrees: "The second opinion agrees", fits: "The second opinion fits, but one of the two cannot tell tumor B from MCA205", names: "Only the second opinion names something", silent: "The second opinion cannot say", nothing: "The second opinion finds nothing", unaware: "The second opinion does not know this line", partly: "The second opinion agrees in part", differs: "The second opinion differs" }[r.answer.second];
  const partial = r.files.some(f => f.partial), kids = [el("p", "verdict", el("span", "tag " + (t ?? ""), title)), el("p", "", text), ...(top.more ? [el("p", "", top.more)] : []), ...(top.warn ? [el("p", "warn", top.warn)] : []), top.title ? el("p", "", `mc38id, the second opinion on MC38, says: ${theirs(r.call)}. It does not know all of the ten lines.`) : el("p", r.answer.second === "differs" ? "warn" : "", `${r.answer.maybe.length && r.answer.second === "agrees" ? `The second opinion agrees on ${list(r.answer.names.map(nameOf))}, not on LLC` : second ?? "The second opinion"}: mc38id says ${theirs(r.call)}.`)];
  if (r.looksLikeCells) kids.push(el("p", "warn", "These look like single-cell or spatial files: one file has short reads, as barcodes have. Choose “Single cells” or “Spatial” above and read them again. The rule for bulk RNA gave wrong names on single cells."));
  if (partial && !r.cells && !r.dna) kids.push(el("p", "warn", "Quick look: only the first part of your files was read. Read them whole before you rely on this. “Not found” is never said for a target in a quick look."));
  if (r.call.traces.length) kids.push(el("p", "warn", "mc38id also sees traces of " + r.call.traces.map(x => { const [lab, n] = x.split(":"); return `${nameOf(lab)} (${n.replace("/", " of ")} marks)`; }).join(", ") + ". Too few to name it."));
  if (top.title) kids.push(...tenPart(r));
  if (r.answer.kind === "tumor" && studies[t]) kids.push(el("p", "", `${number(studies[t])} study records in our table show tumor ${t}. `, Object.assign(el("a", "", "Open the lookup"), { href: "../" })));
  const cells = (tag, a) => { const tr = el("tr"); a.forEach(x => { const c = el(tag, "", x); if (tag === "th") c.scope = "col"; tr.append(c); }); return tr; }, rows = el("tbody");
  const CLS = { A: "A_T", B: "Bp", C: "C", D: "Q", MCA205: "Mp", "B/MCA205": "BM", CT26: "CT26", "4T1": "X910", LLC: "line_LL2", B16: "line_B16F10", Pan02: "line_PAN02" };
  for (const l of new Set(["A", "B", "C", "D", "MCA205", ...r.mine.called, ...(r.mine.traces ?? [])])) {
    const m = r.mine.lists[l], [n, d] = st[CLS[l]] ?? [0, 0], bar = el("b"); bar.style.cssText = `width:${Math.min(100, Math.max(0, m.score) / needed(l) * 50)}%;background:var(--m${/^[A-D]$/.test(l) ? l.toLowerCase() : "x"})`;
    rows.append(cells("td", [l === "B/MCA205" ? "Shared by B and MCA205" : nameOf(l).replace(/^t/, "T") + (r.mine.traces?.includes(l) ? " (faint)" : ""), el("div", "score", el("div", "track", bar, el("i")), el("span", "", number(Math.round(Math.max(0, m.score))))), String(needed(l)), `${number(m.mutant)} of ${number(m.readable)}`, CLS[l] ? n ? `${number(d)} of ${number(n)}` : "none readable" : "not known to it"]));
  }
  kids.push(el("h3", "", "What the tumor answer rests on"), el("div", "wide", el("table", "", el("thead", "", cells("th", ["", "Our score", "Needed", "Our marks, mutated", "mc38id marks, mutated"])), rows)));
  kids.push(el("p", "soft", "The dashed line is the score needed; long bars are cut off. Marks must also lie in at least 4 places. For B and MCA205 the table counts only the marks that tell the two apart, and one must be clearly ahead of the other. Our marks count from the first read, those of mc38id from 8 reads. The page uses the standard rule of mc38id, not its separate mode for few reads." + (r.cells ? ` For ${r.spatial ? "spatial data" : "single cells"} a name also needs at least 1 % of the strength in a pure bulk sample and a tenth of that of the strongest line. The lookup used mc38id’s mode for few reads, so its “firm” calls can be “cannot tell” here.` : "") + (r.dna ? " For DNA a name also needs 3 % of its readable marks mutated, and a tenth of the share of the strongest line. The lookup used mc38id’s mode for few reads, so its “firm” calls can be “cannot tell” here." : "")));
  const body = el("tbody"), head = el("tr"); for (const h of ["Target", "Known in", "In your reads", "Read pairs with it"]) { const th = el("th", "", h); th.scope = "col"; head.append(th); }
  for (const x of r.targets) {
    const say = { present: "present", absent: "not found", unknown: "cannot be told" }[x.answer], cell = el("td", "", el("span", x.answer, say)); if (x.reason) cell.append(el("br"), el("span", "soft", x.reason));
    body.append(el("tr", "", el("td", "", el("b", "", x.name), el("br"), el("span", "soft", x.why)), el("td", "", "tumor " + x.tumor), cell, el("td", "", `${number(x.alt)} of ${number(x.all)}`, ...(x.both ? [el("br"), el("span", "soft", `left out, as they show both letters: ${number(x.both)}`)] : []))));
  }
  if (r.dna) kids.push(el("p", "soft", "Targets such as Adpgk are not shown for DNA. They were not tested there, and a million read pairs cover each place only once or twice."));
  else if (!r.cells) kids.push(el("h3", "", "Is your target there?"), el("div", "wide", el("table", "", el("thead", "", head), body)), el("p", "soft", "Present is not the same as effective. “Known in” does not mean every stock: neoantigens differ between stocks of tumor A."));
  else kids.push(el("p", "soft", `Targets such as Adpgk are not shown for ${r.spatial ? "spatial data" : "single cells"}. They were not tested there, and copies of one molecule would count as several reads.`));
  if (r.lines && !top.title) kids.push(...tenPart(r));
  if (!r.lines && !r.cells && !r.dna && !r.looksLikeCells) kids.push(el("p", "soft", "The check for ten other mouse lines could not be loaded."));
  if (r.call.strain !== "-") kids.push(el("p", "soft", `Mouse strain that fits best: ${r.call.strain.replaceAll("_", " ")} (${(100 * r.call.concordance).toFixed(1)} % of the inherited marks).`));
  if (r.cells) {
    const why = { index: "index reads", short: "too short for gene reads", "other read": "not the gene read", enough: "not needed" };
    kids.push(el("p", "soft", "Read: " + r.files.map(f => `${f.name} (${number(f.reads)} reads${f.partial ? ", the first part of the file" : ""})`).join(", ") + ". The page stops after 2 million reads, as in the test." + (r.skipped.length ? " Left out: " + r.skipped.map(f => `${f.name} (${why[f.why]})`).join(", ") + "." : "")));
  } else if (r.dna) kids.push(el("p", "soft", "Read: " + r.files.map(f => `${f.name} (${number(f.reads)} reads${f.partial ? ", the first part of the file" : ""}${f.twice ? ", both reads of each pair" : r.files.filter(g => g.group === f.group).length > 1 ? ", one of a pair" : ""})`).join(", ") + ". The page stops after a million read pairs, as in the test." + (r.skipped.length ? " Not needed: " + r.skipped.map(f => f.name).join(", ") + "." : "")));
  else kids.push(el("p", "soft", "Read: " + r.files.map(f => `${f.name} (${number(f.reads)} reads${f.partial ? ", not the whole file" : ""}${r.files.filter(g => g.group === f.group).length > 1 ? ", one of a pair" : ""})`).join(", ") + (r.files.length > 1 && new Set(r.files.map(f => f.group)).size === r.files.length ? ". Each file counts by itself, no pairs of files." : "")));
  box.replaceChildren(...kids); box.hidden = false; box.scrollIntoView({ block: "start" });
}

const kind = () => { const c = $("cells").checked, s = $("spatial").checked, d = $("dna").checked; $("bulkhint").hidden = c || s || d; $("bulkonly").hidden = c || s; $("quickline").hidden = d; $("cellhint").hidden = !c; $("spatialhint").hidden = !s; $("dnahint").hidden = !d; $("result").hidden = $("tour").hidden = $("error").hidden = true; };
$("cells").onchange = $("bulk").onchange = $("spatial").onchange = $("dna").onchange = kind; kind();
$("files").onchange = e => check(e.target.files);
$("try-bulk").onclick = () => tryExample("bulk"); $("try-cells").onclick = () => tryExample("cells"); $("try-dna").onclick = () => tryExample("dna");
$("stop").onclick = () => { if (loading) { loading.abort(); loading = null; return fail("Stopped. Nothing was checked."); } if (!worker) { early = null; return fail("Stopped. Nothing was checked."); } stopped = true; worker.postMessage({ cancel: true }); $("state").textContent = "Stopping…"; };
const drop = $("drop");
addEventListener("dragover", e => { e.preventDefault(); drop.classList.add("over"); });
addEventListener("dragleave", e => { if (!e.relatedTarget) drop.classList.remove("over"); });
addEventListener("drop", e => { e.preventDefault(); drop.classList.remove("over"); check(e.dataTransfer.files); });
load();
