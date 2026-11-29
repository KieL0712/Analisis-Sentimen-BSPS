# Analisis Sentimen Komentar YouTube Program BSPS

Pipeline analisis sentimen komentar YouTube tentang program BSPS (Bantuan Stimulan Perumahan Swadaya), disiapkan untuk publikasi ilmiah.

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

Rujukan evaluasi dari Gemini adalah anotasi model bahasa, bukan anotasi manusia. Laporkan sebagai "silver standard berbasis LLM". Hasil dengan anotasi manual dua anotator mengikuti `docs/panduan_anotasi.md`.

## Data dan lisensi

- Kolom `penulis` berisi nama pengguna YouTube. Jaga repo tetap Private, atau anonimkan kolom itu sebelum dipublikasikan.
- Leksikon pihak ketiga: InSet (github.com/fajri91/InSet) dan kamus alay (github.com/nasalsabila/kamus-alay). Cek lisensi masing-masing sebelum repo dibuat publik.

## Tidak ikut di repo

`.venv/`, `.DS_Store`, file sementara Office, dan `_arsip/` (berkas duplikat).
