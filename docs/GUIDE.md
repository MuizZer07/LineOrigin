# Guide: how to use LineOrigin and read its pictures

You need no biology software. Looking up and comparing studies works on the [page](https://muizzer07.github.io/LineOrigin/) itself, without any files. If you have sequencing files of your own, the [checker page](https://muizzer07.github.io/LineOrigin/checker/) reads them in your browser.
Prefer to watch? The [demo video](https://youtu.be/0ZatgDrz3jE) shows that in 1:48. Not in the video: [if you test your own reads](#if-you-test-your-own-reads) and [the CT26 and B16 pages](#reading-the-ct26-and-b16-pages). Something unclear? See the [questions](#questions).

## The idea in one minute
**MC38** is the name of a mouse tumor that many laboratories use to study cancer treatments. Public data with that name come from **at least four different tumors**.

A tumor collects mutations as it grows, like typos in a text that is copied again and again. Two samples of the same tumor share most of these typos. Two different tumors
share almost none. So the mutations in a data set show which tumor it holds, whatever the label says.

| Tumor | Known by | Seen in |
|---|---|---|
| **A** | Ptpn11 G503V, Trp53 G242V | 233 studies |
| **B** | Kras G12C, Trp53 R245L | 114 studies |
| **C** | Kras G13R | 17 studies |
| **D** | Apc Q186*, Trp53 G263V | 2 studies |

A name such as "Kras G12C" means: in the gene Kras, building block 12 of the protein changed from G to C.

The whole background is on its own page: where MC38 comes from, what the conjecture claims, what speaks against it, and the grant that goes with it.
**[The conjecture and the grant](CONJECTURE.md)**.

## Three things to do
**1. Look up a study.** Type a study number (`GSE276571`, `PRJNA1157863`), words of the paper's title, or a PubMed ID.

**2. See the evidence.** Choose *Show evidence* on a study.

**3. Compare two studies.** Choose *Compare* on both. The page says whether their data show the same tumor.

Every study and every comparison has its own link, for a paper, a review or an e-mail:
```
https://muizzer07.github.io/LineOrigin/#PRJNA1157863
https://muizzer07.github.io/LineOrigin/#PRJNA1434342+PRJNA1335378
```

## Reading "Whose mutations are in the data?"
Each row is one tumor. Each mark is one analysis of one sample. Its place shows how many of that tumor's own mutations were found, from 0 to 100 %.

| You see | It means |
|---|---|
| One row far to the right, the others near 0 % | One tumor. The usual picture |
| Marks of one row in two groups, for example at 1 % and at 95 % | The study's samples differ. Open *All numbers* to see which is which |
| Two rows to the right for the same sample | Two tumors or lines in one sample |
| All rows near 0 % | None of the four: another line, or a sample with few tumor cells |
| "not readable" | Fewer than 10 places could be read. This says nothing about the tumor |

- A circle is from Costa 2026, a diamond from Wilder 2026, a triangle from LineOrigin.
- **100 % is not expected.** RNA data show only genes that are switched on, and normal cells dilute the tumor.
- **A few per cent is background:** reading errors, or places where the mouse strain differs.
- **Single-cell studies** (Rodrigues 2026; LineOrigin, single cells) and our readings of DNA have no marks in this picture, and neither have our slides. The page says in words how many marks were seen, as one read is enough there.
- The sources use different lists of mutations, so their marks for one sample need not fall on the same spot.
- Rows for other lines (CT26, MCA205, B16-F10, 4T1) appear only when at least 30 % of their mutations are found, the limit from which Costa 2026 calls a line.

## Reading our single-cell calls
We read one sample for each of 86 single-cell studies. Its call can carry these words:

| Words | Meaning |
|---|---|
| one single-cell sample | One sample stands for the whole study. Another sample may differ |
| firm | mc38id, which we ran on the same reads, fits our call. For tumor B it may say "tumor B or MCA205"; the note tells you |
| ours alone | mc38id sees too little in these reads to name a tumor. Read it with care; a comparison with such a study says "possibly", unless a source that is not weak names the tumor too |
| no tumor seen | Often because the sample was sorted for immune cells. It does not mean that the study did not use MC38 |
| shares a sample with | The reads of this sample were also deposited under another study number. An equal answer there is no second proof |

"Firm" is not a second source: we ran both methods ourselves, on the same reads.

## Reading our calls from DNA
For 10 studies we read one exome (the DNA of the genes) or one genome. The words are the same as above, with one more:

| Words | Meaning |
|---|---|
| few marks | Both methods name the tumor, but on few marks, and our test on DNA had no sample of that tumor. Weaker than "firm"; a comparison says "possibly", unless a source that is not weak names the tumor too |
| no tumor A to D seen | Many marks could be read, and no pattern of the four tumors was seen. That is stronger than "too few marks", but no proof that MC38 is absent: a little tumor in DNA was not tested, and it is one sample only |

## Reading our calls from slides
For 2 studies we read Visium slides, several for each study. The numbers shown are those of one slide, and the note says what the others showed. "Firm" has the same meaning as above. It is one answer for a whole slide; where on it the tumor lies was not looked at. Slides of tumors B, C and D were not in our test.

## Reading "Known mutations of each tumor"
Each bar is one well-known mutation. Its length is the share of reads that carry it. "4 of 20 reads" is weaker evidence than "40 of 200". "Not read" means that no read covered
the place. About half of the reads is common for a real mutation, because a cell usually has a second, normal copy of the gene.

## Reading the CT26 and B16 pages
Public [CT26 studies](https://muizzer07.github.io/LineOrigin/ct26/) (125) and [B16 studies](https://muizzer07.github.io/LineOrigin/b16/) (269) have a page each. They ask a simpler question than the MC38 page: does a sample show the line it is named after? We read one sample of each study, or two. The answers are ours alone; no other source stands beside them.

| Answer | Meaning |
|---|---|
| CT26, or B16 | Our checks named this line in the first sample, and none of the other lines they know |
| Cannot be told | Too few marks could be read. This says nothing about the line |
| Weak sign of B16 | In both samples only the second of our two checks named B16. Often few of the 35 marks of the first check had reads |
| CT26 in one of two samples | Only the second sample was clearly named CT26, and no other line that our checks know |
| B16 in one sample, weak sign in the other | The second sample was named B16, and no other line that our checks know. In the first, only the second check named B16 |
| Another line; B16 and another line | Both samples say so. It is what the marks fit best, no proof of which cells were used, and it does not say why |
| No line seen | No line was named in either sample. One may still be there |

The numbers are those of the first check: how many of the readable marks of the line are mutated. That is not the share of its cells in the sample. Two samples of one study can share their cells, laboratory and processing, so the second is no independent proof. [How it was done](../METHODS.md#the-ct26-page).

## If you test your own reads
The lookup covers published studies. For your own sequencing data you need a checker, a tool that reads the data and names the tumor.

**The [checker page](https://muizzer07.github.io/LineOrigin/checker/).** Choose the FASTQ files of one sample: bulk RNA, single cells, spatial data or DNA. They are read in your browser and not uploaded. You get our answer, that of mc38id beside it, and for bulk RNA whether known targets such as Adpgk are there.
Read [how it was tested and what failed](checker/README.md) before you rely on it: it cannot rule a tumor out, it says only "possibly" for Lewis lung carcinoma, and in DNA and spatial data only tumor A was tested.

**Try it with our example files first.** The page has a bulk RNA, a single-cell and a DNA sample made from public reads. The [tutorial](https://muizzer07.github.io/LineOrigin/checker/tutorial.html) goes through them and says what each part of the answer means.

**For single-cell data choose "Single cells" at the top of the page** and give it all files of one sample. The page finds the file with the gene reads and reads the first 2 million of them, as in our test. A stricter rule holds there: a faint sign is shown as such, but it is no name. Known targets are not shown. Read 1 alone is not enough, and kits that read probes instead of the RNA (such as 10x Flex) cannot be answered. [The test on single cells](checker/README.md#single-cells).

**For Visium slides choose "Spatial (Visium)"**, but only if the kit works without probes. "Fresh frozen" is not enough to know: many kits for the CytAssist instrument use probes on frozen tissue too. Give the page all files of one slide. [The test on slides](checker/README.md#spatial-data).

**For an exome or a whole genome choose "DNA"** and give it both files of the read pairs. The page reads the first million pairs and says how many marks of each tumor are mutated. Not all will be, even in a pure sample, as a cell usually has a second, normal copy: in our six known samples of tumor A it was 34 to 86 %. An answer of B, C or D is a hint, not a tested one. Whole genomes show few marks. [The test on DNA](checker/README.md#dna).

**The test of 0.2** was made before that, with other tools. The public ones run on a computer's command line. We tested two public programs (mc38id and MC38-Check), the written rule of Wilder 2026, and a limited version of our own method, on bulk RNA samples labelled as **something else**, and counted how often each still said "MC38". The [full test](CHECKERS.md) has the numbers, the limits and a table of which checker answers which question.

**How to read its results**
| Word | Meaning |
|---|---|
| False call | The sample is labelled as another tumor line or normal tissue, and the checker names an MC38 tumor. The label can be wrong too: we found one such sample |
| Correct | It gives a verdict and names no MC38 tumor, as the label suggests |
| No answer | By its own rule it cannot tell, for example with too few reads. Always look at this beside the false calls: a checker that never answers makes no false calls |
| 95 % interval | How far the true rate could be from the counted one. 0 of 26 still allows up to 13 %, and 0 of 16 up to 21 % |
| Turned away by the strain check | LineOrigin only: the sample is not from the mouse strain C57BL/6, so it gives no verdict |
| Smallest share named | In a mixture, the lowest share of MC38 reads that we tried (1, 2, 5, 10, 20 or 50 %) at which the right tumor was named in all three tries, and at every higher share |

**Before you trust an answer about your own sample**
1. **Look at how many markers (mutations) the answer is based on**, not only at the name. In our test, 62 of the 63 false calls of MC38-Check were based on one marker; the three MC38 samples that it named correctly had 6 to 11 ([marker counts](check_0_2/mc38_check_markers.tsv)).
2. **Kras G12C alone does not mean tumor B.** Lewis lung carcinoma (LLC) and MCA205 carry it too, and MCA205 shares about 500 mutations with tumor B.
3. **Tumor tissue holds normal cells.** With little tumor in the sample, no checker may find it. "None found" is not "not MC38".
4. **If it matters, use a second checker, and look at which mutations it uses.** Two checkers that read the same mutation can be wrong together.

The test of 0.2 did not ask whether a checker names the *right* MC38 tumor. The [test of our checker page](checker/README.md) did, for that page and mc38id. Both are about bulk RNA. [Single cells](checker/README.md#single-cells) and [DNA](checker/README.md#dna) and [spatial data](checker/README.md#spatial-data) had tests of their own.

## What the answers mean
| Answer | Meaning |
|---|---|
| Sources agree | Two or more analyses name the same tumor |
| ... but Barra 2026 says not A | Another source names tumor A, and Barra 2026 read enough marks in one run and found no tumor A there. True of two studies |
| One source names it | Only one analysis read the study, or only one could name a tumor |
| Sources partly agree | For example, one saw two tumors and the other saw one of them |
| No call | At least one source read the study, and none names a tumor. The reason stands beside it |
| Same tumor | Both data sets show the same letter. The two stocks can still have changed in the laboratory |
| Different tumors | Two different letters. A different result in the two papers *can* come from that alone; it does not have to |

## Questions
**My study is not there.** No result for it is included here. The sources did not read every study, and on the CT26 and B16 pages a study can also be left out by its record or because its answer is not settled. That says nothing about its tumor. You can check your own reads on the [checker page](https://muizzer07.github.io/LineOrigin/checker/), or with [mc38id](https://github.com/gustavolac/mc38id) or
[MC38-Check](https://github.com/Rahul-Gonal/MC38-Check). Read first [how often each of them is wrong](CHECKERS.md).

**Does this show what is in my freezer?** No. It describes data that somebody deposited.

**Did a laboratory make a mistake?** The page does not say so. All four tumors are in use under one name, and the supplier's name does not tell them apart.

**Which tumor is the original MC38?** Not known.

**Can all sources be wrong together?** Yes. They read the same public data, and at least Costa 2026, Wilder 2026, French 2026 and we had help from the same AI, Claude. That is a reason to look at the evidence yourself.

**My line is not MC38.** For bulk RNA the [checker](https://muizzer07.github.io/LineOrigin/checker/) also looks for ten other mouse tumor lines. For public [CT26 studies](https://muizzer07.github.io/LineOrigin/ct26/) and [B16 studies](https://muizzer07.github.io/LineOrigin/b16/) there is a [page each](#reading-the-ct26-and-b16-pages). Published studies of other lines have no lookup yet.

**Are my files uploaded?** No. The checker reads them inside your browser, and they stay on your computer.

**Does the checker work for human samples?** No. It is made for mouse tumor lines; other species were not tested.

**A page says "another line" for a CT26 or B16 study. Is the study wrong?** We do not say that. The answer is about one or two samples, and a tube, a label or a file can be exchanged at any step.

**How do I cite LineOrigin?** See [Cite](../README.md#cite). Cite the source of the call too, and for CT26 and B16 the study itself.

**I found an error.** Choose *Report an error* on the study, or *Tell us* at the foot of the CT26 and B16 pages. It opens a form on GitHub.

## The files
All are plain tables with tabs between the columns. You can import them into any spreadsheet program.

| File | One row for each |
|---|---|
| [table.tsv](table.tsv) | study: who says what, and whether they agree |
| [ct26/table.tsv](ct26/table.tsv), [b16/table.tsv](b16/table.tsv) | CT26 or B16 study: the answer and the marks |
| [evidence_runs.tsv](evidence_runs.tsv) | sequenced sample read by Costa 2026: the marks |
| [evidence_changes.tsv](evidence_changes.tsv) | study read by Wilder 2026: the bars |
| [check_0_2/calls.tsv](check_0_2/calls.tsv) | sample and checker in the test of the checkers: how its answer was counted |
| [check_0_2/results.tsv](check_0_2/results.tsv) | group of samples and checker: the counts |

All other files of that test: [list](check_0_2/README.md).

In a spreadsheet, import the evidence tables as **text**. Otherwise a count such as `3/12` may turn into a date.

### table.tsv
| Column | Content |
|---|---|
| `study`, `gse`, `title`, `deposited` | Study number, GEO number, title and date of the deposit |
| `tumor` | `A`, `B`, `C`, `D`, `other` (another line or tumor), `mixed` (more than one), `none`. Empty if the sources conflict |
| `agreement`, `named_by` | How that was reached, and which sources name something |
| `costa_2026`, `wilder_2026`, `lineorigin`, `rodrigues_2026`, `lineorigin_cells`, `lineorigin_dna`, `lineorigin_spatial`, `barra_2026`, `french_2026` | The answer of each source. Empty: no result of this source is included here |
| `..._note` | What the source adds, in our short words |
| `wilder_2026_sites` | Mutated / readable places of tumor A |
| `rodrigues_2026_sites`, `lineorigin_cells_sites`, `lineorigin_dna_sites`, `lineorigin_spatial_sites` | Single cells, DNA and slides: marks of the named tumor seen / readable |
| `wilder_2026_run`, `lineorigin_run`, `rodrigues_2026_run`, `lineorigin_cells_run`, `lineorigin_dna_run`, `lineorigin_spatial_run`, `barra_2026_run`, `french_2026_run` | The sample that was read |
| `same_data_as` | The study that holds the reads of one sample too, under its own number |
| `pmid`, `paper`, `paper_note` | The paper as linked by the sources, and whether it was retracted |

### ct26/table.tsv and b16/table.tsv
| Column | Content |
|---|---|
| `study`, `gse`, `title`, `deposited` | As in table.tsv |
| `kind` | `culture`, `tumor`, or `not said` if the record does not tell |
| `answer`, `detail` | The answer, and what it rests on |
| `samples` | How many samples we read, 1 or 2 |
| `run`, `sample_title` | The first sample |
| `marks_mutated`, `marks_readable` | Marks of the line in it: mutated, and readable |
| `run_2`, `sample_title_2`, `marks_mutated_2`, `marks_readable_2` | The same for the second sample, if there is one |

### evidence_runs.tsv
| Column | Content |
|---|---|
| `study`, `run`, `data`, `sample` | Study, sample, kind of data (RNA-Seq, WXS and others), and the depositor's name for the sample |
| `verdict` | The answer of Costa 2026 in its own words |
| `A`, `B`, `C`, `D` | Mutated / readable places in each tumor's own list |
| `CT26`, `MCA205`, `B16-F10`, `4T1` | The same for four other mouse tumor lines |
| `strain` | The mouse strain that fits best |
| `sites_needed` | Fewer readable places than this say nothing |

### evidence_changes.tsv
`study`, `run`, then one column for each mutation: reads with it / all reads at that place.

### check_0_2/calls.tsv
| Column | Content |
|---|---|
| `group` | What the sample is labelled as: a tumor line or a normal tissue |
| `study`, `run` | Study (PRJ…) and sample (SRR…, DRR…) |
| `checker` | The checker, or a mode of it |
| `outcome` | `false call`, `correct`, `no answer`, or `turned away by the strain check` (LineOrigin only). `failed` was possible too, but no run failed. In [results.tsv](check_0_2/results.tsv) the last is a column of its own, `strain check` |
| `note` | The checker's own answer or the reason, where there is one |
| `label` | `contradicted` if the sample's data speak against its label |

## Where the numbers come from
Costa 2026, Wilder 2026 and Rodrigues 2026 published them; we show them unchanged. Of Barra 2026 and French 2026 the page shows the call only. The full citations are in the [references](../REFERENCES.md), and our own analysis is in the
[methods](../METHODS.md). Please cite the source of a number together with LineOrigin.
