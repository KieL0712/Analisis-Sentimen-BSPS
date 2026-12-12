# Analisis sentimen dua lapis pada komentar YouTube tentang BSPS

## Apa yang sebenarnya dikritik?

Cicilan mahal dan atap bocor sama-sama bisa memicu keluhan. Apakah keluhan itu ditujukan kepada program bedah rumah? Dari 150 prediksi negatif, 130 komentar tidak menunjukkan sikap yang jelas terhadap BSPS.

[Studi interaktif](https://kiel0712.github.io/bsps.html?lang=id) · [Awan kata](https://kiel0712.github.io/bsps.html?lang=id#language) · [Matriks label](insights/comparison.csv) · [Frekuensi istilah](insights/terms.csv)

![Dari teks ke sikap terhadap BSPS](insights/figure.svg)

### Lapis 1 · Klasifikasi otomatis

Aturan bahasa, leksikon InSet dan model transformer menghasilkan 9.480 label dari 14.368 komentar. Sampel berstrata berisi 240 prediksi positif, 120 netral dan 150 negatif. Prosedur ini mengambil sampel dari komentar yang sudah mendapat prediksi. Sebanyak 4.888 komentar tanpa label tidak masuk kerangka sampel.

### Lapis 2 · Sikap terhadap program

ChatGPT menilai sikap terhadap BSPS satu per satu dengan bantuan judul video bila perlu, tanpa melihat prediksi tiap komentar. Kesesuaian label mengukur konsistensi. Pengujian akurasi memerlukan acuan dari penilai manusia. Lapis ini menggunakan konteks bahasa tanpa leksikon atau library sentimen. Skrip Python hanya mengolah file dan menghitung ringkasan. [Panduan anotasi](docs/panduan_anotasi.md) mendokumentasikan cara mengumpulkan acuan manusia secara independen.

| Kelas | Lapis 1 pada sampel | Lapis 2 | Lapis 2 tanpa kasus ambigu |
|---|---:|---:|---:|
| Positif | 240 | 137 | 103 |
| Netral | 120 | 363 | 334 |
| Negatif | 150 | 10 | 3 |
| Jumlah | 510 | 510 | 440 |

Kedua lapisan memberi label yang sama pada 228 dari 510 komentar (44,7% tanpa pembobotan). Dari 70 kasus ambigu, 7 masuk kelompok negatif pada lapis kedua. Dengan hanya 3 label negatif yang tersisa jika kasus ambigu dikeluarkan, kesimpulan tentang besarnya kritik sangat peka terhadap aturan pelabelan.

<!-- detail -->
### Dari mana 363 label netral berasal?

Dari 363 komentar tanpa sikap yang jelas terhadap BSPS, hanya 108 yang netral di kedua lapisan. Sisanya hampir berimbang antara prediksi positif dan negatif pada lapis pertama.

![Asal setiap label](insights/detail.svg)

Untuk tiap kelas kontekstual, saya membagi jumlah dari setiap kelas asal dengan total kelas tujuan. Perbandingan memakai sampel 510 komentar yang sama. Persentase ini menggambarkan sampel dan belum mengukur akurasi.

[Data grafik](insights/detail.csv) · [Skrip Python](insights/detail.py) · [Buka visualisasi](https://kiel0712.github.io/bsps.html?lang=id#detail-study)

Jalankan `python insights/detail.py` dari akar repositori untuk menghasilkan kembali tabel ini dari data yang disertakan.

<!-- /detail -->

### Bahasa dalam komentar

![Frekuensi kata dan frasa](insights/vocabulary.svg)

Setiap istilah dihitung sekali per komentar. Satu komentar dapat memuat beberapa istilah. Skrip menggunakan daftar istilah terpilih, huruf kecil dan pasangan kata yang berurutan. Hanya istilah dengan sedikitnya lima komentar yang ditampilkan. Variasi ejaan tidak digabung. Frekuensi ucapan semoga atau sukses selalu tidak dengan sendirinya membuktikan dukungan terhadap BSPS.

Dari 363 komentar netral, 126 membahas topik lain, 76 berupa sapaan atau respons umum, 69 menanggapi tokoh atau konten, 50 bertanya, 21 meminta bantuan, 14 memberi keterangan faktual dan 7 tidak menunjukkan sikap yang bisa ditentukan. Memisahkan relevansi dari sentimen menjadi prioritas sebelum memodelkan opini atas program.

**Batas sasaran.** Dukungan pada pelaksanaan dan manfaat dinilai positif. Keluhan tentang seleksi penerima atau proses dinilai negatif. Permintaan bantuan tanpa evaluasi dinilai netral. Topik lain seperti PKH, cicilan rumah komersial atau renovasi acara TV juga netral terhadap BSPS. Judul video membantu menafsirkan rujukan yang samar. Tujuh respons tanpa sikap yang dapat dikenali dimasukkan ke netral dan ditandai dalam 70 kasus yang perlu diperiksa. Kategori netral karenanya mencakup komentar di luar topik. Sebelum mengestimasi opini, pisahkan relevansi dari sentimen dan periksa sampel baru.

### Reproduksi

Jalankan dari akar repositori dengan Python 3.10 atau lebih baru.

```bash
python insights/terms.py
python insights/report.py
```

[terms.py](insights/terms.py) menghasilkan frekuensi dari sampel asli. [report.py](insights/report.py) menghitung [jumlah dan interval Wilson per aspek](insights/results.csv) dari tabel model lapis pertama. Aspek dapat bertumpang tindih. Interval menggunakan asumsi komentar independen dan tidak mencakup kesalahan klasifikasi.

Untuk menjaga privasi, hasil baru yang dibagikan hanya agregat. Pemegang file label dapat menjalankan `python insights/compare.py Label_BSPS_510.csv` untuk menghitung matriks dan memeriksa kecocokan 510 ID dengan berkas sumber. Skrip tidak menciptakan label.

### Analisis lapis pertama pada seluruh data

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
