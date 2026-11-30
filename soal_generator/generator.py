Warning: truncated output (original token count: 56505)
Total output lines: 4608

"""
Generator soal untuk Bank Soal Zoalzede
Mencegah duplikasi dengan mengalokasikan kombinasi parameter sekali saja untuk
seluruh bank soal: lihat alokasi_kombinasi() dan keluarga_isi().
"""
import json, random, hashlib, re
from pathlib import Path
from visual_spec import build_asset_prompts, build_image_prompt, build_visual_spec

BASE_DIR = Path(__file__).parent.parent
SOAL_DIR = BASE_DIR / "soal"
GEN_DIR = Path(__file__).parent
CONFIG_PATH = GEN_DIR / "config.json"
REGISTRY_PATH = GEN_DIR / "registry.json"

JENIS_SOAL = ['DIA', 'PGT', 'PYN', 'CU']


class SoalTypeTidakTerdaftar(Exception):
    """Diangkat bila `soal_type` pada config tidak punya ruang parameter
    atau pembangun soal yang terdaftar.

    Sengaja berupa galat, bukan jalur cadangan yang mengisi. Generator yang
    mengisi sendiri kekosongan mengubah pekerjaan yang belum selesai menjadi
    pekerjaan yang tidak terlihat: itulah yang dulu menghasilkan 720 soal
    rangka tanpa satu pun peringatan. Pemakaian generator ini pada mata
    pelajaran atau fase lain menuntut kekeliruan konfigurasi tampak seketika.
    """

# ── bilangan Indonesia ───────────────────────────────────────────────────────
_SATUAN = ["nol","satu","dua","tiga","empat","lima","enam","tujuh","delapan",
           "sembilan","sepuluh","sebelas","dua belas","tiga belas","empat belas",
           "lima belas","enam belas","tujuh belas","delapan belas","sembilan belas"]

def bilangan_ke_kata(n):
    if 0 <= n < 20:
        return _SATUAN[n]
    if n < 100:
        puluhan = n // 10
        satuan  = n % 10
        base = ("dua puluh","tiga puluh","empat puluh","lima puluh","enam puluh",
                "tujuh puluh","delapan puluh","sembilan puluh")[puluhan-2]
        return base if satuan == 0 else f"{base} {_SATUAN[satuan]}"
    return str(n)

# ── load / save ──────────────────────────────────────────────────────────────
_config  = None
_registry = None

def load_config():
    global _config
    if _config is None:
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            _config = json.load(f)
    return _config

def load_registry():
    global _registry
    if _registry is None:
        if REGISTRY_PATH.exists():
            with open(REGISTRY_PATH, 'r', encoding='utf-8') as f:
                _registry = json.load(f)
        else:
            _registry = {}
    return _registry

def save_registry():
    # Diurutkan agar berkas tidak berubah hanya karena urutan iterasi himpunan.
    rapi = {k: sorted(_registry[k]) for k in sorted(_registry)}
    with open(REGISTRY_PATH, 'w', encoding='utf-8') as f:
        json.dump(rapi, f, ensure_ascii=False, indent=2)

# ── utility ──────────────────────────────────────────────────────────────────
def seed_base(ind_id):
    """Pangkal seed pengacak: jalur identitas TANPA awalan tingkat.

    Awalan tingkat (IDR-) sengaja dilepas agar isi soal tidak bergeser bila
    skema awalan id suatu saat diubah. Yang menentukan isi soal adalah jalur
    kompetensinya (mapel-fase-kelas-TP-KM-indikator), bukan awalan id-nya.
    """
    return ind_id.split('-', 1)[1] if '-' in ind_id else ind_id

def soal_id(ind_id, jenis, no):
    """Bentuk id soal dari id indikator.

    Setiap tingkat hierarki memakai awalannya sendiri: CP- (Capaian Pembelajaran),
    KM- (Kompetensi Mikro), IDR- (Indikator), SOA- (Soal). Karena itu awalan IDR-
    ditukar menjadi SOA- saat id soal dibentuk, bukan diwarisi apa adanya.
    """
    return f"{ind_id.replace('IDR-', 'SOA-', 1)}-{jenis}-{no:02d}"

def seeded_shuffle(lst, seed_str):
    seed = int(hashlib.md5(seed_str.encode()).hexdigest(), 16) % (2**32)
    rng  = random.Random(seed)
    out  = list(lst)
    rng.shuffle(out)
    return out

def get_pool(config, key):
    """Ambil list pool dari config global (key bisa string nama atau list)."""
    if isinstance(key, list):
        return key
    return config.get(key, [])

def make_pilihan_angka(benar, seed_str, n_max=None, n_min=0):
    """3 pilihan angka dengan posisi benar bervariasi.

    n_min=1 dipakai pada konteks pengukuran, karena panjang atau berat
    sebanyak nol satuan bukan pengecoh yang masuk akal.
    """
    if n_max is None:
        n_max = max(benar + 5, 20)
    rng = random.Random(int(hashlib.md5(seed_str.encode()).hexdigest(), 16) % 2**32)
    # Buat 2 pengecoh berbeda dari benar
    batas_bawah = min(n_min, benar)      # jangan pernah menyingkirkan jawaban benar
    candidates = list(range(max(batas_bawah, benar-3), min(n_max+1, benar+4)))
    candidates = [c for c in candidates if c != benar]
    rng.shuffle(candidates)
    w1, w2 = candidates[0], candidates[1]
    choices = [benar, w1, w2]
    rng.shuffle(choices)
    labels   = ['a', 'b', 'c']
    pilihan  = {labels[i]: choices[i] for i in range(3)}
    jawaban  = labels[choices.index(benar)]
    return pilihan, jawaban

def make_pilihan_teks(benar_idx, options, seed_str):
    """3 pilihan teks, posisi benar bervariasi."""
    rng = random.Random(int(hashlib.md5(seed_str.encode()).hexdigest(), 16) % 2**32)
    choices = list(options)
    rng.shuffle(choices)
    labels  = ['a', 'b', 'c']
    pilihan = {labels[i]: choices[i] for i in range(len(choices))}
    jawaban = labels[choices.index(options[benar_idx])]
    return pilihan, jawaban

# ── parameter space per soal_type ────────────────────────────────────────────

def space_kumpulan_benda(cfg, jenis_p, benda_pool):
    n_min, n_max = jenis_p['n_min'], jenis_p['n_max']
    return [(b, n) for b in benda_pool for n in range(n_min, n_max+1)]

def space_subitasi(cfg, jenis_p, benda_pool):
    n_min, n_max = jenis_p['n_min'], jenis_p['n_max']
    # (benda, n, susunan)
    # Susunan ikut menentukan soal. Mengenali banyaknya benda sekilas, tanpa
    # menghitung satu per satu, justru bergantung pada bagaimana benda itu
    # tertata: susunan dadu dikenali lebih cepat daripada sebaran acak. Satu
    # jumlah yang sama dengan susunan berbeda karena itu adalah soal berbeda.
    susunan = ['pola dadu', 'acak', 'sebaris']
    return [(b, n, s) for b in benda_pool for n in range(n_min, n_max+1) for s in susunan]

def space_perbandingan(cfg, jenis_p, benda_pool):
    combos = []
    sel_min = jenis_p.get('selisih_min', 0)
    sel_max = jenis_p.get('selisih_max', 10)
    n_min   = jenis_p.get('n_min', 1)
    n_max   = jenis_p.get('n_max', 10)
    for bl in benda_pool:
        for br in benda_pool:
            for nl in range(n_min, n_max+1):
                for nr in range(n_min, n_max+1):
                    if nl == nr and sel_min > 0:
                        continue
                    s = abs(nl - nr)
                    if s < sel_min or s > sel_max:
                        continue
                    combos.append((bl, nl, br, nr))
    return combos

# Media tempat lambang bilangan dituliskan. Bagian 3.7 aturan 3 menyebut
# "objek yang digunakan" sebagai variasi antarsoal yang sah, dan indikator
# B.3-KM01 Kelas 1 hanya mencakup bilangan sampai 20 — dua puluh satu lambang
# saja — sehingga tanpa sumbu kedua empat puluh soal yang berbeda tidak mungkin
# dibentuk tanpa melanggar aturan anti-duplikasi.
_MEDIA_LAMBANG = ['kartu angka', 'papan tulis', 'buku', 'stiker']

# Cara nama bilangan disampaikan kepada anak. Rumusan B.3-KM02 Kelas 1 menyebut
# nama bilangan "yang diberikan melalui sistem", tanpa membatasi caranya.
_SAJIAN_NAMA = ['balon kata', 'tertulis', 'dalam kalimat']

