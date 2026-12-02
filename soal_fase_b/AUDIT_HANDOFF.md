# Handoff Audit Claude — Matematika Fase B

**Status:** `DIA08_SOURCE_CORRECTED_PENDING_CLAUDE_REAUDIT`
**Branch audit:** `codex/phase-b-question-audit`
**Base branch commit:** `18271b82e48ccec21b3de6ec943bc96f6128fdac`
**Audit sebelumnya:** LULUS pada `87bdce2b44cdd4d16f300ed219cb5ef13d1544fc`; DIA-08 telah berubah lagi dan menunggu audit terarah.

## Cakupan

Lima indikator kelas III, masing-masing berisi 40 soal: 10 DIA, 10 PGT, 10 PYN, dan 10 CU (total 200).

- `IDR-MTK-B-K3-B.1-KM01-I01.json`
- `IDR-MTK-B-K3-B.2-KM01-I01.json`
- `IDR-MTK-B-K3-B.3-KM01-I01.json`
- `IDR-MTK-B-K3-A.1-KM01-I01.json`
- `IDR-MTK-B-K3-A.2-KM01-I01.json`

Identitas dan rumusan KM/indikator tercatat pada `../hierarki_CP_ATP_TP_KM_Indikator.md`; konfigurasi dan pemetaan template ada di `../soal_generator_fase_b/`. Cakupan `TP-MTK-B-K3-A.2` pada draft ini hanya pola bilangan numerik, belum pola gambar/objek.

## Pemeriksaan Codex sebelum handoff

- `python soal_generator_fase_b/generate_all.py --force`: exit 0; lima file dibentuk.
- `python soal_generator_fase_b/generate_all.py --periksa`: exit 0; config dan berkas tersimpan bersih.
- Audit hitung independen seluruh 200 soal: nol ketidakcocokan kunci/pilihan dan nol pilihan duplikat; seluruh 40 soal B.2 nilai tempat diperiksa, termasuk skala pengecoh ketika digit target nol.
- `git diff --check`: bersih.

Audit mencakup seluruh butir terhadap identitas, cakupan KM/indikator, ketepatan pertanyaan/kunci/penjelasan, pilihan, duplikasi substantif, dan kecocokan `visual_data`/`deskripsi_gambar`/`prompt_gambar`. Belum ada SVG. Claude tidak perlu mencari draft di checkout lain; gunakan berkas pada branch dan SHA audit ini.

## Audit soal dan tindak lanjut Work

Claude memeriksa seluruh 200 soal pada SHA `07b4a3676cb1c371e8560aa98e102c78f75a27c0` dan menemukan satu masalah pengecoh DIA-08 pada versi koreksi berikutnya; empat indikator lain dan 39 soal B.2 tetap lolos.

Work menemukan delapan varian posisi satuan yang meminta digit jawaban disorot; pada satuan, nilai digit sama dengan digit itu. Work berhenti sebelum SVG dibuat (0/200). Delapan varian diganti ke puluhan dan soal dibuat ulang. Claude kemudian menemukan pengecoh 1 yang tidak masuk akal untuk posisi puluhan bernilai 0; builder dan validator diperbaiki, lalu Claude menyatakan koreksi kunci/pengecoh lulus pada SHA `87bdce2b44cdd4d16f300ed219cb5ef13d1544fc`.

Work kemudian menahan produksi lagi karena prompt DIA-08 masih meminta digit puluhan 0 disorot; sorotan itu sama persis dengan jawaban 0. Pengecualian tidak diizinkan. Sumber DIA-08 diganti dari bilangan 6.108 ke 6.118 sehingga digit puluhan menjadi 1 dan nilai tempatnya 10. Prompt tetap meminta posisi puluhan disorot, tetapi sorotan kini tidak sama dengan jawaban. Validator clone kini menolak ketika teks soal/deskripsi/prompt meminta penanda dan digit target sama dengan kunci.

Regenerasi lima file dan validator lulus. Pilihan DIA-08 saat ini `10`, `20`, `0`, dengan kunci `10`; sumber, deskripsi, prompt, dan hash terkait diperbarui otomatis. Setelah checkpoint koreksi di-push, Claude hanya perlu mengaudit ulang DIA-08 dan memastikan prompt sorotan tidak membocorkan nilai jawaban. Work tidak boleh melanjutkan sampai audit terarah ini lulus. Status ini bukan persetujuan SVG, merge ke `main`, atau publikasi.
