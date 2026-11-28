# Keputusan Arsitektur dan Desain — Bank Soal Fase A

## Status

- **Lingkup:** Matematika Fase A, Kelas 1 dan Kelas 2 — berlaku sebagai fondasi untuk Fase B dan C.
- **Sifat berkas:** catatan keputusan yang bersifat mengikat; setiap perubahan keputusan harus dicatat di sini beserta alasannya.
- **Tanggal penetapan:** 28 November 2026.
- **Berkas induk:** [hierarki_CP_ATP_TP_KM_Indikator.md](hierarki_CP_ATP_TP_KM_Indikator.md)

---

## 1. Metode Penilaian

**Keputusan:** Setiap soal menggunakan tepat **satu** metode penilaian — tidak ada metode "keduanya".

| Metode | Definisi | Jumlah indikator (Fase A) |
|---|---|---|
| **Otomatis** | Jawaban berupa pilihan (a/b/c), dinilai langsung oleh sistem | 66 (76%) |
| **Orang tua** | Jawaban dinilai orang tua menggunakan rubrik ceklis | 21 (24%) |

**Alasan:** Satu soal tidak bisa punya dua mekanisme penilaian sekaligus. "Keduanya" adalah keraguan desain, bukan kategori valid. Penetapan dilakukan berdasarkan kata kerja output dominan dalam rumusan indikator.

**Referensi:** [audit_stimulus_soal.md §3.3](audit_stimulus_soal.md)

---

## 2. Arsitektur Gambar

### 2.1 Keputusan utama

**Gambar soal tidak disimpan sebagai file per soal.** Gambar di-render oleh browser dari parameter JSON saat soal diakses.

**Alasan:** Pre-generating gambar per soal tidak skalabel.
- Fase A Matematika saja: 3.480 soal × ~15 KB = ~52 MB gambar
- Semua fase + semua mapel: estimasi 72.000 soal = ~1 GB gambar
- Angka ini terus bertambah setiap fase baru ditambahkan; penyimpanan statis tidak layak jangka panjang

### 2.2 Dua kategori gambar dan penanganannya

| Kategori | Proporsi | Contoh | Pendekatan |
|---|---|---|---|
| **Diagram parametrik** | ~70% soal | Kartu angka, kalimat matematika, number bond, tabel nilai tempat, pola visual, neraca, pecahan, denah grid | Canvas API di browser — di-render dari parameter JSON, tidak ada file gambar |
| **Ilustrasi konteks** | ~30% soal | Benda sehari-hari untuk konteks cerita, bangun ruang 3D | Sprite aset WebP (bukan PNG), disimpan sebagai library bersama |

### 2.3 Estimasi penyimpanan dengan arsitektur ini

| Komponen | Ukuran | Keterangan |
|---|---|---|
| Sprite aset (Blender → WebP) | ~200–400 MB | Shared lintas semua soal, semua fase, semua mapel |
| Data soal (JSON) | ~100 MB | 72.000 soal × ~1,5 KB/soal |
| Kode aplikasi | ~5 MB | HTML/JS/CSS |
| **Total** | **~300–500 MB** | Tidak bertambah dengan jumlah soal baru |

---

## 3. Teknologi Generate Gambar

### 3.1 Blender (dijalankan oleh developer, sekali jalan)

**Peran:** Generate library sprite aset 3D — objek benda sehari-hari, bangun ruang, neraca.

**Output:** PNG transparan → dikonversi ke WebP untuk produksi.

**Prinsip:** Satu file sprite (misalnya `apel.webp`) dipakai oleh ribuan soal. Blender tidak dijalankan saat pengguna mengakses soal.

**Kapan dijalankan ulang:** Hanya jika ada penambahan jenis objek baru ke library.

### 3.2 Python Pillow (dijalankan oleh developer, untuk QA dan preview)

**Peran:** Prototyping template gambar dan quality assurance lokal. Tidak dipakai di produksi.

**Alasan tidak dipakai di produksi:** Pillow membutuhkan backend Python yang berjalan per request. Ini tidak skalabel dan menambah biaya server untuk aplikasi yang melayani banyak orang tua.

### 3.3 Canvas API / SVG (berjalan di browser orang tua)

**Peran:** Render semua gambar diagram parametrik langsung di browser, dari parameter JSON soal.

**Investasi:** ~40–60 fungsi renderer JavaScript, masing-masing untuk satu jenis template visual. Estimasi pengembangan untuk Fase A: 1–2 minggu.

