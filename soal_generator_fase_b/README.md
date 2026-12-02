# Generator Matematika Fase B

Direktori ini adalah clone terisolasi dari `soal_generator` untuk pengembangan Fase B. Konfigurasi, registry, keluaran soal, pratinjau visual, dan hasil build diarahkan ke jalur Fase B. Generator aktif Fase A tidak diubah.

## Cakupan saat ini

- Katalog template mencakup 19 TP Matematika Fase B pada `tp_fase_b.json`.
- Tersedia 19 kunci `soal_type` khusus Fase B; lima template pertama memiliki pembangun soal khusus dan sisanya tetap belum aktif.
- Draft lima KM/indikator kelas III sudah ditautkan pada dokumen hierarki. Mereka mencakup TP `B.1`, `B.2`, `B.3`, `A.1`, dan sebagian numeric dari `A.2`.
- `config.json` mengonfigurasi 200 soal draft (40 per indikator) untuk lima indikator tersebut. Hasil harus lolos pemeriksaan identitas dan semantik serta audit Claude sebelum commit lokal; soal belum dipublikasikan.

Setiap `jenis_params` memuat sepuluh `template_variants` yang eksplisit. Pembangun khusus mengubah varian itu menjadi soal, pilihan, kunci, penjelasan, dan data visual. Identitas TP, KM, CP, serta kelas dipasang dari konfigurasi indikator dan diverifikasi ulang oleh validator.

## Perintah

Jalankan dari root repo: `python soal_generator_fase_b/generate_all.py`. Generator hanya menulis ke `soal_fase_b/`. Setelah soal lolos audit dan SVG tersedia, `build_pages.py` dapat membangun halaman Fase B.
