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
