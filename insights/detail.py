from pathlib import Path
import csv

folder = Path(__file__).resolve().parent
with (folder / 'comparison.csv').open(encoding='utf-8-sig') as f:
    data = list(csv.DictReader(f))

rows = []
# Count how each next-layer class was composed. Denominators are column totals.
columns = ['context_class','from_positive','from_neutral','from_negative','total',
           'from_positive_pct','from_neutral_pct','from_negative_pct']
classes = ['positif','netral','negatif']
assert [r['prediksi_awal'] for r in data]==classes
for c in classes:
    parts = [int(r[c]) for r in data]
    total = sum(parts)
    rows.append([c,*parts,total,*[round(100*v/total,2) for v in parts]])
assert sum(r[4] for r in rows)==510

assert rows and all(len(r) == len(columns) for r in rows)
with (folder / 'detail.csv').open('w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(columns)
    writer.writerows(rows)
