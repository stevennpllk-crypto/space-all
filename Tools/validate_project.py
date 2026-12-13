import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

required = [
    "Packages/manifest.json",
    "ProjectSettings/ProjectVersion.txt",
    "Assets/Scripts/GalaxyExplorer/GalaxyExplorer.Runtime.asmdef",
    "Assets/Scripts/GalaxyExplorer/GalaxyWorldBootstrap.cs",
    "Assets/GalaxyExplorer/Scope/SolarSystemScopeRuntime.cs",
    "Assets/GalaxyExplorer/Scope/SolarSystemScopeCamera.cs",
    "Assets/GalaxyExplorer/Scope/GalaxyExplorerVRSupport.cs",
    "Assets/GalaxyExplorer/Scope/DeepSpaceDestinationCatalog.cs",
    "Assets/GalaxyExplorer/Scope/NearbyStarCatalog.cs",
    "Assets/Scripts/GalaxyExplorer/PlanetDiscovery.cs",
    "Assets/Scripts/GalaxyExplorer/DiscoveryLog.cs",
    "Assets/Scripts/GalaxyExplorer/SpaceHUD.cs",
    "Assets/Scripts/GalaxyExplorer/SpaceGameMenu.cs",
    "Assets/Scripts/GalaxyExplorer/GalaxyQualityManager.cs",
    "Assets/Scripts/GalaxyExplorer/PlanetTextureFactory.cs",
    "Assets/Scripts/GalaxyExplorer/NASAImageGallery.cs",
    "Assets/Editor/NASAResourceImporter.cs",
    "Assets/Art/NASA/NASA_ASSET_CREDITS.json",
    "Assets/Art/NASA/earth_gsfc_20171208_archive_e002131.jpg",
    "Assets/Art/NASA/mars_pia24264.jpg",
    "Assets/Art/NASA/jupiter_pia25020.jpg",
    "Assets/Art/NASA/saturn_pia14858.jpg",
    "Assets/Art/NASA/nebula_gsfc_20171208_archive_e000273.jpg",
    "Assets/Art/NASA/galaxy_pia23123.jpg",
    "Assets/Art/NASA/moon_pia15515.jpg",
    "Assets/Scripts/GalaxyExplorer/ProceduralSpaceAudio.cs",
    "Assets/Editor/GalaxyProjectSetup.cs",
    "Assets/Editor/GalaxySceneInstaller.cs",
    "Assets/Scripts/GalaxyExplorer/GalaxyWorldBootstrap.cs.meta",
    "Assets/Tests/EditMode/GalaxyExplorer.Tests.asmdef",
    "Assets/Tests/EditMode/DiscoveryLogTests.cs",
    "Assets/Tests/EditMode/PlanetTextureFactoryTests.cs",
    "Assets/Scenes/.gitkeep",
]

missing = [path for path in required if not (ROOT / path).is_file()]
if missing:
    raise SystemExit("Missing required project files:\n" + "\n".join(missing))

for relative in [
    "Packages/manifest.json",
    "Assets/Scripts/GalaxyExplorer/GalaxyExplorer.Runtime.asmdef",
    "Assets/Tests/EditMode/GalaxyExplorer.Tests.asmdef",
]:
    with (ROOT / relative).open(encoding="utf-8") as handle:
        json.load(handle)

version = (ROOT / "ProjectSettings/ProjectVersion.txt").read_text(encoding="utf-8")
if "m_EditorVersion: 6000." not in version:
    raise SystemExit("Expected a Unity 6 editor version.")

print("Source validation passed: required files and JSON configuration are present.")
print("Note: this check does not compile Unity C# or create an APK.")

# Prevent custom runtime asmdef scripts from referencing predefined Assembly-CSharp Scope scripts.
bootstrap_source = (ROOT / "Assets/Scripts/GalaxyExplorer/GalaxyWorldBootstrap.cs").read_text(encoding="utf-8")
if "GalaxyExplorer.Scope.SolarSystemScopeCamera" in bootstrap_source or "GalaxyExplorer.Scope.GalaxyExplorerVRSupport" in bootstrap_source:
    raise SystemExit("GalaxyExplorer.Runtime asmdef must not reference Scope scripts in Assembly-CSharp.")
if "typeof(GalaxyExplorer.Scope." in bootstrap_source or "AddComponent<GalaxyExplorer.Scope." in bootstrap_source or "GetComponent<GalaxyExplorer.Scope." in bootstrap_source:
    raise SystemExit("Runtime bootstrap must detect the Scope runtime without a compile-time assembly reference.")
