# The checker for your own samples, and how it was tested

The page reads RNA and DNA sequencing files inside your browser and says which MC38 tumor they show. The files are not uploaded. For bulk RNA it also looks for [ten other mouse lines](#ten-other-mouse-lines), with marks and a rule of their own.
It gives two answers: ours, from our own marks and rule, and that of [mc38id](https://github.com/gustavolac/mc38id) (Costa 2026) by its standard rule.

## The test on bulk RNA
Marks and rule were fixed first. Then 56 public samples, not used to build them, were read once: the first million read pairs of each (or single reads), with random smaller parts and with mixtures of tumors A to D in spleen or colon.
mc38id ran on the same reads, with its extra mode for few reads. Every answer: [test_answers.tsv](test_answers.tsv).

| What we had claimed before | Result | Ours | mc38id |
|---|---|---|---|
| Whole samples of A to D right, at least as good | met | 17 of 17 | 16 of 17 |
| Other samples named A, B, C or D, not more often | met | 0 of 39 | 0 of 39 |
| Few reads (25,000 to 500,000 pairs), A to D right, better | met | 94.4 % | 86.0 % |
| Little tumor (1 to 20 % of the reads), A to D right, better | met | 78.7 % | 54.9 % |
| Tumor D at 1 %, at least as good | met | 61 of 80 | 43 of 80 |
| Six other lines with few reads, better, and no more wrong names in whole samples | **not met** | 77.2 %, one wrong name | 34.0 %, none |
| Estimated share of the tumor within a factor of 1.5 | **not met** | A reads as half | not compared |

Few reads and little tumor were one claim, so these are six claims, four of them met.

## What to know before you trust it
- **LLC.** Our marks for Lewis lung carcinoma are not specific. With few reads they named Hepa1-6 liver cells LLC in 294 of 400 draws (all four samples), one of four whole Hepa1-6 samples, and one 4T1 sample "4T1 and LLC". The page therefore says only "possibly LLC" unless mc38id names it too. This was changed after the test.
- **Hepa1-6.** Our marks for it found none of four samples. They were wrong and are not in the checker.
- **"No MC38 tumor found" does not rule a tumor out.** One of four samples of tumor A was missed in every mixture, up to 20 % of the reads. Of 404 answers on normal tissue, whole and in parts, 280 were "cannot be told" and 124 "none"; none was a tumor.
- **Few studies.** A to D rest on 17 samples from 4, 4, 5 and 2 studies; both studies of D were also used to build the marks. The two background tissues are one sample each. Other studies may differ more than our intervals say.
- **Where the gain is.** From 250,000 read pairs both are close (320 of 340 each; at 500,000 pairs 329 and 320). Ours is better mainly with fewer reads and with little tumor.
- **mc38id has no mode for few reads for LLC, B16, Pan02 and 4T1.** That is a large part of the difference for other lines.
- **"B or MCA205"** counted as right for B and MCA205 with few reads. If it did not, the difference for A to D would be 13.3 points, not 8.4, as mc38id gives this answer more often for B.
- **Not all samples were new to us.** 30 of the 56 (other lines and tissues; none of A to D, MCA205 or CT26) were in our [earlier test of checkers](../check_0_2/README.md), whose answers we knew.
- **Labels.** Which tumor a test sample shows comes from published classifications, Costa's among them.
- **What was tested is our own answer.** The page's code gives the same answer and numbers as the tested program. How the two answers are shown together, which files count as pairs, when a target is "not found", and that it is not "present" if more read pairs show both letters than the mutation alone, was decided after the test: checked on made-up cases, and in Chrome on a few files. For the 56 whole samples only the combined name was looked at, not the targets.

## Ten other mouse lines
For bulk RNA the page also says whether the sample is B16, LLC, E0771, Hepa1-6, MB49, CT26, 4T1, Pan02, RENCA or EMT6. It has 629 marks for them ([mouse_lines.json](panel/mouse_lines.json)), 16 to 142 a line. A line is named if its marks reach a fixed score with mutated marks in at least 5 genes, and if the reads fit a share of about a tenth or more (an estimate from reads, not a share of cells). A smaller share is shown as a faint sign.

Marks, rule and claims were fixed first. Then public samples that had not been used to build the marks were read once: the first million reads or read pairs of each. Every answer: [ten_lines_answers.tsv](ten_lines_answers.tsv).

| Bulk RNA | Named rightly | Without a name | Wrong name |
|---|---|---|---|
| B16, Hepa1-6, MB49, CT26 (5 cultures each) | 20 | 0 | 0 |
| LLC, E0771, 4T1 (5 each) | 12 | 3 | 0 |
| Pan02, RENCA (4 each), EMT6 (3) | 11 | 0 | 0 |
| **All 46 cultures** | **43** | **3** | **0** |
| 45 other mouse samples: 9 other lines, normal tissue, GL261, ID8 | | 45, of which 40 could be judged | 0 |

- **None wrong does not mean never wrong.** 0 of 40 other samples still allows a true rate of up to about 9 %, and 0 of 45 judged cultures up to about 8 % (exact 95 % intervals, if the samples were independent).
- **"None found" rules no line out.** For LLC and E0771 one culture each had enough readable marks and still no name. Some stocks may not carry the marks, or a label may be wrong; the test cannot tell which.
- **MC38 is not among the ten.** No MC38 sample was in this test. One sample each of tumors A to D helped to choose the marks and gets no name, which is no test. The check for MC38 above decides about MC38, and the ten-line check never changes its answer about the four tumors.
- **GL261 and Hepa1-6.** Two of four GL261 stocks share many mutations with three Hepa1-6 stocks. Why is open. Marks seen in any GL261 stock were left out. GL261 and ID8 have no marks here.
- **Relatives of 4T1** are not told apart: two of three samples of 67NR, read beside the test, were named 4T1.
- **Not tested:** mixtures, single cells, spatial data, DNA, sublines, 3' libraries. Four tumors grown in mice were read beside the test and named rightly, too few to claim anything.
- **What is read.** The first million reads, or read pairs if the page sees the two files of a pair. If both reads of a pair stand in one file, a million reads are only half as many pairs as in the test. With unpaired files the first ones count first.
- **A name is no proof of origin.** It means that the sample has the mutations that independent institutes share under this name.
- **Two checks side by side.** If the check for MC38 finds nothing, a line named here stands on top. If the two name different lines, the page gives no name. If MC38 is named and a line too, MC38 stays on top with a warning. These rules were set for the page and not tested on samples.
- **Is the page what was tested?** On more than 700 made-up samples, files for every line and the example of the page, it gives the same names and numbers as the Python program. The stored counts of the test were deleted after it, so the page was not run on the 98 test samples again.

## Single cells
Choose "Single cells" on the page and give it all files of one sample. It then does what our test did: of each spot it reads the last read with at least 45 letters (the gene read), it stops after 2 million spots, and it uses this rule on top of the one above:
- A name counts only if its signal reaches 1 % of that in a pure bulk sample, and a tenth of that of the strongest line in the sample. What falls out is shown as a faint sign.
- With fewer than 25 readable marks of tumors A to D, or fewer than 5 of any of them, the answer is "cannot be told".
- A name that only mc38id gives is no answer, and a contradiction between the two gives no name.

| Public single-cell samples | First test: rule for bulk RNA | Second test: this rule, new samples |
|---|---|---|
| MC38, same tumor as an earlier call | 23 of 26 | 28 of 29, one could not be read |
| MC38, wrong or extra name | 3 | 0 |
| Others called MC38 | 1 of 41 (three of the 41 had one readable mark or none) | 0 of 46 that could be read |

The rule was made after the first test and on its samples, and fixed before the second one, whose claims were all met. What to know:
- **The second test does not show that the new rule is better.** On its samples the old rule did as well. The case for the new rule is the first test.
- **"Same as an earlier call" is agreement, not proof.** 0 of 46 allows a true rate of up to 7.7 % (exact 95 % interval).
- **Not tested:** tumor D, mixtures, tumor B against MCA205, and more than 2 million reads of a sample in the second test. Most samples were made with 10x kits. Of the MC38 samples, one was of tumor C.
- **Not supported:** kits that read probes instead of the RNA itself (such as 10x Flex), as a probe cannot show a mutation.
- **No targets.** They were not tested on single cells, and copies of one molecule would count as several reads.
- **mc38id** is shown by its standard rule, which often says "cannot tell" on single cells. Its mode for few reads, which decides "firm" in the lookup, is not on the page.
- **Is the page what was tested?** On all 235 stored samples of our single-cell work its rule gives the same answer as the tested program. Four samples with different file layouts, read from their files in Chrome, gave the same numbers as in the test.
- **The page chooses files, the test chose reads.** The test took the last long read of each spot; the page takes the last file with long reads. Where that could differ, because reads were trimmed to very different lengths, the page gives no answer.

## Spatial data
Choose "Spatial (Visium)" for slides made without probes and give the page all files of one slide. Reading and rule are those for single cells, unchanged. The answer is one for the whole slide.

| Public Visium slides, read once by rules fixed before | Result |
|---|---|
| MC38, tumor A (4 slides of 2 studies) | 4 of 4 named A |
| Other tumors and normal tissue called MC38 | 0 of 45 that could be read; 4 could not |

- **Finding MC38 is tested weakly.** The four slides were new, but both studies were in our first look, and for one of them the tumor was known only from our own marks there. The test shows that the answer repeats.
- **Among the 45:** 22 "none", 4 the right other line (MCA205, B16, CT26, 4T1), 4 "possibly LLC", 15 "cannot be told". Without those 15 it is 0 of 30. 0 of 45 allows a true rate of up to 7.9 %, 0 of 30 up to 11.6 % (exact 95 % intervals, if the slides were independent and drawn at random, which they are not).
- **LLC** is only "possible", and wrong here in 3 of 4 cases: E0771 breast cancer and GL261 glioma (twice).
- **The rule was needed once:** in a normal spinal cord 9 of 216 marks of tumor A were seen. The rule made that a faint sign.
- **Not tested:** tumors B, C and D, mixtures, little tumor on a slide, Visium HD 3', Slide-seq, Stereo-seq and other methods.
- **Kits with probes cannot work:** the probe is read, not the RNA. These are the kits for FFPE tissue, most of Visium HD, and many for the CytAssist instrument, also with fresh-frozen tissue. Four such slides were read beside the test, and for all four the answer was "cannot be told". Three of them were close to the limit, so do not count on the page to recognise them.
- **mc38id**, with its mode for few reads, named 3 of the 4 MC38 slides and no control MC38. The page shows its standard rule, which could not tell in any of the four.
- **Is the page what was tested?** On all 67 stored readings of slides its rule gives the same answer as the tested program, and two slides read from their files in Chrome gave the same numbers.
- **No targets**, as for single cells.

## DNA
Choose "DNA" for an exome or a whole genome and give it both files of the read pairs. It reads the first million pairs, as our test did, and uses this rule on top of the one for bulk RNA:
- A name counts only if at least 3 % of its readable marks are mutated, and at least a tenth of the share of the strongest line in the sample. What falls out is shown as a faint sign. The strength used for RNA does not fit DNA.
- With fewer than 25 readable marks of tumors A to D, or fewer than 5 of any of them, the answer is "cannot be told". A name that only mc38id gives is no answer, and a contradiction between the two gives no name.

| Public DNA samples, read once by rules fixed before | Result |
|---|---|
| MC38, known to be tumor A (all six are exomes) | 6 of 6 named A |
| Other lines and normal tissue called MC38 | 0 of 50 that could be read; 2 could not, 1 could not be fetched |

- **Only tumor A was tested.** We found no DNA of a study known to hold tumor B, C or D. If the page names one of them, take it as a hint. Of the six samples of tumor A, one (PRJDB9826) comes from a study whose RNA helped to build the marks.
- **Whole genomes** show few marks in a million read pairs (often 200 to 400 of tumors A to D, exomes about 2,000), and no whole genome of a known MC38 sample was in the test. Not tested either: mixtures and little tumor.
- **0 of 50 still allows a true rate of up to 7.1 %** (exact 95 % interval, if the samples were independent; five come from one study).
- **mc38id did as well in this test**, with its mode for few reads. The page shows its standard rule, which often says "cannot tell" here.
- **LLC** is again only "possible": our marks for it also came up in GL261 glioma and Hepa1-6 liver cancer cells.
- **One difference from the test.** If the start of a file could not be read well, the test read four other places of it. A browser cannot jump inside a packed file, so the page says "cannot be told". In the test that second reading gave no name in any of the 3 samples that needed it. With the start alone, 49 controls could be read, not 50.
- **No targets.** They were not tested on DNA, and a million read pairs cover each place only once or twice.
- **Is the page what was tested?** On all 74 stored readings of our DNA work its rule gives the same answer as the tested program. Three samples, read from their files in Chrome, gave the same numbers.
- **Pairs are checked.** Two files of a pair must hold the same read names in the same order, or the page gives no answer. One file with both reads of each pair, one after the other, works too.

## The example files and the tutorial
The three example buttons and the [tutorial](tutorial.html) use real public reads, made smaller by [this script](examples/make.mjs). They show how the page works; they are no further test of it.
- **Bulk RNA:** run SRR30043282 of PRJNA1142004. Of the first 2 million read pairs the files hold every pair that touches a mark or target of the page, and one in 100 of the others. So they are far richer in marks than a normal file.
- **Single cells:** run SRR19654320 of PRJNA849218, the first 200,000 spots: the barcode read and the gene read of each. The index read of 8 letters is left out.
- **DNA:** run ERR1422175 of PRJEB12925, an exome and one of the six known samples of the test. Of the first million read pairs the files hold every pair that touches a mark of the page, and one in 100 of the others.
- Read names are replaced by numbers and the quality letters by a constant. If you use these reads in your work, cite the studies.

## Material of others
Marker panel, target sites and standard rule of mc38id: Gustavo Gilson Lacerda Costa, commit f2fb1c7, [MIT](panel/LICENSE). Unpacking: fflate, [MIT](vendor/fflate-LICENSE). Marks of tumor A include mutations published by [Schrörs 2023](https://doi.org/10.3389/fimmu.2023.1102282).
Our marks: [lineorigin_marks.tsv](panel/lineorigin_marks.tsv), and for the ten other lines [mouse_lines.json](panel/mouse_lines.json).
Reads of the examples: the public studies PRJNA1142004, PRJNA849218 and PRJEB12925, by their depositors.
