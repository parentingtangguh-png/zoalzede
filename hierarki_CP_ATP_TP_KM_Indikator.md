# Peta Hierarki CP → ATP → TP → KM → Indikator → Soal

## Status

- **Lingkup:** Matematika Fase A, Kelas 1 dan Kelas 2.
- **Sifat berkas:** peta ketertelusuran hierarki kompetensi; bukan keputusan pendidikan baru dan bukan pengganti rumusan resmi CP, TP, KM, atau indikator.
- **Catatan:** Berkas ini ditetapkan final pada 26 November 2026 dan **direvisi pada 28 November 2026** (lihat bagian 7). Revisi tersebut menyentuh rumusan TP dan KM, sehingga **menunggu ratifikasi pihak berwenang** sesuai bagian 4 aturan 8. CP mengacu pada rumusan resmi; kode seperti `CP-MTK-A-1.1` adalah kode internal Bank Soal untuk penelusuran.
- **Jumlah kerja:** 35 TP, 85 KM, 87 indikator, dan 3.480 soal (87 indikator × 40 soal). Distribusi kategori kecakapan berpikir indikator: Kategori I=17, Kategori II=60, Kategori III=10 (lihat bagian 3.6).
- **Dokumen terkait:**
  - [audit_stimulus_soal.md](audit_stimulus_soal.md) — jenis stimulus dan metode penilaian yang wajib dipakai soal, dikelompokkan per indikator.
  - [spesifikasi_gambar_soal.md](spesifikasi_gambar_soal.md) — batas jenis visual, deskripsi konten, parameter, dan format bagi gambar setiap soal, dikelompokkan per indikator.
  - [keputusan_arsitektur.md](keputusan_arsitektur.md) — keputusan arsitektur gambar, teknologi, distribusi aplikasi, dan desain UX sesi soal.

## 1. Definisi Bank Soal

Bank Soal adalah sistem soal terstruktur untuk siswa SD Kelas 1 dan Kelas 2 (Matematika Fase A) yang diorganisir mengikuti hierarki **CP → ATP → TP → KM → Indikator → Soal**. Setiap indikator menghasilkan 40 soal yang terdiri atas empat jenis soal masing-masing 10 soal. Setiap soal dirancang untuk mengecek kemampuan siswa sesuai fase dan kelas, dengan lintasan: **Diagnostik** (cek kemampuan awal) → **Penguatan atau Pengayaan** (tergantung hasil Diagnostik) → **Cek Ulang** (buktikan penguasaan akhir).

Setiap soal menggunakan tepat satu metode penilaian:

- **Otomatis** — jawaban anak berupa pilihan (a/b/c), dinilai langsung oleh sistem.
- **Orang tua** — jawaban anak dinilai oleh orang tua menggunakan rubrik ceklis yang disediakan sistem.

Setiap soal selalu disertai **panduan orang tua**, yaitu teks instruksi yang disediakan sistem untuk memandu orang tua dalam mendampingi anak mengerjakan soal — mencakup cara menyampaikan dan membacakan soal jika diperlukan. Panduan orang tua adalah atribut yang terpisah dari metode penilaian.

Setiap soal juga memiliki **stimulus**, yaitu bahan yang wajib disajikan kepada anak sebelum atau bersamaan dengan pertanyaan agar pertanyaan itu bermakna dan terukur. **Stimulus adalah atribut soal, bukan atribut indikator.** Indikator tidak memiliki stimulus; indikator hanya menentukan *jenis* stimulus yang wajib dipakai oleh seluruh 40 soal turunannya. Stimulus yang konkret — gambar tertentu, angka tertentu, konteks cerita tertentu — melekat pada masing-masing soal, sehingga dua soal dari indikator yang sama memiliki stimulus yang berbeda meskipun jenisnya sama. Justru perbedaan stimulus antarsoal inilah yang memungkinkan aturan anti-duplikasi pada bagian 3.7 dipenuhi.

Dengan demikian setiap soal memiliki tiga atribut yang saling terpisah: stimulus, metode penilaian, dan panduan orang tua.

**Stimulus hanya ada dua jenis: teks/kalimat dan gambar.** Tidak ada jenis lain — tidak ada bunyi, gerakan, video, maupun benda fisik yang harus disediakan di luar layar dan cetakan. Keenam label jenis stimulus pada `audit_stimulus_soal.md` bagian 3.1 — Gambar, Kombinasi, Kalimat matematika, Lambang bilangan, Teks cerita, dan Data — seluruhnya adalah penamaan khusus di bawah kedua jenis itu, bukan jenis tambahan. Batas ini mengikat seluruh tingkat hierarki: rumusan TP, KM, maupun indikator tidak boleh menuntut stimulus di luar teks dan gambar, dan panduan orang tua tidak boleh menuntut orang tua menyediakan bahan fisik, memperdengarkan bunyi, atau memperagakan gerakan. Alasan dan konsekuensinya dicatat pada `keputusan_arsitektur.md` bagian 7.

Batas ini membatasi **stimulus**, bukan cara anak menjawab. Anak tetap boleh menjawab secara lisan, menunjuk, menuliskan, atau menggambar, dan orang tua tetap membacakan soal bila diperlukan — semuanya diatur metode penilaian dan panduan orang tua, yang merupakan atribut terpisah.

## 2. Bentuk hierarki

```text
BANK SOAL SD
└── Fase
    └── Kelas
        └── Mata Pelajaran
            └── CP (Capaian Pembelajaran)
                └── ATP (Alur Tujuan Pembelajaran)
                    └── TP (Tujuan Pembelajaran)
                        └── KM (Kompetensi Mikro)
                            └── Indikator
                                └── Soal (DIA / PGT / PYN / CU)
```

Hubungan yang berlaku:

1. Setiap fase terdiri atas kelas-kelas terkait.
2. Setiap kelas memiliki mata pelajaran.
3. Setiap mata pelajaran memiliki CP sesuai fase.
4. Setiap CP dijabarkan menjadi TP yang disusun dalam ATP.
5. Setiap TP memiliki satu atau lebih KM.
6. Setiap KM memiliki indikator; jumlah indikator fleksibel sesuai cakupan KM.
7. Setiap indikator menjadi dasar empat jenis soal: Diagnostik, Penguatan, Pengayaan, dan Cek Ulang.

## 3. Isi setiap tingkat

### 3.1 CP — Capaian Pembelajaran

CP adalah acuan kompetensi resmi pada tingkat fase dan mata pelajaran. CP tidak digandakan menjadi CP yang berbeda untuk setiap kelas. CP Matematika Fase A mencakup lima elemen berikut.

| Kode internal | Elemen CP | Isi/cakupan |
|---|---|---|
| `CP-MTK-A-1.1` | Bilangan | Bilangan cacah sampai 100; nilai tempat; perbandingan dan pengurutan; komposisi/dekomposisi; penjumlahan dan pengurangan sampai 20; setengah dan seperempat. |
| `CP-MTK-A-1.2` | Aljabar | Makna tanda sama dengan pada penjumlahan dan pengurangan sampai 20; pola nonbilangan. |
| `CP-MTK-A-1.3` | Pengukuran | Perbandingan panjang, berat, dan durasi; pengukuran/perkiraan dengan satuan tidak baku. |
| `CP-MTK-A-1.4` | Geometri | Bangun datar dan bangun ruang sederhana; menyusun/mengurai bangun datar; posisi relatif. |
| `CP-MTK-A-1.5` | Analisis Data dan Peluang | Mengurutkan, menyortir, mengelompokkan, membandingkan, dan menyajikan data dengan turus serta piktogram sampai empat kategori. |

**Pemetaan CP → TP.** Huruf pertama pada kode TP menyatakan elemen CP induknya: `B` = Bilangan, `A` = Aljabar, `P` = Pengukuran, `G` = Geometri, `D` = Analisis Data dan Peluang. Setiap TP tertelusur ke tepat satu elemen CP.

| Kode internal | Elemen CP | Kode TP | TP Kelas 1 | TP Kelas 2 |
|---|---|---|---|---|
| `CP-MTK-A-1.1` | Bilangan | `B` | B.1, B.2, B.3, B.4, B.5, B.6, B.7, B.8 | B.2, B.3, B.4, B.5, B.6, B.8, B.9, B.10 |
| `CP-MTK-A-1.2` | Aljabar | `A` | A.1, A.3 | A.3, A.4 |
| `CP-MTK-A-1.3` | Pengukuran | `P` | P.1, P.2, P.3 | P.4, P.5 |
| `CP-MTK-A-1.4` | Geometri | `G` | G.1 | G.2, G.3, G.4, G.5, G.6, G.7 |
| `CP-MTK-A-1.5` | Analisis Data dan Peluang | `D` | — | D.1, D.2, D.3 |

**Catatan pemetaan yang masih perlu diverifikasi terhadap rumusan CP resmi:**

1. **`B.7` (Kalimat matematika dan bilangan yang belum diketahui)** berkode `B` sehingga tertelusur ke CP Bilangan, padahal isinya bersinggungan dengan CP Aljabar ("makna tanda sama dengan pada penjumlahan dan pengurangan sampai 20"). Kode tidak diubah, karena mengubahnya akan mengubah identitas 4 KM, 4 indikator, dan seluruh id soal turunannya.
2. **`G.7` (Menggunakan petunjuk arah dan jarak)** dipetakan ke CP Geometri sebagai bentuk operasional dari "posisi relatif". Istilah "arah" dan "jarak" tidak muncul pada rumusan CP mana pun, termasuk CP Pengukuran; dengan demikian cakupan TP ini melampaui teks CP yang dikutip pada tabel di atas.
3. **Elemen CP 1.5** bernama "Analisis Data dan Peluang", tetapi rumusan isinya tidak memuat peluang, dan tidak ada TP, KM, maupun indikator untuk peluang pada Fase A.
4. **Kode `A.2` tidak digunakan** pada Fase A; penomoran TP Aljabar melompat dari `A.1` ke `A.3`.
5. **Istilah estimasi.** CP menggunakan kata "perkiraan", sedangkan TP, KM, dan indikator menggunakan "mengestimasi". Keduanya merujuk pada kompetensi yang sama; rantai turunan diseragamkan memakai "mengestimasi".

### 3.2 ATP — Alur Tujuan Pembelajaran

ATP adalah urutan TP yang digunakan untuk mengorganisasi pembelajaran. Urutan kode TP tidak harus naik secara numerik. ATP Kelas 1 memuat 14 TP dan ATP Kelas 2 memuat 21 TP.

Satu ATP berlaku untuk satu mata pelajaran pada satu fase dan satu kelas. Format identitas ATP:

```text
ATP-{kode_mapel}-{fase}-K{kelas}
```

Contoh:

```text
ATP-MTK-A-K1
```

Posisi sebuah TP di dalam ATP dinyatakan oleh atribut `urutan` (1 sampai n), bukan oleh identitas tersendiri.

### 3.3 TP — Tujuan Pembelajaran

TP adalah tujuan pembelajaran yang menjadi turunan CP melalui ATP. Format identitas TP:

```text
TP-{kode_mapel}-{fase}-K{kelas}-{kode_tp}
```

Contoh:

```text
TP-MTK-A-K1-B.1
```

**`{kode_tp}` saja tidak cukup untuk menunjuk satu TP.** Kode TP hanya unik di dalam satu mata pelajaran, fase, dan kelas; kode yang sama dipakai ulang di kelas lain dengan isi yang berbeda. Pada Matematika Fase A terdapat tujuh kode yang dipakai di Kelas 1 maupun Kelas 2 — `A.3`, `B.2`, `B.3`, `B.4`, `B.5`, `B.6`, dan `B.8` — misalnya `B.2` berarti "membaca dan menulis bilangan sampai 20" di Kelas 1, tetapi "sampai 100" di Kelas 2. Karena itu rujukan yang harus tidak ambigu wajib memakai id TP yang lengkap, sedangkan `{kode_tp}` dipakai sebagai segmen di dalam id KM, indikator, dan soal yang lingkup mapel, fase, dan kelasnya sudah dinyatakan segmen lain.

Rumusan TP tidak boleh menuntut stimulus di luar teks dan gambar. Penyebutan alat bantu belajar yang bersifat fisik — benda konkret, alat peraga, manipulatif — tidak dipakai pada rumusan TP, karena seluruh soal turunannya hanya dapat menyajikan teks dan gambar (lihat bagian 1). Yang dipakai adalah gambar benda.

Ringkasan isi TP yang tersedia adalah sebagai berikut.

#### ATP/TP Matematika Fase A Kelas 1

| Urutan ATP | Kode TP | Isi/cakupan TP |
|---:|---|---|
| 1 | `B.1` | Membilang, subitasi, dan membandingkan jumlah benda. |
| 2 | `B.3` | Urutan, komposisi, dekomposisi, dan nilai tempat sampai 20. |
| 3 | `B.2` | Membaca dan menulis bilangan sampai 20. |
| 4 | `B.4` | Penjumlahan sampai 20 dengan bantuan gambar kumpulan benda. |
| 5 | `B.5` | Pengurangan sampai 20 dengan bantuan gambar kumpulan benda. |
| 6 | `B.6` | Soal cerita tambah-kurang sampai 20. |
| 7 | `B.7` | Kalimat matematika dan bilangan yang belum diketahui. |
| 8 | `B.8` | Pembagian sama banyak: setengah dan seperempat. |
| 9 | `A.3` | Mengelompokkan benda berdasarkan pola. |
| 10 | `A.1` | Memahami tanda `=` melalui diagram/gambar. |
| 11 | `G.1` | Mengenali bangun datar di sekitar. |
| 12 | `P.1` | Membandingkan panjang benda. |
| 13 | `P.2` | Mengukur panjang dengan satuan tidak baku. |
| 14 | `P.3` | Membandingkan berat benda. |

#### ATP/TP Matematika Fase A Kelas 2

| Urutan ATP | Kode TP | Isi/cakupan TP |
|---:|---|---|
| 1 | `B.2` | Membaca dan menulis bilangan sampai 100. |
| 2 | `B.3` | Komposisi, dekomposisi, dan nilai tempat sampai 100. |
| 3 | `B.10` | Membandingkan dan mengurutkan bilangan cacah sampai 100. |
| 4 | `B.4` | Penjumlahan sampai 20 dengan simbol matematika. |
| 5 | `B.5` | Pengurangan dan hubungannya dengan penjumlahan. |
| 6 | `B.6` | Soal rutin dan nonrutin tambah-kurang. |
| 7 | `B.9` | Representasi pecahan setengah dan seperempat. |
| 8 | `B.8` | Penerapan pecahan dalam kehidupan sehari-hari. |
| 9 | `A.3` | Meniru, melanjutkan, dan membuat pola nonbilangan. |
| 10 | `A.4` | Pola berdasarkan warna, bentuk, dan ukuran. |
| 11 | `G.2` | Mengelompokkan bangun datar menurut sifat. |
| 12 | `G.3` | Menyusun dan mengurai bangun datar. |
| 13 | `G.4` | Mengenal kubus, balok, kerucut, dan bola. |
| 14 | `G.5` | Mengklasifikasi bangun ruang berdasarkan sifat. |
| 15 | `G.6` | Menentukan posisi relatif objek. |
| 16 | `P.4` | Membandingkan durasi kegiatan. |
| 17 | `P.5` | Mengukur berat serta mengestimasi panjang dan berat benda menggunakan satuan tidak baku. |
| 18 | `G.7` | Menggunakan petunjuk arah dan jarak. |
| 19 | `D.1` | Membandingkan dan mengurutkan data menurut banyak benda. |
| 20 | `D.2` | Mengelompokkan data menjadi paling banyak empat kategori. |
| 21 | `D.3` | Menyajikan data dari banyak benda menggunakan turus dan piktogram, paling banyak empat kategori. |

### 3.4 KM — Kompetensi Mikro

KM adalah uraian kemampuan yang lebih kecil dan terfokus dari suatu TP. Isi KM harus:

1. selaras dengan TP induk;
2. berfokus pada satu kemampuan utama;
3. memiliki cakupan yang spesifik dan dapat dibedakan;
4. dapat diturunkan menjadi bukti yang diamati dan dinilai;
5. sesuai dengan perkembangan anak;
6. mendukung empat jenis soal tanpa mengubah kompetensi;
7. dapat ditelusuri ke TP, CP, dan mata pelajaran; dan
8. memiliki identitas yang tepat, unik, dan tidak ambigu; dan
9. tidak menuntut stimulus di luar teks dan gambar (lihat bagian 1).

Butir 9 berlaku pada rumusan KM itu sendiri: KM tidak boleh menyebut bunyi, gerakan, video, maupun benda fisik yang harus disediakan sebagai bahan soal. KM boleh menyebut benda sejauh benda itu disajikan sebagai gambar.

Format identitas KM:

```text
KM-{kode_mapel}-{fase}-K{kelas}-{kode_tp}-{nomor_km}
```

Contoh:

```text
KM-MTK-A-K1-B.1-01
```

Rekapitulasi KM:

| Lingkup | TP | Jumlah KM | Jumlah indikator |
|---|---:|---:|---:|
| Matematika Fase A Kelas 1 | 14 | 41 | 41 |
| Matematika Fase A Kelas 2 | 21 | 44 | 46 |
| **Total** | **35** | **85** | **87** |

Contoh isi KM pada `TP B.1` Kelas 1:

| ID KM | Isi kemampuan mikro |
|---|---|
| `KM-MTK-A-K1-B.1-01` | Menentukan banyak benda dalam suatu kumpulan dengan membilang satu per satu secara tepat. |
| `KM-MTK-A-K1-B.1-02` | Menentukan banyak benda dalam kumpulan kecil secara langsung tanpa menghitung satu per satu (subitasi). |
| `KM-MTK-A-K1-B.1-03` | Membandingkan dua kumpulan benda dan menyatakan sama banyak, lebih banyak, atau lebih sedikit. |

### 3.5 Indikator

Indikator adalah rumusan operasional kemampuan yang diturunkan dari satu KM. Indikator harus menyatakan kemampuan yang spesifik, terukur, memiliki batas cakupan yang jelas, dan dapat dinilai. Jumlah indikator tidak diseragamkan; semua indikator dalam satu KM harus bersama-sama mencakup KM tanpa menambah kompetensi di luar KM.

Rumusan indikator menentukan **jenis** stimulus dan metode penilaian yang wajib dipakai soal-soal turunannya, tetapi indikator itu sendiri tidak memiliki stimulus. Keduanya adalah atribut soal (lihat bagian 1).

Jenis stimulus yang boleh ditentukan indikator terbatas pada teks/kalimat dan gambar (lihat bagian 1). Rumusan indikator karena itu tidak boleh menyebut bunyi, gerakan, video, maupun benda fisik yang harus disediakan, dan tidak boleh memakai frasa penutup terbuka seperti "atau jenis unsur lainnya" pada daftar modalitas — frasa semacam itu adalah pintu masuk modalitas di luar batas. Indikator juga tidak boleh menuntut modalitas yang tidak disebut KM induknya.

Format identitas indikator:

```text
IDR-{kode_mapel}-{fase}-K{kelas}-{kode_tp}-KM{nomor_km}-I{nomor_indikator}
```

Contoh:

```text
IDR-MTK-A-K1-B.1-KM01-I01
```

Indikator memiliki hubungan ketertelusuran:

```text
Indikator → KM → TP → CP → Mata Pelajaran
```

Setiap indikator memiliki empat jenis soal; jenis, fungsi, dan format identitasnya diuraikan pada bagian **3.7 Jenis Soal**.

#### Contoh isi lengkap satu rantai

| Tingkat | Identitas | Isi |
|---|---|---|
| CP | `CP-MTK-A-1.1` | Elemen Bilangan: bilangan cacah, nilai tempat, operasi sampai 20, serta pecahan setengah dan seperempat. |
| ATP | `ATP-MTK-A-K1` | Menempatkan TP `B.1` pada urutan 1 dalam ATP Matematika Fase A Kelas 1. |
| TP | `TP-MTK-A-K1-B.1` | Membilang, mengenali banyak benda tanpa membilang satu per satu, dan membandingkan banyak benda. |
| KM | `KM-MTK-A-K1-B.1-01` | Menentukan banyak benda dalam suatu kumpulan dengan membilang satu per satu secara tepat. |
| Indikator | `IDR-MTK-A-K1-B.1-KM01-I01` | Menentukan banyak benda dalam satu kumpulan yang ditampilkan melalui gambar dengan membilang setiap benda tepat satu kali dan menyebutkan jumlah akhirnya secara benar. |
| Soal | `SOA-MTK-A-K1-B.1-KM01-I01-DIA-01` | Contoh soal Diagnostik pertama untuk indikator di atas. |

### 3.6 Kategori Kecakapan Berpikir