print("Unity assembly-boundary checks passed.")

# Keep the documented Unity menu path aligned with the editor installer.
scope_readme = (ROOT / "Assets/GalaxyExplorer/Scope/README.md").read_text(encoding="utf-8")
if "Galaxy Explorer → Setup → Create or Repair Starter Scene" not in scope_readme:
    raise SystemExit("Scope README must use the actual starter-scene installer menu path.")
scope_runtime = (ROOT / "Assets/GalaxyExplorer/Scope/SolarSystemScopeRuntime.cs").read_text(encoding="utf-8")
if scope_runtime.count('new BodyDefinition("') != 8:
    raise SystemExit("Solar System Scope runtime must define all eight planets.")
print("Solar System Scope documentation and planet catalog checks passed.")

# Saturn's ring system must have one owner and tolerate shader lookup failure.
ring_source = (ROOT / "Assets/GalaxyExplorer/Scope/PlanetaryRingSystem.cs").read_text(encoding="utf-8")
if "if (shader == null) shader = Shader.Find(\"Hidden/InternalErrorShader\");" not in ring_source:
    raise SystemExit("Saturn ring material must provide a final shader fallback.")
if "if (shader == null)" not in ring_source or "Destroy(texture);" not in ring_source:
    raise SystemExit("Saturn ring material creation must safely handle unavailable shaders.")
if "if (material == null)" not in ring_source:
    raise SystemExit("Saturn ring renderer must handle failed material creation.")
if "CreateSaturnRings(planet.transform" in scope_runtime:
    raise SystemExit("Saturn rings must be generated only by PlanetaryRingSystem, not duplicated by the base runtime.")
print("Saturn ring uniqueness and shader-fallback checks passed.")

# Ensure the generated starter scene launches the actual Solar System Scope runtime.
scene_installer = (ROOT / "Assets/Editor/GalaxySceneInstaller.cs").read_text(encoding="utf-8")
if 'scopeRoot.AddComponent<GalaxyExplorer.Scope.SolarSystemScopeRuntime>();' not in scene_installer:
    raise SystemExit("Starter scene must launch the eight-planet Solar System Scope runtime.")
if 'bootstrap.AddComponent<GalaxyWorldBootstrap>();' in scene_installer:
    raise SystemExit("Starter scene must not replace the Solar System Scope with the generic fallback world.")
if "starterCamera.transform.position = new Vector3(0f, 16f, -34f);" not in scene_installer:
    raise SystemExit("Starter scene camera must begin from the elevated Solar System overview position.")
if "starterCamera.transform.LookAt(Vector3.zero);" not in scene_installer:
    raise SystemExit("Starter scene camera must initially face the Solar System origin.")
print("Solar System Scope starter-scene wiring and camera checks passed.")

# Guard against regressions in runtime material creation and ownership.
nearby_source = (ROOT / "Assets/GalaxyExplorer/Scope/NearbyStarCatalog.cs").read_text(encoding="utf-8")
deep_source = (ROOT / "Assets/GalaxyExplorer/Scope/DeepSpaceDestinationCatalog.cs").read_text(encoding="utf-8")
runtime_source = (ROOT / "Assets/GalaxyExplorer/Scope/SolarSystemScopeRuntime.cs").read_text(encoding="utf-8")
if "FindCompatibleShader" not in nearby_source or "starMaterials" not in nearby_source or "Destroy(material)" not in nearby_source:
    raise SystemExit("Nearby star catalog must use safe shader lookup and release owned materials.")
if "Hidden/InternalErrorShader" not in deep_source or "Hidden/InternalErrorShader" not in runtime_source:
    raise SystemExit("Runtime catalogs must include a final shader fallback.")
if "if (shader == null) return null;" not in runtime_source:
    raise SystemExit("Runtime material factory must handle missing shaders safely.")
print("Runtime material safety checks passed.")

# Guard against selecting planets through the on-screen IMGUI panels.
if "IsPointerOverGui(Vector2 screenPosition)" not in runtime_source:
    raise SystemExit("Runtime selection must use screen-position based UI hit testing.")
if "Input.GetMouseButtonDown(0) && !IsPointerOverGui(Input.mousePosition)" not in runtime_source:
    raise SystemExit("Mouse selection must ignore clicks on the exploration UI.")
if "if (!IsPointerOverGui(touchPosition))" not in runtime_source:
    raise SystemExit("Touch selection must ignore taps on the exploration UI.")
