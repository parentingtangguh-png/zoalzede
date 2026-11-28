"""Pemeriksaan invarian bank soal — dijalankan generator, bukan audit manual.

Alasan berkas ini ada
---------------------
Seluruh cacat yang pernah ditemukan pada bank soal ini punya bentuk yang sama:
data lolos karena yang diperiksa adalah **bentuknya**, bukan **kesetiaannya**.
Format id benar, jumlah soal benar, pilihan a/b/c benar — sementara enam
indikator pengukuran menanyakan hal yang keliru, 63 soal identik, dan 720 soal
berupa rangka kosong. Semuanya baru tertangkap oleh pembacaan manusia.

Berkas ini memindahkan pemeriksaan itu ke dalam proses pembentukan, sehingga
generator menolak menulis data yang tidak dapat dibuktikan benar. Dua tahap:

* `periksa_config()` dijalankan **sebelum** satu soal pun dibentuk. Memeriksa
  kecocokan config terhadap kode: jenis soal terdaftar, ruang parameter cukup,
  dan setiap pembangun benar-benar membaca kombinasi yang diberikannya.
* `periksa_hasil()` dijalankan **sebelum** satu berkas pun ditulis. Memeriksa
  invarian pada data yang sudah terbentuk, termasuk yang hanya dapat dilihat
  lintas indikator seperti keunikan isi soal.

Seluruh pemeriksaan di sini agnostik mata pelajaran dan fase: tidak ada kode
mapel, nama fase, jumlah indikator, maupun kosakata bahasa yang dipatok. Yang
dipatok hanya aturan yang berlaku di seluruh Bank Soal — lihat
`hierarki_CP_ATP_TP_KM_Indikator.md` bagian 3.5, 3.7, dan 4.
"""
import json
import re

import generator as G

# Pola id soal diturunkan dari id indikatornya sendiri, bukan dari kode mapel
# atau fase tertentu, agar berlaku juga untuk mapel dan fase lain.
_POLA_NO = re.compile(r'^(0[1-9]|10)$')

# Penanda bahwa soal masih berupa rangka. Diperiksa sebagai pola, bukan daftar
# kata, supaya rangka bentuk baru pun tertangkap.
_POLA_RANGKA = re.compile(r'TODO|belum diimplementasi|^\s*\[.*\]\s*$', re.I)

# Bahan di luar teks dan gambar. Stimulus bank soal terbatas pada teks/kalimat
# dan gambar (hierarki bagian 1, keputusan_arsitektur.md bagian 7), sehingga
# tidak ada teks soal maupun panduan yang boleh menuntut orang tua menyediakan
# benda fisik, memperdengarkan bunyi, atau memperagakan gerakan.
_POLA_LUAR_LINGKUP = {
    'menyediakan benda fisik': r'\bsediakan\b|\bsiapkan\b|\bbenda konkret\b|'
                              r'\bbenda nyata\b|\balat peraga\b|\bmanipulatif\b',
    'memperdengarkan bunyi':   r'\bbunyikan\b|\bperdengarkan\b|\btepuk tangan\b|'
                              r'\bketuk\b|\birama\b',
    'memperagakan gerakan':    r'\bperagakan\b|\btirukan\b|\bmelompat\b|\bjongkok\b',
}

# Field yang sampai ke orang tua atau anak, dan karena itu terikat batas di atas.
_FIELD_TERBACA = ('pertanyaan', 'panduan', 'deskripsi_gambar',
                  'penjelasan_konsep', 'penerapan_nyata')

SOAL_PER_JENIS = 10
PENILAIAN_SAH  = ('Otomatis', 'Orang tua')
KATEGORI_SAH   = ('I', 'II', 'III')

# Field yang tidak menentukan isi soal: diabaikan saat membandingkan dua soal.
# `jenis` ikut diabaikan karena dua soal yang hanya berbeda jenisnya tetap soal
# yang sama bagi anak yang mengerjakan keduanya.
_ABAI = ('id', 'no', 'jenis', 'penjelasan_konsep', 'penerapan_nyata')


