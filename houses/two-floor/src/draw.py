"""Measured drawings as SVG (user unit = 1 mm on paper)."""
import math, base64, os, html
import plan as P
from geo_site import SITE
H = os.path.dirname(os.path.abspath(__file__)); L, W = P.L, P.W
INK, SOFT, ACC = "#14201f", "#8b9693", "#0d6b70"
f = lambda v: f"{v:.2f}"
class S:
    def __init__(s, scale, x0, y0, x1, y1):
        s.k = 1000/scale; s.x0, s.y1 = x0, y1; s.w, s.h = (x1-x0)*s.k, (y1-y0)*s.k; s.o = []
    X = lambda s, x: (x-s.x0)*s.k
    Y = lambda s, y: (s.y1-y)*s.k
    def rect(s, x0, y0, x1, y1, fill="none", st="none", sw=.18, x=""): s.o.append(f'<rect x="{f(s.X(min(x0,x1)))}" y="{f(s.Y(max(y0,y1)))}" width="{f(abs(x1-x0)*s.k)}" height="{f(abs(y1-y0)*s.k)}" fill="{fill}" stroke="{st}" stroke-width="{sw}" {x}/>')
    def line(s, x0, y0, x1, y1, st=INK, sw=.18, x=""): s.o.append(f'<line x1="{f(s.X(x0))}" y1="{f(s.Y(y0))}" x2="{f(s.X(x1))}" y2="{f(s.Y(y1))}" stroke="{st}" stroke-width="{sw}" {x}/>')
    def circ(s, x, y, r, fill="none", st=INK, sw=.18, x_=""): s.o.append(f'<circle cx="{f(s.X(x))}" cy="{f(s.Y(y))}" r="{f(r*s.k)}" fill="{fill}" stroke="{st}" stroke-width="{sw}" {x_}/>')
    def poly(s, pts, fill="none", st=INK, sw=.18, close=True, x=""): s.o.append(f'<{"polygon" if close else "polyline"} points="{" ".join(f(s.X(a))+","+f(s.Y(b)) for a,b in pts)}" fill="{fill}" stroke="{st}" stroke-width="{sw}" {x}/>')
    def text(s, x, y, t, size=2.6, w=400, fill=INK, a="middle", dy=0, rot=0, halo=False):
        X, Y = s.X(x), s.Y(y)+dy; r = f' transform="rotate({rot} {f(X)} {f(Y)})"' if rot else ""
        h = ' stroke="#fff" stroke-width="1.1" stroke-linejoin="round" paint-order="stroke"' if halo else ""
        s.o.append(f'<text x="{f(X)}" y="{f(Y)}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{a}"{h}{r}>{html.escape(t)}</text>')
    def dims(s, vs, at, axis, off=0):
        for a, b in zip(vs, vs[1:]):
            m = (a+b)/2; t = f"{b-a:.2f}"
            if axis == "x": s.line(a, at, b, at, SOFT, .13); s.text(m, at, t, 2.1, fill="#4d5a58", dy=-.8)
            else: s.line(at, a, at, b, SOFT, .13); s.text(at, m, t, 2.1, fill="#4d5a58", rot=-90, dy=0) if False else s.o.append(f'<text x="{f(s.X(at)-.8)}" y="{f(s.Y(m))}" font-size="2.1" fill="#4d5a58" text-anchor="middle" transform="rotate(-90 {f(s.X(at)-.8)} {f(s.Y(m))})">{t}</text>')
        for v in vs:
            if axis == "x": s.line(v, at-.14, v, at+.14, INK, .25)
            else: s.line(at-.14, v, at+.14, v, INK, .25)
    def svg(s, cls="", label=""): return f'<svg class="{cls}" role="img" aria-label="{html.escape(label)}" viewBox="0 0 {f(s.w)} {f(s.h)}" style="width:{f(s.w)}mm" font-family="Hanken Grotesk,Helvetica,Arial,sans-serif">{"".join(s.o)}</svg>'
    def north(s, x, y):
        s.circ(x, y, .55, "#fff", INK, .2); s.poly([(x,y+.55),(x-.22,y-.35),(x,y-.15),(x+.22,y-.35)], INK, "none"); s.text(x, y+.68, "N", 3, 700)
    def bar(s, x, y, n=5, u=1):
        for i in range(n): s.rect(x+i*u, y, x+(i+1)*u, y+.12*u, INK if i % 2 == 0 else "#fff", INK, .15)
        s.text(x, y, "0", 2.1, dy=3); s.text(x+n*u, y, f"{n*u} m", 2.1, dy=3)

