"""Search NumPy's seed-42 streams for a threshold rule behind the categorical columns.

For each binary column and each (stream, stride, offset): do the 90 stream values, split by group, separate the two
levels with one threshold per group (value < p for one level, >= p for the other)? A random match is very unlikely for
columns with 12-18 members of each level per group of 30.  Streams: random_sample() from seed 42, random_sample()
after the 1260 normals of replay.py, and standard_normal() from seed 42; offsets up to 12000, strides 1-6.
Implant_failure (3 'Yes' in 90) is left out: any stream separates it by chance.
Run:  python scan_categorical.py > screen/categorical_scan.txt
"""
import csv
from pathlib import Path

import numpy as np

rows = list(csv.DictReader(open(Path(__file__).resolve().parent / 'implant_trial.csv', encoding='utf-8')))
rs = np.random.RandomState(42); u0 = rs.random_sample(12000)
rs = np.random.RandomState(42); rs.standard_normal(1260); u1 = rs.random_sample(12000)
rs = np.random.RandomState(42); zs = rs.standard_normal(12000)
cols = {'Gender': 'F', 'Jaw': 'Maxilla', 'Site': 'Anterior', 'Intraop_complication': 'No'}
hits = 0
for c, level in cols.items():
    y = np.array([r[c] == level for r in rows])
    for name, u in (('uniform_seed42', u0), ('uniform_after_1260_normals', u1), ('normal_seed42', zs)):
        for st in range(1, 7):
            for off in range(0, len(u) - 90 * st):
                x = u[off:off + 90 * st:st]
                ok = True
                for a in (0, 30, 60):
                    yy, xx = y[a:a + 30], x[a:a + 30]
                    if yy.all() or (~yy).all():
                        continue
                    if not (xx[yy].max() < xx[~yy].min() or xx[~yy].max() < xx[yy].min()):
                        ok = False
                        break
                if ok:
                    print(c, name, 'stride', st, 'offset', off, 'separable')
                    hits += 1
    print(f'{c}: scanned 3 streams x strides 1-6 x offsets to 12000')
print('threshold-separable matches found:', hits)