Setiap indikator diberi satu kategori kecakapan berpikir. Kategori ini diadopsi dari kerangka **Desain Pembelajaran PAKEM** (Paket Pelatihan 2, Program Managing Basic Education/MBE, USAID) yang membagi pertanyaan dan tugas belajar ke dalam tiga jenis berdasarkan tuntutan kognitif yang diminta dari murid.

| Kategori | Nama | Definisi |
|---|---|---|
| **I** | Mencari informasi | Murid diminta mengingat, menemukan, atau menyebutkan kembali informasi yang telah dipelajari. Pertanyaan bertipe tertutup dengan satu jawaban benar yang sudah tersedia dalam materi. |
| **II** | Memanfaatkan pengetahuan | Murid diminta menggunakan pengetahuan yang dimiliki untuk menyelesaikan masalah, menjelaskan hubungan, atau menerapkan konsep dalam situasi yang diberikan. |
| **III** | Menciptakan sesuatu yang baru dan memberikan pendapat | Murid diminta berpikir secara terbuka: menghasilkan gagasan baru, menyusun sesuatu yang belum ada contohnya, atau menyampaikan dan mempertahankan pendapat berdasarkan penalaran. |

Distribusi kategori pada 87 indikator Matematika Fase A: Kategori I = 17, Kategori II = 60, Kategori III = 10.

### 3.7 Jenis Soal

Setiap indikator memiliki empat jenis soal, masing-masing sepuluh soal, sehingga total 40 soal per indikator. Jenis soal adalah dimensi fungsi pembelajaran yang terpisah dari kategori kecakapan berpikir — Diagnostik tidak otomatis Kategori I, dan Pengayaan tidak otomatis Kategori III.

Format identitas soal:

```text
SOA-{kode_mapel}-{fase}-K{kelas}-{kode_tp}-KM{nomor_km}-I{nomor_indikator}-{kode_jenis}-{nomor_soal}
```

Contoh:

```text
SOA-MTK-A-K1-B.1-KM01-I01-DIA-01
SOA-MTK-A-K1-B.1-KM01-I01-PGT-07
SOA-MTK-A-K1-B.1-KM01-I01-CU-10
```

Dengan `{kode_jenis}` = `DIA`, `PGT`, `PYN`, atau `CU`, dan `{nomor_soal}` = `01` sampai `10`. Setiap soal memiliki identitas unik yang tidak dapat diduplikasi karena seluruh rantai hierarki tercermin dalam id-nya.

| Jenis Soal | Kode | Fungsi |
|---|---|---|
| **Diagnostik** | DIA | Mengetahui kemampuan awal anak |
| **Penguatan** | PGT | Membantu anak memahami dan memperkuat kompetensi |
| **Pengayaan** | PYN | Memperluas serta memperdalam penguasaan kompetensi |
| **Cek Ulang** | CU | Membuktikan penguasaan kompetensi melalui soal yang lebih kompleks |

**Definisi operasional:**

- **Diagnostik (DIA)** — Soal yang dikerjakan anak tanpa penjelasan konsep sebelumnya. Bertujuan mengukur kemampuan awal anak pada indikator yang bersangkutan. Kompleksitas relatif seragam di antara kesepuluh soal. Hasil DIA menentukan lintasan berikutnya: 100% benar masuk PYN, kurang dari 100% masuk PGT.

- **Penguatan (PGT)** — Soal yang didahului penjelasan konsep yang disediakan sistem. Orang tua membacakan penjelasan tersebut sebelum anak mengerjakan soal. Ditempuh apabila hasil DIA kurang dari 100%.

- **Pengayaan (PYN)** — Anak mengerjakan soal terlebih dahulu, kemudian menerima penjelasan yang lebih dalam yang disediakan sistem sebagai perluasan pemahaman. Ditempuh apabila hasil DIA 100% benar.

- **Cek Ulang (CU)** — Soal yang dikerjakan anak tanpa penjelasan konsep sebelumnya, seperti DIA. Bertujuan membuktikan penguasaan akhir anak setelah menempuh PGT atau PYN. Kompleksitas lebih tinggi daripada DIA, tetapi kategori kecakapan berpikir dan cakupan indikator tetap sama.

**Karakteristik isi soal per jenis:**

| Jenis | Struktur soal | Tanpa penjelasan sebelumnya | Kompleksitas |
|---|---|---|---|
| DIA | Pertanyaan atau tugas langsung | Ya | Seragam antar 10 soal |
| PGT | Penjelasan konsep → pertanyaan atau tugas | Tidak | Seragam antar 10 soal |
| PYN | Pertanyaan atau tugas → penjelasan lebih dalam | Tidak | Seragam antar 10 soal |
| CU | Pertanyaan atau tugas langsung | Ya | Lebih tinggi dari DIA |

**Aturan anti-duplikasi:**

1. Setiap soal harus unik secara global — isi soal tidak boleh identik atau hampir identik dengan soal lain dalam kelompok yang sama, antar kelompok DIA/PGT/PYN/CU dalam satu indikator, maupun antar indikator yang berbeda.
2. Keunikan `id_soal` menjamin keunikan identitas, tetapi tidak menjamin keunikan isi. Keunikan isi wajib diverifikasi secara terpisah.
3. Variasi yang sah mencakup perbedaan angka, gambar, konteks cerita, urutan pilihan, atau objek yang digunakan — selama kemampuan yang diukur tetap sama sesuai indikator. Variasi ini terletak pada **stimulus** masing-masing soal, yang merupakan atribut soal (lihat bagian 1); jenis stimulusnya tetap sama di seluruh 40 soal karena ditentukan indikator.

**Rubrik ceklis:**

Rubrik ceklis adalah daftar kriteria yang disediakan sistem, digunakan orang tua untuk menilai jawaban anak pada soal dengan metode penilaian orang tua. Orang tua mencentang setiap kriteria yang terpenuhi, dan hasil ceklis menjadi dasar penilaian. Rubrik ceklis hanya ada pada soal dengan metode penilaian orang tua; soal dengan metode penilaian otomatis tidak memiliki rubrik ceklis.

**Laporan akhir:**

Laporan akhir adalah ringkasan hasil pengerjaan satu kelompok soal (10 soal) oleh anak. Laporan dihasilkan setelah seluruh 10 soal dalam satu jenis soal selesai dinilai. Isi laporan mencakup:

- Persentase jawaban benar (jumlah benar ÷ 10 × 100%)
- Jenis soal yang dikerjakan (DIA / PGT / PYN / CU)
- Untuk DIA: rekomendasi lintasan berikutnya (PYN jika 100%, PGT jika < 100%)

Untuk soal dengan metode penilaian orang tua, persentase dihitung berdasarkan hasil ceklis yang diinput orang tua ke sistem — satu soal dianggap benar apabila seluruh kriteria dalam rubrik ceklis dicentang.

**Lintasan pengerjaan:**

- DIA = 100% benar → PYN → CU → laporan sesi.
- DIA < 100% benar → PGT → CU → laporan sesi.

### 3.8 Kompleksitas Soal

**Definisi operasional:** Kompleksitas soal adalah tingkat kerumitan tuntutan kemampuan yang harus ditangani anak untuk menghasilkan bukti penguasaan sesuai indikator, berdasarkan karakteristik informasi, stimulus, hubungan, kondisi tugas dan proses yang diperlukan, tanpa menambahkan hambatan yang tidak relevan dengan kemampuan yang diukur.

Kompleksitas harus berasal dari kemampuan yang diperiksa, bukan dari cara penyusun mempersulit anak menjawab soal.

**Tiga istilah yang harus dibedakan:**

| Istilah | Pengertian | Pertanyaan panduan |
|---|---|---|
| **Kategori kecakapan berpikir** | Jenis pekerjaan berpikir yang dituntut indikator | Apa yang harus dilakukan anak dengan pengetahuannya? |
| **Kompleksitas soal** | Kerumitan tuntutan tugas dalam kategori dan indikator yang sama | Seberapa kompleks pekerjaan berpikir yang harus dilakukan? |
| **Kesulitan soal** | Tingkat kesukaran yang dialami anak ketika mengerjakan tugas | Seberapa sulit soal ini bagi anak? |

**Ketentuan kompleksitas per jenis soal:**

| Jenis soal | Ketentuan kompleksitas |
|---|---|
| DIA | Relatif seragam di antara 10 soal; bentuk tugas relatif langsung |
| PGT | Relatif seragam di antara 10 soal; membantu membangun dan memperkuat pemahaman |
| PYN | Relatif seragam di antara 10 soal; memperluas dan memperdalam pemahaman |
| CU | Relatif seragam di antara 10 soal; wajib lebih kompleks daripada DIA |

Ketentuan tambahan: tidak ada distribusi kesulitan bertahap dalam satu kelompok 10 soal. Kategori kecakapan berpikir, kemampuan utama, dan cakupan indikator tetap sama di seluruh 40 soal.

### 3.9 Awalan identitas dan jaminan keunikan global

Setiap tingkat memakai awalan tersendiri pada id-nya:

| Awalan | Tingkat | Contoh | Segmen sesudah awalan |
|---|---|---|---:|
| `CP-` | **C**apaian **P**embelajaran | `CP-MTK-A-1.1` | 3 |
| `ATP-` | **A**lur **T**ujuan **P**embelajaran | `ATP-MTK-A-K1` | 3 |
| `TP-` | **T**ujuan **P**embelajaran | `TP-MTK-A-K1-B.1` | 4 |
| `KM-` | **K**ompetensi **M**ikro | `KM-MTK-A-K1-B.1-01` | 5 |
| `IDR-` | In**d**ikato**r** | `IDR-MTK-A-K1-B.1-KM01-I01` | 6 |
| `SOA-` | **Soa**l | `SOA-MTK-A-K1-B.1-KM01-I01-DIA-01` | 8 |

Keenam tingkat pada bagian 2 karena itu seluruhnya beridentitas. Posisi TP di dalam ATP dinyatakan atribut `urutan`, bukan identitas tersendiri.

Komponen lain: `{kode_mapel}` adalah kode mata pelajaran (`MTK` = Matematika); `{fase}` adalah kode fase (`A`, `B`, `C`); `{kelas}` ditulis `K1`–`K6`; `{kode_jenis}` adalah `DIA`, `PGT`, `PYN`, atau `CU`; `{nomor_soal}` adalah `01`–`10`; huruf pertama `{kode_tp}` menyatakan elemen CP induknya (lihat bagian 3.1).

**Jaminan: id pada keenam tingkat — termasuk id TP dan id ATP — wajib unik secara global** — bukan hanya di dalam satu mata pelajaran atau satu fase, melainkan di seluruh Bank Soal lintas mata pelajaran, fase, dan kelas.

Keunikan itu tidak bergantung pada daftar terpusat, melainkan pada bentuk id: setiap id adalah **jalur lengkap** menuruni hierarki.

```text
SOA-  MTK  -  A   -  K1   -  B.1  - KM01 -  I01   -  DIA  -  01
      mapel   fase   kelas    TP      KM   indikator  jenis   nomor
```

Dua entitas yang berbeda tidak mungkin menghasilkan jalur yang sama, selama setiap segmen unik di dalam lingkup induknya. Karena itu keunikan global terjaga dengan sendirinya ketika Bank Soal diperluas: mata pelajaran baru berbeda pada segmen pertama, fase baru pada segmen kedua, kelas baru pada segmen ketiga.

**Tiga syarat yang wajib dijaga** agar jaminan itu tidak runtuh:

1. **Kode mata pelajaran wajib unik dan berupa satu token tanpa tanda hubung.** Tanda hubung adalah pemisah segmen; kode seperti `SENI-BUDAYA` akan terbaca sebagai mapel `SENI` dengan fase `BUDAYA` dan merusak seluruh jalur. Gunakan bentuk seperti `SBD` atau `SENIBUDAYA`.
2. **`CP`, `ATP`, `TP`, `KM`, `IDR`, dan `SOA` adalah kata terpesan** dan tidak boleh dipakai sebagai kode mata pelajaran, agar awalan tingkat tidak pernah ambigu dengan kode mapel.
3. **Setiap kode wajib unik di dalam lingkup induknya:** kode TP unik dalam satu mapel + fase + kelas; `{nomor_km}` unik dalam satu TP; `{nomor_indikator}` unik dalam satu KM; `{nomor_soal}` unik dalam satu indikator + jenis soal.

Catatan tentang jumlah segmen: dengan enam tingkat, jumlah segmen **tidak lagi** membedakan semua tingkat — `CP-` dan `ATP-` sama-sama berisi tiga segmen (`MTK-A-1.1` dan `MTK-A-K1`), dan hanya dapat dibedakan dari bentuk segmen ketiganya. Karena itu **awalan tingkatlah yang menjadi pembeda jenis entitas**, bukan jumlah segmennya. Awalan wajib selalu disertakan pada setiap rujukan id.

## 4. Aturan ketertelusuran yang harus dipertahankan

1. Satu soal merujuk kepada satu indikator induk; kode jenis soal (DIA/PGT/PYN/CU) dan nomor soal (01–10) harus konsisten dengan indikatornya.
2. Satu indikator merujuk kepada satu KM induk.
3. Satu KM merujuk kepada satu TP induk.
4. TP mengikuti ATP yang telah disetujui.
5. CP tetap berada pada tingkat fase dan mata pelajaran; CP tidak digandakan per kelas.
6. Kode CP internal tidak menggantikan rumusan CP resmi pemerintah.
7. Identitas fase, kelas, mata pelajaran, TP, dan CP harus konsisten di seluruh rantai.
8. Perubahan rumusan atau identitas kompetensi final tidak boleh dilakukan tanpa keputusan yang berwenang.
9. Id indikator dan id soal wajib unik secara global di seluruh Bank Soal, lintas mata pelajaran, fase, dan kelas (lihat bagian 3.9).
10. Kode mata pelajaran wajib berupa satu token tanpa tanda hubung, dan tidak boleh berupa `CP`, `ATP`, `TP`, `KM`, `IDR`, atau `SOA`.
11. Isi soal tidak boleh bergantung pada awalan id. Pengacakan parameter dipangkalkan pada jalur identitas tanpa awalan tingkat, sehingga perubahan skema awalan tidak mengubah isi soal.

## 5. Batas penggunaan berkas ini

Berkas ini adalah acuan struktur dan ketertelusuran. Untuk produksi atau verifikasi, gunakan rumusan lengkap pada bagian verbatim di berkas ini beserta bukti persetujuan yang terkait.

## 6. Lampiran salinan verbatim

Rumusan pada blok berikut adalah rumusan resmi yang berlaku; tidak disederhanakan atau diparafrasekan. Tata letak blok dipisahkan menjadi bagian KM dan indikator agar mudah dibaca.

### 6.1 KM — rumusan resmi

Setiap baris berisi `id_km`, `nomor_km`, `nama_km`, lalu `isi_km`.

