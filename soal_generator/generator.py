"""
Generator soal untuk Bank Soal Zoalzede
Mencegah duplikasi dengan mengalokasikan kombinasi parameter sekali saja untuk
seluruh bank soal: lihat alokasi_kombinasi() dan keluarga_isi().
"""
import json, random, hashlib, re
from pathlib import Path
from visual_spec import build_asset_prompts, build_image_prompt, build_visual_spec, image_prompt_hash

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
    varian = _VARIAN_BANGUN.get(bangun, [(bangun, 'normal')])
    ciri_pool = _CIRI_BANGUN[jenis_p.get('ciri_set', 'k1')]
    return [(nama, _SISI_BANGUN.get(nama, (4, ''))[0], v, c)
            for (nama, v) in varian for c in ciri_pool]

def space_pengukuran(cfg, jenis_p, benda_pool, satuan_pool):
    n_values = jenis_p.get('n_satuan') or list(range(jenis_p['n_min'], jenis_p['n_max']+1))
    return [(b, s, n) for b in benda_pool for s in satuan_pool for n in n_values]

_SELISIH_MAG = {'jelas': [4, 5, 6], 'sedang': [2, 3], 'kecil': [1],
                'mixed': [1, 2, 3, 4, 5, 6]}

def _delta_selisih(jenis_p):
    """Beda ukuran yang dibolehkan, termasuk nol agar jawaban 'sama' terjangkau."""
    mag = _SELISIH_MAG.get(jenis_p.get('selisih', 'mixed'), _SELISIH_MAG['mixed'])
    return [0] + [d for m in mag for d in (m, -m)]

def space_pengukuran_cara(cfg, jenis_p, benda_pool, satuan_pool):
    """(benda, satuan, n, pasangan_pengecoh)

    Pasangan cara keliru yang dibandingkan ikut masuk kombinasi. Rumusan
    P.2-KM01 menguji *cara* mengukur, sehingga kekeliruan mana yang
    disandingkan dengan cara yang benar adalah isi soal — bukan hiasan yang
    boleh diundi dari nomor soal.
    """
    from itertools import combinations
    n_salah = sum(1 for _, sah in _CARA_UKUR if not sah)
    pasangan = list(combinations(range(n_salah), 2))
    return [(b, s, n, p)
            for (b, s, n) in space_pengukuran(cfg, jenis_p, benda_pool, satuan_pool)
            for p in pasangan]

def space_perbandingan_benda(cfg, jenis_p, benda_pool):
    """Dua benda dibandingkan langsung; selisih ukuran diatur jenis_params."""
    return [(b1, b2, base, delta)
            for i, b1 in enumerate(benda_pool)
            for j, b2 in enumerate(benda_pool) if i != j
            for base in (8, 10, 12)
            for delta in _delta_selisih(jenis_p)]

def space_neraca_miring(cfg, jenis_p, benda_pool):
    return [(b1, b2, base, delta)
            for i, b1 in enumerate(benda_pool)
            for j, b2 in enumerate(benda_pool) if i != j
            for base in (8, 10, 12)
            for delta in _delta_selisih(jenis_p)]

def space_dua_neraca(cfg, jenis_p, benda_pool):
    """Dua benda dibandingkan lewat satu acuan bersama; relasi diatur jenis_params."""
    relasi = jenis_p.get('relasi', 'mixed')
    combos = []
    for i, a in enumerate(benda_pool):
        for j, b in enumerate(benda_pool):
            for k, x in enumerate(benda_pool):
                if len({i, j, k}) != 3:
                    continue
                for wx in (5, 7):
                    for wa in range(wx - 3, wx + 4):
                        for wb in range(wx - 3, wx + 4):
                            if wa < 1 or wb < 1 or wa == wx or wb == wx:
                                continue
                            if relasi == 'A>B' and not wa > wb:
                                continue
                            if relasi == 'A<B' and not wa < wb:
                                continue
                            # kedua benda di sisi acuan yang sama: butuh penalaran transitif
                            if relasi == 'mixed_transitif' and (wa > wx) != (wb > wx):
                                continue
                            combos.append((a, b, x, wa, wb, wx))
    return combos

def space_pengukuran_acuan(cfg, jenis_p, benda_pool, satuan_pool):
    """Dua benda, masing-masing diukur dengan satuan acuan yang sama."""
    n_values = jenis_p.get('n_satuan') or list(range(jenis_p['n_min'], jenis_p['n_max'] + 1))
    return [(ba, bb, s, na, nb)
            for i, ba in enumerate(benda_pool)
            for j, bb in enumerate(benda_pool) if i != j
            for s in satuan_pool
            for na in n_values
            for nb in n_values]

def space_teks_pecahan(cfg, jenis_p, benda_pool, tokoh_pool, pembagi):
    n_total_list = jenis_p.get('n_total', [4, 8])
    return [(t, b, n, pembagi, n//pembagi)
            for t in tokoh_pool for b in benda_pool
            for n in n_total_list if n % pembagi == 0]

def space_perbandingan_angka(cfg, jenis_p):
    n_min    = jenis_p.get('n_min', 0)
    n_max    = jenis_p.get('n_max', 100)
    sel_min  = jenis_p.get('selisih_min', 0)
    # Always include a==b combos: indikator requires "lebih besar, lebih kecil, atau sama"
    combos = []
    for a in range(n_min, n_max+1):
        for b in range(n_min, n_max+1):
            if abs(a-b) >= sel_min or a == b:
                combos.append((a, b))
    return combos

def space_urutan_angka(cfg, jenis_p):
    """(angka_tersebar, arah)

    Angka disajikan dalam urutan yang sudah teracak, bukan tersusun rapi:
    rumusan B.10-KM02 meminta anak *mengurutkan*, dan baris spesifikasinya
    menyebut "kartu angka tersebar acak". Sajian yang sudah tersusun membuat
    separuh soal dapat dijawab dengan menyalin apa yang tampak di layar.

    Arah yang diminta ikut masuk kombinasi karena rumusannya menyebut
    "sesuai arah yang diminta": satu himpunan angka dengan arah berbeda
    adalah dua soal yang berbeda. Hanya dengan masuk kombinasi, arah itu
    dikendalikan catatan anti-duplikasi dan bukan diundi dari nomor soal.
    """
    n_min = jenis_p.get('n_min', 0)
    n_max = jenis_p.get('n_max', 100)
    jml   = jenis_p.get('jumlah', 5)
    sample = list(range(n_min, n_max + 1))
    if len(sample) < jml:
        return []
    rng = random.Random(42)      # tetap, agar ruang parameter deterministik
    combos, terlihat = [], set()
    for _ in range(600):
        pilih = rng.sample(sample, jml)
        if pilih == sorted(pilih) or pilih == sorted(pilih, reverse=True):
            continue                 # sajian tidak boleh sudah tersusun
        for arah in ('naik', 'turun'):
            c = (tuple(pilih), arah)
            if c not in terlihat:
                terlihat.add(c)
                combos.append(c)
    return combos

def space_kalimat_bersesuaian(cfg, jenis_p):
    a_max    = jenis_p.get('a_max', 15)
    b_max    = jenis_p.get('b_max', 9)
    h_max    = jenis_p.get('hasil_max', 20)
    combos = []
    for a in range(1, a_max+1):
        for b in range(1, b_max+1):
            h = a + b
            if h <= h_max:
                combos.append((a, b, h))
            if a >= b:
                combos.append((a, b, a-b))
    return combos

# ── pustaka Kelas 2: geometri ruang, data, posisi, dan waktu ─────────────────

_VARIAN = ['merah', 'biru', 'kuning', 'hijau', 'besar', 'kecil', 'sedang', 'polos']

# (bangun, sisi_datar, permukaan_lengkung, rusuk, titik_sudut, titik_puncak)
_CIRI_RUANG = {
    'kubus':   {'datar': 6, 'lengkung': 0, 'rusuk': 12, 'sudut': 8, 'puncak': 0,
                'bentuk_sisi': 'persegi'},
    'balok':   {'datar': 6, 'lengkung': 0, 'rusuk': 12, 'sudut': 8, 'puncak': 0,
                'bentuk_sisi': 'persegi panjang'},
    'kerucut': {'datar': 1, 'lengkung': 1, 'rusuk': 1,  'sudut': 0, 'puncak': 1,
                'bentuk_sisi': 'lingkaran'},
    'bola':    {'datar': 0, 'lengkung': 1, 'rusuk': 0,  'sudut': 0, 'puncak': 0,
                'bentuk_sisi': 'tidak ada'},
}

_BENDA_RUANG = {
    'kubus':   ['dadu', 'kubus rubik', 'kotak kado berbentuk kubus'],
    'balok':   ['kotak sepatu', 'batu bata', 'kotak pasta gigi', 'buku tebal'],
    'kerucut': ['topi ulang tahun', 'cone es krim', 'terompet kertas'],
    'bola':    ['bola sepak', 'kelereng', 'jeruk', 'bola basket'],
}

# kriteria pengelompokan bangun datar: (label, fungsi penyaring tak langsung lewat nama)
_KRITERIA_DATAR = [
    ('bersisi tiga',            ['segitiga']),
    ('bersisi empat',           ['persegi', 'persegi panjang', 'jajar genjang', 'trapesium']),
    ('tidak bersudut',          ['lingkaran']),
    ('bersisi lebih dari empat',['segi lima', 'segi enam']),
]

_KRITERIA_RUANG = [
    ('punya permukaan lengkung',  ['kerucut', 'bola']),
    ('semua permukaannya datar',  ['kubus', 'balok']),
    ('punya titik sudut',         ['kubus', 'balok']),
    ('tidak punya rusuk',         ['bola']),
]

# penguraian bangun datar: (bangun_awal, jumlah_bagian, bangun_hasil)
_BAGI_DATAR = [
    ('persegi panjang', 2, 'persegi'),
    ('persegi panjang', 2, 'segitiga'),
    ('persegi panjang', 2, 'persegi panjang'),
    ('persegi',         4, 'persegi'),
    ('persegi',         4, 'segitiga'),
    ('persegi',         2, 'segitiga'),
    ('persegi panjang', 3, 'persegi panjang'),
    ('segitiga',        2, 'segitiga'),
    ('trapesium',       2, 'segitiga'),
    ('trapesium',       3, 'segitiga'),
]

# penyusunan bangun datar: (bangun_komponen, jumlah, bangun_hasil)
_SUSUN_DATAR = [
    ('segitiga siku-siku', 2, 'persegi panjang'),
    ('persegi',            2, 'persegi panjang'),
    ('segitiga sama kaki', 2, 'persegi'),
    ('segitiga siku-siku', 4, 'persegi'),
    ('persegi',            4, 'persegi'),
    ('segitiga sama sisi', 3, 'trapesium'),
    ('trapesium',          2, 'persegi panjang'),
    ('segitiga siku-siku', 3, 'trapesium'),
    ('persegi',            3, 'persegi panjang'),
    ('segitiga sama kaki', 4, 'persegi'),
]

_BENDA_POSISI = ['meja', 'kursi', 'rak buku', 'pintu', 'jendela', 'lemari', 'tempat tidur']
# hanya benda beralas yang wajar dipakai untuk relasi di atas / di bawah
_BENDA_ALAS   = ['meja', 'kursi', 'rak buku', 'lemari', 'tempat tidur']
_BENDA_TARUH  = ['buku', 'tas', 'bola', 'topi', 'botol minum', 'kotak pensil', 'sepatu']

# durasi wajar dalam menit untuk aktivitas sehari-hari
_DURASI = {
    'mandi': 10, 'makan': 20, 'belajar': 45, 'bermain': 60, 'tidur': 480,
    'jalan kaki': 15, 'menggosok gigi': 3, 'menonton televisi': 30,
}

_KATEGORI_DATA = ['buah', 'hewan', 'alat tulis', 'mainan', 'kendaraan', 'bunga']

def _ambil(lst, n):
    """n unsur pertama, diulang bila pool lebih pendek."""
    return [lst[i % len(lst)] for i in range(n)]

# ── ruang parameter Kelas 2 ──────────────────────────────────────────────────

def space_pecahan_gambar_tulis(cfg, jenis_p, benda_pool):
    """(bentuk, pembagi, benda, sumber, wadah)

    Rumusan B.9-KM02 Kelas 2 menutup dua sumber dan dua wadah sekaligus:
    simbol dituliskan "berdasarkan nama pecahan yang diberikan atau
    representasi gambar", pada "satu benda utuh maupun ... suatu kumpulan
    benda". Keduanya menjadi sumbu kombinasi karena menentukan apa yang
    dilihat anak dan apa yang ditanyakan.
    """
    pb_cfg = jenis_p.get('pembagi', 2)
    pembagi = [2, 4] if pb_cfg == 'campuran_24' else [pb_cfg]
    bentuk  = jenis_p.get('bentuk', ['bulat'])
    return [(b, pb, bd, sumber, wadah)
            for b in bentuk for pb in pembagi for bd in benda_pool
            for sumber in ['nama', 'gambar']
            for wadah in ['benda utuh', 'kumpulan benda']]

def space_bangun_koleksi(cfg, jenis_p):
    jumlah = jenis_p.get('jumlah', 8)
    return [(kr, n, jumlah, v)
            for kr, _ in _KRITERIA_DATAR
            for n in range(1, min(5, jumlah))
            for v in _VARIAN[:3]]

def space_bangun_susun(cfg, jenis_p):
    target = jenis_p.get('bangun_target', 'persegi panjang')
    komp   = jenis_p.get('komponen', 2)
    pilih  = [t for t in _SUSUN_DATAR
              if (target == 'mixed' or t[2] == target) and (komp == 'mixed' or t[1] == komp)]
    if not pilih:
        pilih = list(_SUSUN_DATAR)
    return [(kb, n, hasil, v, o)
            for (kb, n, hasil) in pilih for v in _VARIAN for o in ('mendatar', 'tegak')]

def space_bangun_bagi(cfg, jenis_p):
    bangun = jenis_p.get('bangun', 'persegi panjang')
    bagi   = jenis_p.get('pembagian', 2)
    pilih  = [t for t in _BAGI_DATAR
              if (bangun == 'mixed' or t[0] == bangun) and (bagi == 'mixed' or t[1] == bagi)]
    if not pilih:
        pilih = list(_BAGI_DATAR)
    return [(ba, n, hasil, v, o)
            for (ba, n, hasil) in pilih for v in _VARIAN for o in ('mendatar', 'tegak')]

def space_bangun_ruang_grid(cfg, jenis_p, ruang_pool):
    jumlah  = jenis_p.get('jumlah', 4)
    susunan = jenis_p.get('susunan', '2x2')
    sus     = ['2x2', 'deret', 'acak'] if susunan == 'mixed' else [susunan]
    return [(b, pos, s, jumlah)
            for b in ruang_pool
            for pos in range(1, jumlah + 1)
            for s in sus]

def space_bangun_ruang_benda(cfg, jenis_p, ruang_pool):
    bangun = jenis_p.get('bangun', 'kubus')
    daftar = ruang_pool if bangun == 'mixed' else [bangun]
    return [(bd, b, v) for b in daftar for bd in _BENDA_RUANG[b] for v in _VARIAN[:4]]

def space_bangun_ruang_berlabel(cfg, jenis_p, ruang_pool):
    bangun = jenis_p.get('bangun', 'kubus')
    daftar = ruang_pool if bangun == 'mixed' else [bangun]
    aspek  = ['bentuk keseluruhan', 'permukaan', 'titik sudut dan rusuk']
    return [(b, a, v) for b in daftar for a in aspek for v in _VARIAN[:4]]

def space_bangun_ruang_ciri(cfg, jenis_p, ruang_pool):
    bangun = jenis_p.get('bangun', 'kubus')
    daftar = ruang_pool if bangun == 'mixed' else [bangun]
    unsur  = ['datar', 'lengkung', 'rusuk', 'sudut']
    return [(b, u, v) for b in daftar for u in unsur for v in _VARIAN[:4]]

def space_bangun_ruang_detail(cfg, jenis_p, ruang_pool):
    bangun = jenis_p.get('bangun', 'kubus')
    daftar = ruang_pool if bangun == 'mixed' else [bangun]
    unsur  = ['permukaan datar', 'permukaan lengkung', 'rusuk', 'titik sudut']
    return [(b, u, v) for b in daftar for u in unsur for v in _VARIAN[:4]]

def space_bangun_ruang_koleksi(cfg, jenis_p):
    jumlah = jenis_p.get('jumlah', 6)
    return [(kr, n, jumlah, v)
            for kr, _ in _KRITERIA_RUANG
            for n in range(1, min(5, jumlah))
            for v in _VARIAN[:3]]

def space_posisi_relatif(cfg, jenis_p):
    rel_cfg = jenis_p.get('relasi', ['di atas', 'di bawah'])
    relasi  = (['di atas', 'di bawah', 'di kiri', 'di kanan', 'di depan', 'di belakang']
               if rel_cfg == 'semua' else list(rel_cfg))
    jb = jenis_p.get('jumlah_benda', 3)
    return [(bt, ba, r, jb)
            for r in relasi
            for ba in (_BENDA_ALAS if r in ('di atas', 'di bawah') else _BENDA_POSISI)
            for bt in _BENDA_TARUH
            if bt != ba]

def space_denah_grid(cfg, jenis_p):
    ukuran = jenis_p.get('ukuran', '4x4')
    n      = 5 if ukuran.startswith('5') else 4
    lang   = jenis_p.get('langkah', 2)
    langkah = [2, 3, 4] if lang == 'mixed' else [lang]
    from itertools import product
    arah_pool = ['kanan', 'kiri', 'atas', 'bawah']
    balik = {'kanan': 'kiri', 'kiri': 'kanan', 'atas': 'bawah', 'bawah': 'atas'}
    geser = {'kanan': (1, 0), 'kiri': (-1, 0), 'atas': (0, -1), 'bawah': (0, 1)}
    combos = []
    for k in langkah:
        urutan = [u for u in product(arah_pool, repeat=k)
                  if all(balik[u[i]] != u[i+1] for i in range(k-1))]
        for kol in range(n):
            for bar in range(n):
                for urut in urutan:
                    c, r = kol, bar
                    sah = True
                    for a in urut:
                        dc, dr = geser[a]
                        c, r = c + dc, r + dr
                        if not (0 <= c < n and 0 <= r < n):
                            sah = False
                            break
                    # rute yang kembali ke titik awal tidak menguji apa pun
                    if sah and (c, r) != (kol, bar):
                        combos.append((n, kol, bar, urut))
    return combos

def space_durasi_aktivitas(cfg, jenis_p):
    aa = jenis_p.get('aktivitas_a', 'mandi')
    ab = jenis_p.get('aktivitas_b', 'makan')
    selisih = jenis_p.get('selisih', 'jelas')
    nama = list(_DURASI)
    pasang = ([(x, y) for x in nama for y in nama if x != y]
              if aa == 'mixed' or ab == 'mixed' else [(aa, ab)])
    sel = ['jelas', 'sedang', 'kecil'] if selisih == 'mixed' else [selisih]
    faktor = {'jelas': 3, 'sedang': 2, 'kecil': 1}
    combos = []
    for x, y in pasang:
        for s in sel:
            for geser_a in (0, 1, 2, 3):
                for geser_b in (0, 1, 2, 'sama'):
                    combos.append((x, y, s, geser_a, geser_b, faktor[s]))
    return combos

def space_turus_piktogram(cfg, jenis_p):
    nk   = jenis_p.get('kategori', 2)
    maks = jenis_p.get('maks_per_kategori', 5)
    from itertools import product
    kategori = tuple(_ambil(_KATEGORI_DATA, nk))
    return [(kategori, jml, mode)
            for jml in product(range(1, maks + 1), repeat=nk)
            for mode in ('turus', 'piktogram')]

# Dasar pengelompokan beserta kategori dan contoh anggotanya. Rumusan D.2-KM01
# membolehkan pengelompokan "berdasarkan atribut warna, ukuran, bentuk, sifat,
# atau kriteria lainnya yang relevan", sedangkan generator sebelumnya hanya
# pernah memakai jenis benda.
_DASAR_SORTIR = {
    'jenis benda': [('buah', 'apel'), ('hewan', 'kucing'), ('alat tulis', 'pensil'),
                    ('mainan', 'bola'), ('kendaraan', 'mobil'), ('bunga', 'melati')],
    'warna':       [('merah', 'bola merah'), ('biru', 'topi biru'),
                    ('kuning', 'payung kuning'), ('hijau', 'daun hijau'),
                    ('ungu', 'balon ungu')],
    'ukuran':      [('besar', 'kotak besar'), ('sedang', 'kotak sedang'),
                    ('kecil', 'kotak kecil'), ('sangat kecil', 'kancing kecil')],
    'bentuk':      [('bulat', 'koin'), ('kotak', 'dadu'),
                    ('segitiga', 'penggaris segitiga'), ('bintang', 'stiker bintang')],
}

def space_sortir_kategori(cfg, jenis_p):
    """(dasar, kategori, target, anggota, benda_per_kategori)"""
    nk  = max(jenis_p.get('kategori', 2), 3)
    bpk = jenis_p.get('benda_per_kategori', 3)
    combos = []
    for dasar, daftar in _DASAR_SORTIR.items():
        n = len(daftar)
        if nk > n:
            continue
        for mulai in range(n):
            pilih = [daftar[(mulai + i) % n] for i in range(nk)]
            kategori = tuple(k for k, _ in pilih)
            for target, anggota in pilih:
                combos.append((dasar, kategori, target, anggota, bpk))
    return combos

def space_data_tabel(cfg, jenis_p):
    nk   = jenis_p.get('kategori', 3)
    maks = jenis_p.get('maks', 5)
    from itertools import product
    kategori = tuple(_ambil(_KATEGORI_DATA, nk))
    return [(kategori, jml) for jml in product(range(1, maks + 1), repeat=nk)]

# ── soal builders ────────────────────────────────────────────────────────────

def build_kumpulan_benda(ind_id, jenis, no, combo):
    benda, n = combo
    kata_n = bilangan_ke_kata(n)
    pertanyaan = f"Ada berapa {benda} pada gambar?"
    panduan_tpl = {
        'DIA': ("Tampilkan gambar kepada anak. Amati cara anak membilang dan menunjuk "
                "benda, lalu catat responsnya untuk dinilai dengan rubrik."),
        'PGT': ("Tampilkan gambar. Perhatikan apakah proses membilang dilakukan satu per satu "
                "tanpa ada benda yang terlewat atau dihitung dua kali."),
        'PYN': ("Tampilkan gambar. Amati strategi yang digunakan anak saat membilang, "
                "termasuk apakah ia menghitung lanjut atau mulai dari satu."),
        'CU':  ("Tampilkan gambar. Amati proses membilang; jika anak memerlukan bantuan, "
                "arahkan perhatian pada setiap benda tanpa menyebutkan jumlahnya.")
    }
    rubrik = [
        f"Anak menyebut angka {n} ({kata_n}) dengan benar",
        f"Anak menghitung {benda} satu per satu tanpa melewatkan atau mengulang"
    ]
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "benda": benda,
        "n": n,
        "pertanyaan": pertanyaan,
        "panduan": panduan_tpl[jenis],
        "rubrik": rubrik
    }

