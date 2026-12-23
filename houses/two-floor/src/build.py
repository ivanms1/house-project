import bpy, sys, os, math, random
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import plan as P, geo as G, mats
from geo import box, beam, cyl, hexa, face
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
L, W, Z = P.L, P.W, P.Z

# ---------- walls ----------
def top_fn(w):
    lv, z = w["level"], Z[w["level"]]
    if w["kind"] == "guard": return (lambda s: z+1.0), []
    if lv != "upper": return (lambda s: z+P.CLEAR), []
    if w["axis"] == "y": return (lambda y: z+P.roof_under(y)), [W/2]
    base = z+P.roof_under(max(0, w["c"]-w["t"]/2) if w["c"] < W/2 else min(W, w["c"]+w["t"]/2))
    side = {"ext_hi": "N", "ext_lo": "S"}.get(w["kind"])
    ds = [c for s, c in P.DORMERS if s == side]
    def f(x):
        for c in ds:
            if abs(x-c) <= P.D_HALF: return z+P.D_EAVE+P.D_SLOPE*(P.D_HALF-abs(x-c))
        return base
    return f, [k for c in ds for k in (c-P.D_HALF-1e-4, c-P.D_HALF, c, c+P.D_HALF, c+P.D_HALF+1e-4)]

def slab(g, m, axis, c0, c1, s0, s1, z0, t0, t1):
    if min(t0, t1) - z0 < 1e-3 and max(t0, t1) - z0 < 1e-3: return
    q = [(s0,c0),(s1,c0),(s1,c1),(s0,c1)] if axis == "x" else [(c0,s0),(c1,s0),(c1,s1),(c0,s1)]
    tt = [t0,t1,t1,t0] if axis == "x" else [t0,t0,t1,t1]
    hexa(g, m, [(*p, z0) for p in q], [(*p, t) for p, t in zip(q, tt)])

def abox(g, m, axis, c0, c1, s0, s1, z0, z1):
    box(g, m, *((s0,c0,z0,s1,c1,z1) if axis == "x" else (c0,s0,z0,c1,s1,z1)))

def layers(w):
    c, h = w["c"], w["t"]/2
    if w["kind"] == "conc": return [("conc", c-h, c+h)]
    if w["kind"] == "ext_lo": return [("siding", c-h, c-h+.06), ("white", c-h+.06, c+h)]
    if w["kind"] == "ext_hi": return [("siding", c+h-.06, c+h), ("white", c-h, c+h-.06)]
    return [("white", c-h, c+h)]

for w in P.WALLS:
    g, z, ax = w["level"], Z[w["level"]], w["axis"]
    f, br = top_fn(w)
    cuts = sorted({w["a"], w["b"], *[k for k in br if w["a"] < k < w["b"]], *[k for o in w["ops"] for k in o[:2]]})
    for s0, s1 in zip(cuts, cuts[1:]):
        if s1-s0 < 5e-4: continue
        mid = (s0+s1)/2; e = 2e-5
        hs = sorted((o[2], o[3]) for o in w["ops"] if o[0] < mid < o[1])
        for m, c0, c1 in layers(w):
            zz = z
            for lo, hi in hs:
                if lo > 0: slab(g, m, ax, c0, c1, s0, s1, zz, z+lo, z+lo)
                zz = z+hi
            slab(g, m, ax, c0, c1, s0, s1, zz, f(s0+e), f(s1-e))
    for a0, a1, lo, hi, ty in w["ops"]:
        c, h = w["c"], w["t"]/2; z0, z1 = z+lo, z+hi; k = .05
        if ty == "door":
            abox(g, "timber", ax, c-.02, c+.02, a0, a1, z0, z1-.01); continue
        if ty == "entry":
            abox(g, "green", ax, c-.03, c+.03, a0, a1, z0, z1); continue
        for s in ((a0,a0+k),(a1-k,a1)): abox(g, "steel", ax, c-h-.02, c+h+.02, *s, z0, z1)
        for q in ((z0,z0+k),(z1-k,z1)): abox(g, "steel", ax, c-h-.02, c+h+.02, a0, a1, *q)
        n = max(1, round((a1-a0)/(1.05 if ty == "slider" else .75)))
        for i in range(1, n):
            s = a0+(a1-a0)*i/n; abox(g, "steel", ax, c-.03, c+.03, s-.025, s+.025, z0, z1)
        abox(g, "glass", ax, c-.006, c+.006, a0+k, a1-k, z0+k, z1-k)
        if w["kind"] != "int":  # exterior timber casing
            o0, o1 = (c-h-.035, c-h) if w["kind"] == "ext_lo" else (c+h, c+h+.035)
            for s0, s1, q0, q1 in ((a0-.1,a0,z0,z1+.1),(a1,a1+.1,z0,z1+.1),(a0,a1,z1,z1+.1)):
                abox(g, "timber", ax, o0, o1, s0, s1, q0, q1)

# ---------- floors with stair openings ----------
S = P.STAIR
def floor(g, z, x0, y0, x1, y1, fin, hole=None, under="white", th=.3):
    parts = [(x0,y0,x1,y1)] if not hole else [(x0,y0,x1,hole[1]),(x0,hole[3],x1,y1),(x0,hole[1],hole[0],hole[3]),(hole[2],hole[1],x1,hole[3])]
    for a, b, c, d in parts:
        box(g, fin, a, b, z-.03, c, d, z); box(g, under, a, b, z-th, c, d, z-.03)
hole = (S["x0"], S["yA"][0], S["x1"], S["yB"][1])
floor("main", 0, 0, 0, L, W, "oak", None, "timber"); floor("upper", 2.9, 0, 0, L, W, "oak", hole)
for r in P.ROOMS:  # tiled wet rooms
    if any(k in r[1].lower() for k in ("bath", "suite", "shower", "laundry")):
        box(r[0], "tile", r[2], r[3], Z[r[0]], r[4], r[5], Z[r[0]]+.012)

