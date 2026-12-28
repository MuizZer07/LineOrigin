# Material of others

| Material | Author | Licence | What we changed |
|---|---|---|---|
| Study calls and notes in `table.tsv` (`costa_2026…`), some PubMed links | Gustavo Gilson Lacerda Costa, [mc38id](https://github.com/gustavolac/mc38id) | MIT, [text](LICENSES/mc38id-MIT.txt) | Calls translated into letters; notes rewritten in short, plain words |
| Study calls and notes in `table.tsv` (`wilder_2026…`), deposit dates, runs, paper titles and PubMed links | Jared Wilder, [doi:10.5281/zenodo.25548103](https://doi.org/10.5281/zenodo.25548103) | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) | Calls translated into letters; notes rewritten in short, plain words; one call not counted (PRJNA1129022) and two notes replaced, because the run is a control sample |
| Study calls, counts of marks and runs in `table.tsv` (`rodrigues_2026…`) | Lucas Farias Rodrigues, [doi:10.5281/zenodo.25575724](https://doi.org/10.5281/zenodo.25575724) | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) | Calls translated into letters; several samples of a study joined; notes are ours |
| Counts per sample in `evidence_runs.tsv` | Gustavo Gilson Lacerda Costa, [mc38id](https://github.com/gustavolac/mc38id), supplementary table 2 | MIT, [text](LICENSES/mc38id-MIT.txt) | A selection of columns, renamed; numbers unchanged |
| Read counts in `evidence_changes.tsv` | Jared Wilder, [doi:10.5281/zenodo.25548103](https://doi.org/10.5281/zenodo.25548103) | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) | A selection of columns, renamed; numbers unchanged |
| Answers of the checkers in `check_0_2/` | Made by us with [mc38id](https://github.com/gustavolac/mc38id) (MIT), [MC38-Check](https://github.com/Rahul-Gonal/MC38-Check) (MIT) and the rule and marker lists of [Wilder 2026](https://doi.org/10.5281/zenodo.25548103) (CC BY 4.0) | As named | The tools are not included. The rule of Wilder 2026 is written again in `run_sample.py` |
| Marker panel, target sites and rule in `docs/checker/` | Gustavo Gilson Lacerda Costa, [mc38id](https://github.com/gustavolac/mc38id), commit f2fb1c7 | MIT, [text](LICENSES/mc38id-MIT.txt) | Panel files unchanged. The standard rule is written again in JavaScript (`core.js`), without the mode for few reads |
| Some mutations of tumor A in `docs/checker/panel/lineorigin_marks.tsv` | [Schrörs 2023](https://doi.org/10.3389/fimmu.2023.1102282), Frontiers in Immunology | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) | Filtered, moved to GRCm39, written as 31-letter words, mixed with marks of our own |
| `docs/checker/vendor/fflate.js` | Arjun Barrett, fflate | MIT, text beside the file | None |
| Example reads in `docs/checker/examples/` | The depositors of [PRJNA1142004](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA1142004), [PRJNA849218](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA849218) and [PRJEB12925](https://www.ebi.ac.uk/ena/browser/view/PRJEB12925) | Public records of the sequence archives, whose [policy](https://www.insdc.org/policy/) is free and unrestricted access; the records name no licence of their own. Not covered by the licences of this repository | A selection of reads; names replaced by numbers, quality letters by a constant |
| Study titles, GEO series numbers | Depositors, through ENA and NCBI GEO | Public records | None |

Full references: [REFERENCES.md](REFERENCES.md).
