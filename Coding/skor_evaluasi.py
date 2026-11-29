#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Skor evaluasi model sentimen BSPS terhadap data gold-standard manual.
Jalankan SETELAH dua anotator mengisi 'label_gold' di sampel_anotasi_bsps.xlsx.

  python skor_evaluasi.py sampel_anotasi_bsps.xlsx

Menghasilkan:
  - Cohen's kappa antar-anotator (reliabilitas)
  - akurasi keseluruhan (tertimbang ke populasi) + CI bootstrap
  - F1-makro + CI bootstrap
  - precision/recall/F1 per kelas (model vs konsensus gold)
  - confusion matrix
"""
import sys, numpy as np, pandas as pd
from sklearn.metrics import (cohen_kappa_score, accuracy_score, f1_score,
                             classification_report, confusion_matrix)

LABELS = ['positif', 'netral', 'negatif']
PATH = sys.argv[1] if len(sys.argv) > 1 else 'sampel_anotasi_bsps.xlsx'

a1 = pd.read_excel(PATH, sheet_name='Anotator_1')[['id', 'label_gold']].rename(columns={'label_gold': 'g1'})
a2 = pd.read_excel(PATH, sheet_name='Anotator_2')[['id', 'label_gold']].rename(columns={'label_gold': 'g2'})
key = pd.read_excel(PATH, sheet_name='kunci_model')   # tersembunyi tapi tetap terbaca
d = key.merge(a1, on='id').merge(a2, on='id')

norm = lambda s: str(s).strip().lower()
for c in ['g1', 'g2', 'prediksi_model']:
    d[c] = d[c].map(norm)

# 1) Reliabilitas antar-anotator (hanya baris yang keduanya terisi & valid)
both = d[d['g1'].isin(LABELS) & d['g2'].isin(LABELS)].copy()
if len(both) == 0:
    print("Belum ada label terisi. Isi kolom 'label_gold' di kedua sheet anotator dulu.")
    sys.exit(0)
kappa = cohen_kappa_score(both['g1'], both['g2'], labels=LABELS)
agree = (both['g1'] == both['g2']).mean()
print(f"== RELIABILITAS ANTAR-ANOTATOR (n={len(both)}) ==")
print(f"  Cohen's kappa : {kappa:.3f}   (>0.61 substantial, >0.81 almost perfect)")
print(f"  kesepakatan   : {agree:.1%}")
n_dis = int((both['g1'] != both['g2']).sum())
print(f"  perlu adjudikasi (beda) : {n_dis}")

# 2) Gold final = baris yang DISEPAKATI kedua anotator
#    (Jika ada sheet 'adjudikasi' [id,label_gold] utk yg beda, akan digabung.)
gold = both[both['g1'] == both['g2']].copy()
gold['gold'] = gold['g1']
try:
    adj = pd.read_excel(PATH, sheet_name='adjudikasi')[['id', 'label_gold']]
    adj['label_gold'] = adj['label_gold'].map(norm)
    adj = adj[adj['label_gold'].isin(LABELS)].rename(columns={'label_gold': 'gold'})
    extra = both[both['g1'] != both['g2']].merge(adj[['id', 'gold']], on='id')
    gold = pd.concat([gold[['id', 'prediksi_model', 'bobot', 'gold']],
                      extra[['id', 'prediksi_model', 'bobot', 'gold']]], ignore_index=True)
    print(f"  + {len(extra)} baris dari adjudikasi digabung.")
except Exception:
    gold = gold[['id', 'prediksi_model', 'bobot', 'gold']]

y_true = gold['gold'].values
y_pred = gold['prediksi_model'].values
w = gold['bobot'].values

# 3) Metrik model vs gold
acc_unw = accuracy_score(y_true, y_pred)
acc_w = float(np.sum(w * (y_true == y_pred)) / np.sum(w))     # tertimbang ke populasi
f1m = f1_score(y_true, y_pred, labels=LABELS, average='macro')
print(f"\n== KINERJA MODEL vs GOLD (n={len(gold)}) ==")
print(f"  akurasi (tertimbang populasi) : {acc_w:.3f}")
print(f"  akurasi (mentah/sampel)       : {acc_unw:.3f}")
print(f"  F1-makro                      : {f1m:.3f}")

# 4) Bootstrap CI (resample baris)
rng = np.random.default_rng(42); B = 5000
accs, f1s = [], []
idx = np.arange(len(gold))
for _ in range(B):
    b = rng.choice(idx, size=len(idx), replace=True)
    yt, yp, ww = y_true[b], y_pred[b], w[b]
    accs.append(np.sum(ww * (yt == yp)) / np.sum(ww))
    f1s.append(f1_score(yt, yp, labels=LABELS, average='macro', zero_division=0))
ci = lambda a: (np.percentile(a, 2.5), np.percentile(a, 97.5))
la, ha = ci(accs); lf, hf = ci(f1s)
print(f"  CI95 akurasi : [{la:.3f}, {ha:.3f}]")
print(f"  CI95 F1-makro: [{lf:.3f}, {hf:.3f}]")

# 5) Per kelas + confusion matrix
print("\n== PER KELAS (model vs gold) ==")
print(classification_report(y_true, y_pred, labels=LABELS, digits=3, zero_division=0))
cm = confusion_matrix(y_true, y_pred, labels=LABELS)
print("Confusion matrix (baris=gold, kolom=prediksi):")
print(pd.DataFrame(cm, index=[f'gold_{l}' for l in LABELS],
                   columns=[f'pred_{l}' for l in LABELS]).to_string())

# 6) Simpan ringkasan
pd.DataFrame({
    'metrik': ['kappa_antar_anotator', 'akurasi_tertimbang', 'akurasi_mentah', 'f1_makro',
               'akurasi_ci_lo', 'akurasi_ci_hi', 'f1_ci_lo', 'f1_ci_hi', 'n_gold'],
    'nilai': [round(kappa, 3), round(acc_w, 3), round(acc_unw, 3), round(f1m, 3),
              round(la, 3), round(ha, 3), round(lf, 3), round(hf, 3), len(gold)]
}).to_csv('hasil_evaluasi_gold.csv', index=False)
print("\n-> hasil_evaluasi_gold.csv tersimpan.")
