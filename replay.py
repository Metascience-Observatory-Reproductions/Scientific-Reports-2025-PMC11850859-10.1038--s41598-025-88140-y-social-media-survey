"""Regenerate the supplementary survey dataset of PMC11850859 from R's set.seed(123).

Paper: "Association between social media use, physical activity level, and depression and anxiety
among college students: a cross-cultural comparative study", Scientific Reports 2025, 15: 6596.
https://doi.org/10.1038/s41598-025-88140-y

The supplementary file 41598_2025_88140_MOESM1_ESM.csv (transcribed here as
PMC11850859-social-media-survey.csv) has 1,500 rows, one per "participant", and 14 columns. This
script regenerates all 13 non-ID columns with R's default random stream (rstream.py, plain NumPy;
the same recipe in base R is replay.R):

    set.seed(123); n <- 1500
    age        <- round(runif(n, 18, 25))
    gender     <- sample(c("Male", "Female"), n, replace = TRUE)
    university <- sample(c("Peking", "Tsinghua", "Fudan", "Shanghai Jiao Tong", "Sichuan",
                           "Xi'an Jiaotong", "Wuhan", "Sun Yat-sen"), n, replace = TRUE)
    major      <- sample(c("STEM", "Humanities", "Social Sciences", "Vocational"), n, replace = TRUE)
    background <- sample(c("Urban", "Rural"), n, replace = TRUE, prob = c(0.6, 0.4))
    region     <- sample(c("Eastern", "Central", "Western"), n, replace = TRUE, prob = c(0.5, 0.3, 0.2))
    # seven correlated variables, drawn like MASS::mvrnorm(n, rep(0, 7), COR) and then rescaled
    x <- mvrnorm(n, rep(0, 7), COR)
    smuis <- 3.8 + 0.5 * x[, 1];  dass_depression <- round(14 + 3 * x[, 2])
    physical_activity <- round(2145 + 400 * x[, 3]);  dass_anxiety <- round(13 + 3 * x[, 4])
    sleep_quality <- round(6.8 + 1 * x[, 5]);  individualism <- 3.9 + 0.3 * x[, 6]
    academic_stress <- 2.9 + 0.3 * x[, 7]

Run:  python replay.py      (needs numpy; exits non-zero if any claimed cell fails to reproduce)
Writes compare.csv: for every column <col>_published, <col>_generated (the generator's exact
output, before any rounding) and <col>_diff (published - generated; blank for text columns).
"""

import csv
import sys
from pathlib import Path

import numpy as np

import rstream

HERE = Path(__file__).resolve().parent
N = 1500
rows = list(csv.DictReader(open(HERE / "PMC11850859-social-media-survey.csv", encoding="utf-8")))
assert len(rows) == N

# --- the generating recipe ---------------------------------------------------------------------
rs = rstream.set_seed(123)
u = rstream.runif(rs, 6 * N)                   # R: runif(1500) and five sample() calls, one uniform per draw
block = [u[i * N:(i + 1) * N] for i in range(6)]

CATEGORIES = {
    "gender": ["Male", "Female"],
    "university": ["Peking", "Tsinghua", "Fudan", "Shanghai Jiao Tong", "Sichuan", "Xi'an Jiaotong", "Wuhan",
                   "Sun Yat-sen"],
    "major": ["STEM", "Humanities", "Social Sciences", "Vocational"],
    "background": ["Urban", "Rural"],
    "region": ["Eastern", "Central", "Western"],
}
gen = {"age": 18 + 7 * block[0]}                                      # round(runif(n, 18, 25))
gen["gender"] = [CATEGORIES["gender"][i] for i in rstream.sample_index(block[1], 2)]
gen["university"] = [CATEGORIES["university"][i] for i in rstream.sample_index(block[2], 8)]
gen["major"] = [CATEGORIES["major"][i] for i in rstream.sample_index(block[3], 4)]
gen["background"] = [CATEGORIES["background"][i] for i in rstream.sample_prob(block[4], [0.6, 0.4])]
gen["region"] = [CATEGORIES["region"][i] for i in rstream.sample_prob(block[5], [0.5, 0.3, 0.2])]

