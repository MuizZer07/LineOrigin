# The checker for your own samples, and how it was tested

The page reads RNA sequencing files inside your browser and says which MC38 tumor they show. The files are not uploaded.
It gives two answers: ours, from our own marks and rule, and that of [mc38id](https://github.com/gustavolac/mc38id) (Costa 2026) by its standard rule.

## The test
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

## Material of others
Marker panel, target sites and standard rule of mc38id: Gustavo Gilson Lacerda Costa, commit f2fb1c7, [MIT](panel/LICENSE). Unpacking: fflate, [MIT](vendor/fflate-LICENSE). Marks of tumor A include mutations published by [Schrörs 2023](https://doi.org/10.3389/fimmu.2023.1102282).
Our marks: [lineorigin_marks.tsv](panel/lineorigin_marks.tsv).
