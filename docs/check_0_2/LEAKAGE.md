<!-- Public copy: names of internal files and folders are replaced, nothing else. SHA-256 of the frozen original: 5919c1f67cbd6f3cb297e90f2c69a047545c0f250a0a7a1c8cd2140081298fba -->
# Leakage questions of the 0.2 check
2026-12-26 · answers accepted by Muiz · written before any test sample was run

| Question | Answer | Basis |
|---|---|---|
| Near-identical samples | **unknown** | one sample per study; the reads were not compared |
| Laboratory or batch tied to the label | **unknown** | each sample is from another study; the laboratories were not looked up |
| Anything fitted on the test samples | not applicable | nothing is fitted |
| Label used by a checker | not applicable | the checkers see only reads |
| Settings chosen on the test samples | not applicable | settings are the tools' own or fixed in the plan; no test sample has been run |
| Hidden groups, such as one laboratory | **unknown** | not looked up |
| Samples used in earlier comparisons | checked | search below |

## Search for earlier use
A script (not public) looks for the run and study numbers of all samples in the repositories of the three outside checkers, in our 0.1 data and in our earlier analyses.
None of the 89 test samples is named. The four controls and five of the seven look-alikes are, as the plan says.
Limit: it finds run (SRR) and study (PRJ) numbers only. A study named only by its GEO number (GSE), or used without being named, would be missed.

```
606 files searched
matched: 0 of 26 named before
rest: 0 of 63 named before
look_alikes: 5 of 7 named before
   MCA205 SRR30315327 PRJNA1150178 ['mc38id/analysis/tables/paper_numbers.py', 'mc38id/analysis/tables/three_group_sharing.py', 'mc38id/paper/supplementary_tables.md', 'mc38id/tables/supplementary_table_4_B_MCA205_alignment.tsv'] (5 files)
   MCA205 SRR15738869 PRJNA761355 ['mc38id/analysis/tables/paper_numbers.py', 'mc38id/analysis/tables/three_group_sharing.py', 'mc38id/paper/supplementary_tables.md', 'mc38id/tables/supplementary_table_4_B_MCA205_alignment.tsv'] (5 files)
   MCA205 SRR14878095 PRJNA738675 ['mc38id/analysis/tables/paper_numbers.py', 'mc38id/analysis/tables/review_checks.py', 'mc38id/analysis/tables/three_group_sharing.py', 'mc38id/paper/supplementary_tables.md'] (6 files)
   MCA205 SRR22135545 PRJNA893858 ['mc38id/analysis/tables/paper_numbers.py', 'mc38id/analysis/tables/three_group_sharing.py', 'mc38id/paper/supplementary_tables.md', 'mc38id/tables/supplementary_table_4_B_MCA205_alignment.tsv'] (5 files)
   MCA205 SRR14421589 PRJNA727297 ['mc38id/analysis/tables/paper_numbers.py', 'mc38id/analysis/tables/three_group_sharing.py', 'mc38id/paper/supplementary_tables.md', 'mc38id/tables/supplementary_table_4_B_MCA205_alignment.tsv'] (5 files)
controls: 4 of 4 named before
   MC38-A SRR37568556 PRJNA1434342 ['LineOrigin 0.1/GUIDE.md', 'LineOrigin 0.1/evidence_changes.tsv', 'LineOrigin 0.1/evidence_runs.tsv', 'LineOrigin 0.1/index.html'] (29 files)
   MC38-B SRR35645991 PRJNA1335378 ['LineOrigin 0.1/GUIDE.md', 'LineOrigin 0.1/evidence_changes.tsv', 'LineOrigin 0.1/evidence_runs.tsv', 'LineOrigin 0.1/index.html'] (21 files)
   MC38-C SRR30576342 PRJNA1157863 ['LineOrigin 0.1/GUIDE.md', 'LineOrigin 0.1/evidence_changes.tsv', 'LineOrigin 0.1/evidence_runs.tsv', 'LineOrigin 0.1/index.html'] (23 files)
   MC38-D SRR13594945 PRJNA698537 ['LineOrigin 0.1/evidence_changes.tsv', 'LineOrigin 0.1/evidence_runs.tsv', 'LineOrigin 0.1/index.html', 'LineOrigin 0.1/lineorigin_pairs.tsv'] (47 files)
```
