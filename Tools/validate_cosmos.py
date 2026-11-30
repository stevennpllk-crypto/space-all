#!/usr/bin/env python3
"""Static checks for the JASSIM COSMOS single-page web app."""
from pathlib import Path
import re
import subprocess
import tempfile

html_path = Path("jassim-cosmos/index.html")
html = html_path.read_text(encoding="utf-8")
assert "<!doctype html>" in html.lower(), "Missing HTML5 doctype"
assert 'id="scene"' in html and 'id="rail"' in html and 'id="name"' in html, "Missing full-screen explorer elements"
assert "#scene{position:fixed;inset:0" in html.replace(" ", ""), "Scene must occupy the viewport"
assert "type=\"importmap\"" in html, "Three.js import map is required for OrbitControls"
assert "searchNASA" not in html and "querySelector('#search')" not in html, "Stale NASA UI code must not remain"
ids = re.findall(r'\bid="([^"]+)"', html)
duplicates = sorted({x for x in ids if ids.count(x) > 1})
assert not duplicates, f"Duplicate HTML ids: {duplicates}"
modules = re.findall(r'<script type="module">([\s\S]*?)</script>', html)
assert len(modules) == 1, f"Expected one JavaScript module, found {len(modules)}"
for planet in ("sun","mercury","venus","earth","mars","jupiter","saturn","uranus","neptune"):
    assert f"id:'{planet}'" in modules[0], f"Missing celestial body: {planet}"
with tempfile.NamedTemporaryFile("w", suffix=".mjs", encoding="utf-8") as tmp:
    tmp.write(modules[0])
    tmp.flush()
    subprocess.run(["node", "--check", tmp.name], check=True)
print("JASSIM COSMOS checks passed: HTML structure, unique IDs, full-screen layout, import map, nine bodies, and JavaScript syntax.")
