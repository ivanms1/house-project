import bpy, numpy as np
rng = np.random.default_rng(4)
def img(name, a):
    h, w = a.shape[:2]
    im = bpy.data.images.new(name, w, h); o = np.ones((h, w, 4), np.float32); o[..., :3] = np.clip(a, 0, 1)
    im.pixels.foreach_set(o.ravel()); im.pack(); return im

def noise(h, w, sx, sy):
    """smooth tileable noise 0..1"""
    f = np.fft.fft2(rng.standard_normal((h, w)))
    ky = np.fft.fftfreq(h)[:, None]*h; kx = np.fft.fftfreq(w)[None]*w
    n = np.real(np.fft.ifft2(f*np.exp(-(kx/sx)**2-(ky/sy)**2)))
    return (n-n.min())/(n.max()-n.min())

def boards(base, n, var, gap, S=512):
    """n boards stacked in v, grain along u"""
    a = np.zeros((S, S, 3)); b = S//n; g1 = noise(S, S, 6, 120)
    for i in range(n):
        k = 1+var*(rng.random()-.5)*2
        a[i*b:(i+1)*b] = np.array(base)*k*np.array([1, 1+.06*(rng.random()-.5), 1+.1*(rng.random()-.5)])
    a[n*b:] = base
    a *= (.78+.44*g1)[..., None]
    for i in range(n): a[i*b:i*b+gap] *= .3
    return a

def flat(base, lo, hi, s, S=512):
    n = .6*noise(S, S, s, s)+.4*noise(S, S, s*8, s*8)
    return np.array(base)*(lo+(hi-lo)*n)[..., None]

def mat(name, col=(.8,.8,.8), rough=.6, metal=0, tex=None, scale=1, bump=0, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    t = m.node_tree; p = t.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal; m.diffuse_color = (*col, 1)
    if emit:
        p.inputs["Emission Color"].default_value = (*col, 1); p.inputs["Emission Strength"].default_value = emit
    if tex is not None:
        uv = t.nodes.new("ShaderNodeTexCoord"); mp = t.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale, scale, scale)
        im = t.nodes.new("ShaderNodeTexImage"); im.image = img(name, tex)
        t.links.new(uv.outputs["UV"], mp.inputs[0]); t.links.new(mp.outputs[0], im.inputs[0])
        t.links.new(im.outputs[0], p.inputs["Base Color"])
        if bump:
            b = t.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .01
            t.links.new(im.outputs[0], b.inputs["Height"]); t.links.new(b.outputs[0], p.inputs["Normal"])
    return m

def glass(name):
    m = mat(name, (.55,.68,.72), .02); t = m.node_tree; p = t.nodes["Principled BSDF"]
    p.inputs["Alpha"].default_value = .22; p.inputs["Specular IOR Level"].default_value = 1
    return m

def make():
    return dict(
        siding=mat("siding", (.42,.2,.085), .55, tex=boards((.63,.42,.255),7,.11,5), bump=.5),
        timber=mat("timber", (.5,.27,.12), .5, tex=boards((.68,.48,.31),2,.06,0), scale=.7),
        deck=mat("deck", (.36,.22,.13), .65, tex=boards((.60,.47,.35),7,.10,6), bump=.5),
        oak=mat("oak", (.55,.37,.21), .4, tex=boards((.78,.64,.47),6,.07,2), scale=.9),
        white=mat("white", (.82,.8,.76), .8),
        roof=mat("roof", (.045,.05,.055), .38, .6),
        steel=mat("steel", (.03,.032,.035), .4, .5),
        conc=mat("conc", (.42,.41,.39), .85, tex=flat((.68,.67,.64),.85,1.12,8), scale=.4, bump=.2),
        tile=mat("tile", (.5,.53,.52), .3),
        glass=glass("glass"),
        grass=mat("grass", (.13,.19,.05), .95, tex=flat((.36,.42,.2),.7,1.25,10), scale=.12),
        dune=mat("dune", (.32,.29,.17), .95, tex=flat((.58,.55,.38),.7,1.2,9), scale=.02),
        gravel=mat("gravel", (.42,.38,.32), .95, tex=flat((.68,.63,.55),.75,1.2,90), scale=.6, bump=.6),
        stone=mat("stone", (.33,.32,.3), .85, tex=flat((.56,.54,.51),.75,1.2,12), scale=.5, bump=.4),
        sofa=mat("sofa", (.36,.38,.34), .95), cushion=mat("cushion", (.62,.3,.16), .95),
        rug=mat("rug", (.62,.56,.47), 1), linen=mat("linen", (.8,.78,.73), .95),
        green=mat("green", (.09,.17,.13), .5), black=mat("black", (.015,.015,.017), .35),
        blue=mat("blue", (.12,.3,.38), .7), pink=mat("pink", (.72,.4,.36), .8), yellow=mat("yellow", (.75,.5,.12), .7),
        ceramic=mat("ceramic", (.85,.85,.84), .15),
        leaf=mat("leaf", (.045,.09,.03), .8), leaf2=mat("leaf2", (.17,.2,.09), .85), bark=mat("bark", (.13,.09,.06), .95),
        soil=mat("soil", (.09,.06,.04), 1), water=mat("water", (.015,.07,.09), .12),
        lamp=mat("lamp", (1,.72,.42), .5, emit=6), fire=mat("fire", (1,.3,.05), .5, emit=14), screen=mat("screen", (.2,.45,.8), .4, emit=2),
        solar=mat("solar", (.01,.015,.045), .15, .3),
    )
