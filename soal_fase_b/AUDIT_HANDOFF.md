# Handoff Audit Claude — Matematika Fase B

**Status:** `DRAFT_PENDING_CLAUDE_QUESTION_AUDIT`  
**Branch audit:** `codex/phase-b-question-audit`  
**Base branch commit:** `18271b82e48ccec21b3de6ec943bc96f6128fdac`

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
- Audit hitung independen seluruh 200 soal: nol ketidakcocokan kunci atau pilihan duplikat.
- `git diff --check`: bersih.

Claude diminta mengaudit seluruh butir terhadap identitas, cakupan KM/indikator, ketepatan pertanyaan/kunci/penjelasan, pilihan, duplikasi substantif, dan kecocokan `visual_data`/`deskripsi_gambar`/`prompt_gambar`. Belum ada SVG. Claude tidak perlu mencari draft di checkout lain; gunakan berkas pada branch dan SHA audit ini.

Checkpoint ini hanya menyediakan bahan audit. Status belum disetujui, tidak boleh digabung ke `main` atau dianggap publikasi. Jika ada temuan, Codex memperbaiki draft dan meminta audit ulang pada SHA baru.
