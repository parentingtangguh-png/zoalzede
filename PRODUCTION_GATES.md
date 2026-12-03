# Sumber Kebenaran Gerbang Produksi Soal

Dokumen ini adalah aturan kanonis untuk memutuskan apakah pekerjaan boleh maju ke tahap berikutnya. `AGENTS.md` memberi alur kerja dan menunjuk ke dokumen ini; manifest mencatat bukti snapshot dan hasil tahap; checker menolak gerbang yang tidak didukung bukti. Laporan manusia atau label status saja tidak menggantikan pemeriksaan tersebut.

## Prinsip keputusan

1. **Gerbang gagal tertutup.** Informasi yang hilang, bukti tidak cocok, cakupan terbatas, temuan terbuka, atau status yang tidak eksplisit berarti `BELUM LULUS`. Jangan menganggap diam sebagai persetujuan.
2. **Bukti harus menunjuk snapshot yang sama.** Audit soal berlaku hanya untuk fingerprint dan himpunan ID yang benar-benar diperiksa. Setiap perubahan file cakupan, ID, prompt, atau soal membuat bukti audit lama kedaluwarsa.
3. **Keputusan dan kelengkapan cakupan adalah dua syarat.** `LULUS_DENGAN_CATATAN` tidak cukup bila catatan menyebut area yang tidak diperiksa penuh. Cakupan parsial tidak boleh diringkas menjadi lulus untuk seluruh batch.
4. **Catatan non-blocker harus ditutup secara eksplisit.** Catatan boleh tersisa hanya bila auditor menyatakan audit lengkap, tidak ada area yang belum diperiksa, tidak ada blocker terbuka, dan setiap temuan memiliki disposisi. Jika tidak, tahap tetap tertahan.
5. **Identitas tidak ditebak.** Ref/SHA hierarki kanonis, baseline produksi, dan snapshot sumber audit adalah peran berbeda. Simpan terpisah dan jangan saling mengganti. ID turunan hanya sah bila tercocokkan dari hierarki/manifest dan file keluaran.

## Gerbang dan bukti minimum

| Tahap berikutnya | Bukti yang wajib ada sebelum maju |
|---|---|
| Audit soal Claude | Snapshot sidecar cocok byte-per-byte; manifest, file, indikator, dan seluruh ID cocok; handoff menyebut ref/SHA atau fingerprint serta algoritme yang dapat diulang. |
| Commit sumber setelah audit soal | `python fase_bc_gate_check.py --stage commit-review` keluar 0. Bukti Claude harus `LULUS`/`PASS`, lengkap untuk semua soal revisi, fingerprint dan hitungan file/byte tepat sama dengan sidecar saat ini, jumlah soal dan hash himpunan ID tepat, tanpa keterbatasan cakupan atau blocker terbuka. |
| Produksi SVG oleh ChatGPT Work | Sumber soal yang lulus sudah menjadi commit dan branch review menunjuk SHA yang sama; manifest lima indikator dan semua ID batch tepat; Work hanya mengubah tiga field SVG yang diizinkan. |
| Audit SVG dan pemeriksaan preview | Audit Claude mencakup semua SVG batch pada SHA sumber yang dibekukan; hash, markup, cakupan, semantik dan preview terender diverifikasi. Codex membuka preview dan memeriksa tiap indikator serta kasus berisiko. |
| Publikasi | Validator dan build lulus sesudah status visual disetujui; diff sesuai batch; sumber masuk ke `main`; workflow Pages dan tampilan live diverifikasi. |

Checker lokal membuktikan struktur/fingerprint dan kelayakan gerbang soal berdasarkan manifest. Checker **tidak** membuktikan bahwa Claude benar-benar membaca konten, tidak membaca status branch GitHub, tidak menjalankan validator/build, dan tidak memverifikasi browser/Pages. Bukti eksternal tersebut tetap wajib diverifikasi terpisah dan dilaporkan sebagai fakta yang diamati.

## Bukti audit soal pada manifest

Setelah Claude mengaudit seluruh soal revisi, Codex mencatat objek `latest_claude_question_audit` pada `fase_bc_production_manifest.json` dengan setidaknya:

```json
{
  "decision": "LULUS",
  "audit_complete": true,
  "audit_fingerprint": "<fingerprint sidecar saat ini>",
  "audit_file_count": 0,
  "audit_total_bytes": 0,
  "audited_question_count": 0,
  "scope_question_ids_sha256": "<hash himpunan ID soal revisi>",
  "coverage_limitations": [],
  "open_blockers": [],
  "finding_dispositions_complete": true
}
```

Nilai jumlah dan hash tidak boleh disalin dari contoh atau sesi sebelumnya; hitung ulang dengan checker. Hash ID adalah SHA-256 atas JSON UTF-8 kanonis dari daftar ID unik yang diurutkan menurut byte UTF-8, `ensure_ascii=False`, `sort_keys=True`, separator koma/titik dua tanpa spasi, tanpa newline akhir. `decision` harus tepat `LULUS` atau `PASS`; keputusan dengan catatan tidak memenuhi gerbang ini. Jika catatan hanya berupa observasi non-blocker, auditor harus menjelaskan disposisinya dan menyatakan cakupan lengkap; Codex harus mencatat hasil akhir kanonis setelah semua disposisi ditutup.

Pada tahap ini `status` tingkat atas manifest harus tepat `QUESTION_AUDIT_PASS`. Status `PENDING`, `LULUS_DENGAN_CATATAN`, atau status lama lainnya tidak pernah diinterpretasikan sebagai lulus.

## Perintah operasional

- Pemeriksaan integritas snapshot dan cakupan: `python check_production_gates.py --stage inspect`
- Keputusan boleh commit sumber setelah audit soal: `python check_production_gates.py --stage commit-review`
- Exit `0` berarti hanya gerbang yang diminta lulus. Exit `1` berarti gerbang tertahan oleh status/bukti yang belum lengkap. Exit `2` berarti sumber, fingerprint, identitas, atau struktur tidak cocok.

Pada handoff lintas sesi, commit dan push checkpoint yang sudah diizinkan ke `main` tetap wajib sesuai `AGENTS.md`; checker ini tidak membuat commit/push dan tidak mengubah gerbang publikasi.