```text
| `KM-MTK-A-K1-B.1-01` | `01` | Membilang benda | Menentukan banyak benda dalam suatu kumpulan dengan membilang satu per satu secara tepat. |
| `KM-MTK-A-K1-B.1-02` | `02` | Mengenali jumlah tanpa membilang | Menentukan banyak benda dalam kumpulan kecil secara langsung tanpa menghitung satu per satu (subitasi). |
| `KM-MTK-A-K1-B.1-03` | `03` | Membandingkan banyak benda | Membandingkan dua kumpulan benda dan menyatakan hubungan jumlahnya, yaitu sama banyak, lebih banyak, atau lebih sedikit. |
| `KM-MTK-A-K1-B.3-01` | `01` | Mengurutkan bilangan | Mengurutkan bilangan cacah sampai 20 secara maju (dari kecil ke besar) dan mundur (dari besar ke kecil). |
| `KM-MTK-A-K1-B.3-02` | `02` | Komposisi bilangan | Menyusun bilangan cacah sampai 20 dari bagian-bagian bilangan yang membentuknya. |
| `KM-MTK-A-K1-B.3-03` | `03` | Dekomposisi bilangan | Menguraikan bilangan cacah sampai 20 menjadi bagian-bagian bilangan yang membentuknya. |
| `KM-MTK-A-K1-B.3-04` | `04` | Menentukan nilai tempat | Mengidentifikasi nilai tempat puluhan dan satuan pada bilangan cacah sampai 20. |
| `KM-MTK-A-K1-B.2-01` | `01` | Membaca bilangan | Mengenali lambang bilangan cacah sampai 20 dan menyebutkan nama bilangannya secara tepat. |
| `KM-MTK-A-K1-B.2-02` | `02` | Menulis bilangan | Menuliskan lambang bilangan cacah sampai 20 berdasarkan nama bilangan yang diberikan. |
| `KM-MTK-A-K1-B.2-03` | `03` | Menghubungkan bilangan dengan banyak benda | Memadankan lambang bilangan cacah sampai 20 dengan banyak benda yang ditampilkan melalui korespondensi satu-satu. |
| `KM-MTK-A-K1-B.4-01` | `01` | Penjumlahan dengan menghitung semua benda | Menentukan hasil penjumlahan sampai 20 dengan menggabungkan dua kumpulan benda dan membilang seluruhnya. |
| `KM-MTK-A-K1-B.4-02` | `02` | Penjumlahan dengan menghitung lanjut | Menentukan hasil penjumlahan sampai 20 dengan memulai dari bilangan pertama dan menghitung maju sebanyak bilangan yang ditambahkan. |
| `KM-MTK-A-K1-B.4-03` | `03` | Penjumlahan dengan komposisi dan dekomposisi | Menentukan hasil penjumlahan sampai 20 dengan menyusun atau menguraikan bilangan menjadi bagian-bagian yang memudahkan penghitungan. |
| `KM-MTK-A-K1-B.5-01` | `01` | Pengurangan dengan mengambil benda | Menentukan hasil pengurangan bilangan cacah sampai 20 dengan mengambil sejumlah benda dari suatu kumpulan dan menghitung benda yang tersisa. |
| `KM-MTK-A-K1-B.5-02` | `02` | Pengurangan dengan menghitung mundur | Menentukan hasil pengurangan bilangan cacah sampai 20 dengan menghitung mundur dari bilangan awal sebanyak bilangan yang dikurangkan. |
| `KM-MTK-A-K1-B.5-03` | `03` | Pengurangan dengan komposisi dan dekomposisi | Menentukan hasil pengurangan bilangan cacah sampai 20 dengan menyusun atau menguraikan bilangan menjadi bagian-bagian yang memudahkan penghitungan. |
| `KM-MTK-A-K1-B.6-01` | `01` | Memecahkan soal cerita penjumlahan | Menyelesaikan soal cerita sederhana yang melibatkan penjumlahan bilangan cacah dengan hasil sampai 20 berdasarkan informasi dalam cerita. |
| `KM-MTK-A-K1-B.6-02` | `02` | Memecahkan soal cerita pengurangan | Menyelesaikan soal cerita sederhana yang melibatkan pengurangan bilangan cacah sampai 20 berdasarkan informasi dalam cerita. |
| `KM-MTK-A-K1-B.7-01` | `01` | Menuliskan kalimat matematika penjumlahan | Mengubah informasi dari soal cerita sederhana menjadi kalimat matematika penjumlahan dua bilangan sampai 20, termasuk menyatakan bilangan yang belum diketahui. |
| `KM-MTK-A-K1-B.7-02` | `02` | Menentukan bilangan yang belum diketahui pada penjumlahan | Menentukan nilai bilangan yang belum diketahui dalam kalimat matematika penjumlahan dua bilangan sampai 20 berdasarkan soal cerita sederhana. |
| `KM-MTK-A-K1-B.7-03` | `03` | Menuliskan kalimat matematika pengurangan | Mengubah informasi dari soal cerita sederhana menjadi kalimat matematika pengurangan dua bilangan sampai 20, termasuk menyatakan bilangan yang belum diketahui. |
| `KM-MTK-A-K1-B.7-04` | `04` | Menentukan bilangan yang belum diketahui pada pengurangan | Menentukan nilai bilangan yang belum diketahui dalam kalimat matematika pengurangan dua bilangan sampai 20 berdasarkan soal cerita sederhana. |
| `KM-MTK-A-K1-B.8-01` | `01` | Menunjukkan setengah dari satu benda | Mengidentifikasi satu dari dua bagian sama besar pada sebuah benda yang dibagi menjadi dua bagian. |
| `KM-MTK-A-K1-B.8-02` | `02` | Menunjukkan setengah dari kumpulan benda | Mengidentifikasi satu dari dua kelompok sama banyak yang diperoleh dengan membagi suatu kumpulan benda. |
| `KM-MTK-A-K1-B.8-03` | `03` | Menunjukkan seperempat dari satu benda | Mengidentifikasi satu dari empat bagian sama besar yang terbentuk melalui pembagian sebuah benda menjadi dua bagian sama besar, kemudian masing-masing bagian dibagi dua kembali. |
| `KM-MTK-A-K1-B.8-04` | `04` | Menunjukkan seperempat dari kumpulan benda | Mengidentifikasi satu dari empat kelompok sama banyak yang terbentuk melalui pembagian kumpulan benda menjadi dua kelompok sama banyak, kemudian setiap kelompok dibagi dua kembali. |
| `KM-MTK-A-K1-A.3-01` | `01` | Mengurutkan benda berdasarkan pola | Menyusun urutan benda berdasarkan pola visual sederhana yang telah ditentukan atau dicontohkan. |
| `KM-MTK-A-K1-A.3-02` | `02` | Mengelompokkan benda berdasarkan pola | Mengelompokkan benda berdasarkan kesamaan ciri atau keteraturan pola visual sederhana yang ditampilkan. |
| `KM-MTK-A-K1-A.3-03` | `03` | Menjelaskan pola benda | Mengidentifikasi dan menjelaskan aturan atau keteraturan pola pada urutan maupun kelompok benda menggunakan bahasa sederhana. |
| `KM-MTK-A-K1-A.1-01` | `01` | Memahami makna tanda sama dengan | Menjelaskan bahwa simbol `=` menunjukkan kedua sisi memiliki nilai yang sama berdasarkan diagram atau gambar. |
| `KM-MTK-A-K1-A.1-02` | `02` | Menjelaskan kesetaraan dalam penjumlahan | Menjelaskan kesamaan nilai kedua sisi pada berbagai bentuk kalimat matematika penjumlahan bilangan cacah sampai 20 menggunakan diagram atau gambar. |
| `KM-MTK-A-K1-A.1-03` | `03` | Menjelaskan kesetaraan dalam pengurangan | Menjelaskan kesamaan nilai kedua sisi pada berbagai bentuk kalimat matematika pengurangan bilangan cacah sampai 20 menggunakan diagram atau gambar. |
| `KM-MTK-A-K1-G.1-01` | `01` | Mengidentifikasi bangun datar | Mengenali dan membedakan bentuk segitiga, persegi, persegi panjang, dan lingkaran berdasarkan gambar yang ditampilkan. |
| `KM-MTK-A-K1-G.1-02` | `02` | Menyebutkan nama bangun datar | Menentukan dan menyebutkan nama bangun datar yang sesuai dengan bentuk benda di lingkungan sekitar yang ditampilkan melalui gambar. |
| `KM-MTK-A-K1-G.1-03` | `03` | Mendeskripsikan ciri bangun datar | Menjelaskan ciri sederhana segitiga, persegi, persegi panjang, dan lingkaran berdasarkan bentuk, sisi, atau sudut yang dapat diamati. |
| `KM-MTK-A-K1-P.1-01` | `01` | Membandingkan panjang secara langsung | Menentukan hubungan panjang atau tinggi antara dua benda yang ditampilkan berdampingan dengan menggunakan istilah lebih panjang, lebih pendek, lebih tinggi, atau sama panjang. |
| `KM-MTK-A-K1-P.1-02` | `02` | Membandingkan panjang secara tidak langsung | Menentukan hubungan panjang atau tinggi antara dua benda berdasarkan perbandingan masing-masing terhadap acuan yang sama, menggunakan istilah lebih panjang, lebih pendek, lebih tinggi, atau sama panjang. |
| `KM-MTK-A-K1-P.2-01` | `01` | Mengukur panjang dengan satuan tidak baku | Menentukan cara mengukur panjang benda menggunakan satuan tidak baku yang berukuran sama, disusun berurutan dari ujung ke ujung tanpa celah atau tumpang tindih, berdasarkan gambar yang ditampilkan. |
| `KM-MTK-A-K1-P.2-02` | `02` | Menentukan hasil pengukuran panjang | Menentukan panjang benda dengan menghitung banyaknya satuan tidak baku yang digunakan pada gambar pengukuran, kemudian menyatakan hasilnya sesuai satuan yang digunakan. |
| `KM-MTK-A-K1-P.3-01` | `01` | Membandingkan berat secara langsung | Menentukan hubungan berat antara dua benda berdasarkan hasil perbandingan langsung yang ditampilkan melalui gambar neraca atau representasi visual lainnya, menggunakan istilah lebih berat, lebih ringan, atau sama berat. |
| `KM-MTK-A-K1-P.3-02` | `02` | Membandingkan berat secara tidak langsung | Menentukan hubungan berat antara dua benda berdasarkan informasi perbandingan masing-masing benda terhadap benda acuan yang sama, menggunakan istilah lebih berat, lebih ringan, atau sama berat. |
| `KM-MTK-A-K2-B.2-01` | `01` | Membaca bilangan | Mengenali lambang bilangan cacah sampai 100 dan menyebutkan nama bilangan yang sesuai dengan lambang tersebut secara tepat. |
| `KM-MTK-A-K2-B.2-02` | `02` | Menulis bilangan | Menyatakan bilangan cacah sampai 100 secara tertulis dalam bentuk lambang bilangan atau nama bilangan yang sesuai dengan informasi bilangan yang diberikan. |
| `KM-MTK-A-K2-B.3-01` | `01` | Komposisi bilangan | Menyusun bilangan cacah sampai 100 dari bagian-bagian bilangan yang membentuknya secara tepat. |
| `KM-MTK-A-K2-B.3-02` | `02` | Dekomposisi bilangan | Menguraikan bilangan cacah sampai 100 menjadi bagian-bagian bilangan yang membentuknya tanpa mengubah nilai bilangan keseluruhan. |
| `KM-MTK-A-K2-B.3-03` | `03` | Menentukan nilai tempat | Mengidentifikasi nilai tempat setiap angka dalam bilangan cacah sampai 100 dan menentukan nilai yang diwakili angka tersebut berdasarkan posisinya secara tepat. |
| `KM-MTK-A-K2-B.10-01` | `01` | Perbandingan bilangan cacah | Menentukan hubungan antara dua bilangan cacah sampai 100 sebagai lebih besar, lebih kecil, atau sama. |
| `KM-MTK-A-K2-B.10-02` | `02` | Pengurutan bilangan cacah | Mengurutkan bilangan cacah sampai 100 dari yang terkecil ke terbesar atau dari yang terbesar ke terkecil. |
| `KM-MTK-A-K2-B.4-01` | `01` | Menentukan hasil penjumlahan | Menentukan hasil penjumlahan dua bilangan cacah dengan hasil sampai 20 yang disajikan dalam kalimat matematika menggunakan simbol penjumlahan dan sama dengan secara tepat. |
| `KM-MTK-A-K2-B.4-02` | `02` | Menentukan bilangan yang belum diketahui pada penjumlahan | Menentukan nilai salah satu bilangan cacah yang belum diketahui dalam kalimat matematika penjumlahan dua bilangan dengan hasil sampai 20 berdasarkan hubungan antara bilangan yang diketahui sehingga kalimat matematika tersebut bernilai benar. |
| `KM-MTK-A-K2-B.5-01` | `01` | Menentukan hasil pengurangan | Menentukan hasil pengurangan dua bilangan cacah dengan bilangan awal sampai 20 yang disajikan dalam kalimat matematika menggunakan simbol pengurangan dan sama dengan secara tepat. |
| `KM-MTK-A-K2-B.5-02` | `02` | Menentukan bilangan yang belum diketahui pada pengurangan | Menentukan nilai salah satu bilangan cacah yang belum diketahui pada posisi bilangan awal atau pengurang dalam kalimat matematika pengurangan dengan bilangan awal sampai 20 berdasarkan hubungan antara bilangan yang diketahui sehingga kalimat matematika tersebut bernilai benar. |
| `KM-MTK-A-K2-B.5-03` | `03` | Menghubungkan pengurangan dengan penjumlahan | Menunjukkan hubungan antara operasi pengurangan dan penjumlahan bilangan cacah sampai 20 sebagai operasi yang saling berkebalikan dengan menghubungkan kalimat matematika pengurangan dan penjumlahan yang bersesuaian secara tepat. |
| `KM-MTK-A-K2-B.6-01` | `01` | Menyelesaikan masalah rutin | Menyelesaikan masalah rutin yang melibatkan penjumlahan dan pengurangan bilangan cacah sampai 20 dengan menerapkan strategi penyelesaian yang telah dikenal sesuai informasi dan hubungan matematika dalam masalah secara tepat. |
| `KM-MTK-A-K2-B.6-02` | `02` | Menyelesaikan masalah nonrutin | Menyelesaikan masalah nonrutin yang melibatkan penjumlahan dan pengurangan bilangan cacah sampai 20 dengan menemukan atau menyesuaikan strategi penyelesaian berdasarkan informasi dan hubungan matematika dalam masalah sehingga diperoleh penyelesaian yang tepat. |
| `KM-MTK-A-K2-B.9-01` | `01` | Menyatakan pecahan melalui gambar | Menyatakan pecahan setengah dan seperempat melalui berbagai representasi gambar satu benda yang dibagi menjadi bagian-bagian sama besar atau kumpulan benda yang dibagi menjadi kelompok-kelompok sama banyak secara tepat. |
| `KM-MTK-A-K2-B.9-02` | `02` | Menuliskan simbol pecahan | Menuliskan simbol pecahan setengah dan seperempat, yaitu ½ dan ¼, secara tepat berdasarkan nama pecahan atau representasi gambar yang diberikan. |
| `KM-MTK-A-K2-B.8-01` | `01` | Menerapkan pecahan pada satu benda utuh | Menyelesaikan masalah sehari-hari yang melibatkan konsep setengah dan seperempat dari satu benda utuh berdasarkan hubungan antara keseluruhan dan bagian-bagian yang sama besar secara tepat. |
| `KM-MTK-A-K2-B.8-02` | `02` | Menerapkan pecahan pada kumpulan benda | Menyelesaikan masalah sehari-hari yang melibatkan konsep setengah dan seperempat dari suatu kumpulan benda berdasarkan hubungan antara jumlah seluruh benda dan kelompok-kelompok yang sama banyak secara tepat. |
| `KM-MTK-A-K2-A.3-01` | `01` | Menyalin pola nonbilangan | Menyalin pola nonbilangan sederhana berupa gambar atau warna dengan menghasilkan kembali urutan unsur pola sesuai contoh yang diberikan secara tepat. |
| `KM-MTK-A-K2-A.3-02` | `02` | Melanjutkan pola nonbilangan | Melanjutkan pola nonbilangan sederhana berupa gambar atau warna dengan menentukan unsur berikutnya berdasarkan keteraturan pola yang diberikan secara tepat. |
| `KM-MTK-A-K2-A.3-03` | `03` | Membuat pola nonbilangan | Membuat pola nonbilangan sederhana menggunakan gambar atau warna dengan menentukan dan menerapkan aturan keteraturan pola secara konsisten. |
| `KM-MTK-A-K2-A.4-01` | `01` | Mendeskripsikan pola berdasarkan atribut benda | Mendeskripsikan aturan keteraturan pola nonbilangan sederhana berdasarkan atribut warna, bentuk, ukuran, atau kombinasi atribut tersebut pada benda menggunakan bahasa atau representasi sederhana secara tepat. |
| `KM-MTK-A-K2-A.4-02` | `02` | Melanjutkan pola berdasarkan atribut benda | Melanjutkan pola nonbilangan sederhana pada benda dengan menerapkan dan menunjukkan kesesuaian unsur berikutnya terhadap aturan keteraturan atribut warna, bentuk, ukuran, atau kombinasi atribut tersebut secara tepat. |
| `KM-MTK-A-K2-G.2-01` | `01` | Mengidentifikasi bangun datar berdasarkan sifatnya | Mengidentifikasi dan membedakan bangun datar sederhana yang mencakup segitiga, segiempat, segi banyak sederhana, dan lingkaran berdasarkan ciri atau sifat geometris yang dimilikinya secara tepat meskipun disajikan dalam variasi ukuran, warna, bentuk, atau orientasi. |
| `KM-MTK-A-K2-G.2-02` | `02` | Mendeskripsikan ciri atau sifat bangun datar | Mendeskripsikan ciri atau sifat geometris bangun datar sederhana yang mencakup segitiga, segiempat, segi banyak sederhana, dan lingkaran berdasarkan bentuk batas, sisi, titik sudut, atau hubungan panjang sisinya menggunakan bahasa atau representasi sederhana secara tepat. |
| `KM-MTK-A-K2-G.2-03` | `03` | Mengelompokkan bangun datar berdasarkan sifatnya | Mengelompokkan berbagai bangun datar sederhana yang mencakup segitiga, segiempat, segi banyak sederhana, dan lingkaran berdasarkan persamaan atau perbedaan ciri atau sifat geometrisnya dengan menerapkan kriteria pengelompokan secara tepat dan konsisten. |
| `KM-MTK-A-K2-G.3-01` | `01` | Komposisi bangun datar | Menyusun dan menggabungkan beberapa bangun datar sederhana berdasarkan kesesuaian bentuk dan posisi bangun pembentuknya sehingga menghasilkan bangun datar lain secara tepat. |
| `KM-MTK-A-K2-G.3-02` | `02` | Dekomposisi bangun datar | Menguraikan suatu bangun datar sederhana menjadi beberapa bangun datar pembentuknya secara tepat sehingga seluruh bagian hasil penguraian dapat disusun kembali menjadi bangun semula. |
| `KM-MTK-A-K2-G.4-01` | `01` | Mengidentifikasi bangun ruang | Mengenali dan membedakan bentuk kubus, balok, kerucut, dan bola berdasarkan representasi bangun ruang atau bentuk benda di lingkungan sekitar yang ditampilkan secara tepat. |
| `KM-MTK-A-K2-G.4-02` | `02` | Menyebutkan nama bangun ruang | Menentukan dan menyebutkan nama bangun ruang kubus, balok, kerucut, atau bola yang sesuai dengan representasi bangun ruang maupun bentuk benda di lingkungan sekitar yang ditampilkan secara tepat. |
| `KM-MTK-A-K2-G.4-03` | `03` | Mendeskripsikan ciri bangun ruang | Mendeskripsikan ciri sederhana kubus, balok, kerucut, dan bola berdasarkan bentuk keseluruhan, bentuk permukaan, serta keberadaan titik sudut atau titik puncak yang dapat diamati pada representasi bangun ruang atau benda di lingkungan sekitar secara tepat. |
| `KM-MTK-A-K2-G.5-01` | `01` | Mengidentifikasi bangun ruang berdasarkan sifatnya | Mengidentifikasi bangun ruang kubus, balok, kerucut, dan bola berdasarkan kesesuaian ciri atau sifat geometris berupa bentuk dan jumlah sisi, rusuk, titik sudut, atau titik puncak yang diketahui secara tepat. |
| `KM-MTK-A-K2-G.5-02` | `02` | Mendeskripsikan sifat geometris bangun ruang | Mendeskripsikan sifat geometris kubus, balok, kerucut, dan bola berdasarkan bentuk, jumlah, serta keberadaan sisi, rusuk, titik sudut, atau titik puncak menggunakan bahasa atau representasi sederhana secara tepat. |
| `KM-MTK-A-K2-G.5-03` | `03` | Mengklasifikasikan bangun ruang berdasarkan sifatnya | Mengklasifikasikan berbagai bangun ruang kubus, balok, kerucut, dan bola berdasarkan persamaan atau perbedaan ciri atau sifat geometrisnya dengan menerapkan kriteria pengelompokan secara tepat dan konsisten. |
| `KM-MTK-A-K2-G.6-01` | `01` | Menjelaskan posisi relatif objek | Menjelaskan posisi suatu objek terhadap objek lainnya sebagai acuan menggunakan hubungan posisi sebelah kanan, kiri, depan, belakang, atas, atau bawah berdasarkan sudut pandang yang jelas secara tepat. |
| `KM-MTK-A-K2-P.4-01` | `01` | Membandingkan durasi waktu | Membandingkan durasi waktu antara dua atau lebih kejadian atau aktivitas berdasarkan pengamatan, representasi, atau informasi lama berlangsungnya kejadian atau aktivitas tersebut menggunakan hubungan lebih lama, lebih singkat, atau sama lama secara tepat. |
| `KM-MTK-A-K2-P.5-01` | `01` | Pengukuran berat dengan satuan tidak baku | Menentukan hasil pengukuran berat benda menggunakan satuan tidak baku. |
| `KM-MTK-A-K2-P.5-02` | `02` | Estimasi panjang benda | Mengestimasi panjang benda menggunakan satuan tidak baku. |
| `KM-MTK-A-K2-P.5-03` | `03` | Estimasi berat benda | Mengestimasi berat benda menggunakan satuan tidak baku. |
| `KM-MTK-A-K2-G.7-01` | `01` | Menggunakan petunjuk perpindahan menuju lokasi tujuan | Menggunakan petunjuk arah, jarak, atau urutan langkah perpindahan dari suatu lokasi awal berdasarkan acuan yang jelas sehingga mencapai lokasi tujuan secara tepat dan efektif sesuai kondisi yang diberikan. |
| `KM-MTK-A-K2-D.1-01` | `01` | Membandingkan dan mengurutkan data berdasarkan banyak benda | Membandingkan jumlah anggota antarkategori, kemudian mengurutkan data beberapa kategori benda berdasarkan jumlah anggota setiap kategori dari yang paling sedikit ke yang paling banyak secara tepat dengan mempertahankan kesesuaian antara kategori dan jumlah bendanya. |
| `KM-MTK-A-K2-D.2-01` | `01` | Menyortir dan mengelompokkan data menjadi paling banyak empat kategori | Menyortir dan mengelompokkan data dari kumpulan benda yang disajikan secara acak menjadi paling banyak empat kategori berdasarkan atribut warna, ukuran, bentuk, sifat, atau kriteria lainnya dengan menerapkan kriteria pengelompokan secara tepat dan konsisten. |
| `KM-MTK-A-K2-D.3-01` | `01` | Penyajian data dengan turus | Menyajikan data dari banyak benda ke dalam turus untuk paling banyak empat kategori. |
| `KM-MTK-A-K2-D.3-02` | `02` | Penyajian data dengan piktogram | Menyajikan data dari banyak benda ke dalam piktogram untuk paling banyak empat kategori. |
```

### 6.2 Indikator — `id_indikator`, kategori kecakapan berpikir, dan `nama_indikator`

Setiap baris berisi `id_indikator`, tab, kategori (I / II / III), tab, lalu `nama_indikator`.

