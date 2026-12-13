#!/usr/bin/env python3
"""Offline unit tests for the scientific catalog validator."""
import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("validate_asset_catalog.py")
SPEC = importlib.util.spec_from_file_location("validate_asset_catalog", MODULE_PATH)
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


def sample_catalog():
    return {
        "schema_version": "1.0.0",
        "asset_format": "glb",
        "bodies": [
            {
                "id": "earth",
                "name": "Earth",
                "class": "planet",
                "priority": 0,
                "status": "first_milestone",
            },
            {
                "id": "moon",
                "name": "Moon",
                "class": "natural_satellite",
                "parent": "earth",
                "priority": 1,
                "status": "planned",
            },
        ],
    }


class CatalogValidatorTests(unittest.TestCase):
    def test_accepts_current_minimal_hierarchy(self):
        self.assertEqual(VALIDATOR.validate(sample_catalog()), ["earth", "moon"])

    def test_rejects_duplicate_ids(self):
        data = sample_catalog()
        data["bodies"].append(dict(data["bodies"][1]))
        with self.assertRaisesRegex(ValueError, "duplicate body id"):
            VALIDATOR.validate(data)

    def test_rejects_unknown_parent(self):
        data = sample_catalog()
        data["bodies"][1]["parent"] = "mars"
        with self.assertRaisesRegex(ValueError, "unknown parent"):
            VALIDATOR.validate(data)

    def test_rejects_parent_cycle(self):
        data = sample_catalog()
        data["bodies"][0]["parent"] = "moon"
        with self.assertRaisesRegex(ValueError, "parent cycle"):
            VALIDATOR.validate(data)

    def test_rejects_earth_milestone_regression(self):
        data = sample_catalog()
        data["bodies"][0]["status"] = "planned"
        with self.assertRaisesRegex(ValueError, "Earth status"):
            VALIDATOR.validate(data)

    def test_rejects_validated_asset_without_provenance_paths(self):
        data = sample_catalog()
        data["bodies"][0]["status"] = "validated"
        with self.assertRaisesRegex(ValueError, "asset_path"):
            VALIDATOR.validate(data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