**Keuntungan:** Nol penyimpanan gambar per soal; renderer yang sama berlaku untuk semua fase dan mapel berikutnya.

**Referensi:** [spesifikasi_gambar_soal.md](spesifikasi_gambar_soal.md) — daftar lengkap jenis template yang mengikat gambar setiap soal, dikelompokkan per indikator.

---

## 4. Distribusi Aplikasi

**Keputusan:** Aplikasi didistribusikan sebagai **Progressive Web App (PWA) berbasis static hosting**.

| Aspek | Keputusan | Alasan |
|---|---|---|
| **Platform** | Web browser (tidak perlu install) | Orang tua cukup buka link; tidak ada hambatan instalasi |
| **Hosting** | Static CDN (Cloudflare Pages, Vercel, atau setara) | Gratis atau murah; skalabel tanpa biaya per pengguna |
| **Offline** | PWA dengan service worker untuk aset statis | Soal dan gambar bisa diakses tanpa internet setelah pertama kali dibuka; login dan sinkronisasi progres butuh koneksi |
| **Format gambar** | WebP (bukan PNG) | 30–50% lebih kecil dari PNG dengan kualitas yang sama |
| **Backend** | Tidak ada backend untuk generate gambar | Semua rendering dilakukan di browser |

**Catatan:** Backend untuk auth dan penyimpanan progres menggunakan Supabase (OTP via SMS + database). Lihat §6.1.

---

## 5. Desain UX Sesi Pengerjaan Soal

### 5.1 Alur layar (8 layar)

| # | Layar | Fungsi utama |
|---|---|---|
| 0 | **Login / Daftar** | Masuk dengan nomor HP + OTP; orang tua daftar satu kali |
| 1 | **Beranda** | Orang tua melihat skor sesi-sesi sebelumnya dan memilih topik hari ini |
| 2 | **Panduan Sesi** | Briefing singkat sebelum mulai: 10 soal, ±5–8 menit |
| 3 | **Soal — Orang Tua** | Stimulus + panduan lipat + rubrik ceklis |
| 4 | **Soal — Otomatis** | Stimulus + tiga pilihan jawaban, anak ketuk langsung |
| 5 | **Umpan Balik Benar** | Respons positif + saran kalimat orang tua ke anak |
| 6 | **Umpan Balik Salah** | Nada tidak menghukum + jawaban benar ditampilkan |
| 7 | **Ringkasan Sesi** | Skor ditampilkan apa adanya + saran jenis soal berikutnya (PGT/PYN/CU) |

