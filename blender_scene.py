# -*- coding: utf-8 -*-
"""Headless Blender 3D (bpy) trading room renderer for Instagram Reels (CPU Cycles).
Usage:
    blender --background --python blender_scene.py -- <out_dir> <seconds> <fps> [variant]
Outputs f001.jpg .. fNNN.jpg into <out_dir>.
"""
import math
import os
import sys

import bpy


def _parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1 :] if "--" in argv else []
    out_dir = argv[0] if len(argv) > 0 else "blender_out"
    seconds = float(argv[1]) if len(argv) > 1 else 4.0
    fps = int(argv[2]) if len(argv) > 2 else 24
    variant = argv[3] if len(argv) > 3 else "desk"
    return out_dir, seconds, fps, variant


def _mat(name, color, roughness=0.5, metallic=0.0, emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if emission is not None and "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = (*emission, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
        elif emission is not None and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return m


def build_scene(seconds, fps, variant):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    # Cycles CPU (100% headless-safe on GitHub Actions, denoised)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 12
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 1

    # 720x1280 renders fast on CPU and scales cleanly to 1080x1920
    scene.render.resolution_x = 720
    scene.render.resolution_y = 1280
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = max(12, int(seconds * fps))
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 90

    # Deep moody night world
    world = bpy.data.worlds.new("NightWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.012, 0.018, 0.035, 1.0)
        bg.inputs["Strength"].default_value = 0.5

    m_wall = _mat("Wall", (0.04, 0.05, 0.08), roughness=0.85)
    m_desk = _mat("Desk", (0.14, 0.08, 0.04), roughness=0.35, metallic=0.05)
    m_metal = _mat("Metal", (0.06, 0.07, 0.09), roughness=0.25, metallic=0.85)
    m_bulb = _mat("Bulb", (1.0, 0.88, 0.55), roughness=0.1, emission=(1.0, 0.82, 0.42), emission_strength=18.0)
    m_green = _mat("GreenCandle", (0.06, 0.72, 0.42), roughness=0.25, metallic=0.3, emission=(0.05, 0.85, 0.45), emission_strength=3.5)
    m_red = _mat("RedCandle", (0.85, 0.18, 0.18), roughness=0.25, metallic=0.3, emission=(0.95, 0.2, 0.2), emission_strength=3.0)
    m_gold = _mat("Gold", (0.96, 0.74, 0.18), roughness=0.18, metallic=0.92, emission=(0.96, 0.72, 0.15), emission_strength=0.6)
    m_screen = _mat("Screen", (0.02, 0.05, 0.12), roughness=0.15, metallic=0.2, emission=(0.06, 0.18, 0.42), emission_strength=1.8)
    m_suit = _mat("Suit", (0.05, 0.06, 0.09), roughness=0.65)
    m_skin = _mat("Skin", (0.55, 0.36, 0.24), roughness=0.55)

    # Room floor (Z=0) & back wall (Y=2.6)
    bpy.ops.mesh.primitive_plane_add(size=18, location=(0, 0, 0))
    bpy.context.active_object.data.materials.append(m_wall)
    bpy.ops.mesh.primitive_plane_add(size=16, location=(0, 2.6, 2.0), rotation=(math.radians(90), 0, 0))
    bpy.context.active_object.data.materials.append(m_wall)

    # Wooden trading desk (Z=0.78)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.78), scale=(4.2, 1.5, 0.1))
    bpy.context.active_object.data.materials.append(m_desk)

    # Stylized 3D trader silhouette seated behind desk (Y=0.95)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.95, 1.15), scale=(0.55, 0.32, 0.65))
    bpy.context.active_object.data.materials.append(m_suit)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.19, location=(0, 0.92, 1.65))
    bpy.context.active_object.data.materials.append(m_skin)

    # Monitor frame + glowing screen on desk
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.95, 0.25, 1.25), scale=(1.35, 0.06, 0.78), rotation=(0, 0, math.radians(-18)))
    bpy.context.active_object.data.materials.append(m_metal)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(-0.93, 0.21, 1.25), scale=(1.24, 0.68, 1), rotation=(math.radians(90), 0, math.radians(-18)))
    bpy.context.active_object.data.materials.append(m_screen)

    # 3D Candlestick Chart rising off the desk (Z=0.84 + h/2)
    heights = [0.22, 0.34, 0.26, 0.45, 0.58, 0.48, 0.66, 0.82, 0.72, 0.94]
    for i, h in enumerate(heights):
        cx = -0.55 + i * 0.22
        cy = -0.15 + math.sin(i * 0.5) * 0.15
        cz = 0.84 + h / 2.0
        is_up = i == 0 or heights[i] >= heights[i - 1]
        mat = m_gold if i == len(heights) - 1 else (m_green if is_up else m_red)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, cz), scale=(0.11, 0.11, h))
        bpy.context.active_object.data.materials.append(mat)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.015, depth=h + 0.22, location=(cx, cy, cz))
        bpy.context.active_object.data.materials.append(mat)

    # Floating 3D Gold Coins
    coins = []
    for i in range(5):
        ang = i * (2 * math.pi / 5)
        z0 = 1.35 + (i % 2) * 0.2
        bpy.ops.mesh.primitive_cylinder_add(radius=0.14, depth=0.03, location=(math.cos(ang) * 0.85, math.sin(ang) * 0.4 - 0.1, z0), rotation=(math.radians(75), 0, ang))
        cobj = bpy.context.active_object
        cobj.data.materials.append(m_gold)
        coins.append((cobj, ang, z0))

    # Overhead Pendant Lamp (Z=2.38..3.6)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.015, depth=2.0, location=(0, 0, 3.6))
    bpy.context.active_object.data.materials.append(m_metal)
    bpy.ops.mesh.primitive_cone_add(radius1=0.52, radius2=0.12, depth=0.36, location=(0, 0, 2.55))
    bpy.context.active_object.data.materials.append(m_metal)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, location=(0, 0, 2.38))
    bpy.context.active_object.data.materials.append(m_bulb)

    # Warm SpotLight pointing straight down (-Z) + cool rim light
    bpy.ops.object.light_add(type="SPOT", location=(0, 0, 2.32))
    spot = bpy.context.active_object
    spot.data.energy = 320.0
    spot.data.color = (1.0, 0.82, 0.48)
    spot.data.spot_size = math.radians(68)
    spot.data.spot_blend = 0.55
    spot.data.shadow_soft_size = 0.35

    bpy.ops.object.light_add(type="POINT", location=(-2.4, -1.8, 2.2))
    rim = bpy.context.active_object
    rim.data.energy = 45.0
    rim.data.color = (0.25, 0.55, 1.0)

    # Camera with smooth cinematic dolly & angle keyframes
    bpy.ops.object.camera_add(location=(-1.4, -3.4, 1.85))
    cam = bpy.context.active_object
    scene.camera = cam

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, 0.05, 1.15))
    target = bpy.context.active_object
    cns = cam.constraints.new(type="TRACK_TO")
    cns.target = target
    cns.track_axis = "TRACK_NEGATIVE_Z"
    cns.up_axis = "UP_Z"

    f_end = scene.frame_end
    f_mid = max(2, f_end // 2)

    cam.location = (-1.5, -3.3, 1.9)
    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (0.6, -2.35, 1.55)
    cam.keyframe_insert(data_path="location", frame=f_mid)
    cam.location = (1.35, -2.9, 1.75)
    cam.keyframe_insert(data_path="location", frame=f_end)

    for cobj, ang, z0 in coins:
        cobj.keyframe_insert(data_path="location", frame=1)
        cobj.keyframe_insert(data_path="rotation_euler", frame=1)
        cobj.location.z = z0 + 0.16
        cobj.rotation_euler.z = ang + math.pi
        cobj.keyframe_insert(data_path="location", frame=f_mid)
        cobj.keyframe_insert(data_path="rotation_euler", frame=f_mid)
        cobj.location.z = z0
        cobj.rotation_euler.z = ang + 2 * math.pi
        cobj.keyframe_insert(data_path="location", frame=f_end)
        cobj.keyframe_insert(data_path="rotation_euler", frame=f_end)


def main():
    out_dir, seconds, fps, variant = _parse_args()
    os.makedirs(out_dir, exist_ok=True)
    build_scene(seconds, fps, variant)
    bpy.context.scene.render.filepath = os.path.join(out_dir, "f")
    bpy.ops.render.render(animation=True)
    for name in sorted(os.listdir(out_dir)):
        if name.startswith("f") and name.endswith(".jpg") and len(name) == 9:
            num = int(name[1:5])
            os.replace(os.path.join(out_dir, name), os.path.join(out_dir, f"f{num:03d}.jpg"))


if __name__ == "__main__":
    main()
