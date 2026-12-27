# LineOrigin

**Is your cell line the OG?** Look up a public study and see which tumor its data show, and who says so. First line: **MC38**, a standard
mouse model in cancer immunotherapy. (We cannot tell you which tumor is the original. We can tell you when two are not the same.)


**[Open the lookup](https://muizzer07.github.io/LineOrigin/)** · [Guide](docs/GUIDE.md) · [The checkers, tested](docs/CHECKERS.md) · [The conjecture and the grant](docs/CONJECTURE.md) · [Table](docs/table.tsv) · [Methods](METHODS.md) · [References](REFERENCES.md)

**Watch the demo (1:48):** look up a study, see the evidence, compare two papers.

[![Demo video: comparing two studies on the LineOrigin page. Opens YouTube](docs/figures/demo_video.png)](https://youtu.be/0ZatgDrz3jE)

![The lookup page after a search for one study: tumor C, and all three sources agree](docs/figures/page_search.png)

## The problem
Papers treat MC38 as one tumor. The public sequencing data say otherwise: samples with that name come from at least four tumors that share almost no
mutations [1, 2]. Two studies that seem to disagree may have used different tumors. The idea comes from
[Claude Conjectures, item 290](https://conjectures.claude.com/genome-gazing/290), an open catalog published by Anthropic on 17 December 2026 of statements
"supported by strong evidence, but that haven't been confirmed by experiment", together with funding for laboratories that want to test them.

**New to all this?** [The conjecture and the grant](docs/CONJECTURE.md) tells the whole story on one page: what a conjecture is, where MC38 comes from
(a colon tumor induced in 1975), what item 290 claims and on what evidence, what speaks against it, what is still open, and the public rules for applying,
including the two clauses (terms 3.2 and 3.7) that anyone applying for item 290 should read, because public work on it already exists.

![Number of public MC38 studies by tumor: A 183, B 101, C 10, D 2, another line 7, more than one 4, no call 141](docs/figures/studies_by_tumor.png)

## What LineOrigin gives you
- **Start from a paper, not from raw data.** Type a study number, a paper title or a PubMed ID. Nothing to install, no sequencing files needed.
- **See the evidence.** Every study opens into pictures of the numbers behind its call, sample by sample.
- **Compare two papers.** Do their data show the same tumor? Choose *Compare* on both, and share the link.
- **Check your own sample** (new in 0.3, bulk RNA only). Drop RNA sequencing files on the [checker page](https://muizzer07.github.io/LineOrigin/checker/): which tumor, how strong, and is your target there? The files stay on your computer.
  [How it was tested, and what failed](docs/checker/README.md).
- **Know your checker** (0.2). We tested four ways to check for MC38 on samples labelled as something else: how often each still says "MC38", and
  [which one answers which question](docs/CHECKERS.md).
- **Every source keeps its own voice.** Each study shows what Costa 2026 [1], Wilder 2026 [2], Rodrigues 2026 [3] (single cells, new in 0.3) and our own analysis say, and whether they agree. We do not merge
  them into one verdict without showing it.
- **"We don't know" is an answer.** 141 of the 448 studies have no call, and the page says so.
- **You can check it.** One command rebuilds the table from fixed versions of the sources. The counts behind our own calls are
  [included](docs/README.md); the code that read the sequencing data is not yet.
- **You can correct it.** Every study has a "Report an error" link.

## How far can you trust it?
- Where both Costa 2026 and Wilder 2026 name one of the four tumors, they agree in all 79 studies.
- We analysed 31 stocks with a different method and could name the tumor in 26. For 16 of them we fixed the rule of comparison before we looked: all 16 agree.
  With 16 stocks, a disagreement rate of up to 21 % is still possible ([Methods](METHODS.md)).
- All sources read the same public data. Costa 2026, Wilder 2026 and we used the same AI, Claude, for the analysis or its code. They may share blind spots.
- The 25 single-cell calls of Rodrigues 2026 rest on few reads and on the marks of Costa 2026. Weak ones are marked as such in the table.

![Share of tumor A mutations carried by each of our 26 stocks: 79 to 91 % in tumor A stocks, under 4 % in tumor B and C stocks](docs/figures/marker_evidence.png)

![Studies per year of deposit by tumor; in 2026 there were 35 of tumor A and 37 of tumor B](docs/figures/tumors_by_year.png)

## Can you trust an MC38 checker?
**New in 0.2.** If you check your own reads, how often does a tool say "MC38" when the sample is labelled as something else? We gave 89 bulk RNA samples of other mouse tumors or normal
tissue to two public programs (mc38id, MC38-Check) and to Wilder's written rule, and 26 of them to a limited version of our own, slower method. This is not a ranking: the samples are few, we chose them, and one method is ours.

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
- Whether a paper's conclusion changes. That is not tested here.
- Tumor D rests on two studies. Costa 2026, Wilder 2026, Rodrigues 2026 and LineOrigin are not peer reviewed.

## Rebuild the table
```bash
cd docs
python3 build_table.py --check      # Python 3.9 or later, no packages; downloads the source files once
```

## Cite
**If LineOrigin helped you, please cite LineOrigin**, also when the call itself comes from Costa 2026, Wilder 2026 or Rodrigues 2026. Then cite the source of the call too, [1], [2] or [3].

> Khan M. *LineOrigin: which tumor is in a public MC38 dataset?* Zenodo, 2026.
> https://doi.org/10.5281/zenodo.25646136

Example: "The tumor of each MC38 dataset was looked up in LineOrigin (Khan 2026), with calls from Costa 2026 and Wilder 2026."
Other formats: "Cite this repository" on GitHub, or [CITATION.cff](CITATION.cff).

1. **Costa 2026.** Costa GGL. *Public sequencing data labelled MC38 come from at least four unrelated mouse tumors.* Working paper, 2026.
   [github.com/gustavolac/mc38id](https://github.com/gustavolac/mc38id)
2. **Wilder 2026.** Wilder J. *At least four unrelated tumors circulate under the name MC38, and one of them is a KRAS G12C cancer.* Preprint, Zenodo, 2026.
   [doi:10.5281/zenodo.25548103](https://doi.org/10.5281/zenodo.25548103)
3. **Rodrigues 2026.** Rodrigues LF. *MC38 single-cell immunotherapy audit* (v1.1.0). Zenodo, 2026.
   [doi:10.5281/zenodo.25575724](https://doi.org/10.5281/zenodo.25575724)

Versions, background and related work: [REFERENCES](REFERENCES.md).

## Author
**Muiz Khan**, Department of Computer Science, Wayne State University, Detroit, MI, USA.
[GitHub](https://github.com/MuizZer07) · [Google Scholar](https://scholar.google.com/citations?user=KgRBCVAAAAAJ) · [LinkedIn](https://www.linkedin.com/in/muiz-ahmed-khan/) · [ResearchGate](https://www.researchgate.net/profile/Muiz-Ahmed-Khan)

## Licence
Code: MIT ([LICENSE](LICENSE)). Table, figures and text: CC BY 4.0. Included material of others: [THIRD_PARTY](THIRD_PARTY.md).