def stairs(g, z):
    r = 2.9/S["n"]; t = S["tread"]
    for i in range(1, 9): box(g, "oak", S["x0"]+(i-1)*t, S["yA"][0], z+i*r-.05, S["x0"]+i*t+.03, S["yA"][1], z+i*r)
    xl = S["x0"]+8*t; box(g, "oak", xl, S["yA"][0], z+9*r-.08, S["x1"], S["yB"][1], z+9*r)
    for i in range(1, 8): box(g, "oak", xl-i*t-.03, S["yB"][0], z+(9+i)*r-.05, xl-(i-1)*t, S["yB"][1], z+(9+i)*r)
    beam(g, "steel", (S["x0"], S["yA"][1], z), (xl, S["yA"][1], z+8*r), .06, .25)
    beam(g, "steel", (xl, S["yB"][0]+.05, z+9*r), (S["x0"]+.27, S["yB"][0]+.05, z+17*r), .06, .25)
stairs("main", 0)

box("main", "white", 8.28, 3.85, 0, 8.35, 6.05, 1.3)   # back of the storage cupboard, under the stair landing
# ---------- railings ----------
def rail(g, pts, h=1.05, m="timber"):
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b); n = max(1, round(d/1.6))
        lerp = lambda t: [a[i]+(b[i]-a[i])*t for i in range(3)]
        for i in range(n+1):
            p = lerp(i/n); box(g, m, p[0]-.045, p[1]-.045, p[2]-.2, p[0]+.045, p[1]+.045, p[2]+h)
        up = lambda p, k: (p[0], p[1], p[2]+k)
        beam(g, m, up(a, h), up(b, h), .13, .05); beam(g, m, up(a, .12), up(b, .12), .05, .07)
        k = int(d/.12)
        for i in range(1, k):
            p = lerp(i/k); box(g, m, p[0]-.016, p[1]-.016, p[2]+.12, p[0]+.016, p[1]+.016, p[2]+h)


# ---------- decks + piers ----------
for x0, y0, x1, y1 in P.DECK:
    box("deck", "deck", x0, y0, -.09, x1, y1, -.04); box("deck", "timber", x0+.05, y0+.05, -.3, x1, y1-.05, -.09)
DX, DY = P.DECK[0][0], P.DECK[0][3]
rail("deck", [(DX+1.45,.05,-.04),(-.05,.05,-.04)])
rail("deck", [(DX+.05,.05,-.04),(DX+.05,DY-.05,-.04),(L-.05,DY-.05,-.04)])
def pier(x, y, z1): cyl("deck", "conc", x, y, P.ground(x,y)-.2, z1, .17); cyl("deck", "conc", x, y, P.ground(x,y)-.2, P.ground(x,y)+.1, .3)
for y in (.35, 3.5, 6.8, 10.1, DY-.3): pier(DX+.25, y, -.5)
box("deck", "timber", DX+.15, .1, -.5, DX+.35, DY-.1, -.3)
for x in (0, 3.6, 7.2, 10.8, L-.3): pier(x, DY-.3, -.5)
box("deck", "timber", DX+.3, DY-.4, -.5, L-.1, DY-.2, -.3)
for y in (.25, 3.9, 7.4, W-.25):          # pillars and beams under the house
    for x in (.25, 3.7, 7.2, 10.8, L-.25): pier(x, y, -.55)
    box("deck", "timber", .05, y-.12, -.55, L-.05, y+.12, -.3)
# garden stair from the south-west corner
n = 9; r = (-.04-P.ground(DX))/n
for i in range(1, n): box("deck", "deck", DX, -i*.28, -.04-i*r-.05, DX+1.4, -(i-1)*.28+.02, -.04-i*r)
for x in (DX, DX+1.4):
    beam("deck", "timber", (x,0,-.2), (x,-(n-1)*.28,P.ground(DX)), .06, .3); rail("deck", [(x,-.05,-.04),(x,-(n-1)*.28,-.04-(n-1)*r)])
for i in range(1, 4): box("deck", "deck", L+(i-1)*.3, W+.4, P.ground(L)-.1, L+i*.3+.02, W+1.8, -.04-i*.19)

# ---------- balcony, truss, porch ----------
bx0, by0, bx1, by1 = P.BALCONY; zu = 2.9
box("upper", "deck", bx0, by0, zu-.09, bx1, by1, zu-.04); box("upper", "timber", bx0, by0, zu-.32, bx1, by1, zu-.09)
rail("upper", [(-.1,by0+.05,zu-.04),(bx0+.08,by0+.05,zu-.04),(bx0+.08,by1-.05,zu-.04),(-.1,by1-.05,zu-.04)])
ru = lambda y: zu+P.roof_under(y)
for y in (by0+.1, by1-.1):
    box("upper", "timber", bx0, y-.1, -.05, bx0+.2, y+.1, ru(y)-.02)
xt = bx0+.1; tb = zu+2.75
yy = (tb-zu-P.KNEE)/P.PITCH
beam("roof", "timber", (xt,yy,tb), (xt,W-yy,tb), .16, .24)
beam("roof", "timber", (xt,W/2,tb), (xt,W/2,ru(W/2)-.05), .18)
for s in (-1, 1):
    beam("roof", "timber", (xt,W/2+s*.1,tb+.1), (xt,W/2+s*1.45,ru(W/2+1.45)-.08), .13)
    y0 = W/2+s*(W/2+P.EAVE-.1); beam("roof", "timber", (xt,y0,zu+P.KNEE-P.PITCH*(P.EAVE-.1)-.1), (xt,W/2,ru(W/2)-.1), .16, .22)
