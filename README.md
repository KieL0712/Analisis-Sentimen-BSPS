# Analisis Sentimen Komentar YouTube Program BSPS

Dari 14.368 komentar YouTube tentang Bantuan Stimulan Perumahan Swadaya (BSPS), 9.480 mendapat label sentimen. Sebanyak 31,4% dari komentar berlabel mengkritik program. Ketika bobot tiap komentar dihitung sebagai satu ditambah jumlah sukanya, porsi kritik naik menjadi 46,6%. Notebook juga merinci keluhan tentang biaya, tukang, dan kualitas bangunan.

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
