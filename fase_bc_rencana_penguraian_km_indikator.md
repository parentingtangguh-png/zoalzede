# Inventaris Tinjau Ulang Granularitas KM/Indikator Fase B dan C

Basis sumber: hierarki CP/ATP/TP pada snapshot `f3c54af7cba56255ad78b36abf66f4882f1861d0`; peta turunan sebelum koreksi: `fase_bc_peta_cakupan.md`.

## Status dan cara membaca

Inventaris ini mencakup seluruh 57 TP unik (19 B, 38 C). Kolom “KM/indikator saat ini” mencatat turunan yang ada sebelum revisi; kolom “unit keterampilan yang perlu dipetakan” adalah pemecahan kerja awal berdasarkan tindakan berbeda di TP, mengikuti pola Fase A. Pemisahan titik koma menghasilkan 172 unit calon, **bukan** hitungan KM kanonis: beberapa unit dapat menjadi indikator berbeda di bawah satu KM bila kemampuan utamanya sama, sesuai definisi hierarki 3.5. Setiap pengelompokan perlu dicocokkan dengan CP/ATP/TP, bukti respons, soal, kemampuan generator clone, dan kemungkinan tumpang tindih. Tidak ada ID baru yang ditetapkan di dokumen ini.

Setelah inventaris ditinjau dan pemetaan kanonis disusun, semua ID, soal, SVG yang hash-nya berubah, dan **manifest wajib diperbarui**; manifest lama tidak boleh dipakai untuk merepresentasikan struktur baru.

## Hasil audit Claude dan tindak lanjut Codex

- Audit ulang Claude atas snapshot fingerprint `17e1e25d6498c27cb2be7d62ab868447b1f2acbf666de90876de1c1cc002f7f8` berkeputusan **LULUS**. Laporan menjumlahkan 57 TP menjadi 123 KM, 146 indikator (59 B, 87 C), dan target 5.840 soal. Claude menahan produksi sampai rumusan KM formal tersedia dan dukungan respons data/gambar pada tiga TP dikonfirmasi. Codex mencatat hasil audit terpisah dari status produksi; variasi dan soal baru belum dibuat.

