"""Parametric raster stimulus generator: Pillow layouts + reusable Blender assets.

First vertical slice supports object-count, subitization, comparison and single-number
stimuli. Unsupported template families fail explicitly instead of silently drawing
an inaccurate picture.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont

import visual_pipeline as VP
import renderer_svg as SVG

ROOT = Path(__file__).resolve().parent.parent
ASSET_DIR = ROOT / "visual_review_fase_b" / "assets"
DEFAULT_OUT = ROOT / "visual_review_fase_b" / "pillow_blender"
W, H = 1200, 900
BG = (250, 252, 255, 255)
INK = (36, 48, 64, 255)
PALETTE = {
    "merah": (221, 82, 76, 255), "biru": (65, 127, 210, 255),
    "kuning": (242, 194, 68, 255), "hijau": (66, 160, 111, 255),
    "ungu": (139, 103, 196, 255), "jingga": (235, 143, 64, 255),
}
EMOJI_ASSETS = {"kelereng": "kelereng.png", "apel": "apel.png"}


def _font(size, bold=False):
    candidates = [
        Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
        Path("C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def _center(draw, xy, text, size=42, fill=INK, bold=False):
    draw.text(xy, str(text), font=_font(size, bold), fill=fill, anchor="mm")


def _asset(noun):
    name = EMOJI_ASSETS.get(str(noun).lower())
    path = ASSET_DIR / name if name else None
    if path and path.exists():
        return Image.open(path).convert("RGBA")
    return None


def _draw_fallback_object(canvas, center, size, noun):
    x, y = center
    draw = ImageDraw.Draw(canvas)
    color = PALETTE.get(str(noun).lower(), (76, 138, 210, 255))
    draw.ellipse((x-size//2, y-size//2, x+size//2, y+size//2), fill=color,
                 outline=(35, 61, 95, 255), width=3)
    draw.ellipse((x-size//4, y-size//3, x-size//12, y-size//6), fill=(255,255,255,190))


def _draw_objects(canvas, noun, count, layout="row", start_y=420, center_x=W / 2):
    draw = ImageDraw.Draw(canvas)
    count = int(count)
    if count < 0 or count > 40:
        raise ValueError(f"Jumlah objek di luar rentang render yang didukung: {count}")
    cols = count if layout == "row" else min(5, max(1, math.ceil(math.sqrt(max(count, 1)))))
    rows = max(1, math.ceil(count / max(cols, 1)))
    gap_x, gap_y = (92 if layout == "grid" else 164), 132
    x0 = center_x - (cols - 1) * gap_x / 2
    y0 = start_y - (rows - 1) * gap_y / 2
    asset = _asset(noun)
    size = 120 if count <= 8 else 88
    for i in range(count):
        x = int(x0 + (i % cols) * gap_x)
        y = int(y0 + (i // cols) * gap_y)
        if asset:
            icon = asset.resize((size, size), Image.Resampling.LANCZOS)
            canvas.alpha_composite(icon, (x-size//2, y-size//2))
        else:
            _draw_fallback_object(canvas, (x, y), size, noun)
    return {"objek": noun, "jumlah_dirender": count, "aset_blender": bool(asset)}


def _render(spec):
    template, data = spec["template"], spec.get("data", {})
    canvas = Image.new("RGBA", (W, H), BG)
    draw = ImageDraw.Draw(canvas)
    detail = {"template": template}

    if template in {"kumpulan_benda", "subitasi"}:
        count = data.get("n")
        if count is None:
            raise ValueError(f"Field n wajib untuk template {template}")
        detail.update(_draw_objects(canvas, data.get("benda", "benda"), count,
                                    data.get("susunan", "row")))
    elif template == "perbandingan":
        draw.line((W // 2, 220, W // 2, 730), fill=(203, 213, 224, 255), width=3)
        detail["kiri"] = _draw_objects(canvas, data.get("benda_kiri", "benda"),
                                       data.get("n_kiri", 0), "grid", 450, center_x=300)
        detail["kanan"] = _draw_objects(canvas, data.get("benda_kanan", "benda"),
                                        data.get("n_kanan", 0), "grid", 450, center_x=900)
        _center(draw, (300, 205), "Kiri", 30, fill=(92, 108, 126, 255))
        _center(draw, (900, 205), "Kanan", 30, fill=(92, 108, 126, 255))
    elif template == "angka_tunggal":
        media = str(data.get("media", "kartu angka")).lower()
        value = data.get("n", "")
        if media == "buku":
            draw.rounded_rectangle((220, 205, 980, 710), radius=35,
                                   fill=(122, 78, 48, 255))
            draw.polygon([(280, 250), (590, 285), (590, 655), (280, 620)],
                         fill=(255, 255, 250, 255), outline=(176, 184, 194, 255))
            draw.polygon([(610, 285), (920, 250), (920, 620), (610, 655)],
                         fill=(255, 255, 250, 255), outline=(176, 184, 194, 255))
            draw.line((600, 280, 600, 660), fill=(187, 170, 151, 255), width=8)
            _center(draw, (760, 465), value, 150, bold=True)
            detail["media_dirender"] = "buku terbuka"
        elif media == "stiker":
            draw.ellipse((355, 205, 845, 695), fill=(246, 200, 73, 255),
                         outline=(218, 153, 40, 255), width=14)
            draw.ellipse((375, 225, 825, 675), outline=(255, 239, 174, 255), width=5)
            _center(draw, (600, 450), value, 150, bold=True)
            detail["media_dirender"] = "stiker bundar"
        elif media == "papan tulis":
            draw.rounded_rectangle((200, 180, 1000, 720), radius=30,
                                   fill=(112, 75, 45, 255))
            draw.rounded_rectangle((240, 220, 960, 660), radius=14,
                                   fill=(37, 104, 78, 255))
            _center(draw, (600, 440), value, 150, fill=(255, 255, 244, 255), bold=True)
            detail["media_dirender"] = "papan tulis"
        else:
            draw.rounded_rectangle((290, 255, 910, 650), radius=36,
                                   fill=(255,255,255,255), outline=(75, 118, 177, 255), width=7)
            _center(draw, (600, 450), value, 150, bold=True)
            detail["media_dirender"] = "kartu angka"
    elif template in {"kartu_angka_tersebar", "urutan_angka"}:
        values = data.get("kartu", data.get("angka", []))
        values = list(values)
        if len(values) > 9:
            raise ValueError("Pratinjau kartu mendukung paling banyak 9 nilai")
        cols = min(3, max(1, len(values)))
        for i, value in enumerate(values):
            row, col = divmod(i, cols)
            x, y = 230 + col * 370, 270 + row * 250
            draw.rounded_rectangle((x, y, x+300, y+170), radius=24,
                                   fill=(255,255,255,255), outline=(87,109,136,255), width=4)
            _center(draw, (x+150, y+85), value, 60, bold=True)
    elif template in {"neraca_seimbang", "neraca_operasi"}:
        left, right = data.get("nilai_kiri", data.get("kiri", 0)), data.get("nilai_kanan", data.get("kanan", 0))
        balanced = data.get("seimbang", left == right)
        y_left, y_right = (450, 450) if balanced else ((505, 395) if left > right else (395, 505))
        draw.polygon([(600, 535), (510, 735), (690, 735)], fill=(97,115,136,255))
        draw.line((290, y_left, 910, y_right), fill=(52,70,92,255), width=18)
        for x, y, val in ((310, y_left, left), (890, y_right, right)):
            draw.line((x, y, x, y+100), fill=(70,88,110,255), width=6)
            draw.arc((x-112, y+48, x+112, y+150), 0, 180,
                     fill=(70,88,110,255), width=6)
            _center(draw, (x, y-75), val, 54, bold=True)
    else:
        canvas = _rasterize_svg(spec)
        detail["sumber_layout"] = "template parametrik; primitif SVG dirasterkan dengan Pillow"

    return canvas.convert("RGB"), detail


def _rgba(value, default=(0, 0, 0, 0)):
    if not value or value == "none":
        return default
    try:
        return ImageColor.getcolor(value, "RGBA")
    except ValueError:
        return default


def _rasterize_svg(spec):
    """Rasterkan primitif SVG template dengan Pillow tanpa browser/dependensi SVG."""
    svg = SVG.render_svg(spec)
    root = ET.fromstring(svg)
    viewbox = [float(v) for v in root.attrib.get("viewBox", f"0 0 {W} {H}").split()]
    vx, vy, vw, vh = viewbox
    sx, sy = W / vw, H / vh
    image = Image.new("RGBA", (W, H), BG)
    draw = ImageDraw.Draw(image)

    def xy(x, y):
        return ((float(x) - vx) * sx, (float(y) - vy) * sy)

    def length(value, basis):
        if isinstance(value, str) and value.endswith("%"):
            return float(value[:-1]) * basis / 100
        return float(value)

    for el in root.iter():
        tag = el.tag.split("}")[-1]
        a = el.attrib
        if tag in {"svg", "g", "title", "desc"}:
            continue
        if tag == "rect":
            x1, y1 = xy(a.get("x", 0), a.get("y", 0))
            x2, y2 = xy(float(a.get("x", 0)) + length(a.get("width", 0), vw),
                         float(a.get("y", 0)) + length(a.get("height", 0), vh))
            fill, stroke = _rgba(a.get("fill")), _rgba(a.get("stroke"))
            width = max(1, round(float(a.get("stroke-width", 1)) * sx))
            radius = float(a.get("rx", 0)) * sx
            if radius:
                draw.rounded_rectangle((x1, y1, x2, y2), radius=radius, fill=fill,
                                       outline=stroke if a.get("stroke") != "none" else None,
                                       width=width)
            else:
                draw.rectangle((x1, y1, x2, y2), fill=fill,
                               outline=stroke if a.get("stroke") != "none" else None,
                               width=width)
        elif tag == "circle":
            cx, cy = xy(a.get("cx", 0), a.get("cy", 0))
            r = float(a.get("r", 0)) * sx
            draw.ellipse((cx-r, cy-r, cx+r, cy+r), fill=_rgba(a.get("fill")),
                         outline=_rgba(a.get("stroke")) if a.get("stroke") != "none" else None,
                         width=max(1, round(float(a.get("stroke-width", 1)) * sx)))
        elif tag == "line":
            p1, p2 = xy(a.get("x1", 0), a.get("y1", 0)), xy(a.get("x2", 0), a.get("y2", 0))
            fill = _rgba(a.get("stroke"), (0,0,0,255))
            width = max(1, round(float(a.get("stroke-width", 1)) * sx))
            dash = a.get("stroke-dasharray")
            if dash:
                x1,y1=p1; x2,y2=p2
                length=math.hypot(x2-x1,y2-y1); ux=(x2-x1)/length; uy=(y2-y1)/length
                dash_len=float(re.split(r"[\s,]+", dash.strip())[0]); pos=0
                while pos < length:
                    end=min(length,pos+dash_len)
                    draw.line((x1+ux*pos,y1+uy*pos,x1+ux*end,y1+uy*end),fill=fill,width=width)
                    pos += dash_len*2
            else:
                draw.line((*p1, *p2), fill=fill, width=width)
        elif tag == "polygon":
            points=[]
            for pair in a.get("points", "").split():
                px,py=pair.split(",")
                points.append(xy(px,py))
            if points:
                draw.polygon(points, fill=_rgba(a.get("fill")),
                             outline=_rgba(a.get("stroke")) if a.get("stroke") != "none" else None)
        elif tag == "text":
            x, y = xy(a.get("x", 0), a.get("y", 0))
            size=max(10,round(float(a.get("font-size", 24))*sy))
            font=_font(size, a.get("font-weight", "400") in {"600", "700", "bold"})
            text="".join(el.itertext())
            anchor=a.get("text-anchor", "start")
            bbox=draw.textbbox((0,0),text,font=font)
            width=bbox[2]-bbox[0]
            if anchor == "middle": x -= width/2
            elif anchor == "end": x -= width
            ascent=font.getmetrics()[0] if hasattr(font,"getmetrics") else size
            draw.text((x,y-ascent),text,font=font,fill=_rgba(a.get("fill"),(0,0,0,255)))
    return image


def render_question(question_id, output_path=None):
    _, bank = VP.load_bank()
    match = next(((iid, st, item) for iid, st, item in bank if item.get("id") == question_id), None)
    if not match:
        raise KeyError(f"ID soal tidak ditemukan: {question_id}")
    indicator_id, soal_type, item = match
    spec = VP.build_visual_spec(indicator_id, soal_type, item)
    image, detail = _render(spec)
    dest = Path(output_path) if output_path else DEFAULT_OUT / f"{question_id}.png"
    dest.parent.mkdir(parents=True, exist_ok=True)
    image.save(dest, format="PNG", optimize=True)
    manifest = {
        "id": question_id,
        "indikator_id": indicator_id,
        "template": spec["template"],
        "source_hash": spec["source_hash"],
        "renderer": "Pillow layout + Blender shared asset",
        "output": str(dest.resolve()),
        "detail": detail,
        "status": "PERLU_DITINJAU",
    }
    dest.with_suffix(".json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return dest, manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", required=True, help="ID soal yang akan dirender")
    parser.add_argument("--output", help="Path PNG tujuan")
    args = parser.parse_args()
    out, manifest = render_question(args.id, args.output)
    print(json.dumps({"output": str(out.resolve()), "status": manifest["status"],
                      "detail": manifest["detail"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
