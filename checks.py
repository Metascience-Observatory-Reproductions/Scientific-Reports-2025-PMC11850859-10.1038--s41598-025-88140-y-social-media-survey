"""Consistency checks on the supplementary survey file of PMC11850859 that need no random-number
generator: the paper's own summaries recomputed from the file's 1,500 rows, and a few structural
patterns in the file.

Run:  python checks.py      (needs numpy; reads PMC11850859-social-media-survey.csv and, when
                             present, sources/10.1038--s41598-025-88140-y.xml for the quoted text)
"""

import csv
import re
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "PMC11850859-social-media-survey.csv", encoding="utf-8")))
N = len(rows)
NUM = ["age", "smuis", "dass_depression", "physical_activity", "dass_anxiety", "sleep_quality", "individualism",
       "academic_stress"]
col = {k: np.array([float(r[k]) for r in rows]) for k in NUM}
txt = {k: [r[k] for r in rows] for k in rows[0]}
female = np.array([r["gender"] == "Female" for r in rows])
region = np.array([r["region"] for r in rows])
urban = np.array([r["background"] == "Urban" for r in rows])


def hdr(i, t):
    print(f"\n{i}. {t}")


def r_(a, b, m=None):
    m = np.ones(N, bool) if m is None else m
    return np.corrcoef(a[m], b[m])[0, 1]


def ms(a):
    return f"{a.mean():.2f} ({a.std(ddof=1):.2f})"


hdr(1, "Table 4 and the Descriptive statistics paragraph, recomputed from the file (mean (SD))")
paper = {"smuis": "3.8 (0.9)", "physical_activity": "2145 (1230)", "dass_depression": "14.2 (9.1)",
         "dass_anxiety": "12.8 (8.7)", "individualism": "3.9 (0.7)", "sleep_quality": "6.8 (3.2)",
         "academic_stress": "2.9 (0.7)", "age": "20.7 (1.8)"}
rng = {"smuis": "1.0-6.0", "physical_activity": "0-5400", "dass_depression": "0-42", "dass_anxiety": "0-42",
       "individualism": "1.0-5.0", "sleep_quality": "0-21", "academic_stress": "1.0-5.0", "age": "18-25"}
for k in ["age", "smuis", "physical_activity", "dass_depression", "dass_anxiety", "individualism", "sleep_quality",
          "academic_stress"]:
    a = col[k]
    print(f"  {k:18s} paper {paper[k]:12s} file {ms(a):14s}  paper range {rng[k]:8s} file range {a.min():g}-{a.max():g}")
PAPER_NUM = {"smuis": (3.8, 0.9), "physical_activity": (2145, 1230), "dass_depression": (14.2, 9.1),
             "dass_anxiety": (12.8, 8.7), "individualism": (3.9, 0.7), "sleep_quality": (6.8, 3.2),
             "academic_stress": (2.9, 0.7), "age": (20.7, 1.8)}
print("  file mean as % difference from the paper's mean, and file SD / paper SD:")
for k, (pm, ps) in PAPER_NUM.items():
    print(f"    {k:18s} mean {100 * (col[k].mean() - pm) / pm:+5.1f}%   SD ratio {col[k].std(ddof=1) / ps:.2f}")

hdr(2, "Age: the paper gives 18-25, mean 20.7, SD 1.8; the file's ages are a flat distribution")
c = Counter(int(a) for a in col["age"])
print("  counts by age:", ", ".join(f"{a}: {c[a]}" for a in sorted(c)))
print(f"  mean {col['age'].mean():.3f}, SD {col['age'].std(ddof=1):.3f}. A flat draw rounded to integers puts half "
      f"weight on the two end ages: ends {c[18]} and {c[25]} against {np.mean([c[a] for a in range(19, 25)]):.0f} "
      "per interior age.")
print("  Correlation of age with the other numeric columns (paper: SMUIS r = -.15, physical activity r = .18):")
for k in NUM[1:]:
    print(f"    age vs {k:18s} r = {r_(col['age'], col[k]):+.3f}")

hdr(3, "Sample composition")
n_f = int(female.sum())
print(f"  gender: Male {N - n_f}, Female {n_f} ({100 * n_f / N:.1f}% female). Paper: '52% female' (Descriptive "
      "statistics), Table 9 'Male (n = 720)', 'Female (n = 780)', Methods 'equally divided'.")
