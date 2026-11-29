# ============================================================================
#  EVALUASI MODEL SENTIMEN BSPS DENGAN GEMINI SEBAGAI ANOTATOR (SILVER STANDARD)
# ============================================================================
#  Mengukur akurasi / F1 / Cohen's kappa model cascade terhadap label yang
#  dihasilkan Gemini, TANPA anotasi manual. Anda hanya menempelkan API key,
#  menjalankan, lalu menunggu (~3-5 menit untuk 510 komentar).
#
#  CATATAN KEJUJURAN (wajib ditulis di artikel): rujukan ini adalah anotasi
#  model bahasa (Gemini), BUKAN anotasi manusia. Laporkan sebagai
#  "silver standard berbasis LLM", bukan "gold standard".
#
#  Cara pakai:
#   1) pip install google-genai scikit-learn pandas matplotlib openpyxl
#   2) Isi API_KEY (lihat tutorial mendapatkan key di pesan).
#   3) Jalankan:  python evaluasi_gemini.py
# ============================================================================

def ensure_packages(packages):
    import importlib
    import subprocess
    import sys

    missing = []
    for pkg_name, module_name in packages:
        try:
            importlib.import_module(module_name)
        except Exception:
            missing.append(pkg_name)

    if not missing:
        return

    print("Beberapa paket belum terpasang: ", ", ".join(missing))
    print("Sedang menginstal paket yang diperlukan...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", *missing])
    print("Instalasi selesai. Melanjutkan eksekusi...")


ensure_packages([
    ("google-genai", "google.genai"),
    ("scikit-learn", "sklearn"),
    ("pandas", "pandas"),
    ("matplotlib", "matplotlib"),
    ("openpyxl", "openpyxl"),
])

import os, re, json, time
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from google import genai
from google.genai import types
from sklearn.metrics import (accuracy_score, f1_score, cohen_kappa_score,
                             confusion_matrix, classification_report)

# ----------------------------------------------------------------------------
# 1. KONFIGURASI
# ----------------------------------------------------------------------------
API_KEY    = ""   # kosongkan; isi lewat environment variable: export GEMINI_API_KEY="..."
MODEL      = "gemini-2.5-flash-lite"  # alternatif: "gemini-2.5-flash-lite" (limit gratis paling besar)
EXCEL_PATH = "hasil_sentimen_bsps.xlsx"             # hasil pipeline (punya kolom teks & label_final)
N_SAMPEL   = 510      # jumlah komentar dievaluasi; boleh dikecilkan (mis. 200) bila ingin cepat
BATCH      = 15       # komentar per panggilan API (hemat kuota & cepat)
JEDA_DETIK = 4        # jeda antar-batch agar di bawah batas rate gratis
OUTDIR     = "output"
ORD        = ["positif", "netral", "negatif"]

os.makedirs(OUTDIR, exist_ok=True)
if API_KEY and API_KEY.startswith("AIza"):
    os.environ["GEMINI_API_KEY"] = API_KEY
client = genai.Client()           # otomatis membaca GEMINI_API_KEY

# ----------------------------------------------------------------------------
# 2. AMBIL SAMPEL BERSTRATA DARI HASIL MODEL
#    (pakai teks ASLI, bukan teks_clean, agar Gemini menilai bahasa alami)
# ----------------------------------------------------------------------------
CKPT = os.path.join(OUTDIR, "eval_gemini_checkpoint.csv")

if os.path.exists(CKPT):
    sampel = pd.read_csv(CKPT)
    print(f"Melanjutkan dari checkpoint: {sampel['label_gemini'].notna().sum()}/{len(sampel)} sudah berlabel.")
