<!-- Public copy: names of internal files and folders are replaced, nothing else. SHA-256 of the frozen original: 07c6ce5705ef1a85c68fddf8aca7737fdc795790c96d0f622fc6191f33b26c8e -->
# Plan of 0.2: how often do MC38 checkers see MC38 where there is none?

2026-12-25, changed 2026-12-26 · **approved by Muiz with all changes, frozen as `check-0.2`** · EXPLORATORY: an estimate, no hypothesis is tested · the checkers have run on the four MC38 controls only, on no test sample

**Incident, 2026-12-26, 01:03:** one test sample, SRR29092212 (B16, also a background of the mixtures), was downloaded and unpacked by mistake: a test of the script expected a refusal
that had just been moved. The test was stopped by its time limit while the reads were being joined into one file, the step before the checker starts, so **no checker ran on it and
nothing about its reads was looked at beyond file sizes and the last read**. The files were deleted. Muiz decided on 2026-12-26 that the sample stays in the list. Since then the scripts refuse all test samples and
look-alikes until Muiz's GO is written into `GO.txt`, and tests cannot download anything.

## Questions
1. **False calls (primary).** Of samples that are not MC38, how many does each checker call MC38?
2. **Mixtures (secondary).** What is the smallest share of MC38 reads that each checker still names?

**Not a question:** whether a checker names the *right* MC38 tumor. We found too few samples of independently known origin for that.

## Checkers
| | Version | Run as | Setting |
|---|---|---|---|
| **mc38id** (Costa 2026) | `f2fb1c7` | its own program | standard rule. Low-depth mode reported beside it |
| **MC38-Check** (Gonal 2026) | `388cbc0` | its own program | its default, the first 1,000,000 reads. **Changed:** all reads only on the four controls |
| **Wilder 2026** | `1d55db6` | the written rule and marker lists, run by us; it is not a packaged tool | first 6,000,000 reads of each file, which are the first 6,000,000 spots as in the count script, except in the one file with single reads |
| **LineOrigin** | our 0.1 method | alignment, on 26 samples only (cost) | A: the 0.1 rule. B, C: **a simplified screen**: the marks of one reference stock each are looked for in the sample, with the limits of 0.1. 0.1 itself also compares in the other direction and has entry checks. D: not tested |

Each gets reads from the same files. No setting is changed after a result is seen.

**Known before the start, so not a discovery:** Lewis lung carcinoma (LLC) carries Kras G12C, like tumor B. Wilder's written rule calls such a sample the G12C tumor;
Wilder 2026 reports one such case and corrects it by hand. We report the rule as written, and beside it the rule with their extra marks for this tumor.

## Samples, 89 in all, one per study
| Set | Samples |
|---|---|
| Other tumor lines | LLC 20; B16, 4T1, Pan02, Hepa1-6 10 each; EMT6 9 |
| Normal C57BL/6 tissue | liver, spleen, colon, skin 5 each |
| **Look-alikes, shown apart** | CT26 (2 unused studies) and MCA205 (up to 5 studies already used by a checker). Not in the main number |
| **Controls that must work** | one MC38 sample each of A, B, C and D on which Costa 2026 and Wilder 2026 agree |

LLC is doubled because it is the most likely to be mistaken for tumor B.

**Choice.** [ranked.tsv](ranked.tsv) orders the candidates by a hash of the study number. From the top, the archive record is read by hand, and the first that pass are taken.
A sample passes if its record names the line or tissue, and it is bulk RNA of that line or its tumor. It fails if:
- it is sorted immune cells, vesicles or a co-culture;
- it is a different line derived elsewhere;
- its study also contains MC38;
- a Kras, Trp53, Apc or Ptpn11 mutation was engineered into it.

Every rejection is listed with its reason. This happens **before** any checker runs. If a group runs out, it stays smaller.
Seen already in the draft order: "LLC 46" from a study of new Kras G12C lung lines, and "4T1" on bone-marrow cells. Both should fail.

