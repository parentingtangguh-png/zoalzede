# Generator Matematika Fase B

Direktori ini adalah clone terisolasi dari `soal_generator` untuk pengembangan Fase B. Konfigurasi, registry, keluaran soal, pratinjau visual, dan hasil build diarahkan ke jalur Fase B. Generator aktif Fase A tidak diubah.

## Cakupan saat ini

- Katalog template mencakup 19 TP Matematika Fase B pada `tp_fase_b.json`.
- Tersedia 19 kunci `soal_type` khusus Fase B dan kontrak stimulus `visual_data`.
- KM dan indikator Fase B belum tersedia di repo. Karena itu `config.json` sengaja memiliki `indicators` kosong dan generator menolak membuat soal sampai konfigurasi indikator yang diturunkan dari sumber resmi ditambahkan.
- Tidak ada soal, KM, atau indikator yang dibuat dalam clone ini.

Setiap `jenis_params` untuk generator Fase B kelak harus memuat `template_variants` yang eksplisit, termasuk `pertanyaan_template`, `visual_data`, `pilihan`, `jawaban`, dan `penjelasan`. Generator memvalidasi kelengkapan itu dan tidak mengisi domain soal sendiri.

## Perintah

Jalankan dari root repo: `python soal_generator_fase_b/generate_all.py`. Saat ini perintah tersebut berhenti dengan pesan bahwa indikator belum dikonfigurasi. `build_pages.py` juga tidak menimpa keluaran bila belum ada data di `soal_fase_b/`.
