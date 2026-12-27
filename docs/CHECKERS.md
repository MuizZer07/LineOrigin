# Can you trust an MC38 checker?

Several public tools read sequencing data and say which MC38 tumor is in them. We gave three of them, and our own method, 89 public mouse samples that are labelled as **something else**, and counted how often each one still said "MC38".

**In short**
- **mc38id** did so once in 89, and in that one sample the data do not fit the label.
- **Wilder's written rule** did so 14 times. 13 of them are Lewis lung carcinoma, which carries the same Kras change as tumor B. With the authors' extra marks it is once, the same sample.
- **MC38-Check**, with its default setting, did so 63 times. Almost every one of these answers rests on a single marker.
- **LineOrigin** did so in none of 26, but it gave a verdict on only 16 of them.

This is not a ranking. The samples are few, we chose them, and one of the four methods is ours.

> **Since 0.3 there is a [checker page](https://muizzer07.github.io/LineOrigin/checker/)** that runs in your browser. It uses new marks and a new rule, is **not** the "LineOrigin" of this test, and has [its own test](checker/README.md).

![False calls, correct answers and missing answers of four MC38 checkers](figures/false_calls.png)

## Which one answers your question?
| You want to know | What the test says |
|---|---|
| Which MC38 tumor is in my sample? | Not asked here. Our [later test](checker/README.md) did, for our checker page and mc38id (with its extra rule for few reads): 17 and 16 of 17 samples right |
| Is there an MC38 tumor in my RNA data at all? | mc38id gave the fewest false names here and answered in 86 of 89 samples |
| My sample is Lewis lung carcinoma, or may contain it | Kras G12C alone does not mean tumor B. Use Wilder's extra marks, or mc38id, which named no MC38 tumor in any of 20 LLC samples |
| How little MC38 can be found in a mixture? | See the table of shares below. LineOrigin was not part of that test |
| MC38-Check named a tumor | Look at how many markers it found. The true samples of A, B and D had 6 to 11; the false calls had one |
| Which tumor is in a published study? | [The lookup](https://muizzer07.github.io/LineOrigin/): no tool and no download needed |

## The numbers
| Checker | Samples | False calls | 95 % interval | Correct | No answer |
|---|---|---|---|---|---|
| mc38id [1] | 89 | 1 | 0.0 to 6.1 % | 85 | 3 |
| Wilder's rule as written [2] | 89 | 14 | 8.9 to 25.0 % | 36 | 39 |
| Wilder's rule with the extra marks | 89 | 1 | 0.0 to 6.1 % | 49 | 39 |
| MC38-Check, default setting [5] | 89 | 63 | 60.2 to 79.9 % | 26 | 0 |
| LineOrigin, limited version | 26 | 0 | 0.0 to 13.2 % | 16 | 10: 9 turned away by its strain check, 1 with too few readable sites |

On the same 26 samples that LineOrigin got: mc38id 0 false calls, MC38-Check 21, Wilder's rule 5, or 0 with the extra marks.
"No answer" means that a method says by its own rule that it cannot tell. By cell line: [results.tsv](check_0_2/results.tsv). Every single answer: [calls.tsv](check_0_2/calls.tsv).

**The samples:** one per study. Other mouse tumor lines: Lewis lung carcinoma 20; B16, 4T1, Pan02 and Hepa1-6 10 each; EMT6 9. Normal C57BL/6 mouse tissue: liver, spleen, colon and skin, 5 each.

## What to know about each
**MC38-Check.** It names a tumor as soon as one of its markers, a sequence of 27 letters, is counted twice. In 62 of the 63 calls the named tumor had exactly one marker ([marker counts](check_0_2/mc38_check_markers.tsv)). Its author tested it on about 60,000 to 150,000 reads
per sample; we used the program's default of 1,000,000, and more reads give a single marker more chances to appear. We do not know which marker is behind these calls. We did not test it at the lower depth.
It needs a small wrapper to run on macOS, which changes neither its counting nor its rule. In samples that are MC38 it named tumors A, B and D rightly and missed C, for which it has only one marker. When given all 30 million reads of these samples it answered "Mixed/Contaminated" for all four.

**Wilder's rule.** It is a written rule with marker lists, not a packaged program; we ran it ourselves. The authors know the Lewis lung carcinoma problem and correct such a case by hand. They also look for marks of Lewis lung carcinoma, which
we did not. In 36 of the 39 samples without an answer the marks of tumor A were below the rule's limit, but too few reads covered Kras to say more.

**mc38id.** Its three missing answers are samples with too few reads. Its low-depth mode gave the same counts.

**LineOrigin.** Its strain check turned away 9 of the 26: all samples of 4T1, EMT6 and Hepa1-6. One more had too few readable sites. On the other 16 it said "none of A, B, C"; 0 of 16 still allows a rate of up to 21 %.
It does not test for tumor D, and it ran in a simplified form for tumors B and C. It is slow, so it got only 26 samples.

## A label that its own data contradict
One run deposited as B16-OVA, [SRR28006385](https://www.ncbi.nlm.nih.gov/sra/SRR28006385), carries 104 of 111 readable marks of MC38 tumor A and only 6 of 159 marks of B16-F10. The Ptpn11 change of tumor A is in 49 of 88 reads.
The deposited data of this run do not fit the label. We do not know why, and we read only this one run of the study.

## How small a share of MC38 is still named?
We mixed reads of one sample of each tumor into a normal spleen and into a B16 sample: 50, 20, 10, 5, 2 and 1 %, three random draws each. The table shows the smallest share that was named rightly in all three draws, and at every higher share.

| Mixed into | Checker | Tumor A | Tumor B | Tumor C | Tumor D |
|---|---|---|---|---|---|
| Spleen | mc38id | 5 % | 5 % | 5 % | 2 % |
| Spleen | Wilder's rule | 5 % | 5 % | none | 20 % |
| B16 | mc38id | 5 % | 5 % | 2 % | 2 % |
| B16 | Wilder's rule | 2 % | 10 % | 50 % | 20 % |

The shares are of reads, not of cells, and rest on one sample per tumor. mc38id reads all 15 million pairs, Wilder's rule the first 6 million. MC38-Check could not be scored, because it names tumor B in both samples before any MC38 is added. "None": at 50 %, two of three draws named tumor C. The four MC38 samples were used by the checkers before.

## How far can you trust this test?
- **Fixed in advance:** the sample list, the rules and the scripts were frozen before the first test sample was run ([plan](check_0_2/PLAN.md)). You have to take our word for the date.
- **Labels can be wrong.** "Not MC38" is what the archive says.
- **We tested our own method beside those of others.** The authors of the other three did not see this result before it was published. If something is unfair or wrong, please
  [open an issue](https://github.com/MuizZer07/LineOrigin/issues); we will correct it here.
- **Not tested here:** whether a checker names the *right* MC38 tumor. Our [later test](checker/README.md) looks at that for two of them.
- The rates describe this mix of samples, in which Lewis lung carcinoma is counted double, not public archives.
- One sample was downloaded by mistake before the plan was frozen; no checker ran on it then. An outage of the archive cost 52 attempts on 44 samples; all finished later, within the three attempts that the plan allows.
- Plan, scripts and text were written with Claude (Anthropic) under human direction. Not peer reviewed.

## Files
Everything is in [check_0_2/](check_0_2/README.md): plan, sample list with every rejected sample and its reason, scripts, all answers.

[1], [2] and [5]: see the [reference list](../REFERENCES.md). Versions: mc38id `f2fb1c7`, Wilder 2026 `1d55db6`, MC38-Check `388cbc0`.
