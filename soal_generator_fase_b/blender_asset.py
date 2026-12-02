"""Render one reusable transparent illustration asset in Blender.

Usage (Blender): blender -b --python blender_asset.py -- --name kelereng --output path.png
"""
import argparse
import os
import sys

import bpy
from mathutils import Vector


def args_after_separator():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", choices=("kelereng",), default="kelereng")
    parser.add_argument("--output", required=True)
    return parser.parse_args(argv)


def main():
    args = args_after_separator()
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 48
    scene.render.resolution_x = 640
    scene.render.resolution_y = 640
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX"
    scene.render.filepath = os.path.abspath(args.output)

    mat = bpy.data.materials.new(name=f"{args.name}_gloss")
    mat.diffuse_color = (0.08, 0.35, 0.85, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.025, 0.22, 0.78, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.25
    bsdf.inputs["Roughness"].default_value = 0.16
    bsdf.inputs["Coat Weight"].default_value = 0.45

    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=40, radius=1)
    marble = bpy.context.object
    marble.name = args.name
    marble.data.materials.append(mat)
    for face in marble.data.polygons:
        face.use_smooth = True

    def point_at(obj, target):
        obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

    bpy.ops.object.camera_add(location=(3.2, -4.5, 3.2))
    camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 3.1
    point_at(camera, (0, 0, 0))
    scene.camera = camera

    def area_light(name, location, power, size, color):
        bpy.ops.object.light_add(type="AREA", location=location)
        light = bpy.context.object
        light.name = name
        light.data.energy = power
        light.data.shape = "DISK"
        light.data.size = size
        light.data.color = color
        point_at(light, (0, 0, 0))

    area_light("key_softbox", (1.5, -3.0, 4.0), 480, 3.0, (0.84, 0.92, 1.0))
    area_light("fill_softbox", (-3.0, -1.0, 1.2), 260, 2.5, (0.35, 0.68, 1.0))
    area_light("rim_softbox", (1.0, 3.0, 2.4), 520, 2.0, (0.55, 0.75, 1.0))

    scene.world.color = (0.08, 0.08, 0.08)
    scene.render.image_settings.color_mode = "RGBA"
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    bpy.ops.render.render(write_still=True)
    print(f"ASSET_RENDERED={os.path.abspath(args.output)}")


if __name__ == "__main__":
    main()
