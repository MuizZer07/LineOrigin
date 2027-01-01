# Methods

## The combined table
One row per study (BioProject). We take the study calls of Costa 2026, Wilder 2026, Rodrigues 2026 and Barra 2026 from fixed versions of their tables, checked by SHA-256, and translate
their words into one vocabulary (`calls.py`). A word the script does not know stops the build.

| Agreement | Meaning |
|---|---|
| agree | At least two sources name the same tumor or line, and none names another |
| partly agree | One found more than one line and another a single one, or both say "another line" in different words |
| conflict | Two sources name different tumors or lines |
| one source | Only one names something |
| no call | None does |

A source that read a study without a call does not count against the others. That holds also for "not A", the final answer of Barra 2026 for 36 studies: in the two where another source names tumor A, PRJNA719748 and PRJDB38485, the page says it beside the verdict.

**Single cells.** Rodrigues 2026 read 10x single-cell libraries, one or two samples per study, with the marks of Costa 2026 and a rule for few reads: at least 5 marks of a tumor seen and p < 0.0001. We take over
every MC38 study that this source could read (49: 25 with a tumor, 24 without), not its control samples. 43 of them are new in the table. If the author's comparison shows that the stricter rule of mc38id for few reads does not name the
same tumor, or if the sample is not in that comparison, the note says so (6 studies). These calls are not independent of Costa 2026.

**Barra 2026 and French 2026.** Added on 31 December 2026. Barra 2026 read one RNA run of each study with marks of its own. Its limits for tumor A were fixed before its main round. The marks and groups for the other tumors were made after its author had seen data, without limits fixed before; its author calls them exploratory. In PRJNA807316 no read covers Kras G13R, so its call for tumor C rests on the other marks (84 of 134). We take the groups of its tables as they are; the 34 studies that it chose but gives no result for are left out. French 2026 has no table of studies: we took by hand the 29 that its text names by number (`french_calls.tsv`, with the place in the text). They are 28 of the 56 studies that get a tumor there, and one that could not be read. The others are given as totals only and are missing here. Both use letters or names of their own for the tumors, which we translated by their mutations. French 2026 marks its tumor B as an untested match, and found some RNA of tumor A in its samples of tumor C.

**Weak calls.** When two studies are compared, a call is "weak" if every source behind it is weak: a single-cell or DNA call that mc38id does not confirm, that was not compared with it, or that rests on few marks, a group of Barra 2026 other than A, or tumor B or C by French 2026.

**Our own single-cell calls.** We read one sample for each of 86 single-cell studies that name MC38 and had no call (67 of them new in the table). They come from 133 such studies that a search of the European Nucleotide Archive returned;
the others had a call, had been read in a test, or could not be read, and two (PRJDB36258, PRJDB38380) turned out not to name MC38 at all. The rule: a tumor is named if the method of our checker page names it in the sample, its signal is at least 1 % of that of a pure sample
and a tenth of the strongest line in the sample, and mc38id does not contradict it. A sample with fewer than 25 readable marks of A to D, or fewer than 5 of any of the four, counts as not read. List and rule were fixed before the first read. "Firm" (33 studies): mc38id, which we ran on the same reads,
names the same tumor, or "tumor B or MCA205" for B (7 of the 11 firm B calls). "Ours alone" (17): mc38id sees too little to name one. All else is no call (36).
*Test of the rule:* on 80 other public samples it named the same tumor as an earlier call in 28 of 29 MC38 samples, could not read one, and named no wrong tumor in the 46 others that it could read (exact 95 % interval: up to 7.7 %). An earlier version of the rule had failed such a test
(3 of 26 MC38 samples with a wrong or an extra name, 1 of 41 others called MC38). Not tested: tumor D, mixtures, and tumor B against MCA205. The 86 studies themselves are no test, as their tumors were not known.
*Same reads twice:* PRJEB82211 holds the reads of a sample of PRJEB32398, and PRJNA1222393 those of a sample of PRJNA1223387. They are marked and are no further evidence.