print("  university:", dict(Counter(txt["university"])))
print(f"  {len(set(txt['university']))} distinct universities in the file; the paper lists eight named universities "
      "plus two vocational colleges (ten).")
print("  major:", dict(Counter(txt["major"])))
print("  region shares:", {k: f"{100 * v / N:.1f}%" for k, v in Counter(txt["region"]).items()},
      "(Table 12: East 45%, Central 35%, West 20%)")
print(f"  urban {100 * urban.mean():.1f}%, rural {100 * (1 - urban.mean()):.1f}%")
print("  Missing cells in the file:", sum(v == "" for r in rows for v in r.values()),
      "(Missing data analysis: 1,437 of 1,500 complete; Table 3 lists 27-42 missing cases per variable)")

hdr(4, "Pearson correlations (paper's Correlation analysis, Table 10) recomputed")
for a, b, p in [("smuis", "dass_depression", "r = .28"), ("smuis", "dass_anxiety", "r = .31"),
                ("physical_activity", "dass_depression", "r = -.22"), ("physical_activity", "dass_anxiety", "r = -.19"),
                ("smuis", "physical_activity", "r = -.15")]:
    print(f"  {a} vs {b:18s} paper {p:9s} file {r_(col[a], col[b]):+.3f}")
for lab, m in (("males", ~female), ("females", female)):
    print(f"  {lab}: SMUIS-depression r = {r_(col['smuis'], col['dass_depression'], m):+.2f}, "
          f"SMUIS-anxiety {r_(col['smuis'], col['dass_anxiety'], m):+.2f}, SMUIS-sleep "
          f"{r_(col['smuis'], col['sleep_quality'], m):+.2f}, PA-depression "
          f"{r_(col['physical_activity'], col['dass_depression'], m):+.2f}, PA-anxiety "
          f"{r_(col['physical_activity'], col['dass_anxiety'], m):+.2f}")
print("  Paper, Table 10: males .23 / .25 / -.21 / -.24 / -.22, females .34 / .37 / -.29 / -.20 / -.17.")

hdr(5, "Group differences (Tables 8 and 9) recomputed, mean (SD)")
for k, lab in (("smuis", "SMUIS"), ("physical_activity", "PA"), ("dass_depression", "depression"),
               ("dass_anxiety", "anxiety"), ("sleep_quality", "sleep")):
    print(f"  {lab:10s} male {ms(col[k][~female]):14s} female {ms(col[k][female]):14s}", end="")
    print("   " + "  ".join(f"{g} {ms(col[k][region == g])}" for g in ("Eastern", "Central", "Western")))
print("  Paper, Table 9 male / female: SMUIS 3.6 (0.8) / 4.2 (0.9); PA 2486 (1342) / 1897 (1156); depression "
      "12.5 (8.5) / 15.8 (9.2); anxiety 11.4 (7.8) / 14.2 (8.9); sleep 6.4 (3.1) / 7.2 (3.3).")
print("  Paper, Table 8 Eastern / Central / Western: SMUIS 4.2 / 3.7 / 3.5; PA 1890 / 2210 / 2335; depression "
      "13.8 / 15.6 / 13.2; anxiety 12.5 / 14.1 / 11.8.")