px0, py0, px1, py1 = P.PORCH
box("deck", "deck", px0, py0, -.09, px1, py1, -.04); box("deck", "conc", px0, py0+.05, -.5, px1-.05, py1-.05, -.09)
for i in range(1, 4): box("deck", "deck", px1+(i-1)*.3, py0+.5, P.ground(L)-.1, px1+i*.3+.02, py1-.5, -.04-i*.19)
for y in (py0+.06, py1-.06): rail("deck", [(px0+.05,y,-.04),(px1-.05,y,-.04)])
for y in (py0+.12, py1-.12): box("main", "timber", px1-.25, y-.09, -.05, px1-.07, y+.09, 2.35)
def gable_x(g, x0, x1, c, half, ze, sl, th=.12, m="roof", under="timber", tri=None):
    """small gable roof, ridge along x"""
    for s in (-1, 1):
        ye, zr = c+s*half, ze+sl*half
        for mm, o0, o1 in ((under, 0, .04), (m, .04, th)):
            q = [(x0,ye,ze),(x1,ye,ze),(x1,c,zr),(x0,c,zr)]
            if s > 0: q = q[::-1]
            hexa(g, mm, [(a,b,z+o0) for a,b,z in q], [(a,b,z+o1) for a,b,z in q])
gable_x("main", L-.05, px1+.35, (py0+py1)/2, 1.85, 2.3, .6)
for x in (px1-.16,):
    beam("main", "timber", (x,py0,2.4), (x,py1,2.4), .14, .2); beam("main", "timber", (x,(py0+py1)/2,2.4), (x,(py0+py1)/2,3.3), .12)

# ---------- main roof ----------
def roof_seg(m, x0, x1, d0, d1, o0, o1, g="roof"):
    for s in (0, 1):
        Y = lambda d: d if s == 0 else W-d
        zf = lambda d: zu+P.KNEE+P.PITCH*d
        q = [(x0,Y(d0),zf(d0)),(x1,Y(d0),zf(d0)),(x1,Y(d1),zf(d1)),(x0,Y(d1),zf(d1))]
        if s: q = q[::-1]
        yield s, q, o0, o1
def roof_strip(m, x0, x1, d0, d1, o0, o1, side=None):
    for s, q, a, b in roof_seg(m, x0, x1, d0, d1, o0, o1):
        if side is None or side == s:
            hexa("roof", m, [(p[0],p[1],p[2]+a) for p in q], [(p[0],p[1],p[2]+b) for p in q])
DD = 1.1   # depth of roof cut behind dormer face
for s, name in ((0,"S"),(1,"N")):
    ds = sorted(c for k, c in P.DORMERS if k == name); xs = [P.RX0]
    for c in ds: xs += [c-P.D_HALF, c+P.D_HALF]
    xs.append(P.RX1)
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        d0 = -P.EAVE if i % 2 == 0 else DD
        for m, o0, o1 in (("timber",0,.05),("roof",.05,.27)): roof_strip(m, a, b, d0, W/2, o0, o1, s)
    x = P.RX0
    while x <= P.RX1+.01:
        d0 = 2.5 if any(abs(x-c) < P.D_HALF+.12 for c in ds) else -P.EAVE
        roof_strip("roof", x-.015, x+.015, d0, W/2, .27, .315, s); x += .53
    for x in (P.RX0, P.RX1-.05): roof_strip("timber", x-.02, x+.07, -P.EAVE, W/2, -.12, .26, s)
beam("roof", "roof", (P.RX0,W/2,zu+P.roof_under(W/2)+.29), (P.RX1,W/2,zu+P.roof_under(W/2)+.29), .3, .06)
# dormers
for s, c in P.DORMERS:
    h = P.D_HALF; ze = zu+P.D_EAVE; back = (P.D_EAVE+P.D_SLOPE*(h+.25)-P.KNEE)/P.PITCH+.2
    Y = (lambda d: d) if s == "S" else (lambda d: W-d)
    for k in (-1, 1):
        xe, xw = c+k*(h+.25), c+k*h; zl = ze-P.D_SLOPE*.25
        for mm, o0, o1 in (("timber",.0,.04),("roof",.04,.13)):
            q = [(xe,Y(-.4),zl),(c,Y(-.4),ze+P.D_SLOPE*h),(c,Y(back),ze+P.D_SLOPE*h),(xe,Y(back),zl)]
            if (k > 0) == (s == "S"): q = q[::-1]
            hexa("roof", mm, [(a,b,z+o0) for a,b,z in q], [(a,b,z+o1) for a,b,z in q])
        beam("roof", "timber", (xe,Y(-.41),zl+.05), (c,Y(-.41),ze+P.D_SLOPE*h+.05), .04, .18)
        dd = (P.D_EAVE-P.KNEE)/P.PITCH   # cheek
        x0, x1 = sorted((xw, xw-k*.12)); a = [(x0,Y(.0)),(x1,Y(.0)),(x1,Y(dd)),(x0,Y(dd))]
        if s == "N": a = a[::-1]
        zb = [zu+P.KNEE+.0 if abs(p[1]-Y(0)) < 1e-6 else ze-.01 for p in a]
        hexa("roof", "siding", [(*p, z) for p, z in zip(a, zb)], [(*p, ze+.02) for p in a])
# skylights + solar (north slope faces the sun)
def on_roof(m, x0, x1, d0, d1, o0, o1, s): roof_strip(m, x0, x1, d0, d1, o0, o1, s)
for x in (1.2, 3.4):
    on_roof("steel", x, x+.8, 2.0, 3.1, .27, .36, 1); on_roof("glass", x+.06, x+.74, 2.07, 3.03, .36, .37, 1)
for i in range(7): on_roof("solar", 6.6+i*1.08, 6.6+i*1.08+1.03, 3.05, 4.75, .33, .37, 1)

# belt + corner boards
for g, z0, z1 in (("upper",2.5,2.98),("main",-.32,.02)):
    for a in ((-.045,-.045,L+.045,0),(-.045,W,L+.045,W+.045),(-.045,0,0,W),(L,0,L+.045,W)): box(g,"timber",a[0],a[1],z0,a[2],a[3],z1)
