"""Compile the Claude-audited B/C hierarchy into isolated generator configs.

This deliberately reads the canonical mapping, not the earlier one-KM-per-TP
catalog builder. It only prepares config/catalog/manifest data; generation is a
separate command after preflight succeeds.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BGEN = ROOT / "soal_generator_fase_b"
CGEN = ROOT / "soal_generator_fase_c"
sys.path[:0] = [str(BGEN), str(CGEN)]
import build_phase_bc_catalog as variants  # noqa: E402
import phase_b_templates  # noqa: E402
import phase_c_templates  # noqa: E402

KINDS = ("DIA", "PGT", "PYN", "CU")
BASELINE_IDS = {
    "IDR-MTK-B-K3-B.1-KM01-I01", "IDR-MTK-B-K3-B.2-KM01-I01",
    "IDR-MTK-B-K3-B.3-KM01-I01", "IDR-MTK-B-K3-A.1-KM01-I01",
    "IDR-MTK-B-K3-A.2-KM01-I01",
}
PRODUCTION = {"b_data_construct", "c_data_construct", "c_angle_draw"}


def canonical_rows(mapping):
    revised, baseline = [], []
    for tp in mapping["tp_mappings"]:
        for row in tp.get("proposed_indicators", []):
            revised.append((tp, row))
        for row in tp.get("current_derivatives", []):
            if row.get("status") == "BASELINE DIAUDIT; TIDAK DIUBAH":
                baseline.append((tp, row))
    if len(revised) != 146 or len(baseline) != 5:
        raise ValueError(f"Expected 146 revised + 5 baseline indicators; found {len(revised)} + {len(baseline)}")
    ids = [row[1]["id"] for row in revised] + [row[1]["indicator_id"] for row in baseline]
    if len(ids) != len(set(ids)):
        raise ValueError("Canonical mapping has duplicate indicator IDs")
    if {row[1]["indicator_id"] for row in baseline} != BASELINE_IDS:
        raise ValueError("Baseline IDs do not match the five previously audited indicators")
    return revised, baseline


def mode_for(template, indicator):
    text = indicator["indikator_rumusan"].lower()
    if template in {"b_unknown_add_sub_100", "b_add_sub_1000", "b_mult_div_100", "c_unknown_operations", "c_four_operations_100000"}:
        return next((mode for word, mode in (("penjumlahan", "add"), ("pengurangan", "subtract"), ("perkalian", "multiply"), ("pembagian", "divide")) if word in text), None)
    if template == "c_operation_properties":
        return next((mode for word, mode in (("komutatif", "komutatif"), ("asosiatif", "asosiatif"), ("distributif", "distributif")) if word in text), None)
    if template in {"b_place_value", "c_place_value_1000000", "c_read_write_1000000"}:
        if "membaca nama" in text: return "read_write"
        if "menulis lambang" in text: return "read_write"
        if template == "c_place_value_1000000" and "nilai tempat" in text: return "digit_place_value"
        if template == "c_place_value_1000000" and "menyusun" in text: return "compose"
        if template == "c_place_value_1000000" and "menguraikan" in text: return "decompose"
        if template == "c_place_value_1000000" and "mengurutkan" in text: return "sort"
        if "mengurutkan" in text: return "compare_order"
        if "menyusun" in text: return "compose_decompose"
        if "menguraikan" in text: return "compose_decompose"
        if "membandingkan" in text: return "compare_order"
        if template == "b_place_value" and "nilai tempat" in text: return "digit_place_value"
    if template == "b_patterns_add_sub_100" and "pola gambar" in text:
        return "picture_patterns"
    if template == "b_number_sense":
        if "garis bilangan" in text: return "number_line"
        if "memperkirakan" in text: return "estimate"
        if "membandingkan" in text: return "compare_order"
    if template == "c_pattern_neighbors":
        direction="divide" if "pembagian" in text else "multiply"
        return f"pattern_before_{direction}" if "suku sebelum" in text else f"pattern_after_{direction}"
    if template == "c_multiplicative_patterns":
        return "divide" if "pembagian" in text else "multiply"
    if template == "c_fraction_add_sub":
        return "add" if "menjumlahkan" in text else "subtract"
    if template == "c_fraction_mult_div":
        return "multiply" if "mengalikan" in text else "divide"
    if template == "c_duration_problems":
        return "duration" if "durasi" in text else "start_time" if "waktu mulai" in text else "end_time"
    return None


def make_production(phase, template, seed, mode):
    if template == "c_angle_draw":
        angle = 20 + (seed * 37) % 160
        kind = "lancip" if angle < 90 else "siku-siku" if angle == 90 else "tumpul"
        reference = 21 + (seed * 53) % 158
        return {
            "_production": True,
            "question": f"Contoh pada kartu menunjukkan sudut {reference}°. Gambarlah satu sudut {kind} yang berbeda besar dari contoh.",
            "model_answer": f"Contoh sudut {kind}: {angle}°.",
            "rubrik": ["Dua sinar bertemu pada satu titik pangkal.", f"Bukaan yang digambar termasuk sudut {kind}.", "Gambar menunjukkan satu sudut tanpa garis tambahan yang mengubah jenisnya."],
            "visual_data": {"jenis_sudut": kind, "contoh_besar_derajat": reference, "_deskripsi": f"Gambar contoh sudut {reference}° di sebelah ruang kosong untuk menggambar sudut; jangan isi atau tandai jawaban murid."},
            "explanation": f"Sudut {kind} memiliki bukaan {'kurang dari 90°' if kind == 'lancip' else 'tepat 90°' if kind == 'siku-siku' else 'lebih dari 90° dan kurang dari 180°'}.",
            "concept": "Jenis sudut ditentukan oleh besar bukaannya.",
            "transfer": "Mengenali jenis sudut membantu membaca bentuk pada benda dan gambar.",
        }
    values = [4 + (seed * 3) % 18, 7 + (seed * 5) % 19, 10 + (seed * 7) % 20]
    labels = ["cerita", "sains", "atlas"]
    data_text = ", ".join(f"{label} {value}" for label, value in zip(labels, values))
    representation = "tabel frekuensi" if seed % 2 else "diagram batang"
    return {
        "_production": True,
        "question": f"Buatlah {representation} berdasarkan data berikut: {data_text}.",
        "model_answer": "; ".join(f"{label}: {value}" for label, value in zip(labels, values)),
        "rubrik": ["Semua kategori dari stimulus dicantumkan.", "Nilai setiap kategori sama dengan data pada stimulus.", f"Data disajikan dalam bentuk {representation} yang terbaca."],
        "visual_data": {"kategori": labels, "jumlah": values, "bentuk_diminta": representation, "_deskripsi": f"Kartu data dengan tiga kategori: {data_text}. Jangan tampilkan diagram jawaban jadi."},
        "explanation": "Setiap nilai pada representasi harus sama dengan nilai kategori pada data sumber.",
        "concept": "Representasi data mempertahankan kategori dan banyaknya data.",
        "transfer": "Menyajikan data membantu membandingkan informasi secara ringkas.",
    }


def identity_config(tp, row, template, phase, *, existing=None):
    if existing is not None:
        result = json.loads(json.dumps(existing))
        result.update({"atp_id": tp["atp_id"], "tp_id": tp["tp_id"], "tp_rumusan": tp["tp_rumusan"], "km_id": row.get("km_id", row.get("id")), "cp_id": tp["cp_id"], "kelas": tp["kelas"], "soal_type": template, "km_rumusan": row.get("km_rumusan", row.get("km_rumusan", row.get("rumusan", ""))), "indikator_rumusan": row.get("indikator_rumusan", row.get("rumusan", ""))})
        return result
    ind_id = row["id"]
    km_id = row["km_id"]
    mode = mode_for(template, row)
    seedbase = int(hashlib.sha256(ind_id.encode()).hexdigest()[:8], 16) % 50000
    by_kind = {}
    for ki, kind in enumerate(KINDS):
        values = []
        for n in range(10):
            seed = seedbase + ki * 10 + n
            if template in PRODUCTION:
                value = make_production(phase, template, seed, mode)
            else:
                value = variants.spec_for(template, seed, mode)
            values.append(value)
        by_kind[kind] = {"template_variants": values}
    item = {
        "atp_id": tp["atp_id"], "tp_id": tp["tp_id"], "tp_rumusan": tp["tp_rumusan"],
        "km_id": km_id, "cp_id": tp["cp_id"], "kelas": tp["kelas"], "soal_type": template,
        "penilaian": "Orang tua" if template in PRODUCTION else "Otomatis",
        "jenis_stimulus": row.get("jenis_stimulus", "Gambar"),
        "km_rumusan": row["km_rumusan"], "indikator_rumusan": row["indikator_rumusan"],
        "kategori_per_jenis": {kind: ["III" if template in PRODUCTION else "II"] * 10 for kind in KINDS},
        "jenis_params": by_kind,
    }
    return item


def main():
    mapping = json.loads((ROOT / "fase_bc_pemetaan_km_indikator.json").read_text(encoding="utf-8"))
    manifest_path = ROOT / "fase_bc_production_manifest.json"
    old_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    revised, baseline = canonical_rows(mapping)
    configs = {}
    for phase, folder in (("B", BGEN), ("C", CGEN)):
        old = json.loads((folder / "config.json").read_text(encoding="utf-8"))
        configs[phase] = old
        old["phase"] = phase
        old["kelas_fase"] = [3, 4] if phase == "B" else [5, 6]
        old["catalog_path"] = f"tp_fase_{phase.lower()}.json"
        old["indicators"] = {}
    for tp, row in baseline:
        phase = tp["fase"]
        old = json.loads((BGEN / "config.json").read_text(encoding="utf-8"))
        # Baseline content/config is retained byte-for-byte at the indicator level.
        config_source = json.loads((BGEN / "config.json").read_text(encoding="utf-8"))["indicators"]
        configs[phase]["indicators"][row["indicator_id"]] = config_source[row["indicator_id"]]
    existing_b = json.loads((BGEN / "config.json").read_text(encoding="utf-8"))["indicators"]
    previous_revised = {"IDR-MTK-B-K3-A.1-KM02-I01", "IDR-MTK-B-K3-A.1-KM03-I01", "IDR-MTK-B-K3-A.2-KM03-I01", "IDR-MTK-B-K3-A.2-KM04-I01", "IDR-MTK-B-K3-B.1-KM03-I01"}
    for tp, row in revised:
        phase = tp["fase"]
        template = row["planned_generator_template"]
        module = phase_b_templates if phase == "B" else phase_c_templates
        if template not in module.IMPLEMENTED_TEMPLATES:
            raise ValueError(f"{row['id']}: template not implemented: {template}")
        existing = existing_b.get(row["id"]) if phase == "B" and row["id"] in previous_revised else None
        configs[phase]["indicators"][row["id"]] = identity_config(tp, row, template, phase, existing=existing)
    if len(configs["B"]["indicators"]) != 64 or len(configs["C"]["indicators"]) != 87:
        raise ValueError("Canonical config counts are not 64 B / 87 C")

    catalogs = {}
    for phase in "BC":
        items = {}
        for tp, row in baseline + revised:
            if tp["fase"] != phase: continue
            template = row.get("planned_generator_template")
            if not template:
                template = configs[phase]["indicators"][row["indicator_id"]]["soal_type"]
            item = items.setdefault(tp["tp_id"], {"tp_id":tp["tp_id"],"atp_id":tp["atp_id"],"tp_rumusan":tp["tp_rumusan"],"kelas":tp["kelas"],"cp_id":tp["cp_id"],"soal_type":template,"derivations":[]})
            if item["soal_type"] != template:
                item.setdefault("additional_soal_types", [])
                if template not in item["additional_soal_types"]:
                    item["additional_soal_types"].append(template)
            item["derivations"].append({"km_id":row.get("km_id",row.get("km_id")),"indicator_id":row.get("id",row.get("indicator_id")),"status":"AUDITED_BASELINE" if row.get("indicator_id") in BASELINE_IDS else "NEEDS_CLAUDE_QUESTION_AUDIT"})
        catalogs[phase] = {"fase":phase,"source_document":"hierarki_CP_ATP_TP_KM_Indikator.md","status":"CANONICAL_HIERARCHY_AUDITED_BY_CLAUDE","items":sorted(items.values(),key=lambda x:x["tp_id"])}

    for phase, folder in (("B", BGEN), ("C", CGEN)):
        (folder / "config.json").write_text(json.dumps(configs[phase], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (folder / f"tp_fase_{phase.lower()}.json").write_text(json.dumps(catalogs[phase], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    manifest = {
        "source_main_sha": old_manifest.get("source_main_sha"),
        "status": "INTERNAL_AUDIT_PENDING",
        "canonical_hierarchy_summary": {"status":"KM_INDICATOR_AUDIT_PASSED; CANONICAL_HIERARCHY","basis_main_sha":old_manifest.get("hierarchy_revision",{}).get("basis_main_sha"),"tp_count":57,"km_count":128,"indicator_count":151,"questions_per_indicator":40,"questions_target":6040},
        "summary": {"TP_B":19,"TP_C":38,"KM_B":57,"KM_C":71,"indicator_total":151,"baseline_indicators":5,"revised_indicators":146,"questions_baseline":200,"questions_revised":5840,"questions_total":6040},
        "hierarchy_revision": {**old_manifest.get("hierarchy_revision",{}), "indicators": []},
        "baseline_indicators": [], "indicators": [], "legacy_noncanonical": old_manifest.get("indicators",[]),
    }
    for tp, row in baseline:
        manifest["baseline_indicators"].append({"fase":tp["fase"],"cp_id":tp["cp_id"],"atp_id":tp["atp_id"],"kelas":tp["kelas"],"tp_id":tp["tp_id"],"tp_rumusan":tp["tp_rumusan"],"km_id":row["km_id"],"km_rumusan":row["km_rumusan"],"indicator_id":row["indicator_id"],"indicator_rumusan":row["indicator_rumusan"],"soal_type":configs[tp["fase"]]["indicators"][row["indicator_id"]]["soal_type"],"questions_expected":40,"status":"BASELINE_AUDITED_UNCHANGED"})
    for tp, row in revised:
        manifest["indicators"].append({"fase":tp["fase"],"cp_id":tp["cp_id"],"atp_id":tp["atp_id"],"kelas":tp["kelas"],"tp_id":tp["tp_id"],"tp_rumusan":tp["tp_rumusan"],"km_id":row["km_id"],"km_rumusan":row["km_rumusan"],"indicator_id":row["id"],"indicator_rumusan":row["indikator_rumusan"],"soal_type":row["planned_generator_template"],"questions_expected":40,"status":"CONFIGURED_PENDING_GENERATION"})
    all_rows = manifest["baseline_indicators"] + manifest["indicators"]
    manifest["all_question_ids"] = [f"{row['indicator_id'].replace('IDR-','SOA-',1)}-{kind}-{number:02d}" for row in all_rows for kind in KINDS for number in range(1,11)]
    manifest["question_generation_status"] = "PENDING"
    manifest["preproduction_gates"] = ["QUESTION_GENERATION_5840_PENDING", "INTERNAL_AUDIT_PENDING", "CLAUDE_QUESTION_AUDIT_PENDING"]
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Canonical configs written: B={len(configs['B']['indicators'])}, C={len(configs['C']['indicators'])}; indicators=151; target questions=6040")


if __name__ == "__main__":
    main()
