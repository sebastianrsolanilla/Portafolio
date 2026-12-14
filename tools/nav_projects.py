#!/usr/bin/env python3
"""Inserta (o actualiza) el desplegable de proyectos bajo WORK/PROJECTS en el
menú de la home y de cada página de proyecto.

Para añadir un proyecto: añádelo a PROJECTS y ejecuta
    python3 tools/nav_projects.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Mismo orden que el carrusel de la home.
PROJECTS = [
    ("be-your-packer", "Be Your Packer"),
    ("donuts", "Donuts"),
    ("luxenter", "Luxenter"),
    ("suss", "SÜSS"),
    ("ciento-dieciocho", "Ciento Dieciocho"),
    ("keo", "KEO"),
    ("mi-espacio-cero", "Mi Espacio Cero"),
    ("bathroom-3d", "Bathroom 3D"),
    ("bedroom-3d", "Bedroom 3D"),
    ("kitchen-3d", "Kitchen 3D"),
]

START, END = "<!-- nav-projects:start -->", "<!-- nav-projects:end -->"


def block(indent: str, href: str, label: str, current: str | None) -> str:
    items = []
    for slug, name in PROJECTS:
        attr = ' aria-current="page"' if slug == current else ""
        items.append(f'{indent}    <li><a href="/work/{slug}/"{attr}>{name}</a></li>')
    return "\n".join([
        f"{indent}{START}",
        f'{indent}<div class="nav-item nav-item--projects">',
        f'{indent}  <a href="{href}" class="nav-item__link">{label}</a>',
        f'{indent}  <ul class="nav-submenu" aria-label="Projects">',
        *items,
        f"{indent}  </ul>",
        f"{indent}</div>",
        f"{indent}{END}",
    ])


def process(path: Path, current: str | None) -> None:
    text = path.read_text()
    existing = re.compile(rf"([ \t]*){re.escape(START)}.*?{re.escape(END)}", re.S)
    m = existing.search(text)
    if m:
        old = m.group(0)
        href = re.search(r'class="nav-item__link"', old) and re.search(r'<a href="([^"]+)" class="nav-item__link">([^<]+)</a>', old)
        new = block(m.group(1), href.group(1), href.group(2), current)
        text = text.replace(old, new)
    else:
        link = re.compile(r'([ \t]*)<a href="(/?#work)">([^<]+)</a>')
        m = link.search(text)
        if not m:
            print("sin enlace de WORK:", path)
            return
        text = text[: m.start()] + block(m.group(1), m.group(2), m.group(3), current) + text[m.end():]
    path.write_text(text)
    print("ok", path.relative_to(ROOT))


process(ROOT / "index.html", None)
for slug, _ in PROJECTS:
    process(ROOT / "work" / slug / "index.html", slug)
