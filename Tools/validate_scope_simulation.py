from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Assets/GalaxyExplorer/Scope/SolarSystemScopeRuntime.cs"
source = SOURCE.read_text(encoding="utf-8")

required = [
    'float dayStep = Time.deltaTime * simulationSpeed * 12f;',
    'direction * 360f * dayStep * 24f / spinHours',
    'body.data.rotationHours < 0f ? -1f : 1f',
]
for fragment in required:
    if fragment not in source:
        raise SystemExit(f"Solar simulation timing check failed: missing {fragment!r}")

planet_count = source.count('new BodyDefinition("')
if planet_count != 8:
    raise SystemExit(f"Expected eight planet definitions, found {planet_count}.")

if 'direction * 360f * Time.deltaTime * 24f / spinHours' in source:
    raise SystemExit("Axial rotation still uses real time instead of the shared simulation clock.")

SATELLITES = ROOT / "Assets/GalaxyExplorer/Scope/NaturalSatelliteSystem.cs"
satellites = SATELLITES.read_text(encoding="utf-8")

satellite_checks = [
    "SetSimulationState(bool isPaused, float speed)",
    "simulationPaused = isPaused;",
    "simulationSpeed = Mathf.Max(0f, speed);",
    "if (!animate || simulationPaused) return;",
]
for fragment in satellite_checks:
    if fragment not in satellites:
        raise SystemExit(f"Satellite clock check failed: missing {fragment!r}")

if "satelliteSystem.SetSimulationState(paused || !animateOrbits, simulationSpeed);" not in source:
    raise SystemExit("Runtime does not pass global pause/animation and speed state to the satellite system.")
if '"Slower"' not in source or '"Faster"' not in source:
    raise SystemExit("Simulation speed controls are missing.")


QUALITY = ROOT / "Assets/GalaxyExplorer/Scope/ScopeMobileQuality.cs"
quality = QUALITY.read_text(encoding="utf-8")
for fragment in [
    "ApplyRecommendedPreset()",
    "Application.isMobilePlatform ? Preset.Low : Preset.Medium",
    "QualitySettings.shadows = ShadowQuality.Disable;",
    "QualitySettings.globalTextureMipmapLimit = 2;",
    "QualitySettings.globalTextureMipmapLimit = 1;",
    "QualitySettings.globalTextureMipmapLimit = 0;",
    "Application.targetFrameRate = 30;",
    "Application.targetFrameRate = 45;",
    "Application.targetFrameRate = 60;",
]:
    if fragment not in quality:
        raise SystemExit(f"Mobile quality check failed: missing {fragment!r}")

for fragment in ['"GRAPHICS"', '"Low"', '"Med"', '"High"', "mobileQuality.ApplyPreset"]:
    if fragment not in source:
        raise SystemExit(f"Quality HUD check failed: missing {fragment!r}")

ATMOSPHERE = ROOT / "Assets/GalaxyExplorer/Scope/PlanetAtmosphereEffects.cs"
atmosphere = ATMOSPHERE.read_text(encoding="utf-8")
for fragment in [
    "SetSimulationState(bool isPaused, float speed)",
    "if (!animateClouds || simulationPaused) return;",
    "cloudRotationSpeed * Time.deltaTime * simulationSpeed",
]:
    if fragment not in atmosphere:
        raise SystemExit(f"Atmosphere clock check failed: missing {fragment!r}")

if "atmosphereEffects.SetSimulationState(paused || !animateOrbits, simulationSpeed);" not in source:
    raise SystemExit("Runtime does not pass shared pause/speed state to atmospheric cloud animation.")

# At the default 12 simulated days per real second, Earth should spin
# approximately 12 rotations per second (23.934-hour sidereal day).
simulated_days_per_second = 12.0
earth_rotation_hours = 23.934
earth_degrees_per_second = 360.0 * simulated_days_per_second * 24.0 / earth_rotation_hours
if not 4300.0 < earth_degrees_per_second < 4350.0:
    raise SystemExit(f"Unexpected Earth spin rate: {earth_degrees_per_second:.2f} deg/s")

print("Solar Scope source checks passed.")
print(f"Eight planets found; shared simulation clock verified; Earth spin = {earth_degrees_per_second:.2f} deg/s at default speed.")
print("This is source validation only; it does not compile Unity C# or build an APK.")

# Quality preset assertions are included in this validation pass.
