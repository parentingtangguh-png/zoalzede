"""Identity-bound question templates for Matematika Fase B."""
from __future__ import annotations

TEMPLATES = {
    "b_number_sense": ("Bilangan sampai 10.000", "menafsirkan rentang bilangan pada garis bilangan"),
    "b_place_value": ("Nilai tempat", "menentukan nilai suatu angka berdasarkan posisinya"),
    "b_add_sub_1000": ("Penjumlahan dan pengurangan", "menghitung operasi dalam batas 1.000"),
    "b_unknown_add_sub_100": ("Bilangan belum diketahui", "menentukan nilai yang melengkapi kalimat matematika sampai 100"),
    "b_patterns_add_sub_100": ("Pola operasi", "menentukan suku berikutnya pada pola tambah atau kurang sampai 100"),
    "b_mult_div_100": ("Perkalian dan pembagian", "kelompok sama banyak sampai 100"),
    "b_multiples_factors": ("Kelipatan dan faktor", "kelipatan dan faktor bilangan"),
    "b_money_thousands": ("Uang", "nilai dan operasi uang dalam ribuan rupiah"),
    "b_equivalent_fractions": ("Pecahan senilai", "representasi pecahan senilai"),
    "b_fraction_compare": ("Perbandingan pecahan", "pecahan berpembilang satu atau penyebut sama"),
    "b_decimal_sense": ("Bilangan desimal", "nilai dan urutan bilangan desimal"),
    "b_tenths_hundredths_percent": ("Persepuluhan, perseratusan, persen", "hubungan desimal dan persen"),
    "b_shape_properties": ("Ciri bangun datar", "sisi, sudut, dan ciri bangun datar"),
    "b_compose_decompose_shapes": ("Komposisi bangun datar", "menyusun dan mengurai bangun datar"),
    "b_measure_standard": ("Pengukuran baku", "panjang dan berat dengan satuan baku"),
    "b_unit_conversion": ("Konversi satuan", "cm dan m serta g dan kg"),
    "b_area_volume": ("Luas dan volume", "pengukuran luas dan volume dengan satuan yang sesuai"),
    "b_data_present": ("Penyajian data", "tabel, piktogram, dan diagram batang skala satu"),
    "b_data_construct": ("Produksi representasi data", "membuat atau melengkapi tabel, piktogram, atau diagram batang dari data"),
    "b_data_analyze": ("Analisis data", "membaca, membandingkan, dan menafsirkan data"),
}

IMPLEMENTED_TEMPLATES = set(TEMPLATES)
PRODUCTION_TEMPLATES = {"b_data_construct"}


def get_param_space(indicator_id: str, soal_type: str, jenis_params: dict,
                    identity: dict | None = None) -> list[dict]:
    if soal_type not in TEMPLATES:
        raise KeyError(f"Template Fase B tidak terdaftar: {soal_type}")
    if soal_type not in IMPLEMENTED_TEMPLATES:
        raise ValueError(f"Template Fase B {soal_type} belum memiliki pembangun soal khusus")
    variants = jenis_params.get("template_variants")
    if not isinstance(variants, list) or len(variants) != 10:
        raise ValueError(f"{indicator_id}/{soal_type}: template_variants harus berisi tepat 10 variasi")
    result = []
    for n, variant in enumerate(variants):
        if not isinstance(variant, dict):
            raise ValueError(f"{indicator_id}/{soal_type}: varian ke-{n + 1} harus berupa objek")
        if soal_type in PRODUCTION_TEMPLATES:
            required = ("_production", "question", "model_answer", "rubrik", "visual_data")
            if variant.get("_production") is not True or any(k not in variant for k in required[1:]):
                raise ValueError(f"{indicator_id}/{soal_type}: varian produksi ke-{n + 1} tidak lengkap")
            if not isinstance(variant.get("rubrik"), list) or len(variant["rubrik"]) < 2:
                raise ValueError(f"{indicator_id}/{soal_type}: rubrik produksi ke-{n + 1} harus memuat sedikitnya dua kriteria")
        if soal_type == "b_place_value":
            visual = variant.get("visual_data")
            number = visual.get("bilangan") if isinstance(visual, dict) else None
            if number is not None:
                values = number if isinstance(number, list) else [number]
                if any(type(value) is not int or not 0 <= value <= 10_000 for value in values):
                    raise ValueError(
                        f"{indicator_id}/{soal_type}: bilangan varian ke-{n + 1} harus dalam 0–10.000"
                    )
        result.append({**variant, **{k: identity[k] for k in ("atp_id", "tp_id", "km_id", "cp_id", "kelas", "tp_rumusan", "km_rumusan", "indikator_rumusan") if identity and k in identity},
                       "template_id": soal_type, "seed": n, "indicator_scope": indicator_id})
    return result