```text
IDR-MTK-A-K1-B.1-KM01-I01	II	Menentukan banyak benda dalam satu kumpulan yang ditampilkan melalui gambar dengan membilang setiap benda tepat satu kali dan menyebutkan jumlah akhirnya secara benar.
IDR-MTK-A-K1-B.1-KM02-I01	II	Menentukan banyak benda dalam satu kumpulan kecil yang ditampilkan melalui gambar secara langsung tanpa menghitung benda satu per satu, serta menyatakan jumlahnya dengan tepat.
IDR-MTK-A-K1-B.1-KM03-I01	II	Membandingkan banyak benda dalam dua kumpulan yang ditampilkan melalui gambar, kemudian menentukan dan menyatakan hubungan jumlah kedua kumpulan secara tepat menggunakan istilah sama banyak, lebih banyak, atau lebih sedikit.
IDR-MTK-A-K1-B.3-KM01-I01	II	Mengurutkan sejumlah bilangan cacah sampai 20 yang disajikan secara acak menjadi urutan dari bilangan terkecil ke terbesar atau dari bilangan terbesar ke terkecil secara tepat.
IDR-MTK-A-K1-B.3-KM02-I01	II	Menentukan bilangan cacah sampai 20 yang terbentuk dari penggabungan bagian-bagian bilangan yang disajikan melalui gambar atau lambang bilangan, kemudian menyatakan bilangan keseluruhannya secara tepat.
IDR-MTK-A-K1-B.3-KM03-I01	II	Menguraikan bilangan cacah sampai 20 yang disajikan melalui gambar atau lambang bilangan menjadi bagian-bagian bilangan yang membentuknya, kemudian menyatakan hasil penguraian secara tepat.
IDR-MTK-A-K1-B.3-KM04-I01	II	Mengidentifikasi angka pada tempat puluhan dan satuan dalam bilangan cacah sampai 20 yang disajikan melalui lambang bilangan atau gambar, kemudian menentukan nilai yang diwakili setiap angka berdasarkan posisi tempatnya secara tepat.
IDR-MTK-A-K1-B.2-KM01-I01	I	Mengenali lambang bilangan cacah sampai 20 yang disajikan secara tertulis, kemudian menyebutkan nama bilangan yang sesuai dengan lambang tersebut secara tepat.
IDR-MTK-A-K1-B.2-KM02-I01	I	Menuliskan lambang bilangan cacah sampai 20 yang sesuai dengan nama bilangan yang diberikan melalui sistem secara tepat.
IDR-MTK-A-K1-B.2-KM03-I01	II	Memadankan lambang bilangan cacah sampai 20 dengan kumpulan benda yang ditampilkan melalui gambar berdasarkan korespondensi satu-satu, kemudian menentukan kecocokan antara lambang bilangan dan banyak benda secara tepat.
IDR-MTK-A-K1-B.4-KM01-I01	II	Menentukan hasil penjumlahan dua bilangan cacah dengan hasil sampai 20 melalui penggabungan dua kumpulan benda yang ditampilkan dalam gambar, kemudian membilang seluruh benda satu per satu dan menyatakan jumlah akhirnya secara tepat.
IDR-MTK-A-K1-B.4-KM02-I01	II	Menentukan hasil penjumlahan dua bilangan cacah dengan hasil sampai 20 melalui strategi menghitung lanjut, yaitu memulai dari bilangan pertama kemudian menghitung maju sebanyak bilangan kedua yang ditambahkan, serta menyatakan hasil akhirnya secara tepat.
IDR-MTK-A-K1-B.4-KM03-I01	II	Menentukan hasil penjumlahan dua bilangan cacah dengan hasil sampai 20 melalui strategi komposisi atau dekomposisi, yaitu menyusun atau menguraikan bilangan menjadi bagian-bagian yang memudahkan penghitungan, kemudian menyatakan hasil penjumlahan secara tepat.
IDR-MTK-A-K1-B.5-KM01-I01	II	Menentukan hasil pengurangan bilangan cacah sampai 20 melalui representasi gambar suatu kumpulan benda, dengan mengidentifikasi sejumlah benda yang diambil dari kumpulan tersebut, kemudian membilang benda yang tersisa satu per satu dan menyatakan hasil pengurangan secara tepat.
IDR-MTK-A-K1-B.5-KM02-I01	II	Menentukan hasil pengurangan dua bilangan cacah dengan bilangan awal sampai 20 melalui strategi menghitung mundur, yaitu memulai dari bilangan awal kemudian menghitung mundur sebanyak bilangan yang dikurangkan, serta menyatakan hasil pengurangan secara tepat.
IDR-MTK-A-K1-B.5-KM03-I01	II	Menentukan hasil pengurangan dua bilangan cacah dengan bilangan awal sampai 20 melalui strategi komposisi atau dekomposisi, yaitu menyusun atau menguraikan bilangan menjadi bagian-bagian yang memudahkan penghitungan, kemudian menyatakan hasil pengurangan secara tepat.
IDR-MTK-A-K1-B.6-KM01-I01	II	Menyelesaikan soal cerita sederhana yang melibatkan penjumlahan dua bilangan cacah dengan hasil sampai 20, dengan mengidentifikasi informasi yang diperlukan dalam cerita, menentukan operasi penjumlahan yang sesuai, kemudian menyatakan hasil penyelesaian secara tepat berdasarkan pertanyaan dalam cerita.
IDR-MTK-A-K1-B.6-KM02-I01	II	Menyelesaikan soal cerita sederhana yang melibatkan pengurangan dua bilangan cacah dengan bilangan awal sampai 20, dengan mengidentifikasi informasi yang diperlukan dalam cerita, menentukan operasi pengurangan yang sesuai, kemudian menyatakan hasil penyelesaian secara tepat berdasarkan pertanyaan dalam cerita.
IDR-MTK-A-K1-B.7-KM01-I01	II	Menuliskan kalimat matematika penjumlahan dua bilangan cacah dengan hasil sampai 20 berdasarkan informasi dalam soal cerita sederhana, dengan menempatkan bilangan yang diketahui, tanda tambah, tanda sama dengan, serta penanda bilangan yang belum diketahui jika ada, secara tepat sesuai hubungan penjumlahan dalam cerita.
IDR-MTK-A-K1-B.7-KM02-I01	II	Menentukan nilai bilangan cacah yang belum diketahui dalam kalimat matematika penjumlahan dua bilangan dengan hasil sampai 20 berdasarkan soal cerita sederhana, baik pada posisi bilangan awal, bilangan penambah, maupun hasil penjumlahan, dengan menggunakan hubungan antara bilangan yang diketahui sehingga kalimat matematika tersebut bernilai benar.
IDR-MTK-A-K1-B.7-KM03-I01	II	Menuliskan kalimat matematika pengurangan dua bilangan cacah dengan bilangan awal sampai 20 berdasarkan informasi dalam soal cerita sederhana, dengan menempatkan bilangan yang diketahui, tanda kurang, tanda sama dengan, serta penanda bilangan yang belum diketahui jika ada, secara tepat sesuai hubungan pengurangan dalam cerita.
IDR-MTK-A-K1-B.7-KM04-I01	II	Menentukan nilai bilangan cacah yang belum diketahui dalam kalimat matematika pengurangan dua bilangan dengan bilangan awal sampai 20 berdasarkan soal cerita sederhana, baik pada posisi bilangan awal, bilangan pengurang, maupun hasil pengurangan, dengan menggunakan hubungan antara bilangan yang diketahui sehingga kalimat matematika tersebut bernilai benar.
IDR-MTK-A-K1-B.8-KM01-I01	I	Mengidentifikasi dan menunjukkan satu bagian yang merupakan setengah dari sebuah benda utuh berdasarkan pembagian benda tersebut menjadi dua bagian sama besar, dengan membedakannya dari pembagian menjadi dua bagian yang tidak sama besar.
IDR-MTK-A-K1-B.8-KM02-I01	I	Mengidentifikasi dan menunjukkan satu kelompok yang merupakan setengah dari suatu kumpulan benda berdasarkan pembagian seluruh benda dalam kumpulan tersebut menjadi dua kelompok sama banyak, dengan membedakannya dari pengelompokan menjadi dua kelompok yang tidak sama banyak.
IDR-MTK-A-K1-B.8-KM03-I01	I	Mengidentifikasi dan menunjukkan satu bagian yang merupakan seperempat dari sebuah benda utuh berdasarkan pembagian benda tersebut menjadi dua bagian sama besar, kemudian masing-masing bagian dibagi dua sama besar kembali sehingga terbentuk empat bagian sama besar, dengan membedakannya dari pembagian menjadi empat bagian yang tidak sama besar.
IDR-MTK-A-K1-B.8-KM04-I01	I	Mengidentifikasi dan menunjukkan satu kelompok yang merupakan seperempat dari suatu kumpulan benda berdasarkan pembagian seluruh benda dalam kumpulan tersebut menjadi dua kelompok sama banyak, kemudian setiap kelompok dibagi dua sama banyak kembali sehingga terbentuk empat kelompok sama banyak, dengan membedakannya dari pengelompokan menjadi empat kelompok yang tidak sama banyak.
IDR-MTK-A-K1-A.3-KM01-I01	II	Menyusun urutan benda atau gambar benda berdasarkan pola visual sederhana yang telah ditentukan atau dicontohkan, dengan menempatkan setiap benda pada posisi yang sesuai dengan keteraturan pola tersebut.
IDR-MTK-A-K1-A.3-KM02-I01	II	Mengelompokkan benda atau gambar benda berdasarkan kesamaan ciri atau keteraturan pola visual sederhana yang ditampilkan, dengan menempatkan setiap benda atau gambar benda pada kelompok yang sesuai dengan dasar pengelompokan tersebut.
IDR-MTK-A-K1-A.3-KM03-I01	III	Mengidentifikasi dan menjelaskan aturan atau keteraturan pola visual sederhana pada urutan maupun kelompok benda atau gambar benda yang ditampilkan, dengan menyampaikan menggunakan bahasa sederhana keteraturan yang mendasari urutan atau pengelompokan tersebut.
IDR-MTK-A-K1-A.1-KM01-I01	III	Mengidentifikasi kesamaan nilai kedua sisi berdasarkan diagram atau gambar dan menjelaskan menggunakan bahasa sederhana bahwa simbol sama dengan (=) menunjukkan kedua sisi memiliki nilai yang sama, dengan membedakannya dari keadaan ketika nilai kedua sisi tidak sama.
IDR-MTK-A-K1-A.1-KM02-I01	III	Mengidentifikasi dan menjelaskan menggunakan bahasa sederhana kesamaan nilai kedua sisi pada berbagai bentuk kalimat matematika penjumlahan bilangan cacah sampai 20 berdasarkan diagram atau gambar, dengan menunjukkan bahwa simbol sama dengan (=) tepat digunakan apabila kedua sisi memiliki nilai yang sama dan tidak tepat digunakan apabila nilai kedua sisi berbeda.
IDR-MTK-A-K1-A.1-KM03-I01	III	Mengidentifikasi dan menjelaskan menggunakan bahasa sederhana kesamaan nilai kedua sisi pada berbagai bentuk kalimat matematika pengurangan bilangan cacah sampai 20 berdasarkan diagram atau gambar, dengan menunjukkan bahwa simbol sama dengan (=) tepat digunakan apabila kedua sisi memiliki nilai yang sama dan tidak tepat digunakan apabila nilai kedua sisi berbeda.
IDR-MTK-A-K1-G.1-KM01-I01	I	Mengenali dan membedakan bentuk segitiga, persegi, persegi panjang, dan lingkaran berdasarkan gambar yang ditampilkan, dengan menunjukkan bentuk bangun datar yang sesuai meskipun terdapat variasi warna, ukuran, posisi, atau arah hadap gambar.
IDR-MTK-A-K1-G.1-KM02-I01	I	Menentukan dan menyebutkan secara mandiri nama bangun datar berupa segitiga, persegi, persegi panjang, atau lingkaran yang sesuai dengan bentuk benda atau bagian benda di lingkungan sekitar berdasarkan gambar yang ditampilkan.
IDR-MTK-A-K1-G.1-KM03-I01	II	Menjelaskan menggunakan bahasa sederhana ciri segitiga, persegi, persegi panjang, dan lingkaran berdasarkan gambar yang ditampilkan, dengan mendeskripsikan secara tepat bentuk, jumlah atau karakteristik sisi, maupun jumlah atau karakteristik sudut yang dapat diamati sesuai dengan ciri yang ditanyakan.
IDR-MTK-A-K1-P.1-KM01-I01	II	Menentukan dan menyatakan secara tepat hubungan panjang atau tinggi antara dua benda yang ditampilkan berdampingan melalui gambar berdasarkan perbandingan langsung, dengan menggunakan istilah lebih panjang, lebih pendek, lebih tinggi, atau sama panjang sesuai dengan hasil perbandingan.
IDR-MTK-A-K1-P.1-KM02-I01	II	Menentukan dan menyatakan secara tepat hubungan panjang atau tinggi antara dua benda berdasarkan hasil perbandingan masing-masing terhadap acuan yang sama melalui gambar yang ditampilkan, dengan menggunakan istilah lebih panjang, lebih pendek, lebih tinggi, atau sama panjang sesuai dengan kesimpulan perbandingan.
IDR-MTK-A-K1-P.2-KM01-I01	II	Menentukan secara tepat cara mengukur panjang benda berdasarkan gambar yang ditampilkan, dengan menggunakan satuan tidak baku yang berukuran sama dan disusun secara berurutan dari ujung ke ujung benda tanpa celah atau tumpang tindih.
IDR-MTK-A-K1-P.2-KM02-I01	II	Menentukan secara tepat panjang benda berdasarkan gambar pengukuran yang ditampilkan dengan menghitung banyaknya satuan tidak baku yang digunakan, kemudian menyatakan hasil pengukuran berupa bilangan dan satuan tidak baku yang sesuai.
IDR-MTK-A-K1-P.3-KM01-I01	II	Menentukan dan menyatakan secara tepat hubungan berat antara dua benda berdasarkan hasil perbandingan langsung yang ditampilkan melalui gambar neraca atau representasi visual lainnya, dengan menggunakan istilah lebih berat, lebih ringan, atau sama berat sesuai dengan hasil perbandingan.
IDR-MTK-A-K1-P.3-KM02-I01	II	Menentukan dan menyatakan secara tepat hubungan berat antara dua benda dengan menghubungkan informasi hasil perbandingan masing-masing benda terhadap benda acuan yang sama, menggunakan istilah lebih berat, lebih ringan, atau sama berat sesuai dengan kesimpulan perbandingan.
IDR-MTK-A-K2-B.2-KM01-I01	I	Mengenali lambang bilangan cacah dari 0 sampai 100 yang disajikan secara tertulis, kemudian menyebutkan secara lisan nama bilangan yang sesuai dengan lambang tersebut secara tepat.
IDR-MTK-A-K2-B.2-KM02-I01	I	Menuliskan lambang bilangan cacah dari 0 sampai 100 yang sesuai dengan nama bilangan atau informasi jumlah benda yang diberikan melalui sistem secara tepat.
IDR-MTK-A-K2-B.2-KM02-I02	I	Menuliskan nama bilangan cacah dari 0 sampai 100 yang sesuai dengan lambang bilangan atau informasi jumlah benda yang diberikan melalui sistem secara tepat.
IDR-MTK-A-K2-B.3-KM01-I01	II	Menentukan bilangan cacah dari 0 sampai 100 yang terbentuk dari penggabungan bagian-bagian bilangan yang disajikan melalui gambar, diagram, atau lambang bilangan, kemudian menyatakan bilangan keseluruhannya secara tepat.
IDR-MTK-A-K2-B.3-KM02-I01	II	Menguraikan bilangan cacah dari 0 sampai 100 yang disajikan melalui gambar, diagram, atau lambang bilangan menjadi bagian-bagian bilangan yang membentuknya, kemudian menyatakan hasil penguraian secara tepat tanpa mengubah nilai bilangan keseluruhan.
IDR-MTK-A-K2-B.3-KM03-I01	II	Mengidentifikasi posisi angka pada tempat satuan, puluhan, atau ratusan dalam bilangan cacah dari 0 sampai 100 yang disajikan melalui lambang bilangan, gambar, atau tabel nilai tempat, kemudian menentukan nilai yang diwakili angka tersebut berdasarkan posisinya secara tepat, dengan nilai tempat ratusan terbatas pada bilangan 100.
IDR-MTK-A-K2-B.10-KM01-I01	II	Menentukan hubungan antara dua bilangan cacah sampai 100 sebagai lebih besar, lebih kecil, atau sama berdasarkan representasi yang diberikan.
IDR-MTK-A-K2-B.10-KM02-I01	II	Mengurutkan bilangan cacah sampai 100 dari yang terkecil ke terbesar atau dari yang terbesar ke terkecil sesuai arah yang diminta.
IDR-MTK-A-K2-B.4-KM01-I01	II	Menentukan dan menyatakan hasil penjumlahan dua bilangan cacah yang diketahui dengan hasil dari 0 sampai 20, berdasarkan kalimat matematika yang menggunakan simbol penjumlahan dan sama dengan, baik dengan posisi hasil di sebelah kiri maupun kanan tanda sama dengan, secara tepat.
IDR-MTK-A-K2-B.4-KM02-I01	II	Menentukan nilai bilangan cacah yang belum diketahui pada posisi bilangan pertama atau kedua dalam kalimat matematika penjumlahan dua bilangan dengan hasil dari 0 sampai 20, berdasarkan hasil penjumlahan dan satu bilangan pembentuk yang diketahui, sehingga kalimat matematika tersebut bernilai benar.
IDR-MTK-A-K2-B.5-KM01-I01	II	Menentukan dan menyatakan hasil pengurangan dua bilangan cacah yang diketahui dengan bilangan awal dari 0 sampai 20 dan pengurang yang tidak melebihi bilangan awal, berdasarkan kalimat matematika yang menggunakan simbol pengurangan dan sama dengan, baik dengan posisi hasil di sebelah kiri maupun kanan tanda sama dengan, secara tepat.
IDR-MTK-A-K2-B.5-KM02-I01	II	Menentukan nilai bilangan cacah yang belum diketahui pada posisi bilangan awal atau pengurang dalam kalimat matematika pengurangan dua bilangan dengan bilangan awal dari 0 sampai 20 dan hasil berupa bilangan cacah, berdasarkan hasil pengurangan dan satu bilangan pembentuk yang diketahui, sehingga kalimat matematika tersebut bernilai benar.
IDR-MTK-A-K2-B.5-KM03-I01	II	Menentukan atau menyatakan kalimat matematika penjumlahan dan pengurangan yang saling bersesuaian berdasarkan kalimat matematika yang diberikan atau representasi hubungan bagian dengan keseluruhan, sehingga menunjukkan hubungan kebalikan kedua operasi pada bilangan cacah dengan hasil penjumlahan atau bilangan awal pengurangan dari 0 sampai 20 secara tepat.
IDR-MTK-A-K2-B.6-KM01-I01	II	Menyelesaikan masalah rutin yang disajikan melalui teks, gambar, diagram, atau kalimat matematika dengan mengidentifikasi informasi yang diperlukan, menentukan dan menerapkan strategi penyelesaian yang telah dikenal sesuai hubungan matematika dalam masalah, kemudian menyatakan penyelesaian secara tepat sesuai pertanyaan, dengan melibatkan penjumlahan bilangan cacah dengan hasil dari 0 sampai 20, pengurangan dengan bilangan awal dari 0 sampai 20 dan hasil berupa bilangan cacah, atau hubungan kedua operasi tersebut.
IDR-MTK-A-K2-B.6-KM02-I01	III	Menyelesaikan masalah nonrutin yang disajikan melalui teks, gambar, diagram, atau kalimat matematika dengan mengidentifikasi informasi yang diperlukan, menelusuri hubungan matematika dalam masalah, menemukan atau menyesuaikan strategi penyelesaian, kemudian menerapkan strategi tersebut dan menyatakan penyelesaian secara tepat sesuai kondisi masalah, dengan melibatkan penjumlahan bilangan cacah dengan hasil dari 0 sampai 20, pengurangan dengan bilangan awal dari 0 sampai 20 dan hasil berupa bilangan cacah, atau hubungan kedua operasi tersebut.
IDR-MTK-A-K2-B.9-KM01-I01	I	Menunjukkan atau menghasilkan representasi gambar setengah dan seperempat dari satu benda utuh berdasarkan pembagian benda tersebut menjadi dua atau empat bagian sama besar, dengan menunjukkan satu bagian yang sesuai dengan pecahan yang dimaksud secara tepat.
IDR-MTK-A-K2-B.9-KM01-I02	I	Menunjukkan atau menghasilkan representasi gambar setengah dan seperempat dari suatu kumpulan benda berdasarkan pembagian seluruh benda dalam kumpulan tersebut menjadi dua atau empat kelompok sama banyak, dengan menunjukkan satu kelompok yang sesuai dengan pecahan yang dimaksud secara tepat.
IDR-MTK-A-K2-B.9-KM02-I01	I	Menuliskan simbol pecahan setengah dan seperempat, yaitu ½ dan ¼, secara tepat berdasarkan nama pecahan yang diberikan atau representasi gambar yang menunjukkan satu dari dua atau empat bagian sama besar pada satu benda utuh maupun satu dari dua atau empat kelompok sama banyak pada suatu kumpulan benda.
IDR-MTK-A-K2-B.8-KM01-I01	II	Menyelesaikan masalah sehari-hari yang disajikan melalui teks, gambar, diagram, atau simbol pecahan dengan menerapkan konsep setengah atau seperempat dari satu benda utuh berdasarkan hubungan antara keseluruhan dan dua atau empat bagian sama besar, kemudian menyatakan penyelesaian yang tepat sesuai kondisi masalah.
IDR-MTK-A-K2-B.8-KM02-I01	II	Menyelesaikan masalah sehari-hari yang disajikan melalui teks, gambar, diagram, atau simbol pecahan dengan menerapkan konsep setengah atau seperempat dari suatu kumpulan benda berdasarkan hubungan antara jumlah seluruh benda dan dua atau empat kelompok sama banyak, kemudian menyatakan penyelesaian yang tepat sesuai jumlah benda dan kondisi masalah.
IDR-MTK-A-K2-A.3-KM01-I01	II	Menghasilkan kembali urutan pola nonbilangan sederhana yang diberikan melalui contoh gambar atau warna, baik berupa pola berulang maupun pola visual bertumbuh sederhana, dengan menghasilkan unsur dan urutan yang sesuai dengan contoh secara tepat.
IDR-MTK-A-K2-A.3-KM02-I01	II	Menentukan dan menyatakan satu atau beberapa unsur berikutnya dari pola nonbilangan sederhana yang disajikan melalui gambar atau warna, baik berupa pola berulang maupun pola visual bertumbuh sederhana, berdasarkan keteraturan sebagian urutan pola yang diberikan secara tepat.
IDR-MTK-A-K2-A.3-KM03-I01	III	Menentukan dan menerapkan aturan keteraturan secara konsisten untuk menghasilkan pola nonbilangan sederhana menggunakan gambar atau warna, baik berupa pola berulang maupun pola visual bertumbuh sederhana, berdasarkan unsur yang tersedia atau ketentuan tugas sehingga pola yang dihasilkan menunjukkan keteraturan yang sesuai.
IDR-MTK-A-K2-A.4-KM01-I01	III	Mendeskripsikan aturan keteraturan pola nonbilangan sederhana pada susunan benda atau gambar benda berdasarkan atribut warna, bentuk, ukuran, atau kombinasi atribut tersebut, baik pada pola berulang maupun perubahan atribut sederhana, menggunakan bahasa atau representasi sederhana yang memperlihatkan keteraturan antarunsur secara tepat.
IDR-MTK-A-K2-A.4-KM02-I01	II	Menentukan dan menyatakan satu atau beberapa unsur berikutnya dari pola nonbilangan sederhana pada susunan benda atau gambar benda dengan menerapkan aturan keteraturan atribut warna, bentuk, ukuran, atau kombinasi atribut tersebut, baik pada pola berulang maupun perubahan atribut sederhana, serta menunjukkan kesesuaian kelanjutan tersebut terhadap aturan atribut melalui bahasa atau representasi sederhana secara tepat.
IDR-MTK-A-K2-G.2-KM01-I01	II	Menentukan dan membedakan bangun atau jenis bangun datar sederhana yang mencakup segitiga, segiempat, segi banyak sederhana, dan lingkaran berdasarkan gambar bangun, gambar bentuk benda sehari-hari, atau informasi ciri geometris dengan memperhatikan bentuk batas, sisi, titik sudut, atau hubungan panjang sisi yang relevan, secara tepat meskipun terdapat variasi warna, ukuran, orientasi, atau proporsi yang tidak mengubah jenis bangun.
IDR-MTK-A-K2-G.2-KM02-I01	II	Mengamati dan mendeskripsikan ciri atau sifat geometris bangun datar sederhana yang mencakup segitiga, segiempat, segi banyak sederhana, dan lingkaran berdasarkan gambar bangun atau gambar bentuk benda sehari-hari, dengan menyatakan bentuk batas, jumlah atau karakteristik sisi, jumlah titik sudut, atau hubungan panjang sisi yang relevan menggunakan bahasa atau representasi sederhana secara tepat meskipun terdapat variasi warna, ukuran, orientasi, atau proporsi yang tidak mengubah sifat yang dideskripsikan.
IDR-MTK-A-K2-G.2-KM03-I01	II	Mengelompokkan kumpulan bangun datar sederhana yang mencakup segitiga, segiempat, segi banyak sederhana, dan lingkaran berdasarkan persamaan atau perbedaan bentuk batas, jumlah atau karakteristik sisi, jumlah titik sudut, atau hubungan panjang sisi yang relevan, dengan menerapkan kriteria pengelompokan yang diberikan atau ditentukan berdasarkan informasi yang tersedia secara tepat dan konsisten sehingga setiap bangun ditempatkan pada kelompok yang sesuai meskipun terdapat variasi warna, ukuran, orientasi, atau proporsi yang tidak mengubah sifat yang menjadi dasar pengelompokan.
IDR-MTK-A-K2-G.3-KM01-I01	III	Menyusun dan menggabungkan beberapa bangun datar sederhana yang disajikan melalui gambar, diagram, atau keping bangun digital dengan menentukan kesesuaian bentuk, ukuran, dan posisi bangun pembentuknya, berdasarkan bangun pembentuk yang tersedia atau bentuk bangun sasaran yang diberikan, sehingga menghasilkan bangun datar lain secara tepat sesuai kondisi tugas.
IDR-MTK-A-K2-G.3-KM02-I01	II	Menguraikan suatu bangun datar sederhana yang disajikan melalui gambar, diagram, atau keping bangun digital menjadi beberapa bangun datar pembentuk dengan menentukan pembagian yang sesuai, sehingga seluruh bagian hasil penguraian mencakup bangun awal tanpa celah atau tumpang tindih pada bagian dalamnya dan dapat disusun kembali menjadi bangun semula secara tepat sesuai kondisi tugas.
IDR-MTK-A-K2-G.4-KM01-I01	I	Mengenali dan membedakan bentuk keseluruhan bangun ruang kubus, balok, kerucut, dan bola yang disajikan melalui representasi bangun ruang atau gambar benda sehari-hari dengan menunjukkan bangun atau benda yang sesuai berdasarkan kesesuaian bentuknya secara tepat meskipun terdapat variasi warna, ukuran, orientasi, atau sudut pandang yang tidak mengubah jenis bangun.
IDR-MTK-A-K2-G.4-KM02-I01	I	Menentukan dan menyebutkan secara mandiri nama bangun ruang berupa kubus, balok, kerucut, atau bola yang sesuai dengan bentuk keseluruhan bangun ruang atau benda sehari-hari yang ditampilkan melalui representasi bangun ruang atau gambar benda, secara lisan atau melalui respons lain yang menunjukkan penguasaan nama geometris secara tepat meskipun terdapat variasi warna, ukuran, orientasi, atau sudut pandang yang tidak mengubah jenis bangun.
IDR-MTK-A-K2-G.4-KM03-I01	II	Mengamati dan mendeskripsikan ciri sederhana bangun ruang kubus, balok, kerucut, dan bola yang disajikan melalui representasi bangun ruang atau gambar benda sehari-hari, dengan menyatakan bentuk keseluruhan, karakteristik permukaan datar atau lengkung, bentuk permukaan yang relevan, serta keberadaan atau ketiadaan titik sudut atau titik puncak yang dapat diamati menggunakan bahasa atau representasi sederhana secara tepat sesuai ciri yang diminta.
IDR-MTK-A-K2-G.5-KM01-I01	II	Menentukan dan menunjukkan satu atau beberapa bangun ruang berupa kubus, balok, kerucut, atau bola yang memenuhi informasi satu atau beberapa ciri atau sifat geometris yang diberikan melalui bahasa, gambar, diagram, atau representasi sederhana, berdasarkan bentuk, jumlah, atau keberadaan sisi datar, permukaan lengkung, rusuk, titik sudut, atau titik puncak secara tepat sesuai kondisi tugas.
IDR-MTK-A-K2-G.5-KM02-I01	II	Mengamati, menentukan, dan mendeskripsikan sifat geometris bangun ruang kubus, balok, kerucut, dan bola yang disajikan melalui gambar, diagram, atau representasi bangun ruang dengan menyatakan bentuk, jumlah, atau keberadaan sisi datar, permukaan lengkung, rusuk lurus atau lengkung, titik sudut, atau titik puncak menggunakan bahasa, bilangan, atau representasi sederhana secara tepat sesuai unsur geometris dan aspek sifat yang diminta.
IDR-MTK-A-K2-G.5-KM03-I01	II	Mengklasifikasikan kumpulan bangun ruang berupa kubus, balok, kerucut, dan bola yang disajikan melalui gambar, diagram, representasi bangun ruang, atau gambar benda sehari-hari berdasarkan persamaan atau perbedaan bentuk, jumlah, atau keberadaan sisi datar, permukaan lengkung, rusuk, titik sudut, titik puncak, atau sifat geometris sederhana lainnya yang relevan, dengan menerapkan kriteria pengelompokan yang diberikan atau ditentukan berdasarkan informasi yang tersedia secara tepat dan konsisten sehingga setiap bangun ditempatkan pada kelompok yang sesuai dengan kondisi tugas.
IDR-MTK-A-K2-G.6-KM01-I01	II	Mengamati, menentukan, dan menjelaskan posisi suatu objek terhadap objek lainnya sebagai acuan dalam susunan dua atau lebih objek yang disajikan melalui gambar dua dimensi, ilustrasi tiga dimensi, atau deskripsi situasi sederhana, dengan menyatakan hubungan posisi sebelah kanan, kiri, depan, belakang, atas, atau bawah menggunakan bahasa atau representasi sederhana secara tepat berdasarkan objek acuan dan sudut pandang yang jelas sesuai kondisi tugas.
IDR-MTK-A-K2-P.4-KM01-I01	II	Mengamati dan membandingkan lama berlangsungnya dua atau lebih kejadian atau aktivitas sehari-hari berdasarkan pengamatan yang disajikan, gambar, diagram, deskripsi situasi, atau informasi durasi dengan rentang waktu atau satuan yang setara, dengan menentukan dan menyatakan hubungan lebih lama, lebih singkat, atau sama lama, termasuk menentukan kejadian atau aktivitas yang berlangsung paling lama atau paling singkat apabila relevan, menggunakan bahasa atau representasi sederhana secara tepat sesuai informasi yang tersedia.
IDR-MTK-A-K2-P.5-KM01-I01	I	Menentukan hasil pengukuran berat benda menggunakan satuan tidak baku yang disediakan atau ditampilkan.
IDR-MTK-A-K2-P.5-KM02-I01	II	Mengestimasi panjang benda menggunakan satuan tidak baku berdasarkan acuan atau representasi yang diberikan.
IDR-MTK-A-K2-P.5-KM03-I01	II	Mengestimasi berat benda menggunakan satuan tidak baku berdasarkan acuan atau representasi yang diberikan.
IDR-MTK-A-K2-G.7-KM01-I01	II	Memahami dan menggunakan petunjuk arah, jarak sederhana yang diberikan, atau urutan satu atau beberapa langkah perpindahan dari lokasi awal yang disajikan melalui gambar, denah sederhana, diagram, petak, atau deskripsi situasi, dengan menerapkan petunjuk berdasarkan acuan arah atau arah hadap yang jelas secara tepat dan berurutan sehingga menghasilkan perpindahan, rute, atau lokasi akhir yang sesuai serta mencapai lokasi tujuan secara efektif berdasarkan kondisi tugas.
IDR-MTK-A-K2-D.1-KM01-I01	II	Menentukan dan membandingkan banyak benda pada setiap kategori dalam data yang terdiri atas dua sampai empat kategori yang disajikan melalui gambar kumpulan benda, informasi jumlah, turus, atau piktogram sederhana, kemudian mengurutkan kategori berdasarkan jumlah anggotanya dari yang paling sedikit ke yang paling banyak secara tepat dengan mempertahankan kesesuaian antara kategori dan jumlah bendanya, termasuk apabila terdapat kategori dengan jumlah anggota yang sama.
IDR-MTK-A-K2-D.2-KM01-I01	II	Menyortir dan mengelompokkan data dari kumpulan benda yang disajikan secara acak melalui gambar benda, simbol visual, atau informasi sederhana menjadi paling banyak empat kategori berdasarkan atribut warna, ukuran, bentuk, sifat, atau kriteria lainnya yang relevan, dengan menerapkan kriteria pengelompokan yang diberikan atau ditentukan berdasarkan informasi yang tersedia secara tepat dan konsisten sehingga seluruh benda ditempatkan pada kategori yang sesuai tanpa ada benda yang terlewat atau ditempatkan lebih dari satu kali dalam satu pengelompokan.
IDR-MTK-A-K2-D.3-KM01-I01	III	Menyajikan data dari banyak benda ke dalam turus untuk paling banyak empat kategori dengan mempertahankan kesesuaian antara kategori dan jumlah benda.
IDR-MTK-A-K2-D.3-KM02-I01	III	Menyajikan data dari banyak benda ke dalam piktogram untuk paling banyak empat kategori dengan mempertahankan kesesuaian antara kategori dan jumlah benda.
```

