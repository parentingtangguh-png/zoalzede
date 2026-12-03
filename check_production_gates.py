#!/usr/bin/env python3
"""Fail-closed checks for the Phase B/C question production gates."""

from __future__ import annotations

import argparse
import hashlib
import json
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


def gate_errors(manifest: dict[str, Any], fingerprint: str, sidecar: dict[str, Any], revised_ids: set[str]) -> list[str]:
    errors: list[str] = []
    audit = manifest.get("latest_claude_question_audit")
    if not isinstance(audit, dict):
        return ["bukti latest_claude_question_audit tidak tersedia"]
    checks = [
        (manifest.get("status") == "QUESTION_AUDIT_PASS", "status manifest bukan QUESTION_AUDIT_PASS"),
        (audit.get("decision") in {"LULUS", "PASS"}, "keputusan audit bukan LULUS/PASS tanpa catatan terbuka"),
        (audit.get("audit_complete") is True, "audit_complete bukan true"),
        (audit.get("audit_fingerprint") == fingerprint, "fingerprint audit tidak sama dengan snapshot saat ini"),
        (audit.get("audit_file_count") == sidecar.get("file_count"), "jumlah file audit tidak sama dengan sidecar"),
        (audit.get("audit_total_bytes") == sidecar.get("total_bytes"), "total byte audit tidak sama dengan sidecar"),
        (audit.get("audited_question_count") == len(revised_ids), "jumlah soal audit tidak mencakup semua ID revisi"),
        (audit.get("scope_question_ids_sha256") == sha256(canonical_json_bytes(sorted(revised_ids, key=lambda x: x.encode("utf-8")))), "hash cakupan ID soal tidak cocok"),
        (audit.get("coverage_limitations") == [], "masih ada keterbatasan cakupan audit"),
        (audit.get("open_blockers") == [], "masih ada blocker terbuka"),
        (audit.get("finding_dispositions_complete") is True, "disposisi temuan belum dinyatakan lengkap"),
    ]
    errors.extend(message for ok, message in checks if not ok)
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=("inspect", "commit-review"), default="inspect")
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
    if args.stage == "inspect":
        print("PASS: snapshot dan cakupan terverifikasi; ini bukan keputusan lulus audit soal.")
        return 0
    blocked = gate_errors(manifest, fingerprint, sidecar, revised_ids)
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