## Reads
The first 15 million reads or read pairs of each run. FASTQ files are deleted after counting; counts, commands and checksums stay.

**Every read is accounted for** ([blend.c](blend.c), `check`): each record is whole, spot numbers rise, and the spots found are those that the archive tool reports. In all 89 records
the archive gives at least 15 million spots. One file (SRR25591125) also holds spots with only one of the two reads; these reads are counted as they are. The mixtures need complete pairs. LineOrigin needs every spot complete: both reads, or the one read of a single-read file (one of its 26, SRR18294360).

**Attempts:** a sample gets at most 3 attempts per script, and each is written to `attempts.tsv`, whatever came out of it. An answer that was given is kept; only a checker that failed runs again. A stop from
outside (disk, power) is not an attempt. Each result names the archive file, the programs and the script version that made it, and results of different versions are never combined.
The scripts run one after the other. [report.py](report.py) gives no number before every sample is finished and the controls are right. MC38-Check on all reads writes a file of its own and cannot change another answer.

## Outcomes
| Outcome | Meaning |
|---|---|
| **false call** | the checker names tumor A, B, C or D, alone or in a mixture. A shared or trace signal is shown but is not a call |
| **correct** | it names no MC38 tumor and had enough reads by its own rule |
| **no answer** | by its own rule it cannot tell: too few reads or marks, for LineOrigin also a share between its limits |
| **failed** | it did not run, or did not see exactly the reads that it should. Counted and shown, never dropped. It may be run again with the same command |

**Unclear answers, decided now:**
- MC38-Check names a tumor and says "insufficient depth": false call. "Mixed/Contaminated": false call.
- mc38id names only another line: correct, also if it could not read all MC38 groups, because its own answer is not "insufficient coverage".
- LineOrigin: too few readable marks, or a share between its limits: no answer.
- Wilder's rule with the extra marks clears a sample only if both marks can be read (8 reads) and both are absent (under 2 mutant reads).

- **Main number:** false calls out of all samples, per checker, with the exact 95 % interval. Always shown with the number of "no answer", so that a checker that never answers does not look good.
- Shown per line as well, and LLC separately. LineOrigin's 26 samples are compared with the others on those same 26: the first ones of each group in the hash order,
  LLC 7, each other line 3, each tissue 1 ([report.py](report.py)). 4T1 and EMT6 are not C57BL/6 and will probably be turned away by its strain check; this is shown as its own column.
- The rate describes this chosen mix, in which LLC is doubled. It is not the rate in public archives.
- **A false call may be a wrong label in the archive.** The main number keeps every sample. A second number leaves out samples whose label is **contradicted**, by a fixed rule:
  two of the three outside checkers name the same MC38 tumor, **and** mc38id can read at least 10 marks of the labelled line but finds under 8 % of them. mc38id has such marks for
  LLC, B16, Pan02 and 4T1 only. "Contradicted" is not proof: the marks may be silent. Every such sample is listed.
- mc38id's low-depth mode has its own row. The controls and look-alikes are in a table of their own.

**What 0 false calls would mean:** 0 of 89 still allows a rate up to 4.1 %; 0 of 20 (LLC) up to 16.8 %; 0 of 26 (LineOrigin) up to 13.2 %.

## Mixtures
- Reads of the four control samples are blended into two backgrounds that are not MC38: one normal spleen, one B16 sample. 15 million reads or pairs each.
- Shares of MC38 reads: 50, 20, 10, 5, 2 and 1 %, three random draws each (seeds 1, 2, 3): 144 mixtures. Plus the two pure backgrounds.
- **Smallest detected share:** the lowest share at which all three draws name the right tumor, and so do all higher shares.
- **Shown on real reads of two controls, 2026-12-26:** added counts and counts of a really blended file are identical, k-mer by k-mer, for two shares and both k-mer lists
  (`mixtures.py proof`, 4 million pairs). Rehearsed with tumor A in tumor B: the whole chain runs.
