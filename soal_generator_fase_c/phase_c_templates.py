"""Identity-bound question templates for Matematika Fase C."""
from __future__ import annotations

import re

TEMPLATES = {
    "c_read_write_1000000": ("Bilangan sampai 1.000.000", "membaca dan menulis bilangan cacah"),
    "c_place_value_1000000": ("Nilai tempat sampai 1.000.000", "membandingkan, mengurutkan, menyusun, dan menguraikan bilangan"),
    "c_money": ("Uang", "menyelesaikan masalah nilai uang"),
    "c_four_operations_100000": ("Operasi bilangan cacah", "menghitung empat operasi sampai 100.000"),
    "c_multiples_factors": ("Kelipatan dan faktor", "menentukan kelipatan dan faktor bilangan"),
    "c_lcm_gcf": ("KPK dan FPB", "menentukan KPK dan FPB dua atau tiga bilangan"),
    "c_lcm_gcf_problems": ("Masalah KPK dan FPB", "memilih dan menggunakan KPK atau FPB dalam konteks"),
    "c_fraction_compare": ("Pecahan", "membandingkan dan mengurutkan pecahan biasa dan campuran"),
    "c_fraction_add_sub": ("Operasi pecahan", "menjumlahkan dan mengurangkan pecahan"),
    "c_fraction_mult_div": ("Operasi pecahan", "mengalikan dan membagi pecahan dengan bilangan asli"),
    "c_fraction_conversion": ("Bentuk pecahan", "menghubungkan pecahan biasa, campuran, desimal, dan persen"),
    "c_decimal_compare": ("Bilangan desimal", "membandingkan dan mengurutkan bilangan desimal"),
    "c_operation_properties": ("Sifat operasi", "menggunakan sifat komutatif, asosiatif, dan distributif"),
    "c_unknown_operations": ("Bilangan belum diketahui", "menentukan bilangan yang melengkapi kalimat operasi"),
    "c_multiplicative_patterns": ("Pola perkalian dan pembagian", "menemukan aturan pola kali atau bagi"),
    "c_pattern_neighbors": ("Bilangan sebelum dan sesudah", "menentukan suku sebelum atau sesudah pada pola"),
    "c_ratio_language": ("Bahasa rasio", "menyatakan hubungan dua besaran sebagai rasio"),
    "c_equivalent_ratio_table": ("Tabel rasio", "menentukan rasio setara dari tabel rasio"),
    "c_unit_rate": ("Rasio satuan", "menentukan nilai untuk satu satuan"),
    "c_part_part_whole_ratio": ("Bagian dan keseluruhan", "menyatakan rasio bagian terhadap bagian atau keseluruhan"),
    "c_ratio_word_problems": ("Masalah rasio", "menyelesaikan masalah sehari-hari dengan rasio"),
    "c_proportion": ("Proporsi", "menggunakan perkalian dan pembagian dalam masalah proporsi"),
    "c_perimeter_area": ("Keliling dan luas", "menentukan keliling dan luas bangun serta gabungannya"),
    "c_duration_concept": ("Durasi", "menjelaskan durasi sebagai selang waktu"),
    "c_clock_reading": ("Jam analog", "membaca posisi dan gerakan jarum pada jam analog"),
    "c_time_conversion": ("Satuan waktu", "mengubah satuan detik, menit, jam, hari, bulan, dan windu"),
    "c_duration_problems": ("Masalah durasi", "menyelesaikan masalah sehari-hari terkait durasi"),
    "c_angle_concept": ("Besar sudut", "menafsirkan sudut sebagai bukaan dua sinar"),
    "c_angle_types": ("Jenis sudut", "mengenali jenis sudut dari representasi"),
    "c_measure_angles": ("Mengukur sudut", "membaca skala busur derajat pada gambar"),
    "c_unknown_angles": ("Sudut belum diketahui", "menentukan sudut yang belum diketahui pada bangun datar"),
    "c_compose_decompose_3d": ("Bangun ruang", "menyusun dan mengurai kubus, balok, dan jaring-jaring"),
    "c_spatial_views": ("Tampak bangun", "menafsirkan tampak depan, atas, dan samping"),
    "c_shape_characteristics": ("Karakteristik bangun", "membandingkan karakteristik bangun datar dan ruang"),
    "c_grid_map": ("Peta berpetak", "menentukan lokasi dari informasi posisi pada petak"),
    "c_data_analysis": ("Analisis data", "menyajikan dan menganalisis data untuk memperoleh informasi"),
    "c_data_construct": ("Produksi representasi data", "membuat atau melengkapi tabel atau diagram dari data"),
    "c_angle_draw": ("Menggambar sudut", "menggambar sudut sesuai jenis yang diminta"),
    "c_probability_scale": ("Skala kemungkinan", "menempatkan kejadian dari tidak mungkin sampai pasti"),
    "c_probability_compare": ("Peluang kejadian", "membandingkan peluang kejadian dari ruang kemungkinan"),
}

IMPLEMENTED_TEMPLATES = set(TEMPLATES)
PRODUCTION_TEMPLATES = {"c_data_construct", "c_angle_draw"}


def _choices(answer, distractors, rotation):
    values = [answer]
    for value in distractors:
        if value != answer and value not in values:
            values.append(value)
    if len(values) != 3:
        raise ValueError("Setiap varian harus menyediakan dua pengecoh unik")
    rotation %= 3
    values = values[rotation:] + values[:rotation]
    labels = ("a", "b", "c")
    options = dict(zip(labels, values))
    return options, labels[values.index(answer)]


