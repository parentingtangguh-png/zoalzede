# Kontrak Generator → JSON → Browser

Dokumen ini menetapkan sumber kebenaran, tanggung jawab, dan status setiap
tahap bank soal. Gunakan kontrak yang sama saat menambah mata pelajaran atau
fase agar generator, berkas soal, dan halaman tidak menafsirkan data dengan
aturan yang berbeda.

## Definisi dan fungsi

| Bagian | Fungsi | Status yang dapat dibuktikan |
| --- | --- | --- |
| Konfigurasi generator (`config.json`) | Menetapkan indikator, metadata kurikulum, jenis soal, metode dasar, alokasi kategori, serta kombinasi parameter yang boleh dibentuk. | **Dikonfigurasi** setelah lulus `periksa_config`; ini belum berarti soal sudah dibuat. |
| Generator (`generator.py`, `generate_all.py`) | Membentuk soal dari konfigurasi, template, dan kombinasi teralokasi. Soal dibentuk di memori lebih dulu. | **Dibentuk** setelah seluruh soal tersedia di memori; belum menjadi sumber yang dibaca situs. |
| Pemeriksa (`periksa.py`) | Memeriksa konfigurasi, struktur dan isi hasil, hubungan metode dengan jawaban/rubrik, serta aturan lintas berkas sebelum hasil ditulis. | **Lolos pemeriksaan** hanya jika tidak ada temuan yang menggagalkan proses. Pemeriksaan bukan persetujuan semantik manusia. |
| Berkas kanonis `soal/<ID-INDIKATOR>.json` | Menyimpan data soal yang sudah dibentuk dan lolos pemeriksaan. Berkas ini menjadi sumber yang dibaca builder. | **Tersimpan** ketika JSON valid dan identitas berkas sama dengan `indikator_id`. |
| Builder Pages (`build_pages.py`) | Menyalin JSON kanonis ke `dist/bank/`, membuat manifest, merender SVG dari spesifikasi visual, dan menyiapkan berkas situs. | **Dibangun** setelah proses builder selesai tanpa galat. `dist/` adalah keluaran, bukan sumber data. |
| Browser (`pages/app.js`) | Membaca manifest dan JSON hasil build, lalu menampilkan soal, panduan, stimulus, dan komponen penilaian. Browser tidak mengarang atau memperbaiki isi soal. | **Tampil lokal** setelah build dibuka melalui server HTTP; **live** setelah workflow Pages sukses dan hasil terbit dapat dibuka. |

Alur normalnya adalah:

```text
Konfigurasi → Generator → Pemeriksaan → soal/<ID>.json → Builder → dist/ → Pages → Browser
```

Satu tahap tidak otomatis membuktikan tahap berikutnya. Contohnya, status
“dibentuk” tidak membuktikan soal telah ditulis, dan commit ke `main` tidak
sendiri membuktikan Pages sudah menerbitkan build tersebut.

## Kontrak data penilaian

`kategori_kecakapan` dan `metode_penilaian` memiliki fungsi berbeda. Kategori
menjelaskan tingkat kecakapan/tuntutan tugas. Metode menentukan cara orang tua
atau sistem memberi nilai. Tampilan penilaian **wajib mengikuti
`metode_penilaian`**, bukan menebaknya dari kategori.

| `metode_penilaian` | Data wajib per soal | Perilaku browser |
| --- | --- | --- |
| `Otomatis` | `pilihan` dengan kunci `a`, `b`, `c`, serta `jawaban` yang menunjuk salah satu kunci itu. Tidak menggunakan `rubrik`. | Tampilkan pilihan radio A/B/C. Setelah jawaban dipilih, tampilkan skor 0 atau 1 beserta kunci. Bila pilihan atau kunci tidak lengkap, tampilkan masalah data; jangan menggantinya dengan rubrik. |
| `Orang tua` | `rubrik` berupa daftar kriteria yang tidak kosong. Tidak menggunakan `pilihan`. | Tampilkan satu ceklis per kriteria. Nilai adalah jumlah kriteria tercentang dari jumlah seluruh kriteria. |

