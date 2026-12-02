# Handoff Audit Claude — Matematika Fase B

**Status:** `DIA08_CORRECTED_PENDING_CLAUDE_REAUDIT`
**Branch audit:** `codex/phase-b-question-audit`
**Base branch commit:** `18271b82e48ccec21b3de6ec943bc96f6128fdac`
**Audit penuh sebelumnya:** LULUS pada `07b4a3676cb1c371e8560aa98e102c78f75a27c0`; hasil tersebut perlu diulang karena perubahan sumber.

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

Claude sebelumnya memeriksa seluruh 200 soal pada SHA `07b4a3676cb1c371e8560aa98e102c78f75a27c0` dan menyatakan **LULUS**. Tidak ada temuan kritis atau sedang; ada 10 catatan ringan tentang teks `penjelasan_konsep`/`penerapan_nyata` yang seragam per indikator. Audit itu mendahului temuan Work berikutnya.

Work menemukan delapan varian posisi satuan yang meminta digit jawaban disorot; pada satuan, nilai digit sama dengan digit itu. Work berhenti sebelum SVG dibuat (0/200). Delapan varian diganti ke puluhan dan soal dibuat ulang. Claude kemudian menemukan satu pengecoh tidak masuk akal pada DIA-08: digit puluhan 0 menghasilkan pilihan 0, 10, 1. Penyebab yang dibuktikan pada kode adalah fallback `_choices` yang menambah satu setelah pengecoh duplikat, bukan nilai lama yang tersisa. Builder kini membuat pengecoh 10 dan 20 untuk kasus digit nol di posisi puluhan, dan validator memeriksa skala pilihan tersebut.

Sesudah perbaikan, validator config/berkas lulus dan audit hitung independen memeriksa seluruh 200 kunci serta seluruh 40 pilihan nilai tempat B.2. Diff soal hanya mengubah DIA-08; JSON empat indikator lain dan 39 soal B.2 tidak berubah dari versi yang diperiksa pada SHA `572e764da7195cb8c8b9142e22ba2b2b7ec233d2`. Claude hanya perlu mengaudit ulang DIA-08 dan memastikan pilihan baru 0, 10, 20 cocok dengan posisi puluhan serta kunci 0. SHA audit baru adalah HEAD branch `codex/phase-b-question-audit` setelah checkpoint koreksi di-push.

Jangan minta Work melanjutkan sampai Claude mengaudit ulang DIA-08 dan meluluskan koreksi tersebut. Status ini bukan persetujuan SVG, merge ke `main`, atau publikasi.