def build_subitasi(ind_id, jenis, no, combo, global_cfg):
    benda, n, susunan = combo
    if susunan == 'pola dadu':
        pola_nama = global_cfg.get('pola_dadu', {}).get(str(n), 'acak')
    elif susunan == 'sebaris':
        pola_nama = 'sebaris'
    else:
        pola_nama = 'acak'
    pertanyaan = f"Ada berapa {benda} yang kamu lihat?"
    # n_min=1: gambarnya memuat benda yang terlihat, jadi "nol" bukan pengecoh
    # yang masuk akal bagi anak.
    pilihan, jawaban = make_pilihan_angka(
        n, f"{seed_base(ind_id)}:{jenis}:{n}:{benda}:{susunan}", n_max=5, n_min=1)
    panduan_tpl = {
        'DIA': (f"Tampilkan gambar ini sebentar (2–3 detik) lalu tutup. Tanya: "
                f"'Ada berapa {benda}?' tanpa membiarkan anak menghitung satu per satu. "
                f"Jawaban benar: {n}."),
        'PGT': (f"Tampilkan gambar sebentar (1–2 detik). Minta anak menyebut jumlah {benda} "
                f"tanpa menghitung. Jawaban benar: {n}."),
        'PYN': (f"Tampilkan gambar sangat sebentar (≤ 1 detik). Tanya berapa {benda} yang terlihat. "
                f"Jawaban benar: {n}."),
        'CU':  (f"Tampilkan gambar sebentar. Minta anak menyebut jumlah {benda} sekilas. "
                f"Jawaban benar: {n}.")
    }
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "benda": benda,
        "n": n,
        "susunan": susunan,
        "pola": pola_nama,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": panduan_tpl[jenis]
    }

def build_perbandingan(ind_id, jenis, no, combo):
    bl, nl, br, nr = combo
    if nl > nr:
        jawaban = "a"
    elif nr > nl:
        jawaban = "b"
    else:
        jawaban = "c"
    # Sebut sisi kumpulan secara eksplisit. Jika jenis bendanya sama, redaksi
    # "bebek atau bebek" tidak membedakan dua kumpulan yang dibandingkan.
    pertanyaan = f"Mana yang lebih banyak, kumpulan kiri ({bl}) atau kumpulan kanan ({br})?"
    pilihan = {"a": f"Kiri ({bl}) lebih banyak",
               "b": f"Kanan ({br}) lebih banyak",
               "c": "Sama banyak"}
    if nl > nr:
        ket = f"Kiri lebih banyak: {nl} {bl} > {nr} {br}"
    elif nr > nl:
        ket = f"Kanan lebih banyak: {nr} {br} > {nl} {bl}"
    else:
        ket = f"Sama banyak: {nl} = {nr}"
    panduan = (f"Tampilkan gambar ini. Tanya: '{pertanyaan}' "
               f"Jawaban: {ket}.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "benda_kiri": bl,
        "n_kiri": nl,
        "benda_kanan": br,
        "n_kanan": nr,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": panduan
    }

_SEBUT_MEDIA = {
    'kartu angka': ('pada kartu ini', 'Tampilkan kartu angka'),
    'papan tulis': ('di papan tulis', 'Tuliskan di papan tulis angka'),
    'buku':        ('pada halaman buku ini', 'Buka buku pada halaman bertuliskan angka'),
    'stiker':      ('pada stiker ini', 'Tempelkan stiker bertuliskan angka'),
}

def build_angka_tunggal(ind_id, jenis, no, combo):
    n, media = combo
    letak, perintah = _SEBUT_MEDIA.get(media, ('pada kartu ini', 'Tampilkan kartu angka'))
    pilihan, jawaban = make_pilihan_angka(n, f"{seed_base(ind_id)}:{jenis}:{n}:{media}")
    pertanyaan = f"Angka berapa yang tertulis {letak}?"
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "n": n,
        "media": media,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"{perintah} {n}. Tanya: '{pertanyaan}' Jawaban: {n}."
    }

def build_nama_bilangan(ind_id, jenis, no, combo, variasi=None):
    n, sajian = combo
    kata = bilangan_ke_kata(n)
    if variasi == 'lambang_ke_nama':
        _cara = {
            'balon kata':    f"Tampilkan balon kata bertuliskan angka '{n}'",
            'tertulis':      f"Tampilkan kartu bertuliskan angka '{n}'",
            'dalam kalimat': f"Tampilkan kalimat tertulis 'Ada {n} benda di meja'",
        }
        rubrik = [
            f"Anak membaca lambang bilangan {n} dan menyebut '{kata}' dengan benar",
            f"Anak menuliskan nama bilangan '{kata}' dengan ejaan yang benar"
        ]
        pertanyaan = "Sebutkan atau tuliskan nama bilangan yang ditampilkan."
        panduan = (f"{_cara[sajian]}. Jika teks diperlukan untuk dibaca, bacakan teks yang "
                   "tetap terlihat. Catat respons dan nilai sesuai rubrik.")
    else:
        _cara = {
            'balon kata':    f"Tampilkan balon kata bertuliskan nama bilangan '{kata}'",
            'tertulis':      f"Tampilkan kartu bertuliskan '{kata}'",
            'dalam kalimat': f"Tampilkan kalimat tertulis 'Ibu membeli {kata} buah jeruk'",
        }
        rubrik = [
            f"Anak mengenali nama bilangan '{kata}' yang diberikan",
            f"Anak menulis lambang bilangan {n} dengan benar (tidak terbalik)"
        ]
        pertanyaan = "Tuliskan lambang bilangan yang sesuai dengan nama bilangan yang ditampilkan."
        panduan = (f"{_cara[sajian]}. Bila diperlukan, bacakan teks yang sama sambil "
                   "tetap menampilkan tulisannya. Amati tulisan anak dan nilai sesuai rubrik.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "n": n,
        "nama": kata,
        "sajian": sajian,
        "arah_baca": variasi or 'nama_ke_lambang',
        "pertanyaan": pertanyaan,
        "panduan": panduan,
        "rubrik": rubrik
    }

def build_kumpulan_kartu(ind_id, jenis, no, combo):
    benda, n = combo
    pilihan, jawaban = make_pilihan_angka(
        n, f"{seed_base(ind_id)}:{jenis}:{n}:{benda}", n_min=1)
    # KM B.3-KM03: memadankan lambang bilangan dengan banyak benda (korespondensi satu-satu)
    pertanyaan = f"Lambang bilangan mana yang cocok dengan banyak {benda} dalam gambar ini?"
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "benda": benda,
        "n": n,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan gambar {n} {benda}. {pertanyaan} Jawaban: {n}. (Minta anak mencocokkan satu-satu setiap benda dengan angka.)"
    }

_URUTAN_TEMPLATES = [
    # (template_pertanyaan, fn_jawaban, label_jawaban)
    ("Jika kartu-kartu ini diurutkan dari terkecil ke terbesar, bilangan mana yang berada di urutan pertama?",
     lambda k: min(k), "bilangan terkecil"),
    ("Jika kartu-kartu ini diurutkan dari terbesar ke terkecil, bilangan mana yang berada di urutan pertama?",
     lambda k: max(k), "bilangan terbesar"),
    ("Jika kartu-kartu ini diurutkan dari terkecil ke terbesar, bilangan mana yang berada di urutan kedua?",
     lambda k: sorted(k)[1], "bilangan terkecil kedua"),
    ("Jika kartu-kartu ini diurutkan dari terbesar ke terkecil, bilangan mana yang berada di urutan kedua?",
     lambda k: sorted(k, reverse=True)[1], "bilangan terbesar kedua"),
]

def build_kartu_angka_tersebar(ind_id, jenis, no, combo):
    n_tengah, jml, tpl_idx = combo
    rng = random.Random(int(hashlib.md5(f"{seed_base(ind_id)}:{jenis}:{n_tengah}".encode()).hexdigest(), 16) % 2**32)
    rentang = list(range(max(1, n_tengah-5), min(201, n_tengah+6)))
    rentang = [x for x in rentang if x != n_tengah]
    rng.shuffle(rentang)
    kartu = sorted([n_tengah] + rentang[:jml-1])
    # Urutan kedua hanya dapat ditanyakan bila kartunya cukup.
    if tpl_idx in (2, 3) and len(kartu) < 3:
        tpl_idx = tpl_idx % 2
    pertanyaan_tpl, fn_jwb, label = _URUTAN_TEMPLATES[tpl_idx]
    jawaban_benar = fn_jwb(kartu)
    pertanyaan = pertanyaan_tpl
    pengecoh = [k for k in kartu if k != jawaban_benar]
    rng.shuffle(pengecoh)
    opts = [jawaban_benar] + pengecoh[:2]
    pilihan, jawaban = make_pilihan_teks(0, [str(o) for o in opts], f"{seed_base(ind_id)}:{jenis}:{n_tengah}:{tpl_idx}")
    # Konversi pilihan ke int
    pilihan = {k: int(v) for k, v in pilihan.items()}
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "kartu": kartu,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan kartu angka: {kartu} (tersebar acak). {pertanyaan} Jawaban: {jawaban_benar} ({label})."
    }

def _build_komposisi_bilangan(ind_id, jenis, no, combo):
    """Bilangan yang terbentuk dari penggabungan bagian-bagiannya (B.2-KM02 K1)."""
    n, _tipe, sajian, bagian = combo
    bagian = list(bagian)
    def _rangkai(bagian_teks):
        if len(bagian_teks) <= 2:
            return " dan ".join(bagian_teks)
        return ", ".join(bagian_teks[:-1]) + ", dan " + bagian_teks[-1]

    if sajian == 'gambar':
        gugus = _rangkai([f"{b} blok" for b in bagian])
        sajian_teks = (f"Tampilkan {len(bagian)} kelompok blok yang terpisah jelas: "
                       f"{gugus}")
    else:
        # Lambang bilangan harus berada pada kartu terpisah. Menuliskannya
        # berdampingan akan terbaca sebagai satu bilangan, bukan sebagai
        # bagian-bagian yang harus digabungkan.
        gugus = _rangkai([str(b) for b in bagian])
        sajian_teks = (f"Tuliskan lambang bilangan {gugus} pada "
                       f"{len(bagian)} kartu terpisah")
    pertanyaan = ("Berapa bilangan yang terbentuk jika seluruh bagian ini "
                  "digabungkan menjadi satu?")
    pilihan, jawaban = make_pilihan_angka(
        n, f"{seed_base(ind_id)}:{jenis}:{n}:{sajian}:{bagian}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "n": n,
        "bagian": bagian,
        "sajian": sajian,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": (f"{sajian_teks}. {pertanyaan} "
                    f"Jawaban: {n} ({' + '.join(str(b) for b in bagian)} = {n}).")
    }

def build_nilai_tempat_blok(ind_id, jenis, no, combo):
    if isinstance(combo, tuple) and len(combo) == 4:
        return _build_komposisi_bilangan(ind_id, jenis, no, combo)
    n, tipe = combo if isinstance(combo, tuple) else (combo, 'nilai')
    puluhan = n // 10
    satuan  = n % 10
    if tipe == 'puluhan':
        jwb = puluhan
        pertanyaan = "Berapa banyak batang puluhan dalam gambar ini?"
    elif tipe == 'satuan':
        jwb = satuan
        pertanyaan = "Berapa banyak kubus satuan dalam gambar ini?"
    else:
        jwb = n
        pertanyaan = "Berapa bilangan yang ditunjukkan oleh blok-blok ini?"
    pilihan, jawaban = make_pilihan_angka(jwb, f"{seed_base(ind_id)}:{jenis}:{n}:{tipe}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "n": n,
        "puluhan": puluhan,
        "satuan": satuan,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan blok: {puluhan} puluhan + {satuan} satuan. {pertanyaan} Jawaban: {jwb}."
    }

def build_number_bond(ind_id, jenis, no, combo):
    total, a, b = combo
    # Kotak kosong = b (bagian kedua)
    pilihan, jawaban = make_pilihan_angka(b, f"{seed_base(ind_id)}:{jenis}:{total}:{a}")
    pertanyaan = f"Bagian yang kosong dari number bond ini adalah?"
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "total": total,
        "bagian_a": a,
        "bagian_b_kosong": b,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan number bond: {total} → {a} dan ___. {pertanyaan} Jawaban: {b}."
    }

def build_tabel_nilai_tempat(ind_id, jenis, no, combo):
    if isinstance(combo, tuple) and len(combo) == 3:
        n, tipe, sajian = combo
    else:
        n, tipe = combo if isinstance(combo, tuple) else (combo, 'nilai')
        sajian = 'lambang'
    puluhan = n // 10
    satuan  = n % 10
    if tipe == 'puluhan':
        jwb = puluhan
        pertanyaan = "Berapa angka di kolom Puluhan pada tabel ini?"
    elif tipe == 'satuan':
        jwb = satuan
        pertanyaan = "Berapa angka di kolom Satuan pada tabel ini?"
    elif tipe == 'nilai_puluhan':
        # Angkanya tidak disebutkan di pertanyaan: menyebutkannya akan membuat
        # soal menjawab dirinya sendiri, padahal yang diuji adalah bahwa angka
        # di tempat puluhan mewakili nilai sepuluh kali lipat.
        jwb = puluhan * 10
        pertanyaan = "Angka di kolom Puluhan pada tabel ini mewakili nilai berapa?"
    elif tipe == 'nilai_satuan':
        jwb = satuan
        pertanyaan = "Angka di kolom Satuan pada tabel ini mewakili nilai berapa?"
    else:
        jwb = n
        pertanyaan = "Berapa bilangan yang ditunjukkan tabel nilai tempat ini?"
    pilihan, jawaban = make_pilihan_angka(
        jwb, f"{seed_base(ind_id)}:{jenis}:{n}:{tipe}:{sajian}")
    if sajian == 'gambar':
        sajian_teks = (f"Tampilkan tabel nilai tempat berisi gambar blok: "
                       f"{puluhan} batang puluhan di kolom Puluhan dan "
                       f"{satuan} kubus satuan di kolom Satuan")
    else:
        sajian_teks = f"Tampilkan tabel nilai tempat: Puluhan={puluhan}, Satuan={satuan}"
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "n": n,
        "puluhan": puluhan,
        "satuan": satuan,
        "tipe": tipe,
        "sajian": sajian,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"{sajian_teks}. {pertanyaan} Jawaban: {jwb}."
    }

def build_kalimat_operasi(ind_id, jenis, no, combo, operasi, strategi=None):
    # combo can be (a, b, h) or (a, b, h, orient) where orient='kanan'/'kiri'
    if len(combo) == 4:
        a, b, h, orient = combo
    else:
        a, b, h = combo
        orient = 'kanan'
    if operasi == 'penj':
        if orient == 'kiri':
            teks = f"___ = {a} + {b}"
            pertanyaan = f"Berapa angka yang harus mengisi ___ agar kalimat ini benar: ___ = {a} + {b}?"
        else:
            teks = f"{a} + {b} = ___"
            if strategi == 'menghitung_lanjut':
                pertanyaan = f"Mulai dari {a}, hitung maju {b} langkah. Berapa hasilnya?"
            else:
                pertanyaan = f"Berapa hasil dari {teks}?"
    else:
        if orient == 'kiri':
            teks = f"___ = {a} − {b}"
            pertanyaan = f"Berapa angka yang harus mengisi ___ agar kalimat ini benar: ___ = {a} − {b}?"
        else:
            teks = f"{a} − {b} = ___"
            if strategi == 'menghitung_mundur':
                pertanyaan = f"Mulai dari {a}, hitung mundur {b} langkah. Berapa hasilnya?"
            else:
                pertanyaan = f"Berapa hasil dari {teks}?"
    # Nilai dan operasi sudah tampak pada stimulus; pertanyaan hanya memberi
    # tugas untuk melengkapinya. Strategi hitung lanjut/mundur tetap disebut
    # karena itulah kemampuan yang diuji pada indikator tertentu.
    if strategi == 'menghitung_lanjut':
        pertanyaan = ("Mulai dari bilangan pertama pada kalimat matematika. "
                      "Hitung maju sesuai bilangan berikutnya. Berapa hasilnya?")
    elif strategi == 'menghitung_mundur':
        pertanyaan = ("Mulai dari bilangan pertama pada kalimat matematika. "
                      "Hitung mundur sesuai bilangan pengurangnya. Berapa hasilnya?")
    else:
        pertanyaan = "Nilai berapa yang melengkapi kalimat matematika pada gambar?"
    pilihan, jawaban = make_pilihan_angka(h, f"{seed_base(ind_id)}:{jenis}:{a}:{b}:{orient}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "a": a,
        "b": b,
        "hasil": h,
        "operasi": operasi,
        "orientasi": orient,
        "kalimat": teks,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan kalimat matematika: {teks}. {pertanyaan} Jawaban: {h}."
    }

def build_dua_kumpulan_operasi(ind_id, jenis, no, combo, operasi):
    bl, br, a, b, h = combo
    if operasi == 'penj':
        pertanyaan = "Berapa jumlah seluruh benda pada gambar?"
        teks = f"{a} + {b} = ___"
    else:
        pertanyaan = "Berapa banyak benda yang tersisa pada gambar?"
        teks = f"{a} − {b} = ___"
    pilihan, jawaban = make_pilihan_angka(h, f"{seed_base(ind_id)}:{jenis}:{a}:{b}:{bl}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "benda_kiri": bl,
        "benda_kanan": br,
        "a": a,
        "b": b,
        "hasil": h,
        "operasi": operasi,
        "teks": teks,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan gambar. {pertanyaan} Jawaban: {h}."
    }

def build_kalimat_nb_operasi(ind_id, jenis, no, combo, operasi):
    soal = build_kalimat_operasi(ind_id, jenis, no, combo, operasi)
    a, b, h = combo
    # Number bond tambahan
    if operasi == 'penj':
        soal['nb_total'] = h
        soal['nb_a'] = a
        soal['nb_b'] = b
    else:
        soal['nb_a'] = a
        soal['nb_b'] = b
        soal['nb_sisa'] = h
    return soal

def build_kumpulan_coret(ind_id, jenis, no, combo):
    benda, a, k, sisa = combo
    pertanyaan = "Berapa banyak benda yang tersisa pada gambar?"
    pilihan, jawaban = make_pilihan_angka(sisa, f"{seed_base(ind_id)}:{jenis}:{a}:{k}:{benda}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "benda": benda,
        "jumlah_awal": a,
        "jumlah_coret": k,
        "sisa": sisa,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan gambar {a} {benda} dengan {k} disilang. {pertanyaan} Jawaban: {sisa}."
    }

_TEMPLATE_PENJ = [
    "{tokoh} mempunyai {a} {benda}. Ibu memberi {tokoh} {b} {benda} lagi. Ada berapa {benda} {tokoh} sekarang?",
    "{tokoh} membawa {a} {benda} dari rumah. Di sekolah, guru memberi {b} {benda} lagi. Berapa jumlah {benda} {tokoh}?",
    "Di meja ada {a} {benda}. {tokoh} meletakkan {b} {benda} lagi. Ada berapa {benda} di meja?",
    "{tokoh} punya {a} {benda}. Adik memberi {b} {benda}. Berapa {benda} {tokoh} sekarang?",
]
_TEMPLATE_KUR = [
    "{tokoh} punya {a} {benda}. {b} {benda} diberikan kepada temannya. Berapa sisa {benda} {tokoh}?",
    "Ada {a} {benda} di meja. {tokoh} mengambil {b} {benda}. Berapa {benda} yang tersisa?",
    "{tokoh} membawa {a} {benda}. {b} {benda} jatuh di jalan. Berapa {benda} yang masih dibawa {tokoh}?",
    "Ibu punya {a} {benda}. {tokoh} memakan {b} {benda}. Berapa {benda} ibu yang tersisa?",
]

# Stimulus cerita B.7-KM01/KM03 hanya menyajikan informasi konteks.
# Pertanyaan terpisah meminta murid menuliskan model kalimat matematika,
# tanpa menghitung hasilnya; penghitungan nilai yang hilang diuji di KM02/KM04.
_TEMPLATE_PENJ_MODEL = [
    "{tokoh} mempunyai {a} {benda}. Ibu memberi {tokoh} {b} {benda} lagi.",
    "{tokoh} membawa {a} {benda} dari rumah. Di sekolah, guru memberi {b} {benda} lagi.",
    "Di meja ada {a} {benda}. {tokoh} meletakkan {b} {benda} lagi.",
    "{tokoh} punya {a} {benda}. Adik memberi {b} {benda}.",
]
_TEMPLATE_KUR_MODEL = [
    "{tokoh} punya {a} {benda}. {b} {benda} diberikan kepada temannya.",
    "Ada {a} {benda} di meja. {tokoh} mengambil {b} {benda}.",
    "{tokoh} membawa {a} {benda}. {b} {benda} jatuh di jalan.",
    "Ibu punya {a} {benda}. {tokoh} memakan {b} {benda}.",
]

def build_teks_cerita(ind_id, jenis, no, combo, operasi):
    if operasi == 'campuran':
        tokoh, benda, operasi_actual, a, b, h = combo
    else:
        tokoh, benda, a, b, h = combo
        operasi_actual = operasi
    rng = random.Random(int(hashlib.md5(f"{seed_base(ind_id)}:{jenis}:{tokoh}:{benda}:{a}:{b}".encode()).hexdigest(), 16) % 2**32)
    operasi = operasi_actual
    if operasi == 'penj':
        tpl = rng.choice(_TEMPLATE_PENJ_MODEL)
    else:
        tpl = rng.choice(_TEMPLATE_KUR_MODEL)
    teks = tpl.format(tokoh=tokoh, a=a, b=b, benda=benda)
    pilihan, jawaban = make_pilihan_angka(h, f"{seed_base(ind_id)}:{jenis}:{tokoh}:{a}:{b}")
    pertanyaan = (f"Berapa jumlah {benda} sekarang?" if operasi == 'penj'
                  else f"Berapa {benda} yang masih ada?")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "tokoh": tokoh,
        "benda": benda,
        "a": a,
        "b": b,
        "hasil": h,
        "operasi": operasi,
        "teks": teks,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": (f"Tampilkan stimulus cerita: '{teks}'. Sampaikan pertanyaan: "
                    f"'{pertanyaan}' Jawaban: {h}.")
    }