def get_param_space(indicator_id: str, soal_type: str, jenis_params: dict,
                    identity: dict | None = None) -> list[dict]:
    if soal_type not in TEMPLATES:
        raise KeyError(f"Template Fase C tidak terdaftar: {soal_type}")
    variants = jenis_params.get("template_variants")
    if not isinstance(variants, list) or len(variants) != 10:
        raise ValueError(f"{indicator_id}/{soal_type}: template_variants harus berisi tepat 10 variasi")
    result = []
    for n, variant in enumerate(variants):
        if not isinstance(variant, dict):
            raise ValueError(f"{indicator_id}/{soal_type}: varian {n + 1} harus berupa objek")
        if soal_type in PRODUCTION_TEMPLATES:
            required = ("question", "model_answer", "rubrik", "visual_data")
            if variant.get("_production") is not True or any(k not in variant for k in required):
                raise ValueError(f"{indicator_id}/{soal_type}: varian produksi {n + 1} tidak lengkap")
            if not isinstance(variant.get("rubrik"), list) or len(variant["rubrik"]) < 2:
                raise ValueError(f"{indicator_id}/{soal_type}: rubrik produksi {n + 1} harus memuat sedikitnya dua kriteria")
        elif variant.get("_prebuilt") is not True:
            raise ValueError(f"{indicator_id}/{soal_type}: varian {n + 1} harus memuat soal tersusun eksplisit")
        if soal_type == "c_unknown_operations" and identity:
            limit_match = re.search(r"\bsampai\s+([\d.]+)", identity.get("tp_rumusan", ""), re.I)
            equation = variant.get("visual_data", {}).get("kalimat", "")
            equation_numbers = [int(value.replace(".", "")) for value in re.findall(r"\d[\d.]*", equation)]
            choice_values = [variant.get("answer"), *variant.get("distractors", [])]
            if limit_match:
                limit = int(limit_match.group(1).replace(".", ""))
                values = equation_numbers + [value for value in choice_values if type(value) is int]
                if any(value < 0 or value > limit for value in values):
                    raise ValueError(
                        f"{indicator_id}/{soal_type}: varian {n + 1} memuat nilai di luar batas TP 0–{limit}"
                    )
        result.append({**variant, **{k: identity[k] for k in ("atp_id", "tp_id", "km_id", "cp_id", "kelas", "tp_rumusan", "km_rumusan", "indikator_rumusan") if identity and k in identity},
                       "template_id": soal_type, "seed": n, "indicator_scope": indicator_id})
    return result


def describe_visual(question: dict, soal_type: str) -> str:
    title, focus = TEMPLATES[soal_type]
    data = question.get("visual_data")
    if not isinstance(data, dict) or not data:
        raise ValueError(f"{question.get('id')}: visual_data Fase C harus berupa objek lengkap")
    description = data.get("_deskripsi")
    if not isinstance(description, str) or not description.strip():
        raise ValueError(f"{question.get('id')}: visual_data tidak memuat deskripsi visual yang konkret")
    return description.strip()


def build_question(indicator_id: str, jenis: str, no: int, combo: dict) -> dict:
    template_id = combo.get("template_id")
    if template_id not in IMPLEMENTED_TEMPLATES:
        raise ValueError(f"Belum ada pembangun soal khusus untuk template Fase C {template_id!r}")
    if template_id in PRODUCTION_TEMPLATES:
        return {
            "id": f"{indicator_id.replace('IDR-', 'SOA-', 1)}-{jenis}-{no:02d}",
            "jenis": jenis, "no": no, "soal_type": template_id,
            "atp_id": combo.get("atp_id"), "tp_id": combo["tp_id"], "km_id": combo["km_id"], "cp_id": combo["cp_id"], "kelas": combo["kelas"],
            "tp_rumusan": combo.get("tp_rumusan"), "km_rumusan": combo.get("km_rumusan"), "indikator_rumusan": combo.get("indikator_rumusan"),
            "pertanyaan": combo["question"], "visual_data": dict(combo["visual_data"]),
            "jawaban": combo["model_answer"], "rubrik": list(combo["rubrik"]),
            "penjelasan": combo.get("explanation", "Tugas dinilai dari kesesuaian representasi dengan stimulus dan kriteria rubrik."),
            "penjelasan_konsep": combo.get("concept") if jenis == "PGT" else None,
            "penerapan_nyata": combo.get("transfer") if jenis == "PYN" else None,
            "panduan": "Minta murid menghasilkan representasi yang diminta dari stimulus. Amati hasilnya dan nilai dengan seluruh kriteria rubrik.",
            "varian_tugas": "produksi_representasi",
        }
    if combo.get("_prebuilt") is not True:
        raise ValueError(f"{indicator_id}/{jenis}-{no:02d}: varian Fase C tidak tersusun eksplisit")
    answer = combo["answer"]
    options, key = _choices(answer, combo["distractors"], combo.get("rotation", combo["seed"]))
    item = {
        "id": f"{indicator_id.replace('IDR-', 'SOA-', 1)}-{jenis}-{no:02d}",
        "jenis": jenis, "no": no, "soal_type": template_id,
        "atp_id": combo.get("atp_id"), "tp_id": combo["tp_id"], "km_id": combo["km_id"], "cp_id": combo["cp_id"], "kelas": combo["kelas"],
        "tp_rumusan": combo.get("tp_rumusan"), "km_rumusan": combo.get("km_rumusan"), "indikator_rumusan": combo.get("indikator_rumusan"),
        "pertanyaan": combo["question"], "visual_data": dict(combo["visual_data"]),
        "pilihan": options, "jawaban": key, "penjelasan": combo["explanation"],
        "panduan": "Tampilkan stimulus pada soal kepada murid.",
    }
    if jenis == "PGT":
        item["penjelasan_konsep"] = combo["concept"]
    if jenis == "PYN":
        item["penerapan_nyata"] = combo["transfer"]
    return item