# seven correlated normals: 7 x 1500 standard normals (R's rnorm(7 * 1500), filled by column), mixed by the
# eigen decomposition of the correlation matrix, then rescaled to the means and SDs below
VARS = ["smuis", "dass_depression", "physical_activity", "dass_anxiety", "sleep_quality", "individualism",
        "academic_stress"]
MEAN = np.array([3.8, 14, 2145, 13, 6.8, 3.9, 2.9])
SD = np.array([0.5, 3, 400, 3, 1, 0.3, 0.3])
COR = np.eye(7)
for (i, j), r in {(0, 1): .3, (0, 2): -.2, (0, 3): .3, (0, 4): .3, (0, 5): -.2, (0, 6): .2,
                  (1, 2): -.1, (1, 3): .7, (1, 4): -.2, (1, 5): -.1, (1, 6): .2,
                  (2, 3): -.2, (2, 4): -.2, (2, 5): .1, (2, 6): -.1,
                  (3, 4): -.3, (3, 5): -.2, (3, 6): .3, (4, 5): .1, (4, 6): -.2, (5, 6): -.1}.items():
    COR[i, j] = COR[j, i] = r
# sign of each eigenvector (LAPACK leaves it free): the loading on this variable's row must have this sign
ANCHORS = [(3, -1), (4, 1), (5, -1), (6, -1), (2, -1), (0, 1), (3, -1)]
z = rstream.rnorm_std(rs, 7 * N).reshape(7, N).T          # column k of z is rnorm block k
x = z @ rstream.eigen_loadings(COR, ANCHORS).T            # N x 7 correlated standard normals
y = MEAN + SD * x
for j, v in enumerate(VARS):
    gen[v] = y[:, j]

# --- compare with the published values ---------------------------------------------------------
COLS = ["age", "gender", "university", "major", "background", "region"] + VARS
INTEGER = {"age", "dass_depression", "physical_activity", "dass_anxiety", "sleep_quality"}
TEXT = set(CATEGORIES)
out = [{"id": r["id"]} for r in rows]
tally = {}
exact15 = 0
for c in COLS:
    ok = 0
    for i, r in enumerate(rows):
        pub_txt, g = r[c], gen[c][i]
        row = out[i]
        row[c + "_published"] = pub_txt
        if c in TEXT:
            hit = pub_txt == g
            row[c + "_generated"], row[c + "_diff"] = g, ""
        else:
            pub = float(pub_txt)
            d = pub - g
            row[c + "_generated"] = repr(float(g))
            row[c + "_diff"] = "0" if d == 0 else f"{d:.2e}"
            if c in INTEGER:
                hit = pub == np.round(g)                    # printed as round() of the generated value
            else:
                # printed with 15 significant digits; floating-point noise between eigen routines is a few
                # units of the 15th digit at most
                unit = 10.0 ** (np.floor(np.log10(abs(pub))) - 14)
                hit = abs(d) <= 2 * unit
                exact15 += f"{g:.15g}" == pub_txt
        ok += bool(hit)
    tally[c] = ok

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for c in COLS:
    print(f"{c:18s} {tally[c]} of {N} reproduced")
tot, n = sum(tally.values()), N * len(COLS)
cont = [c for c in COLS if c not in INTEGER and c not in TEXT]
print(f"\n({exact15} of {N * len(cont)} cells in the continuous columns {', '.join(cont)} agree with all 15 printed "
      "digits; the rest are within 2 units of the 15th digit)")
print(f"\n{tot} of {n} claimed cells reproduced: {len(COLS)} columns x {N} rows (five text columns exactly, "
      "five integer-valued columns as round() of the generated value, three continuous columns to 15 "
      "significant digits).")
sys.exit(0 if tot == n else 1)
