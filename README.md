# Auditory distance perception in front, rear, upper, and lower space — data, analysis code, and experiment program

Trial-level data, the analysis script (R) and the experiment program (Python/PsychoPy) for

> Naka, K., Takeshita, N., Teraoka, R., Yamasaki, D., & Kitagawa, N. (2026).
> *Auditory distance perception in front, rear, upper, and lower space: spatial bisection in four directions.*
> Manuscript submitted for publication.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25798272.svg)](https://doi.org/10.5281/zenodo.25798272)

## Contents

```
.
├── analysis.R                      runs the analysis and writes output/
├── data/
│   └── spatial_bisection_trials.csv    trial-level data of the spatial bisection task
├── output/                         tables (CSV) and the figure (PNG) written by analysis.R
├── experiment_program/             Python/PsychoPy program of the spatial bisection task
├── CITATION.cff
├── .zenodo.json                    metadata of the Zenodo archive
├── LICENSE                         MIT (code)
└── DATA_LICENSE.md                 CC BY 4.0 (data)
```

## The experiments in brief

Eight loudspeakers were mounted on a linear array at 20, 32, 44, 56, 68, 80, 92, and 104 cm from the center of the participant's head, measured along the array. The array extended in front of, behind, above, or below the participant (the front, rear, above, and below conditions). Participants were blindfolded and seated with their chins on a chin rest.

- **Spatial bisection task.** Each trial consisted of three successive 100-ms white noise bursts separated by silent intervals of 500 ms: a reference sound, the probe, and a second reference sound. The reference sounds came from the loudspeakers at 20 cm and 104 cm, in random order, and the probe from one of the six loudspeakers between them (32–92 cm). Participants indicated with two keys whether the probe was closer to the first or to the third sound. Each condition had 180 trials (30 for each probe distance), preceded by practice trials.
- **Three experiments.** The front and rear conditions were tested within participants in the front/rear experiment, the above condition in the above experiment, and the below condition in the below experiment, with 25 participants each. Some participants took part in more than one experiment, so 48 participants were tested in total (18 in more than one experiment, 9 of them in all three).

Full details are given in the Methods section of the manuscript.

## Data

### `data/spatial_bisection_trials.csv` — 21,050 rows (100 data sets)

One row per trial; a data set is one participant in one condition (25 data sets in each of the four conditions). The file is comma-separated with a header row and has no missing values. It contains no personal information: participants are labeled with codes (`P01` … `P48`), and the same participant has the same code in every experiment. The rows of a data set are in the order of presentation.

| Column | Meaning |
|---|---|
| `participant` | `P01` … `P48` |
| `experiment` | `front_rear`, `above`, or `below` |
| `condition` | `front`, `rear`, `above`, or `below` |
| `trial_num` | trial number; it restarts at 1 for each block of 10 practice trials and for the 180 main trials |
| `is_practice` | `True` for practice trials (20–40 per data set, usually 30; excluded from all analyses), `False` for the 180 main trials |
| `probe_cm` | distance of the probe loudspeaker (cm): 32, 44, 56, 68, 80, or 92 |
| `ref_order` | order of the two reference sounds: `near_first` (20 cm, probe, 104 cm) or `far_first` (104 cm, probe, 20 cm) |
| `ref_near_cm`, `ref_far_cm` | distances of the two reference loudspeakers (cm): 20 and 104 |
| `key_pressed` | `left` or `right` |
| `response_far` | 1 = the probe was judged closer to the far reference sound (104 cm), 0 = closer to the near reference sound (20 cm) |

The columns from `trial_num` onward are as written by the experiment program. In each experiment, 13 participants pressed the left key for "closer to the first sound" and 12 pressed it for "closer to the third sound"; the assignment of a data set follows from `key_pressed`, `ref_order`, and `response_far`.

## Running the analysis

Requirements: R and the packages `readr`, `dplyr`, `tidyr`, `ggplot2` (3.5.0 or later), `patchwork`, `lme4`, `lmerTest`, and `emmeans`.
The files in `output/` were produced with R 4.5.0, readr 2.1.5, dplyr 1.1.4, tidyr 1.3.1, ggplot2 3.5.2, patchwork 1.3.0, lme4 1.1-37, lmerTest 3.1-3, and emmeans 1.11.2-8 on macOS (`output/sessionInfo.txt`). The figure was rendered with the `ragg` package (1.4.0), which ggplot2 uses for PNG files when it is installed.

From the repository root:

```sh
Rscript analysis.R      # a few seconds
```

The script writes to `output/tables/` and `output/figures/` and overwrites the committed files. Repeated runs give identical files with the same package versions.

The script contains the analyses of the spatial bisection task reported in the article. For each data set, the proportions of responses that the probe was closer to the far reference sound are fitted with a cumulative Gaussian function (binomial generalized linear model with a probit link), which gives the point of subjective equality (PSE), the threshold (σ), and the bias (PSE minus 62 cm, the physical midpoint). A data set is excluded when the fit is not significant (the goodness-of-fit criterion) or when the slope is negative. Bias and threshold are submitted to linear mixed models with condition as a fixed factor and random intercepts for participant and for participant within experiment.

## Output files and the manuscript

| Manuscript | Files under `output/` |
|---|---|
| Methods, Participants (numbers of participants) and Results, first paragraph (numbers of data sets) | `tables/sample_counts.csv` |
| Table I (bias, threshold, and *R*² for each condition) | `tables/table1_descriptives.csv` |
| Table II (linear mixed models for bias and threshold) | `tables/table2_condition_effect.csv`, `tables/table2_pairwise_comparisons.csv`, `tables/table2_bias_vs_zero.csv` |
| Fig. 2 (psychometric functions, bias, and threshold) | `figures/figure2_psychometric_bias_threshold.png` |

`tables/individual_fits.csv` holds the fitted psychometric function of each of the 100 data sets, including the excluded ones: `n_trials`, `pse_cm`, `bias_cm`, `threshold_cm` (σ; negative when the slope is negative), `r2` and `p_fit` (coefficient of determination between the observed and fitted proportions, and the *p* value of its test), `prop_far_32cm` … `prop_far_92cm` (observed proportions at the six probe distances), and `excluded` (`no`, `goodness-of-fit criterion`, or `negative slope`).

Notes on the other tables:

- `table1_descriptives.csv`: `bias_ci95_cm` and `threshold_ci95_cm` are the half-widths of the between-participant 95% confidence intervals.
- `table2_condition_effect.csv`: `sd_participant_cm`, `sd_participant_experiment_cm`, and `sd_residual_cm` are the standard deviations of the two random intercepts and of the residual; `sd_total_cm` is the square root of the sum of the three variances, the denominator of *d*.
- `table2_pairwise_comparisons.csv` and `table2_bias_vs_zero.csv`: the estimates of the comparisons are the first condition minus the second; the confidence intervals are not corrected for multiple comparisons, and `p_holm` is the Holm-corrected *p* value.

The following items of the article are not produced by the script: Fig. 1 (drawing of the set-up); the acoustic measurements of the loudspeaker arrays (Figs. 3 and 4 and the corresponding part of the Results), whose data are not included in this repository; and the ages and genders of the participants, which are not included in the data.

## Experiment program

`experiment_program/` contains the program that presented the sounds and recorded the responses, with its own `README.md`. The trial files written by the program are the source of `data/spatial_bisection_trials.csv`.

## Licenses

The code (`analysis.R` and `experiment_program/`) is licensed under the MIT License (`LICENSE`), and the data (`data/` and `output/`) under CC BY 4.0 (`DATA_LICENSE.md`).

## Contact

Kiichi Naka, University of Nagasaki (kiichinaka@sun.ac.jp).
