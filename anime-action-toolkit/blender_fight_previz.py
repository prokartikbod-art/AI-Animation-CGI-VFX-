"""Headless Blender 3D anime/action duel previz scene generator.

Usage:
  blender --background --python blender_fight_previz.py -- \
    --out previz/frame.png --res 960x540 --samples 16 --frames 1

Use --frames > 1 to render an animation sequence (e.g. previz/frame_0001.png ...).
Uses Cycles CPU so it runs reliably in headless Linux containers without a GPU.
"""

import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser(description="Render a headless Blender anime duel previz")
    parser.add_argument("--out", default="previz/duel.png", help="Output PNG path (or prefix when --frames > 1)")
    parser.add_argument("--res", default="960x540", help="Resolution WxH (default: 960x540)")
    parser.add_argument("--samples", type=int, default=16, help="Cycles CPU samples (default: 16)")
    parser.add_argument("--frames", type=int, default=1, help="Number of frames to render (default: 1)")
    parser.add_argument("--fps", type=int, default=24, help="Frame rate (default: 24)")
    return parser.parse_args(argv)


def make_toon_rim_material(name, base_rgba, rim_rgba, rim_strength=2.2):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = base_rgba
    ramp.color_ramp.elements[1].position = 0.58
    ramp.color_ramp.elements[1].color = rim_rgba

    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = rim_strength

    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_emissive_material(name, rgba, strength=10.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = rgba
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def add_fighter(name, location, yaw_deg, body_mat, blade_mat, tilt_deg=12.0):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = location
    root.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))

    # Torso (leaning forward dynamically)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=0.95, location=(0.0, 0.0, 1.15))
    torso = bpy.context.active_object
    torso.rotation_euler = (math.radians(tilt_deg), 0.0, 0.0)
    torso.data.materials.append(body_mat)
    torso.parent = root

    # Head
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, location=(0.0, -0.10, 1.85))
    head = bpy.context.active_object
    head.data.materials.append(body_mat)
    head.parent = root

    # Stance legs
    for sx, ly, rot_x in ((-0.16, -0.22, -22), (0.16, 0.25, 22)):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.11, depth=0.9, location=(sx, ly, 0.44))
        leg = bpy.context.active_object
        leg.rotation_euler = (math.radians(rot_x), 0.0, 0.0)
        leg.data.materials.append(body_mat)
        leg.parent = root

    # Energy blade / katana arc
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.35, -0.95, 1.32))
    blade = bpy.context.active_object
    blade.scale = (0.03, 1.15, 0.05)
    blade.rotation_euler = (math.radians(-18), math.radians(15), math.radians(24))
    blade.data.materials.append(blade_mat)
    blade.parent = root

    return root


def point_camera_at(cam_obj, target_vec):
    direction = target_vec - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def main():
    args = parse_args()
    w, h = (int(x) for x in args.res.lower().split("x", 1))
    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = False
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.fps = args.fps
    scene.frame_start = 1
    scene.frame_end = max(1, args.frames)

    # Dark dramatic anime sky/backdrop
    world = bpy.data.worlds.new("DuelWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.015, 0.022, 0.045, 1.0)
        bg.inputs["Strength"].default_value = 1.0

    # Arena floor + glowing clash ring
    bpy.ops.mesh.primitive_plane_add(size=24.0, location=(0.0, 0.0, 0.0))
    floor = bpy.context.active_object
    floor_mat = make_toon_rim_material(
        "FloorMat",
        (0.02, 0.028, 0.055, 1.0),
        (0.06, 0.12, 0.24, 1.0),
        rim_strength=0.9,
    )
    floor.data.materials.append(floor_mat)

    bpy.ops.mesh.primitive_torus_add(major_radius=1.65, minor_radius=0.04, location=(0.0, 0.0, 0.05))
    ring = bpy.context.active_object
    ring.data.materials.append(make_emissive_material("ClashRing", (0.22, 0.74, 0.97, 1.0), strength=6.0))

    # Impact clash spark between blades
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.14, location=(0.0, 0.0, 1.32))
    spark = bpy.context.active_object
    spark.data.materials.append(make_emissive_material("ImpactSpark", (1.0, 0.94, 0.75, 1.0), strength=18.0))

    # Stylized fighters facing off
    cyan_mat = make_toon_rim_material("FighterA", (0.03, 0.05, 0.10, 1.0), (0.22, 0.74, 0.97, 1.0), 2.4)
    crimson_mat = make_toon_rim_material("FighterB", (0.06, 0.02, 0.04, 1.0), (0.98, 0.25, 0.36, 1.0), 2.4)
    cyan_blade = make_emissive_material("CyanBlade", (0.22, 0.78, 1.0, 1.0), strength=12.0)
    crimson_blade = make_emissive_material("CrimsonBlade", (1.0, 0.22, 0.35, 1.0), strength=12.0)

    add_fighter("FighterA", (-1.15, 0.35, 0.0), 73.0, cyan_mat, cyan_blade, tilt_deg=16.0)
    add_fighter("FighterB", (1.15, -0.35, 0.0), -107.0, crimson_mat, crimson_blade, tilt_deg=16.0)

    # Low-angle hero camera orbiting the clash
    cam_data = bpy.data.cameras.new("DuelCamera")
    cam_data.lens = 28.0
    cam_obj = bpy.data.objects.new("DuelCamera", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    target = Vector((0.0, 0.0, 1.15))
    total = max(1, args.frames)
    for f in range(1, total + 1):
        t = (f - 1) / max(1, total - 1) if total > 1 else 0.35
        angle = math.radians(-28.0 + 56.0 * t)
        dist = 4.6 - 0.55 * math.sin(t * math.pi)
        cam_obj.location = Vector((math.sin(angle) * dist, -math.cos(angle) * dist, 1.05))
        point_camera_at(cam_obj, target)
        cam_obj.keyframe_insert(data_path="location", frame=f)
        cam_obj.keyframe_insert(data_path="rotation_euler", frame=f)

    if total == 1:
        scene.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {out_path}")
    else:
        scene.render.filepath = str(out_path.with_suffix("")) + "_"
        bpy.ops.render.render(animation=True)
        print(f"Rendered {total} frames with prefix {out_path.with_suffix('')}_")


if __name__ == "__main__":
    main()