**Our own calls from DNA.** We read one exome or genome for each of 10 studies that name MC38 and were not in the table. An eleventh (PRJNA1444147) had too few readable marks and is left out. The rule: a tumor is named if the method of our checker page names it, at least 3 % of its readable marks are mutated,
and at least a tenth of the share of the strongest line, and mc38id does not contradict it. A sample with fewer than 25 readable marks of A to D, or fewer than 5 of any of the four, counts as not read. We read the first million spots, or 250,000 from each of four places if the start shows too few marks.
*Test of the rule:* fixed first, then run once on 59 other public DNA samples. All 6 samples of tumor A were named A. Of 53 samples of other lines or normal tissue 50 could be read, and none was called MC38; from the start of the file alone 49 could be read (exact 95 % interval: up to 7.1 %, if they were independent; five come from one study). mc38id, run by us on the same reads, did as well.
*Not tested:* tumors B, C and D, because we found no DNA of a study known to hold them; genomes of MC38, as all six were exomes. The marks were found mostly in RNA; part of those of tumor A comes from exomes. "Firm" (7 studies): mc38id names the same tumor. "Ours alone" (PRJNA1145300): it sees too little. "Few marks" (PRJNA1110293, tumor B): both name it, on 6 of 14 of our marks.
*Seen before:* the tables of Wilder 2026 hold a look at the DNA of six of the ten, without a call in the final list of studies: "published MC38" for four that we call A (one from another run), "lacks" the mutations for PRJDB41227, "not readable" for another run of PRJNA1110293. One run (SRR15400744, Kerafast) was a control in our own earlier work.

**Our own calls from Visium slides.** We read 9 MC38 slides of 2 studies (PRJNA872761, PRJNA1142005) that were not in the table: the gene reads of the first 2 million spots of each file, by the rule for single cells, unchanged. A study is in the table as tumor A because at least one of its slides in the test below was named A, and no slide labelled MC38 was named otherwise or contradicted by mc38id. "Firm": mc38id names A in at least one of the test slides (in 6 of all 9, with its mode for few reads; it sees too little in the others). PRJNA872761 also has B16 slides; the three that we read were named B16.
*Test of the rule:* fixed first, then run once on 53 public slides. All 4 MC38 slides were named A; they are among the 9 above. Of 49 slides of other tumors or normal tissue 45 could be read, and none was called MC38 (exact 95 % interval: up to 7.9 %, if they were independent and drawn at random, which they are not). 15 of the 45 ended as "cannot be told"; without them it is 0 of 30, up to 11.6 %.
*Weak point:* the 4 slides are new, but both studies had been looked at in a first trial, and for PRJNA872761 the tumor was known only from our own marks there. *Not tested:* tumors B, C and D, mixtures, little tumor. Kits with probes cannot show a mutation.

**Notes** beside a call are our short versions of what the source says, not quotes. "More than one" covers two cases, and the note says which: two lines in one
sample, or different samples of a study with different tumors.

**Control samples.** In three studies the run that Wilder 2026 read is a sample of another cell line, by its own label: PRJNA1129022 (CT26), PRJEB127440 (CMT93) and
PRJNA874066 (B16). These readings say nothing about the study's MC38. One of them had a call (CT26), which we do not count.

**Weak and strong calls.** `wilder_2026_sites` shows how many of the readable tumor A sites are mutated. A call of A needs 10 % of them, so in shallow data it can rest on
one to three sites.

## Our own calls: 31 stocks analysed, 26 with a call
**Selection.** Public GEO series labelled MC38, in a fixed order; one series per laboratory; cultured, untreated or control cells where available; paired RNA
sequencing of at least 15 million read pairs. One sample per laboratory, plus a stated Kerafast stock as positive control.

**Reading.** `bwa mem` 0.7.19 against GRCm39; `bcftools mpileup` 1.25 with mapping and base quality of at least 20. A site is readable with 10 reads. A
mutation is carried with 2 supporting reads and 5 % of reads.

**Tumor A.** 804 mutations found in exomes of both published MC38 stocks (Kerafast and Leiden; see Schrörs 2023) and in neither normal exome. A stock is
inside if the lower 95 % limit of its share is at least 50 %, outside if the upper limit is at most 10 %. Fewer than 100 readable sites: no call.