def build_teks_cerita_tulis(ind_id, jenis, no, combo, operasi):
    if operasi == 'campuran':
        tokoh, benda, operasi, a, b, h = combo
    else:
        tokoh, benda, a, b, h = combo
    rng = random.Random(int(hashlib.md5(f"{seed_base(ind_id)}:{jenis}:{tokoh}:{benda}:{a}:{b}".encode()).hexdigest(), 16) % 2**32)
    if operasi == 'penj':
        tpl = rng.choice(_TEMPLATE_PENJ_MODEL)
        kalimat_kosong = f"{a} + {b} = ___"
        pertanyaan = ("Tuliskan kalimat matematika penjumlahan yang menggambarkan stimulus. "
                      "Gunakan satu bilangan belum diketahui pada posisi hasil.")
        rubrik = [
            (f"Memuat dua bilangan yang diketahui ({a} dan {b}), tanda penjumlahan (+) dan "
             f"sama dengan (=), serta satu bilangan belum diketahui pada posisi hasil "
             f"(contoh: {kalimat_kosong}).")
        ]
    else:
        tpl = rng.choice(_TEMPLATE_KUR_MODEL)
        kalimat_kosong = f"{a} − {b} = ___"
        pertanyaan = ("Tuliskan kalimat matematika pengurangan yang menggambarkan stimulus. "
                      "Gunakan satu bilangan belum diketahui pada posisi hasil.")
        rubrik = [
            (f"Memuat bilangan awal ({a}) dan bilangan yang diambil ({b}), tanda pengurangan (−) "
             f"dan sama dengan (=), serta satu bilangan belum diketahui pada posisi hasil "
             f"(contoh: {kalimat_kosong}).")
        ]
    teks = tpl.format(tokoh=tokoh, a=a, b=b, benda=benda)
    panduan = (f"Sajikan stimulus cerita berikut kepada anak: '{teks}' "
               f"Lalu sampaikan tugas: '{pertanyaan}' "
               f"Contoh kalimat matematika yang sesuai: {kalimat_kosong}. "
               "Nilai kalimat matematika sesuai kriteria rubrik; nilai hasil operasi tidak dinilai.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "tokoh": tokoh,
        "benda": benda,
        "a": a,
        "b": b,
        "hasil": h,
        "operasi": operasi,
        "teks": teks,
        "pertanyaan": pertanyaan,
        "panduan": panduan,
        "rubrik": rubrik
    }

def build_teks_cerita_nonrutin(ind_id, jenis, no, combo, kategori):
    """Bangun tuntutan tugas menurut kategori berpikir pada tiap butir.

    Ketiga varian tetap berada dalam kompetensi pemecahan masalah cerita:
    mengambil informasi, menyelesaikan masalah dua langkah, atau menyusun
    strategi dan memberi alasan.
    """
    tokoh, benda, awal, tambah, diberikan, hasil = combo
    teks = (f"{tokoh} memiliki {awal} {benda}. "
            f"{tokoh} mendapatkan {tambah} {benda} lagi. "
            f"Setelah itu, {tokoh} memberikan {diberikan} {benda} kepada temannya.")

    if kategori == 'I':
        varian = 'ambil_informasi'
        pertanyaan = "Sebutkan bilangan-bilangan yang diketahui dalam cerita."
        rubrik = [
            f"Anak menyebut jumlah awal dengan benar: {awal}.",
            f"Anak menyebut jumlah yang didapatkan dengan benar: {tambah}.",
            f"Anak menyebut jumlah yang diberikan dengan benar: {diberikan}."
        ]
        jawaban_ringkas = f"Bilangan yang diketahui: {awal}, {tambah}, dan {diberikan}."
    elif kategori == 'II':
        varian = 'selesaikan_masalah'
        pertanyaan = ("Selesaikan masalah pada cerita dengan operasi yang sesuai. "
                      "Nyatakan banyak benda yang tersisa.")
        rubrik = [
            "Anak menggunakan penjumlahan untuk jumlah awal dan benda yang didapatkan, lalu pengurangan untuk benda yang diberikan.",
            f"Anak menyatakan hasil akhir dengan benar: {hasil} {benda}."
        ]
        jawaban_ringkas = f"{awal} + {tambah} − {diberikan} = {hasil} {benda}."
    elif kategori == 'III':
        varian = 'susun_strategi_dan_alasan'
        pertanyaan = ("Susun cara penyelesaianmu dengan kalimat matematika, lalu "
                      "jelaskan mengapa urutan operasi itu sesuai dengan cerita.")
        persamaan = f"{awal} + {tambah} − {diberikan} = {hasil}"
        rubrik = [
            f"Anak menyusun model yang sesuai, misalnya {persamaan}.",
            "Anak menerapkan urutan operasi sesuai perubahan pada cerita dan memperoleh hasil akhir yang benar.",
            "Anak memberi alasan bahwa jumlah awal bertambah dahulu, kemudian berkurang karena sebagian diberikan."
        ]
        jawaban_ringkas = f"Contoh strategi: {persamaan}; jumlah bertambah dahulu, lalu berkurang."
    else:
        raise ValueError(f"kategori berpikir tidak didukung: {kategori!r}")

    panduan = (f"Tampilkan stimulus cerita: '{teks}'. "
               f"Sampaikan tugas: '{pertanyaan}' "
               f"Nilai respons sesuai seluruh kriteria rubrik.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "tokoh": tokoh,
        "benda": benda,
        "jumlah_awal": awal,
        "jumlah_didapatkan": tambah,
        "jumlah_diberikan": diberikan,
        "hasil": hasil,
        "teks": teks,
        "pertanyaan": pertanyaan,
        "varian_tugas": varian,
        "kategori_kecakapan": kategori,
        "jawaban": jawaban_ringkas,
        "panduan": panduan,
        "rubrik": rubrik
    }


def terapkan_kategori_dan_penilaian(soal, kategori, metode_dasar, soal_type=None):
    """Pastikan tuntutan Kategori III berupa respons terbuka dan dinilai rubrik.

    Soal kategori I/II mempertahankan format serta metode dasarnya. Kategori III
    mengubah butir pilihan ganda menjadi jawaban yang disusun murid dan alasan
    yang dapat diamati orang tua.
    """
    soal['kategori_kecakapan'] = kategori
    soal['metode_penilaian'] = metode_dasar
    soal = pisahkan_pertanyaan_dari_panduan(soal)

    if kategori == 'III' and soal.get('varian_tugas') not in {
            'ambil_informasi', 'selesaikan_masalah', 'susun_strategi_dan_alasan'}:
        tugas_sudah_menghasilkan = soal_type in {
            'teks_cerita_tulis', 'pecahan_gambar_tulis', 'pola_buat',
            'pola_lengkap', 'atribut_pola', 'data_turus', 'data_piktogram'
        }
        if metode_dasar == 'Otomatis':
            pilihan = soal.pop('pilihan', {})
            kunci = soal.get('jawaban')
            jawaban_acuan = pilihan.get(kunci) if isinstance(pilihan, dict) else None
            if jawaban_acuan is None:
                raise ValueError(
                    f"Soal {soal.get('id')} kategori III tidak memiliki pilihan/kunci "
                    "yang dapat diubah menjadi respons terbuka")
            soal['jawaban'] = jawaban_acuan
            soal['rubrik'] = [
                f"Anak menghasilkan jawaban yang sesuai dengan kunci: {jawaban_acuan}.",
                "Anak menyebutkan informasi yang relevan pada stimulus dan "
                "menghubungkannya dengan jawaban yang diberikan."
            ]
            soal['metode_penilaian'] = 'Orang tua'

        q = (soal.get('pertanyaan') or '').strip()
        minta_alasan = metode_dasar == 'Otomatis' or not tugas_sudah_menghasilkan
        if (minta_alasan and q and not any(k in q.lower()
                for k in ('jelaskan', 'mengapa'))):
            if q[-1] not in '.!?':
                q += '.'
            soal['pertanyaan'] = (
                f"{q} Sampaikan jawabanmu dengan kata-katamu sendiri, lalu "
                "sebutkan informasi pada stimulus yang menjadi dasar jawabanmu."
            )
        rubrik = soal.get('rubrik')
        if not isinstance(rubrik, list):
            rubrik = []
            soal['rubrik'] = rubrik
        if (minta_alasan and not any(
                any(k in str(r).lower() for k in
                    ('alasan', 'langkah', 'menjelaskan'))
                for r in rubrik)):
            rubrik.append(
                "Anak menyebutkan informasi yang relevan pada stimulus dan "
                "menghubungkannya dengan jawaban yang diberikan."
            )
        panduan = soal.get('panduan', '').strip()
        if minta_alasan:
            instruksi_respons = (
                "Amati apakah anak menyebutkan informasi yang relevan pada stimulus "
                "dan menghubungkannya dengan jawaban. "
                "Nilai respons menggunakan seluruh kriteria rubrik."
            )
        else:
            instruksi_respons = "Amati hasil jawaban atau representasi anak. " \
                                "Nilai respons menggunakan seluruh kriteria rubrik."
        sudah_mengarahkan = (('penjelasan' in panduan.lower() or 'alasan' in panduan.lower()
                              or 'langkah' in panduan.lower()) if minta_alasan else
                             ('hasil susunan' in panduan.lower() or 'rubrik' in panduan.lower()))
        if instruksi_respons not in panduan and not sudah_mengarahkan:
            soal['panduan'] = (panduan + ' ' + instruksi_respons).strip()
        soal['metode_penilaian'] = 'Orang tua'
        soal['varian_tugas'] = 'respons_terbuka_kategori_III'
    elif kategori == 'III':
        soal.setdefault('metode_penilaian', 'Orang tua')
    else:
        soal.setdefault('varian_tugas', f"kategori_{kategori}")
    return soal


def pisahkan_pertanyaan_dari_panduan(soal):
    """Pindahkan teks tugas ke field pertanyaan, tanpa mengulanginya di panduan."""
    q = (soal.get('pertanyaan') or '').strip()
    panduan = soal.get('panduan')
    if not q or not isinstance(panduan, str) or q not in panduan:
        return soal

    diganti = False
    for awalan in ("Tanya: '", "Tanyakan: '", "Sampaikan pertanyaan: '",
                   'Tanya: "', 'Tanyakan: "', 'Sampaikan pertanyaan: "'):
        target = awalan + q + ("'" if awalan.endswith("'") else '"')
        if target in panduan:
            panduan = panduan.replace(target, "Bacakan pertanyaan yang tercantum pada soal.")
            diganti = True
    if not diganti:
        panduan = panduan.replace(q, "pertanyaan yang tercantum pada soal")
    soal['panduan'] = panduan
    return soal


def rapikan_panduan(soal):
    """Jaga panduan tetap berupa tindakan orang tua, bukan salinan soal/kunci."""
    panduan = str(soal.get('panduan') or '').strip()
    panduan = panduan.replace(
        "Amati penjelasan anak tentang cara memperoleh jawaban dari gambar atau informasi yang ditampilkan.",
        "Amati apakah anak menyebutkan informasi yang relevan pada stimulus dan menghubungkannya dengan jawaban.")
    # Tugas dan kunci sudah tersedia pada field terpisah. Mengulang kunci di
    # panduan berisiko membocorkannya ketika panduan tampil di dekat soal.
    panduan = re.sub(
        r'\s*(?:Jawaban(?:\s+benar)?(?:\s*\([^)]*\))?|✅)\s*:\s*[^.!?]*(?:[.!?]|$)',
        ' ', panduan, flags=re.I)
    panduan = re.sub(
        r'\s*Contoh kalimat matematika yang sesuai\s*:\s*[^.!?]*(?:[.!?]|$)',
        ' ', panduan, flags=re.I)
    # Redaksi tugas tetap hanya berada pada field pertanyaan. Panduan memberi
    # tahu orang tua untuk menyampaikan tugas itu, tanpa mengubahnya.
    panduan = re.sub(
        r"\s*(?:Tanya|Tanyakan|Sampaikan pertanyaan|Sampaikan tugas)\s*:\s*['\"].*?['\"]",
        ' Sampaikan pertanyaan/tugas yang tercantum pada soal.', panduan, flags=re.I)
    panduan = re.sub(
        r'\s*pertanyaan yang tercantum pada soal\b',
        ' ', panduan, flags=re.I)
    panduan = re.sub(
        r'\s*(?:Sampaikan|Bacakan)\s+pertanyaan(?:/tugas)?\s+yang tercantum pada soal\.?',
        ' ', panduan, flags=re.I)
    # Arahan prosedur menjawab (misalnya menghitung atau menempatkan objek)
    # adalah tuntutan tugas; jangan tambahkan arahan lain lewat panduan.
    panduan = re.sub(r'\s*\(?Minta anak\b[^.!?]*[.!?]?\)?', ' ', panduan, flags=re.I)
    panduan = re.sub(r'\s*✅[^.!?]*[.!?]?', ' ', panduan)
    panduan = re.sub(r'\s+', ' ', panduan).strip(' ;,.')
    panduan = re.sub(r'\s+([,.;:!?])', r'\1', panduan)
    panduan = re.sub(r'([.!?])\s*([A-Z])', r'\1 \2', panduan)

    panduan = (panduan + '. ' if panduan else '') + \
              'Sampaikan pertanyaan/tugas yang tercantum pada soal.'
    if soal.get('metode_penilaian') == 'Orang tua' and not re.search(
            r'\b(?:rubrik|ceklis)\b', panduan, re.I):
        panduan += ' Amati respons dan nilai sesuai rubrik ceklis.'
    soal['panduan'] = panduan.strip()
    return soal

def build_kalimat_kotak(ind_id, jenis, no, combo, operasi, konteks_cerita=False):
    posisi, a, b, c = combo
    if operasi == 'penj':
        if posisi == 'kedua':
            teks = f"{a} + ___ = {c}"
            jawaban_benar = b
        else:
            teks = f"___ + {b} = {c}"
            jawaban_benar = a
    else:  # kur
        if posisi == 'b':
            teks = f"{a} − ___ = {c}"
            jawaban_benar = b
        else:
            teks = f"___ − {b} = {c}"
            jawaban_benar = a
    pilihan, jawaban = make_pilihan_angka(jawaban_benar, f"{seed_base(ind_id)}:{jenis}:{teks}")
    cerita = None
    if konteks_cerita:
        tokoh, benda = 'Dina', 'apel'
        if operasi == 'penj' and posisi == 'kedua':
            cerita = (f"{tokoh} memiliki {a} {benda}. Ia menerima beberapa {benda} lagi sehingga jumlahnya "
                      f"menjadi {c}.")
            pertanyaan = (f"Berapa {benda} yang diterima {tokoh}? "
                          "Tentukan nilai bilangan yang belum diketahui.")
        elif operasi == 'penj':
            cerita = (f"{tokoh} memiliki sejumlah {benda}. Ia menerima {b} {benda} lagi sehingga jumlahnya "
                      f"menjadi {c}.")
            pertanyaan = (f"Berapa {benda} yang dimiliki {tokoh} mula-mula? "
                          "Tentukan nilai bilangan yang belum diketahui.")
        elif posisi == 'b':
            cerita = (f"{tokoh} memiliki {a} {benda}. Setelah memberikan beberapa {benda}, sisanya {c}.")
            pertanyaan = (f"Berapa {benda} yang diberikan {tokoh}? "
                          "Tentukan nilai bilangan yang belum diketahui.")
        else:
            cerita = (f"{tokoh} memiliki sejumlah {benda}. Setelah memberikan {b} {benda}, sisanya {c}.")
            pertanyaan = (f"Berapa {benda} yang dimiliki {tokoh} mula-mula? "
                          "Tentukan nilai bilangan yang belum diketahui.")
        panduan = (f"Sajikan stimulus cerita: '{cerita}' dan kalimat matematika: '{teks}' "
                   "sebagai dua bagian stimulus yang terpisah. Sampaikan pertanyaan kepada anak: "
                   f"'{pertanyaan}' Jawaban: {jawaban_benar}.")
    else:
        pertanyaan = "Tentukan nilai bilangan yang belum diketahui."
        panduan = (f"Tampilkan kalimat matematika sebagai stimulus: {teks}. "
                   f"Sampaikan pertanyaan: '{pertanyaan}' Jawaban: {jawaban_benar}.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "teks": teks,
        **({"cerita": cerita} if cerita else {}),
        "posisi_kotak": posisi,
        "a": a,
        "b": b,
        "c": c,
        "operasi": operasi,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": panduan
    }

def build_pecahan_benda(ind_id, jenis, no, combo, mode=None):
    benda, bentuk, pb, sama_besar, bagian = combo
    nama_pecahan = "setengah" if pb == 2 else "seperempat"
    if mode == 'identifikasi':
        # K2-B.9: selalu tunjukkan pembagian sama besar, tanya berapa pecahannya
        nama_lain = "seperempat" if pb == 2 else "setengah"
        pertanyaan = f"Bagian yang diarsir pada gambar {benda} ini mewakili berapa bagian dari keseluruhannya?"
        opts = [nama_pecahan, nama_lain, "seluruhnya"]
        pilihan, jawaban = make_pilihan_teks(
            0, opts, f"{seed_base(ind_id)}:{jenis}:{benda}:{bentuk}:{pb}:{bagian}:identifikasi")
        panduan = (f"Tampilkan {benda} bentuk {bentuk} dibagi {pb} bagian sama besar, "
                   f"bagian {bagian} diarsir. "
                   f"Tanya: 'Bagian yang diarsir mewakili berapa bagian?' ✅ Jawaban: {nama_pecahan}.")
        return {
            "id": soal_id(ind_id, jenis, no),
            "jenis": jenis,
            "no": no,
            "benda": benda,
            "bentuk": bentuk,
            "pembagi": pb,
            "bagian_diarsir": bagian,
            "pertanyaan": pertanyaan,
            "pilihan": pilihan,
            "jawaban": jawaban,
            "panduan": panduan
        }
    pertanyaan = f"Apakah gambar ini menunjukkan {nama_pecahan} dari {benda} dengan benar?"
    if sama_besar:
        # Pembagian sama besar: ini adalah setengah/seperempat yang benar
        opts = ["Ya, bagiannya sama besar", "Tidak, bagiannya tidak sama besar", "Tidak bisa ditentukan"]
        pilihan, jawaban = make_pilihan_teks(
            0, opts, f"{seed_base(ind_id)}:{jenis}:{benda}:{bentuk}:{pb}:{bagian}:sama")
        panduan = (f"Tampilkan {benda} bentuk {bentuk} dibagi {pb} bagian SAMA BESAR, "
                   f"bagian {bagian} diarsir. "
                   f"Tanya: 'Apakah ini {nama_pecahan}?' ✅ Anak menjawab ya karena bagian-bagiannya sama besar.")
    else:
        # Pembagian tidak sama besar: bukan setengah/seperempat
        opts = ["Tidak, bagiannya tidak sama besar", "Ya, bagiannya sama besar", "Tidak bisa ditentukan"]
        pilihan, jawaban = make_pilihan_teks(
            0, opts, f"{seed_base(ind_id)}:{jenis}:{benda}:{bentuk}:{pb}:{bagian}:tidak")
        panduan = (f"Tampilkan {benda} bentuk {bentuk} dibagi {pb} bagian TIDAK SAMA BESAR, "
                   f"bagian {bagian} diarsir. "
                   f"Tanya: 'Apakah ini {nama_pecahan}?' ✅ Anak menjawab tidak karena bagian-bagiannya tidak sama besar.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "benda": benda,
        "bentuk": bentuk,
        "pembagi": pb,
        "sama_besar": sama_besar,
        "bagian_diarsir": bagian,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": panduan
    }

def build_pecahan_kumpulan(ind_id, jenis, no, combo, mode=None):
    benda, n, pb, bagian, sama_banyak = combo
    nama_pecahan = "setengah" if pb == 2 else "seperempat"
    if mode == 'identifikasi':
        # K2-B.9: selalu tunjukkan pembagian sama banyak, tanya berapa pecahannya
        nama_lain = "seperempat" if pb == 2 else "setengah"
        pertanyaan = "Satu kelompok pada gambar mewakili berapa bagian dari seluruh kumpulan?"
        opts = [nama_pecahan, nama_lain, "seluruhnya"]
        pilihan, jawaban = make_pilihan_teks(0, opts, f"{seed_base(ind_id)}:{jenis}:{benda}:{n}:{pb}:identifikasi")
        panduan = (f"Tampilkan {n} {benda} dibagi ke {pb} kelompok sama banyak ({bagian} tiap kelompok). "
                   f"Tanya: 'Satu kelompok mewakili berapa bagian?' ✅ Jawaban: {nama_pecahan}.")
        return {
            "id": soal_id(ind_id, jenis, no),
            "jenis": jenis,
            "no": no,
            "benda": benda,
            "n": n,
            "pembagi": pb,
            "bagian_per_kelompok": bagian,
            "pertanyaan": pertanyaan,
            "pilihan": pilihan,
            "jawaban": jawaban,
            "panduan": panduan
        }
    if sama_banyak:
        pertanyaan = f"Apakah setiap kelompok pada gambar menunjukkan {nama_pecahan} dari seluruh kumpulan?"
        opts = [f"Ya, setiap kelompok sama banyak ({bagian} {benda})", f"Tidak, kelompoknya tidak sama banyak", "Tidak bisa ditentukan"]
        pilihan, jawaban = make_pilihan_teks(0, opts, f"{seed_base(ind_id)}:{jenis}:{benda}:{n}:{pb}:sama")
        panduan = (f"Tampilkan {n} {benda} dibagi ke {pb} kelompok SAMA BANYAK ({bagian} tiap kelompok). "
                   f"Tanya: 'Apakah setiap kelompok adalah {nama_pecahan}?' ✅ Anak menjawab ya karena kelompoknya sama banyak.")
    else:
        pertanyaan = f"Apakah pembagian pada gambar menunjukkan {nama_pecahan} yang benar?"
        opts = [f"Tidak, kelompoknya tidak sama banyak", f"Ya, setiap kelompok sama banyak", "Tidak bisa ditentukan"]
        pilihan, jawaban = make_pilihan_teks(0, opts, f"{seed_base(ind_id)}:{jenis}:{benda}:{n}:{pb}:tidak")
        panduan = (f"Tampilkan {n} {benda} dibagi ke {pb} kelompok TIDAK SAMA BANYAK. "
                   f"Tanya: 'Apakah pembagian ini menunjukkan {nama_pecahan}?' ✅ Anak menjawab tidak karena kelompoknya tidak sama banyak.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "benda": benda,
        "n": n,
        "pembagi": pb,
        "bagian_per_kelompok": bagian,
        "sama_banyak": sama_banyak,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": panduan
    }

