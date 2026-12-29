# Figure 3 of "Generative AI and the media and culture industry" (ILO Research Brief, 2025) from the posted task scores

What was done, how it was checked and what it does not do: [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/run_all.py`: reads the posted task-score file, computes each occupation's mean and sample standard deviation of its 2023 task scores,
  compares them with the posted two-decimal occupation values and with `test/figure3_reading.tsv`, and writes `out/results.tsv` and
  `out/checks.txt`.
- `test/figure3_reading.tsv`: our reading of the 19 points of Figure 3. `test/input_counts.tsv`: the row counts stated in the authors' data
  dictionary. `test/planted.py`: planted errors, each of which must fail.
- `out/choices.tsv`: every choice the brief leaves open. `log/frozen.txt`: the note written before the first run, with dated additions.