def _kunci_isi(soal):
    return json.dumps({k: v for k, v in soal.items() if k not in _ABAI},
                      sort_keys=True, ensure_ascii=False)


# ── tahap 1: config terhadap kode ────────────────────────────────────────────

def periksa_config(cfg=None):
    """Masalah pada config yang membuatnya tidak dapat dibentuk dengan benar.

    Mengembalikan daftar kalimat masalah; daftar kosong berarti config sehat.
    """
    cfg = cfg or G.load_config()
    ind = cfg.get('indicators') or {}
    masalah = []

    if not ind:
        return ["config tidak memuat satu pun indikator pada kunci 'indicators'"]

    # C1–C3: kelengkapan dan nilai yang sah
    for i in sorted(ind):
        v = ind[i]
        for kunci in ('soal_type', 'penilaian', 'kategori', 'jenis_params'):
            if kunci not in v:
                masalah.append(f"{i}: kunci '{kunci}' tidak ada di config")
        if v.get('penilaian') not in PENILAIAN_SAH:
            masalah.append(f"{i}: penilaian '{v.get('penilaian')}' bukan "
                           f"salah satu dari {PENILAIAN_SAH}")
        if v.get('kategori') not in KATEGORI_SAH:
            masalah.append(f"{i}: kategori '{v.get('kategori')}' bukan "
                           f"salah satu dari {KATEGORI_SAH}")
        jp = v.get('jenis_params') or {}
        if set(jp) != set(G.JENIS_SOAL):
            masalah.append(f"{i}: jenis_params memuat {sorted(jp)}, "
                           f"harap {G.JENIS_SOAL}")
    if masalah:
        return masalah      # pemeriksaan berikutnya menuntut config yang utuh

    # C4–C6: jenis soal terdaftar, dan ruang parameternya cukup
    ruang = {}
    for i in sorted(ind):
        for j in G.JENIS_SOAL:
            try:
                r = G.get_param_space(i, ind[i], j, cfg)
            except G.SoalTypeTidakTerdaftar as e:
                masalah.append(f"{i}/{j}: {e}")
                continue
            except Exception as e:
                masalah.append(f"{i}/{j}: ruang parameter gagal dibentuk — "
                               f"{type(e).__name__}: {e}")
                continue
            kunci = {str(c) for c in r}
            if not kunci:
                masalah.append(f"{i}/{j}: ruang parameter kosong")
            ruang[(i, j)] = (r, kunci)

    for i in sorted(ind):
        gab = set()
        for j in G.JENIS_SOAL:
            if (i, j) in ruang:
                gab |= ruang[(i, j)][1]
        butuh = SOAL_PER_JENIS * len(G.JENIS_SOAL)
        if gab and len(gab) < butuh:
            masalah.append(
                f"{i}: keempat jenisnya hanya punya {len(gab)} kombinasi "
                f"berbeda, butuh {butuh} — jenis_params antar jenis terlalu "
                f"banyak tumpang tindih")

    # C7–C8: kecukupan dan keterbedaan di dalam satu keluarga isi
    keluarga = {}
    for i in sorted(ind):
        keluarga.setdefault(G.keluarga_isi(ind[i]), []).append(i)
    for kel, ids in sorted(keluarga.items()):
        gab = set()
        for i in ids:
            for j in G.JENIS_SOAL:
                if (i, j) in ruang:
                    gab |= ruang[(i, j)][1]
        butuh = SOAL_PER_JENIS * len(G.JENIS_SOAL) * len(ids)
        if gab and len(gab) < butuh:
            masalah.append(
                f"keluarga '{kel}' ({len(ids)} indikator): hanya {len(gab)} "
                f"kombinasi berbeda, butuh {butuh}")
        # dua indikator dengan parameter identik akan berebut kombinasi yang sama
        sidik = {}
        for i in ids:
            s = json.dumps(ind[i]['jenis_params'], sort_keys=True, ensure_ascii=False)
            if s in sidik:
                masalah.append(
                    f"{i} dan {sidik[s]}: jenis_params identik padahal "
                    f"keduanya di keluarga isi '{kel}' — soal keduanya akan "
                    f"berebut kombinasi yang sama")
            else:
                sidik[s] = i

    # C9: pembangun wajib membaca kombinasi yang diberikan
    masalah += _periksa_pembangun_memakai_kombinasi(cfg, ind, ruang)

    # C11: isi soal tidak boleh bergantung pada nomor soal
    masalah += _periksa_pembangun_tak_bergantung_nomor(cfg, ind, ruang)

    # C10: alokasi harus dapat memberi sepuluh kombinasi kepada setiap pasangan
    if not masalah:
        G._alokasi = None
        bagian = G.alokasi_kombinasi(cfg)
        for (i, j), dipilih in sorted(bagian.items()):
            if len(dipilih) != SOAL_PER_JENIS:
                masalah.append(f"{i}/{j}: alokasi hanya memberi {len(dipilih)} "
                               f"kombinasi, butuh {SOAL_PER_JENIS}")
    return masalah


