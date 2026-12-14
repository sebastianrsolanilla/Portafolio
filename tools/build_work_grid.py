#!/usr/bin/env python3
"""Genera la sección MY WORK de la home como rejillas por categoría.

Para añadir o reordenar proyectos, edita CATEGORIES y ejecuta:
    python3 tools/build_work_grid.py
La descripción de cada tarjeta se toma del <meta name="description"> de su
página en work/<slug>/index.html.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
MANIFEST = json.loads((ROOT / "images/optimized/manifest.json").read_text())
SIZES = {v["src"]: (v["width"], v["height"]) for e in MANIFEST["entries"] for v in e.get("variants", [])}

# (id, título, subtítulo, proyectos)
# proyecto: (slug, nombre, disciplina, años o "", portada)
CATEGORIES = [
    ("web-design", "Web Design", "UX/UI, e-commerce and web experiences.", [
        ("be-your-packer", "Be Your Packer", "E-commerce · UX/UI", "’24–’25", "/images/optimized/be-your-packer-5-web-design-cover-1280.webp"),
        ("donuts", "Donuts", "Web design", "’23", "/images/optimized/donuts/10_donuts_web_design_portada-1280.webp"),
        ("luxenter", "Luxenter", "Web design · E-commerce", "’23", "/images/optimized/luxenter/luxenter-cover-1280.webp"),
    ]),
    ("product-design", "Product Design", "Physical products, from research to prototype.", [
        ("suss", "SÜSS", "Product design", "", "/images/optimized/suss/20_suss_product_design_portada-1280.webp"),
        ("ciento-dieciocho", "Ciento Dieciocho", "Product design", "", "/images/optimized/ciento-dieciocho/21_118_product_design_portada-1280.webp"),
        ("keo", "KEO", "Product design", "", "/images/optimized/keo/20_keo_product_design-1280.webp"),
    ]),
    ("social-media", "Social Media", "Visual communication and content for brands.", [
        ("mi-espacio-cero", "Mi Espacio Cero", "Social media · Visual design", "’21–’25", "/images/optimized/mi-espacio-cero/2_mi_espacio_cero_social_media-1280.webp"),
    ]),
    ("3d-render", "3D Render", "Interior visualisation and rendering.", [
        ("bathroom-3d", "Bathroom", "3D render", "", "/images/optimized/bathroom-3d/2_bathroom_3d_render-1280.webp"),
        ("bedroom-3d", "Bedroom", "3D render", "", "/images/optimized/bedroom-3d/1_bedroom_3d_render-1280.webp"),
        ("kitchen-3d", "Kitchen", "3D render", "", "/images/optimized/kitchen-3d/1_kitchen_3d_render-1280.webp"),
    ]),
]

START, END = "<!-- work-grid:start -->", "<!-- work-grid:end -->"


def description(slug: str, name: str) -> str:
    page = (ROOT / "work" / slug / "index.html").read_text()
    m = re.search(r'<meta name="description" content="([^"]*)"', page)
    text = html.unescape(m.group(1)) if m else ""
    # "Luxenter — creating digital…" -> "Creating digital…"
    text = re.sub(rf"^{re.escape(name)}\s*[—-]\s*", "", text, flags=re.I)
    text = re.sub(r"^[^—]{0,40}—\s*", "", text) if "—" in text[:45] else text
    return text[:1].upper() + text[1:]


def card(slug, name, discipline, years, cover, lazy) -> str:
    w, h = SIZES.get(cover, (1280, 800))
    meta = discipline + (f" · {years}" if years else "")
    desc = html.escape(description(slug, name))
    loading = 'loading="lazy" ' if lazy else ""
    return f"""            <li class="work-card">
              <a class="work-card__link" href="/work/{slug}/">
                <span class="work-card__media"><img src="{cover}" alt="" width="{w}" height="{h}" {loading}decoding="async" /></span>
                <span class="work-card__body">
                  <span class="work-card__meta">{html.escape(meta)}</span>
                  <span class="work-card__title">{html.escape(name)}</span>
                  <span class="work-card__desc">{desc}</span>
                  <span class="work-card__cta">View case<span class="work-card__arrow" aria-hidden="true">→</span></span>
                </span>
              </a>
            </li>"""


def build() -> str:
    total = sum(len(c[3]) for c in CATEGORIES)
    filters = "\n".join(
        f'            <a href="#work-{cid}">{title}<sup>{len(projects):02d}</sup></a>'
        for cid, title, _, projects in CATEGORIES
    )
    blocks = []
    first = True
    for cid, title, subtitle, projects in CATEGORIES:
        cards = "\n".join(card(*p, lazy=not first) for p in projects)
        first = False
        n = len(projects)
        blocks.append(f"""        <section class="work-category work-category--{cid}" id="work-{cid}" aria-labelledby="work-{cid}-title">
          <header class="work-category__head">
            <h3 class="work-category__title" id="work-{cid}-title">{title}</h3>
            <p class="work-category__subtitle">{subtitle}</p>
            <p class="work-category__count">{n:02d} {'project' if n == 1 else 'projects'}</p>
          </header>
          <ul class="work-grid work-grid--{min(n, 3)}" role="list">
{cards}
          </ul>
        </section>""")
    return f"""{START}
      <section class="work-grid-section" id="work" aria-labelledby="work-title">
        <header class="work-grid__head">
          <p class="work-grid__kicker">Selected projects · {total:02d}</p>
          <h2 id="work-title"><span aria-hidden="true">[</span>MY WORK<span aria-hidden="true">]</span></h2>
          <p class="work-grid__intro">Digital products, e-commerce, physical products and visual design, grouped by discipline.</p>
          <nav class="work-grid__filters" aria-label="Project categories">
{filters}
          </nav>
        </header>
{chr(10).join(blocks)}
      </section>
      {END}"""


def main() -> None:
    text = INDEX.read_text()
    new = build()
    if START in text:
        text = re.sub(rf"{re.escape(START)}.*?{re.escape(END)}", lambda m: new, text, flags=re.S)
    else:
        m = re.search(r'      <section class="projects-section" id="work".*?\n      </section>', text, re.S)
        if not m:
            raise SystemExit("No encuentro la sección #work")
        text = text[: m.start()] + "      " + new + text[m.end():]
    INDEX.write_text(text)
    print("MY WORK regenerada")


if __name__ == "__main__":
    main()
