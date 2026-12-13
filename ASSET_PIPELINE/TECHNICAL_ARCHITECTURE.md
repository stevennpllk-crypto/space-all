# Runtime and rendering architecture

## Product direction
The shipping product is a native Unity 6 Android application using URP. The old browser/WebView explorer is retained only as a historical prototype and is not the rendering foundation for the rebuilt product.

## Scene model
- Scientific body catalog is data-driven. Every body stores physical radius/equatorial and polar radii, axial tilt, rotation period, orbital elements/ephemeris source, and source citations.
- Unity uses the official Unity glTFast package (`com.unity.cloud.gltfast` 6.21.0) for GLB import. The runtime loader is `GalaxyExplorer.CelestialGlbLoader`.
- Every body has an independently versioned GLB asset. The GLB contains the canonical base mesh, UVs, material slots, and embedded low/medium-detail texture set.
- High-detail terrain is streamed as geospatial patches generated from the same source DEM/shape model. A single enormous global triangle mesh is not used as the mobile runtime representation.
- The renderer uses camera-distance LOD, patch residency budgets, texture mipmaps, and asynchronous loading. Only nearby/high-visibility patches remain resident.
- A body without a published DEM or shape model receives a documented reference ellipsoid and available imagery. It must not be described as measured terrain geometry.

## Scientific versus display scale
Physical values are stored in SI units and never overwritten by presentation settings. Solar-system distances and radii are not simultaneously representable at comfortable screen scale, so display scale is a separate transform with a visible "not to scale" mode. Scientific mode preserves ratios as far as float precision and usability permit.

## Unity implementation phases
1. Asset foundation: source manifest, reproducible raster/shape-model conversion, GLB validation, previews, provenance.
2. Globe runtime: GLB import, PBR material setup, terrain patch streaming, atmosphere/cloud/night-side layers, rings and emissive Sun.
3. Space navigation: orbit camera, free-flight camera, target selection, touch gestures, inertial motion, scale transitions.
4. Ephemeris: time controls and JPL Horizons/SPICE-derived positions, with source epoch and uncertainty documented.
5. Android optimization: URP mobile renderer, GPU/CPU budgets, texture compression, memory-aware LOD and thermal testing.
6. Packaging: signed APK/AAB, offline core assets, optional online scientific data updates.

## Quality gates
- Scientific provenance and physical metadata validated.
- GLB passes Khronos glTF Validator.
- Preview render is reviewed at close, medium, and distant camera ranges.
- Mobile LOD memory and draw-call budgets pass.
- Android smoke test confirms touch, rotation, zoom, selection, and sustained frame pacing.
- No feature is marked complete solely because CI compiled the project.
