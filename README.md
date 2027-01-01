# LineOrigin

**Is your cell line the OG?** Cancer studies in mice often rest on a few tumor cell lines, and a name on a tube or in a database does not prove which cells were used. LineOrigin reads the mutations in sequencing data and shows which tumor line they fit, for published studies and for your own samples.

It started with MC38, a standard tumor of cancer immunotherapy: public data with that name come from at least four different tumors. CT26 and B16 now have lookups too.

| | |
|---|---|
| **Look up a published study** | **[MC38](https://muizzer07.github.io/LineOrigin/)**: which of the four tumors do the data show, if any? 533 studies, with the evidence and who says so<br>**[CT26](https://muizzer07.github.io/LineOrigin/ct26/)**: 125 studies · **[B16](https://muizzer07.github.io/LineOrigin/b16/)**: 269 studies. Does a sample show the line it is named after? |
| **[Check your own sample](https://muizzer07.github.io/LineOrigin/checker/)** | Drop your sequencing files, RNA or DNA, to look for the four MC38 tumors; in bulk RNA also for ten other mouse lines. The answer is worked out in your browser; the files are not uploaded. No files at hand? Three examples are on the page, with a [step-by-step tutorial](https://muizzer07.github.io/LineOrigin/checker/tutorial.html) |

Free, no account, nothing to install. Not peer reviewed.

**Current release: [0.8.1](https://github.com/MuizZer07/LineOrigin/releases/tag/v0.8.1)**, which brings the texts up to date; no answer changed. 0.8.0 brought the lookup for B16, and 0.7.0 the lookup for CT26 and the check for ten other mouse lines. [All releases](https://github.com/MuizZer07/LineOrigin/releases)

[Guide](docs/GUIDE.md) · [How the checker was tested](docs/checker/README.md) · [Other checkers, tested](docs/CHECKERS.md) · [The conjecture and the grant](docs/CONJECTURE.md) · Tables: [MC38](docs/table.tsv), [CT26](docs/ct26/table.tsv), [B16](docs/b16/table.tsv) · [Methods](METHODS.md) · [References](REFERENCES.md)

![The MC38 lookup after a search for one study: tumor C, and the four sources shown agree](docs/figures/page_search.png)

**Watch the demo of the MC38 lookup (1:48):** search a study, see the evidence, compare two papers.

[![Demo video: comparing two studies on the LineOrigin page. Opens YouTube](docs/figures/demo_video.png)](https://youtu.be/0ZatgDrz3jE)

## The problem: one name, several tumors
Papers treat MC38 as one tumor. The public sequencing data say otherwise: samples with that name come from at least four tumors that share almost no
mutations [1, 2]. Two studies that seem to disagree may have used different tumors. The idea comes from
[Claude Conjectures, item 290](https://conjectures.claude.com/genome-gazing/290), an open catalog published by Anthropic on 17 December 2026 of statements
"supported by strong evidence, but that haven't been confirmed by experiment", together with funding for laboratories that want to test them.

**New to all this?** [The conjecture and the grant](docs/CONJECTURE.md) tells the whole story on one page: what a conjecture is, where MC38 comes from
(a colon tumor induced in 1975), what item 290 claims and on what evidence, what speaks against it, what is still open, and the public rules for applying,
including the two clauses (terms 3.2 and 3.7) that anyone applying for item 290 should read, because public work on it already exists.

![Number of public MC38 studies by tumor: A 233, B 114, C 17, D 2, another line 9, more than one 4, no call 154](docs/figures/studies_by_tumor.png)

## When it helps
| You are... | LineOrigin tells you | Go to |
|---|---|---|
| reading two MC38 papers that disagree | whether their data show the same tumor, with a link to share | [Lookup](https://muizzer07.github.io/LineOrigin/), *Compare* |
| reading or reusing public CT26 or B16 data | whether one sample of the study shows that line | [CT26](https://muizzer07.github.io/LineOrigin/ct26/), [B16](https://muizzer07.github.io/LineOrigin/b16/) |
| choosing public MC38 data to reuse | which tumor each study shows, and which studies have no answer | [Table](docs/table.tsv) |
| planning a vaccine or drug experiment | whether targets such as Adpgk, Rpl18 or Kras G12C are seen in your reads | [Checker](https://muizzer07.github.io/LineOrigin/checker/) |
| sequencing your own MC38 | which of the four tumors it is, with a second opinion beside our answer | [Checker](https://muizzer07.github.io/LineOrigin/checker/) |
| growing B16, LLC, E0771, Hepa1-6, MB49, CT26, 4T1, Pan02, RENCA or EMT6 | whether bulk RNA of your culture has the mutations of that line | [Checker](https://muizzer07.github.io/LineOrigin/checker/) |
| reviewing or writing a paper | a link to the evidence for one study that you can cite | [Guide](docs/GUIDE.md) |
| choosing a checker program | how often four of them named MC38 where the label says otherwise | [The test](docs/CHECKERS.md) |

## The MC38 lookup
- **Start from a paper, not from raw data.** Type a study number, a paper title or a PubMed ID.
- **Every source keeps its own voice.** Costa 2026 [1], Wilder 2026 [2], Rodrigues 2026 [3] (single cells), Barra 2026 [4], French 2026 [5] and our own analysis stand side by side, and you see whether they agree.
- **See the evidence.** Most studies open into pictures of the numbers behind the call, sample by sample; single-cell studies into the counts of marks.
- **"We don't know" is an answer.** 154 of the 533 studies have no call, and the page says so. Weak calls are marked.
- **You can check it, and correct it.** One command rebuilds the table from fixed versions of the sources, and every study has a "Report an error" link.

## The CT26 and B16 lookups
For each study we read one public RNA sample and looked for its marks: mutations by which the line can be recognised. If that sample could be judged but did not show the line clearly, we read a second one. Studies, marks and rules were fixed before the reading.

| | [CT26](https://muizzer07.github.io/LineOrigin/ct26/), colon cancer | [B16](https://muizzer07.github.io/LineOrigin/b16/), melanoma |
|---|---|---|
| Studies listed | 125 | 269 |
| The line named in the first sample, and no other that our checks know | 117 | 246 |
| Cultures from studies new to us that could be judged: the line named, and no other that our checks know | 45 of 47 | 131 of 142 |
| Marks for the line | 142 | 35, so a thin sample can stay without a clear answer |

- **These answers are our own reading only.** No other source stands beside them, as it does for MC38.
- **An answer is about the sample we read**, not the whole study. Where another line is named, that does not say why, and we do not call any study mislabelled.
- **Sublines are not told apart**, such as B16-F0, F1 and F10, or CT26.WT and CT26.CL25.
- **A few studies were read but are not listed**, one for CT26 and three for B16. The pages count them and do not name them. [How it was done](METHODS.md#the-ct26-page)

## The checker for your own sample
![A result of the checker: tumor B, the second opinion agrees, and a table of the marks found for each tumor](docs/figures/checker.png)

*One million read pairs of a public tumor B sample. Below this, the page lists eight known targets.*

- **Try it first.** The page has a bulk RNA, a single-cell and a DNA example with real public reads, and a [tutorial](https://muizzer07.github.io/LineOrigin/checker/tutorial.html) that explains each answer.
- **For bulk RNA, single cells, spatial data and DNA** (FASTQ files; you choose which). Kits that read probes instead of the RNA are not supported.
- **Two answers for MC38.** Ours, from about 8,500 marks, and beside it that of [mc38id](https://github.com/gustavolac/mc38id) [1]. If they contradict each other, no tumor is named.
- **Ten other mouse lines, from bulk RNA:** B16, LLC, E0771, Hepa1-6, MB49, CT26, 4T1, Pan02, RENCA and EMT6.

**How it did on public samples.** Each row is a test of its own, by rules fixed before the samples were read. The results are those of our own answer; how the page shows it together with that of mc38id was decided later.

| Your data | Named as expected, or as in an earlier call | Control samples called MC38, or one of the ten lines | Good to know |
|---|---|---|---|
| Bulk RNA, MC38 | 17 of 17 samples | 0 of 39 called MC38 | both studies of tumor D had also helped to build the marks |
| Bulk RNA, ten other lines | 43 of 46 cultures; 3 got no name, none a wrong one | 0 of 40 that could be judged, out of 45, given one of the ten names | tumors grown in mice and mixtures not tested |
| Single cells, MC38 | 28 of 29 samples, the same tumor as in an earlier call, which is agreement and not proof; one could not be read | 0 of 46 that could be read called MC38 | tumor D and mixtures not tested |
| DNA, MC38 | 6 of 6 samples of tumor A, one from a study whose RNA had helped to build the marks | 0 of 50 that could be read called MC38; 49 of these could be read from the start of the file alone, as the page does | tumors B, C and D and whole genomes of MC38 not tested |
| Spatial (Visium without probes), MC38 | 4 of 4 slides of tumor A, from two studies we had looked at before | 0 of 45 that could be read, out of 49, called MC38; for 15 of the 45 the answer was "cannot be told" | tumors B, C and D not tested |

- **None wrong does not mean never wrong.** With so few control samples, a true rate of up to 7 to 9 % for such wrong calls is still possible, depending on the test (upper limits of 95 % intervals, if the samples were independent).
- **"None found" does not rule a line out**, above all with little tumor in the sample.
- **What failed.** In the bulk RNA test four of our six claims were met. The rule called one sample of liver cells (Hepa1-6) LLC and gave one 4T1 sample the name LLC beside the right one, so the page now says only "possibly LLC" unless mc38id agrees. In mixtures that we made, the estimated share of tumor A came out at about half of the true share of reads. And on single cells the rule for bulk RNA gave 3 of 26 MC38 samples a wrong or an extra name and called 1 of 41 others MC38. They now have a stricter rule; on the samples of its test, in the table above, the old rule did as well.
- **Known targets** such as Adpgk are shown for bulk RNA only.

[Every test, number and limit](docs/checker/README.md)

## How far can you trust the MC38 lookup?
- Where both Costa 2026 and Wilder 2026 name one of the four tumors, they agree in all 79 studies.
- Where both Barra 2026, with marks of its own, and an earlier source name something, they name the same in 178 of 180 studies; in one of the others they saw several tumors, and in one they describe another line differently. In two more studies Barra 2026 finds no tumor A where another source names it; the page says so.
- We analysed 31 stocks with a different method and could name the tumor in 26. For 16 of them we fixed the rule of comparison before we looked: all 16 agree.
  With 16 stocks, a disagreement rate of up to 21 % is still possible ([Methods](METHODS.md)).
- All sources read the same public data. At least Costa 2026, Wilder 2026, French 2026 and we used the same AI, Claude, for the analysis or its code. They may share blind spots.
- The 25 single-cell calls of Rodrigues 2026 rest on few reads and on the marks of Costa 2026. Weak ones are marked as such in the table.
- We read one sample for each of 86 more single-cell studies and could name the tumor in 50. In 33 of them mc38id fits our call ("firm"); the other 17 are "ours alone". Two of the 50 are samples that were also deposited under another study number ([Methods](METHODS.md)).
- We read DNA (an exome or a genome) for 10 more studies: 8 show tumor A, 1 tumor B, and 1 labelled MC38 shows none of the four. In a test fixed before, all 6 known samples of tumor A were named rightly and none of 50 others that could be read was called MC38; up to 7 % is still possible. Tumors B, C and D were not in that test.
- For 2 more studies we read Visium slides: 9 MC38 slides in all, each of them tumor A. mc38id names it too in 6 of the 9 and sees too little in the others.

![Share of tumor A mutations carried by each of our 26 stocks: 79 to 91 % in tumor A stocks, under 4 % in tumor B and C stocks](docs/figures/marker_evidence.png)

![Studies per year of deposit by tumor; in 2026 there were 42 of tumor A and 40 of tumor B](docs/figures/tumors_by_year.png)

## Can you trust other MC38 checkers?
This is a test of other programs, made in 0.2, before our checker page existed. How often does a tool say "MC38" when the sample is labelled as something else? We gave 89 bulk RNA samples of other mouse tumors or normal
tissue to two public programs (mc38id, MC38-Check) and to Wilder's written rule, and 26 of them to a limited version of our earlier, slower method (not the checker page). This is not a ranking: the samples are few, we chose them, and one method is ours.

![False calls: mc38id 1 of 89, Wilder's rule 14 of 89 or 1 with extra marks, MC38-Check 63 of 89 with its default setting, LineOrigin 0 of 26 with 10 left unanswered](docs/figures/false_calls.png)

- **Lewis lung carcinoma carries the same Kras G12C as tumor B.** Kras alone is not enough to name the tumor.
- **One marker is not enough.** 62 of the 63 false calls of MC38-Check rest on a single one ([marker counts](docs/check_0_2/mc38_check_markers.tsv)).
- **"0 of 26" is weak evidence for us:** LineOrigin gave a verdict on only 16 of its 26 samples. On the same 26, mc38id had 0 too.

**[See the whole test](docs/CHECKERS.md):** which checker answers which question, samples with only a little MC38, and every answer.

## What it cannot tell you
- What is in your freezer. A call describes the deposited data that were read, not a laboratory's stock, and never a laboratory's mistake.
- Which tumor is the original MC38, or that two tumors have different origins. "Share almost no mutations" is what the data show.
- The tumor from the supplier's name. Costa 2026 found tumors A, B and D in studies that name the same supplier.
- Whether B is a colon tumor. It shares about 500 mutations with data deposited as MCA205, a fibrosarcoma line [1].
- Whether a paper's conclusion changes, or whether a drug will work. That is not tested here.
- Tumor D rests on two studies. Costa 2026, Wilder 2026, Rodrigues 2026, Barra 2026, French 2026 and LineOrigin are not peer reviewed.

## Rebuild the table
The counts behind our own calls are [included](docs/README.md); the code that read those sequencing data is not yet.
```bash
cd docs
python3 build_table.py --check      # Python 3.9 or later, no packages; downloads the source files once
```

## What comes next
More mouse lines, and the ten lines above in single cells and DNA. Each needs data and a test of its own first, and there are no dates. The project is maintained occasionally; [corrections](https://github.com/MuizZer07/LineOrigin/issues) are welcome.

## Cite
**If LineOrigin helped you, please cite LineOrigin**, also when the call itself comes from another source. Then cite the source of the call too, [1] to [5].

> Khan M. *LineOrigin: which tumor is in a public MC38 dataset?* Version 0.8.1. Zenodo, 2027.
> https://doi.org/10.5281/zenodo.25646136

This is the DOI of all versions; it opens the newest. To cite exactly this version, use the DOI that Zenodo lists there for version 0.8.1.

Example: "The tumor of each MC38 dataset was looked up in LineOrigin (Khan 2027), with calls from Costa 2026 and Wilder 2026."
For CT26 and B16, cite LineOrigin and the study itself. Other formats: "Cite this repository" on GitHub, or [CITATION.cff](CITATION.cff).

1. **Costa 2026.** Costa GGL. *Public sequencing data labelled MC38 come from at least four unrelated mouse tumors.* Working paper, 2026.
   [github.com/gustavolac/mc38id](https://github.com/gustavolac/mc38id)
2. **Wilder 2026.** Wilder J. *At least four unrelated tumors circulate under the name MC38, and one of them is a KRAS G12C cancer.* Preprint, Zenodo, 2026.
   [doi:10.5281/zenodo.25548103](https://doi.org/10.5281/zenodo.25548103)
3. **Rodrigues 2026.** Rodrigues LF. *MC38 single-cell immunotherapy audit* (v1.1.0). Zenodo, 2026.
   [doi:10.5281/zenodo.25575724](https://doi.org/10.5281/zenodo.25575724)
4. **Barra 2026.** Barra GB. *The standard MC38 neoantigen is absent from most public MC38 data.* Preprint announced, 2026.
   [github.com/gbbarra/mc38-lineages](https://github.com/gbbarra/mc38-lineages)
5. **French 2026.** French CW. *MC38 stock identity and carcinogen class.* Preprint, Zenodo, 2026.
   [doi:10.5281/zenodo.25592692](https://doi.org/10.5281/zenodo.25592692)

Versions, background and related work: [REFERENCES](REFERENCES.md).

## Author
**Muiz Khan**, Department of Computer Science, Wayne State University, Detroit, MI, USA.
[GitHub](https://github.com/MuizZer07) · [Google Scholar](https://scholar.google.com/citations?user=KgRBCVAAAAAJ) · [LinkedIn](https://www.linkedin.com/in/muiz-ahmed-khan/) · [ResearchGate](https://www.researchgate.net/profile/Muiz-Ahmed-Khan)

## Licence
Code: MIT ([LICENSE](LICENSE)). Table, figures and text: CC BY 4.0. Included material of others: [THIRD_PARTY](THIRD_PARTY.md).
