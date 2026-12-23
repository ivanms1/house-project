# House models

Two timber house designs with interactive 3D models, floor plans, elevations and renders.

![Timber house on short pillars](houses/two-floor/img/hero.jpg)

| Folder | Design |
|---|---|
| `houses/two-floor` | Two floors on short pillars |
| `houses/with-studio` | Two floors on tall pillars, with a studio underneath |

## View

```
python3 -m http.server 8000 --bind 127.0.0.1
```

Then open http://localhost:8000. The page loads three.js and its font from the internet.

## Change a house

The page is in Spanish: its text is in `template.html` and `build_site.py`, and the drawing labels are in `spanish.py`.

Walls, rooms and furniture are in each house's `src/plan.py`. With Blender installed:

```
cd houses/two-floor/src
blender -b -P build.py                                         # makes house.blend
blender -b ../house.blend -P export_glb.py                     # makes house.glb
blender -b ../house.blend -P render.py -- hero,living 80 1     # images, saved in renders/
```

Copy new images into the house's `img` folder (elevations and sections as `.webp`), then run `python3 build_site.py` from the top folder to rebuild `index.html`.

These are concept designs, not construction drawings.