if "Event.current != null && Event.current.type == EventType.Used" in runtime_source:
    raise SystemExit("Do not inspect Event.current from Update; it is not a reliable IMGUI hit test.")
print("Exploration UI input guards passed.")

if "Matrix4x4 previousMatrix = GUI.matrix;" not in runtime_source or "GUI.matrix = previousMatrix;" not in runtime_source:
    raise SystemExit("Scope HUD must restore the shared IMGUI matrix after drawing.")
print("IMGUI state restoration checks passed.")

camera_source = (ROOT / "Assets/GalaxyExplorer/Scope/SolarSystemScopeCamera.cs").read_text(encoding="utf-8")
if "IsPointerOverUi(Input.mousePosition)" not in camera_source:
    raise SystemExit("Mouse camera gestures must ignore exploration UI panels.")
if "IsPointerOverUi(touch.position)" not in camera_source:
    raise SystemExit("Single-touch camera gestures must ignore exploration UI panels.")
if "IsPointerOverUi(first.position) || IsPointerOverUi(second.position)" not in camera_source:
    raise SystemExit("Pinch gestures must ignore touches that begin on exploration UI panels.")
print("Camera gesture UI guards passed.")

satellite_source = (ROOT / "Assets/GalaxyExplorer/Scope/NaturalSatelliteSystem.cs").read_text(encoding="utf-8")
if "return shader != null ? new Material(shader) : null;" not in satellite_source:
    raise SystemExit("Satellite material creation must handle missing shaders.")
if "if (orbitMaterial == null)" not in satellite_source:
    raise SystemExit("Satellite orbit rendering must handle missing shaders.")
if "satelliteMaterials.Add(moonMaterial)" not in satellite_source or "Destroy(material)" not in satellite_source:
    raise SystemExit("Per-moon materials must be tracked and released.")
if "moonRenderer.sharedMaterial = moonMaterial;" not in satellite_source:
    raise SystemExit("Satellite materials must avoid implicit Renderer.material cloning.")
print("Natural satellite material lifecycle checks passed.")





with (ROOT / "Assets/Art/NASA/NASA_ASSET_CREDITS.json").open(encoding="utf-8") as handle:
    nasa_manifest = json.load(handle)
if len(nasa_manifest.get("assets", [])) < 7:
    raise SystemExit("Expected at least seven NASA image records.")
for asset in nasa_manifest["assets"]:
    if not (ROOT / "Assets/Art/NASA" / asset["file"]).is_file():
        raise SystemExit("Missing NASA image asset: " + asset["file"])


# Keep Android CI from spending a full Unity build attempt without its license secret.
android_workflow = (ROOT / ".github/workflows/android-apk.yml").read_text(encoding="utf-8")
if "Check Unity license configuration" not in android_workflow:
    raise SystemExit("Android workflow must check Unity license configuration before invoking Unity.")
for secret_name in ["UNITY_LICENSE", "UNITY_EMAIL", "UNITY_PASSWORD"]:
    token = "${{ secrets." + secret_name + " }}"
    if token not in android_workflow:
        raise SystemExit("Android workflow must pass the " + secret_name + " secret to the Unity builder.")
if "UNITY_LICENSE//[[:space:]]/" not in android_workflow:
    raise SystemExit("Android workflow must reject an empty or whitespace-only Unity license secret.")
if "UNITY_EMAIL//[[:space:]]/" not in android_workflow or "UNITY_PASSWORD//[[:space:]]/" not in android_workflow:
    raise SystemExit("Android workflow must reject missing or whitespace-only Unity account secrets.")
print("Android build license preflight checks passed.")

# Keep the Android build instructions aligned with the supported license workflow.
build_guide = (ROOT / "BUILD_ANDROID.md").read_text(encoding="utf-8")
for required_text in [
    "Unity Personal license",
    "Settings → Licenses → Add",
    "UNITY_LICENSE",
    "UNITY_EMAIL",
    "UNITY_PASSWORD",
    "No Unity compilation was attempted",
]:
    if required_text not in build_guide:
        raise SystemExit("Android build guide is missing current license guidance: " + required_text)
if "bypass Unity's license checks" not in build_guide:
    raise SystemExit("Android build guide must explicitly reject license-check bypasses.")
print("Android license documentation checks passed.")


# Planet surface maps must not create hidden Renderer.material clones.
surface_texture_source = (ROOT / "Assets/GalaxyExplorer/Scope/PlanetSurfaceTextures.cs").read_text(encoding="utf-8")
if "renderer.material" in surface_texture_source:
    raise SystemExit("Planet surface textures must not create untracked Renderer.material clones.")
