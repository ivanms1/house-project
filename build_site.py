"""Builds index.html from the plan data of each house. Run: python3 build_site.py"""
import html, json, re, subprocess, sys
from pathlib import Path

import spanish

ROOT = Path(__file__).resolve().parent
ELEVATIONS = [("el_west", "Fachada oeste"), ("el_north", "Fachada norte"), ("el_east", "Fachada este"), ("el_south", "Fachada sur"),
              ("sec_long", "Corte A, mirando al norte"), ("sec_cross", "Corte B, mirando al este")]
HOUSES = [
    dict(id="two-floor", name="Dos pisos", bathrooms=4,
         text="Toda la casa está en dos pisos, elevada sobre pilares bajos.",
         levels=[("main", "Piso principal", "Living, comedor y cocina en un solo espacio abierto. La sala de oficina y juegos tiene su propia puerta a la terraza. Completan el piso un dormitorio de visitas, un baño y la lavandería."),
                 ("upper", "Piso superior", "El dormitorio principal, con baño en suite, se abre a un balcón techado. Otros tres dormitorios comparten dos baños y un altillo de estudio.")],
         views=[("southwest", "Desde el suroeste"), ("entry", "Puerta de entrada"), ("deck", "Terraza oeste"), ("living", "Living y estufa"), ("kitchen", "Cocina y comedor"),
                ("office", "Oficina y sala de juegos"), ("bedroom", "Dormitorio principal"), ("bedroom3", "Dormitorio 3"), ("loft", "Altillo de estudio")],
         aim=[6.4, 1.6, -5.7], cams=dict(west=[-27, 4, -15], east=[34, 7, -18], north=[-3, 8, -38], top=[-17, 44, 15]), cut=dict(upper=27, main=24)),
    dict(id="with-studio", name="Con estudio abajo", bathrooms=4,
         text="Dos pisos sobre pilares altos, con un estudio debajo.",
         levels=[("lower", "Nivel del estudio", "Oficina y sala de juegos bajo la casa, con su propio baño con ducha. Se abre hacia el oeste y recibe luz natural."),
                 ("main", "Piso principal", "Living, comedor y cocina en un solo espacio abierto. El dormitorio de visitas, la lavandería y un baño están del lado de la entrada."),
                 ("upper", "Piso superior", "El dormitorio principal, con baño en suite, se abre a un balcón techado. Otros tres dormitorios comparten un baño y un rincón de lectura.")],
         views=[("southwest", "Desde el suroeste"), ("entry", "Puerta de entrada"), ("deck", "Terraza oeste"), ("living", "Living y estufa"), ("kitchen", "Cocina y comedor"),
                ("studio", "Estudio"), ("bedroom", "Dormitorio principal"), ("bedroom3", "Dormitorio 3")],
         aim=[5.4, 1.4, -5.3], cams=dict(west=[-24, 3.5, -13], east=[29, 6, -17], north=[-3, 7, -33], top=[-16, 40, 14]), cut=dict(upper=23, main=20, lower=15)),
]
DRAW = """
import json, draw, plan
levels, elevations = json.loads(input())
print(json.dumps(dict(area=sum(plan.GROSS.values()), plans={l: draw.plan(l) for l in levels}, elevations={e: draw.elev(e) for e in elevations})))
"""


def drawings(house):
    """Each house has its own plan.py and draw.py, so they run in separate processes."""
    request = json.dumps([[l[0] for l in house["levels"]], [e[0] for e in ELEVATIONS]])
    run = subprocess.run([sys.executable, "-B", "-c", DRAW], input=request, capture_output=True, text=True, cwd=ROOT / "houses" / house["id"] / "src")
    if run.returncode:
        raise SystemExit(f"Drawing {house['id']} failed:\n{run.stderr}")
    return json.loads(run.stdout)


def figure(src, caption):
    return f'<figure><img loading="lazy" src="{src}" alt="{html.escape(caption)}"><figcaption>{html.escape(caption)}</figcaption></figure>'


def section(house, first):
    data, base = drawings(house), f"houses/{house['id']}/img/"
    svg = lambda s: re.sub(r'style="width:[\d.]+mm"', "", s).replace("../renders/", base).replace('.png"', '.webp"')
    paper = lambda s, name: f'<div class="paper">{spanish.drawing(svg(s), html.escape(name))}<button class="big" aria-label="Ampliar: {html.escape(name)}">Ampliar</button></div>'
    floors = "".join(
        f'<article><div><h3>{title}</h3><p>{text}</p><img loading="lazy" src="{base}doll_{level}.jpg" alt="Vista interior, {title.lower()}"></div>{paper(data["plans"][level], "Plano, " + title.lower())}</article>'
        for level, title, text in house["levels"])
    sides = "".join(f'<figure>{paper(data["elevations"][key], caption)}<figcaption>{caption}</figcaption></figure>' for key, caption in ELEVATIONS)
    views = "".join(figure(f"{base}{name}.jpg", caption) for name, caption in house["views"])
    facts = "".join(f"<div><dt>{label}</dt><dd>{value}</dd></div>" for label, value in
                    ((f"construidos, {len(house['levels'])} niveles", f"{data['area']:.0f} m²"), ("dormitorios, uno de visitas", 5), ("baños", house["bathrooms"])))
    return f'''<div data-house="{house["id"]}"{"" if first else " hidden"}>
<section class="w intro"><p>{house["text"]}</p><dl>{facts}</dl></section>
<section class="w"><h2>Plantas</h2>{floors}</section>
<section class="w"><h2>Fachadas y cortes</h2><div class="g">{sides}</div></section>
<section class="w"><h2>Por dentro y por fuera</h2><div class="g">{views}</div></section></div>'''


def main():
    config = {h["id"]: dict(aim=h["aim"], cams=h["cams"], cut=h["cut"], levels=[[l[0], l[1]] for l in reversed(h["levels"])]) for h in HOUSES}
    tabs = "".join(f'<button data-h="{h["id"]}" aria-pressed="{"false" if i else "true"}">{h["name"]}</button>' for i, h in enumerate(HOUSES))
    page = (ROOT / "template.html").read_text().replace("{{TABS}}", tabs).replace("{{CONFIG}}", json.dumps(config))
    page = page.replace("{{HOUSES}}", "".join(section(h, i == 0) for i, h in enumerate(HOUSES)))
    (ROOT / "index.html").write_text(page)
    print("index.html written")


if __name__ == "__main__":
    main()
