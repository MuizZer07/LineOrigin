# Lookup: which tumor was a study's MC38?

Online: [the lookup](https://muizzer07.github.io/LineOrigin/) · [the checker for your own sample](https://muizzer07.github.io/LineOrigin/checker/) with [examples and a tutorial](https://muizzer07.github.io/LineOrigin/checker/tutorial.html), and [its test](checker/README.md).

Open [index.html](index.html) in a browser; it needs no server. The same data as a table: [table.tsv](table.tsv), one row per study (BioProject).

| | Studies |
|---|---|
| Read by at least one source | 527 |
| One of tumors A to D named | 357 |
| Named by two or more sources, which agree | 95 (91 of them A to D) |
| Partly agree (for example one found two tumors, the other one) | 4 |
| Conflict | **0** |
| No source names a tumor | 159 |

"Agree" includes our own calls. Rodrigues 2026 uses the marks of Costa 2026; in one study (PRJNA775970) the agreement is between these two only, so it is not independent. Costa 2026 and Wilder 2026 name the same tumor in all 79 studies where both name one of A to D.

## Columns
- `tumor`: A, B, C, D, `other` (another line or tumor), `mixed` (more than one), `none`; empty if sources conflict. `agreement`, `named_by`: how that was reached.
- `costa_2026`, `wilder_2026`, `lineorigin`, `rodrigues_2026` (single cells), `lineorigin_cells` (our reading of single cells), `lineorigin_dna` (our reading of exomes and genomes), `lineorigin_spatial` (our reading of Visium slides): each source's call; `_note` is our short version of what it adds. Empty: the source did not read the study.
- `wilder_2026_sites`: mutated / readable tumor A sites in the run that Wilder 2026 read.
- `rodrigues_2026_sites`: marks of the named tumor seen with at least one read / readable marks, in `rodrigues_2026_run`. `lineorigin_cells_sites`, `lineorigin_cells_run`, `lineorigin_dna_sites`, `lineorigin_dna_run`, `lineorigin_spatial_sites`, `lineorigin_spatial_run`: the same for ours.
- `same_data_as`: the study that holds the reads of one sample too, under its own number.
- `deposited`: from Wilder 2026; where it gives none, the date of the European Nucleotide Archive.
- `pmid`, `paper`: as linked by the sources, not checked by us. `paper_note`: retracted papers, checked in PubMed on 2026-12-25 (papers of our single-cell, DNA and spatial studies: 2026-12-27).

## Rebuild
```bash
python3 build_table.py           # downloads the source files once and checks their SHA-256
python3 build_table.py --check   # compares the stored files with a fresh build
```
| File | What it is |
|---|---|
| `calls.py` | Fixed source versions; translates their words. An unknown word stops the build |
| `single_cell.py` | The calls of Rodrigues 2026: fixed versions, joined for each study |
| `lineorigin_calls.tsv` | Our 31 stocks: call, reason if none, tumor A counts |
| `lineorigin_cells.tsv` | Our 86 single-cell studies, one sample each: call, `firm` or `ours alone`, reason if none, marks seen / readable for tumors A to D |
| `lineorigin_dna.tsv` | Our 10 studies read from DNA, one exome or genome each: call, `firm`, `ours alone` or `few marks`, reason if none, marks seen / readable for tumors A to D |
| `lineorigin_spatial.tsv` | Our 2 studies read from Visium slides: call, `firm`, how many slides, and marks seen / readable for tumors A to D in one of them |
| `lineorigin_pairs.tsv` | 16 stocks compared two by two, tumor D studies included: the evidence for tumors B and C. Rule: METHODS, "Tumors B and C" |
| `tumor_a_sites.tsv` | The 804 sites that define tumor A (GRCm39) |
| `studies.tsv`, `make_studies.py` | GEO numbers and titles, and the script that fetches them |
| `evidence.py`, `evidence_runs.tsv`, `evidence_changes.tsv` | The numbers behind the pictures, unchanged from Costa 2026 and Wilder 2026 |
| `checker/`, `test_checker.py`, `test_checker_cells.py`, `test_checker_dna.py`, `test_checker_worker.py` | The checker page, its marks, its example files and tutorial, and [how it was tested](checker/README.md) |
| `CHECKERS.md`, `check_0_2/` | The test of other checkers (0.2) |
| `CONJECTURE.md` | The conjecture and the grant behind this topic |
| `GUIDE.md` | How to read the page, and what every column means |
| `page.html` | Template of `index.html` |
| `figures/`, `make_figures.py` | Figures (needs matplotlib) and a screenshot |
| `test_*.py` | Tests (need pytest) |
