"""Geometry accumulator: everything is stored per (group, material) and turned into one mesh each."""
import bpy, math
from collections import defaultdict
from mathutils import Vector
B = defaultdict(lambda: ([], [], []))  # verts, faces, uvs

def face(g, m, pts, uv=None):
    v, f, u = B[(g, m)]
    i = len(v); v.extend(tuple(p) for p in pts); f.append(tuple(range(i, i+len(pts))))
    if uv is None:
        a, b, c = Vector(pts[0]), Vector(pts[1]), Vector(pts[2])
        n = (b-a).cross(c-a)
        if n.length == 0: n = Vector((0,0,1))
        n.normalize()
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        if az > .5: uv = [(p[0], p[1]) for p in pts]
        elif ax > ay: uv = [(p[1], p[2]) for p in pts]
        else: uv = [(p[0], p[2]) for p in pts]
    u.extend(uv)

def hexa(g, m, b, t):
    """b,t: 4 bottom / 4 top points, counter-clockwise from above."""
    face(g, m, b[::-1]); face(g, m, t)
    for i in range(4):
        j = (i+1) % 4; face(g, m, [b[i], b[j], t[j], t[i]])

def box(g, m, x0, y0, z0, x1, y1, z1):
    if x1 < x0: x0, x1 = x1, x0
    if y1 < y0: y0, y1 = y1, y0
    q = [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    hexa(g, m, [(*p, z0) for p in q], [(*p, z1) for p in q])

def beam(g, m, a, b, w=.14, h=None):
    """Rectangular bar between two points."""
    h = h or w; a, b = Vector(a), Vector(b); d = (b-a).normalized()
    s = d.cross(Vector((0,0,1)))
    if s.length < 1e-4: s = Vector((1,0,0))
    s.normalize(); u = s.cross(d); s = s*w/2; u = u*h/2
    q = [-s-u, s-u, s+u, -s+u]
    p0 = [a+k for k in q]; p1 = [b+k for k in q]
    face(g, m, p0); face(g, m, p1[::-1])
    for i in range(4):
        j = (i+1) % 4; face(g, m, [p0[j], p0[i], p1[i], p1[j]])

def cyl(g, m, x, y, z0, z1, r, r1=None, n=20):
    r1 = r if r1 is None else r1
    c = [(math.cos(2*math.pi*i/n), math.sin(2*math.pi*i/n)) for i in range(n)]
    b = [(x+a*r, y+s*r, z0) for a, s in c]; t = [(x+a*r1, y+s*r1, z1) for a, s in c]
    face(g, m, b[::-1]); face(g, m, t)
    for i in range(n):
        j = (i+1) % n; face(g, m, [b[i], b[j], t[j], t[i]])

def flush(mats):
    out = {}
    for (g, m), (v, f, u) in B.items():
        me = bpy.data.meshes.new(f"{g}__{m}"); me.from_pydata(v, [], f)
        l = me.uv_layers.new(name="UVMap")
        for i, uv in enumerate(u): l.data[i].uv = uv
        me.materials.append(mats[m]); me.update()
        o = bpy.data.objects.new(f"{g}__{m}", me)
        col = bpy.data.collections.get(g)
        if not col:
            col = bpy.data.collections.new(g); bpy.context.scene.collection.children.link(col)
        col.objects.link(o); out[(g, m)] = o
    return out