**Tumors B and C.** For each outside stock we list its own mutations and look for them in the other outside stocks. "Same group": in at least one direction, 20 or
more are carried and the lower 95 % limit is above 10 %. "Different": the upper limit is at most 10 % in both directions. All "different" pairs share at most 1.1 %; all "same group" pairs share
about 86 % or more in one direction. One B stock (PRJNA1294882) has about twice as many own mutations as the others, which carry 42 to 45 % of them; it carries most of theirs. The letters B and C follow Costa 2026.

**Also in the pair comparison.** Two A stocks from the 31 (PRJNA723843, PRJNA1457124), as controls, and both tumor D studies (PRJNA698537, PRJNA1378553),
which are not among the 31. We did not choose the D studies by our own rule, so we give them no call.

**No call:** 3 stocks have too many inherited differences from C57BL/6 mice (one of them only slightly over our limit), 1 has too few readable sites, and in 1 the
sample read shows macrophage genes.

**What you can check.** `lineorigin_calls.tsv`: each call with its tumor A counts. `tumor_a_sites.tsv`: the 804 sites. Four of them are inherited variants of other mouse strains in the panel of Costa 2026 (1:59886326, 4:137948984, 6:39377390, 10:87927695); they are too few to change a call. `lineorigin_pairs.tsv`: for each pair of
stocks, how many of one's own mutations the other carries; this is the evidence for B and C. Not included yet: the code that read the sequencing data, and the
lists of each stock's own mutations.

**Status.** Exploratory. The rules for tumor A were amended once after first results were seen, because a control demanded exact equality that the method cannot give. No call changed.

## Do our calls agree with the sources?
For 16 stocks we fixed the rule before we looked up what the sources say. We froze the plan, the comparison script and our own calls with Bio-STEWARD 1.5.0 [10], which stores a fingerprint of each file and reports any later change. Its record is in our development history, which is not public, so you still have to take our word. Rule: "consistent" needs at least 8 comparable stocks, 3 of them not tumor A, and no disagreement.

| | Stocks | Agree | Disagree |
|---|---|---|---|
| **Compared for the first time** | 16 (9 A, 6 B, 1 C) | **16** | 0 (upper end of the two-sided 95 % interval: 21 %) |
| Compared before the rule was fixed | 9 | 9 | 0 |
| Costa 2026 built markers from the same study | 1 | 1 | 0 |

- Always answering "A" would have agreed for 9 of the 16.
- For B and C the 16 rest on Wilder 2026 alone; Costa 2026 did not read those studies.
- In 4 of the 16, Wilder 2026 read the same run as we did; in 12, another run of the same study.
- Agreement on A is not fully independent: our markers and Wilder's come from the same published stocks.
- Tumor D was not part of this check.

`lineorigin_calls.tsv` marks each stock's set (`check_set`), so the counts can be repeated.

## The test of the checkers (0.2)
Question, samples, numbers and limits: [CHECKERS](docs/CHECKERS.md). Rules: [the plan](docs/check_0_2/PLAN.md), frozen with Bio-STEWARD [10] before the first test sample was run. In short: 89 public RNA samples
labelled as six other mouse tumor lines or four normal tissues, one per study, taken in the order of a hash of the study number after the archive record was read. The first 15 million reads or read pairs. The outside
checkers at fixed versions with their own settings; Wilder's rule as we wrote it down from the authors' scripts. A call counts as false if tumor A, B, C or D is named, alone or in a mixture. Exact 95 % intervals. Exploratory: no hypothesis was tested.

## The CT26 page
**Which studies.** On 2026-12-31 we asked ENA for mouse RNA-Seq runs with CT26 or CT-26 in sample title, study title, cell line or experiment title. In 174 studies the sample title or cell line of a run names it. 48 were left out by their records: single cells, sorted immune cells, other tissue, too few reads, contradicting records, and 7 in which "CT26" is circadian time 26.
**Which sample.** One run for each of the other 126: first those whose title looks like a control (untreated, but also vehicle, control antibody, scrambled or empty vector), then a culture, then by a fixed hash. **Reading.** The first million spots, counted with the marks and rule of the ten mouse lines and with the check for MC38 (next section), nothing changed. All 126 were read once.
**Fixed before.** List, marks, rules and what counts as passed: at least 9 in 10 of the cultures of studies new to us that could be judged must be named CT26 and nothing else. 45 of 47 were. Tumors were not in the earlier test of the rule and do not count for this. Some studies come from the same laboratory.
**Not CT26?** Seven samples could be judged and did not show CT26 clearly. For these a second sample of the study (another sample number and title) decides whether the study is listed: only if both say the same, or if the second one is named CT26 and nothing else. In four studies both samples show the same other line (4T1 twice, EMT6, MC38 tumor A), in one neither shows a line, and in one the second sample is named CT26 and nothing else, while in the first only one of our two checks named CT26. One is not settled: it is counted on the page, but not named there.

