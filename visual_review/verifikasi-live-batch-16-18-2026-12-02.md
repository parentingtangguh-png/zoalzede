# Verifikasi publikasi dan situs live Batch 16–18

Tanggal pemeriksaan: 2 Desember 2026 (Asia/Jakarta)  
Pemeriksa: Codex  
Jenis catatan: verifikasi pascapublikasi; bukan audit ulang isi seluruh batch

## Bukti GitHub Actions

Workflow Build and publish question bank (.github/workflows/pages.yml) berhasil pada main untuk publikasi berikut:

| Batch | PR publikasi | Run Pages | Commit pada main | Hasil |
|---|---:|---:|---|---|
| 16 | #26 | [#46](https://github.com/parentingtangguh-png/zoalzede/actions/runs/46883563836) | 5cea8c0bdb867110a8b9ef97d07e566bf5f1e658 | Berhasil |
| 17 | #27 | [#47](https://github.com/parentingtangguh-png/zoalzede/actions/runs/46883936110) | ea3255353a474b3e8e1b158dd7308959fe910dd0 | Berhasil |
| 18 | #28 | [#48](https://github.com/parentingtangguh-png/zoalzede/actions/runs/46884330206) | 9341a05d41e7c00d8a424651e20325a969dd18b8 | Berhasil |

Di setiap run, job build dan deploy selesai berhasil. Run Batch 18 mencatat dua anotasi peringatan bahwa actions/configure-pages@v5, actions/upload-artifact, dan actions/deploy-pages@v4 berjalan dengan Node.js 24 karena Node.js 20 didepresiasi. Peringatan ini tidak menggagalkan build atau deploy.

Sesudah ketiga publikasi tersebut, publikasi yang lebih baru juga berhasil: [run #49](https://github.com/parentingtangguh-png/zoalzede/actions/runs/46918103932), commit a5a58618e420b2ea922dfc448aff58a690600ce2 di main (Batch 15).

## Pemeriksaan situs live

URL yang diperiksa: [Bank Soal Matematika](https://parentingtangguh-png.github.io/zoalzede/)

- Halaman berhasil dirender di browser.
- Antarmuka menampilkan **87 indikator** dan **3.480 soal**.
- Saya memilih indikator Batch 18 IDR-MTK-A-K2-D.3-KM01-I01.
- Antarmuka menampilkan soal pertama dari 40 soal. Stimulus berupa gambar tabel tampil, bersama pertanyaan: “Sajikan data pada tabel dalam bentuk turus. Kelompokkan setiap lima turus dengan satu garis menyilang.”

Pemeriksaan ini membuktikan bahwa halaman live dapat diakses dan satu contoh Batch 18 tampil. Ini bukan tinjauan visual menyeluruh atas semua SVG pada Batch 16–18.

## Status

Publikasi Batch 16–18: **terverifikasi berhasil dan tersedia di situs live**. Catatan ini adalah dokumentasi pemeriksaan; tidak mengubah JSON soal, status SVG, atau deployment. Commit catatan dibuat di branch dokumentasi dan belum digabungkan atau diterbitkan.
