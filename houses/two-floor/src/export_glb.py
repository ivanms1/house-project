import bpy, os, sys, math, random
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import plan as P
random.seed(3)
for c in ("tufts","land"):
    for o in list(bpy.data.collections[c].objects): bpy.data.objects.remove(o)
for o in list(bpy.data.objects):
    if o.name.startswith("cypress") and not (-46<o.location.x<56 and -23<o.location.y<29): bpy.data.objects.remove(o)
# light foliage for the browser: keep a fraction of the leaves, larger
import bmesh
for me in bpy.data.meshes:
    if me.name.startswith(("cypress","shrub")):
        keep = .12 if me.name.startswith("cypress") else .16
        bm=bmesh.new(); bm.from_mesh(me)
        li=[f for f in bm.faces if f.material_index==1]; drop=[f for f in li if random.random()>keep]
        bmesh.ops.delete(bm,geom=drop,context="FACES")
        for f in bm.faces:
            if f.material_index==1:
                c=f.calc_center_median()
                for v in f.verts: v.co=c+(v.co-c)*2.5
        bm.to_mesh(me); bm.free()
for im in bpy.data.images: im.scale(512,512)
for o in bpy.data.objects:
    for m in list(o.modifiers): o.modifiers.remove(m)
bpy.ops.export_scene.gltf(filepath=os.path.join(H,"..","house.glb"),export_format="GLB",export_image_format="JPEG",export_image_quality=80,export_normals=True,export_cameras=False,export_lights=False,export_apply=False,export_yup=True)
