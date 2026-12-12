"""Original 'endless warped castle' scene: floating tatami rooms, shoji, lanterns, stairs in a void."""
import bpy, bmesh, json, math, random
from mathutils import Vector, Euler, Matrix
random.seed(7)
sc = bpy.context.scene
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
col = sc.collection

def mat(name, rgb, rough=0.5, emit=None, strength=0.0, trans=0.0):
    m = bpy.data.materials.new(name); b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = strength
    if trans: b.inputs["Transmission Weight"].default_value = trans
    return m
M = {
 "tatami": mat("Tatami", (0.42, 0.40, 0.18), 0.8),
 "edge":   mat("TatamiEdge", (0.05, 0.05, 0.04), 0.6),
 "wood":   mat("Wood", (0.16, 0.05, 0.03), 0.35),
 "dark":   mat("DarkWood", (0.04, 0.02, 0.015), 0.4),
 "paper":  mat("Shoji", (0.55, 0.42, 0.28), 0.9, emit=(1.0, 0.55, 0.25), strength=0.9),
 "lantern":mat("Lantern", (0.9, 0.3, 0.1), 0.6, emit=(1.0, 0.35, 0.08), strength=12),
 "rail":   mat("Lacquer", (0.35, 0.03, 0.02), 0.25),
}

def box(parent, size, loc, m, rot=(0, 0, 0)):
    me = bpy.data.meshes.new("b"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts); bm.to_mesh(me); bm.free(); me.materials.append(m)
    ob = bpy.data.objects.new("Part", me); col.objects.link(ob)
    ob.location, ob.rotation_euler, ob.parent = loc, rot, parent; return ob

def cyl(parent, r, h, loc, m):
    me = bpy.data.meshes.new("c"); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r, radius2=r, depth=h)
    bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new("Lantern", me); col.objects.link(ob); ob.location, ob.parent = loc, parent; return ob

def shoji(parent, w, h, loc, rot):
    """Glowing paper panel with a dark lattice."""
    box(parent, (w, 0.02, h), loc, M["paper"], rot)
    R = Euler(rot).to_matrix(); nx, nz = max(2, int(w / 0.45)), max(3, int(h / 0.45))
    for i in range(nx + 1):
        off = R @ Vector((-w/2 + w*i/nx, -0.03, 0)); box(parent, (0.04, 0.04, h), Vector(loc) + off, M["dark"], rot)
    for j in range(nz + 1):
        off = R @ Vector((0, -0.03, -h/2 + h*j/nz)); box(parent, (w, 0.04, 0.04), Vector(loc) + off, M["dark"], rot)