LAB = {"Living":(3.45,10.7),"Kitchen + dining":(3.7,4.35),"Office + gaming":(9.4,9.0),"Guest room":(9.4,1.9),"Bathroom":(11.6,2.6),"Laundry":(13.45,2.4),"Entry hall":(11.9,5.2),"Storage":(8.88,5.0),
 "Main bedroom":(2.4,7.0),"En suite":(1.45,2.9),"Closet":(3.95,1.9),"Bedroom 2":(7.7,9.2),"Bedroom 3":(11.9,9.2),"Bedroom 4":(9.9,2.1),"Family bathroom":(6.45,2.45),"Shower room":(13.2,2.5),"Study loft":(12.0,5.7)}

def furn(s, q):
    lv, k, x0, y0, x1, y1, d = q; st, sw = "#66736f", .14; R = lambda *a, fl="#fff": s.rect(*a, fl, st, sw)
    if k == "washer":
        for yc in (y0+.42,y1-.42): R(x0,yc-.3,x1-.04,yc+.3); s.circ((x0+x1)/2,yc,.2,"#fff",st,sw)
        return
    if k == "gdesk":
        R(x0,y0,x1,y1,fl="#e3e7e4")
        for yc in (y0+.65,y1-.65): R(x0+.12,yc-.4,x0+.2,yc+.4,fl="#14201f"); R(x1+.1,yc-.26,x1+.62,yc+.26)
        return
    if k == "rug": s.rect(x0,y0,x1,y1,"#f3f4f1","#c9cfcc",.12); return
    if k == "dining":
        for i in range(4):
            y = y0+(i+.5)*(y1-y0)/4
            for x in (x0-.32,x1+.32): R(x-.2,y-.2,x+.2,y+.2)
    if k == "island":
        for i in range(3): s.circ(x0+.3+i*.55, y1+.2, .17, "#fff", st, sw)
    if k == "logs":
        for i in range(12): s.circ((x0+x1)/2, y0+.08+i*.15, .07, "#fff", st, sw)
        return
    R(x0,y0,x1,y1, fl="#e3e7e4" if k in ("counter","shelf","island","fridge","vanity") else ("#14201f" if k == "stove" else "#fff"))
    def side(t):
        return {"N":(x0,y0,x1,y0+t),"S":(x0,y1-t,x1,y1),"E":(x0,y0,x0+t,y1),"W":(x1-t,y0,x1,y1)}.get(d,(x0,y0,x1,y1))
    if k in ("sofa","armchair"):
        R(*side(.24))
    if k in ("bed1","bed2"):
        a = side(.55); n = 2 if k == "bed2" else 1
        for i in range(n):
            if d in "NS": q = (x1-x0)/n; R(x0+i*q+.1,a[1]+.1,x0+(i+1)*q-.1,a[3]-.08)
            else: q = (y1-y0)/n; R(a[0]+.08,y0+i*q+.1,a[2]-.1,y0+(i+1)*q-.1)
        if d == "S": s.line(x0,y1-.8,x1,y1-.8,st,sw)
        if d == "N": s.line(x0,y0+.8,x1,y0+.8,st,sw)
        if d == "E": s.line(x0+.8,y0,x0+.8,y1,st,sw)
        if d == "W": s.line(x1-.8,y0,x1-.8,y1,st,sw)
    if k == "tub": s.rect(x0+.1,y0+.1,x1-.1,y1-.1,"none",st,sw,'rx="2"')
    if k == "shower": s.line(x0,y0,x1,y1,st,sw); s.line(x0,y1,x1,y0,st,sw)
    if k == "wc": R(*side(.18))
    if k == "vanity":
        cs = [(x0+x1)/2] if x1-x0 < 1.2 else [x0+(x1-x0)*.3, x0+(x1-x0)*.7]
        for c in cs: s.circ(c,(y0+y1)/2,.16,"#fff",st,sw)
    if k == "fridge": s.line(x0,y0,x1,y1,st,sw)