### 6.3 Catatan status

- Salinan pada bagian ini mencakup seluruh 85 KM dan 87 indikator yang berlaku.
- Rumusan indikator adalah rumusan lengkap yang berlaku; tidak disederhanakan menjadi label singkat.
- Jika terdapat perbedaan antara ringkasan pada bagian awal berkas ini dan blok verbatim, blok verbatim menjadi acuan.

## 7. Riwayat revisi

### 28 November 2026 — hasil audit ketertelusuran CP → ATP → TP → KM → Indikator

Revisi berikut **menyentuh rumusan TP dan KM** dan karena itu belum berlaku final sampai diratifikasi pihak berwenang (bagian 4 aturan 8). Rumusan CP tidak diubah sama sekali, karena CP adalah rumusan resmi pemerintah.

| No | Tingkat | Perubahan | Alasan |
|---|---|---|---|
| 1 | CP | Ditambahkan tabel pemetaan CP → TP beserta definisi huruf kode TP (`B`/`A`/`P`/`G`/`D`) pada bagian 3.1 | Sambungan TP → CP sebelumnya hanya tersirat lewat konvensi huruf yang tidak pernah didefinisikan, padahal bagian 4 aturan 7 menuntut identitas CP konsisten di seluruh rantai |
| 2 | CP | Ditambahkan 5 catatan verifikasi pemetaan (`B.7`, `G.7`, elemen 1.5, kode `A.2`, istilah estimasi) | Keempat hal itu menyimpang dari rumusan CP tetapi tidak dapat diperbaiki dengan mengubah CP; deviasinya dibuat eksplisit agar dapat diaudit |
| 3 | TP | `D.1` — "Mengurutkan data…" menjadi "**Membandingkan dan** mengurutkan data…" | CP 1.5 mencantumkan "membandingkan", tetapi kompetensi itu hilang di TP dan KM lalu muncul kembali di indikator — melanggar bagian 3.5 |
| 4 | TP | `D.2` — "menjadi empat kategori" menjadi "menjadi **paling banyak** empat kategori" | CP 1.5 menyatakan "sampai empat kategori"; TP sebelumnya menuntut tepat empat |
| 5 | KM | `K2-D.1-01` — ditambahkan langkah membandingkan sebelum mengurutkan | Mengikuti perubahan TP `D.1` agar indikatornya kembali tercakup |
| 6 | KM | `K2-D.2-01` — "menjadi paling banyak empat kategori" | Mengikuti perubahan TP `D.2` |
| 7 | KM | `K2-B.10-01`, `K2-B.10-02`, `K2-P.5-01`, `K2-P.5-02`, `K2-P.5-03`, `K2-D.3-01`, `K2-D.3-02` — `nama_km` diperpendek dan `isi_km` dijadikan operasional | Pada tujuh baris ini `isi_km` hanya mengulang `nama_km` sehingga tidak memuat rumusan apa pun. `isi_km` baru diturunkan dari indikator yang berlaku dengan klausa stimulus dilepas, sehingga indikator tetap mencakup KM dan tetap lebih spesifik |
| 8 | KM | `K2-G.2-01/02/03` — cakupan bangun datar disebutkan eksplisit (segitiga, segiempat, segi banyak sederhana, lingkaran) | Pada Kelas 1 cakupan bangun dipatok di tingkat KM (`K1-G.1`), sedangkan pada Kelas 2 sebelumnya baru muncul di tingkat indikator |
| 9 | KM | `K2-B.9-02` — notasi pecahan ditulis ulang dari bentuk LaTeX menjadi karakter `½` dan `¼` | Notasi LaTeX tidak dirender di dalam blok `text` dan tidak seragam dengan indikatornya |
| 10 | Indikator | `K2-D.2-KM01-I01` — "menjadi paling banyak empat kategori" | Mengikuti perubahan TP dan KM `D.2` |
| 11 | Indikator | `K2-P.5-KM02-I01`, `K2-P.5-KM03-I01` — "Memperkirakan" menjadi "Mengestimasi" | Satu kompetensi sebelumnya memakai tiga istilah berbeda sepanjang rantai CP → TP → KM → indikator |
| 12 | Struktur | Format identitas soal dipindahkan dari bagian 3.5 (Indikator) ke bagian 3.7 (Jenis Soal) | Soal adalah tingkat tersendiri dalam hierarki, tetapi format identitasnya terselip di bagian milik tingkat di atasnya |
| 13 | Struktur | Lampiran 6.1 diberi legenda kolom, dan 41 baris KM Kelas 1 diseragamkan ke format 4 kolom seperti Kelas 2 | Lampiran memuat dua format kolom berbeda dalam satu blok, dan penanda `**` tampil sebagai karakter mentah di dalam blok `text` |

### 28 November 2026 — koreksi konseptual: pemilik stimulus

| No | Berkas | Perubahan | Alasan |
|---|---|---|---|
| 14 | hierarki | Bagian 1 — stimulus ditetapkan sebagai **atribut soal**, sejajar dengan metode penilaian dan panduan orang tua; dinyatakan bahwa indikator tidak memiliki stimulus dan hanya menentukan jenisnya | Dokumen sebelumnya memperlakukan stimulus sebagai milik indikator, sehingga tidak terlihat bahwa setiap soal menyajikan stimulusnya sendiri |
| 15 | hierarki | Bagian 3.5 — ditambahkan bahwa rumusan indikator menentukan jenis stimulus dan metode penilaian soal, bukan memilikinya | Menutup celah tafsir di tingkat indikator |
| 16 | hierarki | Bagian 3.7 aturan anti-duplikasi butir 3 — variasi antarsoal dinyatakan terletak pada stimulus masing-masing soal | Menjelaskan mengapa stimulus wajib berbeda antarsoal padahal jenisnya sama |
| 17 | audit | Judul, sifat berkas, bagian 1, 2, 3, 4, dan 5 direformulasi: kesimpulan berpindah dari "87 indikator membutuhkan stimulus" ke "3.480 soal wajib menyajikan stimulus"; kepala tabel menjadi "Jenis Stimulus Soal" dan "Mensyaratkan stimulus" | Premis berkas semula menempatkan stimulus sebagai properti indikator |
| 18 | spesifikasi | Bagian 1 — gambar dinyatakan sebagai stimulus milik satu soal, dan spesifikasi dinyatakan sebagai template yang mengikat 40 soal, bukan deskripsi satu gambar | Frasa lama "satu set gambar per indikator (bukan per soal)" menyiratkan stimulus milik indikator |

| 19 | audit | Berkas `audit_stimulus_indikator.md` diganti nama menjadi **`audit_stimulus_soal.md`**, dan 8 rujukan di tiga berkas lain diperbarui | Nama berkas lama menyatakan "stimulus indikator", bertentangan dengan prinsip bahwa stimulus adalah atribut soal |

| 20 | spesifikasi | Judul, sifat berkas, bagian 1, 1.1, 1.2, 2, dan 3 direformulasi: gambar **beserta spesifikasinya** dinyatakan atribut soal; tiap baris dinyatakan sebagai batas yang mengikat 40 soal, bukan deskripsi satu gambar; dinyatakan bahwa spesifikasi final ditetapkan per soal saat soal disusun | Berkas sebelumnya menempatkan spesifikasi gambar sebagai milik indikator |
| 21 | spesifikasi | Berkas `spesifikasi_gambar_indikator.md` diganti nama menjadi **`spesifikasi_gambar_soal.md`**; 6 rujukan di tiga berkas markdown, 1 di `soal_generator/generator.py`, dan 720 di 18 berkas `soal/*.json` diperbarui | Nama berkas lama menyatakan "gambar indikator", bertentangan dengan prinsip bahwa gambar adalah atribut soal |

| 22 | audit + config | `IDR-MTK-A-K2-B.6-KM02-I01` — metode penilaian dikoreksi dari **Otomatis** menjadi **Orang tua** di `audit_stimulus_soal.md` dan `soal_generator/config.json`; rekap ikut diperbarui menjadi Otomatis 66 (75,9%) dan Orang tua 21 (24,1%), termasuk tabel di `keputusan_arsitektur.md` §1 | Soal indikator ini meminta anak **menuliskan** kalimat matematika dan dinilai dengan rubrik, tanpa pilihan jawaban. Menurut definisi pada audit bagian 3.3, output berupa tulisan tangan termasuk metode Orang tua. Kategori kecakapan berpikirnya juga III |

Koreksi ini tidak mengubah satu pun rumusan CP, TP, KM, atau indikator, dan tidak mengubah angka rekapitulasi mana pun; yang berubah adalah pernyataan tentang **tingkat mana yang memiliki stimulus**.

