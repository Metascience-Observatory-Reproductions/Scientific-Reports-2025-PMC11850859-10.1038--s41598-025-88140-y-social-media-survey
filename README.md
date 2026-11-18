# Reproducing data in "Association between social media use, physical activity level, and depression and anxiety among college students: a cross-cultural comparative study" with a random number generator

**Summary**
- **19,500 cells** (13 columns x 1,500 rows) of the paper's supplementary survey file are reproduced by R's `set.seed(123)` followed by `runif`, five `sample` calls and one seven-variable correlated normal draw: age, gender, university, major, urban/rural background, region, and seven questionnaire scores.
- One program draws every column in order from a single seed-123 stream. The screen flagged only the `age` column; the other twelve follow in the same stream.
- The paper presents the file's content as survey responses of "1,500 Chinese university students" recruited by "stratified random sampling" and does not say any value was simulated.
- The file's summaries disagree with the paper's tables in many places (standard deviations, group differences, regression coefficients, sample composition).

## Paper

Wang Q., Zhang J., Xiao M. "Association between social media use, physical activity level, and depression and anxiety among college students: a cross-cultural comparative study." *Scientific Reports* 2025; 15: 6596.
[doi:10.1038/s41598-025-88140-y](https://doi.org/10.1038/s41598-025-88140-y) · [Europe PMC](https://europepmc.org/article/PMC/PMC11850859).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

`41598_2025_88140_MOESM1_ESM.csv` is the article's only supplementary file ("Supplementary Material 1", with no description). It has 1,500 rows and the columns `id, age, gender, university, major, background, region, smuis, dass_depression, physical_activity, dass_anxiety, sleep_quality, individualism, academic_stress`, with no missing cells. `PMC11850859-social-media-survey.csv` is a copy.

What the paper says about the data:
- Research methods, Study participants: "A total of 1,500 participants were recruited through stratified random sampling from ten universities across the country."
- Same section: "The sample was equally divided between male and female students."
- Study results, Descriptive statistics: "The study sample consisted of 1,500 Chinese university students (mean age = 20.7 years, SD = 1.8), with 52% female participants."
- Data collection procedures: "Data collection was conducted over a three-month period using an online survey platform." and "All data was collected anonymously, with participants assigned unique identification codes to maintain confidentiality."
- Table 4 caption: "Descriptive statistics of key variables (N = 1,500)."
- Data availability: "The datasets used and/or analysed during the current study are available from the corresponding author upon reasonable request."

The paper does not say the file's values were simulated. The only randomness it mentions is the sampling of participants.

## Finding

```r
set.seed(123); n <- 1500
age        <- round(runif(n, 18, 25))
gender     <- sample(c("Male", "Female"), n, replace = TRUE)
university <- sample(c("Peking", "Tsinghua", "Fudan", "Shanghai Jiao Tong", "Sichuan",
                       "Xi'an Jiaotong", "Wuhan", "Sun Yat-sen"), n, replace = TRUE)
major      <- sample(c("STEM", "Humanities", "Social Sciences", "Vocational"), n, replace = TRUE)
background <- sample(c("Urban", "Rural"), n, replace = TRUE, prob = c(0.6, 0.4))
region     <- sample(c("Eastern", "Central", "Western"), n, replace = TRUE, prob = c(0.5, 0.3, 0.2))
x <- MASS::mvrnorm(n, rep(0, 7), COR)      # COR: the 7 x 7 correlation matrix below
smuis <- 3.8 + 0.5 * x[, 1];  dass_depression <- round(14 + 3 * x[, 2])
physical_activity <- round(2145 + 400 * x[, 3]);  dass_anxiety <- round(13 + 3 * x[, 4])
sleep_quality <- round(6.8 + x[, 5]);  individualism <- 3.9 + 0.3 * x[, 6]
academic_stress <- 2.9 + 0.3 * x[, 7]
```

- **Distributions.** Age is a flat draw on 18-25 rounded to integers, so the end ages are about half as common (103 and 99 against about 216). The five categorical columns are independent draws (universities and majors equally likely, background 60/40, region 50/30/20). The seven scores are correlated normals with the means and SDs above.
- **Correlations.** The variables are ordered smuis, depression, physical activity, anxiety, sleep, individualism, academic stress. SMUIS correlates .3, -.2, .3, .3, -.2, .2 with the other six; depression -.1, .7, -.2, -.1, .2 with the five after it; physical activity -.2, -.2, .1, -.1; anxiety -.3, -.2, .3; sleep .1, -.2; individualism with academic stress -.1. They are inferred from the file; the exact reproduction confirms them.
- **Stream positions.** Age is the first 1,500 draws, the five categorical columns the next 7,500, and the normals follow. No column is a single block of normals: each score mixes all seven blocks.
- **No derived columns.** Every column is a direct function of the draws. `id` is the row number and is not claimed.
- **The paper does not say the values were simulated.**

`python replay.py` (NumPy only) regenerates every cell and exits non-zero on any mismatch; `Rscript replay.R` does the same with R's own functions. Output:

    19500 of 19500 claimed cells reproduced: 13 columns x 1500 rows (five text columns exactly, five integer-valued columns as round() of the generated value, three continuous columns to 15 significant digits).

## Published vs generated values

Generated values are shown at the precision printed in the file (integers rounded, continuous values to 15 significant digits). `compare.csv` has all 13 columns (`background`, `region` and `major` are not shown here), the exact generated values and the differences. Row 1500 shows a last-digit difference in `smuis` (floating-point noise, see Technical notes).

<table>
<tr><th rowspan="2">id</th><th colspan="2">age</th><th colspan="2">gender</th><th colspan="2">university</th><th colspan="2">smuis</th><th colspan="2">dass_depression</th><th colspan="2">physical_activity</th><th colspan="2">dass_anxiety</th><th colspan="2">sleep_quality</th><th colspan="2">individualism</th><th colspan="2">academic_stress</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>20</td><td>20</td><td>Male</td><td>Male</td><td>Tsinghua</td><td>Tsinghua</td><td>3.22491700965125</td><td>3.22491700965125</td><td>13</td><td>13</td><td>2455</td><td>2455</td><td>13</td><td>13</td><td>7</td><td>7</td><td>3.75694402948328</td><td>3.75694402948328</td><td>2.27286894732741</td><td>2.27286894732741</td></tr>
<tr><td>2</td><td>24</td><td>24</td><td>Female</td><td>Female</td><td>Fudan</td><td>Fudan</td><td>4.53646476738507</td><td>4.53646476738507</td><td>13</td><td>13</td><td>1903</td><td>1903</td><td>14</td><td>14</td><td>7</td><td>7</td><td>3.67453591563082</td><td>3.67453591563082</td><td>3.17084168678392</td><td>3.17084168678392</td></tr>
<tr><td>3</td><td>21</td><td>21</td><td>Female</td><td>Female</td><td>Shanghai Jiao Tong</td><td>Shanghai Jiao Tong</td><td>2.84927768996181</td><td>2.84927768996181</td><td>12</td><td>12</td><td>2283</td><td>2283</td><td>11</td><td>11</td><td>7</td><td>7</td><td>4.18934748399379</td><td>4.18934748399379</td><td>2.81805992203115</td><td>2.81805992203115</td></tr>
<tr><td>1499</td><td>23</td><td>23</td><td>Female</td><td>Female</td><td>Tsinghua</td><td>Tsinghua</td><td>3.67479891245058</td><td>3.67479891245058</td><td>15</td><td>15</td><td>2467</td><td>2467</td><td>12</td><td>12</td><td>6</td><td>6</td><td>3.84180881561766</td><td>3.84180881561766</td><td>2.77532144344857</td><td>2.77532144344857</td></tr>
<tr><td>1500</td><td>21</td><td>21</td><td>Female</td><td>Female</td><td>Peking</td><td>Peking</td><td>3.21319845830003</td><td>3.21319845830004</td><td>10</td><td>10</td><td>2536</td><td>2536</td><td>13</td><td>13</td><td>6</td><td>6</td><td>4.10641442378355</td><td>4.10641442378355</td><td>3.11924038782676</td><td>3.11924038782676</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Means match Table 4, SDs do not.** The file's means are within 0.4% of the paper's for SMUIS, physical activity, individualism, sleep quality and academic stress (depression -1.6%, anxiety +1.1%, age +3.8%). Its SDs are 0.3-0.6 of the paper's for the seven scores (e.g. physical activity 394 against 1,230, depression 2.98 against 9.1) and 1.13 for age.
2. **Ranges.** The file's ranges sit inside Table 4's: physical activity 565-3,366 (paper 0-5,400), depression 4-24 and anxiety 2-22 (paper 0-42), sleep quality 4-10 (paper 0-21), SMUIS 2.16-5.47 (paper 1.0-6.0).
3. **Age.** The file's mean is 21.49 (SD 2.04) against the paper's 20.7 (1.8). Age correlates with the other columns at |r| <= 0.06, against the paper's r = -.15 with SMUIS and .18 with physical activity.
4. **Composition.** 770 male and 730 female (48.7% female), against "52% female" and Table 9's n = 720 / 780. The file names 8 universities (the paper's ten are these eight plus two vocational colleges, which have no university value in the file); regions are 50.5 / 31.8 / 17.7% against Table 12's 45 / 35 / 20%. No cell is missing, against the 1,437 of 1,500 complete cases reported (Table 3 lists 27-42 missing cases per variable).
5. **Correlations.** SMUIS with depression .287 and anxiety .290 (paper .28, .31); physical activity with depression -.123 and anxiety -.217 (paper -.22, -.19); SMUIS with physical activity -.208 (paper -.15).
6. **Group differences.** Male and female means are practically equal (SMUIS 3.78 / 3.79; paper 3.6 / 4.2; Welch t = 0.02 against the paper's 3.24 and 12.34). Region means differ by less than 0.15 SD (SMUIS 3.80 / 3.79 / 3.73; paper 4.2 / 3.7 / 3.5). Urban vs rural SMUIS t = -0.64 (paper 2.87).
7. **Regression (Table 5), standardised.** Depression: SMUIS +0.34 (paper +0.25), SMUIS x physical activity -0.00 (-0.12), academic stress +0.06 (+0.22), female -0.01 (+0.09); R2 0.18 (0.28). Anxiety: SMUIS +0.32 (+0.28), interaction +0.02 (-0.10), R2 0.30 (0.31). Long-term orientation is not in the file.
8. **Mediation (Table 6), no controls.** Indirect effects via sleep are -0.082 (depression) and -0.112 (anxiety); the paper reports +0.076 and +0.069.
9. **Value patterns.** DASS-21 depression and anxiety scores are odd in 775 and 764 of 1,500 rows; Table 4's 0-42 range is twice the 0-21 raw sum of seven 0-3 items, and doubled sums are even. SMUIS has 1,500 distinct 15-digit values, none a multiple of 0.1, which is what a mean of 10 integer items would give. The file has no column for four of the five cultural dimensions or for social support.
10. **Article text.** The Discussion section "Gender-specific patterns and implications" contains the sentences "[Continue with existing conclusion section]" and "This is an ideal placement because:".

## Not explained

- **How the file relates to the paper's tables.** Observations 1-8 show that several tables (4, 5, 6, 8, 9, 10) are not recomputed from this file. Whether the tables come from other data, or the file was prepared separately, is not stated.
- **`id`.** The row number 1-1,500; not claimed.
- **The generator's settings** (means, SDs, correlations, rounding) are inferred from the data. Clipping to the questionnaire ranges would not have changed any cell.
- **Eigenvector signs.** The seven normals are mixed through the eigen decomposition of the correlation matrix, whose eigenvector signs are free. The signs that reproduce the file differ in two of seven columns from what R 4.3.3's `eigen()` returns on the machine used here for this matrix order, so the authors' environment or variable order differed. The replay fixes the signs explicitly.
- **Floating-point noise.** The three continuous columns agree with all 15 printed digits in 3,821 of 4,500 cells in NumPy and the rest within 2 units of the 15th digit.

## Open checks

- Whether the file is the dataset analysed in the paper (the data availability statement says data are available "upon reasonable request" and does not mention the supplementary file).
- No earlier version (preprint, thesis) was found in a web search.
- Whether Figures 4-9 are plotted from this file.

## Technical notes

- R's `set.seed(123)` scrambles the seed with 50 steps of `s = 69069 s + 1` and fills the 624-word Mersenne-Twister state. Each uniform is one 32-bit output times 2^-32; each normal by inversion takes two uniforms. The six uniform blocks use words 0-8,999, the 10,500 normals words 9,000-29,999 (seven blocks of 1,500 normals; the screen's normal stream index is 4,500-14,999).
- `sample()` without weights draws `floor(65536 u)` and keeps the low bits (R >= 3.6); with weights it takes the first item whose cumulative probability is >= u.
- The normals are mixed as `V diag(sqrt(eigenvalues)) z`; `rstream.py` implements everything in NumPy.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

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
| F1B1 | , column 'age' | — (R's generator) | R: `set.seed(123)`, then `runif(1500, 18, 25.0)` | 0–1499 | 1500 of 1500 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py` and `replay.R`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | the paper, the values, the recipe, checks, what is not explained |
| `PMC11850859-social-media-survey.csv` | the supplementary file, 1,500 rows |
| `replay.py` | regenerates the values with NumPy and compares every cell; exits non-zero on any mismatch |
| `rstream.py` | R's `set.seed`, `runif`, `sample` and `rnorm` stream in plain NumPy, used by `replay.py` |
| `replay.R` | the same recipe in base R |
| `checks.py` | the paper's summaries recomputed from the file, and structural patterns |
| `compare.csv` | published, generated (exact) and diff for each of the 13 columns |
| `screen/run_meta.json` | the `rngdetect` run record (inputs screened, version, date) |
| `sources/` | the article XML and PDF and the supplementary file, for local reference; not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.R`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
Rscript replay.R
cd rngdetect_replay_kit && python replay.py && Rscript replay.R
```

**Funding stated** (Funding). "None."
