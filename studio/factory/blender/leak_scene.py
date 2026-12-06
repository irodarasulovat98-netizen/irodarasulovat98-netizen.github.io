# Money Leaks — "Subscription leak" short, built entirely in Blender.
# Usage: blender -b --factory-startup --python leak_scene.py -- OUT_DIR RES_X RES_Y ENGINE [START END]
import bpy, math, random, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/leak/"
RX = int(argv[1]) if len(argv) > 1 else 720
RY = int(argv[2]) if len(argv) > 2 else 1280
ENGINE = argv[3] if len(argv) > 3 else "BLENDER_EEVEE"
FS = int(argv[4]) if len(argv) > 4 else 1
FE = int(argv[5]) if len(argv) > 5 else 615
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, 615
sc.render.resolution_x, sc.render.resolution_y = RX, RY
sc.render.engine = ENGINE
if ENGINE == "CYCLES":
    sc.cycles.samples = 24
    sc.cycles.use_denoising = True
    sc.cycles.device = "CPU"
else:
    try:
        sc.eevee.taa_render_samples = 8
    except Exception:
        pass
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Punchy" if "AgX - Punchy" in [i.identifier for i in sc.view_settings.bl_rna.properties["look"].enum_items] else "None"
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = OUT

# ---------- world ----------
world = bpy.data.worlds.new("W"); sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
nt = world.node_tree
bg.inputs[0].default_value = (0.004, 0.006, 0.014, 1)
refl = nt.nodes.new("ShaderNodeBackground"); refl.inputs[1].default_value = 1.0
grad = nt.nodes.new("ShaderNodeTexGradient"); grad.gradient_type = "LINEAR"
coord = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
mp.inputs["Rotation"].default_value = (0, math.radians(-90), 0)
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color = (0.02, 0.02, 0.03, 1)
ramp.color_ramp.elements[1].color = (1.4, 1.25, 1.05, 1)
nt.links.new(coord.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], grad.inputs[0])
nt.links.new(grad.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], refl.inputs[0])
lp = nt.nodes.new("ShaderNodeLightPath"); mix = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
nt.links.new(refl.outputs[0], mix.inputs[1]); nt.links.new(bg.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], nt.nodes["World Output"].inputs[0])

# ---------- materials ----------
def mat(name, color, metal=0.0, rough=0.4, emit=None, estr=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = estr
    if name in ("screen", "row"):
        b.inputs["Specular IOR Level"].default_value = 0.0
    return m

GOLD = mat("gold", (1.0, 0.72, 0.25), 1.0, 0.22)
GOLDTXT = mat("goldtxt", (1.0, 0.78, 0.2), 0.6, 0.25, (1.0, 0.65, 0.1), 0.6)
WHITE = mat("white", (0.95, 0.95, 0.95), 0.0, 0.35, (1, 1, 1), 0.8)
RED = mat("red", (0.9, 0.05, 0.05), 0.0, 0.3, (1.0, 0.08, 0.05), 1.5)
GREEN = mat("green", (0.1, 0.9, 0.4), 0.0, 0.3, (0.1, 1.0, 0.4), 1.2)
FLOOR = mat("floor", (0.008, 0.009, 0.014), 0.0, 0.12)
PHONE = mat("phone", (0.01, 0.01, 0.012), 0.0, 0.45)
SCREEN = mat("screen", (0.0, 0.0, 0.0), 0.0, 0.9, (0.02, 0.025, 0.04), 1.0)
ROW = mat("row", (0.0, 0.0, 0.0), 0.0, 0.9, (0.07, 0.08, 0.11), 1.0)
GREY = mat("grey", (0.6, 0.62, 0.7), 0.0, 0.4, (0.55, 0.58, 0.66), 0.8)

# ---------- lights ----------
def area(name, loc, rot, energy, color, size):
    d = bpy.data.lights.new(name, "AREA"); d.energy = energy; d.color = color; d.size = size
    o = bpy.data.objects.new(name, d); o.location = loc; o.rotation_euler = rot
    sc.collection.objects.link(o); return o
area("key", (-4, -5, 7), (math.radians(50), 0, math.radians(-35)), 1500, (1.0, 0.9, 0.75), 4)
area("rim", (3, 5, 5), (math.radians(-55), 0, math.radians(150)), 1800, (0.35, 0.55, 1.0), 4)
area("fill", (5, -6, 2), (math.radians(80), 0, math.radians(40)), 120, (0.8, 0.85, 1.0), 6)

# ---------- camera ----------
cd = bpy.data.cameras.new("cam"); cd.lens = 35
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
tgt = bpy.data.objects.new("tgt", None); sc.collection.objects.link(tgt)
c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
for f, loc, t in [(1, (0, -8.6, 3.4), (0, 0, 2.1)), (330, (0.5, -7.4, 3.0), (0, 0, 2.0)),
                  (362, (0, -7.6, 2.6), (0, 0, 2.5)), (615, (0, -6.9, 2.5), (0, 0, 2.5))]:
    cam.location = loc; cam.keyframe_insert("location", frame=f)
    tgt.location = t; tgt.keyframe_insert("location", frame=f)

# ---------- rigid body world ----------
bpy.ops.rigidbody.world_add()
rbw = sc.rigidbody_world
rbw.point_cache.frame_start = 1
rbw.point_cache.frame_end = 615
rbw.substeps_per_frame = 10
rbw.solver_iterations = 20

# floor (kinematic; drops away on "Gone.")
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.25))
floor = bpy.context.object; floor.name = "floor"; floor.scale = (40, 40, 0.5)
floor.data.materials.append(FLOOR)
bpy.ops.rigidbody.object_add(type="PASSIVE")
floor.rigid_body.kinematic = True
floor.rigid_body.friction = 0.8
floor.keyframe_insert("location", frame=336)
floor.location.z = -40; floor.keyframe_insert("location", frame=352)