for x in (-.045, L-.205):
    for y in (-.045, W-.205):
        box("main","timber",x,y,.02,x+.25,y+.25,2.5); box("upper","timber",x,y,2.98,x+.25,y+.25,2.9+P.KNEE+(.0))


# ---------- stove + flue ----------
fx, fy = P.FLUE
box("main", "stone", 5.2, 7.3, 0, 6.1, 11.2, .05); box("main", "stone", 6.06, 7.26, .05, 6.1, 11.3, 2.6)
box("main", "steel", 5.53, 7.55, .3, 6.06, 8.25, 1.05); box("main", "steel", 5.63, 7.65, .05, 5.98, 8.15, .3)
box("main", "fire", 5.52, 7.64, .45, 5.529, 8.16, .92)
cyl("main", "steel", fx, fy, 1.05, 2.6, .08); cyl("upper", "steel", fx, fy, 2.6, 5.7, .11)
cyl("roof", "steel", fx, fy, 5.7, 10.0, .13); cyl("roof", "steel", fx, fy, 10.05, 10.15, .24, .05); cyl("roof","steel",fx,fy,6.57,7.15,.24,.15)

# ---------- furniture ----------
def furn(lv, kind, x0, y0, x1, y1, f):
    z = Z[lv]; b = lambda m, a, c, d, e, g_, h: box(lv, m, a, c, z+d, e, g_, z+h); cx, cy = (x0+x1)/2, (y0+y1)/2
    def back(m, t, z0, z1):  # strip along the side opposite to the facing direction
        r = {"N": (x0,y0,x1,y0+t), "S": (x0,y1-t,x1,y1), "E": (x0,y0,x0+t,y1), "W": (x1-t,y0,x1,y1)}[f]
        b(m, r[0], r[1], z0, r[2], r[3], z1)
    if kind == "rug": b("rug", x0,y0,0,x1,y1,.02)
    elif kind in ("sofa", "armchair"):
        m = "sofa" if kind == "sofa" else "cushion"
        b(m, x0,y0,.045,x1,y1,.42); back(m, .24, .42, .82)
        if f in "NS": b(m, x0,y0,.42,x0+.18,y1,.6); b(m, x1-.18,y0,.42,x1,y1,.6)
        else: b(m, x0,y0,.42,x1,y0+.18,.6); b(m, x0,y1-.18,.42,x1,y1,.6)
        if kind == "sofa":
            o = {"N": (x0+.25,y0+.26), "E": (x0+.26,y0+.25), "S": (x0+.25,y1-.4)}[f]
            b("cushion", o[0],o[1],.42,o[0]+(.14 if f=="E" else .45),o[1]+(.45 if f=="E" else .14),.82)
    elif kind == "table_low": b("oak", x0,y0,.32,x1,y1,.38); b("steel", x0+.2,y0+.2,.02,x1-.2,y1-.2,.32)
    elif kind == "dining":
        b("oak", x0,y0,.71,x1,y1,.76)
        for x in (x0+.1,x1-.16):
            for y in (y0+.1,y1-.16): b("steel", x,y,0,x+.06,y+.06,.71)
        n = 4
        for i in range(n):
            y = y0+(i+.5)*(y1-y0)/n
            for x, s in ((x0-.32,-1),(x1+.32,1)):
                b("green", x-.22,y-.21,.42,x+.22,y+.21,.47); b("green", x+s*.2-.02,y-.21,.47,x+s*.2+.02,y+.21,.85)
                for a in (-.19,.16):
                    for c in (-.18,.15): b("steel", x+a,y+c,0,x+a+.03,y+c+.03,.42)
        for i in (-1, 0, 1):
            cyl(lv,"lamp",cx,cy+i*.75,z+1.62,z+1.68,.11); cyl(lv,"steel",cx,cy+i*.75,z+1.68,z+1.85,.13,.03); cyl(lv,"steel",cx,cy+i*.75,z+1.85,z+2.6,.008,n=6)
    elif kind == "counter":
        b("green", x0,y0,.08,x1,y1,.88); b("ceramic", x0,y0,.88,x1,y1,.92)
    elif kind == "island":
        b("oak", x0+.05,y0+.05,0,x1-.05,y1-.3,.88); b("ceramic", x0,y0,.88,x1,y1,.93)
        for i in range(3):
            x = x0+.3+i*.55; b("oak", x-.17,y1+.02,.62,x+.17,y1+.36,.66)
            for a in (-.15,.12):
                for c in (.04,.31): b("steel", x+a,y1+c,0,x+a+.03,y1+c+.03,.62)
        for i in (0,1): cyl(lv,"lamp",x0+.45+i*.8,cy,z+1.68,z+1.73,.1); cyl(lv,"steel",x0+.45+i*.8,cy,z+1.73,z+2.6,.01,n=6)
    elif kind == "fridge": b("steel", x0,y0,0,x1,y1,1.95)
    elif kind == "shelf":
        t = "oak"; back(t, .03, 0, 1.9)
        h = 1.35 if lv == "upper" else 1.9
        for k in range(5): b(t, x0,y0,k*h/4,x1,y1,k*h/4+.03)
        cs = ["blue","cushion","green","yellow","linen"]; ln = max(x1-x0, y1-y0)
        for k in range(4):
            p = .06
            while p < ln-.3:
                ww = random.uniform(.1,.35); hh = random.uniform(.14,.27); m = random.choice(cs)
                if random.random() < .75:
                    if x1-x0 > y1-y0: b(m, x0+p,y0+.05,k*h/4+.03,x0+p+ww,y1-.05,k*h/4+.03+hh)
                    else: b(m, x0+.05,y0+p,k*h/4+.03,x1-.05,y0+p+ww,k*h/4+.03+hh)
                p += ww+.05
    elif kind in ("bed1", "bed2"):
        b("oak", x0,y0,.05,x1,y1,.3); b("linen", x0+.03,y0+.03,.3,x1-.03,y1-.03,.52); back("oak", .06, .3, 1.0)
        i = [q for q in P.FURN if q[1] == "bed1"].index((lv,kind,x0,y0,x1,y1,f)) if kind == "bed1" else 3
        c = ["pink","blue","yellow","cushion"][i]
        l = {"S": (x0-.02,y0-.02,x1+.02,y0+1.25), "N": (x0-.02,y1-1.25,x1+.02,y1+.02), "W": (x0-.02,y0-.02,x0+1.25,y1+.02), "E": (x1-1.25,y0-.02,x1+.02,y1+.02)}[f]
        b(c, l[0],l[1],.35,l[2],l[3],.56)
    elif kind == "desk":
        b("oak", x0,y0,.7,x1,y1,.74)
        for x in (x0+.03,x1-.08): b("steel", x,y0+.05,0,x+.05,y1-.05,.7)
        if lv == "lower":
            for i in (0,1): b("screen", cx-.75+i*.77,y1-.2,.92,cx-.03+i*.77,y1-.19,1.33); b("black", cx-.77+i*.77,y1-.19,.9,cx-.01+i*.77,y1-.15,1.35)
            b("black", cx-.3,y0+.12,.74,cx+.2,y0+.27,.76); b("black", x1-.35,y0+.1,.74,x1-.12,y1-.1,1.2)
        else: b("green", cx-.2,y0-.35 if f=="S" else y1-.1,.42,cx+.2,y0+.05 if f=="S" else y1+.35,.47); cyl(lv,"lamp",x0+.2,cy,z+1.05,z+1.15,.07)
    elif kind == "gdesk":   # two workplaces along a wall, daylight from the side
        b("oak", x0,y0,.7,x1,y1,.74)
        for y in (y0+.03,cy,y1-.08): b("steel", x0+.05,y,0,x1-.05,y+.05,.7)
        for yc in (y0+.65, y1-.65):
            b("black", x0+.14,yc-.4,.9,x0+.18,yc+.4,1.36); b("screen", x0+.18,yc-.38,.92,x0+.19,yc+.38,1.34); b("black", x0+.38,yc-.24,.74,x0+.54,yc+.2,.76)
            b("black", x1+.12,yc-.27,.42,x1+.62,yc+.27,.52); b("cushion", x1+.56,yc-.27,.52,x1+.66,yc+.27,1.25); cyl(lv,"steel",x1+.37,yc,z,z+.42,.05)
    elif kind == "washer":
        for yc in (y0+.42, y1-.42): b("ceramic", x0,yc-.3,0,x1-.04,yc+.3,.85); b("black", x1-.04,yc-.18,.25,x1-.03,yc+.18,.6)
    elif kind == "chair": b("black", x0,y0,.42,x1,y1,.52); b("cushion", x0,y0,.52,x1,y0+.1,1.25); cyl(lv,"steel",cx,cy,z,z+.42,.05)
    elif kind == "tv": b("oak", x0,y0,.15,x1,y1,.5); b("black", x0+.25,y0,.75,x1-.25,y0+.05,2.0); b("screen", x0+.28,y0+.05,.78,x1-.28,y0+.055,1.97); b("black", x0+.4,y0+.08,.5,x0+.8,y1-.04,.58); b("black", x1-.7,y0+.08,.5,x1-.35,y1-.04,.6)
    elif kind == "wc": b("ceramic", x0,y0,.05,x1,y1,.42); back("ceramic", .18, .42, .82)
    elif kind == "vanity": b("oak", x0,y0,.35,x1,y1,.8); b("ceramic", x0,y0,.8,x1,y1,.86)
    elif kind == "tub": b("ceramic", x0,y0,0,x1,y1,.55); b("tile", x0+.08,y0+.08,.55,x1-.08,y1-.08,.552)
    elif kind == "shower": b("ceramic", x0,y0,0,x1,y1,.06); b("glass", x0,y0,.06,x0+.01,y1,2.0)
    elif kind == "bench": b("oak", x0,y0,.4,x1,y1,.45); b("oak", x0,y0,0,x1,y0+.04,.4); b("oak", x0,y1-.04,0,x1,y1,.4); b("cushion", x0+.03,y0+.03,.45,x1,y1-.03,.52)
    elif kind == "logs":
        r = .065; y = y0
        while y < y1-.1:
            for k in range(14):
                zz = z+.12+k*.128; yy = y+.07+(.065 if k % 2 else 0)
                beam(lv, "bark" if random.random()<.4 else "timber", (x0,yy,zz), (x1-.03,yy,zz), .115)
            y += .13
