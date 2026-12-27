# Files of the checker test (LineOrigin 0.2)

What it found, in plain words: [CHECKERS](../CHECKERS.md).

| File | Content |
|---|---|
| [PLAN.md](PLAN.md), [LEAKAGE.md](LEAKAGE.md) | The plan with all rules, frozen before the first test sample was run |
| `samples.tsv`, `controls.tsv` | The 89 samples; the four controls and seven look-alikes |
| `ranked.tsv`, `rejected.tsv` | The random order of the candidates; every rejected one with its reason |
| `archive_files.tsv`, `splits/` | Sizes of the archive files; the lists of 26 and 63 samples |
| `results.tsv`, `results.json` | Counts and intervals for each checker, by cell line |
| `calls.tsv` | One line for each sample and checker |
| `extra_samples.tsv` | Answers on the controls and look-alikes |
| `mc38_check_markers.tsv` | For MC38-Check: how many of each tumor's markers it found in each sample (`1/11`: one of eleven), and how often it counted them |
| `mixtures.tsv` | Smallest share named in the mixtures |
| `marks.tsv` | The marks of tumors B and C that LineOrigin looks for |
| `select_samples.py`, `choose.py` | Order and choice of the samples |
| `run_sample.py`, `mc38_check_posix.py` | Run the three outside checkers on one sample |
| `score.py`, `report.py` | From answers to outcomes, from outcomes to the tables |
| `mixtures.py`, `blend.c` | The mixtures |

**Public copies.** Names of internal folders and files are replaced in the documents and scripts; each changed file says so at the top and gives the SHA-256 of the frozen original. Nothing else is changed.
**Not included:** the script that runs LineOrigin's own alignment, because it needs earlier code that is not public yet. `report.py` therefore shows how the tables were made but cannot be run from this folder alone, and
`select_samples.py` needs a list of candidates that is not included.