# coins raining in
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.5, depth=0.09, location=(0, 0, -50))
proto = bpy.context.object; proto.name = "coin_proto"
bev = proto.modifiers.new("b", "BEVEL"); bev.width = 0.012; bev.segments = 2
proto.data.materials.append(GOLD)
bpy.ops.object.shade_smooth()
coins = []
for i in range(64):
    o = proto.copy(); o.data = proto.data; sc.collection.objects.link(o)
    o.location = (random.gauss(0, 0.45), random.gauss(0.2, 0.35), 4.5 + i * 0.26 + random.uniform(0, 0.2))
    o.rotation_euler = (random.uniform(-1.2, 1.2), random.uniform(-1.2, 1.2), random.uniform(0, 6.28))
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.rigidbody.object_add(type="ACTIVE")
    o.rigid_body.collision_shape = "CYLINDER"
    o.rigid_body.mass = 0.05
    o.rigid_body.friction = 0.6
    o.rigid_body.restitution = 0.15
    o.select_set(False)
    coins.append(o)
proto.hide_render = True; proto.hide_viewport = True

# ---------- 3D text helpers ----------
font = bpy.data.fonts.load(FONT)

def text3d(body, material, loc, max_w=4.2, size=1.0, extrude=0.12, parent=None):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = body; cu.font = font
    cu.size = size; cu.extrude = extrude; cu.bevel_depth = 0.012 if extrude > 0.02 else 0.0
    cu.align_x = "CENTER"; cu.align_y = "CENTER"
    o = bpy.data.objects.new("txt_" + body[:8], cu); sc.collection.objects.link(o)
    o.data.materials.append(material)
    o.rotation_euler = (math.radians(90), 0, 0)
    o.location = loc
    if parent:
        o.parent = parent
    bpy.context.view_layer.update()
    w = o.dimensions.x
    if w > max_w:
        cu.size = size * max_w / w
    return o

def pop(o, f_in, f_out=None, s=1.0, overshoot=1.15):
    """scale pop-in at f_in, pop-out at f_out (relative to the object's own scale)"""
    b = Vector(o.scale)
    o.scale = (0, 0, 0); o.keyframe_insert("scale", frame=f_in - 1)
    o.scale = b * (s * overshoot); o.keyframe_insert("scale", frame=f_in + 4)
    o.scale = b * s; o.keyframe_insert("scale", frame=f_in + 8)
    if f_out:
        o.keyframe_insert("scale", frame=f_out - 4)
        o.scale = (0, 0, 0); o.keyframe_insert("scale", frame=f_out)

TZ = 4.75  # headline height
pop(text3d("NOT YOUR BANK", WHITE, (0, 0, TZ)), 4, 50)
pop(text3d("SUBSCRIPTIONS", RED, (0, 0, TZ)), 50, 92)
pop(text3d("$15/mo", GOLDTXT, (0, 0, TZ), size=1.3), 92, 165)
pop(text3d("$180/yr", GOLDTXT, (0, 0, TZ), size=1.3), 165, 228)
pop(text3d("×6", WHITE, (0, 0, TZ), size=1.6), 228, 268)
big = text3d("$1,080", GOLDTXT, (0, 0, TZ), size=1.5)
pop(big, 268, 336)
gone = text3d("GONE.", RED, (0, 0, TZ), size=1.4)
pop(gone, 336)
gone.keyframe_insert("location", frame=350)
gone.location.z = -14; gone.keyframe_insert("location", frame=368)

# ---------- phone ----------
phone_root = bpy.data.objects.new("phone_root", None); sc.collection.objects.link(phone_root)
phone_root.scale = (1.3, 1.3, 1.3)
phone_root.location = (0, 0, -6); phone_root.rotation_euler = (0, 0, math.radians(-25))
phone_root.keyframe_insert("location", frame=346); phone_root.keyframe_insert("rotation_euler", frame=346)
phone_root.location = (0, 0, 2.05); phone_root.rotation_euler = (math.radians(4), 0, 0)
phone_root.keyframe_insert("location", frame=366); phone_root.keyframe_insert("rotation_euler", frame=366)
phone_root.rotation_euler = (math.radians(2), 0, math.radians(3))
phone_root.keyframe_insert("rotation_euler", frame=615)

