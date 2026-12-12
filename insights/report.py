"""Compare raw topic rates, Wilson intervals and critical counts from rounded shares."""
import csv
import math
from pathlib import Path

out = Path(__file__).resolve().parent
table = out.parent / 'Coding/output/T7_absa.csv'
rows = []
z = 1.95996398454
with table.open(encoding='utf-8-sig') as src:
    for row in csv.DictReader(src):
        n = int(row['n'])
        rate = float(row['%neg'])
        # With rounded shares and small n, only one count may be compatible.
        matches = [k for k in range(n+1) if abs(k*100/n-rate) <= 0.05000001]
        if len(matches) != 1:
            raise ValueError(f"Ambiguous source percentage: {row}")
        k, = matches
        p = k/n
        a = 1 + z*z/n
        mid = (p+z*z/(2*n))/a
        half = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/a
        assert 0 <= mid-half <= p <= mid+half <= 1
        rows.append([row['aspek'], n, k, rate, round(100*(mid-half),2), round(100*(mid+half),2)])
rows.sort(key=lambda r:r[3], reverse=True)
with (out/'results.csv').open('w', newline='', encoding='utf-8') as dst:
    w = csv.writer(dst)
    w.writerow(['topic','labeled','critical','percent','wilson_low_pct','wilson_high_pct'])
    w.writerows(rows)
# Topics may overlap. Never sum them to estimate distinct comments.

