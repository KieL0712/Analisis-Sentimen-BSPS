#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Buat sampel anotasi gold-standard (acak-terstratifikasi, blind) dari hasil sentimen.
   Jalankan: python buat_sampel_evaluasi.py
   Butuh: bsps_youtube_komentar.csv & hasil_sentimen_bsps.xlsx di folder yang sama."""
import numpy as np, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation

RAW_CSV='bsps_youtube_komentar.csv'; XLSX='hasil_sentimen_bsps.xlsx'; OUT='sampel_anotasi_bsps.xlsx'
TARGET={'positif':240,'netral':120,'negatif':150}   # netral di-floor utk F1 per-kelas stabil
ORD=['positif','netral','negatif']

df=pd.concat([pd.read_excel(XLSX,s) for s in ['Data Positif','Data Netral','Data Negatif']],ignore_index=True)
df['teks']=df['teks'].astype(str)
parts=[df[df['label_final']==s].sample(n=min(k,(df['label_final']==s).sum()),random_state=2025) for s,k in TARGET.items()]
samp=pd.concat(parts).sample(frac=1,random_state=7).reset_index(drop=True)
samp.insert(0,'id',[f'K{i+1:04d}' for i in range(len(samp))])
N=len(df); pop=df['label_final'].value_counts(); spn=samp['label_final'].value_counts()
samp['bobot']=samp['label_final'].map(lambda s:(pop[s]/N)/(spn[s]/len(samp)))  # bobot desain -> populasi

ARIAL=Font(name='Arial',size=10); HEAD=Font(name='Arial',size=10,bold=True,color='FFFFFF')
FILL=PatternFill('solid',fgColor='2F5496'); WRAP=Alignment(wrap_text=True,vertical='top')
THIN=Border(*[Side(style='thin',color='D9D9D9')]*4)
def annot(ws):
    ws.append(['id','teks_komentar','judul_video','label_gold'])
    for c in range(1,5): ws.cell(1,c).font=HEAD; ws.cell(1,c).fill=FILL
    for _,r in samp.iterrows(): ws.append([r['id'],r['teks'],str(r['judul_video'])[:80],None])
    ws.column_dimensions['A'].width=9; ws.column_dimensions['B'].width=70
    ws.column_dimensions['C'].width=40; ws.column_dimensions['D'].width=14; ws.freeze_panes='A2'
    for row in ws.iter_rows(min_row=2,max_row=len(samp)+1):
        for cell in row: cell.font=ARIAL; cell.alignment=WRAP; cell.border=THIN
    dv=DataValidation(type='list',formula1='"positif,netral,negatif"',allow_blank=True)
    dv.prompt='Label sentimen komentar ini'; ws.add_data_validation(dv); dv.add(f'D2:D{len(samp)+1}')

wb=Workbook(); inst=wb.active; inst.title='PETUNJUK'
for line in ['PROTOKOL ANOTASI GOLD-STANDARD — SENTIMEN BSPS','',
 'Dua anotator independen mengisi kolom label_gold di sheet Anotator_1 dan Anotator_2 (id sama, tanpa diskusi).',
 'Jangan lihat sheet kunci_model (prediksi) saat melabeli. Pilih: positif / netral / negatif.',
 'Setelah selesai jalankan skor_evaluasi.py. Definisi label lengkap: panduan_anotasi.md.']:
    inst.append([line])
inst['A1'].font=Font(name='Arial',size=13,bold=True,color='2F5496'); inst.column_dimensions['A'].width=110
annot(wb.create_sheet('Anotator_1')); annot(wb.create_sheet('Anotator_2'))
k=wb.create_sheet('kunci_model'); k.append(['id','prediksi_model','label_source','skor_lex','bobot'])
for c in range(1,6): k.cell(1,c).font=HEAD; k.cell(1,c).fill=FILL
for _,r in samp.iterrows(): k.append([r['id'],r['label_final'],r['label_source'],int(r['skor_lex']),round(float(r['bobot']),4)])
k.sheet_state='hidden'
wb.save(OUT); print(f'OK -> {OUT} | n={len(samp)} | per kelas: {spn.to_dict()}')
