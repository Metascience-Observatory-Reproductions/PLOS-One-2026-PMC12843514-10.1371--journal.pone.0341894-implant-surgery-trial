"""Regenerate the numeric columns of the S1 Dataset of PLOS One 21(1) e0341894 with NumPy only.

One program, one seed:  np.random.seed(42), then the draws below in order, from the legacy
(Mersenne Twister) generator.  `np.random.normal(mean, sd, n)` equals `mean + sd * z` for the
next n values z of the stream, so the program is written with a running stream `draw(n)`.

Run:  python replay.py
Reads implant_trial.csv (the published dataset), writes compare.csv, prints a summary whose last
line is "N of N ...", and exits non-zero unless every claimed cell equals the published value
at its printed precision.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 90
GROUP = np.repeat([0, 1, 2], 30)            # Freehand, Pilot-drilled, Fully guided (rows 1-30, 31-60, 61-90)

rs = np.random.RandomState(42)              # np.random.seed(42)


def draw(n):
    """The next n standard-normal values of the stream (what np.random.normal(0, 1, n) returns)."""
    return rs.standard_normal(n)


def per_group(params, z):
    """mean_g + sd_g * z with (mean, sd) chosen by each row's group."""
    a = np.array([p[0] for p in params])[GROUP]
    b = np.array([p[1] for p in params])[GROUP]
    return a + b * z


# ---- the recipe: (mean, sd) per group; the numbers are those of the paper's Tables 3-8 -----------------
g = {}                                                         # column -> unrounded generated values
raw = {}                                                       # column -> values before clipping
g['Age'] = 55 + 10 * draw(N)                                   # stream 0-89
raw['Surgery_duration_min'] = np.concatenate(                  # stream 90-179, one block of 30 per group
    [m + s * draw(30) for m, s in [(75, 8), (60, 10), (45, 6)]])
z = draw(360).reshape(N, 4)                                    # stream 180-539: four values per patient
for k, (col, par) in enumerate([
        ('Coronal_dev_mm', [(1.8, .5), (1.0, .3), (.6, .2)]),
        ('Apical_dev_mm', [(2.5, .5), (1.4, .3), (.9, .2)]),
        ('Depth_dev_mm', [(1.2, .3), (.7, .2), (.4, .1)]),
        ('Angular_dev_deg', [(8, 2), (4, 1), (2, .5)])]):
    g[col] = per_group(par, z[:, k])
z = draw(180).reshape(N, 2)                                    # stream 540-719: two values per patient
g['Day1_Pain_VAS'] = per_group([(5.2, 1), (4.5, .8), (3.8, .7)], z[:, 0])
g['Day3_Swelling_cm'] = per_group([(3.5, .5), (2.8, .4), (2.2, .3)], z[:, 1])
g['ISQ_baseline'] = 63 + 4 * draw(N)                           # stream 720-809
z = draw(270).reshape(N, 3)                                    # stream 810-1079: three values per patient
g['ISQ_3mo'] = per_group([(72.1, 5.3), (74.8, 4.9), (78.4, 4.1)], z[:, 0])
g['ISQ_6mo'] = per_group([(75.6, 5.1), (77.9, 4.7), (81.2, 3.8)], z[:, 1])
g['ISQ_12mo'] = per_group([(79.2, 4.9), (81.7, 4.4), (83.8, 3.6)], z[:, 2])
raw['Marginal_bone_loss_12mo'] = np.concatenate(               # stream 1080-1169
    [m + s * draw(30) for m, s in [(2, .5), (1.5, .6), (.5, .3)]])
raw['Overall_satisfaction'] = np.concatenate(                  # stream 1170-1259
    [m + s * draw(30) for m, s in [(7.2, 1), (8.51, .8), (9.21, .704)]])

# ---- bounds the values are held at ----------------------------------------------------------------------
dur = raw['Surgery_duration_min'].copy()
dur[30:60] = np.minimum(dur[30:60], 75)                        # Pilot-drilled: at most 75 min
dur[60:90] = np.minimum(dur[60:90], 55)                        # Fully guided: at most 55 min
g['Surgery_duration_min'] = dur
g['Marginal_bone_loss_12mo'] = np.maximum(raw['Marginal_bone_loss_12mo'], 0)       # loss is not negative
g['Overall_satisfaction'] = np.minimum(raw['Overall_satisfaction'], 10)            # scale ends at 10
bound = {                                                      # column -> boolean array: raw value is past the bound
    'Surgery_duration_min': dur != raw['Surgery_duration_min'],
    'Marginal_bone_loss_12mo': g['Marginal_bone_loss_12mo'] != raw['Marginal_bone_loss_12mo'],
    'Overall_satisfaction': g['Overall_satisfaction'] != raw['Overall_satisfaction'],
}

