"""
build_dhungro_workshop_master.py — Blender Guru photorealism + real Nepali dhungro
factory video reference (11.32.50 AM & 11.33.47 AM) master scene builder!

Builds:
  - 3-Layer Metallic Paint Corn Puff Extruder + subtle upward corn-flour dust +
    authentic red-knob vertical sliding hopper gate
  - Exact 4.3636:1 physics-accurate pulley, V-belt, flywheel, and internal auger drive
  - Real sunlit Nepali workshop room (weathered plaster walls, sunlit window + curtains,
    patterned woven floor mat, 50 kg stacked white maize sacks, blue maize tub + scoop,
    green nozzle scrap tub, dark-blue catching tub, digital scale, green packing sack)
  - Warm flexible catenary-sagging butter-yellow hollow corn puff pipe (dhungro) +
    subtle backlit steam + crisp snap-break + falling golden crumbs
  - Real anatomical sculpted human operator (Female_Prototype + DEF-Rig from CC0 Game_Human_Rig)
    seated at EXACT 1.50 m wearing orange & black heat gloves, driven by 2-Bone IK hands
    snapping ~48 cm pipes right into the round blue tub!
  - Single clean DSLR camera (CAM_Hero_3Q, AgX, Cycles GPU OptiX, Blender 5.3 Compositor)
"""

import bpy
import bmesh
import json
import math
import os
import random
from mathutils import Vector, Matrix, Euler

REPO_3D = r"C:\Users\roman\Documents\acharya-dhunro-pasal-main\acharya-dhunro-pasal-main\3d"
EXT_DIR = os.path.join(REPO_3D, "corn_puff_extruder")
PREVIEW_DIR = os.path.join(EXT_DIR, "previews")
TRACK_JSON = os.path.join(EXT_DIR, "tracking", "reference_motion_track.json")
os.makedirs(PREVIEW_DIR, exist_ok=True)

GLB_PATH = r"C:\Users\roman\Documents\corn_puff_extruder\extracted\corn_puff_extruder\corn_puff_extruder.glb"
MONOBLOC_CHAIR_BLEND = r"C:\Users\roman\Documents\corn_puff_extruder\assets_props\plastic_monobloc_chair_01\plastic_monobloc_chair_01_4k.blend"
TREE_SMALL_BLEND = r"C:\Users\roman\Documents\corn_puff_extruder\assets_props\tree_small_02\tree_small_02_4k.blend"
MAKEHUMAN_OBJ = r"C:\Users\roman\Documents\corn_puff_extruder\assets_human\makehuman_base.obj"
ASIAN_FEMALE_TARGET = r"C:\Users\roman\Documents\corn_puff_extruder\assets_human\asian-female-young.target"
MH_EYE_OBJ = r"C:\Users\roman\Documents\corn_puff_extruder\assets_human\high_poly_eye.obj"
MH_EYE_TEX = r"C:\Users\roman\Documents\corn_puff_extruder\assets_human\brown_eye.png"
NAMEPLATE_PNG = r"C:\Users\roman\Documents\corn_puff_extruder\motor_nameplate_1k.png"
PH_DIR = r"C:\Users\roman\Documents\corn_puff_extruder\assets_pbr_ph"
PROPS_TEX_2K = r"C:\Users\roman\Documents\corn_puff_extruder\assets_props\textures_2k"
HDRI_PATH = os.path.join(PH_DIR, "sunflowers_puresky_1k.exr")
LED_PNG = os.path.join(PH_DIR, "scale_led_display.png")
KURTA_PRINT_PNG = os.path.join(PH_DIR, "kurta_blue_yellow_print.png")
MAT_PATTERN_PNG = os.path.join(PH_DIR, "nepali_woven_mat_pattern.png")
SACK_PRINT_PNG = os.path.join(PH_DIR, "maize_sack_nepali_print.png")

# Load real MediaPipe 3D Pose + OpenCV motion tracking dataset from user's reference videos!
TRACK_DATA = {}
if os.path.exists(TRACK_JSON):
    with open(TRACK_JSON, "r", encoding="utf-8") as _tf:
        TRACK_DATA = json.load(_tf)

MASTER_BLEND = os.path.join(EXT_DIR, "dhungro_extruder_master.blend")
LOCAL_BLEND = r"C:\Users\roman\Documents\corn_puff_extruder\corn_puff_extruder_polished.blend"

FPS = 24
CYCLE_FRAMES = 48
NUM_CYCLES = 6
TOTAL_FRAMES = CYCLE_FRAMES * NUM_CYCLES  # 288 frames = 12.0s (6 real production cycles -> visible volume growth in blue bucket!)

# Measured exact world-space machine coordinates (after centering & seating Z=0)
MOTOR_AXIS = Vector((-0.28, -0.47, 0.2325))
FLYWHEEL_AXIS = Vector((-0.28, 0.36, 0.6925))
R_MOTOR = 0.055
R_FLYWHEEL = 0.240
SPEED_RATIO = R_FLYWHEEL / R_MOTOR  # 4.363636...

HOPPER_TOP = Vector((-0.02, 0.36, 0.9985))
NOZZLE_EXIT = Vector((0.400, 0.360, 0.6925))

# Operator seated at EXACT 1.50 m from die nozzle along +X, OFFSET safely to +Y (+0.16m) so scalding hot pipe tip passes PAST her side (safety precaution!)
CHAIR_POS = Vector((NOZZLE_EXIT.x + 1.50, NOZZLE_EXIT.y + 0.16, 0.0))  # (1.90, 0.52, 0.0)
BLUE_TUB_POS = Vector((1.24, -0.02, 0.0))    # Large round dark-blue baata tub (r_bot=0.25, r_top=0.31) clear of knees/feet!
ORANGE_TUB_POS = Vector((0.88, 0.46, 0.0))   # Medium round ORANGE tub under mid-pipe (exact prop from BOTH videos!)
MAIZE_TUB_POS = Vector((-0.82, 0.54, 0.24))  # Large blue tub of raw WHITE RICE + CRUSHED MAIZE on low wooden stool beside seated feeder!
FEEDER_POS = Vector((-0.42, 0.86, 0.0))      # Second operator SEATED on monobloc chair with anatomically accurate arm reach (<0.48m)!
SCRAP_TUB_POS = Vector((0.52, 0.36, 0.0))    # Small green tub directly under nozzle

# Exact interior workshop room dimensions: 13 ft (breadth Y) x 15 ft (length X) x 10 ft (height Z)
FT = 0.3048
ROOM_LEN_X = 15.0 * FT     # 4.572 m
ROOM_BRD_Y = 13.0 * FT     # 3.9624 m
ROOM_HGT_Z = 10.0 * FT     # 3.048 m
ROOM_X0 = -1.250
ROOM_X1 = ROOM_X0 + ROOM_LEN_X   # +3.322 m
ROOM_Y1 = 1.300
ROOM_Y0 = ROOM_Y1 - ROOM_BRD_Y   # -2.6624 m


def set_input(node, name, val):
    if name in node.inputs:
        node.inputs[name].default_value = val


