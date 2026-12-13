#!/usr/bin/env python3
"""Validate the scientific celestial-body catalog without external dependencies."""
import json
from pathlib import Path

CATALOG = Path("ASSET_PIPELINE/catalog.json")
data = json.loads(CATALOG.read_text(encoding="utf-8"))
assert data.get("schema_version") == "1.0.0"
assert data.get("asset_format") == "glb"
bodies = data.get("bodies")
assert isinstance(bodies, list) and bodies, "catalog must contain bodies"
ids = [b.get("id") for b in bodies]
assert all(isinstance(x, str) and x for x in ids), "every body needs an id"
assert len(ids) == len(set(ids)), "body ids must be unique"
by_id = {b["id"]: b for b in bodies}
for body in bodies:
    for key in ("name", "class", "priority", "status"):
        assert key in body, f"{body['id']} missing {key}"
    parent = body.get("parent")
    if parent:
        assert parent in by_id, f"{body['id']} references unknown parent {parent}"
assert by_id["earth"]["status"] == "first_milestone"
print(f"Catalog valid: {len(bodies)} bodies, unique IDs, parent references resolved.")