def space_angka_tunggal(cfg, jenis_p):
    return [(n, m) for n in range(jenis_p['n_min'], jenis_p['n_max']+1)
            for m in _MEDIA_LAMBANG]

def space_nama_bilangan(cfg, jenis_p):
    return [(n, s) for n in range(jenis_p['n_min'], jenis_p['n_max']+1)
            for s in _SAJIAN_NAMA]

def space_kumpulan_kartu(cfg, jenis_p, benda_pool):
    n_min, n_max = jenis_p['n_min'], jenis_p['n_max']
    return [(b, n) for b in benda_pool for n in range(n_min, n_max+1)]

def space_kartu_angka_tersebar(cfg, jenis_p):
    n_min  = jenis_p['n_min']
    n_max  = jenis_p['n_max']
    jumlah = jenis_p.get('jumlah_kartu', 5)
    # (angka_tengah, jumlah_kartu, nomor_pertanyaan)
    # Arah urutan dan posisi yang ditanyakan ikut masuk kombinasi, bukan diambil
    # dari nomor soal, karena rumusan B.2-KM01 menutup kedua arah: "dari bilangan
    # terkecil ke terbesar atau dari bilangan terbesar ke terkecil". Satu susunan
    # kartu yang sama dengan arah berbeda adalah soal yang berbeda, dan catatan
    # anti-duplikasi hanya dapat bekerja bila arahnya tercatat di kombinasi.
    n_tpl = len(_URUTAN_TEMPLATES) if jumlah >= 3 else 2
    return [(n, jumlah, t) for n in range(n_min, n_max+1) for t in range(n_tpl)]

