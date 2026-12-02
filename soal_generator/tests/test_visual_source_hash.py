"""Regression tests for manifest-scoped visual source-hash validation."""
import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from periksa import _perlu_periksa_kontrak_visual, periksa_hasil
from visual_spec import (
    build_asset_prompts,
    build_image_prompt,
    build_visual_spec,
    image_prompt_hash,
)


class VisualSourceHashRegressionTests(unittest.TestCase):
    def setUp(self):
        self.indicator_id = "IDR-MTK-TEST-I01"
        self.item = {
            "id": "SOA-MTK-TEST-I01-DIA-01",
            "jenis": "DIA",
            "no": 1,
            "bangun": "segitiga",
            "pertanyaan": "Bangun apa yang terlihat?",
            "jawaban": "segitiga",
            "panduan": "Amati gambar.",
            "rubrik": ["Menyebut segitiga"],
            "stimulus": "Gambar",
            "deskripsi_gambar": "Satu gambar segitiga berwarna biru.",
            "kategori_kecakapan": "I",
            "metode_penilaian": "Otomatis",
            "pilihan": {"a": "segitiga", "b": "persegi", "c": "lingkaran"},
        }
        self.item["prompt_gambar"] = build_image_prompt(self.item)
        self.item["prompt_gambar_hash"] = image_prompt_hash(self.item)
        self.item["prompt_aset"] = build_asset_prompts(self.item)
        self.item["spesifikasi_visual"] = build_visual_spec(
            self.indicator_id, "bangun_datar_grid", self.item
        )
        self.item["status_visual"] = None
        self.cfg = {
            "indicators": {
                self.indicator_id: {
                    "soal_type": "bangun_datar_grid",
                    "kategori_per_jenis": {"DIA": ["I"]},
                    "penilaian": "Otomatis",
                }
            }
        }

    def _visual_issues(self, item, strict_ids=None):
        issues = periksa_hasil(
            {self.indicator_id: [item]},
            self.cfg,
            strict_visual_ids=strict_ids,
        )
        return [x for x in issues if "spesifikasi_visual" in x
                or "prompt_gambar_hash" in x or "prompt_aset" in x]

    def test_manifest_candidate_contract_is_checked_without_visual_status(self):
        strict_ids = {self.item["id"]}
        self.assertTrue(_perlu_periksa_kontrak_visual(self.item, strict_ids))
        self.assertEqual([], self._visual_issues(self.item, strict_ids))

    def test_manifest_candidate_source_mutations_cannot_pass_with_stale_hash(self):
        strict_ids = {self.item["id"]}
        mutations = {
            "pertanyaan": "Bangun apa yang berwarna merah?",
            "jawaban": "lingkaran",
            "rubrik": ["Menyebut lingkaran"],
            "bangun": "persegi",
        }
        for field, value in mutations.items():
            with self.subTest(field=field):
                changed = copy.deepcopy(self.item)
                changed[field] = value
                self.assertTrue(_perlu_periksa_kontrak_visual(changed, strict_ids))
                issues = self._visual_issues(changed, strict_ids)
                self.assertTrue(
                    any("spesifikasi_visual" in issue for issue in issues),
                    f"stale source hash passed after changing {field}",
                )

    def test_legacy_record_with_stored_spec_is_not_promoted_to_strict_scope(self):
        legacy = copy.deepcopy(self.item)
        legacy["pertanyaan"] = "Pertanyaan lama berubah di sumber historis"
        self.assertFalse(_perlu_periksa_kontrak_visual(legacy))
        self.assertEqual([], self._visual_issues(legacy))

    def test_statused_record_remains_strict_without_manifest(self):
        migrated = copy.deepcopy(self.item)
        migrated["status_visual"] = "MENUNGGU_CHATGPT_SITES"
        migrated["pertanyaan"] = "Pertanyaan sumber berubah"
        self.assertTrue(_perlu_periksa_kontrak_visual(migrated))
        self.assertTrue(any("spesifikasi_visual" in issue
                            for issue in self._visual_issues(migrated)))


if __name__ == "__main__":
    unittest.main()