**Referensi:** Prototipe interaktif [Alur Layar Bank Soal](https://claude.ai/artifact/HDB3ngUonnMJuB9tp2Gn8u) — artifact pribadi, hanya dapat dibuka oleh pemilik akun.

### 5.2 Prinsip UX yang mengikat

| Prinsip | Implementasi |
|---|---|
| **Panduan ringkas** | Panduan orang tua ≤ 2 kalimat; konkret, bukan abstrak |
| **Layar untuk dua orang** | Stimulus besar agar orang tua dan anak bisa melihat bersama |
| **Anak yang mengetuk** | Tombol pilihan berukuran besar, dirancang untuk jari anak |
| **Rubrik sederhana** | Ceklis Ya/Belum per kriteria; bukan skala 1–5 |
| **Nada hangat** | Umpan balik tidak menggunakan kata "salah"; gunakan "hampir benar" atau "coba lagi" |
| **Sesi pendek** | 10 soal per sesi, ±5–8 menit; ada progress bar yang terlihat |
| **Panduan orang tua bisa dilipat** | Agar tidak menghalangi anak melihat gambar stimulus |

### 5.3 Risiko yang harus dihindari

- Jika pengalaman terasa **seperti ujian** → orang tua dan anak akan menghindarinya.
- Jika panduan terlalu panjang → orang tua akan skip → tujuan soal tidak tercapai.
- Jika rubrik terlalu rumit → orang tua menilai tidak akurat atau malas mengisi.

---

## 6. Autentikasi, Skor, dan Alur Soal (Ditetapkan 28 November 2026)

### 6.1 Autentikasi dan penyimpanan progres

**Keputusan:** Orang tua **wajib login** menggunakan akun sederhana (nomor HP + OTP). Progres anak disimpan di cloud menggunakan **Supabase**.

**Alasan:** Memastikan data progres tidak hilang jika ganti HP atau hapus browser. Nomor HP dipilih karena lebih umum dipakai orang tua dibanding email. Supabase dipilih karena menyediakan auth (OTP via SMS) dan database dalam satu platform, dengan free tier yang cukup untuk pilot.

### 6.2 Skor penguasaan indikator

**Keputusan:** Aplikasi **menampilkan skor apa adanya** — tidak ada label "lulus/tidak lulus" atau ambang batas penguasaan. Orang tua dan guru menafsirkan sendiri skor yang ditampilkan.

**Alasan:** Menghindari label yang bisa membebani anak secara psikologis. Data skor tetap tersimpan untuk referensi orang tua.

### 6.3 Urutan soal adaptif

**Keputusan:** Urutan soal ditentukan **adaptif otomatis** berdasarkan hasil DIA:

| Hasil DIA | Jenis soal berikutnya |
|---|---|
| **100% benar** | PYN (Pengayaan) |
| **< 100% benar** | PGT (Penguatan) |

Setelah PGT atau PYN selesai, dilanjutkan ke CU (Cek Ulang). Orang tua tidak perlu memilih jenis soal secara manual.

**Alasan:** DIA yang sempurna berarti anak sudah menguasai materi dasar, sehingga layak mendapat tantangan lebih. Satu soal pun salah mengindikasikan masih ada celah yang perlu diperkuat.

### 6.4 Aksesibilitas ABK

**Keputusan:** Kebutuhan anak berkebutuhan khusus (ABK) **ditunda sepenuhnya**. Tidak dikaji pada fase ini.

**Alasan:** Fokus pada pilot dengan populasi mayoritas terlebih dahulu. Akan direvisit setelah pilot selesai dan ada data nyata dari lapangan.

---

## 7. Jenis Stimulus (Ditetapkan 29 November 2026)

**Keputusan:** Stimulus soal hanya ada **dua jenis** — **teks/kalimat** dan **gambar**. Tidak ada jenis lain: tidak ada bunyi, gerakan, video, maupun bahan yang menuntut alat di luar layar dan cetakan.

Enam label jenis stimulus pada [audit_stimulus_soal.md](audit_stimulus_soal.md) bagian 3.1 adalah penamaan khusus di bawah kedua jenis itu, bukan jenis tambahan:

| Label pada dokumen audit | Jenis | Indikator | Soal |
|---|---|---:|---:|
| Gambar | gambar | 50 | 2.000 |
| Kombinasi | gambar + teks | 12 | 480 |
| Kalimat matematika | teks | 9 | 360 |
| Lambang bilangan | teks | 8 | 320 |
| Teks cerita | teks | 6 | 240 |
| Data | teks berupa tabel | 2 | 80 |
| **Total** | | **87** | **3.480** |

**Alasan:** Bank soal ini disajikan melalui layar dan cetakan, lalu dinilai otomatis oleh sistem atau oleh orang tua dengan rubrik ceklis. Stimulus bunyi menuntut pemutar audio dan jawaban yang tidak dapat disajikan sebagai pilihan a/b/c; stimulus gerakan menuntut peragaan yang tidak dapat ditampilkan ulang secara seragam. Keduanya di luar lingkup.

**Konsekuensi yang mengikat:**

1. Rumusan KM maupun indikator tidak boleh menyebut modalitas di luar teks dan gambar, dan tidak boleh memakai frasa penutup terbuka seperti "atau jenis unsur lainnya" pada daftar modalitas — frasa itu adalah pintu masuk modalitas di luar lingkup.
2. Penambahan jenis stimulus baru adalah perubahan keputusan arsitektur: wajib dicatat di berkas ini beserta alasannya, dan menuntut peninjauan metode penilaian indikator yang terdampak.

**Referensi:** [audit_stimulus_soal.md](audit_stimulus_soal.md) bagian 3.1 · [hierarki_CP_ATP_TP_KM_Indikator.md](hierarki_CP_ATP_TP_KM_Indikator.md) bagian 1 dan 3.5

---

## 8. Batas penggunaan berkas ini

Berkas ini mencatat keputusan yang telah disepakati beserta alasannya. Jika ada keputusan yang diubah, catat keputusan baru di sini dengan tanggal dan alasan perubahan — jangan hapus keputusan lama, cukup tandai sebagai "direvisi". Ini penting agar tim pengembangan memahami mengapa suatu pendekatan dipilih dan apa konsekuensinya jika diubah.