# ---- derived columns ------------------------------------------------------------------------------------
g['Marginal_bone_12mo'] = -g['Marginal_bone_loss_12mo']
g['Marginal_bone_6mo'] = 0.6 * np.round(g['Marginal_bone_12mo'], 2)   # 0.6 x the PRINTED 12-month value
g['Aesthetic_satisfaction'] = g['Overall_satisfaction'] - 0.2         # Overall minus 0.2 (rounded or not: same)
bound['Marginal_bone_12mo'] = bound['Marginal_bone_loss_12mo']
bound['Marginal_bone_6mo'] = bound['Marginal_bone_loss_12mo']
bound['Aesthetic_satisfaction'] = bound['Overall_satisfaction']

DECIMALS = {'Age': 2, 'Surgery_duration_min': 0, 'Coronal_dev_mm': 2, 'Apical_dev_mm': 2, 'Depth_dev_mm': 2,
            'Angular_dev_deg': 2, 'Day1_Pain_VAS': 2, 'Day3_Swelling_cm': 2, 'ISQ_baseline': 2, 'ISQ_3mo': 2,
            'ISQ_6mo': 2, 'ISQ_12mo': 2, 'Marginal_bone_6mo': 3, 'Marginal_bone_12mo': 2,
            'Marginal_bone_loss_12mo': 2, 'Overall_satisfaction': 1, 'Aesthetic_satisfaction': 1}
ORDER = list(DECIMALS)
# published cells the recipe does not reproduce (listed in the README under "Not explained")
NOT_REPRODUCED = {('Surgery_duration_min', 61)}                # (column, PatientID)

# ---- compare with the published values -------------------------------------------------------------------
rows = list(csv.DictReader(open(HERE / 'implant_trial.csv', encoding='utf-8')))
assert len(rows) == N
out = [{'PatientID': r['PatientID'], 'Group': r['Group']} for r in rows]
tally = {c: dict(reproduced=0, bound=0, missing=0, exception=0, failed=0) for c in ORDER}
failures, bound_cells = [], []
for c in ORDER:
    for i, r in enumerate(rows):
        cell = r[c].strip()
        gen = float(g[c][i])
        pid = int(r['PatientID'])
        if cell == '':
            out[i].update({f'{c}_published': '', f'{c}_generated': repr(gen), f'{c}_diff': ''})
            tally[c]['missing'] += 1                              # empty cell (implant lost): nothing to compare
            continue
        pub = float(cell)
        d = pub - gen
        out[i].update({f'{c}_published': cell, f'{c}_generated': repr(gen),
                       f'{c}_diff': '0' if d == 0 else f'{d:.2e}'})
        ok = abs(round(gen, DECIMALS[c]) - pub) < 1e-9
        if (c, pid) in NOT_REPRODUCED:
            tally[c]['exception'] += 1
            assert not ok, (c, pid)
        elif not ok:
            tally[c]['failed'] += 1
            failures.append((c, pid, cell, gen))
        elif bound.get(c, np.zeros(N, bool))[i]:
            tally[c]['bound'] += 1                                # equals the bound; the draw lies past it
            bound_cells.append((c, pid))
        else:
            tally[c]['reproduced'] += 1
with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, ['PatientID', 'Group'] + [f'{c}_{k}' for c in ORDER for k in ('published', 'generated', 'diff')])
    w.writeheader()
    w.writerows(out)

print(f'{"column":26s} {"reproduced":>10s} {"at bound":>9s} {"empty":>6s} {"not reproduced":>15s}')
for c in ORDER:
    t = tally[c]
    print(f'{c:26s} {t["reproduced"]:10d} {t["bound"]:9d} {t["missing"]:6d} {t["exception"] + t["failed"]:15d}')
n_ok = sum(t['reproduced'] for t in tally.values())
n_bound = sum(t['bound'] for t in tally.values())
n_exc = sum(t['exception'] for t in tally.values())
n_claimed = n_ok + sum(t['failed'] for t in tally.values())
for c, pid, cell, gen in failures:
    print(f'MISMATCH {c} PatientID {pid}: published {cell}, generated {gen!r}')
print(f'\nCells equal to the bound with the generated draw past it: {len(bound_cells)}; '
      f'cells the recipe does not reproduce (see README): {n_exc}.')
print(f'{n_ok} of {n_claimed} claimed cells reproduced at the printed precision '
      f'({n_bound} more held at a bound, {n_exc} not reproduced).')
sys.exit(0 if n_ok == n_claimed else 1)