_WARNA_POOL = ['merah', 'biru', 'kuning', 'hijau', 'ungu', 'oranye', 'putih', 'hitam']

def build_pola_visual(ind_id, jenis, no, combo):
    unsur, panjang, ragam, jenis_unsur, tipe = combo
    deret = _deret_pola(unsur, panjang, tipe, ragam)

    if ragam == 'bertumbuh':
        # Yang diuji adalah aturan pertumbuhannya, jadi yang ditanyakan adalah
        # banyaknya unsur pada kelompok berikutnya, bukan unsur mana.
        k = len(deret)
        unsur_berikut = unsur[k % len(unsur)]
        jwb = k + 1
        pola_str = _tulis_pola(deret, ragam) + ' | ___'
        pertanyaan = (f"Kelompok berikutnya pada pola ini berisi berapa banyak "
                      f"{unsur_berikut}?")
        pilihan, jawaban = make_pilihan_angka(
            jwb, f"{seed_base(ind_id)}:{jenis}:{pola_str}", n_max=jwb + 2, n_min=1)
        jawaban_benar = str(jwb)
    else:
        jawaban_benar = deret[-1]
        tampil = deret[:-1] + ['___']
        pola_str = _tulis_pola(tampil, ragam)
        pertanyaan = "Elemen apa yang mengisi kotak kosong pada pola ini?"
        lain = [u for u in unsur if u != jawaban_benar]
        extra = next((u for u in _UNSUR_POLA.get(jenis_unsur, _WARNA_POOL)
                      if u not in unsur), None)
        p_opts = ([jawaban_benar] + lain + ([extra] if extra else []))[:3]
        pilihan, jawaban = make_pilihan_teks(
            0, p_opts, f"{seed_base(ind_id)}:{jenis}:{pola_str}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "pola": pola_str,
        "ragam": ragam,
        "jenis_unsur": jenis_unsur,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan pola: {pola_str}. {pertanyaan} Jawaban: {jawaban_benar}."
    }

def build_pola_lengkap(ind_id, jenis, no, combo):
    unsur, panjang, ragam, jenis_unsur, tipe = combo
    deret = _deret_pola(unsur, panjang, tipe, ragam)
    pola_str = _tulis_pola(deret, ragam)

    if ragam == 'bertumbuh':
        k = len(deret)
        aturan = (f"setiap kelompok berikutnya bertambah satu, dan unsurnya "
                  f"bergiliran {' lalu '.join(unsur)}")
        rubrik = [
            f"Anak menyebutkan aturan pertumbuhannya: {aturan}",
            f"Anak menyatakan kelompok berikutnya berisi {k + 1} "
            f"{unsur[k % len(unsur)]}"
        ]
        pertanyaan = ("Jelaskan aturan pertumbuhan pola ini, lalu tentukan banyaknya unsur "
                      "pada kelompok berikutnya.")
    else:
        dasar = [unsur[0], unsur[0], unsur[1], unsur[1]] if tipe == 'AABB' else list(unsur)
        aturan = f"{'-'.join(dasar)} berulang"
        rubrik = [
            f"Anak dapat menyebutkan pola yang ada: {aturan}",
            f"Anak dapat menentukan unsur berikutnya dengan benar: "
            f"{dasar[panjang % len(dasar)]}"
        ]
        pertanyaan = "Jelaskan aturan pola yang terlihat, lalu tentukan unsur berikutnya."
    panduan = (f"Tampilkan pola {jenis_unsur}: {pola_str}. "
               "Catat penjelasan dan jawaban anak, lalu nilai sesuai rubrik.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "pola": pola_str,
        "ragam": ragam,
        "jenis_unsur": jenis_unsur,
        "pertanyaan": pertanyaan,
        "panduan": panduan,
        "rubrik": rubrik
    }

def _unit_dasar(unsur, tipe, ragam):
    """Satu unit pola yang dicontohkan kepada anak."""
    if ragam == 'bertumbuh':
        return [[unsur[0]], [unsur[1 % len(unsur)]] * 2]
    return [unsur[0], unsur[0], unsur[1], unsur[1]] if tipe == 'AABB' else list(unsur)

def _rumus_aturan(unsur, tipe, ragam):
    """Aturan pola dalam bahasa yang dapat dibacakan orang tua."""
    if ragam == 'bertumbuh':
        return (f"kelompok pertama berisi satu, setiap kelompok berikutnya bertambah "
                f"satu, dan unsurnya bergiliran {' lalu '.join(unsur)}")
    dasar = _unit_dasar(unsur, tipe, ragam)
    return f"{', '.join(dasar)}, lalu berulang dari awal"

def _rusak_deret(deret, unsur, ragam):
    """Dua susunan yang melanggar aturan pola, untuk dipakai sebagai pengecoh.

    Dibangkitkan dari beberapa cara perusakan lalu diambil dua yang pertama
    benar-benar berbeda dari susunan yang benar dan dari satu sama lain, karena
    satu cara saja tidak selalu menghasilkan susunan yang berbeda — menukar dua
    unsur terakhir pada pola AABB, misalnya, mengembalikan susunan yang sama.
    """
    calon = []
    if ragam == 'bertumbuh':
        k = len(deret)
        # kelompok terakhir tidak bertambah
        c = [list(g) for g in deret]
        if len(c[-1]) > 1:
            c[-1] = c[-1][:-1]
            calon.append(c)
        # unsur kelompok terakhir tidak bergiliran
        c = [list(g) for g in deret]
        if len(unsur) > 1 and k >= 2:
            c[-1] = [deret[-2][0]] * len(deret[-1])
            calon.append(c)
        # dua kelompok tertukar
        if k >= 3:
            c = [list(g) for g in deret]
            c[-1], c[-2] = c[-2], c[-1]
            calon.append(c)
        # satu unsur berlebih pada kelompok terakhir
        c = [list(g) for g in deret]
        c[-1] = c[-1] + [c[-1][0]]
        calon.append(c)
    else:
        # Satu pengecoh menyimpang di ekor dan satu di tengah, supaya anak harus
        # memeriksa seluruh susunan — bukan cukup melihat posisi terakhir.
        lain = [u for u in unsur if u != deret[-1]]
        if lain:                                    # unsur terakhir keliru
            calon.append(deret[:-1] + [lain[0]])
        if len(deret) >= 4:                         # satu unsur di tengah keliru
            c = list(deret)
            tengah = len(c) // 2
            alt = [u for u in unsur if u != c[tengah]]
            if alt:
                c[tengah] = alt[0]
                calon.append(c)
        if len(deret) >= 2:                         # dua unsur terakhir tertukar
            calon.append(deret[:-2] + [deret[-1], deret[-2]])
        calon.append(deret[1:] + [deret[0]])        # seluruh susunan bergeser
        for i in range(len(deret) - 1):             # cadangan: tiap posisi diganti
            alt = [u for u in unsur if u != deret[i]]
            if alt:
                c = list(deret)
                c[i] = alt[0]
                calon.append(c)
    hasil = []
    for c in calon:
        if c != deret and c not in hasil:
            hasil.append(c)
        if len(hasil) == 2:
            break
    return hasil

def build_pola_susun(ind_id, jenis, no, combo):
    """Menyusun urutan sesuai pola yang dicontohkan (A.3-KM01 Kelas 1 dan Kelas 2).

    Indikatornya meminta anak *menempatkan setiap benda pada posisi yang sesuai*
    dengan pola yang dicontohkan — bukan menebak unsur berikutnya, yang merupakan
    tugas A.3-KM02. Bentuk yang dapat dinilai otomatis: contoh satu unit pola
    disajikan, lalu anak memilih susunan lengkap yang mengikuti contoh itu.
    """
    unsur, panjang, ragam, jenis_unsur, tipe = combo
    deret  = _deret_pola(unsur, panjang, tipe, ragam)
    contoh = _tulis_pola(_unit_dasar(unsur, tipe, ragam), ragam)
    benar  = _tulis_pola(deret, ragam)
    salah  = [_tulis_pola(d, ragam) for d in _rusak_deret(deret, unsur, ragam)]

    pertanyaan = "Susunan mana yang mengikuti contoh pola itu dengan tepat?"
    pilihan, jawaban = make_pilihan_teks(
        0, [benar] + salah, f"{seed_base(ind_id)}:{jenis}:susun:{benar}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "contoh_pola": contoh,
        "pola": benar,
        "ragam": ragam,
        "jenis_unsur": jenis_unsur,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": (f"Tampilkan contoh satu unit pola: {contoh}. Di bawahnya tampilkan "
                    f"tiga susunan lengkap sebagai pilihan. {pertanyaan} "
                    f"Jawaban: {benar}."),
    }

def build_pola_buat(ind_id, jenis, no, combo):
    """Menghasilkan pola dari aturan yang diberikan (A.3-KM03 Kelas 2).

    Indikatornya meminta anak *menerapkan aturan untuk menghasilkan* pola, jadi
    polanya justru tidak boleh ditampilkan — yang disediakan adalah aturannya
    beserta unsur yang tersedia. Mendeskripsikan aturan dari pola yang sudah
    tampak adalah tugas A.4-KM01, bukan indikator ini.
    """
    unsur, panjang, ragam, jenis_unsur, tipe = combo
    deret   = _deret_pola(unsur, panjang, tipe, ragam)
    aturan  = _rumus_aturan(unsur, tipe, ragam)
    benar   = _tulis_pola(deret, ragam)
    # Satu unsur pengalih di luar aturan, agar anak benar-benar memilih.
    pengalih = next((u for u in _UNSUR_POLA.get(jenis_unsur, _WARNA_POOL)
                     if u not in unsur), None)
    tersedia = list(unsur) + ([pengalih] if pengalih else [])
    if ragam == 'bertumbuh':
        target = f"{len(deret)} kelompok"
        ukur   = f"kelompok ke-{len(deret)} berisi {len(deret)} unsur"
    else:
        target = f"{panjang} posisi"
        ukur   = f"seluruh {panjang} posisi terisi tanpa yang terlewat"
    jumlah_kelompok = len(deret) if ragam == 'bertumbuh' else None
    rubrik = [
        f"Anak mengisi {target} mengikuti aturan yang diberikan: {aturan}",
        f"Anak menerapkan aturan itu secara konsisten sampai akhir ({ukur}) "
        f"dan tidak memakai unsur di luar aturan",
    ]
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "aturan": aturan,
        "unsur_tersedia": tersedia,
        "panjang_target": panjang,
        "jumlah_kelompok": jumlah_kelompok,
        "pola_diharapkan": benar,
        "ragam": ragam,
        "jenis_unsur": jenis_unsur,
        "pertanyaan": (f"Buat pola pada {target} mengikuti aturan tertulis. Isi semua posisi "
                       "menggunakan unsur yang tersedia."),
        # Bahan ditampilkan pada gambar, bukan disediakan orang tua sebagai
        # benda fisik: stimulus bank soal ini terbatas pada teks dan gambar
        # (lihat hierarki bagian 1 dan Lampiran C bagian 7).
        "panduan": (f"Tampilkan aturan tertulis: '{aturan}', kotak bahan berisi "
                    f"{', '.join(tersedia)}, serta {target} yang masih kosong. "
                    "Jangan tampilkan pola yang diharapkan. Bila diperlukan, bacakan aturan "
                    "yang tetap terlihat tersebut. Amati hasil susunan anak dan nilai sesuai rubrik."),
        "rubrik": rubrik,
    }

_ATRIBUT_FRASA = {
    'warna': 'berwarna', 'bentuk': 'berbentuk', 'ukuran': 'berukuran', 'mixed': 'berciri',
}

def build_sortir_atribut(ind_id, jenis, no, combo):
    kategori, benda, atribut = list(combo[0]), combo[1], combo[2]
    frasa  = _ATRIBUT_FRASA.get(atribut, 'berciri')
    target = kategori[0]
    opts   = [f"Kelompok {k}" for k in kategori[:3]]
    pertanyaan = "Benda yang ditandai masuk kelompok mana?"
    pilihan, jawaban = make_pilihan_teks(
        0, opts, f"{seed_base(ind_id)}:{jenis}:{'-'.join(kategori)}:{benda}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "atribut": atribut,
        "benda": benda,
        "kategori": kategori,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": (f"Tampilkan {len(kategori)} kotak kelompok berlabel "
                    f"{', '.join(kategori)}, lalu satu {benda} {frasa} {target}. "
                    f"Minta anak menempatkannya pada kelompok yang sesuai. "
                    f"✅ Anak memilih kelompok {target}.")
    }

def build_neraca_seimbang(ind_id, jenis, no, combo):
    n_kiri, n_kanan, seimbang = combo
    pertanyaan = ("Apakah tanda sama dengan sesuai untuk menunjukkan hubungan pada neraca? "
                  "Jelaskan jawabanmu.")
    if seimbang:
        rubrik = [
            f"Anak menyatakan kedua sisi SAMA karena {n_kiri} = {n_kanan}",
            f"Anak menjelaskan bahwa tanda '=' tepat digunakan karena nilainya sama"
        ]
        panduan = (f"Tampilkan diagram neraca dengan nilai {n_kiri} di kiri dan {n_kanan} di kanan. "
                   "Catat jawaban dan penjelasan anak, lalu nilai sesuai rubrik.")
    else:
        rubrik = [
            f"Anak menyatakan kedua sisi TIDAK SAMA karena {n_kiri} ≠ {n_kanan}",
            f"Anak menjelaskan bahwa tanda '=' tidak tepat digunakan karena nilainya berbeda"
        ]
        panduan = (f"Tampilkan diagram neraca dengan nilai {n_kiri} di kiri dan {n_kanan} di kanan (tidak seimbang). "
                   "Catat jawaban dan penjelasan anak, lalu nilai sesuai rubrik.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "nilai_kiri": n_kiri,
        "nilai_kanan": n_kanan,
        "seimbang": seimbang,
        "pertanyaan": pertanyaan,
        "panduan": panduan,
        "rubrik": rubrik
    }

def build_neraca_operasi(ind_id, jenis, no, combo, operasi):
    a, b, h, kanan, setara = combo
    if operasi == 'penj':
        kiri = f"{a} + {b}"
    else:
        kiri = f"{a} − {b}"
    pertanyaan = "Apakah persamaan pada gambar benar? Jelaskan alasanmu."
    if setara:
        rubrik = [
            f"Anak menyatakan bahwa {kiri} = {kanan} adalah BENAR karena {kiri} = {h}",
            f"Anak menjelaskan bahwa tanda '=' tepat karena kedua sisi bernilai sama"
        ]
        panduan = (f"Tampilkan diagram neraca: sisi kiri = {kiri}, sisi kanan = {kanan}. "
                   "Catat jawaban dan alasan anak, lalu nilai sesuai rubrik.")
    else:
        rubrik = [
            f"Anak menyatakan bahwa {kiri} = {kanan} adalah SALAH karena {kiri} = {h}, bukan {kanan}",
            f"Anak menjelaskan bahwa tanda '=' tidak tepat karena kedua sisi nilainya berbeda"
        ]
        panduan = (f"Tampilkan diagram neraca miring: sisi kiri = {kiri}, sisi kanan = {kanan} (tidak setara). "
                   "Catat jawaban dan alasan anak, lalu nilai sesuai rubrik.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "kiri": kiri,
        "kanan": kanan,
        "a": a,
        "b": b,
        "hasil": h,
        "setara": setara,
        "operasi": operasi,
        "pertanyaan": pertanyaan,
        "panduan": panduan,
        "rubrik": rubrik
    }

_SEMUA_BANGUN = ['segitiga', 'persegi', 'persegi panjang', 'lingkaran',
                 'trapesium', 'jajar genjang', 'belah ketupat', 'layang-layang']

def build_bangun_datar(ind_id, jenis, no, combo):
    bangun_tuple, susunan, benar = combo
    bangun_list = list(bangun_tuple)
    # Pengecoh adalah bangun yang TIDAK ada di gambar. Urutannya ditentukan
    # kombinasi, bukan nomor soal, agar isi soal tidak bergantung pada nomor.
    tidak_ada = seeded_shuffle(
        [b for b in _SEMUA_BANGUN if b not in bangun_list],
        f"{seed_base(ind_id)}:{jenis}:{'-'.join(bangun_list)}:{benar}")
    opts = [benar] + tidak_ada[:2]
    pilihan, jawaban = make_pilihan_teks(
        0, opts,
        f"{seed_base(ind_id)}:{jenis}:{'-'.join(bangun_list)}:{benar}")
    pertanyaan = f"Bangun datar mana yang ADA dalam gambar ini?"
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "bangun": bangun_list,
        "susunan": susunan,
        "bangun_benar": benar,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan grid bangun: {', '.join(bangun_list)}. {pertanyaan} Jawaban: {benar}."
    }

def build_benda_bangun(ind_id, jenis, no, combo):
    bangun, benda = combo
    pertanyaan = f"Benda ini berbentuk bangun datar apa?"
    opts = ['segitiga', 'persegi', 'persegi panjang', 'lingkaran']
    opts_set = [bangun] + [o for o in opts if o != bangun][:2]
    pilihan, jawaban = make_pilihan_teks(0, opts_set[:3], f"{seed_base(ind_id)}:{jenis}:{benda}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "benda": benda,
        "bangun": bangun,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan gambar {benda}. {pertanyaan} Jawaban: {bangun}."
    }

def build_bangun_berlabel(ind_id, jenis, no, combo):
    bangun, jumlah_sisi = combo[0], combo[1]
    orientasi = combo[2] if len(combo) > 2 else 'normal'
    ciri      = combo[3] if len(combo) > 3 else 'bentuk'
    lengkung  = jumlah_sisi == 0
    hub_sisi  = _SISI_BANGUN.get(bangun, (4, 'sisinya dapat diamati'))[1]

    if ciri == 'bentuk':
        pertanyaan  = "Apa nama bangun ini?"
        rubrik = [f"Anak menyebut nama bangun dengan benar: {bangun}",
                  f"Anak tidak terkecoh oleh ukuran atau posisi gambar ({orientasi})"]
    elif ciri == 'sisi':
        jwb = "tidak memiliki sisi lurus" if lengkung else f"memiliki {jumlah_sisi} sisi"
        pertanyaan  = "Berapa sisi yang dimiliki bangun ini?"
        rubrik = [f"Anak menyatakan bahwa bangun ini {jwb}",
                  "Anak menunjuk tepi bangun sambil menghitung, tanpa mengulang"]
    elif ciri == 'sudut':
        jwb = "tidak memiliki sudut" if lengkung else f"memiliki {jumlah_sisi} sudut"
        pertanyaan  = "Berapa sudut yang dimiliki bangun ini?"
        rubrik = [f"Anak menyatakan bahwa bangun ini {jwb}",
                  "Anak menunjuk letak sudut pada gambar, bukan hanya menyebut angka"]
    elif ciri == 'titik sudut':
        jwb = ("tidak memiliki titik sudut" if lengkung
               else f"memiliki {jumlah_sisi} titik sudut")
        pertanyaan  = "Hitung titik sudut bangun ini. Berapa jumlahnya?"
        rubrik = [f"Anak menyatakan bahwa bangun ini {jwb}",
                  "Anak membedakan titik sudut dari sisi"]
    elif ciri == 'batas':
        jwb = "lengkung" if lengkung else "lurus"
        pertanyaan  = "Apakah batas bangun ini lurus atau lengkung?"
        rubrik = [f"Anak menyatakan bahwa batas bangun ini {jwb}",
                  "Anak menjelaskan alasannya dengan menunjuk tepi gambar"]
    else:   # panjang sisi
        if lengkung:
            pertanyaan  = (f"Jelaskan mengapa panjang sisi {bangun} "
                           "tidak dapat dibandingkan.")
            rubrik = [f"Anak menyatakan bahwa {bangun} {hub_sisi}",
                      "Anak menjelaskan bahwa batasnya satu garis lengkung, bukan beberapa sisi"]
        else:
            pertanyaan  = "Bandingkan panjang sisi-sisi bangun ini."
            rubrik = [f"Anak menyatakan bahwa pada {bangun}, {hub_sisi}",
                      "Anak menunjukkan pasangan sisi yang dibandingkan pada gambar"]

    tampak = "batas lengkungnya terlihat jelas" if lengkung \
             else "sisi dan sudutnya terlihat jelas"
    panduan = (f"Tampilkan gambar {bangun} ({orientasi}) dengan {tampak}. "
               "Amati respons anak dan nilai sesuai rubrik.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "bangun": bangun,
        "jumlah_sisi": jumlah_sisi,
        "orientasi": orientasi,
        "ciri_ditanya": ciri,
        "pertanyaan": pertanyaan,
        "panduan": panduan,
        "rubrik": rubrik
    }

def build_perbandingan_panjang(ind_id, jenis, no, combo):
    b1, b2, base, delta = combo
    panjang_b1, panjang_b2 = base, base + delta
    if delta < 0:
        jwb_teks = f"{b1} lebih panjang"
    elif delta > 0:
        jwb_teks = f"{b2} lebih panjang"
    else:
        jwb_teks = "Sama panjang"
    pertanyaan = f"Mana yang lebih panjang, {b1} atau {b2}?"
    opts = [f"{b1} lebih panjang", f"{b2} lebih panjang", "Sama panjang"]
    pilihan, jawaban = make_pilihan_teks(
        opts.index(jwb_teks), opts,
        f"{seed_base(ind_id)}:{jenis}:{b1}:{b2}:{base}:{delta}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda_a": b1, "panjang_a": panjang_b1,
        "benda_b": b2, "panjang_b": panjang_b2,
        "selisih": abs(delta),
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {b1} (panjang {panjang_b1}) berdampingan {b2} "
                    f"(panjang {panjang_b2}) dengan ujung bawah sejajar. "
                    f"{pertanyaan} Jawaban: {jwb_teks}."),
    }

