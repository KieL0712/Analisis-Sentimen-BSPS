"""Compare locked labels by ID. No training, inference or sentiment packages."""
from pathlib import Path
import csv
from hashlib import sha256
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from collections import Counter

out = Path(__file__).resolve().parent
book = out.parent / 'Coding/sampel_anotasi_bsps.xlsx'
if sha256(book.read_bytes()).hexdigest() != '995ed0b0dc069315935b148f1cfdfad3a032af71670dc85d234b33ae836cb294':
    raise ValueError('Use the original evaluation workbook. IDs depend on the sample order.')
with ZipFile(book) as z:
    rows = ET.fromstring(z.read('xl/worksheets/sheet4.xml')).findall('.//{*}row')
    old = {i: p for i, p in ([''.join(c.itertext()) for c in row[:2]] for row in rows[1:])}
import sys
if len(sys.argv) != 2:
    raise SystemExit('Usage: python insights/compare.py path/to/Label_BSPS_510.csv')
with Path(sys.argv[1]).open(encoding='utf-8-sig') as f:
    review = list(csv.DictReader(f))
classes = ['positif','netral','negatif']
assert len(old) == len(review) == 510 and set(old) == {r['id'] for r in review}
assert all(r['label_tinjauan'] in classes and old[r['id']] in classes for r in review)
counts = Counter((old[r['id']],r['label_tinjauan']) for r in review)
with (out/'comparison.csv').open('w',newline='') as f:
    w = csv.writer(f)
    w.writerow(['prediksi_awal']+classes)
    for p in classes:
        w.writerow([p]+[counts[p,t] for t in classes])
print('Agreement, raw sample:', sum(counts[t,t] for t in classes), '/', len(review))
print('Flagged:',sum(r['perlu_cek']=='ya' for r in review))
print(Counter(r['label_tinjauan'] for r in review))
