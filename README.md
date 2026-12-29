# Improvement of "Generative AI and the media and culture industry" (Berg, Gmyrek, Licata and others)

ILO Research Brief, 2025, https://doi.org/10.54394/fosl3256.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written by the census
project, that computes the 19 points of Figure 3 of the brief (the mean and the standard deviation of the task exposure scores of 19 media and
culture occupations) from the task scores posted by one of the authors, and checks them against a reading of the figure and against the
occupation values posted in the same file. Everything is in `improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The brief**: https://doi.org/10.54394/fosl3256. It publishes no code and no data.
- **The task scores** (posted by one of the authors, CC BY 4.0, credit to the ILO): file `Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx` of
  https://github.com/pgmyrek/2025_GenAI_scores_ISCO08, read at commit ce5fc25c2a0db2757c5bfa797c4cfc8b408431ea. Size and sha256 are in
  `improved/inputs/SOURCES.tsv`. The repository's data dictionary describes the columns.
- **ILO Working Paper 96** (2023), the method of the 2023 scores and the class rules used in a side check:
  https://doi.org/10.54394/FHEM8239.

## Running

Python 3 with pandas, numpy and openpyxl. From `improved/`, with the xlsx file in a folder of your choice (here `inputs/`):

    python3 code/run_all.py inputs test out     # 19 of 19 Figure 3 points matched; 0 checks failed
    python3 test/planted.py inputs out          # planted errors; every line ends "as expected"

`code/run_all.py` also writes `out/all_occupations.tsv` (our values for all 427 occupations beside the posted ones). It is left out of this
repository because it repeats the authors' posted values row by row.