### 28 November 2026 — skema awalan identitas dan jaminan keunikan global

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 23 | semua | Awalan id indikator diganti dari `IND-` menjadi **`IDR-`**: 265 rujukan di 4 dokumen, 87 kunci `config.json`, 348 kunci `registry.json`, 87 `indikator_id` dalam data, 89 nama berkas (87 JSON + 2 HTML), dan isi 2 berkas HTML | `IND` berisiko bertabrakan bila suatu saat dipakai sebagai kode mata pelajaran; `IDR` membebaskan kode itu |
| 24 | generator + data | Awalan id soal menjadi **`SOA-`** sesuai format pada bagian 3.7. Ditambahkan satu fungsi `soal_id()` di `soal_generator/generator.py`, dan 36 titik pembentukan id dialihkan ke sana | Sebelumnya id soal mewarisi awalan indikator, sehingga 3.480 id soal berawalan `IND-` dan bertentangan dengan format yang didokumentasikan. Kini awalan punya satu sumber tunggal |
| 25 | generator + data | Ditambahkan fungsi `seed_base()`; 35 titik seed pengacak dipangkalkan pada jalur identitas **tanpa** awalan tingkat (`reg_key` dikecualikan karena ia kunci identitas, bukan seed) | Seed sebelumnya memuat id indikator utuh, sehingga pergantian awalan mengubah pilihan kombinasi parameter dan **mengubah isi 3.381 soal**. Sesudah perubahan ini, isi soal tidak lagi terpengaruh perubahan skema awalan id. Isi soal berubah satu kali pada revisi ini, lalu stabil |
| 26 | hierarki | Ditambahkan bagian **3.9 Awalan identitas dan jaminan keunikan global** (glosarium keempat awalan, jaminan keunikan, dan tiga syarat yang wajib dijaga) serta **aturan 9, 10, dan 11** pada bagian 4 | Arti awalan `IDR`/`SOA` tidak pernah tertulis, dan keunikan global belum pernah dinyatakan sebagai jaminan beserta syaratnya. Keunikan diuji pada simulasi 6 mapel × 3 fase × 2 kelas: 720 id indikator dan 28.800 id soal, nol duplikat, nol irisan |
| 27 | hierarki | Ditambahkan **format identitas ATP** (§3.2) dan **format identitas TP** (§3.3); glosarium §3.9 diperluas dari 4 awalan menjadi **6 awalan** (`CP-`, `ATP-`, `TP-`, `KM-`, `IDR-`, `SOA-`) lengkap dengan segmen; jaminan keunikan global diperluas ke seluruh enam tingkat; catatan §3.9 dikoreksi — pembeda jenis entitas adalah **awalan**, bukan jumlah segmen; aturan 10 diperbarui menambahkan `CP`, `ATP`, `TP` ke daftar kata terpesan | Dua dari enam tingkat — ATP dan TP — sama sekali tidak mempunyai format identitas. Tanpa format itu, kode TP bare (misal `B.2`) tidak ambigu hanya di dalam satu mapel-fase-kelas; tujuh kode dipakai ulang di Kelas 1 dan Kelas 2 dengan isi berbeda. Format `TP-{mapel}-{fase}-K{kelas}-{kode_tp}` menjamin id TP unik secara global. Keunikan diuji pada simulasi 6 mapel × 3 fase × 2 kelas: 36 ATP, 180 TP — nol duplikat |

**Belum diselesaikan dan masih menunggu keputusan:** urutan ATP Kelas 1 menempatkan `B.3` (urutan, komposisi, dekomposisi, nilai tempat sampai 20) pada posisi 2, sebelum `B.2` (membaca dan menulis bilangan sampai 20) pada posisi 3. Bagian 3.2 melisensikan urutan kode TP yang tidak naik secara numerik, sehingga ini sah secara aturan, tetapi perlu dipastikan memang dikehendaki secara pedagogis.

### 28 November 2026 — audit generator soal dan perbaikannya

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 28 | generator + data | `build_bangun_berlabel` kini menuliskan `orientasi` ke soal dan ke deskripsi gambar | Varian ke-3 pada kombinasi parameter di-unpack lalu dibuang, sehingga sepuluh kombinasi berbeda runtuh menjadi satu soal yang sama. Akibatnya **63 soal identik di dalam jenis yang sama** pada `G.1-KM03` dan `G.2-KM02`, melanggar aturan anti-duplikasi bagian 3.7. Sesudah perbaikan: nol |
| 29 | generator + data | `build_sortir_atribut` ditulis ulang dan `space_sortir` memisahkan kategori dari benda konteks; kelompok dijaga minimal tiga | Pertanyaan menanyakan benda tetapi pilihan berisi nama kelompok, sehingga soal tidak terjawab; benda konteks ikut terbaca sebagai kategori ("Kelompok bola"); dan **42 soal hanya berpilihan dua**, bukan a/b/c seperti definisi metode Otomatis |
| 30 | generator + data | `atribut_lanjut` dialihkan dari `space_sortir`/`build_sortir_atribut` ke `space_pola`/`build_pola_visual` | Indikator `A.4-KM02` berbunyi "menentukan unsur **berikutnya** dari pola", dan `spesifikasi_gambar_soal.md` sudah menuliskan "Deret benda berpola 4–6 elemen + 1–2 kotak kosong di akhir". Generator justru menghasilkan soal pengelompokan. Dokumen yang benar, generator yang menyimpang |
| 31 | generator + data | `space_pola` menghormati parameter `atribut` melalui tabel `_ATRIBUT_POOL` yang baru | Indikator `A.4-KM01` dan `A.4-KM02` memberi atribut bentuk, ukuran, atau campuran, tetapi ruang parameter selalu memakai warna |
| 32 | generator + data | `tambah_penjelasan` memisahkan PGT (menerima `penjelasan_konsep`) dari PYN (menerima `penerapan_nyata`) | Bagian 3.7 menetapkan PGT didahului penjelasan konsep dan PYN menerima perluasan sesudahnya, dan docstring kedua fungsi penghasilnya sudah menyatakan pembagian itu. Kenyataannya kedua jenis menerima kedua field dari fungsi yang sama, sehingga **683 dari 870 pasangan bernomor sama berisi penjelasan identik**. Sesudah perbaikan: nol |
| 33 | generator | Catatan anti-duplikasi di registry selalu direset per indikator, tidak lagi hanya saat `--force` | Registry menyimpan seluruh kombinasi terpakai, sedangkan keempat puluh soal satu indikator selalu dibentuk ulang sekaligus. Menjalankan `generate_all.py` tanpa `--force` sesudah satu berkas hilang menghasilkan **19 pasangan indikator-jenis tanpa soal sama sekali** dan 13 pasangan berisi 1–9 soal. Diuji ulang sesudah perbaikan: berkas yang dihapus dibentuk kembali identik |
| 34 | generator + data | `save_soal_json` menuliskan `metode_penilaian` pada tiap berkas soal | Bagian 1 menetapkan metode penilaian sebagai salah satu dari tiga atribut soal, tetapi field `penilaian` di `config.json` tidak pernah dibaca generator dan tidak pernah sampai ke data. Metode hanya tersirat dari ada atau tidaknya `pilihan` dan `rubrik` |
| 35 | generator | `save_registry` mengurutkan kunci dan isinya | Seluruh 348 daftar berubah urutan setiap kali generator dijalankan karena dibentuk dari himpunan, sehingga `registry.json` selalu tampak berubah walau isinya sama |
| 36 | generator + data | Lima masukan yang diterima lalu dibuang kini dipakai: `teks` (kalimat matematika) di `build_dua_kumpulan_operasi`, `nama_fraksi` di `build_teks_pecahan`, `panjang` di `build_pola_lengkap`, `variasi` di `build_nama_bilangan`, dan docstring salah tempat di `make_pilihan_angka` dibetulkan | `nama_fraksi` paling berdampak: TP `B.8` justru tentang istilah "setengah" dan "seperempat", tetapi istilah itu dihitung lalu dibuang sehingga tidak pernah muncul di soal cerita. `variasi: lambang_ke_nama` pada `B.2-KM02-I02` juga tidak pernah dihormati, sehingga arah bacanya terbalik |
| 37 | spesifikasi | Baris `A.1-KM01`, `A.1-KM02`, dan `A.1-KM03` pada `spesifikasi_gambar_soal.md` diubah dari mewajibkan neraca selalu seimbang menjadi menetapkan kedudukan lengan **mengikuti soal**: horizontal bila kedua nilai sama, miring bila berbeda | Spesifikasi lama berbunyi "Neraca harus tampak seimbang (lengan horizontal, bukan miring)", sedangkan 24 dari 40 soal `A.1-KM01` bergambar neraca miring. Neraca miring justru diperlukan untuk mengajarkan makna tanda `=`: anak harus melihat keadaan tidak setara untuk mengenali keadaan setara. Data terbukti konsisten — seimbang tepat ketika nilai kiri sama dengan nilai kanan, nol pelanggaran — sehingga spesifikasinya yang dikoreksi, bukan datanya |

Seluruh 3.480 soal dibentuk ulang sesudah perbaikan 28–36. Determinisme diuji kembali: 87 dari 87 indikator menghasilkan isi yang identik pada pembentukan berulang. Isi soal untuk jenis DIA dan CU pada indikator yang tidak disasar tetap identik bita per bita, dan PGT serta PYN hanya berbeda pada field yang sengaja dipindahkan.

**Belum diselesaikan dan masih menunggu keputusan:**

1. `build_pengukuran` menerima `soal_type` lalu membuangnya, sehingga enam indikator pengukuran memakai satu pertanyaan yang sama, "Berapa panjang {benda} dalam satuan {satuan}?". Hanya `P.2-KM02` yang memang menanyakan itu. `P.5-KM01` dan `P.5-KM03` berbunyi **berat**, `P.5-KM02` dan `P.5-KM03` meminta **estimasi**, dan `P.2-KM01` meminta **cara mengukur**, sedangkan `P.1-KM02` meminta perbandingan dua benda terhadap acuan yang sama. Terdampak 200 soal pada 5 indikator.
2. `space_neraca_miring`, `space_dua_neraca`, dan `space_simpel` mengabaikan `jenis_params`, sehingga keempat jenis soal memakai ruang parameter yang sama dan CU tidak lebih kompleks daripada DIA seperti disyaratkan bagian 3.7.
3. Sisa 109 soal berisi duplikat, 38 di antaranya karena `config.json` memberi `G.1-KM03` (Kelas 1) dan `G.2-KM02` (Kelas 2) parameter DIA, PGT, dan PYN yang identik.
4. Kategori kecakapan berpikir (17 Kategori I, 60 Kategori II, 10 Kategori III) hanya tercatat di `audit_stimulus_soal.md`, tidak ada di `config.json` maupun di data soal, sehingga data tidak dapat diperiksa atau disaring per kategori.
5. Tujuh ratus dua puluh soal pada 18 indikator Kelas 2 masih berupa rangka dengan catatan "TODO: implementasi konten lengkap".
6. Dua berkas HTML di `soal/` memuat salinan data soalnya sendiri yang sudah usang sejak sebelum audit ini — `IDR-MTK-A-K1-B.1-KM01-I01-futuristik-fixed.html` memuat `benda: apel, n: 3` untuk soal DIA-01 sedangkan datanya `kelereng, 5`.

### 28 November 2026 — pengisian 18 indikator Kelas 2 yang masih berupa rangka

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 38 | generator + data | Ditulis 18 pasang fungsi ruang parameter dan pembangun soal untuk `kalimat_bersesuaian`, `pecahan_gambar_tulis`, `bangun_koleksi`, `bangun_susun`, `bangun_bagi`, `bangun_ruang_grid`, `bangun_ruang_benda`, `bangun_ruang_berlabel`, `bangun_ruang_ciri`, `bangun_ruang_detail`, `bangun_ruang_koleksi`, `posisi_relatif`, `denah_grid`, `durasi_aktivitas`, `turus_piktogram`, `sortir_kategori`, `data_turus`, dan `data_piktogram`, beserta entri deskripsi gambar, penjelasan konsep PGT, dan penerapan nyata PYN untuk masing-masing | Delapan belas jenis soal ini tidak pernah terdaftar pada dispatch, sehingga jatuh ke `space_simpel`/`build_simpel` dan menghasilkan **720 soal berupa rangka** bertanda "TODO: implementasi konten lengkap" — 21 persen dari seluruh bank soal. Setiap soal baru diturunkan dari tiga acuan sekaligus: bunyi indikator pada bagian 6.2, baris spesifikasi gambarnya, dan `jenis_params` pada `config.json`. Sesudah perbaikan: nol soal rangka; soal berpilihan menjadi 2.640 (tepat 66 indikator Otomatis × 40) dan soal berubrik menjadi 840 (tepat 21 indikator Orang tua × 40) |
| 39 | generator | Empat koreksi yang ditemukan saat pengujian hasil nomor 38: urutan arah pada `denah_grid` dibangun ulang memakai hasil kali Kartesius dengan penyaring tanpa langkah berbalik dan titik akhir wajib berbeda dari titik awal; ruang parameter `bangun_susun`, `bangun_bagi`, dan `durasi_aktivitas` diperluas dengan sumbu orientasi dan pergeseran durasi; `posisi_relatif` memisahkan benda beralas untuk relasi *di atas* dan *di bawah*; rubrik `bangun_ruang_detail` menangani unsur bernilai nol secara tersendiri | Cara pertama membangun urutan arah hanya menghasilkan putaran penuh, sehingga untuk empat langkah rute selalu kembali ke titik awal dan soal menjadi hampa (*"mulai A4, ke atas, ke bawah"* berhenti di A4). Tiga ruang parameter hanya memuat 4–5 kombinasi padahal dibutuhkan 10. `posisi_relatif` menghasilkan susunan tidak wajar seperti "topi di atas jendela". Rubrik `bangun_ruang_detail` meminta anak menunjuk permukaan lengkung pada kubus yang tidak memilikinya |

Sesudah nomor 38 dan 39, seluruh 348 pasangan indikator-jenis memiliki sekurang-kurangnya sepuluh kombinasi parameter dan nol kombinasi ganda di dalam ruangnya, sehingga generator tidak pernah mencetak peringatan kekurangan kombinasi. Determinisme diuji kembali: 87 dari 87 indikator menghasilkan isi identik pada pembentukan berulang. Stimulus seluruh 3.480 soal tetap cocok dengan `audit_stimulus_soal.md`, dan metode penilaian cocok pada ketiga sumber — data, `config.json`, dan dokumen audit.

**Catatan untuk spesifikasi gambar:** baris `B.5-KM03` dan `G.5-KM01` pada `spesifikasi_gambar_soal.md` menyebut empat pilihan `(a/b/c/d)`, sedangkan definisi metode Otomatis pada bagian 1 berkas ini, pada `audit_stimulus_soal.md` bagian 3.3, dan pada `keputusan_arsitektur.md` bagian 1 seluruhnya menyebut tiga pilihan `(a/b/c)`. Soal dibentuk dengan tiga pilihan mengikuti ketiga definisi tersebut; kedua baris spesifikasi itu perlu diselaraskan.

### 28 November 2026 — indikator pengukuran dan parameter jenis yang terabaikan

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 40 | generator + data | `build_pengukuran` dipecah menjadi lima pembangun tersendiri — `build_pengukuran_hitung`, `build_pengukuran_cara`, `build_pengukuran_acuan`, `build_neraca_satuan`, dan `build_perkiraan` — beserta ruang parameter baru `space_pengukuran_acuan`, serta entri deskripsi gambar, penjelasan konsep, dan penerapan nyata tersendiri untuk masing-masing | Fungsi lama menerima `soal_type` lalu membuangnya, sehingga **enam indikator memakai satu pertanyaan yang sama**, "Berapa panjang {benda} dalam satuan {satuan}?". Hanya `P.2-KM02` yang memang menanyakan itu. `P.5-KM01` dan `P.5-KM03` berbunyi **berat** tetapi ditanya panjang; `P.5-KM02` dan `P.5-KM03` meminta **estimasi** tetapi ditanya nilai pasti; `P.2-KM01` meminta **cara mengukur** tetapi ditanya hasilnya; dan `P.1-KM02` meminta perbandingan **dua** benda terhadap acuan yang sama tetapi hanya ditanya satu benda. Terdampak 200 soal pada lima indikator. Spesifikasi gambar untuk keenam indikator itu sejak awal sudah benar — generatornya yang menyimpang |
| 41 | generator + data | `space_neraca_miring` dan `space_dua_neraca` kini membaca `jenis_params`; ditambahkan `space_perbandingan_benda` untuk `perbandingan_panjang`; `build_perbandingan_panjang`, `build_neraca_miring`, dan `build_dua_neraca` kini memakai kombinasi parameter yang diberikan | Ketiga ruang parameter itu mengabaikan `jenis_params` sepenuhnya, sehingga `selisih` (jelas, sedang, kecil) pada `P.1-KM01` dan `P.3-KM01` serta `relasi` (A>B, A<B, mixed_transitif) pada `P.3-KM02` tidak pernah berpengaruh, dan keempat jenis soal memakai ruang yang sama sehingga CU tidak lebih kompleks daripada DIA seperti disyaratkan bagian 3.7. Lebih jauh, `build_perbandingan_panjang` dan `build_neraca_miring` membuang kombinasi yang diberikan dan membangkitkan nilainya sendiri dengan pengacak terpisah berbasis nomor soal, sehingga catatan anti-duplikasi di registry tidak berpengaruh apa pun pada keduanya. `build_dua_neraca` juga selalu menetapkan rantai "A lebih berat dari X lebih berat dari B" dan menanyakan benda **paling** berat, padahal indikatornya meminta hubungan berat antara **dua** benda melalui acuan yang sama |
| 42 | generator + data | `make_pilihan_angka` menerima batas bawah `n_min`; kelima pembangun pengukuran memakai `n_min=1` | Pengecoh bernilai nol muncul pada soal pengukuran, misalnya pilihan "0" untuk pertanyaan berapa satuan panjang sebuah pensil — panjang atau berat sebanyak nol satuan tidak masuk akal. Batas bawah tidak dipasang menyeluruh karena nol adalah jawaban yang sah pada 26 soal aritmetika, dan batasnya dijaga agar tidak pernah menyingkirkan jawaban benar |
| 43 | generator | Dibersihkan sisa masukan yang tidak terpakai: parameter `pembagi` pada `build_pecahan_benda`, `build_pecahan_kumpulan`, dan `build_teks_pecahan` (nilainya sudah dibawa kombinasi parameter), variabel `pembagi` pada `build_soal`, serta tiga variabel lokal menganggur pada `_penjelasan_pgt`, `_penerapan_nyata_pyn`, dan `_deskripsi_gambar`; berat kedua benda kini ikut ditulis pada `build_neraca_miring` | Audit dengan penelusuran sintaks pertama kali hanya memeriksa variabel yang di-assign, bukan parameter yang diterima, sehingga kelas galat seperti `soal_type` yang dibuang pada nomor 40 lolos dari pemeriksaan. Sesudah pemeriksaan diperbaiki, nol fungsi menyisakan parameter atau variabel yang tidak terbaca |

Seluruh 3.480 soal dibentuk ulang. Sesudah nomor 40 sampai 43: nol soal rangka, nol duplikat di dalam jenis yang sama, nol soal berpilihan selain a/b/c, nol jawaban di luar pilihannya, stimulus seluruh soal tetap cocok dengan `audit_stimulus_soal.md`, dan metode penilaian cocok pada ketiga sumber. Sebaran posisi jawaban benar tetap berimbang pada 879, 908, dan 853 untuk pilihan a, b, dan c. Determinisme diuji kembali: 87 dari 87 indikator menghasilkan isi identik pada pembentukan berulang.

**Belum diselesaikan dan masih menunggu keputusan:**

1. Delapan puluh enam soal masih berisi duplikat, seluruhnya lintas jenis atau lintas indikator dan nol di dalam satu jenis. Penyebabnya ada pada `config.json`, bukan pada generator: rentang `jenis_params` antar jenis saling tumpang tindih, dan `G.1-KM03` Kelas 1 diberi parameter DIA, PGT, serta PYN yang identik dengan `G.2-KM02` Kelas 2.
2. Pengecoh bernilai nol masih mungkin muncul di luar konteks pengukuran, misalnya pada soal membilang benda yang tampak di gambar. Nilai nol di sana lemah sebagai pengecoh meskipun tidak salah secara matematis.
3. Kategori kecakapan berpikir (17 Kategori I, 60 Kategori II, 10 Kategori III) masih hanya tercatat di `audit_stimulus_soal.md`.
4. Dua baris spesifikasi yang menyebut empat pilihan, sebagaimana dicatat di atas.
5. Dua berkas HTML usang di `soal/` sebagaimana dicatat pada revisi sebelumnya; keduanya telah dihapus pengguna pada 28 November 2026 bersama seluruh berkas JSON, lalu berkas JSON dibentuk kembali oleh generator sedangkan kedua HTML tidak, karena bukan keluaran generator.

