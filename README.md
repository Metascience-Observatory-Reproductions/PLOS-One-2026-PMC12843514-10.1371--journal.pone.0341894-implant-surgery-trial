# Reproducing data in "The efficacy of freehand, pilot drilled and fully guided implant surgery in partially edentulous patients: A randomized control trial" with a random number generator

## Summary

- The supplementary dataset (S1 Dataset, 90 patients) is reproduced by one seeded program:
  **1,489 cells in 17 numeric columns** equal NumPy's legacy generator with seed 42 at the printed
  precision; 27 more cells equal a bound the draw lies past; 1 cell is not reproduced.
- The generator's means and SDs equal numbers printed in the paper's Tables 4-8 (e.g. ISQ at 3, 6, 12 months).
- The paper presents the dataset as its trial data ("All data underlying the study findings reported in this article are included in the manuscript and
  in the Supporting Information files") and does not mention simulation.
- Six columns the screen did not report (deviations, pain, swelling, three ISQ times) are reproduced
  too: the program draws several values per patient in turn.
- The dataset disagrees with the paper's tables and text on counts (gender, jaw, site, failures).

## Paper

Alshadidi A. A. F., Aldosari L. I. N., Alshehri A. H. A., Binduhayym R. I. H., Kondaveeti R.,
Gurumurthy V., Vaddamanu S. K. "The efficacy of freehand, pilot drilled and fully guided implant
surgery in partially edentulous patients: A randomized control trial." *PLOS One* 2026; 21(1):
e0341894. [doi:10.1371/journal.pone.0341894](https://doi.org/10.1371/journal.pone.0341894) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC12843514).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

`implant_trial.csv` is S1 Dataset (`pone.0341894.s001.xlsx`, sheet `dataset`) as published: 90 rows
(30 Freehand, 30 Pilot-drilled, 30 Fully guided), the paper's column names.

What the paper says about these data:

- Methods: "A total of 90 partially edentulous patients were randomly assigned from 6th January
  2024 to 3rd February 2024 to one of three groups".
- Methods: "randomization was conducted using a computer-generated block randomization sequence
  (block size = 6)", the only random sequence the paper mentions (allocation, not outcomes).
- Data Availability: "All data underlying the study findings reported in this article are included in
  the manuscript and in the Supporting Information files (see S1 Dataset). These files constitute
  the minimal data set required to replicate the results of our study."

## Finding

The screen reported one finding (524 values, 7 columns, 16 blocks). One program generates the whole
numeric part of the sheet:

```python
import numpy as np
np.random.seed(42)
age = np.random.normal(55, 10, 90)                                  # stream 0-89
duration = np.concatenate([np.random.normal(m, s, 30) for m, s in [(75, 8), (60, 10), (45, 6)]])
# four deviations per patient, in turn (coronal, apical, depth, angular): stream 180-539
# pain and swelling per patient, in turn: 540-719
isq0 = np.random.normal(63, 4, 90)                                  # 720-809
# ISQ at 3, 6 and 12 months per patient, in turn: 810-1079
loss = np.concatenate([np.random.normal(m, s, 30) for m, s in [(2, .5), (1.5, .6), (.5, .3)]])   # 1080-1169
overall = np.concatenate([np.random.normal(m, s, 30) for m, s in [(7.2, 1), (8.51, .8), (9.21, .704)]])  # 1170-1259
```

- **Ranges.** Each drawn column is `mean + sd * z` for the group's (mean, SD), rounded to the printed
  decimals (table below; Supporting observation 1 compares them with the paper).
- **Held at a bound.** Duration at most 75 (Pilot-drilled) or 55 (Fully guided), bone loss at least 0,
  satisfaction at most 10: 27 cells equal the bound where the draw is past it.
- **Derived columns:** 12-month bone = -bone loss; 6-month bone = 0.6 x the printed 12-month value;
  aesthetic satisfaction = overall - 0.2 (same with rounded or unrounded overall); bone baseline is 0.
- **Missing cells.** The three lost implants (PatientID 4, 14, 79) have empty late cells; their draws are still consumed.
- **The paper does not say the values were simulated.**

`python replay.py` prints:

```
1489 of 1489 claimed cells reproduced at the printed precision (27 more held at a bound, 1 not reproduced).
```

| column | Freehand | Pilot-drilled | Fully guided | stream |
|---|---|---|---|---|
| Age | 55, 10 | 55, 10 | 55, 10 | 0-89 |
| Surgery_duration_min | 75, 8 | 60, 10 | 45, 6 | 90-179 |
| Coronal_dev_mm | 1.8, 0.5 | 1.0, 0.3 | 0.6, 0.2 | 180 + 4i |
| Apical_dev_mm | 2.5, 0.5 | 1.4, 0.3 | 0.9, 0.2 | 181 + 4i |
| Depth_dev_mm | 1.2, 0.3 | 0.7, 0.2 | 0.4, 0.1 | 182 + 4i |
| Angular_dev_deg | 8, 2 | 4, 1 | 2, 0.5 | 183 + 4i |
| Day1_Pain_VAS | 5.2, 1 | 4.5, 0.8 | 3.8, 0.7 | 540 + 2i |
| Day3_Swelling_cm | 3.5, 0.5 | 2.8, 0.4 | 2.2, 0.3 | 541 + 2i |
| ISQ_baseline | 63, 4 | 63, 4 | 63, 4 | 720-809 |
| ISQ_3mo, 6mo, 12mo | 72.1, 5.3; 75.6, 5.1; 79.2, 4.9 | 74.8, 4.9; 77.9, 4.7; 81.7, 4.4 | 78.4, 4.1; 81.2, 3.8; 83.8, 3.6 | 810 + 3i, 811 + 3i, 812 + 3i |
| Marginal_bone_loss_12mo | 2, 0.5 | 1.5, 0.6 | 0.5, 0.3 | 1080-1169 |
| Overall_satisfaction | 7.2, 1 | 8.51, 0.8 | 9.21, 0.704 | 1170-1259 |

(mean, SD; `i` = row 0-89.) `replay.py` prints the cells reproduced per column.

## Published vs generated values

Built from `compare.csv`; all 90 rows and all 17 columns are there.

<table>
<tr><th rowspan="2">PatientID</th><th colspan="2">Age</th><th colspan="2">Surgery_duration_min</th><th colspan="2">ISQ_3mo</th><th colspan="2">Marginal_bone_loss_12mo</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>59.97</td><td>59.97</td><td>76</td><td>76</td><td>71.11</td><td>71.11</td><td>1.83</td><td>1.83</td></tr>
<tr><td>30</td><td>52.08</td><td>52.08</td><td>81</td><td>81</td><td>72.88</td><td>72.88</td><td>2.96</td><td>2.96</td></tr>
<tr><td>31</td><td>48.98</td><td>48.98</td><td>68</td><td>68</td><td>76.61</td><td>76.61</td><td>1.39</td><td>1.39</td></tr>
<tr><td>60</td><td>64.76</td><td>64.76</td><td>63</td><td>63</td><td>79.1</td><td>79.10</td><td>1.92</td><td>1.92</td></tr>
<tr><td>62</td><td>53.14</td><td>53.14</td><td>47</td><td>47</td><td>75.6</td><td>75.60</td><td>0.91</td><td>0.91</td></tr>
<tr><td>90</td><td>60.13</td><td>60.13</td><td>55</td><td>55</td><td>76.64</td><td>76.64</td><td>0.76</td><td>0.76</td></tr>
</table>

Rows shown: first and last patient of each group, plus 62 (61 is the unexplained cell below); "generated" is rounded as printed. `compare.csv` has every cell, unrounded.

## Supporting observations (`python checks.py`)

1. **Parameters equal printed numbers.** The generator's group means equal Table 4's duration averages
   (75, 60, 45), Table 5's pain (5.2, 4.5, 3.8) and swelling (3.5, 2.8, 2.2) and Table 7's overall
   satisfaction (7.2, 8.5, 9.2; the recipe uses 8.51, 9.21). Means and SDs equal all nine Table 8 entries
   for ISQ at 3, 6 and 12 months and the three Table 6 bone-loss entries (2.0 +/- 0.5, 1.5 +/- 0.6, 0.5 +/- 0.3).
2. **The dataset's own summaries differ.** Mean ISQ at 6 months is 78.38 (Freehand) against 75.6 in
   Table 8; aesthetic satisfaction is 8.35 (Pilot-drilled) against 7.8 in Table 7. The printed numbers are
   the generator's targets, not statistics of S1.
3. **Counts differ from Table 3.** Male/female per group are 16/14, 15/15, 15/15 (table: 15/15, 14/16,
   16/14); maxilla/mandible 13/17, 15/15, 18/12 (17/13, 16/14, 18/12); anterior/posterior 17/13, 12/18,
   14/16 (12/18, 13/17, 14/16). Complication counts (3, 2, 1) equal Table 4.
4. **Early failures.** The dataset has 2, 0 and 1. Table 4 agrees (28/30, 30/30, 29/30); Table 7 (26/30,
   30/30, 28/30) and the Results ("occurred in 4/30 implants (13.3%) in the freehand group", then 0 and 2) give 4, 0 and 2.
5. **Identities.** 12-month bone = -bone loss in 87 of 87 rows with a value; 6-month bone = 0.6 x 12-month
   bone in 87 of 87 (11 cells carry float noise beyond three decimals, as a computed column would);
   aesthetic = overall - 0.2 in 90 of 90.
6. **Follow-up.** The Results say 88 completed follow-up and two were lost to relocation; the dataset has
   three implant failures and 87 patients with a 12-month ISQ and bone value. PatientID 4 and 79 fail
   after month 6 (at 9 and 8) yet have no 6-month bone value.

## Not explained

- **PatientID 61, `Surgery_duration_min`**: published 46; the recipe gives 46.503, which rounds to 47.
  A slightly different SD or an edited cell would explain it; untested.
- **Bounds.** The 75 limit (Pilot-drilled) rests on 2 cells (PatientID 36, 46), the 55 limit (Fully guided)
  on 3 (67, 78, 90); Freehand has none (maximum 95). The 10 bound rests on 8 cells (PatientID 50, 60,
  64, 66, 67, 70, 85, 87), the 0 bound on 2 (72, 81). They are the simplest rule found, not proved.
- **Odd parameters.** Satisfaction uses means 8.51 and 9.21 (SD 0.8, 0.704) where the paper prints 8.5 and
  9.2; `ISQ_baseline` is one pooled N(63, 4) against Table 8's group baselines (62.1, 63.4, 64.8), and
  `Age` one pooled N(55, 10) against Table 3 (54.6, 55.1, 55.3).
- **Not drawn from these streams:** Gender, Jaw, Site, Intraop_complication, Implant_failure,
  Time_to_failure_mo, Failure_YesNo. `scan_categorical.py` (output in `screen/categorical_scan.txt`)
  found no threshold rule for the first four in the NumPy streams searched (a limited search); the
  last three describe three failed implants and are not testable.

## Open checks

- The trial protocol (S1 File) was not read, and the ClinicalTrials.gov entry NCT06764784 was not compared
  with the paper's dates (a secondary listing seen in a web search gave a later start date; not verified).
- Figures 2 and 3 were not checked against these values; no earlier version (preprint, thesis) was found.
- The `rngdetect` runs on the unreported columns (`screen/`, whole columns and per group) returned no hit;
  these columns are reproduced only with the interleaved layout.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-11).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

The repository documents a reproducible numerical match and does not establish how or why the values
entered the paper.

## Technical notes

- NumPy legacy `RandomState`, seed 42; `np.random.normal(m, s, n)` is `m + s * z` for the next n values
  of its polar-method normal stream; 1,260 values are used (`numpy_legacy:normal:even`).

## Related reproductions

- Related flagged paper (reproduction repo built locally, not yet on GitHub): Vaddamanu S. K., Saini R. S.,
  Veerabasavaiah B. T., Alhamoudi F. H., Alshadidi A. A. F., Lo Giudice A., Cicciù M., Minervini G.
  "Up regulation of serum L fucose glycoprotein as a diagnostic biomarker for dysplasia in oral sub
  mucous fibrosis patients." *Heliyon* 2024; 10(2): e24211; shared authors S. K. Vaddamanu and
  A. A. F. Alshadidi (both at King Khalid University). Its Table 1 is also reproduced by NumPy's legacy generator (seed 0).

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | pone.0341894.s001.xlsx [dataset], column 'Age' | `np.random.seed(42)`, then `np.random.normal(55, 10, 90)` | — | 0–89 | 90 of 90 |
| F1B2 | pone.0341894.s001.xlsx [dataset], column 'ISQ_baseline' | `np.random.seed(42)`, then `np.random.normal(63, 4, 810)` | — | 720–809 | 90 of 90 |
| F1B3 | pone.0341894.s001.xlsx [dataset], column 'Marginal_bone_12mo' | `np.random.seed(42)`, then `-1.5 + -0.6 * np.random.standard_normal(1140)` | — | 1110–1139 | 30 of 30 |
| F1B4 | pone.0341894.s001.xlsx [dataset], column 'Marginal_bone_loss_12mo' | `np.random.seed(42)`, then `np.random.normal(1.5, 0.6, 1140)` | — | 1110–1139 | 30 of 30 |
| F1B5 | pone.0341894.s001.xlsx [dataset], column 'Surgery_duration_min' | `np.random.seed(42)`, then `np.random.normal(75, 8, 120)` | — | 90–119 | 30 of 30 |
| F1B6 | pone.0341894.s001.xlsx [dataset], column 'Overall_satisfaction' | `np.random.seed(42)`, then `np.random.normal(7.2, 1, 1200)` | — | 1170–1199 | 30 of 30 |
| F1B7 | pone.0341894.s001.xlsx [dataset], column 'Aesthetic_satisfaction' | `np.random.seed(42)`, then `np.random.normal(7, 1, 1200)` | — | 1170–1199 | 30 of 30 |
| F1B8 | pone.0341894.s001.xlsx [dataset], column 'Overall_satisfaction' | `np.random.seed(42)`, then `np.random.normal(8.51, 0.8, 1230)` | — | 1200–1229 | 28 of 28 |
| F1B9 | pone.0341894.s001.xlsx [dataset], column 'Aesthetic_satisfaction' | `np.random.seed(42)`, then `np.random.normal(8.31, 0.8, 1230)` | — | 1200–1229 | 28 of 28 |
| F1B10 | pone.0341894.s001.xlsx [dataset], column 'Surgery_duration_min' | `np.random.seed(42)`, then `np.random.normal(60, 10, 150)` | — | 126–149 | 24 of 24 |
| F1B11 | pone.0341894.s001.xlsx [dataset], column 'Overall_satisfaction' | `np.random.seed(42)`, then `np.random.normal(9.21, 0.704, 1260)` | — | 1229–1259 | 24 of 24 |
| F1B12 | pone.0341894.s001.xlsx [dataset], column 'Aesthetic_satisfaction' | `np.random.seed(42)`, then `np.random.normal(9.01, 0.704, 1260)` | — | 1229–1259 | 24 of 24 |
| F1B13 | pone.0341894.s001.xlsx [dataset], column 'Marginal_bone_12mo' | `np.random.seed(42)`, then `-0.5 + -0.3 * np.random.standard_normal(1158)` | — | 1140–1157 | 17 of 17 |
| F1B14 | pone.0341894.s001.xlsx [dataset], column 'Marginal_bone_loss_12mo' | `np.random.seed(42)`, then `np.random.normal(0.5, 0.3, 1158)` | — | 1140–1157 | 17 of 17 |
| F1B15 | pone.0341894.s001.xlsx [dataset], column 'Marginal_bone_12mo' | `np.random.seed(42)`, then `-2 + -0.5 * np.random.standard_normal(1110)` | — | 1094–1109 | 16 of 16 |
| F1B16 | pone.0341894.s001.xlsx [dataset], column 'Marginal_bone_loss_12mo' | `np.random.seed(42)`, then `np.random.normal(2, 0.5, 1110)` | — | 1094–1109 | 16 of 16 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `implant_trial.csv` | S1 Dataset as published, paper's column names |
| `replay.py`, `compare.csv` | NumPy-only regeneration; published, generated, difference per cell |
| `checks.py`, `scan_categorical.py` | comparisons with the paper's tables; stream search for categorical columns |
| `screen/` | `rngdetect` screen inputs and output for the unreported columns |
| `requirements.txt` | `numpy`, `scipy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "The authors extend their appreciation to the Deanship of Scientific Research at King Khalid University for funding this work through the Small Group Research Project under grant number RGP1/3/46 The funders had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript."