for q in P.FURN: furn(*q)
# sink, hob, hood
box("main","steel",3.85,.3,.915,4.55,.72,.925); box("main","steel",4.18,.24,.92,4.22,.28,1.2); box("main","steel",4.18,.24,1.17,4.22,.45,1.2)
box("main","black",5.52,1.2,.92,6.02,1.85,.93); box("main","steel",5.7,1.15,1.65,6.1,1.9,1.75); box("main","steel",5.88,1.4,1.75,6.1,1.65,2.6)
for yy in (.95,2.05): box("main","oak",5.78,yy,1.5,6.1,yy+.15,2.2)
for lv, x, y in [("main",3.0,4.7),("main",2.9,8.9),("main",11.8,5.4),("main",9.2,9.0),("main",12.6,9.4),("main",8.4,1.9)]:
    if lv != "upper": box(lv,"lamp",x-.3,y-.04,Z[lv]+2.57,x+.3,y+.04,Z[lv]+2.595)
for y in (4.4,7.1): box("upper","lamp",-.06,y-.05,zu+1.75,-.005,y+.05,zu+1.95)
for y in (4.7,11.05): box("main","lamp",-.06,y-.05,1.75,-.005,y+.05,1.95)
for y in (4.1,6.3): box("main","lamp",L+.005,y-.05,1.75,L+.06,y+.05,1.95)