def build_pengukuran_hitung(ind_id, jenis, no, combo):
    benda, satuan, n = combo
    pertanyaan = f"Berapa panjang {benda} dalam satuan {satuan}?"
    pilihan, jawaban = make_pilihan_angka(
        n, f"{seed_base(ind_id)}:{jenis}:{benda}:{satuan}:{n}", n_max=15, n_min=1)
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda": benda, "satuan": satuan, "n_satuan": n,
        "dimensi": "panjang",
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {benda} dengan {n} {satuan} tersusun rapat dari ujung ke ujung. "
                    f"{pertanyaan} Jawaban: {n} {satuan}."),
    }


def build_neraca_satuan(ind_id, jenis, no, combo):
    benda, satuan, n = combo
    pertanyaan = f"Berapa berat {benda} dalam satuan {satuan}?"
    pilihan, jawaban = make_pilihan_angka(
        n, f"{seed_base(ind_id)}:{jenis}:{benda}:{satuan}:{n}", n_max=15, n_min=1)
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda": benda, "satuan": satuan, "n_satuan": n,
        "dimensi": "berat",
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan neraca seimbang: {benda} di sisi kiri dan {n} {satuan} di sisi kanan. "
                    f"Minta anak menghitung satuan di sisi kanan. {pertanyaan} Jawaban: {n} {satuan}."),
    }


def build_perkiraan(ind_id, jenis, no, combo, dimensi):
    benda, satuan, n = combo
    pertanyaan = f"Kira-kira berapa {satuan} {dimensi} {benda}?"
    pilihan, jawaban = make_pilihan_angka(
        n, f"{seed_base(ind_id)}:{jenis}:{benda}:{satuan}:{n}", n_max=15, n_min=1)
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda": benda, "satuan": satuan, "n_satuan": n,
        "dimensi": dimensi,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {benda} dan satu {satuan} sebagai acuan, tanpa satuan lain "
                    f"yang tersusun lengkap. Minta anak memperkirakan, bukan menghitung satu per satu. "
                    f"{pertanyaan} Jawaban: kira-kira {n} {satuan}."),
    }


_CARA_UKUR = [
    ("disusun rapat dari ujung ke ujung tanpa celah", True),
    ("disusun berjarak-jarak dengan celah di antaranya", False),
    ("disusun bertumpang tindih saling menimpa", False),
    ("disusun dengan satuan berukuran berbeda-beda", False),
    ("disusun mulai dari tengah benda, bukan dari ujungnya", False),
]

def build_pengukuran_cara(ind_id, jenis, no, combo):
    benda, satuan, n, pasangan = combo
    salah = [c for c, sah in _CARA_UKUR if not sah]
    benar = _CARA_UKUR[0][0]
    # Pasangan cara keliru yang dipakai sebagai pengecoh datang dari
    # kombinasi, bukan dari nomor soal: cara keliru mana yang dibandingkan
    # menentukan apa yang diuji, jadi ia bagian dari soal.
    opsi_salah = [salah[pasangan[0]], salah[pasangan[1]]]
    pertanyaan = f"Cara mana yang benar untuk mengukur panjang {benda} dengan {satuan}?"
    pilihan, jawaban = make_pilihan_teks(
        0, [benar] + opsi_salah,
        f"{seed_base(ind_id)}:{jenis}:{benda}:{satuan}:{n}:{pasangan}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda": benda, "satuan": satuan, "n_satuan": n,
        "dimensi": "panjang", "cara_benar": benar,
        "cara_pembanding": opsi_salah,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {benda} dengan {n} {satuan} di bawahnya, satu susunan benar dan "
                    f"dua susunan keliru sebagai pembanding. {pertanyaan} Jawaban: {benar}."),
    }


def build_pengukuran_acuan(ind_id, jenis, no, combo):
    benda_a, benda_b, satuan, na, nb = combo
    if na > nb:
        benar = f"{benda_a} lebih panjang"
    elif na < nb:
        benar = f"{benda_b} lebih panjang"
    else:
        benar = "Sama panjang"
    opts = [f"{benda_a} lebih panjang", f"{benda_b} lebih panjang", "Sama panjang"]
    pertanyaan = "Benda mana yang lebih panjang berdasarkan gambar?"
    pilihan, jawaban = make_pilihan_teks(
        opts.index(benar), opts,
        f"{seed_base(ind_id)}:{jenis}:{benda_a}:{benda_b}:{satuan}:{na}:{nb}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda_a": benda_a, "benda_b": benda_b, "acuan": satuan,
        "n_satuan_a": na, "n_satuan_b": nb, "dimensi": "panjang",
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {benda_a} diukur {na} {satuan} dan {benda_b} diukur {nb} {satuan}, "
                    f"dengan {satuan} sebagai acuan yang sama di kedua pengukuran. "
                    f"{pertanyaan} Jawaban: {benar}."),
    }

def build_neraca_miring(ind_id, jenis, no, combo):
    b1, b2, base, delta = combo
    berat_b1, berat_b2 = base, base + delta
    if delta < 0:
        b_berat, b_ringan, jwb_teks = b1, b2, f"{b1} lebih berat"
        posisi = f"miring ke sisi {b1}"
    elif delta > 0:
        b_berat, b_ringan, jwb_teks = b2, b1, f"{b2} lebih berat"
        posisi = f"miring ke sisi {b2}"
    else:
        b_berat = b_ringan = None
        jwb_teks = "Sama berat"
        posisi = "seimbang (lengan horizontal)"
    pertanyaan = f"Mana yang lebih berat, {b1} atau {b2}?"
    opts = [f"{b1} lebih berat", f"{b2} lebih berat", "Sama berat"]
    pilihan, jawaban = make_pilihan_teks(
        opts.index(jwb_teks), opts,
        f"{seed_base(ind_id)}:{jenis}:{b1}:{b2}:{base}:{delta}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda_a": b1, "berat_a": berat_b1,
        "benda_b": b2, "berat_b": berat_b2,
        "benda_berat": b_berat, "benda_ringan": b_ringan,
        "selisih": abs(delta), "posisi_lengan": posisi,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan neraca {posisi}: {b1} di kiri dan {b2} di kanan. "
                    f"{pertanyaan} Jawaban: {jwb_teks}."),
    }

def build_dua_neraca(ind_id, jenis, no, combo):
    a, b, x, wa, wb, wx = combo
    rel_a = "lebih berat dari" if wa > wx else "lebih ringan dari"
    rel_b = "lebih berat dari" if wb > wx else "lebih ringan dari"
    if wa > wb:
        jwb_teks = f"{a} lebih berat"
    elif wa < wb:
        jwb_teks = f"{b} lebih berat"
    else:
        jwb_teks = "Sama berat"
    opts = [f"{a} lebih berat", f"{b} lebih berat", "Sama berat"]
    pertanyaan = (f"Neraca 1 menunjukkan {a} {rel_a} {x}. Neraca 2 menunjukkan {b} {rel_b} {x}. "
                  f"Mana yang lebih berat, {a} atau {b}?")
    pilihan, jawaban = make_pilihan_teks(
        opts.index(jwb_teks), opts,
        f"{seed_base(ind_id)}:{jenis}:{a}:{b}:{x}:{wa}:{wb}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda_a": a, "benda_b": b, "acuan": x,
        "berat_a": wa, "berat_b": wb, "berat_acuan": wx,
        "relasi_a": rel_a, "relasi_b": rel_b,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan dua neraca bersebelahan dengan acuan {x} yang identik: "
                    f"neraca 1 memperlihatkan {a} {rel_a} {x}, neraca 2 memperlihatkan {b} {rel_b} {x}. "
                    f"{pertanyaan} Jawaban: {jwb_teks}."),
    }

def build_teks_pecahan(ind_id, jenis, no, combo):
    tokoh, benda, n, pb, bagian = combo
    if pb == 2:
        nama_fraksi = "setengah"
    else:
        nama_fraksi = "seperempat"
    teks = (f"{tokoh} punya {n} {benda}. "
            f"{tokoh} membaginya sama rata menjadi {pb} bagian.")
    pertanyaan = f"Berapa {benda} di setiap bagian?"
    pilihan, jawaban = make_pilihan_angka(bagian, f"{seed_base(ind_id)}:{jenis}:{tokoh}:{benda}:{n}:{pb}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "tokoh": tokoh,
        "benda": benda,
        "n_total": n,
        "pembagi": pb,
        "nama_fraksi": nama_fraksi,
        "bagian": bagian,
        "teks": teks,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": (f"Tampilkan stimulus cerita: '{teks}'. Sampaikan pertanyaan: "
                    f"'{pertanyaan}' Jawaban: {bagian}.")
    }

def build_perbandingan_angka(ind_id, jenis, no, combo):
    a, b = combo
    if a > b:
        sim, jawaban = ">", "a"
    elif a < b:
        sim, jawaban = "<", "b"
    else:
        sim, jawaban = "=", "c"
    pertanyaan = "Apa simbol yang tepat untuk membandingkan bilangan pada gambar?"
    pilihan = {"a": ">", "b": "<", "c": "="}
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "a": a,
        "b": b,
        "simbol_benar": sim,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan {a} ___ {b}. Jawaban: {sim}."
    }

def build_urutan_angka(ind_id, jenis, no, combo):
    angka, arah = combo
    angka = list(angka)
    terurut_naik  = sorted(angka)
    terurut_turun = sorted(angka, reverse=True)
    jawaban_urutan = terurut_naik if arah == 'naik' else terurut_turun
    lawan          = terurut_turun if arah == 'naik' else terurut_naik
    # Pengecoh ketiga dibentuk dengan menukar dua unsur pada jawaban yang
    # benar, bukan dengan pengacakan: pengacakan dapat kebetulan
    # menghasilkan urutan yang sama dengan pilihan lain, dan itu pernah
    # terjadi — satu soal tampil dengan dua pilihan yang isinya identik.
    ketiga = list(jawaban_urutan)
    ketiga[0], ketiga[1] = ketiga[1], ketiga[0]
    if ketiga == lawan and len(ketiga) >= 3:
        ketiga = list(jawaban_urutan)
        ketiga[-1], ketiga[-2] = ketiga[-2], ketiga[-1]
    opts = [str(jawaban_urutan), str(lawan), str(ketiga)]
    assert len(set(opts)) == 3, f'pilihan kembar pada {angka} arah {arah}'
    pilihan, jawaban = make_pilihan_teks(
        0, opts, f"{seed_base(ind_id)}:{jenis}:{'-'.join(map(str, angka))}:{arah}")
    pertanyaan = f"Urutkan bilangan pada kartu dari {'terkecil ke terbesar' if arah=='naik' else 'terbesar ke terkecil'}."
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "angka": angka,
        "arah": arah,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan kartu: {angka}. Jawaban ({arah}): {jawaban_urutan}."
    }

# ── builders Kelas 2 ─────────────────────────────────────────────────────────

def build_kalimat_bersesuaian(ind_id, jenis, no, combo):
    a, b, h = combo
    if h == a + b:
        diberi  = f"{a} + {b} = {h}"
        benar   = f"{h} − {b} = {a}"
        salah   = [f"{h} + {b} = {a}", f"{a} − {b} = {h}"]
    else:
        diberi  = f"{a} − {b} = {h}"
        benar   = f"{h} + {b} = {a}"
        salah   = [f"{h} − {b} = {a}", f"{a} + {b} = {h}"]
    pertanyaan = "Kalimat matematika mana yang setara dengan kalimat pada gambar?"
    pilihan, jawaban = make_pilihan_teks(
        0, [benar] + salah, f"{seed_base(ind_id)}:{jenis}:{a}:{b}:{h}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "a": a, "b": b, "hasil": h,
        "kalimat": diberi,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan '{diberi}' di atas dan ketiga pilihan di bawahnya. "
                    f"{pertanyaan} Jawaban: {benar}."),
    }


def build_pecahan_gambar_tulis(ind_id, jenis, no, combo):
    bentuk, pb, benda, sumber, wadah = combo
    simbol = "1/2" if pb == 2 else "1/4"
    nama   = "setengah" if pb == 2 else "seperempat"

    if wadah == 'kumpulan benda':
        n = pb * 2
        sajian = (f"kumpulan {n} {benda} yang dikelompokkan menjadi {pb} kelompok "
                  f"sama banyak, satu kelompok ditandai")
        acuan  = f"satu dari {pb} kelompok sama banyak"
    else:
        sajian = (f"gambar {benda} berbentuk {bentuk} yang dibagi {pb} bagian "
                  f"sama besar, satu bagian diarsir")
        acuan  = f"satu dari {pb} bagian sama besar"

    if sumber == 'nama':
        pertanyaan = "Tuliskan lambang pecahan yang sesuai dengan nama pecahan yang ditampilkan."
        panduan = (f"Tampilkan kata '{nama}' sebagai teks bersama {sajian}. "
                   "Bila diperlukan, bacakan kata yang sama sambil teksnya tetap terlihat. "
                   "Amati tulisan anak dan nilai sesuai rubrik.")
        rubrik = [
            f"Anak menuliskan simbol {simbol} berdasarkan kata '{nama}' yang terlihat pada teks",
            f"Anak menuliskan simbol dengan susunan yang benar (angka 1 di atas, {pb} di bawah)",
        ]
    else:
        pertanyaan = "Tuliskan lambang pecahan yang ditunjukkan oleh gambar."
        panduan = (f"Tampilkan {sajian}, tanpa menyebut nama pecahannya. "
                   "Amati tulisan anak dan nilai sesuai rubrik.")
        rubrik = [
            f"Anak mengenali bahwa gambar menunjukkan {acuan}, yaitu {nama}",
            f"Anak menuliskan simbol {simbol} dengan susunan yang benar (angka 1 di atas, {pb} di bawah)",
        ]
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "bentuk": bentuk, "pembagi": pb, "benda": benda,
        "sumber": sumber, "wadah": wadah,
        "nama_fraksi": nama, "simbol": simbol,
        "pertanyaan": pertanyaan,
        "panduan": panduan,
        "rubrik": rubrik,
    }


def build_bangun_koleksi(ind_id, jenis, no, combo):
    kriteria, n_target, jumlah, varian = combo
    anggota = dict(_KRITERIA_DATAR)[kriteria]
    pertanyaan = f"Pada kumpulan bangun ini, ada berapa bangun yang {kriteria}?"
    pilihan, jawaban = make_pilihan_angka(
        n_target, f"{seed_base(ind_id)}:{jenis}:{kriteria}:{n_target}:{varian}", n_max=jumlah)
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "kriteria": kriteria, "n_target": n_target, "jumlah": jumlah, "varian": varian,
        "contoh_anggota": anggota,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {jumlah} bangun datar beragam, {n_target} di antaranya {kriteria} "
                    f"(misalnya {', '.join(anggota[:2])}). {pertanyaan} Jawaban: {n_target}."),
    }


def build_bangun_susun(ind_id, jenis, no, combo):
    komponen, n, hasil, varian, orientasi = combo
    lain = [b for b in _SEMUA_BANGUN if b != hasil][:2]
    pertanyaan = f"Bangun apa yang terbentuk bila {n} {komponen} digabungkan?"
    pilihan, jawaban = make_pilihan_teks(
        0, [hasil] + lain,
        f"{seed_base(ind_id)}:{jenis}:{komponen}:{n}:{hasil}:{varian}:{orientasi}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "bangun_komponen": komponen, "jumlah_komponen": n,
        "bangun_hasil": hasil, "varian": varian, "orientasi": orientasi,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {n} keping {komponen} ({varian}, tersusun {orientasi}) "
                    "sesuai deskripsi gambar. Sampaikan pertanyaan yang tercantum pada soal."),
    }


def build_bangun_bagi(ind_id, jenis, no, combo):
    bangun, n, hasil, varian, orientasi = combo
    lain = [b for b in _SEMUA_BANGUN if b != hasil][:2]
    pertanyaan = "Bangun apa bentuk setiap bagian pada gambar?"
    pilihan, jawaban = make_pilihan_teks(
        0, [hasil] + lain,
        f"{seed_base(ind_id)}:{jenis}:{bangun}:{n}:{hasil}:{varian}:{orientasi}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "bangun_awal": bangun, "jumlah_bagian": n,
        "bangun_hasil": hasil, "varian": varian, "orientasi": orientasi,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan satu {bangun} ({varian}) dengan garis potong {orientasi} yang "
                    f"membaginya menjadi {n} bagian. {pertanyaan} Jawaban: {hasil}."),
    }


def build_bangun_ruang_grid(ind_id, jenis, no, combo):
    bangun, posisi, susunan, jumlah = combo
    lain = [b for b in _CIRI_RUANG if b != bangun][:2]
    semua_bangun = ['kubus', 'balok', 'kerucut', 'bola']
    lainnya = [b for b in semua_bangun if b != bangun]
    urutan_bangun = list(lainnya)
    urutan_bangun.insert(max(0, min(posisi - 1, len(urutan_bangun))), bangun)
    pertanyaan = f"Bangun ke-{posisi} pada gambar berbentuk apa?"
    pilihan, jawaban = make_pilihan_teks(
        0, [bangun] + lain, f"{seed_base(ind_id)}:{jenis}:{bangun}:{posisi}:{susunan}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "bangun": bangun, "posisi": posisi, "susunan": susunan, "jumlah": jumlah,
        "urutan_bangun": urutan_bangun,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {jumlah} bangun ruang dalam susunan {susunan}; bangun ke-{posisi} "
                    f"adalah {bangun}. {pertanyaan} Jawaban: {bangun}."),
    }


def build_bangun_ruang_benda(ind_id, jenis, no, combo):
    benda, bangun, varian = combo
    lain = [b for b in _CIRI_RUANG if b != bangun][:2]
    pertanyaan = f"{benda.capitalize()} ini berbentuk bangun ruang apa?"
    pilihan, jawaban = make_pilihan_teks(
        0, [bangun] + lain, f"{seed_base(ind_id)}:{jenis}:{benda}:{bangun}:{varian}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda": benda, "bangun": bangun, "varian": varian,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan gambar {benda} ({varian}) dengan bentuk yang jelas. "
                    f"{pertanyaan} Jawaban: {bangun}."),
    }


def build_bangun_ruang_berlabel(ind_id, jenis, no, combo):
    bangun, aspek, varian = combo
    c = _CIRI_RUANG[bangun]
    if aspek == 'bentuk keseluruhan':
        pertanyaan = "Apa nama bangun ruang ini? Jelaskan bentuk keseluruhannya."
        rubrik = [f"Anak menyebut nama bangun dengan benar: {bangun}",
                  f"Anak menyebut bentuk keseluruhannya, bukan hanya satu sisinya"]
    elif aspek == 'permukaan':
        pertanyaan = (f"Berapa permukaan datar yang dimiliki bangun ini? "
                      "Apakah bangun ini memiliki permukaan lengkung?")
        rubrik = [f"Anak menyebut jumlah permukaan datar: {c['datar']}",
                  f"Anak menyatakan ada atau tidaknya permukaan lengkung "
                  f"({'ada' if c['lengkung'] else 'tidak ada'})"]
    else:
        pertanyaan = "Berapa rusuk dan titik sudut yang dimiliki bangun ruang ini?"
        rubrik = [f"Anak menyebut jumlah rusuk: {c['rusuk']}",
                  f"Anak menyebut jumlah titik sudut: {c['sudut']}"
                  + (f" dan adanya titik puncak" if c['puncak'] else "")]
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "bangun": bangun, "aspek": aspek, "varian": varian,
        "permukaan_datar": c['datar'], "permukaan_lengkung": c['lengkung'],
        "rusuk": c['rusuk'], "titik_sudut": c['sudut'],
        "pertanyaan": pertanyaan,
        "panduan": (f"Tampilkan {bangun} ({varian}) dengan permukaan, rusuk, dan titik sudut terlihat jelas. "
                    "Catat deskripsi anak dan nilai sesuai rubrik."),
        "rubrik": rubrik,
    }


def build_bangun_ruang_ciri(ind_id, jenis, no, combo):
    bangun, unsur, varian = combo
    c = _CIRI_RUANG[bangun]
    frasa = {
        'datar':    (f"punya {c['datar']} permukaan datar" if c['datar']
                     else "tidak punya permukaan datar"),
        'lengkung': ("punya permukaan lengkung" if c['lengkung']
                     else "tidak punya permukaan lengkung"),
        'rusuk':    (f"punya {c['rusuk']} rusuk" if c['rusuk'] else "tidak punya rusuk"),
        'sudut':    (f"punya {c['sudut']} titik sudut" if c['sudut']
                     else ("punya satu titik puncak" if c['puncak'] else "tidak punya titik sudut")),
    }[unsur]
    lain = [b for b in _CIRI_RUANG if b != bangun][:2]
    pertanyaan = "Bangun ruang mana yang memiliki ciri tertulis pada gambar?"
    pilihan, jawaban = make_pilihan_teks(
        0, [bangun] + lain, f"{seed_base(ind_id)}:{jenis}:{bangun}:{unsur}:{varian}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "bangun": bangun, "unsur": unsur, "ciri": frasa, "varian": varian,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": ("Tampilkan teks ciri dan ketiga ilustrasi bangun ruang sesuai deskripsi gambar. "
                    "Sampaikan pertanyaan yang tercantum pada soal."),
    }


def build_bangun_ruang_detail(ind_id, jenis, no, combo):
    bangun, unsur, varian = combo
    c = _CIRI_RUANG[bangun]
    nilai = {'permukaan datar': c['datar'], 'permukaan lengkung': c['lengkung'],
             'rusuk': c['rusuk'], 'titik sudut': c['sudut']}[unsur]
    pertanyaan = (f"Apakah {bangun} memiliki {unsur}? Tunjukkan alasanmu pada gambar."
                  if nilai == 0 else
                  f"Berapa {unsur} yang dimiliki {bangun}? Tunjukkan bagian-bagiannya pada gambar.")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "bangun": bangun, "unsur": unsur, "nilai": nilai, "varian": varian,
        "bentuk_sisi": c['bentuk_sisi'],
        "pertanyaan": pertanyaan,
        "panduan": (f"Tampilkan {bangun} ({varian}) dengan permukaan diberi arsir sesuai jenisnya, "
                    f"titik sudut ditandai titik, dan rusuk digaris tebal. "
                    "Amati respons dan penunjukan anak, lalu nilai sesuai rubrik."),
        "rubrik": (
            [f"Anak menyatakan bahwa {bangun} tidak punya {unsur}",
             f"Anak menunjukkan alasannya pada gambar, bukan hanya menjawab 'tidak ada'"]
            if nilai == 0 else
            [f"Anak menyatakan banyaknya {unsur} dengan benar: {nilai}",
             f"Anak menunjuk {unsur} pada gambar, bukan hanya menyebut angkanya"]
        ),
    }