bpy.ops.mesh.primitive_cube_add(size=1)
body = bpy.context.object; body.scale = (1.75, 0.14, 3.5)
bpy.ops.object.transform_apply(scale=True); body.parent = phone_root
m = body.modifiers.new("b", "BEVEL"); m.width = 0.06; m.segments = 6
body.data.materials.append(PHONE)
bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cube_add(size=1)
scr = bpy.context.object; scr.scale = (1.56, 0.01, 3.3)
scr.location = (0, -0.072, 0); scr.parent = phone_root; scr.data.materials.append(SCREEN)
sm = scr.modifiers.new("b", "BEVEL"); sm.width = 0.16; sm.segments = 6; sm.affect = "EDGES"

def screen_text(body, material, x, z, size, align="CENTER", f_in=None):
    cu = bpy.data.curves.new("st", "FONT"); cu.body = body; cu.font = font; cu.size = size
    cu.align_x = align; cu.align_y = "CENTER"; cu.extrude = 0.004
    o = bpy.data.objects.new("st", cu); sc.collection.objects.link(o)
    o.data.materials.append(material); o.rotation_euler = (math.radians(90), 0, 0)
    o.location = (x, -0.085, z); o.parent = phone_root
    if f_in:
        pop(o, f_in, overshoot=1.08)
    return o

def row(z, f_in):
    bpy.ops.mesh.primitive_plane_add(size=1)
    r = bpy.context.object; r.scale = (1.36, 0.38, 1); r.rotation_euler = (math.radians(90), 0, 0)
    r.location = (0, -0.08, z); r.parent = phone_root; r.data.materials.append(ROW)
    pop(r, f_in, overshoot=1.04)

screen_text("My Bank", WHITE, 0, 1.38, 0.22, f_in=368)
# search bar
bpy.ops.mesh.primitive_plane_add(size=1)
sb = bpy.context.object; sb.scale = (1.36, 0.3, 1); sb.rotation_euler = (math.radians(90), 0, 0)
sb.location = (0, -0.08, 1.0); sb.parent = phone_root; sb.data.materials.append(ROW)
pop(sb, 372, overshoot=1.03)
screen_text("Search", GREY, -0.6, 1.0, 0.16, "LEFT", f_in=374)
# typed word, letter by letter (voice says "search recurring" at ~14.1 s)
word = "recurring"
for i in range(1, len(word) + 1):
    t = screen_text(word[:i], WHITE, -0.6, 1.0, 0.18, "LEFT")
    fi = 424 + i * 2
    t.scale = (0, 0, 0); t.keyframe_insert("scale", frame=fi - 1)
    t.scale = (1, 1, 1); t.keyframe_insert("scale", frame=fi)
    if i < len(word):
        t.keyframe_insert("scale", frame=fi + 1)
        t.scale = (0, 0, 0); t.keyframe_insert("scale", frame=fi + 2)
# hide the "Search" placeholder when typing starts
ph = [o for o in sc.objects if o.type == "FONT" and o.data.body == "Search"][0]
ph.keyframe_insert("scale", frame=424); ph.scale = (0, 0, 0); ph.keyframe_insert("scale", frame=426)

items = [("StreamFlix", "$15.99"), ("MusicBox", "$10.99"), ("FitPro App", "$14.99"), ("CloudSave", "$9.99")]
for k, (name, price) in enumerate(items):
    z = 0.42 - k * 0.5
    fi = 446 + k * 6
    row(z, fi)
    screen_text(name, WHITE, -0.62, z + 0.08, 0.15, "LEFT", f_in=fi + 1)
    screen_text(price + "/mo", GREY, -0.62, z - 0.11, 0.11, "LEFT", f_in=fi + 1)
    btn = screen_text("CANCEL", RED, 0.45, z, 0.13, "CENTER", f_in=474 + k * 7)
    ok = screen_text("CANCELED", GREEN, 0.45, z, 0.1, "CENTER")
    pop(ok, 496 + k * 5, overshoot=1.1)
    btn.keyframe_insert("scale", frame=495 + k * 5); btn.scale = (0, 0, 0); btn.keyframe_insert("scale", frame=497 + k * 5)

pop(text3d("2 MINUTES", WHITE, (0, 0, 5.3)), 516, 552)
pop(text3d("DO IT NOW", GOLDTXT, (0, 0, 5.3)), 552)

# ---------- bake physics ----------
import time; t0=time.time()
with bpy.context.temp_override(scene=sc, point_cache=rbw.point_cache):
    bpy.ops.ptcache.bake(bake=True)
print("BAKED", time.time()-t0, rbw.point_cache.is_baked)
# ---------- render ----------
sc.frame_start, sc.frame_end = FS, FE
STILLS = [int(x) for x in argv[6].split(",")] if len(argv) > 6 else None
if STILLS:
    for f in STILLS:
        sc.frame_set(f)
        sc.render.filepath = f"{OUT}{f:04d}.png"
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
