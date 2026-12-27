# References

## Sources of the calls
1. **Costa 2026.** Costa GGL. *Public sequencing data labelled MC38 come from at least four unrelated mouse tumors.* Working paper, 2026.
   https://github.com/gustavolac/mc38id (tool `mc38id`, panel and tables; used at commit `f2fb1c7de45d84ea83b119f8d1c4c72268c9bc07`). Tool, panel and tables: MIT.
2. **Wilder 2026.** Wilder J. *At least four unrelated tumors circulate under the name MC38, and one of them is a KRAS G12C cancer.* Preprint, Draft 17,
   Zenodo, 22 December 2026. https://doi.org/10.5281/zenodo.25548103. Code and tables:
   https://github.com/jaredwilder/mc38-at-least-four-unrelated-tumors (used at commit `1d55db64e3a87ba2815c89347e4dc136f21dd785`). CC BY 4.0.
3. **Rodrigues 2026.** Rodrigues LF. *MC38 single-cell immunotherapy audit: reproducibility data and manuscript* (v1.1.0). Zenodo, 23 December 2026. https://doi.org/10.5281/zenodo.25575724. Tables:
   https://github.com/birnayt/mc38-scrna-io-audit (used at commit `32f3e27146573b00c4d552b6044dd1b37b42d75f`). Tables: CC BY 4.0; code: MIT. Uses the marks of Costa 2026.

## Background
4. **Schrörs 2023.** Schrörs B, Hos BJ, Yildiz IG, Löwer M, Lang F, Holtsträter C, Becker J, Vormehr M, Sahin U, Ossendorp F, Diken M. *MC38 colorectal tumor
   cell lines from two different sources display substantial differences in transcriptome, mutanome and neoantigen expression.* Front Immunol. 2023;14:1102282.
   https://doi.org/10.3389/fimmu.2023.1102282

## Related work, not used for the calls
5. Gonal R. *MC38-Check* (command-line checker). 2026. https://github.com/Rahul-Gonal/MC38-Check. MIT. Tested in [CHECKERS](docs/CHECKERS.md) at commit
   `388cbc089616226075c409236d68e96033d78c2f`.
6. Privette S. *MC38 Literature, Cell-Bank and Marker-Expression Audit for Claude Conjectures #290* (v1.0.0). 2026.
   https://github.com/sirxcott/mc38-conjecture-290-audit. CC BY 4.0.

## The question
7. Claude Conjectures, item 290. *Public samples of the mouse cancer line MC38 may derive from at least four unrelated tumors.*
   https://conjectures.claude.com/genome-gazing/290

## Software used for our own check
8. Khan M. *Bio-STEWARD: Scientific Toolkit for Engineering, Workflow Assurance, Reproducibility, and Development* (v1.5.0). Zenodo, 2026.
   https://doi.org/10.5281/zenodo.25579246. Code: https://github.com/MuizZer07/Bio-STEWARD. MIT. By the author of LineOrigin. It froze the rule for comparing our
   calls with the sources ([METHODS](METHODS.md)). It checks declared rules, not whether the science is right.

## Data
Sequencing data: the depositors of each study, named by accession in `table.tsv`. Titles from the European Nucleotide Archive, series numbers from NCBI GEO,
both read on 25 December 2026; for the studies added in 0.3, and for dates that Wilder 2026 does not give, on 27 December 2026.