# ---------- site ----------
def terrain(g, m, xs, ys, dz=lambda x, y: 0):
    v, f, u = G.B[(g, m)]; i0 = len(v)
    for y in ys:
        for x in xs: v.append((x, y, P.ground(x, y)+dz(x, y)))
    n = len(xs)
    for j in range(len(ys)-1):
        for i in range(n-1):
            q = (i0+j*n+i, i0+j*n+i+1, i0+(j+1)*n+i+1, i0+(j+1)*n+i); f.append(q); u.extend((v[k][0], v[k][1]) for k in q)
rngf = lambda a, b, s: [a+i*s for i in range(int(round((b-a)/s))+1)]
wob = lambda x, y: (.35*math.sin(x*.05+1)*math.cos(y*.06)+.8*math.sin(x*.017+y*.021))*min(1, max(0, (math.hypot(x-5,y-3)-45)/60))
terrain("site", "grass", rngf(-45,55,1), rngf(-22,28,1))
def hillz(x, y): return wob(x,y)-.04+max(0,(x-90))*.05+max(0,abs(y)-90)*.05*(1+.5*math.sin(x*.02))*(1 if x > -130 else max(0,1+(x+130)/80))
for xs, ys in ((rngf(-245,-45,5),rngf(-400,400,5)),(rngf(55,400,5),rngf(-400,400,5)),(rngf(-45,55,5),rngf(-402,-22,5)),(rngf(-45,55,5),rngf(28,403,5))):
    terrain("land", "dune", xs, ys, hillz)
face("land", "water", [(-6000,-6000,-13.2),(-190,-6000,-13.2),(-190,6000,-13.2),(-6000,6000,-13.2)])
for i in range(3): box("land","linen",-215-i*16,-400,-13.2,-212-i*16,400,-13.1)
# drive, paths, terrace
def pad(m, x0, y0, x1, y1, h=.05, step=1.0):
    xs = rngf(x0, x1, (x1-x0)/max(1, round((x1-x0)/step)))
    for a, b in zip(xs, xs[1:]):
        za, zb = P.ground(a), P.ground(b)
        hexa("site", m, [(a,y0,za-.3),(b,y0,zb-.3),(b,y1,zb-.3),(a,y1,za-.3)], [(a,y0,za+h),(b,y0,zb+h),(b,y1,zb+h),(a,y1,za+h)])
pad("gravel", 17.5, -4, 26, 9); pad("gravel", 26, 3, 55, 7.5); pad("stone", 17.0, 4.6, 17.5, 6.4, .05)
pad("gravel", -16.6, -3.9, -1.6, -2.7, .03); pad("gravel", -16.6, -2.7, -15.4, 4.1, .03)
# fire pit
cx, cy = -16, 7.1
def ring(m, r0, r1, z0, z1, n=36):
    for i in range(n):
        a, b = 2*math.pi*i/n, 2*math.pi*(i+1)/n; g0 = P.ground(cx, cy)
        q = [(cx+r*math.cos(t), cy+r*math.sin(t)) for r, t in ((r0,a),(r1,a),(r1,b),(r0,b))]
        hexa("site", m, [(*p, g0+z0) for p in q], [(*p, g0+z1) for p in q])
ring("gravel", 0, 3.1, -.3, .1); ring("stone", .55, .8, 0, .45); ring("fire", 0, .4, .1, .22)
for i in range(5):
    a = math.radians(100+i*40); x, y = cx+2.2*math.cos(a), cy+2.2*math.sin(a); g0 = P.ground(cx,cy)+.1
    box("site","timber",x-.3,y-.3,g0+.3,x+.3,y+.3,g0+.38); beam("site","timber",(x+.3*math.cos(a),y+.3*math.sin(a)-.3,g0+.4),(x+.45*math.cos(a),y+.45*math.sin(a)-.3,g0+.95),.06); beam("site","timber",(x+.3*math.cos(a),y+.3*math.sin(a)+.3,g0+.4),(x+.45*math.cos(a),y+.45*math.sin(a)+.3,g0+.95),.06)
# quincho (covered barbecue), north
q0 = P.ground(1); box("site","stone",-3,18.5,q0-.2,4,23.5,q0+.1)
for x in (-2.8,3.8):
    for y in (18.7,23.3): box("site","timber",x-.09,y-.09,q0,x+.09,y+.09,q0+2.5)
gable_x("site", -3.4, 4.4, 21, 2.9, q0+2.45, .5)
box("site","stone",2.6,20,q0+.1,3.6,22.2,q0+1.0); box("site","conc",2.8,20.4,q0+1.0,3.6,21.6,q0+2.0); box("site","fire",2.79,20.6,q0+1.02,2.8,21.4,q0+1.12); box("site","steel",3.0,20.8,q0+2.0,3.3,21.2,q0+4.6)
box("site","oak",-1.8,20.6,q0+.8,1.2,21.5,q0+.86); box("site","steel",-1.5,20.9,q0+.1,.9,21.2,q0+.8)
for y in (20.0,21.8): box("site","oak",-1.8,y,q0+.5,1.2,y+.32,q0+.56); box("site","steel",-1.4,y+.1,q0+.1,.8,y+.2,q0+.5)
# play area: treehouse tower, slide, swings
tx, ty = -17, 18; g0 = P.ground(tx)
pad("gravel", -23, 15, -12, 24, .03)
for x in (0,1.8):
    for y in (0,1.8): box("site","timber",tx+x-.07,ty+y-.07,g0,tx+x+.07,ty+y+.07,g0+3.0)