def _periksa_pembangun_memakai_kombinasi(cfg, ind, ruang):
    """Dua kombinasi berbeda wajib menghasilkan soal yang berbeda.

    Inilah pemeriksaan yang dulu tidak ada, dan kelas cacat yang paling sering
    muncul: pembangun menerima kombinasi parameter lalu membuangnya. Akibatnya
    sepuluh kombinasi berbeda runtuh menjadi satu soal yang sama — `soal_type`
    yang dibuang pada keluarga pengukuran, varian yang dibuang pada
    `bangun_berlabel`. Diuji satu kali per jenis soal, pada nomor soal yang
    sama, sehingga perbedaan tidak mungkin datang dari nomornya.
    """
    masalah = []
    diuji = set()
    for i in sorted(ind):
        st = ind[i]['soal_type']
        if st in diuji:
            continue
        for j in G.JENIS_SOAL:
            if (i, j) not in ruang:
                continue
            daftar = ruang[(i, j)][0]
            unik, terlihat = [], set()
            for c in daftar:
                if str(c) not in terlihat:
                    terlihat.add(str(c))
                    unik.append(c)
                if len(unik) == 2:
                    break
            if len(unik) < 2:
                break
            try:
                a = G.build_soal(i, ind[i], j, 1, unik[0], cfg)
                b = G.build_soal(i, ind[i], j, 1, unik[1], cfg)
            except Exception as e:
                masalah.append(f"{i}/{j} (soal_type '{st}'): pembangun gagal — "
                               f"{type(e).__name__}: {e}")
                diuji.add(st)
                break
            if _kunci_isi(a) == _kunci_isi(b):
                masalah.append(
                    f"soal_type '{st}' (diuji pada {i}/{j}): dua kombinasi "
                    f"parameter yang berbeda menghasilkan soal yang sama — "
                    f"pembangunnya tidak membaca kombinasi yang diberikan")
            diuji.add(st)
            break
    return masalah


