"""Spanish text for the labels that plan.py and draw.py write into the drawings."""
import re

LABELS = {
    "Balcony": "Balcón", "Bathroom": "Baño", "Bedroom 2": "Dormitorio 2", "Bedroom 3": "Dormitorio 3", "Bedroom 4": "Dormitorio 4",
    "Closet": "Clóset", "En suite": "Baño en suite", "Entry hall": "Recibidor", "Family bathroom": "Baño familiar",
    "Guest / play room": "Visitas / juegos", "Guest room": "Visitas", "Hillside: crawl space": "Ladera: espacio bajo el piso",
    "Kitchen + dining": "Cocina y comedor", "Laundry": "Lavandería", "Living": "Living", "Main bedroom": "Dormitorio principal",
    "North deck": "Terraza norte", "Office + gaming": "Oficina y juegos", "Pantry + laundry": "Despensa y lavado",
    "Paved terrace under the deck": "Patio pavimentado bajo la terraza", "Porch": "Porche", "Reading nook": "Rincón de lectura",
    "Server + storage": "Servidor y bodega", "Shower room": "Baño", "Storage": "Bodega", "Studio: office + gaming": "Estudio: oficina y juegos",
    "Study loft": "Altillo de estudio", "Surf + bike bay (open)": "Tablas y bicicletas (abierto)", "Walk-in closet": "Vestidor",
    "West deck": "Terraza oeste", "down": "baja", "up": "sube", "down to garden": "baja al jardín", "flue": "cañón",
    "roof edge above": "borde del techo", "stove": "estufa",
}
LEVELS = {"Main": "Principal", "Upper": "Superior", "Lower": "Inferior", "Ridge": "Cumbrera"}
UNCHANGED = re.compile(r"[NAB]|\d+ m|[\d.]+( m²)?")


def label(text):
    """Translate one label. An unknown label stops the build, so no English slips through."""
    if text in LABELS:
        return LABELS[text]
    name, _, height = text.partition(" ")
    if name in LEVELS and re.fullmatch(r"[±+−-][\d.]+", height):
        return f"{LEVELS[name]} {height.replace('.', ',')}"
    if UNCHANGED.fullmatch(text):
        return text.replace(".", ",")
    raise SystemExit(f"No Spanish text for the drawing label {text!r}. Add it to spanish.py.")


def drawing(svg, name):
    """Translate every label in an SVG and give it a Spanish accessible name."""
    svg = re.sub(r"(<text[^>]*>)([^<]*)", lambda m: m[1] + label(m[2]), svg)
    return re.sub(r'aria-label="[^"]*"', f'aria-label="{name}"', svg, count=1)
