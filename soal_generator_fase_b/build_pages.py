"""Build static GitHub Pages files from the question bank and SVG renderer."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "dist_fase_b"
sys.path.insert(0, str(ROOT / "soal_generator_fase_b"))
from renderer_svg import render_svg, validate_generated_svg, validate_svg  # noqa: E402
from visual_spec import build_image_prompt, image_prompt_hash, source_hash  # noqa: E402


def clean_output() -> None:
    output = OUTPUT.resolve()
    root = ROOT.resolve()
    if output.parent != root or output.name != "dist_fase_b":
        raise RuntimeError(f"Direktori output di luar batas yang diharapkan: {output}")
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)


def build() -> tuple[int, int]:
    config = json.loads((ROOT / "soal_generator_fase_b" / "config.json").read_text(encoding="utf-8"))
    indicator_ids = sorted(config.get("indicators", {}))
    sources = [ROOT / "soal_fase_b" / f"{indicator_id}.json" for indicator_id in indicator_ids]
    if not sources:
        raise RuntimeError("Belum ada data indikator Fase B di soal_fase_b; keluaran tidak diubah.")
    missing = [source.name for source in sources if not source.is_file()]
    if missing:
        raise RuntimeError("Berkas indikator kanonis belum lengkap: " + ", ".join(missing[:25]))
    clean_output()
    build_version = os.environ.get("GITHUB_SHA", "").strip()
    if not build_version:
        build_version = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()
    html = (ROOT / "pages" / "index.html").read_text(encoding="utf-8")
    (OUTPUT / "index.html").write_text(html.replace("__BUILD_VERSION__", build_version), encoding="utf-8")
    shutil.copy2(ROOT / "pages" / "style.css", OUTPUT / "style.css")
    shutil.copy2(ROOT / "pages" / "app.js", OUTPUT / "app.js")

    bank_out = OUTPUT / "bank"
    visual_out = OUTPUT / "visuals"
    bank_out.mkdir()
    visual_out.mkdir()
    indicators = []
    question_count = 0
    problems: list[str] = []

    for source in sources:
        data = json.loads(source.read_text(encoding="utf-8"))
        indicator_id = data.get("indikator_id")
        if not indicator_id or source.stem != indicator_id:
            raise ValueError(f"ID indikator tidak cocok dengan nama file: {source.name}")
        relative_file = f"bank/{source.name}"
        shutil.copy2(source, bank_out / source.name)
        indicators.append({"id": indicator_id, "file": relative_file, "total": len(data.get("soal", []))})

        for question in data.get("soal", []):
            spec = question.get("spesifikasi_visual")
            if not spec:
                problems.append(f"{question.get('id')}: spesifikasi_visual tidak ada")
                continue

            question_id = question.get("id", "(tanpa ID)")
            status = question.get("status_visual")
            generated_svg = question.get("ilustrasi_svg")
            illustration_source_hash = question.get("ilustrasi_svg_source_hash")

            if status is not None:
                if question.get("prompt_gambar_hash") != image_prompt_hash(question):
                    problems.append(f"{question_id}: prompt_gambar_hash tidak sesuai dengan prompt tersimpan")
                if (status == "MENUNGGU_CHATGPT_SITES"
                        and question.get("prompt_gambar") != build_image_prompt(question)):
                    problems.append(f"{question_id}: prompt_gambar baru tidak sesuai dengan deskripsi sumber")
                if spec.get("source_hash") != source_hash(question, indicator_id):
                    problems.append(f"{question_id}: spesifikasi visual kedaluwarsa terhadap data soal")

            if status in {"MENUNGGU_CHATGPT_SITES", "PERLU_DITINJAU"}:
                if status == "MENUNGGU_CHATGPT_SITES" and (generated_svg or illustration_source_hash):
                    problems.append(f"{question_id}: status menunggu tetapi data SVG sudah terisi")
                if status == "PERLU_DITINJAU":
                    if not generated_svg:
                        problems.append(f"{question_id}: status perlu ditinjau tetapi ilustrasi_svg kosong")
                    if illustration_source_hash != question.get("prompt_gambar_hash"):
                        problems.append(f"{question_id}: hash sumber SVG tidak sesuai dengan prompt")
                    problems.extend(f"{question_id}: {problem}" for problem in validate_generated_svg(generated_svg))
                continue

            if status == "DISETUJUI_CHATGPT_SITES":
                if not generated_svg:
                    problems.append(f"{question_id}: SVG berstatus disetujui tetapi ilustrasi_svg kosong")
                    continue
                if illustration_source_hash != question.get("prompt_gambar_hash"):
                    problems.append(f"{question_id}: hash sumber SVG tidak sesuai dengan prompt")
                    continue
                problems.extend(f"{question_id}: {problem}" for problem in validate_generated_svg(generated_svg))
                (visual_out / f"{question_id}.svg").write_text(generated_svg, encoding="utf-8")
                question_count += 1
                continue

            if status is not None:
                problems.append(f"{question_id}: status_visual tidak dikenal: {status!r}")
                continue

            # Data lama tanpa status visual mempertahankan tampilan terdahulu.
            svg = render_svg(spec)
            problems.extend(f"{question_id}: {problem}" for problem in validate_svg(svg, spec))
            (visual_out / f"{question_id}.svg").write_text(svg, encoding="utf-8")
            question_count += 1

    if problems:
        raise ValueError("Pemeriksaan render menemukan masalah:\n" + "\n".join(problems[:25]))
    manifest = {"indicator_count": len(indicators), "question_count": question_count, "indicators": indicators}
    (OUTPUT / "bank-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUTPUT / ".nojekyll").write_text("", encoding="utf-8")
    return len(indicators), question_count


if __name__ == "__main__":
    indicator_count, question_count = build()
    print(f"GitHub Pages output dibuat: {indicator_count} indikator, {question_count} soal, {question_count} SVG.")