def build_bangun_ruang_koleksi(ind_id, jenis, no, combo):
    kriteria, n_target, jumlah, varian = combo
    anggota = dict(_KRITERIA_RUANG)[kriteria]
    pertanyaan = f"Pada kumpulan bangun ruang ini, ada berapa bangun yang {kriteria}?"
    pilihan, jawaban = make_pilihan_angka(
        n_target, f"{seed_base(ind_id)}:{jenis}:{kriteria}:{n_target}:{varian}", n_max=jumlah)
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "kriteria": kriteria, "n_target": n_target, "jumlah": jumlah, "varian": varian,
        "contoh_anggota": anggota,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {jumlah} bangun ruang beragam, {n_target} di antaranya {kriteria} "
                    f"(misalnya {', '.join(anggota[:2])}). {pertanyaan} Jawaban: {n_target}."),
    }


def build_posisi_relatif(ind_id, jenis, no, combo):
    benda, acuan, relasi, jumlah = combo
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda": benda, "acuan": acuan, "relasi": relasi, "jumlah_benda": jumlah,
        "pertanyaan": f"Di mana posisi {benda} terhadap {acuan}?",
        "panduan": (f"Tampilkan ilustrasi ruangan dengan {jumlah} benda; letakkan {benda} "
                    f"{relasi} {acuan}. Catat jawaban anak dan nilai sesuai rubrik."),
        "rubrik": [
            f"Anak menyatakan posisi {benda} dengan kata yang tepat: {relasi}",
            f"Anak menyebut {acuan} sebagai acuan posisinya, bukan benda lain",
        ],
    }


_PENANDA_LOKASI = [
    'pohon', 'rumah', 'taman', 'sekolah', 'kolam', 'lapangan',
    'perpustakaan', 'ayunan', 'kebun', 'halte', 'kantin', 'air mancur',
]

def build_denah_grid(ind_id, jenis, no, combo):
    n, kol, bar, urut = combo
    c, r = kol, bar
    for a in urut:
        if a == 'kanan':  c += 1
        elif a == 'kiri': c -= 1
        elif a == 'atas': r -= 1
        else:             r += 1
    awal_sel = bar * n + kol
    akhir_sel = r * n + c
    langkah = ', '.join(f"satu kotak ke {a}" for a in urut)
    rng = random.Random(int(hashlib.md5(
        f"{seed_base(ind_id)}:{jenis}:landmark:{n}:{kol}:{bar}:{'-'.join(urut)}".encode()
    ).hexdigest(), 16) % 2**32)
    lokasi = rng.sample(_PENANDA_LOKASI, 3)
    lokasi_benar = lokasi[0]
    sel_bebas = [i for i in range(n * n) if i not in (awal_sel, akhir_sel)]
    rng.shuffle(sel_bebas)
    posisi_penanda = [
        {"lokasi": lokasi_benar, "sel": akhir_sel},
        {"lokasi": lokasi[1], "sel": sel_bebas[0]},
        {"lokasi": lokasi[2], "sel": sel_bebas[1]},
    ]
    pertanyaan = f"Mulai dari bintang. Bergerak {langkah}. Ikon tempat apa yang dicapai?"
    pilihan, jawaban = make_pilihan_teks(
        0, lokasi, f"{seed_base(ind_id)}:{jenis}:{awal_sel}:{'-'.join(urut)}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "ukuran": f"{n}x{n}", "awal_sel": awal_sel, "tujuan": lokasi_benar,
        "penanda_lokasi": posisi_penanda, "arah": list(urut),
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan petak {n}×{n} tanpa label baris-kolom. Tandai titik mulai dengan bintang "
                    f"dan tampilkan ikon tempat di petak yang ditentukan. {pertanyaan} Jawaban: {lokasi_benar}."),
    }


def build_durasi_aktivitas(ind_id, jenis, no, combo):
    akt_a, akt_b, selisih, geser_a, geser_b, faktor = combo
    dur_a = max(1, _DURASI[akt_a] + geser_a * faktor)
    if geser_b == 'sama':
        dur_b = dur_a
        benar = "Sama lama"
    else:
        dur_b = max(1, _DURASI[akt_b] + geser_b * faktor)
        if dur_b == dur_a:
            dur_b += faktor
        benar = f"{akt_a.capitalize()} lebih lama" if dur_a > dur_b else f"{akt_b.capitalize()} lebih lama"
    opts = [f"{akt_a.capitalize()} lebih lama", f"{akt_b.capitalize()} lebih lama", "Sama lama"]
    pertanyaan = "Aktivitas mana yang berlangsung lebih lama berdasarkan gambar?"
    pilihan, jawaban = make_pilihan_teks(
        opts.index(benar), opts, f"{seed_base(ind_id)}:{jenis}:{akt_a}:{akt_b}:{dur_a}:{dur_b}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "aktivitas_a": akt_a, "durasi_a": dur_a,
        "aktivitas_b": akt_b, "durasi_b": dur_b, "selisih": selisih,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan dua panel berdampingan: {akt_a} dengan bilah waktu {dur_a} menit "
                    f"dan {akt_b} dengan bilah waktu {dur_b} menit. {pertanyaan} Jawaban: {benar}."),
    }


def build_turus_piktogram(ind_id, jenis, no, combo):
    kategori, jml, mode = combo
    pasang = list(zip(kategori, jml))
    tertinggi = max(jml)
    menang = [k for k, v in pasang if v == tertinggi]
    if len(kategori) == 2:
        opts = [f"{kategori[0].capitalize()}", f"{kategori[1].capitalize()}", "Sama banyak"]
        benar = "Sama banyak" if jml[0] == jml[1] else f"{menang[0].capitalize()}"
        pertanyaan = f"Berdasarkan {mode} ini, kategori mana yang lebih banyak?"
    else:
        opts = [k.capitalize() for k in kategori[:3]]
        benar = menang[0].capitalize()
        if benar not in opts:
            opts = [benar] + opts[:2]
        pertanyaan = f"Berdasarkan {mode} ini, kategori mana yang paling banyak?"
    pilihan, jawaban = make_pilihan_teks(
        opts.index(benar), opts, f"{seed_base(ind_id)}:{jenis}:{'-'.join(kategori)}:{jml}:{mode}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "mode": mode, "kategori": list(kategori), "jumlah": list(jml),
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {mode} dengan baris "
                    + "; ".join(f"{k}: {v}" for k, v in pasang)
                    + f". {pertanyaan} Jawaban: {benar}."),
    }


def build_sortir_kategori(ind_id, jenis, no, combo):
    dasar, kategori, target, anggota, bpk = combo
    benar = target.capitalize()
    opts = [k.capitalize() for k in kategori[:3]]
    if benar not in opts:
        opts = [benar] + opts[:2]
    pertanyaan = f"{anggota.capitalize()} masuk kelompok mana?"
    pilihan, jawaban = make_pilihan_teks(
        opts.index(benar), opts,
        f"{seed_base(ind_id)}:{jenis}:{dasar}:{'-'.join(kategori)}:{target}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "dasar": dasar,
        "kategori": list(kategori), "target": target, "anggota": anggota,
        "benda_per_kategori": bpk,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {bpk * len(kategori)} benda acak yang dapat dikelompokkan "
                    f"menurut {dasar} ke dalam kelompok {', '.join(kategori)}, "
                    f"lalu tandai satu {anggota}. {pertanyaan} Jawaban: {benar}."),
    }


def build_data_tabel(ind_id, jenis, no, combo, mode):
    kategori, jml = combo
    pasang = list(zip(kategori, jml))
    simbol = "turus (IIII dicoret untuk lima)" if mode == 'turus' else "satu gambar untuk satu benda"
    pertanyaan = ("Sajikan data pada tabel dalam bentuk turus. Kelompokkan setiap lima turus "
                  "dengan satu garis menyilang." if mode == 'turus' else
                  "Sajikan data pada tabel dalam bentuk piktogram. Gunakan satu gambar "
                  "untuk mewakili satu benda.")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "mode": mode, "kategori": list(kategori), "jumlah": list(jml),
        "total": sum(jml),
        "pertanyaan": pertanyaan,
        "panduan": (f"Tampilkan tabel data dua kolom: "
                    + "; ".join(f"{k} = {v}" for k, v in pasang)
                    + f". Contoh cara mencatat: {simbol}. Pastikan ruang jawaban pada halaman "
                    "cukup untuk setiap kategori. Amati penyajian anak dan nilai sesuai rubrik."),
        "rubrik": [
            f"Anak membuat {mode} untuk seluruh {len(kategori)} kategori tanpa ada yang terlewat",
            f"Banyaknya tanda pada setiap kategori sesuai datanya ("
            + ", ".join(f"{k}={v}" for k, v in pasang) + ")",
            f"Anak memberi label kategori pada setiap baris {mode}",
        ],
    }


# ── penjelasan_konsep (PGT) dan penerapan_nyata (PYN) ───────────────────────

def _penjelasan_pgt(soal, st, operasi):
    """Teks penjelasan_konsep yang orang tua bacakan SEBELUM anak mengerjakan soal PGT."""
    benda  = soal.get('benda', 'benda')
    a      = soal.get('a', '')
    b      = soal.get('b', '')

    if st == 'kumpulan_benda':
        return (f"Menghitung benda artinya menyebut satu angka untuk setiap benda, mulai dari 1 "
                f"dan naik satu langkah setiap kali menunjuk benda baru. "
                f"Angka terakhir yang kita sebut adalah jumlah semua benda.")
    if st == 'subitasi':
        return (f"Ada angka yang bisa langsung kita kenali tanpa menghitung satu per satu—"
                f"seperti titik-titik pada dadu. Coba lihat sebentar dan langsung katakan berapa banyaknya, "
                f"tanpa menghitung satu per satu.")
    if st == 'angka_tunggal':
        return (f"Setiap bilangan punya lambang (simbol) tersendiri. "
                f"Lambang inilah yang kita baca dan tulis. "
                f"Coba lihat kartu ini dan katakan angka berapa yang tertulis.")
    if st == 'nama_bilangan':
        return (f"Bilangan punya dua cara penulisan: nama (misalnya 'lima') dan lambang (misalnya '5'). "
                f"Keduanya mewakili nilai yang sama. "
                f"Coba baca kartu ini lalu tuliskan lambang bilangannya.")
    if st == 'kumpulan_kartu':
        return (f"Mencocokkan lambang bilangan dengan banyak benda disebut korespondensi satu-satu: "
                f"setiap benda mendapat tepat satu angka, tidak lebih dan tidak kurang. "
                f"Hitung {benda} dalam gambar, lalu pilih lambang bilangan yang sesuai.")
    if st == 'kartu_angka_tersebar':
        return (f"Bilangan-bilangan bisa diurutkan dari terkecil ke terbesar (naik) atau sebaliknya (turun). "
                f"Bilangan yang lebih kecil nilainya selalu ada di kiri saat diurutkan naik. "
                f"Coba lihat kartu-kartu angka ini dan tentukan urutannya.")
    if st in ('nilai_tempat_blok', 'tabel_nilai_tempat'):
        return (f"Angka dua digit punya dua bagian: puluhan dan satuan. "
                f"Contoh: 23 artinya 2 puluhan (20) dan 3 satuan (3). "
                f"Lihat blok-blok ini dan tentukan bilangan yang ditunjukkannya.")
    if st == 'number_bond':
        return (f"Number bond menunjukkan bahwa satu bilangan bisa diuraikan menjadi dua bagian. "
                f"Jika total adalah {soal.get('total','...')}, "
                f"bagian pertama adalah {soal.get('bagian_a','...')}, berapakah bagian keduanya?")
    if st == 'kalimat_operasi':
        if operasi == 'penj':
            return (f"Penjumlahan artinya menggabungkan dua kelompok menjadi satu. "
                    f"Kita tulis dengan tanda '+' dan hasilnya ada di sebelah tanda '='. "
                    f"Coba hitung {a} + {b} dengan cara menghitung lanjut dari {a}.")
        return (f"Pengurangan artinya mengambil sebagian dari satu kelompok. "
                f"Kita mulai dari bilangan yang lebih besar ({a}), "
                f"lalu hitung mundur sebanyak {b} langkah.")
    if st in ('dua_kumpulan_operasi', 'kalimat_nb_operasi'):
        if operasi == 'penj':
            bl = soal.get('benda_kiri', 'benda pertama')
            br = soal.get('benda_kanan', 'benda kedua')
            return (f"Ketika dua kelompok benda digabungkan, kita gunakan penjumlahan. "
                    f"Ada {a} {bl} dan {b} {br}—kita gabungkan semuanya untuk mencari jumlah totalnya.")
        bl = soal.get('benda_kiri', benda)
        return (f"Ketika sebagian benda diambil atau berkurang, kita gunakan pengurangan. "
                f"Ada {a} {bl}, lalu {b} diambil—berapa yang tersisa?")
    if st == 'kumpulan_coret':
        jml   = soal.get('jumlah_awal', a)
        coret = soal.get('jumlah_coret', b)
        return (f"Cara mudah menghitung pengurangan adalah dengan gambar: "
                f"gambar semua {benda}, lalu silang sebanyak yang diambil. "
                f"Ada {jml} {benda}, kita coret {coret}—benda yang tidak tercoret itulah sisanya.")
    if st == 'teks_cerita_nonrutin':
        return ("Masalah ini memiliki dua perubahan. Catat jumlah awal, lalu "
                "perhatikan apa yang bertambah dan apa yang diberikan. Susun "
                "langkah sesuai urutan cerita, kemudian periksa jumlah akhirnya.")
    if st in ('teks_cerita', 'teks_cerita_tulis'):
        op = soal.get('operasi', operasi)
        if op == 'penj':
            return (f"Soal cerita penjumlahan menceritakan situasi di mana ada sesuatu yang bertambah—"
                    f"diberi, dikumpulkan, atau bergabung. "
                    f"Dengarkan ceritanya, temukan angka-angkanya, lalu tambahkan.")
        return (f"Soal cerita pengurangan menceritakan situasi di mana ada sesuatu yang berkurang—"
                f"diambil, dimakan, diberikan, atau hilang. "
                f"Dengarkan ceritanya, temukan angka-angkanya, lalu kurangkan.")
    if st == 'kalimat_kotak':
        op = soal.get('operasi', operasi)
        if op == 'penj':
            return (f"Ketika satu angka dalam kalimat matematika tidak diketahui, "
                    f"kita taruh kotak kosong (___). "
                    f"Tugas kita adalah mencari angka yang tepat agar kalimat penjumlahannya menjadi benar.")
        return (f"Ketika satu angka dalam kalimat matematika tidak diketahui, "
                f"kita taruh kotak kosong (___). "
                f"Tugas kita adalah mencari angka yang tepat agar kalimat pengurangannya menjadi benar.")
    if st in ('pecahan_benda', 'pecahan_kumpulan'):
        pb = soal.get('pembagi', 2)
        nama = "setengah" if pb == 2 else "seperempat"
        bagian = "dua" if pb == 2 else "empat"
        return (f"{nama.capitalize()} artinya satu benda (atau kumpulan) dibagi menjadi {bagian} bagian "
                f"yang SAMA BESAR (atau sama banyak). "
                f"Jika bagian-bagiannya tidak sama, itu bukan {nama}.")
    if st in ('pola_visual', 'pola_salin'):
        return (f"Pola adalah urutan yang mengikuti aturan tertentu. "
                f"Menyusun pola berarti menempatkan setiap unsur pada posisi yang "
                f"sesuai aturan itu, dari posisi pertama sampai terakhir. "
                f"Perhatikan contohnya dahulu, lalu periksa susunan mana yang "
                f"mengikuti contoh itu di seluruh posisinya.")
    if st == 'pola_buat':
        return (f"Pola adalah urutan yang mengikuti aturan tertentu. "
                f"Jika aturannya sudah diketahui, kita dapat membuat polanya sendiri. "
                f"Terapkan aturan itu satu posisi demi satu posisi, dan jangan "
                f"berganti aturan di tengah jalan.")
    if st in ('pola_lanjut', 'atribut_lanjut'):
        return (f"Pola adalah urutan yang berulang mengikuti aturan tertentu. "
                f"Jika kita tahu aturannya, kita bisa menebak elemen berikutnya. "
                f"Coba temukan aturan pola ini terlebih dahulu, baru tentukan jawabannya.")
    if st in ('pola_lengkap', 'atribut_pola'):
        return (f"Pola adalah urutan yang mengikuti aturan tertentu. "
                f"Menjelaskan pola berarti menyebutkan aturannya dengan kata-kata, "
                f"misalnya 'merah lalu biru, berulang'. "
                f"Perhatikan unsur mana yang kembali muncul dan pada urutan keberapa.")
    if st == 'sortir_atribut':
        return (f"Mengelompokkan benda berarti menemukan persamaan cirinya. "
                f"Benda yang punya ciri yang sama dimasukkan ke kelompok yang sama. "
                f"Coba perhatikan warna, bentuk, atau ukuran benda-benda ini.")
    if st == 'neraca_seimbang':
        return (f"Tanda '=' dalam matematika artinya SAMA NILAINYA. "
                f"Neraca seimbang ketika kedua sisinya bernilai sama—tidak ada yang lebih berat. "
                f"Lihat neraca ini: apakah kedua sisinya sama?")
    if st == 'neraca_operasi':
        return (f"Kita bisa mengecek kebenaran kalimat matematika dengan neraca: "
                f"sisi kiri adalah kalimat operasinya, sisi kanan adalah hasilnya. "
                f"Jika neraca seimbang, kalimatnya benar.")
    if st in ('bangun_datar_grid', 'benda_bangun_datar', 'bangun_berlabel'):
        return (f"Bangun datar adalah bentuk yang punya panjang dan lebar. "
                f"Segitiga punya 3 sisi, persegi punya 4 sisi sama panjang, "
                f"persegi panjang punya 4 sisi, dan lingkaran tidak punya sisi lurus. "
                f"Coba kenali bangun datar dalam gambar ini.")
    if st in ('perbandingan_panjang', 'neraca_miring'):
        return (f"Kita bisa membandingkan panjang atau berat benda: lebih panjang/berat, lebih pendek/ringan, "
                f"atau sama. Untuk membandingkan panjang, sejajarkan ujung awalnya. "
                f"Untuk berat, gunakan neraca atau rasakan beratnya.")
    if st == 'pengukuran_hitung':
        sat = soal.get('satuan', 'satuan')
        return (f"Mengukur artinya mengetahui berapa banyak satuan yang muat dari ujung ke ujung benda. "
                f"Kita susun {sat} rapat-rapat di sepanjang benda, lalu hitung berapa banyaknya.")
    if st == 'pengukuran_cara':
        sat = soal.get('satuan', 'satuan')
        return (f"Hasil pengukuran hanya benar bila caranya benar. Semua {sat} harus berukuran sama, "
                f"disusun mulai dari ujung benda, rapat tanpa celah, dan tidak saling menimpa. "
                f"Kalau ada celah hasilnya terlalu sedikit, kalau menimpa hasilnya terlalu banyak.")
    if st == 'pengukuran_acuan':
        sat = soal.get('acuan', 'satuan')
        return (f"Dua benda bisa dibandingkan tanpa didekatkan, asalkan keduanya diukur dengan "
                f"satuan acuan yang sama. Benda yang membutuhkan lebih banyak {sat} berarti lebih panjang. "
                f"Bandingkan kedua bilangan hasil pengukurannya.")
    if st == 'neraca_satuan':
        sat = soal.get('satuan', 'satuan')
        return (f"Berat benda bisa dinyatakan dengan satuan tidak baku memakai neraca. "
                f"Ketika neraca seimbang, berat benda sama dengan berat seluruh {sat} di sisi lain. "
                f"Hitung banyaknya {sat} di sisi yang seimbang itu.")
    if st in ('perkiraan_panjang', 'perkiraan_berat'):
        sat = soal.get('satuan', 'satuan')
        dim = soal.get('dimensi', 'ukuran')
        return (f"Mengestimasi berarti menduga dengan beralasan, bukan menebak sembarangan. "
                f"Lihat satu {sat} sebagai acuan, lalu bayangkan berapa kali {sat} itu "
                f"memenuhi {dim} bendanya. Perkiraan yang dekat sudah sangat baik.")
    if st == 'dua_neraca':
        return (f"Kita bisa membandingkan benda secara tidak langsung menggunakan acuan. "
                f"Jika A lebih berat dari X, dan X lebih berat dari B, maka A pasti lebih berat dari B. "
                f"Ini disebut sifat transitif.")
    if st == 'teks_pecahan':
        pb   = soal.get('pembagi', 2)
        nama = "setengah" if pb == 2 else "seperempat"
        bgn  = "dua" if pb == 2 else "empat"
        return (f"Ketika kita membagi rata sejumlah benda menjadi {bgn} kelompok sama banyak, "
                f"setiap kelompok adalah {nama} dari seluruhnya. "
                f"Dengarkan ceritanya dan hitung berapa isi setiap bagian.")
    if st == 'perbandingan_angka':
        return (f"Kita bisa membandingkan dua bilangan dengan simbol: "
                f"'>' artinya lebih besar, '<' artinya lebih kecil, '=' artinya sama. "
                f"Bayangkan simbol '>' dan '<' seperti mulut buaya yang selalu 'memakan' bilangan yang lebih besar.")
    if st == 'urutan_angka':
        return (f"Mengurutkan bilangan artinya menyusunnya dari terkecil ke terbesar atau sebaliknya. "
                f"Bandingkan setiap pasang bilangan untuk menentukan mana yang lebih kecil. "
                f"Coba urutkan bilangan-bilangan ini dengan benar.")
    if st == 'kalimat_kotak':
        return (f"Kotak kosong mewakili tepat satu bilangan yang belum diketahui. Gunakan hubungan "
                f"penjumlahan atau pengurangan pada cerita untuk menemukan bilangan yang membuat "
                f"kalimat matematika itu benar.")
    if st == 'perbandingan':
        bl = soal.get('benda_kiri', 'kiri')
        br = soal.get('benda_kanan', 'kanan')
        return (f"Kita bisa membandingkan dua kumpulan benda: mana yang lebih banyak, lebih sedikit, atau sama. "
                f"Hitung {bl} dan {br} satu per satu, lalu bandingkan hasilnya.")
    if st == 'kalimat_bersesuaian':
        return (f"Penjumlahan dan pengurangan adalah dua operasi yang berkebalikan. "
                f"Kalau 3 + 5 = 8, maka 8 − 5 = 3. Bilangan yang sama hanya berpindah tempat. "
                f"Cari kalimat yang memakai ketiga bilangan yang sama dengan operasi kebalikannya.")
    if st == 'pecahan_gambar_tulis':
        return (f"Simbol pecahan ditulis dengan dua angka: angka bawah menyatakan benda dibagi "
                f"menjadi berapa bagian sama besar, angka atas menyatakan berapa bagian yang diambil. "
                f"Satu dari dua bagian ditulis 1/2, satu dari empat bagian ditulis 1/4.")
    if st in ('bangun_koleksi', 'bangun_ruang_koleksi'):
        return (f"Mengelompokkan bangun berarti memeriksa satu ciri pada setiap bangun, lalu "
                f"menghitung berapa bangun yang punya ciri itu. "
                f"Periksa satu per satu dan jangan terkecoh oleh warna atau ukurannya.")
    if st == 'bangun_susun':
        return (f"Beberapa bangun datar bisa digabung menjadi bangun baru. "
                f"Dua segitiga siku-siku yang sama bisa menjadi persegi panjang. "
                f"Bayangkan kepingnya digeser dan dirapatkan tanpa celah.")
    if st == 'bangun_bagi':
        return (f"Satu bangun datar bisa diuraikan menjadi beberapa bangun yang lebih kecil. "
                f"Seluruh bagian harus menutupi bangun semula tanpa celah dan tanpa tumpang tindih. "
                f"Perhatikan garis putus-putusnya sebagai tempat memotong.")
    if st in ('bangun_ruang_grid', 'bangun_ruang_benda'):
        return (f"Bangun ruang punya bentuk tiga dimensi: kubus seperti dadu, balok seperti kotak "
                f"sepatu, kerucut seperti topi ulang tahun, dan bola seperti bola sepak. "
                f"Warna dan ukuran boleh berbeda, bentuk keseluruhannya yang menentukan namanya.")
    if st in ('bangun_ruang_berlabel', 'bangun_ruang_detail', 'bangun_ruang_ciri'):
        return (f"Bangun ruang dikenali dari unsurnya: permukaan datar atau lengkung, rusuk sebagai "
                f"garis pertemuan dua permukaan, dan titik sudut sebagai pertemuan beberapa rusuk. "
                f"Kubus punya 6 permukaan datar, 12 rusuk, dan 8 titik sudut; bola tidak punya "
                f"rusuk maupun titik sudut.")
    if st == 'posisi_relatif':
        return (f"Posisi suatu benda selalu dinyatakan terhadap benda lain sebagai acuan. "
                f"Benda yang sama bisa disebut 'di kiri' atau 'di kanan' tergantung acuannya. "
                f"Tentukan dulu acuannya, baru sebutkan posisinya.")
    if st == 'denah_grid':
        return (f"Petak membantu kita melihat perpindahan. Mulailah dari tanda bintang, lalu ikuti setiap "
                f"petunjuk arah satu petak demi satu petak. Perhatikan ikon tempat untuk mengetahui "
                f"lokasi akhir; huruf atau nomor koordinat tidak diperlukan.")
    if st == 'durasi_aktivitas':
        return (f"Lama suatu kegiatan diukur dengan satuan waktu seperti menit. "
                f"Semakin besar angka menitnya, semakin lama kegiatan itu berlangsung. "
                f"Bandingkan kedua angkanya untuk menentukan mana yang lebih lama.")
    if st == 'turus_piktogram':
        return (f"Turus dan piktogram adalah cara menyajikan data agar mudah dibaca. "
                f"Pada turus, setiap benda ditandai satu garis dan lima garis dikelompokkan. "
                f"Pada piktogram, setiap benda digambar satu gambar. Hitung tiap baris lalu bandingkan.")
    if st == 'sortir_kategori':
        return (f"Menyortir data berarti menempatkan setiap benda ke kategori yang sesuai sifatnya. "
                f"Apel masuk kategori buah, pensil masuk kategori alat tulis. "
                f"Tanyakan pada diri sendiri: benda ini termasuk jenis apa?")
    if st in ('data_turus', 'data_piktogram'):
        return (f"Data dalam tabel bisa diubah menjadi turus atau piktogram tanpa mengubah jumlahnya. "
                f"Banyaknya tanda yang kamu gambar harus sama dengan angka pada tabel, "
                f"dan setiap baris harus diberi label kategorinya.")
    return (f"Perhatikan gambar dan petunjuk dengan seksama. "
            f"Pikirkan langkah-langkahnya sebelum menjawab.")


