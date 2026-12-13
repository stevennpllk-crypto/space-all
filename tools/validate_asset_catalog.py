#!/usr/bin/env python3
"""Validate the scientific celestial-body catalog without external dependencies.

This validates catalog structure and provenance state. It deliberately does not
claim that a planned body has a GLB, nor that a GLB is scientifically validated.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "ASSET_PIPELINE" / "catalog.json"
ALLOWED_CLASSES = {
    "star",
    "planet",
    "dwarf_planet",
    "natural_satellite",
    "asteroid",
    "comet",
}
ALLOWED_STATUSES = {
    "planned",
    "first_milestone",
    "in_progress",
    "blocked",
    "asset_ready",
    "validated",
}


def fail(message: str) -> None:
    raise ValueError(message)


def validate(data: dict) -> list[str]:
    if data.get("schema_version") != "1.0.0":
        fail("unsupported or missing schema_version")
    if data.get("asset_format") != "glb":
        fail("asset_format must be 'glb'")

    bodies = data.get("bodies")
    if not isinstance(bodies, list) or not bodies:
        fail("catalog must contain a non-empty bodies array")

    ids = []
    by_id = {}
    for index, body in enumerate(bodies):
        if not isinstance(body, dict):
            fail(f"bodies[{index}] must be an object")
        body_id = body.get("id")
        if not isinstance(body_id, str) or not body_id.strip():
            fail(f"bodies[{index}] needs a non-empty string id")
        if body_id in by_id:
            fail(f"duplicate body id: {body_id}")
        ids.append(body_id)
        by_id[body_id] = body

        for key in ("name", "class", "priority", "status"):
            if key not in body:
                fail(f"{body_id} missing required field '{key}'")
        if not isinstance(body["name"], str) or not body["name"].strip():
            fail(f"{body_id}.name must be a non-empty string")
        if body["class"] not in ALLOWED_CLASSES:
            fail(f"{body_id} has unsupported class: {body['class']}")
        priority = body["priority"]
        if isinstance(priority, bool) or not isinstance(priority, int) or priority < 0:
            fail(f"{body_id}.priority must be a non-negative integer")
        if body["status"] not in ALLOWED_STATUSES:
            fail(f"{body_id} has unsupported status: {body['status']}")

        parent = body.get("parent")
        if parent is not None and (not isinstance(parent, str) or not parent.strip()):
            fail(f"{body_id}.parent must be a non-empty body id when present")

    for body_id, body in by_id.items():
        parent = body.get("parent")
        if parent and parent not in by_id:
            fail(f"{body_id} references unknown parent '{parent}'")
        if parent == body_id:
            fail(f"{body_id} cannot be its own parent")

    # Detect parent cycles so orbital hierarchy cannot loop indefinitely.
    for start in by_id:
        visited = set()
        current = start
        while current:
            if current in visited:
                fail(f"parent cycle detected from '{start}' at '{current}'")
            visited.add(current)
            current = by_id[current].get("parent")

    if "earth" not in by_id:
        fail("catalog must include Earth as the first milestone")
    if by_id["earth"]["status"] != "first_milestone":
        fail("Earth status must remain 'first_milestone' until the end-to-end gate passes")

    # 'validated' is reserved for assets with real files and provenance records.
    # The current catalog does not yet define per-body asset paths, so reject this
    # status rather than allowing a metadata-only claim of completion.
    for body_id, body in by_id.items():
        if body["status"] == "validated":
            asset_path = body.get("asset_path")
            provenance_path = body.get("provenance_path")
            if not asset_path or not provenance_path:
                fail(
                    f"{body_id} cannot be 'validated' without asset_path "
                    "and provenance_path"
                )
            asset = (ROOT / asset_path).resolve()
            provenance = (ROOT / provenance_path).resolve()
            if not asset.is_file() or not provenance.is_file():
                fail(f"{body_id} validated asset or provenance file is missing")

    return ids


def main() -> int:
    try:
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        ids = validate(data)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"CATALOG_INVALID: {exc}", file=sys.stderr)
        return 1

    status_counts = {}
    for body in data["bodies"]:
        status_counts[body["status"]] = status_counts.get(body["status"], 0) + 1
    summary = ", ".join(f"{key}={value}" for key, value in sorted(status_counts.items()))
    print(
        f"Catalog valid: {len(ids)} bodies; unique IDs; valid hierarchy; "
        f"Earth milestone retained; statuses: {summary}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