else:
    sheets = ["Data Positif", "Data Netral", "Data Negatif"]
    df = pd.concat([pd.read_excel(EXCEL_PATH, s) for s in sheets], ignore_index=True)
    df = df[df["teks"].notna()].copy()
    per_kelas = N_SAMPEL // 3
    parts = []
    for c in ORD:
        sub = df[df["label_final"] == c]
        parts.append(sub.sample(min(per_kelas, len(sub)), random_state=42))
    sampel = (pd.concat(parts).sample(frac=1, random_state=42).reset_index(drop=True))
    sampel = sampel[["teks", "label_final"]].rename(columns={"label_final": "label_model"})
    sampel["label_gemini"] = pd.Series([None] * len(sampel), dtype="object")
    print(f"Sampel evaluasi: {len(sampel)} komentar | "
          f"distribusi model: {sampel['label_model'].value_counts().to_dict()}")

# ----------------------------------------------------------------------------
# 3. PROMPT ANOTASI (mengikuti panduan/codebook BSPS)
# ----------------------------------------------------------------------------
PROMPT = """Anda anotator ahli analisis sentimen komentar publik berbahasa Indonesia
tentang program pemerintah "Bantuan Stimulan Perumahan Swadaya (BSPS)", yaitu program
bedah rumah / bantuan perbaikan rumah tidak layak huni untuk masyarakat berpenghasilan rendah.

Untuk SETIAP komentar, tentukan sentimennya TERHADAP PROGRAM BSPS, persis satu dari:
- "positif": memuji, bersyukur, mendukung, atau menilai program bermanfaat/berhasil.
- "negatif": mengeluh, mengkritik, kecewa; menyoroti biaya, kredit/KPR, kualitas bangunan,
  birokrasi, atau salah sasaran; atau menolak program.
- "netral": tidak menunjukkan sikap terhadap program. Contoh: bertanya lokasi/cara daftar,
  menyapa, ucapan salam/agama, menyebut nama orang, atau komentar di luar topik.

ATURAN:
- Nilai sikap terhadap PROGRAM, bukan emosi umum. Pujian ke kreator video atau salam = netral.
- Sarkasme/sindiran yang isinya mengkritik = negatif.
- Bila ragu dan tidak ada sikap jelas ke program, pilih "netral".

Balas HANYA JSON array: [{"id": <angka>, "label": "<positif|netral|negatif>"}, ...]
untuk semua komentar, tanpa teks lain."""

def buat_isi(batch):
    items = [{"id": int(i), "komentar": str(t)[:600]} for i, t in batch]
    return PROMPT + "\n\nKomentar:\n" + json.dumps(items, ensure_ascii=False)

def parse_labels(txt):
    """Ambil {id: label} dari respons JSON (toleran terhadap teks tambahan)."""
    m = re.search(r"\[.*\]", txt, re.S)
    if not m:
        return {}
    try:
        arr = json.loads(m.group(0))
    except Exception:
        return {}
    out = {}
    for o in arr:
        try:
            lab = str(o["label"]).strip().lower()
            if lab in ORD:
                out[int(o["id"])] = lab
        except Exception:
            pass
    return out

def label_batch(batch, max_retry=4):
    isi = buat_isi(batch)
    for attempt in range(max_retry):
        try:
            resp = client.models.generate_content(
                model=MODEL,
                contents=isi,
                config=types.GenerateContentConfig(
                    temperature=0.0,
                    response_mime_type="application/json",
                ),
            )
            return parse_labels(resp.text)
        except Exception as e:
            wait = (2 ** attempt) * 5
            print(f"   retry {attempt+1}/{max_retry}: {str(e)[:90]} -> tunggu {wait}s")
            time.sleep(wait)
    return {}

# ----------------------------------------------------------------------------
# 4. LOOP PELABELAN + CHECKPOINT (aman bila terputus, tinggal jalankan lagi)
# ----------------------------------------------------------------------------
def jalankan_pelabelan():
    todo = sampel.index[sampel["label_gemini"].isna()].tolist()
    for s in range(0, len(todo), BATCH):
        chunk = todo[s:s + BATCH]
        batch = [(i, sampel.at[i, "teks"]) for i in chunk]
        labels = label_batch(batch)
        for i in chunk:
            sampel.at[i, "label_gemini"] = labels.get(i, None)
        done = sampel["label_gemini"].notna().sum()
        print(f"   {done}/{len(sampel)} komentar berlabel")
        sampel.to_csv(CKPT, index=False)
        time.sleep(JEDA_DETIK)