def _penerapan_nyata_pyn(soal, st, operasi):
    """Teks penerapan_nyata yang anak terima SETELAH menjawab soal PYN."""
    a      = soal.get('a', '')
    b      = soal.get('b', '')

    if st == 'kumpulan_benda':
        return (f"Angka terakhir saat menghitung bukan hanya untuk benda terakhir—ia mewakili SEMUA benda. "
                f"Ini disebut prinsip kardinal. "
                f"Coba hitung benda-benda di sekitarmu dan ingat: angka terakhirmu adalah jawabannya!")
    if st == 'subitasi':
        return (f"Kemampuan mengenali jumlah benda sekaligus tanpa menghitung disebut subitasi. "
                f"Semakin sering berlatih, otak kita makin cepat mengenali pola. "
                f"Ahli matematika bisa subitasi sampai 7 benda sekaligus!")
    if st == 'angka_tunggal':
        return (f"Lambang angka yang kita pakai (0–9) disebut angka Hindu-Arab dan dipakai di seluruh dunia. "
                f"Di manapun kamu pergi, orang akan mengenal lambang-lambang angka ini!")
    if st == 'nama_bilangan':
        return (f"Nama bilangan berbeda-beda di setiap bahasa, tapi lambangnya sama di seluruh dunia. "
                f"'Lima' dalam bahasa Indonesia = 'five' dalam bahasa Inggris = '5' dalam lambang bilangan.")
    if st == 'kumpulan_kartu':
        return (f"Korespondensi satu-satu ada di kehidupan sehari-hari: "
                f"satu kursi untuk satu orang, satu nomor untuk satu rumah, satu nama untuk satu anak. "
                f"Ini adalah dasar dari semua pengkodean dan sistem penomoran!")
    if st == 'kartu_angka_tersebar':
        return (f"Mengurutkan bilangan berguna dalam kehidupan: nomor halaman buku, nomor antrian, "
                f"nomor rumah di jalan—semuanya pakai urutan bilangan. "
                f"Dapatkah kamu menemukan contoh urutan bilangan lain di sekitarmu?")
    if st in ('nilai_tempat_blok', 'tabel_nilai_tempat'):
        return (f"Nilai tempat sangat penting! Angka yang sama di posisi berbeda punya nilai berbeda: "
                f"angka '2' di posisi puluhan bernilai 20, tapi di posisi satuan bernilai 2. "
                f"Itulah kenapa kita harus hati-hati menulis angka di kolom yang tepat.")
    if st == 'number_bond':
        return (f"Number bond menunjukkan hubungan tiga bilangan sekaligus. "
                f"Jika kamu tahu total = {soal.get('total','...')}, "
                f"bagian_a = {soal.get('bagian_a','...')}, dan bagian_b = {soal.get('bagian_b_kosong','...')}, "
                f"maka kamu juga tahu {soal.get('bagian_a','')} + {soal.get('bagian_b_kosong','')} = {soal.get('total','')} "
                f"dan {soal.get('total','')} − {soal.get('bagian_a','')} = {soal.get('bagian_b_kosong','')}!")
    if st == 'kalimat_operasi':
        if operasi == 'penj':
            return (f"Penjumlahan bisa dilakukan dari kiri ke kanan ATAU kanan ke kiri—hasilnya sama! "
                    f"{a} + {b} = {soal.get('hasil','')} dan {b} + {a} = {soal.get('hasil','')} juga. "
                    f"Ini disebut sifat komutatif penjumlahan.")
        return (f"Berbeda dari penjumlahan, pengurangan tidak bisa dibalik. "
                f"{a} − {b} = {soal.get('hasil','')} tapi {b} − {a} tidak sama dengan itu. "
                f"Itulah kenapa urutan angka dalam pengurangan sangat penting!")
    if st in ('dua_kumpulan_operasi', 'kalimat_nb_operasi'):
        op = soal.get('operasi', operasi)
        if op == 'penj':
            return (f"Penjumlahan ada di mana-mana! Ketika kamu kumpulkan mainan, hitung teman yang hadir, "
                    f"atau tambahkan uang jajanmu—kamu sedang melakukan penjumlahan.")
        return (f"Pengurangan juga ada di mana-mana! Ketika kamu memakan sebagian cemilanmu, "
                f"memberikan sebagian pensilmu, atau menghitung berapa yang tersisa dari uang sakumu.")
    if st == 'kumpulan_coret':
        return (f"Model coretan membantu kita 'melihat' pengurangan. "
                f"Nanti kamu akan bisa menghitung pengurangan di kepala tanpa perlu menggambar—"
                f"ini disebut hitung mental. Latihan terus agar semakin mahir!")
    if st == 'teks_cerita_nonrutin':
        return ("Masalah dua langkah dapat diselesaikan dengan mengikuti perubahan "
                "secara berurutan. Tandai jumlah awal, tambahkan benda yang "
                "didapatkan, lalu kurangi benda yang diberikan. Strategi yang "
                "kamu susun membantu memeriksa bahwa hasilnya sesuai cerita.")
    if st in ('teks_cerita', 'teks_cerita_tulis'):
        return (f"Matematika ada di mana-mana dalam cerita kehidupan! "
                f"Ketika menghitung uang jajan, menghitung teman yang datang, atau berbagi makanan—"
                f"kamu sedang menggunakan operasi hitung. "
                f"Coba buat cerita sendiri yang melibatkan angka-angka!")
    if st == 'kalimat_kotak':
        return (f"Mencari angka yang tidak diketahui adalah dasar aljabar yang akan kamu pelajari nanti. "
                f"Di sekolah menengah, kotak kosong ini akan menjadi huruf 'x' atau 'n'. "
                f"Kamu sudah mulai berpikir seperti ahli matematika!")
    if st in ('pecahan_benda', 'pecahan_kumpulan'):
        pb   = soal.get('pembagi', 2)
        nama = "setengah" if pb == 2 else "seperempat"
        return (f"Pecahan ada di kehidupan sehari-hari! "
                f"{nama.capitalize()} roti, {nama} gelas air, {nama} jam—semuanya adalah pecahan. "
                f"Kunci utamanya selalu sama: bagian-bagiannya HARUS sama besar.")
    if st == 'pola_buat':
        return (f"Membuat pola sendiri adalah pekerjaan perancang! Perancang kain batik, "
                f"pemasang ubin, dan penata taman semuanya menetapkan aturan lebih dahulu, "
                f"lalu menerapkannya berulang-ulang. "
                f"Cobalah membuat aturan polamu sendiri, lalu minta orang lain menebaknya.")
    if st in ('pola_visual', 'pola_salin', 'pola_lanjut', 'pola_lengkap',
              'atribut_pola', 'atribut_lanjut'):
        return (f"Pola ada di alam dan seni! Motif batik, susunan bata dinding, ritme lagu, "
                f"pergantian siang dan malam—semuanya adalah pola. "
                f"Otak kita sangat pandai mengenali pola, dan itu adalah kekuatan matematika!")
    if st == 'sortir_atribut':
        return (f"Mengelompokkan sangat berguna dalam kehidupan! "
                f"Di supermarket, semua buah di satu tempat dan semua susu di tempat lain—"
                f"itu adalah pengelompokan berdasarkan atribut. "
                f"Dapatkah kamu menemukan contoh pengelompokan lain di sekitarmu?")
    if st == 'neraca_seimbang':
        return (f"Tanda '=' disebut tanda kesamaan dan berarti 'sama nilainya'. "
                f"Kita pakai konsep kesamaan saat membagi sesuatu secara adil atau menukar barang "
                f"dengan nilai yang setara. Kesamaan adalah dasar dari keadilan!")
    if st == 'neraca_operasi':
        return (f"Kalimat matematika adalah pernyataan kebenaran. "
                f"Kita bisa mengecek kebenarannya seperti neraca: "
                f"jika kedua sisi seimbang, kalimatnya benar. "
                f"Ini adalah cara berpikir logis yang sangat berguna!")
    if st in ('bangun_datar_grid', 'benda_bangun_datar', 'bangun_berlabel'):
        return (f"Bangun datar ada di sekitar kita! Roda = lingkaran, pintu = persegi panjang, "
                f"atap rumah = segitiga, ubin lantai = persegi. "
                f"Dapatkah kamu menemukan bangun datar lain di sekitarmu?")
    if st in ('perbandingan_panjang', 'neraca_miring'):
        return (f"Membandingkan panjang dan berat adalah dasar pengukuran. "
                f"Nanti kita akan pakai penggaris dan timbangan untuk mendapatkan angka pastinya. "
                f"Ketika kita punya angka pastinya, kita bisa membandingkan benda yang tidak ada di depan kita!")
    if st in ('pengukuran_hitung', 'pengukuran_acuan'):
        return (f"Itulah kenapa kita butuh satuan baku seperti meter dan kilogram: "
                f"agar pengukuran bisa dibandingkan antar orang. "
                f"Jengkal setiap orang berbeda-beda, tapi 1 meter sama untuk semua orang di seluruh dunia!")
    if st == 'pengukuran_cara':
        return (f"Cara mengukur yang cermat menentukan segalanya. Tukang kayu yang menyisakan celah "
                f"saat mengukur akan memotong papan terlalu pendek, dan penjahit yang menimpakan "
                f"meteran akan membuat baju kekecilan. Ketelitian cara sama pentingnya dengan hitungannya!")
    if st == 'neraca_satuan':
        return (f"Neraca dua sisi adalah alat timbang tertua di dunia, dipakai pedagang ribuan tahun "
                f"sebelum ada timbangan digital. Prinsipnya tetap sama sampai hari ini: "
                f"seimbang berarti sama berat.")
    if st in ('perkiraan_panjang', 'perkiraan_berat'):
        return (f"Mengestimasi adalah keterampilan yang dipakai setiap hari: menakar apakah lemari "
                f"muat di sudut ruangan, atau apakah tas masih sanggup dibawa. "
                f"Insinyur pun memulai setiap rancangan dengan perkiraan sebelum menghitung tepat!")
    if st == 'dua_neraca':
        return (f"Membandingkan secara tidak langsung menggunakan acuan disebut sifat transitif. "
                f"'Jika A > B dan B > C, maka A > C.' "
                f"Prinsip ini dipakai dalam matematika, logika, dan bahkan dalam kehidupan sehari-hari!")
    if st == 'teks_pecahan':
        return (f"Membagi rata adalah matematika keadilan! "
                f"Ketika membagi kue dengan adil kepada teman-temanmu, "
                f"kamu sedang menggunakan konsep pecahan. "
                f"Pastikan setiap bagian sama banyaknya agar semua senang!")
    if st == 'perbandingan_angka':
        return (f"Simbol >, <, = dipakai setiap hari tanpa disadari! "
                f"'Harga di toko A lebih murah (<)' atau 'jumlahnya sama (=)'—"
                f"semuanya adalah perbandingan bilangan. "
                f"Dapatkah kamu menemukan contoh perbandingan lain di sekitarmu?")
    if st == 'urutan_angka':
        return (f"Mengurutkan sangat berguna dalam kehidupan: nomor halaman buku, nomor antrian, "
                f"nomor rumah di jalan—semuanya pakai urutan bilangan. "
                f"Komputer pun bekerja dengan mengurutkan data agar bisa dicari dengan cepat!")
    if st == 'perbandingan':
        return (f"Membandingkan banyaknya benda adalah dasar dari berpikir kritis. "
                f"Ketika berbelanja ('mana yang lebih banyak?'), membagi makanan ('sudah sama?'), "
                f"atau bermain ('siapa yang punya lebih banyak?')—kamu menggunakan perbandingan!")
    if st == 'kalimat_bersesuaian':
        return (f"Hubungan kebalikan ini dipakai setiap hari! Saat kamu membayar Rp8.000 dengan "
                f"uang Rp10.000, kamu memakai 10 − 8 = 2 untuk tahu kembaliannya. "
                f"Kasir pun memakai hubungan yang sama untuk memeriksa hitungannya.")
    if st == 'pecahan_gambar_tulis':
        return (f"Simbol pecahan ada di mana-mana: resep kue menulis 1/2 gelas gula, "
                f"papan jalan menulis 1/4 kilometer. "
                f"Sekali kamu bisa menuliskannya, kamu bisa membaca resep dan petunjuk apa pun!")
    if st in ('bangun_koleksi', 'bangun_ruang_koleksi'):
        return (f"Mengelompokkan benda menurut bentuknya dipakai di toko bangunan, pabrik, dan "
                f"bahkan di dapur saat menata wadah. "
                f"Komputer pun mengenali bentuk dengan cara yang mirip ketika membaca foto!")
    if st == 'bangun_susun':
        return (f"Menyusun bangun adalah dasar dari ubin lantai, motif batik, dan permainan tangram. "
                f"Tukang memasang keramik dengan prinsip yang sama: keping-keping kecil "
                f"disatukan rapat hingga menutup seluruh ruangan.")
    if st == 'bangun_bagi':
        return (f"Menguraikan bangun berguna saat membagi kue, memotong kertas, atau menghitung "
                f"luas ruangan yang bentuknya tidak biasa—dipecah dulu menjadi bentuk sederhana. "
                f"Arsitek memakai cara ini setiap hari.")
    if st in ('bangun_ruang_grid', 'bangun_ruang_benda'):
        return (f"Bangun ruang ada di seluruh rumahmu: kaleng, kotak sereal, topi pesta, bola. "
                f"Pabrik memilih bentuk tertentu dengan alasan—kotak mudah ditumpuk, "
                f"bola mudah menggelinding. Bentuk selalu punya guna!")
    if st in ('bangun_ruang_berlabel', 'bangun_ruang_detail', 'bangun_ruang_ciri'):
        return (f"Mengenali unsur bangun ruang dipakai insinyur saat merancang kemasan: "
                f"berapa permukaan yang harus dicetak, berapa rusuk yang harus dilipat. "
                f"Kardus yang kamu buka hari ini dirancang dengan hitungan seperti itu!")
    if st == 'posisi_relatif':
        return (f"Menjelaskan posisi adalah keterampilan sehari-hari: menunjukkan jalan kepada tamu, "
                f"menyebutkan letak barang yang dicari ibu, atau membaca peta. "
                f"Pilot dan nahkoda pun bekerja dengan acuan posisi yang jelas.")
    if st == 'denah_grid':
        return (f"Petunjuk arah dan langkah dipakai saat membaca denah sederhana, mengikuti peta taman, "
                f"atau mencari tempat di lingkungan sekitar. Kita mulai dari satu lokasi, lalu mengikuti "
                f"arah dengan teliti sampai tiba di tujuan.")
    if st == 'durasi_aktivitas':
        return (f"Membandingkan lama kegiatan menolongmu mengatur hari: mana yang dikerjakan dulu, "
                f"cukupkah waktu sebelum berangkat sekolah. "
                f"Inilah awal dari keterampilan mengatur waktu yang dipakai sepanjang hidup.")
    if st == 'turus_piktogram':
        return (f"Turus dipakai petugas yang menghitung penonton atau kendaraan yang lewat, "
                f"dan piktogram dipakai koran serta buku untuk menyajikan angka agar mudah dibaca. "
                f"Grafik di berita yang kamu lihat lahir dari gagasan sederhana ini!")
    if st == 'sortir_kategori':
        return (f"Menyortir data adalah pekerjaan nyata: perpustakaan menata buku menurut jenisnya, "
                f"supermarket menata barang per rak, dan surel memisahkan pesan penting. "
                f"Semuanya memakai pengelompokan menurut kategori!")
    if st in ('data_turus', 'data_piktogram'):
        return (f"Menyajikan data adalah inti pekerjaan peneliti dan jurnalis. "
                f"Angka yang berbaris panjang sulit dipahami, tetapi begitu digambar, "
                f"polanya langsung terlihat. Itulah kekuatan menyajikan data dengan baik!")
    return (f"Konsep yang baru kamu pelajari ini digunakan dalam kehidupan sehari-hari. "
            f"Coba perhatikan di mana kamu bisa menemukan konsep ini di sekitarmu!")


_STIMULUS_TYPE = {
    'kumpulan_benda':    'Gambar',
    'subitasi':          'Gambar',
    'perbandingan':      'Gambar',
    'angka_tunggal':     'Lambang bilangan',
    'nama_bilangan':     'Lambang bilangan',
    'kumpulan_kartu':    'Gambar',
    'kartu_angka_tersebar': 'Lambang bilangan',
    'nilai_tempat_blok': 'Gambar',
    'number_bond':       'Gambar',
    'tabel_nilai_tempat':'Gambar',
    'kalimat_operasi':   'Kalimat matematika',
    'dua_kumpulan_operasi': 'Gambar',
    'kalimat_nb_operasi':'Kalimat matematika',
    'kumpulan_coret':    'Gambar',
    'teks_cerita':       'Teks cerita',
    'teks_cerita_tulis': 'Teks cerita',
    'teks_cerita_nonrutin': 'Teks cerita',
    'kalimat_kotak':     'Kalimat matematika',
    'pecahan_benda':     'Gambar',
    'pecahan_kumpulan':  'Gambar',
    'pecahan_gambar_tulis': 'Kombinasi',
    'pola_visual':       'Gambar',
    'pola_salin':        'Gambar',
    'pola_lanjut':       'Gambar',
    'pola_lengkap':      'Gambar',
    'pola_buat':         'Kombinasi',
    'atribut_pola':      'Gambar',
    'sortir_atribut':    'Gambar',
    'atribut_lanjut':    'Gambar',
    'neraca_seimbang':   'Gambar',
    'neraca_operasi':    'Gambar',
    'bangun_datar_grid': 'Gambar',
    'benda_bangun_datar':'Gambar',
    'bangun_berlabel':   'Gambar',
    'perbandingan_panjang': 'Gambar',
    'pengukuran_cara':   'Gambar',
    'pengukuran_hitung': 'Gambar',
    'pengukuran_acuan':  'Gambar',
    'neraca_satuan':     'Gambar',
    'perkiraan_panjang': 'Gambar',
    'perkiraan_berat':   'Gambar',
    'neraca_miring':     'Gambar',
    'dua_neraca':        'Gambar',
    'teks_pecahan':      'Teks cerita',
    'perbandingan_angka':'Lambang bilangan',
    'urutan_angka':      'Lambang bilangan',
    'kalimat_bersesuaian': 'Kalimat matematika',
}