def describe_visual(question: dict, soal_type: str) -> str:
    title, focus = TEMPLATES[soal_type]
    data = question.get("visual_data")
    if not isinstance(data, dict) or not data:
        raise ValueError(f"{question.get('id')}: visual_data Fase B harus berupa objek lengkap")
    if isinstance(data.get("_deskripsi"), str) and data["_deskripsi"].strip():
        return data["_deskripsi"].strip()
    if soal_type == "b_number_sense":
        return (f"Garis bilangan 0–10.000 dengan tanda setiap 1.000, serta kartu target "
                f"{data['bilangan']}. Tunjukkan posisi target secara proporsional tanpa menandai jawaban.")
    if soal_type == "b_place_value":
        return (f"Kartu bilangan {data['bilangan']} dalam tabel ribuan, ratusan, puluhan, satuan. "
                f"Sorot angka pada posisi {data['posisi']} tanpa menuliskan nilai tempatnya.")
    if soal_type == "b_add_sub_1000":
        return f"Kartu kalimat matematika {data['a']} {data['operator']} {data['b']} dengan ruang hasil kosong."
    if soal_type == "b_unknown_add_sub_100":
        return f"Kartu kalimat matematika {data['teks_kalimat']} dengan satu kotak kosong pada posisi yang ditentukan."
    if soal_type == "b_patterns_add_sub_100":
        shown = " , ".join(map(str, data["suku"][:4]))
        return f"Deret bilangan {shown} diikuti satu kotak kosong untuk suku berikutnya."
    return f"{title}: {focus}. Tampilkan data stimulus berikut secara tepat: {data!r}."


def _choices(answer, distractors, rotation, low=None, high=None):
    values = [answer]
    for value in distractors:
        if value != answer and value not in values:
            values.append(value)
    step = 1
    while len(values) < 3:
        candidate = answer + step
        if isinstance(answer, (int, float)) and low is not None and candidate > high:
            candidate = answer - step
        if isinstance(answer, (int, float)) and low is not None and candidate < low:
            step += 1
            continue
        if candidate not in values:
            values.append(candidate)
        step += 1
    values = values[:3]
    rotation %= 3
    values = values[rotation:] + values[:rotation]
    labels = ("a", "b", "c")
    options = dict(zip(labels, values))
    key = labels[values.index(answer)]
    return options, key