def _bagian_bilangan(n, tipe):
    """Cara memecah n menjadi bagian-bagian yang digabungkan kembali.

    Dipakai indikator komposisi (B.2-KM02 Kelas 1), yang menanyakan bilangan
    hasil "penggabungan bagian-bagian bilangan". Bagian-bagian itu adalah
    informasi soal: 10 + 4 dan 7 + 7 menghasilkan bilangan yang sama tetapi
    merupakan dua soal yang berbeda, dengan tingkat kesulitan berbeda pula.
    """
    if tipe == 'puluhan_satuan':
        return [(10, n - 10)] if n > 10 else []
    if tipe == 'dua_bagian':
        return [(a, n - a) for a in range(2, n // 2 + 1) if a < 10 and n - a < 10]
    if tipe == 'tiga_bagian':
        return [(a, b, n - a - b)
                for a in range(1, n) for b in range(a, n)
                if a <= b <= n - a - b <= 9]
    hasil = []
    for t in ('puluhan_satuan', 'dua_bagian', 'tiga_bagian'):
        hasil.extend(_bagian_bilangan(n, t))
    return hasil

def space_nilai_tempat_blok(cfg, jenis_p):
    # (n, pertanyaan_tipe): 'nilai' atau 'puluhan' atau 'satuan'
    # tipe_only: list of allowed tipes — if set, restricts to those types only
    n_min, n_max = jenis_p['n_min'], jenis_p['n_max']
    tipe_only = jenis_p.get('tipe_only', None)

    bagian_tipe = jenis_p.get('bagian')
    if bagian_tipe:
        # Indikator komposisi: (n, tipe, sajian, bagian). Rumusan B.2-KM02
        # menyebut bagian-bagian itu "disajikan melalui gambar atau lambang
        # bilangan", jadi cara penyajiannya pun bagian dari soal.
        return [(n, 'nilai', sajian, bagian)
                for n in range(n_min, n_max+1)
                for bagian in _bagian_bilangan(n, bagian_tipe)
                for sajian in ('gambar', 'lambang')]

    combos = []
    for n in range(n_min, n_max+1):
        if tipe_only is None or 'nilai' in tipe_only:
            combos.append((n, 'nilai'))
        if tipe_only is None or 'satuan' in tipe_only:
            combos.append((n, 'satuan'))
        if n >= 10 and (tipe_only is None or 'puluhan' in tipe_only):
            combos.append((n, 'puluhan'))
    return combos

def space_number_bond(cfg, jenis_p):
    total_min = jenis_p['total_min']
    total_max = jenis_p['total_max']
    combos = []
    for total in range(total_min, total_max+1):
        for a in range(1, total):
            b = total - a
            if b >= 1 and a <= b:   # hindari (a,b) == (b,a)
                combos.append((total, a, b))
    return combos

def space_tabel_nilai_tempat(cfg, jenis_p):
    """(n, tipe, sajian)

    Rumusan B.2-KM04 Kelas 1 dan B.3-KM03 Kelas 2 memuat dua tugas berurutan:
    "mengidentifikasi angka pada tempat puluhan dan satuan", lalu "menentukan
    nilai yang diwakili setiap angka berdasarkan posisi tempatnya". Keduanya
    pertanyaan yang berbeda — angka di tempat puluhan pada 14 adalah 1,
    sedangkan nilai yang diwakilinya adalah 10 — jadi keduanya masuk sebagai
    tipe yang terpisah. Sajian mengikuti "melalui lambang bilangan atau gambar".
    """
    n_min, n_max = jenis_p['n_min'], jenis_p['n_max']
    combos = []
    for n in range(n_min, n_max+1):
        tipe = ['nilai', 'satuan']
        if n >= 10:
            tipe += ['puluhan', 'nilai_puluhan']
        if n % 10 != 0:
            tipe.append('nilai_satuan')
        for t in tipe:
            for sajian in ('lambang', 'gambar'):
                combos.append((n, t, sajian))
    return combos

def space_operasi(cfg, jenis_p, operasi):
    a_min    = jenis_p.get('a_min', 1)
    a_max    = jenis_p['a_max']
    b_min    = jenis_p.get('b_min', 1)
    b_max    = jenis_p['b_max']
    h_max    = jenis_p.get('hasil_max', 20)
    h_min    = jenis_p.get('hasil_min', 0)
    sisa_max = jenis_p.get('sisa_max', 20)
    combos   = []
    for a in range(a_min, a_max+1):
        for b in range(b_min, b_max+1):
            if operasi == 'penj':
                h = a + b
                if h <= h_max and h >= h_min:
                    combos.append((a, b, h))
            else:  # kur
                if a >= b:
                    h = a - b
                    if h >= 0 and h <= sisa_max:
                        combos.append((a, b, h))
    return combos

def space_dua_kumpulan(cfg, jenis_p, benda_pool, operasi):
    base = space_operasi(cfg, jenis_p, operasi)
    return [(bl, br, a, b, h)
            for bl in benda_pool
            for br in benda_pool
            for (a, b, h) in base
            if bl != br]

def space_kalimat_nb(cfg, jenis_p, operasi):
    return space_operasi(cfg, jenis_p, operasi)

def space_kumpulan_coret(cfg, jenis_p, benda_pool):
    return [(b, a, k, a-k)
            for b in benda_pool
            for a in range(jenis_p['a_min'], jenis_p['a_max']+1)
            for k in range(jenis_p['b_min'], min(jenis_p['b_max']+1, a))]

def space_teks_cerita(cfg, jenis_p, benda_pool, tokoh_pool, operasi):
    if operasi == 'campuran':
        base_penj = space_operasi(cfg, jenis_p, 'penj')
        base_kur  = space_operasi(cfg, jenis_p, 'kur')
        base = [('penj', a, b, h) for (a, b, h) in base_penj] + \
               [('kur',  a, b, h) for (a, b, h) in base_kur]
        return [(tokoh, benda, op, a, b, h)
                for tokoh in tokoh_pool
                for benda in benda_pool
                for (op, a, b, h) in base]
    base = space_operasi(cfg, jenis_p, operasi)
    return [(tokoh, benda, a, b, h)
            for tokoh in tokoh_pool
            for benda in benda_pool
            for (a, b, h) in base]

def space_teks_cerita_tulis(cfg, jenis_p, benda_pool, tokoh_pool, operasi):
    return space_teks_cerita(cfg, jenis_p, benda_pool, tokoh_pool, operasi)

def space_teks_cerita_nonrutin(cfg, jenis_p, benda_pool, tokoh_pool):
    """Masalah dua langkah: kuantitas bertambah, lalu sebagian diberikan."""
    awal = range(jenis_p['awal_min'], jenis_p['awal_max'] + 1)
    tambah = range(jenis_p['tambah_min'], jenis_p['tambah_max'] + 1)
    diberikan = range(jenis_p['diberikan_min'], jenis_p['diberikan_max'] + 1)
    batas = jenis_p.get('hasil_max', 20)
    combos = []
    for tokoh in tokoh_pool:
        for benda in benda_pool:
            for a in awal:
                for b in tambah:
                    for c in diberikan:
                        hasil = a + b - c
                        if 0 <= hasil <= batas:
                            combos.append((tokoh, benda, a, b, c, hasil))
    return combos

def space_kalimat_kotak(cfg, jenis_p, operasi):
    # posisi kotak: 'pertama' (__ op b = c) atau 'kedua' (a op __ = c)
    combos = []
    if operasi == 'penj':
        c_min = jenis_p.get('c_min', 2)
        c_max = jenis_p.get('c_max', 20)
        dk_max = jenis_p.get('diketahui_max', 15)
        for c in range(c_min, c_max+1):
            for b in range(1, min(c, dk_max+1)):
                a = c - b
                if a >= 1:
                    combos.append(('kedua', a, b, c))   # a + __ = c
                    combos.append(('pertama', a, b, c)) # __ + b = c
    else:  # kur: a - __ = c atau __ - b = c
        a_min = jenis_p.get('a_min', 2)
        a_max = jenis_p.get('a_max', 20)
        dk_max = jenis_p.get('diketahui_max', 15)
        for a in range(a_min, a_max+1):
            for b in range(1, min(a, dk_max+1)):
                c = a - b
                if c >= 0:
                    combos.append(('b', a, b, c))  # a - __ = c
                    combos.append(('a', a, b, c))  # __ - b = c
    return combos

# Letak bagian yang diarsir. Rumusan keluarga B.8 dan B.9 meminta anak
# "menunjukkan satu bagian" tertentu, jadi bagian mana yang diarsir termasuk
# informasi soal: setengah di sebelah kiri dan setengah di sebelah kanan adalah
# dua gambar berbeda yang harus dijawab sama.
_BAGIAN_DIARSIR = {
    2: ['kiri', 'kanan'],
    4: ['kiri atas', 'kanan atas', 'kiri bawah', 'kanan bawah'],
}

def space_pecahan_benda(cfg, jenis_p, benda_pool, pembagi):
    bentuk_list = jenis_p.get('bentuk', ['bulat'])
    p = jenis_p.get('pembagi', pembagi)
    if p == 'campuran_24':
        p_list = [2, 4]
    else:
        p_list = [p] if isinstance(p, int) else [pembagi]
    combos = []
    for pb in p_list:
        for b in benda_pool:
            for bentuk in bentuk_list:
                for bagian in _BAGIAN_DIARSIR.get(pb, ['kiri']):
                    # (benda, bentuk, pembagi, sama_besar, bagian_diarsir)
                    # sama_besar True = pembagian benar, False = tidak sama besar
                    combos.append((b, bentuk, pb, True, bagian))
                    combos.append((b, bentuk, pb, False, bagian))
    return combos

def space_pecahan_kumpulan(cfg, jenis_p, benda_pool, pembagi):
    n_values = jenis_p.get('n_values', [2, 4, 6, 8])
    p = jenis_p.get('pembagi', pembagi)
    if p == 'campuran_24':
        p_list = [2, 4]
    else:
        p_list = [p] if isinstance(p, int) else [pembagi]
    combos = []
    for pb in p_list:
        for n in n_values:
            if n % pb == 0:
                for b in benda_pool:
                    # (benda, n, pembagi, bagian_per_kelompok, sama_banyak)
                    combos.append((b, n, pb, n // pb, True))   # kelompok sama banyak → benar
                    combos.append((b, n, pb, n // pb, False))  # kelompok tidak sama → salah
    return combos

_ATRIBUT_POOL = {
    'warna':  ['merah', 'biru', 'kuning', 'hijau', 'ungu', 'oranye', 'putih', 'hitam'],
    'bentuk': ['bulat', 'kotak', 'segitiga', 'bintang', 'oval', 'berlian', 'hati', 'bulan sabit'],
    'ukuran': ['sangat besar', 'besar', 'sedang', 'kecil', 'sangat kecil'],
    'mixed':  ['merah', 'biru', 'bulat', 'kotak', 'besar', 'kecil', 'kuning', 'segitiga'],
}

# Jenis unsur penyusun pola — hanya dua, keduanya visual. Stimulus bank soal ini
# terbatas pada teks/kalimat dan gambar (lihat dokumen hierarki, Lampiran C bagian 7),
# sehingga unsur bunyi maupun gerakan tidak disediakan; rumusan KM dan indikator
# A.3 Kelas 2 kini berbunyi "gambar atau warna" tanpa frasa penutup terbuka.
# Jenis unsur menjadi sumbu kombinasi untuk Kelas 2, dan tetap satu nilai untuk
# Kelas 1 yang rumusannya hanya menyebut pola visual.
_UNSUR_POLA = {
    'warna':   ['merah', 'biru', 'kuning', 'hijau', 'ungu'],
    'gambar':  ['bintang', 'hati', 'bulan', 'awan', 'daun'],
}

def space_pola(cfg, jenis_p):
    """(unsur, panjang, ragam, jenis_unsur, tipe)

    Ragam membedakan pola berulang dari pola bertumbuh. Seluruh rumusan A.3 dan
    A.4 Kelas 2 menutup keduanya — "baik berupa pola berulang maupun pola visual
    bertumbuh sederhana" — sementara rumusan Kelas 1 hanya menyebut pola
    berulang, jadi Kelas 1 tidak diberi ragam bertumbuh.
    """
    tipe    = jenis_p.get('tipe_pola', 'AB')
    panjang = jenis_p.get('panjang', 6)

    # Indikator berbasis atribut menentukan sendiri kumpulan unsurnya;
    # indikator pola murni memakai jenis unsur yang ditentukan config.
    if 'atribut' in jenis_p:
        sumber = {jenis_p['atribut']: _ATRIBUT_POOL[jenis_p['atribut']][:5]}
    else:
        ju = jenis_p.get('unsur_jenis', 'warna')
        sumber = {u: _UNSUR_POLA[u] for u in ([ju] if isinstance(ju, str) else ju)}

    ragam = jenis_p.get('ragam', 'berulang')
    ragam_list = ['berulang', 'bertumbuh'] if ragam == 'mixed' else [ragam]
    tipe_list  = ['AB', 'ABC'] if tipe == 'mixed' else [tipe]

    combos = []
    for nama_unsur, pool in sumber.items():
        for t in tipe_list:
            if t == 'ABC':
                unsur_list = [(a, b, c) for a in pool for b in pool for c in pool
                              if len({a, b, c}) == 3]
            else:
                unsur_list = [(a, b) for a in pool for b in pool if a != b]
            for unsur in unsur_list:
                for r in ragam_list:
                    # Pada pola bertumbuh, yang menentukan deret adalah banyaknya
                    # unsur yang bergiliran, bukan tipe polanya: AB dan AABB
                    # menghasilkan deret yang sama. Tipe karena itu dinetralkan
                    # agar dua kombinasi yang berbeda tidak menjadi soal yang sama.
                    combos.append((unsur, panjang, r, nama_unsur,
                                   '-' if r == 'bertumbuh' else t))
    # Normalisasi di atas dapat menghasilkan kombinasi kembar; sisakan satu.
    unik, terlihat = [], set()
    for c in combos:
        if c not in terlihat:
            terlihat.add(c)
            unik.append(c)
    return unik

def _deret_pola(unsur, panjang, tipe, ragam):
    """Deret yang ditampilkan kepada anak.

    Pola berulang dikembalikan sebagai daftar unsur; pola bertumbuh sebagai
    daftar kelompok yang jumlah unsurnya bertambah satu demi satu.
    """
    if ragam == 'bertumbuh':
        n_kelompok = 3 if panjang <= 6 else 4
        return [[unsur[k % len(unsur)]] * (k + 1) for k in range(n_kelompok)]
    dasar = [unsur[0], unsur[0], unsur[1], unsur[1]] if tipe == 'AABB' else list(unsur)
    return [dasar[i % len(dasar)] for i in range(panjang)]

def _tulis_pola(deret, ragam):
    if ragam == 'bertumbuh':
        return ' | '.join(' '.join(k) for k in deret)
    return ','.join(deret)

def space_sortir(cfg, jenis_p):
    atribut = jenis_p.get('atribut', 'warna')
    pool    = _ATRIBUT_POOL.get(atribut, _ATRIBUT_POOL['mixed'])
    # Minimal tiga kelompok agar soal selalu punya tiga pilihan (a/b/c).
    jk = max(jenis_p.get('jumlah_kategori', 2), 3)
    from itertools import combinations
    kategori = [tuple(c) for c in combinations(pool, min(jk, len(pool)))]
    benda_konteks = ['bola', 'blok', 'kartu', 'kancing', 'manik']
    return [(k, b, atribut) for k in kategori for b in benda_konteks]

def space_neraca_seimbang(cfg, jenis_p):
    n_min, n_max = jenis_p['n_min'], jenis_p['n_max']
    # (n_kiri, n_kanan, seimbang): separuh kasus seimbang, separuh tidak
    combos = []
    for n in range(n_min, n_max + 1):
        combos.append((n, n, True))           # seimbang
        # tidak seimbang: sisi kanan berbeda (n+1 atau n-1)
        n_salah = n + 1 if n < n_max else n - 1
        combos.append((n, n_salah, False))
    return combos

def space_neraca_operasi(cfg, jenis_p, operasi):
    # (a, b, h, kanan, setara): setara=True → kanan==h; setara=False → kanan≠h
    base = space_operasi(cfg, jenis_p, operasi)
    combos = []
    for (a, b, h) in base:
        combos.append((a, b, h, h, True))                      # setara
        kanan_salah = h + 1 if h < jenis_p.get('hasil_max', 20) else h - 1
        combos.append((a, b, h, kanan_salah, False))            # tidak setara
    return combos

def space_bangun_datar(cfg, jenis_p):
    """(susunan_bangun, tata_letak, bangun_yang_ditanyakan)

    Bangun mana yang ditanyakan adalah bagian soal, bukan hiasan: satu grid
    yang sama dengan pertanyaan tentang bangun berbeda adalah soal berbeda.
    Sebelumnya bangun itu diundi dari nomor soal, sehingga lepas dari kendali
    catatan anti-duplikasi.
    """
    susunan = jenis_p.get('susunan', '2x2')
    jml = jenis_p.get('jumlah_bangun', 4)
    bangun = ['segitiga', 'persegi', 'persegi panjang', 'lingkaran']
    from itertools import permutations
    return [(p, susunan, ditanya)
            for p in permutations(bangun, min(jml, 4))
            for ditanya in p]

def space_benda_bangun(cfg, jenis_p):
    bangun = jenis_p.get('bangun', 'persegi')
    benda_map = {
        'persegi': ['ubin', 'kotak tisu', 'roti tawar', 'papan catur', 'bantal', 'cermin', 'stempel', 'kertas origami', 'kue kotak', 'lantai'],
        'persegi panjang': ['buku', 'pintu', 'penggaris', 'kartu nama', 'layar TV', 'bendera', 'amplop', 'kertas HVS', 'papan tulis', 'bantal sofa'],
        'lingkaran': ['roda', 'piring', 'koin', 'jam dinding', 'tutup botol', 'balon', 'gelang', 'pizza', 'stiker bundar', 'cermin bundar'],
        'segitiga': ['atap rumah', 'layar perahu', 'tanda jalan', 'pizza sepotong', 'topi ulang tahun', 'tanda peringatan', 'hiasan pohon natal', 'potongan semangka', 'nasi tumpeng', 'bendera segitiga']
    }
    benda = benda_map.get(bangun, ['benda'])
    return [(bangun, b) for b in benda]

# Ciri bangun datar yang boleh ditanyakan. Dua indikator memakai daftar yang
# berbeda karena rumusannya berbeda: Kelas 1 (G.1-KM03) menyebut "bentuk, jumlah
# atau karakteristik sisi, maupun jumlah atau karakteristik sudut"; Kelas 2
# (G.2-KM02) menyebut "bentuk batas, jumlah atau karakteristik sisi, jumlah titik
# sudut, atau hubungan panjang sisi". Daftar yang terpisah sekaligus membuat soal
# kedua indikator tidak mungkin bertabrakan meski bangunnya sama.
_CIRI_BANGUN = {
    'k1': ['bentuk', 'sisi', 'sudut'],
    'k2': ['batas', 'sisi', 'titik sudut', 'panjang sisi'],
}

# Bentuk bangun datar beserta jumlah sisinya dan hubungan panjang sisi yang
# dapat diamati anak. Dipakai untuk menyusun rubrik per ciri.
_SISI_BANGUN = {
    'segitiga':        (3, 'tiga sisi, panjangnya bergantung jenis segitiga'),
    'persegi':         (4, 'keempat sisinya sama panjang'),
    'persegi panjang': (4, 'sisi yang berhadapan sama panjang'),
    'lingkaran':       (0, 'tidak punya sisi lurus'),
    'jajar genjang':   (4, 'sisi yang berhadapan sama panjang dan sejajar'),
    'trapesium':       (4, 'hanya satu pasang sisi yang sejajar'),
    'layang-layang':   (4, 'dua pasang sisi berdampingan sama panjang'),
    'belah ketupat':   (4, 'keempat sisinya sama panjang'),
    'segi lima':       (5, 'kelima sisinya sama panjang bila beraturan'),
    'segi enam':       (6, 'keenam sisinya sama panjang bila beraturan'),
    'segi tujuh':      (7, 'ketujuh sisinya sama panjang bila beraturan'),
    'segi delapan':    (8, 'kedelapan sisinya sama panjang bila beraturan'),
}

_VARIAN_BANGUN = {
    'mixed': [
        ('segitiga', 'sama sisi'), ('segitiga', 'sama kaki'), ('segitiga', 'siku-siku'),
        ('persegi', 'kecil'), ('persegi', 'besar'), ('persegi', 'sedang'),
        ('persegi panjang', 'horizontal'), ('persegi panjang', 'vertikal'),
        ('lingkaran', 'kecil'), ('lingkaran', 'besar'),
    ],
    'segitiga': [('segitiga', v) for v in
        ['sama sisi', 'sama kaki', 'siku-siku', 'sembarang', 'lancip',
         'tumpul', 'kecil', 'besar', 'miring kiri', 'miring kanan']],
    'persegi': [('persegi', v) for v in
        ['kecil', 'sedang', 'besar', 'sangat kecil', 'sangat besar',
         'warna biru', 'warna merah', 'warna hijau', 'warna kuning', 'warna ungu']],
    'persegi panjang': [('persegi panjang', v) for v in
        ['horizontal lebar', 'horizontal sempit', 'vertikal tinggi', 'vertikal pendek',
         'hampir persegi', 'sangat lebar', 'sangat tinggi', 'kecil', 'sedang', 'besar']],
    # Kelas 2: empat bangun yang sudah dikenal, tetapi divariasikan pada warna,
    # ukuran, orientasi, dan proporsi seperti yang diminta rumusan G.2-KM02.
    'dasar_k2': [
        ('segitiga', 'miring'), ('segitiga', 'terbalik'),
        ('persegi', 'miring 45 derajat'), ('persegi', 'berwarna berbeda'),
        ('persegi panjang', 'miring'), ('persegi panjang', 'proporsi memanjang'),
        ('persegi panjang', 'proporsi hampir persegi'),
        ('lingkaran', 'proporsi normal'), ('lingkaran', 'berwarna berbeda'),
        ('lingkaran', 'sangat besar'),
    ],
    # Kelas 2: keluarga segiempat di luar persegi dan persegi panjang.
    'segiempat': [
        ('persegi', 'tegak'), ('persegi panjang', 'tegak'),
        ('jajar genjang', 'miring kanan'), ('jajar genjang', 'miring kiri'),
        ('jajar genjang', 'rendah'),
        ('trapesium', 'siku-siku'), ('trapesium', 'sama kaki'), ('trapesium', 'sembarang'),
        ('layang-layang', 'tinggi'), ('layang-layang', 'lebar'),
        ('belah ketupat', 'tegak'), ('belah ketupat', 'miring'),
    ],
    # Kelas 2: segi banyak sederhana.
    'segi_banyak': [
        ('segi lima', 'beraturan'), ('segi lima', 'tidak beraturan'), ('segi lima', 'tegak'),
        ('segi enam', 'beraturan'), ('segi enam', 'tidak beraturan'), ('segi enam', 'memanjang'),
        ('segi tujuh', 'beraturan'), ('segi tujuh', 'tidak beraturan'),
        ('segi delapan', 'beraturan'), ('segi delapan', 'tidak beraturan'),
    ],
    # Kelas 2: campuran seluruh keluarga, termasuk pembanding bangun lengkung.
    'mixed_k2': [
        ('segitiga', 'siku-siku terbalik'), ('segitiga', 'sembarang condong'),
        ('persegi', 'miring sedikit'), ('persegi panjang', 'proporsi lebar'),
        ('lingkaran', 'batas lengkung penuh'),
        ('jajar genjang', 'tegak lurus alas'), ('trapesium', 'terbalik'),
        ('belah ketupat', 'lebar'), ('segi lima', 'memanjang'), ('segi enam', 'tegak'),
    ],
}

def space_bangun_berlabel(cfg, jenis_p):
    """(nama_bangun, jumlah_sisi, varian, ciri_yang_ditanyakan)

    Ciri yang ditanyakan adalah bagian dari soal, bukan hiasan: rumusan kedua
    indikator menutup beberapa ciri sekaligus dan menyebut "sesuai dengan ciri
    yang ditanyakan", sehingga satu gambar yang sama dengan ciri berbeda adalah
    soal yang berbeda.
    """
    bangun = jenis_p.get('bangun', 'persegi')
    varian = _VARIAN_BANGUN.get(bangun, [(bangun, 'nor…41505 tokens truncated…l.get('wadah') == 'kumpulan benda':
            sajian = (f"Kumpulan {pb * 2} {bd} dikelompokkan menjadi {pb} kelompok "
                      f"sama banyak dalam kotak bersebelahan; satu kelompok "
                      f"ditandai mencolok")
        else:
            sajian = (f"{bd.capitalize()} berbentuk {soal.get('bentuk', '')} dibagi "
                      f"{pb} bagian sama besar dengan garis pemisah tegas; "
                      f"satu bagian diarsir mencolok")
        if soal.get('sumber') == 'nama':
            return (f"{sajian}; teks nama pecahan "
                    f"'{soal.get('nama_fraksi', '')}' ditampilkan dengan jelas pada gambar; "
                    "tersedia ruang jawaban kosong.")
        return (f"{sajian}; tanpa tulisan nama pecahan; tersedia ruang kosong "
                f"untuk jawaban.")
    if st == 'bangun_koleksi':
        return (f"Koleksi {soal.get('jumlah', 8)} bangun datar beragam jenis, ukuran, dan orientasi "
                f"tersebar acak dalam satu area; {soal.get('n_target', '')} di antaranya "
                f"{soal.get('kriteria', '')}.")
    if st == 'bangun_susun':
        return (f"{soal.get('jumlah_komponen', 2)} keping {soal.get('bangun_komponen', '')} "
                f"({soal.get('varian', '')}) berorientasi {soal.get('orientasi', '')}; keping "
                f"ditampilkan terpisah tetapi dapat disatukan tepat pada sisi-sisinya untuk "
                f"membentuk {soal.get('bangun_hasil', '')}. Jangan "
                "menampilkan gabungan, garis bentuk sasaran, atau label nama hasilnya.")
    if st == 'bangun_bagi':
        return (f"Satu {soal.get('bangun_awal', '')} ({soal.get('varian', '')}) berukuran besar; "
                f"garis putus-putus di dalamnya membaginya menjadi "
                f"{soal.get('jumlah_bagian', 2)} bagian sama besar berbentuk "
                f"{soal.get('bangun_hasil', '')}.")
    if st == 'bangun_ruang_grid':
        posisi = soal.get('posisi', 1)
        urutan = soal.get('urutan_bangun')
        if not urutan:
            bangun = soal.get('bangun', '')
            lainnya = [b for b in ('kubus', 'balok', 'kerucut', 'bola') if b != bangun]
            urutan = list(lainnya)
            urutan.insert(max(0, min(posisi - 1, 3)), bangun)
        rincian = '; '.join(f"nomor {i}: {b}" for i, b in enumerate(urutan, 1))
        return (f"{soal.get('jumlah', 4)} bangun ruang dalam susunan {soal.get('susunan', '2x2')}, "
                f"berperspektif 3D sederhana dan bernomor urut dari kiri ke kanan, lalu baris "
                f"berikutnya. Urutan bangun: {rincian}.")
    if st == 'bangun_ruang_benda':
        return (f"Satu gambar {soal.get('benda', '')} ({soal.get('varian', '')}) dengan bentuk "
                f"keseluruhan {soal.get('bangun', '')} yang dominan dan jelas; latar bersih.")
    if st == 'bangun_ruang_berlabel':
        return (f"Satu {soal.get('bangun', '')} ({soal.get('varian', '')}) dalam "
                "perspektif 3D yang jelas; permukaan, rusuk, dan titik sudut tampak "
                "tegas; tanpa label nama bagian atau jumlahnya.")
    if st == 'bangun_ruang_ciri':
        pilihan = soal.get('pilihan', {})
        isi_pilihan = '; '.join(f"{label}: {bentuk}" for label, bentuk in pilihan.items())
        return (f"Teks ciri '{soal.get('ciri', '')}' ditulis di bagian atas; tiga ilustrasi bangun "
                f"ruang berperspektif 3D berjajar di bawahnya sebagai pilihan: {isi_pilihan}.")
    if st == 'bangun_ruang_detail':
        bangun = soal.get('bangun', '')
        unsur = soal.get('unsur', '')
        nilai = soal.get('nilai', 0)
        if nilai == 0:
            return (f"Satu {bangun} ({soal.get('varian', '')}) digambar dengan bentuk geometris "
                    f"yang akurat dan batasnya jelas; bangun ini tidak memiliki {unsur}, jadi "
                    "jangan menambahkan atau menandai unsur tersebut. Tanpa label atau angka.")
        rincian_unsur = {
            'permukaan datar': "permukaan datar yang tampak dipisahkan tegas oleh garis batas",
            'permukaan lengkung': "permukaan lengkung yang tampak halus dan jelas",
            'rusuk': "garis pertemuan permukaan digambar jelas",
            'titik sudut': "titik pertemuan rusuk terlihat jelas",
            'titik puncak': "puncak bangun terlihat jelas",
        }.get(unsur, f"bagian {unsur} terlihat jelas")
        return (f"Satu {bangun} ({soal.get('varian', '')}) digambar dengan bentuk geometris "
                f"yang akurat; {rincian_unsur}. Jangan menuliskan atau menandai jumlahnya.")
    if st == 'bangun_ruang_koleksi':
        return (f"Koleksi {soal.get('jumlah', 6)} bangun ruang berbeda jenis tersebar dalam satu area "
                f"dengan perspektif 3D sederhana; {soal.get('n_target', '')} di antaranya "
                f"{soal.get('kriteria', '')}.")
    if st == 'posisi_relatif':
        return ("Ilustrasi ruangan dengan pengamat berada di sisi depan/bawah gambar dan arah "
                "kedalaman ruang terlihat jelas; "
                f"{soal.get('benda', '')} diletakkan {soal.get('relasi', '')} "
                f"{soal.get('acuan', '')} sebagai acuan.")
    if st == 'denah_grid':
        penanda = soal.get('penanda_lokasi', [])
        rincian = '; '.join(f"ikon {p['lokasi']} pada petak ke-{p['sel'] + 1}" for p in penanda)
        return (f"Petak {soal.get('ukuran', '4x4')} tanpa label koordinat baris-kolom; bintang menandai "
                f"titik mulai pada petak ke-{soal.get('awal_sel', 0) + 1}; {rincian}.")
    if st == 'durasi_aktivitas':
        return (f"Dua panel berdampingan: {soal.get('aktivitas_a', '')} dengan bilah waktu "
                f"{soal.get('durasi_a', '')} menit dan {soal.get('aktivitas_b', '')} dengan bilah "
                f"waktu {soal.get('durasi_b', '')} menit; panjang bilah sebanding dengan durasinya.")
    if st == 'turus_piktogram':
        pas = list(zip(soal.get('kategori', []), soal.get('jumlah', [])))
        mode = soal.get('mode', 'turus')
        data = "; ".join(f"{k}: {v}" for k, v in pas)
        if mode == 'piktogram':
            return (f"Tabel piktogram dengan {len(pas)} baris berlabel dan data {data}. "
                    "Gunakan satu ikon yang sama untuk satu benda dan tampilkan keterangan "
                    "'1 ikon = 1 benda'.")
        return (f"Tabel turus dengan {len(pas)} baris berlabel dan data {data}; "
                "setiap turus tegak mewakili satu benda; untuk jumlah lima atau lebih, "
                "kelompok lima ditunjukkan dengan empat garis tegak yang disilang garis kelima.")
    if st == 'sortir_kategori':
        return (f"{soal.get('benda_per_kategori', 3) * len(soal.get('kategori', []))} benda "
                f"tersebar acak dalam satu area, dapat dikelompokkan menurut "
                f"{soal.get('dasar', 'jenis benda')} ke dalam kelompok berlabel "
                f"{', '.join(soal.get('kategori', []))}; "
                f"satu {soal.get('anggota', '')} ditandai untuk dikelompokkan.")
    if st in ('data_turus', 'data_piktogram'):
        pas = list(zip(soal.get('kategori', []), soal.get('jumlah', [])))
        return (f"Tabel data mentah dua kolom (Kategori dan Jumlah) dengan {len(pas)} baris: "
                + "; ".join(f"{k} = {v}" for k, v in pas)
                + f"; disediakan area kosong bergaris untuk jawaban "
                  f"{soal.get('mode', 'turus')}.")
    return f"Gambar stimulus untuk soal {st}; lihat dokumen hierarki, Lampiran B, untuk detail."


def tambah_stimulus_gambar(soal, st, ind_cfg):
    """Tambahkan field stimulus (jenis) dan deskripsi_gambar (konten spesifik) ke setiap soal."""
    soal['stimulus']        = ind_cfg.get('jenis_stimulus', _STIMULUS_TYPE.get(st, 'Gambar'))
    soal['deskripsi_gambar'] = _deskripsi_gambar(soal, st)
    return soal


def tambah_penjelasan(soal, st, jenis, operasi):
    """PGT menerima penjelasan konsep sebelum mengerjakan; PYN menerima perluasan sesudahnya."""
    if jenis == 'PGT':
        soal['penjelasan_konsep'] = _penjelasan_pgt(soal, st, operasi)
    elif jenis == 'PYN':
        soal['penerapan_nyata']   = _penerapan_nyata_pyn(soal, st, operasi)
    return soal


# ── dispatch: space & build ──────────────────────────────────────────────────

def get_param_space(ind_id, ind_cfg, jenis, global_cfg):
    st      = ind_cfg['soal_type']
    jp      = ind_cfg['jenis_params'][jenis]
    bp_key  = ind_cfg.get('benda_pool', 'benda_umum')
    benda   = get_pool(global_cfg, bp_key)
    tokoh   = get_pool(global_cfg, ind_cfg.get('tokoh_pool', 'tokoh'))
    satuan  = get_pool(global_cfg, ind_cfg.get('satuan_pool', 'satuan_panjang'))
    operasi = ind_cfg.get('operasi', 'penj')
    pembagi = ind_cfg.get('pembagi', 2)

    if st == 'kumpulan_benda':
        return space_kumpulan_benda(global_cfg, jp, benda)
    elif st == 'subitasi':
        return space_subitasi(global_cfg, jp, benda)
    elif st == 'perbandingan':
        return space_perbandingan(global_cfg, jp, benda)
    elif st == 'angka_tunggal':
        return space_angka_tunggal(global_cfg, jp)
    elif st == 'nama_bilangan':
        return space_nama_bilangan(global_cfg, jp)
    elif st == 'kumpulan_kartu':
        return space_kumpulan_kartu(global_cfg, jp, benda)
    elif st == 'kartu_angka_tersebar':
        return space_kartu_angka_tersebar(global_cfg, jp)
    elif st == 'nilai_tempat_blok':
        return space_nilai_tempat_blok(global_cfg, jp)
    elif st == 'number_bond':
        return space_number_bond(global_cfg, jp)
    elif st == 'tabel_nilai_tempat':
        return space_tabel_nilai_tempat(global_cfg, jp)
    elif st == 'kalimat_operasi':
        base = space_operasi(global_cfg, jp, operasi)
        if ind_cfg.get('orientasi') == 'campuran':
            # Both orientations: "a + b = ___" (kanan) and "___ = a + b" (kiri)
            return [(a, b, h, 'kanan') for (a, b, h) in base] + \
                   [(a, b, h, 'kiri')  for (a, b, h) in base]
        return base
    elif st == 'dua_kumpulan_operasi':
        return space_dua_kumpulan(global_cfg, jp, benda, operasi)
    elif st == 'kalimat_nb_operasi':
        return space_kalimat_nb(global_cfg, jp, operasi)
    elif st == 'kumpulan_coret':
        return space_kumpulan_coret(global_cfg, jp, benda)
    elif st == 'teks_cerita':
        return space_teks_cerita(global_cfg, jp, benda, tokoh, operasi)
    elif st == 'teks_cerita_tulis':
        return space_teks_cerita_tulis(global_cfg, jp, benda, tokoh, operasi)
    elif st in ('teks_cerita_nonrutin',):
        return space_teks_cerita_nonrutin(global_cfg, jp, benda, tokoh)
    elif st == 'kalimat_kotak':
        return space_kalimat_kotak(global_cfg, jp, operasi)
    elif st == 'pecahan_benda':
        combos = space_pecahan_benda(global_cfg, jp, benda, pembagi)
        if ind_cfg.get('mode') == 'identifikasi':
            combos = [c for c in combos if c[3]]
        return combos
    elif st == 'pecahan_kumpulan':
        combos = space_pecahan_kumpulan(global_cfg, jp, benda, pembagi)
        if ind_cfg.get('mode') == 'identifikasi':
            combos = [(b, n, pb, bag, sama) for (b, n, pb, bag, sama) in combos if sama]
        return combos
    elif st in ('pola_visual', 'pola_salin', 'pola_lanjut', 'pola_buat', 'pola_lengkap',
                'atribut_pola', 'atribut_lanjut'):
        return space_pola(global_cfg, jp)
    elif st == 'sortir_atribut':
        return space_sortir(global_cfg, jp)
    elif st == 'neraca_seimbang':
        return space_neraca_seimbang(global_cfg, jp)
    elif st == 'neraca_operasi':
        return space_neraca_operasi(global_cfg, jp, operasi)
    elif st == 'bangun_datar_grid':
        return space_bangun_datar(global_cfg, jp)
    elif st == 'benda_bangun_datar':
        return space_benda_bangun(global_cfg, jp)
    elif st == 'bangun_berlabel':
        return space_bangun_berlabel(global_cfg, jp)
    elif st == 'perbandingan_panjang':
        return space_perbandingan_benda(global_cfg, jp, benda)
    elif st == 'neraca_miring':
        return space_neraca_miring(global_cfg, jp, benda)
    elif st == 'pengukuran_acuan':
        return space_pengukuran_acuan(global_cfg, jp, benda, satuan)
    elif st == 'pengukuran_cara':
        return space_pengukuran_cara(global_cfg, jp, benda, satuan)
    elif st in ('pengukuran_hitung', 'neraca_satuan',
                'perkiraan_panjang', 'perkiraan_berat'):
        return space_pengukuran(global_cfg, jp, benda, satuan)
    elif st == 'dua_neraca':
        return space_dua_neraca(global_cfg, jp, benda)
    elif st == 'teks_pecahan':
        return space_teks_pecahan(global_cfg, jp, benda, tokoh, pembagi)
    elif st == 'perbandingan_angka':
        return space_perbandingan_angka(global_cfg, jp)
    elif st == 'urutan_angka':
        return space_urutan_angka(global_cfg, jp)
    elif st == 'kalimat_bersesuaian':
        return space_kalimat_bersesuaian(global_cfg, jp)
    elif st == 'pecahan_gambar_tulis':
        return space_pecahan_gambar_tulis(global_cfg, jp, get_pool(global_cfg, 'benda_pecahan'))
    elif st == 'bangun_koleksi':
        return space_bangun_koleksi(global_cfg, jp)
    elif st == 'bangun_susun':
        return space_bangun_susun(global_cfg, jp)
    elif st == 'bangun_bagi':
        return space_bangun_bagi(global_cfg, jp)
    elif st == 'bangun_ruang_grid':
        return space_bangun_ruang_grid(global_cfg, jp, get_pool(global_cfg, 'bangun_ruang'))
    elif st == 'bangun_ruang_benda':
        return space_bangun_ruang_benda(global_cfg, jp, get_pool(global_cfg, 'bangun_ruang'))
    elif st == 'bangun_ruang_berlabel':
        return space_bangun_ruang_berlabel(global_cfg, jp, get_pool(global_cfg, 'bangun_ruang'))
    elif st == 'bangun_ruang_ciri':
        return space_bangun_ruang_ciri(global_cfg, jp, get_pool(global_cfg, 'bangun_ruang'))
    elif st == 'bangun_ruang_detail':
        return space_bangun_ruang_detail(global_cfg, jp, get_pool(global_cfg, 'bangun_ruang'))
    elif st == 'bangun_ruang_koleksi':
        return space_bangun_ruang_koleksi(global_cfg, jp)
    elif st == 'posisi_relatif':
        return space_posisi_relatif(global_cfg, jp)
    elif st == 'denah_grid':
        return space_denah_grid(global_cfg, jp)
    elif st == 'durasi_aktivitas':
        return space_durasi_aktivitas(global_cfg, jp)
    elif st == 'turus_piktogram':
        return space_turus_piktogram(global_cfg, jp)
    elif st == 'sortir_kategori':
        return space_sortir_kategori(global_cfg, jp)
    elif st in ('data_turus', 'data_piktogram'):
        return space_data_tabel(global_cfg, jp)
    raise SoalTypeTidakTerdaftar(
        f"soal_type '{st}' tidak punya ruang parameter terdaftar "
        f"di get_param_space (indikator {ind_id})")

def build_soal(ind_id, ind_cfg, jenis, no, combo, global_cfg):
    st       = ind_cfg['soal_type']
    operasi  = ind_cfg.get('operasi', 'penj')
    strategi = ind_cfg.get('strategi', None)

    if st == 'kumpulan_benda':
        soal = build_kumpulan_benda(ind_id, jenis, no, combo)
    elif st == 'subitasi':
        soal = build_subitasi(ind_id, jenis, no, combo, global_cfg)
    elif st == 'perbandingan':
        soal = build_perbandingan(ind_id, jenis, no, combo)
    elif st == 'angka_tunggal':
        soal = build_angka_tunggal(ind_id, jenis, no, combo)
    elif st == 'nama_bilangan':
        soal = build_nama_bilangan(ind_id, jenis, no, combo, variasi=ind_cfg.get('variasi'))
    elif st == 'kumpulan_kartu':
        soal = build_kumpulan_kartu(ind_id, jenis, no, combo)
    elif st == 'kartu_angka_tersebar':
        soal = build_kartu_angka_tersebar(ind_id, jenis, no, combo)
    elif st == 'nilai_tempat_blok':
        soal = build_nilai_tempat_blok(ind_id, jenis, no, combo)
    elif st == 'number_bond':
        soal = build_number_bond(ind_id, jenis, no, combo)
    elif st == 'tabel_nilai_tempat':
        soal = build_tabel_nilai_tempat(ind_id, jenis, no, combo)
    elif st == 'kalimat_operasi':
        soal = build_kalimat_operasi(ind_id, jenis, no, combo, operasi, strategi=strategi)
    elif st == 'dua_kumpulan_operasi':
        soal = build_dua_kumpulan_operasi(ind_id, jenis, no, combo, operasi)
    elif st == 'kalimat_nb_operasi':
        soal = build_kalimat_nb_operasi(ind_id, jenis, no, combo, operasi)
    elif st == 'kumpulan_coret':
        soal = build_kumpulan_coret(ind_id, jenis, no, combo)
    elif st == 'teks_cerita':
        soal = build_teks_cerita(ind_id, jenis, no, combo, operasi)
    elif st == 'teks_cerita_tulis':
        soal = build_teks_cerita_tulis(ind_id, jenis, no, combo, operasi)
    elif st == 'teks_cerita_nonrutin':
        kategori = ind_cfg['kategori_per_jenis'][jenis][no - 1]
        soal = build_teks_cerita_nonrutin(ind_id, jenis, no, combo, kategori)
    elif st == 'kalimat_kotak':
        soal = build_kalimat_kotak(
            ind_id, jenis, no, combo, operasi,
            konteks_cerita=bool(ind_cfg.get('konteks_cerita')))
    elif st == 'pecahan_benda':
        soal = build_pecahan_benda(ind_id, jenis, no, combo, mode=ind_cfg.get('mode'))
    elif st == 'pecahan_kumpulan':
        soal = build_pecahan_kumpulan(ind_id, jenis, no, combo, mode=ind_cfg.get('mode'))
    elif st in ('pola_visual', 'pola_salin'):
        soal = build_pola_susun(ind_id, jenis, no, combo)
    elif st in ('pola_lanjut', 'atribut_lanjut'):
        soal = build_pola_visual(ind_id, jenis, no, combo)
    elif st == 'pola_buat':
        soal = build_pola_buat(ind_id, jenis, no, combo)
    elif st in ('pola_lengkap', 'atribut_pola'):
        soal = build_pola_lengkap(ind_id, jenis, no, combo)
    elif st == 'sortir_atribut':
        soal = build_sortir_atribut(ind_id, jenis, no, combo)
    elif st == 'neraca_seimbang':
        soal = build_neraca_seimbang(ind_id, jenis, no, combo)
    elif st == 'neraca_operasi':
        soal = build_neraca_operasi(ind_id, jenis, no, combo, operasi)
    elif st == 'bangun_datar_grid':
        soal = build_bangun_datar(ind_id, jenis, no, combo)
    elif st == 'benda_bangun_datar':
        soal = build_benda_bangun(ind_id, jenis, no, combo)
    elif st == 'bangun_berlabel':
        soal = build_bangun_berlabel(ind_id, jenis, no, combo)
    elif st == 'perbandingan_panjang':
        soal = build_perbandingan_panjang(ind_id, jenis, no, combo)
    elif st == 'pengukuran_hitung':
        soal = build_pengukuran_hitung(ind_id, jenis, no, combo)
    elif st == 'pengukuran_cara':
        soal = build_pengukuran_cara(ind_id, jenis, no, combo)
    elif st == 'pengukuran_acuan':
        soal = build_pengukuran_acuan(ind_id, jenis, no, combo)
    elif st == 'neraca_satuan':
        soal = build_neraca_satuan(ind_id, jenis, no, combo)
    elif st == 'perkiraan_panjang':
        soal = build_perkiraan(ind_id, jenis, no, combo, 'panjang')
    elif st == 'perkiraan_berat':
        soal = build_perkiraan(ind_id, jenis, no, combo, 'berat')
    elif st == 'neraca_miring':
        soal = build_neraca_miring(ind_id, jenis, no, combo)
    elif st == 'dua_neraca':
        soal = build_dua_neraca(ind_id, jenis, no, combo)
    elif st == 'teks_pecahan':
        soal = build_teks_pecahan(ind_id, jenis, no, combo)
    elif st == 'perbandingan_angka':
        soal = build_perbandingan_angka(ind_id, jenis, no, combo)
    elif st == 'urutan_angka':
        soal = build_urutan_angka(ind_id, jenis, no, combo)
    elif st == 'kalimat_bersesuaian':
        soal = build_kalimat_bersesuaian(ind_id, jenis, no, combo)
    elif st == 'pecahan_gambar_tulis':
        soal = build_pecahan_gambar_tulis(ind_id, jenis, no, combo)
    elif st == 'bangun_koleksi':
        soal = build_bangun_koleksi(ind_id, jenis, no, combo)
    elif st == 'bangun_susun':
        soal = build_bangun_susun(ind_id, jenis, no, combo)
    elif st == 'bangun_bagi':
        soal = build_bangun_bagi(ind_id, jenis, no, combo)
    elif st == 'bangun_ruang_grid':
        soal = build_bangun_ruang_grid(ind_id, jenis, no, combo)
    elif st == 'bangun_ruang_benda':
        soal = build_bangun_ruang_benda(ind_id, jenis, no, combo)
    elif st == 'bangun_ruang_berlabel':
        soal = build_bangun_ruang_berlabel(ind_id, jenis, no, combo)
    elif st == 'bangun_ruang_ciri':
        soal = build_bangun_ruang_ciri(ind_id, jenis, no, combo)
    elif st == 'bangun_ruang_detail':
        soal = build_bangun_ruang_detail(ind_id, jenis, no, combo)
    elif st == 'bangun_ruang_koleksi':
        soal = build_bangun_ruang_koleksi(ind_id, jenis, no, combo)
    elif st == 'posisi_relatif':
        soal = build_posisi_relatif(ind_id, jenis, no, combo)
    elif st == 'denah_grid':
        soal = build_denah_grid(ind_id, jenis, no, combo)
    elif st == 'durasi_aktivitas':
        soal = build_durasi_aktivitas(ind_id, jenis, no, combo)
    elif st == 'turus_piktogram':
        soal = build_turus_piktogram(ind_id, jenis, no, combo)
    elif st == 'sortir_kategori':
        soal = build_sortir_kategori(ind_id, jenis, no, combo)
    elif st in ('data_turus', 'data_piktogram'):
        soal = build_data_tabel(ind_id, jenis, no, combo,
                                'turus' if st == 'data_turus' else 'piktogram')
    else:
        raise SoalTypeTidakTerdaftar(
            f"soal_type '{st}' tidak punya pembangun terdaftar "
            f"di build_soal (indikator {ind_id})")

    tambah_penjelasan(soal, st, jenis, operasi)
    tambah_stimulus_gambar(soal, st, ind_cfg)
    kategori = ind_cfg['kategori_per_jenis'][jenis][no - 1]
    soal = terapkan_kategori_dan_penilaian(
        soal, kategori, ind_cfg['penilaian'], soal_type=st)
    soal = pisahkan_pertanyaan_dari_panduan(soal)
    soal = rapikan_panduan(soal)
    soal['prompt_gambar'] = build_image_prompt(soal)
    soal['prompt_aset'] = build_asset_prompts(soal)
    soal['spesifikasi_visual'] = build_visual_spec(ind_id, st, soal)
    soal['status_visual'] = 'MENUNGGU_CHATGPT_SITES'
    return soal

# ── alokasi kombinasi untuk seluruh bank soal ────────────────────────────────

# Beberapa soal_type berbagi satu pembangun, sehingga kombinasi yang sama
# menghasilkan soal yang sama meskipun soal_type-nya tertulis berbeda. Yang
# menentukan isi soal adalah pembangunnya, bukan nama soal_type-nya.
_SATU_PEMBANGUN = {
    'pola_salin':     'pola_susun',
    'pola_visual':    'pola_susun',
    'atribut_lanjut': 'pola_lanjut',
    'atribut_pola':   'pola_lengkap',
}

# Argumen di luar kombinasi yang ikut mengubah isi soal. Dua indikator dengan
# pembangun sama tetapi argumen ini berbeda tidak dapat menghasilkan soal
# identik, jadi keduanya tidak perlu berebut kombinasi.
_ARG_ISI = {
    'nama_bilangan':        ('variasi',),
    'pecahan_benda':        ('mode',),
    'pecahan_kumpulan':     ('mode',),
    'kalimat_operasi':      ('operasi', 'strategi'),
    'dua_kumpulan_operasi': ('operasi',),
    'kalimat_nb_operasi':   ('operasi',),
    'teks_cerita':          ('operasi',),
    'teks_cerita_tulis':    ('operasi',),
    'kalimat_kotak':        ('operasi',),
    'neraca_operasi':       ('operasi',),
}

def keluarga_isi(ind_cfg):
    """Penanda kelompok indikator yang dapat menghasilkan soal identik.

    Kombinasi yang sama di dalam satu keluarga isi akan menjadi soal yang sama,
    jadi catatan anti-duplikasi dipegang per keluarga — bukan per indikator dan
    bukan per jenis, karena duplikasi justru muncul antar keduanya.
    """
    st = ind_cfg['soal_type']
    dasar = _SATU_PEMBANGUN.get(st, st)
    arg = tuple(str(ind_cfg.get(k)) for k in _ARG_ISI.get(st, ()))
    return dasar + ('|' + '|'.join(arg) if arg else '')

def _pasangkan(pasangan, kandidat, per_pasangan=10):
    """Bagikan kombinasi berbeda kepada setiap (indikator, jenis).

    Memakai pencarian jalur penambah: bila kombinasi yang dibutuhkan sudah
    dipegang pasangan lain, pemegangnya dicoba dipindah ke kombinasi lain yang
    masih bebas. Pengambilan berurutan tidak cukup — pasangan yang dilayani
    terakhir bisa kehabisan pilihan padahal keluarganya masih punya kombinasi
    bebas, dan itulah yang dulu memaksa generator memakai ulang kombinasi.
    """
    slot_milik = []
    for p in pasangan:
        slot_milik.extend([p] * per_pasangan)
    pemilik = {}                     # kombinasi -> nomor slot

    def cari(slot, dikunjungi):
        for k in kandidat[slot_milik[slot]]:
            if k in dikunjungi:
                continue
            dikunjungi.add(k)
            if k not in pemilik or cari(pemilik[k], dikunjungi):
                pemilik[k] = slot
                return True
        return False

    gagal = []
    for slot in range(len(slot_milik)):
        if not cari(slot, set()):
            gagal.append(slot_milik[slot])

    hasil = {p: [] for p in pasangan}
    for k, slot in pemilik.items():
        hasil[slot_milik[slot]].append(k)
    # Urutan nomor soal mengikuti urutan kandidat pasangan itu sendiri, supaya
    # nomor soal tidak berubah hanya karena urutan iterasi kamus.
    for p in pasangan:
        peringkat = {k: i for i, k in enumerate(kandidat[p])}
        hasil[p].sort(key=lambda k: peringkat[k])
    return hasil, gagal

_alokasi = None

def alokasi_kombinasi(global_cfg=None):
    """Sepuluh kombinasi untuk setiap (indikator, jenis) di seluruh bank soal.

    Dihitung sekaligus untuk 87 indikator dan bersifat fungsi murni dari
    config: hasilnya sama apakah satu indikator dibentuk sendirian atau
    seluruhnya sekali jalan. Karena satu kombinasi hanya boleh dipegang satu
    pasangan dalam satu keluarga isi, soal yang identik — baik antar jenis
    dalam satu indikator maupun antar indikator — tidak mungkin terbentuk.
    """
    global _alokasi
    if _alokasi is not None:
        return _alokasi
    if global_cfg is None:
        global_cfg = load_config()
    indicators = global_cfg['indicators']

    per_keluarga = {}
    for ind_id in sorted(indicators):
        per_keluarga.setdefault(keluarga_isi(indicators[ind_id]), []).append(ind_id)

    _alokasi = {}
    for kel in sorted(per_keluarga):
        ids = per_keluarga[kel]
        pasangan = [(i, j) for i in ids for j in JENIS_SOAL]
        batas = 10 * len(pasangan)      # satu slot tidak pernah butuh lebih dari ini
        kandidat = {}
        for (i, j) in pasangan:
            ruang = get_param_space(i, indicators[i], j, global_cfg)
            ruang = seeded_shuffle(ruang, f"{seed_base(i)}:{j}")
            urut, terlihat = [], set()
            for c in ruang:
                k = str(c)
                if k not in terlihat:
                    terlihat.add(k)
                    urut.append(k)
                    if len(urut) >= batas:
                        break
            kandidat[(i, j)] = urut
        bagian, gagal = _pasangkan(pasangan, kandidat)
        for p in gagal:
            print(f"  WARN {p[0]}/{p[1]}: kombinasi keluarga '{kel}' tidak cukup")
        # kembalikan ke bentuk kombinasi aslinya
        for (i, j) in pasangan:
            asli = {str(c): c for c in get_param_space(i, indicators[i], j, global_cfg)}
            _alokasi[(i, j)] = [asli[k] for k in bagian[(i, j)]]
    return _alokasi

# ── main generator ───────────────────────────────────────────────────────────

def generate_indicator(ind_id, force=False, persist_registry=True):
    """
    Generate 40 soal (10 per jenis) untuk satu indikator.
    - Jika file JSON sudah ada dan force=False, skip.
    - Kombinasi diambil dari alokasi seluruh bank soal, dan registry mencatat
      hasilnya agar dapat diperiksa kembali.
    Returns list of 40 soal dicts, atau None jika di-skip.
    """
    out_path = SOAL_DIR / f"{ind_id}.json"
    if out_path.exists() and not force:
        print(f"  SKIP {ind_id} (sudah ada)")
        return None

    global_cfg = load_config()
    indicators = global_cfg['indicators']
    if ind_id not in indicators:
        print(f"  ERROR {ind_id}: tidak ada di config")
        return None

    ind_cfg  = indicators[ind_id]
    registry = load_registry()
    bagian   = alokasi_kombinasi(global_cfg)
    soal_list = []

    for jenis in JENIS_SOAL:
        selected = bagian[(ind_id, jenis)]
        if len(selected) < 10:
            print(f"  WARN {ind_id}/{jenis}: hanya {len(selected)} combo tersedia (butuh 10)")
        registry[f"{ind_id}:{jenis}"] = [str(c) for c in selected]

        for no, combo in enumerate(selected, 1):
            soal = build_soal(ind_id, ind_cfg, jenis, no, combo, global_cfg)
            soal_list.append(soal)

    if persist_registry:
        save_registry()
    return soal_list

def save_soal_json(ind_id, soal_list):
    SOAL_DIR.mkdir(exist_ok=True)
    out_path = SOAL_DIR / f"{ind_id}.json"
    ind_cfg = load_config()['indicators'][ind_id]
    metode_per_soal = {s['metode_penilaian'] for s in soal_list}
    metode_ringkasan = (next(iter(metode_per_soal)) if len(metode_per_soal) == 1
                        else 'Bervariasi')
    data = {
        "indikator_id": ind_id,
        "metode_penilaian": metode_ringkasan,
        "total_soal": len(soal_list),
        "soal": soal_list
    }
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  SAVED {out_path.name} ({len(soal_list)} soal)")
    return out_path

def generate_and_save(ind_id, force=False):
    soal_list = generate_indicator(ind_id, force=force)
    if soal_list is not None:
        return save_soal_json(ind_id, soal_list)
    return None

if __name__ == '__main__':
    import sys
    args = sys.argv[1:]
    force = '--force' in args
    ids   = [a for a in args if not a.startswith('-')]
    if ids:
        for ind_id in ids:
            generate_and_save(ind_id.strip(), force=force)
    else:
        print("Usage: python generator.py IDR-MTK-A-K1-B.3-KM01-I01 [--force]")