box("site","deck",tx-.1,ty-.1,g0+1.45,tx+1.9,ty+1.9,g0+1.52)
gable_x("site", tx-.3, tx+2.1, ty+.9, 1.25, g0+2.9, .8)
for y in (ty,ty+1.8): box("site","siding",tx,y-.02,g0+1.52,tx+1.8,y+.02,g0+2.1)
hexa("site","yellow",[(tx+1.8,ty+.6,g0+1.4),(tx+4.6,ty+.6,g0+.1),(tx+4.6,ty+1.2,g0+.1),(tx+1.8,ty+1.2,g0+1.4)],[(tx+1.8,ty+.6,g0+1.48),(tx+4.6,ty+.6,g0+.18),(tx+4.6,ty+1.2,g0+.18),(tx+1.8,ty+1.2,g0+1.48)])
beam("site","timber",(tx,ty+.9,g0+2.4),(tx-4.4,ty+.9,g0+2.4),.12)
for s in (-1,1): beam("site","timber",(tx-4.4,ty+.9,g0+2.4),(tx-4.4,ty+.9+s*1.1,g0),.1)
for i, m in enumerate(("pink","blue","yellow")):
    x = tx-1-i*1.2; box("site",m,x-.24,ty+.8,g0+.5,x+.24,ty+1.0,g0+.54)
    for s in (-.2,.2): cyl("site","steel",x+s,ty+.9,g0+.54,g0+2.4,.012,n=6)
# vegetable beds + greenhouse
for i in range(4):
    x = 9+i*2.1; g0 = P.ground(x+.6); box("site","timber",x,18,g0-.4,x+1.2,22,g0+.45); box("site","soil",x+.05,18.05,g0+.4,x+1.15,21.95,g0+.46)
g0 = P.ground(19); box("site","glass",18.2,18,g0,21,22,g0+2.1); gable_x("site",18.1,21.1,20,2.05,g0+2.1,.6,.05,"glass","glass")
for x in (18.2,21):
    for y in (18,20,22): box("site","steel",x-.03,y-.03,g0,x+.03,y+.03,g0+2.1)
# water tank + shed, pickup parked
g0 = P.ground(24); cyl("site","green",24,-9,g0,g0+2.2,1.2); box("site","siding",19,-11,g0,22,-8,g0+2.3); hexa("site","roof",[(18.8,-11.2,g0+2.3),(22.2,-11.2,g0+2.3),(22.2,-7.8,g0+2.3),(18.8,-7.8,g0+2.3)],[(18.8,-11.2,g0+2.4),(22.2,-11.2,g0+2.4),(22.2,-7.8,g0+2.8),(18.8,-7.8,g0+2.8)])
# perimeter fence
def fence(a, b):
    d = math.dist(a,b); n = int(d/2.5); p = lambda t: (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
    for i in range(n+1):
        x, y = p(i/n); box("site","bark",x-.05,y-.05,P.ground(x)-.2,x+.05,y+.05,P.ground(x)+1.15)
    for i in range(n):
        q, r = p(i/n), p((i+1)/n)
        for h in (.45,.95): beam("site","bark",(*q,P.ground(q[0])+h),(*r,P.ground(r[0])+h),.05,.09)
x0,y0,x1,y1 = P.PARCEL
fence((x0,y0),(x1,y0)); fence((x0,y1),(x1,y1)); fence((x0,y0),(x0,y1)); fence((x1,y0),(x1,3)); fence((x1,7.5),(x1,y1))

M = mats.make(); objs = G.flush(M)
for k, o in objs.items():
    if k[1] in ("grass","dune","sofa","cushion"):
        for p in o.data.polygons: p.use_smooth = k[1] in ("grass","dune")
    if k[1] in ("sofa","cushion","linen") and k[0] != "land":
        o.modifiers.new("w","WELD").merge_threshold = .0005; b = o.modifiers.new("b","BEVEL"); b.width = .035; b.segments = 3

# ---------- planting (instanced) ----------
plant = bpy.data.collections.new("plants"); bpy.context.scene.collection.children.link(plant)
def mesh(name, v, f, ms, idx=None):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f)
    for m in ms: me.materials.append(M[m])
    if idx: me.polygons.foreach_set("material_index", idx)
    me.update(); return me
def rq(c, s):
    a = random.uniform(0, 6.3); t = random.uniform(-1, 1); r = math.sqrt(1-t*t)
    n = G.Vector((r*math.cos(a), r*math.sin(a), t)); u = n.orthogonal().normalized(); w = n.cross(u); c = G.Vector(c)
    return [c+u*s, c+w*s*.35, c-u*s, c-w*s*.35]
def tree(name, blobs, trunk, n, leaf, s):
    v, f, idx = [], [], []
    for a, b, r0, r1 in trunk:
        a, b = G.Vector(a), G.Vector(b); i = len(v)
        for k in range(8):
            t = k*math.pi/4; v += [a+G.Vector((math.cos(t)*r0,math.sin(t)*r0,0)), b+G.Vector((math.cos(t)*r1,math.sin(t)*r1,0))]
        for k in range(8): j = (k+1)%8; f.append((i+2*k,i+2*j,i+2*j+1,i+2*k+1)); idx.append(0)
    tot = sum(b[3]*b[4] for b in blobs)
    for x, y, z, r, h in blobs:
        for _ in range(int(n*r*h/tot)):
            a = random.uniform(0,6.3); t = random.uniform(-1,1); q = random.uniform(.55,1)**.5*random.uniform(.85,1.1); c = math.sqrt(1-t*t)
            i = len(v); v += rq((x+r*q*c*math.cos(a), y+r*q*c*math.sin(a), z+h*q*t), s*random.uniform(.6,1.4)); f.append((i,i+1,i+2,i+3)); idx.append(1)
    return mesh(name, v, f, ["bark", leaf], idx)
def cypress(k):
    bl, tr = [], [((0,0,-.3),(random.uniform(-.8,1.4),.2,6.5),.32,.1)]
    for i in range(15):
        z = 2.4+i*.4; a = random.uniform(0,6.3); d = random.uniform(.6,1.9)*(1-i*.04)
        bl.append((d*math.cos(a)+.08*i, d*math.sin(a), z, random.uniform(1.3,2.1)*(1-i*.045), random.uniform(.6,.95))); tr.append(((.1*i,0,z-.9),(d*math.cos(a)+.08*i,d*math.sin(a),z),.09,.03))
    return tree(f"cypress{k}", bl, tr, 24000, "leaf", .13)