- Claude menerbitkan audit baca-saja [di sini](https://claude.ai/artifact/9MPEcgNdEnuv7DwM6wU95L) atas fingerprint `6e99fbf3b5734ff751c065483c954436973aafeea3e4461498cdef1bcf92897c` (104 berkas; 15.550.987 byte), dengan keputusan **PERLU REVISI**. Laporan menyatakan 24 TP perlu penguraian KM/indikator tambahan, 18 TP dapat dipertahankan atau sudah cukup granular, dan sekitar 1.040 soal/SVG dapat terdampak jika identitas indikator berubah. Rekomendasi per TP tetap perlu dijadikan peta kanonis; laporan tidak mengubah file.
- Dua belas KM yang disebut laporan: `KM-MTK-B-K3-B.4-01`, `KM-MTK-B-K3-B.5-01`, `KM-MTK-B-K3-B.6-01`, `KM-MTK-B-K4-B.7-01`, `KM-MTK-B-K4-B.8-01`, `KM-MTK-B-K4-B.9-01`, `KM-MTK-B-K4-B.10-01`, `KM-MTK-B-K4-D.1-01`, `KM-MTK-B-K4-G.1-01`, `KM-MTK-B-K4-P.1-01`, `KM-MTK-B-K4-P.2-01`, dan `KM-MTK-B-K4-P.3-01`. Pemeriksaan Codex pada seluruh berkas tersebut menemukan 40 soal per indikator dan field `km_rumusan` pada semua 480 soal. Dari 11 KM K4, 9 ada dalam daftar ini; D.2 dan G.2 bukan dua rumusan tanpa predikat yang ditemukan.
- Koreksi verifikasi SHA Codex: `source_main_sha=9ac31ede8861aef8e6696ca8d3ec27372e6abf9f` adalah baseline historis yang disebut peta dan merupakan parent langsung commit produksi `f83266368394af2835df42976bc788a43f921632`; audit-source `19b61fc96e82340d2336dde00b58fb824985adaf` ditemukan pada GitHub di branch `codex/math-phase-bc-source-fix`; `f3c54af7cba56255ad78b36abf66f4882f1861d0` adalah `main` terkini. Ketiganya punya peran berbeda, jadi Codex tidak mengganti baseline SHA lama. `main` terkini menjadi basis revisi baru.
- Sesudah audit Claude, klarifikasi baseline ditambahkan ke `fase_bc_peta_cakupan.md`. Karena itu fingerprint `6e99fbf3...` tetap mengidentifikasi snapshot yang diaudit Claude, sedangkan snapshot lokal saat ini memiliki fingerprint baru di `fase_bc_snapshot_manifest.json`. Keputusan Claude tidak boleh dinyatakan sebagai audit atas fingerprint baru. Pemetaan final, pembaruan manifest produksi, regenerasi dan audit turunan masih belum dikerjakan.

### Disposisi temuan audit

| Temuan Claude | Hasil verifikasi/disposisi Codex |
|---|---|
| Konflik `source_main_sha=9ac31ede...` dengan `main=f3c54af...` | Bukan konflik peran SHA. `9ac31ede...` adalah baseline historis dan parent langsung `f832663...`; `19b61fc...` adalah commit sumber audit yang berbeda; `f3c54af...` adalah `main` saat ini. Pertahankan catatan historis pada manifest produksi lama. Manifest revisi harus mencatat baseline terkini sebagai field baru yang maknanya eksplisit, bukan menulis ulang sejarah. Verifikasi GitHub `main` pada 3 Desember 2026 mengembalikan `f3c54af7cba56255ad78b36abf66f4882f1861d0`. |
| 12 rumusan KM tanpa predikat | Terverifikasi pada 12 ID di atas dan 480 soal turunannya. Jangan hanya memperbaiki salinan `km_rumusan` di soal: tetapkan rumusan kanonis pada peta/hierarki, lalu regenerasi semua turunan yang rumusannya atau indikatornya berubah. |
| 24 TP direkomendasikan untuk pemisahan; 18 dapat dipertahankan | Rekomendasi audit bukan keputusan final. Terapkan persetujuan pengguna: setiap kompetensi yang berbeda secara terukur dipetakan terpisah mengikuti contoh Fase A. Operasi tambah/kurang/kali/bagi, membaca/menulis, membandingkan/mengurutkan, menyusun/mengurai, serta membaca/menyajikan tidak otomatis digabung. Variasi konteks atau representasi untuk kompetensi utama yang sama dapat menjadi indikator berbeda di bawah KM yang sama. Peta kanonis harus menuliskan keputusan untuk semua 57 TP, termasuk TP yang dipertahankan. |
| Cakupan soal tidak mewakili sebagian kemampuan TP | Cakupan harus dinilai pada tiap indikator dan semua kemampuan TP harus muncul pada KM/indikator turunannya. Secara khusus, periksa representasi perkalian/pembagian dan soal konteks kelipatan/faktor/uang; pecah operasi empat arah; pastikan representasi desimal, penyajian data, serta domain bangun/sudut tercakup. Angka contoh pada laporan adalah temuan audit, bukan daftar lengkap perubahan. |
| Kemampuan produksi (mis. menyajikan data atau menggambar) mungkin tidak cocok dengan format soal | Hierarki mengizinkan respons lisan, tulisan, menunjuk, dan menggambar; jadi jangan menurunkan kompetensi menjadi pengenalan pilihan hanya karena stimulus berupa gambar. Cocokkan metode penilaian dan tipe soal pada generator clone untuk tiap indikator. Jika respons produksi belum didukung, tandai kebutuhan handler/validator khusus sebelum membuat soal. |
| Sekitar 1.040 soal/SVG terdampak | Ini estimasi audit awal, bukan jumlah final. Hitung ulang setelah ID, rumusan, prompt, dan daftar soal ditetapkan. Status SVG hanya dapat dipertahankan untuk soal yang identitas, kemampuan, prompt, dan hash sumbernya tetap identik serta lolos pemeriksaan ulang. |

### Aturan pemetaan yang dipakai untuk revisi

1. Pertahankan setiap TP dan tautan CP → ATP → TP. Jangan memindahkan atau membuat identitas induk berdasarkan kemiripan nama.
2. Rumuskan satu KM sebagai keterampilan utama yang bisa diamati. Pisahkan operasi atau tindakan berbeda ketika strategi/bukti responsnya berbeda, mengikuti praktik Fase A (contoh: membaca vs menulis; menyusun vs mengurai; penjumlahan vs pengurangan).
3. Satu KM boleh memiliki beberapa indikator bila keterampilan intinya tetap sama tetapi indikator menguji konteks/representasi yang benar-benar berbeda. Rumusan indikator menyebut tindakan dan batas yang bisa diperiksa.
4. Untuk setiap TP, peta akhir wajib mencantumkan rumusan TP sumber, semua KM dan indikator kanonis beserta ID baru/lama, status pertahankan/ubah, cakupan soal yang diperlukan, tipe/metode yang tersedia pada clone, serta dampak ke JSON/SVG. Jangan mengunci ID atau memperbarui manifest produksi sebelum daftar seluruh 57 TP selesai dan konsisten.
5. Manifest produksi wajib diperbarui setelah pemetaan kanonis, generator, dan keluaran soal sudah ditetapkan. Manifest harus membedakan baseline historis, basis `main` revisi, commit/fingerprint audit, hitungan indikator/soal, dan status audit; status `INTERNAL_AUDIT_PENDING` tidak boleh tertinggal setelah gerbang yang dirujuknya selesai.

## Dampak pada turunan yang ada

- Snapshot berisi 62 JSON indikator dan 2.480 soal (24 file Fase B, 38 file Fase C). Karena identitas/kompetensi sedang ditinjau, semua 62 turunan telah masuk cakupan tinjau; status audit lama tidak otomatis mengesahkan keterlacakan terhadap peta baru.
- Hitung status visual pada file saat ini: 400 soal `DISETUJUI_CHATGPT_SITES` dan 2.080 `MENUNGGU_CHATGPT_SITES`. SVG yang `prompt_gambar_hash`-nya berubah harus diproduksi dan diaudit ulang; SVG yang hash sumber dan keterlacakan indikatornya tetap identik baru dapat dipertahankan setelah cek.
- Clone generator Fase B memuat 24 konfigurasi indikator dengan 19 keluarga `soal_type`; clone Fase C memuat 38 konfigurasi dengan 38 keluarga. Satu konfigurasi per indikator belum membuktikan bahwa variasi soal saat ini menguji seluruh unit keterampilan yang dipisahkan. Setiap unit baru memerlukan konfigurasi, ruang parameter, handler, validator, keluaran, dan pemeriksaan visual yang sesuai.
- Pencocokan kode menemukan 19/19 keluarga Fase B terdaftar di `phase_b_templates.py` dan 38/38 keluarga Fase C di `phase_c_templates.py`. README clone B sebelumnya mengklaim 14 keluarga belum aktif; pernyataan cakupan yang kedaluwarsa telah dikoreksi dan penyebabnya dicatat di `KNOWLEDGE_CAPTURE.md`.
- Angka dan status di atas adalah inventaris sebelum revisi, bukan jumlah target produksi. Lima baseline (200 soal) juga termasuk dalam tinjau dan tidak dikecualikan dari penyelarasan.

| TP | KM saat ini | Indikator saat ini | Unit keterampilan yang perlu dipetakan menjadi KM/indikator terukur |
|---|---|---|---|
| `TP-MTK-B-K3-A.1` | 1: `KM-MTK-B-K3-A.1-01` | 1: `IDR-MTK-B-K3-A.1-KM01-I01` | Menentukan nilai belum diketahui pada penjumlahan; menentukan nilai belum diketahui pada pengurangan. |
| `TP-MTK-B-K3-A.2` | 2: `KM-MTK-B-K3-A.2-01`<br>`KM-MTK-B-K3-A.2-02` | 2: `IDR-MTK-B-K3-A.2-KM01-I01`<br>`IDR-MTK-B-K3-A.2-KM02-I01` | Mengenali aturan pola gambar/objek; meniru pola gambar/objek; mengembangkan pola gambar/objek; mengenali aturan pola bilangan bertambah/berkurang; menentukan suku pola bilangan dengan penjumlahan; menentukan suku pola bilangan dengan pengurangan. |
| `TP-MTK-B-K3-B.1` | 2: `KM-MTK-B-K3-B.1-01`<br>`KM-MTK-B-K3-B.1-02` | 2: `IDR-MTK-B-K3-B.1-KM01-I01`<br>`IDR-MTK-B-K3-B.1-KM02-I01` | Merepresentasikan banyaknya bilangan sampai 10.000; menafsirkan posisi/rentang bilangan; membandingkan atau memperkirakan besar bilangan dari acuan nilai tempat. |
| `TP-MTK-B-K3-B.2` | 4: `KM-MTK-B-K3-B.2-01`<br>`KM-MTK-B-K3-B.2-02`<br>`KM-MTK-B-K3-B.2-03`<br>`KM-MTK-B-K3-B.2-04` | 4: `IDR-MTK-B-K3-B.2-KM01-I01`<br>`IDR-MTK-B-K3-B.2-KM02-I01`<br>`IDR-MTK-B-K3-B.2-KM03-I01`<br>`IDR-MTK-B-K3-B.2-KM04-I01` | Membaca lambang/nama bilangan; menulis lambang/nama bilangan; menentukan nilai tempat/nilai angka; membandingkan bilangan; mengurutkan bilangan; menyusun bilangan dari nilai tempat; menguraikan bilangan menurut nilai tempat. |
| `TP-MTK-B-K3-B.3` | 1: `KM-MTK-B-K3-B.3-01` | 1: `IDR-MTK-B-K3-B.3-KM01-I01` | Menjumlahkan bilangan cacah sampai 1.000; mengurangkan bilangan cacah sampai 1.000. |
| `TP-MTK-B-K3-B.4` | 1: `KM-MTK-B-K3-B.4-01` | 1: `IDR-MTK-B-K3-B.4-KM01-I01` | Memodelkan perkalian dengan kelompok sama banyak/gambar; menghitung perkalian; memodelkan pembagian dengan gambar; menghitung pembagian. |
| `TP-MTK-B-K3-B.5` | 1: `KM-MTK-B-K3-B.5-01` | 1: `IDR-MTK-B-K3-B.5-KM01-I01` | Menentukan kelipatan; menentukan faktor; menggunakan kelipatan/faktor untuk menyelesaikan masalah sederhana. |
| `TP-MTK-B-K3-B.6` | 1: `KM-MTK-B-K3-B.6-01` | 1: `IDR-MTK-B-K3-B.6-KM01-I01` | Menafsirkan nilai uang ribuan; memilih operasi uang yang sesuai konteks; menghitung hasil penggunaan uang. |
| `TP-MTK-B-K4-B.10` | 1: `KM-MTK-B-K4-B.10-01` | 1: `IDR-MTK-B-K4-B.10-KM01-I01` | Menyatakan persepuluhan sebagai desimal; menyatakan perseratusan sebagai desimal; menghubungkan perseratusan dengan persen. |
| `TP-MTK-B-K4-B.7` | 1: `KM-MTK-B-K4-B.7-01` | 1: `IDR-MTK-B-K4-B.7-KM01-I01` | Mengenali pecahan senilai melalui gambar; menunjukkan/menentukan pecahan senilai melalui simbol matematika. |
| `TP-MTK-B-K4-B.8` | 1: `KM-MTK-B-K4-B.8-01` | 1: `IDR-MTK-B-K4-B.8-KM01-I01` | Membandingkan pecahan berpembilang satu; mengurutkan pecahan berpembilang satu; membandingkan pecahan berpenyebut sama; mengurutkan pecahan berpenyebut sama. |
| `TP-MTK-B-K4-B.9` | 1: `KM-MTK-B-K4-B.9-01` | 1: `IDR-MTK-B-K4-B.9-KM01-I01` | Merepresentasikan bilangan desimal; menentukan nilai tempat/nilai angka desimal; membandingkan bilangan desimal; mengurutkan bilangan desimal. |
| `TP-MTK-B-K4-D.1` | 1: `KM-MTK-B-K4-D.1-01` | 1: `IDR-MTK-B-K4-D.1-KM01-I01` | Membaca data dari tabel/diagram; mengurutkan data; membandingkan data; menyajikan data dalam tabel/diagram gambar/piktogram/diagram batang skala satu. |
| `TP-MTK-B-K4-D.2` | 1: `KM-MTK-B-K4-D.2-01` | 1: `IDR-MTK-B-K4-D.2-KM01-I01` | Menganalisis data untuk memperoleh informasi; menafsirkan data pada tabel/diagram gambar/piktogram/diagram batang skala satu. |
| `TP-MTK-B-K4-G.1` | 1: `KM-MTK-B-K4-G.1-01` | 1: `IDR-MTK-B-K4-G.1-KM01-I01` | Mendeskripsikan ciri segitiga; mendeskripsikan ciri segiempat; mendeskripsikan ciri segi banyak berdasarkan representasi bentuk datar. |
| `TP-MTK-B-K4-G.2` | 1: `KM-MTK-B-K4-G.2-01` | 1: `IDR-MTK-B-K4-G.2-KM01-I01` | Menyusun bentuk datar dari segitiga/segiempat/segi banyak; mengurai bangun datar menjadi bangun pembentuk. |
| `TP-MTK-B-K4-P.1` | 1: `KM-MTK-B-K4-P.1-01` | 1: `IDR-MTK-B-K4-P.1-KM01-I01` | Membaca hasil pengukuran panjang; menentukan panjang dengan satuan baku; membaca hasil pengukuran berat; menentukan berat dengan satuan baku. |
| `TP-MTK-B-K4-P.2` | 1: `KM-MTK-B-K4-P.2-01` | 1: `IDR-MTK-B-K4-P.2-KM01-I01` | Menentukan hubungan cm–m; mengonversi cm ke m dan sebaliknya; menentukan hubungan g–kg; mengonversi g ke kg dan sebaliknya. |
| `TP-MTK-B-K4-P.3` | 1: `KM-MTK-B-K4-P.3-01` | 1: `IDR-MTK-B-K4-P.3-KM01-I01` | Mengukur luas dengan satuan tidak baku; mengestimasi luas dengan satuan tidak baku; menentukan luas dengan satuan baku; mengukur volume dengan satuan tidak baku; mengestimasi volume dengan satuan tidak baku; menentukan volume dengan satuan baku. |
| `TP-MTK-C-K5-A.1` | 1: `KM-MTK-C-K5-A.1-01` | 1: `IDR-MTK-C-K5-A.1-KM01-I01` | Menggunakan sifat komutatif; menggunakan sifat asosiatif; menggunakan sifat distributif dalam penyelesaian masalah. |
| `TP-MTK-C-K5-A.2` | 1: `KM-MTK-C-K5-A.2-01` | 1: `IDR-MTK-C-K5-A.2-KM01-I01` | Menentukan nilai belum diketahui pada penjumlahan; pada pengurangan; pada perkalian; pada pembagian sampai 1.000. |
| `TP-MTK-C-K5-A.3` | 1: `KM-MTK-C-K5-A.3-01` | 1: `IDR-MTK-C-K5-A.3-KM01-I01` | Mengenali/meniru pola bilangan dengan perkalian; mengembangkan pola bilangan dengan perkalian; mengenali/meniru pola bilangan dengan pembagian; mengembangkan pola bilangan dengan pembagian. |
| `TP-MTK-C-K5-A.4` | 1: `KM-MTK-C-K5-A.4-01` | 1: `IDR-MTK-C-K5-A.4-KM01-I01` | Menentukan bilangan sebelum pada pola perkalian; menentukan bilangan sesudah pada pola perkalian; menentukan bilangan sebelum pada pola pembagian; menentukan bilangan sesudah pada pola pembagian. |
| `TP-MTK-C-K5-B.1` | 1: `KM-MTK-C-K5-B.1-01` | 1: `IDR-MTK-C-K5-B.1-KM01-I01` | Membaca bilangan cacah sampai 1.000.000; menulis bilangan cacah sampai 1.000.000. |
| `TP-MTK-C-K5-B.10` | 1: `KM-MTK-C-K5-B.10-01` | 1: `IDR-MTK-C-K5-B.10-KM01-I01` | Mengalikan pecahan dengan bilangan asli; membagi pecahan dengan bilangan asli; mengalikan bilangan asli dengan pecahan; membagi bilangan asli dengan pecahan. |
| `TP-MTK-C-K5-B.11` | 1: `KM-MTK-C-K5-B.11-01` | 1: `IDR-MTK-C-K5-B.11-KM01-I01` | Mengubah pecahan ke pecahan campuran setara; mengubah pecahan ke desimal setara; mengubah pecahan ke persen setara. |
| `TP-MTK-C-K5-B.12` | 1: `KM-MTK-C-K5-B.12-01` | 1: `IDR-MTK-C-K5-B.12-KM01-I01` | Membandingkan bilangan desimal satu angka di belakang koma; mengurutkannya. |
| `TP-MTK-C-K5-B.2` | 1: `KM-MTK-C-K5-B.2-01` | 1: `IDR-MTK-C-K5-B.2-KM01-I01` | Menentukan nilai tempat/nilai angka; membandingkan bilangan; mengurutkan bilangan; menyusun bilangan; menguraikan bilangan sampai 1.000.000. |
| `TP-MTK-C-K5-B.3` | 1: `KM-MTK-C-K5-B.3-01` | 1: `IDR-MTK-C-K5-B.3-KM01-I01` | Menafsirkan nilai uang; memilih operasi yang relevan pada konteks uang; menyelesaikan perhitungan masalah uang. |
| `TP-MTK-C-K5-B.4` | 1: `KM-MTK-C-K5-B.4-01` | 1: `IDR-MTK-C-K5-B.4-KM01-I01` | Menjumlahkan; mengurangkan; mengalikan; membagi bilangan cacah sampai 100.000 dengan prosedur benar. |
| `TP-MTK-C-K5-B.5` | 1: `KM-MTK-C-K5-B.5-01` | 1: `IDR-MTK-C-K5-B.5-KM01-I01` | Menentukan kelipatan; menentukan faktor suatu bilangan. |
| `TP-MTK-C-K5-B.6` | 1: `KM-MTK-C-K5-B.6-01` | 1: `IDR-MTK-C-K5-B.6-KM01-I01` | Menentukan KPK dua/tiga bilangan; menentukan FPB dua/tiga bilangan. |
| `TP-MTK-C-K5-B.7` | 1: `KM-MTK-C-K5-B.7-01` | 1: `IDR-MTK-C-K5-B.7-KM01-I01` | Mengenali kebutuhan KPK dalam masalah; menyelesaikan masalah menggunakan KPK; mengenali kebutuhan FPB dalam masalah; menyelesaikan masalah menggunakan FPB. |
| `TP-MTK-C-K5-B.8` | 1: `KM-MTK-C-K5-B.8-01` | 1: `IDR-MTK-C-K5-B.8-KM01-I01` | Membandingkan pecahan (termasuk pecahan campuran); mengurutkan pecahan (termasuk pecahan campuran). |
| `TP-MTK-C-K5-B.9` | 1: `KM-MTK-C-K5-B.9-01` | 1: `IDR-MTK-C-K5-B.9-KM01-I01` | Menjumlahkan pecahan berpenyebut sama; menjumlahkan pecahan berpenyebut berbeda; mengurangkan pecahan berpenyebut sama; mengurangkan pecahan berpenyebut berbeda. |
| `TP-MTK-C-K6-A.10` | 1: `KM-MTK-C-K6-A.10-01` | 1: `IDR-MTK-C-K6-A.10-KM01-I01` | Memilih perkalian untuk menyelesaikan masalah proporsi; memilih pembagian untuk menyelesaikan masalah proporsi. |
| `TP-MTK-C-K6-A.5` | 1: `KM-MTK-C-K6-A.5-01` | 1: `IDR-MTK-C-K6-A.5-KM01-I01` | Menafsirkan rasio sebagai hubungan dua besaran; menyatakan hubungan dua besaran dengan bahasa/notasi rasio. |
| `TP-MTK-C-K6-A.6` | 1: `KM-MTK-C-K6-A.6-01` | 1: `IDR-MTK-C-K6-A.6-KM01-I01` | Menentukan rasio setara dengan melengkapi/membaca tabel rasio. |
| `TP-MTK-C-K6-A.7` | 1: `KM-MTK-C-K6-A.7-01` | 1: `IDR-MTK-C-K6-A.7-KM01-I01` | Menentukan nilai satu satuan dari hubungan dua besaran; menyatakan rasio satuan dengan unit yang tepat. |
| `TP-MTK-C-K6-A.8` | 1: `KM-MTK-C-K6-A.8-01` | 1: `IDR-MTK-C-K6-A.8-KM01-I01` | Menyatakan rasio bagian terhadap bagian; menyatakan rasio bagian terhadap keseluruhan. |
| `TP-MTK-C-K6-A.9` | 1: `KM-MTK-C-K6-A.9-01` | 1: `IDR-MTK-C-K6-A.9-KM01-I01` | Memodelkan informasi masalah sehari-hari sebagai rasio; menyelesaikan masalah rasio dan menafsirkan hasilnya. |
| `TP-MTK-C-K6-D.1` | 1: `KM-MTK-C-K6-D.1-01` | 1: `IDR-MTK-C-K6-D.1-KM01-I01` | Mengurutkan data; membandingkan data; menyajikan data; menganalisis data untuk memperoleh informasi. |
| `TP-MTK-C-K6-D.2` | 1: `KM-MTK-C-K6-D.2-01` | 1: `IDR-MTK-C-K6-D.2-KM01-I01` | Menentukan posisi kejadian pada skala kemungkinan; menggambarkan posisi kejadian dari tidak mungkin hingga pasti. |
| `TP-MTK-C-K6-D.3` | 1: `KM-MTK-C-K6-D.3-01` | 1: `IDR-MTK-C-K6-D.3-KM01-I01` | Menentukan peluang dari hasil/ruang kemungkinan; membandingkan peluang beberapa kejadian. |
| `TP-MTK-C-K6-G.1` | 1: `KM-MTK-C-K6-G.1-01` | 1: `IDR-MTK-C-K6-G.1-KM01-I01` | Menyusun kubus/balok dari representasi atau jaring-jaring; mengurai kubus/balok/gabungan menjadi bagian atau jaring-jaring. |
| `TP-MTK-C-K6-G.2` | 1: `KM-MTK-C-K6-G.2-01` | 1: `IDR-MTK-C-K6-G.2-KM01-I01` | Mengenali tampak depan/atas/samping; menggambarkan tampak depan; menggambarkan tampak atas; menggambarkan tampak samping. |
| `TP-MTK-C-K6-G.3` | 1: `KM-MTK-C-K6-G.3-01` | 1: `IDR-MTK-C-K6-G.3-KM01-I01` | Membandingkan karakteristik bangun datar; membandingkan karakteristik bangun ruang. |
| `TP-MTK-C-K6-G.4` | 1: `KM-MTK-C-K6-G.4-01` | 1: `IDR-MTK-C-K6-G.4-KM01-I01` | Menafsirkan informasi posisi pada peta berpetak; menentukan lokasi yang dimaksud pada peta berpetak. |
| `TP-MTK-C-K6-P.1` | 1: `KM-MTK-C-K6-P.1-01` | 1: `IDR-MTK-C-K6-P.1-KM01-I01` | Menentukan keliling bangun datar; menentukan luas bangun datar; menentukan keliling gabungan bangun; menentukan luas gabungan bangun. |
| `TP-MTK-C-K6-P.2` | 1: `KM-MTK-C-K6-P.2-01` | 1: `IDR-MTK-C-K6-P.2-KM01-I01` | Menjelaskan durasi suatu kegiatan; menentukan selang antara dua waktu sebagai durasi. |
| `TP-MTK-C-K6-P.3` | 1: `KM-MTK-C-K6-P.3-01` | 1: `IDR-MTK-C-K6-P.3-KM01-I01` | Menafsirkan posisi jarum jam analog; membaca waktu pada jam analog; menjelaskan gerakan jarum sesuai satuan waktu. |
| `TP-MTK-C-K6-P.4` | 1: `KM-MTK-C-K6-P.4-01` | 1: `IDR-MTK-C-K6-P.4-KM01-I01` | Mengonversi detik, menit, dan jam; mengonversi hari/bulan/windu pada hubungan satuan yang berlaku. |
| `TP-MTK-C-K6-P.5` | 1: `KM-MTK-C-K6-P.5-01` | 1: `IDR-MTK-C-K6-P.5-KM01-I01` | Memodelkan informasi masalah durasi; menghitung durasi atau waktu mulai/selesai; menafsirkan jawaban dalam konteks. |
| `TP-MTK-C-K6-P.6` | 1: `KM-MTK-C-K6-P.6-01` | 1: `IDR-MTK-C-K6-P.6-KM01-I01` | Mengidentifikasi dua sinar dan titik pertemuan sebagai pembentuk sudut; menjelaskan besar sudut sebagai ukuran bukaan. |
| `TP-MTK-C-K6-P.7` | 1: `KM-MTK-C-K6-P.7-01` | 1: `IDR-MTK-C-K6-P.7-KM01-I01` | Mengenali/mengklasifikasikan jenis sudut; menunjukkan sudut dengan representasi; menggambar jenis sudut yang diminta. |
| `TP-MTK-C-K6-P.8` | 1: `KM-MTK-C-K6-P.8-01` | 1: `IDR-MTK-C-K6-P.8-KM01-I01` | Membaca skala busur derajat; menentukan besar sudut pada gambar dengan memperhatikan skala yang tepat. |
| `TP-MTK-C-K6-P.9` | 1: `KM-MTK-C-K6-P.9-01` | 1: `IDR-MTK-C-K6-P.9-KM01-I01` | Menggunakan hubungan sudut yang diketahui pada bangun datar; menentukan besar sudut yang belum diketahui. |

## Pemetaan kerja kanonis untuk audit ulang

Keputusan berikut memakai pola Fase A dan menindaklanjuti tabel Claude. ID final belum ditetapkan agar ID lama tidak dipindahkan ke kemampuan baru tanpa pemeriksaan isi 40 soal. Tindakan dengan strategi/bukti respons berbeda menjadi KM terpisah; konteks atau representasi berbeda untuk kemampuan sama menjadi indikator terpisah. Setiap indikator final mendapat ID unik dan 40 soal.

| TP | KM yang dipetakan | Indikator yang wajib ada |
|---|---|---|
| `TP-MTK-B-K3-A.1` | 2: nilai belum diketahui pada tambah; pada kurang | 1 per KM |
| `TP-MTK-B-K3-A.2` | 2 dipertahankan: pola bilangan; pola gambar/objek | 1 per KM |
| `TP-MTK-B-K3-B.1` | 3: merepresentasikan/menafsirkan posisi bilangan; membandingkan bilangan; memperkirakan kedekatan bilangan dengan acuan | 1 per KM |
| `TP-MTK-B-K3-B.2` | 7: membaca; menulis; nilai tempat; membandingkan; mengurutkan; menyusun; menguraikan sampai 10.000 | 1 per KM; pisahkan baca/tulis dan banding/urut mengikuti Fase A |
| `TP-MTK-B-K3-B.3` | 2: penjumlahan; pengurangan sampai 1.000 | 1 per KM |
| `TP-MTK-B-K3-B.4` | 3: menghitung perkalian; menghitung pembagian; mengenali/memodelkan representasi | 1 per operasi; 2 indikator representasi, perkalian dan pembagian |
| `TP-MTK-B-K3-B.5` | 3: menentukan kelipatan; faktor; menerapkan dalam masalah | 1 per KM |
| `TP-MTK-B-K3-B.6` | 1: menyelesaikan masalah penggunaan uang ribuan | 1; rumusan KM menyebut tindakan yang terukur |
| `TP-MTK-B-K4-B.7` | 1: menentukan pecahan senilai | 2: gambar; lambang/simbol |
| `TP-MTK-B-K4-B.8` | 4: membandingkan pecahan berpembilang satu; mengurutkannya; membandingkan pecahan berpenyebut sama; mengurutkannya | 1 per KM |
| `TP-MTK-B-K4-B.9` | 4: merepresentasikan desimal; menentukan nilai tempat; membandingkan; mengurutkan desimal | 1 per KM |
| `TP-MTK-B-K4-B.10` | 2: menyatakan persepuluhan/perseratusan sebagai desimal; menghubungkan perseratusan dengan persen | 1 per KM |
| `TP-MTK-B-K4-D.1` | 4: membaca data; mengurutkan data; membandingkan data; menyajikan data | 1 per KM; penyajian meminta menyusun/melengkapi representasi |
| `TP-MTK-B-K4-D.2` | 2: menganalisis nilai; menyimpulkan makna/informasi data | 1 per KM |
| `TP-MTK-B-K4-G.1` | 1: mendeskripsikan ciri bangun datar | 3: segitiga; segiempat; segi banyak; perbaiki rumusan KM |
| `TP-MTK-B-K4-G.2` | 2: menyusun bangun; mengurai bangun | 1 per KM |
| `TP-MTK-B-K4-P.1` | 4: membaca hasil ukur panjang; menentukan ukuran panjang/satuan yang sesuai; membaca hasil ukur berat; menentukan berat/satuan yang sesuai | 1 per KM |
| `TP-MTK-B-K4-P.2` | 1: memahami/mengonversi hubungan satuan | 2: cm–m; g–kg |
| `TP-MTK-B-K4-P.3` | 4: mengukur luas; mengestimasi luas; mengukur volume; mengestimasi volume | 2 indikator pengukuran per KM (nonbaku dan baku); 1 indikator estimasi per KM; perbaiki rumusan KM |
| `TP-MTK-C-K5-A.1` | 3: sifat komutatif; asosiatif; distributif | 1 per KM |
| `TP-MTK-C-K5-A.2` | 4: nilai belum diketahui pada tambah; kurang; kali; bagi sampai 1.000 | 1 per KM |
| `TP-MTK-C-K5-A.3` | 1: mengenali aturan/melanjutkan pola operasi tetap | 2: pola kali; pola bagi |
| `TP-MTK-C-K5-A.4` | 2: menentukan suku sebelum; menentukan suku sesudah | 2 per KM: pola perkalian; pola pembagian |
| `TP-MTK-C-K5-B.1` | 2: membaca; menulis bilangan sampai 1.000.000 | 1 per KM |
| `TP-MTK-C-K5-B.2` | 5: nilai tempat; membandingkan; mengurutkan; menyusun; menguraikan sampai 1.000.000 | 1 per KM; lebih rinci dari minimum Claude agar mengikuti pemisahan Fase A |
| `TP-MTK-C-K5-B.3` | 1 dipertahankan: memecahkan masalah nilai uang | 1 tugas kontekstual utuh |
| `TP-MTK-C-K5-B.4` | 4: penjumlahan; pengurangan; perkalian; pembagian sampai 100.000 | 1 per KM |
| `TP-MTK-C-K5-B.5` | 2: menentukan kelipatan; faktor | 1 per KM |
| `TP-MTK-C-K5-B.6` | 2: menentukan KPK; FPB | 1 per KM |
| `TP-MTK-C-K5-B.7` | 2: memecahkan masalah KPK; masalah FPB | 1 per KM; wajib memilih/menerapkan konsep |
| `TP-MTK-C-K5-B.8` | 2: membandingkan pecahan; mengurutkan pecahan | 2 per KM: pecahan biasa; pecahan campuran |
| `TP-MTK-C-K5-B.9` | 2: menjumlahkan; mengurangkan pecahan | 2 per KM: penyebut sama; berbeda |
| `TP-MTK-C-K5-B.10` | 2: mengalikan; membagi pecahan dengan/oleh bilangan asli | 2 per KM untuk urutan operand |
| `TP-MTK-C-K5-B.11` | 1: mengubah ke representasi pecahan senilai | 3: campuran; desimal; persen |
| `TP-MTK-C-K5-B.12` | 2: membandingkan; mengurutkan desimal satu tempat | 1 per KM |
| `TP-MTK-C-K6-A.5` | 1 dipertahankan: menjelaskan/menyatakan rasio | 1, mengukur makna dan notasinya |
| `TP-MTK-C-K6-A.6` | 1 dipertahankan: menentukan rasio setara lewat tabel | 1 |
| `TP-MTK-C-K6-A.7` | 1 dipertahankan: menentukan/menyatakan rasio satuan | 1 |
| `TP-MTK-C-K6-A.8` | 2: rasio bagian:bagian; bagian:keseluruhan | 1 per KM |
| `TP-MTK-C-K6-A.9` | 1 dipertahankan: memecahkan masalah rasio | 1 tugas kontekstual: model dan tafsir hasil |
| `TP-MTK-C-K6-A.10` | 1 dipertahankan: memecahkan masalah proporsi | 2: konteks perkalian; konteks pembagian |
| `TP-MTK-C-K6-D.1` | 4: mengurutkan data; membandingkan data; menganalisis/menafsirkan data; menyajikan data | 1 per KM; penyajian mengharuskan membuat/melengkapi representasi |
| `TP-MTK-C-K6-D.2` | 1 dipertahankan: menempatkan/menggambarkan kejadian pada skala kemungkinan | 1 |
| `TP-MTK-C-K6-D.3` | 2: menentukan peluang kejadian; membandingkan peluang beberapa kejadian | 1 per KM |
| `TP-MTK-C-K6-G.1` | 2: menyusun kubus/balok; mengurai kubus/balok/jaring-jaring | 1 per KM |
| `TP-MTK-C-K6-G.2` | 2: mengenali tampak; menggambar/menentukan tampak sesuai | 1 per KM; bukti kedua harus mengukur representasi, bukan pengenalan |
| `TP-MTK-C-K6-G.3` | 1 dipertahankan: membandingkan karakteristik bangun | 2: bangun datar; bangun ruang |
| `TP-MTK-C-K6-G.4` | 1 dipertahankan: menentukan lokasi pada peta berpetak | 1 |
| `TP-MTK-C-K6-P.1` | 2: menentukan keliling; luas | 2 per KM: bangun tunggal; gabungan |
| `TP-MTK-C-K6-P.2` | 1 dipertahankan: menjelaskan/menentukan durasi | 1 |
| `TP-MTK-C-K6-P.3` | 2: membaca waktu analog; menjelaskan posisi/gerakan jarum sesuai satuan waktu | 1 per KM |
| `TP-MTK-C-K6-P.4` | 1 dipertahankan: mengonversi satuan waktu | 2: detik/menit/jam; hari/bulan/windu |
| `TP-MTK-C-K6-P.5` | 3: menentukan durasi; menentukan waktu mulai; menentukan waktu selesai dari masalah waktu | 1 per KM |
| `TP-MTK-C-K6-P.6` | 1 dipertahankan: menjelaskan sudut sebagai ukuran bukaan | 1 |
| `TP-MTK-C-K6-P.7` | 2: mengenali/menentukan jenis; menunjukkan/menggambar sudut | 1 per KM; clone harus mendukung respons gambar untuk KM kedua |
| `TP-MTK-C-K6-P.8` | 1 dipertahankan: membaca skala busur derajat | 1 |
| `TP-MTK-C-K6-P.9` | 1 dipertahankan: menentukan sudut belum diketahui | 1 |

Tabel memuat **57/57 TP**. Hitungan KM adalah **52 Fase B + 71 Fase C = 123**. Audit konsistensi internal atas desain indikator menghasilkan **59 Fase B + 87 Fase C = 146 indikator**, yaitu **5.840 soal** pada 40 soal per indikator. Angka awal 60 indikator Fase B tidak cocok dengan penjumlahan desain per TP dan telah dikoreksi pada peta kerja. Ini rancangan untuk audit Claude, bukan klaim turunan sudah dibuat. Sebelum memasang ID, tiap ID lama harus dicocokkan dengan kemampuan yang benar-benar diukur; ID yang berubah tidak boleh dipakai ulang untuk kemampuan berbeda. Setelah audit struktur, periksa dukungan handler/parameter/validator pada clone, perbarui manifest, lalu buat soal. Status audit lama dan SVG lama tidak otomatis berlaku.