def plan(level, scale=100):
    s = S(scale, -5.4, -3.3, 18.4, 16.2 if level == "main" else 14.7); z = level
    if level == "main":
        dx, dy = P.DECK[0][0], P.DECK[0][3]
        for d in P.DECK: s.rect(*d,"#f6f3ec",INK,.25)
        for i in range(1,22): s.line(dx+i*.148,0,dx+i*.148,dy,"#d9d3c4",.09)
        for i in range(1,15): s.line(0,W+i*.15,L,W+i*.15,"#d9d3c4",.09)
        s.rect(dx,-2.24,dx+1.4,0,"#fff",INK,.2)
        for i in range(1,8): s.line(dx,-i*.28,dx+1.4,-i*.28,INK,.14)
        s.line(dx+.7,-.15,dx+.7,-2.1,ACC,.25); s.text(dx+.7,-2.65,"down to garden",2.2,fill=ACC)
        for x0,y0,y1 in ((L,10.2,11.6),(P.PORCH[2],P.PORCH[1]+.5,P.PORCH[3]-.5)):
            for i in range(3): s.rect(x0+i*.3,y0,x0+(i+1)*.3,y1,"#fff",INK,.14)
        s.rect(*P.PORCH,"#f6f3ec",INK,.2); s.text(15.3,6.3,"Porch",2.6,600)
        s.text(-1.5,4.0,"West deck",2.8,600,rot=-90); s.text(6.8,12.5,"North deck",2.8,600)
    else:
        s.rect(P.RX0,-P.EAVE,P.RX1,W+P.EAVE,"none",SOFT,.2,'stroke-dasharray="2 1.2"'); s.text(6.3,-1.25,"roof edge above",2.1,fill=SOFT)
        b = P.BALCONY; s.rect(*b,"#f6f3ec",INK,.25)
        for i in range(1,14): s.line(-2+i*.148,b[1],-2+i*.148,b[3],"#d9d3c4",.09)
        s.text(-1,5.75,"Balcony",2.8,600,rot=-90)
    for r in P.ROOMS:
        if r[0] == level and any(k in r[1].lower() for k in ("bath","suite","laundry","shower")): s.rect(*r[2:6],"#eef3f3","none")
    for q in sorted(P.FURN, key=lambda q: q[1] != "rug"):
        if q[0] == level: furn(s, q)
    # stairs
    t = P.STAIR; xl = t["x0"]+8*t["tread"]; ya, yb = t["yA"], t["yB"]
    for i in range(9): s.line(t["x0"]+i*t["tread"],ya[0],t["x0"]+i*t["tread"],ya[1],INK,.14)
    for i in range(8): s.line(xl-i*t["tread"],yb[0],xl-i*t["tread"],yb[1],INK,.14)
    s.line(t["x0"],ya[1],xl,ya[1],INK,.25); ym = (ya[0]+ya[1])/2; yn = (yb[0]+yb[1])/2; xm = xl+.45
    if level == "main": s.poly([(t["x0"]+.1,ym),(xl-.1,ym)],"none",ACC,.25,False); s.line(8.32,ya[0],8.32,yb[1],INK,.35); s.text(6.65,ym,"up",2.2,600,ACC,dy=-.7,halo=True)
    else: s.poly([(t["x0"]+.1,yn),(xm,yn),(xm,ym),(t["x0"]+.5,ym)],"none",ACC,.25,False); s.text(6.65,yn,"down",2.2,600,ACC,dy=-.7,halo=True)
    # walls
    for w in P.WALLS:
        if w["level"] != level: continue
        c, h = w["c"], w["t"]/2; R = (lambda a,b,c0,c1,*k: s.rect(a,c0,b,c1,*k)) if w["axis"] == "x" else (lambda a,b,c0,c1,*k: s.rect(c0,a,c1,b,*k))
        fill = "#fff" if w["kind"] == "guard" else ("#5b6664" if w["kind"] == "conc" else INK)
        ops = sorted({o[:2]: o for o in w["ops"][::-1] if o[2] < 2.2}.values()); p = w["a"]
        for o in ops:
            R(p,o[0],c-h,c+h,fill,INK,.12); p = o[1]
            if o[4] in ("win","slider"):
                R(o[0],o[1],c-h,c+h,"#fff",INK,.16); R(o[0],o[1],c-.02,c+.02,"#9cc7cc",ACC,.12)
            else:
                lo = w["axis"] == "x" and c < 5 or w["axis"] == "y" and c in (5.15,14.4)
                g = -1 if lo else 1; a0, a1 = o[0], o[1]; n = a1-a0; e = c+g*h
                T = (lambda u,v: (u,v)) if w["axis"] == "x" else (lambda u,v: (v,u))
                R(a0,a1,c-h,c+h,"#fff","none",0)
                if n > 1.2:   # double doors
                    for u, d in ((a0,1),(a1,-1)): s.line(*T(u,e),*T(u,e+g*n/2),INK,.3); s.poly([T(u+d*n/2*math.cos(k*math.pi/16),e+g*n/2*math.sin(k*math.pi/16)) for k in range(9)],"none",SOFT,.13,False)
                    continue
                s.line(*T(a0,e),*T(a0,e+g*n),INK,.3); s.poly([T(a0+n*math.cos(k*math.pi/16),e+g*n*math.sin(k*math.pi/16)) for k in range(9)],"none",SOFT,.13,False)
        R(p,w["b"],c-h,c+h,fill,INK,.12)

    for r in P.ROOMS:
        if r[0] != level: continue
        x, y = LAB[r[1]]; small = P.area(r) < 13; tiny = P.area(r) < 3
        nm = r[1]; s.text(x,y,nm,2 if tiny else 2.7 if small else 3.2,700,halo=True); s.text(x,y,f"{P.area(r):.1f} m²",1.9 if tiny else 2.4,400,"#44504e",dy=3.4,halo=True)
    if level == "main": s.text(4.95,7.8,"stove",2.2,600,ACC,halo=True)
    else: s.text(5.75,7.8,"flue",1.9,600,ACC)
    top = 14.5 if level == "main" else 13.0
    s.dims([0,6.15,9.45,L] if level == "main" else [0,5.15,9.95,L],top,"x"); s.dims([0,L],top+.65,"x")
    s.dims([0,3.8,7.35 if level == "main" else 7.3,W],-3.75,"y"); s.dims([0,W],-4.4,"y")
    s.bar(9.5,-2.3); s.north(17.2,-2.0)
    for x in (-5.0,17.9): s.circ(x,P.CUT_A,.3,"#fff",ACC,.25); s.text(x,P.CUT_A,"A",2.6,700,ACC,dy=.95)
    for y in (-1.2,top+1.12): s.circ(P.CUT_B,y,.3,"#fff",ACC,.25); s.text(P.CUT_B,y,"B",2.6,700,ACC,dy=.95)
    return s.svg("plan", f"{level} floor plan")

