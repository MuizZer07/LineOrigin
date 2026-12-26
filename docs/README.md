# Lookup: which tumor was a study's MC38?

Open [index.html](index.html) in a browser; it needs no server. The same data as a table: [table.tsv](table.tsv), one row per study (BioProject).

| | Studies |
|---|---|
| Read by at least one source | 405 |
| One of tumors A to D named | 275 |
| Named by two or more sources, which agree | 92 (88 of them A to D) |
| Partly agree (for example one found two tumors, the other one) | 4 |
| Conflict | **0** |
| No source names a tumor | 119 |

"Agree" includes our own calls. Costa 2026 and Wilder 2026 name the same tumor in all 79 studies where both name one of A to D.

## Columns
- `tumor`: A, B, C, D, `other` (another line or tumor), `mixed` (more than one), `none`; empty if sources conflict. `agreement`, `named_by`: how that was reached.
- `costa_2026`, `wilder_2026`, `lineorigin`: each source's call; `_note` is our short version of what it adds. Empty: the source did not read the study.
- `wilder_2026_sites`: mutated / readable tumor A sites in the run that Wilder 2026 read.
- `pmid`, `paper`: as linked by the sources, not checked by us. `paper_note`: retracted papers, checked in PubMed on 2026-12-25.

## Rebuild
```bash
python3 build_table.py           # downloads the source files once and checks their SHA-256
python3 build_table.py --check   # compares the stored files with a fresh build
```
| File | What it is |
|---|---|
| `calls.py` | Fixed source versions; translates their words. An unknown word stops the build |
| `lineorigin_calls.tsv` | Our 31 stocks: call, reason if none, tumor A counts |
| `lineorigin_pairs.tsv` | 16 stocks compared two by two, tumor D studies included: the evidence for tumors B and C. Rule: METHODS, "Tumors B and C" |
| `tumor_a_sites.tsv` | The 804 sites that define tumor A (GRCm39) |
| `studies.tsv`, `make_studies.py` | GEO numbers and titles, and the script that fetches them |
| `evidence.py`, `evidence_runs.tsv`, `evidence_changes.tsv` | The numbers behind the pictures, unchanged from Costa 2026 and Wilder 2026 |
| `GUIDE.md` | How to read the page, and what every column means |
| `page.html` | Template of `index.html` |
| `figures/`, `make_figures.py` | Figures (needs matplotlib) and a screenshot |
| `test_*.py` | Tests (need pytest) |
