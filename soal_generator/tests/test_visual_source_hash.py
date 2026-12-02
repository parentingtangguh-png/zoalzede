"""Regression tests for source-hash checks when status_visual is unset."""
import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from periksa import _periksa_kontrak_visual, _perlu_periksa_kontrak_visual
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
            "bangun": "segitiga",
            "pertanyaan": "Bangun apa yang terlihat?",
            "jawaban": "segitiga",
            "panduan": "Amati gambar.",
            "rubrik": ["Menyebut segitiga"],
            "stimulus": "Gambar",
            "deskripsi_gambar": "Satu gambar segitiga berwarna biru.",
        }
        self.item["prompt_gambar"] = build_image_prompt(self.item)
        self.item["prompt_gambar_hash"] = image_prompt_hash(self.item)
        self.item["prompt_aset"] = build_asset_prompts(self.item)
        self.item["spesifikasi_visual"] = build_visual_spec(
            self.indicator_id, "bangun_datar_grid", self.item
        )
        self.item["status_visual"] = None

    def test_canonical_contract_is_checked_without_visual_status(self):
        self.assertTrue(_perlu_periksa_kontrak_visual(self.item))
        self.assertEqual(
            [],
            _periksa_kontrak_visual(
                self.indicator_id, "bangun_datar_grid", self.item
            ),
        )

    def test_source_mutations_cannot_pass_with_stale_source_hash(self):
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
                self.assertTrue(_perlu_periksa_kontrak_visual(changed))
                issues = _periksa_kontrak_visual(
                    self.indicator_id, "bangun_datar_grid", changed
                )
                self.assertTrue(
                    any("spesifikasi_visual" in issue for issue in issues),
                    f"stale source hash passed after changing {field}",
                )

    def test_legacy_record_without_visual_contract_remains_compatible(self):
        legacy = {
            "id": "SOA-MTK-OLD-I01-DIA-01",
            "pertanyaan": "Soal lama",
        }
        self.assertFalse(_perlu_periksa_kontrak_visual(legacy))


if __name__ == "__main__":
    unittest.main()