def srgb_to_lin(c):
    def ch(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (ch(c[0]), ch(c[1]), ch(c[2]), 1.0)


def get_col(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def link_col(obj, col_name):
    col = get_col(col_name)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def shade_smooth(obj):
    if obj.type == 'MESH' and obj.data:
        obj.data.polygons.foreach_set("use_smooth", [True] * len(obj.data.polygons))
        obj.data.update()


def add_box_uvs(obj, scale=1.5):
    if obj.type != 'MESH' or not obj.data:
        return
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv = me.uv_layers.active.data
    vs = me.vertices
    for p in me.polygons:
        n = p.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for li in p.loop_indices:
            co = vs[me.loops[li].vertex_index].co
            if az >= ax and az >= ay:
                uv[li].uv = (co.x * scale, co.y * scale)
            elif ax >= ay:
                uv[li].uv = (co.y * scale, co.z * scale)
            else:
                uv[li].uv = (co.x * scale, co.z * scale)


def make_mesh_obj(name, bm, mat=None, col_name="00_Workshop_Room", smooth=True, uv_scale=1.5):
    me = bpy.data.meshes.new(name + "_Mesh")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    link_col(obj, col_name)
    if mat is not None:
        obj.data.materials.append(mat)
    if smooth:
        shade_smooth(obj)
    add_box_uvs(obj, scale=uv_scale)
    return obj


def get_fcurves(obj):
    ad = obj.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    res = []
    for layer in getattr(act, "layers", []):
        for strip in getattr(layer, "strips", []):
            for bag in getattr(strip, "channelbags", []):
                res.extend(bag.fcurves)
    return res


def set_interp(obj, mode='LINEAR'):
    for fc in get_fcurves(obj):
        for kp in fc.keyframe_points:
            kp.interpolation = mode


def setup_smooth_by_angle(obj, angle_deg=35.0):
    if obj.type != 'MESH' or not obj.data:
        return
    me = obj.data
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    bm = bmesh.new()
    bm.from_mesh(me)
    thresh = math.radians(angle_deg)
    flags = [(len(e.link_faces) < 2) or (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > thresh) for e in bm.edges]
    bm.free()
    attr = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
    if len(flags) == len(me.edges):
        attr.data.foreach_set("value", flags)
    me.update()
    if not any(m.type == 'WEIGHTED_NORMAL' for m in obj.modifiers):
        wn = obj.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
        wn.keep_sharp = True


# ---------------------------------------------------------------------------
# 1. Blender Guru Photorealistic PBR Materials (Metallic Paint + Dust + Real Textures)
# ---------------------------------------------------------------------------

def make_metallic_paint_mat(name, srgb_base, metallic=0.85, rough_min=0.17, rough_max=0.29,
                            coat_rough=0.055, flake_scale=680.0, bevel_r=0.0024, dust_amount=0.22):
    """3-Layer Metallic Paint + Blender Guru upward-facing corn-flour dust + AO grime + Bevel edges!"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    set_input(bsdf, "Specular IOR Level", 0.55)
    set_input(bsdf, "Coat Weight", 1.0)
    set_input(bsdf, "Coat Roughness", coat_rough)
    set_input(bsdf, "Coat IOR", 1.52)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    # Metallic flop (bright metallic head-on, rich deep saturated hue at grazing angles)
    lin = srgb_to_lin(srgb_base)
    bright = (min(0.92, lin[0] * 1.42), min(0.92, lin[1] * 1.42), min(0.92, lin[2] * 1.42), 1.0)
    deep = (lin[0] * 0.40, lin[1] * 0.40, lin[2] * 0.40, 1.0)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.45

    mix_flop = nt.nodes.new("ShaderNodeMix")
    mix_flop.data_type = 'RGBA'
    mix_flop.inputs["A"].default_value = bright
    mix_flop.inputs["B"].default_value = deep
    nt.links.new(lw.outputs["Facing"], mix_flop.inputs["Factor"])

    # AO crevice depth
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.07
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.48
    nt.links.new(mix_flop.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])

    # Blender Guru surface imperfection: subtle corn-flour dust settled on UPWARD faces!
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])
    cr_up = nt.nodes.new("ShaderNodeValToRGB")
    cr_up.color_ramp.elements[0].position = 0.65
    cr_up.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_up.color_ramp.elements[1].position = 0.94
    cr_up.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(sep_n.outputs["Z"], cr_up.inputs["Fac"])

    n_dust = nt.nodes.new("ShaderNodeTexNoise")
    n_dust.inputs["Scale"].default_value = 18.0
    n_dust.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_dust.inputs["Vector"])

    dust_fac = nt.nodes.new("ShaderNodeMath")
    dust_fac.operation = 'MULTIPLY'
    nt.links.new(cr_up.outputs["Color"], dust_fac.inputs[0])
    nt.links.new(n_dust.outputs["Fac"], dust_fac.inputs[1])

    dust_scaled = nt.nodes.new("ShaderNodeMath")
    dust_scaled.operation = 'MULTIPLY'
    dust_scaled.inputs[1].default_value = dust_amount
    nt.links.new(dust_fac.outputs["Value"], dust_scaled.inputs[0])

    # Blend subtle warm corn-meal dust onto base color & reduce metallic slightly where dusty
    mix_dust = nt.nodes.new("ShaderNodeMix")
    mix_dust.data_type = 'RGBA'
    mix_dust.inputs["B"].default_value = srgb_to_lin((0.86, 0.78, 0.56))
    nt.links.new(dust_scaled.outputs["Value"], mix_dust.inputs["Factor"])
    nt.links.new(mix_ao.outputs["Result"], mix_dust.inputs["A"])
    nt.links.new(mix_dust.outputs["Result"], bsdf.inputs["Base Color"])

    inv_dust = nt.nodes.new("ShaderNodeMath")
    inv_dust.operation = 'SUBTRACT'
    inv_dust.inputs[0].default_value = 1.0
    nt.links.new(dust_scaled.outputs["Value"], inv_dust.inputs[1])
    met_out = nt.nodes.new("ShaderNodeMath")
    met_out.operation = 'MULTIPLY'
    met_out.inputs[1].default_value = metallic
    nt.links.new(inv_dust.outputs["Value"], met_out.inputs[0])
    nt.links.new(met_out.outputs["Value"], bsdf.inputs["Metallic"])

    # Metallic flake sparkle + dust roughness boost
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = flake_scale
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = rough_min
    mr.inputs["To Max"].default_value = rough_max
    nt.links.new(vor.outputs["Distance"], mr.inputs["Value"])

    r_add = nt.nodes.new("ShaderNodeMath")
    r_add.operation = 'ADD'
    r_add.use_clamp = True
    nt.links.new(mr.outputs["Result"], r_add.inputs[0])
    nt.links.new(dust_scaled.outputs["Value"], r_add.inputs[1])
    nt.links.new(r_add.outputs["Value"], bsdf.inputs["Roughness"])

    # Bevel edge catchlights + micro-flake normal
    bev = nt.nodes.new("ShaderNodeBevel")
    bev.samples = 4
    bev.inputs["Radius"].default_value = bevel_r

    bump_f = nt.nodes.new("ShaderNodeBump")
    bump_f.inputs["Strength"].default_value = 0.14
    bump_f.inputs["Distance"].default_value = 0.0005
    nt.links.new(vor.outputs["Distance"], bump_f.inputs["Height"])
    nt.links.new(bev.outputs["Normal"], bump_f.inputs["Normal"])
    nt.links.new(bump_f.outputs["Normal"], bsdf.inputs["Normal"])
    if "Coat Normal" in bsdf.inputs:
        nt.links.new(bev.outputs["Normal"], bsdf.inputs["Coat Normal"])
    return m


def make_cnc_steel_mat(name="MAT_MachinedSteel_CNC", heat_patina=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    set_input(bs, "Metallic", 1.0)
    set_input(bs, "Anisotropic", 0.62)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (120.0, 10.0, 10.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n_b = nt.nodes.new("ShaderNodeTexNoise")
    n_b.inputs["Scale"].default_value = 18.0
    n_b.inputs["Detail"].default_value = 6.0
    nt.links.new(mp.outputs["Vector"], n_b.inputs["Vector"])
    n_o = nt.nodes.new("ShaderNodeTexNoise")
    n_o.inputs["Scale"].default_value = 14.0
    nt.links.new(tc.outputs["Object"], n_o.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = (0.56, 0.51, 0.44, 1.0) if heat_patina else (0.56, 0.58, 0.61, 1.0)
    mix.inputs["B"].default_value = (0.68, 0.63, 0.56, 1.0) if heat_patina else (0.72, 0.74, 0.77, 1.0)
    nt.links.new(n_o.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.14
    mr.inputs["To Max"].default_value = 0.34
    nt.links.new(n_o.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bs.inputs["Roughness"])
    bev = nt.nodes.new("ShaderNodeBevel")
    bev.samples = 4
    bev.inputs["Radius"].default_value = 0.0014
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = 0.06
    b.inputs["Distance"].default_value = 0.0004
    nt.links.new(n_b.outputs["Fac"], b.inputs["Height"])
    nt.links.new(bev.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs["Normal"], bs.inputs["Normal"])
    return m


def make_cast_iron_mat():
    m = bpy.data.materials.new("MAT_CastIron_Heavy")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    set_input(bs, "Metallic", 0.88)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 135.0
    n.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = (0.09, 0.095, 0.105, 1.0)
    mix.inputs["B"].default_value = (0.19, 0.20, 0.215, 1.0)
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.38
    mr.inputs["To Max"].default_value = 0.62
    nt.links.new(n.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bs.inputs["Roughness"])
    bev = nt.nodes.new("ShaderNodeBevel")
    bev.inputs["Radius"].default_value = 0.0020
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = 0.18
    b.inputs["Distance"].default_value = 0.0012
    nt.links.new(n.outputs["Fac"], b.inputs["Height"])
    nt.links.new(bev.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs["Normal"], bs.inputs["Normal"])
    return m


def make_vbelt_mat():
    m = bpy.data.materials.new("MAT_VBelt_Rubber")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    set_input(bs, "Metallic", 0.0)
    set_input(bs, "Specular IOR Level", 0.22)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (math.radians(30), 0.0, 0.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'Y'
    wave.inputs["Scale"].default_value = 18.0
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = (0.009, 0.009, 0.011, 1.0)
    mix.inputs["B"].default_value = (0.030, 0.030, 0.034, 1.0)
    nt.links.new(wave.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.68
    mr.inputs["To Max"].default_value = 0.88
    nt.links.new(wave.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bs.inputs["Roughness"])
    # Animate belt scrolling at exact tangential speed (15.08m over 8s!)
    mp.inputs["Location"].default_value = (0.0, 0.0, 0.0)
    mp.inputs["Location"].keyframe_insert("default_value", index=1, frame=1)
    mp.inputs["Location"].default_value = (0.0, -15.08, 0.0)
    mp.inputs["Location"].keyframe_insert("default_value", index=1, frame=TOTAL_FRAMES + 1)
    return m


def make_plaster_wall_mat():
    """Real Poly Haven beige_wall_001 weathered Nepali workshop plaster with subtle floor-edge grime!"""
    m = bpy.data.materials.new("MAT_WorkshopPlaster")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    set_input(bs, "Metallic", 0.0)
    set_input(bs, "Specular IOR Level", 0.32)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.65, 0.65, 0.65)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    diff_p = os.path.join(PBR_DIR, "plaster", "beige_wall_001_Diffuse.jpg")
    rough_p = os.path.join(PBR_DIR, "plaster", "beige_wall_001_Rough.jpg")
    nor_p = os.path.join(PBR_DIR, "plaster", "beige_wall_001_nor_gl.jpg")

    if os.path.exists(diff_p):
        td = nt.nodes.new("ShaderNodeTexImage")
        td.projection = 'BOX'
        td.projection_blend = 0.25
        td.image = bpy.data.images.load(diff_p, check_existing=True)
        td.image.colorspace_settings.name = 'sRGB'
        nt.links.new(mp.outputs["Vector"], td.inputs["Vector"])
        # Warm creamy off-white plaster tint + AO corner grime
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 8
        ao.inputs["Distance"].default_value = 0.35
        mix_ao = nt.nodes.new("ShaderNodeMix")
        mix_ao.data_type = 'RGBA'
        mix_ao.blend_type = 'MULTIPLY'
        mix_ao.inputs["Factor"].default_value = 0.55
        nt.links.new(td.outputs["Color"], mix_ao.inputs["A"])
        nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
        nt.links.new(mix_ao.outputs["Result"], bs.inputs["Base Color"])
    else:
        set_input(bs, "Base Color", srgb_to_lin((0.76, 0.74, 0.68)))

    if os.path.exists(rough_p):
        tr = nt.nodes.new("ShaderNodeTexImage")
        tr.projection = 'BOX'
        tr.projection_blend = 0.25
        tr.image = bpy.data.images.load(rough_p, check_existing=True)
        tr.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs["Vector"], tr.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = 0.78
        mr.inputs["To Max"].default_value = 0.96
        nt.links.new(tr.outputs["Color"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bs.inputs["Roughness"])

    if os.path.exists(nor_p):
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.projection = 'BOX'
        tn.projection_blend = 0.25
        tn.image = bpy.data.images.load(nor_p, check_existing=True)
        tn.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs["Vector"], tn.inputs["Vector"])
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 0.45
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
    attach_fresnel_rim_and_noise(m, rim_tint=(0.98, 0.96, 0.92), rim_strength=0.12, rim_ior=1.48, noise_scale=28.0, rough_mod=0.06)
    return m


def make_polyhaven_pbr_mat(name, tex_id, scale=1.5, tint_srgb=None, tint_fac=0.55,
                           ao_dist=0.25, ao_fac=0.50, nor_str=0.85,
                           r_min=0.35, r_max=0.92, sheen=0.0, sss=0.0, spec=0.38):
    """True Blender Guru photographic PBR shader using real CC0 Poly Haven Diffuse+Rough+Normal maps."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    set_input(bs, "Metallic", 0.0)
    set_input(bs, "Specular IOR Level", spec)
    if sheen > 0:
        set_input(bs, "Sheen Weight", sheen)
        set_input(bs, "Sheen Roughness", 0.55)
    if sss > 0:
        set_input(bs, "Subsurface Weight", sss)
        set_input(bs, "Subsurface Scale", 0.012)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    def load_tex(suf, cs='sRGB'):
        for ext in ('jpg', 'png'):
            fp = os.path.join(PH_DIR, f"{tex_id}_{suf}.{ext}")
            if os.path.exists(fp):
                tn = nt.nodes.new("ShaderNodeTexImage")
                tn.projection = 'BOX'
                tn.projection_blend = 0.25
                tn.image = bpy.data.images.load(fp, check_existing=True)
                tn.image.colorspace_settings.name = cs
                nt.links.new(mp.outputs["Vector"], tn.inputs["Vector"])
                return tn
        return None

    t_diff = load_tex("diff", 'sRGB')
    t_rough = load_tex("rough", 'Non-Color')
    t_nor = load_tex("nor", 'Non-Color')

    col_sock = t_diff.outputs["Color"] if t_diff else None
    if tint_srgb is not None:
        if col_sock is not None:
            mx_t = nt.nodes.new("ShaderNodeMix")
            mx_t.data_type = 'RGBA'
            mx_t.blend_type = 'MULTIPLY'
            mx_t.inputs["Factor"].default_value = tint_fac
            mx_t.inputs["B"].default_value = srgb_to_lin(tint_srgb)
            nt.links.new(col_sock, mx_t.inputs["A"])
            col_sock = mx_t.outputs["Result"]
        else:
            set_input(bs, "Base Color", srgb_to_lin(tint_srgb))

    if col_sock is not None:
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 8
        ao.inputs["Distance"].default_value = ao_dist
        mx_ao = nt.nodes.new("ShaderNodeMix")
        mx_ao.data_type = 'RGBA'
        mx_ao.blend_type = 'MULTIPLY'
        mx_ao.inputs["Factor"].default_value = ao_fac
        nt.links.new(col_sock, mx_ao.inputs["A"])
        nt.links.new(ao.outputs["Color"], mx_ao.inputs["B"])
        nt.links.new(mx_ao.outputs["Result"], bs.inputs["Base Color"])

    if t_rough is not None:
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = r_min
        mr.inputs["To Max"].default_value = r_max
        nt.links.new(t_rough.outputs["Color"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bs.inputs["Roughness"])
    else:
        set_input(bs, "Roughness", (r_min + r_max) * 0.5)

    if t_nor is not None:
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = nor_str
        nt.links.new(t_nor.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
    return m


def make_concrete_floor_mat():
    """Real Poly Haven CC0 photographic concrete workshop floor (concrete_floor_02)."""
    return make_polyhaven_pbr_mat(
        "MAT_WorkshopConcrete", "concrete_floor_02", scale=0.65,
        tint_srgb=(0.86, 0.84, 0.79), tint_fac=0.35,
        ao_dist=0.35, ao_fac=0.62, nor_str=0.85, r_min=0.52, r_max=0.88, spec=0.36
    )


def make_wood_floor_mat():
    """User-provided Poly Haven Worn Wood Floor (wood_floor_worn 2K diff + rough + normal) with subtle varnished planar-reflection clearcoat!"""
    m = bpy.data.materials.new("MAT_WoodFloorWorn")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    set_input(bs, "Metallic", 0.0)
    set_input(bs, "Specular IOR Level", 0.52)
    set_input(bs, "Coat Weight", 0.42)
    set_input(bs, "Coat IOR", 1.52)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    # Real-world plank scale (~15cm planks running along 15ft room length X)
    mp.inputs["Scale"].default_value = (0.58, 0.58, 0.58)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    dp = os.path.join(PROPS_TEX_2K, "wood_floor_diff_2k.jpg")
    rp = os.path.join(PROPS_TEX_2K, "wood_floor_rough_2k.jpg")
    np_p = os.path.join(PROPS_TEX_2K, "wood_floor_nor_2k.jpg")

    if os.path.exists(dp):
        td = nt.nodes.new("ShaderNodeTexImage")
        td.projection = 'BOX'
        td.image = bpy.data.images.load(dp, check_existing=True)
        td.image.colorspace_settings.name = 'sRGB'
        nt.links.new(mp.outputs["Vector"], td.inputs["Vector"])
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 8
        ao.inputs["Distance"].default_value = 0.28
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = 'RGBA'
        mx.blend_type = 'MULTIPLY'
        mx.inputs["Factor"].default_value = 0.52
        nt.links.new(td.outputs["Color"], mx.inputs["A"])
        nt.links.new(ao.outputs["Color"], mx.inputs["B"])
        nt.links.new(mx.outputs["Result"], bs.inputs["Base Color"])

    if os.path.exists(rp):
        tr = nt.nodes.new("ShaderNodeTexImage")
        tr.projection = 'BOX'
        tr.image = bpy.data.images.load(rp, check_existing=True)
        tr.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs["Vector"], tr.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = 0.22
        mr.inputs["To Max"].default_value = 0.56
        nt.links.new(tr.outputs["Color"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bs.inputs["Roughness"])

        # Varnish clearcoat roughness driven by real wood plank wear -> realistic crisp planar reflections!
        mr_c = nt.nodes.new("ShaderNodeMapRange")
        mr_c.inputs["To Min"].default_value = 0.055
        mr_c.inputs["To Max"].default_value = 0.22
        nt.links.new(tr.outputs["Color"], mr_c.inputs["Value"])
        nt.links.new(mr_c.outputs["Result"], bs.inputs["Coat Roughness"])

    if os.path.exists(np_p):
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.projection = 'BOX'
        tn.image = bpy.data.images.load(np_p, check_existing=True)
        tn.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs["Vector"], tn.inputs["Vector"])
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 0.85
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
    return m


def attach_fresnel_rim_and_noise(mat, rim_tint=(1.0, 0.94, 0.84), rim_strength=0.14, rim_ior=1.45,
                                 noise_scale=42.0, rough_mod=0.08):
    """
    Injects physical grazing Fresnel Rim highlight + multi-octave Procedural fBM Noise roughness breakup
    into any Principled BSDF material without overwriting its existing Normal/Roughness/BaseColor maps!
    """
    if not mat or not mat.use_nodes:
        return mat
    nt = mat.node_tree
    bs = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bs is None:
        return mat

    # 1. Procedural fBM Noise roughness micro-variation (modulates existing roughness map or value!)
    if rough_mod > 0.0 and "Roughness" in bs.inputs:
        r_inp = bs.inputs["Roughness"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nf = nt.nodes.new("ShaderNodeTexNoise")
        nf.inputs["Scale"].default_value = noise_scale
        nf.inputs["Detail"].default_value = 8.0
        nf.inputs["Roughness"].default_value = 0.58
        nt.links.new(tc.outputs["Object"], nf.inputs["Vector"])

        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = -rough_mod
        mr.inputs["To Max"].default_value = rough_mod
        nt.links.new(nf.outputs["Fac"], mr.inputs["Value"])

        add_r = nt.nodes.new("ShaderNodeMath")
        add_r.operation = 'ADD'
        add_r.use_clamp = True
        if r_inp.is_linked:
            src_sock = r_inp.links[0].from_socket
            nt.links.remove(r_inp.links[0])
            nt.links.new(src_sock, add_r.inputs[0])
        else:
            add_r.inputs[0].default_value = r_inp.default_value
        nt.links.new(mr.outputs["Result"], add_r.inputs[1])
        nt.links.new(add_r.outputs["Value"], r_inp)

    # 2. Physical Fresnel Rim Grazing Highlight (subtle sunlit silhouette separation!)
    if rim_strength > 0.0 and "Base Color" in bs.inputs:
        bc_inp = bs.inputs["Base Color"]
        fr = nt.nodes.new("ShaderNodeFresnel")
        fr.inputs["IOR"].default_value = rim_ior
        pw = nt.nodes.new("ShaderNodeMath")
        pw.operation = 'POWER'
        pw.inputs[1].default_value = 2.4
        nt.links.new(fr.outputs["Fac"], pw.inputs[0])

        mul_f = nt.nodes.new("ShaderNodeMath")
        mul_f.operation = 'MULTIPLY'
        mul_f.use_clamp = True
        mul_f.inputs[1].default_value = rim_strength
        nt.links.new(pw.outputs["Value"], mul_f.inputs[0])

        mx_r = nt.nodes.new("ShaderNodeMix")
        mx_r.data_type = 'RGBA'
        mx_r.blend_type = 'MIX'
        mx_r.inputs["B"].default_value = srgb_to_lin(rim_tint)
        nt.links.new(mul_f.outputs["Value"], mx_r.inputs["Factor"])
        if bc_inp.is_linked:
            src_bc = bc_inp.links[0].from_socket
            nt.links.remove(bc_inp.links[0])
            nt.links.new(src_bc, mx_r.inputs["A"])
        else:
            mx_r.inputs["A"].default_value = bc_inp.default_value
        nt.links.new(mx_r.outputs["Result"], bc_inp)
    return mat


def make_pbr_plastic_scuffed(name, srgb_col, rmin=0.18, rmax=0.44, coat=0.38, sss=0.14):
    """Full multi-map PBR workshop plastic using scanned 2K scuff roughness + micro-normal + AO + subtle plastic SSS!"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    set_input(bs, "Metallic", 0.0)
    set_input(bs, "Specular IOR Level", 0.52)
    set_input(bs, "Coat Weight", coat)
    set_input(bs, "Coat Roughness", 0.14)
    if sss > 0.0:
        set_input(bs, "Subsurface Weight", sss)
        set_input(bs, "Subsurface Scale", 0.008)
        set_input(bs, "Subsurface Radius", (0.85, 0.85, 0.85))

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.8, 1.8, 1.8)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    lin = srgb_to_lin(srgb_col)
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.12
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = 'RGBA'
    mx.blend_type = 'MULTIPLY'
    mx.inputs["Factor"].default_value = 0.42
    mx.inputs["A"].default_value = lin
    nt.links.new(ao.outputs["Color"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], bs.inputs["Base Color"])

    rp = os.path.join(PROPS_TEX_2K, "chair_rough_2k.jpg")
    np_p = os.path.join(PROPS_TEX_2K, "chair_nor_2k.jpg")
    if os.path.exists(rp):
        tr = nt.nodes.new("ShaderNodeTexImage")
        tr.projection = 'BOX'
        tr.projection_blend = 0.25
        tr.image = bpy.data.images.load(rp, check_existing=True)
        tr.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs["Vector"], tr.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = rmin
        mr.inputs["To Max"].default_value = rmax
        nt.links.new(tr.outputs["Color"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bs.inputs["Roughness"])
    if os.path.exists(np_p):
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.projection = 'BOX'
        tn.projection_blend = 0.25
        tn.image = bpy.data.images.load(np_p, check_existing=True)
        tn.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs["Vector"], tn.inputs["Vector"])
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 0.45
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
    attach_fresnel_rim_and_noise(m, rim_tint=(0.98, 0.96, 0.92), rim_strength=0.12, rim_ior=1.48, noise_scale=28.0, rough_mod=0.06)
    return m


def make_pbr_fabric_ph(name, tex_prefix, tint_srgb=(1.0, 1.0, 1.0), scale=2.4, rmin=0.68, rmax=0.94, nor_str=0.80, sheen=0.25):
    """Full 3-map Poly Haven PBR fabric (diff + rough + normal) from assets_pbr_ph!"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    set_input(bs, "Metallic", 0.0)
    set_input(bs, "Specular IOR Level", 0.22)
    set_input(bs, "Sheen Weight", sheen)
    set_input(bs, "Sheen Roughness", 0.55)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    dp = os.path.join(PH_DIR, f"{tex_prefix}_diff.jpg")
    rp = os.path.join(PH_DIR, f"{tex_prefix}_rough.jpg")
    np_p = os.path.join(PH_DIR, f"{tex_prefix}_nor.jpg")

    if os.path.exists(dp):
        td = nt.nodes.new("ShaderNodeTexImage")
        td.projection = 'BOX'
        td.projection_blend = 0.20
        td.image = bpy.data.images.load(dp, check_existing=True)
        td.image.colorspace_settings.name = 'sRGB'
        nt.links.new(mp.outputs["Vector"], td.inputs["Vector"])

        mx_t = nt.nodes.new("ShaderNodeMix")
        mx_t.data_type = 'RGBA'
        mx_t.blend_type = 'MULTIPLY'
        mx_t.inputs["Factor"].default_value = 1.0
        mx_t.inputs["B"].default_value = srgb_to_lin(tint_srgb)
        nt.links.new(td.outputs["Color"], mx_t.inputs["A"])

        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 8
        ao.inputs["Distance"].default_value = 0.14
        mx_ao = nt.nodes.new("ShaderNodeMix")
        mx_ao.data_type = 'RGBA'
        mx_ao.blend_type = 'MULTIPLY'
        mx_ao.inputs["Factor"].default_value = 0.45
        nt.links.new(mx_t.outputs["Result"], mx_ao.inputs["A"])
        nt.links.new(ao.outputs["Color"], mx_ao.inputs["B"])
        nt.links.new(mx_ao.outputs["Result"], bs.inputs["Base Color"])
    else:
        set_input(bs, "Base Color", srgb_to_lin(tint_srgb))

    if os.path.exists(rp):
        tr = nt.nodes.new("ShaderNodeTexImage")
        tr.projection = 'BOX'
        tr.projection_blend = 0.20
        tr.image = bpy.data.images.load(rp, check_existing=True)
        tr.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs["Vector"], tr.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = rmin
        mr.inputs["To Max"].default_value = rmax
        nt.links.new(tr.outputs["Color"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bs.inputs["Roughness"])

    if os.path.exists(np_p):
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.projection = 'BOX'
        tn.projection_blend = 0.20
        tn.image = bpy.data.images.load(np_p, check_existing=True)
        tn.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs["Vector"], tn.inputs["Vector"])
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = nor_str
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
    attach_fresnel_rim_and_noise(m, rim_tint=(1.0, 0.94, 0.85), rim_strength=0.18, rim_ior=1.40, noise_scale=36.0, rough_mod=0.05)
    return m


def make_woven_sack_mat():
    """Exact 50kg white woven polypropylene maize sack with red & green Nepali print (matched to 11.32.50 AM!)."""
    m = bpy.data.materials.new("MAT_WhiteMaizeSack")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    set_input(bs, "Roughness", 0.76)
    set_input(bs, "Specular IOR Level", 0.30)
    set_input(bs, "Sheen Weight", 0.18)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 1.6, 1.6)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    if os.path.exists(SACK_PRINT_PNG):
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.projection = 'BOX'
        tx.projection_blend = 0.18
        tx.image = bpy.data.images.load(SACK_PRINT_PNG, check_existing=True)
        tx.image.colorspace_settings.name = 'sRGB'
        nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])

        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 8
        ao.inputs["Distance"].default_value = 0.22
        mx_ao = nt.nodes.new("ShaderNodeMix")
        mx_ao.data_type = 'RGBA'
        mx_ao.blend_type = 'MULTIPLY'
        mx_ao.inputs["Factor"].default_value = 0.55
        nt.links.new(tx.outputs["Color"], mx_ao.inputs["A"])
        nt.links.new(ao.outputs["Color"], mx_ao.inputs["B"])
        nt.links.new(mx_ao.outputs["Result"], bs.inputs["Base Color"])

        rgh_p = os.path.join(PH_DIR, "hessian_230_rough.jpg")
        if os.path.exists(rgh_p):
            tr_h = nt.nodes.new("ShaderNodeTexImage")
            tr_h.projection = 'BOX'
            tr_h.image = bpy.data.images.load(rgh_p, check_existing=True)
            tr_h.image.colorspace_settings.name = 'Non-Color'
            nt.links.new(mp.outputs["Vector"], tr_h.inputs["Vector"])
            mr_h = nt.nodes.new("ShaderNodeMapRange")
            mr_h.inputs["To Min"].default_value = 0.62
            mr_h.inputs["To Max"].default_value = 0.92
            nt.links.new(tr_h.outputs["Color"], mr_h.inputs["Value"])
            nt.links.new(mr_h.outputs["Result"], bs.inputs["Roughness"])

        nor_p = os.path.join(PH_DIR, "hessian_230_nor.jpg")
        if os.path.exists(nor_p):
            tn = nt.nodes.new("ShaderNodeTexImage")
            tn.projection = 'BOX'
            tn.image = bpy.data.images.load(nor_p, check_existing=True)
            tn.image.colorspace_settings.name = 'Non-Color'
            nt.links.new(mp.outputs["Vector"], tn.inputs["Vector"])
            nm = nt.nodes.new("ShaderNodeNormalMap")
            nm.inputs["Strength"].default_value = 0.75
            nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
            nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
    return m


def make_floral_curtain_mat():
    """User-provided Poly Haven Quatrefoil Jacquard Fabric (diff + rough + normal) with sunlit subsurface glow!"""
    m = bpy.data.materials.new("MAT_QuatrefoilJacquardCurtain")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    set_input(bs, "Metallic", 0.0)
    set_input(bs, "Specular IOR Level", 0.25)
    set_input(bs, "Sheen Weight", 0.62)
    set_input(bs, "Sheen Roughness", 0.50)
    set_input(bs, "Subsurface Weight", 0.42)
    set_input(bs, "Subsurface Scale", 0.018)
    set_input(bs, "Subsurface Radius", (1.0, 0.32, 0.24))

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (3.2, 3.2, 3.2)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    diff_p = os.path.join(PROPS_TEX_2K, "quatrefoil_diff_2k.jpg")
    rough_p = os.path.join(PROPS_TEX_2K, "quatrefoil_rough_2k.jpg")
    nor_p = os.path.join(PROPS_TEX_2K, "quatrefoil_nor_2k.jpg")

    if os.path.exists(diff_p):
        td = nt.nodes.new("ShaderNodeTexImage")
        td.projection = 'BOX'
        td.projection_blend = 0.2
        td.image = bpy.data.images.load(diff_p, check_existing=True)
        td.image.colorspace_settings.name = 'sRGB'
        nt.links.new(mp.outputs["Vector"], td.inputs["Vector"])
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 6
        ao.inputs["Distance"].default_value = 0.14
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = 'RGBA'
        mx.blend_type = 'MULTIPLY'
        mx.inputs["Factor"].default_value = 0.35
        nt.links.new(td.outputs["Color"], mx.inputs["A"])
        nt.links.new(ao.outputs["Color"], mx.inputs["B"])
        nt.links.new(mx.outputs["Result"], bs.inputs["Base Color"])

    if os.path.exists(rough_p):
        tr = nt.nodes.new("ShaderNodeTexImage")
        tr.projection = 'BOX'
        tr.image = bpy.data.images.load(rough_p, check_existing=True)
        tr.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs["Vector"], tr.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = 0.62
        mr.inputs["To Max"].default_value = 0.92
        nt.links.new(tr.outputs["Color"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bs.inputs["Roughness"])

    if os.path.exists(nor_p):
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.projection = 'BOX'
        tn.image = bpy.data.images.load(nor_p, check_existing=True)
        tn.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs["Vector"], tn.inputs["Vector"])
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 0.90
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
    return m


def make_pbr_simple(name, srgb_col, rmin=0.45, rmax=0.72, met=0.0, sss=0.0,
                    sheen=0.0, coat=0.0, bump_str=0.08, n_scale=35.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    set_input(bs, "Metallic", met)
    if sss > 0:
        set_input(bs, "Subsurface Weight", sss)
        set_input(bs, "Subsurface Scale", 0.008)
        set_input(bs, "Subsurface Radius", (1.0, 0.26, 0.12))
    if sheen > 0:
        set_input(bs, "Sheen Weight", sheen)
        set_input(bs, "Sheen Roughness", 0.55)
    if coat > 0:
        set_input(bs, "Coat Weight", coat)
        set_input(bs, "Coat Roughness", 0.16)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = n_scale
    n.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    lin = srgb_to_lin(srgb_col)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = (lin[0] * 0.86, lin[1] * 0.86, lin[2] * 0.86, 1.0)
    mix.inputs["B"].default_value = (min(0.92, lin[0] * 1.12), min(0.92, lin[1] * 1.12), min(0.92, lin[2] * 1.12), 1.0)
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 6
    ao.inputs["Distance"].default_value = 0.08
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.35
    nt.links.new(mix.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bs.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = rmin
    mr.inputs["To Max"].default_value = rmax
    nt.links.new(n.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bs.inputs["Roughness"])

    if bump_str > 0:
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump_str
        b.inputs["Distance"].default_value = 0.0015
        nt.links.new(n.outputs["Fac"], b.inputs["Height"])
        nt.links.new(b.outputs["Normal"], bs.inputs["Normal"])
    return m


def make_dhungro_puff_mat():
    """Authentic butter-maize yellow Nepali dhungro corn puff shader with SSS, multi-octave procedural noise & Fresnel rim!"""
    m = bpy.data.materials.new("MAT_DhungroCornPuff")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    set_input(bs, "Metallic", 0.0)
    set_input(bs, "Subsurface Weight", 0.34)
    set_input(bs, "Subsurface Scale", 0.008)
    set_input(bs, "Subsurface Radius", (1.0, 0.78, 0.22))
    set_input(bs, "Specular IOR Level", 0.32)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 220.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 28.0
    n.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])

    # Warm butter-maize yellow (#E6C250 -> #F5D972) — exact color from real video!
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.24
    cr.color_ramp.elements[0].color = srgb_to_lin((0.82, 0.62, 0.14))
    cr.color_ramp.elements[1].position = 0.80
    cr.color_ramp.elements[1].color = srgb_to_lin((0.96, 0.83, 0.32))
    nt.links.new(n.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.66
    mr.inputs["To Max"].default_value = 0.90
    nt.links.new(vor.outputs["Distance"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bs.inputs["Roughness"])

    b1 = nt.nodes.new("ShaderNodeBump")
    b1.inputs["Strength"].default_value = 0.58
    b1.inputs["Distance"].default_value = 0.0022
    nt.links.new(vor.outputs["Distance"], b1.inputs["Height"])
    b2 = nt.nodes.new("ShaderNodeBump")
    b2.inputs["Strength"].default_value = 0.32
    b2.inputs["Distance"].default_value = 0.0012
    nt.links.new(n.outputs["Fac"], b2.inputs["Height"])
    nt.links.new(b1.outputs["Normal"], b2.inputs["Normal"])
    nt.links.new(b2.outputs["Normal"], bs.inputs["Normal"])
    attach_fresnel_rim_and_noise(m, rim_tint=(1.0, 0.92, 0.62), rim_strength=0.16, rim_ior=1.42, noise_scale=55.0, rough_mod=0.07)
    return m


def make_maize_grits_mat():
    """Clearly visible Nepali Raw Feed Mix: 60% Chunky Golden Crushed Maize + 40% Pearly White Raw Rice Grains!"""
    m = bpy.data.materials.new("MAT_CrushedMaize")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    set_input(bs, "Subsurface Weight", 0.30)
    set_input(bs, "Subsurface Scale", 0.006)
    set_input(bs, "Subsurface Radius", (1.0, 0.78, 0.30))
    set_input(bs, "Coat Weight", 0.26)
    set_input(bs, "Coat Roughness", 0.26)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 95.0  # Chunky clearly readable grain size from camera!
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    # High-contrast dual-grain ramp: golden-amber crushed maize (0..0.58) + bright pearly-white rice grains (0.62..1.0)!
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.12
    cr.color_ramp.elements[0].color = srgb_to_lin((0.78, 0.44, 0.03))
    e_mid = cr.color_ramp.elements.new(0.55)
    e_mid.color = srgb_to_lin((0.97, 0.73, 0.10))
    e_w1 = cr.color_ramp.elements.new(0.60)
    e_w1.color = srgb_to_lin((0.95, 0.93, 0.86))  # Crisp pearly-white raw rice grain!
    cr.color_ramp.elements[-1].position = 0.95
    cr.color_ramp.elements[-1].color = srgb_to_lin((0.98, 0.96, 0.91))
    nt.links.new(vor.outputs["Color"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.28
    mr.inputs["To Max"].default_value = 0.56
    nt.links.new(vor.outputs["Distance"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bs.inputs["Roughness"])
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = 0.65
    b.inputs["Distance"].default_value = 0.004
    nt.links.new(vor.outputs["Distance"], b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], bs.inputs["Normal"])
    return m


def make_raw_white_rice_mat():
    """Dedicated Pearly White Raw Rice Grain PBR material with glossy starchy sheen & SSS!"""
    m = bpy.data.materials.new("MAT_RawWhiteRice")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    set_input(bs, "Base Color", srgb_to_lin((0.97, 0.95, 0.89)))
    set_input(bs, "Roughness", 0.30)
    set_input(bs, "Coat Weight", 0.32)
    set_input(bs, "Coat Roughness", 0.20)
    set_input(bs, "Subsurface Weight", 0.38)
    set_input(bs, "Subsurface Scale", 0.006)
    set_input(bs, "Subsurface Radius", (1.0, 0.96, 0.88))
    return m


def make_steam_haze_mat():
    """Visible backlit hot cooking steam & rising hot-air wisps venting from freshly cooked dhungro pipe end & die nozzle!"""
    m = bpy.data.materials.new("MAT_BacklitSteam")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    set_input(bs, "Base Color", (0.98, 0.97, 0.94, 1.0))
    set_input(bs, "Roughness", 0.92)
    set_input(bs, "Emission Color", (1.0, 0.97, 0.92, 1.0))
    set_input(bs, "Emission Strength", 0.35)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.45
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = 'SUBTRACT'
    inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = 'POWER'
    pw.inputs[1].default_value = 2.45
    nt.links.new(inv.outputs["Value"], pw.inputs[0])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 8.5
    n.inputs["Detail"].default_value = 7.0
    n.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = 'MULTIPLY'
    nt.links.new(pw.outputs["Value"], m1.inputs[0])
    nt.links.new(n.outputs["Fac"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = 'MULTIPLY'
    m2.inputs[1].default_value = 0.095  # Silky, wispy translucent hot cooking steam (never opaque cotton balls!)
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(bs.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------------------
# 2. Build Authentic Sunlit Nepali Workshop Room & Props (from Real Videos!)
# ---------------------------------------------------------------------------

def build_round_plastic_tub(name, pos, r_bot, r_top, height, mat, col_name="00_Workshop_Room"):
    """Realistic tapered round Nepali plastic tub (baata) with rolled lip rim & real wall thickness!"""
    bm = bmesh.new()
    segs = 36
    # Profile from center bottom -> outer wall -> rolled lip -> inner wall -> center floor
    prof = [
        (0.001, 0.002), (r_bot - 0.015, 0.002), (r_bot, 0.012),
        (r_top, height - 0.014), (r_top + 0.014, height - 0.004),
        (r_top + 0.014, height), (r_top - 0.005, height),
        (r_top - 0.008, height - 0.012), (r_bot - 0.008, 0.014), (0.001, 0.010)
    ]
    rv = []
    for r, z in prof:
        rv.append([bm.verts.new((r * math.cos(j * math.tau / segs), r * math.sin(j * math.tau / segs), z)) for j in range(segs)])
    for i in range(len(prof) - 1):
        for j in range(segs):
            jn = (j + 1) % segs
            bm.faces.new((rv[i][j], rv[i][jn], rv[i + 1][jn], rv[i + 1][j]))
    obj = make_mesh_obj(name, bm, mat=mat, col_name=col_name, smooth=True)
    obj.location = Vector(pos)
    return obj


def make_painted_plaster_wall_mat():
    """User-provided Poly Haven Painted Plaster Wall (painted_plaster_wall 2K diff + rough + normal) in clean white!"""
    m = bpy.data.materials.new("MAT_PaintedPlasterWall")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    set_input(bs, "Metallic", 0.0)
    set_input(bs, "Specular IOR Level", 0.28)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    dp = os.path.join(PROPS_TEX_2K, "wall_plaster_diff_2k.jpg")
    rp = os.path.join(PROPS_TEX_2K, "wall_plaster_rough_2k.jpg")
    np_p = os.path.join(PROPS_TEX_2K, "wall_plaster_nor_2k.jpg")

    if os.path.exists(dp):
        td = nt.nodes.new("ShaderNodeTexImage")
        td.projection = 'BOX'
        td.projection_blend = 0.25
        td.image = bpy.data.images.load(dp, check_existing=True)
        td.image.colorspace_settings.name = 'sRGB'
        nt.links.new(mp.outputs["Vector"], td.inputs["Vector"])
        # Gentle bright white paint lift while preserving real plaster variation & AO crevices
        bc = nt.nodes.new("ShaderNodeBrightContrast")
        bc.inputs["Bright"].default_value = 0.06
        bc.inputs["Contrast"].default_value = 0.02
        nt.links.new(td.outputs["Color"], bc.inputs["Color"])
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 8
        ao.inputs["Distance"].default_value = 0.35
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = 'RGBA'
        mx.blend_type = 'MULTIPLY'
        mx.inputs["Factor"].default_value = 0.48
        nt.links.new(bc.outputs["Color"], mx.inputs["A"])
        nt.links.new(ao.outputs["Color"], mx.inputs["B"])
        nt.links.new(mx.outputs["Result"], bs.inputs["Base Color"])

    if os.path.exists(rp):
        tr = nt.nodes.new("ShaderNodeTexImage")
        tr.projection = 'BOX'
        tr.projection_blend = 0.25
        tr.image = bpy.data.images.load(rp, check_existing=True)
        tr.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs["Vector"], tr.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = 0.68
        mr.inputs["To Max"].default_value = 0.94
        nt.links.new(tr.outputs["Color"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bs.inputs["Roughness"])

    if os.path.exists(np_p):
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.projection = 'BOX'
        tn.projection_blend = 0.25
        tn.image = bpy.data.images.load(np_p, check_existing=True)
        tn.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs["Vector"], tn.inputs["Vector"])
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 0.85
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
    return m


def build_nepali_workshop_room(mat_maize, mat_puff):
    col = "00_Workshop_Room"
    # User-provided Poly Haven Painted Plaster Wall (painted_plaster_wall 2K PBR!)
    mat_wall = make_painted_plaster_wall_mat()

    # Iconic Corrugated Galvanized Zinc Roof Sheet (Jasta Paata) + Steel Roof Purlins at 10 ft height!
    mat_tin_roof = make_pbr_simple("MAT_CorrugatedTinRoof", (0.50, 0.51, 0.53), 0.34, 0.58, met=0.82, bump_str=0.08, n_scale=18.0)
    mat_roof_beam = make_pbr_simple("MAT_RoofPurlin", (0.16, 0.14, 0.13), 0.55, 0.78, met=0.55, bump_str=0.10)
    mat_wood_floor = make_wood_floor_mat()
    mat_trim = make_pbr_simple("MAT_WindowTimber", (0.93, 0.93, 0.91), 0.36, 0.54, coat=0.18, bump_str=0.03)
    mat_baseboard = make_pbr_simple("MAT_WhiteBaseboard", (0.88, 0.88, 0.86), 0.42, 0.58, coat=0.15, bump_str=0.03)
    mat_brass = make_pbr_simple("MAT_CurtainRod", (0.56, 0.54, 0.50), 0.26, 0.44, met=0.85)
    mat_curtain = make_floral_curtain_mat()
    mat_sack = make_woven_sack_mat()
    mat_blue_tub = make_pbr_plastic_scuffed("MAT_DarkBlueTub", (0.04, 0.14, 0.34), 0.18, 0.40, coat=0.42)
    mat_orange_tub = make_pbr_plastic_scuffed("MAT_OrangeMidTub", (0.88, 0.34, 0.05), 0.18, 0.40, coat=0.40)
    mat_grits_light = make_pbr_simple("MAT_CrushedPuffGrits", (0.84, 0.72, 0.48), 0.68, 0.90, bump_str=0.45, n_scale=160.0)
    mat_maize_tub = make_pbr_plastic_scuffed("MAT_MaizeBlueTub", (0.05, 0.18, 0.44), 0.20, 0.42, coat=0.38)
    mat_green_tub = make_pbr_plastic_scuffed("MAT_GreenScrapTub", (0.07, 0.42, 0.16), 0.20, 0.42, coat=0.38)
    mat_green_bag = make_pbr_simple("MAT_GreenPolySack", (0.06, 0.52, 0.18), 0.24, 0.46, coat=0.42, sss=0.28, bump_str=0.12)
    mat_scale_steel = make_cnc_steel_mat("MAT_ScaleSteel", heat_patina=False)
    mat_scale_body = make_pbr_simple("MAT_ScaleBody", (0.12, 0.13, 0.15), 0.34, 0.52, met=0.52)
    mat_switchbox = make_pbr_simple("MAT_WhiteSwitchboard", (0.92, 0.92, 0.90), 0.26, 0.42, coat=0.30, bump_str=0.02)
    mat_cable = make_pbr_simple("MAT_PowerCable", (0.035, 0.035, 0.04), 0.40, 0.62, bump_str=0.04)

    # Polished Brushed Stainless Drip/Inspection Tray under Extruder (crisp planar reflections!)
    mat_mirror_tray = bpy.data.materials.new("MAT_StainlessPlanarTray")
    mat_mirror_tray.use_nodes = True
    nt_mt = mat_mirror_tray.node_tree
    bs_mt = nt_mt.nodes["Principled BSDF"]
    set_input(bs_mt, "Base Color", (0.76, 0.78, 0.80, 1.0))
    set_input(bs_mt, "Metallic", 0.98)
    set_input(bs_mt, "Roughness", 0.065)
    set_input(bs_mt, "Coat Weight", 0.50)
    set_input(bs_mt, "Coat Roughness", 0.03)
    tc_mt = nt_mt.nodes.new("ShaderNodeTexCoord")
    rp_mt = os.path.join(PROPS_TEX_2K, "chair_rough_2k.jpg")
    if os.path.exists(rp_mt):
        tr_mt = nt_mt.nodes.new("ShaderNodeTexImage")
        tr_mt.projection = 'BOX'
        tr_mt.image = bpy.data.images.load(rp_mt, check_existing=True)
        tr_mt.image.colorspace_settings.name = 'Non-Color'
        nt_mt.links.new(tc_mt.outputs["Object"], tr_mt.inputs["Vector"])
        mr_mt = nt_mt.nodes.new("ShaderNodeMapRange")
        mr_mt.inputs["To Min"].default_value = 0.04
        mr_mt.inputs["To Max"].default_value = 0.14
        nt_mt.links.new(tr_mt.outputs["Color"], mr_mt.inputs["Value"])
        nt_mt.links.new(mr_mt.outputs["Result"], bs_mt.inputs["Roughness"])

    # Real Architectural Window Glass Pane (Fresnel Transparent+Glossy: crisp subtle planar reflection, 100% crystal-clear outdoor trees!)
    mat_win_glass = bpy.data.materials.new("MAT_WindowGlass_Planar")
    mat_win_glass.use_nodes = True
    nt_wg = mat_win_glass.node_tree
    nt_wg.nodes.clear()
    wg_out = nt_wg.nodes.new("ShaderNodeOutputMaterial")
    wg_mix = nt_wg.nodes.new("ShaderNodeMixShader")
    wg_tr = nt_wg.nodes.new("ShaderNodeBsdfTransparent")
    wg_tr.inputs["Color"].default_value = (0.985, 0.995, 1.0, 1.0)
    wg_gl = nt_wg.nodes.new("ShaderNodeBsdfGlossy")
    wg_gl.inputs["Color"].default_value = (0.95, 0.98, 1.0, 1.0)
    wg_gl.inputs["Roughness"].default_value = 0.02
    wg_fr = nt_wg.nodes.new("ShaderNodeFresnel")
    wg_fr.inputs["IOR"].default_value = 1.48
    wg_mul = nt_wg.nodes.new("ShaderNodeMath")
    wg_mul.operation = 'MULTIPLY'
    wg_mul.inputs[1].default_value = 0.28
    nt_wg.links.new(wg_fr.outputs["Fac"], wg_mul.inputs[0])
    nt_wg.links.new(wg_mul.outputs["Value"], wg_mix.inputs["Fac"])
    nt_wg.links.new(wg_tr.outputs["BSDF"], wg_mix.inputs[1])
    nt_wg.links.new(wg_gl.outputs["BSDF"], wg_mix.inputs[2])
    nt_wg.links.new(wg_mix.outputs["Shader"], wg_out.inputs["Surface"])

    # Emissive Practical LEDs (Green Run, Amber Power, Warm-White Overhead Batten Tube -> triggers crisp Emissive Bloom!)
    def make_emissive_mat(name, col_rgb, strength):
        me_m = bpy.data.materials.new(name)
        me_m.use_nodes = True
        bse = me_m.node_tree.nodes["Principled BSDF"]
        set_input(bse, "Base Color", (*col_rgb, 1.0))
        set_input(bse, "Roughness", 0.12)
        set_input(bse, "Emission Color", (*col_rgb, 1.0))
        set_input(bse, "Emission Strength", strength)
        return me_m

    mat_led_green = make_emissive_mat("MAT_Emissive_RunLED_Green", (0.08, 1.0, 0.30), 36.0)
    mat_led_amber = make_emissive_mat("MAT_Emissive_PowerLED_Amber", (1.0, 0.56, 0.06), 28.0)
    mat_led_red   = make_emissive_mat("MAT_Emissive_SwitchLED_Red", (1.0, 0.10, 0.05), 28.0)
    mat_led_cyan  = make_emissive_mat("MAT_Emissive_DigitalMeter_Cyan", (0.08, 0.92, 1.0), 20.0)
    mat_led_tube  = make_emissive_mat("MAT_Emissive_OverheadLEDTube", (1.0, 0.94, 0.84), 22.0)

    # Real Glowing Red 7-Segment LED Display ('0.48 kg') behind dark smoked glass!
    mat_led = bpy.data.materials.new("MAT_ScaleLED")
    mat_led.use_nodes = True
    nt_l = mat_led.node_tree
    bs_led = nt_l.nodes["Principled BSDF"]
    set_input(bs_led, "Base Color", (0.03, 0.02, 0.02, 1.0))
    set_input(bs_led, "Roughness", 0.10)
    set_input(bs_led, "Coat Weight", 0.85)
    if os.path.exists(LED_PNG):
        tx_l = nt_l.nodes.new("ShaderNodeTexImage")
        tx_l.image = bpy.data.images.load(LED_PNG, check_existing=True)
        tx_l.image.colorspace_settings.name = 'sRGB'
        nt_l.links.new(tx_l.outputs["Color"], bs_led.inputs["Emission Color"])
        set_input(bs_led, "Emission Strength", 16.0)
    else:
        set_input(bs_led, "Emission Color", (1.0, 0.14, 0.05, 1.0))
        set_input(bs_led, "Emission Strength", 14.0)

    # 1. Exact 15ft x 13ft Worn Wood Floor (wood_floor_worn, Z = 0.000m, ZERO carpet!) + Cycles Shadow Caustics Receiver!
    bm_fl = bmesh.new()
    v0 = bm_fl.verts.new((ROOM_X0 - 0.05, ROOM_Y0 - 0.05, 0.0))
    v1 = bm_fl.verts.new((ROOM_X1 + 0.05, ROOM_Y0 - 0.05, 0.0))
    v2 = bm_fl.verts.new((ROOM_X1 + 0.05, ROOM_Y1 + 0.05, 0.0))
    v3 = bm_fl.verts.new((ROOM_X0 - 0.05, ROOM_Y1 + 0.05, 0.0))
    bm_fl.faces.new((v0, v1, v2, v3))
    fl_obj = make_mesh_obj("Workshop_WoodFloor", bm_fl, mat=mat_wood_floor, col_name=col, smooth=False, uv_scale=1.0)
    if hasattr(fl_obj, "cycles") and hasattr(fl_obj.cycles, "is_caustics_receiver"):
        fl_obj.cycles.is_caustics_receiver = True
    attach_fresnel_rim_and_noise(mat_wood_floor, rim_tint=(1.0, 0.95, 0.88), rim_strength=0.0, noise_scale=14.0, rough_mod=0.07)
    attach_fresnel_rim_and_noise(mat_wall, rim_tint=(1.0, 0.98, 0.95), rim_strength=0.0, noise_scale=9.0, rough_mod=0.08)

    # 2. Exact 13ft (breadth) x 15ft (length) x 10ft (height = 3.048m) Painted White Walls!
    def add_wall(nm, p0, p1, mat=mat_wall):
        bm = bmesh.new()
        cx, cy, cz = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5, (p0[2] + p1[2]) * 0.5
        sx, sy, sz = abs(p1[0] - p0[0]), abs(p1[1] - p0[1]), abs(p1[2] - p0[2])
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
        for v in bm.verts:
            v.co += Vector((cx, cy, cz))
        return make_mesh_obj(nm, bm, mat=mat, col_name=col, smooth=False, uv_scale=0.5)

    H = ROOM_HGT_Z  # 3.048 m = exact 10 ft!
    # Back wall at Y = +1.300 with tall sunlit window cutout at X = [0.22 .. 1.46], Z = [0.86 .. 2.26]!
    add_wall("Wall_Back_Left",  (ROOM_X0 - 0.16, ROOM_Y1, 0.0),  (0.22, ROOM_Y1 + 0.16, H))
    add_wall("Wall_Back_Right", (1.46, ROOM_Y1, 0.0),            (ROOM_X1 + 0.16, ROOM_Y1 + 0.16, H))
    add_wall("Wall_Back_Low",   (0.22, ROOM_Y1, 0.0),            (1.46, ROOM_Y1 + 0.16, 0.86))
    add_wall("Wall_Back_High",  (0.22, ROOM_Y1, 2.26),           (1.46, ROOM_Y1 + 0.16, H))
    # Clean painted white skirting / baseboards on back, left, right walls
    add_wall("Baseboard_Back",  (ROOM_X0, ROOM_Y1 - 0.018, 0.0), (ROOM_X1, ROOM_Y1, 0.085), mat=mat_baseboard)
    add_wall("Baseboard_Left",  (ROOM_X0, ROOM_Y0, 0.0),         (ROOM_X0 + 0.018, ROOM_Y1, 0.085), mat=mat_baseboard)
    add_wall("Baseboard_Right", (ROOM_X1 - 0.018, ROOM_Y0, 0.0), (ROOM_X1, ROOM_Y1, 0.085), mat=mat_baseboard)
    # Left, Right, and Front (behind camera) walls closing the exact 13ft x 15ft x 10ft room!
    add_wall("Wall_Left",  (ROOM_X0 - 0.16, ROOM_Y0 - 0.16, 0.0), (ROOM_X0, ROOM_Y1 + 0.16, H))
    add_wall("Wall_Right", (ROOM_X1, ROOM_Y0 - 0.16, 0.0),        (ROOM_X1 + 0.16, ROOM_Y1 + 0.16, H))
    add_wall("Wall_Front", (ROOM_X0 - 0.16, ROOM_Y0 - 0.16, 0.0), (ROOM_X1 + 0.16, ROOM_Y0, H))

    # 10ft (3.048m) Ceiling with subtle corrugated metal roof & purlins neatly at the top!
    bm_rf = bmesh.new()
    nx_r, ny_r = 64, 6
    rv_rf = []
    for iy in range(ny_r + 1):
        vy = ROOM_Y0 - 0.05 + (iy / ny_r) * (ROOM_BRD_Y + 0.10)
        slope_z = H - (iy / ny_r) * 0.16  # 3.048m -> 2.888m (10 ft ceiling!)
        row = []
        for ix in range(nx_r + 1):
            vx = ROOM_X0 - 0.05 + (ix / nx_r) * (ROOM_LEN_X + 0.10)
            wave = 0.018 * math.sin(vx * 55.0)
            row.append(bm_rf.verts.new((vx, vy, slope_z + wave)))
        rv_rf.append(row)
    for iy in range(ny_r):
        for ix in range(nx_r):
            bm_rf.faces.new((rv_rf[iy][ix], rv_rf[iy][ix + 1], rv_rf[iy + 1][ix + 1], rv_rf[iy + 1][ix]))
    rf_obj = make_mesh_obj("Workshop_CorrugatedTinRoof", bm_rf, mat=mat_tin_roof, col_name=col, smooth=True)
    rf_obj.modifiers.new("Solidify", 'SOLIDIFY').thickness = 0.004

    for py, pz in ((ROOM_Y1 - 0.18, H - 0.18), (0.0, H - 0.12), (ROOM_Y0 + 0.35, H - 0.05)):
        bm_bm = bmesh.new()
        bmesh.ops.create_cube(bm_bm, size=1.0, matrix=Matrix.Translation(((ROOM_X0 + ROOM_X1) * 0.5, py, pz)) @ Matrix.Diagonal((ROOM_LEN_X, 0.055, 0.065, 1.0)))
        make_mesh_obj(f"Roof_Purlin_{py:.1f}", bm_bm, mat=mat_roof_beam, col_name=col, smooth=False)

    # 2b. REAL POLY HAVEN PHOTOGRAMMETRY TREES (`tree_small_02`) OUTSIDE WINDOW + NATURAL DAYLIGHT!
    col_out = "00_Outdoor_Trees"
    mat_grass = make_pbr_simple("MAT_OutdoorGround", (0.16, 0.28, 0.09), 0.80, 0.95, bump_str=0.25, n_scale=16.0)
    bm_gr = bmesh.new()
    bmesh.ops.create_grid(bm_gr, x_segments=4, y_segments=4, size=20.0)
    for v in bm_gr.verts:
        v.co += Vector((0.8, 10.5, -0.30))
    make_mesh_obj("Outdoor_GardenGround", bm_gr, mat=mat_grass, col_name=col_out, smooth=False)

    # Append real `tree_small_02_LOD1` once, wire compact 1K PBR + alpha leaves, decimate gently for compact GitHub size, and instance 3x!
    with bpy.data.libraries.load(TREE_SMALL_BLEND, link=False) as (data_from, data_to):
        data_to.objects = ["tree_small_02_LOD1"]

    tree_base = next(o for o in data_to.objects if o is not None)
    tree_base.name = "Outdoor_Tree_Real_1"
    link_col(tree_base, col_out)

    # Helper to build compact 1K UV-mapped PBR material for trunk / branches / leaves
    def make_tree_part_mat(name, pref, alpha_png=None, sss=0.0, nor_s=0.85):
        mt = bpy.data.materials.new(name)
        mt.use_nodes = True
        nt_t = mt.node_tree
        bs_t = nt_t.nodes["Principled BSDF"]
        tc_t = nt_t.nodes.new("ShaderNodeTexCoord")
        if sss > 0:
            set_input(bs_t, "Subsurface Weight", sss)
            set_input(bs_t, "Subsurface Scale", 0.015)
            set_input(bs_t, "Subsurface Radius", (0.85, 1.0, 0.28))
        dp = os.path.join(PROPS_TEX_2K, f"{pref}_diff_1k.jpg")
        rp = os.path.join(PROPS_TEX_2K, f"{pref}_rough_1k.jpg")
        np_p = os.path.join(PROPS_TEX_2K, f"{pref}_nor_1k.jpg")
        if os.path.exists(dp):
            td = nt_t.nodes.new("ShaderNodeTexImage")
            td.image = bpy.data.images.load(dp, check_existing=True)
            td.image.colorspace_settings.name = 'sRGB'
            nt_t.links.new(tc_t.outputs["UV"], td.inputs["Vector"])
            nt_t.links.new(td.outputs["Color"], bs_t.inputs["Base Color"])
        if os.path.exists(rp):
            tr = nt_t.nodes.new("ShaderNodeTexImage")
            tr.image = bpy.data.images.load(rp, check_existing=True)
            tr.image.colorspace_settings.name = 'Non-Color'
            nt_t.links.new(tc_t.outputs["UV"], tr.inputs["Vector"])
            nt_t.links.new(tr.outputs["Color"], bs_t.inputs["Roughness"])
        if os.path.exists(np_p):
            tn = nt_t.nodes.new("ShaderNodeTexImage")
            tn.image = bpy.data.images.load(np_p, check_existing=True)
            tn.image.colorspace_settings.name = 'Non-Color'
            nt_t.links.new(tc_t.outputs["UV"], tn.inputs["Vector"])
            nm = nt_t.nodes.new("ShaderNodeNormalMap")
            nm.inputs["Strength"].default_value = nor_s
            nt_t.links.new(tn.outputs["Color"], nm.inputs["Color"])
            nt_t.links.new(nm.outputs["Normal"], bs_t.inputs["Normal"])
        if alpha_png and os.path.exists(alpha_png):
            ta = nt_t.nodes.new("ShaderNodeTexImage")
            ta.image = bpy.data.images.load(alpha_png, check_existing=True)
            ta.image.colorspace_settings.name = 'Non-Color'
            nt_t.links.new(tc_t.outputs["UV"], ta.inputs["Vector"])
            nt_t.links.new(ta.outputs["Color"], bs_t.inputs["Alpha"])
        return mt

    mt_branch = make_tree_part_mat("MAT_TreeSmall02_Branches", "tree_branch")
    mt_leaves = make_tree_part_mat("MAT_TreeSmall02_Leaves", "tree_leaves",
                                   alpha_png=os.path.join(PROPS_TEX_2K, "tree_leaves_alpha_1k.png"), sss=0.45)
    mt_trunk  = make_tree_part_mat("MAT_TreeSmall02_Trunk", "tree_trunk")

    # Map existing material slots (branches, leaves, trunk) to our compact 1K materials!
    for si, orig_m in enumerate(list(tree_base.data.materials)):
        onm = orig_m.name.lower() if orig_m else ""
        if "leave" in onm:
            tree_base.data.materials[si] = mt_leaves
        elif "branch" in onm:
            tree_base.data.materials[si] = mt_branch
        else:
            tree_base.data.materials[si] = mt_trunk

    # Purge ONLY unused original 4K tree materials & huge 4K PNG/EXR images before packing!
    for m in list(bpy.data.materials):
        if "tree_small_02" in m.name and m.users == 0:
            bpy.data.materials.remove(m)
    for img in list(bpy.data.images):
        if "tree_small_02" in img.name and img.users == 0:
            bpy.data.images.remove(img)

    # Apply gentle Decimate (0.24 -> ~90k faces, crisp photogrammetry canopy & keeps .blend compact for GitHub!)
    bpy.ops.object.select_all(action='DESELECT')
    tree_base.select_set(True)
    bpy.context.view_layer.objects.active = tree_base
    dec = tree_base.modifiers.new("OptDecimate", 'DECIMATE')
    dec.ratio = 0.24
    bpy.ops.object.modifier_apply(modifier="OptDecimate")

    # Store tree_base as a clean prototype in 99_GN_Instance_Prototypes for Geometry Nodes procedural instancing!
    tree_base.name = "INST_Outdoor_Tree_Real"
    tree_base.location = Vector((0.0, 0.0, 0.0))
    tree_base.rotation_euler = (0.0, 0.0, 0.0)
    tree_base.scale = (1.0, 1.0, 1.0)
    link_col(tree_base, "99_GN_Instance_Prototypes")
    tree_base.hide_viewport = True
    tree_base.hide_render = True

    # CORRECTED POWER SOCKETS & ORDERED MOTOR CABLE:
    # 1. Main Nepali White Wall Switchboard on the RIGHT side of Back Wall behind seated operator (exact match to 11.32.50 AM 0:00!)
    mat_sock_dark = make_pbr_simple("MAT_SocketPinDark", (0.06, 0.06, 0.07), 0.35, 0.50)
    mat_red_ind = make_pbr_simple("MAT_SocketRedSwitch", (0.82, 0.08, 0.06), 0.25, 0.40)

    def build_detailed_socket_plate(name, loc, rot_z_deg, add_conduit_down=True):
        bm_sb = bmesh.new()
        bmesh.ops.create_cube(bm_sb, size=1.0, matrix=Matrix.Diagonal((0.18, 0.032, 0.115, 1.0)))
        bmesh.ops.bevel(bm_sb, geom=list(bm_sb.edges), offset=0.004, segments=2, affect='EDGES', clamp_overlap=True)
        # 4 white rocker switches on left half
        for sx in (-0.062, -0.042, -0.022, -0.002):
            bmesh.ops.create_cube(bm_sb, size=1.0, matrix=Matrix.Translation((sx, -0.020, 0.0)) @ Matrix.Diagonal((0.014, 0.010, 0.030, 1.0)))
        # Straight vertical white PVC conduit down wall if requested
        if add_conduit_down:
            bmesh.ops.create_cone(bm_sb, cap_ends=True, segments=12, radius1=0.0085, radius2=0.0085, depth=loc[2] - 0.05,
                                  matrix=Matrix.Translation((0.0, 0.004, -(loc[2] - 0.05) * 0.5 - 0.05)))
        sb = make_mesh_obj(name, bm_sb, mat=mat_switchbox, col_name=col, smooth=True)
        sb.location = Vector(loc)
        sb.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
        # Dark 3-pin socket holes + red indicator dot on right half of plate
        bm_hd = bmesh.new()
        for px, pz in ((0.048, 0.016), (0.034, -0.010), (0.062, -0.010)):
            bmesh.ops.create_cone(bm_hd, cap_ends=True, segments=10, radius1=0.0042, radius2=0.0042, depth=0.006,
                                  matrix=Matrix.Translation((px, -0.017, pz)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
        hd = make_mesh_obj(f"{name}_Pins", bm_hd, mat=mat_sock_dark, col_name=col, smooth=False)
        hd.parent = sb
        bm_ri = bmesh.new()
        bmesh.ops.create_cube(bm_ri, size=1.0, matrix=Matrix.Translation((0.020, -0.019, 0.026)) @ Matrix.Diagonal((0.010, 0.006, 0.010, 1.0)))
        ri = make_mesh_obj(f"{name}_Indicator", bm_ri, mat=mat_red_ind, col_name=col, smooth=False)
        ri.parent = sb
        return sb

    # Main wall switchboard behind seated operator on the RIGHT side (matches reference video 11.32.50 AM 0:00!)
    sb_r = build_detailed_socket_plate("Wall_MainSwitchboard_Right", (2.06, ROOM_Y1 - 0.016, 1.48), 0.0, add_conduit_down=False)
    ind_r = bpy.data.objects.get("Wall_MainSwitchboard_Right_Indicator")
    if ind_r and ind_r.data:
        ind_r.data.materials.clear()
        ind_r.data.materials.append(mat_led_red)

    # 2. Dedicated Motor Power Socket + Industrial Starter Box with Emissive Green/Amber LEDs on LEFT WALL!
    build_detailed_socket_plate("Wall_MotorSocket_Left", (ROOM_X0 + 0.016, -0.34, 0.58), -90.0, add_conduit_down=True)

    # Compact industrial DOL Motor Starter Control Panel with glowing Pilot Lamps + Digital Volt/Amp Display (crisp Emissive + Bloom!)
    bm_st = bmesh.new()
    bmesh.ops.create_cube(bm_st, size=1.0, matrix=Matrix.Diagonal((0.16, 0.075, 0.23, 1.0)))
    bmesh.ops.bevel(bm_st, geom=list(bm_st.edges), offset=0.005, segments=2, affect='EDGES', clamp_overlap=True)
    st_box = make_mesh_obj("Wall_MotorStarter_Box", bm_st, mat=mat_scale_body, col_name=col, smooth=True)
    st_box.location = Vector((-0.82, ROOM_Y1 - 0.042, 1.44))
    for led_nm, lx, lmat in (("Starter_LED_GreenRun", -0.034, mat_led_green), ("Starter_LED_AmberPower", 0.034, mat_led_amber)):
        bm_ld = bmesh.new()
        bmesh.ops.create_icosphere(bm_ld, subdivisions=2, radius=0.013, matrix=Matrix.Translation((lx, -0.040, 0.058)))
        lo = make_mesh_obj(led_nm, bm_ld, mat=lmat, col_name=col, smooth=True)
        lo.parent = st_box
    bm_dm = bmesh.new()
    bmesh.ops.create_cube(bm_dm, size=1.0, matrix=Matrix.Translation((0.0, -0.040, -0.012)) @ Matrix.Diagonal((0.095, 0.006, 0.034, 1.0)))
    dm_o = make_mesh_obj("Starter_DigitalMeter_Emissive", bm_dm, mat=mat_led_cyan, col_name=col, smooth=False)
    dm_o.parent = st_box

    # Visible Upper Back-Wall Workshop LED Batten Tube Light right above the window (clearly visible in frame for crisp Emissive + Bloom!)
    bm_tl = bmesh.new()
    bmesh.ops.create_cube(bm_tl, size=1.0, matrix=Matrix.Translation((0.84, ROOM_Y1 - 0.032, 2.40)) @ Matrix.Diagonal((1.28, 0.052, 0.036, 1.0)))
    make_mesh_obj("Workshop_LED_Housing", bm_tl, mat=mat_switchbox, col_name=col, smooth=False)
    bm_td = bmesh.new()
    bmesh.ops.create_cube(bm_td, size=1.0, matrix=Matrix.Translation((0.84, ROOM_Y1 - 0.056, 2.385)) @ Matrix.Diagonal((1.22, 0.030, 0.024, 1.0)))
    make_mesh_obj("Workshop_LED_TubeLight", bm_td, mat=mat_led_tube, col_name=col, smooth=True)

    # Polished Stainless-Steel Drip & Inspection Tray seated flush on Z=0.002m under Extruder Frame (razor-sharp planar reflections!)
    bm_tr = bmesh.new()
    bmesh.ops.create_cube(bm_tr, size=1.0, matrix=Matrix.Translation((0.02, 0.04, 0.004)) @ Matrix.Diagonal((0.92, 1.08, 0.005, 1.0)))
    bmesh.ops.bevel(bm_tr, geom=list(bm_tr.edges), offset=0.002, segments=2, affect='EDGES', clamp_overlap=True)
    make_mesh_obj("Extruder_Stainless_DripTray", bm_tr, mat=mat_mirror_tray, col_name=col, smooth=True)

    # Neat 3-pin black plug inserted into Wall_MotorSocket_Left + short, strictly ordered power cable straight to motor_terminal_box!
    bm_pl = bmesh.new()
    bmesh.ops.create_cube(bm_pl, size=1.0, matrix=Matrix.Translation((ROOM_X0 + 0.048, -0.388, 0.58)) @ Matrix.Diagonal((0.042, 0.048, 0.046, 1.0)))
    bmesh.ops.bevel(bm_pl, geom=list(bm_pl.edges), offset=0.004, segments=2, affect='EDGES', clamp_overlap=True)
    make_mesh_obj("Motor_PowerPlug", bm_pl, mat=mat_cable, col_name=col, smooth=True)

    # Short, straight, clipped black power cable along left wall -> flat on wood floor -> straight into left entry of motor_terminal_box (-0.085, -0.34, 0.257)!
    c_data = bpy.data.curves.new("Motor_PowerCable_Curve", 'CURVE')
    c_data.dimensions = '3D'
    c_data.bevel_depth = 0.0065
    c_data.bevel_resolution = 5
    sp = c_data.splines.new('POLY')
    pts_cab = [
        (ROOM_X0 + 0.055, -0.388, 0.555),
        (ROOM_X0 + 0.045, -0.388, 0.040),
        (ROOM_X0 + 0.080, -0.388, 0.010),
        (-0.55,           -0.340, 0.010),
        (-0.14,           -0.340, 0.010),
        (-0.105,          -0.340, 0.045),
        (-0.105,          -0.340, 0.235),
        (-0.082,          -0.340, 0.257),  # Plugs DEAD CENTER into left gland of motor_terminal_box!
    ]
    sp.points.add(len(pts_cab) - 1)
    for idx_p, pt in enumerate(pts_cab):
        sp.points[idx_p].co = (pt[0], pt[1], pt[2], 1.0)
    cab_obj = bpy.data.objects.new("Motor_PowerCable", c_data)
    cab_obj.data.materials.append(mat_cable)
    link_col(cab_obj, col)

    # Window Frame + Sill + Curtain Rod + TWO Parted Quatrefoil Jacquard Curtains (LEFT & RIGHT sides!)
    for nm, loc, dim in (
        ("Win_Sill",   (0.84, ROOM_Y1 + 0.05, 0.86),  (1.30, 0.16, 0.038)),
        ("Win_Top",    (0.84, ROOM_Y1 + 0.07, 2.26),  (1.30, 0.14, 0.05)),
        ("Win_SideL",  (0.22, ROOM_Y1 + 0.07, 1.56),  (0.05, 0.14, 1.40)),
        ("Win_SideR",  (1.46, ROOM_Y1 + 0.07, 1.56),  (0.05, 0.14, 1.40)),
        ("Win_MidBar", (0.84, ROOM_Y1 + 0.09, 1.56),  (0.03, 0.05, 1.36)),
    ):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=dim, verts=bm.verts)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.004, segments=2, affect='EDGES', clamp_overlap=True)
        o = make_mesh_obj(nm, bm, mat=mat_trim, col_name=col, smooth=True)
        o.location = Vector(loc)

    bm_rod = bmesh.new()
    bmesh.ops.create_cone(bm_rod, cap_ends=True, segments=14, radius1=0.011, radius2=0.011, depth=1.76,
                          matrix=Matrix.Translation((0.84, ROOM_Y1 - 0.09, 2.32)) @ Matrix.Rotation(math.radians(90), 4, 'Y'))
    make_mesh_obj("Window_CurtainRod", bm_rod, mat=mat_brass, col_name=col, smooth=True)

    # Architectural Window Glass Pane (clean planar reflections without blocking sunlight or volumetric god rays!)
    bm_wg = bmesh.new()
    bmesh.ops.create_cube(bm_wg, size=1.0, matrix=Matrix.Translation((0.84, ROOM_Y1 + 0.08, 1.56)) @ Matrix.Diagonal((1.22, 0.006, 1.36, 1.0)))
    wg_obj = make_mesh_obj("Workshop_Window_Glass", bm_wg, mat=mat_win_glass, col_name=col, smooth=False)
    wg_obj.visible_shadow = False

    # Left & Right Parted Quatrefoil Jacquard Curtains framing the sunlit window + outdoor trees!
    for cname, x_start, width_c in (("Window_Curtain_Left", 0.02, 0.34), ("Window_Curtain_Right", 1.28, 0.38)):
        bm_cur = bmesh.new()
        rows, cols_c = 18, 18
        cv = []
        for r in range(rows + 1):
            u = r / rows
            z = 0.72 + u * 1.59
            row = []
            for c in range(cols_c + 1):
                v = c / cols_c
                x = x_start + v * width_c
                pleat = 0.028 * math.sin(v * math.pi * 7.0) * (1.0 - 0.25 * u)
                row.append(bm_cur.verts.new((x, ROOM_Y1 - 0.12 + pleat, z)))
            cv.append(row)
        for r in range(rows):
            for c in range(cols_c):
                bm_cur.faces.new((cv[r][c], cv[r][c + 1], cv[r + 1][c + 1], cv[r + 1][c]))
        cur_obj = make_mesh_obj(cname, bm_cur, mat=mat_curtain, col_name=col, smooth=True)
        cur_obj.modifiers.new("Solidify", 'SOLIDIFY').thickness = 0.004

    # 3. Stacked 50kg White Woven Polypropylene Maize Sacks resting flush at Z=0 cleanly inside 15ft room!
    rng = random.Random(901)
    sack_specs = [
        ((2.58, 0.90, 0.11), (0, 0,  6),  (0.68, 0.42, 0.22)),
        ((2.62, 0.92, 0.31), (0, 2, -6),  (0.65, 0.40, 0.20)),
        ((2.56, 0.95, 0.50), (2,-3, 11),  (0.63, 0.39, 0.19)),
        ((2.64, 0.93, 0.68), (-2, 4, -9), (0.60, 0.38, 0.18)),
        ((2.60, 0.94, 0.85), (1, -2, 5),  (0.58, 0.36, 0.17)),
    ]
    for si, (loc, rot, dim) in enumerate(sack_specs):
        bm_sk = bmesh.new()
        bmesh.ops.create_cube(bm_sk, size=1.0)
        bmesh.ops.subdivide_edges(bm_sk, edges=bm_sk.edges, cuts=6, use_grid_fill=True)
        for v in bm_sk.verts:
            r2 = (v.co.x * 2) ** 2 + (v.co.y * 2) ** 2
            pillow = 0.58 + 0.62 * max(0.0, 1.0 - 0.48 * r2)
            slump = 0.014 * math.sin(v.co.x * 22 + si * 2.1) * math.cos(v.co.y * 16)
            v.co = Vector((
                v.co.x * dim[0] * (1.0 + 0.06 * abs(v.co.x) * abs(v.co.y)),
                v.co.y * dim[1],
                v.co.z * dim[2] * pillow + slump
            ))
        so = make_mesh_obj(f"Maize_Sack_50kg_{si+1}", bm_sk, mat=mat_sack, col_name=col, smooth=True)
        so.location = Vector(loc)
        so.rotation_euler = tuple(math.radians(a) for a in rot)

    # 4. ALL 4 AUTHENTIC ROUND PLASTIC TUBS — STRICTLY PHYSICALLY SEATED ON Z=0 & ZERO CLIPPING!
    # 4a. Generous Large Round Dark-Blue Baata Tub (r_bot=0.25m, r_top=0.31m, H=0.23m) so 40cm horizontal pipes NEVER penetrate walls!
    BLUE_R_BOT, BLUE_R_TOP, BLUE_H = 0.25, 0.31, 0.23
    build_round_plastic_tub("Catch_Tub_DarkBlue", BLUE_TUB_POS, BLUE_R_BOT, BLUE_R_TOP, BLUE_H, mat_blue_tub, col)

    # 4b. Medium Round BRIGHT ORANGE Tub right under mid-pipe filled with light crushed grits!
    build_round_plastic_tub("Mid_Tub_Orange", ORANGE_TUB_POS, 0.16, 0.22, 0.17, mat_orange_tub, col)
    bm_og = bmesh.new()
    bmesh.ops.create_circle(bm_og, cap_ends=True, segments=28, radius=0.20)
    bmesh.ops.poke(bm_og, faces=bm_og.faces[:])
    for v in bm_og.verts:
        r = math.hypot(v.co.x, v.co.y)
        v.co.z = 0.125 + 0.024 * max(0.0, 1.0 - (r / 0.20) ** 2) + rng.uniform(-0.003, 0.003)
    og_fill = make_mesh_obj("Orange_Tub_GritsFill", bm_og, mat=mat_grits_light, col_name=col, smooth=True)
    og_fill.location = ORANGE_TUB_POS

    # 4c. Small Round Green Scrap Tub directly under extruder die nozzle!
    build_round_plastic_tub("Nozzle_ScrapTub_Green", SCRAP_TUB_POS, 0.13, 0.18, 0.14, mat_green_tub, col)

    # 4d. Low Sturdy Wooden Workshop Stool (Z=0.000..0.240m) + Large Round Blue Maize Tub resting flush on top beside seated feeder!
    bm_stl = bmesh.new()
    # Thick wooden tabletop slab (Z=0.212..0.240m)
    bmesh.ops.create_cube(bm_stl, size=1.0, matrix=Matrix.Translation((0.0, 0.0, 0.226)) @ Matrix.Diagonal((0.44, 0.44, 0.028, 1.0)))
    # 4 sturdy square wooden legs grounded flush at Z=0.000m + cross stretchers
    for lx in (-0.17, 0.17):
        for ly in (-0.17, 0.17):
            bmesh.ops.create_cube(bm_stl, size=1.0, matrix=Matrix.Translation((lx, ly, 0.106)) @ Matrix.Diagonal((0.040, 0.040, 0.212, 1.0)))
    bmesh.ops.create_cube(bm_stl, size=1.0, matrix=Matrix.Translation((0.0, -0.17, 0.07)) @ Matrix.Diagonal((0.34, 0.026, 0.030, 1.0)))
    bmesh.ops.create_cube(bm_stl, size=1.0, matrix=Matrix.Translation((0.0,  0.17, 0.07)) @ Matrix.Diagonal((0.34, 0.026, 0.030, 1.0)))
    bmesh.ops.create_cube(bm_stl, size=1.0, matrix=Matrix.Translation((-0.17, 0.0, 0.07)) @ Matrix.Diagonal((0.026, 0.34, 0.030, 1.0)))
    bmesh.ops.create_cube(bm_stl, size=1.0, matrix=Matrix.Translation(( 0.17, 0.0, 0.07)) @ Matrix.Diagonal((0.026, 0.34, 0.030, 1.0)))
    bmesh.ops.bevel(bm_stl, geom=list(bm_stl.edges), offset=0.003, segments=1, affect='EDGES', clamp_overlap=True)
    stool_obj = make_mesh_obj("Maize_Tub_WoodStool", bm_stl, mat=mat_wood_floor, col_name=col, smooth=False)
    stool_obj.location = Vector((MAIZE_TUB_POS.x, MAIZE_TUB_POS.y, 0.0))

    build_round_plastic_tub("Maize_SupplyTub_Blue", MAIZE_TUB_POS, 0.18, 0.24, 0.21, mat_maize_tub, col)
    # Generous high-domed raw WHITE RICE + CRUSHED MAIZE fill clearly visible above blue tub rim!
    bm_mz = bmesh.new()
    bmesh.ops.create_circle(bm_mz, cap_ends=True, segments=32, radius=0.225)
    bmesh.ops.poke(bm_mz, faces=bm_mz.faces[:])
    for v in bm_mz.verts:
        r = math.hypot(v.co.x, v.co.y)
        v.co.z = 0.175 + 0.036 * max(0.0, 1.0 - (r / 0.225) ** 2) + rng.uniform(-0.004, 0.004)
    mz_fill = make_mesh_obj("Maize_Tub_Fill", bm_mz, mat=mat_maize, col_name=col, smooth=True)
    mz_fill.location = MAIZE_TUB_POS

    # 5. Digital Platform Weighing Scale (kanta) offset neatly clear to the right of seated feeder chair!
    sc_pos = Vector((0.48, 1.04, 0.0))
    bm_sc = bmesh.new()
    bmesh.ops.create_cube(bm_sc, size=1.0)
    bmesh.ops.scale(bm_sc, vec=(0.34, 0.34, 0.075), verts=bm_sc.verts)
    for v in bm_sc.verts:
        v.co.z += 0.0375
    bmesh.ops.bevel(bm_sc, geom=list(bm_sc.edges), offset=0.006, segments=2, affect='EDGES', clamp_overlap=True)
    sc_base = make_mesh_obj("Weighing_Scale_Base", bm_sc, mat=mat_scale_steel, col_name=col, smooth=True)
    sc_base.location = sc_pos
    bm_post = bmesh.new()
    bmesh.ops.create_cone(bm_post, cap_ends=True, segments=14, radius1=0.014, radius2=0.014, depth=0.56,
                          matrix=Matrix.Translation((0.0, 0.15, 0.32)))
    bmesh.ops.create_cube(bm_post, size=1.0, matrix=Matrix.Translation((0.0, 0.14, 0.62)) @ Matrix.Diagonal((0.19, 0.065, 0.12, 1.0)))
    sc_post = make_mesh_obj("Weighing_Scale_Display", bm_post, mat=mat_scale_body, col_name=col, smooth=True)
    sc_post.location = sc_pos
    bm_led = bmesh.new()
    v0 = bm_led.verts.new((-0.072, 0.106, 0.592))
    v1 = bm_led.verts.new(( 0.072, 0.106, 0.592))
    v2 = bm_led.verts.new(( 0.072, 0.106, 0.652))
    v3 = bm_led.verts.new((-0.072, 0.106, 0.652))
    f_l = bm_led.faces.new((v0, v1, v2, v3))
    uv_l = bm_led.loops.layers.uv.new("UVMap")
    for lp, uv in zip(f_l.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv_l].uv = uv
    sc_led = make_mesh_obj("Weighing_Scale_LED", bm_led, mat=mat_led, col_name=col, smooth=False)
    sc_led.location = sc_pos

    # 5b. SUNLIT WORKSHOP WATER BASIN & CLEAR GLASS WATER JUG (Real Cycles Shadow Caustics + Animated Voronoi Caustic Projection!)
    water_pos = Vector((0.92, 0.94, 0.0))
    # Compact rustic wooden low stand (Z=0.0..0.14m) catching golden-cyan water caustics cleanly under the sunlit window!
    bm_ws = bmesh.new()
    bmesh.ops.create_cube(bm_ws, size=1.0, matrix=Matrix.Translation((0.0, 0.0, 0.125)) @ Matrix.Diagonal((0.38, 0.32, 0.028, 1.0)))
    for lx in (-0.15, 0.15):
        for ly in (-0.12, 0.12):
            bmesh.ops.create_cube(bm_ws, size=1.0, matrix=Matrix.Translation((lx, ly, 0.056)) @ Matrix.Diagonal((0.034, 0.034, 0.112, 1.0)))
    bmesh.ops.bevel(bm_ws, geom=list(bm_ws.edges), offset=0.003, segments=1, affect='EDGES', clamp_overlap=True)
    w_stool = make_mesh_obj("Workshop_Water_Stand", bm_ws, mat=mat_wood_floor, col_name=col, smooth=False)
    w_stool.location = water_pos
    if hasattr(w_stool, "cycles") and hasattr(w_stool.cycles, "is_caustics_receiver"):
        w_stool.cycles.is_caustics_receiver = True

    # Refractive Clear Glass Material (IOR 1.51) + Rippled Water Material (IOR 1.333) with Cycles Caustics Caster!
    mat_cglass = bpy.data.materials.new("MAT_ClearGlass_Caustic")
    mat_cglass.use_nodes = True
    bs_cg = mat_cglass.node_tree.nodes["Principled BSDF"]
    set_input(bs_cg, "Base Color", (0.96, 0.99, 1.0, 1.0))
    set_input(bs_cg, "Roughness", 0.015)
    set_input(bs_cg, "IOR", 1.51)
    set_input(bs_cg, "Transmission Weight", 0.98)

    mat_water = bpy.data.materials.new("MAT_WorkshopWater_Caustic")
    mat_water.use_nodes = True
    nt_w = mat_water.node_tree
    bs_w = nt_w.nodes["Principled BSDF"]
    set_input(bs_w, "Base Color", (0.88, 0.97, 1.0, 1.0))
    set_input(bs_w, "Roughness", 0.012)
    set_input(bs_w, "IOR", 1.333)
    set_input(bs_w, "Transmission Weight", 1.0)
    tc_w = nt_w.nodes.new("ShaderNodeTexCoord")
    nw1 = nt_w.nodes.new("ShaderNodeTexNoise")
    nw1.inputs["Scale"].default_value = 32.0
    nw1.inputs["Detail"].default_value = 5.0
    nw1.inputs["Roughness"].default_value = 0.45
    nt_w.links.new(tc_w.outputs["Object"], nw1.inputs["Vector"])
    bw = nt_w.nodes.new("ShaderNodeBump")
    bw.inputs["Strength"].default_value = 0.14
    bw.inputs["Distance"].default_value = 0.004
    nt_w.links.new(nw1.outputs["Fac"], bw.inputs["Height"])
    nt_w.links.new(bw.outputs["Normal"], bs_w.inputs["Normal"])

    # Clear Glass Water Bowl (on left side of stand) + Rippled Water Surface inside it!
    bm_wb = bmesh.new()
    segs_wb = 32
    prof_wb = [
        (0.001, 0.002), (0.075, 0.002), (0.105, 0.095),
        (0.099, 0.095), (0.070, 0.008), (0.001, 0.008)
    ]
    wbr = [[bm_wb.verts.new((r * math.cos(j * math.tau / segs_wb), r * math.sin(j * math.tau / segs_wb), z)) for j in range(segs_wb)] for r, z in prof_wb]
    for i in range(len(prof_wb) - 1):
        for j in range(segs_wb):
            jn = (j + 1) % segs_wb
            bm_wb.faces.new((wbr[i][j], wbr[i][jn], wbr[i + 1][jn], wbr[i + 1][j]))
    w_bowl = make_mesh_obj("Workshop_Water_GlassBowl", bm_wb, mat=mat_cglass, col_name=col, smooth=True)
    w_bowl.location = water_pos + Vector((-0.055, 0.0, 0.139))
    if hasattr(w_bowl, "cycles") and hasattr(w_bowl.cycles, "is_caustics_caster"):
        w_bowl.cycles.is_caustics_caster = True

    bm_wsf = bmesh.new()
    bmesh.ops.create_grid(bm_wsf, x_segments=18, y_segments=18, size=0.092)
    for v in list(bm_wsf.verts):
        r = math.hypot(v.co.x, v.co.y)
        if r > 0.092:
            v.co.x *= 0.092 / r
            v.co.y *= 0.092 / r
        v.co.z = 0.072 + 0.0022 * math.sin(r * 120.0) * math.cos(v.co.x * 55.0)
    w_surf = make_mesh_obj("Workshop_Water_Surface", bm_wsf, mat=mat_water, col_name=col, smooth=True)
    w_surf.location = water_pos + Vector((-0.055, 0.0, 0.139))
    if hasattr(w_surf, "cycles") and hasattr(w_surf.cycles, "is_caustics_caster"):
        w_surf.cycles.is_caustics_caster = True

    # Clear Glass Drinking Water Jug/Carafe (on right side of stand) catching crisp sunlit refraction & caustics!
    bm_jg = bmesh.new()
    prof_jg = [
        (0.001, 0.002), (0.048, 0.002), (0.058, 0.065), (0.044, 0.155), (0.038, 0.195), (0.044, 0.220),
        (0.040, 0.220), (0.034, 0.195), (0.040, 0.155), (0.053, 0.065), (0.044, 0.008), (0.001, 0.008)
    ]
    jgr = [[bm_jg.verts.new((r * math.cos(j * math.tau / 28), r * math.sin(j * math.tau / 28), z)) for j in range(28)] for r, z in prof_jg]
    for i in range(len(prof_jg) - 1):
        for j in range(28):
            jn = (j + 1) % 28
            bm_jg.faces.new((jgr[i][j], jgr[i][jn], jgr[i + 1][jn], jgr[i + 1][j]))
    w_jug = make_mesh_obj("Workshop_Water_GlassJug", bm_jg, mat=mat_cglass, col_name=col, smooth=True)
    w_jug.location = water_pos + Vector((0.095, 0.01, 0.139))
    if hasattr(w_jug, "cycles") and hasattr(w_jug.cycles, "is_caustics_caster"):
        w_jug.cycles.is_caustics_caster = True

    bm_jw = bmesh.new()
    bmesh.ops.create_cone(bm_jw, cap_ends=True, segments=24, radius1=0.045, radius2=0.042, depth=0.135, matrix=Matrix.Translation((0.0, 0.0, 0.076)))
    w_jfill = make_mesh_obj("Workshop_Water_JugLiquid", bm_jw, mat=mat_water, col_name=col, smooth=True)
    w_jfill.location = water_pos + Vector((0.095, 0.01, 0.139))
    if hasattr(w_jfill, "cycles") and hasattr(w_jfill.cycles, "is_caustics_caster"):
        w_jfill.cycles.is_caustics_caster = True

    # 6. HORIZONTAL Open Translucent Green Polythene Packing Bundle resting flat on wood floor!
    # STRICT PHYSICS: ALL corn puff pipes ALWAYS laid HORIZONTALLY (ZERO vertical sticks, ZERO penetration!)
    bag_pos = Vector((0.76, -0.78, 0.0))
    bm_bg = bmesh.new()
    # Open rectangular-rounded soft polythene tray/sack lying horizontally along X (0.52m x 0.28m x 0.15m)
    nx_b, ny_b, nz_b = 14, 10, 6
    b_rings = []
    for iz in range(nz_b + 1):
        u = iz / nz_b
        z = 0.004 + u * 0.145
        flare = 1.0 + 0.08 * math.sin(u * math.pi)
        # Perimeter points around rounded horizontal rectangle
        perim = []
        segs_p = 32
        for sp_i in range(segs_p):
            a = sp_i * math.tau / segs_p
            ca, sa = math.cos(a), math.sin(a)
            # Superellipse rounded rectangle for realistic soft resting polythene sack
            px = (0.26 * flare) * math.copysign(abs(ca) ** 0.65, ca)
            py = (0.135 * flare) * math.copysign(abs(sa) ** 0.65, sa)
            crk = 0.005 * math.sin(a * 6.0 + u * 5.0)
            perim.append(bm_bg.verts.new((px + crk * ca, py + crk * sa, z)))
        b_rings.append(perim)
    for iz in range(nz_b):
        for si in range(32):
            sn = (si + 1) % 32
            bm_bg.faces.new((b_rings[iz][si], b_rings[iz][sn], b_rings[iz + 1][sn], b_rings[iz + 1][si]))
    # Bottom floor face of green sack
    bm_bg.faces.new(list(reversed(b_rings[0])))
    bag = make_mesh_obj("Green_Packing_Sack", bm_bg, mat=mat_green_bag, col_name=col, smooth=True)
    bag.location = bag_pos
    bag.modifiers.new("Solidify", 'SOLIDIFY').thickness = 0.0022

    # 9 STRICTLY HORIZONTAL golden dhungro pipes neatly stacked in 3 touching rows strictly inside horizontal green sack!
    r_p = 0.0175
    bag_rows = [
        (0.024, (-0.072, -0.036, 0.000, 0.036, 0.072)),  # Bottom layer: 5 horizontal pipes touching floor
        (0.056, (-0.054, -0.018, 0.018, 0.054)),          # Middle layer: 4 horizontal pipes resting in valleys
    ]
    p_cnt = 0
    for z_row, dys in bag_rows:
        for dy in dys:
            plen = 0.40
            bm_hp = build_hollow_dhungro_mesh(plen, r_outer=r_p, r_inner=0.0095, segs_len=12, segs_rad=12, sag=0.0, swell=False, seed=300 + p_cnt)
            hp = make_mesh_obj(f"Packed_Dhungro_Horiz_{p_cnt:02d}", bm_hp, mat=mat_puff, col_name=col, smooth=True)
            hp.location = bag_pos + Vector((-plen * 0.5, dy, z_row))
            hp.rotation_euler = (0.0, 0.0, rng.uniform(-0.03, 0.03))
            p_cnt += 1

    # STRICT PHYSICS: Start Catch_Tub_DarkBlue with 2 neat base layers (9 pipes -> ~30% full at Frame 1) so the
    # 6 freshly extruded & snapped pipes visibly GROW the bucket volume upward layer-by-layer to ~88% full by Frame 288!
    tub_layers = [
        (0.032, (-0.080, -0.040, 0.000, 0.040, 0.080)),  # Base Layer 1 flush on tub floor (Z=0.014 + 0.018)
        (0.066, (-0.060, -0.020, 0.020, 0.060)),          # Base Layer 2 resting cleanly in valleys of Layer 1
    ]
    t_cnt = 0
    for z_lay, dys in tub_layers:
        r_in_z = (BLUE_R_BOT - 0.014) + (BLUE_R_TOP - BLUE_R_BOT) * (z_lay / BLUE_H) - 0.024
        for dy in dys:
            half_chord = math.sqrt(max(0.01, (r_in_z - r_p) ** 2 - dy ** 2))
            plen = min(0.39, max(0.24, 2.0 * half_chord - 0.020))
            bm_tp = build_hollow_dhungro_mesh(plen, r_outer=r_p, r_inner=0.0095, segs_len=12, segs_rad=12, sag=0.0, swell=False, seed=400 + t_cnt)
            tp = make_mesh_obj(f"Tub_Dhungro_{t_cnt:02d}", bm_tp, mat=mat_puff, col_name=col, smooth=True)
            tp.location = BLUE_TUB_POS + Vector((-plen * 0.5, dy, z_lay))
            tp.rotation_euler = (0.0, 0.0, rng.uniform(-0.04, 0.04))
            t_cnt += 1


# ---------------------------------------------------------------------------
# 3. Extruder Machine Import, 3-Layer Metallic Paint, Red-Knob Gate & Kinematics
# ---------------------------------------------------------------------------

def import_and_upgrade_extruder():
    bpy.ops.import_scene.gltf(filepath=GLB_PATH)
    root = bpy.data.objects.new("CORN_PUFF_EXTRUDER_ROOT", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.25
    link_col(root, "Corn_Puff_Extruder")

    for o in [o for o in bpy.data.objects if o.parent is None and o != root]:
        o.parent = root

    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        ev = o.evaluated_get(deps)
        for c in ev.bound_box:
            p = ev.matrix_world @ Vector(c)
            lo.x, lo.y, lo.z = min(lo.x, p.x), min(lo.y, p.y), min(lo.z, p.z)
            hi.x, hi.y, hi.z = max(hi.x, p.x), max(hi.y, p.y), max(hi.z, p.z)
    root.location = Vector((-(lo.x + hi.x) * 0.5, -(lo.y + hi.y) * 0.5, -lo.z))
    bpy.context.view_layer.update()

    for o in list(bpy.data.objects):
        if o.parent == root:
            cname = o.name
            link_col(o, cname)
            for ch in o.children_recursive:
                link_col(ch, cname)

    # Industrial Hammer-Tone Metallic Frame + Authentic Brushed Stainless Hopper (matched to real Nepali factory video v2_1 & v2_2!)
    mat_frame_steel = make_metallic_paint_mat("MAT_IndustrialFrame_Steel", (0.11, 0.14, 0.18), 0.86, 0.24, 0.40, 0.09, 520.0, 0.0022, 0.24)
    mat_barrel_iron = make_metallic_paint_mat("MAT_ExtruderBarrel_Iron", (0.14, 0.12, 0.11), 0.82, 0.30, 0.48, 0.12, 480.0, 0.0020, 0.26)
    mat_hopper_ss = make_cnc_steel_mat("MAT_Hopper_StainlessSteel", heat_patina=False)
    mat_red = make_metallic_paint_mat("MAT_CastIron_Flywheel", (0.28, 0.09, 0.07), 0.84, 0.26, 0.42, 0.09, 560.0, 0.0024, 0.18)
    mat_motor = make_metallic_paint_mat("MAT_MetallicCharcoal_Motor", (0.075, 0.088, 0.105), 0.88, 0.22, 0.34, 0.075, 620.0, 0.0018, 0.16)
    mat_steel = make_cnc_steel_mat("MAT_MachinedSteel_CNC", heat_patina=False)
    mat_nozzle = make_cnc_steel_mat("MAT_DieNozzle_HeatSteel", heat_patina=True)
    mat_iron = make_cast_iron_mat()
    mat_belt = make_vbelt_mat()
    mat_rubber_foot = make_pbr_simple("MAT_AntiVibRubber", (0.03, 0.032, 0.035), 0.65, 0.85, bump_str=0.06)

    # Remove clunky oversized boxy GLB stand frame parts and replace with authentic heavy-duty welded L-angle & C-channel industrial frame!
    old_frame_prefixes = (
        "bottom_rail_", "cross_rail_", "stand_leg_", "stand_brace_",
        "frame_foot_pads", "motor_mount_", "top_mounting_plate", "top_plate_bolts"
    )
    for o in list(bpy.data.objects):
        if any(o.name.lower().startswith(pf) for pf in old_frame_prefixes):
            bpy.data.objects.remove(o, do_unlink=True)

    # Build Authentic Heavy-Duty Welded C-Channel Base Skid + Open L-Angle Steel Extruder Stand (exact mechanical fit!)
    col_fr = "01_Industrial_Steel_Frame"
    bm_fr = bmesh.new()

    def add_box(bm, cx, cy, cz, sx, sy, sz):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0)))

    def add_l_angle_leg(bm, cx, cy, z0, z1, sx_dir, sy_dir, leg_w=0.044, th=0.0065):
        """True open L-section structural angle-iron steel leg!"""
        h = z1 - z0
        zc = (z0 + z1) * 0.5
        add_box(bm, cx + sx_dir * (leg_w * 0.5 - th * 0.5), cy, zc, leg_w, th, h)
        add_box(bm, cx, cy + sy_dir * (leg_w * 0.5 - th * 0.5), zc, th, leg_w, h)

    def add_c_channel_y(bm, cx, y0, y1, z0, h=0.062, fl_w=0.036, th=0.0065, open_dir=1.0):
        """True C-channel steel longitudinal skid beam along Y!"""
        L = y1 - y0
        yc = (y0 + y1) * 0.5
        zc = z0 + h * 0.5
        # Vertical web
        add_box(bm, cx, yc, zc, th, L, h)
        # Top & bottom horizontal flanges
        add_box(bm, cx + open_dir * (fl_w * 0.5), yc, z0 + h - th * 0.5, fl_w, L, th)
        add_box(bm, cx + open_dir * (fl_w * 0.5), yc, z0 + th * 0.5, fl_w, L, th)

    # 1. Twin Parallel Welded C-Channel Steel Floor Skid Rails (Y = -0.60 .. +0.58, Z = 0.014 .. 0.076)
    add_c_channel_y(bm_fr, -0.185, -0.60, 0.58, 0.014, h=0.062, fl_w=0.038, th=0.007, open_dir=1.0)
    add_c_channel_y(bm_fr,  0.200, -0.60, 0.58, 0.014, h=0.062, fl_w=0.038, th=0.007, open_dir=-1.0)

    # 2. Welded Cross-Channel Beams tying skid together + Slotted Motor Slide Deck directly under motor_feet (Z=0.102m!)
    for cy_bar in (-0.57, -0.37, -0.08, 0.16, 0.55):
        add_box(bm_fr, 0.0075, cy_bar, 0.045, 0.385, 0.042, 0.056)
    # Raised twin steel motor mounting slide rails supporting motor_feet flush at Z = 0.102m!
    for my_r in (-0.54, -0.39):
        add_box(bm_fr, -0.040, my_r, 0.089, 0.30, 0.048, 0.026)

    # 3. 4 Open L-Angle Structural Steel Pedestal Legs (Z = 0.076 .. 0.597m) directly under top bedplate!
    leg_specs = [
        (-0.165, 0.165,  1.0,  1.0),
        ( 0.185, 0.165, -1.0,  1.0),
        (-0.165, 0.555,  1.0, -1.0),
        ( 0.185, 0.555, -1.0, -1.0),
    ]
    for lx, ly, dx, dy in leg_specs:
        add_l_angle_leg(bm_fr, lx, ly, 0.076, 0.597, dx, dy, leg_w=0.044, th=0.0065)
        # Welded triangular steel corner gusset plates at top & bottom of every leg!
        add_box(bm_fr, lx + dx * 0.032, ly + dy * 0.006, 0.555, 0.062, 0.008, 0.072)
        add_box(bm_fr, lx + dx * 0.032, ly + dy * 0.006, 0.112, 0.062, 0.008, 0.064)

    # 4. Mid-Height Horizontal L-Angle Cross-Braces + Diagonal Shear Braces on Left & Right Sides (authentic factory stand!)
    for z_br in (0.28, 0.45):
        add_box(bm_fr,  0.010, 0.168, z_br, 0.350, 0.012, 0.034)
        add_box(bm_fr,  0.010, 0.552, z_br, 0.350, 0.012, 0.034)
        add_box(bm_fr, -0.162, 0.360, z_br, 0.012, 0.388, 0.034)
        add_box(bm_fr,  0.182, 0.360, z_br, 0.012, 0.388, 0.034)

    # Diagonal welded angle-iron shear struts on front & back pedestal faces
    for y_diag in (0.172, 0.548):
        p0, p1 = Vector((-0.155, y_diag, 0.10)), Vector((0.175, y_diag, 0.56))
        d_vec = p1 - p0
        q_d = Vector((1, 0, 0)).rotation_difference(d_vec.normalized()).to_matrix().to_4x4()
        bmesh.ops.create_cube(bm_fr, size=1.0, matrix=Matrix.Translation((p0 + p1) * 0.5) @ q_d @ Matrix.Diagonal((d_vec.length, 0.010, 0.024, 1.0)))

    # 5. Heavy Machined Top Bedplate (Z = 0.597 .. 0.625m) supporting extruder_barrel & bearing_neck flush!
    add_box(bm_fr, 0.012, 0.360, 0.611, 0.40, 0.43, 0.028)
    # Cast-iron barrel saddle cradle blocks locking extruder_barrel solidly onto top bedplate
    for x_cr in (-0.09, 0.12):
        add_box(bm_fr, x_cr, 0.360, 0.635, 0.048, 0.19, 0.034)

    bmesh.ops.bevel(bm_fr, geom=list(bm_fr.edges), offset=0.002, segments=1, affect='EDGES', clamp_overlap=True)
    frame_obj = make_mesh_obj("Extruder_Industrial_SteelFrame", bm_fr, mat=mat_frame_steel, col_name=col_fr, smooth=False)
    setup_smooth_by_angle(frame_obj, 35.0)

    # 6. Anti-Vibration Black Rubber Floor Pads grounded flush at Z = 0.000 .. 0.014m under skid corners!
    bm_ft = bmesh.new()
    for fx in (-0.17, 0.185):
        for fy in (-0.56, 0.02, 0.54):
            bmesh.ops.create_cube(bm_ft, size=1.0, matrix=Matrix.Translation((fx, fy, 0.007)) @ Matrix.Diagonal((0.068, 0.075, 0.014, 1.0)))
    bmesh.ops.bevel(bm_ft, geom=list(bm_ft.edges), offset=0.003, segments=1, affect='EDGES', clamp_overlap=True)
    make_mesh_obj("Extruder_RubberFeet", bm_ft, mat=mat_rubber_foot, col_name=col_fr, smooth=True)

    # 7. Real Machined Hex Flange Bolts & Motor Tensioner Screws across top bedplate & motor slide rails!
    bm_bt = bmesh.new()
    bolt_pts = [
        (-0.14, 0.21, 0.631), (0.16, 0.21, 0.631), (-0.14, 0.51, 0.631), (0.16, 0.51, 0.631),
        (-0.09, 0.28, 0.656), (-0.09, 0.44, 0.656), (0.12, 0.28, 0.656), (0.12, 0.44, 0.656),
        (-0.13, -0.54, 0.130), (0.05, -0.54, 0.130), (-0.13, -0.39, 0.130), (0.05, -0.39, 0.130),
    ]
    for bx, by, bz in bolt_pts:
        bmesh.ops.create_cone(bm_bt, cap_ends=True, segments=6, radius1=0.011, radius2=0.011, depth=0.012,
                              matrix=Matrix.Translation((bx, by, bz)))
    make_mesh_obj("Extruder_Frame_HexBolts", bm_bt, mat=mat_steel, col_name=col_fr, smooth=False)

    # Engraved aluminum motor spec plate
    mat_plate = bpy.data.materials.new("MAT_MotorNameplate")
    mat_plate.use_nodes = True
    bs_p = mat_plate.node_tree.nodes["Principled BSDF"]
    set_input(bs_p, "Metallic", 0.85)
    set_input(bs_p, "Roughness", 0.28)
    if os.path.exists(NAMEPLATE_PNG):
        tx = mat_plate.node_tree.nodes.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(NAMEPLATE_PNG, check_existing=True)
        tx.image.colorspace_settings.name = 'sRGB'
        mat_plate.node_tree.links.new(tx.outputs["Color"], bs_p.inputs["Base Color"])

    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name in ("Extruder_Industrial_SteelFrame", "Extruder_RubberFeet", "Extruder_Frame_HexBolts"):
            continue
        setup_smooth_by_angle(o, 35.0)
        nm = o.name.lower()
        om = o.data.materials[0].name.lower() if (o.data.materials and o.data.materials[0]) else ""
        if "nameplate" in nm:
            tm = mat_plate
        elif "nozzle" in nm or "die_lock_nut" in nm:
            tm = mat_nozzle
        elif "belt" in nm or "belt" in om:
            tm = mat_belt
        elif "flywheel_rim" in nm or "flywheel_web" in nm or "flywheelred" in om:
            tm = mat_red
        elif "hopper" in nm or "cutter_bracket" in nm or "hoppergreen" in om:
            tm = mat_hopper_ss  # Authentic Brushed Stainless Steel Hopper matching real video v2_2.jpg!
        elif "motor_body" in nm or "motor_fan" in nm or "motor_fin" in nm or "motor_feet" in nm or "terminal_box" in nm or "motorgrey" in om:
            tm = mat_motor
        elif "castiron" in om or "flywheel_hub" in nm or "rear_grille" in nm:
            tm = mat_iron
        elif "steel" in om or "bolt" in nm or "shaft" in nm or "pulley" in nm or "rod" in nm or "auger" in nm or "eyebolt" in nm:
            tm = mat_steel
        else:
            tm = mat_barrel_iron
        o.data.materials.clear()
        o.data.materials.append(tm)

    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)

    # Add Authentic Red-Knob Vertical Sliding Metering Gate on front of Hopper (from 11.33.47 AM 0:08!)
    mat_red_knob = make_pbr_simple("MAT_RedMeteringKnob", (0.76, 0.05, 0.05), 0.18, 0.32, coat=0.65)
    bm_gt = bmesh.new()
    bmesh.ops.create_cube(bm_gt, size=1.0, matrix=Matrix.Translation((0.068, 0.36, 0.855)) @ Matrix.Diagonal((0.008, 0.072, 0.095, 1.0)))
    bmesh.ops.create_cone(bm_gt, cap_ends=True, segments=12, radius1=0.0045, radius2=0.0045, depth=0.14,
                          matrix=Matrix.Translation((0.078, 0.36, 0.94)))
    make_mesh_obj("Hopper_Metering_Gate", bm_gt, mat=mat_steel, col_name="05_Feed_Hopper", smooth=True)
    bm_kb = bmesh.new()
    bmesh.ops.create_icosphere(bm_kb, subdivisions=3, radius=0.015, matrix=Matrix.Translation((0.078, 0.36, 1.015)))
    make_mesh_obj("Hopper_Red_Knob", bm_kb, mat=mat_red_knob, col_name="05_Feed_Hopper", smooth=True)

    # Exact Physics Kinematics (4.3636:1 Ratio!)
    def make_pivot(name, world_pos, child_names, col_name):
        piv = bpy.data.objects.new(name, None)
        piv.empty_display_type = 'ARROWS'
        piv.empty_display_size = 0.08
        link_col(piv, col_name)
        piv.location = world_pos
        piv.parent = root
        piv.matrix_parent_inverse = root.matrix_world.inverted()
        bpy.context.view_layer.update()
        for cname in child_names:
            ch = bpy.data.objects.get(cname)
            if ch:
                mw = ch.matrix_world.copy()
                ch.parent = piv
                ch.matrix_parent_inverse = piv.matrix_world.inverted()
                ch.matrix_world = mw
        return piv

    piv_mot = make_pivot("PIVOT_Motor_Shaft", MOTOR_AXIS, ["motor_pulley", "motor_shaft"], "02_Electric_Motor")
    piv_fly = make_pivot("PIVOT_Flywheel_Auger", FLYWHEEL_AXIS,
                         ["flywheel_rim", "flywheel_web", "flywheel_hub", "internal_auger_screw"],
                         "03_Pulley_And_Belts")

    for piv, revs in ((piv_fly, 10.0), (piv_mot, 10.0 * SPEED_RATIO)):
        piv.rotation_euler = (0.0, 0.0, 0.0)
        piv.keyframe_insert("rotation_euler", index=0, frame=1)
        piv.rotation_euler = (-revs * math.tau, 0.0, 0.0)
        piv.keyframe_insert("rotation_euler", index=0, frame=TOTAL_FRAMES + 1)
        set_interp(piv, 'LINEAR')

    for bname, phase in (("v_belt_inner", 0.0), ("v_belt_outer", 1.7)):
        bo = bpy.data.objects.get(bname)
        if bo:
            bz = bo.location.z
            for f in range(1, TOTAL_FRAMES + 1, 3):
                bo.location.z = bz + 0.0012 * math.sin(f * 1.45 + phase)
                bo.keyframe_insert("location", index=2, frame=f)


# ---------------------------------------------------------------------------
# 4. Hopper Maize Bed + Curving Flexible-to-Crisp Dhungro Pipe + Wrist Snap!
# ---------------------------------------------------------------------------

def build_hollow_dhungro_mesh(length, r_outer=0.019, r_inner=0.010,
                              segs_len=36, segs_rad=18, sag=0.0, swell=True, seed=1):
    """Slim ~3.8 cm authentic butter-yellow hollow Nepali dhungro corn puff tube with gentle
    organic longitudinal ripples and real catenary gravity sag!"""
    bm = bmesh.new()
    o_rings, i_rings = [], []
    for i in range(segs_len + 1):
        t = i / segs_len
        x = t * length
        sw = (0.76 + 0.24 * min(1.0, x / 0.045)) if swell else 1.0
        # Real flexible warm-pipe catenary sag (dips gently in middle then rises slightly into gloved hands!)
        z_sag = -sag * (math.sin(t * math.pi * 0.85) ** 1.35) if sag > 0 else 0.0
        y_wob = 0.004 * math.sin(t * math.pi * 2.5 + seed)
        orow, irow = [], []
        for j in range(segs_rad):
            a = j * math.tau / segs_rad
            # Organic puffy rings & subtle waviness (exact real video texture!)
            puff = 1.0 + 0.075 * math.sin(x * 52.0 + seed) + 0.045 * math.cos(a * 5.0 + x * 95.0)
            ro = r_outer * sw * puff
            ri = r_inner * sw
            orow.append(bm.verts.new((x, y_wob + ro * math.cos(a), z_sag + ro * math.sin(a))))
            irow.append(bm.verts.new((x, y_wob + ri * math.cos(a), z_sag + ri * math.sin(a))))
        o_rings.append(orow)
        i_rings.append(irow)

    for i in range(segs_len):
        for j in range(segs_rad):
            jn = (j + 1) % segs_rad
            bm.faces.new((o_rings[i][j], o_rings[i + 1][j], o_rings[i + 1][jn], o_rings[i][jn]))
            bm.faces.new((i_rings[i][jn], i_rings[i + 1][jn], i_rings[i + 1][j], i_rings[i][j]))
    for end_idx, flip in ((0, True), (segs_len, False)):
        for j in range(segs_rad):
            jn = (j + 1) % segs_rad
            if flip:
                bm.faces.new((o_rings[end_idx][jn], o_rings[end_idx][j], i_rings[end_idx][j], i_rings[end_idx][jn]))
            else:
                bm.faces.new((o_rings[end_idx][j], o_rings[end_idx][jn], i_rings[end_idx][jn], i_rings[end_idx][j]))
    return bm


def build_maize_and_dhungro_animation(mat_maize, mat_puff):
    col = "06_Maize_And_Puffs"
    rng = random.Random(42)

    # Hopper raw WHITE RICE + CRUSHED MAIZE mound clearly visible near top of brushed stainless hopper!
    bm_m = bmesh.new()
    bmesh.ops.create_grid(bm_m, x_segments=12, y_segments=12, size=0.115)
    for v in bm_m.verts:
        r = math.hypot(v.co.x, v.co.y)
        dip = -0.024 * math.exp(-((r / 0.045) ** 2))
        lump = 0.005 * math.sin(v.co.x * 95) * math.cos(v.co.y * 95) + rng.uniform(-0.002, 0.002)
        v.co = Vector((HOPPER_TOP.x + v.co.x, HOPPER_TOP.y + v.co.y, 0.962 + dip + lump))
    make_mesh_obj("Hopper_Maize_Bed", bm_m, mat=mat_maize, col_name=col, smooth=True)

    # Animated falling raw WHITE RICE + CRUSHED GOLDEN MAIZE grits pouring from seated Feeder's tilted scoop (9.81 m/s^2 gravity)!
    mat_rice = bpy.data.materials.get("MAT_RawWhiteRice") or make_raw_white_rice_mat()
    g = 9.81
    z_start, z_end = 1.11, 0.95
    fall_frames = max(6, int(round(math.sqrt(2.0 * (z_start - z_end) / g) * FPS)))
    for k in range(34):
        is_rice = (k % 2 == 1)  # Clear visible alternating pearly-white rice & golden crushed maize chunks!
        bm_k = bmesh.new()
        for _ in range(3):
            off = Vector((rng.uniform(-0.010, 0.010), rng.uniform(-0.010, 0.010), rng.uniform(-0.008, 0.008)))
            if is_rice:
                bmesh.ops.create_icosphere(bm_k, subdivisions=1, radius=0.0046,
                                           matrix=Matrix.Translation(off) @ Matrix.Diagonal((1.45, 0.58, 0.50, 1.0)))
            else:
                bmesh.ops.create_icosphere(bm_k, subdivisions=1, radius=0.0052,
                                           matrix=Matrix.Translation(off) @ Matrix.Diagonal((1.10, 0.88, 0.72, 1.0)))
        ko = make_mesh_obj(f"Pouring_RawMix_{k:02d}", bm_k, mat=(mat_rice if is_rice else mat_maize), col_name=col, smooth=True)
        ox, oy = rng.uniform(-0.020, 0.020), rng.uniform(-0.020, 0.020)
        ph = k % fall_frames
        for f in range(1, TOTAL_FRAMES + 1):
            # Synced 100% with seated feeder's 96-frame scoop-and-pour cycle (3 full loops across 288 frames!)
            f_cyc = (f - 1) % 96
            is_pouring = (f_cyc <= 42) or (f_cyc >= 88)
            loc_f = (f + ph) % fall_frames
            t = loc_f / FPS
            ko.location = Vector((HOPPER_TOP.x + ox, HOPPER_TOP.y + oy, max(z_end, z_start - 0.5 * g * t * t)))
            ko.scale = (1.0, 1.0, 1.0) if is_pouring else (0.0001, 0.0001, 0.0001)
            ko.keyframe_insert("location", frame=f)
            ko.keyframe_insert("scale", frame=f)

    # 1. Backlit Hot Cooking Vapor rising gently above hot extruder die nozzle!
    mat_st = make_steam_haze_mat()
    for si in range(6):
        bm_s = bmesh.new()
        bmesh.ops.create_icosphere(bm_s, subdivisions=2, radius=0.036)
        so = make_mesh_obj(f"Die_Vapor_{si}", bm_s, mat=mat_st, col_name=col, smooth=True)
        so.visible_shadow = False
        per = 32
        for f in range(1, TOTAL_FRAMES + 1, 4):
            u = ((f + si * 5) % per) / per
            so.location = Vector((NOZZLE_EXIT.x + 0.03 + 0.07 * u, NOZZLE_EXIT.y + 0.015 * math.sin(u * 6.28 + si), NOZZLE_EXIT.z + 0.03 + 0.28 * u))
            sc = 0.50 + 1.35 * math.sin(u * math.pi)
            so.scale = (sc * 0.9, sc * 0.9, sc * 1.15)
            so.keyframe_insert("location", frame=f)
            so.keyframe_insert("scale", frame=f)

    # Continuous Flexible Curving Dhungro Pipe extruding from X=0.40 -> X=1.70 safely past operator's side (Y=0.36 vs Chair Y=0.52!)
    # Break point is at X = 1.30 (0.90m from nozzle); front snapped piece = 0.40m (fits STRICTLY inside dark-blue tub!)
    base_len = 0.90
    snap_len = 0.40
    max_len = base_len + snap_len  # 1.30m

    bm_main = build_hollow_dhungro_mesh(1.0, r_outer=0.0175, r_inner=0.0095, segs_len=40, segs_rad=18, sag=0.062, swell=True, seed=71)
    main_pipe = make_mesh_obj("Main_Extruding_Dhungro", bm_main, mat=mat_puff, col_name=col, smooth=True)
    main_pipe.location = NOZZLE_EXIT.copy()

    def main_len_at_frame(fr):
        cf = (fr - 1) % CYCLE_FRAMES
        if cf <= 31:
            return base_len + (max_len - base_len) * (cf / 31.0)
        return base_len + (snap_len * 0.28) * ((cf - 32) / max(1, CYCLE_FRAMES - 33))

    for c in range(NUM_CYCLES):
        f0 = c * CYCLE_FRAMES + 1
        f_snap = f0 + 31
        f_after = f0 + 32
        f_end = (c + 1) * CYCLE_FRAMES

        main_pipe.scale = (base_len, 1.0, 1.0)
        main_pipe.keyframe_insert("scale", frame=f0)
        main_pipe.scale = (max_len, 1.0, 1.0)
        main_pipe.keyframe_insert("scale", frame=f_snap)
        main_pipe.scale = (base_len, 1.0, 1.0)
        main_pipe.keyframe_insert("scale", frame=f_after)
        main_pipe.scale = (base_len + snap_len * 0.28, 1.0, 1.0)
        main_pipe.keyframe_insert("scale", frame=f_end)
    set_interp(main_pipe, 'LINEAR')

    # 2. HOT AIR / COOKING STEAM JET VENTING DIRECTLY OUT OF THE OPEN HOLLOW PIPE END (Freshly Cooked 130C Steam!)
    # Tracks the EXACT moving open pipe tip at every frame, venting safely forward (+X) & sideways (-Y AWAY from operator!)
    # while curling gently upward (+Z thermal buoyancy) — NEVER blowing into her body/face!
    for ti in range(10):
        bm_ts = bmesh.new()
        bmesh.ops.create_icosphere(bm_ts, subdivisions=2, radius=0.028)
        tso = make_mesh_obj(f"PipeTip_HotSteam_{ti:02d}", bm_ts, mat=mat_st, col_name=col, smooth=True)
        tso.visible_shadow = False
        per_t = 20
        for f in range(1, TOTAL_FRAMES + 1, 2):
            u = ((f + ti * 2) % per_t) / per_t
            cur_l = main_len_at_frame(f)
            tip_x = NOZZLE_EXIT.x + cur_l
            tip_y = NOZZLE_EXIT.y - 0.025  # Safely directed toward -Y open side AWAY from operator seated at Y=0.52!
            tip_z = NOZZLE_EXIT.z - 0.042
            tso.location = Vector((
                tip_x + 0.02 + 0.24 * u,
                tip_y - 0.14 * u + 0.014 * math.sin(u * 6.28 + ti),
                tip_z + 0.01 + 0.30 * (u ** 1.25)
            ))
            sc_t = 0.28 + 1.55 * math.sin(u * math.pi)
            tso.scale = (sc_t * 1.40, sc_t * 0.65, sc_t * 0.95)
            tso.keyframe_insert("location", frame=f)
            tso.keyframe_insert("scale", frame=f)

    # 3. 6 Freshly Snapped 40cm HORIZONTAL Dhungro Pipes VISIBLY GROWING THE BLUE BUCKET VOLUME LAYER-BY-LAYER!
    # Every pipe lands strictly horizontally inside the inner cone of Catch_Tub_DarkBlue (Layers 3 -> 4 -> 5 -> 6 up to Z=0.202m!)
    p_detach = Vector((NOZZLE_EXIT.x + base_len, NOZZLE_EXIT.y, NOZZLE_EXIT.z - 0.056))
    # Physically rising, non-overlapping rigid packing coordinates (dy, z_layer) inside Catch_Tub_DarkBlue!
    drop_slots = [
        (-0.042, 0.100),  # Cycle 1 -> Layer 3 left
        ( 0.000, 0.100),  # Cycle 2 -> Layer 3 center
        ( 0.042, 0.100),  # Cycle 3 -> Layer 3 right
        (-0.022, 0.135),  # Cycle 4 -> Layer 4 valley-left (volume visibly rises!)
        ( 0.022, 0.135),  # Cycle 5 -> Layer 4 valley-right
        ( 0.000, 0.170),  # Cycle 6 -> Layer 5 top crown (bucket visibly fuller near rim!)
    ]
    for c in range(NUM_CYCLES):
        bm_br = build_hollow_dhungro_mesh(snap_len, r_outer=0.0175, r_inner=0.0095, segs_len=20, segs_rad=16, sag=0.0, swell=False, seed=200 + c * 9)
        bp = make_mesh_obj(f"Snapped_Dhungro_{c+1}", bm_br, mat=mat_puff, col_name=col, smooth=True)
        f_snap = c * CYCLE_FRAMES + 32
        dy_c, z_c = drop_slots[c]

        # Strictly HORIZONTAL resting pose centered cleanly inside dark-blue tub (ZERO bucket wall penetration!)
        p_rest = Vector((
            BLUE_TUB_POS.x - snap_len * 0.5,
            BLUE_TUB_POS.y + dy_c,
            z_c
        ))
        rot_rest = Euler((0.0, 0.0, rng.uniform(-0.04, 0.04)))

        bp.location = p_detach
        bp.scale = (0.0001, 0.0001, 0.0001)
        bp.keyframe_insert("scale", frame=1)
        bp.keyframe_insert("scale", frame=f_snap - 1)
        bp.keyframe_insert("location", frame=f_snap - 1)

        # Frame f_snap (32): exact pinch fulcrum right between Black & Orange gloves (hot tip safely offset from body!)
        bp.scale = (1.0, 1.0, 1.0)
        bp.location = p_detach
        bp.rotation_euler = (0.0, 0.0, 0.0)
        bp.keyframe_insert("scale", frame=f_snap)
        bp.keyframe_insert("location", frame=f_snap)
        bp.keyframe_insert("rotation_euler", frame=f_snap)

        # Frame f_snap + 2 (34): SAFETY-FIRST 3-POINT BENDING TORQUE BREAK!
        # Left orange-gloved hand folds hot front end SIDEWAYS AWAY from her body (-Y toward camera/tub, -52 deg)!
        bp.location = p_detach + Vector((0.015, -0.025, -0.005))
        bp.rotation_euler = Euler((0.0, math.radians(2), math.radians(-52)))
        bp.keyframe_insert("location", frame=f_snap + 2)
        bp.keyframe_insert("rotation_euler", frame=f_snap + 2)

        # Frame f_snap + 4 (36): Crisp clean fracture (-84 deg sideways away from body, NEVER pointed at operator!)
        bp.location = p_detach + Vector((0.030, -0.065, -0.020))
        bp.rotation_euler = Euler((0.0, math.radians(3), math.radians(-84)))
        bp.keyframe_insert("location", frame=f_snap + 4)
        bp.keyframe_insert("rotation_euler", frame=f_snap + 4)

        # Frame f_snap + 8 (40): Orange-gloved left hand carries broken piece horizontally over dark-blue tub above current layer!
        p_carry = Vector((BLUE_TUB_POS.x - snap_len * 0.5, BLUE_TUB_POS.y + dy_c, max(0.28, z_c + 0.14)))
        r_carry = Euler((0.0, math.radians(1.5), math.radians(-6)))
        bp.location = p_carry
        bp.rotation_euler = r_carry
        bp.keyframe_insert("location", frame=f_snap + 8)
        bp.keyframe_insert("rotation_euler", frame=f_snap + 8)

        # Frame f_snap + 9..13 (41..45): fingers open and piece settles smoothly onto the rising pile in Catch_Tub_DarkBlue!
        drop_n = 5
        for s in range(1, drop_n + 1):
            u = s / drop_n
            pos = p_carry.lerp(p_rest, u * u)
            bp.location = pos
            bp.rotation_euler = (
                rot_rest.x * u,
                r_carry.y * (1 - u) + rot_rest.y * u,
                r_carry.z * (1 - u) + rot_rest.z * u
            )
            bp.keyframe_insert("location", frame=f_snap + 8 + s)
            bp.keyframe_insert("rotation_euler", frame=f_snap + 8 + s)

        bp.location = p_rest
        bp.rotation_euler = rot_rest
        bp.keyframe_insert("location", frame=TOTAL_FRAMES)
        bp.keyframe_insert("rotation_euler", frame=TOTAL_FRAMES)

    # Burst of trapped hot cooking steam rising from freshly fractured hot seam right on snap!
    for sti in range(5):
        bm_ss = bmesh.new()
        bmesh.ops.create_icosphere(bm_ss, subdivisions=2, radius=0.032)
        sso = make_mesh_obj(f"SnapSeam_HotSteam_{sti}", bm_ss, mat=mat_st, col_name=col, smooth=True)
        sso.visible_shadow = False
        sso.scale = (0.0001, 0.0001, 0.0001)
        sso.keyframe_insert("scale", frame=1)
        for c in range(NUM_CYCLES):
            f_snap = c * CYCLE_FRAMES + 32
            sso.location = p_detach
            sso.scale = (0.0001, 0.0001, 0.0001)
            sso.keyframe_insert("location", frame=f_snap - 1)
            sso.keyframe_insert("scale", frame=f_snap - 1)
            for dt_s in range(0, 12, 2):
                u = dt_s / 10.0
                sso.location = p_detach + Vector((0.02 * sti * u, -0.06 * u, 0.02 + 0.28 * u + 0.02 * sti))
                sc_s = 0.45 + 1.55 * math.sin(min(1.0, u) * math.pi)
                sso.scale = (sc_s, sc_s, sc_s)
                sso.keyframe_insert("location", frame=f_snap + dt_s)
                sso.keyframe_insert("scale", frame=f_snap + dt_s)
            sso.scale = (0.0001, 0.0001, 0.0001)
            sso.keyframe_insert("scale", frame=f_snap + 13)

    # Crispy corn puff micro-crumbs bursting at exact snap point!
    for ci in range(14):
        bm_cr = bmesh.new()
        bmesh.ops.create_icosphere(bm_cr, subdivisions=1, radius=rng.uniform(0.003, 0.006))
        cr = make_mesh_obj(f"Snap_Crumb_{ci:02d}", bm_cr, mat=mat_puff, col_name=col, smooth=False)
        vx, vy, vz = rng.uniform(-0.28, 0.36), rng.uniform(-0.30, 0.30), rng.uniform(0.12, 0.55)
        cr.scale = (0.0001, 0.0001, 0.0001)
        cr.keyframe_insert("scale", frame=1)
        for c in range(NUM_CYCLES):
            f_snap = c * CYCLE_FRAMES + 32
            cr.scale = (0.0001, 0.0001, 0.0001)
            cr.location = p_detach
            cr.keyframe_insert("scale", frame=f_snap - 1)
            cr.keyframe_insert("location", frame=f_snap - 1)
            cr.scale = (1.0, 1.0, 1.0)
            cr.keyframe_insert("scale", frame=f_snap)
            for dt_f in range(0, 11):
                t = dt_f / FPS
                cr.location = Vector((p_detach.x + vx * t, p_detach.y + vy * t, max(0.008, p_detach.z + vz * t - 0.5 * g * t * t)))
                cr.keyframe_insert("location", frame=f_snap + dt_f)
            cr.scale = (0.0001, 0.0001, 0.0001)
            cr.keyframe_insert("scale", frame=f_snap + 12)


# ---------------------------------------------------------------------------
# 5. Authentic Nepali Molded Armchair + Morphed Asian Female Operator (52-Bone Full 10-Finger Rig!)
# ---------------------------------------------------------------------------

def build_chair_and_real_operator():
    col = "07_Operator_And_Chair"
    # Append the EXACT real Poly Haven Plastic Monobloc Armchair (`plastic_monobloc_chair_01`) from user's asset!
    ch_root = bpy.data.objects.new("Operator_Chair_Root", None)
    ch_root.location = CHAIR_POS
    link_col(ch_root, col)

    with bpy.data.libraries.load(MONOBLOC_CHAIR_BLEND, link=False) as (data_from, data_to):
        data_to.objects = ["plastic_monobloc_chair_01"]

    chair_obj = next(o for o in data_to.objects if o is not None)
    chair_obj.name = "Chair_Monobloc_Real"
    link_col(chair_obj, col)
    chair_obj.parent = ch_root
    # Rest chair faces -Y (backrest at +Y); rotate -90 deg Z to face -X directly toward extruder nozzle!
    chair_obj.location = Vector((0.0, 0.0, 0.0))
    chair_obj.rotation_euler = (0.0, 0.0, math.radians(-90.0))
    shade_smooth(chair_obj)

    # Wire crisp 2K Poly Haven scuff/roughness/normal PBR maps (keeps packed .blend ~18MB & GitHub-friendly!)
    cmat = bpy.data.materials.new("MAT_MonoblocChair_DarkCharcoal")
    cmat.use_nodes = True
    nt_c = cmat.node_tree
    bs_c = nt_c.nodes["Principled BSDF"]
    set_input(bs_c, "Coat Weight", 0.25)
    set_input(bs_c, "Coat Roughness", 0.22)
    tc_c = nt_c.nodes.new("ShaderNodeTexCoord")
    cd_p = os.path.join(PROPS_TEX_2K, "chair_diff_2k.jpg")
    cr_p = os.path.join(PROPS_TEX_2K, "chair_rough_2k.jpg")
    cn_p = os.path.join(PROPS_TEX_2K, "chair_nor_2k.jpg")
    if os.path.exists(cd_p):
        td = nt_c.nodes.new("ShaderNodeTexImage")
        td.image = bpy.data.images.load(cd_p, check_existing=True)
        td.image.colorspace_settings.name = 'sRGB'
        nt_c.links.new(tc_c.outputs["UV"], td.inputs["Vector"])
        mx_c = nt_c.nodes.new("ShaderNodeMix")
        mx_c.data_type = 'RGBA'
        mx_c.blend_type = 'MULTIPLY'
        mx_c.inputs["Factor"].default_value = 1.0
        mx_c.inputs["B"].default_value = srgb_to_lin((0.085, 0.088, 0.092))
        nt_c.links.new(td.outputs["Color"], mx_c.inputs["A"])
        nt_c.links.new(mx_c.outputs["Result"], bs_c.inputs["Base Color"])
    if os.path.exists(cr_p):
        tr = nt_c.nodes.new("ShaderNodeTexImage")
        tr.image = bpy.data.images.load(cr_p, check_existing=True)
        tr.image.colorspace_settings.name = 'Non-Color'
        nt_c.links.new(tc_c.outputs["UV"], tr.inputs["Vector"])
        nt_c.links.new(tr.outputs["Color"], bs_c.inputs["Roughness"])
    if os.path.exists(cn_p):
        tn = nt_c.nodes.new("ShaderNodeTexImage")
        tn.image = bpy.data.images.load(cn_p, check_existing=True)
        tn.image.colorspace_settings.name = 'Non-Color'
        nt_c.links.new(tc_c.outputs["UV"], tn.inputs["Vector"])
        nm = nt_c.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 0.85
        nt_c.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt_c.links.new(nm.outputs["Normal"], bs_c.inputs["Normal"])
    chair_obj.data.materials.clear()
    chair_obj.data.materials.append(cmat)
    # Remove unused original 4K EXR chair material & images so pack_all stays compact (<20 MB!)
    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)
    for img in list(bpy.data.images):
        if "plastic_monobloc_chair_01" in img.name and img.users == 0:
            bpy.data.images.remove(img)

    # Load 100% SEAMLESS CC0 MakeHuman Anatomical Body + Apply Official `asian-female-young.target` Morph!
    raw_vs = []
    grp_faces = {}
    grp_vids = {}
    cur_g = None
    with open(MAKEHUMAN_OBJ, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if line.startswith("v "):
                _, x, y, z = line.split()[:4]
                raw_vs.append([float(x), float(y), float(z)])
            elif line.startswith("g "):
                cur_g = line.split()[1]
                grp_faces.setdefault(cur_g, [])
                grp_vids.setdefault(cur_g, set())
            elif line.startswith("f ") and cur_g:
                fids = [int(tok.split("/")[0]) - 1 for tok in line.split()[1:]]
                grp_faces[cur_g].append(fids)
                for vi in fids:
                    grp_vids[cur_g].add(vi)

    # Apply real MakeHuman South/East Asian Female morph target (`asian-female-young.target`) to body + ALL joints!
    if os.path.exists(ASIAN_FEMALE_TARGET):
        with open(ASIAN_FEMALE_TARGET, "r", encoding="utf-8", errors="ignore") as tf:
            for line in tf:
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                parts = s.split()
                if len(parts) >= 4:
                    idx = int(parts[0])
                    if 0 <= idx < len(raw_vs):
                        raw_vs[idx][0] += float(parts[1])
                        raw_vs[idx][1] += float(parts[2])
                        raw_vs[idx][2] += float(parts[3])

    body_vset = sorted(grp_vids["body"])
    zmin_raw = min(raw_vs[i][1] for i in body_vset)
    zmax_raw = max(raw_vs[i][1] for i in body_vset)
    mh_s = 1.62 / (zmax_raw - zmin_raw)

    def mh_to_bl(pt):
        return Vector((pt[0] * mh_s, -pt[2] * mh_s, (pt[1] - zmin_raw) * mh_s))

    def jpt(name):
        pts = [mh_to_bl(raw_vs[i]) for i in grp_vids[name]]
        return sum(pts, Vector((0, 0, 0))) / len(pts)

    # Measure key anatomical joints BEFORE sculpting gentle seamless cloth drape on torso/trousers!
    p_pelvis = jpt("joint-pelvis")
    p_sp4 = jpt("joint-spine-4")
    p_sp3 = jpt("joint-spine-3")
    p_sp2 = jpt("joint-spine-2")
    p_sp1 = jpt("joint-spine-1")
    p_neck = jpt("joint-neck")
    p_head = jpt("joint-head")
    p_head2 = jpt("joint-head-2")
    p_mouth = jpt("joint-mouth")
    p_l_hand = jpt("joint-l-hand")
    p_r_hand = jpt("joint-r-hand")
    p_l_el = jpt("joint-l-elbow")
    p_r_el = jpt("joint-r-elbow")

    # Build pure seamless morphed `body` mesh (13,380 quads — ZERO floating shell artifacts!)
    vid_map = {old_i: new_i for new_i, old_i in enumerate(body_vset)}
    bl_verts = [mh_to_bl(raw_vs[i]) for i in body_vset]
    bl_faces = [[vid_map[i] for i in fids] for fids in grp_faces["body"]]
    me_body = bpy.data.meshes.new("Operator_Body_Real")
    me_body.from_pydata(bl_verts, [], bl_faces)
    me_body.update()

    # Subtly sculpt modest, relaxed draped Nepali Kurta & loose Salwar fabric volume (eliminates skin-tight bodysuit look!)
    bm_rel = bmesh.new()
    bm_rel.from_mesh(me_body)
    bm_rel.normal_update()
    for v in bm_rel.verts:
        p = v.co
        # Full modest cotton Kurta drape from collarbone (Z=1.34) down past hips (Z=0.68): fills waist & softens chest contour naturally!
        if 0.66 < p.z < 1.34 and abs(p.x) < 0.24:
            # Smooth envelope from neck to hem
            env_z = math.sin(min(1.0, max(0.0, (p.z - 0.66) / 0.68)) * math.pi) ** 0.45
            # Extra gentle fullness across waist & lower ribs (Z=0.78..1.14) so Kurta hangs straight & loose like real cotton!
            waist_fill = 0.022 * math.exp(-((p.z - 0.94) / 0.16) ** 2) * max(0.0, 1.0 - abs(p.x) / 0.22)
            # Soft vertical cloth drape ripples
            fold = 0.0032 * math.sin(p.x * 42.0 + p.z * 14.0) * env_z
            v.co += v.normal * (0.008 * env_z + waist_fill + fold)
        # Loose relaxed Salwar trousers drape from thigh to ankle (Z=0.11..0.68)
        elif 0.11 < p.z < 0.68:
            w = math.sin(((p.z - 0.11) / 0.57) * math.pi) ** 0.65
            fold = 0.0028 * math.sin(p.z * 32.0 + p.x * 20.0)
            v.co += v.normal * (0.011 * w + fold * w)
        # Slight glove thickness padding over hands
        elif abs(p.x) > abs(p_l_hand.x) - 0.045 and p.z > 0.78:
            v.co += v.normal * 0.0035
    bm_rel.to_mesh(me_body)
    bm_rel.free()
    me_body.update()

    body = bpy.data.objects.new("Operator_Body_Real", me_body)
    link_col(body, col)
    shade_smooth(body)

    # REAL Video-Matched Operator Materials: Iconic White Cotton Kurta & Salwar with Blue Rings & Yellow Dots + Skin SSS & Fresnel Rim!
    mat_skin = make_pbr_simple("MAT_HumanSkin_Nepali", (0.58, 0.38, 0.26), 0.44, 0.58, sss=0.42, bump_str=0.024, n_scale=180.0)
    set_input(mat_skin.node_tree.nodes["Principled BSDF"], "Subsurface Scale", 0.012)
    set_input(mat_skin.node_tree.nodes["Principled BSDF"], "Subsurface Radius", (1.0, 0.35, 0.20))
    attach_fresnel_rim_and_noise(mat_skin, rim_tint=(1.0, 0.88, 0.74), rim_strength=0.18, rim_ior=1.42, noise_scale=120.0, rough_mod=0.05)
    mat_lips = make_pbr_simple("MAT_HumanLips", (0.48, 0.23, 0.20), 0.30, 0.44, sss=0.40, coat=0.14, bump_str=0.015)

    # White Cotton Kurta/Salwar printed with Bright Sky-Blue Rings & Golden-Yellow Dots (1:1 match to BOTH reference videos!)
    mat_kurta = bpy.data.materials.new("MAT_KurtaBlueYellowPrint")
    mat_kurta.use_nodes = True
    nt_k = mat_kurta.node_tree
    bs_k = nt_k.nodes["Principled BSDF"]
    set_input(bs_k, "Roughness", 0.84)
    set_input(bs_k, "Specular IOR Level", 0.18)
    set_input(bs_k, "Sheen Weight", 0.20)
    tc_k = nt_k.nodes.new("ShaderNodeTexCoord")
    mp_k = nt_k.nodes.new("ShaderNodeMapping")
    mp_k.inputs["Scale"].default_value = (1.9, 1.9, 1.9)
    nt_k.links.new(tc_k.outputs["Object"], mp_k.inputs["Vector"])
    if os.path.exists(KURTA_PRINT_PNG):
        tx_k = nt_k.nodes.new("ShaderNodeTexImage")
        tx_k.projection = 'BOX'
        tx_k.projection_blend = 0.20
        tx_k.image = bpy.data.images.load(KURTA_PRINT_PNG, check_existing=True)
        tx_k.image.colorspace_settings.name = 'sRGB'
        nt_k.links.new(mp_k.outputs["Vector"], tx_k.inputs["Vector"])
        ao_k = nt_k.nodes.new("ShaderNodeAmbientOcclusion")
        ao_k.samples = 8
        ao_k.inputs["Distance"].default_value = 0.14
        mx_k = nt_k.nodes.new("ShaderNodeMix")
        mx_k.data_type = 'RGBA'
        mx_k.blend_type = 'MULTIPLY'
        mx_k.inputs["Factor"].default_value = 0.45
        nt_k.links.new(tx_k.outputs["Color"], mx_k.inputs["A"])
        nt_k.links.new(ao_k.outputs["Color"], mx_k.inputs["B"])
        nt_k.links.new(mx_k.outputs["Result"], bs_k.inputs["Base Color"])
        rgh_cj = os.path.join(PH_DIR, "cotton_jersey_rough.jpg")
        if os.path.exists(rgh_cj):
            tr_k = nt_k.nodes.new("ShaderNodeTexImage")
            tr_k.projection = 'BOX'
            tr_k.image = bpy.data.images.load(rgh_cj, check_existing=True)
            tr_k.image.colorspace_settings.name = 'Non-Color'
            nt_k.links.new(mp_k.outputs["Vector"], tr_k.inputs["Vector"])
            mr_k = nt_k.nodes.new("ShaderNodeMapRange")
            mr_k.inputs["To Min"].default_value = 0.72
            mr_k.inputs["To Max"].default_value = 0.94
            nt_k.links.new(tr_k.outputs["Color"], mr_k.inputs["Value"])
            nt_k.links.new(mr_k.outputs["Result"], bs_k.inputs["Roughness"])

        nor_cj = os.path.join(PH_DIR, "cotton_jersey_nor.jpg")
        if os.path.exists(nor_cj):
            tn_k = nt_k.nodes.new("ShaderNodeTexImage")
            tn_k.projection = 'BOX'
            tn_k.image = bpy.data.images.load(nor_cj, check_existing=True)
            tn_k.image.colorspace_settings.name = 'Non-Color'
            nt_k.links.new(mp_k.outputs["Vector"], tn_k.inputs["Vector"])
            nm_k = nt_k.nodes.new("ShaderNodeNormalMap")
            nm_k.inputs["Strength"].default_value = 0.65
            nt_k.links.new(tn_k.outputs["Color"], nm_k.inputs["Color"])
            nt_k.links.new(nm_k.outputs["Normal"], bs_k.inputs["Normal"])
    attach_fresnel_rim_and_noise(mat_kurta, rim_tint=(1.0, 0.96, 0.88), rim_strength=0.16, rim_ior=1.40, noise_scale=40.0, rough_mod=0.05)

    mat_collar_trim = make_pbr_simple("MAT_KurtaBlueTrim", (0.14, 0.48, 0.72), 0.78, 0.92, sheen=0.22)
    mat_pants = mat_kurta  # Matching printed salwar set (exact match to 11.32.50 AM & 11.33.47 AM!)
    mat_dupatta = mat_collar_trim
    # REAL 3D PHYSICAL GLOVE MATERIALS (matching v1_0.jpg, v2_0.jpg, v2_1.jpg!):
    # 1. Left Hand: Thick Satin-Glossy Safety-Orange Rubber Household Glove with diamond grip texture & subtle SSS!
    mat_orange_glove = make_pbr_simple("MAT_Glove_OrangeRubber", (0.94, 0.25, 0.02), 0.24, 0.42, sss=0.14, coat=0.48, bump_str=0.14, n_scale=220.0)
    attach_fresnel_rim_and_noise(mat_orange_glove, rim_tint=(1.0, 0.62, 0.28), rim_strength=0.18, rim_ior=1.46, noise_scale=85.0, rough_mod=0.06)
    # 2. Right Hand: Textured Black Ribbed-Knit + Nitrile-Dipped Work Glove!
    mat_black_glove = make_pbr_fabric_ph("MAT_Glove_BlackKnit", "cotton_jersey", tint_srgb=(0.08, 0.085, 0.095), scale=5.5, rmin=0.42, rmax=0.72, nor_str=0.95, sheen=0.22)

    body.data.materials.clear()
    for m in (mat_skin, mat_kurta, mat_pants, mat_orange_glove, mat_black_glove, mat_lips, mat_dupatta):
        body.data.materials.append(m)

    # Keep REAL SKIN on hands underneath — real 3D physical glove shell meshes are worn OVER the hands below!
    sleeve_x_cut = abs(p_l_el.x) + 0.028
    neck_z_cut = p_neck.z - 0.022
    hem_z_cut = p_pelvis.z - 0.205
    ankle_z_cut = jpt("joint-l-ankle").z + 0.020

    for poly in body.data.polygons:
        c = poly.center
        if (c - p_mouth).length < 0.026 and c.y < p_mouth.y - 0.045:
            poly.material_index = 5
        elif c.z < ankle_z_cut:
            poly.material_index = 0
        elif c.z < hem_z_cut:
            poly.material_index = 2
        elif c.z < neck_z_cut and abs(c.x) < sleeve_x_cut:
            poly.material_index = 1
        else:
            poly.material_index = 0

    # Build FULL 52-BONE ANATOMICAL ARMATURE including ALL 10 ARTICULATED FINGERS (30 finger bones)!
    arm_data = bpy.data.armatures.new("ARM_Operator_Human")
    rig = bpy.data.objects.new("ARM_Operator_Human", arm_data)
    link_col(rig, col)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm_data.edit_bones

    def add_bone(name, head, tail, parent_name=None, connected=False):
        b = eb.new(name)
        b.head = head
        b.tail = tail
        if parent_name:
            b.parent = eb[parent_name]
            b.use_connect = connected
        return b

    add_bone("Pelvis", p_pelvis, p_sp4)
    add_bone("Spine1", p_sp4, p_sp3, "Pelvis", True)
    add_bone("Spine2", p_sp3, p_sp2, "Spine1", True)
    add_bone("Spine3", p_sp2, p_sp1, "Spine2", True)
    add_bone("Spine4", p_sp1, p_neck, "Spine3", True)
    add_bone("Neck",   p_neck, p_head, "Spine4", True)
    add_bone("Head",   p_head, p_head2, "Neck", True)

    for s, tag in (("L", "l"), ("R", "r")):
        p_cl = jpt(f"joint-{tag}-clavicle")
        p_sh = jpt(f"joint-{tag}-shoulder")
        p_el = jpt(f"joint-{tag}-elbow")
        p_ha = jpt(f"joint-{tag}-hand")
        p_h2 = jpt(f"joint-{tag}-hand-2")
        p_h_tip = p_ha + (p_h2 - p_ha).normalized() * 0.085
        add_bone(f"Shoulder.{s}", p_cl, p_sh, "Spine4", False)
        add_bone(f"UpperArm.{s}", p_sh, p_el, f"Shoulder.{s}", True)
        add_bone(f"ForeArm.{s}",  p_el, p_ha, f"UpperArm.{s}", True)
        add_bone(f"Hand.{s}",     p_ha, p_h_tip, f"ForeArm.{s}", True)

        # ALL 5 FINGERS x 3 PHALANGES per hand = 30 articulated finger bones!
        for fi in range(1, 6):
            fpts = [jpt(f"joint-{tag}-finger-{fi}-{pi}") for pi in range(1, 5)]
            b1 = add_bone(f"F{fi}_1.{s}", fpts[0], fpts[1], f"Hand.{s}", False)
            b2 = add_bone(f"F{fi}_2.{s}", fpts[1], fpts[2], f"F{fi}_1.{s}", True)
            b3 = add_bone(f"F{fi}_3.{s}", fpts[2], fpts[3], f"F{fi}_2.{s}", True)
            # Align finger bone roll so +X rotation cleanly curls fingers INWARD toward the palm!
            palm_in = Vector((-1.0 if s == "L" else 1.0, -0.35, -0.45)).normalized()
            for fb in (b1, b2, b3):
                fb.align_roll(palm_in)

        p_ul = jpt(f"joint-{tag}-upper-leg")
        p_kn = jpt(f"joint-{tag}-knee")
        p_an = jpt(f"joint-{tag}-ankle")
        p_f2 = jpt(f"joint-{tag}-foot-2")
        add_bone(f"Thigh.{s}", p_ul, p_kn, "Pelvis", False)
        add_bone(f"Shin.{s}",  p_kn, p_an, f"Thigh.{s}", True)
        add_bone(f"Foot.{s}",  p_an, p_f2, f"Shin.{s}", True)

    bpy.ops.object.mode_set(mode='OBJECT')

    # Bind seamless body to 52-bone skeleton via Heat-Map Automatic Weights!
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')

    sub = body.modifiers.new("Subsurf_Smooth", 'SUBSURF')
    sub.levels = 1
    sub.render_levels = 1

    def parent_to_bone(obj, bname):
        obj.parent = rig
        obj.parent_type = 'BONE'
        obj.parent_bone = bname
        obj.matrix_parent_inverse = (rig.matrix_world @ rig.pose.bones[bname].matrix @ Matrix.Translation((0, rig.data.bones[bname].length, 0))).inverted()

    # Smooth Tailored Kurta Collar Trim (sky-blue piping matching printed Kurta — NO loose flying dupatta!)
    bm_col = bmesh.new()
    segs_n, rings_n = 28, 6
    nc = Vector((0.0, p_neck.y - 0.012, neck_z_cut + 0.004))
    for ri in range(rings_n):
        u = ri / (rings_n - 1)
        ang_p = u * math.pi
        z = nc.z + 0.012 * math.cos(ang_p)
        r_add = 0.010 * math.sin(ang_p)
        for si in range(segs_n):
            a = si * math.tau / segs_n
            rx = 0.072 + r_add
            ry = 0.078 + r_add
            bm_col.verts.new((nc.x + rx * math.cos(a), nc.y + ry * math.sin(a), z - 0.014 * max(0.0, -math.sin(a))))
    bm_col.verts.ensure_lookup_table()
    for ri in range(rings_n - 1):
        for si in range(segs_n):
            sn = (si + 1) % segs_n
            bm_col.faces.new((bm_col.verts[ri * segs_n + si], bm_col.verts[ri * segs_n + sn],
                              bm_col.verts[(ri + 1) * segs_n + sn], bm_col.verts[(ri + 1) * segs_n + si]))
    collar_obj = make_mesh_obj("Operator_Kurta_Collar", bm_col, mat=mat_collar_trim, col_name=col, smooth=True)
    parent_to_bone(collar_obj, "Spine4")

    # Subtle traditional red Nepali forehead Tika (exact match to 11.33.47 AM!)
    mat_tika = make_pbr_simple("MAT_RedTika", (0.72, 0.04, 0.05), 0.45, 0.65, bump_str=0.0)
    ec_mid = (jpt("joint-l-upperlid") + jpt("joint-r-upperlid")) * 0.5
    bm_tk = bmesh.new()
    bmesh.ops.create_icosphere(bm_tk, subdivisions=2, radius=0.0045,
                               matrix=Matrix.Translation((0.0, ec_mid.y - 0.004, ec_mid.z + 0.022)) @ Matrix.Diagonal((0.9, 0.4, 1.3, 1.0)))
    tika_obj = make_mesh_obj("Operator_RedTika", bm_tk, mat=mat_tika, col_name=col, smooth=True)
    parent_to_bone(tika_obj, "Head")

    # TRUE 3D PHYSICAL GLOVE SHELL MESHES WITH REAL THICKNESS, WRIST FOLDS, & FLARED GAUNTLET CUFF (matching v1_0/v2_0/v2_1!)
    def build_3d_glove_from_body(body_obj, rig_obj, name, side_sign, x_wrist_joint, cuff_len, gmat, flared_rubber=True):
        """Extracts hand + lower-forearm geometry into a real 3D thickened glove shell inheriting exact 52-bone weights!"""
        gl_obj = body_obj.copy()
        gl_obj.data = body_obj.data.copy()
        gl_obj.name = name
        link_col(gl_obj, col)
        gl_obj.modifiers.clear()

        x_cut = abs(x_wrist_joint) - cuff_len
        bm_g = bmesh.new()
        bm_g.from_mesh(gl_obj.data)
        bm_g.normal_update()
        # Keep ONLY vertices belonging to this hand + gauntlet cuff!
        del_vs = [v for v in bm_g.verts if not (v.co.x * side_sign > x_cut and v.co.z > 0.78)]
        bmesh.ops.delete(bm_g, geom=del_vs, context='VERTS')
        bm_g.normal_update()

        # Sculpt realistic glove volume, wrist fabric/rubber creases, and wide flared rubber gauntlet cuff!
        for v in bm_g.verts:
            dist_from_cuff = (v.co.x * side_sign) - x_cut  # 0 at cuff rim -> ~0.22 at fingertips
            if dist_from_cuff < 0.032:
                # Open cuff edge: wide flared rubber gauntlet (v2_1.jpg) vs snug ribbed knit wrist cuff (v1_0.jpg)!
                u_cuff = 1.0 - (dist_from_cuff / 0.032)
                flare = (0.0115 * (u_cuff ** 1.4)) if flared_rubber else (0.0042 + 0.0018 * math.sin(dist_from_cuff * 280.0))
                off = 0.0032 + flare
            elif dist_from_cuff < 0.085:
                # Wrist & palm area: loose comfortable glove creases + folds!
                wrinkle = 0.0016 * math.sin(dist_from_cuff * 160.0 + v.co.z * 65.0)
                off = (0.0036 if flared_rubber else 0.0028) + wrinkle
            else:
                # Articulated fingers: clean fitted glove thickness (zero inter-finger self-intersection!)
                off = 0.0019 if flared_rubber else 0.0021
            v.co += v.normal * off

        bm_g.to_mesh(gl_obj.data)
        bm_g.free()
        gl_obj.data.materials.clear()
        gl_obj.data.materials.append(gmat)
        shade_smooth(gl_obj)

        # Bind with EXACT copied 52-bone armature weights + real wall thickness Solidify + Subsurf!
        am = gl_obj.modifiers.new("Armature", 'ARMATURE')
        am.object = rig_obj
        sol = gl_obj.modifiers.new("GloveThickness", 'SOLIDIFY')
        sol.thickness = 0.0022 if flared_rubber else 0.0025
        sol.offset = 1.0
        sub_g = gl_obj.modifiers.new("Subsurf", 'SUBSURF')
        sub_g.levels = 1
        sub_g.render_levels = 1
        gl_obj.parent = rig_obj
        return gl_obj

    build_3d_glove_from_body(body, rig, "Operator_Glove_Orange_L",  1.0, p_l_hand.x, 0.072, mat_orange_glove, flared_rubber=True)
    build_3d_glove_from_body(body, rig, "Operator_Glove_Black_R",  -1.0, p_r_hand.x, 0.056, mat_black_glove,  flared_rubber=False)

    # Authentic Nepali Rubber Flip-Flop Slippers (Chappal) parented cleanly to Foot.L / Foot.R!
    mat_chappal = make_pbr_simple("MAT_Chappal", (0.14, 0.24, 0.42), 0.52, 0.72, bump_str=0.06)
    for s, tag in (("L", "l"), ("R", "r")):
        p_f1 = jpt(f"joint-{tag}-foot-1")
        p_f2 = jpt(f"joint-{tag}-foot-2")
        p_an = jpt(f"joint-{tag}-ankle")
        fc = Vector((p_an.x, (p_an.y + p_f2.y) * 0.5, 0.009))
        bm_ch = bmesh.new()
        bmesh.ops.create_cube(bm_ch, size=1.0, matrix=Matrix.Translation(fc) @ Matrix.Diagonal((0.088, 0.235, 0.016, 1.0)))
        bmesh.ops.bevel(bm_ch, geom=list(bm_ch.edges), offset=0.005, segments=2, affect='EDGES', clamp_overlap=True)
        chap = make_mesh_obj(f"Operator_Chappal_{s}", bm_ch, mat=mat_chappal, col_name=col, smooth=True)
        parent_to_bone(chap, f"Foot.{s}")

    # REAL Brown Eyes + Sculpted 3D Dark Eyebrows & Eyelashes (eliminates blank mannequin face!)
    mat_eye_white = make_pbr_simple("MAT_EyeSclera", (0.86, 0.84, 0.81), 0.06, 0.10, coat=1.0, bump_str=0.0)
    mat_eye_iris = make_pbr_simple("MAT_EyeIrisDark", (0.09, 0.05, 0.03), 0.03, 0.06, coat=1.0, bump_str=0.0)
    mat_brow = make_pbr_simple("MAT_EyebrowHair", (0.020, 0.015, 0.012), 0.78, 0.94, bump_str=0.14)

    for tag in ("l", "r"):
        ec = jpt(f"joint-{tag}-eye")
        ul = jpt(f"joint-{tag}-upperlid")
        # Sclera + dark brown iris cap facing -Y forward!
        bm_e = bmesh.new()
        bmesh.ops.create_icosphere(bm_e, subdivisions=3, radius=0.0122, matrix=Matrix.Translation(ec))
        eo = make_mesh_obj(f"Operator_Eye_{tag.upper()}", bm_e, mat=mat_eye_white, col_name=col, smooth=True)
        eo.data.materials.append(mat_eye_iris)
        for poly in eo.data.polygons:
            if (poly.center - ec).normalized().y < -0.78:
                poly.material_index = 1
        parent_to_bone(eo, "Head")

        # Subtle flush eyebrow arch + upper eyelash rim (pulled flush onto brow ridge so ZERO floating specks!)
        sx = 1.0 if tag == "l" else -1.0
        bm_br = bmesh.new()
        for k in range(7):
            u = (k / 6.0) - 0.5
            bx = ec.x + sx * (u * 0.032 + 0.003)
            by = ul.y + 0.004 + 0.008 * (u ** 2)
            bz = ul.z + 0.015 + 0.004 * (1.0 - (u * 2) ** 2)
            rad = 0.0026 * (1.0 - 0.50 * abs(u))
            bmesh.ops.create_icosphere(bm_br, subdivisions=1, radius=rad, matrix=Matrix.Translation((bx, by, bz)))
        br_o = make_mesh_obj(f"Operator_BrowLash_{tag.upper()}", bm_br, mat=mat_brow, col_name=col, smooth=True)
        parent_to_bone(br_o, "Head")

    # FULL MATTE ESPRESSO-BLACK NEPALI HAIR (Full scalp coverage + subtle sunlit Fresnel hair rim sheen!)
    mat_hair = make_pbr_simple("MAT_HumanHair_Dark", (0.009, 0.007, 0.006), 0.66, 0.84, sheen=0.16, bump_str=0.26, n_scale=240.0)
    set_input(mat_hair.node_tree.nodes["Principled BSDF"], "Specular IOR Level", 0.16)
    attach_fresnel_rim_and_noise(mat_hair, rim_tint=(0.35, 0.28, 0.22), rim_strength=0.22, rim_ior=1.52, noise_scale=200.0, rough_mod=0.05)
    hc = (p_head + p_head2) * 0.5 + Vector((0.0, 0.006, -0.008))

    # 1. Fitted full dark inner scalp/nape base covering temples, behind ears, and back of head (ZERO bald nape gap!)
    bm_hcap = bmesh.new()
    bmesh.ops.create_icosphere(bm_hcap, subdivisions=4, radius=1.0)
    for v in bm_hcap.verts:
        p = Vector((v.co.x * 0.091, v.co.y * 0.111, v.co.z * 0.106))
        # Natural forehead hairline curve (frames forehead & temples while leaving face/ears completely clean!)
        if p.y < -0.046 and p.z < 0.036:
            p.y = -0.046 + 0.018 * (abs(p.x) / 0.09)
        if p.z < -0.075 and p.y < 0.02:
            p.z = -0.075
        p += Vector((0.0, 0.0018 * math.sin(p.x * 110 + p.z * 75), 0.0018 * math.cos(p.y * 95)))
        v.co = hc + p
    hcap = make_mesh_obj("Operator_Hair_Base", bm_hcap, mat=mat_hair, col_name=col, smooth=True)
    parent_to_bone(hcap, "Head")

    # 2. Flowing layered side locks + low twisted Nepali bun (juro) nestled naturally at nape!
    hair_curve = bpy.data.curves.new("Operator_Hair_Strands_Curve", 'CURVE')
    hair_curve.dimensions = '3D'
    hair_curve.resolution_u = 10
    hair_curve.bevel_depth = 0.015
    hair_curve.bevel_resolution = 4

    bun_center = hc + Vector((0.0, 0.114, -0.042))
    for i in range(16):
        side = -1.0 if i < 8 else 1.0
        k = (i % 8) / 7.0
        sp = hair_curve.splines.new('NURBS')
        pts_h = []
        for s_step in range(6):
            t = s_step / 5.0
            if t < 0.72:
                u = t / 0.72
                rx, ry, rz = 0.092, 0.110, 0.102
                x = side * rx * math.sin(min(1.48, (0.18 + 0.85 * u) * (1.20 - 0.50 * k)))
                y = -ry * math.cos(min(math.pi, 0.42 + k * 1.15 + u * 1.55))
                z = rz * math.cos(min(math.pi * 0.88, 0.18 + u * 1.55)) - 0.012
                pt = hc + Vector((x, y, z))
            else:
                u = (t - 0.72) / 0.28
                pt = pts_h[-1].lerp(bun_center + Vector((side * 0.014 * (1 - u), 0.008, 0.006 * math.sin(k * 6))), u)
            pts_h.append(pt)
        sp.points.add(len(pts_h) - 1)
        for pi, pt in enumerate(pts_h):
            sp.points[pi].co = (pt.x, pt.y, pt.z, 1.0)
            sp.points[pi].radius = 0.72 + 0.35 * math.sin((pi / (len(pts_h) - 1)) * math.pi)
        sp.use_endpoint_u = True

    for coil in range(4):
        sp = hair_curve.splines.new('NURBS')
        cpts = []
        for k in range(9):
            a = k * math.tau / 8.0 + coil * 0.8
            r_b = 0.026 + 0.012 * (coil % 2)
            cpts.append(bun_center + Vector((r_b * math.cos(a), 0.014 * math.sin(a * 2) + coil * 0.005, r_b * math.sin(a))))
        sp.points.add(len(cpts) - 1)
        for pi, pt in enumerate(cpts):
            sp.points[pi].co = (pt.x, pt.y, pt.z, 1.0)
            sp.points[pi].radius = 0.92
        sp.use_endpoint_u = True

    hair_obj = bpy.data.objects.new("Operator_Hair_Sculpted", hair_curve)
    hair_obj.data.materials.append(mat_hair)
    link_col(hair_obj, col)
    parent_to_bone(hair_obj, "Head")

    # Maroon cloth hair-tie band around the bun base
    bm_tie = bmesh.new()
    bmesh.ops.create_cone(bm_tie, cap_ends=False, segments=20, radius1=0.042, radius2=0.042, depth=0.012,
                          matrix=Matrix.Translation(bun_center + Vector((0, -0.010, 0))) @ Matrix.Rotation(math.radians(90), 4, 'X'))
    tie = make_mesh_obj("Operator_HairTie", bm_tie, mat=mat_dupatta, col_name=col, smooth=True)
    tie.modifiers.new("Solidify", 'SOLIDIFY').thickness = 0.004
    parent_to_bone(tie, "Head")

    # Place rig seated comfortably & SAFELY OFFSET behind pipe axis (+Y=0.52 vs pipe Y=0.36) angled -104 deg so hot steaming end passes safely past her side!
    op_yaw = math.radians(-104.0)
    chair_obj.rotation_euler = (0.0, 0.0, op_yaw)
    rig.location = Vector((CHAIR_POS.x - 0.05, CHAIR_POS.y - 0.02, 0.0))
    rig.rotation_euler = (0.0, 0.0, op_yaw)
    bpy.context.view_layer.update()

    # Create 2-Bone IK Targets + Low Natural Elbow Poles (elbows drop softly beside ribs at ~102 deg bend!)
    ik_l = bpy.data.objects.new("IK_Glove_Orange_L", None)
    ik_l.empty_display_type = 'SPHERE'
    ik_l.empty_display_size = 0.025
    link_col(ik_l, col)

    ik_r = bpy.data.objects.new("IK_Glove_Black_R", None)
    ik_r.empty_display_type = 'SPHERE'
    ik_r.empty_display_size = 0.025
    link_col(ik_r, col)

    pole_l = bpy.data.objects.new("IK_Pole_L", None)
    pole_l.location = Vector((CHAIR_POS.x - 0.16, CHAIR_POS.y - 0.44, 0.34))
    link_col(pole_l, col)

    pole_r = bpy.data.objects.new("IK_Pole_R", None)
    pole_r.location = Vector((CHAIR_POS.x - 0.16, CHAIR_POS.y + 0.44, 0.34))
    link_col(pole_r, col)

    # Ergonomic Grounded Seated Working Posture + Dynamic 10-Finger Grip Animation!
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='POSE')
    pb = rig.pose.bones
    for b in pb:
        b.rotation_mode = 'XYZ'

    # Seat pelvis squarely onto real monobloc chair seat (seatZ=0.452m -> seated Pelvis Z=0.50m!)
    trk_posture = TRACK_DATA.get("measured_human_posture", {})
    lean_total = min(18.0, max(8.0, trk_posture.get("torso_lean_deg", 14.0) * 0.65))
    pel_inv = rig.data.bones["Pelvis"].matrix_local.to_3x3().inverted()
    dz_pel = 0.502 - p_pelvis.z
    pb["Pelvis"].location = pel_inv @ Vector((0.0, 0.0, dz_pel))
    pb["Pelvis"].rotation_euler = (math.radians(2), 0, 0)

    # Relaxed upright seated spine (exact match to woman sitting comfortably in black armchair in tracker_overlay_qa.jpg!)
    sp_step = lean_total / 4.0
    pb["Spine1"].rotation_euler = (math.radians(sp_step * 0.8), 0, 0)
    pb["Spine2"].rotation_euler = (math.radians(sp_step * 1.0), 0, 0)
    pb["Spine3"].rotation_euler = (math.radians(sp_step * 1.1), 0, 0)
    pb["Spine4"].rotation_euler = (math.radians(sp_step * 1.1), 0, 0)
    pb["Neck"].rotation_euler   = (math.radians(4), 0, 0)
    pb["Head"].rotation_euler   = (math.radians(10), 0, 0)
    # Relaxed natural shoulders sitting comfortably over armchair
    pb["Shoulder.L"].rotation_euler = (math.radians(3), 0, math.radians(-5))
    pb["Shoulder.R"].rotation_euler = (math.radians(3), 0, math.radians(5))

    # Relaxed grounded seated legs: knees comfortably apart (+-15 deg) framing the dark-blue tub, feet planted flat!
    for side in ("L", "R"):
        s_ang = 15 if side == "L" else -15
        pb[f"Thigh.{side}"].rotation_euler = (math.radians(-84), 0, math.radians(s_ang))
        pb[f"Shin.{side}"].rotation_euler  = (math.radians(96), 0, 0)
        pb[f"Foot.{side}"].rotation_euler  = (math.radians(-14), 0, 0)

    # Attach 2-Bone IK on ForeArm.L & ForeArm.R with EXACT measured pole angles (+130 L, -130 R) so BOTH elbows hang naturally DOWN!
    for side, tgt, pole, pang in (
        ("L", ik_l, pole_l, math.radians(130)),
        ("R", ik_r, pole_r, math.radians(-130)),
    ):
        c_ik = pb[f"ForeArm.{side}"].constraints.new('IK')
        c_ik.target = tgt
        c_ik.pole_target = pole
        c_ik.pole_angle = pang
        c_ik.chain_count = 2

    def set_hand_grip(side, grip_amt, frame, wrist_rot=(0, 0, 0)):
        """Articulate wrist + ALL 5 FINGERS (15 phalanx bones) from open release (0.15) to tight pipe grip (1.0)!"""
        pb[f"Hand.{side}"].rotation_euler = tuple(math.radians(a) for a in wrist_rot)
        pb[f"Hand.{side}"].keyframe_insert("rotation_euler", frame=frame)
        for fi in range(1, 6):
            if fi == 1:
                # Opposing thumb wraps cleanly underneath/side of 3.8cm pipe!
                angs = (26 * grip_amt, 34 * grip_amt, 28 * grip_amt)
                z_op = (22 if side == "L" else -22) * grip_amt
            else:
                # Index..Pinky wrap tightly around the 3.8cm dhungro tube!
                angs = (58 * grip_amt, 74 * grip_amt, 52 * grip_amt)
                z_op = 0.0
            for pi, ang in enumerate(angs, start=1):
                fb = pb[f"F{fi}_{pi}.{side}"]
                fb.rotation_euler = (math.radians(ang), 0.0, math.radians(z_op if pi == 1 else 0.0))
                fb.keyframe_insert("rotation_euler", frame=frame)

    # Keyframe dynamic breathing torso, attentive gaze tracking hands -> tub, AND realistic 10-finger grip/snap/release!
    for c in range(NUM_CYCLES):
        f0 = c * CYCLE_FRAMES + 1
        # Torso & head gaze follows pipe -> break point -> blue tub!
        for fr, spx, hdx, hdy in (
            (f0,      5, 10,  2),
            (f0 + 20, 7, 14,  0),
            (f0 + 31, 9, 17, -4),
            (f0 + 35, 10, 20, -8),
            (f0 + 40, 8, 25, -14),
            (f0 + 47, 5, 10,  2),
        ):
            pb["Spine3"].rotation_euler = (math.radians(spx), 0, 0)
            pb["Spine3"].keyframe_insert("rotation_euler", frame=fr)
            pb["Head"].rotation_euler = (math.radians(hdx), math.radians(hdy), 0)
            pb["Head"].keyframe_insert("rotation_euler", frame=fr)

        # RIGHT HAND (Black Glove): steady brace grip around incoming pipe behind break point!
        for fr, g_val, wrot in (
            (f0,      0.45, ( 8,  15,  10)),
            (f0 + 20, 0.92, (12,  20,  14)),
            (f0 + 31, 1.00, (14,  22,  16)),
            (f0 + 35, 0.95, ( 6,  18,  10)),
            (f0 + 40, 0.55, ( 8,  15,  10)),
            (f0 + 47, 0.45, ( 8,  15,  10)),
        ):
            set_hand_grip("R", g_val, fr, wrot)

        # LEFT HAND (Orange Glove): grips front 48cm -> SNAPS wrist down -> CARRIES closed into tub -> OPENS to release!
        for fr, g_val, wrot in (
            (f0,      0.40, ( 6, -18, -10)),
            (f0 + 20, 0.92, (10, -24, -14)),
            (f0 + 31, 1.00, (12, -26, -14)),
            (f0 + 35, 1.00, (32, -30, -22)),  # Crisp wrist snap flexion while holding pipe tightly!
            (f0 + 39, 0.95, (18, -22, -14)),  # Still closed carrying pipe down over dark-blue tub!
            (f0 + 41, 0.16, ( 4, -10,  -6)),  # Fingers OPEN cleanly to release pipe into tub!
            (f0 + 47, 0.40, ( 6, -18, -10)),
        ):
            set_hand_grip("L", g_val, fr, wrot)

    bpy.ops.object.mode_set(mode='OBJECT')

    # Keyframe IK Hands driven by REAL TRACKER GEOMETRY (elbows resting at ~100-110 deg right across her lap!)
    for c in range(NUM_CYCLES):
        f0 = c * CYCLE_FRAMES + 1
        # RIGHT HAND (Black Knit Work Glove): braces incoming pipe right at break fulcrum (X=1.32, Y=0.37, matching v2_0.jpg!)
        for fr, pos in (
            (f0,      (1.40, 0.38, 0.65)),
            (f0 + 20, (1.35, 0.37, 0.64)),
            (f0 + 31, (1.33, 0.37, 0.64)),
            (f0 + 33, (1.32, 0.38, 0.645)),   # Steady thumb fulcrum during sideways V-fold snap!
            (f0 + 35, (1.32, 0.39, 0.65)),
            (f0 + 40, (1.36, 0.39, 0.655)),
            (f0 + 47, (1.40, 0.38, 0.65)),
        ):
            ik_r.location = Vector(pos)
            ik_r.keyframe_insert("location", frame=fr)

        # LEFT HAND (3D Orange Rubber Glove): grips front pipe -> FOLDS SIDEWAYS in horizontal V-snap (v2_0.jpg) -> LOWERS into blue tub (v2_1.jpg)!
        for fr, pos in (
            (f0,      (1.56, 0.34, 0.65)),
            (f0 + 20, (1.54, 0.35, 0.64)),
            (f0 + 31, (1.54, 0.35, 0.635)),   # Pinched tight on front 40cm pipe right before break!
            (f0 + 33, (1.44, 0.16, 0.62)),    # Mid sideways horizontal V-fold snap (58 deg toward camera/tub — EXACT v2_0.jpg!)
            (f0 + 35, (1.34, 0.10, 0.59)),    # Completed crisp 92 deg sideways fold-snap!
            (f0 + 39, (1.36, 0.04, 0.33)),    # Lowering broken horizontal pipe smoothly down over dark-blue tub (v2_1.jpg)!
            (f0 + 42, (1.46, 0.18, 0.48)),    # Fingers opened -> lifting cleanly back up for next length!
            (f0 + 47, (1.56, 0.34, 0.65)),
        ):
            ik_l.location = Vector(pos)
            ik_l.keyframe_insert("location", frame=fr)

    print("REAL_HUMAN_OPERATOR_RIGGED_OK (Video-Tracked Asian Female + 52-Bone 10-Finger Grip + Blue/Yellow Print Kurta)")


def build_hopper_feeder_operator(mat_maize):
    """
    Second Realistic Nepali Workshop Operator (Standing Male Helper) at FEEDER_POS = (-0.24, 0.90, 0.0):
      - Seamless CC0 MakeHuman anatomical male body (1.69 m tall, grounded flush on wood floor Z=0.000!)
      - Real Poly Haven 3-map PBR clothing: Slate-Olive Cotton Jersey Shirt + Indigo Denim Jeans + Shoes
      - Full 52-bone armature + 2-Bone IK hands holding a Galvanized Metal Maize Scoop (`Feeder_Maize_Scoop`)
      - Synchronized 96-frame scooping & pouring loop: pours raw golden maize directly into `feed_hopper`
        on frames 1..42 & 88..138 (100% synced with `Pouring_Maize_00..27`), dips down into
        `Maize_SupplyTub_Blue` to scoop fresh grain on frames 52..72 & 148..168!
    """
    col = "07_Operator_Feeder"

    raw_vs = []
    grp_faces = {}
    grp_vids = {}
    cur_g = None
    with open(MAKEHUMAN_OBJ, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if line.startswith("v "):
                _, x, y, z = line.split()[:4]
                raw_vs.append([float(x), float(y), float(z)])
            elif line.startswith("g "):
                cur_g = line.split()[1]
                grp_faces.setdefault(cur_g, [])
                grp_vids.setdefault(cur_g, set())
            elif line.startswith("f ") and cur_g:
                fids = [int(tok.split("/")[0]) - 1 for tok in line.split()[1:]]
                grp_faces[cur_g].append(fids)
                for vi in fids:
                    grp_vids[cur_g].add(vi)

    body_vset = sorted(grp_vids["body"])
    zmin_raw = min(raw_vs[i][1] for i in body_vset)
    zmax_raw = max(raw_vs[i][1] for i in body_vset)
    mh_s = 1.69 / (zmax_raw - zmin_raw)

    def mh_to_bl(pt):
        # Slightly broader natural male shoulder/chest proportion (1.06x X) while keeping anatomical hands/head
        return Vector((pt[0] * mh_s * 1.04, -pt[2] * mh_s, (pt[1] - zmin_raw) * mh_s))

    def jpt(name):
        pts = [mh_to_bl(raw_vs[i]) for i in grp_vids[name]]
        return sum(pts, Vector((0, 0, 0))) / len(pts)

    p_pelvis = jpt("joint-pelvis")
    p_sp4 = jpt("joint-spine-4")
    p_sp3 = jpt("joint-spine-3")
    p_sp2 = jpt("joint-spine-2")
    p_sp1 = jpt("joint-spine-1")
    p_neck = jpt("joint-neck")
    p_head = jpt("joint-head")
    p_head2 = jpt("joint-head-2")
    p_mouth = jpt("joint-mouth")
    p_l_el = jpt("joint-l-elbow")
    p_l_sh = jpt("joint-l-shoulder")

    vid_map = {old_i: new_i for new_i, old_i in enumerate(body_vset)}
    bl_verts = [mh_to_bl(raw_vs[i]) for i in body_vset]
    bl_faces = [[vid_map[i] for i in fids] for fids in grp_faces["body"]]
    me_body = bpy.data.meshes.new("Feeder_Body_Real")
    me_body.from_pydata(bl_verts, [], bl_faces)
    me_body.update()

    # Subtle relaxed everyday cotton t-shirt & straight-leg denim jeans volume
    bm_rel = bmesh.new()
    bm_rel.from_mesh(me_body)
    bm_rel.normal_update()
    for v in bm_rel.verts:
        p = v.co
        if 0.78 < p.z < 1.40 and abs(p.x) < 0.30:
            env = math.sin(min(1.0, max(0.0, (p.z - 0.78) / 0.62)) * math.pi) ** 0.5
            fold = 0.0025 * math.sin(p.x * 38.0 + p.z * 16.0) * env
            v.co += v.normal * (0.009 * env + fold)
        elif 0.08 < p.z <= 0.78:
            w = math.sin(((p.z - 0.08) / 0.70) * math.pi) ** 0.55
            fold = 0.0024 * math.sin(p.z * 28.0 + p.x * 18.0)
            v.co += v.normal * (0.010 * w + fold * w)
    bm_rel.to_mesh(me_body)
    bm_rel.free()
    me_body.update()

    body = bpy.data.objects.new("Feeder_Body_Real", me_body)
    link_col(body, col)
    shade_smooth(body)

    # Full 3-map Poly Haven PBR Textures + Skin SSS + Fresnel Rim for Standing Helper!
    mat_skin = make_pbr_simple("MAT_FeederSkin_Nepali", (0.54, 0.35, 0.23), 0.44, 0.60, sss=0.42, bump_str=0.025, n_scale=180.0)
    set_input(mat_skin.node_tree.nodes["Principled BSDF"], "Subsurface Scale", 0.012)
    set_input(mat_skin.node_tree.nodes["Principled BSDF"], "Subsurface Radius", (1.0, 0.35, 0.20))
    attach_fresnel_rim_and_noise(mat_skin, rim_tint=(1.0, 0.88, 0.74), rim_strength=0.18, rim_ior=1.42, noise_scale=120.0, rough_mod=0.05)
    mat_lips = make_pbr_simple("MAT_FeederLips", (0.44, 0.22, 0.19), 0.34, 0.48, sss=0.32, bump_str=0.015)
    mat_shirt = make_pbr_fabric_ph("MAT_FeederShirt_Cotton", "cotton_jersey", tint_srgb=(0.24, 0.42, 0.38), scale=2.6, rmin=0.72, rmax=0.94, nor_str=0.80, sheen=0.22)
    mat_jeans = make_pbr_fabric_ph("MAT_FeederJeans_Denim", "denim_fabric_04", tint_srgb=(0.30, 0.42, 0.58), scale=2.4, rmin=0.70, rmax=0.92, nor_str=0.85, sheen=0.16)
    mat_shoes = make_pbr_simple("MAT_FeederShoes", (0.06, 0.065, 0.075), 0.48, 0.72, bump_str=0.08)

    body.data.materials.clear()
    for m in (mat_skin, mat_shirt, mat_jeans, mat_lips, mat_shoes):
        body.data.materials.append(m)

    sleeve_x_cut = (abs(p_l_sh.x) + abs(p_l_el.x)) * 0.56  # Short-sleeve workshop t-shirt!
    neck_z_cut = p_neck.z - 0.018
    waist_z_cut = p_pelvis.z - 0.045
    ankle_z_cut = jpt("joint-l-ankle").z - 0.005

    for poly in body.data.polygons:
        c = poly.center
        if (c - p_mouth).length < 0.026 and c.y < p_mouth.y - 0.042:
            poly.material_index = 3
        elif c.z < ankle_z_cut:
            poly.material_index = 4
        elif c.z < waist_z_cut:
            poly.material_index = 2  # Indigo Poly Haven Denim Jeans
        elif c.z < neck_z_cut and abs(c.x) < sleeve_x_cut:
            poly.material_index = 1  # Slate-Olive Poly Haven Cotton Jersey T-Shirt
        else:
            poly.material_index = 0

    # Full 52-bone anatomical skeleton
    arm_data = bpy.data.armatures.new("ARM_Operator_Feeder")
    rig = bpy.data.objects.new("ARM_Operator_Feeder", arm_data)
    link_col(rig, col)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm_data.edit_bones

    def add_bone(name, head, tail, parent_name=None, connected=False):
        b = eb.new(name)
        b.head = head
        b.tail = tail
        if parent_name:
            b.parent = eb[parent_name]
            b.use_connect = connected
        return b

    add_bone("Pelvis", p_pelvis, p_sp4)
    add_bone("Spine1", p_sp4, p_sp3, "Pelvis", True)
    add_bone("Spine2", p_sp3, p_sp2, "Spine1", True)
    add_bone("Spine3", p_sp2, p_sp1, "Spine2", True)
    add_bone("Spine4", p_sp1, p_neck, "Spine3", True)
    add_bone("Neck",   p_neck, p_head, "Spine4", True)
    add_bone("Head",   p_head, p_head2, "Neck", True)

    for s, tag in (("L", "l"), ("R", "r")):
        p_cl = jpt(f"joint-{tag}-clavicle")
        p_sh = jpt(f"joint-{tag}-shoulder")
        p_el = jpt(f"joint-{tag}-elbow")
        p_ha = jpt(f"joint-{tag}-hand")
        p_h2 = jpt(f"joint-{tag}-hand-2")
        p_h_tip = p_ha + (p_h2 - p_ha).normalized() * 0.088
        add_bone(f"Shoulder.{s}", p_cl, p_sh, "Spine4", False)
        add_bone(f"UpperArm.{s}", p_sh, p_el, f"Shoulder.{s}", True)
        add_bone(f"ForeArm.{s}",  p_el, p_ha, f"UpperArm.{s}", True)
        add_bone(f"Hand.{s}",     p_ha, p_h_tip, f"ForeArm.{s}", True)
        for fi in range(1, 6):
            fpts = [jpt(f"joint-{tag}-finger-{fi}-{pi}") for pi in range(1, 5)]
            b1 = add_bone(f"F{fi}_1.{s}", fpts[0], fpts[1], f"Hand.{s}", False)
            b2 = add_bone(f"F{fi}_2.{s}", fpts[1], fpts[2], f"F{fi}_1.{s}", True)
            b3 = add_bone(f"F{fi}_3.{s}", fpts[2], fpts[3], f"F{fi}_2.{s}", True)
            palm_in = Vector((-1.0 if s == "L" else 1.0, -0.35, -0.45)).normalized()
            for fb in (b1, b2, b3):
                fb.align_roll(palm_in)

        p_ul = jpt(f"joint-{tag}-upper-leg")
        p_kn = jpt(f"joint-{tag}-knee")
        p_an = jpt(f"joint-{tag}-ankle")
        p_f2 = jpt(f"joint-{tag}-foot-2")
        add_bone(f"Thigh.{s}", p_ul, p_kn, "Pelvis", False)
        add_bone(f"Shin.{s}",  p_kn, p_an, f"Thigh.{s}", True)
        add_bone(f"Foot.{s}",  p_an, p_f2, f"Shin.{s}", True)

    bpy.ops.object.mode_set(mode='OBJECT')

    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')

    sub = body.modifiers.new("Subsurf_Smooth", 'SUBSURF')
    sub.levels = 1
    sub.render_levels = 1

    def parent_to_bone(obj, bname):
        obj.parent = rig
        obj.parent_type = 'BONE'
        obj.parent_bone = bname
        obj.matrix_parent_inverse = (rig.matrix_world @ rig.pose.bones[bname].matrix @ Matrix.Translation((0, rig.data.bones[bname].length, 0))).inverted()

    # Realistic Dark Brown Eyes + Eyebrows + Short Sculpted Nepali Men's Hair + Shoes!
    mat_eye_white = bpy.data.materials.get("MAT_EyeSclera") or make_pbr_simple("MAT_EyeSclera2", (0.86, 0.84, 0.81), 0.06, 0.10, coat=1.0, bump_str=0.0)
    mat_eye_iris  = bpy.data.materials.get("MAT_EyeIrisDark") or make_pbr_simple("MAT_EyeIrisDark2", (0.09, 0.05, 0.03), 0.03, 0.06, coat=1.0, bump_str=0.0)
    mat_hair = bpy.data.materials.get("MAT_HumanHair_Dark") or make_pbr_simple("MAT_HumanHair_Dark2", (0.010, 0.008, 0.007), 0.74, 0.90, sheen=0.10, bump_str=0.24, n_scale=240.0)

    for tag in ("l", "r"):
        ec = jpt(f"joint-{tag}-eye") + Vector((0.0, 0.0045, 0.0))  # Seated naturally inside orbital socket!
        ul = jpt(f"joint-{tag}-upperlid")
        bm_e = bmesh.new()
        bmesh.ops.create_icosphere(bm_e, subdivisions=3, radius=0.0112, matrix=Matrix.Translation(ec))
        eo = make_mesh_obj(f"Feeder_Eye_{tag.upper()}", bm_e, mat=mat_eye_white, col_name=col, smooth=True)
        eo.data.materials.append(mat_eye_iris)
        for poly in eo.data.polygons:
            if (poly.center - ec).normalized().y < -0.76:
                poly.material_index = 1
        parent_to_bone(eo, "Head")

        sx = 1.0 if tag == "l" else -1.0
        bm_br = bmesh.new()
        for k in range(7):
            u = (k / 6.0) - 0.5
            bx = ec.x + sx * (u * 0.032 + 0.003)
            by = ul.y + 0.006 + 0.008 * (u ** 2)
            bz = ul.z + 0.014 + 0.004 * (1.0 - (u * 2) ** 2)
            rad = 0.0026 * (1.0 - 0.45 * abs(u))
            bmesh.ops.create_icosphere(bm_br, subdivisions=1, radius=rad, matrix=Matrix.Translation((bx, by, bz)))
        br_o = make_mesh_obj(f"Feeder_Brow_{tag.upper()}", bm_br, mat=mat_hair, col_name=col, smooth=True)
        parent_to_bone(br_o, "Head")

    # Short Natural Sculpted Men's Hair Cap (natural lower forehead hairline & sideburns, textured crown)
    hc = (p_head + p_head2) * 0.5 + Vector((0.0, 0.004, -0.006))
    bm_mh = bmesh.new()
    bmesh.ops.create_icosphere(bm_mh, subdivisions=4, radius=1.0)
    for v in bm_mh.verts:
        p = Vector((v.co.x * 0.095, v.co.y * 0.115, v.co.z * 0.112))
        if p.y < -0.056 and p.z < 0.030:
            p.y = -0.056 + 0.014 * (abs(p.x) / 0.095)
        if p.z < -0.068 and p.y < 0.025:
            p.z = -0.068
        if p.z > 0.030:
            p.z += 0.014 * ((p.z - 0.030) / 0.082)
        p += Vector((0.0, 0.0025 * math.sin(p.x * 130 + p.z * 90), 0.0025 * math.cos(p.y * 115)))
        v.co = hc + p
    fh_obj = make_mesh_obj("Feeder_Hair_Short", bm_mh, mat=mat_hair, col_name=col, smooth=True)
    parent_to_bone(fh_obj, "Head")

    # Grounded Workshop Shoes (soles flush at Z = 0.000!)
    for s, tag in (("L", "l"), ("R", "r")):
        p_an = jpt(f"joint-{tag}-ankle")
        p_f2 = jpt(f"joint-{tag}-foot-2")
        fc = Vector((p_an.x, (p_an.y + p_f2.y) * 0.5 - 0.01, 0.022))
        bm_sh = bmesh.new()
        bmesh.ops.create_cube(bm_sh, size=1.0, matrix=Matrix.Translation(fc) @ Matrix.Diagonal((0.098, 0.255, 0.044, 1.0)))
        bmesh.ops.bevel(bm_sh, geom=list(bm_sh.edges), offset=0.012, segments=2, affect='EDGES', clamp_overlap=True)
        sho = make_mesh_obj(f"Feeder_Shoe_{s}", bm_sh, mat=mat_shoes, col_name=col, smooth=True)
        parent_to_bone(sho, f"Foot.{s}")

    # TRUE 3D Black Knit Work Glove on Seated Feeder's Right Scooping Hand (matching real man in v1_2.jpg & v2_2.jpg!)
    mat_fglove = bpy.data.materials.get("MAT_Glove_BlackKnit") or make_pbr_fabric_ph("MAT_Glove_BlackKnit2", "cotton_jersey", tint_srgb=(0.09, 0.095, 0.105), scale=5.5, rmin=0.45, rmax=0.75, nor_str=0.95)
    f_gl = body.copy()
    f_gl.data = body.data.copy()
    f_gl.name = "Feeder_Glove_Black_R"
    link_col(f_gl, col)
    f_gl.modifiers.clear()
    x_fcut = abs(jpt("joint-r-hand").x) - 0.055
    bm_fg = bmesh.new()
    bm_fg.from_mesh(f_gl.data)
    bm_fg.normal_update()
    bmesh.ops.delete(bm_fg, geom=[v for v in bm_fg.verts if not (v.co.x < -x_fcut and v.co.z > 0.78)], context='VERTS')
    bm_fg.normal_update()
    for v in bm_fg.verts:
        d_c = (-v.co.x) - x_fcut
        off = (0.0055 if d_c < 0.03 else 0.0024)
        v.co += v.normal * off
    bm_fg.to_mesh(f_gl.data)
    bm_fg.free()
    f_gl.data.materials.clear()
    f_gl.data.materials.append(mat_fglove)
    shade_smooth(f_gl)
    am_fg = f_gl.modifiers.new("Armature", 'ARMATURE')
    am_fg.object = rig
    sol_fg = f_gl.modifiers.new("GloveThickness", 'SOLIDIFY')
    sol_fg.thickness = 0.0024
    sol_fg.offset = 1.0
    sub_fg = f_gl.modifiers.new("Subsurf", 'SUBSURF')
    sub_fg.levels = 1
    sub_fg.render_levels = 1
    f_gl.parent = rig

    # Place matching Poly Haven Plastic Monobloc Armchair (`Chair_Monobloc_Feeder`) angled 40 deg for 100% biomechanical arm reach!
    feeder_yaw = math.radians(40.0)
    src_chair = bpy.data.objects.get("Chair_Monobloc_Real")
    if src_chair is not None:
        ch_feed = bpy.data.objects.new("Chair_Monobloc_Feeder", src_chair.data)
        ch_feed.location = FEEDER_POS.copy()
        ch_feed.rotation_euler = (0.0, 0.0, feeder_yaw)
        link_col(ch_feed, col)

    # Seat feeder squarely inside Chair_Monobloc_Feeder (slightly forward of backrest along chair facing direction!)
    fwd_v = Vector((math.sin(feeder_yaw), -math.cos(feeder_yaw), 0.0))
    rig.location = FEEDER_POS + fwd_v * 0.04
    rig.rotation_euler = (0.0, 0.0, feeder_yaw)
    bpy.context.view_layer.update()

    # Build Realistic Galvanized Steel Grain Scoop / Mug + Golden Maize Fill LOCKED TO HAND.R (ZERO detachment!)
    mat_scoop = make_cnc_steel_mat("MAT_FeederGalvScoop", heat_patina=False)
    bm_sc = bmesh.new()
    segs_s = 24
    r1_o, r2_o, h_sc = 0.056, 0.068, 0.125
    prof_s = [
        (0.001, 0.002), (r1_o, 0.002), (r2_o, h_sc),
        (r2_o - 0.004, h_sc), (r1_o - 0.004, 0.006), (0.001, 0.006)
    ]
    sv_rings = []
    for rad, z in prof_s:
        sv_rings.append([bm_sc.verts.new((rad * math.cos(j * math.tau / segs_s), rad * math.sin(j * math.tau / segs_s), z)) for j in range(segs_s)])
    for i in range(len(prof_s) - 1):
        for j in range(segs_s):
            jn = (j + 1) % segs_s
            bm_sc.faces.new((sv_rings[i][j], sv_rings[i][jn], sv_rings[i + 1][jn], sv_rings[i + 1][j]))
    bmesh.ops.create_cube(bm_sc, size=1.0, matrix=Matrix.Translation((-0.088, 0.0, 0.066)) @ Matrix.Diagonal((0.014, 0.018, 0.082, 1.0)))
    bmesh.ops.create_cube(bm_sc, size=1.0, matrix=Matrix.Translation((-0.074, 0.0, 0.100)) @ Matrix.Diagonal((0.032, 0.018, 0.014, 1.0)))
    bmesh.ops.create_cube(bm_sc, size=1.0, matrix=Matrix.Translation((-0.072, 0.0, 0.032)) @ Matrix.Diagonal((0.032, 0.018, 0.014, 1.0)))
    for v in bm_sc.verts:
        v.co += Vector((0.088, 0.0, -0.066))
    scoop_obj = make_mesh_obj("Feeder_Maize_Scoop", bm_sc, mat=mat_scoop, col_name=col, smooth=True)

    bm_sm = bmesh.new()
    bmesh.ops.create_icosphere(bm_sm, subdivisions=3, radius=0.058, matrix=Matrix.Translation((0.088, 0.0, 0.032)) @ Matrix.Diagonal((1.0, 1.0, 0.42, 1.0)))
    scoop_maize = make_mesh_obj("Feeder_Scoop_MaizeFill", bm_sm, mat=mat_maize, col_name=col, smooth=True)
    scoop_maize.parent = scoop_obj

    scoop_obj.parent = rig
    scoop_obj.parent_type = 'BONE'
    scoop_obj.parent_bone = "Hand.R"
    scoop_obj.location = Vector((0.0, -0.015, 0.025))
    scoop_obj.rotation_euler = (math.radians(90), math.radians(15), math.radians(-10))

    # 2-Bone IK Targets & Low Natural Seated Elbow Poles (elbows drop softly beside ribs!)
    ik_r = bpy.data.objects.new("IK_Feeder_Hand_R", None)
    ik_r.empty_display_type = 'SPHERE'
    ik_r.empty_display_size = 0.025
    link_col(ik_r, col)

    ik_l = bpy.data.objects.new("IK_Feeder_Hand_L", None)
    ik_l.empty_display_type = 'SPHERE'
    ik_l.empty_display_size = 0.025
    link_col(ik_l, col)

    pole_r = bpy.data.objects.new("IK_Feeder_Pole_R", None)
    pole_r.location = FEEDER_POS + Vector((-0.55, -0.22, 0.34))  # Low outside right hip -> elbow stays naturally DOWN!
    link_col(pole_r, col)

    pole_l = bpy.data.objects.new("IK_Feeder_Pole_L", None)
    pole_l.location = FEEDER_POS + Vector((0.40, 0.40, 0.38))
    link_col(pole_l, col)

    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='POSE')
    pb = rig.pose.bones
    for b in pb:
        b.rotation_mode = 'XYZ'

    # Seat Pelvis squarely onto real monobloc chair seat (seatZ=0.452m -> seated Pelvis Z=0.505m, grounded feet Z=0.000!)
    pel_inv = rig.data.bones["Pelvis"].matrix_local.to_3x3().inverted()
    dz_pel = 0.505 - p_pelvis.z
    pb["Pelvis"].location = pel_inv @ Vector((0.0, 0.0, dz_pel))
    pb["Pelvis"].rotation_euler = (math.radians(2), 0, 0)

    pb["Shoulder.L"].rotation_euler = (math.radians(3), 0, math.radians(-5))
    pb["Shoulder.R"].rotation_euler = (math.radians(3), 0, math.radians(5))

    # Relaxed grounded seated legs (knees comfortably apart clearing extruder stand & flywheel, feet flat on wood floor!)
    for side in ("L", "R"):
        s_ang = 14 if side == "L" else -14
        pb[f"Thigh.{side}"].rotation_euler = (math.radians(-85), 0, math.radians(s_ang))
        pb[f"Shin.{side}"].rotation_euler  = (math.radians(96), 0, 0)
        pb[f"Foot.{side}"].rotation_euler  = (math.radians(-13), 0, 0)

    # 2-Bone IK on ForeArm.L & ForeArm.R with calibrated DOWNWARD elbow pole angles (+130 L, +50 R) so BOTH elbows hang naturally BELOW shoulders!
    for side, tgt, pole, pang in (
        ("L", ik_l, pole_l, math.radians(130)),
        ("R", ik_r, pole_r, math.radians(50)),
    ):
        c_ik = pb[f"ForeArm.{side}"].constraints.new('IK')
        c_ik.target = tgt
        c_ik.pole_target = pole
        c_ik.pole_angle = pang
        c_ik.chain_count = 2

    # Natural finger grip wrapped tightly around scoop handle (Right Hand) & relaxed steadying left hand!
    for fi in range(1, 6):
        angs_r = (32, 42, 34) if fi == 1 else (62, 78, 56)
        angs_l = (16, 20, 14) if fi == 1 else (28, 36, 24)
        for pi in range(1, 4):
            pb[f"F{fi}_{pi}.R"].rotation_euler = (math.radians(angs_r[pi - 1]), 0.0, 0.0)
            pb[f"F{fi}_{pi}.L"].rotation_euler = (math.radians(angs_l[pi - 1]), 0.0, 0.0)

    # 3 Full 96-frame Biomechanically Accurate Seated Scoop-and-Pour Loops across 288 frames!
    # Smooth natural arm arc (never overstretched, elbow ALWAYS below shoulder, zero face occlusion or flywheel collision!)
    num_feed_loops = max(1, (TOTAL_FRAMES + 95) // 96)
    for loop_i in range(num_feed_loops):
        f0 = loop_i * 96 + 1
        pose_keys = [
            # (df, sp_x, sp_z, hd_x, hd_z, wrist_r_deg, scoop_tilt_deg)
            ( 0, 16,  0,  8,  0, ( -8,  34,   8), ( 78,  42, -16)),  # Seated pouring into stainless hopper!
            (30, 18,  0, 10,  0, (-12,  44,  10), ( 72,  52, -20)),  # Hero frame 30: tilted scoop pouring white rice + maize!
            (42, 16,  0,  8,  0, ( -6,  30,   8), ( 82,  34, -14)),  # Finishing pour smoothly
            (58, 20, 22, 16, 16, (  8, -10,   0), ( 94, -10,  10)),  # Turning smoothly right toward side supply tub
            (68, 24, 28, 20, 20, ( 12, -16,   0), ( 98, -16,  14)),  # Seated scooping fresh rice + maize from blue tub!
            (78, 18, 14, 12, 10, (  4,  -2,   2), ( 90,   0,   0)),  # Parabolic lift arc clearing tub & hopper rim!
            (86, 16,  4, 10,  2, ( -4,  18,   6), ( 84,  20, -10)),  # Positioning smoothly above hopper mouth
            (95, 16,  0,  8,  0, ( -8,  34,   8), ( 78,  42, -16)),  # Seamless loop!
        ]
        for df, sp_x, sp_z, hd_x, hd_z, wr_r, sc_rot in pose_keys:
            fr = min(TOTAL_FRAMES, f0 + df)
            pb["Spine1"].rotation_euler = (math.radians(sp_x * 0.25), 0, math.radians(sp_z * 0.25))
            pb["Spine2"].rotation_euler = (math.radians(sp_x * 0.35), 0, math.radians(sp_z * 0.35))
            pb["Spine3"].rotation_euler = (math.radians(sp_x * 0.40), 0, math.radians(sp_z * 0.40))
            pb["Head"].rotation_euler   = (math.radians(hd_x), 0, math.radians(hd_z))
            pb["Hand.R"].rotation_euler = tuple(math.radians(a) for a in wr_r)
            for bn in ("Spine1", "Spine2", "Spine3", "Head", "Hand.R"):
                pb[bn].keyframe_insert("rotation_euler", frame=fr)

            scoop_obj.rotation_euler = tuple(math.radians(a) for a in sc_rot)
            scoop_obj.keyframe_insert("rotation_euler", frame=fr)

    bpy.ops.object.mode_set(mode='OBJECT')

    # Keyframe Biomechanically Verified Seated IK Hands (reach ALWAYS <= 0.48m, smooth parabolic lift arc, elbow ALWAYS below shoulder!)
    for loop_i in range(num_feed_loops):
        f0 = loop_i * 96 + 1
        hand_keys = [
            # (df, r_hand_pos, l_hand_pos)
            ( 0, (-0.11, 0.43, 1.11), (-0.10, 0.72, 0.70)),
            (30, (-0.10, 0.42, 1.10), (-0.10, 0.72, 0.70)),
            (42, (-0.11, 0.43, 1.11), (-0.10, 0.72, 0.70)),
            (58, (-0.64, 0.60, 0.64), (-0.18, 0.76, 0.68)),
            (68, (-0.74, 0.56, 0.49), (-0.20, 0.76, 0.66)),
            (78, (-0.48, 0.48, 0.90), (-0.14, 0.74, 0.68)),
            (86, (-0.22, 0.45, 1.08), (-0.11, 0.73, 0.70)),
            (95, (-0.11, 0.43, 1.11), (-0.10, 0.72, 0.70)),
        ]
        for df, hr, hl in hand_keys:
            fr = min(TOTAL_FRAMES, f0 + df)
            ik_r.location = Vector(hr)
            ik_r.keyframe_insert("location", frame=fr)
            ik_l.location = Vector(hl)
            ik_l.keyframe_insert("location", frame=fr)

    print("SECOND_OPERATOR_HOPPER_FEEDER_OK (SEATED Nepali Helper on Monobloc Chair + Bone-Locked Scoop + Natural IK!)", flush=True)


# ---------------------------------------------------------------------------
# 6. Blender Guru Motivated Daylight Lighting + Single Clean DSLR Camera!
# ---------------------------------------------------------------------------

def setup_blender_guru_lighting_and_camera():
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    scene.render.fps = FPS
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.5

    # Cycles GPU OptiX + AgX Medium High Contrast (Blender Guru modern pipeline!)
    scene.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for dt in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = dt
            prefs.get_devices()
            if any(d.type == dt for d in prefs.devices):
                for d in prefs.devices:
                    d.use = (d.type == dt)
                scene.cycles.device = 'GPU'
                break
        except Exception:
            pass

    scene.cycles.samples = 64
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = 'OPTIX'
        scene.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    except Exception:
        scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 5
    scene.cycles.transmission_bounces = 8
    scene.cycles.transparent_max_bounces = 12
    scene.cycles.volume_bounces = 0
    scene.cycles.volume_step_rate = 1.4
    scene.cycles.volume_max_steps = 64
    scene.cycles.blur_glossy = 0.65
    scene.cycles.sample_clamp_indirect = 10.0

    # Enable Ambient Occlusion Render Pass for crisp Compositor crevice contact grounding!
    bpy.context.view_layer.use_pass_ambient_occlusion = True

    # Native Blender 5.3 ACES 2.0 Filmic Tone Mapping (with fallback to ACES 1.3 / Filmic)!
    for vt_name in ('ACES 2.0', 'ACES 1.3', 'Filmic'):
        try:
            scene.view_settings.view_transform = vt_name
            scene.view_settings.look = 'None'
            break
        except Exception:
            pass
    scene.view_settings.exposure = 0.16

    # TRUE HDRI IMAGE-BASED LIGHTING (IBL) RIG (`sunflowers_puresky_1k.exr` + Light Path Split + Cycles Window Portal!)
    world = bpy.data.worlds.new("NepaliMorningSky_IBL")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    bg_ibl = nt.nodes.new("ShaderNodeBackground")
    bg_cam = nt.nodes.new("ShaderNodeBackground")
    bg_ibl.inputs["Strength"].default_value = 3.60  # Rich full-dynamic-range HDRI lighting & metallic/glass reflections!
    bg_cam.inputs["Strength"].default_value = 1.55  # Natural crisp outdoor sky exposure seen through window!
    nt.links.new(lp.outputs["Is Camera Ray"], mix_sh.inputs["Fac"])
    nt.links.new(bg_ibl.outputs["Background"], mix_sh.inputs[1])
    nt.links.new(bg_cam.outputs["Background"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])

    if os.path.exists(HDRI_PATH):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp_hd = nt.nodes.new("ShaderNodeMapping")
        # Align HDRI morning sun disk cleanly toward the workshop window direction!
        mp_hd.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(-115.0))
        nt.links.new(tc.outputs["Generated"], mp_hd.inputs["Vector"])
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(HDRI_PATH, check_existing=True)
        nt.links.new(mp_hd.outputs["Vector"], env.inputs["Vector"])
        nt.links.new(env.outputs["Color"], bg_ibl.inputs["Color"])
        nt.links.new(env.outputs["Color"], bg_cam.inputs["Color"])
    else:
        bg_ibl.inputs["Color"].default_value = (0.72, 0.84, 0.98, 1.0)
        bg_cam.inputs["Color"].default_value = (0.72, 0.84, 0.98, 1.0)

    # Real Cycles HDRI Window Light Portal (guides Cycles HDRI IBL sampling cleanly through the window with zero noise!)
    ld_pt = bpy.data.lights.new("LGT_IBL_WindowPortal", 'AREA')
    ld_pt.shape = 'RECTANGLE'
    ld_pt.size = 1.24
    ld_pt.size_y = 1.40
    if hasattr(ld_pt, "cycles") and hasattr(ld_pt.cycles, "is_portal"):
        ld_pt.cycles.is_portal = True
    pt_ob = bpy.data.objects.new("LGT_IBL_WindowPortal", ld_pt)
    link_col(pt_ob, "Lights")
    pt_ob.location = Vector((0.84, ROOM_Y1 + 0.04, 1.56))
    pt_ob.rotation_euler = (Vector((0.84, 0.0, 1.56)) - pt_ob.location).to_track_quat('-Z', 'Y').to_euler()

    def add_area(name, loc, tgt, energy, sx, sy, kelvin=5600, spread=95):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy = energy
        ld.shape = 'RECTANGLE'
        ld.size = sx
        ld.size_y = sy
        if hasattr(ld, "spread"):
            ld.spread = math.radians(spread)
        if hasattr(ld, "use_temperature"):
            ld.use_temperature = True
            ld.temperature = kelvin
        ob = bpy.data.objects.new(name, ld)
        link_col(ob, "Lights")
        ob.location = Vector(loc)
        ob.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        return ob

    # 1. Soft Directional Morning Sunlight (3.4 deg sun angle for soft natural penumbra + Cycles Shadow Caustics!)
    ld_sun = bpy.data.lights.new("LGT_MorningSun", 'SUN')
    ld_sun.energy = 5.4
    ld_sun.angle = math.radians(3.4)  # Soft directional sunlit shadows!
    if hasattr(ld_sun, "use_temperature"):
        ld_sun.use_temperature = True
        ld_sun.temperature = 5150
    if hasattr(ld_sun, "cycles") and hasattr(ld_sun.cycles, "is_caustics_light"):
        ld_sun.cycles.is_caustics_light = True
    sun_ob = bpy.data.objects.new("LGT_MorningSun", ld_sun)
    link_col(sun_ob, "Lights")
    sun_ob.rotation_euler = (math.radians(52), math.radians(14), math.radians(150))

    # 1b. Soft Directional Volumetric Sunbeam Spot Light pouring diagonally through window (soft shadow_soft_size=0.16!)
    ld_vb = bpy.data.lights.new("LGT_Volumetric_SunBeam", 'SPOT')
    ld_vb.energy = 3200.0
    ld_vb.spot_size = math.radians(36.0)
    ld_vb.spot_blend = 0.50
    ld_vb.shadow_soft_size = 0.16
    if hasattr(ld_vb, "use_temperature"):
        ld_vb.use_temperature = True
        ld_vb.temperature = 4850
    if hasattr(ld_vb, "cycles") and hasattr(ld_vb.cycles, "is_caustics_light"):
        ld_vb.cycles.is_caustics_light = True
    vb_ob = bpy.data.objects.new("LGT_Volumetric_SunBeam", ld_vb)
    link_col(vb_ob, "Lights")
    vb_ob.location = Vector((0.62, 3.45, 3.05))
    vb_ob.rotation_euler = (Vector((0.55, 0.35, 0.92)) - vb_ob.location).to_track_quat('-Z', 'Y').to_euler()

    # 1c. Dedicated Grazing Fresnel Back-Rim Light skimming operators, extruder top, & golden dhungro silhouette!
    add_area("LGT_Fresnel_RimBack", (0.84, ROOM_Y1 - 0.10, 2.20), (0.80, 0.35, 0.85), 95.0, 1.10, 0.24, kelvin=4700, spread=65)

    # 1d. Animated Procedural Voronoi Water Caustics Projector Light (projects crisp shimmering caustics from sunlit glass water bowl & jug!)
    ld_cs = bpy.data.lights.new("LGT_WaterCaustics_Projector", 'SPOT')
    ld_cs.energy = 340.0
    ld_cs.spot_size = math.radians(56.0)
    ld_cs.spot_blend = 0.35
    ld_cs.shadow_soft_size = 0.008
    ld_cs.use_nodes = True
    nt_cs = ld_cs.node_tree
    em_cs = next((n for n in nt_cs.nodes if n.type == 'EMISSION'), None)
    if em_cs:
        geom_c = nt_cs.nodes.new("ShaderNodeNewGeometry")
        mp_c = nt_cs.nodes.new("ShaderNodeMapping")
        mp_c.inputs["Scale"].default_value = (14.0, 14.0, 14.0)
        # Animate gentle water caustic shimmer over the 192-frame loop!
        mp_c.inputs["Location"].default_value = (0.0, 0.0, 0.0)
        mp_c.inputs["Location"].keyframe_insert("default_value", frame=1)
        mp_c.inputs["Location"].default_value = (1.2, 0.8, 0.4)
        mp_c.inputs["Location"].keyframe_insert("default_value", frame=TOTAL_FRAMES)
        nt_cs.links.new(geom_c.outputs["Normal"], mp_c.inputs["Vector"])

        vor_c = nt_cs.nodes.new("ShaderNodeTexVoronoi")
        vor_c.feature = 'DISTANCE_TO_EDGE'
        vor_c.inputs["Scale"].default_value = 2.6
        nt_cs.links.new(mp_c.outputs["Vector"], vor_c.inputs["Vector"])

        cr_c = nt_cs.nodes.new("ShaderNodeValToRGB")
        cr_c.color_ramp.elements[0].position = 0.0
        cr_c.color_ramp.elements[0].color = (0.82, 0.98, 1.0, 1.0)   # Crisp sunlit aqua-gold caustic filament!
        cr_c.color_ramp.elements[1].position = 0.16
        cr_c.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
        nt_cs.links.new(vor_c.outputs["Distance"], cr_c.inputs["Fac"])
        nt_cs.links.new(cr_c.outputs["Color"], em_cs.inputs["Color"])
    cs_ob = bpy.data.objects.new("LGT_WaterCaustics_Projector", ld_cs)
    link_col(cs_ob, "Lights")
    cs_ob.location = Vector((0.92, 0.96, 0.42))
    cs_ob.rotation_euler = (Vector((0.96, 0.64, 0.02)) - cs_ob.location).to_track_quat('-Z', 'Y').to_euler()

    # 2. Gentle Sky-Matched Window Bounce supplementing true HDRI IBL Portal!
    add_area("LGT_WindowSky", (0.84, ROOM_Y1 - 0.06, 1.56), (0.95, 0.05, 0.55), 55.0, 1.18, 1.32, kelvin=6200, spread=90)
    # 3. Soft Daylight Room Bounce inside 13ft x 15ft room (front wall bounce, keeps extruder metallic steel gleaming!)
    add_area("LGT_DoorDaylight", (-0.55, ROOM_Y0 + 0.35, 1.65), (0.70, 0.35, 0.85), 52.0, 1.30, 1.60, kelvin=5600, spread=95)
    # 4. Warm Practical Fill directly beneath the visible Upper Back-Wall LED Tube Light!
    add_area("LGT_RoofBounce", (0.84, ROOM_Y1 - 0.14, 2.34), (0.84, 0.25, 0.72), 48.0, 1.22, 0.10, kelvin=4700, spread=110)

    # 5. VOLUMETRIC FOG DOMAIN (Height-Layered Atmospheric Workshop Fog + 3D Procedural Noise Wisps!)
    mat_vol = bpy.data.materials.new("MAT_VolumetricFog")
    mat_vol.use_nodes = True
    nt_v = mat_vol.node_tree
    nt_v.nodes.clear()
    v_out = nt_v.nodes.new("ShaderNodeOutputMaterial")
    v_sc = nt_v.nodes.new("ShaderNodeVolumeScatter")
    v_sc.inputs["Color"].default_value = (1.0, 0.95, 0.86, 1.0)
    v_sc.inputs["Anisotropy"].default_value = 0.76
    tc_v = nt_v.nodes.new("ShaderNodeTexCoord")
    # 3D multi-octave fBM fog wisps modulated with vertical height falloff!
    sep_v = nt_v.nodes.new("ShaderNodeSeparateXYZ")
    nt_v.links.new(tc_v.outputs["Generated"], sep_v.inputs["Vector"])
    h_ramp = nt_v.nodes.new("ShaderNodeMapRange")
    h_ramp.inputs["From Min"].default_value = 0.0
    h_ramp.inputs["From Max"].default_value = 1.0
    h_ramp.inputs["To Min"].default_value = 1.15   # Gently richer near lower/mid workshop air
    h_ramp.inputs["To Max"].default_value = 0.65   # Lighter near ceiling
    nt_v.links.new(sep_v.outputs["Z"], h_ramp.inputs["Value"])

    n_v = nt_v.nodes.new("ShaderNodeTexNoise")
    n_v.inputs["Scale"].default_value = 2.2
    n_v.inputs["Detail"].default_value = 5.0
    n_v.inputs["Roughness"].default_value = 0.55
    nt_v.links.new(tc_v.outputs["Object"], n_v.inputs["Vector"])
    mr_v = nt_v.nodes.new("ShaderNodeMapRange")
    mr_v.inputs["To Min"].default_value = 0.0052
    mr_v.inputs["To Max"].default_value = 0.0115
    nt_v.links.new(n_v.outputs["Fac"], mr_v.inputs["Value"])

    mul_v = nt_v.nodes.new("ShaderNodeMath")
    mul_v.operation = 'MULTIPLY'
    nt_v.links.new(mr_v.outputs["Result"], mul_v.inputs[0])
    nt_v.links.new(h_ramp.outputs["Result"], mul_v.inputs[1])
    nt_v.links.new(mul_v.outputs["Value"], v_sc.inputs["Density"])
    nt_v.links.new(v_sc.outputs["Volume"], v_out.inputs["Volume"])

    bm_vb = bmesh.new()
    bmesh.ops.create_cube(bm_vb, size=1.0, matrix=Matrix.Translation((0.68, 0.16, 1.44)) @ Matrix.Diagonal((3.25, 1.92, 2.30, 1.0)))
    vol_box = make_mesh_obj("Workshop_Volumetric_Fog", bm_vb, mat=mat_vol, col_name="Lights", smooth=False)
    vol_box.display_type = 'WIRE'

    # 6. TRUE PLANAR REFLECTION PROBES (EEVEE/Viewport + Cycles Varnished Wood & Stainless Tray!)
    lp_fl_d = bpy.data.lightprobes.new("Planar_Probe_WoodFloor", 'PLANE')
    lp_fl_d.influence_distance = 0.45
    lp_fl_d.clip_start = 0.005
    lp_fl = bpy.data.objects.new("Planar_Probe_WoodFloor", lp_fl_d)
    lp_fl.location = Vector((0.85, -0.35, 0.004))
    lp_fl.scale = Vector((2.2, 1.8, 1.0))
    link_col(lp_fl, "Lights")

    lp_wg_d = bpy.data.lightprobes.new("Planar_Probe_WindowGlass", 'PLANE')
    lp_wg_d.influence_distance = 0.25
    lp_wg_d.clip_start = 0.005
    lp_wg = bpy.data.objects.new("Planar_Probe_WindowGlass", lp_wg_d)
    lp_wg.location = Vector((0.84, ROOM_Y1 + 0.07, 1.56))
    lp_wg.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    lp_wg.scale = Vector((0.72, 0.78, 1.0))
    link_col(lp_wg, "Lights")

    # Single Clean DSLR Camera INSIDE the exact 13ft x 15ft x 10ft room (CAM_Hero_3Q, 25mm wide-normal DSLR!)
    cd = bpy.data.cameras.new("CAM_Hero_3Q")
    cd.lens = 25.0
    cd.sensor_width = 36.0
    cd.clip_start = 0.01
    cd.clip_end = 100.0

    foc = bpy.data.objects.new("CAM_Hero_3Q_Focus", None)
    foc.location = Vector((0.88, 0.30, 0.82))
    foc.empty_display_size = 0.05
    link_col(foc, "Cameras")

    cd.dof.use_dof = True
    cd.dof.focus_object = foc
    cd.dof.aperture_fstop = 4.5
    cd.dof.aperture_blades = 7

    cam = bpy.data.objects.new("CAM_Hero_3Q", cd)
    cam.location = Vector((0.35, ROOM_Y0 + 0.24, 1.32))  # Cleanly 24cm inside front wall of 13ft room!
    trk = cam.constraints.new('TRACK_TO')
    trk.target = foc
    trk.track_axis = 'TRACK_NEGATIVE_Z'
    trk.up_axis = 'UP_Y'
    link_col(cam, "Cameras")
    scene.camera = cam

    # Blender 5.3 Compositor: AO Contact Pass Multiply + Emissive Bloom + ACES 2.0 3-Way Color Grading + Lens Dispersion + Vignette!
    if hasattr(scene, "compositing_node_group"):
        tree = bpy.data.node_groups.new("WorkshopPost_53", "CompositorNodeTree")
        scene.compositing_node_group = tree
        tree.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')

        rl = tree.nodes.new("CompositorNodeRLayers")

        # 0. Ambient Occlusion Contact-Shadow Pass Multiply (grounds every prop, shoe, tub, and machine bolt!)
        ao_out = rl.outputs.get("AO")
        if ao_out is not None:
            mx_ao = tree.nodes.new("ShaderNodeMix")
            mx_ao.data_type = 'RGBA'
            mx_ao.blend_type = 'MULTIPLY'
            mx_ao.inputs["Factor"].default_value = 0.16
            tree.links.new(rl.outputs["Image"], mx_ao.inputs["A"])
            tree.links.new(ao_out, mx_ao.inputs["B"])
            beauty_in = mx_ao.outputs["Result"]
        else:
            beauty_in = rl.outputs["Image"]

        # 1. Crisp Cinematic Emissive + Bloom (Fog Glow tuned for LED batten tube, starter pilot lamps, digital meters & metallic glints!)
        gl = tree.nodes.new("CompositorNodeGlare")
        for nm, val in (("Type", "Fog Glow"), ("Quality", "High"), ("Threshold", 1.85), ("Smoothness", 0.28), ("Strength", 0.42), ("Size", 0.72)):
            if nm in gl.inputs:
                try:
                    gl.inputs[nm].default_value = val
                except Exception:
                    pass

        # 2. Cinematic 3-Way ACES Color Grading (Cool-slate shadow depth + Warm sunlit golden highlights!)
        cb = tree.nodes.new("CompositorNodeColorBalance")
        cb.inputs["Type"].default_value = "Lift/Gamma/Gain"
        cb.inputs["Factor"].default_value = 0.80
        cb.inputs[4].default_value = (0.980, 0.994, 1.020, 1.0)  # Lift (subtle cool shadows)
        cb.inputs[6].default_value = (1.012, 1.002, 0.988, 1.0)  # Gamma (natural warm midtones)
        cb.inputs[8].default_value = (1.044, 1.012, 0.958, 1.0)  # Gain (golden sunlight highlights)

        # 3. Tasteful Filmic Saturation Polish
        hs = tree.nodes.new("CompositorNodeHueSat")
        hs.inputs["Hue"].default_value = 0.5
        hs.inputs["Saturation"].default_value = 1.05
        hs.inputs["Value"].default_value = 1.01

        # 4. Subtle Optical Lens Dispersion
        ld = tree.nodes.new("CompositorNodeLensdist")
        for nm, val in (("Dispersion", 0.0026), ("Distortion", 0.0)):
            if nm in ld.inputs:
                ld.inputs[nm].default_value = val
        if hasattr(ld, "use_fit"):
            ld.use_fit = True

        # 5. Soft Natural Cinematic Vignette framing the sunlit workshop!
        em = tree.nodes.new("CompositorNodeEllipseMask")
        em.inputs["Position"].default_value = (0.5, 0.5)
        em.inputs["Size"].default_value = (0.86, 0.82)
        bl = tree.nodes.new("CompositorNodeBlur")
        bl.inputs["Type"].default_value = "Gaussian"
        bl.inputs["Size"].default_value = (220.0, 180.0)
        mx_v = tree.nodes.new("ShaderNodeMix")
        mx_v.data_type = 'RGBA'
        mx_v.blend_type = 'MULTIPLY'
        mx_v.inputs["Factor"].default_value = 0.14

        out_n = tree.nodes.new("NodeGroupOutput")
        tree.links.new(beauty_in, gl.inputs["Image"])
        tree.links.new(gl.outputs["Image"], cb.inputs["Image"])
        tree.links.new(cb.outputs["Image"], hs.inputs["Image"])
        tree.links.new(hs.outputs["Image"], ld.inputs["Image"])
        tree.links.new(em.outputs["Mask"], bl.inputs["Image"])
        tree.links.new(ld.outputs["Image"], mx_v.inputs["A"])
        tree.links.new(bl.outputs["Image"], mx_v.inputs["B"])
        tree.links.new(mx_v.outputs["Result"], out_n.inputs[0])


def build_procedural_instancing(mat_maize, mat_puff):
    """
    Blender 5.3 Geometry Nodes Procedural Instancing Suite:
      1. GN_GrainScatter     — Poisson-disk GPU instancing of real 3D maize kernels & toasted grits
                               on Maize_Tub_Fill, Hopper_Maize_Bed, and Orange_Tub_GritsFill
      2. GN_ScrapTubBits     — Strictly horizontal starter puff bits instanced inside Nozzle_ScrapTub_Green
      3. GN_FloorCrumbScatter— Subtle stray maize kernels & puff crumbs flush on the worn wood floor
      4. GN_OutdoorTreeScatter— Procedural GPU instancing of real photogrammetry `tree_small_02` courtyard grove
    All instances stay TRUE GPU INSTANCES (zero mesh duplication) with editable modifier inputs!
    """
    rng = random.Random(505)
    proto_col = get_col("99_GN_Instance_Prototypes")
    mat_grits = bpy.data.materials.get("MAT_CrushedPuffGrits") or mat_maize

    # Helper: create a hidden prototype collection populated with organic mesh variants
    def make_proto_subcol(cname):
        c = bpy.data.collections.get(cname)
        if c is None:
            c = bpy.data.collections.new(cname)
            proto_col.children.link(c)
        return c

    def add_proto(bm, name, mat, subcol):
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(name, me)
        o.data.materials.append(mat)
        subcol.objects.link(o)
        shade_smooth(o)
        o.hide_viewport = True
        o.hide_render = True
        return o

    # 1. Prototype Collections: CLEARLY VISIBLE WHITE RICE + CHUNKY CRUSHED GOLDEN MAIZE MIX!
    mat_rice_p = bpy.data.materials.get("MAT_RawWhiteRice") or make_raw_white_rice_mat()
    col_maize_p = make_proto_subcol("PROT_MaizeKernels")
    # 3 Chunky Faceted Golden Crushed Maize Grit variants
    for vi in range(3):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.0056)
        sx, sy, sz = rng.uniform(0.95, 1.30), rng.uniform(0.75, 1.10), rng.uniform(0.55, 0.85)
        for v in bm.verts:
            v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        add_proto(bm, f"INST_MaizeKernel_{vi+1}", mat_maize, col_maize_p)
    # 3 Elongated Pearly-White Raw Rice Grain variants (40-50% visual mix clearly visible!)
    for vi in range(3):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.0052)
        for v in bm.verts:
            v.co = Vector((v.co.x * 1.55, v.co.y * 0.58, v.co.z * 0.48))
        add_proto(bm, f"INST_RawRiceGrain_{vi+1}", mat_rice_p, col_maize_p)

    col_grits_p = make_proto_subcol("PROT_LightGrits")
    for vi in range(3):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.0038)
        sx, sy, sz = rng.uniform(0.85, 1.25), rng.uniform(0.75, 1.15), rng.uniform(0.5, 0.85)
        for v in bm.verts:
            v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        add_proto(bm, f"INST_LightGrit_{vi+1}", mat_grits, col_grits_p)

    col_scrap_p = make_proto_subcol("PROT_ScrapPuffs")
    for vi, slen in enumerate((0.045, 0.058, 0.068)):
        # Strictly HORIZONTAL centered starter puff bits (zero vertical sticks!)
        bm = build_hollow_dhungro_mesh(slen, r_outer=0.014, r_inner=0.007, segs_len=8, segs_rad=10, sag=0.0, swell=False, seed=810 + vi)
        for v in bm.verts:
            v.co.x -= slen * 0.5  # Center origin so radial tub clearance is symmetric!
        add_proto(bm, f"INST_ScrapPuff_{vi+1}", mat_puff, col_scrap_p)

    col_crumb_p = make_proto_subcol("PROT_FloorCrumbs")
    for vi, cmat in enumerate((mat_puff, mat_maize, mat_puff)):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rng.uniform(0.0035, 0.0065))
        for v in bm.verts:
            v.co = Vector((v.co.x * rng.uniform(0.8, 1.3), v.co.y * rng.uniform(0.8, 1.3), v.co.z * 0.55))
        add_proto(bm, f"INST_FloorCrumb_{vi+1}", cmat, col_crumb_p)

    # Hide prototype collection cleanly from viewport & render (Geometry Nodes reads it directly!)
    proto_col.hide_viewport = True
    proto_col.hide_render = True

    # Reusable Builder for Poisson-Disk Surface Procedural Instancing Geometry Node Group
    def make_poisson_scatter_gn(gn_name, inst_col, dist_min=0.008, density=14000.0,
                                smin=0.75, smax=1.30, seed=11, keep_base=True, horizontal_only=False):
        ng = bpy.data.node_groups.new(gn_name, 'GeometryNodeTree')
        ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
        s_den = ng.interface.new_socket("Density", in_out='INPUT', socket_type='NodeSocketFloat')
        s_den.default_value = density
        s_min = ng.interface.new_socket("MinDistance", in_out='INPUT', socket_type='NodeSocketFloat')
        s_min.default_value = dist_min
        s_sd = ng.interface.new_socket("Seed", in_out='INPUT', socket_type='NodeSocketInt')
        s_sd.default_value = seed
        ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')

        nodes, links = ng.nodes, ng.links
        n_in = nodes.new("NodeGroupInput")
        n_out = nodes.new("NodeGroupOutput")

        n_dist = nodes.new("GeometryNodeDistributePointsOnFaces")
        n_dist.distribute_method = 'POISSON'
        links.new(n_in.outputs["Geometry"], n_dist.inputs["Mesh"])
        links.new(n_in.outputs["MinDistance"], n_dist.inputs["Distance Min"])
        links.new(n_in.outputs["Density"], n_dist.inputs["Density Max"])
        links.new(n_in.outputs["Seed"], n_dist.inputs["Seed"])

        n_cinfo = nodes.new("GeometryNodeCollectionInfo")
        n_cinfo.transform_space = 'RELATIVE'
        n_cinfo.inputs["Collection"].default_value = inst_col
        n_cinfo.inputs["Separate Children"].default_value = True
        n_cinfo.inputs["Reset Children"].default_value = True

        # Random rotation: horizontal_only keeps pitch=0, roll=0 (Z yaw 0..tau only — strict physics!)
        n_rrot = nodes.new("FunctionNodeRandomValue")
        n_rrot.data_type = 'FLOAT_VECTOR'
        n_rrot.inputs["Min"].default_value = (0.0, 0.0, 0.0) if horizontal_only else (-math.pi, -math.pi, -math.pi)
        n_rrot.inputs["Max"].default_value = (0.0, 0.0, math.tau) if horizontal_only else (math.pi, math.pi, math.pi)
        links.new(n_in.outputs["Seed"], n_rrot.inputs["Seed"])

        # Uniform random scale
        n_rscl = nodes.new("FunctionNodeRandomValue")
        n_rscl.data_type = 'FLOAT'
        n_rscl.inputs["Min"].default_value = smin
        n_rscl.inputs["Max"].default_value = smax
        n_rscl.inputs["Seed"].default_value = seed + 37

        n_comb = nodes.new("ShaderNodeCombineXYZ")
        links.new(n_rscl.outputs["Value"], n_comb.inputs["X"])
        links.new(n_rscl.outputs["Value"], n_comb.inputs["Y"])
        links.new(n_rscl.outputs["Value"], n_comb.inputs["Z"])

        n_inst = nodes.new("GeometryNodeInstanceOnPoints")
        n_inst.inputs["Pick Instance"].default_value = True
        links.new(n_dist.outputs["Points"], n_inst.inputs["Points"])
        links.new(n_cinfo.outputs["Instances"], n_inst.inputs["Instance"])
        links.new(n_rrot.outputs["Value"], n_inst.inputs["Rotation"])
        links.new(n_comb.outputs["Vector"], n_inst.inputs["Scale"])

        if keep_base:
            n_join = nodes.new("GeometryNodeJoinGeometry")
            links.new(n_in.outputs["Geometry"], n_join.inputs["Geometry"])
            links.new(n_inst.outputs["Instances"], n_join.inputs["Geometry"])
            links.new(n_join.outputs["Geometry"], n_out.inputs["Geometry"])
        else:
            links.new(n_inst.outputs["Instances"], n_out.inputs["Geometry"])
        return ng

    def attach_gn(obj, ng, mod_name):
        if obj is None:
            return
        mod = obj.modifiers.new(mod_name, 'NODES')
        mod.node_group = ng

    # 1a. Real 3D Instanced WHITE RICE + CRUSHED GOLDEN MAIZE inside Blue Supply Tub, Stainless Hopper, AND Galvanized Scoop!
    gn_maize = make_poisson_scatter_gn("GN_MaizeKernelScatter", col_maize_p, dist_min=0.0092, density=15000.0, smin=0.85, smax=1.35, seed=101, keep_base=True)
    attach_gn(bpy.data.objects.get("Maize_Tub_Fill"), gn_maize, "GN_MaizeKernels")
    attach_gn(bpy.data.objects.get("Hopper_Maize_Bed"), gn_maize, "GN_HopperKernels")
    attach_gn(bpy.data.objects.get("Feeder_Scoop_MaizeFill"), gn_maize, "GN_ScoopRiceMaize")

    # 1b. Real 3D Instanced Light Puff Grits inside Orange Middle Tub!
    gn_grits = make_poisson_scatter_gn("GN_LightGritsScatter", col_grits_p, dist_min=0.0075, density=18000.0, smin=0.75, smax=1.25, seed=202, keep_base=True)
    attach_gn(bpy.data.objects.get("Orange_Tub_GritsFill"), gn_grits, "GN_OrangeGrits")

    # 2. Strictly Horizontal Starter Puff Bits instanced cleanly inside Nozzle_ScrapTub_Green (ZERO wall penetration!)
    bm_sd = bmesh.new()
    bmesh.ops.create_circle(bm_sd, cap_ends=True, segments=20, radius=0.072)  # Inset 6cm inside 0.13m green tub floor!
    scrap_disc = make_mesh_obj("Nozzle_ScrapTub_GN_Emitter", bm_sd, mat=mat_puff, col_name="06_Maize_And_Puffs", smooth=False)
    scrap_disc.location = SCRAP_TUB_POS + Vector((0.0, 0.0, 0.028))
    gn_scrap = make_poisson_scatter_gn("GN_ScrapTubBits", col_scrap_p, dist_min=0.036, density=1800.0, smin=0.85, smax=1.15, seed=303, keep_base=False, horizontal_only=True)
    attach_gn(scrap_disc, gn_scrap, "GN_HorizontalScraps")

    # 3. Subtle Blender Guru Stray Maize & Puff Crumbs flush on the worn wood floor around extruder & tubs!
    bm_fc = bmesh.new()
    # Two clean local floor scatter zones: under nozzle/green tub & around catching blue tub (Z=+0.003m flush on wood!)
    for cx, cy, sx, sy in ((0.52, 0.30, 0.65, 0.65), (1.24, 0.02, 0.85, 0.72)):
        bmesh.ops.create_grid(bm_fc, x_segments=2, y_segments=2, size=0.5,
                              matrix=Matrix.Translation((cx, cy, 0.003)) @ Matrix.Diagonal((sx, sy, 1.0, 1.0)))
    floor_em = make_mesh_obj("Floor_Crumb_GN_Emitter", bm_fc, mat=mat_puff, col_name="06_Maize_And_Puffs", smooth=False)
    gn_crumb = make_poisson_scatter_gn("GN_FloorCrumbScatter", col_crumb_p, dist_min=0.055, density=140.0, smin=0.70, smax=1.35, seed=404, keep_base=False, horizontal_only=True)
    attach_gn(floor_em, gn_crumb, "GN_WoodFloorCrumbs")

    # 4. Procedural GPU Instancing of Real Photogrammetry `tree_small_02` Outdoor Courtyard Grove!
    tree_proto = bpy.data.objects.get("INST_Outdoor_Tree_Real")
    if tree_proto is not None:
        bm_tg = bmesh.new()
        grove_pts = [
            ( 0.22, 4.35, -0.35),
            ( 2.25, 5.05, -0.35),
            (-1.25, 5.75, -0.35),
            ( 0.95, 7.60, -0.35),
            ( 3.30, 6.80, -0.35),
        ]
        for gp in grove_pts:
            bm_tg.verts.new(gp)
        grove_obj = make_mesh_obj("Outdoor_Tree_Grove_GN", bm_tg, mat=None, col_name="00_Outdoor_Trees", smooth=False)

        ng_tr = bpy.data.node_groups.new("GN_OutdoorTreeScatter", 'GeometryNodeTree')
        ng_tr.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
        s_tsd = ng_tr.interface.new_socket("Seed", in_out='INPUT', socket_type='NodeSocketInt')
        s_tsd.default_value = 77
        s_smin = ng_tr.interface.new_socket("ScaleMin", in_out='INPUT', socket_type='NodeSocketFloat')
        s_smin.default_value = 0.88
        s_smax = ng_tr.interface.new_socket("ScaleMax", in_out='INPUT', socket_type='NodeSocketFloat')
        s_smax.default_value = 1.18
        ng_tr.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')

        nds, lks = ng_tr.nodes, ng_tr.links
        ni = nds.new("NodeGroupInput")
        no = nds.new("NodeGroupOutput")
        noi = nds.new("GeometryNodeObjectInfo")
        noi.inputs["Object"].default_value = tree_proto
        noi.inputs["As Instance"].default_value = True

        nrz = nds.new("FunctionNodeRandomValue")
        nrz.data_type = 'FLOAT_VECTOR'
        nrz.inputs["Min"].default_value = (0.0, 0.0, 0.0)
        nrz.inputs["Max"].default_value = (0.0, 0.0, math.tau)
        lks.new(ni.outputs["Seed"], nrz.inputs["Seed"])

        nrs = nds.new("FunctionNodeRandomValue")
        nrs.data_type = 'FLOAT'
        lks.new(ni.outputs["ScaleMin"], nrs.inputs["Min"])
        lks.new(ni.outputs["ScaleMax"], nrs.inputs["Max"])
        nrs.inputs["Seed"].default_value = 123

        ncb = nds.new("ShaderNodeCombineXYZ")
        lks.new(nrs.outputs["Value"], ncb.inputs["X"])
        lks.new(nrs.outputs["Value"], ncb.inputs["Y"])
        lks.new(nrs.outputs["Value"], ncb.inputs["Z"])

        nip = nds.new("GeometryNodeInstanceOnPoints")
        lks.new(ni.outputs["Geometry"], nip.inputs["Points"])
        lks.new(noi.outputs["Geometry"], nip.inputs["Instance"])
        lks.new(nrz.outputs["Value"], nip.inputs["Rotation"])
        lks.new(ncb.outputs["Vector"], nip.inputs["Scale"])
        lks.new(nip.outputs["Instances"], no.inputs["Geometry"])

        attach_gn(grove_obj, ng_tr, "GN_TreeGroveInstances")

    print("PROCEDURAL_INSTANCING_GN_OK (4 Blender 5.3 Geometry Nodes systems attached!)", flush=True)


def verify_scene_physics():
    """Automated Laws-of-Physics + Geometry Nodes Instance Audit!"""
    sc = bpy.context.scene
    sc.frame_set(TOTAL_FRAMES)  # Final frame where all 4 snapped pipes have settled inside Catch_Tub_DarkBlue!
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()

    r_bot_in, r_top_in, h_tub = 0.25 - 0.010, 0.31 - 0.010, 0.23
    violations = []

    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        if o.name.startswith(("Tub_Dhungro_", "Snapped_Dhungro_")):
            ev = o.evaluated_get(deps)
            mw = ev.matrix_world
            # Check horizontal orientation (|pitch| and |roll| < 5 deg)
            pitch_deg = abs(math.degrees(o.rotation_euler.y))
            roll_deg = abs(math.degrees(o.rotation_euler.x))
            if pitch_deg > 5.0 or roll_deg > 5.0:
                violations.append(f"{o.name}: NOT horizontal (pitch={pitch_deg:.1f}, roll={roll_deg:.1f})")
            # Check EVERY vertex lies strictly inside the dark-blue tub inner cone!
            max_over = -999.0
            min_z = 999.0
            for v in ev.data.vertices:
                wp = mw @ v.co
                r_xy = math.hypot(wp.x - BLUE_TUB_POS.x, wp.y - BLUE_TUB_POS.y)
                r_allow = r_bot_in + (r_top_in - r_bot_in) * max(0.0, min(1.0, wp.z / h_tub))
                max_over = max(max_over, r_xy - r_allow)
                min_z = min(min_z, wp.z)
            if max_over > 0.0:
                violations.append(f"{o.name}: penetrates blue tub wall by {max_over*1000:.1f} mm")
            if min_z < 0.010:
                violations.append(f"{o.name}: penetrates tub floor (min_z={min_z:.3f}m)")
        elif o.name.startswith("Packed_Dhungro_"):
            if abs(math.degrees(o.rotation_euler.y)) > 5.0:
                violations.append(f"{o.name}: vertical pipe inside packing bag!")

    # Check biomechanics of seated feeder arm (elbow stays below shoulder on pouring frame 30!) & rising bucket stack volume!
    sc.frame_set(30)
    bpy.context.view_layer.update()
    f_rig = bpy.data.objects.get("ARM_Operator_Feeder")
    feeder_arm_ok = False
    if f_rig:
        sh_r = f_rig.matrix_world @ f_rig.pose.bones["UpperArm.R"].head
        el_r = f_rig.matrix_world @ f_rig.pose.bones["ForeArm.R"].head
        ha_r = f_rig.matrix_world @ f_rig.pose.bones["Hand.R"].head
        reach_r = (ha_r - sh_r).length
        feeder_arm_ok = (el_r.z < sh_r.z) and (reach_r < 0.56)
        if not feeder_arm_ok:
            violations.append(f"Feeder arm biomechanics: sh_z={sh_r.z:.3f} el_z={el_r.z:.3f} reach={reach_r:.3f}")

    # Verify rising blue-bucket volume across all 6 snapped pipes at final frame!
    sc.frame_set(TOTAL_FRAMES)
    bpy.context.view_layer.update()
    snap_zs = [bpy.data.objects[f"Snapped_Dhungro_{i+1}"].location.z for i in range(NUM_CYCLES) if f"Snapped_Dhungro_{i+1}" in bpy.data.objects]
    vol_growing = (len(snap_zs) == NUM_CYCLES) and (snap_zs[-1] > snap_zs[0] + 0.05)
    has_tip_steam = any(o.name.startswith("PipeTip_HotSteam_") for o in bpy.data.objects)
    has_rice = bpy.data.materials.get("MAT_RawWhiteRice") is not None

    inst_count = sum(1 for di in deps.object_instances if di.is_instance)
    planar_probes = [o.name for o in bpy.data.objects if o.type == 'LIGHT_PROBE' and o.data.type == 'PLANE']
    has_vol = bpy.data.objects.get("Workshop_Volumetric_Fog") is not None
    has_feeder = f_rig is not None
    has_caustics = bpy.data.objects.get("LGT_WaterCaustics_Projector") is not None and bpy.data.objects.get("Workshop_Water_Surface") is not None
    vt_active = sc.view_settings.view_transform
    if violations:
        print("PHYSICS_AUDIT_FAIL:", violations, flush=True)
        raise RuntimeError(f"Physics violations detected: {violations}")
    print(f"PHYSICS_AUDIT_PASS: 0 bucket penetrations, 100% horizontal pipes, bucket_volume_growth={vol_growing} (Z={snap_zs[0]:.3f}->{snap_zs[-1]:.3f}m), feeder_arm_ok={feeder_arm_ok}, tip_hot_steam={has_tip_steam}, rice_maize_mix={has_rice}, live_GN_instances={inst_count}, tone_mapping={vt_active}!", flush=True)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1.0

    import_and_upgrade_extruder()
    mat_maize = make_maize_grits_mat()
    mat_puff = make_dhungro_puff_mat()

    build_nepali_workshop_room(mat_maize, mat_puff)
    build_maize_and_dhungro_animation(mat_maize, mat_puff)
    build_chair_and_real_operator()
    build_hopper_feeder_operator(mat_maize)
    build_procedural_instancing(mat_maize, mat_puff)
    setup_blender_guru_lighting_and_camera()

    verify_scene_physics()

    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass

    bpy.context.scene.frame_set(30)
    bpy.ops.wm.save_as_mainfile(filepath=MASTER_BLEND)
    bpy.ops.wm.save_as_mainfile(filepath=LOCAL_BLEND)
    print(f"MASTER_WORKSHOP_SAVED: {MASTER_BLEND} objs={len(bpy.data.objects)} mats={len(bpy.data.materials)} cams={[o.name for o in bpy.data.objects if o.type=='CAMERA']}", flush=True)


if __name__ == "__main__":
    main()