def img(n, mime="png"):
    if os.environ.get("LINK"): return f"../renders/{n}"
    return f"../renders/{n}"

def elev(name, scale=125, half=11.6, levels=True):
    """Orthographic render with ground, levels and heights on top. Horizontal unit: metres from view centre."""
    s = S(scale, -half, -4.4, half, 10.6); c = 0
    v = {"el_west":"w","el_east":"e","el_north":"n","el_south":"s","sec_long":"l","sec_cross":"c"}[name]
    s.o.append(f'<image href="{img(name+".png")}" x="{f(s.X(-12))}" y="{f(s.Y(10.4))}" width="{f(24*s.k)}" height="{f(15*s.k)}"/>')
    sgn = {"n":-1}.get(v,1)
    if v in "nsl":
        pts = [(sgn*(x/4-6.8), P.ground(x/4)) for x in range(-26,90)]; pts = [p for p in pts if -half <= p[0] <= half]; pts.sort()
        s.poly([(-half,-4.4),*pts,(half,-4.4)],"#dcd8cd","none"); s.poly(pts,"none",INK,.5,False)
    else:
        g = {"e":P.ground(L),"w":P.ground(-3),"c":P.ground(P.CUT_B)}[v]
        s.rect(-half,-4.4,half,g,"#dcd8cd"); s.line(-half,g,half,g,INK,.5)
    for z, t in ((0,"Main ±0.00"),(2.9,"Upper +2.90"),(P.RIDGE,f"Ridge +{P.RIDGE:.2f}")):
        s.line(-half,z,-half+1.5,z,ACC,.2); s.line(half-.9,z,half,z,ACC,.2); s.text(-half,z,t,2.2,600,ACC,"start",dy=-.8,halo=True)
    s.bar(half-6,-4.05)
    return s.svg("elev", name)

