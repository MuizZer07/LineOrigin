# Lookup: which tumor was a study's MC38?

Online: [the lookup](https://muizzer07.github.io/LineOrigin/) · [the checker for your own sample](https://muizzer07.github.io/LineOrigin/checker/) with [examples and a tutorial](https://muizzer07.github.io/LineOrigin/checker/tutorial.html), and [its test](checker/README.md).

Open [index.html](index.html) in a browser; it needs no server. The same data as a table: [table.tsv](table.tsv), one row per study (BioProject).

| | Studies |
|---|---|
| Read by at least one source | 533 |
| One of tumors A to D named | 366 |
| Named by two or more sources, which agree | 211 (207 of them A to D) |
| Partly agree (for example one found two tumors, the other one) | 4 |
| Conflict | **0** |
| No source names a tumor | 154 |

"Agree" includes our own calls. Rodrigues 2026 uses the marks of Costa 2026; in one study (PRJNA775970) the agreement is between these two only, so it is not independent. Barra 2026 has marks of its own. Where both it and an earlier source name something, it names the same in 178 of 180 studies. In PRJNA859788 the earlier sources together say "mixed"; in PRJNA1226250 all say another tumor, but Costa 2026 describes it differently. French 2026 does so in 20 of 21, counted only over the studies that its text names by number; in PRJNA1534888 Wilder 2026 does not name the line. Only the limits of Barra 2026 for tumor A were fixed before its main round. Some of these answers rest on the same run, for example in PRJNA859788 (Barra 2026 and Wilder 2026) and PRJNA1145300 (French 2026 and ours).

**"Not A" is not counted as a conflict.** For 36 studies the final answer of Barra 2026 is that the run it read is not tumor A, with no other tumor named. In two of them another source names tumor A: PRJNA719748, where Wilder 2026 saw 1 of 9 sites in the same run and Costa 2026 names A in two other runs, and PRJDB38485, where only our weak single-cell call says A. The page says so at both. All sources read the same public data, so this shows that methods agree, not that a call is right. Costa 2026 and Wilder 2026 name the same tumor in all 79 studies where both name one of A to D.

## Columns
- `tumor`: A, B, C, D, `other` (another line or tumor), `mixed` (more than one), `none`; empty if sources conflict. `agreement`, `named_by`: how that was reached.
- `costa_2026`, `wilder_2026`, `lineorigin`, `rodrigues_2026` (single cells), `lineorigin_cells` (our reading of single cells), `lineorigin_dna` (our reading of exomes and genomes), `lineorigin_spatial` (our reading of Visium slides), `barra_2026` (one RNA run for each study), `french_2026` (only the 29 studies that its text names by number: 28 of the 56 that get a tumor there, and one that it could not read): each source's call; `_note` is our short version of what it adds. Empty: no result of this source is included here.
- `wilder_2026_sites`: mutated / readable tumor A sites in the run that Wilder 2026 read.
- `rodrigues_2026_sites`: marks of the named tumor seen with at least one read / readable marks, in `rodrigues_2026_run`. `lineorigin_cells_sites`, `lineorigin_cells_run`, `lineorigin_dna_sites`, `lineorigin_dna_run`, `lineorigin_spatial_sites`, `lineorigin_spatial_run`: the same for ours.
- `barra_2026_run`, `french_2026_run`: the run that was read, or one of them; empty if the text names none.
- `same_data_as`: the study that holds the reads of one sample too, under its own number.
- `deposited`: from Wilder 2026; where it gives none, the date of the European Nucleotide Archive.
- `pmid`, `paper`: as linked by the sources, not checked by us. `paper_note`: retracted papers, checked in PubMed on 2026-12-25 (papers of our single-cell, DNA and spatial studies: 2026-12-27).

## Rebuild
The source files are kept in `~/.cache/lineorigin`, or in the folder that `LINEORIGIN_CACHE` names; with them there, no network is needed.
```bash
python3 build_table.py           # downloads the source files once and checks their SHA-256
python3 build_table.py --check   # compares the stored files with a fresh build
```
| File | What it is |
|---|---|
| `calls.py` | Fixed source versions; translates their words. An unknown word stops the build |
| `single_cell.py` | The calls of Rodrigues 2026: fixed versions, joined for each study |
| `more_sources.py`, `french_calls.tsv` | The calls of Barra 2026, from a fixed version, and of French 2026, entered by hand with the place in the text |
| `lineorigin_calls.tsv` | Our 31 stocks: call, reason if none, tumor A counts |
| `lineorigin_cells.tsv` | Our 86 single-cell studies, one sample each: call, `firm` or `ours alone`, reason if none, marks seen / readable for tumors A to D |
| `lineorigin_dna.tsv` | Our 10 studies read from DNA, one exome or genome each: call, `firm`, `ours alone` or `few marks`, reason if none, marks seen / readable for tumors A to D |
| `lineorigin_spatial.tsv` | Our 2 studies read from Visium slides: call, `firm`, how many slides, and marks seen / readable for tumors A to D in one of them |
| `lineorigin_pairs.tsv` | 16 stocks compared two by two, tumor D studies included: the evidence for tumors B and C. Rule: METHODS, "Tumors B and C" |
| `tumor_a_sites.tsv` | The 804 sites that define tumor A (GRCm39) |
| `studies.tsv`, `make_studies.py` | GEO numbers and titles, and the script that fetches them |
| `evidence.py`, `evidence_runs.tsv`, `evidence_changes.tsv` | The numbers behind the pictures, unchanged from Costa 2026 and Wilder 2026 |
| `checker/`, `test_checker.py`, `test_checker_cells.py`, `test_checker_dna.py`, `test_checker_worker.py`, `test_checker_lines.py`, `test_lines_expected.json`, `lines.mjs` | The checker page, its marks, its example files and tutorial, and [how it was tested](checker/README.md) |
| `ct26/`, `build_ct26.py`, `test_ct26_page.py` | [The CT26 page](https://muizzer07.github.io/LineOrigin/ct26/): `table.tsv` has one row per study, `page.html` is the template, `held_back.txt` says how many studies were read and are not listed. How it was made: METHODS, "The CT26 page" |
| `b16/`, `build_b16.py`, `test_b16_page.py` | [The B16 page](https://muizzer07.github.io/LineOrigin/b16/), built the same way; `facts.json` holds the numbers in its text. How it was made: METHODS, "The B16 page" |
| `CHECKERS.md`, `check_0_2/` | The test of other checkers (0.2) |
| `CONJECTURE.md` | The conjecture and the grant behind this topic |
| `GUIDE.md` | How to read the page, and what every column means |
| `page.html` | Template of `index.html` |
| `figures/`, `make_figures.py` | Figures (needs matplotlib) and a screenshot |
| `test_*.py` | Tests (need pytest) |