a, b = col["smuis"][urban], col["smuis"][~urban]
t = (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
print(f"  Urban vs rural SMUIS: {a.mean():.2f} vs {b.mean():.2f}, Welch t = {t:.2f} (paper: t = 2.87)")
a, b = col["smuis"][female], col["smuis"][~female]
t = (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
print(f"  Female vs male SMUIS: Welch t = {t:.2f} (paper: t = 3.24 in the Descriptive statistics paragraph, "
      "12.34 in Table 9)")

hdr(6, "Table 5 regression recomputed (standardised betas; long-term orientation is not in the file)")


def zs(v):
    return (v - v.mean()) / v.std(ddof=1)


smu, pa = zs(col["smuis"]), zs(col["physical_activity"])
X = np.column_stack([np.ones(N), smu, pa, smu * pa, zs(col["sleep_quality"]), zs(col["age"]), zs(female.astype(float)),
                     zs(col["academic_stress"]), zs(col["individualism"])])
names = ["SM Use", "Physical Activity", "SM Use x PA", "Sleep Quality", "Age", "Gender (Female)", "Academic Stress",
         "Individualism"]
paper5 = {"dass_depression": [0.25, -0.18, -0.12, -0.20, -0.05, 0.09, 0.22, -0.08],
          "dass_anxiety": [0.28, -0.15, -0.10, -0.18, -0.07, 0.11, 0.24, -0.10]}
for y, lab in (("dass_depression", "Depression"), ("dass_anxiety", "Anxiety")):
    yy = zs(col[y])
    beta, *_ = np.linalg.lstsq(X, yy, rcond=None)
    res = yy - X @ beta
    r2 = 1 - res.var() / yy.var()
    print(f"  {lab} (R2 = {r2:.2f}; paper R2 = {0.28 if y == 'dass_depression' else 0.31}):")
    for nm, b_, p in zip(names, beta[1:], paper5[y]):
        print(f"    {nm:18s} file {b_:+.2f}   paper {p:+.2f}")

hdr(7, "Table 6 mediation by sleep quality recomputed (standardised, no controls)")
for y, lab, tot_p, ind_p in (("dass_depression", "Depression", 0.250, 0.076), ("dass_anxiety", "Anxiety", 0.280, 0.069)):
    yy = zs(col[y])
    sl = zs(col["sleep_quality"])
    total = np.polyfit(smu, yy, 1)[0]
    a_path = np.polyfit(smu, sl, 1)[0]
    beta, *_ = np.linalg.lstsq(np.column_stack([np.ones(N), smu, sl]), yy, rcond=None)
    print(f"  {lab}: total {total:.3f}, a (SMUIS -> sleep) {a_path:+.3f}, b (sleep -> outcome) {beta[2]:+.3f}, "
          f"direct {beta[1]:.3f}, indirect a*b {a_path * beta[2]:+.3f}   (paper: total {tot_p}, indirect {ind_p})")

hdr(8, "Value patterns")
dep, anx = col["dass_depression"], col["dass_anxiety"]
print(f"  DASS-21 depression: {int((dep % 2 == 1).sum())} of {N} values odd; anxiety: {int((anx % 2 == 1).sum())} of "
      f"{N} odd. Table 4 gives the DASS-21 range as 0-42, which is twice the 0-21 raw sum of seven items scored "
      "0-3 (Research tools); a doubled sum takes even values only.")
print(f"  physical activity: all integers: {bool(np.all(col['physical_activity'] == np.round(col['physical_activity'])))}; "
      f"smallest {col['physical_activity'].min():g}, largest {col['physical_activity'].max():g}, "
      f"values at 0: {int((col['physical_activity'] == 0).sum())}")
m01 = int((np.abs(col["smuis"] * 10 - np.round(col["smuis"] * 10)) < 1e-6).sum())
print(f"  SMUIS is printed with 15 significant digits (e.g. {txt['smuis'][0]}); {len(set(txt['smuis']))} distinct "
      f"values in {N} rows; {m01} of {N} are multiples of 0.1, which is what the mean of the scale's 10 integer "
      "items (rated 1-6) would give.")
print(f"  SMUIS values between 1 and 2: {int((col['smuis'] < 2).sum())}; above 5.5: {int((col['smuis'] > 5.5).sum())}")
cult = [k for k in rows[0] if k in ("individualism", "power_distance", "masculinity", "uncertainty_avoidance",
                                     "long_term_orientation")]
print(f"  cultural-value columns in the file: {cult}; Table 4 lists five dimensions and Table 5 uses long-term "
      "orientation.")
print("  columns the paper analyses that the file does not contain: power distance, masculinity/femininity, "
      "uncertainty avoidance, long-term orientation, social support.")

hdr(9, "Article text")
xml = HERE / "sources" / "10.1038--s41598-025-88140-y.xml"
if xml.exists():
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", xml.read_text(encoding="utf-8")))
    for s in ("[Continue with existing conclusion section]", "This is an ideal placement because:",
              "available from the corresponding author upon reasonable request"):
        print(f"  found in the article: {s!r}: {s in t}")
else:
    print("  (sources/ not present; skipped)")