def site(scale=300):
    s = S(scale,-52,-26,60,33); x0,y0,x1,y1 = P.PARCEL
    s.rect(x0,y0,x1,y1,"#eef2e6",INK,.35,'stroke-dasharray="4 1.2 .8 1.2"')
    for k in range(7,31,3):  # contours derived from the ground function
        pass
    for z in [-3,-2.5,-2,-1.5,-1.25,-1]:
        a = [x/20 for x in range(-900,560) if (P.ground(x/20)-z)*(P.ground(x/20+.05)-z) <= 0]
        for x in a[:1]: s.line(x,y0,x,y1,"#b4a98d",.13); s.text(x,y0,f"{z:+.1f}",1.9,fill="#8a7f63",dy=-1,a="start",halo=True)
    R = s.rect; g = "#ded8ca"
    R(17.5,-4,26,9,g,SOFT,.15); R(26,3,60,7.5,g,SOFT,.15); R(17,4.6,17.5,6.4,"#cfcfca",SOFT,.12); R(-16.6,-3.9,-1.6,-2.7,g); R(-16.6,-2.7,-15.4,4.1,g)
    s.circ(-16,7.1,3.1,g,SOFT,.15); s.circ(-16,7.1,.8,"#fff",INK,.25)
    R(-23,15,-12,24,g,SOFT,.15); R(-17.3,17.8,-14.9,20.1,"#fff",INK,.25); R(-14.9,18.6,-12.4,19.2,"#fff",INK,.2); R(-21.5,18.4,-17.3,19.4,"none",INK,.2)
    R(-3.4,18.1,4.4,23.9,"#48504f",INK,.25); s.line(-3.4,21,4.4,21,"#fff",.2)
    for i in range(4): R(9+i*2.1,18,10.2+i*2.1,22,"#b9c99a",INK,.2)
    R(18.1,17.9,21.1,22.1,"#fff",INK,.25); R(18.8,-11.2,22.2,-7.8,"#48504f",INK,.25); s.circ(24,-9,1.2,"#fff",INK,.25)
    for d in P.DECK: R(*d,"#e9dfca",INK,.25)
    R(-3.2,-2.3,-1.8,0,"#e9dfca",INK,.2)
    for i in range(8): s.line(-3.2,-i*.28,-1.8,-i*.28,INK,.08)
    R(14.45,3.6,16.45,7.4,"#48504f",INK,.2)
    R(P.RX0,-P.EAVE,P.RX1,W+P.EAVE,"#2c3433",INK,.35)
    x = P.RX0
    while x < P.RX1: s.line(x,-P.EAVE,x,W+P.EAVE,"#4a5453",.08); x += .53
    s.line(P.RX0,W/2,P.RX1,W/2,"#fff",.3)
    for a, c in P.DORMERS:
        y = (W+.4, W-2.3) if a == "N" else (-.4, 2.3); R(c-1.25,y[0],c+1.25,y[1],"#3b4544","#fff",.15); s.line(c,y[0],c,y[1],"#fff",.15)
    for i in range(7): R(6.6+i*1.08,W-4.75,7.63+i*1.08,W-3.05,"#24407a","#fff",.1)
    s.circ(*P.FLUE,.2,"#fff","none"); s.text(1.4,2.3,"House",3.4,700,"#fff")
    for x,y,r in SITE: s.circ(x,y,r,"#8fa774","#5d7445",.15,'fill-opacity=".75"')
    T = lambda x,y,t,sz=2.6,w=600: s.text(x,y,t,sz,w,halo=True)
    T(-16,11.0,"Fire pit"); T(-17.5,25.0,"Play yard: tower, slide, 3 swings"); T(.5,24.8,"Quincho"); T(12.7,23.2,"Vegetable beds"); T(19.6,23.2,"Greenhouse"); T(21.8,1.6,"Parking"); T(44,4.9,"Drive, 4.5 m wide"); T(20.5,-13.0,"Shed"); T(25.4,-6.6,"Water tank"); T(-24,-6,"Open lawn",3); T(6,-13.6,"Windbreak: cypress along the south edge",2.8)
    s.text(-50.5,3,"Sunset",3,700,ACC,rot=-90); s.line(-48.7,3,-46,3,ACC,.4)
    s.text(-44,-24.4,"Prevailing wind from the south-west",2.6,600,ACC,"start"); s.poly([(-46,-25.4),(-41,-21)],"none",ACC,.5,False) if False else None
    s.text(5,31.0,"Winter and summer sun comes from the north",2.6,600,ACC)
    s.dims([x0,x1],28.9,"x"); s.dims([y0,y1],-46.3,"y") if False else None; s.text(57.2,14,"50.00",2.1,fill="#4d5a58",rot=-90)
    s.bar(30,-25,5,5); s.north(0,0) if False else None
    X,Y = 56.6,26; s.circ(X,Y,1.7,"#fff",INK,.2); s.poly([(X,Y+1.7),(X-.7,Y-1.1),(X,Y-.5),(X+.7,Y-1.1)],INK,"none"); s.text(X,Y+2.2,"N",3.2,700)
    return s.svg("site","Site plan")
