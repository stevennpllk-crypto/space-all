# JASSIM SPACE UNIVERSE — Real Celestial GLB Asset Pipeline

This branch restarts development from the asset foundation. The previous WebView demo is not the product target.

## Non-negotiable asset rules
- Every catalogued body has its own named GLB asset (or an explicitly documented data-backed generation recipe).
- Do not use a plain sphere with a decorative color map as a claimed high-fidelity model.
- Use measured dimensions, rotation, axial tilt, orbital data, and shape/topography sources where available.
- Use NASA/JPL, NASA PDS, USGS Astrogeology, ESA, and other primary scientific sources. Record the exact dataset, version, URL, license/terms, and processing steps for every asset.
- GLB uses glTF 2.0 PBR materials. Prefer physically meaningful albedo/base-color, normal, roughness, displacement/height and emission maps where the data supports them.
- Terrain displacement must come from elevation/shape data, not invented noise. If only a global map exists, state that the mesh is a sphere and do not claim measured terrain geometry.
- Preserve scientific scale metadata separately from visual display scale. Any visual exaggeration must be explicit and reversible.
- Generate LODs and mobile texture variants. Keep source masters lossless; use KTX2/Basis for runtime delivery where supported.
- Every asset must pass glTF validation, have a preview render, and include provenance metadata.

## Scope and order
1. Solar System primary bodies: Sun, Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, Neptune.
2. Dwarf planets and major moons, prioritized by availability of reliable shape and surface data.
3. Small bodies: selected asteroids, comets, and irregular moons, using measured shape models where published.
4. Expand the catalog only when data provenance and a usable model exist. "All objects in the universe" is not a finite deliverable; the first complete target is the catalogued Solar System.

## Initial primary data sources
- Earth global elevation: NOAA ETOPO 2022. The product is available at 15 arc-second resolution; the first automated build currently uses the global 60 arc-second GeoTIFF to keep CI memory and build time bounded. The 15 arc-second tiles are the planned high-detail upgrade. The official NCEI product page provides GeoTIFF and NetCDF products and its required citation: https://www.ncei.noaa.gov/products/etopo-global-relief-model . ETOPO 2022 integrates topography and bathymetry and provides Ice Surface and Bedrock variants. The selected variant and vertical datum must be recorded per build.
- Earth visible albedo: NASA Blue Marble global imagery. NASA documents global true-colour imagery and high-resolution downloads up to 21,600 × 10,800 pixels globally, with 500 m tiled products: https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-map/ . Select a cloud-free surface product for the base albedo; clouds and city lights must remain separate optional layers.
- These sources are the starting datasets, not permission to omit attribution or product-specific terms. Preserve source IDs, exact product URLs, versions, access date, and processing history in the provenance sidecar.

## Asset production pipeline
1. Discover primary-source imagery, DEMs, shape models, and physical parameters. For Earth, begin with NOAA ETOPO 2022 elevation and NASA Blue Marble surface imagery.
2. Normalize coordinate systems, units, map projection, longitude convention, and north direction.
3. Build mesh from a published shape model or a georeferenced elevation model. Use an oblate reference ellipsoid where appropriate (Earth is not a perfect sphere). For bodies without shape data, use an explicitly labelled reference ellipsoid.
4. Build PBR material maps from scientific products; keep color/albedo distinct from elevation and normals.
5. Export GLB with named nodes, correct units metadata, texture references embedded, and a provenance JSON sidecar.
6. Run glTF Validator, automated metadata checks, mesh/texture budget checks, and a deterministic preview render.
7. Produce high/medium/mobile LODs without altering the source master.

## Directory contract
- `assets/source/<body>/`: immutable downloaded source datasets and source notices.
- `assets/work/<body>/`: intermediate meshes, maps, and Blender project files.
- `assets/glb/<body>/<body>.glb`: runtime asset.
- `assets/metadata/<body>.json`: physical parameters and dataset provenance.
- `tools/`: reproducible import, build, validation, and preview scripts.

## Definition of done for a body
- A GLB opens in at least two independent glTF viewers.
- Dimensions, axis, origin, rotation metadata, and coordinate conventions are documented.
- Surface relief is based on a cited elevation/shape dataset or explicitly marked unavailable.
- Texture provenance and redistribution terms are recorded.
- A mobile LOD exists and passes the agreed device budget.
- Preview image and validation report are attached to CI.

## First milestone
Deliver one scientifically grounded Earth GLB end-to-end, then use the exact same reproducible pipeline for the other bodies. Earth is the validation target because its imagery, elevation, and reference parameters are comparatively well documented.

## Unity scientific Earth viewer

A small touch-first Unity scene generator is now included:
- Runtime viewer: `Assets/Scripts/GalaxyExplorer/ScientificGlobeViewer.cs`
- Scene setup command: `JASSIM SPACE → Build Scientific Earth Viewer Scene`
- Expected local asset: `Assets/StreamingAssets/ScientificBodies/earth.glb`

The GLB is authored in metres. The viewer applies a separate (10^{-6}) display transform so an Earth-sized model fits ordinary Unity camera coordinates without changing the scientific radius stored in metadata. Touch drag rotates the globe and two-finger pinch zooms; mouse drag and wheel work in the Editor.

This scene generator is source code only until imported and run in Unity Editor. It does not create a substitute Earth model if the scientific GLB is missing. The current session has no Unity Editor, Android SDK, Gradle, ADB, or Android device host available, so no APK or live-device result is claimed. Do not use GitHub Actions or Ramus for this testing stage. A universal APK/AAB must first be built outside those services, then it can be uploaded to a hosted Android runner such as SpawnDroid for live touch and Logcat testing. SpawnDroid account creation and any terms acceptance must be completed by an eligible account holder.

## DEM coverage gate

The Earth raster preprocessor now requires 100% finite DEM coverage on the target global grid. The current GLB mesh builder has no explicit geometry coverage-mask support, so accepting partial DEMs would silently encode missing regions as zero elevation. The preprocessor therefore stops before writing the heightmap whenever any target pixel is missing or non-finite. This is intentionally strict: incomplete products must wait until coverage-mask support is implemented, rather than being presented as complete global terrain.

## Offline catalog checks

Run these checks from the repository root on a machine with Python 3.10 or newer:

```bash
python tools/validate_asset_catalog.py
python -m unittest tools.test_validate_asset_catalog -v
```

The catalog validator checks unique IDs, supported body classes and states, non-negative priorities, valid parent references, parent-cycle rejection, and preservation of Earth's first milestone. A body cannot be marked `validated` unless both its GLB and provenance sidecar paths are declared and exist. These checks do not replace glTF validation or an in-Unity Android runtime test.
