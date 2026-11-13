"""Consistency checks on the S1 Dataset that need no random-number generator.

Run:  python checks.py        (needs numpy and scipy; reads implant_trial.csv)
Every number quoted in README.md section "Supporting observations" is printed here.
"""
import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'implant_trial.csv', encoding='utf-8')))
GROUPS = ['Freehand', 'Pilot-drilled', 'Fully guided']
idx = {g: [i for i, r in enumerate(rows) if r['Group'] == g] for g in GROUPS}


def col(c):
    return np.array([float(r[c]) if r[c].strip() != '' else np.nan for r in rows])


def gstat(c):
    x = col(c)
    return [(np.nanmean(x[idx[g]]), np.nanstd(x[idx[g]], ddof=1)) for g in GROUPS]


print('1. Group sizes:', {g: len(v) for g, v in idx.items()}, '(paper: 30 per group)')

# ---------------------------------------------------------------------------------------------
print('\n2. Dataset group means (SD) against the values printed in the paper\'s tables')
paper = [  # (label, column, table, [(mean, sd or None) per group])
    ('Age (Table 3)', 'Age', [(54.6, 10.2), (55.1, 11.4), (55.3, 9.8)]),
    ('Surgery duration, "Avg" (Table 4)', 'Surgery_duration_min', [(75, None), (60, None), (45, None)]),
    ('Pain VAS "Mean" (Table 5)', 'Day1_Pain_VAS', [(5.2, None), (4.5, None), (3.8, None)]),
    ('Swelling cm (Table 5)', 'Day3_Swelling_cm', [(3.5, None), (2.8, None), (2.2, None)]),
    ('ISQ baseline (Table 8)', 'ISQ_baseline', [(62.1, 4.8), (63.4, 4.5), (64.8, 4.2)]),
    ('ISQ 3 months (Table 8)', 'ISQ_3mo', [(72.1, 5.3), (74.8, 4.9), (78.4, 4.1)]),
    ('ISQ 6 months (Table 8)', 'ISQ_6mo', [(75.6, 5.1), (77.9, 4.7), (81.2, 3.8)]),
    ('ISQ 12 months (Table 8)', 'ISQ_12mo', [(79.2, 4.9), (81.7, 4.4), (83.8, 3.6)]),
    ('Bone loss 12 months mm (Table 6)', 'Marginal_bone_loss_12mo', [(2.0, 0.5), (1.5, 0.6), (0.5, 0.3)]),
    ('Overall satisfaction (Table 7)', 'Overall_satisfaction', [(7.2, None), (8.5, None), (9.2, None)]),
    ('Aesthetic satisfaction (Table 7)', 'Aesthetic_satisfaction', [(7.0, None), (7.8, None), (8.5, None)]),
]
for label, c, p in paper:
    s = gstat(c)
    txt = '   '.join(f'{g[:4]} {m:.2f} ({sd:.2f}) vs {pm}' + (f' ({psd})' if psd else '')
                     for g, (m, sd), (pm, psd) in zip(GROUPS, s, p))
    print(f'   {label}: {txt}')
print('   The paper reports no ISQ or deviation values that equal these sample means; the numbers it prints '
      'are round targets (replay.py uses exactly those targets as the generator\'s mean and SD).')

# ---------------------------------------------------------------------------------------------
print('\n3. Categorical counts: dataset against the paper')
def counts(c, level):
    return [sum(1 for i in idx[g] if rows[i][c] == level) for g in GROUPS]
print('   Gender M/F, dataset:', [f'{m}/{30 - m}' for m in counts('Gender', 'M')], ' Table 3: 15/15, 14/16, 16/14')
print('   Jaw Maxilla/Mandible, dataset:', [f'{m}/{30 - m}' for m in counts('Jaw', 'Maxilla')], ' Table 3: 17/13, 16/14, 18/12')
print('   Site Anterior/Posterior, dataset:', [f'{m}/{30 - m}' for m in counts('Site', 'Anterior')], ' Table 3: 12/18, 13/17, 14/16')
comp = [sum(1 for i in idx[g] if rows[i]['Intraop_complication'] != 'No') for g in GROUPS]
print('   Intraoperative complications, dataset:', comp, ' Table 4: 3, 2, 1')
fail = counts('Implant_failure', 'Yes')
print('   Implant failures, dataset:', fail, ' Table 4 (28/30, 30/30, 29/30 placements): 2, 0, 1;'
      ' Table 7 survival 26/30, 30/30, 28/30: 4, 0, 2; Results text "4/30, 0/30, 2/30": 4, 0, 2')
