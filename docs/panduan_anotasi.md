# Panduan Anotasi Gold-Standard — Sentimen Komentar BSPS

## Mengapa ini perlu

Model saat ini dievaluasi pada **31 contoh yang ditulis sendiri oleh analis** (sel C4 notebook).
Itu bukan estimasi kinerja yang sahih: contohnya tidak diambil acak dari korpus, sengaja dipilih
"kasus jelas", dan hanya menguji lapis aturan. Reviewer jurnal hampir pasti menolak angka 87% itu.

Protokol ini menggantinya dengan **uji manual yang benar**: 510 komentar diambil acak-terstratifikasi
dari korpus nyata, dilabeli dua anotator independen, lalu dipakai mengukur akurasi & F1 model
beserta selang kepercayaannya.

## Prosedur

1. **Dua anotator** mengisi kolom `label_gold` pada sheet `Anotator_1` dan `Anotator_2`
   di file `sampel_anotasi_bsps.xlsx`. Keduanya melabeli **komentar yang sama** (id identik),
   **secara terpisah dan tanpa berdiskusi**.
2. **Jangan** membuka sheet `kunci_model` (prediksi model) selama melabeli — itu akan membiaskan hasil.
   Sheet tersebut sengaja disembunyikan.
3. Pilih **satu** label dari dropdown: `positif`, `netral`, `negatif`. Kosongkan hanya jika benar-benar
   tidak bisa diputuskan (akan dilaporkan terpisah).
4. Setelah keduanya selesai, jalankan `skor_evaluasi.py`.

## Unit & konteks

- Unit analisis = **satu komentar**. Nilai sentimen **terhadap program BSPS / bedah rumah**,
  bukan suasana hati umum penulis.
- Gunakan `judul_video` hanya sebagai konteks bila komentar ambigu.

## Definisi label

### POSITIF — mendukung / mengapresiasi / mensyukuri program
- Pujian atau dukungan: "program bagus", "salut pupr peduli rakyat", "semoga terus berlanjut".
- Syukur atas manfaat yang diterima: "alhamdulillah rumah sudah dibedah, terima kasih".
- Menilai program tepat sasaran / bermanfaat: "sangat membantu warga tidak mampu".

### NEGATIF — mengkritik / curiga / mengeluhkan program
- Keluhan **biaya/keterjangkauan**: "cuma 20 juta mana cukup", "ujungnya harus nombok tukang".
- Keluhan **kredit/KPR**: "bantuan rasa utang", "kok malah nyicil ke bank".
- Keluhan **kualitas**: "temboknya retak baru dibangun", "material asal-asalan".
- **Birokrasi/akses**: "diurus bertahun-tahun gak cair", "dipersulit".
- **Sasaran/keadilan**: "yang dapat malah keluarga perangkat", "salah sasaran".
- **Korupsi/ketidakpercayaan** (termasuk sarkasme): "paling juga dikorupsi 🗿", "ga percaya janji pemerintah".

### NETRAL — tidak menilai program
- **Sapaan / kehadiran**: "assalamualaikum", "hadir nyimak", "salam dari Kalimantan".
- **Pertanyaan informasi**: "syaratnya apa?", "di daerah saya kapan?", "lokasinya di mana?".
- **Permohonan bantuan tanpa penilaian** → **NETRAL**, bukan negatif:
  "rumah saya bocor, tolong dibantu pak 🥺", "saya warga tidak mampu, mohon dibantu".
  (Menyebut kondisi rumah rusak ≠ mengkritik program.)
- **Komentar ke kreator/video**: "next bahas daerah X", "kontennya bermanfaat", "subscribe balik".
- Pernyataan faktual/netral lain tentang rumah atau program.

## Aturan tie-break untuk anotator

1. Jika komentar memuji **dan** mengeluh sekaligus → pilih sentimen yang **dominan**; bila seimbang → `negatif`.
2. Sarkasme/sindiran yang maksudnya mengkritik → `negatif` (lihat makna, bukan kata harfiah).
3. Pujian/doa umum yang tidak menyinggung program ("masya allah", "sehat selalu pak") → `netral`.
4. Emoji memohon/haru (🥺😭🙏) pada permohonan bantuan → tetap `netral`.

## Ukuran sampel

n = 510, terstratifikasi atas prediksi model (positif 240 / netral 120 / negatif 150).
Netral sengaja di-*oversample* agar F1 per-kelas stabil; `skor_evaluasi.py` menimbang ulang
dengan kolom `bobot` agar akurasi keseluruhan mencerminkan proporsi populasi.
Pada akurasi ≈0,85, n=510 memberi margin error ≈ ±3 poin% (95%).
