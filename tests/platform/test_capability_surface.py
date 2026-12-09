#!/usr/bin/env python3
"""Regression tests for the language matrix, agent workflows, and capability inventory."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(name: str):
    path = ROOT / "tests" / "platform" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CapabilitySurfaceTests(unittest.TestCase):
    def test_language_support_matrix(self):
        load("validate_language_support").validate()

    def test_agent_workflows(self):
        load("validate_agent_workflows").validate()

    def test_capability_inventory_and_pack_catalog(self):
        load("validate_capability_inventory").validate()


if __name__ == "__main__":
    unittest.main()
