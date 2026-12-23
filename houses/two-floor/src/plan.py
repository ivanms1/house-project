"""Single source of truth, version 3 (334 m2 on two floors, no lower level). Metres. x: 0=west (ocean) .. L=east (road); y: 0=south .. W=north."""
L, W = 14.5, 11.5
Z = {"main": 0.0, "upper": 2.9}
CLEAR = 2.6
KNEE, PITCH = 1.4, 0.781          # 38 degrees
EAVE, RX0, RX1 = 0.8, -2.5, 15.3  # roof overhangs
DORMERS = [("N", 7.9), ("N", 12.2), ("S", 6.5), ("S", 10.0)]
D_HALF, D_EAVE, D_SLOPE = 1.0, 2.3, 0.9

def roof_under(y):
    """Underside of roof above the upper floor level."""
    return KNEE + PITCH * min(y, W - y)

RIDGE = Z["upper"] + roof_under(W / 2) + 0.27

# wall: (level, axis, const centre, a, b, thickness, kind, openings); opening: (a0, a1, sill, head, type)
def w(level, axis, c, a, b, t, kind, *ops):
    return dict(level=level, axis=axis, c=c, a=a, b=b, t=t, kind=kind, ops=list(ops))

WALLS = [
 # main
 w("main","y",.1,0,W,.2,"ext_lo",(1.0,3.6,0,2.2,"slider"),(5.8,10.6,0,2.2,"slider")),
 w("main","x",.1,.2,14.3,.2,"ext_lo",(.8,2.5,.5,2.2,"win"),(3.2,5.2,1.05,2.2,"win"),(7.6,9.4,.9,2.2,"win"),(10.7,11.4,1.4,2.2,"win"),(13.0,13.7,1.4,2.2,"win")),
 w("main","x",11.4,.2,14.3,.2,"ext_hi",(1.0,5.0,0,2.2,"slider"),(7.4,9.2,.9,2.2,"win"),(11.2,13.2,0,2.2,"slider")),
 w("main","y",14.4,0,W,.2,"ext_hi",(5.0,6.0,0,2.15,"entry"),(4.3,4.7,0,2.15,"win"),(8.5,10.1,.9,2.2,"win")),
 w("main","y",6.15,.2,3.85,.1,"int"),
 w("main","x",3.8,6.2,14.3,.1,"int",(9.6,10.4,0,2.05,"door"),(11.2,12.0,0,2.05,"door"),(13.0,13.8,0,2.05,"door")),
 w("main","y",10.55,.2,3.75,.1,"int"),
 w("main","y",12.55,.2,3.75,.1,"int"),
 w("main","y",9.45,3.85,6.15,.1,"int",(4.2,5.6,0,1.4,"door")),
 w("main","x",6.1,6.2,9.4,.1,"int"),
 w("main","x",7.35,6.1,14.3,.2,"int",(11.0,11.8,0,2.05,"door")),
 w("main","y",6.2,7.45,11.3,.2,"int"),
 # upper
 w("upper","y",.1,0,W,.2,"ext_lo",(4.75,6.75,0,2.1,"slider"),(4.75,6.75,2.25,3.6,"win"),(8.3,9.7,.8,2.1,"win"),(1.6,3.0,.8,2.1,"win")),
 w("upper","y",14.4,0,W,.2,"ext_hi",(1.5,2.4,1.1,2.0,"win"),(4.75,6.75,.4,2.1,"win"),(4.75,6.75,2.25,3.6,"win"),(8.4,9.8,.8,2.1,"win")),
 w("upper","x",.1,.2,14.3,.2,"ext_lo",(5.9,7.1,.9,2.05,"win"),(9.4,10.6,.9,2.05,"win")),
 w("upper","x",11.4,.2,14.3,.2,"ext_hi",(7.3,8.5,.9,2.05,"win"),(11.6,12.8,.9,2.05,"win")),
 w("upper","y",5.15,.2,11.3,.1,"int",(6.2,7.0,0,2.05,"door")),
 w("upper","x",3.8,.2,5.1,.1,"int",(1.4,2.2,0,2.05,"door"),(3.55,4.35,0,2.05,"door")),
 w("upper","y",2.75,.2,3.75,.1,"int"),
 w("upper","x",3.8,5.2,14.3,.1,"int",(5.3,6.1,0,2.05,"door"),(9.7,10.5,0,2.05,"door"),(12.9,13.7,0,2.05,"door")),
 w("upper","y",7.75,.2,3.75,.1,"int"),
 w("upper","y",12.15,.2,3.75,.1,"int"),
 w("upper","x",7.3,5.2,14.3,.1,"int",(8.3,9.1,0,2.05,"door"),(10.8,11.6,0,2.05,"door")),
 w("upper","y",9.95,7.35,11.3,.1,"int"),
 w("upper","x",6.1,6.2,9.4,.08,"guard"),
 w("upper","y",9.45,3.85,6.1,.08,"guard"),
 w("upper","y",6.3,7.35,8.44,.08,"int"),
 w("upper","x",8.4,5.2,6.26,.08,"int"),
]

