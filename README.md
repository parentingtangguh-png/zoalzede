# Bank Soal Matematika

Repositori ini menyimpan bank soal dan situs statis untuk menelusuri soal melalui browser.

## Menjalankan situs secara lokal

Bangun berkas situs dan aset SVG:

```powershell
python soal_generator/build_pages.py
```

Lalu sajikan folder `dist` melalui server HTTP lokal, misalnya:

```powershell
python -m http.server 8000 --directory dist
```

Buka `http://localhost:8000` di browser. Situs memakai `fetch`, sehingga perlu dibuka melalui server HTTP, bukan langsung dari `file://`.

## GitHub Pages

Workflow di `.github/workflows/pages.yml` membangun situs dari data dalam `soal/` dan menerbitkan folder `dist` ke GitHub Pages setiap kali data atau kode situs berubah di branch `main`. Di pengaturan repositori, pilih **Settings → Pages → Build and deployment → Source: GitHub Actions**.

Situs menampilkan soal dan stimulus. Panduan orang tua, rubrik, serta spesifikasi visual tampil setelah **Mode orang tua** diaktifkan.