for c, lv in [('Gender', 'M'), ('Jaw', 'Maxilla'), ('Site', 'Anterior')]:
    tab = np.array([[k, 30 - k] for k in counts(c, lv)])
    print(f'   chi-square p for {c} across groups (dataset): {stats.chi2_contingency(tab)[1]:.2f}')
print('   Paper: gender p = 0.88, jaw p = 0.81, site p = 0.69 (Fisher\'s exact; the tabulated counts, not these, are what the paper tests)')

# ---------------------------------------------------------------------------------------------
print('\n4. One-way ANOVA recomputed from the dataset')
for c, rep in [('Age', 'p = 0.74'), ('Surgery_duration_min', 'p < 0.01'), ('Overall_satisfaction', 'p < 0.01')]:
    x = col(c)
    f, p = stats.f_oneway(*[x[idx[g]][~np.isnan(x[idx[g]])] for g in GROUPS])
    print(f'   {c}: F = {f:.2f}, p = {p:.2g}   (paper: {rep})')

# ---------------------------------------------------------------------------------------------
print('\n5. Identities between columns')
loss, b12, b6 = col('Marginal_bone_loss_12mo'), col('Marginal_bone_12mo'), col('Marginal_bone_6mo')
ok = ~np.isnan(loss)
print(f'   Marginal_bone_12mo = -Marginal_bone_loss_12mo in {int(np.sum(np.abs(b12[ok] + loss[ok]) < 1e-9))} of {int(ok.sum())} rows with a value')
print(f'   Marginal_bone_6mo = 0.6 x Marginal_bone_12mo (to 3 decimals) in {int(np.sum(np.abs(np.round(0.6 * b12[ok], 3) - b6[ok]) < 1e-9))} of {int(ok.sum())} rows')
ov, ae = col('Overall_satisfaction'), col('Aesthetic_satisfaction')
print(f'   Aesthetic_satisfaction = Overall_satisfaction - 0.2 (to 1 decimal) in {int(np.sum(np.abs(np.round(ov - 0.2, 1) - ae) < 1e-9))} of 90 rows')
print(f'   Overall_satisfaction equals 10.0 in {int(np.sum(ov == 10))} rows; Aesthetic is 9.8 in {int(np.sum(ae == 9.8))} rows')
print(f'   Marginal_bone_baseline is 0 in {int(np.sum(col("Marginal_bone_baseline") == 0))} of 90 rows')
print(f'   Failure_YesNo = Implant_failure in {sum(r["Failure_YesNo"] == r["Implant_failure"] for r in rows)} of 90 rows')
print('   Bone loss is 0.00 in rows (PatientID):', [r['PatientID'] for r in rows if r['Marginal_bone_loss_12mo'] in ('0', '0.0')])
print('   Bone loss is never negative, minimum', np.nanmin(loss))

# ---------------------------------------------------------------------------------------------
print('\n6. Empty cells (lost implants)')
for r in rows:
    if r['Implant_failure'] == 'Yes':
        empt = [c for c in ('ISQ_6mo', 'ISQ_12mo', 'Marginal_bone_6mo', 'Marginal_bone_12mo', 'Marginal_bone_loss_12mo')
                if r[c].strip() == '']
        print(f'   PatientID {r["PatientID"]} ({r["Group"]}): Time_to_failure_mo = {r["Time_to_failure_mo"]}; empty: {empt}')
print('   Patients with a failure but a 6-month bone value empty although the failure is later than 6 months: ',
      [r['PatientID'] for r in rows if r['Implant_failure'] == 'Yes' and float(r['Time_to_failure_mo']) > 6
       and r['Marginal_bone_6mo'].strip() == ''])
print('   Results text: "88 completed the 12-month follow-up; two patients were lost to follow-up". '
      f'Rows with an ISQ_12mo value: {int(np.sum(~np.isnan(col("ISQ_12mo"))))}; rows with a Marginal_bone_12mo value: {int(ok.sum())}.')

# ---------------------------------------------------------------------------------------------
print('\n7. Rounding patterns')
for c in ['Age', 'Coronal_dev_mm', 'ISQ_3mo', 'Overall_satisfaction', 'Marginal_bone_6mo']:
    x = [r[c] for r in rows if r[c].strip() != '']
    print(f'   {c}: values written with {sorted({len(v.split(".")[1]) if "." in v else 0 for v in x})} decimals')
print('   Surgery_duration_min is integer-valued:', all(float(r['Surgery_duration_min']).is_integer() for r in rows))
print('   Table 4 "Range" for surgery duration: Freehand 50-75, Pilot-drilled 25-60, Fully guided 30-55; dataset ranges:',
      [(int(np.nanmin(col('Surgery_duration_min')[idx[g]])), int(np.nanmax(col('Surgery_duration_min')[idx[g]]))) for g in GROUPS])
