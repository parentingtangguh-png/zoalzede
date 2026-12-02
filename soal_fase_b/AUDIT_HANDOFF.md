# Handoff Audit Claude — Matematika Fase B

**Status:** `REGENERATED_PENDING_CLAUDE_REAUDIT`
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
- Audit hitung independen seluruh 200 soal setelah koreksi: nol ketidakcocokan kunci/pilihan dan nol pilihan duplikat; tidak ada lagi varian posisi satuan pada B.2.
- `git diff --check`: bersih.

Audit mencakup seluruh butir terhadap identitas, cakupan KM/indikator, ketepatan pertanyaan/kunci/penjelasan, pilihan, duplikasi substantif, dan kecocokan `visual_data`/`deskripsi_gambar`/`prompt_gambar`. Belum ada SVG. Claude tidak perlu mencari draft di checkout lain; gunakan berkas pada branch dan SHA audit ini.

## Audit soal dan tindak lanjut Work

Claude sebelumnya memeriksa seluruh 200 soal pada SHA `07b4a3676cb1c371e8560aa98e102c78f75a27c0` dan menyatakan **LULUS**. Tidak ada temuan kritis atau sedang; ada 10 catatan ringan tentang teks `penjelasan_konsep`/`penerapan_nyata` yang seragam per indikator. Audit itu mendahului temuan Work berikutnya.

Work menemukan delapan varian posisi satuan yang meminta digit jawaban disorot; pada satuan, nilai digit sama dengan digit itu. Work berhenti sebelum SVG dibuat (0/200). Untuk menyingkirkan sorotan yang membocorkan jawaban, konfigurasi delapan varian diganti dari posisi satuan menjadi puluhan. Kelima JSON dibuat ulang; identitas dan jumlah soal tetap. Sumber soal, prompt, dan hash turunannya berubah; karena itu seluruh 200 soal menunggu audit Claude ulang. SHA untuk audit ulang adalah HEAD branch `codex/phase-b-question-audit` setelah checkpoint koreksi di-push.

Jangan minta Work melanjutkan sampai Claude mengaudit ulang dan meluluskan sumber baru. Status ini bukan persetujuan SVG, merge ke `main`, atau publikasi.