def _deskripsi_gambar(soal, st):
    """Deskripsi konten visual spesifik yang harus dirender untuk soal ini."""
    benda  = soal.get('benda', '')
    n      = soal.get('n', '')
    a      = soal.get('a', '')
    b      = soal.get('b', '')

    if st == 'kumpulan_benda':
        return f"Ilustrasi kumpulan benda: {n} {benda} tersusun acak dalam satu area kotak; setiap benda terpisah, tidak bertumpang tindih."
    if st == 'subitasi':
        pola    = soal.get('pola', 'acak')
        susunan = soal.get('susunan', 'acak')
        tata = {
            'pola dadu': f"tersusun dalam pola dadu ({pola})",
            'sebaris':   "tersusun sebaris rapat dengan jarak sama",
            'acak':      "tersebar acak tanpa pola, tidak bertumpang tindih",
        }.get(susunan, f"dalam pola {pola}")
        return f"Ilustrasi kumpulan kecil: {n} {benda} {tata}; setiap benda tampak utuh dan tidak bertumpang tindih."
    if st == 'perbandingan':
        bl = soal.get('benda_kiri', '')
        nl = soal.get('n_kiri', '')
        br = soal.get('benda_kanan', '')
        nr = soal.get('n_kanan', '')
        return f"Dua ilustrasi kumpulan berdampingan: {nl} {bl} di kiri dan {nr} {br} di kanan, dipisahkan garis vertikal tipis."
    if st == 'angka_tunggal':
        media = soal.get('media', 'kartu angka')
        latar = {
            'kartu angka': 'di tengah kartu putih dengan tepi berwarna',
            'papan tulis': 'di papan tulis hijau dengan kapur putih',
            'buku':        'di tengah halaman buku yang terbuka',
            'stiker':      'di tengah stiker bundar berwarna yang tertempel',
        }.get(media, 'di tengah kartu putih dengan tepi berwarna')
        return (f"Lambang bilangan pada {media}: angka {n} ditulis tebal besar "
                f"{latar}.")
    if st == 'nama_bilangan':
        nama   = soal.get('nama', bilangan_ke_kata(n) if isinstance(n, int) else '')
        sajian = soal.get('sajian', 'tertulis')
        if soal.get('arah_baca') == 'lambang_ke_nama':
            if sajian == 'dalam kalimat':
                return (f"Kalimat bergambar: 'Ada {n} benda di meja' ditulis besar, "
                        f"lambang bilangan {n} dicetak tebal.")
            if sajian == 'balon kata':
                return (f"Balon kata bergambar berisi lambang bilangan '{n}' yang dicetak tebal; "
                        "terdapat area jawaban kosong di bawahnya.")
            return (f"Kartu lambang bilangan: angka '{n}' ditulis tebal di kartu "
                    f"horizontal.")
        if sajian == 'balon kata':
            return (f"Balon kata bergambar berisi nama bilangan '{nama}' yang dicetak tebal; "
                    "terdapat area jawaban kosong di bawahnya.")
        if sajian == 'dalam kalimat':
            return (f"Kalimat bergambar: 'Ibu membeli {nama} buah jeruk' ditulis besar "
                    f"dengan kata '{nama}' dicetak tebal; tersedia area kosong "
                    f"untuk jawaban.")
        return (f"Kartu nama bilangan: kata '{nama}' ditulis tebal di kartu "
                f"horizontal; terdapat area jawaban kosong di bawahnya.")
    if st == 'kumpulan_kartu':
        pilihan = soal.get('pilihan', {})
        isi_pilihan = '; '.join(f"{label}: {angka}" for label, angka in pilihan.items())
        return (f"Ilustrasi kumpulan {n} {benda} di kiri. Di kanan, tampilkan tiga kartu angka "
                f"berlabel a, b, dan c dengan isi: {isi_pilihan}.")
    if st == 'kartu_angka_tersebar':
        kartu = soal.get('kartu', [])
        return f"Kartu angka tersebar: {len(kartu)} kartu angka ({kartu}) berbentuk persegi panjang tersebar acak dalam satu area; angka ditulis tebal di tengah kartu."
    if st == 'nilai_tempat_blok':
        if 'bagian' in soal:
            # Indikator komposisi: yang digambar adalah bagian-bagian terpisah
            # yang akan digabungkan, bukan diagram nilai tempat.
            bagian = soal['bagian']
            if soal.get('sajian') == 'lambang':
                return (f"{len(bagian)} kartu angka terpisah berisi "
                        f"{', '.join(str(b) for b in bagian)}, diletakkan "
                        f"berjarak dengan tanda '+' di antaranya; satu kartu "
                        f"kosong bertanda tanya untuk hasil penggabungan.")
            return (f"{len(bagian)} kelompok blok terpisah berisi "
                    f"{', '.join(str(b) for b in bagian)} blok, masing-masing "
                    f"dalam kotak bergaris sendiri dan berwarna berbeda; "
                    f"seluruh kelompok tampak utuh dan terpisah satu sama lain.")
        p = soal.get('puluhan', 0)
        s = soal.get('satuan', 0)
        return f"Diagram blok nilai tempat: {p} batang puluhan dan {s} kubus satuan tersusun rapi; label 'Puluhan' dan 'Satuan' di bawah."
    if st == 'number_bond':
        total = soal.get('total', '')
        ba    = soal.get('bagian_a', '')
        return f"Diagram number bond: lingkaran besar berisi {total} di atas; garis ke lingkaran kiri ({ba}) dan lingkaran kanan (kosong/kotak tanya)."
    if st == 'tabel_nilai_tempat':
        p = soal.get('puluhan', 0)
        s = soal.get('satuan', 0)
        if soal.get('sajian') == 'gambar':
            return (f"Tabel nilai tempat dua kolom berisi gambar blok: "
                    f"{p} batang puluhan di kolom Puluhan dan {s} kubus satuan "
                    f"di kolom Satuan; border tebal, judul kolom jelas.")
        return (f"Tabel nilai tempat dua kolom berisi lambang bilangan: "
                f"Puluhan={p}, Satuan={s}; border tebal, judul kolom jelas.")
    if st == 'kalimat_operasi':
        kalimat = soal.get('kalimat', '')
        return f"Kalimat matematika: '{kalimat}' ditulis besar di tengah; simbol operasi dan tanda '=' berukuran dominan."
    if st == 'dua_kumpulan_operasi':
        bl = soal.get('benda_kiri', '')
        br = soal.get('benda_kanan', '')
        op = soal.get('operasi', 'penj')
        if op == 'penj':
            return f"Dua kumpulan + panah gabung: {a} {bl} di kiri dan {b} {br} di kanan; panah/tanda '+' di antara keduanya; kotak kosong di bawah untuk jumlah total."
        return f"Kumpulan benda dengan benda dicoret: {a} {bl}; {b} benda diberi tanda silang merah; benda tersisa terlihat jelas."
    if st == 'kalimat_nb_operasi':
        kalimat = soal.get('kalimat', f"{a} + {b} = ___")
        if soal.get('operasi') == 'kur':
            return (f"Kalimat matematika '{kalimat}' ditulis di bagian atas. Di bawahnya, "
                    f"diagram number bond menampilkan bilangan utuh {soal.get('nb_a', a)} "
                    f"pada lingkaran atas, bagian {soal.get('nb_b', b)} pada lingkaran kiri, "
                    "dan lingkaran kanan kosong; tanpa angka hasil pengurangan.")
        return (f"Kalimat matematika '{kalimat}' ditulis di bagian atas. Di bawahnya, "
                f"diagram number bond menampilkan bagian {soal.get('nb_a', a)} dan "
                f"{soal.get('nb_b', b)} pada dua lingkaran bawah serta lingkaran total "
                "atas kosong; tanpa angka hasil penjumlahan.")
    if st == 'kumpulan_coret':
        jml   = soal.get('jumlah_awal', '')
        coret = soal.get('jumlah_coret', '')
        return f"Ilustrasi kumpulan dengan benda dicoret: {jml} {benda} dalam satu kelompok; {coret} benda diberi tanda silang merah; benda tersisa terlihat jelas."
    if st in ('teks_cerita', 'teks_cerita_tulis', 'teks_cerita_nonrutin'):
        tokoh = soal.get('tokoh', '')
        teks  = soal.get('teks', '')
        if st == 'teks_cerita_tulis':
            return (f"Stimulus teks cerita: '{teks}' ditampilkan utuh dalam font 16–18pt; "
                    "tanpa pertanyaan, ekspresi matematika, atau ilustrasi konteks tambahan.")
        if soal.get('stimulus') == 'Teks cerita':
            return (f"Teks cerita lengkap: '{teks}' ditampilkan utuh dalam font 16–18pt; "
                    "tanpa ilustrasi atau teks tambahan.")
        return (f"Teks cerita lengkap: '{teks}' ditampilkan utuh dalam font 16–18pt; "
                f"disertai ilustrasi kecil {tokoh} dalam konteks cerita tanpa menampilkan "
                "jumlah benda yang disebutkan; tanpa teks tambahan.")
    if st == 'kalimat_kotak':
        teks = soal.get('teks', '')
        cerita = soal.get('cerita')
        if cerita:
            return (f"Teks cerita '{cerita}' ditampilkan di atas kalimat matematika dengan satu kotak kosong: "
                    f"'{teks}'. Kotak kosong mencolok sebagai tempat jawaban.")
        return f"Kalimat matematika dengan kotak kosong: '{teks}' ditulis besar; kotak kosong mencolok sebagai tempat jawaban."
    if st == 'pecahan_benda':
        bentuk   = soal.get('bentuk', 'bulat')
        pembagi  = soal.get('pembagi', 2)
        nama_pec = "dua" if pembagi == 2 else "empat"
        bagian   = soal.get('bagian_diarsir', 'kiri')
        # Soal yang menunjukkan pembagian tidak sama besar wajib digambar
        # tidak sama besar: justru ketidaksamaan itu yang harus dikenali anak.
        sama = soal.get('sama_besar', True)
        rata = ("bagian sama besar dengan garis pemisah tepat di tengah" if sama
                else "bagian yang JELAS TIDAK sama besar, garis pemisah tidak di tengah")
        return (f"Benda utuh dibagi {nama_pec}: {benda} bentuk {bentuk} dibagi "
                f"{pembagi} {rata}; bagian {bagian} diarsir/diwarnai.")
    if st == 'pecahan_kumpulan':
        pembagi = soal.get('pembagi', 2)
        bpk     = soal.get('bagian_per_kelompok', '')
        return f"Kumpulan benda dalam {pembagi} kelompok: {n} {benda} dibagi rata ke dalam {pembagi} kotak/lingkaran bersebelahan ({bpk} per kelompok)."
    if st in ('pola_visual', 'pola_salin', 'pola_lanjut', 'atribut_lanjut',
              'pola_lengkap', 'pola_buat', 'atribut_pola'):
        unsur = soal.get('jenis_unsur', 'warna')
        wujud = {'gambar': 'ikon gambar', 'warna': 'kotak berwarna',
                 'bentuk': 'bangun', 'ukuran': 'kotak dengan ukuran berbeda'}.get(
                     unsur, 'kotak berwarna')
        bertumbuh = soal.get('ragam') == 'bertumbuh'
        # Pola bertumbuh digambar sebagai kelompok-kelompok terpisah yang jumlah
        # anggotanya bertambah satu demi satu, bukan sebagai satu deret.
        bentuk_pola = (f"kelompok {wujud} yang dipisahkan garis, jumlah anggota tiap "
                       f"kelompok bertambah satu" if bertumbuh
                       else f"deret {wujud} yang berulang")

        if st == 'pola_buat':
            # Polanya tidak boleh tampak; aturan disajikan sebagai teks dan
            # bahan/area susun sebagai gambar agar stimulus tetap teks+gambar.
            tersedia = ', '.join(soal.get('unsur_tersedia', []))
            aturan = soal.get('aturan', '')
            wadah = (f"{soal.get('jumlah_kelompok') or 3} area kelompok kosong yang "
                     f"dipisahkan garis, berurutan dari yang terkecil" if bertumbuh
                     else f"{soal.get('panjang_target', 6)} posisi kosong berderet")
            return (f"Teks aturan pola '{aturan}' ditampilkan pada kotak instruksi yang "
                    f"terbaca jelas; kotak bahan berisi {wujud} yang tersedia ({tersedia}) di sisi kiri "
                    f"atau bawah, dan {wadah} kosong di sisi lain; "
                    "pola yang diharapkan TIDAK ditampilkan.")

        if st in ('pola_visual', 'pola_salin'):
            # Yang dinilai adalah ketepatan menyusun, jadi contoh satu unit
            # berada di atas dan tiga susunan lengkap berjajar sebagai pilihan.
            pilihan = soal.get('pilihan', {})
            isi_pilihan = '; '.join(
                f"{label}: {urutan}" for label, urutan in pilihan.items())
            return (f"Contoh satu unit pola berupa {wujud} dengan urutan "
                    f"'{soal.get('contoh_pola', '')}' di bagian atas, diberi label \"contoh\". "
                    f"Di bawahnya tampil tiga susunan lengkap berupa {bentuk_pola}, "
                    f"masing-masing sesuai urutan berikut: {isi_pilihan}. "
                    "Beri label a, b, dan c sesuai urutan tersebut; tidak ada posisi yang dikosongkan.")

        pola = soal.get('pola', '')
        if st in ('pola_lanjut', 'atribut_lanjut'):
            return (f"Pola berupa {bentuk_pola}: '{pola}'; "
                    + ("kelompok terakhir kosong (kotak tanda tanya) untuk diisi."
                       if bertumbuh else
                       "1–2 unit pola lengkap ditampilkan; satu posisi terakhir "
                       "kosong (kotak tanda tanya)."))
        return (f"Pola berupa {bentuk_pola}: urutan lengkap '{pola}', ditampilkan tanpa "
                f"posisi maupun kelompok yang dikosongkan.")
    if st == 'sortir_atribut':
        kategori = soal.get('kategori', [])
        bd       = soal.get('benda', 'benda')
        frasa    = _ATRIBUT_FRASA.get(soal.get('atribut', 'mixed'), 'berciri')
        target   = kategori[0] if kategori else ''
        return (f"Kumpulan {bd} campuran dengan atribut {', '.join(kategori)} tersebar acak di area atas; "
                f"{len(kategori)} kotak kelompok berlabel {', '.join(kategori)} berjajar di bawahnya; "
                    f"satu {bd} {frasa} {target} diberi penanda khusus.")
    if st == 'neraca_seimbang':
        nk = soal.get('nilai_kiri', '')
        nkn = soal.get('nilai_kanan', '')
        sb = soal.get('seimbang', True)
        posisi = "seimbang (lengan horizontal)" if sb else "miring (tidak seimbang)"
        return f"Diagram neraca {posisi}: nilai {nk} di kiri dan {nkn} di kanan; label nilai terlihat jelas."
    if st == 'neraca_operasi':
        kiri  = soal.get('kiri', '')
        kanan = soal.get('kanan', '')
        kiri_nilai = soal.get('hasil', 0)
        kanan_nilai = soal.get('kanan', 0)
        if kiri_nilai == kanan_nilai:
            kemiringan = "lengan neraca horizontal"
        elif kiri_nilai > kanan_nilai:
            kemiringan = "lengan neraca turun ke sisi kiri"
        else:
            kemiringan = "lengan neraca turun ke sisi kanan"
        return (f"Diagram neraca dengan ekspresi '{kiri}' di sisi kiri dan '{kanan}' di sisi kanan; "
                f"{kemiringan}.")
    if st == 'bangun_datar_grid':
        bangun = soal.get('bangun', [])
        return f"Grid bangun datar: {', '.join(bangun) if bangun else '4 bangun berbeda'} dalam susunan 2×2; masing-masing berwarna solid berbeda."
    if st == 'benda_bangun_datar':
        bangun = soal.get('bangun', '')
        return f"Ilustrasi benda sehari-hari: {benda} yang berbentuk {bangun}; bentuk geometris dominan dan jelas."
    if st == 'bangun_berlabel':
        bangun = soal.get('bangun', '')
        sisi   = soal.get('jumlah_sisi', '')
        orient = soal.get('orientasi', 'normal')
        ciri   = soal.get('ciri_ditanya', 'bentuk')
        if sisi == 0:
            # Bangun berbatas lengkung tidak punya sisi maupun sudut untuk dilabeli.
            return (f"Bangun datar tunggal: gambar {bangun} varian {orient}, batas "
                    f"lengkungnya tegas tanpa label sisi atau simbol sudut.")
        tanda = {
            'bentuk':      "seluruh bangun tampak utuh tanpa penekanan pada bagian tertentu",
            'sisi':        "setiap sisi diberi huruf label dan ditebalkan",
            'sudut':       "setiap sudut diberi busur penanda",
            'titik sudut': "setiap titik sudut diberi titik tebal dan nomor",
            'panjang sisi': "sisi yang panjangnya sama diberi tanda garis kecil yang sama",
            'batas':        "seluruh tepi ditebalkan agar terlihat lurus seluruhnya",
        }.get(ciri, "sisi dan sudut diberi label")
        return (f"Bangun datar tunggal berlabel: gambar {bangun} varian {orient} "
                f"dengan {sisi} sisi; {tanda}.")
    if st == 'perbandingan_panjang':
        ba = soal.get('benda_a', '')
        bb = soal.get('benda_b', '')
        pa = soal.get('panjang_a', '')
        pb = soal.get('panjang_b', '')
        return f"Dua benda berdampingan langsung: {ba} (panjang {pa}) dan {bb} (panjang {pb}) dengan ujung bawah sejajar; perbedaan panjang terlihat jelas."
    if st == 'pengukuran_hitung':
        return (f"Gambar pengukuran: {benda} dengan {soal.get('n_satuan', '')} "
                f"{soal.get('satuan', '')} tersusun rapat di sepanjangnya dari ujung ke ujung; "
                f"setiap satuan terhitung jelas.")
    if st == 'pengukuran_cara':
        pembanding = soal.get('cara_pembanding', [])
        cara_benar = soal.get('cara_benar', 'disusun rapat dari ujung ke ujung tanpa celah')
        pilihan = soal.get('pilihan')
        if isinstance(pilihan, dict):
            susunan = '; '.join(
                f"{label}: '{cara}'" for label, cara in pilihan.items())
        else:
            opsi = [cara_benar] + list(pembanding)
            susunan = '; '.join(
                f"{label}: '{cara}'" for label, cara in zip(('a', 'b', 'c'), opsi))
        return (f"Tiga panel berlabel a, b, dan c. Setiap panel menampilkan {benda} dan "
                f"{soal.get('n_satuan', '')} {soal.get('satuan', '')} sebagai satuan ukur. "
                f"Tampilkan susunan pada setiap panel sesuai labelnya: {susunan}. "
                "Jangan memberi tanda yang menunjukkan panel mana yang benar.")
    if st == 'pengukuran_acuan':
        return (f"Tiga benda sejajar: {soal.get('benda_a', '')} terukur "
                f"{soal.get('n_satuan_a', '')} {soal.get('acuan', '')} dan "
                f"{soal.get('benda_b', '')} terukur {soal.get('n_satuan_b', '')} "
                f"{soal.get('acuan', '')}; satuan acuan {soal.get('acuan', '')} digambar identik "
                f"pada kedua pengukuran.")
    if st == 'neraca_satuan':
        return (f"Neraca dua sisi seimbang: {benda} di sisi kiri dan tumpukan "
                f"{soal.get('n_satuan', '')} {soal.get('satuan', '')} di sisi kanan; "
                f"setiap satuan terlihat dapat dihitung dan berukuran konsisten.")
    if st in ('perkiraan_panjang', 'perkiraan_berat'):
        return (f"Dua gambar berdampingan: {benda} di satu sisi dan satu "
                f"{soal.get('satuan', '')} sebagai acuan di sisi lain; satuan acuan hanya satu buah "
                f"yang tampak; tidak ada deretan satuan pengukur lengkap.")
    if st == 'neraca_miring':
        ba = soal.get('benda_a', '')
        bb = soal.get('benda_b', '')
        bb_berat = soal.get('benda_berat', '')
        return f"Neraca miring: {ba} di kiri dan {bb} di kanan; lengan neraca miring ke sisi {bb_berat if bb_berat else 'yang lebih berat'}."
    if st == 'dua_neraca':
        ba  = soal.get('benda_a', '')
        bb  = soal.get('benda_b', '')
        acu = soal.get('acuan', '')
        return f"Dua neraca terpisah berdampingan: neraca 1 ({ba} vs {acu}), neraca 2 ({bb} vs {acu}); acuan {acu} identik di kedua neraca."
    if st == 'teks_pecahan':
        teks    = soal.get('teks', '')
        n_total = soal.get('n_total', '')
        pembagi = soal.get('pembagi', 2)
        return (f"Teks cerita pecahan lengkap: '{teks}' ditampilkan utuh; "
                f"di bawahnya ilustrasi {n_total} {benda} terbagi rata ke dalam "
                f"{pembagi} kelompok yang batasnya terlihat jelas; tanpa teks tambahan.")
    if st == 'perbandingan_angka':
        aa = soal.get('a', '')
        bb = soal.get('b', '')
        return f"Dua kartu angka berdampingan: '{aa}' di kiri dan '{bb}' di kanan; kotak simbol kosong (>, <, atau =) di tengah sebagai jawaban."
    if st == 'urutan_angka':
        angka = soal.get('angka', [])
        return f"Kartu angka tersebar: {len(angka)} kartu ({angka}) berbentuk persegi panjang dan tersebar acak; angka dicetak jelas di tengah setiap kartu."
    if st == 'kalimat_bersesuaian':
        pilihan = soal.get('pilihan', {})
        isi_pilihan = '; '.join(f"{label}: {kalimat}" for label, kalimat in pilihan.items())
        return (f"Kalimat matematika '{soal.get('kalimat', '')}' ditulis besar di bagian atas; "
                f"di bawahnya tampil pilihan kalimat matematika berlabel a, b, dan c: {isi_pilihan}.")
    if st == 'pecahan_gambar_tulis':
        bd  = soal.get('benda', 'benda')
        pb  = soal.get('pembagi', 2)
        if soal.get('wadah') == 'kumpulan benda':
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
    soal['prompt_gambar_hash'] = image_prompt_hash(soal)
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
