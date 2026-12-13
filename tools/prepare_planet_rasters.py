#!/usr/bin/env python3
"""Prepare scientific Earth rasters for the Blender GLB exporter.

Inputs:
  - NOAA ETOPO GeoTIFF in geographic coordinates (global coverage).
  - NASA Blue Marble Next Generation global equirectangular image.

Outputs:
  - 16-bit normalized elevation PNG, longitude 0..360, latitude +90..-90.
  - equirectangular albedo PNG with the same pixel grid.
  - a provenance JSON with physical elevation range and source records.

The exporter currently has no coverage-mask geometry support. Therefore this
preprocessor refuses ANY missing DEM pixels rather than silently converting
unknown terrain to zero elevation.
Requires: rasterio, numpy, Pillow.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.warp import reproject
from PIL import Image


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--dem", required=True, help="NOAA ETOPO GeoTIFF")
    p.add_argument("--albedo", required=True, help="NASA Blue Marble global equirectangular image")
    p.add_argument("--out-dir", default="assets/work/earth")
    p.add_argument("--width", type=int, default=4096)
    p.add_argument("--height", type=int, default=2048)
    p.add_argument("--dem-url", required=True)
    p.add_argument("--albedo-url", required=True)
    p.add_argument("--dem-version", default="ETOPO 2022")
    p.add_argument("--albedo-version", default="Blue Marble: Next Generation")
    p.add_argument("--access-date", required=True)
    return p.parse_args()


def main():
    a = parse_args()
    if a.width < 2 or a.height < 2 or a.width % 2:
        raise SystemExit("Raster width must be an even integer >= 2; height must be >= 2.")
    for label, value in (
        ("DEM URL", a.dem_url),
        ("albedo URL", a.albedo_url),
        ("DEM version", a.dem_version),
        ("albedo version", a.albedo_version),
        ("access date", a.access_date),
    ):
        if not value.strip():
            raise SystemExit(f"{label} must not be empty.")

    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    dst_transform = from_origin(-180.0, 90.0, 360.0 / a.width, 180.0 / a.height)
    dst = np.full((a.height, a.width), np.nan, dtype=np.float32)

    with rasterio.open(a.dem) as src:
        if src.crs is None:
            raise SystemExit("DEM has no CRS; refusing to guess its coordinate system.")
        if src.count < 1:
            raise SystemExit("DEM contains no raster bands.")
        reproject(
            source=rasterio.band(src, 1),
            destination=dst,
            src_transform=src.transform,
            src_crs=src.crs,
            src_nodata=src.nodata,
            dst_transform=dst_transform,
            dst_crs="EPSG:4326",
            dst_nodata=np.nan,
            resampling=Resampling.bilinear,
            num_threads=2,
        )

    valid = np.isfinite(dst)
    missing = int(dst.size - np.count_nonzero(valid))
    if missing:
        coverage = 100.0 * float(np.count_nonzero(valid)) / float(dst.size)
        raise SystemExit(
            f"DEM coverage is incomplete ({coverage:.5f}%; {missing} missing pixels). "
            "No GLB was written because the current mesh builder cannot preserve "
            "a coverage mask. Obtain a complete global DEM or implement explicit "
            "coverage-mask geometry before proceeding."
        )

    lo = float(np.min(dst))
    hi = float(np.max(dst))
    if not np.isfinite(lo) or not np.isfinite(hi) or not hi > lo:
        raise SystemExit("Invalid DEM elevation range")

    # Shift the -180..180 raster to the GLB exporter's 0..360 longitude convention.
    dst = np.roll(dst, a.width // 2, axis=1)
    normalized = np.clip((dst - lo) / (hi - lo), 0.0, 1.0)
    height_u16 = np.round(normalized * 65535.0).astype(np.uint16)
    Image.fromarray(height_u16).save(out / "earth_height_16.png")

    with Image.open(a.albedo) as source_image:
        image = source_image.convert("RGB")
    if image.width < 2 or image.height < 2:
        raise SystemExit("Albedo image is invalid")
    image = image.resize((a.width, a.height), Image.Resampling.LANCZOS)
    # NASA global Blue Marble is equirectangular; shift its -180..180 seam to 0..360.
    rgb = np.asarray(image)
    rgb = np.roll(rgb, a.width // 2, axis=1)
    Image.fromarray(rgb, mode="RGB").save(out / "earth_albedo.png", optimize=True)

    record = {
        "body_id": "earth",
        "dataset_name": a.dem_version,
        "provider": "NOAA National Centers for Environmental Information",
        "source_url": a.dem_url,
        "license_or_terms": "NOAA ETOPO 2022 user guide states the data are freely available for private, academic, and commercial use; retain attribution and cite the dataset.",
        "dataset_version": a.dem_version,
        "access_date": a.access_date,
        "coordinate_system": "EPSG:4326; output longitude 0..360 and latitude +90..-90",
        "elevation_encoding": "16-bit grayscale PNG, linear mapping of physical metres to 0..65535",
        "elevation_min_m": lo,
        "elevation_max_m": hi,
        "dem_coverage": "100%; incomplete coverage is rejected by preprocessing",
        "albedo_dataset": a.albedo_version,
        "albedo_source_url": a.albedo_url,
        "albedo_provider": "NASA Earth Observatory",
        "processing_notes": [
            "DEM reprojected to a global equirectangular EPSG:4326 grid using bilinear resampling.",
            "Any missing or non-finite DEM pixel causes preprocessing to stop; missing terrain is never encoded as zero elevation.",
            "Longitude columns shifted by half the raster width from -180..180 to 0..360.",
            "Elevation values linearly encoded to 16-bit grayscale; no terrain exaggeration applied by this preprocessing step.",
            "Blue Marble resized to the same grid and longitude convention.",
            "No clouds, atmosphere, night lights, or transient weather are baked into the surface albedo."
        ],
        "output_width": a.width,
        "output_height": a.height
    }
    (out / "earth_source_record.json").write_text(
        json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "heightmap": str(out / "earth_height_16.png"),
        "albedo": str(out / "earth_albedo.png"),
        "metadata": str(out / "earth_source_record.json"),
        "elevation_min_m": lo,
        "elevation_max_m": hi,
        "resolution": [a.width, a.height],
        "dem_coverage": "100%"
    }, indent=2))


if __name__ == "__main__":
    main()
