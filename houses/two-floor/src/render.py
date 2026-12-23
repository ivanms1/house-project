"""blender -b house.blend -P render.py -- name[,name] samples scale"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
H = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[sys.argv.index("--")+1:]
names, spp, sc = a[0].split(","), int(a[1]), float(a[2])
S = bpy.context.scene; S.render.engine = "CYCLES"
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "METAL"; pr.get_devices()
for d in pr.devices: d.use = d.type == "METAL"
S.cycles.device = "GPU"; S.cycles.samples = spp; S.cycles.use_denoising = True; S.cycles.max_bounces = 8; S.cycles.transparent_max_bounces = 16
S.view_settings.view_transform = "AgX"
# name: (camera, target, lens, sun azimuth from +y clockwise, sun elevation, exposure, hidden groups, look)
V = {
 "hero":     ((-20,17,.7),(3.2,5.2,3.3),30,300,24,0,"", "Medium High Contrast"),
 "southwest":((-16,-14.5,.6),(4.6,4.6,2.6),29,285,20,.2,"", "Medium High Contrast"),
 "entry":    ((32,14.5,1.7),(9.5,5.7,3.7),29,40,38,0,"", "Medium High Contrast"),
 "aerial":   ((-40,42,33),(2,4,-1),34,310,38,0,"", "Medium High Contrast"),
 "yard":     ((-27,27,3.2),(3,9,.8),27,300,30,0,"", "Medium High Contrast"),
 "deck":     ((-2.9,13.2,1.55),(-1.4,2,1.1),20,300,24,.3,"", "Medium High Contrast"),
 "living":   ((.45,5.0,1.6),(6.0,9.2,1.05),18,300,28,.8,"", "None"),
 "kitchen":  ((.6,10.4,1.65),(4.4,1.4,.95),19,300,28,.8,"", "None"),
 "office":   ((13.9,10.8,1.65),(7.2,8.6,.95),18,300,28,.9,"", "None"),
 "bedroom":  ((4.8,4.2,4.55),(1.1,9.0,3.9),18,300,28,1.0,"", "None"),
 "bedroom3":     ((10.4,7.7,4.5),(13.4,10.8,3.7),18,20,40,1.0,"", "None"),
 "loft":     ((10.25,7.05,4.5),(13.4,4.5,3.75),18,60,30,1.0,"", "None"),
 "doll_main":((-4.5,-11,17.5),(5.9,5.6,-.4),26,300,55,-.1,"upper,roof","None"),
 "doll_upper":((1.0,-9.5,28),(6.3,5.6,2.6),30,300,55,-.1,"roof","None"),
}
# orthographic drawings: (direction from, centre, scale, clip)
O = {"el_west":((-1,0),(5.6,2.9)),"el_east":((1,0),(5.6,2.9)),"el_north":((0,1),(6.8,2.9)),"el_south":((0,-1),(6.8,2.9)),
     "sec_long":((0,-1),(6.8,2.9)),"sec_cross":((-1,0),(5.6,2.9)),"roofplan":(None,(5.4,5.3))}
def sky(az, el, strength=1):
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; t = w.node_tree
    n = t.nodes.new("ShaderNodeTexSky"); n.sky_type = "MULTIPLE_SCATTERING"; n.sun_elevation = math.radians(el); n.sun_rotation = math.radians(az); n.sun_intensity = .6 if el > 0 else 0
    n.sun_size = math.radians(1.2); n.aerosol_density = 1.4
    bg = t.nodes["Background"]; bg.inputs[1].default_value = .22*strength; t.links.new(n.outputs[0], bg.inputs[0])
def hide(gs, on=True):
    for c in S.collection.children: c.hide_render = c.name in gs
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(cam); S.camera = cam
def light(x, y, z, e, s=1.2):
    l = bpy.data.lights.new("f", "AREA"); l.energy = e; l.size = s; l.color = (1,.78,.55); o = bpy.data.objects.new("f", l); S.collection.objects.link(o); o.location = (x,y,z)
for x, y, z, e in ((3,9,2.5,70),(3,2.4,2.5,60),(11.8,5.4,2.5,30),(9.5,9.3,2.5,60),(8.4,1.8,2.5,25),(2.8,7,6.6,50),(12.2,9.2,5.4,22),(7.5,9.4,5.4,22),(6.5,2,5.3,20),(10,2,5.3,20),(11.8,5.5,6.3,30),(-1.6,5.7,2.5,18)):
    light(x, y, z, e)
import plan as P_
def rooms():
    for r in P_.ROOMS: light((r[2]+r[4])/2,(r[3]+r[5])/2,P_.Z[r[0]]+2.45,22+2*P_.area(r),.8)
    light(7.6,4.9,5.4,30); light(7.8,6.7,2.5,15)
if any(n[:3] in ("sec",) for n in names): rooms()
S.render.resolution_x, S.render.resolution_y = 1920, 1080; S.render.resolution_percentage = int(100*sc); S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 92
for n in names:
    ext = "jpg"
    if n in V:
        c, t, lens, az, el, ex, hd, look = V[n]; hide(hd.split(","))
        cam.data.type = "PERSP"; cam.data.lens = lens; cam.location = c; cam.rotation_euler = (Vector(t)-Vector(c)).to_track_quat("-Z","Y").to_euler(); cam.data.clip_start = .05; cam.data.clip_end = 8000
        sky(az, el); S.view_settings.exposure = ex
        try: S.view_settings.look = "AgX - "+look if look != "None" else "None"
        except Exception as e: print("look", e)
    else:
        d, c = O[n]; cam.data.type = "ORTHO"; cam.data.ortho_scale = 24; cam.data.clip_end = 300
        far = 60
        hide(["plants","tufts","land","site"]); S.render.resolution_x, S.render.resolution_y = 2400, 1500
        if d is None: cam.location = (c[0],c[1],60); cam.rotation_euler = (0,0,0); cam.data.clip_start = 1
        else:
            cam.location = (d[0]*far+(0 if d[0] else c[0]), d[1]*far+(0 if d[1] else c[0]), c[1]) if d[1] else (d[0]*far, c[0], c[1])
            tgt = Vector((-d[0],-d[1],0)); cam.rotation_euler = tgt.to_track_quat("-Z","Y").to_euler()
            cut = {"sec_long": far+P_.CUT_A, "sec_cross": far+P_.CUT_B}.get(n); cam.data.clip_start = cut or 1
        w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1,1,1,1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
        S.render.film_transparent = True; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"; S.view_settings.view_transform = "Standard"; S.view_settings.exposure = -.1; ext = "png"
    S.render.filepath = os.path.join(H, "..", "renders", f"{n}.{ext}"); bpy.ops.render.render(write_still=True); print("DONE", n)