if "renderer.sharedMaterial" not in surface_texture_source:
    raise SystemExit("Planet surface textures must update the runtime-owned shared material.")
if "FractalWrapped(" not in surface_texture_source or "private float FractalWrapped(" not in surface_texture_source:
    raise SystemExit("Planet color maps must use seam-wrapped procedural sampling.")
if "private float Fractal(" in surface_texture_source or "texture.anisoLevel = 2;" not in surface_texture_source:
    raise SystemExit("Planet surface maps must avoid the old seam-prone sampler and enable modest anisotropic filtering.")
if "if (material == null) continue;" not in surface_texture_source:
    raise SystemExit("Planet surface texture assignment must safely handle missing materials.")
if "private readonly List<Material> ownedMaterials" not in runtime_source:
    raise SystemExit("Solar System runtime must track all owned material instances.")
if "private Mesh starfieldMesh" not in runtime_source or "if (starfieldMesh != null) Destroy(starfieldMesh);" not in runtime_source:
    raise SystemExit("Solar System runtime must explicitly release its generated starfield mesh.")
if "foreach (Material material in ownedMaterials)" not in runtime_source:
    raise SystemExit("Solar System runtime must release all tracked materials on destruction.")
print("Planet material ownership and starfield cleanup checks passed.")


# Offline exploration persistence checks.
camera_source = (ROOT / "Assets/GalaxyExplorer/Scope/SolarSystemScopeCamera.cs").read_text(encoding="utf-8")
for required_token in [
    "LoadExplorationState()",
    "SaveExplorationState()",
    "OnApplicationPause(bool paused)",
    "OnApplicationQuit()",
    'SavePrefix + "FocusX"',
    'SavePrefix + "TargetDistance"',
    "PlayerPrefs.Save();",
]:
    if required_token not in camera_source:
        raise SystemExit("Offline camera persistence is missing: " + required_token)
if "saveTimer >= 5f" not in camera_source:
    raise SystemExit("Camera exploration state must be periodically saved during long sessions.")
for required_token in [
    "private bool touchFlightMode;",
    "FLIGHT MODE: ON",
    "GetFlightToggleRect(scale).Contains(point)",
    "Vector3 movement = flightRotation * new Vector3(",
]:
    if required_token not in camera_source:
        raise SystemExit("Mobile free-flight controls are missing: " + required_token)
print("Offline camera persistence and mobile flight controls checks passed.")


# Unified Unity texture pipeline: source maps must exist, be attributed, and be consumed offline.
texture_root = ROOT / "browser-explorer/assets/textures"
texture_attribution = texture_root / "ATTRIBUTION.md"
if not texture_attribution.is_file():
    raise SystemExit("Planet texture attribution document is missing.")
required_planet_maps = [
    "sun.jpg", "mercury.jpg", "venus.jpg", "earth.jpg", "mars.jpg",
    "jupiter.jpg", "saturn.jpg", "uranus.jpg", "neptune.jpg", "moon.jpg",
]
required_satellite_maps = [
    "io.jpg", "europa.jpg", "ganymede.jpg", "callisto.jpg", "titan.jpg",
    "enceladus.jpg", "rhea.jpg", "miranda.jpg", "ariel.jpg", "umbriel.jpg",
    "titania.jpg", "oberon.jpg", "triton.jpg",
]
for filename in required_planet_maps + required_satellite_maps:
    if not (texture_root / filename).is_file():
        raise SystemExit("Missing bundled celestial texture: " + filename)

importer_source = (ROOT / "Assets/Editor/NASAResourceImporter.cs").read_text(encoding="utf-8")
for token in [
    'private const string TextureSource = "browser-explorer/assets/textures";',
    'private const string TextureDestination = "Assets/Resources/PlanetTextures";',
    "TextureImporterCompression.Compressed",
    "importer.mipmapEnabled = mipmaps;",
    "importer.sRGBTexture = true;",
]:
    if token not in importer_source:
        raise SystemExit("Unity texture importer is missing required offline asset handling: " + token)

if 'Resources.Load<Texture2D>("PlanetTextures/" + bodyName.ToLowerInvariant())' not in surface_texture_source:
    raise SystemExit("Unity planet runtime must load bundled planet maps from Resources.")
satellite_source = (ROOT / "Assets/GalaxyExplorer/Scope/NaturalSatelliteSystem.cs").read_text(encoding="utf-8")
if 'Resources.Load<Texture2D>("PlanetTextures/" + data.name.ToLowerInvariant())' not in satellite_source:
    raise SystemExit("Unity satellite runtime must load bundled mission maps from Resources.")