print("\nMulai pelabelan dengan Gemini ...")
jalankan_pelabelan()
# satu pass tambahan untuk id yang sempat gagal/terlewat
if sampel["label_gemini"].isna().any():
    print("Pass kedua untuk komentar yang terlewat ...")
    jalankan_pelabelan()

gagal = int(sampel["label_gemini"].isna().sum())
if gagal:
    print(f"\n{gagal} komentar gagal dilabeli Gemini -> dikeluarkan dari metrik.")
ev = sampel.dropna(subset=["label_gemini"]).copy()

# ----------------------------------------------------------------------------
# 5. METRIK (model cascade vs Gemini sebagai acuan)
# ----------------------------------------------------------------------------
y_model  = ev["label_model"].values
y_gemini = ev["label_gemini"].values
acc   = accuracy_score(y_gemini, y_model)
f1mac = f1_score(y_gemini, y_model, labels=ORD, average="macro")
kappa = cohen_kappa_score(y_gemini, y_model, labels=ORD)

print("\n========== HASIL EVALUASI (model cascade vs Gemini silver standard) ==========")
print(f"Jumlah dievaluasi : {len(ev)}")
print(f"Akurasi           : {acc:.3f}  ({acc*100:.1f}%)")
print(f"F1-macro          : {f1mac:.3f}")
print(f"Cohen's kappa     : {kappa:.3f}")
print("\nLaporan per kelas (precision / recall / f1):")
print(classification_report(y_gemini, y_model, labels=ORD, digits=3, zero_division=0))

# ----------------------------------------------------------------------------
# 6. CONFUSION MATRIX + SIMPAN
# ----------------------------------------------------------------------------
cm = confusion_matrix(y_gemini, y_model, labels=ORD)
fig, ax = plt.subplots(figsize=(5.4, 4.8))
ax.imshow(cm, cmap="Blues")
ax.set_xticks(range(3)); ax.set_xticklabels([s.capitalize() for s in ORD])
ax.set_yticks(range(3)); ax.set_yticklabels([s.capitalize() for s in ORD])
ax.set_xlabel("Label Model (cascade)"); ax.set_ylabel("Label Gemini (silver standard)")
ax.set_title(f"Confusion Matrix  ·  Akurasi {acc*100:.1f}%  ·  kappa {kappa:.3f}")
for i in range(3):
    for j in range(3):
        ax.text(j, i, cm[i, j], ha="center", va="center", fontweight="bold",
                color="white" if cm[i, j] > cm.max() / 2 else "black")
plt.tight_layout()
plt.savefig(os.path.join(OUTDIR, "A8_eval_gemini.png"), dpi=150, bbox_inches="tight")

ev.to_csv(os.path.join(OUTDIR, "eval_gemini_hasil.csv"), index=False)
pd.DataFrame({"metrik": ["n", "akurasi", "f1_macro", "kappa"],
             "nilai": [len(ev), round(acc, 4), round(f1mac, 4), round(kappa, 4)]}
            ).to_csv(os.path.join(OUTDIR, "eval_gemini_metrik.csv"), index=False)

print("\nDisimpan ke folder 'output/':")
print("  - eval_gemini_hasil.csv   (sampel + label model + label Gemini)")
print("  - eval_gemini_metrik.csv  (ringkasan metrik)")
print("  - A8_eval_gemini.png      (confusion matrix)")
print("\nSelesai. Catatan: laporkan angka ini sebagai validasi terhadap "
      "silver standard berbasis LLM (Gemini), bukan gold standard manusia.")