def _build_semantics(template_id: str, variant: dict):
    # Sebagian kompetensi memakai varian soal terstruktur yang disusun eksplisit
    # di config. Generator tetap membentuk objek soal, pilihan/kunci, identitas,
    # stimulus, prompt, hash, dan spesifikasi; nilai matematika berasal dari
    # parameter per varian dan diaudit ulang oleh skrip audit bank.
    if variant.get("_prebuilt") is True:
        answer = variant["answer"]
        distractors = variant["distractors"]
        options, key = _choices(answer, distractors, variant.get("rotation", variant["seed"]))
        return (
            variant["question"], answer, options, key, variant["explanation"],
            dict(variant["visual_data"]), variant["concept"], variant["transfer"],
        )
    if template_id == "b_number_sense":
        n = variant["bilangan"]
        lo = n // 1000 * 1000
        hi = min(lo + 1000, 10000)
        fmt = lambda value: f"{value:,}".replace(",", ".")
        answer = f"{fmt(lo)}–{fmt(hi)}"
        intervals = [f"{fmt(start)}–{fmt(start + 1000)}" for start in range(0, 10000, 1000)]
        index = intervals.index(answer)
        distractors = intervals[max(0, index - 1):index] + intervals[index + 1:index + 2]
        if len(distractors) < 2:
            distractors = intervals[index - 2:index - 1] + distractors
        options, key = _choices(answer, distractors, variant["seed"])
        question = f"Pada garis bilangan, bilangan {fmt(n)} berada di antara ribuan yang mana?"
        explanation = f"Bilangan {fmt(n)} lebih besar atau sama dengan {fmt(lo)} dan lebih kecil dari {fmt(hi)}."
        visual = {"bilangan": n, "skala": 1000}
        concept = "Kelompokkan bilangan menurut dua tanda ribuan berurutan yang mengapit posisinya pada garis bilangan."
        transfer = "Mengenali rentang bilangan membantu memperkirakan banyak benda atau jarak tanpa menghitung satu per satu."
    elif template_id == "b_place_value":
        n, pos = variant["bilangan"], variant["posisi"]
        powers = {"ribuan": 1000, "ratusan": 100, "puluhan": 10, "satuan": 1}
        index = {"ribuan": 0, "ratusan": 1, "puluhan": 2, "satuan": 3}[pos]
        digit = int(str(n).zfill(4)[index])
        answer = digit * powers[pos]
        factor = powers[pos]
        if digit == 0:
            # The raw digit duplicates the correct answer. Keep the fallback
            # in the same place-value scale instead of adding an arbitrary 1.
            distractors = [factor, 2 * factor]
        else:
            distractors = [answer + factor, max(0, answer - factor), digit]
        options, key = _choices(answer, distractors, variant["seed"])
        question = f"Berapa nilai angka yang disorot pada posisi {pos} dalam bilangan {n:,}?".replace(",", ".")
        explanation = f"Angka {digit} pada posisi {pos} bernilai {digit} × {powers[pos]} = {answer}."
        visual = {"bilangan": n, "posisi": pos, "digit": digit}
        concept = "Nilai angka ditentukan oleh digit dan posisinya: ribuan bernilai 1.000 kali digit, ratusan 100 kali, puluhan 10 kali, dan satuan 1 kali."
        transfer = "Nilai tempat membantu membaca ukuran bilangan dan membandingkan nilai uang atau jumlah benda."
    elif template_id == "b_add_sub_1000":
        a, b, op = variant["a"], variant["b"], variant["operator"]
        answer = a + b if op == "+" else a - b
        options, key = _choices(answer, [answer + 10, answer - 10], variant["seed"], 0, 1000)
        question = f"Hitung {a} {op} {b}."
        explanation = f"{a} {op} {b} = {answer}."
        visual = {"a": a, "operator": op, "b": b}
        concept = "Untuk menjumlahkan, gabungkan nilai sesuai tempatnya; untuk mengurangkan, kurangi nilai sesuai tempatnya dan lakukan pengelompokan ulang bila diperlukan."
        transfer = "Strategi memecah bilangan menurut nilai tempat dapat membantu menghitung jumlah atau selisih dalam kehidupan sehari-hari."
    elif template_id == "b_unknown_add_sub_100":
        form, a, b = variant["bentuk"], variant["a"], variant["b"]
        if form == "a+□=c":
            c, answer, text = a + b, b, f"{a} + □ = {a+b}"
        elif form == "□+b=c":
            c, answer, text = a + b, a, f"□ + {b} = {a+b}"
        elif form == "a-□=c":
            c, answer, text = a - b, b, f"{a} − □ = {a-b}"
        else:
            c, answer, text = a, a + b, f"□ − {b} = {a}"
            c = a + b
        options, key = _choices(answer, [answer + 1, max(0, answer - 1), answer + 10], variant["seed"], 0, 100)
        question = f"Bilangan berapa yang membuat {text} menjadi benar?"
        explanation = f"Nilai kotak adalah {answer}; setelah menggantinya, kedua sisi kalimat matematika bernilai sama."
        visual = {"teks_kalimat": text}
        concept = "Tanda sama dengan menyatakan dua nilai yang sama. Gunakan operasi kebalikan untuk mencari bilangan yang belum diketahui."
        transfer = "Menentukan bilangan yang belum diketahui membantu memeriksa hubungan antara jumlah awal, perubahan, dan hasil."
    else:  # b_patterns_add_sub_100
        seq, step = variant["suku"], variant["langkah"]
        answer = seq[-1] + step
        options, key = _choices(answer, [answer + step, answer - step, answer + 1], variant["seed"])
        shown = ", ".join(map(str, seq[:4]))
        question = f"Pola bertambah atau berkurang dengan aturan yang sama: {shown}, ___. Bilangan berikutnya adalah berapa?"
        explanation = f"Setiap suku berubah sebesar {step:+d}; suku setelah {seq[3]} adalah {answer}."
        visual = {"suku": seq[:4], "kotak_kosong": 1}
        concept = "Bandingkan dua suku yang berurutan untuk menemukan perubahan tetap, lalu terapkan perubahan yang sama pada suku terakhir."
        transfer = "Pola perubahan yang tetap dapat membantu memperkirakan jumlah berikutnya, misalnya pada urutan nomor atau tabungan berkala."
    return question, answer, options, key, explanation, visual, concept, transfer


