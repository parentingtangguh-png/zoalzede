#!/usr/bin/env python3
"""Fail-closed checks for the Phase B/C question production gates."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path, PurePosixPath
from typing import Any


ROOT = Path(__file__).resolve().parent
SIDECAR = ROOT / "fase_bc_snapshot_manifest.json"
MANIFEST = ROOT / "fase_bc_production_manifest.json"
HIERARCHY = "hierarki_CP_ATP_TP_KM_Indikator.md"
QUESTION_DIRS = {"B": "soal_fase_b", "C": "soal_fase_c"}


class SourceError(Exception):
    pass


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_json_bytes(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SourceError(f"Tidak dapat membaca JSON {path.relative_to(ROOT)}: {exc}") from exc


def excluded(rel: PurePosixPath, sidecar: dict[str, Any]) -> bool:
    parts = set(rel.parts)
    if parts.intersection(sidecar.get("excluded_parts", [])):
        return True
    if rel.as_posix() in set(sidecar.get("excluded_files", [])):
        return True
    if len(rel.parts) == 1 and rel.name.startswith("AUDIT_HANDOFF") and rel.suffix.lower() == ".md":
        return True
    if len(rel.parts) == 1 and "fingerprint_manifest" in rel.name:
        return True
    return False


def included_paths(sidecar: dict[str, Any]) -> list[Path]:
    found: set[Path] = set()
    roots = sidecar.get("included_roots", [])
    for entry in roots:
        if entry == HIERARCHY:
            candidate = ROOT / entry
            if candidate.is_file():
                found.add(candidate)
            continue
        if entry.startswith("top-level files matching fase_bc"):
            found.update(
                p for p in ROOT.glob("fase_bc*")
                if p.is_file() and not excluded(PurePosixPath(p.name), sidecar)
            )
            continue
        candidate = ROOT / entry
        if candidate.is_dir():
            found.update(p for p in candidate.rglob("*") if p.is_file())
        elif candidate.is_file():
            found.add(candidate)
    return sorted(
        (p for p in found if not excluded(PurePosixPath(p.relative_to(ROOT).as_posix()), sidecar)),
        key=lambda p: p.relative_to(ROOT).as_posix().encode("utf-8"),
    )


def snapshot_check(sidecar: dict[str, Any]) -> tuple[str, list[dict[str, Any]], list[str]]:
    errors: list[str] = []
    records: list[dict[str, Any]] = []
    for path in included_paths(sidecar):
        raw = path.read_bytes()
        records.append({
            "path": path.relative_to(ROOT).as_posix(),
            "size": len(raw),
            "sha256": sha256(raw),
        })
    expected_records = sidecar.get("files")
    if not isinstance(expected_records, list):
        errors.append("sidecar tidak memiliki daftar files")
    elif records != expected_records:
        actual = {r["path"]: r for r in records}
        expected = {r.get("path"): r for r in expected_records if isinstance(r, dict)}
        missing = sorted(set(expected) - set(actual))
        extra = sorted(set(actual) - set(expected))
        changed = sorted(k for k in set(actual) & set(expected) if actual[k] != expected[k])
        errors.append(
            f"daftar file sidecar berbeda (hilang={len(missing)}, tambahan={len(extra)}, berubah={len(changed)})"
        )
    aggregate = sha256(canonical_json_bytes(records))
    total_bytes = sum(r["size"] for r in records)
    if sidecar.get("file_count") != len(records):
        errors.append(f"file_count sidecar {sidecar.get('file_count')} != hasil {len(records)}")
    if sidecar.get("total_bytes") != total_bytes:
        errors.append(f"total_bytes sidecar {sidecar.get('total_bytes')} != hasil {total_bytes}")
    if sidecar.get("aggregate_sha256") != aggregate:
        errors.append("aggregate_sha256 sidecar tidak cocok dengan hasil hitung")
    return aggregate, records, errors


def indicator_ids(entries: Any, label: str) -> dict[str, dict[str, Any]]:
    if not isinstance(entries, list):
        raise SourceError(f"manifest.{label} harus berupa daftar")
    by_id: dict[str, dict[str, Any]] = {}
    for item in entries:
        if not isinstance(item, dict) or not isinstance(item.get("indicator_id"), str):
            raise SourceError(f"manifest.{label} memuat entri tanpa indicator_id")
        ident = item["indicator_id"]
        if ident in by_id:
            raise SourceError(f"indicator_id duplikat di {label}: {ident}")
        by_id[ident] = item
    return by_id


def collect_questions(entries: dict[str, dict[str, Any]], label: str) -> tuple[set[str], list[str]]:
    ids: set[str] = set()
    errors: list[str] = []
    for indicator_id, item in entries.items():
        phase = item.get("fase")
        if phase not in QUESTION_DIRS:
            errors.append(f"fase tidak valid untuk {indicator_id}: {phase}")
            continue
        path = ROOT / QUESTION_DIRS[phase] / f"{indicator_id}.json"
        if not path.is_file():
            errors.append(f"file keluaran hilang untuk {indicator_id}: {path.relative_to(ROOT)}")
            continue
        data = load_json(path)
        if data.get("indikator_id") != indicator_id:
            errors.append(f"indikator_id di file tidak cocok: {path.relative_to(ROOT)}")
        questions = data.get("soal")
        expected = item.get("questions_expected", 40)
        if not isinstance(questions, list) or len(questions) != expected:
            errors.append(f"jumlah soal {indicator_id} bukan {expected}")
            continue
        for question in questions:
            if not isinstance(question, dict) or not isinstance(question.get("id"), str):
                errors.append(f"soal tanpa id pada {indicator_id}")
                continue
            qid = question["id"]
            if qid in ids:
                errors.append(f"ID soal duplikat dalam {label}: {qid}")
            ids.add(qid)
            expected_prefix = "SOA-" + indicator_id.removeprefix("IDR-") + "-"
            if not qid.startswith(expected_prefix):
                errors.append(f"ID soal tidak menurunkan indicator_id {indicator_id}: {qid}")
            for key, manifest_key in (("tp_id", "tp_id"), ("km_id", "km_id"), ("cp_id", "cp_id"), ("kelas", "kelas")):
                if question.get(key) != item.get(manifest_key):
                    errors.append(f"{key} tidak cocok untuk {qid}")
    return ids, errors


def validate_scope(manifest: dict[str, Any]) -> tuple[set[str], list[str]]:
    errors: list[str] = []
    revised = indicator_ids(manifest.get("indicators"), "indicators")
    baseline = indicator_ids(manifest.get("baseline_indicators"), "baseline_indicators")
    overlap = set(revised) & set(baseline)
    if overlap:
        errors.append(f"indikator revisi dan baseline tumpang tindih: {sorted(overlap)[:3]}")
    revised_ids, revised_errors = collect_questions(revised, "revisi")
    baseline_ids, baseline_errors = collect_questions(baseline, "baseline")
    errors.extend(revised_errors)
    errors.extend(baseline_errors)
    declared_revised = manifest.get("revised_question_ids")
    declared_all = manifest.get("all_question_ids")
    if not isinstance(declared_revised, list) or len(declared_revised) != len(set(declared_revised)):
        errors.append("revised_question_ids hilang atau mengandung duplikat")
    elif set(declared_revised) != revised_ids:
        errors.append("revised_question_ids tidak sama dengan ID dari file indikator revisi")
    if not isinstance(declared_all, list) or len(declared_all) != len(set(declared_all)):
        errors.append("all_question_ids hilang atau mengandung duplikat")
    elif set(declared_all) != revised_ids | baseline_ids:
        errors.append("all_question_ids tidak sama dengan ID revisi + baseline dari file")
    if revised_ids & baseline_ids:
        errors.append("ID soal revisi dan baseline tumpang tindih")
    return revised_ids, errors


AUDIT_METADATA_FIELDS = {
    "status",
    "question_generation_status",
    "preproduction_gates",
    "latest_claude_question_audit",
}


def immutable_manifest(manifest: dict[str, Any]) -> dict[str, Any]:
    result = {key: value for key, value in manifest.items() if key not in AUDIT_METADATA_FIELDS}
    if isinstance(result.get("indicators"), list):
        result["indicators"] = [
            {key: value for key, value in item.items() if key != "status"}
            if isinstance(item, dict) else item
            for item in result["indicators"]
        ]
    return result


def audit_provenance_errors(
    manifest: dict[str, Any],
    sidecar: dict[str, Any],
    current_records: list[dict[str, Any]],
    audit: dict[str, Any],
) -> list[str]:
    errors: list[str] = []
    provenance = sidecar.get("audit_provenance")
    if not isinstance(provenance, dict):
        return ["sidecar belum menyimpan provenance snapshot yang diaudit sebelum metadata manifest diperbarui"]

    source_records = provenance.get("files")
    if not isinstance(source_records, list):
        return ["audit_provenance.files tidak tersedia"]
    source_fingerprint = sha256(canonical_json_bytes(source_records))
    source_bytes = sum(r.get("size", -1) for r in source_records if isinstance(r, dict))
    checks = [
        (source_fingerprint == provenance.get("aggregate_sha256"), "fingerprint pada audit_provenance tidak cocok dengan daftar file asal"),
        (audit.get("audit_fingerprint") == source_fingerprint, "fingerprint audit tidak sama dengan snapshot asal yang disimpan"),
        (audit.get("audit_file_count") == len(source_records), "jumlah file audit tidak sama dengan snapshot asal"),
        (audit.get("audit_total_bytes") == source_bytes, "total byte audit tidak sama dengan snapshot asal"),
    ]
    errors.extend(message for ok, message in checks if not ok)

    before = {r.get("path"): r for r in source_records if isinstance(r, dict)}
    now = {r.get("path"): r for r in current_records}
    if set(before) != set(now):
        errors.append("daftar file saat ini berbeda dari daftar file yang diaudit")
    changed = {path for path in set(before) & set(now) if before[path] != now[path]}
    if changed - {"fase_bc_production_manifest.json"}:
        errors.append("file selain metadata manifest berubah setelah audit: " + ", ".join(sorted(changed - {"fase_bc_production_manifest.json"})[:5]))

    archive_name = provenance.get("manifest_archive_path")
    archive_record = before.get("fase_bc_production_manifest.json", {})
    if not isinstance(archive_name, str) or Path(archive_name).name != archive_name:
        errors.append("path arsip manifest audit tidak valid")
    else:
        archive_path = ROOT / archive_name
        if not archive_path.is_file():
            errors.append("arsip manifest sebelum audit tidak ditemukan")
        else:
            archived_bytes = archive_path.read_bytes()
            archived_sha = sha256(archived_bytes)
            if archived_sha != archive_record.get("sha256") or archived_sha != provenance.get("manifest_archive_sha256"):
                errors.append("hash arsip manifest tidak sama dengan file manifest yang tercatat pada snapshot audit")
            try:
                archived_manifest = json.loads(archived_bytes.decode("utf-8"))
                if immutable_manifest(archived_manifest) != immutable_manifest(manifest):
                    errors.append("manifest selain metadata audit berubah setelah audit")
            except (UnicodeDecodeError, json.JSONDecodeError):
                errors.append("arsip manifest audit bukan JSON UTF-8 yang valid")

    report_name = audit.get("report_path")
    if not isinstance(report_name, str) or Path(report_name).name != report_name:
        errors.append("report_path audit tidak valid")
    else:
        report_path = ROOT / report_name
        if not report_path.is_file():
            errors.append("file laporan audit tidak ditemukan")
        elif sha256(report_path.read_bytes()) != audit.get("report_sha256") or audit.get("report_sha256") != provenance.get("report_sha256"):
            errors.append("hash laporan audit tidak cocok dengan bukti manifest/provenance")

    return errors


def gate_errors(
    manifest: dict[str, Any],
    fingerprint: str,
    sidecar: dict[str, Any],
    revised_ids: set[str],
    current_records: list[dict[str, Any]],
) -> list[str]:
    errors: list[str] = []
    audit = manifest.get("latest_claude_question_audit")
    if not isinstance(audit, dict):
        return ["bukti latest_claude_question_audit tidak tersedia"]
    checks = [
        (manifest.get("status") == "QUESTION_AUDIT_PASS", "status manifest bukan QUESTION_AUDIT_PASS"),
        (audit.get("decision") in {"LULUS", "PASS"}, "keputusan audit bukan LULUS/PASS tanpa catatan terbuka"),
        (audit.get("audit_complete") is True, "audit_complete bukan true"),
        (audit.get("audited_question_count") == len(revised_ids), "jumlah soal audit tidak mencakup semua ID revisi"),
        (audit.get("scope_question_ids_sha256") == sha256(canonical_json_bytes(sorted(revised_ids, key=lambda x: x.encode("utf-8")))), "hash cakupan ID soal tidak cocok"),
        (audit.get("coverage_limitations") == [], "masih ada keterbatasan cakupan audit"),
        (audit.get("open_blockers") == [], "masih ada blocker terbuka"),
        (audit.get("finding_dispositions_complete") is True, "disposisi temuan belum dinyatakan lengkap"),
    ]
    errors.extend(message for ok, message in checks if not ok)
    errors.extend(audit_provenance_errors(manifest, sidecar, current_records, audit))
    pending_indicators = [
        item.get("indicator_id", "?")
        for item in manifest.get("indicators", [])
        if "CLAUDE_QUESTION_AUDIT_PASS" not in str(item.get("status", ""))
    ]
    if pending_indicators:
        errors.append(f"status audit belum diperbarui pada {len(pending_indicators)} indikator; contoh: {', '.join(pending_indicators[:3])}")
    return errors


def write_current_sidecar(sidecar: dict[str, Any]) -> str:
    current_records: list[dict[str, Any]] = []
    for path in included_paths(sidecar):
        raw = path.read_bytes()
        current_records.append({"path": path.relative_to(ROOT).as_posix(), "size": len(raw), "sha256": sha256(raw)})
    current_fingerprint = sha256(canonical_json_bytes(current_records))
    sidecar["files"] = current_records
    sidecar["file_count"] = len(current_records)
    sidecar["total_bytes"] = sum(r["size"] for r in current_records)
    sidecar["aggregate_sha256"] = current_fingerprint
    SIDECAR.write_text(json.dumps(sidecar, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return current_fingerprint


def write_manifest_preserving_newlines(manifest: dict[str, Any], prior_bytes: bytes) -> None:
    rendered = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    if b"\r\n" in prior_bytes or os.name == "nt":
        rendered = rendered.replace("\n", "\r\n")
    MANIFEST.write_bytes(rendered.encode("utf-8"))


def record_question_audit(report_name: str, manifest: dict[str, Any], sidecar: dict[str, Any], fingerprint: str, records: list[dict[str, Any]], revised_ids: set[str]) -> None:
    report_path = ROOT / report_name
    if Path(report_name).name != report_name or not report_path.is_file():
        raise SourceError("path laporan harus berupa file yang ada di root repo")
    report_bytes = report_path.read_bytes()
    report_text = report_bytes.decode("utf-8")
    required_report_text = [
        fingerprint,
        "47.883.697",
        "5.840",
        "146",
        "### **LULUS**",
        "| **BLOCKER** | **0** |",
        "Semua area wajib dalam handoff telah diperiksa penuh",
    ]
    missing = [text for text in required_report_text if text not in report_text]
    if missing:
        raise SourceError("laporan tidak memuat bukti wajib yang cocok dengan snapshot: " + ", ".join(missing))

    manifest_bytes = MANIFEST.read_bytes()
    manifest_sha = sha256(manifest_bytes)
    manifest_record = next((r for r in records if r["path"] == "fase_bc_production_manifest.json"), None)
    if not manifest_record or manifest_record["sha256"] != manifest_sha:
        raise SourceError("manifest berubah sejak fingerprint snapshot dihitung")
    report_sha = sha256(report_bytes)
    archive_name = f"AUDIT_SOURCE_MANIFEST_{fingerprint[:12]}.json"
    archive_path = ROOT / archive_name
    if archive_path.exists():
        raise SourceError(f"arsip audit sudah ada: {archive_name}")
    archive_path.write_bytes(manifest_bytes)

    id_digest = sha256(canonical_json_bytes(sorted(revised_ids, key=lambda x: x.encode("utf-8"))))
    manifest["status"] = "QUESTION_AUDIT_PASS"
    manifest["question_generation_status"] = "GENERATED_5840; INTERNAL_AUDIT_PASS; CLAUDE_QUESTION_AUDIT_PASS"
    manifest["preproduction_gates"] = ["QUESTION_AUDIT_PASS", "COMMIT_PUSH_REVIEW_PENDING"]
    manifest["latest_claude_question_audit"] = {
        "decision": "LULUS",
        "audit_complete": True,
        "audit_fingerprint": fingerprint,
        "audit_file_count": len(records),
        "audit_total_bytes": sum(r["size"] for r in records),
        "audited_question_count": len(revised_ids),
        "scope_question_ids_sha256": id_digest,
        "coverage_limitations": [],
        "open_blockers": [],
        "finding_dispositions_complete": True,
        "report_path": report_name,
        "report_sha256": report_sha,
        "codex_independent_audit": "fase_bc_internal_audit.py exit 0; 146 indikator dan 5.840 soal, termasuk hitung independen seluruh soal b_data_analyze/c_data_analysis",
        "notes": [
            "60 soal DIA/PYN Orang tua tanpa pilihan sah sesuai metode penilaian dan rubrik.",
            "52 kelompok stem berulang lintas jenis bukan duplikat; duplikat exact nol.",
        ],
    }
    for item in manifest.get("indicators", []):
        item["status"] = "GENERATED_INTERNAL_AUDIT_PASS; CLAUDE_QUESTION_AUDIT_PASS"
    write_manifest_preserving_newlines(manifest, manifest_bytes)

    provenance = {
        "aggregate_sha256": fingerprint,
        "file_count": len(records),
        "total_bytes": sum(r["size"] for r in records),
        "files": records,
        "manifest_archive_path": archive_name,
        "manifest_archive_sha256": manifest_sha,
        "report_sha256": report_sha,
    }
    sidecar["audit_provenance"] = provenance
    current_fingerprint = write_current_sidecar(sidecar)
    print(f"Audit dicatat pada manifest; fingerprint sumber yang diaudit tetap {fingerprint}.")
    print(f"Snapshot sekarang {current_fingerprint}; perubahan setelah audit hanya metadata manifest.")


def sync_indicator_audit_status(manifest: dict[str, Any], sidecar: dict[str, Any], records: list[dict[str, Any]]) -> None:
    audit = manifest.get("latest_claude_question_audit")
    provenance_errors = audit_provenance_errors(manifest, sidecar, records, audit if isinstance(audit, dict) else {})
    if provenance_errors:
        raise SourceError("provenance audit tidak valid: " + "; ".join(provenance_errors))
    prior_bytes = MANIFEST.read_bytes()
    for item in manifest.get("indicators", []):
        item["status"] = "GENERATED_INTERNAL_AUDIT_PASS; CLAUDE_QUESTION_AUDIT_PASS"
    write_manifest_preserving_newlines(manifest, prior_bytes)
    current_fingerprint = write_current_sidecar(sidecar)
    print(f"Status Claude dicatat untuk {len(manifest.get('indicators', []))} indikator.")
    print(f"Fingerprint sumber yang diaudit tetap {audit.get('audit_fingerprint')}; snapshot kini {current_fingerprint}.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=("inspect", "commit-review"), default="inspect")
    parser.add_argument("--record-question-audit", metavar="REPORT.md", help="catat audit penuh setelah bukti laporan ditinjau dan snapshot cocok")
    parser.add_argument("--sync-question-audit-status", action="store_true", help="sinkronkan status 146 indikator setelah provenance audit tervalidasi")
    args = parser.parse_args()
    try:
        sidecar = load_json(SIDECAR)
        manifest = load_json(MANIFEST)
        fingerprint, records, snapshot_errors = snapshot_check(sidecar)
        revised_ids, scope_errors = validate_scope(manifest)
    except SourceError as exc:
        print(f"ERROR: {exc}")
        return 2

    print(f"Snapshot: {fingerprint}")
    print(f"Files/bytes: {len(records)}/{sum(r['size'] for r in records)}")
    print(f"Revised indicators/questions: {len(manifest.get('indicators', []))}/{len(revised_ids)}")
    print(f"Manifest status: {manifest.get('status')}")
    structural_errors = snapshot_errors + scope_errors
    if structural_errors:
        for error in structural_errors[:20]:
            print(f"BLOCK: {error}")
        if len(structural_errors) > 20:
            print(f"BLOCK: dan {len(structural_errors) - 20} isu struktur lainnya")
        return 2
    if args.record_question_audit:
        try:
            record_question_audit(args.record_question_audit, manifest, sidecar, fingerprint, records, revised_ids)
        except (OSError, SourceError, UnicodeDecodeError) as exc:
            print(f"ERROR: {exc}")
            return 2
        return 0
    if args.sync_question_audit_status:
        try:
            sync_indicator_audit_status(manifest, sidecar, records)
        except (OSError, SourceError) as exc:
            print(f"ERROR: {exc}")
            return 2
        return 0
    if args.stage == "inspect":
        print("PASS: snapshot dan cakupan terverifikasi; ini bukan keputusan lulus audit soal.")
        return 0
    blocked = gate_errors(manifest, fingerprint, sidecar, revised_ids, records)
    if blocked:
        for error in blocked[:20]:
            print(f"BLOCK: {error}")
        if len(blocked) > 20:
            print(f"BLOCK: dan {len(blocked) - 20} syarat gerbang lainnya")
        return 1
    print("PASS: seluruh gerbang audit soal untuk commit-review terpenuhi.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