def _periksa_pembangun_tak_bergantung_nomor(cfg, ind, ruang):
    """Kombinasi yang sama wajib menghasilkan isi yang sama, nomor soal berapa pun.

    Nomor soal hanyalah urutan penyajian; yang menentukan isi adalah kombinasi
    parameternya. Pembangun yang mengundi sesuatu dari nomor soal membuat aspek
    itu lepas dari kendali catatan anti-duplikasi — dan di situlah beberapa cacat
    bersembunyi: arah urutan pada `urutan_angka`, templat pertanyaan pada
    `kartu_angka_tersebar`, serta nilai yang dibangkitkan ulang pada
    `build_perbandingan_panjang`. Satu kombinasi dibangun pada dua nomor yang
    berbeda; isinya harus identik.
    """
    masalah = []
    diuji = set()
    for i in sorted(ind):
        st = ind[i]['soal_type']
        if st in diuji:
            continue
        for j in G.JENIS_SOAL:
            if (i, j) not in ruang or not ruang[(i, j)][0]:
                continue
            combo = ruang[(i, j)][0][0]
            try:
                a = G.build_soal(i, ind[i], j, 1, combo, cfg)
                b = G.build_soal(i, ind[i], j, 7, combo, cfg)
            except Exception as e:
                masalah.append(f"{i}/{j} (soal_type '{st}'): pembangun gagal — "
                               f"{type(e).__name__}: {e}")
                diuji.add(st)
                break
            if _kunci_isi(a) != _kunci_isi(b):
                masalah.append(
                    f"soal_type '{st}' (diuji pada {i}/{j}): kombinasi yang sama "
                    f"menghasilkan isi berbeda pada nomor soal 1 dan 7 — "
                    f"pembangunnya mengundi sesuatu dari nomor soal")
            diuji.add(st)
            break
    return masalah


# ── tahap 2: data terhadap invarian ──────────────────────────────────────────

def periksa_hasil(data, cfg=None):
    """Masalah pada data soal yang sudah terbentuk.

    `data` adalah pemetaan id indikator ke daftar soal-nya. Pemeriksaan lintas
    indikator hanya sahih bila seluruh indikator disertakan; pemanggil yang
    membentuk sebagian wajib melengkapinya dari berkas yang sudah ada.
    """
    cfg = cfg or G.load_config()
    ind = cfg['indicators']
    masalah = []
    isi_global = {}
    id_global  = {}

    for i in sorted(data):
        if i not in ind:
            masalah.append(f"{i}: ada di data tetapi tidak ada di config")
            continue
        daftar   = data[i]
        penilaian = ind[i]['penilaian']
        harap_n  = SOAL_PER_JENIS * len(G.JENIS_SOAL)
        if len(daftar) != harap_n:
            masalah.append(f"{i}: {len(daftar)} soal, harap {harap_n}")

        per_jenis = {}
        stimulus  = set()
        for s in daftar:
            per_jenis.setdefault(s.get('jenis'), []).append(s)

            # D2: id unik dan diturunkan dari id indikatornya
            sid = s.get('id', '')
            awalan = G.soal_id(i, s.get('jenis', ''), 0)[:-2]
            if not sid.startswith(awalan) or not _POLA_NO.match(sid[-2:]):
                masalah.append(f"{i}: id soal '{sid}' tidak sesuai pola "
                               f"turunan id indikator")
            if sid in id_global:
                masalah.append(f"id soal '{sid}' dipakai dua kali "
                               f"({id_global[sid]} dan {i})")
            id_global[sid] = i

            # D3/D4: bentuk jawaban wajib cocok dengan metode penilaiannya
            if penilaian == 'Otomatis':
                pil = s.get('pilihan')
                if not isinstance(pil, dict):
                    masalah.append(f"{sid}: metode Otomatis tetapi tidak berpilihan")
                else:
                    if sorted(pil) != ['a', 'b', 'c']:
                        masalah.append(f"{sid}: kunci pilihan {sorted(pil)}, "
                                       f"harap ['a', 'b', 'c']")
                    if s.get('jawaban') not in pil:
                        masalah.append(f"{sid}: jawaban '{s.get('jawaban')}' "
                                       f"tidak ada di antara pilihannya")
                    if len(set(map(str, pil.values()))) != len(pil):
                        masalah.append(f"{sid}: ada dua pilihan yang isinya sama")
                if 'rubrik' in s:
                    masalah.append(f"{sid}: metode Otomatis tetapi berubrik")
            else:
                rub = s.get('rubrik')
                if not isinstance(rub, list) or not rub or not all(rub):
                    masalah.append(f"{sid}: metode Orang tua tetapi rubriknya "
                                   f"kosong atau bukan daftar")
                if 'pilihan' in s:
                    masalah.append(f"{sid}: metode Orang tua tetapi berpilihan")

            # D5: tidak boleh ada sisa rangka
            for kunci in ('pertanyaan', 'panduan', 'catatan'):
                nilai = s.get(kunci)
                if isinstance(nilai, str) and _POLA_RANGKA.search(nilai):
                    masalah.append(f"{sid}: field '{kunci}' masih berupa "
                                   f"rangka — {nilai[:60]!r}")
            if not s.get('panduan'):
                masalah.append(f"{sid}: panduan orang tua kosong")

            # D8: tidak menuntut bahan di luar teks dan gambar
            terbaca = ' '.join(str(s.get(f, '')) for f in _FIELD_TERBACA)
            terbaca += ' ' + ' '.join(str(r) for r in (s.get('rubrik') or []))
            for nama, pola in _POLA_LUAR_LINGKUP.items():
                ketemu = re.search(pola, terbaca, re.I)
                if ketemu:
                    masalah.append(
                        f"{sid}: teks soal menuntut {nama} "
                        f"({ketemu.group(0)!r}) — stimulus terbatas pada "
                        f"teks dan gambar")

            stimulus.add(s.get('stimulus'))

            # D7: keunikan isi di seluruh bank soal
            k = _kunci_isi(s)
            if k in isi_global:
                masalah.append(f"isi soal identik: {isi_global[k]} dan {sid}")
            else:
                isi_global[k] = sid

        # D1: sepuluh soal per jenis
        for j in G.JENIS_SOAL:
            n = len(per_jenis.get(j, []))
            if n != SOAL_PER_JENIS:
                masalah.append(f"{i}/{j}: {n} soal, harap {SOAL_PER_JENIS}")

        # D6: jenis stimulus seragam di seluruh 40 soal satu indikator
        if len(stimulus) > 1:
            masalah.append(f"{i}: jenis stimulus tidak seragam — "
                           f"{sorted(map(str, stimulus))}")
    return masalah


