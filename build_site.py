"""Builds index.html from the plan data of each house. Run: python3 build_site.py"""
import html, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ELEVATIONS = [("el_west", "West"), ("el_north", "North"), ("el_east", "East"), ("el_south", "South"),
              ("sec_long", "Section A, looking north"), ("sec_cross", "Section B, looking east")]
HOUSES = [
    dict(id="two-floor", name="Two floors", bathrooms=4,
         text="The whole house sits on two floors, lifted on short pillars.",
         levels=[("main", "Main floor", "One open room for living, dining and cooking. The office and gaming room has its own door to the deck. A guest room, bathroom and laundry complete the floor."),
                 ("upper", "Upper floor", "The main suite opens to a covered balcony. Three more bedrooms share two bathrooms and a study loft.")],
         views=[("southwest", "From the south-west"), ("entry", "Front door"), ("deck", "West deck"), ("living", "Living room and stove"), ("kitchen", "Kitchen and dining"),
                ("office", "Office and gaming room"), ("bedroom", "Main bedroom"), ("bedroom3", "Bedroom 3"), ("loft", "Study loft")],
         aim=[6.4, 1.6, -5.7], cams=dict(west=[-27, 4, -15], east=[34, 7, -18], north=[-3, 8, -38], top=[-17, 44, 15]), cut=dict(upper=27, main=24)),
    dict(id="with-studio", name="With lower studio", bathrooms=4,
         text="Two floors on tall pillars, with a studio tucked underneath.",
         levels=[("lower", "Studio level", "Office and gaming under the house, with its own shower room. It opens west to daylight."),
                 ("main", "Main floor", "One open room for living, dining and cooking. A guest room, laundry and bathroom sit on the entry side."),
                 ("upper", "Upper floor", "The main suite opens to a covered balcony. Three more bedrooms share a bathroom and a reading nook.")],
         views=[("southwest", "From the south-west"), ("entry", "Front door"), ("deck", "West deck"), ("living", "Living room and stove"), ("kitchen", "Kitchen and dining"),
                ("studio", "Studio"), ("bedroom", "Main bedroom"), ("bedroom3", "Bedroom 3")],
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
    paper = lambda s, name: f'<div class="paper">{svg(s)}<button class="big" aria-label="Enlarge {html.escape(name)}">Enlarge</button></div>'
    floors = "".join(
        f'<article><div><h3>{title}</h3><p>{text}</p><img loading="lazy" src="{base}doll_{level}.jpg" alt="Cutaway view, {title.lower()}"></div>{paper(data["plans"][level], title + " plan")}</article>'
        for level, title, text in house["levels"])
    sides = "".join(f'<figure>{paper(data["elevations"][key], caption)}<figcaption>{caption}</figcaption></figure>' for key, caption in ELEVATIONS)
    views = "".join(figure(f"{base}{name}.jpg", caption) for name, caption in house["views"])
    facts = "".join(f"<div><dt>{label}</dt><dd>{value}</dd></div>" for label, value in
                    ((f"enclosed, {len(house['levels'])} levels", f"{data['area']:.0f} m²"), ("bedrooms, one for guests", 5), ("bathrooms", house["bathrooms"])))
    return f'''<div data-house="{house["id"]}"{"" if first else " hidden"}>
<section class="w intro"><p>{house["text"]}</p><dl>{facts}</dl></section>
<section class="w"><h2>Floor plans</h2>{floors}</section>
<section class="w"><h2>Elevations and sections</h2><div class="g">{sides}</div></section>
<section class="w"><h2>Inside and out</h2><div class="g">{views}</div></section></div>'''


def main():
    config = {h["id"]: dict(aim=h["aim"], cams=h["cams"], cut=h["cut"], levels=[[l[0], l[1]] for l in reversed(h["levels"])]) for h in HOUSES}
    tabs = "".join(f'<button data-h="{h["id"]}" aria-pressed="{"false" if i else "true"}">{h["name"]}</button>' for i, h in enumerate(HOUSES))
    page = (ROOT / "template.html").read_text().replace("{{TABS}}", tabs).replace("{{CONFIG}}", json.dumps(config))
    page = page.replace("{{HOUSES}}", "".join(section(h, i == 0) for i, h in enumerate(HOUSES)))
    (ROOT / "index.html").write_text(page)
    print("index.html written")


if __name__ == "__main__":
    main()
