"""Shared builder for the derived per-question visual specification."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

SCHEMA_VERSION = '1.0'
RENDERER_VERSION = '1.3'
_FIELDS_PATH = Path(__file__).resolve().with_name('visual_fields.json')
VISUAL_FIELDS = json.loads(_FIELDS_PATH.read_text(encoding='utf-8'))


def _canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def source_hash(item, indicator_id):
    # Field turunan dikecualikan agar hash tidak melingkar dan tetap stabil.
    source_item = {k: v for k, v in item.items() if k != 'spesifikasi_visual'}
    payload = {'item': source_item, 'indicator_id': indicator_id,
               'spec_schema': SCHEMA_VERSION, 'renderer': RENDERER_VERSION}
    return hashlib.sha256(_canonical(payload).encode('utf-8')).hexdigest()


def build_visual_spec(indicator_id, soal_type, item):
    allowed = VISUAL_FIELDS.get(soal_type)
    if allowed is None:
        raise ValueError(f"Belum ada aturan field visual untuk soal_type '{soal_type}'")
    source = {key: item[key] for key in allowed if key in item}
    return {
        'id': item['id'],
        'indikator_id': indicator_id,
        'template': soal_type,
        'stimulus': item.get('stimulus'),
        'data': source,
        'deskripsi_gambar': item.get('deskripsi_gambar', ''),
        'rasio': '4:3',
        'larangan': ['teks tugas', 'panduan orang tua', 'penanda kunci jawaban'],
        'spec_version': SCHEMA_VERSION,
        'source_hash': source_hash(item, indicator_id),
    }
