# -*- coding: utf-8 -*-
"""Headless Blender 3D conversation + audio-driven lip-sync renderer.
Usage:
    blender --background --python blender_convo.py -- <timeline.json> <out_dir>
"""
import json
import math
import os
import sys

import bpy


def _args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1 :] if "--" in argv else []
    return argv[0], argv[1]


def _mat(name, color, roughness=0.45, metallic=0.0, emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if emission is not None:
            key = "Emission" if "Emission" in bsdf.inputs else "Emission Color"
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = (*emission, 1.0)
                bsdf.inputs["Emission Strength"].default_value = emission_strength
    return m


def _make_char(name, x, y, rot_z, hoodie_col, hair_col, skin_col):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = (x, y, 0.0)
    root.rotation_euler = (0, 0, rot_z)

    m_hood = _mat(f"{name}_Hood", hoodie_col, roughness=0.7)
    m_skin = _mat(f"{name}_Skin", skin_col, roughness=0.52)
    m_hair = _mat(f"{name}_Hair", hair_col, roughness=0.65)
    m_eye_w = _mat(f"{name}_EyeW", (0.96, 0.96, 0.98), roughness=0.2)
    m_eye_p = _mat(f"{name}_Pupil", (0.04, 0.04, 0.06), roughness=0.1)
    m_mouth = _mat(f"{name}_Mouth", (0.28, 0.05, 0.06), roughness=0.4)
    m_glass = _mat(f"{name}_Glass", (0.08, 0.09, 0.12), roughness=0.2, metallic=0.85)

    def add(prim, loc, scale=(1, 1, 1), rot=(0, 0, 0), mat=None, parent=root):
        prim(location=loc, rotation=rot)
        obj = bpy.context.active_object
        obj.scale = scale
        if mat:
            obj.data.materials.append(mat)
        obj.parent = parent
        return obj

    # Torso
    add(bpy.ops.mesh.primitive_uv_sphere_add, (0, 0, 1.05), (0.28, 0.19, 0.34), mat=m_hood)

    # Head pivot
    head = bpy.data.objects.new(f"{name}_HeadPivot", None)
    bpy.context.collection.objects.link(head)
    head.location = (0, 0, 1.48)
    head.parent = root

    add(bpy.ops.mesh.primitive_uv_sphere_add, (0, 0, 0.12), (0.19, 0.20, 0.22), mat=m_skin, parent=head)
    add(bpy.ops.mesh.primitive_uv_sphere_add, (0, 0.02, 0.21), (0.20, 0.20, 0.16), mat=m_hair, parent=head)

    # Eyes + eyelids (for blinking)
    lids = []
    for sx in (-0.065, 0.065):
        add(bpy.ops.mesh.primitive_uv_sphere_add, (sx, -0.17, 0.14), (0.032, 0.018, 0.034), mat=m_eye_w, parent=head)
        add(bpy.ops.mesh.primitive_uv_sphere_add, (sx, -0.184, 0.14), (0.016, 0.010, 0.018), mat=m_eye_p, parent=head)
        lid = add(bpy.ops.mesh.primitive_cube_add, (sx, -0.175, 0.175), (0.036, 0.022, 0.004), mat=m_skin, parent=head)
        lids.append(lid)
        # Glasses rim
        add(bpy.ops.mesh.primitive_torus_add, (sx, -0.192, 0.14), (0.044, 0.044, 0.044), rot=(math.radians(90), 0, 0), mat=m_glass, parent=head)

    # Articulated Mouth (scales Z with voice amplitude!)
    mouth = add(bpy.ops.mesh.primitive_uv_sphere_add, (0, -0.185, 0.035), (0.048, 0.018, 0.010), mat=m_mouth, parent=head)

    # Gesture Arm
    arm = add(bpy.ops.mesh.primitive_cylinder_add, (0.31, -0.10, 1.02), (0.065, 0.065, 0.22), rot=(math.radians(55), 0, math.radians(-15)), mat=m_hood)

    return {"root": root, "head": head, "mouth": mouth, "lids": lids, "arm": arm}


def build(tl_path, out_dir):
    with open(tl_path, "r", encoding="utf-8") as f:
        tl = json.load(f)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    fps = int(tl["fps"])
    total_frames = int(tl["total_frames"])

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 12
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 1

    scene.render.resolution_x = 720
    scene.render.resolution_y = 1280
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = total_frames
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 90

    world = bpy.data.worlds.new("NightWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.015, 0.02, 0.04, 1.0)
        bg.inputs["Strength"].default_value = 0.7

    m_wall = _mat("Wall", (0.05, 0.06, 0.10), roughness=0.85)
    m_desk = _mat("Desk", (0.14, 0.08, 0.04), roughness=0.35)
    m_metal = _mat("Metal", (0.06, 0.07, 0.10), roughness=0.25, metallic=0.85)
    m_bulb = _mat("Bulb", (1.0, 0.88, 0.55), emission=(1.0, 0.82, 0.42), emission_strength=18.0)
    m_green = _mat("Green", (0.06, 0.75, 0.42), emission=(0.05, 0.85, 0.45), emission_strength=3.2)
    m_red = _mat("Red", (0.88, 0.18, 0.18), emission=(0.95, 0.2, 0.2), emission_strength=3.2)

    # Room & Desk
    bpy.ops.mesh.primitive_plane_add(size=16, location=(0, 0, 0))
    bpy.context.active_object.data.materials.append(m_wall)
    bpy.ops.mesh.primitive_plane_add(size=16, location=(0, 2.5, 2.0), rotation=(math.radians(90), 0, 0))
    bpy.context.active_object.data.materials.append(m_wall)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.78), scale=(3.4, 1.2, 0.08))
    bpy.context.active_object.data.materials.append(m_desk)

    # 3D Candlestick Chart on Desk Center
    heights = [0.18, 0.26, 0.22, 0.34, 0.12, 0.38, 0.52]
    for i, h in enumerate(heights):
        cx = -0.42 + i * 0.14
        is_up = i in (0, 1, 3, 5, 6)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, -0.05, 0.82 + h / 2), scale=(0.08, 0.08, h))
        bpy.context.active_object.data.materials.append(m_green if is_up else m_red)

    # Pendant Lamp
    bpy.ops.mesh.primitive_cylinder_add(radius=0.015, depth=1.6, location=(0, 0, 3.3))
    bpy.context.active_object.data.materials.append(m_metal)
    bpy.ops.mesh.primitive_cone_add(radius1=0.45, radius2=0.1, depth=0.3, location=(0, 0, 2.45))
    bpy.context.active_object.data.materials.append(m_metal)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(0, 0, 2.30))
    bpy.context.active_object.data.materials.append(m_bulb)

    bpy.ops.object.light_add(type="SPOT", location=(0, 0, 2.25))
    spot = bpy.context.active_object
    spot.data.energy = 340.0
    spot.data.color = (1.0, 0.84, 0.52)
    spot.data.spot_size = math.radians(78)
    spot.data.spot_blend = 0.5

    bpy.ops.object.light_add(type="POINT", location=(0, -2.5, 2.2))
    fill = bpy.context.active_object
    fill.data.energy = 85.0
    fill.data.color = (0.55, 0.72, 1.0)

    # Two Characters (Aman left, Rohan right, facing slightly toward center/camera)
    chars = {
        "A": _make_char("Aman", -0.82, 0.55, math.radians(-18), (0.22, 0.45, 0.85), (0.04, 0.04, 0.05), (0.72, 0.48, 0.34)),
        "B": _make_char("Rohan", 0.82, 0.55, math.radians(18), (0.85, 0.36, 0.14), (0.06, 0.04, 0.03), (0.64, 0.42, 0.28)),
    }

    # Camera + Track-to Target
    bpy.ops.object.camera_add(location=(0, -2.2, 1.65))
    cam = bpy.context.active_object
    scene.camera = cam
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0.4, 1.55))
    tgt = bpy.context.active_object
    cns = cam.constraints.new(type="TRACK_TO")
    cns.target = tgt
    cns.track_axis = "TRACK_NEGATIVE_Z"
    cns.up_axis = "UP_Z"

    # Keyframe Lip-Sync, Head Nods, Blinks & Camera Cuts per frame
    env_a = tl["env_a"]
    env_b = tl["env_b"]
    cuts = tl["cuts"]

    for f_idx in range(1, total_frames + 1):
        i = f_idx - 1
        va = env_a[i] if i < len(env_a) else 0.0
        vb = env_b[i] if i < len(env_b) else 0.0

        for key, amp, obj in (("A", va, chars["A"]), ("B", vb, chars["B"])):
            # Mouth opens proportionally to voice amplitude
            obj["mouth"].scale = (0.048, 0.018, 0.008 + amp * 0.042)
            obj["mouth"].keyframe_insert(data_path="scale", frame=f_idx)

            # Subtle head nod while speaking
            nod = math.sin(f_idx * 0.35) * 0.06 * amp
            turn = 0.08 if (key == "A" and va > 0.05) else (-0.08 if (key == "B" and vb > 0.05) else 0.0)
            obj["head"].rotation_euler = (nod, 0, turn)
            obj["head"].keyframe_insert(data_path="rotation_euler", frame=f_idx)

            # Natural eye blink every ~70 frames
            blink = (f_idx % 72) in (1, 2, 3)
            for lid in obj["lids"]:
                lid.scale.z = 0.028 if blink else 0.004
                lid.keyframe_insert(data_path="scale", frame=f_idx)

            # Arm gesture while speaking
            obj["arm"].rotation_euler = (math.radians(55 - amp * 18 * math.sin(f_idx * 0.3)), 0, math.radians(-15))
            obj["arm"].keyframe_insert(data_path="rotation_euler", frame=f_idx)

    # Constant-interpolation camera cuts per dialogue line
    for cut in cuts:
        f_start = int(cut["start_frame"])
        cam.location = tuple(cut["cam"])
        tgt.location = tuple(cut["tgt"])
        cam.keyframe_insert(data_path="location", frame=f_start)
        tgt.keyframe_insert(data_path="location", frame=f_start)
        # Set CONSTANT interpolation so cuts snap cleanly
        for obj in (cam, tgt):
            if obj.animation_data and obj.animation_data.action:
                for fc in obj.animation_data.action.fcurves:
                    for kp in fc.keyframe_points:
                        if int(kp.co.x) == f_start:
                            kp.interpolation = "CONSTANT"

    bpy.context.scene.render.filepath = os.path.join(out_dir, "f")
    bpy.ops.render.render(animation=True)
    for name in sorted(os.listdir(out_dir)):
        if name.startswith("f") and name.endswith(".jpg") and len(name) == 9:
            num = int(name[1:5])
            os.replace(os.path.join(out_dir, name), os.path.join(out_dir, f"f{num:03d}.jpg"))


if __name__ == "__main__":
    tl_file, out = _args()
    os.makedirs(out, exist_ok=True)
    build(tl_file, out)
