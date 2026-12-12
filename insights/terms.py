"""Document frequencies for a curated vocabulary. No individual text is exported."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import re
from zipfile import ZipFile
from xml.etree import ElementTree as ET

out = Path(__file__).resolve().parent
book = out.parent/'Coding/sampel_anotasi_bsps.xlsx'
if sha256(book.read_bytes()).hexdigest() != '995ed0b0dc069315935b148f1cfdfad3a032af71670dc85d234b33ae836cb294':
    raise ValueError('Expected original evaluation workbook')
words = set("""rumah bedah semoga selalu sukses semangat lancar sangat program alhamdulillah sehat
swadaya membantu masyarakat berkah bsps bermanfaat banyak perjuangan bantuan warga
rakyat daerah layak kpr tukang juta beli hadir tolong membutuhkan terima subsidi
bersyukur bangun desa cicil harga huni gaji lokasi tanah waktu mampu tim bagus
kerja tetap kegiatan berjalan baik sendiri""".split())
pairs = set("""bedah rumah|sukses selalu|rumah swadaya|program bedah|semoga lancar|sehat selalu|luar biasa|sangat membantu|team bsps|membantu masyarakat|terima kasih|semoga berkah|semangat terus|rumah subsidi|layak huni|berjalan lancar|kurang mampu|sangat bermanfaat|beli rumah|punya rumah|tepat sasaran""".split('|'))
freq = Counter()
with ZipFile(book) as z:
    rows = ET.fromstring(z.read('xl/worksheets/sheet2.xml')).findall('.//{*}row')[1:]
    assert len(rows) == 510
    for row in rows:
        assert row[1].get('r').startswith('B')
        text = ''.join(row[1].itertext()).lower()
        tokens = re.findall('[a-z]+', text)
        freq.update(words.intersection(tokens))
        freq.update(pairs.intersection(a+' '+b for a,b in zip(tokens,tokens[1:])))
with (out/'terms.csv').open('w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['term','tokens','comments','sample','pct'])
    for term,n in sorted(freq.items(),key=lambda r:(-r[1],r[0])):
        if n >= 5:
            w.writerow([term,len(term.split()),n,len(rows),round(100*n/len(rows),2)])

