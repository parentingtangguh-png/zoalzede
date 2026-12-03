# Generator Matematika Fase B

Direktori ini adalah clone terisolasi dari `soal_generator` untuk pengembangan Fase B. Konfigurasi, registry, keluaran soal, pratinjau visual, dan hasil build diarahkan ke jalur Fase B. Generator aktif Fase A tidak diubah.

## Cakupan saat ini

- Katalog template mencakup 19 TP Matematika Fase B pada `tp_fase_b.json`.
- `config.json` saat ini mengonfigurasi 24 indikator (lima baseline dan 19 indikator produksi awal) dengan 19 keluarga `soal_type`; seluruh 19 keluarga tercantum di `phase_b_templates.py` dan memiliki pembangun soal.
- Keluaran saat ini berisi 24 berkas indikator/960 soal. Identitas indikator dan jumlah tersebut menggambarkan struktur sebelum tinjau granularitas KM/indikator Fase B/C dan akan berubah setelah pemetaan baru disahkan.
- Generator Fase A tetap menjadi sumber clone dan tidak diubah. Jangan menyamakan keberadaan keluarga template dengan bukti bahwa seluruh kompetensi terpisah sudah didukung; pemetaan baru perlu menguji tiap unit terhadap parameter, pembangun, validator, dan keluaran.

Setiap `jenis_params` memuat sepuluh `template_variants` yang eksplisit. Pembangun khusus mengubah varian itu menjadi soal, pilihan, kunci, penjelasan, dan data visual. Identitas TP, KM, CP, serta kelas dipasang dari konfigurasi indikator dan diverifikasi ulang oleh validator.

## Perintah

Jalankan dari root repo: `python soal_generator_fase_b/generate_all.py`. Generator hanya menulis ke `soal_fase_b/`. Setelah soal lolos audit dan SVG tersedia, `build_pages.py` dapat membangun halaman Fase B.
