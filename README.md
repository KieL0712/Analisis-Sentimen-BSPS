# Analisis Sentimen Komentar YouTube Program BSPS

## Apakah kritiknya ditujukan ke BSPS?

Dari 150 komentar berlabel negatif, 130 dinilai netral terhadap program saat ditinjau ulang. Keluhan soal KPR dan permohonan bantuan bisa bernada sedih tanpa mengkritik BSPS.

![Label awal dan hasil tinjauan](insights/figure.svg)

[Studi interaktif](https://kiel0712.github.io/bsps.html?lang=id) · [Tabel topik model awal](insights/results.csv) · [Kode Python](insights/report.py)

Sampel mencakup 240 prediksi positif, 120 netral dan 150 negatif. ChatGPT menilai sikap terhadap program dari teks dan konteks judul video. Prediksi lama dicocokkan lewat ID setelah peninjauan.

Ada 70 keputusan yang masih meragukan. Hasil berikut mengukur kesesuaian dua penilaian pada sampel.

Jalankan `python insights/report.py` dari akar repositori untuk menghitung ulang tabel topik dari model awal. 

### Peninjauan komentar BSPS

| Prediksi awal | Positif pada tinjauan | Netral pada tinjauan | Negatif pada tinjauan |
|---|---:|---:|---:|
| Positif | 115 | 125 | 0 |
| Netral | 7 | 108 | 5 |
| Negatif | 15 | 130 | 5 |

[Matriks CSV](insights/comparison.csv) · [Periksa hitungan](insights/compare.py)

Sebanyak 137 komentar dinilai positif, 363 netral dan 10 negatif terhadap bantuan bedah rumah. Prediksi awal sama dengan hasil tinjauan pada 228 dari 510 komentar (44,7% tanpa pembobotan). Sampel ini berasal dari 9.480 hasil klasifikasi dan dipilih menurut prediksi awal. Proporsinya tidak dapat diterapkan langsung pada 14.368 komentar.

**Asal label.** ChatGPT membaca teks satu per satu sebelum membandingkannya dengan prediksi awal. Peninjauan ini tidak menggunakan leksikon, paket analisis sentimen, atau skrip inferensi. Label pembanding ini belum divalidasi oleh penilai manusia. Pengukuran kesepakatan antarmanusia tetap mengikuti [protokol awal](docs/panduan_anotasi.md).

**Batas sasaran.** Dukungan pada pelaksanaan dan manfaat dinilai positif. Keluhan tentang seleksi penerima atau proses dinilai negatif. Permintaan bantuan tanpa evaluasi dinilai netral. Topik lain seperti PKH, cicilan rumah komersial atau renovasi acara TV juga netral terhadap BSPS. Judul video membantu menafsirkan rujukan yang samar. Tujuh respons tanpa sikap yang dapat dikenali dimasukkan ke netral dan ditandai dalam 70 kasus yang perlu diperiksa. Kategori netral karenanya mencakup komentar di luar topik. Sebelum mengestimasi opini, pisahkan relevansi dari sentimen dan periksa sampel baru.

**Reproduksi.** Hanya matriks agregat yang diterbitkan. Pemegang berkas label dapat menjalankan `python insights/compare.py Label_BSPS_510.csv` dari akar repositori. Skrip memeriksa identitas berkas sumber, memasangkan ID sampel dan menghitung tabel. Skrip tidak membuat label. Kaitkan ID dengan teks melalui lembar `Anotator_1` pada `Coding/sampel_anotasi_bsps.xlsx` versi awal. Berkas tinjauan tidak menyalin nama akun atau komentar.

### Analisis awal dengan label model

Dari 14.368 komentar YouTube tentang Bantuan Stimulan Perumahan Swadaya (BSPS), 9.480 mendapat label sentimen. Model mengklasifikasikan 31,4% dari komentar berlabel sebagai negatif. Ketika bobot tiap komentar dihitung sebagai satu ditambah jumlah sukanya, porsi label negatif naik menjadi 46,6%. Notebook juga merinci keluhan tentang biaya, tukang, dan kualitas bangunan.

## Struktur

| Lokasi | Isi |
|---|---|
| `Coding/sentimen_bsps_lengkap_4.ipynb` | Notebook utama: pembersihan teks, normalisasi kata tidak baku, skor leksikon, model cascade, evaluasi, dan analisis lanjutan |
| `Coding/bsps_youtube_komentar.csv` | Korpus komentar (video_id, judul_video, komentar_id, penulis, teks, tanggal, like_count) |
| `Coding/inset_pos.tsv`, `inset_neg.tsv` | Leksikon sentimen InSet |
| `Coding/kamus_alay.csv` | Kamus normalisasi bahasa tidak baku (colloquial Indonesian lexicon) |
| `Coding/buat_sampel_evaluasi.py` | Membuat sampel komentar untuk evaluasi |
| `Coding/evaluasi_gemini.py` | Evaluasi dengan Gemini sebagai anotator (silver standard) |
| `Coding/skor_evaluasi.py` | Menghitung skor evaluasi |
| `Coding/output/` | Grafik (`.png`) dan tabel (`.csv`) hasil analisis |
| `docs/panduan_anotasi.md` | Protokol anotasi gold-standard |
| `laporan/` | Draf artikel |

Skrip dan notebook memakai path relatif, jadi jalankan dari dalam folder `Coding/`.

## Menjalankan

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cd Coding
jupyter notebook sentimen_bsps_lengkap_4.ipynb
```

Untuk `evaluasi_gemini.py`, isi API key lewat environment variable. Jangan menaruh key di dalam kode:

```bash
export GEMINI_API_KEY="..."
python evaluasi_gemini.py
```

## Catatan metodologi

Evaluasi awal membandingkan prediksi dengan label dari Gemini (*silver standard*). Panduan untuk pemeriksaan terpisah oleh dua penilai manusia ada di [panduan anotasi](docs/panduan_anotasi.md).

## Data dan lisensi

- Kolom `penulis` pada CSV sumber memuat nama akun YouTube. Dalam 14.368 komentar terdapat 10.896 nama akun yang berbeda.
- Leksikon pihak ketiga: InSet (github.com/fajri91/InSet) dan kamus alay (github.com/nasalsabila/kamus-alay). Cek lisensi masing-masing sebelum repo dibuat publik.