Kebijakan kurikulum saat ini menetapkan Kategori III sebagai `Orang tua`;
kategori lain mengikuti metode dasar indikator. Kebijakan tersebut divalidasi
oleh generator/pemeriksa, tetapi tidak mengubah aturan render: browser tetap
membaca metode pada soal aktif. Jika metode tidak dikenal atau tidak ada,
browser menampilkan status data yang belum lengkap dan tidak memilih model
penilaian secara diam-diam.

## Pemetaan sumber ke tampilan

- `panduan` → isi Panduan Orang Tua, tanpa diringkas atau ditulis ulang oleh
  browser.
- `pertanyaan` → teks pertanyaan, sesuai isi JSON.
- `rubrik[]` → kriteria ceklis per butir untuk metode `Orang tua`.
- `pilihan` dan `jawaban` → pilihan serta dasar skor untuk metode `Otomatis`.
- `spesifikasi_visual` → masukan renderer SVG. SVG adalah hasil render data
  tersebut, bukan sumber pengganti isi soal.

Untuk audit, cocokkan ID soal aktif di browser dengan ID pada berkas indikator,
lalu bandingkan teks dan kriteria langsung. Skor di browser adalah hasil
interaksi pengguna dengan data sumber, bukan field baru yang ditulis kembali
ke JSON.

## Template penerapan untuk mapel atau fase baru

1. Tambahkan metadata dan indikator ke konfigurasi bersama ID yang mengikuti
   pola kurikulum. Tetapkan metode dasar, alokasi kategori, jenis soal, dan
   kombinasi parameter secara eksplisit.
2. Pastikan setiap jenis soal memakai handler/template yang tepat. Tambahkan
   aturan atau handler khusus di generator bila struktur kontennya berbeda;
   jangan menambal JSON hasil secara manual untuk menghindari generator.
3. Bentuk berkas melalui alur normal `generate_all.py`. Pemeriksaan config dan
   hasil harus bersih sebelum berkas ditulis. Gunakan `--force` hanya ketika
   memang bermaksud membentuk ulang berkas yang sudah ada.
4. Pastikan setiap berkas mengikuti amplop JSON kanonis:

   ```json
   {
     "indikator_id": "<ID indikator>",
     "metode_penilaian": "Otomatis | Orang tua | Bervariasi",
     "total_soal": 40,
     "soal": []
   }
   ```

   Setiap objek dalam `soal` membawa `id`, `jenis`, `no`, kategori, metode,
   pertanyaan, panduan, stimulus/spesifikasi visual, dan tepat satu bentuk
   penilaian yang diwajibkan metode.
5. Bangun Pages dengan `python soal_generator/build_pages.py`. Builder harus
   membaca `soal/` sebagai sumber, memvalidasi ID dan SVG, lalu menghasilkan
   manifest serta salinan bank di `dist/`.
6. Publikasikan melalui workflow Pages. Catat commit yang diterbitkan dan
   pastikan status workflow sukses.
7. Buka indikator di browser dan cocokkan sekurangnya satu contoh setiap
   kombinasi jenis soal dan metode penilaian yang digunakan. Periksa teks
   sumber, gambar, pilihan/rubrik, navigasi, dan skor.

## Batas sumber kebenaran

- Dokumen kurikulum menentukan makna indikator dan kebijakan kategori/metode.
- Konfigurasi dan kode generator menentukan bagaimana bank soal dibentuk.
- `soal/*.json` menentukan isi soal yang disediakan untuk situs.
- `pages/app.js` menentukan cara data dibaca dan ditampilkan; ia tidak
  mengubah sumber JSON.
- `dist/` dan situs live adalah keluaran build. Jika tampilan salah, telusuri
  kembali JSON sumber dan kode renderer untuk menemukan tahap yang berbeda.

Perubahan terhadap kontrak ini harus diikuti pembaruan pemeriksa, generator,
browser, dan dokumentasi yang terdampak dalam perubahan yang sama.