### 28 November 2026 — duplikasi antar jenis dan antar indikator

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 44 | generator | Catatan anti-duplikasi diganti: `alokasi_kombinasi()` membagikan kombinasi parameter sekali saja untuk seluruh bank soal, dikunci per **keluarga isi** (`keluarga_isi()`) dan dibagikan dengan pencarian jalur penambah (`_pasangkan()`) | Kunci lama `{indikator}:{jenis}` hanya mencegah duplikat **di dalam** satu pasangan indikator-jenis, sehingga duplikasi antar jenis dan antar indikator — yang justru dilarang bagian 3.7 aturan 1 — tidak pernah tercegah. Kuncinya juga tidak boleh berupa `soal_type`, karena beberapa soal_type berbagi satu pembangun: `pola_salin`, `pola_lanjut`, dan `atribut_lanjut` seluruhnya memakai `build_pola_visual`, sehingga kombinasi yang sama menghasilkan soal yang sama meski soal_type-nya tertulis berbeda. Pengambilan berurutan juga tidak cukup: pasangan yang dilayani terakhir kehabisan pilihan padahal keluarganya masih punya kombinasi bebas, dan pengujian menunjukkan 200 soal gagal terbentuk dengan cara itu sedangkan pencarian jalur penambah menutup seluruh 348 pasangan |
| 45 | generator + config | Ruang parameter enam keluarga diperlebar dengan sumbu yang diambil dari rumusan indikatornya sendiri: `bangun_berlabel` memakai **ciri yang ditanyakan** (`_CIRI_BANGUN`, daftar terpisah untuk Kelas 1 dan Kelas 2); `kartu_angka_tersebar` memasukkan **arah urutan** ke kombinasi; `subitasi` memasukkan **susunan** (pola dadu, sebaris, acak); `pecahan_benda` memasukkan **bagian yang diarsir**; `pecahan_gambar_tulis` memasukkan **sumber** (nama atau gambar) dan **wadah** (benda utuh atau kumpulan benda) | Keenam keluarga tidak memiliki cukup kombinasi untuk jumlah soal yang dimintanya — kurang 72 kombinasi seluruhnya, terbesar 41 pada `bangun_berlabel` yang hanya punya 39 kombinasi untuk 80 soal. Setiap sumbu baru sudah tertulis di rumusan indikatornya dan sebelumnya tidak pernah dipakai: `B.3-KM01` menyebut pengurutan "dari bilangan terkecil ke terbesar **atau** dari bilangan terbesar ke terkecil" tetapi arah turun tidak pernah ditanyakan karena templat pertanyaan dipilih dari **nomor soal**, bukan dari kombinasi, sehingga catatan anti-duplikasi tidak mengendalikannya; `G.1-KM03` dan `G.2-KM02` menyebut beberapa ciri sekaligus beserta frasa "sesuai dengan ciri yang ditanyakan"; `B.9-KM02` menyebut dua sumber dan dua wadah |
| 46 | generator + config | Lima indikator yang ruang gabungan empat jenisnya kurang dari 40 diperlebar: `angka_tunggal` Kelas 1 memakai **media** tempat lambang ditulis; `nama_bilangan` Kelas 1 memakai **cara penyajian** nama; `nilai_tempat_blok` pada `B.3-KM02` memakai **bagian-bagian bilangan** yang digabungkan beserta cara penyajiannya, dengan pembangun tersendiri `_build_komposisi_bilangan`; `tabel_nilai_tempat` menambah pertanyaan **nilai yang diwakili** suatu angka menurut tempatnya; `sortir_kategori` memakai **dasar pengelompokan** (`_DASAR_SORTIR`: jenis benda, warna, ukuran, bentuk) | Syarat kecukupan bukan hanya pada tingkat keluarga tetapi juga pada tingkat indikator: empat jenis satu indikator membutuhkan 40 kombinasi berbeda dari ruang gabungannya sendiri. `B.3-KM02` adalah kasus terburuk — keempat jenisnya diberi `jenis_params` yang **identik**, sehingga ruang gabungannya hanya 10 kombinasi untuk 40 soal, dan CU sama sekali tidak lebih kompleks daripada DIA. Dua perluasan sekaligus menutup kekosongan isi: `B.3-KM02` menanyakan "penggabungan bagian-bagian bilangan" tetapi bagian-bagiannya tidak pernah masuk kombinasi, dan `B.3-KM04` beserta `B.3-KM03` meminta anak "menentukan nilai yang diwakili setiap angka berdasarkan posisi tempatnya" tetapi pertanyaan itu tidak pernah dibentuk — yang ditanyakan hanya angkanya, bukan nilainya |
| 47 | generator + config | Lima indikator pola Kelas 2 memakai sumbu **ragam** (pola berulang dan pola bertumbuh) dan **jenis unsur**; ditambahkan `_deret_pola()` dan `_UNSUR_POLA`; `build_pola_visual` menanyakan banyaknya unsur pada kelompok berikutnya untuk pola bertumbuh | Seluruh rumusan A.3 dan A.4 Kelas 2 menutup keduanya — "baik berupa pola berulang **maupun pola visual bertumbuh sederhana**" — sedangkan rumusan Kelas 1 hanya menyebut pola berulang. Pola bertumbuh sebelumnya tidak pernah dibentuk sama sekali. Tanpa pembeda ini, `A.3-KM01` Kelas 1 beserta `A.3-KM01` dan `A.3-KM02` Kelas 2 diberi `jenis_params` yang identik, sehingga ketiganya berebut ruang yang sama dan 30 soal DIA harus diambil dari 20 kombinasi. Ragam ditetapkan per jenis, bukan dicampur dalam satu jenis, karena bagian 3.7 meminta kompleksitas DIA "seragam di antara kesepuluh soal"; CU dibuat bertumbuh agar lebih kompleks daripada DIA |
| 48 | config | `G.2-KM02` Kelas 2 tidak lagi memakai persegi, persegi panjang, dan segitiga seperti Kelas 1, melainkan empat kelompok bangun yang menanjak: bangun dasar dengan ciri Kelas 2, keluarga **segiempat** di luar persegi (jajar genjang, trapesium, layang-layang, belah ketupat), **segi banyak sederhana** (segi lima sampai segi delapan), dan campurannya | Rumusan `G.2-KM02` mencakup "segitiga, **segiempat, segi banyak sederhana**, dan lingkaran", sedangkan rumusan `G.1-KM03` Kelas 1 hanya mencakup segitiga, persegi, persegi panjang, dan lingkaran. Config memberi keduanya parameter DIA, PGT, dan PYN yang identik, sehingga Kelas 2 mengerjakan bahan Kelas 1 dan 73 soal kedua indikator itu identik. Daftar ciri yang terpisah untuk kedua kelas sekaligus membuat soal keduanya tidak mungkin bertabrakan meskipun bangunnya sama |
| 49 | generator + config | Unsur **suara** dan **gerakan** tidak dipakai pada pola Kelas 2, hanya gambar dan warna | Rumusan A.3 Kelas 2 memang menyebut unsur "gambar, warna, suara, gerakan", tetapi jenis stimulus indikator-indikator itu adalah **Gambar**, dan bagian 3.7 menetapkan jenis stimulus sama di seluruh 40 soal turunan satu indikator. Pola bunyi tidak dapat disajikan sebagai gambar, sehingga memakainya akan melanggar aturan stimulus. Bila unsur suara dan gerakan hendak dipakai, jenis stimulus indikatornya perlu diputuskan lebih dahulu |
| 50 | generator + data | **Kategori kecakapan berpikir** masuk ke `config.json` untuk seluruh 87 indikator dan ditulis sebagai `kategori_kecakapan` pada setiap berkas soal | Sebelumnya kategori hanya ada di dokumen, sehingga data tidak dapat diperiksa atau disaring per kategori. Catatan terbuka sebelumnya menyebut kategori hanya tercatat di `audit_stimulus_soal.md`; pemeriksaan ulang menunjukkan kategori ada di **kedua** dokumen — bagian 6.2 berkas ini dan `audit_stimulus_soal.md` — dan keduanya sepakat pada seluruh 87 indikator dengan sebaran 17, 60, dan 10. Nilai di config diambil dari bagian 6.2 berkas ini dan diuji sama dengan dokumen audit. Kategori dicatat satu kali per berkas, bukan per soal, karena bagian 3.7 menetapkan kategori tetap sama di seluruh 40 soal |
| 51 | spesifikasi | Baris `B.5-KM03` dan `G.5-KM01` pada `spesifikasi_gambar_soal.md` diselaraskan dari empat pilihan `(a/b/c/d)` menjadi tiga pilihan `(a/b/c)` | Definisi metode Otomatis pada bagian 1 berkas ini, pada `audit_stimulus_soal.md` bagian 3.3, dan pada `keputusan_arsitektur.md` bagian 1 seluruhnya menyebut tiga pilihan, dan soal kedua indikator itu memang dibentuk dengan tiga pilihan. Kedua baris spesifikasi adalah satu-satunya tempat yang menyebut empat |
| 52 | spesifikasi | Tujuh belas baris `spesifikasi_gambar_soal.md` diselaraskan dengan sumbu kombinasi yang baru, masing-masing menyebut field soal yang menentukan isi gambarnya | Spesifikasi gambar adalah kontrak bagi yang menggambar; bila sumbu baru tidak tercantum, gambar yang dibuat tidak akan sesuai soalnya. Tiga baris sebelumnya juga menyesatkan: `B.3-KM02` masih menyebut diagram nilai tempat padahal soalnya kini tentang penggabungan bagian; `B.3-KM04` dan `B.3-KM03` menyebut "satu sel kosong sebagai jawaban" padahal kedua sel selalu terisi; dan baris pecahan tidak menyatakan bahwa pembagian yang **tidak** sama besar wajib digambar tidak sama besar, padahal justru ketidaksamaan itu yang harus dikenali anak |
| 53 | generator + data | `build_subitasi` dan `build_kumpulan_kartu` memakai `n_min=1` pada `make_pilihan_angka` | Pengecoh bernilai nol muncul pada soal yang menanyakan banyaknya benda yang tampak di gambar. Nol bukan pengecoh yang masuk akal ketika bendanya terlihat. Batas bawah tidak dipasang pada soal aritmetika, nilai tempat, maupun koleksi bangun, karena di sana nol adalah nilai yang sah |
| 54 | generator | Koreksi yang ditemukan saat membaca hasil pembentukan: rubrik `build_bangun_berlabel` ditulis ulang agar berpredikat ("bangun ini **memiliki** 4 sisi", bukan "bangun ini 4 sisi") dan menangani bangun berbatas lengkung secara tersendiri; `_build_komposisi_bilangan` tidak lagi meminta lambang bilangan dituliskan berdampingan; pertanyaan nilai yang diwakili tidak lagi menyebutkan angkanya; `space_pola` menetralkan tipe pola pada ragam bertumbuh; `_deskripsi_gambar` diperbaiki untuk delapan jenis soal; `_ANGGOTA_DATA` yang tidak lagi terpakai dihapus | Kalimat tanpa predikat terbaca janggal bagi orang tua yang membacakannya. Lingkaran diminta ditampilkan "dengan sisi dan sudut terlihat jelas" dan diminta dibandingkan panjang sisinya, padahal tidak memiliki keduanya. Menuliskan "8" dan "9" berdampingan terbaca sebagai 89, bukan sebagai dua bagian yang harus digabungkan. Pertanyaan "Angka 4 berada di kolom Satuan, berapa nilai yang diwakili angka itu?" menjawab dirinya sendiri. Pada ragam bertumbuh, tipe AB dan AABB menghasilkan deret yang sama persis sehingga dua kombinasi berbeda menjadi dua soal yang identik. Deskripsi gambar `B.3-KM02` membaca field lama dan berbunyi "**0** batang puluhan dan **0** kubus satuan" untuk seluruh 40 soalnya |

Seluruh 3.480 soal dibentuk ulang. Sesudah nomor 44 sampai 54, diukur pada data proyek: **nol soal berisi duplikat** — tidak di dalam satu jenis, tidak antar jenis dalam satu indikator, dan tidak antar indikator — dari sebelumnya 317 soal dalam 144 kelompok. Seluruh 348 pasangan indikator-jenis menerima sepuluh kombinasi berbeda sehingga generator tidak mencetak peringatan kekurangan kombinasi. Nol soal rangka, nol soal berpilihan selain a/b/c, nol jawaban di luar pilihannya, nol soal berpilihan yang sekaligus berubrik, dan nol pengecoh bernilai nol pada soal pengukuran maupun soal membilang benda. Stimulus seluruh soal tetap cocok dengan `audit_stimulus_soal.md` dan metode penilaian cocok pada ketiga sumber. Kategori kecakapan berpikir pada data cocok dengan kedua dokumen pada seluruh 87 indikator. Sebaran posisi jawaban benar tetap berimbang pada 885, 885, dan 870 untuk pilihan a, b, dan c. Determinisme diuji kembali: 87 dari 87 indikator menghasilkan isi identik pada pembentukan berulang, dan penyemaian tetap tidak bergantung pada awalan id.

**Keputusan pengguna:** kedua berkas HTML usang di `soal/` tidak dibuat ulang. Tampilan soal akan dikerjakan di aplikasi, bukan sebagai berkas HTML lepas, sehingga butir ini ditutup.

**Belum diselesaikan dan masih menunggu keputusan:**

1. `pola_salin` pada `A.3-KM01` Kelas 2 dan `pola_visual` pada `A.3-KM01` Kelas 1 keduanya meminta anak **menyusun kembali** pola yang dicontohkan, tetapi keduanya memakai `build_pola_visual` yang menanyakan unsur pengisi kotak kosong — tugas melanjutkan pola, yaitu tugas `A.3-KM02`. Memisahkannya berarti menambah pembangun tersendiri untuk tugas menyalin.
2. `pola_buat` pada `A.3-KM03` Kelas 2 meminta anak **menghasilkan** pola berdasarkan aturan, tetapi memakai `build_pola_lengkap` yang meminta anak **mendeskripsikan** aturan pola — tugas `A.4-KM01`.
3. Urutan ATP Kelas 1 menempatkan `B.3` sebelum `B.2`.
4. `space_simpel` masih menyisakan parameter `jenis_p` yang tidak terpakai sebagai jalur cadangan, sekarang seluruh jenis soal sudah terdaftar pada dispatch.

### 29 November 2026 — tugas pola yang tertukar antar indikator

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 55 | generator | Ditambahkan `build_pola_susun` beserta pembantunya `_unit_dasar()` dan `_rusak_deret()`; `pola_visual` (`A.3-KM01` Kelas 1) dan `pola_salin` (`A.3-KM01` Kelas 2) dialihkan ke sana dari `build_pola_visual` | Kedua indikator meminta anak **menyusun** urutan sesuai pola yang dicontohkan — Kelas 1 "menempatkan setiap benda pada posisi yang sesuai dengan keteraturan pola tersebut", Kelas 2 "menghasilkan unsur dan urutan yang sesuai dengan contoh secara tepat". Yang dibentuk generator justru pertanyaan "Elemen apa yang mengisi kotak kosong pada pola ini?", yaitu tugas **melanjutkan** pola, milik `A.3-KM02`. Bentuk yang sekarang: contoh satu unit pola disajikan, lalu anak memilih satu dari tiga susunan lengkap yang mengikuti contoh itu, tanpa posisi yang dikosongkan. Pengecohnya dibangkitkan dari beberapa cara perusakan lalu diambil dua yang benar-benar berbeda, karena satu cara saja tidak selalu menghasilkan susunan yang berbeda — menukar dua unsur terakhir pada pola AABB, misalnya, mengembalikan susunan yang semula. Satu pengecoh menyimpang di posisi tengah dan satu di posisi akhir, supaya anak harus memeriksa seluruh susunan dan bukan hanya posisi terakhirnya. Terdampak 80 soal pada dua indikator |
| 56 | generator + spesifikasi | Ditambahkan `build_pola_buat` beserta pembantunya `_rumus_aturan()`; `pola_buat` (`A.3-KM03` Kelas 2) dialihkan ke sana dari `build_pola_lengkap`. Baris spesifikasi indikator itu dipulihkan agar polanya tidak ditampilkan | Indikatornya meminta anak "menerapkan aturan keteraturan secara konsisten untuk **menghasilkan** pola ... berdasarkan unsur yang tersedia", sedangkan `build_pola_lengkap` menampilkan polanya lalu meminta anak **mendeskripsikan** aturannya — tugas `A.4-KM01`. Keduanya bahkan bertolak belakang pada stimulusnya: untuk menghasilkan pola, polanya justru tidak boleh tampak. Sekarang yang disediakan hanya aturannya, dibacakan orang tua, beserta kotak bahan berisi unsur yang tersedia dan area kosong untuk disusun; satu unsur di luar aturan disertakan agar anak benar-benar memilih. Baris spesifikasi `A.3-KM03` Kelas 2 sebelum nomor 52 sudah benar menyebut "kotak bahan" dan "area kosong untuk anak menyusun polanya sendiri" — nomor 52 yang menimpanya mengikuti perilaku generator yang salah, dan kekeliruan itu dipulihkan di sini. Terdampak 40 soal |

Seluruh 3.480 soal dibentuk ulang. Pemisahan ini juga memecah satu keluarga anti-duplikasi menjadi empat yang sejalan dengan tugasnya: `pola_susun` (menyusun), `pola_lanjut` (melanjutkan), `pola_lengkap` (mendeskripsikan), dan `pola_buat` (menghasilkan). Penjelasan konsep PGT dan penerapan nyata PYN untuk keempatnya dipisahkan pula, karena naskah yang lama seluruhnya berbunyi "kita bisa menebak elemen berikutnya" — tepat hanya untuk tugas melanjutkan. Tiga baris spesifikasi gambar diselaraskan.

Sesudah nomor 55 dan 56, diukur pada data proyek: 87 berkas, 3.480 soal, 3.480 id unik, nol duplikat isi, nol soal rangka, nol soal berpilihan selain a/b/c, nol jawaban di luar pilihannya, dan nol soal berpilihan yang sekaligus berubrik. Seluruh 348 pasangan indikator-jenis tetap menerima sepuluh kombinasi berbeda. Stimulus seluruh soal tetap cocok dengan `audit_stimulus_soal.md`, metode penilaian cocok pada ketiga sumber, dan kategori kecakapan berpikir cocok dengan kedua dokumen. Sebaran posisi jawaban benar 888, 884, dan 868 untuk pilihan a, b, dan c. Determinisme diuji kembali: 87 dari 87 indikator menghasilkan isi identik pada pembentukan berulang. Penelusuran sintaks tidak menemukan temuan baru — 48 temuan sebelum dan sesudah, seluruhnya parameter `cfg` pada tanda tangan seragam fungsi ruang parameter, yang lima di antaranya memang memakai parameter itu.

**Belum diselesaikan dan masih menunggu keputusan:**

1. Urutan ATP Kelas 1 menempatkan `B.3` sebelum `B.2`.
2. `space_simpel` masih menyisakan parameter `jenis_p` yang tidak terpakai sebagai jalur cadangan, sekarang seluruh jenis soal sudah terdaftar pada dispatch.
3. Unsur suara dan gerakan pada pola Kelas 2 belum dipakai karena jenis stimulus indikatornya adalah Gambar, sebagaimana dicatat pada nomor 49.

### 29 November 2026 — keputusan atas urutan ATP Kelas 1

**Keputusan pengguna:** urutan ATP Kelas 1 yang menempatkan `B.3` (urutan, komposisi, dekomposisi, nilai tempat sampai 20) pada posisi 2, sebelum `B.2` (membaca dan menulis bilangan sampai 20) pada posisi 3, **diterima sebagaimana adanya**. Urutan itu memang dikehendaki; tidak ada perubahan pada dokumen, `config.json`, maupun data. Bagian 3.2 sejak awal melisensikan urutan kode TP yang tidak naik secara numerik, sehingga butir ini ditutup tanpa tindakan.

**Belum diselesaikan dan masih menunggu keputusan:**

1. `space_simpel` dan `build_simpel` kini tidak terjangkau dari `config.json` mana pun — seluruh 63 `soal_type` yang dipakai sudah terdaftar pada kedua dispatch. Keduanya tinggal sebagai jalur cadangan yang, bila suatu saat ada `soal_type` baru ditambahkan ke config tanpa didaftarkan, akan menghasilkan 40 soal bertanda "TODO" secara diam-diam alih-alih menggagalkan pembentukan. Yang perlu diputuskan: jalur itu dipertahankan, atau diganti menjadi galat yang menghentikan generator agar salah konfigurasi langsung terlihat.
2. Unsur suara dan gerakan pada pola Kelas 2 belum dipakai, sebagaimana dicatat pada nomor 49. Keenam jenis stimulus yang dikenal proyek — Gambar, Kombinasi, Kalimat matematika, Lambang bilangan, Teks cerita, dan Data — seluruhnya visual, sehingga tidak ada jenis stimulus yang dapat menampung pola bunyi maupun pola gerakan. Memakainya menuntut penambahan jenis stimulus baru pada `audit_stimulus_soal.md` bagian 3.1 beserta baris panduan orang tua yang terdampak.