## The B16 page
Made like the CT26 page, with these differences.
**Which studies.** On 2026-12-31 the sample title or cell line of a run named B16 in 538 studies. 266 were left out by their records: among them single cells, sorted immune cells, other tissue, too few reads, and studies in which "B16" is the name of a well, a mouse or a sample. One run for each of the other 272 was read once, the first million spots.
**Few marks.** The panel has 35 marks for B16 (142 for CT26), so many samples can show only a few. The rules therefore held two further answers, "a few marks of B16" and "no marks". Among other conditions, both needed at least 10 marks of B16 to be expected at the depth of the sample, so that a thin sample is not taken for one without B16. No sample got either of them. A line can still be named with fewer than 10 expected marks, if its marks reach what the rule asks.
**Result.** Of 142 cultures from studies new to us that could be judged, 131 (92 %) were named B16 and nothing else; the limit fixed before was 9 in 10. 2 more could not be judged. Of the 11 others, 10 were named B16 by the check for MC38 alone, and one B16 and a second line. Some studies are parts of one project.
**Second samples.** 18 first samples were named something else (3) or named B16 by the check for MC38 alone (15). Rules for the second samples were fixed before those were read. Together: MC38 tumor A in both samples (1 study), B16 and MC38 tumor A in both (1), B16 in the second and a weak sign in the first (2), a weak sign of B16 in both (12), not settled (2). In the samples with a weak sign fewer than 10 marks of B16 were to be expected at this depth; that is no limit of the rule, but makes a name unlikely.
**Not listed.** The two studies that are not settled, and one whose record speaks of RNA from single cells. They are counted on the page, but not named.

## The checker for your own samples
**Marks.** About 8,500 mutations as words of 31 letters, for tumors A to D and seven other mouse lines, most of them found in our own alignments (some of tumor A are from Schrörs 2023 [6]), and kept only if absent from the build samples of the other lines; marks that B and MCA205 share form a list of their own. **Rule.** Each mark adds evidence for or against a line, weighed by how often it is seen in
the samples used for building. A name needs a fixed score and marks in at least 4 places. Tumor B and MCA205 are told apart by marks that only one of them has; if these do not decide, the answer is "tumor B or MCA205". Beside it stands the standard rule of mc38id with its own marks, without its mode for few reads.

**Test.** Marks, rule and the claims to be tested were frozen with Bio-STEWARD [10] before 56 public samples were read once. Four of six claims were met. Numbers, failures and limits: [the checker](docs/checker/README.md). For single cells, spatial data and DNA the page uses the rules described above for our own calls. For DNA it reads only the start of the files, not four places.

**Ten other mouse lines.** For bulk RNA the page also looks for B16, LLC, E0771, Hepa1-6, MB49, CT26, 4T1, Pan02, RENCA and EMT6, in the first million reads or read pairs. It has 629 marks of our own, found in public RNA runs of several institutes a line and absent from the build samples of the others. For each line the rule compares two explanations of the reads at its marks: the line makes up some share of the sample, or all mutant letters are reading errors. A name needs a score of 21.6, mutated marks in 5 genes and a share of a tenth. Marks, rule, samples and claims were fixed before 91 public samples (46 cultures of the lines and 45 others) were read once; all four claims were met. [Numbers and limits](docs/checker/README.md#ten-other-mouse-lines).

## Made with AI
Code, analysis and text were written with Claude (Anthropic) under human direction. Costa 2026 states that its analysis, code and text were produced by Claude
under the author's direction; Wilder 2026 states that its analysis code was written with Claude and that every number was computed by deterministic code. The three analyses are therefore less independent than three laboratories would be.
