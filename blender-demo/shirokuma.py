import bpy, bmesh, json, math
from mathutils import Vector
sc = bpy.context.scene
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
def mat(name, rgb, rough=0.6, sss=0.0):
    m = bpy.data.materials.new(name); b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Subsurface Weight"].default_value = sss; return m
white = mat("Fur", (0.92, 0.93, 0.95), 0.7, 0.15); black = mat("Eye", (0.02, 0.02, 0.03), 0.2)
pink = mat("Cheek", (0.95, 0.6, 0.65), 0.6); ground = mat("Floor", (0.55, 0.75, 0.9), 0.9)
def sphere(name, loc, scale, m, seg=48):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg//2, radius=1); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    ob.location, ob.scale = loc, scale; me.materials.append(m); return ob
sphere("Body", (0, 0, 0.55), (0.62, 0.55, 0.58), white)
sphere("Head", (0, -0.15, 1.3), (0.45, 0.42, 0.40), white)
sphere("Snout", (0, -0.52, 1.22), (0.17, 0.13, 0.12), white)
sphere("Nose", (0, -0.64, 1.28), (0.055, 0.04, 0.04), black)
for s in (-1, 1):
    sphere(f"Ear{s}", (0.3*s, -0.05, 1.66), (0.12, 0.08, 0.12), white)
    sphere(f"Eye{s}", (0.16*s, -0.52, 1.40), (0.04, 0.03, 0.045), black)
    sphere(f"Cheek{s}", (0.27*s, -0.47, 1.22), (0.06, 0.02, 0.04), pink)
    sphere(f"Arm{s}", (0.5*s, -0.3, 0.7), (0.17, 0.17, 0.3), white)
    sphere(f"Leg{s}", (0.3*s, -0.42, 0.18), (0.2, 0.26, 0.17), white)
me = bpy.data.meshes.new("Floor"); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=10); bm.to_mesh(me); bm.free()
fl = bpy.data.objects.new("Floor", me); sc.collection.objects.link(fl); me.materials.append(ground)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam)
cam.location = (1.6, -4.2, 1.8); cam.data.lens = 50
d = Vector((0, 0, 0.95)) - cam.location; cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
for name, loc, e in (("Key", (2.5, -3, 4), 600), ("Rim", (-3, 2, 3), 400)):
    L = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")); L.data.energy = e; L.data.size = 3
    L.location = loc; L.rotation_euler = (Vector((0,0,1)) - L.location).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(L)
w = sc.world or bpy.data.worlds.new("W"); sc.world = w
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (0.75, 0.85, 1, 1); bg.inputs[1].default_value = 0.6
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 800, 800
out = "/home/user/kuma/blender-demo/shirokuma.png"; sc.render.filepath = out
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath="/home/user/kuma/blender-demo/shirokuma.blend")
tris = sum(len(o.data.loop_triangles) or (o.data.calc_loop_triangles() or len(o.data.loop_triangles)) for o in sc.objects if o.type == "MESH")
print("@@JSON@@" + json.dumps({"ok": True, "objects": len(sc.objects), "tris": tris, "png": out}))