- Shares are of reads, not of cells. The tumor's name rests on agreement between checkers. The control samples were used by the checkers before, which favours them.
- LineOrigin is left out: it has no rule for mixtures.
- **Backgrounds**, chosen from the archive record alone: the first spleen and the first B16 sample in [samples.tsv](samples.tsv) with paired reads of about 2 x 150 bases, like the
  controls, and at least 15 million pairs. These are SRR14056704 and SRR29092212, both first in their group.
- **How it is blended** ([blend.c](blend.c)): each position in the file gets a random number from the seed. Below the share, the blend takes the read pair of the MC38 sample at that
  position, otherwise the one of the background. A smaller share is part of every larger one. The share is met on average, not to the read.
- mc38id and Wilder's rule see only counts, so their blends are added up from the counts of seven groups of positions. MC38-Check gets a real blended file.
- **What counts as naming:** the checker names exactly the right tumor, also with a "low fraction" note. "Mixed" without a name does not count. Naming a second MC38 tumor does not count
  and is reported as a wrong name.
- A checker that names an MC38 tumor, or says "mixed", in the pure background is not scored on that background.
- Wilder's rule is used as written, without the extra marks. A missing blend stops the report.

## Changes since the approval of 2026-12-25
**Accepted by Muiz on 2026-12-26**, those from the second review and the third check in later answers the same day. No test sample had been run when they were made.
| Change | Reason |
|---|---|
| 89 samples in place of 90 | one group ran out ([rejected.tsv](rejected.tsv)) |
| LLC sample SRR14078102 replaced by the next in the order, SRR36897807 | it is a co-culture, which the rules exclude. Missed in the first reading, found by the review |
| LineOrigin's 26 samples are now named, by a fixed rule | the approved plan gave only the number |
| Unclear answers, and what proves a wrong label, are decided | the approved plan left them open |
| Every step checks that it saw all reads; a sample without a result is "failed" | the review showed that a cut-off file could have been counted as "correct" |
| MC38-Check on all reads only for the controls | about 10 minutes for each sample. On all four controls the answer was "Mixed/Contaminated", also for pure tumor A, B, C and D |
| MC38-Check cannot be expected to find tumor C in its default setting | it has one marker for C, seen 14 times in 30 million reads of the control, so about 0.5 times in 1 million. The control of C was missed. The cause is known and is not our installation; its result for C is shown with this note |
| Reads come from the public mirror of the archive at Amazon | faster; same archive files |
| LineOrigin: B and C by a simplified screen, "mixture" is a possible answer, and samples that fail the mouse strain check are counted as an outcome of their own | the first draft of the script was looser than 0.1 |
| Wilder's rule: both DNA strands are counted | our script counted one strand until 2026-12-26. Now 95/109 and 1/119, as published, and 1/110 against 1/111 for the third. The one missing site is not explained; neither is 49 of 70 Kras G12C reads against the published 50 of 72. No call changes |
| Spots with only one read are counted, not refused | one liver sample (SRR25591125) has them; the first fix would have called it "failed" |
| At most 3 attempts for a sample; answers are kept; no number before all are finished and the controls are right | second review: the first version left room to choose |
| A fixed rule for contradicted labels, computed by the script | second review: the first wording left the marks and limits open |
| Mixtures take only the six planned sources, checked by file | second review: a wrong file could have been scored |
| The download is 228 GB, and 66 GB again for LineOrigin | measured from the archive files; the first estimate counted only parts of them |
| Every attempt counts, also one that fails in the same way again. MC38-Check on all reads has a file of its own. A wrong name for a control stops the report, also in mc38id's low-depth mode, and also MC38-Check on C, which may only name nothing | third check by Codex: the first version could miss these |
| A failed third checker does not keep a label from being called contradicted; a full disk is not an attempt; reads of another run, or a missing second read file, stop a sample | third check by Codex |

