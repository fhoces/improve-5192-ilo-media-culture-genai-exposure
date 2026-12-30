# Improvement report: Generative AI and the media and culture industry

| | |
|---|---|
| Study | Generative AI and the media and culture industry |
| Authors | Berg, Gmyrek, Licata and others, 2025 |
| Version used | ILO Research Brief, 2025, https://doi.org/10.54394/fosl3256 |
| Census score before | 3 of 6: one author posted the exposure scores by occupation that Figure 3 shows, but no code that makes them |
| Census score after | 5 of 6 (proposed, set by the census project): Figure 3 reproduced from the authors' posted task scores, all 19 points matched; mark "the authors' posted task scores (2023 index); target read off a figure" |
| Date | 29 December 2026 |
| Done by | Claude Opus, under the census project's improvement protocol |
| Cost | 4.12 dollars at API list prices: 1.96 for the searches, the code and its checks and 2.16 for the second check and this repository |

## 1. Summary
The brief's main exposure result, Figure 3, plots for 19 media and culture occupations the mean of their task-level exposure scores against the standard deviation of those scores, and prints none of the values. One of the authors later posted the task scores of the 2023 index for 427 occupations under an open licence. This repository computes the 19 occupation means and standard deviations from that file and matches all 19 points of Figure 3 within the frozen rule. The posted file also holds each occupation's mean and standard deviation, rounded to two decimals, and for the 19 occupations these equal the plotted points. The level therefore rests on the authors' processed data: what our code adds is the step from the task rows to the two occupation values, and the test that it gives the authors' posted values.

## 2. What the authors published
The brief describes the method by reference to ILO Working Paper 96 (2023). It publishes no code and no data. A public repository of one author (github.com/pgmyrek/2025_GenAI_scores_ISCO08, CC BY 4.0, read on 29 December 2026 at commit ce5fc25c) holds the task scores of the 2023 index (column `score_2023`) beside the refined 2025 index, with posted occupation means and standard deviations rounded to two decimals and the 2023 class of each occupation. A search of the author's other public repositories on the same date found nothing specific to this brief. The language-model step that produced the task scores is not reproduced and was not run.

## 3. What was improved
`code/run_all.py` reads the posted task file, drops the two tasks with no 2023 score (neither belongs to the 19 occupations), and computes each occupation's mean task score and the sample standard deviation of its task scores. It compares these with the authors' posted two-decimal occupation values for all 427 occupations, then with our reading of Figure 3, and writes the 19 points with both values, the gap and the verdict to `out/results.tsv`, and every check to `out/checks.txt`.

Our reading of Figure 3 is in `test/figure3_reading.tsv`. It was made from the figure's embedded image, with the axes calibrated on the gridlines. All plotted points lie on a grid of 0.01, so the reading has two decimals and a resolution of 0.006 (rounding of the plotted values plus one pixel).

What our code adds, plainly: the posted file already holds the occupation mean and standard deviation (columns `mean_score_2023` and `SD_2023`, two decimals). Figure 3 is a plot of these values. Our code computes them again from the task rows, shows that the sample form of the standard deviation is the one that gives the posted values, and checks that the result agrees with the posted values for all 427 occupations and with the figure for the 19 dots. It does not rebuild the task scores, which are the authors' own processed data.

## 4. How it was checked
- Main test, frozen before any value was computed: a coordinate matches when it lies within the larger of 4 percent of the value read and the reading resolution, 0.006; a point matches when both coordinates match; all 19 must match. Result: 19 of 19. The largest gaps are 0.0050 in a mean (journalists) and 0.0049 in a standard deviation (photographers).
- Our mean and standard deviation lie within 0.005 of the authors' posted two-decimal values for all 427 occupations. This tolerance was restated after the first run, which had assumed unrounded posted values (1e-9 at first, then 0.005, half of the last posted digit). It is an intermediate check and not part of the rule that decides the level.
- Three planted errors each fail the main test (`test/planted.py`, `out/planted.txt`): the 2025 score column (0 of 19), a wrong code for journalists (18 of 19, and the title check fails), and the population form of the standard deviation (4 of 19). The second check added two more: a neighbouring code for musicians (18 of 19) and the last task of journalists dropped. The dropped task still passes the main test (19 of 19) but fails the comparison with the posted values, and a new check that the file has the 3,265 task rows and 427 occupations stated in the authors' data dictionary.
- A run from a clean copy gave identical outputs.
- Side check: the two class rules of Working Paper 96 (augmentation and automation potential). Applied to unrounded values, they differ from the posted 2023 class for 6 of 427 occupations, one of them library clerks. Applied to the posted two-decimal values (a form found after the run), they agree for all 427. The six differences sit at the thresholds of the rules and vanish with the posted rounding. This is a diagnostic only and says nothing about the posted classes.
- Second check by another agent (29 December 2026): its own reading of Figure 3, made before it opened ours, gave the same 19 values and the same labels; its own code gave 19 of 19 with the sample form and 4 of 19 with the population form; the run from a clean copy gave identical outputs.
- Labels: three dots at a standard deviation of 0.30, two near 0.36 and 0.35, and two near 0.51 and 0.55 have labels close together. Under another assignment of labels within these groups some points miss. But the 19 occupations can be paired with the 19 dots in only one way that matches every point, and it is the assignment both readers made from the labels.

## 5. What it does not do
It does not score tasks with a language model: the task scores are taken as posted. It does not rebuild the employment estimates of Figure 1 (32.7 million media and culture jobs), which rest on labour force microdata of the ILO that are not posted with the brief. It does not draw the fitted curve of Figure 3. The brief speaks of 436 occupations; the posted file has 427, so the background of the figure is not checked point by point.

## 6. Choices the paper does not state
- Standard deviation: sample form (n minus 1). The population form matches only 4 of 19 points and is 0.044 off the posted values at worst.
- Tasks with no 2023 score: dropped (two tasks, in other occupations).
- Table 1 of the brief lists 20 occupations, Figure 3 shows 19. "Other artistic and cultural associate professionals" has no dot and is not in the posted file; it is left out.
- Labels of three dots at a standard deviation of 0.30 overlap. A set rule for that cluster was frozen in advance; it was not needed. The pairing of occupations and dots that matches every point is unique (section 4).
All choices are in `out/choices.tsv`.

## 7. How to get the data
The task scores: file `Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx` from https://github.com/pgmyrek/2025_GenAI_scores_ISCO08 (commit ce5fc25c2a0db2757c5bfa797c4cfc8b408431ea, 2,598,951 bytes, sha256 c1940b87...5c90a, licence CC BY 4.0, credit to the ILO). Put it in `improved/inputs/`. This repository holds no data of the authors.

## 8. How to run it
Python 3.11 with pandas, numpy and openpyxl. From the folder `improved/`, with the xlsx file in `inputs/` (or any folder named in its place):
`python3 code/run_all.py inputs test out`, then `python3 test/planted.py inputs out`. The planted-error runs end with "as expected" on every line.

## 9. Files
In `improved/`: `code/run_all.py` (the computation and checks), `test/figure3_reading.tsv` (our reading of Figure 3), `test/input_counts.tsv` (the row counts stated in the authors' data dictionary), `test/planted.py` (planted errors), `out/` (results, checks, choices, planted-error results), `log/frozen.txt` (the note frozen before the run, with dated additions after it), `inputs/SOURCES.tsv` (addresses, sizes and sha256 of the inputs), `README.md`. The run also writes `out/all_occupations.tsv`, which is not kept here because it repeats the posted values of all occupations.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 5 of 6, does not change.
