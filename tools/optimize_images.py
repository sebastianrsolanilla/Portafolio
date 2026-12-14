#!/usr/bin/env python3
"""Genera variantes WebP para las imágenes que no las tienen, actualiza
images/optimized/manifest.json y reescribe las referencias en el HTML/JS para
que el navegador descargue directamente la WebP en lugar del original.

Uso (desde la raíz del repo):  python3 tools/optimize_images.py
Es idempotente: se puede volver a ejecutar al añadir imágenes nuevas.
"""
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import unquote

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "images/optimized/manifest.json"
WIDTHS = (1280, 1920)
QUALITY = 80
RASTER = {".png", ".jpg", ".jpeg"}
# Archivos donde se reescriben las rutas a las imágenes originales.
TARGETS = [ROOT / "index.html", *sorted((ROOT / "work").glob("*/index.html"))]


def slug(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"\.(jpg|jpeg|png)$", "", text, flags=re.I)  # "x.jpg.png" -> "x"
    return re.sub(r"[^a-zA-Z0-9_-]+", "-", text).strip("-")


def build_variants(entry: dict) -> None:
    original = ROOT / entry["original"].lstrip("/")
    if original.suffix.lower() not in RASTER or not original.exists():
        return
    rel = Path(entry["original"]).relative_to("/images")
    out_dir = ROOT / "images/optimized" / rel.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = slug(rel.stem)

    with Image.open(original) as img:
        img.load()
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGBA" if "A" in img.getbands() else "RGB")
        w, h = img.size
        widths = sorted({min(w, x) for x in WIDTHS})
        variants = []
        for target in widths:
            path = out_dir / f"{stem}-{target}.webp"
            th = round(h * target / w)
            if not path.exists():
                im = img if target == w else img.resize((target, th), Image.LANCZOS)
                im.save(path, "WEBP", quality=QUALITY, method=6)
            variants.append({
                "src": "/" + path.relative_to(ROOT).as_posix(),
                "width": target,
                "height": th,
                "bytes": path.stat().st_size,
            })
    entry["variants"] = variants
    entry["mainVariant"] = variants[-1]["src"]
    entry["srcset"] = ", ".join(f'{v["src"]} {v["width"]}w' for v in variants)


def default_src(entry: dict) -> str:
    """La variante que se usa como src: la de ~1280 px (o la mayor si es menor)."""
    small = [v for v in entry["variants"] if v["width"] <= 1280]
    return (small[-1] if small else entry["variants"][0])["src"]


REF = re.compile(r'(?<![\w/.-])(/?images/[^"\'`)\s>]*(?: [^"\'`)\s>]+)*\.(?:png|jpe?g))', re.I)
OG_REF = re.compile(r'(<meta property="og:image" content=")https://sebastiansolanilla\.com(/images/[^"]+)(")')


def add_missing_entries(manifest: dict) -> None:
    """Añade al manifiesto las imágenes referenciadas que aún no estaban."""
    known = {e["original"] for e in manifest["entries"]}
    for target in TARGETS:
        for raw in REF.findall(target.read_text()):
            key = "/" + unquote(raw).lstrip("/")
            path = ROOT / key.lstrip("/")
            if key in known or "/optimized/" in key or not path.exists():
                continue
            with Image.open(path) as img:
                w, h = img.size
            manifest["entries"].append({
                "original": key, "originalWidth": w, "originalHeight": h,
                "originalBytes": path.stat().st_size, "variants": [],
                "mainVariant": None, "srcset": "",
            })
            known.add(key)


def build_og(original: str) -> str:
    """Imagen para compartir de 1200x630 en JPG (lo que piden LinkedIn, X, WhatsApp)."""
    src = ROOT / original.lstrip("/")
    out = ROOT / "images/og" / f"{slug(src.stem)}.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists():
        with Image.open(src) as img:
            img = img.convert("RGB")
            w, h = img.size
            target = 1200 / 630
            if w / h > target:  # más ancha: recorte centrado
                nw = round(h * target)
                box = ((w - nw) // 2, 0, (w - nw) // 2 + nw, h)
            else:  # más alta (retratos): recorte desde arriba para conservar la cara
                nh = round(w / target)
                top = round((h - nh) * 0.15)
                box = (0, top, w, top + nh)
            img.crop(box).resize((1200, 630), Image.LANCZOS).save(out, "JPEG", quality=82, optimize=True, progressive=True)
    return "/" + out.relative_to(ROOT).as_posix()


def main() -> None:
    manifest = json.loads(MANIFEST.read_text())
    add_missing_entries(manifest)
    for entry in manifest["entries"]:
        if not entry.get("variants"):
            build_variants(entry)
    manifest.get("errors", {})["originalsWithoutVariants"] = [
        e["original"] for e in manifest["entries"] if not e.get("variants")
    ]
    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")

    # Rutas originales -> WebP por defecto. Se aceptan con o sin "/" inicial
    # y con espacios escritos tal cual o como %20.
    mapping = {}
    for entry in manifest["entries"]:
        if entry.get("variants"):
            mapping[entry["original"]] = default_src(entry)

    pattern = REF

    def og(match: re.Match) -> str:
        path = unquote(match.group(2))
        if path.startswith("/images/og/"):
            return match.group(0)
        return f"{match.group(1)}https://sebastiansolanilla.com{build_og(path)}{match.group(3)}"

    def replace(match: re.Match) -> str:
        raw = match.group(1)
        key = "/" + unquote(raw).lstrip("/")
        new = mapping.get(key)
        if not new:
            return raw
        return new if raw.startswith("/") else new.lstrip("/")

    for target in TARGETS:
        text = target.read_text()
        updated = pattern.sub(replace, OG_REF.sub(og, text))
        if updated != text:
            target.write_text(updated)
            print("actualizado", target.relative_to(ROOT))


if __name__ == "__main__":
    main()