def build_question(indicator_id: str, jenis: str, no: int, combo: dict) -> dict:
    template_id = combo.get("template_id")
    if template_id not in IMPLEMENTED_TEMPLATES:
        raise ValueError(f"Belum ada pembangun soal khusus untuk template Fase B {template_id!r}")
    if template_id in PRODUCTION_TEMPLATES:
        return {
            "id": f"{indicator_id.replace('IDR-', 'SOA-', 1)}-{jenis}-{no:02d}",
            "jenis": jenis, "no": no, "soal_type": template_id,
            "atp_id": combo.get("atp_id"), "tp_id": combo["tp_id"], "km_id": combo["km_id"], "cp_id": combo["cp_id"], "kelas": combo["kelas"],
            "tp_rumusan": combo.get("tp_rumusan"), "km_rumusan": combo.get("km_rumusan"), "indikator_rumusan": combo.get("indikator_rumusan"),
            "pertanyaan": combo["question"], "visual_data": dict(combo["visual_data"]),
            "jawaban": combo["model_answer"], "rubrik": list(combo["rubrik"]),
            "penjelasan": combo.get("explanation", "Representasi disusun dengan menjaga kesesuaian setiap data dan kategori."),
            "penjelasan_konsep": combo.get("concept") if jenis == "PGT" else None,
            "penerapan_nyata": combo.get("transfer") if jenis == "PYN" else None,
            "panduan": "Minta murid membuat atau melengkapi representasi berdasarkan data pada stimulus. Amati hasil representasinya dan nilai dengan seluruh kriteria rubrik.",
            "varian_tugas": "produksi_representasi",
        }
    question, answer, options, key, explanation, visual, concept, transfer = _build_semantics(template_id, combo)
    question_type = jenis
    item = {
        "id": f"{indicator_id.replace('IDR-', 'SOA-', 1)}-{jenis}-{no:02d}",
        "jenis": jenis, "no": no, "soal_type": template_id,
        "atp_id": combo.get("atp_id"), "tp_id": combo["tp_id"], "km_id": combo["km_id"], "cp_id": combo["cp_id"], "kelas": combo["kelas"],
        "tp_rumusan": combo.get("tp_rumusan"), "km_rumusan": combo.get("km_rumusan"), "indikator_rumusan": combo.get("indikator_rumusan"),
        "pertanyaan": question, "visual_data": visual,
        "pilihan": options, "jawaban": key, "penjelasan": explanation,
        "penjelasan_konsep": concept if jenis == "PGT" else None,
        "penerapan_nyata": transfer if jenis == "PYN" else None,
        "panduan": "Tampilkan stimulus pada soal kepada murid.",
    }
    if jenis != "PGT":
        item.pop("penjelasan_konsep")
    if jenis != "PYN":
        item.pop("penerapan_nyata")
    return item