def periksa_berkas(cfg=None):
    """Periksa invarian pada berkas soal yang sudah tersimpan di cakram."""
    cfg = cfg or G.load_config()
    data, masalah = {}, []
    for i in sorted(cfg['indicators']):
        p = G.SOAL_DIR / f"{i}.json"
        if not p.exists():
            masalah.append(f"{i}: berkas soal belum ada")
            continue
        d = json.loads(p.read_text(encoding='utf-8'))
        if d.get('metode_penilaian') != cfg['indicators'][i]['penilaian']:
            masalah.append(f"{i}: metode_penilaian pada berkas "
                           f"('{d.get('metode_penilaian')}') tidak sama dengan config")
        if d.get('kategori_kecakapan') != cfg['indicators'][i]['kategori']:
            masalah.append(f"{i}: kategori_kecakapan pada berkas "
                           f"('{d.get('kategori_kecakapan')}') tidak sama dengan config")
        data[i] = d.get('soal', [])
    return masalah + periksa_hasil(data, cfg)


def laporkan(masalah, judul, batas=25):
    """Cetak ringkas; mengembalikan True bila tidak ada masalah."""
    if not masalah:
        print(f"  {judul}: bersih")
        return True
    print(f"  {judul}: {len(masalah)} masalah")
    for m in masalah[:batas]:
        print(f"    - {m}")
    if len(masalah) > batas:
        print(f"    ... dan {len(masalah) - batas} lagi")
    return False


if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    print("Periksa config terhadap kode")
    ok1 = laporkan(periksa_config(), "config")
    print("Periksa berkas soal yang tersimpan")
    ok2 = laporkan(periksa_berkas(), "data")
    sys.exit(0 if (ok1 and ok2) else 1)
