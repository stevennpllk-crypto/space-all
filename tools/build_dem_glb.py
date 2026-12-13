#!/usr/bin/env python3
"""
Build a scientific planetary GLB from an equirectangular elevation raster and albedo image.
Run with Blender:
  blender -b -P tools/build_dem_glb.py -- \
    --body earth --equatorial-radius-m 6378137 --polar-radius-m 6356752.3142 \
    --heightmap assets/work/earth/earth_height_16.png \
    --albedo assets/work/earth/earth_albedo.png \
    --output assets/glb/earth/earth.glb \
    --metadata assets/metadata/earth.json \
    --source-record assets/work/earth/earth_source_record.json \
    --height-scale 1.0 --segments 2048 --rings 1024

The elevation raster must be global equirectangular (longitude 0..360, latitude +90..-90).
This script does not download or invent scientific data. It only converts supplied rasters.
"""
import argparse
import json
import math
import os
import sys
from datetime import datetime, timezone

import bpy
from mathutils import Vector


def args_after_doubledash():
    argv = sys.argv
    return argv[argv.index("--") + 1:] if "--" in argv else []


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--body", required=True)
    p.add_argument("--radius-m", type=float, default=None, help="Fallback spherical radius in metres")
    p.add_argument("--equatorial-radius-m", type=float, default=None)
    p.add_argument("--polar-radius-m", type=float, default=None)
    p.add_argument("--heightmap", required=True)
    p.add_argument("--albedo", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--metadata", required=True)
    p.add_argument("--height-scale", type=float, default=1.0,
                   help="Vertical multiplier; keep 1.0 for scientific scale.")
    p.add_argument("--segments", type=int, default=2048)
    p.add_argument("--rings", type=int, default=1024)
    p.add_argument("--roughness", type=float, default=0.9)
    p.add_argument("--height-offset-m", type=float, default=0.0)
    p.add_argument("--source-record", required=True,
                   help="Path to a JSON provenance record for the source rasters.")
    return p.parse_args(args_after_doubledash())


def load_gray_pixels(path, width, height):
    image = bpy.data.images.load(os.path.abspath(path), check_existing=False)
    image.colorspace_settings.name = "Non-Color"
    image.scale(width, height)
    pixels = list(image.pixels[:])
    values = []
    for i in range(0, len(pixels), 4):
        # Input elevation should be normalized to 0..1 by the preprocessing step.
        values.append((pixels[i] + pixels[i + 1] + pixels[i + 2]) / 3.0)
    bpy.data.images.remove(image)
    return values


def main():
    a = parse_args()
    equatorial_radius = a.equatorial_radius_m or a.radius_m
    polar_radius = a.polar_radius_m or a.radius_m or equatorial_radius
    if not equatorial_radius or not polar_radius:
        raise SystemExit("Provide --radius-m or both ellipsoid radii")
    if a.segments < 32 or a.rings < 16:
        raise SystemExit("segments/rings are too low for a planetary asset")
    for path in (a.heightmap, a.albedo, a.source_record):
        if not os.path.isfile(path):
            raise SystemExit("Missing input: " + path)

    with open(a.source_record, "r", encoding="utf-8") as f:
        provenance = json.load(f)
    required = ("dataset_name", "provider", "source_url", "license_or_terms",
                "elevation_encoding", "albedo_dataset")
    missing = [k for k in required if not provenance.get(k)]
    if missing:
        raise SystemExit("Incomplete provenance record: " + ", ".join(missing))

    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    width, height = a.segments, a.rings
    elevation = load_gray_pixels(a.heightmap, width, height)
    vertices = []
    uvs = []
    for y in range(height + 1):
        v = y / height
        lat = math.pi * (0.5 - v)
        cos_lat = math.cos(lat)
        sin_lat = math.sin(lat)
        row = min(height - 1, y)
        for x in range(width + 1):
            u = x / width
            lon = 2.0 * math.pi * (u - 0.5)
            col = min(width - 1, x)
            gray = elevation[row * width + col]
            # The source preparation step maps the published DEM range into
            # physical metres; this normalized value is decoded using metadata.
            lo = float(provenance["elevation_min_m"])
            hi = float(provenance["elevation_max_m"])
            h_m = lo + gray * (hi - lo) + a.height_offset_m
            base = Vector((
                equatorial_radius * cos_lat * math.sin(lon),
                polar_radius * sin_lat,
                equatorial_radius * cos_lat * math.cos(lon),
            ))
            normal = Vector((
                cos_lat * math.sin(lon) / equatorial_radius,
                sin_lat / polar_radius,
                cos_lat * math.cos(lon) / equatorial_radius,
            )).normalized()
            point = base + normal * (h_m * a.height_scale)
            vertices.append(tuple(point))
            uvs.append((u, 1.0 - v))

    faces = []
    stride = width + 1
    for y in range(height):
        for x in range(width):
            i = y * stride + x
            # Winding is corrected after creation with Blender's mesh normal tools.
            faces.append((i, i + 1, i + stride + 1, i + stride))

    mesh = bpy.data.meshes.new(a.body + "_ScientificDEM")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(a.body, mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)

    import bmesh
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    uv_layer = mesh.uv_layers.new(name="Equirectangular")
    for poly in mesh.polygons:
        for loop_index in poly.loop_indices:
            vi = mesh.loops[loop_index].vertex_index
            uv_layer.data[loop_index].uv = uvs[vi]

    albedo = bpy.data.images.load(os.path.abspath(a.albedo), check_existing=False)
    albedo.pack()
    mat = bpy.data.materials.new(a.body + "_PBR")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = albedo
    tex.interpolation = "Linear"
    mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = a.roughness
    obj.data.materials.append(mat)

    os.makedirs(os.path.dirname(os.path.abspath(a.output)), exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(a.metadata)), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=os.path.abspath(a.output),
        export_format="GLB",
        export_apply=True,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_image_format="AUTO",
    )

    result = {
        "body_id": a.body,
        "asset": os.path.relpath(a.output),
        "format": "glb",
        "equatorial_radius_m": equatorial_radius,
        "polar_radius_m": polar_radius,
        "mesh_segments": a.segments,
        "mesh_rings": a.rings,
        "height_scale": a.height_scale,
        "height_offset_m": a.height_offset_m,
        "geometry_source": provenance["dataset_name"],
        "albedo_source": provenance["albedo_dataset"],
        "provenance": provenance,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "limitations": [
            "This build uses an oblate ellipsoid latitude/longitude mesh.",
            "Only elevation represented by the supplied raster is present.",
            "Clouds, atmosphere, rings, and transient phenomena are separate assets."
        ]
    }
    with open(a.metadata, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("GLB_CREATED=" + os.path.abspath(a.output))


if __name__ == "__main__":
    main()
