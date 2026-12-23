"""Single source of truth for the house. Metres. x: 0=west (ocean) .. L=east (road); y: 0=south .. W=north."""
L, W = 12.6, 10.6
Z = {"lower": -2.9, "main": 0.0, "upper": 2.9}
CLEAR = 2.6
KNEE, PITCH = 1.4, 0.781          # 38 degrees
EAVE, RX0, RX1 = 0.8, -2.5, 13.4  # roof overhangs
DORMERS = [("N", 7.95), ("N", 10.7), ("S", 7.1), ("S", 10.7)]
D_HALF, D_EAVE, D_SLOPE = 1.0, 2.3, 0.9

def roof_under(y):
    """Underside of roof above the upper floor level."""
    return KNEE + PITCH * min(y, W - y)

RIDGE = Z["upper"] + roof_under(W / 2) + 0.27

# wall: (level, axis, const centre, a, b, thickness, kind, openings)
# axis 'y' = runs along y at x=const. opening: (a0, a1, sill, head, type)
# kind: ext_lo / ext_hi = outside is on low / high side of const; int; conc; guard
def w(level, axis, c, a, b, t, kind, *ops):
    return dict(level=level, axis=axis, c=c, a=a, b=b, t=t, kind=kind, ops=list(ops))

WALLS = [
 # lower
 w("lower","y",.1,3.5,10.6,.2,"ext_lo",(5.0,8.6,0,2.2,"slider"),(9.2,9.9,0.9,2.2,"win")),
 w("lower","x",3.6,.2,6.6,.2,"ext_lo",(4.6,5.5,0,2.1,"door")),
 w("lower","x",10.5,.2,9.7,.2,"ext_hi",(1.2,3.6,.9,2.1,"win"),(4.4,5.6,.9,2.1,"win")),
 w("lower","y",9.8,4.55,10.6,.2,"conc"),
 w("lower","x",4.65,6.7,9.7,.1,"conc"),
 w("lower","y",6.65,0,4.7,.2,"conc"),
 w("lower","y",6.65,7.0,10.4,.1,"int",(7.4,8.2,0,2.05,"door"),(9.2,10.0,0,2.05,"door")),
 w("lower","x",6.95,6.6,9.7,.1,"int"),
 w("lower","x",8.75,6.7,9.7,.1,"int"),
 # main
 w("main","y",.1,0,W,.2,"ext_lo",(.9,3.5,0,2.2,"slider"),(5.4,9.6,0,2.2,"slider")),
 w("main","x",.1,.2,12.4,.2,"ext_lo",(.9,2.6,.5,2.2,"win"),(3.7,5.7,1.05,2.2,"win"),(7.6,8.5,1.2,2.2,"win"),(10.4,11.3,1.4,2.2,"win")),
 w("main","x",10.5,.2,12.4,.2,"ext_hi",(1.2,5.2,0,2.2,"slider"),(8.8,10.8,0,2.2,"slider")),
 w("main","y",12.5,0,W,.2,"ext_hi",(5.2,6.2,0,2.15,"entry"),(4.4,4.9,0,2.15,"win"),(8.0,9.4,.9,2.2,"win")),
 w("main","y",6.65,.2,3.4,.1,"int"),
 w("main","x",3.45,6.6,12.4,.1,"int",(7.6,8.4,0,2.05,"door"),(10.4,11.2,0,2.05,"door")),
 w("main","y",9.35,.2,3.4,.1,"int"),
 w("main","x",4.65,6.7,9.9,.1,"int"),
 w("main","y",9.95,4.6,7.0,.1,"int"),
 w("main","x",6.95,6.6,12.4,.1,"int",(10.4,11.2,0,2.05,"door")),
 w("main","y",7.55,7.0,10.4,.1,"int"),
 # upper
 w("upper","y",.1,0,W,.2,"ext_lo",(4.3,6.3,0,2.1,"slider"),(4.3,6.3,2.25,3.4,"win"),(7.4,8.7,.8,2.1,"win"),(1.9,3.2,.8,2.1,"win")),
 w("upper","y",12.5,0,W,.2,"ext_hi",(1.5,2.9,.8,2.1,"win"),(4.4,6.2,.4,2.1,"win"),(4.4,6.2,2.25,3.4,"win"),(7.7,9.1,.8,2.1,"win")),
 w("upper","x",.1,.2,12.4,.2,"ext_lo",(6.5,7.7,.9,2.05,"win"),(10.1,11.3,.9,2.05,"win")),
 w("upper","x",10.5,.2,12.4,.2,"ext_hi",(7.35,8.55,.9,2.05,"win"),(10.1,11.3,.9,2.05,"win")),
 w("upper","y",5.35,.2,10.4,.1,"int",(5.2,6.0,0,2.05,"door")),
 w("upper","x",3.45,.2,5.3,.1,"int",(1.4,2.2,0,2.05,"door"),(3.6,4.4,0,2.05,"door")),
 w("upper","y",2.85,.2,3.4,.1,"int"),
 w("upper","x",3.45,5.4,12.4,.1,"int",(7.0,7.8,0,2.05,"door"),(10.4,11.2,0,2.05,"door")),
 w("upper","y",8.9,.2,3.4,.1,"int"),
 w("upper","y",8.9,7.0,10.4,.1,"int"),
 w("upper","x",6.95,5.4,12.4,.1,"int",(5.5,6.3,0,2.05,"door"),(10.4,11.2,0,2.05,"door")),
 w("upper","x",4.65,6.7,9.9,.08,"guard"),
 w("upper","y",9.95,4.6,6.9,.08,"guard"),
 w("upper","y",6.4,7.0,7.95,.08,"int"),
 w("upper","y",7.25,7.0,7.95,.08,"int"),
 w("upper","x",7.95,6.36,7.29,.08,"int"),
]

