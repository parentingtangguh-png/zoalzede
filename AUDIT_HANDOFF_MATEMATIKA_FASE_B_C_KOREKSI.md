# Handoff audit ulang — Matematika Fase B dan C

## Snapshot yang diaudit

- Branch kerja: `codex/math-phase-bc-source-fix`.
- HEAD dasar: `61abbc92700ef89e9c6d8a3dff21f2328c33e4a2` (berasal dari sumber produksi `f83266368394af2835df42976bc788a43f921632`, ditambah commit dokumentasi; koreksi sumber masih berada di worktree).
- Fingerprint snapshot: `0261829b5720dec4170be2554c702bf9e670a6a4bd77bc81aa186ec4d3c81980`.
- File dalam fingerprint: 102; total byte: 14.982.335.
- Sidecar daftar file dan hash: `fase_bc_snapshot_manifest.json`.
- Cakupan manifest: 2.480 ID — 2.280 soal baru pada 57 indikator dan 200 soal baseline pada 5 indikator.

## Temuan Work dan perbaikan Codex

Work melaporkan 40 soal `IDR-MTK-B-K3-B.2-KM02-I01` memakai bilangan di atas batas 10.000. Akar masalah ada pada `build_phase_bc_catalog.spec_for`: mode `read_write` memakai rentang yang sesuai untuk bacaan Fase C sampai satu juta, sementara indikator ini memakai template `b_place_value` Fase B dengan batas 10.000. Jalur `_prebuilt` dan validator sebelumnya tidak memeriksa batas domain.

Codex memisahkan rentang B dari C, membatasi bilangan dan pengecoh ke rentang 1–10.000, serta menambahkan pemeriksaan domain pada ruang template, validator generator, dan audit internal. Hanya 40 soal indikator tersebut yang dibentuk ulang; ID tetap sama.

Audit Claude atas snapshot sebelumnya menemukan temuan kedua: `SOA-MTK-C-K5-A.2-KM01-I01-CU-03` memakai `□ ÷ 13 = 79`, sehingga nilai yang dicari 1.027 melampaui batas TP sampai 1.000. Akar masalahnya adalah varian `_prebuilt` di config Fase C yang tidak memeriksa batas rumusan TP. Codex mengubah varian sumber menjadi `□ ÷ 4 = 23`, nilai 92, dengan pilihan 91/92/93, lalu meregenerasi indikator agar semua hash turunannya diperbarui. Pemeriksaan batas numerik ditambahkan ke ruang template, validator soal tersimpan, dan audit internal independen.

Audit Claude berikutnya menemukan pengulangan stem+pilihan pada enam indikator: `IDR-MTK-B-K4-B.8-KM01-I01`, `IDR-MTK-B-K4-D.1-KM01-I01`, `IDR-MTK-B-K4-D.2-KM01-I01`, `IDR-MTK-C-K5-B.8-KM01-I01`, `IDR-MTK-C-K6-P.6-KM01-I01`, dan `IDR-MTK-C-K6-P.7-KM01-I01`. Temuannya berjumlah 75 butir berulang tambahan (118 soal terdampak); 75 berarti `sum(n−1)` per kelompok, sementara hitungan semua pasangan kombinatorial adalah 115. Codex menelusuri varian sumber, memperbaiki data pecahan yang setara, membedakan stem dengan nilai visual/data, dan mengubah 40 contoh indikator jenis sudut agar mencakup lancip, siku-siku, dan tumpul. Validator kedua fase serta audit internal kini memeriksa tanda tangan jenis+stem+susunan opsi tanpa bergantung pada `visual_data`.

## Prompt audit Claude — salin apa adanya

Audit ulang **seluruh** produksi soal Matematika Fase B dan C pada snapshot berikut. Jangan hanya mengaudit 40 soal yang berubah dan jangan mengandalkan keputusan audit lama.

