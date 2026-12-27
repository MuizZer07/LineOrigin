# Guide: how to use LineOrigin and read its pictures

You need no biology software and no sequencing files. Everything below works on the [page](https://muizzer07.github.io/LineOrigin/) itself.
Prefer to watch? The [demo video](https://youtu.be/0ZatgDrz3jE) shows all of it in 1:48.

## The idea in one minute
**MC38** is the name of a mouse tumor that many laboratories use to study cancer treatments. Public data with that name come from **at least four different tumors**.

A tumor collects mutations as it grows, like typos in a text that is copied again and again. Two samples of the same tumor share most of these typos. Two different tumors
share almost none. So the mutations in a data set show which tumor it holds, whatever the label says.

| Tumor | Known by | Seen in |
|---|---|---|
| **A** | Ptpn11 G503V, Trp53 G242V | 174 studies |
| **B** | Kras G12C, Trp53 R245L | 90 studies |
| **C** | Kras G13R | 9 studies |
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
- The sources use different lists of mutations, so their marks for one sample need not fall on the same spot.
- Rows for other lines (CT26, MCA205, B16-F10, 4T1) appear only when at least 30 % of their mutations are found, the limit from which Costa 2026 calls a line.

## Reading "Known mutations of each tumor"
Each bar is one well-known mutation. Its length is the share of reads that carry it. "4 of 20 reads" is weaker evidence than "40 of 200". "Not read" means that no read covered
the place. About half of the reads is common for a real mutation, because a cell usually has a second, normal copy of the gene.

## What the answers mean
| Answer | Meaning |
|---|---|
| Sources agree | Two or three analyses name the same tumor |
| One source names it | Only one analysis read the study, or only one could name a tumor |
| Sources partly agree | For example, one saw two tumors and the other saw one of them |
| No call | At least one source read the study, and none names a tumor. The reason stands beside it |
| Same tumor | Both data sets show the same letter. The two stocks can still have changed in the laboratory |
| Different tumors | Two different letters. A different result in the two papers *can* come from that alone; it does not have to |

## Questions
**My study is not there.** No source has read it. That says nothing about its tumor. You can check your own reads with [mc38id](https://github.com/gustavolac/mc38id) or
[MC38-Check](https://github.com/Rahul-Gonal/MC38-Check). Read first [how often each of them is wrong](CHECKERS.md).

**Does this show what is in my freezer?** No. It describes data that somebody deposited.

**Did a laboratory make a mistake?** The page does not say so. All four tumors are in use under one name, and the supplier's name does not tell them apart.

**Which tumor is the original MC38?** Not known.

**Can all sources be wrong together?** Yes. They read the same public data and had help from the same AI, Claude. That is a reason to look at the evidence yourself.

**I found an error.** Choose *Report an error* on the study. It opens a form on GitHub.

## The files
All are plain tables with tabs between the columns. They open in any spreadsheet program.

| File | One row for each |
|---|---|
| [table.tsv](table.tsv) | study: who says what, and whether they agree |
| [evidence_runs.tsv](evidence_runs.tsv) | sequenced sample read by Costa 2026: the marks |
| [evidence_changes.tsv](evidence_changes.tsv) | study read by Wilder 2026: the bars |

In a spreadsheet, import the evidence tables as **text**. Otherwise a count such as `3/12` may turn into a date.

### table.tsv
| Column | Content |
|---|---|
| `study`, `gse`, `title`, `deposited` | Study number, GEO number, title and date of the deposit |
| `tumor` | `A`, `B`, `C`, `D`, `other` (another line or tumor), `mixed` (more than one), `none`. Empty if the sources conflict |
| `agreement`, `named_by` | How that was reached, and which sources name something |
| `costa_2026`, `wilder_2026`, `lineorigin` | The answer of each source. Empty: it did not read the study |
| `..._note` | What the source adds, in our short words |
| `wilder_2026_sites` | Mutated / readable places of tumor A |
| `wilder_2026_run`, `lineorigin_run` | The sample that was read |
| `pmid`, `paper`, `paper_note` | The paper as linked by the sources, and whether it was retracted |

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

## Where the numbers come from
Costa 2026 and Wilder 2026 published them; we show them unchanged. The full citations are in the [references](../REFERENCES.md), and our own analysis is in the
[methods](../METHODS.md). Please cite the source of a number together with LineOrigin.