# rooms: (level, name, x0,y0,x1,y1[, area taken off])
ROOMS = [
 ("main","Living",.2,5.0,6.1,11.3),
 ("main","Kitchen + dining",.2,.2,6.1,5.0),
 ("main","Office + gaming",6.3,7.45,14.3,11.3),
 ("main","Guest room",6.2,.2,10.5,3.75),
 ("main","Bathroom",10.6,.2,12.5,3.75),
 ("main","Laundry",12.6,.2,14.3,3.75),
 ("main","Entry hall",9.5,3.85,14.3,7.25),
 ("main","Storage",8.36,3.85,9.4,6.05),
 ("upper","Main bedroom",.2,3.85,5.1,11.3),
 ("upper","En suite",.2,.2,2.7,3.75),
 ("upper","Closet",2.8,.2,5.1,3.75),
 ("upper","Bedroom 2",5.2,7.35,9.9,11.3,1.2),
 ("upper","Bedroom 3",10.0,7.35,14.3,11.3),
 ("upper","Bedroom 4",7.8,.2,12.1,3.75),
 ("upper","Family bathroom",5.2,.2,7.7,3.75),
 ("upper","Shower room",12.2,.2,14.3,3.75),
 ("upper","Study loft",9.5,3.85,14.3,7.25),
]

FURN = [
 ("main","rug",1.5,6.9,4.9,10.2,""),
 ("main","sofa",1.6,6.0,4.4,6.9,"N"),("main","sofa",.95,7.6,1.85,9.9,"E"),
 ("main","table_low",2.8,8.0,4.1,8.9,""),("main","armchair",4.1,9.9,4.95,10.75,"S"),
 ("main","stove",5.53,7.55,6.08,8.25,"W"),("main","logs",5.68,8.8,6.08,10.9,"W"),
 ("main","dining",.9,1.1,1.85,3.7,""),
 ("main","counter",2.8,.2,6.1,.85,"N"),("main","counter",5.45,.85,6.1,2.8,"W"),("main","fridge",5.4,2.8,6.1,3.7,"W"),
 ("main","island",2.95,2.05,4.5,3.0,"N"),
 ("main","rug",8.0,7.9,10.7,9.8,""),("main","gdesk",6.3,7.75,7.0,10.9,"E"),("main","tv",8.3,7.47,10.3,7.87,"N"),("main","sofa",8.2,9.75,10.5,10.65,"S"),
 ("main","shelf",12.1,7.45,14.2,7.8,"N"),("main","armchair",13.3,8.8,14.1,9.6,"W"),
 ("main","bed2",6.22,.8,8.22,2.5,"E"),("main","shelf",6.4,3.4,9.0,3.75,"S"),
 ("main","shower",11.5,.2,12.5,1.2,""),("main","vanity",10.6,.2,11.4,.75,"N"),("main","wc",10.6,1.7,11.25,2.1,"E"),
 ("main","washer",12.6,.5,13.26,2.1,"E"),("main","shelf",13.95,.3,14.3,3.0,"W"),
 ("main","bench",13.9,6.3,14.3,7.1,"W"),("main","shelf",12.1,6.9,13.6,7.25,"S"),
 ("upper","rug",.8,8.2,3.5,10.4,""),("upper","bed2",1.1,9.3,3.1,11.3,"S"),("upper","shelf",4.75,7.8,5.1,10.9,"W"),("upper","armchair",3.5,10.2,4.3,11.0,"S"),
 ("upper","tub",.25,.3,1.05,2.1,""),("upper","vanity",1.2,.2,2.7,.75,"N"),("upper","wc",2.05,1.4,2.7,1.8,"W"),
 ("upper","shelf",2.8,.2,3.25,3.5,"E"),("upper","shelf",4.65,.2,5.1,3.5,"W"),
 ("upper","rug",6.6,8.5,9.2,10.4,""),("upper","bed1",5.22,9.3,6.22,11.3,"S"),("upper","desk",7.1,10.65,8.7,11.25,"S"),("upper","shelf",9.55,8.4,9.9,10.6,"W"),
 ("upper","rug",10.8,8.6,13.1,10.4,""),("upper","bed1",13.3,9.3,14.3,11.3,"S"),("upper","desk",11.4,10.65,13.0,11.25,"S"),("upper","shelf",10.0,8.3,10.35,10.4,"E"),
 ("upper","bed1",11.1,.2,12.1,2.2,"N"),("upper","desk",9.2,.25,10.8,.85,"N"),("upper","shelf",7.8,.7,8.15,2.9,"E"),
 ("upper","tub",5.25,.3,6.05,2.1,""),("upper","vanity",6.2,.2,7.7,.75,"N"),("upper","wc",7.05,1.3,7.7,1.7,"W"),("upper","shower",6.7,2.75,7.7,3.75,""),
 ("upper","shower",13.3,.2,14.3,1.2,""),("upper","vanity",12.2,.2,13.2,.75,"N"),("upper","wc",12.2,1.5,12.85,1.9,"E"),
 ("upper","bench",13.85,4.4,14.3,6.9,"W"),("upper","shelf",9.5,4.4,9.85,6.0,"E"),("upper","desk",10.9,3.87,12.6,4.5,"N"),
]
STAIR = dict(x0=6.2, x1=9.4, yA=(3.85,4.95), yB=(4.95,6.05), tread=.27, n=17)
DECK = [(-3.2,0,0,13.7),(0,11.5,14.5,13.7)]
BALCONY = (-2.0,2.7,0,8.8)
PORCH = (14.5,4.0,16.1,7.0)
PARCEL = (-45,-22,55,28)
FLUE = (5.8, 7.9)
CUT_A, CUT_B = 7.9, 4.6           # section lines: y of A, x of B

def ground(x, y=0):
    t = max(0, min(1, (x - 1) / 13)); s = t*t*(3-2*t)
    z = -1.7 + .9*s
    if x < -9: z -= .045*(-9-x)
    if x > 30: z += .02*(x-30)
    return z

def area(r): return (r[4]-r[2])*(r[5]-r[3]) - (r[6] if len(r) > 6 else 0)
GROSS = {"main": L*W, "upper": L*W}
DECK_AREA = sum((c-a)*(d-b) for a,b,c,d in DECK)