T = [cypress(k) for k in range(3)]
SH = [tree(f"shrub{k}", [(0,0,.35,.55,.42),(.35,.2,.3,.4,.32),(-.3,.25,.28,.38,.3)], [], 1500, l, .055) for k, l in enumerate(("leaf2","leaf","leaf2"))]
def put(me, x, y, s, dz=0):
    o = bpy.data.objects.new(me.name, me); plant.objects.link(o); o.location = (x,y,P.ground(x)+dz); o.scale = (s,s,s*random.uniform(.9,1.15)); o.rotation_euler[2] = random.uniform(0,6.3)
for i in range(20): put(random.choice(T), -36+i*4.4+random.uniform(-1,1), -19+random.uniform(-1.6,1.2), random.uniform(.8,1.25))
for x, y, s in ((36,18,1.2),(44,20,1),(48,13,1.1),(40,-8,1),(47,-4,.9),(30,24,.9),(-38,24,.7)): put(random.choice(T), x, y, s)
for _ in range(60):
    a = random.uniform(0,6.3); d = random.uniform(75,230); x, y = 20+d*math.cos(a), d*math.sin(a)
    if x > -60: put(random.choice(T), x, y, random.uniform(.8,1.4), hillz(x,y))
for _ in range(150):
    side = random.choice("NSWE"); x = random.uniform(-44,54); y = {"N":26.8,"S":-20.5}.get(side, random.uniform(-20,26))+random.uniform(-.8,.8)
    if side == "W": x = -43.5+random.uniform(-.8,.8)
    if side == "E": x = 53.5; y = y if not 1<y<9 else 12
    put(random.choice(SH), x, y, random.uniform(.6,1.5))
for x0, x1, y0, y1, n in ((7.2,12.4,-1.8,-.5,14),(15.2,17.0,7.8,11,8),(15.2,17.0,-1,3.2,9),(-8.5,-7,-1,2.4,7),(-8.6,-7.2,12,14.5,7),(6.6,14,14.5,15.8,14),(4.5,7,-3,-1,8)):
    for _ in range(n): put(random.choice(SH), random.uniform(x0,x1), random.uniform(y0,y1), random.uniform(.45,1.0))
for i in range(4):
    for _ in range(9): put(SH[1], 9+i*2.1+random.uniform(.2,1), random.uniform(18.3,21.7), .4, .42)
# boulders on the bank, as in the reference
def rock(k):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=.5)
    ph = [random.uniform(0,6) for _ in range(6)]
    for v in bm.verts:
        c = v.co; q = 1+.16*math.sin(5*c.x+ph[0])+.14*math.sin(6*c.y+ph[1])+.12*math.sin(7*c.z+ph[2]); v.co = c*q; v.co.z *= .7
    me = bpy.data.meshes.new(f"rock{k}"); bm.to_mesh(me); bm.free(); me.materials.append(M["stone"]); return me
R = [rock(k) for k in range(4)]
for _ in range(26):
    n = random.random() < .5; x = random.uniform(7.2,12.6); y = random.uniform(-2.4,-1.0) if n else random.uniform(14.5,16)
    put(random.choice(R), x, y, random.uniform(.5,1.3))
for x, y, s in ((-7.6,14.6,2),(-8.6,13.8,1.3),(-7.2,2,1.7),(-8.0,1.2,1.1),(5,-1.4,1.6),(6.2,-1,2),(16.2,10.2,1.4)): put(random.choice(R), x, y, s)
# grass tufts by vertex instancing
def tuft(k):
    v, f = [], []
    for _ in range(26):
        a = random.uniform(0,6.3); r = random.uniform(0,.16); x, y = r*math.cos(a), r*math.sin(a); h = random.uniform(.05,.13); l = random.uniform(-.05,.05); i = len(v)
        c, s = math.cos(a)*.006, math.sin(a)*.006; v += [(x-c,y-s,0),(x+c,y+s,0),(x+l,y+l*.6,h)]; f.append((i,i+1,i+2))
    return mesh(f"tuft{k}", v, f, ["grassblade"])
gb = mats.mat("grassblade", (.13,.2,.05), .8); M["grassblade"] = gb
bad = [(-3.3,-.2,14.7,13.8),(14,3.8,17.4,7.2),(17.4,-4.2,26.1,9.1),(26,2.9,55,7.6),(16.9,4.5,17.6,6.5),(-16.7,-4,-1.5,-2.6),(-16.7,-2.8,-15.3,4.2),(-3.1,18.4,4.1,23.6),(-23.1,14.9,-11.9,24.1),(8.9,17.9,16.6,22.1),(18,17.9,21.1,22.1),(-3.3,-2.5,-1.7,0),(-19.2,4,-12.8,10.2)]
gr = bpy.data.collections.new("tufts"); bpy.context.scene.collection.children.link(gr)
for k in range(5):
    pts = []
    while len(pts) < 26000:
        x, y = random.uniform(-32,30), random.uniform(-19,27)
        if not any(a<x<c and b<y<d for a,b,c,d in bad): pts.append((x,y,P.ground(x)))
    me = bpy.data.meshes.new(f"lawn{k}"); me.from_pydata(pts, [], []); o = bpy.data.objects.new(f"lawn{k}", me); gr.objects.link(o)
    o.instance_type = "VERTS"; o.show_instancer_for_render = False
    c = bpy.data.objects.new(f"tuft{k}", tuft(k)); gr.objects.link(c); c.parent = o
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "..", "house.blend"))
tris = sum(len(p.vertices)-2 for o in objs.values() for p in o.data.polygons); print("BUILD OK tris", tris, "objs", len(objs))