# rooms: (level, name, x0,y0,x1,y1)
ROOMS = [
 ("lower","Studio: office + gaming",.2,3.7,6.6,10.4),
 ("lower","Shower room",6.7,7.0,9.7,8.7),
 ("lower","Server + storage",6.7,8.8,9.7,10.4),
 ("lower","Surf + bike bay (open)",.0,.0,6.55,3.5),
 ("main","Living",.2,4.7,6.6,10.4),
 ("main","Kitchen + dining",.2,.2,6.6,4.7),
 ("main","Pantry + laundry",6.7,.2,9.3,3.4),
 ("main","Bathroom",9.4,.2,12.4,3.4),
 ("main","Entry hall",10.0,3.5,12.4,6.9),
 ("main","Guest / play room",7.6,7.0,12.4,10.4),
 ("upper","Main bedroom",.2,3.5,5.3,10.4),
 ("upper","En suite",.2,.2,2.8,3.4),
 ("upper","Walk-in closet",2.9,.2,5.3,3.4),
 ("upper","Bedroom 2",5.4,7.0,8.85,10.4),
 ("upper","Bedroom 3",8.95,7.0,12.4,10.4),
 ("upper","Bedroom 4",8.95,.2,12.4,3.4),
 ("upper","Family bathroom",5.4,.2,8.85,3.4),
 ("upper","Reading nook",10.0,3.5,12.4,6.9),
]