- Branch lokal: `codex/math-phase-bc-source-fix`.
- HEAD dasar saat snapshot dibuat: `61abbc92700ef89e9c6d8a3dff21f2328c33e4a2`.
- Snapshot belum di-commit. Fingerprint yang harus cocok adalah `0261829b5720dec4170be2554c702bf9e670a6a4bd77bc81aa186ec4d3c81980` dalam `fase_bc_snapshot_manifest.json` pada worktree ini. Codex menghitung ulang sidecar setelah pemeriksaan akhir; Claude wajib mengulangi perhitungan dan mencocokkan seluruh file sebelum audit isi. Jangan memakai fingerprint audit sebelumnya.
- Sidecar: `fase_bc_snapshot_manifest.json`. Verifikasi setiap hash file, jumlah file, total byte, dan hash agregat. Jika checkout atau fingerprint berbeda, **berhenti** dan laporkan `BELUM LULUS`; jangan melanjutkan audit semantik.

Algoritme fingerprint: ambil seluruh file pada `soal_generator_fase_b/`, `soal_generator_fase_c/`, `soal_fase_b/`, `soal_fase_c/`, dan file tingkat atas `fase_bc*`. Kecualikan komponen path `__pycache__`, `build`, `dist`, `dist_fase_b`, `dist_fase_c`, file sidecar `fase_bc_snapshot_manifest.json`, dan handoff tingkat atas `AUDIT_HANDOFF*.md`. Urutkan path relatif POSIX berdasarkan byte UTF-8. Untuk setiap file catat `path`, ukuran byte, dan SHA-256 byte mentah. Serialisasikan daftar sebagai JSON UTF-8 dengan kunci terurut, pemisah `,` dan `:`, tanpa newline akhir; SHA-256 serialisasi menjadi fingerprint agregat.

Jika fingerprint cocok, audit seluruh 2.480 ID pada `fase_bc_production_manifest.json`: semua keterlacakan CP→ATP→TP→KM→indikator→soal; jumlah dan distribusi 40 soal per indikator (10 DIA, 10 PGT, 10 PYN, 10 CU); ID hilang/duplikat; kebenaran jawaban dengan perhitungan independen; penjelasan dan pengecoh; domain bilangan/satuan setiap TP/KM/indikator; duplikasi; `visual_data`, deskripsi, prompt, hash prompt/spesifikasi, dan rasio; status visual; baseline; serta isolasi generator dan keluaran Fase A.

Periksa khusus semua 40 soal `IDR-MTK-B-K3-B.2-KM02-I01`: nilai dan pilihan harus berada dalam batas TP **0–10.000**, rumusan, data, opsi, kunci, deskripsi, dan prompt harus konsisten. Periksa juga `SOA-MTK-C-K5-A.2-KM01-I01-CU-03`: persamaan `□ ÷ 4 = 23`, nilai 92 dan seluruh pilihan harus berada dalam batas TP **0–1.000**; validasi kunci dengan hitung independen dan cocokkan data, deskripsi, prompt, serta hash turunannya. Untuk enam indikator `IDR-MTK-B-K4-B.8-KM01-I01`, `IDR-MTK-B-K4-D.1-KM01-I01`, `IDR-MTK-B-K4-D.2-KM01-I01`, `IDR-MTK-C-K5-B.8-KM01-I01`, `IDR-MTK-C-K6-P.6-KM01-I01`, dan `IDR-MTK-C-K6-P.7-KM01-I01`, hitung ulang duplikasi jenis+stem+susunan opsi dengan mengabaikan `visual_data`; hasil yang diharapkan nol. Pastikan indikator C-K6-P.7 mencakup sudut lancip, siku-siku, dan tumpul serta semua kunci sesuai besar sudut. Pastikan ID indikator dan soal tidak berubah.

Jangan menyunting sumber atau membuat SVG. Kembalikan `LULUS`/`BELUM LULUS`, fingerprint hasil hitung, jumlah file/ID/soal yang benar-benar diperiksa, temuan per ID beserta bukti, jumlah isu per kategori, pengecualian, dan konfirmasi bahwa audit mencakup snapshot yang cocok. Jika lulus, gerbang berikutnya adalah Codex membuat commit dan mendorong SHA yang sama ke branch review; setelah itu Work dapat mengulang batch SVG lima indikator pada SHA baru.