for moon_name in ["Enceladus", "Rhea", "Miranda", "Ariel", "Umbriel", "Titania", "Oberon", "Triton"]:
    if '"'+moon_name+'"' not in satellite_source:
        raise SystemExit("Unified Unity moon catalog is missing: " + moon_name)
if "Satellite maps: NASA / JPL / USGS" not in runtime_source:
    raise SystemExit("The Unity HUD must display satellite imagery attribution.")
if "Solar System Scope (CC BY 4.0)" not in runtime_source:
    raise SystemExit("The Unity HUD must display planet imagery attribution.")
print("Unified offline planetary and satellite texture integration checks passed.")


# The Android release APK must package the browser explorer locally, not point at a hosted site.
browser_index = (ROOT / "browser-explorer/index.html").read_text(encoding="utf-8")
if "import * as THREE from './vendor/three.module.js';" not in browser_index:
    raise SystemExit("The explorer must load the pinned Three.js module from local assets.")
for remote_asset in [
    "https://cdn.solarsystemscope.com/textures/download/2k_earth_clouds.jpg",
    "https://svs.gsfc.nasa.gov/vis/a000000/a004400/a004436/mars_cyl_topo_print.jpg",
]:
    if remote_asset in browser_index:
        raise SystemExit("Core planetary visual assets must be loaded from the packaged local texture directory.")
for local_asset in ["./assets/textures/earth_clouds.jpg", "./assets/textures/mars_mola.jpg"]:
    if local_asset not in browser_index:
        raise SystemExit("Missing local offline visual asset reference: " + local_asset)

android_app_gradle = (ROOT / "jassim-cosmos/android-wrapper/app/build.gradle").read_text(encoding="utf-8")
if "androidx.webkit:webkit:1.12.1" not in android_app_gradle:
    raise SystemExit("Android wrapper must use AndroidX WebViewAssetLoader.")
android_activity = (ROOT / "jassim-cosmos/android-wrapper/app/src/main/java/io/jassim/cosmos/MainActivity.java").read_text(encoding="utf-8")
for required_token in [
    "WebViewAssetLoader",
    "appassets.androidplatform.net",
    "/assets/index.html",
    "assetLoader.shouldInterceptRequest(request.getUrl())",
]:
    if required_token not in android_activity:
        raise SystemExit("Android wrapper is missing local asset hosting support: " + required_token)
if "jassim-cosmos.vercel.app" in android_activity:
    raise SystemExit("Android release wrapper must not depend on the old hosted COSMOS site.")
android_build_workflow = (ROOT / ".github/workflows/build-jassim-cosmos-apk.yml").read_text(encoding="utf-8")
for required_token in [
    "'browser-explorer/**'",
    "cp -a browser-explorer/. jassim-cosmos/android-wrapper/app/src/main/assets/",
    "browser-explorer/vendor/three.module.js",
    "browser-explorer/assets/textures/earth_clouds.jpg",
    "browser-explorer/assets/textures/mars_mola.jpg",
    "Page loaded: https://appassets.androidplatform.net/assets/index.html",
    "JASSIM_SPACE_UNIVERSE:D",
]:
    if required_token not in android_build_workflow:
        raise SystemExit("Android offline APK workflow is missing: " + required_token)
pages_workflow = (ROOT / ".github/workflows/space-explorer-pages.yml").read_text(encoding="utf-8")
for required_token in [
    "browser-explorer/vendor/three.module.js",
    "browser-explorer/assets/textures/earth_clouds.jpg",
    "browser-explorer/assets/textures/mars_mola.jpg",
]:
    if required_token not in pages_workflow:
        raise SystemExit("Web deployment is missing a required bundled asset: " + required_token)
if not (ROOT / "browser-explorer/vendor/README.md").is_file():
    raise SystemExit("The pinned Three.js vendor directory needs a source-control note.")
print("Offline Android WebView packaging and local asset checks passed.")


browser_smoke_workflow = (ROOT / ".github/workflows/browser-mobile-smoke.yml").read_text(encoding="utf-8")
for required_token in [
    "browser-explorer/vendor/three.module.js",
    "browser-explorer/assets/textures/earth_clouds.jpg",
    "browser-explorer/assets/textures/mars_mola.jpg",
    "Run mobile browser simulation",
]:
    if required_token not in browser_smoke_workflow:
        raise SystemExit("Browser mobile smoke test is missing local runtime setup: " + required_token)
print("Browser mobile smoke test local asset setup checks passed.")