### 29 November 2026 — rumusan indikator A.3 Kelas 2 diselaraskan dengan KM-nya

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 57 | hierarki + audit + generator | Kata **gerakan** dihapus dari rumusan ketiga indikator `A.3` Kelas 2 (`A.3-KM01-I01`, `A.3-KM02-I01`, `A.3-KM03-I01`), sehingga ketiganya berbunyi "gambar, warna, suara, atau jenis unsur lainnya". Kutipan kata kunci pada `audit_stimulus_soal.md` untuk `A.3-KM01-I01` dan `A.3-KM02-I01` diganti dari "...gambar, warna, suara, gerakan..." menjadi "baik berupa pola berulang maupun pola visual bertumbuh sederhana". Kumpulan unsur `gerakan` dihapus dari `_UNSUR_POLA` di generator | Bagian 3.5 menetapkan seluruh indikator satu KM harus "bersama-sama mencakup KM **tanpa menambah kompetensi di luar KM**". Ketiga KM induknya — `KM-MTK-A-K2-A.3-01`, `-02`, dan `-03` — hanya menyebut "gambar, warna, **suara**, atau jenis pola lainnya"; kata "gerakan" tidak ada pada KM mana pun, tidak pada TP `A.3` Kelas 2, dan tidak pada CP. Jadi ketiga indikator menambah satu unsur di luar KM-nya, melanggar bagian 3.5. Penghapusan ini memulihkan keselarasan, bukan mengubah cakupan, sehingga tidak menyentuh CP maupun TP. Kutipan kata kunci di dokumen audit juga menyesatkan: ia mengutip justru frasa yang menyebut suara dan gerakan sebagai dasar menetapkan stimulus **Gambar** — padahal yang benar-benar mendasari adalah frasa lain pada rumusan yang sama, "pola **visual** bertumbuh sederhana" |

**Keputusan pengguna** (bagian 4 aturan 8 — perubahan rumusan kompetensi final menuntut keputusan yang berwenang): penghapusan kata "gerakan" dari ketiga rumusan indikator di atas disetujui. Dipertimbangkan pula, lalu **tidak** diambil, dua bentuk revisi lain: menuliskan jenis stimulus ke dalam rumusan indikator — ditolak karena bagian 1 dan bagian 3.5 menyatakan "stimulus adalah atribut soal, bukan atribut indikator" dan indikator hanya menentukan *jenis* stimulus; serta mempersempit rumusan menjadi unsur visual saja — ditolak karena indikator lalu tidak lagi mencakup KM-nya, sehingga revisinya harus naik ke KM dan seterusnya ke TP dan CP.

Tidak ada soal yang dibentuk ulang: generator tidak pernah memakai unsur gerakan, dan `config.json` hanya memakai `["gambar", "warna"]`. Diuji setelah perubahan: 87 dari 87 indikator menghasilkan isi yang identik dengan data di disk, seluruh 348 pasangan indikator-jenis tetap menerima sepuluh kombinasi berbeda, dan tidak ada tabel atau konstanta yang menjadi mati di generator. Keempat dokumen tetap utuh: nol baris tabel salah kolom.

**Belum diselesaikan dan masih menunggu keputusan:**

1. `space_simpel` dan `build_simpel` tidak terjangkau dari `config.json` mana pun — seluruh 63 `soal_type` yang dipakai sudah terdaftar pada kedua dispatch. Keduanya tinggal sebagai jalur cadangan yang, bila suatu saat ada `soal_type` baru ditambahkan ke config tanpa didaftarkan, akan menghasilkan 40 soal bertanda "TODO" secara diam-diam alih-alih menggagalkan pembentukan. Yang perlu diputuskan: jalur itu dipertahankan, atau diganti menjadi galat yang menghentikan generator agar salah konfigurasi langsung terlihat.
2. Unsur **suara** pada ketiga indikator `A.3` Kelas 2 belum dipakai. Unsur ini sah — disebut KM maupun rumusan indikator — tetapi keenam jenis stimulus yang dikenal proyek (Gambar, Kombinasi, Kalimat matematika, Lambang bilangan, Teks cerita, Data) seluruhnya visual, sehingga tidak ada jenis stimulus yang dapat menampung pola bunyi. Memakainya menuntut penambahan jenis stimulus baru pada `audit_stimulus_soal.md` bagian 3.1 beserta baris panduan orang tua yang terdampak, dan untuk `A.3-KM01` serta `A.3-KM02` juga perubahan metode penilaian dari Otomatis menjadi Orang tua, karena pola bunyi tidak dapat disajikan sebagai tiga pilihan. Butir "gerakan" pada catatan nomor 49 dan daftar terbuka sesudahnya menjadi tidak berlaku lagi setelah nomor 57.

### 29 November 2026 — jenis stimulus ditetapkan dua, daftar modalitas ditutup

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 58 | keputusan + hierarki + generator | Ditetapkan di `keputusan_arsitektur.md` bagian 7 bahwa stimulus soal hanya ada **dua jenis** — teks/kalimat dan gambar — beserta pemetaan keenam label pada `audit_stimulus_soal.md` bagian 3.1 ke kedua jenis itu. Kata **suara** dan frasa penutup **"atau jenis pola/unsur lainnya"** dihapus dari tiga rumusan KM `A.3-01/02/03` dan tiga rumusan indikator `A.3-KM01/02/03` Kelas 2, sehingga keenamnya berbunyi "gambar atau warna". Kumpulan unsur `suara` dihapus dari `_UNSUR_POLA` di generator, menyisakan `warna` dan `gambar` | Lingkup bank soal adalah stimulus teks/kalimat dan gambar saja. Pemeriksaan data menegaskan lingkup itu memang sudah berjalan: seluruh 3.480 soal memakai salah satu dari enam label stimulus, dan keenamnya ternyata turunan teks atau gambar — nol soal di luar lingkup. Yang belum selaras adalah rumusannya: tiga KM dan tiga indikator masih menjanjikan unsur **suara**, yang permanen tidak dapat ditepati. Frasa penutup "atau jenis pola lainnya" dan "atau jenis unsur lainnya" juga dihapus karena justru lewat frasa itulah modalitas di luar lingkup dapat masuk kembali di kemudian hari — "gerakan" pada nomor 57 masuk persis dengan cara itu. Penghapusan tidak bertentangan dengan CP: `CP-MTK-A-1.2` Aljabar hanya menyebut "pola nonbilangan", tanpa modalitas apa pun, sehingga "suara" adalah tambahan yang muncul di tingkat KM dan bukan tuntutan CP |

**Keputusan pengguna** (bagian 4 aturan 8 — perubahan rumusan kompetensi final menuntut keputusan yang berwenang): penghapusan "suara", "gerakan", dan frasa penutup terbuka dari rumusan KM maupun indikator disetujui, dengan alasan stimulus hanya ada dua jenis yaitu teks/kalimat dan gambar. Karena "suara" terdapat pada KM maupun indikator, penghapusan dilakukan pada **kedua** tingkat agar indikator tetap mencakup KM-nya sebagaimana disyaratkan bagian 3.5.

Tidak ada soal yang dibentuk ulang: generator tidak pernah memakai unsur suara maupun gerakan, dan `config.json` hanya memakai `["gambar", "warna"]`. Diuji setelah perubahan: 87 dari 87 indikator menghasilkan isi yang identik dengan data di disk, seluruh 348 pasangan indikator-jenis tetap menerima sepuluh kombinasi berbeda, ketiga indikator `A.3` Kelas 2 tidak lagi memuat unsur yang melampaui KM-nya, tidak ada tabel maupun konstanta yang menjadi mati di generator, dan keempat dokumen tetap utuh dengan nol baris tabel salah kolom.

Butir "unsur suara belum dipakai" pada daftar terbuka nomor 57, serta butir "suara dan gerakan" pada nomor 49, tidak berlaku lagi: keduanya kini berada di luar lingkup yang ditetapkan.

**Belum diselesaikan dan masih menunggu keputusan:**

1. `space_simpel` dan `build_simpel` tidak terjangkau dari `config.json` mana pun — seluruh 63 `soal_type` yang dipakai sudah terdaftar pada kedua dispatch. Keduanya tinggal sebagai jalur cadangan yang, bila suatu saat ada `soal_type` baru ditambahkan ke config tanpa didaftarkan, akan menghasilkan 40 soal bertanda "TODO" secara diam-diam alih-alih menggagalkan pembentukan. Yang perlu diputuskan: jalur itu dipertahankan, atau diganti menjadi galat yang menghentikan generator agar salah konfigurasi langsung terlihat.

### 29 November 2026 — generator menolak menulis data yang tidak terbukti benar

Dikerjakan menjelang pemakaian generator ini pada mata pelajaran dan fase lain. Sasarannya bukan menutup satu lubang, melainkan menghilangkan cara lubang itu bisa tidak terlihat.

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 59 | generator | `space_simpel` dan `build_simpel` **dihapus**. Kedua posisi cabang penampung — di `get_param_space` dan di `build_soal` — kini mengangkat galat bernama `SoalTypeTidakTerdaftar` yang menyebut `soal_type` dan indikator penyebabnya | Keduanya sisa perancah dari masa generator masih dibangun: ketika sebuah `soal_type` belum punya pembangun, cabang penampung mengisinya dengan 40 soal bertanda "TODO" lalu melapor berhasil. Itulah yang menghasilkan **720 soal rangka** di 18 indikator — 21 persen bank soal — tanpa satu pun peringatan. Posisi cabangnya tidak dapat dibiarkan kosong: tanpa `else`, `get_param_space` akan mengembalikan `None` yang baru meledak jauh di tempat lain, dan `build_soal` akan gagal dengan `UnboundLocalError` yang menunjuk variabel, bukan penyebabnya. Karena itu yang ditinggalkan di posisi itu adalah galat yang menamai penyebabnya |
| 60 | pemeriksaan | Ditambahkan `soal_generator/periksa.py`: sebelas invarian yang dijalankan generator sendiri, terbagi dua tahap — `periksa_config()` memeriksa config terhadap kode sebelum satu soal pun dibentuk, `periksa_hasil()` memeriksa invarian pada hasil sebelum satu berkas pun ditulis. Seluruhnya agnostik mata pelajaran dan fase: tidak ada kode mapel, nama fase, jumlah indikator, maupun kosakata bahasa yang dipatok | Seluruh cacat yang pernah ditemukan pada bank soal ini lolos karena yang diperiksa adalah **bentuk** data, bukan **kesetiaannya** pada rumusan indikator: format id benar, jumlah soal benar, pilihan a/b/c benar, sementara enam indikator pengukuran menanyakan hal yang keliru dan 63 soal identik. Semuanya baru tertangkap oleh pembacaan manusia. Dua invarian menyasar kelas cacat yang paling sering muncul secara langsung: **dua kombinasi berbeda wajib menghasilkan soal berbeda** (menangkap pembangun yang menerima kombinasi lalu membuangnya), dan **kombinasi yang sama wajib menghasilkan isi yang sama pada nomor soal berapa pun** (menangkap pembangun yang mengundi sesuatu dari nomor soal, sehingga aspek itu lepas dari kendali catatan anti-duplikasi) |
| 61 | generator + data | `generate_all.py` disusun ulang menjadi empat tahap: periksa config, bentuk seluruh soal di memori, periksa hasil, baru tulis. Berkas tidak ditulis sama sekali bila ada tahap yang bermasalah, dan proses berakhir dengan kode keluar bukan nol. Pemeriksaan lintas indikator dilengkapi dari berkas yang sudah ada bila hanya sebagian indikator dibentuk | Sebelumnya setiap indikator ditulis seketika setelah dibentuk, sehingga cacat hanya dapat dilaporkan **sesudah** data berada di cakram — dan data yang sudah tertulis akan dipakai. Keunikan isi soal juga hanya dapat diperiksa bila seluruh bank soal sudah di tangan, sehingga penulisan harus ditunda sampai pemeriksaan itu mungkin dilakukan. Tersedia `--abaikan-periksa` untuk penyelidikan, dan `--periksa` untuk menjalankan pemeriksaan tanpa membentuk apa pun |
| 62 | generator + data | `space_urutan_angka` kini menyajikan angka dalam urutan yang **sudah teracak** dan memasukkan **arah yang diminta** ke dalam kombinasi; `build_urutan_angka` memakai arah dari kombinasi itu dan membentuk pengecoh ketiga dengan menukar dua unsur pada jawaban yang benar, bukan dengan pengacakan | Ditemukan oleh invarian baru nomor 60, bukan oleh pembacaan. Tiga cacat sekaligus pada satu indikator. Pertama, ruang parameter mengembalikan angka yang **sudah tersusun** rapi, sehingga **20 dari 40 soal** `B.10-KM02` menampilkan angka tepat dalam urutan yang ditanyakan — anak cukup memilih pilihan yang sama dengan yang tampak di layar. Kedua, arah urutan diundi dari nomor soal, padahal rumusan indikatornya menyebut "sesuai arah yang diminta" dan baris spesifikasinya menyebut "kartu angka tersebar acak" — dokumen benar, generator menyimpang. Ketiga, pengecoh dibentuk dengan pengacakan yang dapat kebetulan menghasilkan urutan yang sama dengan pilihan lain, dan itu benar-benar terjadi: satu soal tampil dengan **dua pilihan yang isinya identik**. Sesudah perbaikan: nol soal yang jawabannya sama dengan urutan yang tampak, nol stimulus yang sudah tersusun, nol pilihan kembar |
| 63 | generator + data | `space_bangun_datar` memasukkan **bangun yang ditanyakan** ke kombinasi; `space_pengukuran_cara` ditambahkan dan memasukkan **pasangan cara keliru** yang dipakai sebagai pengecoh ke kombinasi. Kedua pembangunnya tidak lagi memakai pengacak berbasis nomor soal | Keduanya ditemukan oleh invarian nomor 60. Pada `bangun_datar_grid`, bangun mana yang ditanyakan diundi dari nomor soal; pada `pengukuran_cara`, dua cara keliru yang disandingkan dipilih dengan `(no - 1) % len(salah)`. Keduanya menentukan apa yang diuji, jadi keduanya isi soal — dan selama diundi dari nomor soal, keduanya lepas dari kendali catatan anti-duplikasi |

Seluruh 3.480 soal dibentuk ulang melalui alur empat tahap yang baru. Penolakannya diuji dengan merusak config secara sengaja, dua kali: satu indikator diberi `soal_type` yang tidak terdaftar — persis kekeliruan yang dulu menghasilkan 720 soal rangka — dan dua indikator diberi `jenis_params` identik — persis kekeliruan yang dulu menghasilkan 73 soal identik. Pada kedua uji, generator menyebut penyebabnya, membatalkan tanpa membentuk satu soal pun, berakhir dengan kode keluar 1, dan berkas soal yang ada tetap utuh.

Diukur sesudah nomor 59 sampai 63: 87 berkas, 3.480 soal, 3.480 id unik; pemeriksaan config bersih; pemeriksaan data bersih; nol duplikat isi; nol soal rangka; seluruh 348 pasangan indikator-jenis menerima sepuluh kombinasi berbeda; determinisme 87 dari 87; dan keempat dokumen tetap utuh dengan nol baris tabel salah kolom. Penelusuran sintaks turun dari 48 ke 46 temuan, keduanya hilang bersama `space_simpel`; sisanya adalah parameter `cfg` pada tanda tangan seragam fungsi ruang parameter, yang lima di antaranya memang memakai parameter itu.

**Belum diselesaikan dan masih menunggu keputusan:**

1. `registry.json` tetap ditulis oleh `generate_indicator` meskipun tahap pemeriksaan kemudian membatalkan penulisan berkas soal. Isinya turunan murni dari config sehingga tidak dapat menyesatkan, tetapi belum mengikuti prinsip "tidak menulis apa pun sebelum terbukti benar".
2. Tiga invarian pada nomor 60 memeriksa kesetiaan secara struktural, bukan secara makna: belum ada pemeriksaan yang membandingkan kata kunci rumusan indikator dengan isi soalnya, misalnya memastikan indikator yang berbunyi "berat" tidak menghasilkan pertanyaan tentang "panjang". Cacat jenis itu — yang pernah terjadi pada keluarga pengukuran — masih menuntut pembacaan manusia.

### 29 November 2026 — batas stimulus ditulis ke dalam definisi TP, KM, dan Indikator

Dikerjakan dari hulu: batasnya ditulis di tempat kompetensi didefinisikan, seluruh rumusan yang ada disisir, lalu generator dan datanya diselaraskan.

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 64 | hierarki | Batas stimulus ditulis ke dalam **bagian 1** sebagai aturan induk, lalu ditegaskan di definisi **3.3 TP**, **3.4 KM** (butir 9 baru), dan **3.5 Indikator**. Ketiganya menyatakan rumusan tidak boleh menuntut stimulus di luar teks dan gambar, dan 3.5 melarang frasa penutup terbuka pada daftar modalitas. Dinyatakan pula secara tegas bahwa batas ini mengikat **stimulus**, bukan cara anak menjawab | Sebelum ini batas tersebut hanya ada di `keputusan_arsitektur.md` bagian 7 — di luar berkas tempat kompetensi dirumuskan. Akibatnya rumusan baru dapat memuat modalitas di luar lingkup tanpa melanggar apa pun yang tertulis di tempatnya sendiri, dan itu memang terjadi tiga kali: "suara" masuk di tingkat KM, "gerakan" di tingkat indikator, dan "benda konkret" di tingkat TP. Menutup lubangnya di tingkat definisi, bukan menambalnya satu per satu, adalah syarat agar mata pelajaran dan fase lain tidak mengulanginya |
| 65 | hierarki | Rumusan TP **`B.4`** dan **`B.5`** Kelas 1 diubah dari "Penjumlahan/Pengurangan sampai 20 **dengan benda konkret**" menjadi "...**dengan bantuan gambar kumpulan benda**" | Ditemukan oleh penyisiran seluruh 35 TP, 85 KM, dan 87 indikator. Kedua TP menuntut benda fisik, yang tidak dapat disajikan bank soal berbasis layar dan cetakan. Penggantinya tidak mengubah cakupan: `CP-MTK-A-1.1` hanya menyebut "penjumlahan dan pengurangan sampai 20" tanpa menyebut benda konkret, sehingga frasa itu tambahan di tingkat TP dan bukan tuntutan CP. Keenam KM di bawah kedua TP itu pun sudah berbunyi "kumpulan benda" — dapat digambar — dan keenam indikatornya memang sudah dibentuk dengan stimulus gambar. Jadi yang menyimpang hanya rumusan TP-nya. Sesudah perbaikan: nol rumusan pada ketiga tingkat yang menuntut modalitas di luar teks dan gambar |
| 66 | generator + data | `build_pola_buat` tidak lagi menyuruh orang tua **menyediakan** unsur sebagai benda fisik; kotak bahan kini **ditampilkan** pada gambar beserta posisi yang masih kosong, dan anak menunjuk atau menuliskan unsurnya. Rubriknya ikut diselaraskan | Penyisiran 3.480 soal menemukan tepat satu pelanggaran, dan seluruhnya pada jenis soal ini: panduan berbunyi "Sediakan unsur: bintang, daun, hati", menuntut orang tua menyiapkan kartu fisik. Terdampak 40 soal. Cacat ini masuk bersama nomor 56 pada hari yang sama — dibuat sebelum batas stimulus ditulis ke dalam definisi, dan justru karena itulah penulisan batas di tingkat definisi diperlukan |
| 67 | pemeriksaan | Ditambahkan invarian **D8** pada `soal_generator/periksa.py`: tidak satu pun teks yang sampai ke orang tua atau anak — pertanyaan, panduan, deskripsi gambar, penjelasan konsep, penerapan nyata, dan rubrik — boleh menuntut penyediaan benda fisik, pemutaran bunyi, atau peragaan gerakan | Aturan yang hanya tertulis di dokumen akan dilanggar lagi; nomor 66 adalah buktinya, dilakukan oleh pihak yang menulis aturannya sendiri. Invarian ini menjadikan batas pada definisi dapat ditegakkan mesin, dan dijalankan pada tahap yang membatalkan penulisan berkas. Diuji dengan menyisipkan satu panduan yang berbunyi "Sediakan 5 kelereng asli": invarian menolaknya dan menyebut kata pemicunya |

Seluruh 3.480 soal dibentuk ulang melalui alur empat tahap. Diukur sesudah nomor 64 sampai 67: nol rumusan TP, KM, maupun indikator yang menuntut modalitas di luar teks dan gambar, dari 35 + 85 + 87 rumusan yang disisir; nol soal yang teksnya menuntut bahan di luar lingkup, dari 3.480 soal yang disisir; pemeriksaan config bersih; pemeriksaan data bersih; determinisme 87 dari 87; dan keempat dokumen tetap utuh dengan nol baris tabel salah kolom. Enam label jenis stimulus pada data tetap seperti sebelumnya — Gambar 2.000, Kombinasi 480, Kalimat matematika 360, Lambang bilangan 320, Teks cerita 240, Data 80 — karena keenamnya memang penamaan khusus di bawah teks dan gambar, bukan jenis tambahan.

**Keputusan pengguna** (bagian 4 aturan 8): penulisan batas stimulus ke dalam definisi TP, KM, dan Indikator, serta perubahan rumusan TP `B.4` dan `B.5` Kelas 1, disetujui dengan alasan stimulus hanya ada dua jenis yaitu teks/kalimat dan gambar.