## When to stop, and how to read it
- **One exception, accepted by Muiz on 2026-12-26:** MC38-Check misses the control of C for the known reason above. It is still scored, with this note.
- **Stop:** a checker misses the control of a tumor that it claims to name. The cause is found first; it is not scored on a broken installation.
- **Reading, per checker:** "no false call seen" (0), or "false calls seen" (1 or more, each listed). No ranking and no winner: the samples are too few for small differences.
- Everything is reported, our own failures included.

## Cost
| | Estimate | Basis |
|---|---|---|
| Download | about 324 GB in passing: 228 for the 89 samples, 66 again for LineOrigin, 16 for the look-alikes, 14 for the mixtures | **measured**: sizes of the 89 archive files ([archive_files.tsv](archive_files.tsv)); the largest has 6.6 GB. Each is deleted after use |
| Three read-counting checkers | about 4 hours for 89 samples | **measured** on the four controls: 114 to 157 seconds each, half of it download; the test files are 9 % larger on average |
| LineOrigin on 26 samples | about 9 hours; up to 14 on a busy Mac | **measured** on the controls A, B and C with the final version: 18, 22 and 20 minutes with download. An earlier version took 32 minutes for B on a busy Mac, with 5.4 GB of memory |
| Mixtures | about 40 minutes | **measured**: counting one source 142 and 179 seconds (6 sources), one tumor in one background 141 seconds (8 of them) |
| Disk at the peak | about 35 GB of 72 GB free | the source files of the mixtures and one alignment at a time; no sample starts below 45 GB free. If less than 25 GB are free after unpacking or after an error, the run stops, and this is not an attempt |
| Memory | about 7 GB of 16 GB | alignment peak in an earlier run of ours |
| Money | 0 | all local, no paid service |

The measured times come from control samples only, never from test samples. On control B, LineOrigin found 1,529 of 1,559 marks of tumor B, 6 of 206 of A and 0 of 557 of C, and named B.

## Controls, run with the final version on 2026-12-26 before the freeze
| Control | mc38id, standard and low-depth | MC38-Check | Wilder's rule | LineOrigin | MC38-Check on all reads, only shown |
|---|---|---|---|---|---|
| A, SRR37568556 | A, A | A | A, 95 of 109 sites | A, 196 of 213 marks | Mixed/Contaminated |
| B, SRR35645991 | B, B | B | B, 1 of 119 | B, 1,529 of 1,559 | Mixed/Contaminated |
| C, SRR30576342 | C, C | names nothing (the accepted exception) | C, 1 of 110 | C, 565 of 592 | Mixed/Contaminated |
| D, SRR13594945 | D, D | D | D, 2 of 100 | not tested | Mixed/Contaminated |

All are as this plan requires, by the same check that `report.py` uses. Each needed one attempt.

## Benchmark contract
A file that is not public states question 1 for Bio-STEWARD: sample lists ([splits/](splits/)), checkers with
versions, measures, exclusions and output files. LineOrigin is the candidate and the others are the baselines, compared on the 26 samples that all of them get.
It declares no test, no threshold and no ranking. The mixtures are described only here.

## Independence
We test our own method next to those of others, on samples that we chose. Against this: the order comes from a hash, the rules are frozen, the authors' own programs are used, and all outputs are published.
Suggested: show Costa, Gonal and Wilder the frozen plan before the run. **Muiz decides.**

## Steps
1. Muiz approves this plan, or changes it.
2. Read the records by hand; write the final sample list, the scripts with tests, and the Bio-STEWARD benchmark contract.
3. Timing trial and controls.
4. Independent review by Codex, then freeze.
5. Run. Muiz gets the measured time first.
6. Report. Publishing it needs its own GO.

Claude Code (VS Code extension) · Anthropic · `claude-opus-5-6` · limitations: written by the same agent that built 0.1; reviewed four times by Codex on 2026-12-26; the fixes after the fourth review are tested but not reviewed
