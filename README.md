# Smartphone Notifications and Task Performance

## Research project

**Title:** Cost of Smartphone Notifications on Task Performance: Secondary Analysis of Two Controlled Experiments and Implications for Programming Errors

**Authors**
- Aidyngali Ulzhan — S24072468
- Beisenbekov Zhasulan — S24072360

**University:** Narxoz University, Almaty, Kazakhstan

## Project overview

This project is a secondary analysis of a publicly available dataset from two controlled experiments by Schmidt, Schmidt, and Wilson (2022). We did not conduct a new experiment or collect primary data.

The original experiments compared three conditions:
1. No notifications.
2. Notifications dismissed without reading.
3. Notifications read.

The outcome analyzed in this project is the number of words recalled. It is not a direct measure of programming errors.

## Research question

Do simulated smartphone notifications reduce students' word recall compared with no notifications, and does it matter whether notifications are read or only dismissed?

## Data source

Schmidt, C., Schmidt, S., & Wilson, K. (2022). *Individual differences in memory disruption caused by simulated cellphone notifications*. Mendeley Data, V1.

Dataset DOI: https://doi.org/10.17632/n5t9vzzk4g.1

The downloaded files included in `data/` contain:
- Experiment 1: 240 rows, 80 participants.
- Experiment 2: 294 rows, 98 participants.

Each participant has observations in all three conditions in the supplied files.

## Analysis

The script in `analysis/analysis.py`:
- checks participant and condition counts;
- calculates mean, standard deviation, and median;
- performs paired-samples t-tests;
- calculates 95% confidence intervals and Cohen's dz;
- applies Holm correction to the three paired comparisons in each experiment;
- performs Wilcoxon signed-rank tests with Holm correction;
- exports tables and a mean-recall figure.

The two experiments are analyzed separately.

## Main findings from the supplied CSV files

Reading notifications reduced recall compared with no notifications:
- Experiment 1: 0.89 fewer words (80 paired participants).
- Experiment 2: 1.48 fewer words (98 paired participants).

Dismissing notifications reduced recall by 0.29 words in Experiment 1 and 0.96 words in Experiment 2. The first difference was not statistically significant after Holm correction; the second was statistically significant.

These findings concern word recall in controlled memory tasks. They do not establish that smartphone notifications increase programming errors.

## Reproduce the analysis

Install the required packages:

```bash
pip install -r requirements.txt
```

Run the script from the repository root:

```bash
python analysis/analysis.py
```

Generated files are saved in `results/`.

## Repository structure

- `data/` — public source CSV files used for the analysis.
- `analysis/analysis.py` — reproducible analysis script.
- `results/` — generated tables and figure.
- `requirements.txt` — Python dependencies.

## Ethical considerations

The project uses a publicly available dataset. We did not contact participants or collect new personal information. The analysis reports aggregate results and does not attempt to identify participants.

## Individual contributions

**Aidyngali Ulzhan:** Literature review, evidence table, citation checking, and writing Sections I–II.

**Beisenbekov Zhasulan:** Data analysis plan, dataset processing, Python analysis script, and writing Sections III–IV.

**Both authors:** Results interpretation, discussion, conclusion, and presentation preparation.

## AI-use declaration

Generative AI tools assisted with dataset discovery, Python code development and debugging, statistical presentation, and English editing. The authors are responsible for checking the data, calculations, references, and final research content.