def room(loc, rot, w=4.0, d=3.6, h=2.6, seed=0):
    rnd = random.Random(seed)
    root = bpy.data.objects.new("Room", None); col.objects.link(root); root.location, root.rotation_euler = loc, rot
    box(root, (w + 0.3, d + 0.3, 0.25), (0, 0, -0.13), M["wood"])           # floor base
    nx, ny = int(w // 0.9), int(d // 1.8)                                   # tatami mats
    for i in range(nx):
        for j in range(ny):
            x = -w/2 + 0.45 + i * (w / nx); y = -d/2 + 0.9 + j * (d / ny)
            box(root, (w/nx - 0.04, d/ny - 0.04, 0.05), (x, y, 0.02), M["tatami"])
            box(root, (0.03, d/ny - 0.04, 0.055), (x - w/nx/2 + 0.04, y, 0.02), M["edge"])
    for sx in (-1, 1):                                                       # pillars
        for sy in (-1, 1):
            box(root, (0.18, 0.18, h), (sx * w/2, sy * d/2, h/2), M["wood"])
    box(root, (w + 0.4, 0.2, 0.22), (0, -d/2, h), M["wood"]); box(root, (w + 0.4, 0.2, 0.22), (0, d/2, h), M["wood"])
    box(root, (0.2, d + 0.4, 0.22), (-w/2, 0, h), M["wood"]); box(root, (0.2, d + 0.4, 0.22), (w/2, 0, h), M["wood"])
    shoji(root, w - 0.2, h - 0.3, (0, d/2, h/2 - 0.05), (0, 0, 0))            # back wall glows
    if rnd.random() < 0.6: shoji(root, d - 0.2, h - 0.3, (w/2, 0, h/2 - 0.05), (0, 0, math.pi/2))
    box(root, (w + 0.4, 0.06, 0.06), (0, -d/2 - 0.05, 0.8), M["rail"])       # front railing
    for k in range(5): box(root, (0.05, 0.05, 0.8), (-w/2 + k * w/4, -d/2 - 0.05, 0.4), M["rail"])
    for sx in (-1, 1):                                                       # hanging lanterns
        cyl(root, 0.16, 0.38, (sx * w * 0.28, -d * 0.15, h - 0.55), M["lantern"])
        box(root, (0.015, 0.015, 0.35), (sx * w * 0.28, -d * 0.15, h - 0.2), M["dark"])
    L = bpy.data.objects.new("RoomLight", bpy.data.lights.new("RoomLight", "POINT"))
    L.data.energy, L.data.color, L.data.shadow_soft_size = 120, (1.0, 0.55, 0.25), 0.4
    col.objects.link(L); L.parent, L.location = root, (0, 0, h * 0.6)
    return root

def stairs(start, direction, steps, rise=0.22, run=0.32, width=1.4, rot=(0, 0, 0)):
    root = bpy.data.objects.new("Stairs", None); col.objects.link(root); root.location, root.rotation_euler = start, rot
    for s in range(steps):
        box(root, (width, run + 0.02, 0.12), (0, s * run, s * rise), M["wood"])
        if s % 3 == 0:
            for sx in (-1, 1): box(root, (0.05, 0.05, 0.9), (sx * width/2, s * run, s * rise + 0.45), M["rail"])
    box(root, (0.06, steps * run * 1.02, 0.06), (width/2, steps * run/2, steps * rise/2 + 0.9), M["rail"],
        (math.atan2(rise, run), 0, 0))
    return root

# ---- Layout: a spiralling shaft of rooms in every orientation -------------
rooms = 0
orient = [(0, 0, 0), (0, 0, 0), (0, 0, 0), (math.pi, 0, 0), (math.pi/2, 0, 0), (0, math.pi/2, 0), (-math.pi/2, 0, 0)]
for i in range(34):
    a = i * 2.2; r = 7 + (i % 5) * 1.6; z = 14 - i * 1.9
    rx, ry, rz = random.choice(orient)
    room((math.cos(a) * r, math.sin(a) * r, z), (rx, ry, rz + a - math.pi/2), w=random.choice([3.6, 4.5, 5.4]),
         seed=i); rooms += 1
for i in range(14):
    a = random.uniform(0, 2*math.pi); r = random.uniform(3, 12); z = random.uniform(-45, 16)
    stairs((math.cos(a) * r, math.sin(a) * r, z), None, random.randint(8, 20),
           rot=(random.choice([0, 0, math.pi/2, math.pi]), random.choice([0, 0.4, -0.4]), a))
for i in range(10):                                                          # giant pillars through the void
    a = random.uniform(0, 2*math.pi); r = random.uniform(10, 20)
    box(None, (0.6, 0.6, 90), (math.cos(a) * r, math.sin(a) * r, -15), M["wood"])
for i in range(6):                                                           # crossing beams
    box(None, (40, 0.4, 0.5), (0, random.uniform(-14, 14), random.uniform(-40, 15)), M["dark"],
        (0, 0, random.uniform(0, math.pi)))

# ---- Camera, world, render --------------------------------------------------
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); col.objects.link(cam); sc.camera = cam
import os
cam.location = (0.0, -2.5, 20); cam.data.lens = 16
cam.rotation_euler = (Vector((0.5, 3.0, -25)) - cam.location).to_track_quat("-Z", "Y").to_euler()
PREVIEW = os.environ.get("PREVIEW") == "1"
cam.data.dof.use_dof = False
w = sc.world or bpy.data.worlds.new("W"); sc.world = w
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.02, 0.008, 0.02, 1); bg.inputs[1].default_value = 1.0
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 16 if PREVIEW else 128
sc.cycles.adaptive_threshold = 0.03; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.resolution_percentage = 40 if PREVIEW else 100
try: sc.view_settings.look = "AgX - Medium High Contrast"
except TypeError: pass
out = os.environ.get("OUT", "/home/user/kuma/blender-demo/mugen_shiro.png"); sc.render.filepath = out
bpy.ops.render.render(write_still=True)
if not PREVIEW: bpy.ops.wm.save_as_mainfile(filepath="/home/user/kuma/blender-demo/mugen_shiro.blend")
dg = bpy.context.evaluated_depsgraph_get(); tris = 0
for o in sc.objects:
    if o.type == "MESH": o.data.calc_loop_triangles(); tris += len(o.data.loop_triangles)
print("@@JSON@@" + json.dumps({"ok": True, "rooms": rooms, "objects": len(sc.objects), "tris": tris, "png": out}))
