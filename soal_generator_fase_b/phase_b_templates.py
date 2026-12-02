"""Template registry for Matematika Fase B.

The catalog deliberately describes the Phase B TP surface without inventing
indicator/KM data.  A template becomes generatable only when a validated
indicator config points to its ``soal_type``.
"""
from __future__ import annotations

TEMPLATES = {
    "b_number_sense": ("Bilangan sampai 10.000", "bilangan, lambang, dan urutan"),
    "b_place_value": ("Nilai tempat", "nilai tempat, komposisi, dan dekomposisi"),
    "b_add_sub_1000": ("Penjumlahan dan pengurangan", "strategi operasi sampai 1.000"),
    "b_unknown_add_sub_100": ("Bilangan belum diketahui", "hubungan bagian dan keseluruhan sampai 100"),
    "b_patterns_add_sub_100": ("Pola operasi", "pola penjumlahan dan pengurangan sampai 100"),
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
    "b_data_analyze": ("Analisis data", "membaca, membandingkan, dan menafsirkan data"),
}


def get_param_space(indicator_id: str, soal_type: str, jenis_params: dict) -> list[dict]:
    """Return configured, auditable item variants for the selected TP template."""
    if soal_type not in TEMPLATES:
        raise KeyError(f"Template Fase B tidak terdaftar: {soal_type}")
    variants = jenis_params.get("template_variants")
    if not isinstance(variants, list) or not variants:
        raise ValueError(
            f"{indicator_id}/{soal_type}: jenis_params.template_variants harus diisi "
            "dari KM/indikator yang telah ditetapkan; generator tidak mengarang domain soal.")
    result = []
    for n, variant in enumerate(variants):
        if not isinstance(variant, dict):
            raise ValueError(f"{indicator_id}/{soal_type}: varian ke-{n + 1} harus berupa objek")
        result.append({**variant, "template_id": soal_type,
                       "seed": n, "indicator_scope": indicator_id})
    return result


def describe_visual(question: dict, soal_type: str) -> str:
    title, focus = TEMPLATES[soal_type]
    payload = question.get("visual_data")
    if not isinstance(payload, dict) or not payload:
        raise ValueError(f"{question.get('id')}: visual_data Fase B harus berupa objek lengkap")
    return (f"{title}: {focus}. Tampilkan persis data stimulus berikut tanpa menambah "
            f"petunjuk jawaban: {payload!r}.")


def build_question(indicator_id: str, jenis: str, no: int, combo: dict) -> dict:
    """Create a transparent, data-driven shell for a configured Phase B template.

    KM-specific wording and mathematical domains must be supplied in the
    indicator config; this function does not select or fabricate those sources.
    """
    template_id = combo.get("template_id")
    if template_id not in TEMPLATES:
        raise ValueError(f"Kombinasi tidak menunjuk template Fase B: {template_id!r}")
    payload = combo.get("visual_data")
    stem = combo.get("pertanyaan_template")
    answer = combo.get("jawaban")
    options = combo.get("pilihan")
    explanation = combo.get("penjelasan")
    if not isinstance(payload, dict) or not payload:
        raise ValueError(f"{indicator_id}/{jenis}/{no}: config wajib menyediakan visual_data")
    if not isinstance(stem, str) or not stem.strip():
        raise ValueError(f"{indicator_id}/{jenis}/{no}: config wajib menyediakan pertanyaan_template")
    if answer is None or not isinstance(options, dict) or not options:
        raise ValueError(f"{indicator_id}/{jenis}/{no}: config wajib menyediakan jawaban dan pilihan")
    if not isinstance(explanation, str) or not explanation.strip():
        raise ValueError(f"{indicator_id}/{jenis}/{no}: config wajib menyediakan penjelasan")
    return {
        "id": f"{indicator_id.replace('IDR-', 'SOA-', 1)}-{jenis}-{no:02d}",
        "jenis": jenis,
        "no": no,
        "soal_type": template_id,
        "pertanyaan": stem,
        "visual_data": payload,
        "pilihan": options,
        "jawaban": answer,
        "penjelasan": explanation,
        "panduan": "Gunakan data pada stimulus dan jelaskan langkah berpikirmu.",
    }