# furniture: (level, kind, x0,y0,x1,y1, facing)  facing = side the front looks to
FURN = [
 ("main","rug",1.9,6.3,5.6,9.6,""),
 ("main","sofa",2.2,5.5,5.0,6.45,"N"),("main","sofa",1.5,6.9,2.4,9.0,"E"),
 ("main","table_low",3.2,7.3,4.4,8.2,""),("main","armchair",4.6,8.9,5.4,9.7,"S"),
 ("main","stove",6.62,7.15,7.17,7.85,"W"),("main","logs",7.1,8.4,7.48,10.2,"W"),
 ("main","dining",1.0,1.0,2.0,3.4,""),
 ("main","counter",3.2,.2,6.6,.85,"N"),("main","counter",5.95,.85,6.6,2.5,"W"),("main","fridge",5.9,2.5,6.6,3.35,"W"),
 ("main","island",3.3,2.0,5.0,2.95,"N"),
 ("main","counter",6.7,.2,9.3,.85,"N"),("main","shelf",6.7,1.1,7.05,3.3,"E"),
 ("main","shower",11.4,.2,12.4,1.4,""),("main","wc",9.5,1.7,10.15,2.1,"E"),("main","vanity",9.4,.2,10.9,.75,"N"),
 ("main","bench",12.0,3.6,12.4,4.3,"W"),("main","shelf",10.0,4.8,10.3,6.8,"E"),
 ("main","bed2",10.4,7.7,12.4,9.4,"W"),("main","shelf",7.6,7.1,8.0,10.3,"E"),
 ("upper","bed2",.9,8.4,2.9,10.4,"S"),("upper","shelf",4.9,7.0,5.3,10.0,"W"),("upper","armchair",3.6,8.9,4.4,9.7,"S"),("upper","rug",.6,7.3,3.4,9.6,""),
 ("upper","tub",.25,.3,1.05,2.1,""),("upper","vanity",1.2,.2,2.8,.75,"N"),("upper","wc",2.15,1.5,2.8,1.9,"W"),
 ("upper","shelf",2.9,.2,3.4,3.3,"E"),("upper","shelf",4.8,.2,5.3,3.3,"W"),
 ("upper","bed1",7.85,8.4,8.85,10.4,"S"),("upper","desk",5.5,9.75,7.0,10.35,"S"),("upper","shelf",5.4,8.1,5.8,9.6,"E"),
 ("upper","bed1",11.4,8.4,12.4,10.4,"S"),("upper","desk",9.1,9.75,10.6,10.35,"S"),("upper","shelf",8.95,7.6,9.35,9.4,"E"),
 ("upper","bed1",11.4,.2,12.4,2.2,"N"),("upper","desk",9.1,.25,10.6,.85,"N"),("upper","shelf",8.95,1.2,9.35,3.0,"E"),
 ("upper","tub",5.45,.3,6.25,2.1,""),("upper","vanity",6.5,.2,8.0,.75,"N"),("upper","wc",8.2,1.4,8.85,1.8,"W"),
 ("upper","bench",11.95,3.9,12.4,6.5,"W"),("upper","shelf",10.05,4.8,10.35,6.8,"E"),
 ("lower","rug",.9,4.7,4.2,7.6,""),
 ("lower","desk",.7,9.6,3.5,10.35,"S"),("lower","chair",1.8,8.9,2.4,9.5,"N"),
 ("lower","sofa",1.3,7.1,3.8,8.05,"S"),("lower","tv",1.2,3.72,3.9,4.1,"N"),("lower","shelf",6.25,8.27,6.6,9.13,"W"),
 ("lower","shower",8.7,7.0,9.7,8.0,""),("lower","wc",7.4,8.3,7.8,8.7,"S"),("lower","vanity",7.9,8.25,8.6,8.7,"S"),
 ("lower","shelf",9.3,8.9,9.7,10.3,"W"),
]
STAIR = dict(x0=6.7, x1=9.9, yA=(4.7,5.8), yB=(5.8,6.9), tread=.27, n=17)
DECK = [(-3.4,0,0,13.0),(0,10.6,12.6,13.0)]
BALCONY = (-2.0,2.3,0,8.3)
PORCH = (12.6,4.0,14.4,7.0)
PARCEL = (-45,-22,55,28)

def ground(x, y=0):
    t = max(0, min(1, (x - 6.2) / 7.4)); s = t*t*(3-2*t)
    z = -2.95 + 2.6*s
    if x < -9: z -= .045*(-9-x)
    if x > 30: z += .02*(x-30)
    return z

def area(r): return (r[4]-r[2])*(r[5]-r[3])
GROSS = {"lower": 6.6*7.1+3.3*6.05, "main": L*W, "upper": L*W}
